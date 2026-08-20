# ============================================================
# Quantum Portfolio Optimizer
# Chapter 3: Financial Analysis
# ============================================================
#
# Purpose:
# Analyze historical market prices and calculate:
#
# 1. Daily returns
# 2. Annualized returns
# 3. Annualized volatility (risk)
# 4. 60-day momentum (recent trend)
# 5. Correlation between assets
#
# These metrics will later be used by our portfolio optimizer
# and eventually by the Quantum Optimization (QAOA) component.
# ============================================================


# ------------------------------------------------------------
# 1. IMPORT LIBRARIES
# ------------------------------------------------------------

# Pandas is used for:
# - Reading CSV files
# - Creating DataFrames
# - Performing data analysis
import pandas as pd

# NumPy is used for:
# - Mathematical calculations
# - Square root
# - Annualizing volatility
import numpy as np


# ------------------------------------------------------------
# 2. LOAD MARKET PRICE DATA
# ------------------------------------------------------------

def load_price_data(path="data/market_prices.csv"):
    """
    Load historical stock/ETF prices from our CSV file.

    Parameters:
        path: Location of the market price CSV file.

    Returns:
        Pandas DataFrame containing historical prices.
    """

    # Read the CSV file.
    #
    # index_col=0:
    # The first column contains dates, so use it as the index.
    #
    # parse_dates=True:
    # Convert the date column into actual datetime values.
    prices = pd.read_csv(
        path,
        index_col=0,
        parse_dates=True
    )

    return prices


# ------------------------------------------------------------
# 3. CALCULATE DAILY RETURNS
# ------------------------------------------------------------

def calculate_returns(prices):
    """
    Calculate daily percentage returns for every asset.

    Example:
        Yesterday = $100
        Today     = $105

        Return = 5%

    Returns:
        DataFrame containing daily returns.
    """

    # pct_change() calculates percentage change
    # between today's price and yesterday's price.
    returns = prices.pct_change()

    # The first row has no previous day to compare with,
    # so it becomes NaN.
    #
    # dropna() removes that first empty row.
    returns = returns.dropna()

    return returns


# ------------------------------------------------------------
# 4. CALCULATE ANNUALIZED RETURN
# ------------------------------------------------------------

def calculate_annual_return(returns):
    """
    Estimate annualized historical return.

    We assume approximately 252 trading days per year.

    Formula:

        Annual Return =
        Average Daily Return × 252
    """

    # Calculate the average daily return for every asset.
    daily_average_return = returns.mean()

    # Convert daily return into an approximate annual return.
    annual_return = daily_average_return * 252

    return annual_return


# ------------------------------------------------------------
# 5. CALCULATE ANNUALIZED VOLATILITY
# ------------------------------------------------------------

def calculate_annual_volatility(returns):
    """
    Calculate annualized volatility.

    Volatility is used as a simple measure of historical risk.

    Higher volatility:
        Higher price fluctuation
        → Higher historical risk

    Lower volatility:
        More stable price movement
        → Lower historical risk
    """

    # Calculate standard deviation of daily returns.
    daily_volatility = returns.std()

    # Annualize daily volatility.
    #
    # The square root of 252 is used because volatility
    # scales differently from returns.
    annual_volatility = daily_volatility * np.sqrt(252)

    return annual_volatility


# ------------------------------------------------------------
# 6. CALCULATE MOMENTUM
# ------------------------------------------------------------

def calculate_momentum(prices, window=60):
    """
    Calculate price momentum over the previous 60 trading days.

    Momentum tells us how much the price has changed recently.

    Example:

        Price 60 days ago = $100
        Current price     = $120

        Momentum = 20%

    Positive momentum:
        Price increased

    Negative momentum:
        Price decreased
    """

    # Get the price from the selected window.
    #
    # -1 means the most recent price.
    # -window means the price approximately 60 trading
    # days ago.
    current_price = prices.iloc[-1]

    previous_price = prices.iloc[-window]

    # Calculate percentage price change.
    momentum = (current_price / previous_price) - 1

    return momentum


# ------------------------------------------------------------
# 7. CREATE FINANCIAL SUMMARY
# ------------------------------------------------------------

def create_summary(prices):
    """
    Create a summary containing the main financial metrics.

    Metrics:
        - Annual Return
        - Annual Volatility
        - 60-Day Momentum
    """

    # First calculate daily returns.
    returns = calculate_returns(prices)

    # Calculate expected historical annual return.
    annual_return = calculate_annual_return(returns)

    # Calculate annualized volatility.
    annual_volatility = calculate_annual_volatility(returns)

    # Calculate recent 60-day momentum.
    momentum = calculate_momentum(prices)

    # Combine all metrics into one DataFrame.
    summary = pd.DataFrame({

        # Historical annualized return
        "Annual Return": annual_return,

        # Historical annualized risk
        "Annual Volatility": annual_volatility,

        # Recent price momentum
        "60-Day Momentum": momentum
    })

    # Sort assets from highest historical return
    # to lowest historical return.
    summary = summary.sort_values(
        "Annual Return",
        ascending=False
    )

    return summary


# ------------------------------------------------------------
# 8. MAIN PROGRAM
# ------------------------------------------------------------

# This block runs only when we execute:
#
# python src/financial_analysis.py
#
# It will NOT run if another Python file imports this module.
if __name__ == "__main__":

    # --------------------------------------------------------
    # Load the market data
    # --------------------------------------------------------

    prices = load_price_data()

    # --------------------------------------------------------
    # Create our financial analysis
    # --------------------------------------------------------

    summary = create_summary(prices)

    # --------------------------------------------------------
    # Display financial metrics
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("FINANCIAL ANALYSIS")
    print("=" * 70)

    # round(4) makes the output easier to read.
    print(summary.round(4))


    # --------------------------------------------------------
    # Calculate correlation
    # --------------------------------------------------------

    # Correlation tells us how two assets move relative
    # to each other.
    #
    # +1  → move very similarly
    #  0  → little/no linear relationship
    # -1  → move in opposite directions
    #
    # We calculate correlation using daily returns,
    # not raw prices.
    returns = calculate_returns(prices)

    correlation = returns.corr()


    # --------------------------------------------------------
    # Display correlation matrix
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("CORRELATION MATRIX")
    print("=" * 70)

    print(correlation.round(2))


    # --------------------------------------------------------
    # Display a simple interpretation
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("INTERPRETATION")
    print("=" * 70)

    print("""
Annual Return:
    Higher value = stronger historical return.

Annual Volatility:
    Higher value = greater historical price fluctuation/risk.

60-Day Momentum:
    Positive = price has increased over the recent period.
    Negative = price has decreased over the recent period.

Correlation:
    +1 = assets move very similarly.
     0 = weak relationship.
    -1 = assets tend to move in opposite directions.

These metrics will later become inputs to our
Classical and Quantum portfolio optimization models.
""")
    