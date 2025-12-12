# Indian Stock Market Analysis Tool

A comprehensive Flask-based web application for analyzing Indian stock market indices (Nifty 50, Bank Nifty, and Sensex) with advanced statistical analysis, pattern recognition, and propensity modeling.

## 🚀 Features

### 1. Historical Pattern Analysis
- Multi-year pattern analysis across different time periods
- Configurable analysis periods: 1 day, 5 days (~1 week), 10 days (~2 weeks), 20 days (~1 month)
- Lookback periods: 1, 5, 10, 20, or max available years
- Statistical analysis of positive/negative runs and their probabilities

### 2. Run Analysis
- Analysis of consecutive positive and negative trading days
- Detailed breakdowns of run lengths and their frequencies
- Maximum run lengths and associated returns
- Analysis periods: 20, 50, 100, 200, 500 days

### 3. Propensity Analysis (Advanced)
- **Configurable return periods**: 1, 5, 20, 30 days
- **Configurable high/low periods**: 20 days, 120 days, 52 weeks, 2 years, all-time
- Correlation analysis between market positioning and future returns
- Interactive scatter plots with correlation coefficients
- Dynamic labeling based on selected time periods

## 📊 Mathematical Formulas

### Daily Return Calculation
```
Daily Return % = ((Current Close - Previous Close) / Previous Close) × 100
```

### N-Day Return Calculation
```
N-Day Return % = ((Current Close - N Days Ago Close) / N Days Ago Close) × 100
```

### High/Low Distance Calculations
```
% Below High = ((Period High - Previous Close) / Period High) × 100
% Above Low = ((Previous Close - Period Low) / Period Low) × 100
```

### Rolling High/Low Calculation
For each day i, looking back N days:
```
Period High = MAX(High[i-N], High[i-N+1], ..., High[i-1])
Period Low = MIN(Low[i-N], Low[i-N+1], ..., Low[i-1])
```

### Correlation Coefficient
Pearson correlation between positioning and returns:
```
r = Σ[(xi - x̄)(yi - ȳ)] / √[Σ(xi - x̄)² × Σ(yi - ȳ)²]
```
Where:
- xi = % distance from high/low
- yi = n-day return
- x̄, ȳ = respective means

### Run Analysis
```
Positive Run: Consecutive days with Daily Return > 0
Negative Run: Consecutive days with Daily Return < 0
Run Length: Number of consecutive days in the same direction
Total Run Return = Σ(Daily Returns) for the run period
```

### Statistical Measures
```
Win Rate = (Number of Positive Days / Total Days) × 100
Average Positive Return = Σ(Positive Returns) / Number of Positive Days
Average Negative Return = Σ(Negative Returns) / Number of Negative Days
Volatility (σ) = √[Σ(Return - Mean Return)² / (N-1)]
```

## 🛠️ Installation & Setup

### Prerequisites
```bash
# Requires Python 3.8+
python --version
```

### Method 1: Using UV (Recommended)
```bash
# Clone repository
git clone https://github.com/your-username/nifty-up-down-analysis.git
cd nifty-up-down-analysis

# Install dependencies with UV
uv sync

# Run application
uv run python flask_app.py
```

### Method 2: Using Traditional pip
```bash
# Clone repository
git clone https://github.com/your-username/nifty-up-down-analysis.git
cd nifty-up-down-analysis

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install flask yfinance pandas numpy scipy matplotlib

# Run application
python flask_app.py
```

### Method 3: Using pip with requirements.txt
```bash
# Create requirements.txt file
cat > requirements.txt << EOF
flask>=2.3.0
yfinance>=0.2.0
pandas>=1.5.0
numpy>=1.24.0
scipy>=1.10.0
matplotlib>=3.6.0
EOF

# Install dependencies
pip install -r requirements.txt

# Run application
python flask_app.py
```

### Database Setup
The application automatically creates and manages its SQLite database:
- **Location**: `stock_data.db`
- **Tables**: Separate tables for each index with OHLCV data
- **Indexing**: Optimized for date-based queries

### First Run
On the first run, the application will automatically:
1. Create the SQLite database
2. Download historical data for all three indices
3. Start the web server on `http://localhost:5002`

## 🏗️ Application Architecture

### Backend Components

