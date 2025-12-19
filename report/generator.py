"""
Report generation for portfolio risk analysis.

This module generates both JSON and text reports summarizing
portfolio risk characteristics and metrics.
"""

import json
from pathlib import Path
from typing import Dict, Any, List, Tuple
from datetime import datetime


def generate_risk_observations(
    portfolio_return: float,
    portfolio_volatility: float,
    max_drawdown: float,
    diversification_score: float,
    high_correlations: List[Tuple[str, str, float]],
    asset_returns: Dict[str, float],
    asset_volatilities: Dict[str, float]
) -> List[str]:
    """
    Generate plain English risk observations based on computed metrics.
    
    Args:
        portfolio_return: Annualized portfolio return
        portfolio_volatility: Annualized portfolio volatility
        max_drawdown: Maximum drawdown (negative value)
        diversification_score: Diversification score (0-100)
        high_correlations: List of highly correlated asset pairs
        asset_returns: Dictionary of annualized returns per asset
        asset_volatilities: Dictionary of annualized volatilities per asset
        
    Returns:
        List of observation strings
    """
    observations = []
    
    # Return observations
    if portfolio_return > 0.15:
        observations.append(f"Portfolio shows strong positive returns ({portfolio_return:.1%} annualized).")
    elif portfolio_return > 0.05:
        observations.append(f"Portfolio shows moderate positive returns ({portfolio_return:.1%} annualized).")
    elif portfolio_return < -0.1:
        observations.append(f"Portfolio shows significant negative returns ({portfolio_return:.1%} annualized).")
    else:
        observations.append(f"Portfolio returns are {portfolio_return:.1%} annualized.")
    
    # Volatility observations
    if portfolio_volatility > 0.3:
        observations.append(f"Portfolio exhibits high volatility ({portfolio_volatility:.1%} annualized), indicating significant price fluctuations.")
    elif portfolio_volatility > 0.15:
        observations.append(f"Portfolio shows moderate volatility ({portfolio_volatility:.1%} annualized).")
    else:
        observations.append(f"Portfolio exhibits relatively low volatility ({portfolio_volatility:.1%} annualized).")
    
    # Drawdown observations
    if abs(max_drawdown) > 0.5:
        observations.append(f"Maximum drawdown was {abs(max_drawdown):.1%}, indicating significant peak-to-trough declines during the analysis period.")
    elif abs(max_drawdown) > 0.2:
        observations.append(f"Maximum drawdown was {abs(max_drawdown):.1%}, showing moderate declines from peak values.")
    else:
        observations.append(f"Maximum drawdown was {abs(max_drawdown):.1%}, indicating relatively stable performance.")
    
    # Diversification observations
    if diversification_score > 75:
        observations.append(f"Portfolio shows strong diversification (score: {diversification_score:.1f}/100), with well-distributed weights and low correlations.")
    elif diversification_score > 50:
        observations.append(f"Portfolio shows moderate diversification (score: {diversification_score:.1f}/100).")
    else:
        observations.append(f"Portfolio shows limited diversification (score: {diversification_score:.1f}/100), suggesting concentration risk.")
    
    # Correlation observations
    if len(high_correlations) > 0:
        top_corr = high_correlations[0]
        observations.append(f"High correlation detected between {top_corr[0]} and {top_corr[1]} ({top_corr[2]:.2f}), which may limit diversification benefits.")
    
    # Asset-level observations
    if asset_returns:
        best_asset = max(asset_returns.items(), key=lambda x: x[1])
        worst_asset = min(asset_returns.items(), key=lambda x: x[1])
        if best_asset[1] != worst_asset[1]:
            observations.append(f"Best performing asset: {best_asset[0]} ({best_asset[1]:.1%} annualized). Worst performing: {worst_asset[0]} ({worst_asset[1]:.1%} annualized).")
    
    return observations


