#!/usr/bin/env python3
"""Quick test script to verify yfinance works with Indian stock market indices."""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

INDICES = {
    "Nifty 50": "^NSEI",
    "Bank Nifty": "^NSEBANK",
    "Sensex": "^BSESN",
}

def test_yfinance_access():
    """Test yfinance API access for Indian indices."""
    print("Testing yfinance API access for Indian stock indices...")
    print("=" * 60)

    # Test period: last 7 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)

    for name, symbol in INDICES.items():
        try:
            print(f"\nFetching data for {name} ({symbol})...")
            data = yf.download(symbol, start=start_date, end=end_date, progress=False)

            if data.empty:
                print(f"❌ No data returned for {name}")
            else:
                print(f"✅ Successfully fetched {len(data)} rows for {name}")
                print("Last 3 trading days:")
                print(data.tail(3)[['Open', 'High', 'Low', 'Close', 'Volume']])

        except Exception as e:
            print(f"❌ Error fetching {name}: {e}")

        print("-" * 50)

if __name__ == "__main__":
    test_yfinance_access()