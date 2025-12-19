# Portfolio Risk & Diversification Analyzer

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A Python tool for quantitative analysis of investment portfolio risk characteristics using historical price data. This tool evaluates portfolio risk metrics including returns, volatility, correlations, diversification scores, and drawdowns.

## Features

- 📊 **Returns Analysis**: Daily and annualized returns for individual assets and portfolio
- 📈 **Risk Metrics**: Volatility, covariance matrix, and portfolio risk calculations
- 🔗 **Correlation Analysis**: Identify relationships between assets and detect high correlations
- 🎯 **Diversification Score**: 0-100 score based on weight concentration and correlation levels
- 📉 **Drawdown Analysis**: Maximum drawdown calculations for assets and portfolio
- 📝 **Comprehensive Reporting**: JSON and human-readable text reports with risk observations

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/PortfolioRisk-DiversificationAnalyzer.git
cd PortfolioRisk-DiversificationAnalyzer/portfolio_risk_analyzer
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### 1. Prepare Price Data

Place historical price CSV files in `data/prices/` directory. Each file should be named `TICKER.csv` (e.g., `AAPL.csv`, `MSFT.csv`).

Each CSV file should contain:
- A date column (auto-detected or named 'date'/'Date')
- A price column (auto-detected or named 'close'/'Close'/'price'/'Price')

Example CSV structure:
```csv
Date,Close
2020-01-01,150.00
2020-01-02,151.50
...
```

### 2. Configure Portfolio

Copy the example configuration file:
```bash
cp config.yaml.example config.yaml
```

Edit `config.yaml` to define your portfolio:

```yaml
portfolio:
  weights:
    AAPL: 0.30
    MSFT: 0.25
    GOOGL: 0.20
    AMZN: 0.15
    TSLA: 0.10
```

Weights will be automatically normalized to sum to 1.0.

### 3. Run Analysis

```bash
python main.py
```

### 4. Review Reports

The analysis generates two reports in the `reports/` directory:
- `risk_report.json`: Machine-readable JSON format with all metrics
- `risk_report.txt`: Human-readable text format with summary and observations

## Project Structure

```
portfolio_risk_analyzer/
├── main.py                     # Entry point
├── config.yaml                 # Portfolio configuration
├── data/
│   └── prices/                 # Historical price CSVs
├── analytics/
│   ├── returns.py              # Return calculations
│   ├── volatility.py           # Volatility & risk metrics
│   ├── correlation.py          # Correlation analysis
│   ├── diversification.py      # Diversification score
│   └── drawdown.py             # Drawdown computation
├── report/
│   └── generator.py            # Report generation
└── utils/
    └── loader.py               # Data loading
```

## Financial Concepts

- **Returns**: Measures of investment performance over time
- **Volatility**: Standard deviation of returns, measuring price fluctuation risk
- **Correlation**: Linear relationship between asset returns (-1 to +1)
- **Portfolio Volatility**: Risk of entire portfolio, accounting for diversification benefits
- **Diversification Score**: 0-100 score based on weight concentration (HHI) and correlation levels
- **Drawdown**: Peak-to-trough decline in portfolio value

## Example Output

After running the analysis, you'll get:

- **Console Summary**: Key metrics displayed in the terminal
- **JSON Report**: Complete data in machine-readable format
- **Text Report**: Human-readable summary with risk observations

Example console output:
```
Portfolio Return:           12.50%
Portfolio Volatility:       18.30%
Maximum Drawdown:          -25.40%
Diversification Score:     72.0/100
```

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines. For major changes, please open an issue first to discuss what you would like to change.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

- This is a quantitative analysis tool, not a prediction system
- No machine learning or trading functionality
- All calculations are based on historical data
- Results are for informational purposes only
- This tool does not provide investment advice

