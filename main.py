#!/usr/bin/env python3
"""FastHTML web application for analyzing Indian stock market indices."""

from fasthtml.common import *
from typing import List, Dict, Optional
import json

from data import INDICES, get_index_data, get_data_status, analyze_historical_patterns
from calculations import calculate_performance_metrics, format_percentage, format_price, get_color_class, analyze_runs
from plotting import prepare_chart_data, create_returns_statistics_summary
from db import init_db

# Initialize database on startup
init_db()

# Clean Bootstrap theme with minimal custom styling
css = """
/* Clean Blog theme base styling */
body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background-color: #f8f9fa;
}

/* Header/Hero section */
.hero-section {
    background: linear-gradient(135deg, #007bff 0%, #0056b3 100%);
    color: white;
    text-align: center;
    padding: 4rem 0;
}

/* Section spacing */
section {
    padding: 4rem 0;
}

/* Table styling for financial data */
.text-success { color: #28a745 !important; }
.text-danger { color: #dc3545 !important; }

/* Minimal spacing utilities */
.mb-6 { margin-bottom: 4rem !important; }
.pb-6 { padding-bottom: 4rem !important; }
.pt-6 { padding-top: 4rem !important; }
"""

# Create FastHTML app
app = FastHTML(
    hdrs=(
        Meta(name="viewport", content="width=device-width, initial-scale=1"),
        Link(href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css", rel="stylesheet"),
        Script(src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"),
        Script(src="https://cdn.jsdelivr.net/npm/chart.js"),
        Script(src="https://cdn.jsdelivr.net/npm/chartjs-plugin-zoom"),
        Style(css)
    )
)

def create_summary_card(title: str, summary: Dict) -> Div:
    """Create a summary card with key metrics."""
    return Div(
        H3(title),
        Div(
            Span("Cumulative Change", cls="metric-label"),
            Span(
                format_percentage(summary.get('cumulative_change_pct', 0)),
                cls=f"metric-value {get_color_class(summary.get('cumulative_change_pct', 0))}"
            ),
            cls="metric"
        ),
        Div(
            Span("Period Range", cls="metric-label"),
            Span(
                format_percentage(summary.get('cumulative_range_pct', 0), False),
                cls="metric-value"
            ),
            cls="metric"
        ),
        Div(
            Span("Best Day", cls="metric-label"),
            Span(
                format_percentage(summary.get('max_single_day_gain', 0)),
                cls=f"metric-value {get_color_class(summary.get('max_single_day_gain', 0))}"
            ),
            cls="metric"
        ),
        Div(
            Span("Worst Day", cls="metric-label"),
            Span(
                format_percentage(summary.get('max_single_day_loss', 0)),
                cls=f"metric-value {get_color_class(summary.get('max_single_day_loss', 0))}"
            ),
            cls="metric"
        ),
        Div(
            Span("Green/Red Days", cls="metric-label"),
            Span(
                f"{summary.get('green_days', 0)}/{summary.get('red_days', 0)}",
                cls="metric-value"
            ),
            cls="metric"
        ),
        Div(
            Span("Price Range", cls="metric-label"),
            Span(
                f"{format_price(summary.get('period_low', 0))} - {format_price(summary.get('period_high', 0))}",
                cls="metric-value neutral"
            ),
            cls="metric"
        ),
        cls="summary-card"
    )

def create_daily_table(daily_data: List[Dict]) -> Div:
    """Create table of daily performance data."""
    headers = [
        Th("Date"),
        Th("Open"),
        Th("High"),
        Th("Low"),
        Th("Close"),
        Th("Daily Change"),
        Th("Daily Range"),
        Th("Volume")
    ]

    rows = []
    for day in daily_data:
        row = Tr(
            Td(day['date']),
            Td(format_price(day['open_price'])),
            Td(format_price(day['high_price'])),
            Td(format_price(day['low_price'])),
            Td(format_price(day['close_price'])),
            Td(
                format_percentage(day['daily_change_pct']),
                cls=get_color_class(day['daily_change_pct'])
            ),
            Td(format_percentage(day['daily_range_pct'], False)),
            Td(f"{day.get('volume', 0):,}" if day.get('volume') else "N/A")
        )
        rows.append(row)

    return Div(
        H3("Daily Performance Details", cls="h4 mb-3"),
        Div(
            Table(
                Thead(Tr(*headers, cls="table-dark")),
                Tbody(*rows),
                cls="table table-striped table-hover"
            ),
            cls="table-responsive"
        ),
        cls="mt-4"
    )

def create_status_panel() -> Div:
    """Create status panel showing data information."""
    status = get_data_status()
    status_items = []

    for key, info in status.items():
        if info['total_records'] > 0:
            status_text = f"{info['name']}: {info['total_records']} records ({info['earliest_date']} to {info['latest_date']})"
        else:
            status_text = f"{info['name']}: No data cached"
        status_items.append(Div(status_text))

    return Div(
        Strong("Database Status:"),
        *status_items,
        cls="status-panel"
    )

@app.get("/")
def home():
    """Main application page."""
    return Html(
        Head(Title("Nifty Analysis - Indian Stock Market Indices")),
        Body(
            # Navigation Header
            Nav(
                Div(
                    A("📊 Nifty Analysis", href="/", cls="navbar-brand fs-4 fw-bold"),
                    Ul(
                        Li(A("🏠 Home", href="/", cls="nav-link"), cls="nav-item"),
                        Li(A("📊 Data Status", href="#status", cls="nav-link"), cls="nav-item"),
                        cls="navbar-nav ms-auto"
                    ),
                    cls="container-fluid"
                ),
                cls="navbar navbar-expand-lg navbar-light bg-light shadow-sm"
            ),

            # Hero Section
            Div(
                Div(
                    H1("📊 Indian Stock Market Analysis", cls="display-4 fw-bold mb-4"),
                    P("Advanced pattern analysis for Nifty 50, Bank Nifty, and Sensex with intelligent data caching", cls="lead mb-0"),
                    cls="container text-center"
                ),
                cls="hero-section"
            ),

            # Features Overview
            Section(
                Div(
                    H2("📈 Market Indices", cls="text-center mb-5"),
                    Div(
                        Div(
                            Div(
                                Div(
                                    Div("📊", cls="display-3 text-primary mb-3"),
                                    H4("Nifty 50", cls="card-title"),
                                    P("India's leading stock market index representing the top 50 companies", cls="card-text"),
                                    cls="card-body text-center"
                                ),
                                cls="card h-100 shadow-sm"
                            ),
                            cls="col-md-4 mb-4"
                        ),
                        Div(
                            Div(
                                Div(
                                    Div("🏦", cls="display-3 text-success mb-3"),
                                    H4("Bank Nifty", cls="card-title"),
                                    P("Banking sector index tracking the most liquid banking stocks", cls="card-text"),
                                    cls="card-body text-center"
                                ),
                                cls="card h-100 shadow-sm"
                            ),
                            cls="col-md-4 mb-4"
                        ),
                        Div(
                            Div(
                                Div(
                                    Div("💎", cls="display-3 text-warning mb-3"),
                                    H4("Sensex", cls="card-title"),
                                    P("BSE's flagship index representing 30 well-established companies", cls="card-text"),
                                    cls="card-body text-center"
                                ),
                                cls="card h-100 shadow-sm"
                            ),
                            cls="col-md-4 mb-4"
                        ),
                        cls="row"
                    ),
                    cls="container"
                )
            ),

            # Historical Analysis Section
            Section(
                Div(
                    H2("🔍 Historical Pattern Analysis", cls="text-center mb-4"),
                    P("Discover market patterns and trends over multiple years. Analyze how indices behave across different time periods and market conditions.", cls="text-center text-muted mb-5"),
                    Div(
                        Div(
                            Form(
                                Div(
                                    Label("Select Index:", For="hist_index", cls="form-label"),
                                Select(
                                    Option("Nifty 50", value="nifty"),
                                    Option("Bank Nifty", value="banknifty"),
                                    Option("Sensex", value="sensex"),
                                    name="hist_index",
                                    id="hist_index",
                                    cls="form-select"
                                ),
                                cls="mb-3"
                            ),
                            Div(
                                Label("Analysis Period (trading days per pattern):", cls="form-label"),
                                Div(
                                    Div(
                                        Input(type="radio", name="analysis_days", value="1", id="days1", cls="form-check-input"),
                                        Label("1 day", For="days1", cls="form-check-label"),
                                        cls="form-check form-check-inline"
                                    ),
                                    Div(
                                        Input(type="radio", name="analysis_days", value="5", id="days5", checked=True, cls="form-check-input"),
                                        Label("5 days (~1 week)", For="days5", cls="form-check-label"),
                                        cls="form-check form-check-inline"
                                    ),
                                    Div(
                                        Input(type="radio", name="analysis_days", value="10", id="days10", cls="form-check-input"),
                                        Label("10 days (~2 weeks)", For="days10", cls="form-check-label"),
                                        cls="form-check form-check-inline"
                                    ),
                                    Div(
                                        Input(type="radio", name="analysis_days", value="20", id="days20", cls="form-check-input"),
                                        Label("20 days (~1 month)", For="days20", cls="form-check-label"),
                                        cls="form-check form-check-inline"
                                    ),
                                    cls="d-flex flex-wrap gap-3"
                                ),
                                cls="mb-3"
                            ),
                            Div(
                                Label("Lookback Period (years):", For="lookback_years", cls="form-label"),
                                Select(
                                    Option("1 year", value="1"),
                                    Option("5 years", value="5"),
                                    Option("10 years", value="10"),
                                    Option("20 years", value="20"),
                                    Option("Max available", value="25"),
                                    name="lookback_years",
                                    id="lookback_years",
                                    cls="form-select"
                                ),
                                cls="mb-4"
                            ),
                            Button("🔍 Analyze Historical", type="submit", cls="btn btn-primary btn-lg w-100"),
                            action="/analyze_historical",
                            method="post"
                        ),
                        cls="col-md-8 col-lg-6 mx-auto"
                    ),
                    cls="row justify-content-center"
                ),
                cls="container"
            ),

            # Run Analysis Section
            Div(
                Div(
                    H2("🔄 Run Analysis", cls="text-center mb-5"),
                    P("Analyze consecutive positive and negative days (runs) with detailed breakdowns", cls="text-center text-muted mb-5"),
                    Div(
                        Div(
                            Form(
                                Div(
                                    Label("Select Index:", For="run_index", cls="form-label"),
                                    Select(
                                        Option("Nifty 50", value="nifty", selected="true"),
                                        Option("Bank Nifty", value="banknifty"),
                                        Option("Sensex", value="sensex"),
                                        name="run_index",
                                        id="run_index",
                                        cls="form-select"
                                    ),
                                    cls="mb-3"
                                ),
                                Div(
                                    Label("Analysis Period:", For="run_days", cls="form-label"),
                                    Div(
                                        *[Input(type="radio", name="run_days", value=str(days), id=f"run_days_{days}",
                                               cls="btn-check", checked="true" if days == 50 else None) for days in [20, 50, 100, 200, 500]] +
                                        [Label(f"{days} days", For=f"run_days_{days}", cls="btn btn-outline-primary") for days in [20, 50, 100, 200, 500]],
                                        cls="d-flex flex-wrap gap-2"
                                    ),
                                    cls="mb-4"
                                ),
                                Button("🔄 Analyze Runs", type="submit", cls="btn btn-success btn-lg"),
                                action="/analyze_runs",
                                method="post"
                            ),
                            cls="col-lg-8 mx-auto"
                        ),
                        cls="row"
                    ),
                    cls="container"
                ),
                cls="py-5"
            ),

            # Results Section
            Div(id="results", cls="container-fluid"),

            # Footer with Status
            Footer(
                Div(
                    Div(id="status"),
                    create_status_panel(),
                    cls="container text-center py-4"
                ),
                cls="bg-dark text-light mt-5"
            )
        )
    )

def create_returns_statistics_display(stats: Dict) -> Div:
    """Create display for daily returns statistics."""
    if not stats:
        return Div()

    return Div(
        H4("📊 Daily Returns Statistics"),
        Div(
            Div(
                Div(stats.get('total_days', 0), cls="returns-stat-value"),
                Div("Total Days", cls="stat-label"),
                cls="returns-stat"
            ),
            Div(
                Div(f"{stats.get('positive_percentage', 0)}%", cls="returns-stat-value positive"),
                Div("Positive Days", cls="stat-label"),
                cls="returns-stat"
            ),
            Div(
                Div(f"{stats.get('avg_return', 0)}%", cls=f"returns-stat-value {get_color_class(stats.get('avg_return', 0))}"),
                Div("Avg Return", cls="stat-label"),
                cls="returns-stat"
            ),
            Div(
                Div(f"{stats.get('volatility_annualized', 0)}%", cls="returns-stat-value"),
                Div("Volatility (Annual)", cls="stat-label"),
                cls="returns-stat"
            ),
            Div(
                Div(f"{stats.get('max_return', 0)}%", cls="returns-stat-value positive"),
                Div("Best Day", cls="stat-label"),
                cls="returns-stat"
            ),
            Div(
                Div(f"{stats.get('min_return', 0)}%", cls="returns-stat-value negative"),
                Div("Worst Day", cls="stat-label"),
                cls="returns-stat"
            ),
            cls="returns-stats-grid"
        )
    )

def create_best_worst_periods_table(stats: Dict, analysis_days: int) -> Div:
    """Create tables showing best and worst performing periods."""
    if not stats or 'best_periods' not in stats:
        return Div()

    best_periods = stats.get('best_periods', [])
    worst_periods = stats.get('worst_periods', [])

    best_table = Table(
        Thead(
            Tr(
                Th("Rank"),
                Th("Start Date"),
                Th("End Date"),
                Th("Return"),
                Th("Price Range")
            )
        ),
        Tbody(
            *[Tr(
                Td(str(i + 1)),
                Td(period['start_date']),
                Td(period['end_date']),
                Td(
                    format_percentage(period['period_change_pct']),
                    cls="positive"
                ),
                Td(f"{format_price(period['start_price'])} → {format_price(period['end_price'])}")
            ) for i, period in enumerate(best_periods)]
        )
    )

    worst_table = Table(
        Thead(
            Tr(
                Th("Rank"),
                Th("Start Date"),
                Th("End Date"),
                Th("Return"),
                Th("Price Range")
            )
        ),
        Tbody(
            *[Tr(
                Td(str(i + 1)),
                Td(period['start_date']),
                Td(period['end_date']),
                Td(
                    format_percentage(period['period_change_pct']),
                    cls="negative"
                ),
                Td(f"{format_price(period['start_price'])} → {format_price(period['end_price'])}")
            ) for i, period in enumerate(worst_periods)]
        )
    )

    return Div(
        Div(
            Div(
                H4(f"🔥 Top 5 Best {analysis_days}-Day Periods"),
                best_table,
                cls="table-container"
            ),
            Div(
                H4(f"💥 Top 5 Worst {analysis_days}-Day Periods"),
                worst_table,
                cls="table-container"
            ),
            cls="summary-cards"
        )
    )

def create_historical_charts_display(stats: Dict, index_name: str) -> Div:
    """Create comprehensive Chart.js displays for historical analysis."""
    if not stats or 'chart_data' not in stats:
        return Div()

    chart_data = stats['chart_data']
    all_changes = chart_data.get('all_changes', [])
    change_dates = chart_data.get('change_dates', [])
    histogram = chart_data.get('returns_histogram', {})

    if not all_changes:
        return Div("No data available for charts.", cls="error")

    # Create unique IDs for charts
    histogram_id = "historicalHistogram"
    timeline_id = "historicalTimeline"
    boxplot_id = "historicalBoxplot"

    # Separate positive and negative changes for color coding
    positive_changes = [c for c in all_changes if c > 0]
    negative_changes = [c for c in all_changes if c < 0]

    script_content = f"""
    setTimeout(function() {{
        if (typeof Chart === 'undefined') {{
            console.error('Chart.js not loaded');
            return;
        }}

        const commonOptions = {{
            responsive: true,
            maintainAspectRatio: false,
            plugins: {{
                legend: {{
                    display: true,
                    labels: {{
                        color: '#f8f9fa',
                        font: {{ family: 'SF Mono, Monaco, Inconsolata, Fira Code, monospace' }}
                    }}
                }},
                tooltip: {{
                    backgroundColor: 'rgba(26, 26, 36, 0.95)',
                    titleColor: '#f8f9fa',
                    bodyColor: '#f8f9fa',
                    borderColor: '#3b82f6',
                    borderWidth: 1,
                    cornerRadius: 8
                }}
            }},
            scales: {{
                x: {{
                    grid: {{ color: 'rgba(75, 85, 99, 0.3)' }},
                    ticks: {{ color: '#9ca3af', maxTicksLimit: 10 }}
                }},
                y: {{
                    grid: {{ color: 'rgba(75, 85, 99, 0.3)' }},
                    ticks: {{ color: '#9ca3af' }}
                }}
            }}
        }};

        // Returns Distribution Histogram
        try {{
            const histCtx = document.getElementById('{histogram_id}');
            if (histCtx) {{
                const histogramData = {json.dumps(histogram.get('counts', []))};
                const binCenters = {json.dumps(histogram.get('bin_centers', []))};

                new Chart(histCtx, {{
                    type: 'bar',
                    data: {{
                        labels: binCenters,
                        datasets: [{{
                            label: 'Frequency',
                            data: histogramData,
                            backgroundColor: binCenters.map(val => val >= 0 ? 'rgba(16, 185, 129, 0.7)' : 'rgba(239, 68, 68, 0.7)'),
                            borderColor: binCenters.map(val => val >= 0 ? 'rgba(16, 185, 129, 1)' : 'rgba(239, 68, 68, 1)'),
                            borderWidth: 1,
                            borderRadius: 4
                        }}]
                    }},
                    options: {{
                        ...commonOptions,
                        plugins: {{
                            ...commonOptions.plugins,
                            title: {{
                                display: true,
                                text: 'Returns Distribution ({stats.get("total_periods", 0)} periods)',
                                color: '#f8f9fa',
                                font: {{ size: 16, weight: 'bold' }}
                            }}
                        }},
                        scales: {{
                            x: {{
                                ...commonOptions.scales.x,
                                title: {{
                                    display: true,
                                    text: 'Return (%)',
                                    color: '#9ca3af'
                                }}
                            }},
                            y: {{
                                ...commonOptions.scales.y,
                                title: {{
                                    display: true,
                                    text: 'Frequency',
                                    color: '#9ca3af'
                                }}
                            }}
                        }}
                    }}
                }});
                console.log('Histogram chart created');
            }}
        }} catch(e) {{
            console.error('Error creating histogram:', e);
        }}

        // Returns Over Time (Sample of data for performance)
        try {{
            const timeCtx = document.getElementById('{timeline_id}');
            if (timeCtx) {{
                const allChanges = {json.dumps(all_changes[:1000])};  // Limit for performance
                const sampleDates = {json.dumps(change_dates[:1000])};

                new Chart(timeCtx, {{
                    type: 'line',
                    data: {{
                        labels: sampleDates,
                        datasets: [{{
                            label: 'Returns (%)',
                            data: allChanges,
                            borderColor: '#3b82f6',
                            backgroundColor: 'rgba(59, 130, 246, 0.1)',
                            pointBackgroundColor: allChanges.map(val => val >= 0 ? '#10b981' : '#ef4444'),
                            pointBorderColor: allChanges.map(val => val >= 0 ? '#10b981' : '#ef4444'),
                            pointRadius: 2,
                            pointHoverRadius: 4,
                            borderWidth: 1.5,
                            fill: false,
                            tension: 0.1
                        }}]
                    }},
                    options: {{
                        ...commonOptions,
                        plugins: {{
                            ...commonOptions.plugins,
                            title: {{
                                display: true,
                                text: 'Returns Timeline (Sample of {min(len(all_changes), 1000)} periods)',
                                color: '#f8f9fa',
                                font: {{ size: 16, weight: 'bold' }}
                            }}
                        }},
                        scales: {{
                            x: {{
                                ...commonOptions.scales.x,
                                title: {{
                                    display: true,
                                    text: 'Date',
                                    color: '#9ca3af'
                                }}
                            }},
                            y: {{
                                ...commonOptions.scales.y,
                                title: {{
                                    display: true,
                                    text: 'Return (%)',
                                    color: '#9ca3af'
                                }}
                            }}
                        }},
                        elements: {{
                            point: {{
                                radius: 1
                            }}
                        }}
                    }}
                }});
                console.log('Timeline chart created');
            }}
        }} catch(e) {{
            console.error('Error creating timeline:', e);
        }}

        // Statistical Summary Visualization
        try {{
            const boxCtx = document.getElementById('{boxplot_id}');
            if (boxCtx) {{
                const positiveCount = {len(positive_changes)};
                const negativeCount = {len(negative_changes)};
                const totalCount = {len(all_changes)};

                new Chart(boxCtx, {{
                    type: 'doughnut',
                    data: {{
                        labels: ['Positive Periods', 'Negative Periods'],
                        datasets: [{{
                            data: [positiveCount, negativeCount],
                            backgroundColor: ['#10b981', '#ef4444'],
                            borderColor: ['#059669', '#dc2626'],
                            borderWidth: 2,
                            hoverBackgroundColor: ['#34d399', '#f87171'],
                            hoverBorderWidth: 3
                        }}]
                    }},
                    options: {{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {{
                            legend: {{
                                position: 'bottom',
                                labels: {{
                                    color: '#f8f9fa',
                                    font: {{ family: 'SF Mono, Monaco, Inconsolata, Fira Code, monospace' }}
                                }}
                            }},
                            title: {{
                                display: true,
                                text: 'Win Rate Analysis',
                                color: '#f8f9fa',
                                font: {{ size: 16, weight: 'bold' }}
                            }},
                            tooltip: {{
                                backgroundColor: 'rgba(26, 26, 36, 0.95)',
                                titleColor: '#f8f9fa',
                                bodyColor: '#f8f9fa',
                                borderColor: '#3b82f6',
                                borderWidth: 1,
                                callbacks: {{
                                    label: function(context) {{
                                        const percentage = ((context.parsed / totalCount) * 100).toFixed(1);
                                        return context.label + ': ' + context.parsed + ' (' + percentage + '%)';
                                    }}
                                }}
                            }}
                        }}
                    }}
                }});
                console.log('Win rate chart created');
            }}
        }} catch(e) {{
            console.error('Error creating win rate chart:', e);
        }}

    }}, 1500);
    """

    return Div(
        H3("📊 Historical Analysis Visualizations", style="text-align: center; margin-bottom: 30px; color: var(--accent);"),
        Div(
            Div(
                H4("Returns Distribution", style="text-align: center; color: var(--text-primary); margin-bottom: 15px;"),
                Canvas(id=histogram_id, style="max-height: 400px;"),
                cls="chart-box"
            ),
            Div(
                H4("Returns Over Time", style="text-align: center; color: var(--text-primary); margin-bottom: 15px;"),
                Canvas(id=timeline_id, style="max-height: 400px;"),
                cls="chart-box"
            ),
            Div(
                H4("Win Rate Breakdown", style="text-align: center; color: var(--text-primary); margin-bottom: 15px;"),
                Canvas(id=boxplot_id, style="max-height: 400px;"),
                cls="chart-box"
            ),
            cls="charts-container"
        ),
        Script(script_content)
    )

def create_charts_display(chart_data: Dict) -> Div:
    """Create Chart.js displays for returns analysis."""
    if 'error' in chart_data:
        return Div(chart_data['error'], cls="error")

    charts = chart_data.get('charts', {})
    chart_id_counter = 0

    # Create unique IDs for each chart
    all_returns_id = f"allReturnsChart_{chart_id_counter}"
    chart_id_counter += 1
    positive_id = f"positiveChart_{chart_id_counter}"
    chart_id_counter += 1
    negative_id = f"negativeChart_{chart_id_counter}"
    chart_id_counter += 1
    time_series_id = f"timeSeriesChart_{chart_id_counter}"

    # Prepare JavaScript data
    all_returns_data = charts.get('all_returns', {})
    positive_data = charts.get('positive_returns', {})
    negative_data = charts.get('negative_returns', {})
    time_series_data = charts.get('time_series', {})

    script_content = f"""
    // Wait for Chart.js to load before creating charts
    setTimeout(function() {{
        if (typeof Chart === 'undefined') {{
            console.error('Chart.js not loaded');
            return;
        }}

        const chartOptions = {{
            responsive: true,
            maintainAspectRatio: false,
            plugins: {{
                legend: {{ display: false }},
                tooltip: {{
                    backgroundColor: 'rgba(13, 17, 23, 0.9)',
                    titleColor: '#f0f6fc',
                    bodyColor: '#f0f6fc',
                    borderColor: '#30363d',
                    borderWidth: 1
                }}
            }},
            scales: {{
                x: {{
                    grid: {{ color: 'rgba(128, 128, 128, 0.2)' }},
                    ticks: {{ color: '#7d8590' }}
                }},
                y: {{
                    grid: {{ color: 'rgba(128, 128, 128, 0.2)' }},
                    ticks: {{ color: '#7d8590' }}
                }}
            }}
        }};

        // All Returns Chart
        try {{
            const allCtx = document.getElementById('{all_returns_id}');
            if (allCtx) {{
                new Chart(allCtx, {{
                    type: 'bar',
                    data: {{
                        labels: {json.dumps(all_returns_data.get('labels', []))},
                        datasets: [{{
                            data: {json.dumps(all_returns_data.get('data', []))},
                            backgroundColor: 'rgba(88, 166, 255, 0.7)',
                            borderColor: 'rgba(88, 166, 255, 1)',
                            borderWidth: 1
                        }}]
                    }},
                    options: chartOptions
                }});
                console.log('All returns chart created');
            }}
        }} catch(e) {{
            console.error('Error creating all returns chart:', e);
        }}

        // Positive Returns Chart
        const posCtx = document.getElementById('{positive_id}');
        if (posCtx && {json.dumps(positive_data.get('data', []))}.length > 0) {{
            new Chart(posCtx, {{
                type: 'bar',
                data: {{
                    labels: {json.dumps(positive_data.get('labels', []))},
                    datasets: [{{
                        data: {json.dumps(positive_data.get('data', []))},
                        backgroundColor: 'rgba(86, 211, 100, 0.7)',
                        borderColor: 'rgba(86, 211, 100, 1)',
                        borderWidth: 1
                    }}]
                }},
                options: chartOptions
            }});
        }}

        // Negative Returns Chart
        const negCtx = document.getElementById('{negative_id}');
        if (negCtx && {json.dumps(negative_data.get('data', []))}.length > 0) {{
            new Chart(negCtx, {{
                type: 'bar',
                data: {{
                    labels: {json.dumps(negative_data.get('labels', []))},
                    datasets: [{{
                        data: {json.dumps(negative_data.get('data', []))},
                        backgroundColor: 'rgba(248, 81, 73, 0.7)',
                        borderColor: 'rgba(248, 81, 73, 1)',
                        borderWidth: 1
                    }}]
                }},
                options: chartOptions
            }});
        }}

        // Time Series Chart
        const timeCtx = document.getElementById('{time_series_id}');
        if (timeCtx) {{
            const timeSeriesData = {json.dumps(time_series_data.get('data', []))};
            const backgroundColors = timeSeriesData.map(val => val >= 0 ? 'rgba(86, 211, 100, 0.7)' : 'rgba(248, 81, 73, 0.7)');

            const timelineChart = new Chart(timeCtx, {{
                type: 'scatter',
                data: {{
                    labels: {json.dumps(time_series_data.get('labels', []))},
                    datasets: [{{
                        data: timeSeriesData,
                        backgroundColor: backgroundColors,
                        borderColor: backgroundColors,
                        pointRadius: 4
                    }}]
                }},
                options: {{
                    ...chartOptions,
                    interaction: {{
                        intersect: false,
                        mode: 'index'
                    }},
                    plugins: {{
                        ...chartOptions.plugins,
                        zoom: {{
                            pan: {{
                                enabled: true,
                                mode: 'x',
                                modifierKey: 'shift'
                            }},
                            zoom: {{
                                wheel: {{
                                    enabled: true,
                                    modifierKey: 'shift'
                                }},
                                pinch: {{
                                    enabled: true
                                }},
                                mode: 'x',
                                onZoomComplete: function({{chart}}) {{
                                    // Optional: Add any custom behavior after zoom
                                }}
                            }}
                        }},
                        annotation: {{
                            annotations: {{
                                line1: {{
                                    type: 'line',
                                    yMin: 0,
                                    yMax: 0,
                                    borderColor: 'rgba(128, 128, 128, 0.5)',
                                    borderWidth: 1,
                                    borderDash: [5, 5]
                                }}
                            }}
                        }}
                    }},
                    scales: {{
                        ...chartOptions.scales,
                        x: {{
                            ...chartOptions.scales?.x,
                            type: 'category',
                            title: {{
                                display: true,
                                text: 'Date (Shift+Scroll to zoom, Shift+Drag to pan)'
                            }}
                        }}
                    }}
                }}
            }});

            // Add reset zoom button functionality
            const resetBtn = document.getElementById('{time_series_id}_reset');
            if (resetBtn && timelineChart) {{
                resetBtn.addEventListener('click', function() {{
                    timelineChart.resetZoom();
                }});
            }}
        }}
    }}, 1000); // Wait 1 second for Chart.js to load
    """

    return Div(
        Div(
            Div(
                H4(all_returns_data.get('title', 'All Returns Distribution')),
                Canvas(id=all_returns_id, cls="chart-canvas"),
                cls="chart-box"
            ),
            Div(
                H4(positive_data.get('title', 'Positive Returns')),
                Canvas(id=positive_id, cls="chart-canvas"),
                cls="chart-box"
            ) if positive_data.get('data') else Div(),
            Div(
                H4(negative_data.get('title', 'Negative Returns')),
                Canvas(id=negative_id, cls="chart-canvas"),
                cls="chart-box"
            ) if negative_data.get('data') else Div(),
            Div(
                Div(
                    H4(time_series_data.get('title', 'Returns Over Time')),
                    Button("🔍 Reset Zoom", id=f"{time_series_id}_reset", cls="reset-zoom-btn",
                           style="float: right; padding: 5px 10px; background: var(--accent); color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 12px;"),
                    style="overflow: hidden; margin-bottom: 10px;"
                ),
                Canvas(id=time_series_id, cls="chart-canvas"),
                cls="chart-box"
            ),
            cls="charts-container"
        ),
        Script(script_content)
    )

def create_historical_stats_display(stats: Dict, index_name: str) -> Div:
    """Create display for historical analysis statistics."""
    if not stats:
        return Div("No historical data available for analysis.", cls="error")

    dist = stats.get('changes_distribution', {})

    return Div(
        H3(f"📊 {index_name} Historical Analysis"),
        P(f"Analysis of {stats.get('analysis_days')} day periods over {stats.get('lookback_years')} years"),
        P(f"Data range: {stats.get('date_range_start')} to {stats.get('date_range_end')} ({stats.get('total_periods')} periods analyzed)"),

        Div(
            Div(
                Div(
                    stats.get('avg_change_pct', 0),
                    cls=f"stat-value {get_color_class(stats.get('avg_change_pct', 0))}"
                ),
                Div("Average Change (%)", cls="stat-label"),
                cls="stat-box"
            ),
            Div(
                Div(
                    stats.get('max_gain_pct', 0),
                    cls="stat-value positive"
                ),
                Div("Best Period (%)", cls="stat-label"),
                cls="stat-box"
            ),
            Div(
                Div(
                    stats.get('max_loss_pct', 0),
                    cls="stat-value negative"
                ),
                Div("Worst Period (%)", cls="stat-label"),
                cls="stat-box"
            ),
            Div(
                Div(
                    stats.get('positive_percentage', 0),
                    cls="stat-value"
                ),
                Div("Positive Periods (%)", cls="stat-label"),
                cls="stat-box"
            ),
            Div(
                Div(
                    stats.get('avg_range_pct', 0),
                    cls="stat-value"
                ),
                Div("Average Range (%)", cls="stat-label"),
                cls="stat-box"
            ),
            Div(
                Div(
                    stats.get('median_change_pct', 0),
                    cls=f"stat-value {get_color_class(stats.get('median_change_pct', 0))}"
                ),
                Div("Median Change (%)", cls="stat-label"),
                cls="stat-box"
            ),
            cls="historical-stats"
        ),

        Div(
            H4("Distribution of Returns"),
            Div(
                Div(
                    Div(dist.get('very_negative', 0), cls="distribution-count negative"),
                    Div("Very Negative", cls="distribution-label"),
                    Div("(< -5%)", cls="distribution-label"),
                    cls="distribution-item"
                ),
                Div(
                    Div(dist.get('negative', 0), cls="distribution-count negative"),
                    Div("Negative", cls="distribution-label"),
                    Div("(-5% to 0%)", cls="distribution-label"),
                    cls="distribution-item"
                ),
                Div(
                    Div(dist.get('neutral', 0), cls="distribution-count"),
                    Div("Neutral", cls="distribution-label"),
                    Div("(-0.5% to 0.5%)", cls="distribution-label"),
                    cls="distribution-item"
                ),
                Div(
                    Div(dist.get('positive', 0), cls="distribution-count positive"),
                    Div("Positive", cls="distribution-label"),
                    Div("(0% to 5%)", cls="distribution-label"),
                    cls="distribution-item"
                ),
                Div(
                    Div(dist.get('very_positive', 0), cls="distribution-count positive"),
                    Div("Very Positive", cls="distribution-label"),
                    Div("(> 5%)", cls="distribution-label"),
                    cls="distribution-item"
                ),
                cls="distribution"
            )
        ),

        Div(
            H4("Key Insights"),
            Ul(
                Li(f"In {stats.get('positive_periods', 0)} out of {stats.get('total_periods', 0)} periods ({stats.get('positive_percentage', 0)}%), the index was positive"),
                Li(f"Average positive move: {format_percentage(stats.get('avg_positive_change', 0))} ({stats.get('positive_periods', 0)} / {stats.get('total_periods', 0)} days)"),
                Li(f"Average negative move: {format_percentage(stats.get('avg_negative_change', 0))} ({stats.get('negative_periods', 0)} / {stats.get('total_periods', 0)} days)"),
                Li(f"Range of volatility: {stats.get('min_range_pct', 0)}% to {stats.get('max_range_pct', 0)}%")
            )
        ),

        cls="table-container"
    )

@app.post("/analyze")
def analyze(index: str, n_days: int):
    """Analyze selected index for specified number of days."""
    try:
        # Validate inputs
        if index not in INDICES:
            return Div("❌ Invalid index selected", cls="error")

        if not (1 <= n_days <= 100):
            return Div("❌ Number of days must be between 1 and 100", cls="error")

        # Get data
        symbol = INDICES[index]["symbol"]
        index_name = INDICES[index]["name"]

        print(f"Fetching {index_name} data for {n_days} days...")
        raw_data = get_index_data(symbol, n_days, ensure_historical=False)  # Don't auto-fetch historical data

        if not raw_data:
            return Div(
                f"❌ No data available for {index_name}. Please try again later.",
                cls="error"
            )

        # Calculate metrics
        daily_data, summary = calculate_performance_metrics(raw_data)

        # Prepare chart data for returns analysis
        chart_data = prepare_chart_data(raw_data, index_name)
        returns_stats = chart_data.get('statistics', {})

        # Create response
        return Div(
            Div(
                Div(
                    H2(f"📈 {index_name} Recent Analysis ({n_days} days)"),
                    A("🏠 Back to Home", href="/", cls="nav-button home-button", style="float: right;"),
                    style="margin-bottom: 20px; overflow: hidden;"
                ),
                Div(
                    create_summary_card(f"{index_name} Summary", summary),
                    cls="summary-cards"
                ),
                create_daily_table(daily_data),
                create_returns_statistics_display(returns_stats),
                create_charts_display(chart_data),
                cls="results"
            ),
            id="results"
        )

    except Exception as e:
        print(f"Error in analyze: {e}")
        return Div(
            f"❌ Error analyzing data: {str(e)}",
            cls="error"
        )

@app.post("/analyze_historical")
def analyze_historical(hist_index: str, analysis_days: int, lookback_years: int):
    """Analyze historical patterns for selected index."""
    try:
        # Validate inputs
        if hist_index not in INDICES:
            return Div("❌ Invalid index selected", cls="error")

        if not (1 <= analysis_days <= 30):
            return Div("❌ Analysis period must be between 1 and 30 days", cls="error")

        if not (1 <= lookback_years <= 25):
            return Div("❌ Lookback period must be between 1 and 25 years", cls="error")

        # Get data
        symbol = INDICES[hist_index]["symbol"]
        index_name = INDICES[hist_index]["name"]

        print(f"Analyzing {index_name} {analysis_days}-day patterns over {lookback_years} years...")
        print("Note: This analysis requires historical data. Run 'uv run pull-data' if this is the first time.")

        # Perform historical analysis
        stats = analyze_historical_patterns(symbol, analysis_days, lookback_years)

        if not stats:
            return Div(
                f"❌ No historical data available for {index_name}. Please run 'uv run pull-data' first.",
                cls="error"
            )

        # Create response
        return Div(
            Div(
                Div(
                    H2(f"🔍 {index_name} Historical Analysis ({analysis_days}-day periods over {lookback_years} years)"),
                    A("🏠 Back to Home", href="/", cls="nav-button home-button", style="float: right;"),
                    style="margin-bottom: 20px; overflow: hidden;"
                ),
                create_historical_stats_display(stats, index_name),
                create_historical_charts_display(stats, index_name),
                create_best_worst_periods_table(stats, analysis_days),
                cls="results"
            ),
            id="results"
        )

    except Exception as e:
        print(f"Error in analyze_historical: {e}")
        return Div(
            f"❌ Error analyzing historical data: {str(e)}",
            cls="error"
        )

def create_runs_table(runs: List[Dict], title: str, sort_column: str) -> Div:
    """Create a Bootstrap table for displaying runs data."""
    if not runs:
        return Div(f"No {title.lower()} found", cls="text-muted")

    # Take top 20 runs to avoid overwhelming the display
    top_runs = runs[:20]

    return Div(
        H4(f"{title} (Top 20)", cls="mb-3"),
        Div(
            Table(
                Thead(
                    Tr(
                        Th("Run Length", scope="col", cls="text-center"),
                        Th("% Move", scope="col", cls="text-center"),
                        Th("Start Date", scope="col"),
                        Th("End Date", scope="col"),
                        Th("Start Close", scope="col", cls="text-end"),
                        Th("End Close", scope="col", cls="text-end"),
                        cls="table-dark"
                    )
                ),
                Tbody(
                    *[Tr(
                        Td(str(run['run_length']), cls="text-center fw-bold"),
                        Td(
                            f"{run['percentage_move']:+.2f}%",
                            cls=f"text-center fw-bold {'text-success' if run['percentage_move'] > 0 else 'text-danger'}"
                        ),
                        Td(run['start_date']),
                        Td(run['end_date']),
                        Td(f"{run['start_close']:,.2f}", cls="text-end font-monospace"),
                        Td(f"{run['end_close']:,.2f}", cls="text-end font-monospace")
                    ) for run in top_runs]
                ),
                cls="table table-striped table-hover"
            ),
            cls="table-responsive"
        ),
        cls="mb-5"
    )

def create_runs_analysis_display(runs_data: Dict, index_name: str, n_days: int) -> Div:
    """Create the complete runs analysis display with all 4 tables."""
    summary = runs_data.get('summary', {})

    return Div(
        Div(
            H2(f"🔄 {index_name} Run Analysis ({n_days} days)", cls="text-center mb-4"),
            A("🏠 Back to Home", href="/", cls="btn btn-outline-primary mb-4"),

            # Summary Stats
            Div(
                H3("📊 Run Analysis Summary", cls="mb-4"),
                Div(
                    Div(
                        Div(
                            H5(str(summary.get('total_positive_runs', 0)), cls="card-title text-success"),
                            P("Total Positive Runs", cls="card-text text-muted"),
                            cls="card-body text-center"
                        ),
                        cls="card bg-light"
                    ),
                    Div(
                        Div(
                            H5(str(summary.get('total_negative_runs', 0)), cls="card-title text-danger"),
                            P("Total Negative Runs", cls="card-text text-muted"),
                            cls="card-body text-center"
                        ),
                        cls="card bg-light"
                    ),
                    Div(
                        Div(
                            H5(f"{summary.get('avg_positive_length', 0)} days", cls="card-title text-info"),
                            P("Avg Positive Length", cls="card-text text-muted"),
                            cls="card-body text-center"
                        ),
                        cls="card bg-light"
                    ),
                    Div(
                        Div(
                            H5(f"{summary.get('avg_negative_length', 0)} days", cls="card-title text-warning"),
                            P("Avg Negative Length", cls="card-text text-muted"),
                            cls="card-body text-center"
                        ),
                        cls="card bg-light"
                    ),
                    Div(
                        Div(
                            H5(f"{summary.get('best_positive_gain', 0):+.2f}%", cls="card-title text-success"),
                            P("Best Positive Gain", cls="card-text text-muted"),
                            cls="card-body text-center"
                        ),
                        cls="card bg-light"
                    ),
                    Div(
                        Div(
                            H5(f"{summary.get('worst_negative_loss', 0):+.2f}%", cls="card-title text-danger"),
                            P("Worst Negative Loss", cls="card-text text-muted"),
                            cls="card-body text-center"
                        ),
                        cls="card bg-light"
                    ),
                    cls="row row-cols-1 row-cols-md-3 row-cols-lg-6 g-3 mb-5"
                ),
                cls="container"
            ),

            # The 4 Tables
            Div(
                Div(
                    create_runs_table(
                        runs_data.get('positive_runs_by_length', []),
                        "Positive Runs by Length",
                        "run_length"
                    ),
                    cls="col-xl-6"
                ),
                Div(
                    create_runs_table(
                        runs_data.get('positive_runs_by_gain', []),
                        "Positive Runs by Gain %",
                        "percentage_move"
                    ),
                    cls="col-xl-6"
                ),
                cls="row mb-4"
            ),
            Div(
                Div(
                    create_runs_table(
                        runs_data.get('negative_runs_by_length', []),
                        "Negative Runs by Length",
                        "run_length"
                    ),
                    cls="col-xl-6"
                ),
                Div(
                    create_runs_table(
                        runs_data.get('negative_runs_by_loss', []),
                        "Negative Runs by Loss %",
                        "percentage_move"
                    ),
                    cls="col-xl-6"
                ),
                cls="row"
            ),
            cls="container"
        ),
        id="results"
    )

@app.post("/analyze_runs")
def analyze_runs_endpoint(run_index: str, run_days: int):
    """Analyze consecutive positive and negative runs for selected index."""
    try:
        # Validate inputs
        if run_index not in INDICES:
            return Div("❌ Invalid index selected", cls="alert alert-danger")

        if not (10 <= run_days <= 1000):
            return Div("❌ Number of days must be between 10 and 1000", cls="alert alert-danger")

        # Get data
        symbol = INDICES[run_index]["symbol"]
        index_name = INDICES[run_index]["name"]

        print(f"Analyzing {index_name} runs over {run_days} days...")

        # Fetch data
        raw_data = get_index_data(symbol, run_days, ensure_historical=False)

        if not raw_data or len(raw_data) < 10:
            return Div(
                f"❌ Insufficient data for {index_name}. Need at least 10 days of data.",
                cls="alert alert-danger"
            )

        # Analyze runs
        runs_analysis = analyze_runs(raw_data)

        # Create response
        return create_runs_analysis_display(runs_analysis, index_name, run_days)

    except Exception as e:
        print(f"Error in analyze_runs: {e}")
        return Div(
            f"❌ Error analyzing runs: {str(e)}",
            cls="alert alert-danger"
        )

@app.post("/refresh")
def refresh_data():
    """Endpoint to refresh today's data."""
    try:
        from data import refresh_today_data
        results = {}

        for key, config in INDICES.items():
            symbol = config["symbol"]
            rows_updated = refresh_today_data(symbol)
            results[key] = rows_updated

        return {
            "status": "success",
            "message": "Data refreshed successfully",
            "updated": results
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

if __name__ == "__main__":
    print("🚀 Starting Nifty Analysis application...")
    print("📊 Database initialized and ready")
    print("🌐 Access the application at: http://localhost:5001")
    print("💡 Press Ctrl+C to stop the server")

    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5001, log_level="info")