# ============================================================
# Quantum Portfolio Optimizer
# Chapter 10: Hybrid QAOA Portfolio Selection
# ============================================================
#
# Quantum side:
#     QUBO + QAOA
#
# Classical side:
#     Return + Risk + Sharpe Ratio
#
# We run QAOA multiple times and compare the valid
# portfolios produced by the quantum optimizer.
#
# IMPORTANT:
# This is a research/educational prototype.
# It is NOT financial advice.
# ============================================================

import pandas as pd
import numpy as np

from qiskit_optimization import QuadraticProgram

from qiskit_algorithms import QAOA
from qiskit_algorithms.optimizers import COBYLA

from qiskit.primitives import StatevectorSampler

from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import Decompose


# ------------------------------------------------------------
# LOAD MARKET DATA
# ------------------------------------------------------------

def load_price_data(
    path="data/market_prices.csv"
):
    """
    Load historical market prices.
    """

    return pd.read_csv(
        path,
        index_col=0,
        parse_dates=True
    )


# ------------------------------------------------------------
# CALCULATE RETURNS
# ------------------------------------------------------------

def calculate_returns(prices):
    """
    Calculate daily percentage returns.
    """

    return prices.pct_change().dropna()


# ------------------------------------------------------------
# CREATE QUBO
# ------------------------------------------------------------

def create_qubo(
    prices,
    number_to_select=4,
    risk_weight=0.5,
    correlation_weight=0.2
):
    """
    Create the QUBO portfolio-selection problem.
    """

    returns = calculate_returns(prices)

    # Annual expected return
    expected_returns = (
        returns.mean() * 252
    )

    # Annual volatility
    volatility = (
        returns.std() * np.sqrt(252)
    )

    # Correlation matrix
    correlation = returns.corr()

    assets = list(prices.columns)

    n = len(assets)

    # Create optimization problem
    qp = QuadraticProgram(
        name="Quantum_Portfolio_Selection"
    )

    # --------------------------------------------------------
    # Binary variables
    # --------------------------------------------------------

    for asset in assets:

        qp.binary_var(
            name=asset
        )

    # --------------------------------------------------------
    # Linear objective
    # --------------------------------------------------------

    linear_terms = {}

    for asset in assets:

        score = (
            -expected_returns[asset]
            + risk_weight * volatility[asset]
        )

        linear_terms[asset] = score

    # --------------------------------------------------------
    # Correlation penalty
    # --------------------------------------------------------

    quadratic_terms = {}

    for i in range(n):

        for j in range(i + 1, n):

            asset_i = assets[i]
            asset_j = assets[j]

            corr = correlation.loc[
                asset_i,
                asset_j
            ]

            penalty = (
                correlation_weight
                * max(corr, 0)
            )

            quadratic_terms[
                (asset_i, asset_j)
            ] = penalty

    # --------------------------------------------------------
    # Exactly K assets constraint
    # --------------------------------------------------------

    constraint_penalty = 5.0

    # Linear contribution
    for asset in assets:

        linear_terms[asset] += (
            constraint_penalty
            * (1 - 2 * number_to_select)
        )

    # Quadratic contribution
    for i in range(n):

        for j in range(i + 1, n):

            asset_i = assets[i]
            asset_j = assets[j]

            quadratic_terms[
                (asset_i, asset_j)
            ] += (
                2 * constraint_penalty
            )

    # --------------------------------------------------------
    # Build objective
    # --------------------------------------------------------

    qp.minimize(
        linear=linear_terms,
        quadratic=quadratic_terms
    )

    return qp


# ------------------------------------------------------------
# RUN ONE QAOA OPTIMIZATION
# ------------------------------------------------------------

