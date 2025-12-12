#!/usr/bin/env python3
"""Data fetching module with smart caching logic using yfinance and SQLite."""

import yfinance as yf
import pandas as pd
from datetime import date, datetime, timedelta
from typing import List, Dict, Optional
from db import (
    init_db, get_max_date, get_min_date, insert_ohlc_data,
    query_last_n_days, query_date_range, get_data_info
)

# Symbol mapping for Indian indices
INDICES = {
    "nifty": {"symbol": "^NSEI", "name": "Nifty 50"},
    "banknifty": {"symbol": "^NSEBANK", "name": "Bank Nifty"},
    "sensex": {"symbol": "^BSESN", "name": "Sensex"},
}

def get_trading_days_back(n_days: int) -> date:
    """
    Calculate start date by going back n_days with buffer for weekends/holidays.
    Uses a 2x multiplier to account for weekends and holidays.
    """
    buffer_days = max(n_days * 2, n_days + 14)  # At least 14 day buffer
    return date.today() - timedelta(days=buffer_days)

def fetch_from_yfinance(symbol: str, start_date: date, end_date: date) -> pd.DataFrame:
    """
    Fetch data from yfinance with error handling.
    Returns empty DataFrame if fetch fails.
    """
    try:
        print(f"🔄 Fetching {symbol} from yfinance: {start_date} to {end_date}")

        # Add one day to end_date as yfinance excludes the end date
        fetch_end = end_date + timedelta(days=1)

        data = yf.download(
            symbol,
            start=start_date,
            end=fetch_end,
            progress=False,
            auto_adjust=True  # Explicitly set to avoid warning
        )

        if data.empty:
            print(f"⚠️  No data returned from yfinance for {symbol}")
            return pd.DataFrame()

        print(f"✅ Fetched {len(data)} rows for {symbol}")
        return data

    except Exception as e:
        print(f"❌ Error fetching {symbol} from yfinance: {e}")
        return pd.DataFrame()

def ensure_historical_data(symbol: str) -> bool:
    """
    Ensure we have complete historical data for a symbol.
    Returns True if historical fetch was successful, False otherwise.
    """
    init_db()

    earliest_in_db = get_min_date(symbol)

    if earliest_in_db is None:
        # No data at all, fetch from beginning
        print(f"🔄 Fetching complete historical data for {symbol}...")
        # Start from 1990 and let yfinance return whatever is available
        historical_start = date(1990, 1, 1)
        historical_data = fetch_from_yfinance(symbol, historical_start, date.today())

        if not historical_data.empty:
            rows_inserted = insert_ohlc_data(symbol, historical_data)
            earliest_actual = historical_data.index.min().date()
            latest_actual = historical_data.index.max().date()
            print(f"💾 Inserted {rows_inserted} historical rows for {symbol}")
            print(f"📅 Historical data: {earliest_actual} to {latest_actual}")
            return True
        else:
            print(f"❌ No historical data available for {symbol}")
            return False
    else:
        print(f"📊 Historical data exists from {earliest_in_db} for {symbol}")
        return True

def get_index_data(symbol: str, n_days: int, ensure_historical: bool = True) -> List[Dict]:
    """
    Smart data fetching with caching logic.

    1. Ensure historical data exists (if requested)
    2. Check what recent data we need
    3. Fetch only missing recent data
    4. Return last n trading days from DB
    """
    init_db()

    # Ensure we have historical data
    if ensure_historical:
        ensure_historical_data(symbol)

    # Check for recent data updates
    latest_in_db = get_max_date(symbol)
    end_date = date.today()

    # Fetch recent data if needed
    if latest_in_db is None or latest_in_db < end_date:
        fetch_start = latest_in_db + timedelta(days=1) if latest_in_db else end_date - timedelta(days=7)
        print(f"🔄 Updating recent data for {symbol} from {fetch_start}")

        recent_data = fetch_from_yfinance(symbol, fetch_start, end_date)
        if not recent_data.empty:
            rows_inserted = insert_ohlc_data(symbol, recent_data)
            print(f"💾 Inserted {rows_inserted} new rows for {symbol}")
    else:
        print(f"📊 Data is up to date for {symbol} (latest: {latest_in_db})")

    # Get the last n trading days from database
    data = query_last_n_days(symbol, n_days)
    print(f"📈 Retrieved {len(data)} trading days for analysis")

    return data

