# ============================================================
# Quantum Portfolio Optimizer
# Chapter 4: Classical Portfolio Optimization
# ============================================================
#
# Purpose:
# Build a classical baseline for our portfolio problem.
#
# The optimizer will select a combination of assets based on:
#
#   - Expected return
#   - Risk
#   - Diversification
#
# Later, we will compare this classical solution with
# a Quantum Optimization solution using QAOA.
# ============================================================


# ------------------------------------------------------------
# IMPORT LIBRARIES
# ------------------------------------------------------------

import pandas as pd
import numpy as np

# scipy.optimize provides classical optimization algorithms.
from scipy.optimize import minimize


# ------------------------------------------------------------
# LOAD MARKET DATA
# ------------------------------------------------------------

def load_price_data(path="data/market_prices.csv"):
    """
    Load historical market prices.
    """

    prices = pd.read_csv(
        path,
        index_col=0,
        parse_dates=True
    )

    return prices


# ------------------------------------------------------------
# CALCULATE DAILY RETURNS
# ------------------------------------------------------------

def calculate_returns(prices):
    """
    Calculate daily percentage returns.
    """

    returns = prices.pct_change().dropna()

    return returns


# ------------------------------------------------------------
# PORTFOLIO EXPECTED RETURN
# ------------------------------------------------------------

def portfolio_return(weights, expected_returns):
    """
    Calculate expected annual portfolio return.

    Formula:

        Portfolio Return =
        Sum(weight × asset return)
    """

    return np.dot(weights, expected_returns)


# ------------------------------------------------------------
# PORTFOLIO RISK
# ------------------------------------------------------------

def portfolio_risk(weights, covariance_matrix):
    """
    Calculate portfolio volatility.

    The covariance matrix captures how assets
    move together.

    This is important for diversification.
    """

    portfolio_variance = np.dot(
        weights.T,
        np.dot(covariance_matrix, weights)
    )

    portfolio_volatility = np.sqrt(portfolio_variance)

    return portfolio_volatility


# ------------------------------------------------------------
# OBJECTIVE FUNCTION
# ------------------------------------------------------------

def objective_function(
    weights,
    expected_returns,
    covariance_matrix,
    risk_aversion=0.5
):
    """
    Objective function for portfolio optimization.

    We want:

        HIGH return
        LOW risk

    Therefore:

        Objective =
        Risk penalty - Expected return
    """

    expected_return = portfolio_return(
        weights,
        expected_returns
    )

    risk = portfolio_risk(
        weights,
        covariance_matrix
    )

    # The optimizer tries to MINIMIZE this value.
    #
    # Therefore:
    # - Higher return makes the objective smaller.
    # - Higher risk makes the objective larger.
    objective = (
        risk_aversion * risk
        - expected_return
    )

    return objective


# ------------------------------------------------------------
# CLASSICAL OPTIMIZER
# ------------------------------------------------------------

def optimize_portfolio(prices):
    """
    Find the optimal portfolio using a classical optimizer.
    """

    # Calculate daily returns.
    returns = calculate_returns(prices)

    # Approximate annual expected returns.
    expected_returns = returns.mean() * 252

    # Calculate annualized covariance matrix.
    covariance_matrix = returns.cov() * 252

    # Number of assets.
    number_of_assets = len(prices.columns)

    # Start with an equal allocation.
    #
    # Example:
    # 8 assets → 12.5% each
    initial_weights = np.ones(number_of_assets) / number_of_assets

    # --------------------------------------------------------
    # CONSTRAINT
    # --------------------------------------------------------
    #
    # All money must be invested.
    #
    # Sum of weights = 1
    #

    constraints = {
        "type": "eq",
        "fun": lambda weights: np.sum(weights) - 1
    }

    # --------------------------------------------------------
    # BOUNDS
    # --------------------------------------------------------
    #
    # Each asset can have:
    #
    # Minimum = 0%
    # Maximum = 30%
    #
    # This prevents the optimizer from putting
    # everything into one stock.
    #

    bounds = [
        (0, 0.30)
        for _ in range(number_of_assets)
    ]

    # --------------------------------------------------------
    # RUN CLASSICAL OPTIMIZATION
    # --------------------------------------------------------

    result = minimize(

        objective_function,

        initial_weights,

        args=(
            expected_returns,
            covariance_matrix,
            0.5
        ),

        method="SLSQP",

        bounds=bounds,

        constraints=constraints
    )

    # Check whether optimization succeeded.
    if not result.success:
        raise RuntimeError(
            "Classical optimization failed: "
            + result.message
        )

    # Convert weights into a Series.
    weights = pd.Series(
        result.x,
        index=prices.columns
    )

    return weights, expected_returns, covariance_matrix


# ------------------------------------------------------------
# MAIN PROGRAM
# ------------------------------------------------------------

if __name__ == "__main__":

    # Load market prices.
    prices = load_price_data()

    # Optimize portfolio.
    weights, expected_returns, covariance_matrix = (
        optimize_portfolio(prices)
    )

    # --------------------------------------------------------
    # DISPLAY RESULTS
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("CLASSICAL PORTFOLIO OPTIMIZATION")
    print("=" * 70)

    print("\nRecommended Allocation:\n")

    # Display only meaningful allocations.
    for asset, weight in weights.items():

        if weight > 0.001:

            print(
                f"{asset:6} → {weight * 100:6.2f}%"
            )

    # Calculate final portfolio return.
    final_return = portfolio_return(
        weights.values,
        expected_returns.values
    )

    # Calculate final portfolio risk.
    final_risk = portfolio_risk(
        weights.values,
        covariance_matrix.values
    )

    print("\n" + "-" * 70)

    print(
        f"Expected Annual Return: "
        f"{final_return * 100:.2f}%"
    )

    print(
        f"Expected Annual Risk: "
        f"{final_risk * 100:.2f}%"
    )

    print(
        f"Total Allocation: "
        f"{weights.sum() * 100:.2f}%"
    )
    