def run_qaoa(qp):
    """
    Execute one QAOA optimization.
    """

    # Convert QUBO to Ising Hamiltonian
    operator, offset = qp.to_ising()

    # Local quantum simulator
    sampler = StatevectorSampler()

    # Classical parameter optimizer
    optimizer = COBYLA(
        maxiter=100
    )

    # Decompose QAOA instructions
    transpiler = PassManager(
        [
            Decompose()
        ]
    )

    # Create QAOA
    qaoa = QAOA(
        sampler=sampler,
        optimizer=optimizer,
        reps=1,
        transpiler=transpiler
    )

    # Execute QAOA
    result = qaoa.compute_minimum_eigenvalue(
        operator
    )

    return result, offset


# ------------------------------------------------------------
# EXTRACT QUANTUM SOLUTION
# ------------------------------------------------------------

def extract_selected_assets(
    result,
    assets
):
    """
    Extract the binary solution returned by QAOA.
    """

    best_measurement = (
        result.best_measurement
    )

    if "state" not in best_measurement:

        raise RuntimeError(
            "QAOA result does not contain "
            "a state field."
        )

    state = best_measurement["state"]

    # Convert integer state to binary
    if isinstance(
        state,
        (int, np.integer)
    ):

        bitstring = format(
            int(state),
            f"0{len(assets)}b"
        )

    else:

        bitstring = str(state)

        bitstring = (
            bitstring
            .replace("|", "")
            .replace(">", "")
            .replace("<", "")
            .replace(" ", "")
        )

    # Correct length
    if len(bitstring) < len(assets):

        bitstring = bitstring.zfill(
            len(assets)
        )

    elif len(bitstring) > len(assets):

        bitstring = (
            bitstring[-len(assets):]
        )

    # Map bits to assets
    selected_assets = []

    for asset, bit in zip(
        assets,
        bitstring
    ):

        if bit == "1":

            selected_assets.append(
                asset
            )

    return selected_assets, bitstring


# ------------------------------------------------------------
# EVALUATE PORTFOLIO
# ------------------------------------------------------------

def evaluate_portfolio(
    selected_assets,
    prices
):
    """
    Evaluate an equal-weight portfolio.

    Returns:
        annual return
        annual risk
        Sharpe ratio
    """

    returns = calculate_returns(
        prices
    )

    # Equal allocation
    weight = (
        1 / len(selected_assets)
    )

    weights = np.array(
        [
            weight
            for _ in selected_assets
        ]
    )

    # Annual return
    annual_returns = (
        returns.mean() * 252
    )

    portfolio_return = np.dot(
        weights,
        [
            annual_returns[asset]
            for asset in selected_assets
        ]
    )

    # Annual covariance
    covariance = (
        returns[
            selected_assets
        ].cov() * 252
    )

    # Portfolio variance
    variance = np.dot(
        weights.T,
        np.dot(
            covariance.values,
            weights
        )
    )

    # Portfolio risk
    portfolio_risk = np.sqrt(
        variance
    )

    # Sharpe ratio
    if portfolio_risk > 0:

        sharpe = (
            portfolio_return
            / portfolio_risk
        )

    else:

        sharpe = 0

    return (
        portfolio_return,
        portfolio_risk,
        sharpe
    )


# ------------------------------------------------------------
# RUN MULTIPLE QAOA TRIALS
# ------------------------------------------------------------

