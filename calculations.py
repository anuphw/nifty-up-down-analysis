#!/usr/bin/env python3
"""Calculations module for computing market metrics and statistics."""

from typing import List, Dict, Optional, Tuple
from datetime import datetime, date

def parse_date_string(date_str: str) -> date:
    """Parse date string to date object."""
    return datetime.strptime(date_str, "%Y-%m-%d").date()

def calculate_daily_metrics(data: List[Dict]) -> List[Dict]:
    """
    Calculate daily performance metrics for each trading day.

    Returns list of dicts with daily metrics:
    - date, open, high, low, close, volume (from input)
    - daily_change_pct: ((close - open) / open) * 100
    - daily_range_pct: ((high - low) / low) * 100
    - is_green_day: close > open
    """
    enriched_data = []

    for day in data:
        open_price = float(day['open'])
        high_price = float(day['high'])
        low_price = float(day['low'])
        close_price = float(day['close'])

        # Daily % change
        daily_change_pct = ((close_price - open_price) / open_price) * 100

        # Daily range %
        daily_range_pct = ((high_price - low_price) / low_price) * 100

        # Green/Red day
        is_green_day = close_price > open_price

        enriched_day = {
            **day,  # Keep original data
            'daily_change_pct': round(daily_change_pct, 2),
            'daily_range_pct': round(daily_range_pct, 2),
            'is_green_day': is_green_day,
            'open_price': open_price,
            'high_price': high_price,
            'low_price': low_price,
            'close_price': close_price,
        }

        enriched_data.append(enriched_day)

    return enriched_data

def calculate_period_summary(data: List[Dict]) -> Dict:
    """
    Calculate summary statistics for the entire period.

    Expected data format: List of daily data ordered by date (newest first or oldest first)

    Returns:
    - cumulative_change_pct: Total % change from oldest open to newest close
    - cumulative_range_pct: Total range from lowest low to highest high
    - avg_daily_change_pct: Average daily % change
    - avg_daily_range_pct: Average daily range %
    - max_single_day_gain: Best single day % gain
    - max_single_day_loss: Worst single day % loss
    - green_days: Number of positive days
    - red_days: Number of negative days
    - total_days: Total trading days
    - period_start_date: Earliest date
    - period_end_date: Latest date
    - period_start_price: Opening price of first day
    - period_end_price: Closing price of last day
    - period_high: Highest high in period
    - period_low: Lowest low in period
    """
    if not data:
        return {}

    # Sort data by date to ensure proper order (oldest to newest)
    sorted_data = sorted(data, key=lambda x: parse_date_string(x['date']))

    # Extract price data
    opens = [float(d['open']) for d in sorted_data]
    highs = [float(d['high']) for d in sorted_data]
    lows = [float(d['low']) for d in sorted_data]
    closes = [float(d['close']) for d in sorted_data]

    # Period start and end
    period_start_date = sorted_data[0]['date']
    period_end_date = sorted_data[-1]['date']
    period_start_price = opens[0]
    period_end_price = closes[-1]

    # Cumulative change
    cumulative_change_pct = ((period_end_price - period_start_price) / period_start_price) * 100

    # Period high and low
    period_high = max(highs)
    period_low = min(lows)

    # Cumulative range
    cumulative_range_pct = ((period_high - period_low) / period_low) * 100

    # Daily metrics analysis
    daily_changes = []
    daily_ranges = []
    green_days = 0
    red_days = 0

    for d in sorted_data:
        open_price = float(d['open'])
        high_price = float(d['high'])
        low_price = float(d['low'])
        close_price = float(d['close'])

        daily_change = ((close_price - open_price) / open_price) * 100
        daily_range = ((high_price - low_price) / low_price) * 100

        daily_changes.append(daily_change)
        daily_ranges.append(daily_range)

        if close_price > open_price:
            green_days += 1
        else:
            red_days += 1

    # Summary calculations
    avg_daily_change_pct = sum(daily_changes) / len(daily_changes) if daily_changes else 0
    avg_daily_range_pct = sum(daily_ranges) / len(daily_ranges) if daily_ranges else 0

    max_single_day_gain = max(daily_changes) if daily_changes else 0
    max_single_day_loss = min(daily_changes) if daily_changes else 0

    return {
        'cumulative_change_pct': round(cumulative_change_pct, 2),
        'cumulative_range_pct': round(cumulative_range_pct, 2),
        'avg_daily_change_pct': round(avg_daily_change_pct, 2),
        'avg_daily_range_pct': round(avg_daily_range_pct, 2),
        'max_single_day_gain': round(max_single_day_gain, 2),
        'max_single_day_loss': round(max_single_day_loss, 2),
        'green_days': green_days,
        'red_days': red_days,
        'total_days': len(data),
        'period_start_date': period_start_date,
        'period_end_date': period_end_date,
        'period_start_price': round(period_start_price, 2),
        'period_end_price': round(period_end_price, 2),
        'period_high': round(period_high, 2),
        'period_low': round(period_low, 2),
    }

