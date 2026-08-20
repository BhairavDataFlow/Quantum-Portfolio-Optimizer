# ============================================================
# Quantum Portfolio Optimizer
# Chapter 8: Classical vs Quantum Comparison
# ============================================================
#
# Purpose:
# Compare the historical performance of:
#
# 1. Classical optimized portfolio
# 2. Quantum QAOA selected portfolio
#
# Metrics:
# - Annual Return
# - Annual Risk
# - Sharpe Ratio
#
# IMPORTANT:
# Historical performance does not guarantee future returns.
# ============================================================

import pandas as pd
import numpy as np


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
# CALCULATE DAILY RETURNS
# ------------------------------------------------------------

def calculate_returns(prices):
    """
    Calculate daily percentage returns.
    """

    return prices.pct_change().dropna()


# ------------------------------------------------------------
# CALCULATE PORTFOLIO METRICS
# ------------------------------------------------------------

def calculate_portfolio_metrics(
    weights,
    returns
):
    """
    Calculate annual return, annual risk
    and Sharpe ratio.
    """

    # Annualized individual asset returns.
    annual_returns = returns.mean() * 252

    # Annualized covariance matrix.
    covariance_matrix = returns.cov() * 252

    # --------------------------------------------------------
    # Portfolio return
    # --------------------------------------------------------

    portfolio_return = np.dot(
        weights.values,
        annual_returns.loc[
            weights.index
        ].values
    )

    # --------------------------------------------------------
    # Portfolio variance
    # --------------------------------------------------------

    portfolio_variance = np.dot(
        weights.values.T,
        np.dot(
            covariance_matrix.loc[
                weights.index,
                weights.index
            ].values,
            weights.values
        )
    )

    # Portfolio volatility.
    portfolio_risk = np.sqrt(
        portfolio_variance
    )

    # --------------------------------------------------------
    # Sharpe Ratio
    # --------------------------------------------------------
    #
    # For this simple MVP we assume:
    #
    # Risk-free rate = 0%
    #
    # Sharpe = Return / Risk
    # --------------------------------------------------------

    if portfolio_risk > 0:

        sharpe_ratio = (
            portfolio_return
            / portfolio_risk
        )

    else:

        sharpe_ratio = 0

    return (
        portfolio_return,
        portfolio_risk,
        sharpe_ratio
    )


# ------------------------------------------------------------
# CREATE PORTFOLIO WEIGHTS
# ------------------------------------------------------------

def create_weights(
    selected_assets,
    all_assets
):
    """
    Create equal-weight allocation.

    Example:

        4 assets → 25% each
    """

    weights = pd.Series(
        0.0,
        index=all_assets
    )

    allocation = (
        1.0 / len(selected_assets)
    )

    for asset in selected_assets:

        weights[asset] = allocation

    return weights


# ------------------------------------------------------------
# MAIN PROGRAM
# ------------------------------------------------------------

if __name__ == "__main__":

    # --------------------------------------------------------
    # Load data
    # --------------------------------------------------------

    prices = load_price_data()

    returns = calculate_returns(
        prices
    )

    # --------------------------------------------------------
    # CLASSICAL PORTFOLIO
    # --------------------------------------------------------
    #
    # These weights came from our classical optimizer.
    # --------------------------------------------------------

    classical_assets = [
        "AAPL",
        "NVDA",
        "GOOGL",
        "QQQ"
    ]

    classical_weights = create_weights(
        classical_assets,
        prices.columns
    )

    # --------------------------------------------------------
    # QUANTUM PORTFOLIO
    # --------------------------------------------------------
    #
    # These assets were selected by QAOA.
    # --------------------------------------------------------

    quantum_assets = [
        "AAPL",
        "AMZN",
        "META",
        "QQQ"
    ]

    quantum_weights = create_weights(
        quantum_assets,
        prices.columns
    )

    # --------------------------------------------------------
    # Calculate classical metrics
    # --------------------------------------------------------

    classical_return, classical_risk, classical_sharpe = (
        calculate_portfolio_metrics(
            classical_weights,
            returns
        )
    )

    # --------------------------------------------------------
    # Calculate quantum metrics
    # --------------------------------------------------------

    quantum_return, quantum_risk, quantum_sharpe = (
        calculate_portfolio_metrics(
            quantum_weights,
            returns
        )
    )

    # --------------------------------------------------------
    # DISPLAY COMPARISON
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("CLASSICAL VS QUANTUM PORTFOLIO")
    print("=" * 75)

    print("\nCLASSICAL PORTFOLIO")
    print("-" * 75)

    for asset in classical_assets:

        print(
            f"{asset:6} → "
            f"{classical_weights[asset] * 100:.2f}%"
        )

    print(
        f"\nAnnual Return : "
        f"{classical_return * 100:.2f}%"
    )

    print(
        f"Annual Risk   : "
        f"{classical_risk * 100:.2f}%"
    )

    print(
        f"Sharpe Ratio  : "
        f"{classical_sharpe:.2f}"
    )

    print("\nQUANTUM PORTFOLIO")
    print("-" * 75)

    for asset in quantum_assets:

        print(
            f"{asset:6} → "
            f"{quantum_weights[asset] * 100:.2f}%"
        )

    print(
        f"\nAnnual Return : "
        f"{quantum_return * 100:.2f}%"
    )

    print(
        f"Annual Risk   : "
        f"{quantum_risk * 100:.2f}%"
    )

    print(
        f"Sharpe Ratio  : "
        f"{quantum_sharpe:.2f}"
    )

    # --------------------------------------------------------
    # DIFFERENCE
    # --------------------------------------------------------

    return_difference = (
        quantum_return
        - classical_return
    )

    risk_difference = (
        quantum_risk
        - classical_risk
    )

    print("\n" + "=" * 75)
    print("COMPARISON")
    print("=" * 75)

    print(
        f"\nReturn Difference: "
        f"{return_difference * 100:+.2f}%"
    )

    print(
        f"Risk Difference: "
        f"{risk_difference * 100:+.2f}%"
    )

    print("\nInterpretation:")

    if classical_sharpe > quantum_sharpe:

        print(
            "Classical optimization produced the "
            "better historical risk-adjusted result."
        )

    elif quantum_sharpe > classical_sharpe:

        print(
            "Quantum optimization produced the "
            "better historical risk-adjusted result."
        )

    else:

        print(
            "Both approaches produced the same "
            "historical risk-adjusted result."
        )

    print(
        "\nNOTE: Historical performance is not "
        "a guarantee of future results."
    )
    