#### 1. Data Layer (`data.py`)
- **Data Source**: Yahoo Finance (yfinance library)
- **Storage**: SQLite database with intelligent caching
- **Indices Supported**:
  - Nifty 50 (`^NSEI`)
  - Bank Nifty (`^NSEBANK`)
  - Sensex (`^BSESN`)
- **Data Refresh**: Automatic daily updates with fallback mechanisms

#### 2. Calculations Engine (`calculations.py`)
- **Core Functions**:
  - `calculate_performance_metrics()`: Basic daily performance analysis
  - `calculate_52week_metrics()`: 52-week high/low positioning
  - `calculate_custom_propensity_metrics()`: Flexible period analysis
  - `analyze_runs()`: Consecutive day pattern analysis

#### 3. Plotting Engine (`plotting.py`)
- **Chart Types**:
  - Line charts for price movements
  - Scatter plots for correlation analysis
  - Statistical summaries and heatmaps
- **Libraries**: Chart.js for interactive frontend visualization
- **Functions**:
  - `prepare_chart_data()`: Basic price and volume charts
  - `prepare_52week_analysis_charts()`: Fixed 52-week analysis
  - `prepare_propensity_analysis_charts()`: Custom period analysis

#### 4. Web Framework (`flask_app.py`)
- **Framework**: Flask with Jinja2 templating
- **Routes**:
  - `/`: Main dashboard
  - `/analyze_historical`: Historical pattern analysis
  - `/analyze_runs`: Run analysis
  - `/analyze_propensity`: Propensity analysis
  - `/status`: Data status and health check
  - `/refresh`: Manual data refresh

### Frontend Components

#### 1. Templates (`templates/`)
- **Base Template**: Bootstrap 5.3.2 responsive design
- **Specialized Pages**:
  - `index.html`: Main dashboard with analysis forms
  - `historical_results.html`: Historical pattern results
  - `run_results.html`: Run analysis results
  - `propensity_results.html`: Propensity analysis results
  - `status.html`: System status display

#### 2. Interactive Features
- **Chart.js Integration**: Real-time interactive charts
- **Responsive Design**: Mobile-friendly Bootstrap layout
- **Dynamic Labels**: Context-aware labeling based on selected parameters
- **Color Coding**: Intuitive green/red color schemes for gains/losses

## 📈 Usage Guide

### 1. Historical Pattern Analysis
1. Select index (Nifty 50, Bank Nifty, or Sensex)
2. Choose analysis period (1, 5, 10, or 20 days)
3. Select lookback period (1-25 years)
4. View statistical breakdown of positive/negative patterns

### 2. Run Analysis
1. Select index
2. Choose analysis period (20-500 days)
3. Analyze consecutive positive/negative day patterns
4. View run length distributions and associated returns

### 3. Propensity Analysis
1. Select index
2. Configure **return period** (1, 5, 20, 30 days)
3. Configure **high/low period** (20d, 120d, 52w, 2y, all-time)
4. Choose analysis period (50-5000 days or "All Data")
5. View correlation analysis between positioning and returns

#### Example Use Cases:
- **Short-term momentum**: 1-day returns vs 20-day highs/lows
- **Weekly patterns**: 5-day returns vs 52-week positioning
- **Monthly trends**: 30-day returns vs 2-year extremes
- **Long-term analysis**: Any period vs all-time highs/lows

## 🧮 Analysis Methodology

### Propensity Analysis Deep Dive

The propensity analysis answers: *"How does an index's positioning relative to recent highs/lows influence future returns?"*

#### Key Insights:
1. **Positioning Effect**: Markets near highs vs lows may behave differently
2. **Time Horizon Impact**: Short-term vs long-term return patterns
3. **Reference Period Sensitivity**: How the choice of high/low period affects correlations

#### Interpretation Guidelines:
- **Correlation > 0.3**: Strong positive relationship
- **0.1 < Correlation ≤ 0.3**: Moderate positive relationship
- **-0.1 ≤ Correlation ≤ 0.1**: Neutral/No clear relationship
- **-0.3 ≤ Correlation < -0.1**: Moderate negative relationship
- **Correlation < -0.3**: Strong negative relationship

### Statistical Validation
- **Minimum Data Requirements**: At least 20 observations for meaningful analysis
- **Data Quality Checks**: Automatic validation of price data consistency
- **Outlier Handling**: Robust statistical measures to handle market volatility