def format_percentage(value: float, include_sign: bool = True) -> str:
    """Format percentage with appropriate color coding."""
    formatted = f"{value:.2f}%"
    if include_sign and value > 0:
        return f"+{formatted}"
    return formatted

def format_price(value: float) -> str:
    """Format price with commas and 2 decimal places."""
    return f"{value:,.2f}"

def get_color_class(value: float) -> str:
    """Get CSS class name for positive/negative values."""
    if value > 0:
        return "positive"
    elif value < 0:
        return "negative"
    else:
        return "neutral"

def calculate_52week_metrics(data: List[Dict]) -> List[Dict]:
    """
    Calculate 52-week high/low metrics for each day.

    For each day, calculates:
    - 52-week high/low before that day
    - Daily return based on previous close
    - % below 52-week high
    - % above 52-week low

    Returns list of daily data with 52-week metrics added.
    """
    if len(data) < 2:
        return data

    # Sort data by date ascending for proper calculation
    sorted_data = sorted(data, key=lambda x: parse_date_string(x['date']))

    enriched_data = []

    for i, day in enumerate(sorted_data):
        current_close = float(day['close'])
        current_high = float(day['high'])
        current_low = float(day['low'])

        # Calculate daily return (close-to-close)
        if i > 0:
            prev_close = float(sorted_data[i-1]['close'])
            daily_return_pct = ((current_close - prev_close) / prev_close) * 100
        else:
            daily_return_pct = 0.0

        # Calculate 52-week high/low from data BEFORE current day
        if i > 0:
            # Look at previous 252 trading days (approximately 52 weeks)
            lookback_start = max(0, i - 252)
            lookback_data = sorted_data[lookback_start:i]

            if lookback_data:
                week52_high = max(float(d['high']) for d in lookback_data)
                week52_low = min(float(d['low']) for d in lookback_data)

                # Calculate distances using PREVIOUS close (where we started the day)
                prev_close = float(sorted_data[i-1]['close'])
                pct_below_52w_high = ((week52_high - prev_close) / week52_high) * 100
                pct_above_52w_low = ((prev_close - week52_low) / week52_low) * 100
            else:
                week52_high = current_high
                week52_low = current_low
                pct_below_52w_high = 0.0
                pct_above_52w_low = 0.0
        else:
            # First day - use current day's data
            week52_high = current_high
            week52_low = current_low
            pct_below_52w_high = 0.0
            pct_above_52w_low = 0.0

        enriched_day = {
            **day,
            'daily_return_pct': round(daily_return_pct, 2),
            'week52_high': round(week52_high, 2),
            'week52_low': round(week52_low, 2),
            'pct_below_52w_high': round(pct_below_52w_high, 2),
            'pct_above_52w_low': round(pct_above_52w_low, 2),
        }

        enriched_data.append(enriched_day)

    return enriched_data

def calculate_performance_metrics(data: List[Dict]) -> Tuple[List[Dict], Dict]:
    """
    Main function to calculate all performance metrics.

    Returns:
    - List of daily data with calculated metrics (including 52-week analysis)
    - Dictionary with period summary statistics
    """
    if not data:
        return [], {}

    # Calculate basic daily metrics
    daily_metrics = calculate_daily_metrics(data)

    # Add 52-week metrics
    daily_metrics_with_52w = calculate_52week_metrics(daily_metrics)

    # Calculate period summary
    period_summary = calculate_period_summary(data)

    return daily_metrics_with_52w, period_summary

