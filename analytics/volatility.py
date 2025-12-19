"""
Volatility and risk metrics calculations.

This module computes:
- Annualized volatility (standard deviation of returns)
- Covariance matrix
- Portfolio volatility using portfolio weights and covariance matrix
"""

import pandas as pd
import numpy as np
from typing import Dict


def compute_annualized_volatility(daily_returns: pd.DataFrame, periods_per_year: int = 252) -> pd.Series:
    """
    Compute annualized volatility (standard deviation) from daily returns.
    
    Annualized volatility = daily_std * sqrt(periods_per_year)
    
    Args:
        daily_returns: DataFrame of daily returns
        periods_per_year: Number of trading days per year (default: 252)
        
    Returns:
        Series of annualized volatilities per asset
    """
    daily_std = daily_returns.std()
    annualized_vol = daily_std * np.sqrt(periods_per_year)
    return annualized_vol


def compute_covariance_matrix(daily_returns: pd.DataFrame, periods_per_year: int = 252) -> pd.DataFrame:
    """
    Compute annualized covariance matrix from daily returns.
    
    Covariance matrix is scaled by periods_per_year to annualize.
    
    Args:
        daily_returns: DataFrame of daily returns
        periods_per_year: Number of trading days per year (default: 252)
        
    Returns:
        DataFrame representing the covariance matrix (annualized)
    """
    daily_cov = daily_returns.cov()
    annualized_cov = daily_cov * periods_per_year
    return annualized_cov


def compute_portfolio_volatility(weights: Dict[str, float], covariance_matrix: pd.DataFrame) -> float:
    """
    Compute portfolio volatility using portfolio weights and covariance matrix.
    
    Portfolio volatility = sqrt(w^T * Cov * w)
    where w is the weight vector and Cov is the covariance matrix.
    
    This formula accounts for diversification benefits from correlations.
    
    Args:
        weights: Dictionary mapping ticker symbols to portfolio weights
        covariance_matrix: Annualized covariance matrix
        
    Returns:
        Annualized portfolio volatility as a float
    """
    # Create weight vector aligned with covariance matrix
    weight_vector = pd.Series(weights, index=covariance_matrix.index)
    weight_vector = weight_vector.fillna(0)
    
    # Ensure weight vector is aligned with covariance matrix columns
    weight_vector = weight_vector.reindex(covariance_matrix.columns, fill_value=0)
    
    # Compute portfolio variance: w^T * Cov * w
    portfolio_variance = weight_vector.T @ covariance_matrix @ weight_vector
    
    # Portfolio volatility is the square root of variance
    portfolio_volatility = np.sqrt(portfolio_variance)
    
    return portfolio_volatility

