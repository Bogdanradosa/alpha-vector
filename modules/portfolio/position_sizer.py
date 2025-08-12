"""
Position sizing logic for portfolio construction
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Tuple
import logging

class PositionSizer:
    """Handle position sizing for portfolio construction"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def calculate_equal_weights(self, symbols: List[str]) -> pd.Series:
        """
        Calculate equal weights for a list of symbols
        
        Args:
            symbols: List of stock symbols
            
        Returns:
            Series with equal weights
        """
        if not symbols:
            return pd.Series(dtype=float)
        
        weight = 1.0 / len(symbols)
        weights = pd.Series(weight, index=symbols, name='weight')
        
        self.logger.info(f"Calculated equal weights for {len(symbols)} symbols: {weight:.4f} each")
        return weights
    
    def calculate_market_cap_weights(self, 
                                   market_caps: pd.Series,
                                   max_weight: float = 0.1) -> pd.Series:
        """
        Calculate market cap weighted positions
        
        Args:
            market_caps: Series of market capitalizations
            max_weight: Maximum weight per position
            
        Returns:
            Series with market cap weights
        """
        if market_caps.empty:
            return pd.Series(dtype=float)
        
        # Calculate raw weights
        raw_weights = market_caps / market_caps.sum()
        
        # Apply maximum weight constraint
        weights = raw_weights.clip(upper=max_weight)
        
        # Redistribute excess weight
        excess_weight = (raw_weights - weights).sum()
        if excess_weight > 0:
            # Find stocks that can take more weight
            available_capacity = (max_weight - weights).clip(lower=0)
            total_capacity = available_capacity.sum()
            
            if total_capacity > 0:
                redistribution = excess_weight * (available_capacity / total_capacity)
                weights += redistribution
        
        # Final normalization
        weights = weights / weights.sum()
        
        self.logger.info(f"Calculated market cap weights for {len(weights)} symbols")
        return weights
    
    def calculate_score_weights(self, 
                              scores: pd.Series,
                              weighting_method: str = 'linear',
                              max_weight: float = 0.1) -> pd.Series:
        """
        Calculate weights based on factor scores
        
        Args:
            scores: Series of factor scores
            weighting_method: Method for converting scores to weights ('linear', 'quadratic', 'exponential')
            max_weight: Maximum weight per position
            
        Returns:
            Series with score-based weights
        """
        if scores.empty:
            return pd.Series(dtype=float)
        
        # Handle negative scores
        adjusted_scores = scores.copy()
        if adjusted_scores.min() <= 0:
            adjusted_scores = adjusted_scores - adjusted_scores.min() + 1
        
        # Apply weighting method
        if weighting_method == 'linear':
            weighted_scores = adjusted_scores
        elif weighting_method == 'quadratic':
            weighted_scores = adjusted_scores ** 2
        elif weighting_method == 'exponential':
            # Use softmax-like transformation
            exp_scores = np.exp(adjusted_scores / adjusted_scores.std())
            weighted_scores = exp_scores
        else:
            raise ValueError(f"Unknown weighting method: {weighting_method}")
        
        # Calculate raw weights
        raw_weights = weighted_scores / weighted_scores.sum()
        
        # Apply maximum weight constraint
        weights = self._apply_weight_constraints(raw_weights, max_weight)
        
        self.logger.info(f"Calculated score weights using {weighting_method} method for {len(weights)} symbols")
        return weights
    
    def calculate_risk_parity_weights(self, 
                                    volatilities: pd.Series,
                                    target_risk: Optional[float] = None) -> pd.Series:
        """
        Calculate risk parity weights (equal risk contribution)
        
        Args:
            volatilities: Series of asset volatilities
            target_risk: Target portfolio risk (if None, uses equal risk contribution)
            
        Returns:
            Series with risk parity weights
        """
        if volatilities.empty:
            return pd.Series(dtype=float)
        
        # Inverse volatility weighting (simple risk parity)
        inverse_vol = 1 / volatilities
        weights = inverse_vol / inverse_vol.sum()
        
        self.logger.info(f"Calculated risk parity weights for {len(weights)} symbols")
        return weights
    
    def calculate_minimum_variance_weights(self, 
                                         covariance_matrix: pd.DataFrame) -> pd.Series:
        """
        Calculate minimum variance portfolio weights
        
        Args:
            covariance_matrix: Covariance matrix of returns
            
        Returns:
            Series with minimum variance weights
        """
        if covariance_matrix.empty:
            return pd.Series(dtype=float)
        
        try:
            # Minimum variance portfolio: w = (Σ^-1 * 1) / (1' * Σ^-1 * 1)
            inv_cov = np.linalg.inv(covariance_matrix.values)
            ones = np.ones((len(covariance_matrix), 1))
            
            numerator = inv_cov @ ones
            denominator = ones.T @ inv_cov @ ones
            
            weights = (numerator / denominator).flatten()
            weights = pd.Series(weights, index=covariance_matrix.index, name='weight')
            
            # Ensure non-negative weights (long-only constraint)
            weights = weights.clip(lower=0)
            weights = weights / weights.sum()
            
            self.logger.info(f"Calculated minimum variance weights for {len(weights)} symbols")
            return weights
            
        except np.linalg.LinAlgError:
            self.logger.warning("Covariance matrix is singular, falling back to equal weights")
            return self.calculate_equal_weights(covariance_matrix.index.tolist())
    
    def calculate_maximum_diversification_weights(self, 
                                                volatilities: pd.Series,
                                                correlation_matrix: pd.DataFrame) -> pd.Series:
        """
        Calculate maximum diversification portfolio weights
        
        Args:
            volatilities: Series of asset volatilities
            correlation_matrix: Correlation matrix of returns
            
        Returns:
            Series with maximum diversification weights
        """
        if volatilities.empty or correlation_matrix.empty:
            return pd.Series(dtype=float)
        
        try:
            # Maximum diversification: maximize (w' * σ) / sqrt(w' * Σ * w)
            # This is equivalent to minimum variance of 1/σ weighted assets
            
            # Create covariance matrix from correlation and volatilities
            vol_matrix = np.outer(volatilities, volatilities)
            cov_matrix = correlation_matrix.values * vol_matrix
            
            # Inverse volatility starting point
            inv_vol = 1 / volatilities
            weights = inv_vol / inv_vol.sum()
            
            # Iterative optimization (simplified)
            for _ in range(10):
                portfolio_vol = np.sqrt(weights.T @ cov_matrix @ weights)
                weighted_avg_vol = weights @ volatilities
                
                if portfolio_vol > 0:
                    diversification_ratio = weighted_avg_vol / portfolio_vol
                    
                    # Adjust weights to improve diversification
                    new_weights = weights * (volatilities / portfolio_vol)
                    new_weights = new_weights / new_weights.sum()
                    
                    if np.allclose(weights, new_weights, rtol=1e-4):
                        break
                    
                    weights = new_weights
                else:
                    break
            
            weights = pd.Series(weights, index=volatilities.index, name='weight')
            
            self.logger.info(f"Calculated maximum diversification weights for {len(weights)} symbols")
            return weights
            
        except Exception as e:
            self.logger.warning(f"Error calculating max diversification weights: {e}, falling back to risk parity")
            return self.calculate_risk_parity_weights(volatilities)
    
    def calculate_factor_weighted_positions(self, 
                                          factor_loadings: pd.DataFrame,
                                          factor_weights: Dict[str, float],
                                          max_weight: float = 0.1) -> pd.Series:
        """
        Calculate positions based on factor loadings and desired factor weights
        
        Args:
            factor_loadings: DataFrame with factor loadings for each asset
            factor_weights: Dictionary of desired factor weights
            max_weight: Maximum weight per position
            
        Returns:
            Series with factor-based weights
        """
        if factor_loadings.empty:
            return pd.Series(dtype=float)
        
        # Calculate composite factor scores
        composite_scores = pd.Series(0.0, index=factor_loadings.index)
        
        for factor, weight in factor_weights.items():
            if factor in factor_loadings.columns:
                factor_scores = factor_loadings[factor]
                composite_scores += factor_scores * weight
        
        # Convert scores to weights
        if composite_scores.std() > 0:
            # Standardize scores
            standardized_scores = (composite_scores - composite_scores.mean()) / composite_scores.std()
            
            # Convert to positive weights using softmax-like transformation
            exp_scores = np.exp(standardized_scores - standardized_scores.max())
            raw_weights = exp_scores / exp_scores.sum()
        else:
            # Fall back to equal weights if no variation in scores
            raw_weights = pd.Series(1.0 / len(factor_loadings), index=factor_loadings.index)
        
        # Apply weight constraints
        weights = self._apply_weight_constraints(raw_weights, max_weight)
        
        self.logger.info(f"Calculated factor-weighted positions for {len(weights)} symbols")
        return weights
    
    def calculate_shares_from_weights(self, 
                                    weights: pd.Series,
                                    prices: pd.Series,
                                    portfolio_value: float) -> pd.Series:
        """
        Calculate number of shares from weights and prices
        
        Args:
            weights: Portfolio weights
            prices: Current prices
            portfolio_value: Total portfolio value
            
        Returns:
            Series with number of shares
        """
        if weights.empty or prices.empty:
            return pd.Series(dtype=int)
        
        # Align weights and prices
        common_symbols = weights.index.intersection(prices.index)
        if len(common_symbols) == 0:
            return pd.Series(dtype=int)
        
        aligned_weights = weights.loc[common_symbols]
        aligned_prices = prices.loc[common_symbols]
        
        # Calculate dollar amounts
        dollar_amounts = aligned_weights * portfolio_value
        
        # Calculate shares (rounded down to avoid over-allocation)
        shares = (dollar_amounts / aligned_prices).astype(int)
        
        self.logger.info(f"Calculated shares for {len(shares)} symbols")
        return shares
    
    def _apply_weight_constraints(self, 
                                raw_weights: pd.Series,
                                max_weight: float,
                                min_weight: float = 0.0) -> pd.Series:
        """Apply weight constraints and redistribute excess weight"""
        weights = raw_weights.clip(lower=min_weight, upper=max_weight)
        
        # Redistribute excess weight
        excess_weight = (raw_weights - weights).sum()
        
        if excess_weight > 0:
            # Find positions that can take more weight
            available_capacity = (max_weight - weights).clip(lower=0)
            total_capacity = available_capacity.sum()
            
            if total_capacity > 0:
                redistribution = excess_weight * (available_capacity / total_capacity)
                weights += redistribution
        
        # Final normalization
        if weights.sum() > 0:
            weights = weights / weights.sum()
        
        return weights
    
    def optimize_position_sizes(self, 
                              expected_returns: pd.Series,
                              covariance_matrix: pd.DataFrame,
                              risk_aversion: float = 1.0,
                              constraints: Optional[Dict[str, Any]] = None) -> pd.Series:
        """
        Optimize position sizes using mean-variance optimization
        
        Args:
            expected_returns: Expected returns for each asset
            covariance_matrix: Covariance matrix of returns
            risk_aversion: Risk aversion parameter
            constraints: Additional constraints
            
        Returns:
            Series with optimized weights
        """
        if expected_returns.empty or covariance_matrix.empty:
            return pd.Series(dtype=float)
        
        try:
            # Mean-variance optimization: w = (1/λ) * Σ^-1 * μ
            # where λ is risk aversion, Σ is covariance matrix, μ is expected returns
            
            inv_cov = np.linalg.inv(covariance_matrix.values)
            optimal_weights = (1 / risk_aversion) * (inv_cov @ expected_returns.values)
            
            weights = pd.Series(optimal_weights, index=expected_returns.index, name='weight')
            
            # Apply constraints
            if constraints:
                max_weight = constraints.get('max_weight', 1.0)
                min_weight = constraints.get('min_weight', 0.0)
                weights = self._apply_weight_constraints(weights, max_weight, min_weight)
            else:
                # Ensure non-negative weights and normalize
                weights = weights.clip(lower=0)
                if weights.sum() > 0:
                    weights = weights / weights.sum()
            
            self.logger.info(f"Optimized position sizes for {len(weights)} symbols")
            return weights
            
        except np.linalg.LinAlgError:
            self.logger.warning("Optimization failed, falling back to equal weights")
            return self.calculate_equal_weights(expected_returns.index.tolist())
