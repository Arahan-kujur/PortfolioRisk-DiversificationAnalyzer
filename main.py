"""
Portfolio Risk & Diversification Analyzer

This tool analyzes investment portfolios to evaluate risk characteristics using
historical price data. It computes various quantitative metrics including returns,
volatility, correlations, diversification scores, and drawdowns.

Financial Concepts Used:
- Returns: Measures of investment performance over time (daily and annualized)
- Volatility: Standard deviation of returns, measuring price fluctuation risk
- Correlation: Linear relationship between asset returns (-1 to +1)
- Covariance: Measure of how asset returns move together
- Portfolio Volatility: Risk of the entire portfolio, accounting for diversification
- Diversification: Reducing risk through holding uncorrelated assets
- Herfindahl-Hirschman Index (HHI): Measure of portfolio concentration
- Drawdown: Peak-to-trough decline in portfolio value

How to Run:
1. Prepare CSV files with historical price data in data/prices/ directory
   - Each CSV should have a date column and a price column
   - Filename should be TICKER.csv (e.g., AAPL.csv, MSFT.csv)
   
2. Configure portfolio in config.yaml:
   - Define portfolio weights for each asset
   - Set analysis parameters (trading days per year, etc.)
   
3. Run the analyzer:
   python main.py
   
4. Review generated reports:
   - risk_report.json: Machine-readable JSON format
   - risk_report.txt: Human-readable text format
"""

import yaml
from pathlib import Path
import pandas as pd
import numpy as np

from utils.loader import load_price_data, validate_portfolio_weights
from analytics.returns import (
    compute_daily_returns,
    compute_annualized_returns,
    compute_portfolio_returns,
    compute_portfolio_annualized_return
)
from analytics.volatility import (
    compute_annualized_volatility,
    compute_covariance_matrix,
    compute_portfolio_volatility
)
from analytics.correlation import (
    compute_correlation_matrix,
    find_high_correlations,
    get_correlation_summary
)
from analytics.diversification import compute_diversification_score
from analytics.drawdown import (
    compute_max_drawdown_per_asset,
    compute_portfolio_max_drawdown,
    compute_portfolio_values
)
from report.generator import (
    generate_risk_observations,
    generate_json_report,
    generate_text_report
)