# Test function
def test_calculations():
    """Test the calculation functions with sample data."""
    print("Testing calculation functions...")

    # Sample data (ordered by date DESC as from database)
    sample_data = [
        {
            'symbol': '^NSEI',
            'date': '2025-12-12',
            'open': 25971.2,
            'high': 26038.4,
            'low': 25938.45,
            'close': 25970.65,
            'volume': 0
        },
        {
            'symbol': '^NSEI',
            'date': '2025-12-11',
            'open': 25771.4,
            'high': 25922.8,
            'low': 25693.25,
            'close': 25898.55,
            'volume': 206100
        },
        {
            'symbol': '^NSEI',
            'date': '2025-12-10',
            'open': 25864.05,
            'high': 25947.65,
            'low': 25734.55,
            'close': 25758.00,
            'volume': 207900
        }
    ]

    print(f"Sample data: {len(sample_data)} trading days")

    # Test daily metrics
    daily_metrics = calculate_daily_metrics(sample_data)
    print("\nDaily Metrics:")
    for day in daily_metrics:
        print(f"  {day['date']}: "
              f"Change {format_percentage(day['daily_change_pct'])}, "
              f"Range {format_percentage(day['daily_range_pct'], False)}, "
              f"{'Green' if day['is_green_day'] else 'Red'} day")

    # Test period summary
    period_summary = calculate_period_summary(sample_data)
    print(f"\nPeriod Summary ({period_summary['period_start_date']} to {period_summary['period_end_date']}):")
    print(f"  Cumulative Change: {format_percentage(period_summary['cumulative_change_pct'])}")
    print(f"  Cumulative Range: {format_percentage(period_summary['cumulative_range_pct'], False)}")
    print(f"  Average Daily Change: {format_percentage(period_summary['avg_daily_change_pct'])}")
    print(f"  Best Day: {format_percentage(period_summary['max_single_day_gain'])}")
    print(f"  Worst Day: {format_percentage(period_summary['max_single_day_loss'])}")
    print(f"  Green/Red Days: {period_summary['green_days']}/{period_summary['red_days']}")
    print(f"  Period Range: {format_price(period_summary['period_low'])} - {format_price(period_summary['period_high'])}")

    # Test complete function
    print("\n=== Full Performance Metrics ===")
    daily, summary = calculate_performance_metrics(sample_data)
    print(f"Processed {len(daily)} days with {len(summary)} summary metrics")

    print("\n✅ Calculation tests completed")

def analyze_runs(data: List[Dict]) -> Dict:
    """
    Analyze consecutive positive and negative runs in the data.
    Returns 4 tables as requested:
    1. Positive runs by length
    2. Positive runs by percentage gain
    3. Negative runs by length
    4. Negative runs by percentage loss
    """
    if len(data) < 2:
        return {'positive_runs_by_length': [], 'positive_runs_by_gain': [],
                'negative_runs_by_length': [], 'negative_runs_by_loss': []}

    # Sort data by date ascending for proper analysis
    sorted_data = sorted(data, key=lambda x: x['date'])

    # Calculate daily returns (close-to-close)
    daily_returns = []
    for i in range(1, len(sorted_data)):
        prev_close = float(sorted_data[i-1]['close'])
        curr_close = float(sorted_data[i]['close'])
        daily_return = ((curr_close - prev_close) / prev_close) * 100
        daily_returns.append({
            'date': sorted_data[i]['date'],
            'return_pct': daily_return,
            'open': float(sorted_data[i]['open']),
            'close': float(sorted_data[i]['close']),
            'index': i
        })

    # Identify runs (consecutive positive/negative periods)
    runs = []
    current_run = None

    for i, day in enumerate(daily_returns):
        is_positive = day['return_pct'] > 0

        if current_run is None:
            # Start first run
            current_run = {
                'type': 'positive' if is_positive else 'negative',
                'start_date': day['date'],
                'start_close': daily_returns[i-1]['close'] if i > 0 else day['open'],
                'days': []
            }

        # Check if we should continue current run or start new one
        if (current_run['type'] == 'positive' and is_positive) or \
           (current_run['type'] == 'negative' and not is_positive):
            # Continue current run
            current_run['days'].append(day)
        else:
            # End current run and start new one
            if current_run['days']:
                # Finalize current run
                current_run['end_date'] = current_run['days'][-1]['date']
                current_run['end_close'] = current_run['days'][-1]['close']
                current_run['run_length'] = len(current_run['days'])

                # Calculate total return for the run
                total_return = ((current_run['end_close'] - current_run['start_close']) / current_run['start_close']) * 100
                current_run['total_return_pct'] = total_return

                runs.append(current_run)

            # Start new run
            prev_close = daily_returns[i-1]['close'] if i > 0 else day['open']
            current_run = {
                'type': 'positive' if is_positive else 'negative',
                'start_date': day['date'],
                'start_close': prev_close,
                'days': [day]
            }

    # Don't forget the last run
    if current_run and current_run['days']:
        current_run['end_date'] = current_run['days'][-1]['date']
        current_run['end_close'] = current_run['days'][-1]['close']
        current_run['run_length'] = len(current_run['days'])
        total_return = ((current_run['end_close'] - current_run['start_close']) / current_run['start_close']) * 100
        current_run['total_return_pct'] = total_return
        runs.append(current_run)

    # Separate positive and negative runs
    positive_runs = [r for r in runs if r['type'] == 'positive' and r['run_length'] >= 1]
    negative_runs = [r for r in runs if r['type'] == 'negative' and r['run_length'] >= 1]

    # Format runs for display
    def format_run_for_display(run):
        return {
            'run_length': run['run_length'],
            'percentage_move': round(run['total_return_pct'], 2),
            'start_date': run['start_date'],
            'end_date': run['end_date'],
            'start_close': round(run['start_close'], 2),
            'end_close': round(run['end_close'], 2),
            'date_range': f"{run['start_date']} → {run['end_date']}"
        }

    # Create the 4 tables
    positive_runs_formatted = [format_run_for_display(r) for r in positive_runs]
    negative_runs_formatted = [format_run_for_display(r) for r in negative_runs]

    # Table 1: Positive runs sorted by length (longest first)
    positive_by_length = sorted(positive_runs_formatted, key=lambda x: x['run_length'], reverse=True)

    # Table 2: Positive runs sorted by percentage gain (highest first)
    positive_by_gain = sorted(positive_runs_formatted, key=lambda x: x['percentage_move'], reverse=True)

    # Table 3: Negative runs sorted by length (longest first)
    negative_by_length = sorted(negative_runs_formatted, key=lambda x: x['run_length'], reverse=True)

    # Table 4: Negative runs sorted by percentage loss (worst first, i.e., most negative)
    negative_by_loss = sorted(negative_runs_formatted, key=lambda x: x['percentage_move'])

    return {
        'positive_runs_by_length': positive_by_length,
        'positive_runs_by_gain': positive_by_gain,
        'negative_runs_by_length': negative_by_length,
        'negative_runs_by_loss': negative_by_loss,
        'summary': {
            'total_positive_runs': len(positive_runs),
            'total_negative_runs': len(negative_runs),
            'avg_positive_length': round(sum(r['run_length'] for r in positive_runs) / len(positive_runs), 1) if positive_runs else 0,
            'avg_negative_length': round(sum(r['run_length'] for r in negative_runs) / len(negative_runs), 1) if negative_runs else 0,
            'max_positive_length': max((r['run_length'] for r in positive_runs), default=0),
            'max_negative_length': max((r['run_length'] for r in negative_runs), default=0),
            'best_positive_gain': round(max((r['total_return_pct'] for r in positive_runs), default=0), 2),
            'worst_negative_loss': round(min((r['total_return_pct'] for r in negative_runs), default=0), 2)
        }
    }

