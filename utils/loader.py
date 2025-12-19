"""
Data loading and validation utilities for portfolio analysis.

This module handles loading historical price data from CSV files,
aligning dates across assets, and validating data quality.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Tuple


def load_price_data(data_dir: Path) -> pd.DataFrame:
    """
    Load historical price data from CSV files in the data/prices directory.
    
    Each CSV file should have at least two columns:
    - A date column (will be auto-detected or should be named 'date' or 'Date')
    - A price column (will be auto-detected or should be named 'close', 'Close', 'price', or 'Price')
    
    Args:
        data_dir: Path to the data/prices directory containing CSV files
        
    Returns:
        DataFrame with dates as index and assets as columns (ticker symbols as column names)
        
    Raises:
        FileNotFoundError: If no CSV files are found in the directory
        ValueError: If CSV files don't contain valid price data
    """
    data_dir = Path(data_dir)
    if not data_dir.exists():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")
    
    csv_files = list(data_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {data_dir}")
    
    price_data = {}
    
    for csv_file in csv_files:
        # Extract ticker symbol from filename (assume filename is TICKER.csv)
        ticker = csv_file.stem.upper()
        
        try:
            df = pd.read_csv(csv_file)
            
            # Try to identify date column
            date_col = None
            for col in df.columns:
                if col.lower() in ['date', 'time', 'timestamp']:
                    date_col = col
                    break
            
            if date_col is None:
                # Try first column if it looks like dates
                first_col = df.columns[0]
                try:
                    pd.to_datetime(df[first_col])
                    date_col = first_col
                except:
                    raise ValueError(f"Could not identify date column in {csv_file}")
            
            # Try to identify price column
            price_col = None
            for col in df.columns:
                if col.lower() in ['close', 'price', 'adj close', 'adj_close']:
                    price_col = col
                    break
            
            if price_col is None:
                # Use last numeric column as fallback
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    price_col = numeric_cols[-1]
                else:
                    raise ValueError(f"Could not identify price column in {csv_file}")
            
            # Convert date column to datetime and set as index
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.set_index(date_col)
            
            # Extract price series
            prices = df[price_col].copy()
            prices.name = ticker
            
            # Remove any invalid values
            prices = prices.replace([np.inf, -np.inf], np.nan)
            
            if prices.isna().all():
                raise ValueError(f"No valid price data in {csv_file}")
            
            price_data[ticker] = prices
            
        except Exception as e:
            raise ValueError(f"Error loading {csv_file}: {str(e)}")
    
    if not price_data:
        raise ValueError("No valid price data loaded")
    
    # Combine all series into a single DataFrame
    combined_df = pd.DataFrame(price_data)
    
    # Sort by date
    combined_df = combined_df.sort_index()
    
    # Align dates across all assets (forward fill then backward fill for missing dates)
    # This ensures all assets have data for the same date range
    combined_df = combined_df.ffill().bfill()
    
    # Remove any rows where all values are NaN
    combined_df = combined_df.dropna(how='all')
    
    return combined_df


def validate_portfolio_weights(weights: Dict[str, float], available_tickers: list) -> Dict[str, float]:
    """
    Validate and normalize portfolio weights.
    
    Args:
        weights: Dictionary mapping ticker symbols to weights
        available_tickers: List of available ticker symbols from loaded data
        
    Returns:
        Normalized weights dictionary
        
    Raises:
        ValueError: If weights are invalid
    """
    if not weights:
        raise ValueError("Portfolio weights cannot be empty")
    
    # Check for unknown tickers
    unknown_tickers = set(weights.keys()) - set(available_tickers)
    if unknown_tickers:
        raise ValueError(f"Unknown tickers in portfolio: {unknown_tickers}")
    
    # Check for negative weights
    negative_weights = {k: v for k, v in weights.items() if v < 0}
    if negative_weights:
        raise ValueError(f"Negative weights not allowed: {negative_weights}")
    
    # Normalize weights to sum to 1.0
    total_weight = sum(weights.values())
    if total_weight == 0:
        raise ValueError("Total portfolio weight cannot be zero")
    
    normalized_weights = {k: v / total_weight for k, v in weights.items()}
    
    return normalized_weights

