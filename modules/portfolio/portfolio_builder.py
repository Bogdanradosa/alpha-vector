"""
Portfolio construction and building logic
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Tuple
import logging
from datetime import datetime

class PortfolioBuilder:
    """Build factor-based portfolios with various construction methods"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def build_equal_weight_portfolio(self, 
                                   selected_stocks: pd.DataFrame,
                                   portfolio_value: float = 100000) -> pd.DataFrame:
        """
        Build an equal-weighted portfolio
        
        Args:
            selected_stocks: DataFrame with selected stocks and their data
            portfolio_value: Total portfolio value
            
        Returns:
            DataFrame with portfolio positions
        """
        if selected_stocks.empty:
            return pd.DataFrame()
        
        n_stocks = len(selected_stocks)
        weight_per_stock = 1.0 / n_stocks
        value_per_stock = portfolio_value * weight_per_stock
        
        portfolio = pd.DataFrame(index=selected_stocks.index)
        portfolio['weight'] = weight_per_stock
        portfolio['value'] = value_per_stock
        portfolio['portfolio_date'] = datetime.now().isoformat()
        
        self.logger.info(f"Built equal-weight portfolio with {n_stocks} stocks")
        return portfolio
    
    def build_score_weighted_portfolio(self, 
                                     selected_stocks: pd.DataFrame,
                                     score_column: str,
                                     portfolio_value: float = 100000,
                                     max_weight: float = 0.1) -> pd.DataFrame:
        """
        Build a portfolio weighted by factor scores
        
        Args:
            selected_stocks: DataFrame with selected stocks and scores
            score_column: Column name containing scores for weighting
            portfolio_value: Total portfolio value
            max_weight: Maximum weight per stock
            
        Returns:
            DataFrame with portfolio positions
        """
        if selected_stocks.empty or score_column not in selected_stocks.columns:
            return pd.DataFrame()
        
        scores = selected_stocks[score_column].copy()
        
        # Handle negative scores by shifting to positive
        if scores.min() <= 0:
            scores = scores - scores.min() + 1
        
        # Calculate raw weights based on scores
        raw_weights = scores / scores.sum()
        
        # Apply maximum weight constraint
        weights = raw_weights.copy()
        
        # Iteratively cap weights and redistribute
        while weights.max() > max_weight:
            excess_mask = weights > max_weight
            excess_weight = (weights[excess_mask] - max_weight).sum()
            
            # Cap the excess weights
            weights[excess_mask] = max_weight
            
            # Redistribute excess to remaining stocks
            remaining_mask = ~excess_mask
            if remaining_mask.sum() > 0:
                remaining_capacity = (max_weight - weights[remaining_mask]).clip(lower=0)
                total_capacity = remaining_capacity.sum()
                
                if total_capacity > 0:
                    redistribution = excess_weight * (remaining_capacity / total_capacity)
                    weights[remaining_mask] += redistribution
                else:
                    break
        
        # Normalize weights to sum to 1
        weights = weights / weights.sum()
        
        portfolio = pd.DataFrame(index=selected_stocks.index)
        portfolio['weight'] = weights
        portfolio['value'] = weights * portfolio_value
        portfolio['score'] = selected_stocks[score_column]
        portfolio['portfolio_date'] = datetime.now().isoformat()
        
        self.logger.info(f"Built score-weighted portfolio with {len(portfolio)} stocks")
        return portfolio
    
    def build_risk_parity_portfolio(self, 
                                  selected_stocks: pd.DataFrame,
                                  price_data: Dict[str, pd.DataFrame],
                                  portfolio_value: float = 100000,
                                  lookback_days: int = 252) -> pd.DataFrame:
        """
        Build a risk parity portfolio (equal risk contribution)
        
        Args:
            selected_stocks: DataFrame with selected stocks
            price_data: Dictionary of price DataFrames
            portfolio_value: Total portfolio value
            lookback_days: Days to look back for volatility calculation
            
        Returns:
            DataFrame with portfolio positions
        """
        if selected_stocks.empty:
            return pd.DataFrame()
        
        # Calculate volatilities
        volatilities = {}
        
        for symbol in selected_stocks.index:
            if symbol in price_data and not price_data[symbol].empty:
                prices = price_data[symbol]['Close'].tail(lookback_days)
                returns = prices.pct_change().dropna()
                
                if len(returns) > 20:  # Need sufficient data
                    vol = returns.std() * np.sqrt(252)  # Annualized volatility
                    volatilities[symbol] = vol
        
        if not volatilities:
            # Fall back to equal weights if no volatility data
            return self.build_equal_weight_portfolio(selected_stocks, portfolio_value)
        
        # Calculate inverse volatility weights
        vol_series = pd.Series(volatilities)
        inverse_vol = 1 / vol_series
        weights = inverse_vol / inverse_vol.sum()
        
        portfolio = pd.DataFrame(index=weights.index)
        portfolio['weight'] = weights
        portfolio['value'] = weights * portfolio_value
        portfolio['volatility'] = vol_series
        portfolio['portfolio_date'] = datetime.now().isoformat()
        
        self.logger.info(f"Built risk parity portfolio with {len(portfolio)} stocks")
        return portfolio
    
    def build_factor_tilted_portfolio(self, 
                                    selected_stocks: pd.DataFrame,
                                    factor_loadings: pd.DataFrame,
                                    factor_targets: Dict[str, float],
                                    portfolio_value: float = 100000) -> pd.DataFrame:
        """
        Build a portfolio tilted towards specific factor exposures
        
        Args:
            selected_stocks: DataFrame with selected stocks
            factor_loadings: DataFrame with factor loadings for each stock
            factor_targets: Target factor exposures
            portfolio_value: Total portfolio value
            
        Returns:
            DataFrame with portfolio positions
        """
        if selected_stocks.empty or factor_loadings.empty:
            return pd.DataFrame()
        
        # Get common stocks
        common_stocks = selected_stocks.index.intersection(factor_loadings.index)
        if len(common_stocks) == 0:
            return pd.DataFrame()
        
        # Simple factor tilting: weight by factor alignment
        weights = pd.Series(0.0, index=common_stocks)
        
        for factor, target in factor_targets.items():
            if factor in factor_loadings.columns:
                factor_scores = factor_loadings.loc[common_stocks, factor]
                
                # Weight by alignment with target
                if target > 0:
                    # Want positive exposure
                    alignment = factor_scores.clip(lower=0)
                else:
                    # Want negative exposure
                    alignment = (-factor_scores).clip(lower=0)
                
                weights += alignment
        
        # Normalize weights
        if weights.sum() > 0:
            weights = weights / weights.sum()
        else:
            # Fall back to equal weights
            weights = pd.Series(1.0 / len(common_stocks), index=common_stocks)
        
        portfolio = pd.DataFrame(index=weights.index)
        portfolio['weight'] = weights
        portfolio['value'] = weights * portfolio_value
        portfolio['portfolio_date'] = datetime.now().isoformat()
        
        # Add factor exposures
        for factor in factor_targets.keys():
            if factor in factor_loadings.columns:
                portfolio[f'{factor}_exposure'] = factor_loadings.loc[weights.index, factor]
        
        self.logger.info(f"Built factor-tilted portfolio with {len(portfolio)} stocks")
        return portfolio
    
    def build_constrained_portfolio(self, 
                                  selected_stocks: pd.DataFrame,
                                  score_column: str,
                                  constraints: Dict[str, Any],
                                  portfolio_value: float = 100000) -> pd.DataFrame:
        """
        Build a portfolio with various constraints
        
        Args:
            selected_stocks: DataFrame with selected stocks and metadata
            score_column: Column for scoring/weighting
            constraints: Dictionary of constraints
            portfolio_value: Total portfolio value
            
        Returns:
            DataFrame with portfolio positions
        """
        if selected_stocks.empty or score_column not in selected_stocks.columns:
            return pd.DataFrame()
        
        # Extract constraints
        max_weight = constraints.get('max_weight', 0.1)
        min_weight = constraints.get('min_weight', 0.01)
        max_sector_weight = constraints.get('max_sector_weight', 0.3)
        sector_column = constraints.get('sector_column', 'sector')
        max_stocks = constraints.get('max_stocks', len(selected_stocks))
        
        # Start with top stocks by score
        sorted_stocks = selected_stocks.sort_values(score_column, ascending=False)
        
        # Apply stock count constraint
        if max_stocks < len(sorted_stocks):
            sorted_stocks = sorted_stocks.head(max_stocks)
        
        # Initialize portfolio
        portfolio_stocks = []
        sector_weights = {}
        
        for symbol, row in sorted_stocks.iterrows():
            # Check sector constraint
            if sector_column in row:
                sector = row[sector_column]
                current_sector_weight = sector_weights.get(sector, 0)
                
                # Estimate weight this stock would get
                estimated_weight = max(min_weight, 1.0 / len(sorted_stocks))
                
                if current_sector_weight + estimated_weight > max_sector_weight:
                    continue  # Skip this stock due to sector constraint
                
                sector_weights[sector] = current_sector_weight + estimated_weight
            
            portfolio_stocks.append(symbol)
        
        if not portfolio_stocks:
            return pd.DataFrame()
        
        # Build portfolio with remaining stocks
        portfolio_data = selected_stocks.loc[portfolio_stocks]
        
        # Calculate weights based on scores
        scores = portfolio_data[score_column]
        if scores.min() <= 0:
            scores = scores - scores.min() + 1
        
        raw_weights = scores / scores.sum()
        
        # Apply weight constraints
        weights = raw_weights.clip(lower=min_weight, upper=max_weight)
        weights = weights / weights.sum()  # Renormalize
        
        portfolio = pd.DataFrame(index=portfolio_stocks)
        portfolio['weight'] = weights
        portfolio['value'] = weights * portfolio_value
        portfolio['score'] = portfolio_data[score_column]
        
        if sector_column in portfolio_data.columns:
            portfolio['sector'] = portfolio_data[sector_column]
        
        portfolio['portfolio_date'] = datetime.now().isoformat()
        
        self.logger.info(f"Built constrained portfolio with {len(portfolio)} stocks")
        return portfolio
    
    def build_long_short_portfolio(self, 
                                 all_stocks: pd.DataFrame,
                                 score_column: str,
                                 long_pct: float = 0.6,
                                 short_pct: float = 0.4,
                                 portfolio_value: float = 100000) -> Dict[str, pd.DataFrame]:
        """
        Build a long-short portfolio
        
        Args:
            all_stocks: DataFrame with all stocks and scores
            score_column: Column for ranking stocks
            long_pct: Percentage of portfolio value for long positions
            short_pct: Percentage of portfolio value for short positions
            portfolio_value: Total portfolio value
            
        Returns:
            Dictionary with 'long' and 'short' portfolio DataFrames
        """
        if all_stocks.empty or score_column not in all_stocks.columns:
            return {'long': pd.DataFrame(), 'short': pd.DataFrame()}
        
        sorted_stocks = all_stocks.sort_values(score_column, ascending=False)
        
        # Determine long and short positions
        n_stocks = len(sorted_stocks)
        n_long = max(1, n_stocks // 4)  # Top quartile for long
        n_short = max(1, n_stocks // 4)  # Bottom quartile for short
        
        long_stocks = sorted_stocks.head(n_long)
        short_stocks = sorted_stocks.tail(n_short)
        
        # Build long portfolio
        long_portfolio = self.build_equal_weight_portfolio(
            long_stocks, portfolio_value * long_pct
        )
        long_portfolio['position_type'] = 'long'
        
        # Build short portfolio
        short_portfolio = self.build_equal_weight_portfolio(
            short_stocks, portfolio_value * short_pct
        )
        short_portfolio['position_type'] = 'short'
        short_portfolio['value'] = -short_portfolio['value']  # Negative for short
        
        self.logger.info(f"Built long-short portfolio: {len(long_portfolio)} long, {len(short_portfolio)} short")
        
        return {
            'long': long_portfolio,
            'short': short_portfolio
        }
    
    def validate_portfolio(self, portfolio: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate portfolio construction
        
        Args:
            portfolio: Portfolio DataFrame
            
        Returns:
            Validation results
        """
        validation = {
            'is_valid': True,
            'warnings': [],
            'errors': [],
            'metrics': {}
        }
        
        if portfolio.empty:
            validation['is_valid'] = False
            validation['errors'].append("Portfolio is empty")
            return validation
        
        # Check weights
        if 'weight' in portfolio.columns:
            total_weight = portfolio['weight'].sum()
            validation['metrics']['total_weight'] = total_weight
            
            if abs(total_weight - 1.0) > 0.01:
                validation['warnings'].append(f"Weights sum to {total_weight:.3f}, not 1.0")
            
            max_weight = portfolio['weight'].max()
            min_weight = portfolio['weight'].min()
            validation['metrics']['max_weight'] = max_weight
            validation['metrics']['min_weight'] = min_weight
            
            if max_weight > 0.2:
                validation['warnings'].append(f"Maximum weight is {max_weight:.3f} (>20%)")
            
            if min_weight < 0.005:
                validation['warnings'].append(f"Minimum weight is {min_weight:.3f} (<0.5%)")
        
        # Check for negative values (except in long-short portfolios)
        if 'value' in portfolio.columns:
            negative_values = (portfolio['value'] < 0).sum()
            if negative_values > 0:
                validation['warnings'].append(f"{negative_values} stocks have negative values")
        
        # Portfolio size
        validation['metrics']['portfolio_size'] = len(portfolio)
        
        if len(portfolio) < 10:
            validation['warnings'].append("Portfolio has fewer than 10 stocks")
        elif len(portfolio) > 100:
            validation['warnings'].append("Portfolio has more than 100 stocks")
        
        return validation