def run_hybrid_optimization(
    prices,
    number_to_select=4,
    risk_weight=0.5,
    correlation_weight=0.2,
    trials=3
):
    """
    Run QAOA multiple times.

    Each QAOA run produces a candidate portfolio.

    Classical evaluation then selects the candidate
    with the highest Sharpe ratio.
    """

    assets = list(
        prices.columns
    )

    candidates = []

    print("\n" + "=" * 70)
    print("HYBRID QUANTUM-CLASSICAL OPTIMIZATION")
    print("=" * 70)

    print(
        f"\nQAOA trials: {trials}"
    )

    # --------------------------------------------------------
    # Create QUBO once
    # --------------------------------------------------------

    qp = create_qubo(
        prices,
        number_to_select,
        risk_weight,
        correlation_weight
    )

    # --------------------------------------------------------
    # Run multiple QAOA trials
    # --------------------------------------------------------

    for trial in range(
        1,
        trials + 1
    ):

        print(
            f"\nRunning QAOA trial "
            f"{trial}/{trials}..."
        )

        try:

            result, offset = run_qaoa(
                qp
            )

            selected_assets, bitstring = (
                extract_selected_assets(
                    result,
                    assets
                )
            )

            # ------------------------------------------------
            # Validate asset count
            # ------------------------------------------------

            if len(selected_assets) != number_to_select:

                print(
                    "Invalid portfolio:"
                    f" selected "
                    f"{len(selected_assets)}"
                    f" instead of "
                    f"{number_to_select}"
                )

                continue

            # ------------------------------------------------
            # Classical evaluation
            # ------------------------------------------------

            portfolio_return, portfolio_risk, sharpe = (
                evaluate_portfolio(
                    selected_assets,
                    prices
                )
            )

            candidate = {

                "trial": trial,

                "assets": selected_assets,

                "bitstring": bitstring,

                "return": portfolio_return,

                "risk": portfolio_risk,

                "sharpe": sharpe,

                "objective": (
                    result.eigenvalue.real
                ),

                "probability": (
                    result.best_measurement.get(
                        "probability",
                        0
                    )
                )
            }

            candidates.append(
                candidate
            )

            print(
                f"Selected: "
                f"{selected_assets}"
            )

            print(
                f"Return: "
                f"{portfolio_return * 100:.2f}%"
            )

            print(
                f"Risk: "
                f"{portfolio_risk * 100:.2f}%"
            )

            print(
                f"Sharpe: "
                f"{sharpe:.2f}"
            )

        except Exception as error:

            print(
                f"Trial {trial} failed:"
            )

            print(error)

    # --------------------------------------------------------
    # Check candidates
    # --------------------------------------------------------

    if not candidates:

        raise RuntimeError(
            "No valid QAOA portfolios were produced."
        )

    # --------------------------------------------------------
    # Select best risk-adjusted portfolio
    # --------------------------------------------------------

    best_candidate = max(
        candidates,
        key=lambda x: x["sharpe"]
    )

    return (
        best_candidate,
        candidates
    )


# ------------------------------------------------------------
# MAIN PROGRAM
# ------------------------------------------------------------

if __name__ == "__main__":

    print("\n" + "=" * 70)
    print("QUANTUM PORTFOLIO OPTIMIZER")
    print("=" * 70)

    prices = load_price_data()

    print(
        f"\nAssets available: "
        f"{len(prices.columns)}"
    )

    # --------------------------------------------------------
    # Run hybrid optimization
    # --------------------------------------------------------

    best, candidates = (
        run_hybrid_optimization(
            prices,
            number_to_select=4,
            risk_weight=0.5,
            correlation_weight=0.2,
            trials=3
        )
    )

    # --------------------------------------------------------
    # DISPLAY BEST RESULT
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("🏆 BEST QUANTUM PORTFOLIO")
    print("=" * 70)

    print(
        "\nBinary solution:"
    )

    print(
        best["bitstring"]
    )

    print(
        "\nSelected assets:"
    )

    for asset in best["assets"]:

        print(
            f"⚛️ {asset}"
        )

    print(
        f"\nHistorical Return: "
        f"{best['return'] * 100:.2f}%"
    )

    print(
        f"Historical Risk: "
        f"{best['risk'] * 100:.2f}%"
    )

    print(
        f"Sharpe Ratio: "
        f"{best['sharpe']:.2f}"
    )

    print(
        f"QAOA Objective: "
        f"{best['objective']:.6f}"
    )

    print(
        f"Solution Probability: "
        f"{best['probability']:.4f}"
    )

    print("\n" + "=" * 70)
    