def generate_json_report(
    portfolio_return: float,
    portfolio_volatility: float,
    max_drawdown: float,
    diversification_score: float,
    asset_returns: Dict[str, float],
    asset_volatilities: Dict[str, float],
    correlation_matrix: Dict[str, Dict[str, float]],
    high_correlations: List[Tuple[str, str, float]],
    diversification_details: Dict[str, float],
    observations: List[str],
    output_path: Path
) -> None:
    """
    Generate JSON report with all risk metrics.
    
    Args:
        portfolio_return: Annualized portfolio return
        portfolio_volatility: Annualized portfolio volatility
        max_drawdown: Maximum drawdown
        diversification_score: Overall diversification score
        asset_returns: Dictionary of annualized returns per asset
        asset_volatilities: Dictionary of annualized volatilities per asset
        correlation_matrix: Correlation matrix as nested dictionary
        high_correlations: List of highly correlated asset pairs
        diversification_details: Detailed diversification metrics
        observations: List of risk observations
        output_path: Path to save JSON report
    """
    report = {
        'generated_at': datetime.now().isoformat(),
        'portfolio_metrics': {
            'annualized_return': portfolio_return,
            'annualized_volatility': portfolio_volatility,
            'max_drawdown': max_drawdown,
            'diversification_score': diversification_score
        },
        'asset_metrics': {
            'annualized_returns': asset_returns,
            'annualized_volatilities': asset_volatilities
        },
        'correlation_analysis': {
            'correlation_matrix': correlation_matrix,
            'high_correlations': [
                {
                    'asset1': pair[0],
                    'asset2': pair[1],
                    'correlation': pair[2]
                }
                for pair in high_correlations
            ]
        },
        'diversification_details': diversification_details,
        'risk_observations': observations
    }
    
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=2)


def generate_text_report(
    portfolio_return: float,
    portfolio_volatility: float,
    max_drawdown: float,
    diversification_score: float,
    asset_returns: Dict[str, float],
    asset_volatilities: Dict[str, float],
    high_correlations: List[Tuple[str, str, float]],
    diversification_details: Dict[str, float],
    observations: List[str],
    output_path: Path
) -> None:
    """
    Generate human-readable text report.
    
    Args:
        portfolio_return: Annualized portfolio return
        portfolio_volatility: Annualized portfolio volatility
        max_drawdown: Maximum drawdown
        diversification_score: Overall diversification score
        asset_returns: Dictionary of annualized returns per asset
        asset_volatilities: Dictionary of annualized volatilities per asset
        high_correlations: List of highly correlated asset pairs
        diversification_details: Detailed diversification metrics
        observations: List of risk observations
        output_path: Path to save text report
    """
    lines = []
    lines.append("=" * 70)
    lines.append("PORTFOLIO RISK & DIVERSIFICATION ANALYSIS REPORT")
    lines.append("=" * 70)
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")
    
    # Portfolio Summary
    lines.append("PORTFOLIO SUMMARY")
    lines.append("-" * 70)
    lines.append(f"Annualized Return:        {portfolio_return:>10.2%}")
    lines.append(f"Annualized Volatility:    {portfolio_volatility:>10.2%}")
    lines.append(f"Maximum Drawdown:         {max_drawdown:>10.2%}")
    lines.append(f"Diversification Score:    {diversification_score:>10.1f}/100")
    lines.append("")
    
    # Asset Returns
    lines.append("ASSET RETURNS (Annualized)")
    lines.append("-" * 70)
    for asset, ret in sorted(asset_returns.items()):
        lines.append(f"  {asset:10s}: {ret:>10.2%}")
    lines.append("")
    
    # Asset Volatilities
    lines.append("ASSET VOLATILITIES (Annualized)")
    lines.append("-" * 70)
    for asset, vol in sorted(asset_volatilities.items()):
        lines.append(f"  {asset:10s}: {vol:>10.2%}")
    lines.append("")
    
    # Diversification Details
    lines.append("DIVERSIFICATION METRICS")
    lines.append("-" * 70)
    lines.append(f"  Overall Score:          {diversification_details['overall']:>10.1f}/100")
    lines.append(f"  Concentration Score:     {diversification_details['concentration_score']:>10.1f}/100")
    lines.append(f"  Correlation Score:      {diversification_details['correlation_score']:>10.1f}/100")
    lines.append(f"  Herfindahl Index (HHI): {diversification_details['hhi']:>10.4f}")
    lines.append("")
    
    # High Correlations
    if high_correlations:
        lines.append("HIGH CORRELATIONS (>0.7)")
        lines.append("-" * 70)
        for asset1, asset2, corr in high_correlations[:10]:  # Top 10
            lines.append(f"  {asset1} <-> {asset2}: {corr:>6.3f}")
        lines.append("")
    
    # Risk Observations
    lines.append("KEY RISK OBSERVATIONS")
    lines.append("-" * 70)
    for i, obs in enumerate(observations, 1):
        lines.append(f"  {i}. {obs}")
    lines.append("")
    
    lines.append("=" * 70)
    
    with open(output_path, 'w') as f:
        f.write('\n'.join(lines))

