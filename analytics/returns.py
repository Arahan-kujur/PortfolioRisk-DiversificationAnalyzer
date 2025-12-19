"""
Return calculations for portfolio analysis.

This module computes various return metrics including:
- Daily returns (simple and log returns)
- Annualized returns
- Portfolio-level returns using weighted asset returns
"""

import pandas as pd
import numpy as np
from typing import Dict


def compute_daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """
    Compute daily simple returns from price data.
    
    Simple return = (Price_t - Price_{t-1}) / Price_{t-1}
    
    Args:
        prices: DataFrame with dates as index and assets as columns
        
    Returns:
        DataFrame of daily returns (first row will be NaN)
    """
    return prices.pct_change().dropna()


def compute_log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """
    Compute daily log returns from price data.
    
    Log return = ln(Price_t / Price_{t-1})
    
    Args:
        prices: DataFrame with dates as index and assets as columns
        
    Returns:
        DataFrame of daily log returns (first row will be NaN)
    """
    return np.log(prices / prices.shift(1)).dropna()


def compute_annualized_returns(daily_returns: pd.DataFrame, periods_per_year: int = 252) -> pd.Series:
    """
    Compute annualized returns from daily returns.
    
    Annualized return = (1 + mean_daily_return)^periods_per_year - 1
    
    Args:
        daily_returns: DataFrame of daily returns
        periods_per_year: Number of trading days per year (default: 252)
        
    Returns:
        Series of annualized returns per asset
    """
    mean_daily_returns = daily_returns.mean()
    annualized = (1 + mean_daily_returns) ** periods_per_year - 1
    return annualized


def compute_portfolio_returns(daily_returns: pd.DataFrame, weights: Dict[str, float]) -> pd.Series:
    """
    Compute portfolio-level daily returns using weighted asset returns.
    
    Portfolio return = sum(weight_i * return_i) for all assets i
    
    Args:
        daily_returns: DataFrame of daily returns with assets as columns
        weights: Dictionary mapping ticker symbols to portfolio weights
        
    Returns:
        Series of portfolio daily returns
    """
    # Ensure weights are aligned with available assets
    available_assets = [asset for asset in weights.keys() if asset in daily_returns.columns]
    
    if not available_assets:
        raise ValueError("No matching assets between weights and returns data")
    
    # Create weight vector aligned with returns columns
    weight_vector = pd.Series(weights, index=daily_returns.columns)
    weight_vector = weight_vector.fillna(0)
    
    # Compute weighted portfolio returns
    portfolio_returns = (daily_returns * weight_vector).sum(axis=1)
    
    return portfolio_returns


def compute_portfolio_annualized_return(portfolio_returns: pd.Series, periods_per_year: int = 252) -> float:
    """
    Compute annualized return for the portfolio.
    
    Args:
        portfolio_returns: Series of portfolio daily returns
        periods_per_year: Number of trading days per year (default: 252)
        
    Returns:
        Annualized portfolio return as a float
    """
    mean_daily_return = portfolio_returns.mean()
    annualized = (1 + mean_daily_return) ** periods_per_year - 1
    return annualized

