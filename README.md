# α AlphaVector - Quantitative Investment Platform

**Professional-grade factor investing platform with dynamic UI and comprehensive analysis tools.**

## Features

- **Multi-Factor Analysis**: Value, Momentum, Quality, and Size factors
- **Data Integration**: Yahoo Finance and Alpha Vantage APIs
- **Portfolio Construction**: Automated factor-based portfolio building
- **Backtesting Engine**: Historical performance analysis with transaction costs
- **Interactive Web Interface**: Streamlit-based user interface
- **Stock Screening**: Filter stocks based on factor scores

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Alpha Vantage API key (free registration at alphavantage.co)

### Installation

1. **Clone or download this repository**

2. **Run the setup script**:
   ```bash
   python setup.py
   ```

3. **Activate the virtual environment**:
   ```bash
   # On macOS/Linux:
   source venv/bin/activate
   
   # On Windows:
   venv\Scripts\activate
   ```

4. **Configure your API key**:
   - Your Alpha Vantage API key is already configured in `.env`
   - Modify other settings in `.env` if needed

5. **Run the application**:
   ```bash
   streamlit run app.py
   ```

### Manual Installation

If you prefer manual setup:

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   streamlit run app.py
   ```

## Project Structure

```
factor-trading-platform/
├── app.py                 # Main Streamlit application
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── setup.py             # Automated setup script
├── .env                 # Environment variables (API keys)
├── .gitignore          # Git ignore file
├── data/               # Data storage
│   ├── cache/         # Cached API responses
│   └── raw/           # Raw downloaded data
├── modules/            # Core modules
│   ├── data/          # Data management
│   ├── factors/       # Factor calculations
│   ├── portfolio/     # Portfolio construction
│   ├── backtesting/   # Backtesting engine
│   └── utils/         # Utility functions
├── static/             # Web assets
│   ├── css/           # Stylesheets
│   └── js/            # JavaScript files
├── templates/          # HTML templates
└── tests/             # Unit tests
```

## Configuration

Key settings in `.env`:

- `ALPHA_VANTAGE_API_KEY`: Your Alpha Vantage API key
- `DATA_UPDATE_FREQUENCY`: How often to update data (daily/weekly)
- `CACHE_DURATION_DAYS`: How long to cache data locally
- `DEFAULT_PORTFOLIO_SIZE`: Default number of stocks in portfolios
- `DEFAULT_TRANSACTION_COST`: Transaction cost for backtesting

## Usage

### Dashboard
- Overview of system status and quick navigation
- Key metrics and system health indicators

### Factor Analysis
- Analyze individual factor performance
- Compare factor scores across stocks
- Visualize factor distributions

### Portfolio Builder
- Create custom factor-based portfolios
- Set portfolio constraints and parameters
- Generate buy/sell recommendations

### Backtesting
- Test strategies against historical data
- Compare performance to benchmarks
- Analyze risk-adjusted returns

### Stock Screener
- Filter stocks by factor criteria
- Rank stocks by composite scores
- Export screening results

## Development Roadmap

- [x] Project setup and configuration
- [ ] Data management system
- [ ] Factor calculation engine
- [ ] Portfolio construction logic
- [ ] Backtesting framework
- [ ] Web interface development
- [ ] Testing and validation

## Contributing

This is a personal project for learning factor investing concepts. Feel free to fork and modify for your own use.

## Disclaimer

This platform is for educational and research purposes only. It is not intended as investment advice. Always consult with qualified financial professionals before making investment decisions.

## License

MIT License - see LICENSE file for details.
