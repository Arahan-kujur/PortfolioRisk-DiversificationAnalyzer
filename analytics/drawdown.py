"""
Drawdown analysis for portfolio and individual assets.

Drawdown measures the peak-to-trough decline during a specific period.
Maximum drawdown is the largest peak-to-trough decline observed.
"""

import pandas as pd
import numpy as np
from typing import Dict


def compute_drawdown(prices: pd.Series) -> pd.Series:
    """
    Compute drawdown series from price data.
    
    Drawdown at time t = (Price_t - Peak_t) / Peak_t
    where Peak_t is the maximum price up to time t.
    
    Args:
        prices: Series of prices (can be portfolio value or asset price)
        
    Returns:
        Series of drawdown values (negative values indicate decline)
    """
    # Compute running maximum (peak)
    running_max = prices.expanding().max()
    
    # Compute drawdown
    drawdown = (prices - running_max) / running_max
    
    return drawdown


def compute_max_drawdown(prices: pd.Series) -> float:
    """
    Compute maximum drawdown from price data.
    
    Maximum drawdown is the largest peak-to-trough decline.
    Returns a negative value (e.g., -0.25 for a 25% decline).
    
    Args:
        prices: Series of prices (can be portfolio value or asset price)
        
    Returns:
        Maximum drawdown as a float (negative value)
    """
    drawdown = compute_drawdown(prices)
    max_dd = drawdown.min()
    return float(max_dd)


def compute_max_drawdown_per_asset(prices: pd.DataFrame) -> pd.Series:
    """
    Compute maximum drawdown for each asset in the portfolio.
    
    Args:
        prices: DataFrame with dates as index and assets as columns
        
    Returns:
        Series of maximum drawdowns per asset
    """
    max_drawdowns = {}
    for asset in prices.columns:
        max_drawdowns[asset] = compute_max_drawdown(prices[asset])
    
    return pd.Series(max_drawdowns)


def compute_portfolio_max_drawdown(portfolio_values: pd.Series) -> float:
    """
    Compute maximum drawdown for the portfolio.
    
    Args:
        portfolio_values: Series of portfolio values over time
        
    Returns:
        Maximum drawdown as a float (negative value)
    """
    return compute_max_drawdown(portfolio_values)


def compute_portfolio_values(prices: pd.DataFrame, weights: Dict[str, float], initial_value: float = 100.0) -> pd.Series:
    """
    Compute portfolio value over time from prices and weights.
    
    Portfolio value = initial_value * product of (1 + weighted returns)
    
    Args:
        prices: DataFrame with dates as index and assets as columns
        weights: Dictionary mapping ticker symbols to portfolio weights
        initial_value: Initial portfolio value (default: 100.0)
        
    Returns:
        Series of portfolio values over time
    """
    # Compute daily returns
    returns = prices.pct_change().dropna()
    
    # Compute portfolio returns
    weight_vector = pd.Series(weights, index=returns.columns)
    weight_vector = weight_vector.fillna(0)
    portfolio_returns = (returns * weight_vector).sum(axis=1)
    
    # Compute cumulative portfolio value
    portfolio_values = initial_value * (1 + portfolio_returns).cumprod()
    
    # Prepend initial value
    portfolio_values = pd.concat([pd.Series([initial_value], index=[prices.index[0]]), portfolio_values])
    portfolio_values = portfolio_values.sort_index()
    
    return portfolio_values

