"""
Correlation analysis for portfolio assets.

This module computes correlation matrices and identifies highly correlated
asset pairs that may indicate lack of diversification.
"""

import pandas as pd
import numpy as np
from typing import List, Tuple


def compute_correlation_matrix(daily_returns: pd.DataFrame) -> pd.DataFrame:
    """
    Compute correlation matrix from daily returns.
    
    Correlation measures the linear relationship between asset returns.
    Values range from -1 (perfect negative correlation) to +1 (perfect positive correlation).
    
    Args:
        daily_returns: DataFrame of daily returns
        
    Returns:
        DataFrame representing the correlation matrix
    """
    return daily_returns.corr()


def find_high_correlations(correlation_matrix: pd.DataFrame, threshold: float = 0.7) -> List[Tuple[str, str, float]]:
    """
    Find asset pairs with high correlation (above threshold).
    
    Args:
        correlation_matrix: Correlation matrix DataFrame
        threshold: Correlation threshold (default: 0.7)
        
    Returns:
        List of tuples (asset1, asset2, correlation) for pairs above threshold
        Only includes upper triangle to avoid duplicates
    """
    high_correlations = []
    
    for i, asset1 in enumerate(correlation_matrix.index):
        for j, asset2 in enumerate(correlation_matrix.columns):
            # Only check upper triangle to avoid duplicates and self-correlations
            if i < j:
                corr = correlation_matrix.loc[asset1, asset2]
                if abs(corr) >= threshold:
                    high_correlations.append((asset1, asset2, corr))
    
    # Sort by absolute correlation (descending)
    high_correlations.sort(key=lambda x: abs(x[2]), reverse=True)
    
    return high_correlations


def get_correlation_summary(correlation_matrix: pd.DataFrame) -> dict:
    """
    Get summary statistics about correlations in the portfolio.
    
    Args:
        correlation_matrix: Correlation matrix DataFrame
        
    Returns:
        Dictionary with correlation statistics
    """
    # Get upper triangle values (excluding diagonal)
    mask = np.triu(np.ones_like(correlation_matrix, dtype=bool), k=1)
    upper_triangle = correlation_matrix.where(mask).stack()
    
    return {
        'mean_correlation': float(upper_triangle.mean()),
        'min_correlation': float(upper_triangle.min()),
        'max_correlation': float(upper_triangle.max()),
        'median_correlation': float(upper_triangle.median()),
        'std_correlation': float(upper_triangle.std())
    }