def get_multiple_indices_data(index_keys: List[str], n_days: int) -> Dict[str, List[Dict]]:
    """Get data for multiple indices."""
    results = {}

    for key in index_keys:
        if key in INDICES:
            symbol = INDICES[key]["symbol"]
            name = INDICES[key]["name"]
            print(f"\n--- Processing {name} ({symbol}) ---")
            results[key] = get_index_data(symbol, n_days)
        else:
            print(f"❌ Unknown index key: {key}")
            results[key] = []

    return results

def get_data_status() -> Dict[str, Dict]:
    """Get status information for all tracked indices."""
    status = {}

    for key, config in INDICES.items():
        symbol = config["symbol"]
        name = config["name"]
        info = get_data_info(symbol)

        status[key] = {
            "name": name,
            "symbol": symbol,
            "total_records": info.get("total_records", 0),
            "earliest_date": info.get("earliest_date"),
            "latest_date": info.get("latest_date"),
            "last_updated": info.get("last_updated")
        }

    return status

def refresh_today_data(symbol: str) -> int:
    """Force refresh today's data for a symbol."""
    today = date.today()
    yesterday = today - timedelta(days=1)

    # Fetch last 2 days to ensure we get today if market is open
    new_data = fetch_from_yfinance(symbol, yesterday, today)
    if not new_data.empty:
        return insert_ohlc_data(symbol, new_data)
    return 0

def get_available_date_range(symbol: str) -> tuple[Optional[date], Optional[date]]:
    """Get the available date range for a symbol."""
    min_date = get_min_date(symbol)
    max_date = get_max_date(symbol)
    return min_date, max_date

def get_historical_analysis_data(symbol: str, analysis_period_days: int, lookback_years: int) -> List[Dict]:
    """
    Get historical analysis data for pattern analysis.

    For example: "How much did Nifty move in 5 days over the last 20 years?"
    - analysis_period_days: The period to analyze (e.g., 5 days)
    - lookback_years: How many years to look back (e.g., 20 years)

    Returns list of analysis periods with their performance.
    """
    init_db()
    ensure_historical_data(symbol)

    end_date = date.today()
    start_date = end_date - timedelta(days=lookback_years * 365)

    print(f"🔍 Analyzing {analysis_period_days}-day periods over {lookback_years} years for {symbol}")

    # Get all data for the lookback period
    historical_data = query_date_range(symbol, start_date, end_date)

    if len(historical_data) < analysis_period_days:
        return []

    # Convert to analyze overlapping periods
    periods = []
    for i in range(len(historical_data) - analysis_period_days + 1):
        period_data = historical_data[i:i + analysis_period_days]

        if len(period_data) == analysis_period_days:
            # Sort by date to ensure proper order
            period_data = sorted(period_data, key=lambda x: x['date'])

            start_price = float(period_data[0]['open'])
            end_price = float(period_data[-1]['close'])
            period_change = ((end_price - start_price) / start_price) * 100

            # Calculate period high and low
            highs = [float(d['high']) for d in period_data]
            lows = [float(d['low']) for d in period_data]
            period_high = max(highs)
            period_low = min(lows)
            period_range = ((period_high - period_low) / period_low) * 100

            periods.append({
                'start_date': period_data[0]['date'],
                'end_date': period_data[-1]['date'],
                'start_price': start_price,
                'end_price': end_price,
                'period_change_pct': round(period_change, 2),
                'period_high': period_high,
                'period_low': period_low,
                'period_range_pct': round(period_range, 2),
                'days': analysis_period_days
            })

    print(f"📊 Analyzed {len(periods)} {analysis_period_days}-day periods")
    return periods