## 📊 Sample Analysis Results

### Nifty 50 - 5-day returns vs 52-week positioning
- **Correlation with % below 52W high**: 0.167 (weak positive)
- **Correlation with % above 52W low**: 0.016 (neutral)
- **Interpretation**: Slight tendency for better 5-day returns when further from 52-week highs

### Bank Nifty - 1-day returns vs 120-day highs/lows
- **Higher volatility**: Stronger correlations due to sector concentration
- **Momentum effects**: More pronounced short-term patterns

## 🚀 Deployment

### Local Development
```bash
uv run python flask_app.py
# Access at http://localhost:5002
```

### Production Deployment
```bash
# Set environment variables
export FLASK_ENV=production
export FLASK_DEBUG=False

# Use production WSGI server
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5002 flask_app:app
```

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5002

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5002", "flask_app:app"]
```

## 🔧 Project Structure

```
├── flask_app.py          # Main Flask application
├── data.py              # Data fetching and caching logic
├── calculations.py      # Financial metrics calculations
├── plotting.py          # Chart.js data preparation
├── templates/           # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── historical_results.html
│   ├── run_results.html
│   ├── propensity_results.html
│   └── status.html
├── stock_data.db       # SQLite database (auto-created)
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## 🔍 Data Sources & Reliability

### Yahoo Finance Integration
- **Real-time Updates**: Daily market close data
- **Historical Coverage**: Up to 25 years of historical data
- **Data Validation**: Automatic checks for missing or invalid data
- **Fallback Mechanisms**: Graceful handling of data source failures

### Data Quality Measures
- **Consistency Checks**: Validation of OHLCV relationships
- **Gap Detection**: Identification and handling of missing trading days
- **Corporate Actions**: Automatic adjustment for splits and dividends

## 🛠️ Technical Implementation Details

### Database Schema
```sql
CREATE TABLE nifty_data (
    date TEXT PRIMARY KEY,
    open REAL,
    high REAL,
    low REAL,
    close REAL,
    volume INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- Similar tables for banknifty_data and sensex_data
```

### Performance Optimizations
- **Lazy Loading**: Data fetched only when needed
- **Efficient Queries**: Indexed date-based queries
- **Caching Strategy**: Intelligent caching of calculated metrics
- **Background Updates**: Non-blocking data refresh mechanisms

### Error Handling
- **Graceful Degradation**: Application continues functioning with partial data
- **User Feedback**: Clear error messages for invalid inputs
- **Logging**: Comprehensive logging for debugging and monitoring

## 🤝 Contributing

### Development Setup
```bash
# Fork and clone repository
git clone <your-fork-url>
cd nifty-up-down-analysis

# Create feature branch
git checkout -b feature/your-feature-name

# Install development dependencies
uv sync --dev

# Make changes and test
uv run python -m pytest tests/

# Submit pull request
```

### Code Style
- **Python**: PEP 8 compliance
- **Documentation**: Comprehensive docstrings
- **Testing**: Unit tests for all calculation functions
- **Type Hints**: Type annotations for better code clarity

## 🆘 Troubleshooting

### Common Issues
1. **Data Loading Errors**: Check internet connection and Yahoo Finance availability
2. **Performance Issues**: Consider reducing analysis periods for large datasets
3. **Chart Display Problems**: Ensure JavaScript is enabled in browser
4. **Database Issues**: Delete `stock_data.db` to reset and re-download data

### Support
- **Issues**: Create GitHub Issues for bugs and feature requests
- **Discussions**: Use GitHub Discussions for questions and ideas

## 🔮 Future Enhancements

### Planned Features
- **Sector Analysis**: Individual sector performance analysis
- **Options Data Integration**: Implied volatility analysis
- **Machine Learning**: Predictive modeling capabilities
- **Portfolio Analysis**: Multi-asset portfolio optimization
- **Real-time Alerts**: Automated pattern detection notifications

### Technical Improvements
- **API Development**: RESTful API for programmatic access
- **WebSocket Integration**: Real-time data streaming
- **Advanced Caching**: Redis-based caching for improved performance
- **User Authentication**: Personalized analysis and saved configurations

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

*Built with ❤️ for the Indian stock market analysis community*