def load_config(config_path: Path) -> dict:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to config.yaml file
        
    Returns:
        Dictionary containing configuration
    """
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config


def main():
    """Main entry point for portfolio risk analysis."""
    # Get project root directory
    project_root = Path(__file__).parent
    
    # Load configuration
    config_path = project_root / "config.yaml"
    if not config_path.exists():
        print(f"Error: Configuration file not found at {config_path}")
        print("Please create config.yaml with portfolio weights and parameters.")
        return
    
    config = load_config(config_path)
    
    # Extract configuration
    portfolio_weights = config.get('portfolio', {}).get('weights', {})
    data_dir = project_root / config.get('data', {}).get('prices_dir', 'data/prices')
    periods_per_year = config.get('parameters', {}).get('trading_days_per_year', 252)
    correlation_threshold = config.get('parameters', {}).get('correlation_threshold', 0.7)
    
    print("=" * 70)
    print("Portfolio Risk & Diversification Analyzer")
    print("=" * 70)
    print(f"\nLoading price data from: {data_dir}")
    
    # Load price data
    try:
        prices = load_price_data(data_dir)
        print(f"Loaded data for {len(prices.columns)} assets")
        print(f"Date range: {prices.index[0].date()} to {prices.index[-1].date()}")
        print(f"Total trading days: {len(prices)}")
    except Exception as e:
        print(f"Error loading price data: {e}")
        return
    
    # Validate and normalize portfolio weights
    try:
        portfolio_weights = validate_portfolio_weights(portfolio_weights, list(prices.columns))
        print(f"\nPortfolio weights validated and normalized:")
        for ticker, weight in sorted(portfolio_weights.items()):
            print(f"  {ticker}: {weight:.2%}")
    except Exception as e:
        print(f"Error validating portfolio weights: {e}")
        return
    
    print("\n" + "-" * 70)
    print("Computing risk metrics...")
    print("-" * 70)
    
    # Compute daily returns
    daily_returns = compute_daily_returns(prices)
    
    # Returns analysis
    print("  Computing returns...")
    asset_annualized_returns = compute_annualized_returns(daily_returns, periods_per_year)
    portfolio_daily_returns = compute_portfolio_returns(daily_returns, portfolio_weights)
    portfolio_annualized_return = compute_portfolio_annualized_return(
        portfolio_daily_returns, periods_per_year
    )
    
    # Volatility analysis
    print("  Computing volatility...")
    asset_annualized_volatilities = compute_annualized_volatility(daily_returns, periods_per_year)
    covariance_matrix = compute_covariance_matrix(daily_returns, periods_per_year)
    portfolio_volatility = compute_portfolio_volatility(portfolio_weights, covariance_matrix)
    
    # Correlation analysis
    print("  Computing correlations...")
    correlation_matrix = compute_correlation_matrix(daily_returns)
    high_correlations = find_high_correlations(correlation_matrix, correlation_threshold)
    correlation_summary = get_correlation_summary(correlation_matrix)
    
    # Diversification analysis
    print("  Computing diversification score...")
    diversification_details = compute_diversification_score(portfolio_weights, correlation_matrix)
    diversification_score = diversification_details['overall']
    
    # Drawdown analysis
    print("  Computing drawdowns...")
    asset_max_drawdowns = compute_max_drawdown_per_asset(prices)
    portfolio_values = compute_portfolio_values(prices, portfolio_weights)
    portfolio_max_drawdown = compute_portfolio_max_drawdown(portfolio_values)
    
    # Generate risk observations
    print("  Generating risk observations...")
    observations = generate_risk_observations(
        portfolio_annualized_return,
        portfolio_volatility,
        portfolio_max_drawdown,
        diversification_score,
        high_correlations,
        asset_annualized_returns.to_dict(),
        asset_annualized_volatilities.to_dict()
    )
    
    # Generate reports
    print("\n" + "-" * 70)
    print("Generating reports...")
    print("-" * 70)
    
    output_dir = project_root / "reports"
    output_dir.mkdir(exist_ok=True)
    
    json_report_path = output_dir / "risk_report.json"
    text_report_path = output_dir / "risk_report.txt"
    
    # Convert correlation matrix to nested dict for JSON
    correlation_dict = correlation_matrix.to_dict()
    
    # Generate JSON report
    generate_json_report(
        portfolio_annualized_return,
        portfolio_volatility,
        portfolio_max_drawdown,
        diversification_score,
        asset_annualized_returns.to_dict(),
        asset_annualized_volatilities.to_dict(),
        correlation_dict,
        high_correlations,
        diversification_details,
        observations,
        json_report_path
    )
    print(f"  JSON report saved to: {json_report_path}")
    
    # Generate text report
    generate_text_report(
        portfolio_annualized_return,
        portfolio_volatility,
        portfolio_max_drawdown,
        diversification_score,
        asset_annualized_returns.to_dict(),
        asset_annualized_volatilities.to_dict(),
        high_correlations,
        diversification_details,
        observations,
        text_report_path
    )
    print(f"  Text report saved to: {text_report_path}")
    
    # Console summary
    print("\n" + "=" * 70)
    print("ANALYSIS SUMMARY")
    print("=" * 70)
    print(f"Portfolio Return:         {portfolio_annualized_return:>10.2%}")
    print(f"Portfolio Volatility:      {portfolio_volatility:>10.2%}")
    print(f"Maximum Drawdown:          {portfolio_max_drawdown:>10.2%}")
    print(f"Diversification Score:     {diversification_score:>10.1f}/100")
    print(f"\nHigh Correlations Found:   {len(high_correlations)}")
    if high_correlations:
        print("  Top correlation:")
        top = high_correlations[0]
        print(f"    {top[0]} <-> {top[1]}: {top[2]:.3f}")
    
    print("\n" + "=" * 70)
    print("Analysis complete! Check reports/ directory for detailed results.")
    print("=" * 70)


if __name__ == "__main__":
    main()