def calculate_custom_propensity_metrics(daily_data: List[Dict], return_days: int = 5, highlow_days: int = 252) -> List[Dict]:
    """
    Calculate propensity metrics with custom return and high/low periods.

    Args:
        daily_data: List of daily data dictionaries (must be sorted chronologically)
        return_days: Number of days for return calculation (1, 5, 20, 30)
        highlow_days: Number of days for high/low calculation (20, 120, 252, 504, 10000)

    Returns:
        List of dictionaries with custom propensity metrics for each day.
    """
    if not daily_data or len(daily_data) < max(return_days, highlow_days):
        return []

    # Sort data chronologically to ensure proper calculations
    sorted_data = sorted(daily_data, key=lambda x: x['date'])
    result = []

    # Start from the position where we have enough data for both calculations
    start_idx = max(return_days, highlow_days)

    for i in range(start_idx, len(sorted_data)):
        current_day = sorted_data[i].copy()

        try:
            # Get the base date for calculations (previous close)
            base_day = sorted_data[i-1]
            base_close = float(base_day['close'])

            # Calculate n-day return (from n days ago to current close)
            if i >= return_days:
                past_day = sorted_data[i - return_days]
                past_close = float(past_day['close'])
                current_close = float(current_day['close'])
                return_pct = ((current_close - past_close) / past_close) * 100
            else:
                continue  # Skip if not enough data for return calculation

            # Calculate high/low over the specified period BEFORE the base day
            # Look back from base day (i-1) for highlow_days
            if highlow_days >= 10000:  # All time high/low
                lookback_start = 0
            else:
                lookback_start = max(0, (i-1) - highlow_days)

            lookback_end = i-1  # Up to but not including current day

            if lookback_end <= lookback_start:
                continue  # Skip if not enough historical data

            # Get high/low values for the lookback period
            period_data = sorted_data[lookback_start:lookback_end + 1]
            period_highs = [float(day['high']) for day in period_data]
            period_lows = [float(day['low']) for day in period_data]

            period_high = max(period_highs)
            period_low = min(period_lows)

            # Calculate distances from previous close to period high/low
            pct_below_high = ((period_high - base_close) / period_high) * 100
            pct_above_low = ((base_close - period_low) / period_low) * 100

            # Add calculated values to result
            current_day.update({
                'return_pct': round(return_pct, 3),
                'pct_below_high': round(pct_below_high, 3),
                'pct_above_low': round(pct_above_low, 3),
                'base_close': base_close,
                'period_high': period_high,
                'period_low': period_low,
                'return_period': return_days,
                'highlow_period': highlow_days
            })

            result.append(current_day)

        except (ValueError, KeyError, TypeError) as e:
            print(f"Warning: Could not calculate metrics for day {i}: {e}")
            continue

    return result

if __name__ == "__main__":
    test_calculations()