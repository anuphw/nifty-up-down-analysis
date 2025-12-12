#!/usr/bin/env python3
"""Plotting functions for market analysis using JavaScript Chart.js."""

import json
from typing import List, Dict

def calculate_daily_returns(data: List[Dict]) -> List[float]:
    """
    Calculate daily returns based on previous day's close.
    Returns % change from previous day close to current day close.
    """
    if len(data) < 2:
        return []

    # Sort by date ascending to ensure correct order
    sorted_data = sorted(data, key=lambda x: x['date'])

    returns = []
    for i in range(1, len(sorted_data)):
        prev_close = float(sorted_data[i-1]['close'])
        curr_close = float(sorted_data[i]['close'])
        daily_return = ((curr_close - prev_close) / prev_close) * 100
        returns.append(daily_return)

    return returns

def create_returns_statistics_summary(data: List[Dict]) -> Dict:
    """Create summary statistics for returns analysis."""
    returns = calculate_daily_returns(data)

    if not returns:
        return {}

    positive_returns = [r for r in returns if r > 0]
    negative_returns = [r for r in returns if r < 0]

    # Calculate standard deviation manually
    mean_return = sum(returns) / len(returns)
    variance = sum((r - mean_return) ** 2 for r in returns) / len(returns)
    std_return = variance ** 0.5

    stats = {
        'total_days': len(returns),
        'positive_days': len(positive_returns),
        'negative_days': len(negative_returns),
        'flat_days': len([r for r in returns if r == 0]),

        'avg_return': round(mean_return, 3),
        'median_return': round(sorted(returns)[len(returns)//2], 3),
        'std_return': round(std_return, 3),

        'max_return': round(max(returns), 2),
        'min_return': round(min(returns), 2),

        'avg_positive_return': round(sum(positive_returns) / len(positive_returns), 3) if positive_returns else 0,
        'avg_negative_return': round(sum(negative_returns) / len(negative_returns), 3) if negative_returns else 0,

        'positive_percentage': round((len(positive_returns) / len(returns)) * 100, 1),

        'volatility_annualized': round(std_return * (252**0.5), 2),  # Assuming 252 trading days
    }

    return stats

def prepare_chart_data(data: List[Dict], index_name: str) -> Dict:
    """
    Prepare data for JavaScript Chart.js plotting.
    Returns dictionary with all chart data and statistics.
    """
    returns = calculate_daily_returns(data)

    if not returns:
        return {'error': 'Not enough data for analysis (need at least 2 days)'}

    # Sort data by date for time series
    sorted_data = sorted(data, key=lambda x: x['date'])
    dates = [d['date'] for d in sorted_data[1:]]  # Skip first date since we need previous close

    # Separate positive and negative returns
    positive_returns = [r for r in returns if r > 0]
    negative_returns = [r for r in returns if r < 0]

    # Create histogram bins
    min_return = min(returns)
    max_return = max(returns)
    bin_width = (max_return - min_return) / 20 if max_return != min_return else 1

    # Create bins
    bins = []
    bin_counts = []
    for i in range(20):
        bin_start = min_return + i * bin_width
        bin_end = min_return + (i + 1) * bin_width
        bin_center = (bin_start + bin_end) / 2
        count = len([r for r in returns if bin_start <= r < bin_end])

        bins.append(round(bin_center, 2))
        bin_counts.append(count)

    # Add the last value to the last bin if it equals max_return
    if returns and max(returns) == max_return:
        bin_counts[-1] += 1

    # Positive/Negative distribution
    pos_bins = []
    pos_counts = []
    neg_bins = []
    neg_counts = []

    if positive_returns:
        pos_min = min(positive_returns)
        pos_max = max(positive_returns)
        pos_width = (pos_max - pos_min) / 15 if pos_max != pos_min else 1

        for i in range(15):
            bin_start = pos_min + i * pos_width
            bin_end = pos_min + (i + 1) * pos_width
            bin_center = (bin_start + bin_end) / 2
            count = len([r for r in positive_returns if bin_start <= r < bin_end])

            if count > 0 or i == 0:  # Include empty bins only at start
                pos_bins.append(round(bin_center, 2))
                pos_counts.append(count)

        # Add last value to last bin if needed
        if positive_returns and max(positive_returns) == pos_max and pos_counts:
            pos_counts[-1] += 1

    if negative_returns:
        neg_min = min(negative_returns)
        neg_max = max(negative_returns)
        neg_width = (neg_max - neg_min) / 15 if neg_max != neg_min else 1

        for i in range(15):
            bin_start = neg_min + i * neg_width
            bin_end = neg_min + (i + 1) * neg_width
            bin_center = (bin_start + bin_end) / 2
            count = len([r for r in negative_returns if bin_start <= r < bin_end])

            if count > 0 or i == 0:  # Include empty bins only at start
                neg_bins.append(round(bin_center, 2))
                neg_counts.append(count)

        # Add last value to last bin if needed
        if negative_returns and max(negative_returns) == neg_max and neg_counts:
            neg_counts[-1] += 1

    # Get statistics
    stats = create_returns_statistics_summary(data)

    return {
        'index_name': index_name,
        'statistics': stats,
        'charts': {
            'all_returns': {
                'labels': bins,
                'data': bin_counts,
                'title': f'All Daily Returns Distribution ({len(returns)} days)'
            },
            'positive_returns': {
                'labels': pos_bins,
                'data': pos_counts,
                'title': f'Positive Returns ({len(positive_returns)} days)'
            },
            'negative_returns': {
                'labels': neg_bins,
                'data': neg_counts,
                'title': f'Negative Returns ({len(negative_returns)} days)'
            },
            'time_series': {
                'labels': dates,
                'data': returns,
                'title': 'Daily Returns Over Time'
            }
        }
    }

# Test function
def test_plotting():
    """Test plotting data preparation."""
    print("Testing plotting data preparation...")

    # Sample data
    sample_data = [
        {'symbol': '^NSEI', 'date': '2025-12-09', 'close': 25800.0},
        {'symbol': '^NSEI', 'date': '2025-12-10', 'close': 25758.0},
        {'symbol': '^NSEI', 'date': '2025-12-11', 'close': 25898.55},
        {'symbol': '^NSEI', 'date': '2025-12-12', 'close': 25970.65},
    ]

    returns = calculate_daily_returns(sample_data)
    print(f"Daily returns: {returns}")

    stats = create_returns_statistics_summary(sample_data)
    print(f"Statistics: {stats}")

    chart_data = prepare_chart_data(sample_data, "Nifty 50")
    print(f"Chart data keys: {chart_data.keys()}")
    if 'charts' in chart_data:
        print(f"Chart types: {list(chart_data['charts'].keys())}")

    print("✅ Plotting data preparation tests completed")

def prepare_52week_analysis_charts(daily_data: List[Dict]) -> Dict:
    """
    Prepare chart data for 52-week high/low analysis.

    Creates scatter plots for:
    1. Daily Return vs % Below 52-Week High
    2. Daily Return vs % Above 52-Week Low

    Returns chart data structure for Chart.js.
    """
    if not daily_data:
        return {'error': 'No data available for 52-week analysis'}

    # Filter out first day (no return data) and days with missing 52-week data
    valid_data = [day for day in daily_data if
                  day.get('daily_return_pct') is not None and
                  day.get('pct_below_52w_high') is not None and
                  day.get('pct_above_52w_low') is not None]

    if len(valid_data) < 5:  # Need minimum data points for meaningful analysis
        return {'error': 'Insufficient data for 52-week analysis (need at least 5 days)'}

    # Prepare data for Chart 1: Daily Return vs % Below 52-Week High
    below_high_data = []
    below_high_colors = []
    for day in valid_data:
        x_val = day['pct_below_52w_high']  # % below 52w high
        y_val = day['daily_return_pct']    # daily return
        below_high_data.append({'x': x_val, 'y': y_val})
        # Color points by return: green for positive, red for negative
        color = 'rgba(16, 185, 129, 0.7)' if y_val >= 0 else 'rgba(239, 68, 68, 0.7)'
        below_high_colors.append(color)

    # Prepare data for Chart 2: Daily Return vs % Above 52-Week Low
    above_low_data = []
    above_low_colors = []
    for day in valid_data:
        x_val = day['pct_above_52w_low']   # % above 52w low
        y_val = day['daily_return_pct']    # daily return
        above_low_data.append({'x': x_val, 'y': y_val})
        # Color points by return: green for positive, red for negative
        color = 'rgba(16, 185, 129, 0.7)' if y_val >= 0 else 'rgba(239, 68, 68, 0.7)'
        above_low_colors.append(color)

    # Calculate some basic statistics
    daily_returns = [day['daily_return_pct'] for day in valid_data]
    below_high_values = [day['pct_below_52w_high'] for day in valid_data]
    above_low_values = [day['pct_above_52w_low'] for day in valid_data]

    # Create correlation analysis (simplified)
    def simple_correlation(x_vals, y_vals):
        n = len(x_vals)
        if n < 2:
            return 0

        x_mean = sum(x_vals) / n
        y_mean = sum(y_vals) / n

        numerator = sum((x_vals[i] - x_mean) * (y_vals[i] - y_mean) for i in range(n))
        x_var = sum((x - x_mean) ** 2 for x in x_vals)
        y_var = sum((y - y_mean) ** 2 for y in y_vals)

        if x_var == 0 or y_var == 0:
            return 0

        return numerator / (x_var * y_var) ** 0.5

    correlation_below_high = simple_correlation(below_high_values, daily_returns)
    correlation_above_low = simple_correlation(above_low_values, daily_returns)

    return {
        'chart_1': {
            'title': 'Daily Return vs % Below 52-Week High',
            'data': below_high_data,
            'colors': below_high_colors,
            'x_label': '% Below 52-Week High',
            'y_label': 'Daily Return (%)',
            'correlation': round(correlation_below_high, 3)
        },
        'chart_2': {
            'title': 'Daily Return vs % Above 52-Week Low',
            'data': above_low_data,
            'colors': above_low_colors,
            'x_label': '% Above 52-Week Low',
            'y_label': 'Daily Return (%)',
            'correlation': round(correlation_above_low, 3)
        },
        'statistics': {
            'total_days': len(valid_data),
            'avg_daily_return': round(sum(daily_returns) / len(daily_returns), 2),
            'avg_pct_below_52w_high': round(sum(below_high_values) / len(below_high_values), 2),
            'avg_pct_above_52w_low': round(sum(above_low_values) / len(above_low_values), 2),
            'max_daily_return': round(max(daily_returns), 2),
            'min_daily_return': round(min(daily_returns), 2),
            'max_pct_below_52w_high': round(max(below_high_values), 2),
            'min_pct_below_52w_high': round(min(below_high_values), 2),
            'max_pct_above_52w_low': round(max(above_low_values), 2),
            'min_pct_above_52w_low': round(min(above_low_values), 2)
        }
    }

def prepare_propensity_analysis_charts(daily_data: List[Dict], return_days: int = 5, highlow_days: int = 252) -> Dict:
    """
    Prepare chart data for propensity analysis with custom return and high/low periods.

    Args:
        daily_data: List of daily data dictionaries
        return_days: Number of days for return calculation (1, 5, 20, 30)
        highlow_days: Number of days for high/low calculation (20, 120, 252, 504, 10000)

    Returns:
        Chart data structure for Chart.js with custom periods.
    """
    if not daily_data:
        return {'error': 'No data available for propensity analysis'}

    # Need to recalculate with custom periods
    from calculations import calculate_custom_propensity_metrics

    try:
        custom_data = calculate_custom_propensity_metrics(daily_data, return_days, highlow_days)

        if not custom_data:
            return {'error': f'No valid data for {return_days}-day returns vs {highlow_days}-day high/low analysis'}

        # Filter valid data points
        valid_data = [day for day in custom_data if
                      day.get('return_pct') is not None and
                      day.get('pct_below_high') is not None and
                      day.get('pct_above_low') is not None]

        if len(valid_data) < 5:
            return {'error': f'Insufficient data for {return_days}-day return vs {highlow_days}-day high/low analysis (need at least 5 days)'}

        # Prepare data for Chart 1: Return vs % Below High
        below_high_data = []
        for day in valid_data:
            x_val = day['pct_below_high']  # % below high
            y_val = day['return_pct']      # n-day return
            below_high_data.append({'x': x_val, 'y': y_val})

        # Prepare data for Chart 2: Return vs % Above Low
        above_low_data = []
        for day in valid_data:
            x_val = day['pct_above_low']   # % above low
            y_val = day['return_pct']      # n-day return
            above_low_data.append({'x': x_val, 'y': y_val})

        # Calculate correlations
        import numpy as np

        below_high_x = [pt['x'] for pt in below_high_data]
        below_high_y = [pt['y'] for pt in below_high_data]
        below_high_corr = round(np.corrcoef(below_high_x, below_high_y)[0, 1], 3)

        above_low_x = [pt['x'] for pt in above_low_data]
        above_low_y = [pt['y'] for pt in above_low_data]
        above_low_corr = round(np.corrcoef(above_low_x, above_low_y)[0, 1], 3)

        # Calculate statistics
        returns = [day['return_pct'] for day in valid_data]
        below_high_values = [day['pct_below_high'] for day in valid_data]
        above_low_values = [day['pct_above_low'] for day in valid_data]

        # Get period labels
        return_label = f"{return_days}-day return" if return_days > 1 else "Daily return"

        if highlow_days == 10000:
            highlow_label = "all-time"
        elif highlow_days == 504:
            highlow_label = "2-year"
        elif highlow_days == 252:
            highlow_label = "52-week"
        elif highlow_days == 120:
            highlow_label = "120-day"
        else:
            highlow_label = f"{highlow_days}-day"

        return {
            'chart_1': {
                'title': f'{return_label.title()} vs % Below {highlow_label.title()} High',
                'data': below_high_data,
                'correlation': below_high_corr,
                'x_label': f'% Below {highlow_label.title()} High',
                'y_label': f'{return_label.title()} (%)'
            },
            'chart_2': {
                'title': f'{return_label.title()} vs % Above {highlow_label.title()} Low',
                'data': above_low_data,
                'correlation': above_low_corr,
                'x_label': f'% Above {highlow_label.title()} Low',
                'y_label': f'{return_label.title()} (%)'
            },
            'statistics': {
                'total_days': len(valid_data),
                'avg_return': round(np.mean(returns), 2),
                'return_period': return_days,
                'highlow_period': highlow_days,
                'avg_pct_below_high': round(np.mean(below_high_values), 2),
                'max_pct_below_high': round(max(below_high_values), 2),
                'min_pct_below_high': round(min(below_high_values), 2),
                'avg_pct_above_low': round(np.mean(above_low_values), 2),
                'max_pct_above_low': round(max(above_low_values), 2),
                'min_pct_above_low': round(min(above_low_values), 2)
            }
        }

    except Exception as e:
        return {'error': f'Could not prepare custom propensity analysis: {str(e)}'}

if __name__ == "__main__":
    test_plotting()