def analyze_historical_patterns(symbol: str, analysis_period_days: int, lookback_years: int) -> Dict:
    """
    Analyze historical patterns and return summary statistics with top/worst periods.
    """
    periods = get_historical_analysis_data(symbol, analysis_period_days, lookback_years)

    if not periods:
        return {}

    changes = [p['period_change_pct'] for p in periods]
    ranges = [p['period_range_pct'] for p in periods]

    # Calculate statistics
    positive_periods = [c for c in changes if c > 0]
    negative_periods = [c for c in changes if c < 0]

    # Sort periods by performance to get best and worst
    sorted_periods = sorted(periods, key=lambda x: x['period_change_pct'], reverse=True)
    best_periods = sorted_periods[:5]  # Top 5 best
    worst_periods = sorted_periods[-5:]  # Top 5 worst

    stats = {
        'total_periods': len(periods),
        'analysis_days': analysis_period_days,
        'lookback_years': lookback_years,
        'date_range_start': periods[-1]['start_date'],  # Oldest period
        'date_range_end': periods[0]['end_date'],        # Latest period

        # Change statistics
        'avg_change_pct': round(sum(changes) / len(changes), 2),
        'max_gain_pct': round(max(changes), 2),
        'max_loss_pct': round(min(changes), 2),
        'median_change_pct': round(sorted(changes)[len(changes)//2], 2),

        # Positive/negative breakdown
        'positive_periods': len(positive_periods),
        'negative_periods': len(negative_periods),
        'positive_percentage': round((len(positive_periods) / len(periods)) * 100, 1),
        'avg_positive_change': round(sum(positive_periods) / len(positive_periods), 2) if positive_periods else 0,
        'avg_negative_change': round(sum(negative_periods) / len(negative_periods), 2) if negative_periods else 0,

        # Range statistics
        'avg_range_pct': round(sum(ranges) / len(ranges), 2),
        'max_range_pct': round(max(ranges), 2),
        'min_range_pct': round(min(ranges), 2),

        # Distribution analysis
        'changes_distribution': {
            'very_negative': len([c for c in changes if c < -5]),
            'negative': len([c for c in changes if -5 <= c < 0]),
            'neutral': len([c for c in changes if -0.5 <= c <= 0.5]),
            'positive': len([c for c in changes if 0 < c <= 5]),
            'very_positive': len([c for c in changes if c > 5])
        },

        # Top and worst performing periods
        'best_periods': best_periods,
        'worst_periods': worst_periods[::-1],  # Reverse to show worst first

        # Chart data for visualizations
        'chart_data': {
            'all_changes': changes,
            'change_dates': [p['start_date'] for p in periods],
            'returns_histogram': {
                'bins': [],
                'counts': [],
                'bin_centers': []
            }
        }
    }

    # Create histogram data for returns distribution
    if changes:
        min_change = min(changes)
        max_change = max(changes)
        num_bins = 30
        bin_width = (max_change - min_change) / num_bins if max_change != min_change else 1

        bins = []
        counts = []
        bin_centers = []

        for i in range(num_bins):
            bin_start = min_change + i * bin_width
            bin_end = min_change + (i + 1) * bin_width
            bin_center = (bin_start + bin_end) / 2

            count = len([c for c in changes if bin_start <= c < bin_end])
            if i == num_bins - 1:  # Include the max value in the last bin
                count += len([c for c in changes if c == max_change])

            bins.append(f"{bin_start:.1f} to {bin_end:.1f}")
            counts.append(count)
            bin_centers.append(round(bin_center, 1))

        stats['chart_data']['returns_histogram'] = {
            'bins': bins,
            'counts': counts,
            'bin_centers': bin_centers
        }

    return stats

# Test function
def test_data_fetching():
    """Test the smart data fetching logic."""
    print("Testing smart data fetching...")

    # Test with Nifty 50
    print("\n=== Testing Nifty 50 (5 days) ===")
    nifty_data = get_index_data("^NSEI", 5)
    print(f"Retrieved {len(nifty_data)} days of Nifty data")

    if nifty_data:
        print("Latest data point:")
        latest = nifty_data[0]  # Data is ordered DESC by date
        print(f"Date: {latest['date']}, Close: {latest['close']}")

    # Test data status
    print("\n=== Data Status ===")
    status = get_data_status()
    for key, info in status.items():
        print(f"{info['name']}: {info['total_records']} records "
              f"({info['earliest_date']} to {info['latest_date']})")

    print("\n✅ Data fetching tests completed")

if __name__ == "__main__":
    test_data_fetching()