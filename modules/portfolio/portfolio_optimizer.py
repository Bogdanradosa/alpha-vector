"""
Portfolio optimization using various methods
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Tuple, Callable
import logging
from scipy.optimize import minimize
import warnings

class PortfolioOptimizer:
    """Advanced portfolio optimization methods"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def mean_variance_optimization(self, 
                                 expected_returns: pd.Series,
                                 covariance_matrix: pd.DataFrame,
                                 risk_aversion: float = 1.0,
                                 constraints: Optional[Dict[str, Any]] = None) -> pd.Series:
        """
        Mean-variance optimization (Markowitz)
        
        Args:
            expected_returns: Expected returns for each asset
            covariance_matrix: Covariance matrix of returns
            risk_aversion: Risk aversion parameter (higher = more risk averse)
            constraints: Portfolio constraints
            
        Returns:
            Series with optimal weights
        """
        if expected_returns.empty or covariance_matrix.empty:
            return pd.Series(dtype=float)
        
        n_assets = len(expected_returns)
        
        # Objective function: maximize utility = expected return - (risk_aversion/2) * variance
        def objective(weights):
            portfolio_return = np.dot(weights, expected_returns)
            portfolio_variance = np.dot(weights, np.dot(covariance_matrix, weights))
            return -(portfolio_return - (risk_aversion / 2) * portfolio_variance)
        
        # Constraints
        constraints_list = [{'type': 'eq', 'fun': lambda x: np.sum(x) - 1}]  # Weights sum to 1
        
        # Bounds (long-only by default)
        bounds = [(0, 1) for _ in range(n_assets)]
        
        # Apply custom constraints
        if constraints:
            max_weight = constraints.get('max_weight', 1.0)
            min_weight = constraints.get('min_weight', 0.0)
            bounds = [(min_weight, max_weight) for _ in range(n_assets)]
            
            # Sector constraints (simplified)
            if 'sector_constraints' in constraints:
                # This would require more complex constraint implementation
                pass
        
        # Initial guess (equal weights)
        x0 = np.array([1.0 / n_assets] * n_assets)
        
        try:
            result = minimize(objective, x0, method='SLSQP', bounds=bounds, constraints=constraints_list)
            
            if result.success:
                weights = pd.Series(result.x, index=expected_returns.index, name='weight')
                self.logger.info(f"Mean-variance optimization successful for {len(weights)} assets")
                return weights
            else:
                self.logger.warning("Mean-variance optimization failed, using equal weights")
                return pd.Series(1.0 / n_assets, index=expected_returns.index, name='weight')
                
        except Exception as e:
            self.logger.error(f"Error in mean-variance optimization: {e}")
            return pd.Series(1.0 / n_assets, index=expected_returns.index, name='weight')
    
    def minimum_variance_portfolio(self, 
                                 covariance_matrix: pd.DataFrame,
                                 constraints: Optional[Dict[str, Any]] = None) -> pd.Series:
        """
        Minimum variance portfolio optimization
        
        Args:
            covariance_matrix: Covariance matrix of returns
            constraints: Portfolio constraints
            
        Returns:
            Series with minimum variance weights
        """
        if covariance_matrix.empty:
            return pd.Series(dtype=float)
        
        n_assets = len(covariance_matrix)
        
        # Objective function: minimize portfolio variance
        def objective(weights):
            return np.dot(weights, np.dot(covariance_matrix, weights))
        
        # Constraints
        constraints_list = [{'type': 'eq', 'fun': lambda x: np.sum(x) - 1}]
        
        # Bounds
        bounds = [(0, 1) for _ in range(n_assets)]
        
        if constraints:
            max_weight = constraints.get('max_weight', 1.0)
            min_weight = constraints.get('min_weight', 0.0)
            bounds = [(min_weight, max_weight) for _ in range(n_assets)]
        
        # Initial guess
        x0 = np.array([1.0 / n_assets] * n_assets)
        
        try:
            result = minimize(objective, x0, method='SLSQP', bounds=bounds, constraints=constraints_list)
            
            if result.success:
                weights = pd.Series(result.x, index=covariance_matrix.index, name='weight')
                self.logger.info(f"Minimum variance optimization successful for {len(weights)} assets")
                return weights
            else:
                self.logger.warning("Minimum variance optimization failed")
                return pd.Series(1.0 / n_assets, index=covariance_matrix.index, name='weight')
                
        except Exception as e:
            self.logger.error(f"Error in minimum variance optimization: {e}")
            return pd.Series(1.0 / n_assets, index=covariance_matrix.index, name='weight')
    
    def maximum_sharpe_portfolio(self, 
                               expected_returns: pd.Series,
                               covariance_matrix: pd.DataFrame,
                               risk_free_rate: float = 0.02,
                               constraints: Optional[Dict[str, Any]] = None) -> pd.Series:
        """
        Maximum Sharpe ratio portfolio optimization
        
        Args:
            expected_returns: Expected returns for each asset
            covariance_matrix: Covariance matrix of returns
            risk_free_rate: Risk-free rate
            constraints: Portfolio constraints
            
        Returns:
            Series with maximum Sharpe ratio weights
        """
        if expected_returns.empty or covariance_matrix.empty:
            return pd.Series(dtype=float)
        
        n_assets = len(expected_returns)
        
        # Objective function: maximize Sharpe ratio = (return - rf) / volatility
        def objective(weights):
            portfolio_return = np.dot(weights, expected_returns)
            portfolio_variance = np.dot(weights, np.dot(covariance_matrix, weights))
            portfolio_volatility = np.sqrt(portfolio_variance)
            
            if portfolio_volatility == 0:
                return -np.inf
            
            sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_volatility
            return -sharpe_ratio  # Negative because we're minimizing
        
        # Constraints
        constraints_list = [{'type': 'eq', 'fun': lambda x: np.sum(x) - 1}]
        
        # Bounds
        bounds = [(0, 1) for _ in range(n_assets)]
        
        if constraints:
            max_weight = constraints.get('max_weight', 1.0)
            min_weight = constraints.get('min_weight', 0.0)
            bounds = [(min_weight, max_weight) for _ in range(n_assets)]
        
        # Initial guess
        x0 = np.array([1.0 / n_assets] * n_assets)
        
        try:
            result = minimize(objective, x0, method='SLSQP', bounds=bounds, constraints=constraints_list)
            
            if result.success:
                weights = pd.Series(result.x, index=expected_returns.index, name='weight')
                self.logger.info(f"Maximum Sharpe optimization successful for {len(weights)} assets")
                return weights
            else:
                self.logger.warning("Maximum Sharpe optimization failed")
                return pd.Series(1.0 / n_assets, index=expected_returns.index, name='weight')
                
        except Exception as e:
            self.logger.error(f"Error in maximum Sharpe optimization: {e}")
            return pd.Series(1.0 / n_assets, index=expected_returns.index, name='weight')
    
    def risk_parity_optimization(self, 
                               covariance_matrix: pd.DataFrame,
                               target_risk_contributions: Optional[pd.Series] = None) -> pd.Series:
        """
        Risk parity portfolio optimization
        
        Args:
            covariance_matrix: Covariance matrix of returns
            target_risk_contributions: Target risk contributions (default: equal)
            
        Returns:
            Series with risk parity weights
        """
        if covariance_matrix.empty:
            return pd.Series(dtype=float)
        
        n_assets = len(covariance_matrix)
        
        if target_risk_contributions is None:
            target_risk_contributions = pd.Series(1.0 / n_assets, index=covariance_matrix.index)
        
        # Objective function: minimize sum of squared deviations from target risk contributions
        def objective(weights):
            portfolio_variance = np.dot(weights, np.dot(covariance_matrix, weights))
            
            if portfolio_variance == 0:
                return np.inf
            
            # Calculate marginal risk contributions
            marginal_contrib = np.dot(covariance_matrix, weights)
            risk_contrib = weights * marginal_contrib / portfolio_variance
            
            # Calculate deviations from target
            deviations = risk_contrib - target_risk_contributions.values
            return np.sum(deviations ** 2)
        
        # Constraints
        constraints_list = [{'type': 'eq', 'fun': lambda x: np.sum(x) - 1}]
        
        # Bounds (long-only)
        bounds = [(0.001, 1) for _ in range(n_assets)]  # Small minimum to avoid division by zero
        
        # Initial guess (inverse volatility)
        volatilities = np.sqrt(np.diag(covariance_matrix))
        x0 = (1 / volatilities) / np.sum(1 / volatilities)
        
        try:
            result = minimize(objective, x0, method='SLSQP', bounds=bounds, constraints=constraints_list)
            
            if result.success:
                weights = pd.Series(result.x, index=covariance_matrix.index, name='weight')
                self.logger.info(f"Risk parity optimization successful for {len(weights)} assets")
                return weights
            else:
                self.logger.warning("Risk parity optimization failed, using inverse volatility")
                inv_vol = 1 / volatilities
                weights = inv_vol / inv_vol.sum()
                return pd.Series(weights, index=covariance_matrix.index, name='weight')
                
        except Exception as e:
            self.logger.error(f"Error in risk parity optimization: {e}")
            # Fall back to inverse volatility
            volatilities = np.sqrt(np.diag(covariance_matrix))
            inv_vol = 1 / volatilities
            weights = inv_vol / inv_vol.sum()
            return pd.Series(weights, index=covariance_matrix.index, name='weight')
    
    def black_litterman_optimization(self, 
                                   market_caps: pd.Series,
                                   covariance_matrix: pd.DataFrame,
                                   views: Optional[Dict[str, float]] = None,
                                   view_confidence: float = 0.1,
                                   risk_aversion: float = 3.0) -> pd.Series:
        """
        Black-Litterman portfolio optimization
        
        Args:
            market_caps: Market capitalizations for equilibrium returns
            covariance_matrix: Covariance matrix of returns
            views: Dictionary of views {asset: expected_return}
            view_confidence: Confidence in views (lower = more confident)
            risk_aversion: Risk aversion parameter
            
        Returns:
            Series with Black-Litterman weights
        """
        if market_caps.empty or covariance_matrix.empty:
            return pd.Series(dtype=float)
        
        # Market cap weights (equilibrium portfolio)
        market_weights = market_caps / market_caps.sum()
        
        # Implied equilibrium returns
        equilibrium_returns = risk_aversion * np.dot(covariance_matrix, market_weights)
        
        if views is None or not views:
            # No views, return market cap weighted portfolio
            self.logger.info("No views provided, returning market cap weighted portfolio")
            return market_weights
        
        # Incorporate views using Black-Litterman
        try:
            # Create picking matrix P and view vector Q
            view_assets = [asset for asset in views.keys() if asset in market_caps.index]
            if not view_assets:
                return market_weights
            
            n_views = len(view_assets)
            n_assets = len(market_caps)
            
            P = np.zeros((n_views, n_assets))
            Q = np.zeros(n_views)
            
            for i, asset in enumerate(view_assets):
                asset_idx = market_caps.index.get_loc(asset)
                P[i, asset_idx] = 1
                Q[i] = views[asset]
            
            # View uncertainty matrix (simplified)
            omega = np.eye(n_views) * view_confidence
            
            # Black-Litterman formula
            tau = 0.025  # Scaling factor
            
            M1 = np.linalg.inv(tau * covariance_matrix)
            M2 = np.dot(P.T, np.dot(np.linalg.inv(omega), P))
            M3 = np.dot(np.linalg.inv(tau * covariance_matrix), equilibrium_returns)
            M4 = np.dot(P.T, np.dot(np.linalg.inv(omega), Q))
            
            # New expected returns
            new_returns = np.dot(np.linalg.inv(M1 + M2), M3 + M4)
            
            # New covariance matrix
            new_covariance = np.linalg.inv(M1 + M2)
            
            # Optimal portfolio
            optimal_weights = np.dot(np.linalg.inv(risk_aversion * new_covariance), new_returns)
            
            # Ensure weights are positive and sum to 1
            optimal_weights = np.maximum(optimal_weights, 0)
            optimal_weights = optimal_weights / np.sum(optimal_weights)
            
            weights = pd.Series(optimal_weights, index=market_caps.index, name='weight')
            self.logger.info(f"Black-Litterman optimization successful with {len(view_assets)} views")
            return weights
            
        except Exception as e:
            self.logger.error(f"Error in Black-Litterman optimization: {e}")
            return market_weights
    
    def factor_based_optimization(self, 
                                factor_loadings: pd.DataFrame,
                                factor_expected_returns: pd.Series,
                                factor_covariance: pd.DataFrame,
                                specific_risk: pd.Series,
                                constraints: Optional[Dict[str, Any]] = None) -> pd.Series:
        """
        Factor-based portfolio optimization
        
        Args:
            factor_loadings: Factor loadings for each asset
            factor_expected_returns: Expected returns for each factor
            factor_covariance: Covariance matrix of factors
            specific_risk: Specific (idiosyncratic) risk for each asset
            constraints: Portfolio constraints
            
        Returns:
            Series with factor-based optimal weights
        """
        if factor_loadings.empty or factor_expected_returns.empty:
            return pd.Series(dtype=float)
        
        n_assets = len(factor_loadings)
        
        # Calculate expected returns and covariance matrix from factor model
        expected_returns = np.dot(factor_loadings, factor_expected_returns)
        
        # Covariance matrix = B * F * B' + D
        # where B is factor loadings, F is factor covariance, D is specific risk
        factor_component = np.dot(factor_loadings, np.dot(factor_covariance, factor_loadings.T))
        specific_component = np.diag(specific_risk ** 2)
        covariance_matrix = factor_component + specific_component
        
        # Use mean-variance optimization with factor-based inputs
        expected_returns_series = pd.Series(expected_returns, index=factor_loadings.index)
        covariance_df = pd.DataFrame(covariance_matrix, 
                                   index=factor_loadings.index, 
                                   columns=factor_loadings.index)
        
        weights = self.mean_variance_optimization(expected_returns_series, covariance_df, 
                                                constraints=constraints)
        
        self.logger.info(f"Factor-based optimization successful for {len(weights)} assets")
        return weights
    
    def robust_optimization(self, 
                          expected_returns: pd.Series,
                          covariance_matrix: pd.DataFrame,
                          uncertainty_set: str = 'box',
                          uncertainty_level: float = 0.1) -> pd.Series:
        """
        Robust portfolio optimization under uncertainty
        
        Args:
            expected_returns: Expected returns for each asset
            covariance_matrix: Covariance matrix of returns
            uncertainty_set: Type of uncertainty set ('box', 'elliptical')
            uncertainty_level: Level of uncertainty
            
        Returns:
            Series with robust optimal weights
        """
        if expected_returns.empty or covariance_matrix.empty:
            return pd.Series(dtype=float)
        
        n_assets = len(expected_returns)
        
        # Simplified robust optimization (worst-case approach)
        if uncertainty_set == 'box':
            # Box uncertainty: returns can deviate by +/- uncertainty_level
            worst_case_returns = expected_returns - uncertainty_level
        elif uncertainty_set == 'elliptical':
            # Elliptical uncertainty: more sophisticated approach
            # For simplicity, we'll use a conservative estimate
            worst_case_returns = expected_returns - uncertainty_level * np.sqrt(np.diag(covariance_matrix))
        else:
            worst_case_returns = expected_returns
        
        # Optimize using worst-case returns
        weights = self.mean_variance_optimization(worst_case_returns, covariance_matrix)
        
        self.logger.info(f"Robust optimization successful for {len(weights)} assets")
        return weights
