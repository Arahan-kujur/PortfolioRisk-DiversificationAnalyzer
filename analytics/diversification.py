"""
Diversification score calculation.

This module computes a diversification score (0-100) based on:
1. Asset weight concentration (Herfindahl-Hirschman Index)
2. Correlation levels between assets

A higher score indicates better diversification.
"""

import pandas as pd
import numpy as np
from typing import Dict


def compute_herfindahl_index(weights: Dict[str, float]) -> float:
    """
    Compute Herfindahl-Hirschman Index (HHI) for portfolio concentration.
    
    HHI = sum(weight_i^2) for all assets i
    
    HHI ranges from 1/n (perfectly diversified) to 1 (single asset).
    Lower HHI indicates better diversification.
    
    Args:
        weights: Dictionary mapping ticker symbols to portfolio weights
        
    Returns:
        HHI value between 0 and 1
    """
    weight_values = np.array(list(weights.values()))
    hhi = np.sum(weight_values ** 2)
    return float(hhi)


def compute_correlation_diversification_score(correlation_matrix: pd.DataFrame) -> float:
    """
    Compute diversification score based on correlation levels.
    
    Lower average correlation indicates better diversification.
    Score ranges from 0 (perfectly correlated) to 100 (uncorrelated).
    
    Args:
        correlation_matrix: Correlation matrix DataFrame
        
    Returns:
        Score from 0 to 100
    """
    # Get upper triangle values (excluding diagonal)
    mask = np.triu(np.ones_like(correlation_matrix, dtype=bool), k=1)
    upper_triangle = correlation_matrix.where(mask).stack()
    
    if len(upper_triangle) == 0:
        # Single asset portfolio
        return 0.0
    
    # Average absolute correlation
    mean_abs_correlation = upper_triangle.abs().mean()
    
    # Convert to score: 0 correlation = 100, 1 correlation = 0
    # Linear mapping: score = 100 * (1 - mean_abs_correlation)
    score = 100 * (1 - mean_abs_correlation)
    
    return float(max(0, min(100, score)))


def compute_diversification_score(weights: Dict[str, float], correlation_matrix: pd.DataFrame) -> Dict[str, float]:
    """
    Compute overall diversification score combining concentration and correlation factors.
    
    The score is calculated as:
    - Concentration score: Based on HHI (0-100, higher is better)
    - Correlation score: Based on average correlation (0-100, higher is better)
    - Overall score: Weighted average (50% concentration, 50% correlation)
    
    Args:
        weights: Dictionary mapping ticker symbols to portfolio weights
        correlation_matrix: Correlation matrix DataFrame
        
    Returns:
        Dictionary with:
        - 'overall': Overall diversification score (0-100)
        - 'concentration_score': Score based on weight concentration
        - 'correlation_score': Score based on correlation levels
        - 'hhi': Herfindahl-Hirschman Index
    """
    # Compute HHI
    hhi = compute_herfindahl_index(weights)
    
    # Convert HHI to concentration score (0-100)
    # Perfect diversification (HHI = 1/n) gets 100
    # Single asset (HHI = 1) gets 0
    n_assets = len(weights)
    if n_assets == 1:
        concentration_score = 0.0
    else:
        min_hhi = 1.0 / n_assets  # Perfect diversification
        max_hhi = 1.0  # Single asset
        # Linear mapping: lower HHI = higher score
        concentration_score = 100 * (1 - (hhi - min_hhi) / (max_hhi - min_hhi))
        concentration_score = max(0, min(100, concentration_score))
    
    # Compute correlation-based diversification score
    correlation_score = compute_correlation_diversification_score(correlation_matrix)
    
    # Overall score is weighted average (50% each)
    overall_score = 0.5 * concentration_score + 0.5 * correlation_score
    
    return {
        'overall': float(overall_score),
        'concentration_score': float(concentration_score),
        'correlation_score': float(correlation_score),
        'hhi': float(hhi)
    }

