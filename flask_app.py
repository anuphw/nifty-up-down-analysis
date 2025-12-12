#!/usr/bin/env python3
"""Flask version of the Indian Stock Market Analysis application."""

from flask import Flask, render_template, request, jsonify
import os
from data import get_index_data, get_data_status, INDICES, analyze_historical_patterns
from calculations import calculate_performance_metrics, analyze_runs, format_percentage, format_price, get_color_class
from plotting import prepare_chart_data, create_returns_statistics_summary, prepare_52week_analysis_charts

app = Flask(__name__)

# Set template directory
template_dir = os.path.abspath('templates')
app.template_folder = template_dir

@app.route('/')
def home():
    """Main application page."""
    return render_template('index.html')


@app.route('/analyze_historical', methods=['POST'])
def analyze_historical():
    """Handle historical analysis requests."""
    try:
        index_key = request.form.get('hist_index', 'nifty')
        analysis_days = int(request.form.get('analysis_days', 5))
        lookback_years = int(request.form.get('lookback_years', 20))

        if index_key not in INDICES:
            return jsonify({'error': 'Invalid index'}), 400

        symbol = INDICES[index_key]['symbol']
        name = INDICES[index_key]['name']

        # Get historical patterns
        stats = analyze_historical_patterns(symbol, analysis_days, lookback_years)

        if not stats:
            return render_template('results.html',
                                 error="No historical data available for analysis")

        # Get data for chart preparation
        data = get_index_data(symbol, 100)  # Get recent data for charts
        chart_data = {}
        if data:
            chart_data = prepare_chart_data(data, name)

        return render_template('historical_results.html',
                             stats=stats,
                             chart_data=chart_data,
                             index_name=name,
                             analysis_days=analysis_days,
                             lookback_years=lookback_years)

    except Exception as e:
        return render_template('results.html', error=f"Analysis failed: {str(e)}")

@app.route('/analyze_runs', methods=['POST'])
def analyze_runs_route():
    """Handle run analysis requests."""
    try:
        index_key = request.form.get('run_index', 'nifty')
        n_days = int(request.form.get('run_days', 50))

        if index_key not in INDICES:
            return jsonify({'error': 'Invalid index'}), 400

        symbol = INDICES[index_key]['symbol']
        name = INDICES[index_key]['name']

        # Get data and analyze runs
        data = get_index_data(symbol, n_days)
        run_analysis = analyze_runs(data)

        return render_template('run_results.html',
                             run_analysis=run_analysis,
                             index_name=name,
                             n_days=n_days)

    except Exception as e:
        return render_template('results.html', error=f"Run analysis failed: {str(e)}")

@app.route('/analyze_propensity', methods=['POST'])
def analyze_propensity():
    """Handle propensity analysis requests (52-week positioning vs daily returns)."""
    try:
        index_key = request.form.get('prop_index', 'nifty')
        n_days = int(request.form.get('prop_days', 100))
        return_days = int(request.form.get('return_days', 5))
        highlow_days = int(request.form.get('highlow_days', 252))

        # Validate inputs
        if index_key not in INDICES:
            return render_template('results.html', error="Invalid index selected")
        if not (20 <= n_days <= 10000):
            return render_template('results.html', error="Number of days must be between 20 and 10000 for meaningful propensity analysis")
        if return_days not in [1, 5, 20, 30]:
            return render_template('results.html', error="Invalid return period")
        if highlow_days not in [20, 120, 252, 504, 10000]:
            return render_template('results.html', error="Invalid high/low period")

        symbol = INDICES[index_key]['symbol']
        name = INDICES[index_key]['name']

        # Get data (need more data for meaningful analysis)
        raw_data = get_index_data(symbol, n_days, ensure_historical=False)

        if not raw_data:
            return render_template('results.html',
                                 error=f"No data available for {name}. Please try again later.")

        # Calculate performance metrics with custom parameters
        daily_data, summary = calculate_performance_metrics(raw_data)

        # Prepare propensity analysis charts with custom parameters
        propensity_charts = {}
        if len(daily_data) >= max(return_days, highlow_days):  # Need minimum data for meaningful analysis
            try:
                from plotting import prepare_propensity_analysis_charts
                propensity_charts = prepare_propensity_analysis_charts(daily_data, return_days, highlow_days)
            except Exception as e:
                print(f"Warning: Could not prepare propensity charts: {e}")
                propensity_charts = {'error': f'Could not prepare propensity analysis: {str(e)}'}
        else:
            propensity_charts = {'error': f'Need at least {max(return_days, highlow_days)} days of data for meaningful propensity analysis'}

        return render_template('propensity_results.html',
                             index_name=name,
                             n_days=n_days,
                             return_days=return_days,
                             highlow_days=highlow_days,
                             propensity_charts=propensity_charts,
                             summary=summary)

    except Exception as e:
        return render_template('results.html', error=f"Propensity analysis failed: {str(e)}")

@app.route('/refresh', methods=['POST'])
def refresh_data():
    """Refresh today's data for all indices."""
    try:
        from data import refresh_today_data
        results = {}

        for key, config in INDICES.items():
            symbol = config['symbol']
            name = config['name']
            rows_updated = refresh_today_data(symbol)
            results[name] = rows_updated

        return jsonify({
            'success': True,
            'message': 'Data refresh completed',
            'results': results
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Data refresh failed: {str(e)}'
        }), 500

@app.route('/status')
def status():
    """Get data status."""
    status_data = get_data_status()
    return render_template('status.html', status=status_data)

# Template filters
@app.template_filter('format_percentage')
def format_percentage_filter(value, include_sign=True):
    return format_percentage(float(value), include_sign)

@app.template_filter('format_price')
def format_price_filter(value):
    return format_price(float(value))

@app.template_filter('color_class')
def color_class_filter(value):
    return get_color_class(float(value))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)