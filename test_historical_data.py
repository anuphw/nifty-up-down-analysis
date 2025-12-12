#!/usr/bin/env python3
"""Test script to check historical data availability from yfinance."""

import yfinance as yf
from datetime import datetime, timedelta

def test_historical_availability():
    """Test how far back we can get data for Indian indices."""
    symbols = {
        "Nifty 50": "^NSEI",
        "Bank Nifty": "^NSEBANK",
        "Sensex": "^BSESN"
    }

    # Test different start dates
    test_dates = [
        ("1 year", datetime.now() - timedelta(days=365)),
        ("5 years", datetime.now() - timedelta(days=365*5)),
        ("10 years", datetime.now() - timedelta(days=365*10)),
        ("20 years", datetime.now() - timedelta(days=365*20)),
        ("Max (1990)", datetime(1990, 1, 1))
    ]

    for name, symbol in symbols.items():
        print(f"\n=== {name} ({symbol}) ===")

        for period_name, start_date in test_dates:
            try:
                data = yf.download(symbol, start=start_date, progress=False, auto_adjust=True)

                if not data.empty:
                    earliest = data.index.min()
                    latest = data.index.max()
                    total_days = len(data)

                    print(f"  {period_name}: ✅ {total_days} days ({earliest.strftime('%Y-%m-%d')} to {latest.strftime('%Y-%m-%d')})")
                else:
                    print(f"  {period_name}: ❌ No data available")

            except Exception as e:
                print(f"  {period_name}: ❌ Error: {e}")

if __name__ == "__main__":
    test_historical_availability()