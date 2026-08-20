import yfinance as yf
import pandas as pd
import time


TICKERS = [
    "AAPL",
    "MSFT",
    "NVDA",
    "AMZN",
    "GOOGL",
    "META",
    "SPY",
    "QQQ",
]


def download_market_data(tickers=TICKERS, period="1y"):
    """
    Download historical closing prices for each asset.
    Downloads one ticker at a time to avoid Yahoo Finance
    database-lock issues.
    """

    prices = {}

    for ticker in tickers:
        print(f"Downloading {ticker}...")

        try:
            data = yf.download(
                ticker,
                period=period,
                interval="1d",
                auto_adjust=True,
                progress=False
            )

            if not data.empty:
                prices[ticker] = data["Close"].squeeze()
                print(f"✓ {ticker} downloaded")
            else:
                print(f"✗ {ticker}: no data")

        except Exception as e:
            print(f"✗ {ticker}: {e}")

        time.sleep(1)

    prices_df = pd.DataFrame(prices)

    return prices_df


if __name__ == "__main__":

    prices = download_market_data()

    print("\nPrice data:")
    print(prices.head())

    print("\nData shape:")
    print(prices.shape)

    print("\nMissing values:")
    print(prices.isna().sum())

    prices.to_csv("data/market_prices.csv")

    print("\n✓ Data saved to data/market_prices.csv")
    