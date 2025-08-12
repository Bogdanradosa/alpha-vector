"""
Monte Carlo simulation engine for strategy validation
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import logging
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

class MonteCarloEngine:
    """
    Monte Carlo simulation engine for investment strategy validation
    """
    
    def __init__(self, n_simulations: int = 1000, confidence_levels: List[float] = [0.05, 0.95]):
        """
        Initialize Monte Carlo engine
        
        Args:
            n_simulations: Number of Monte Carlo simulations to run
            confidence_levels: Confidence levels for VaR calculations
        """
        self.n_simulations = n_simulations
        self.confidence_levels = confidence_levels
        self.logger = logging.getLogger(__name__)
        
    def run_monte_carlo_backtest(self, 
                                strategy_returns: pd.Series,
                                simulation_periods: int = 252,
                                initial_capital: float = 100000) -> Dict[str, Any]:
        """
        Run Monte Carlo simulation on strategy returns
        
        Args:
            strategy_returns: Historical strategy returns
            simulation_periods: Number of periods to simulate (252 = 1 year)
            initial_capital: Starting capital for simulations
            
        Returns:
            Dictionary with Monte Carlo results
        """
        self.logger.info(f"Running {self.n_simulations} Monte Carlo simulations")
        
        # Calculate return statistics
        mean_return = strategy_returns.mean()
        std_return = strategy_returns.std()
        
        # Run simulations
        simulation_results = []
        final_values = []
        
        for i in range(self.n_simulations):
            # Generate random returns
            random_returns = np.random.normal(mean_return, std_return, simulation_periods)
            
            # Calculate portfolio evolution
            portfolio_values = [initial_capital]
            current_value = initial_capital
            
            for ret in random_returns:
                current_value *= (1 + ret)
                portfolio_values.append(current_value)
            
            simulation_results.append(portfolio_values)
            final_values.append(current_value)
        
        # Convert to DataFrame
        simulations_df = pd.DataFrame(simulation_results).T
        
        # Calculate statistics
        final_values = np.array(final_values)
        
        # Value at Risk (VaR) calculations
        var_results = {}
        for conf_level in self.confidence_levels:
            var_value = np.percentile(final_values, conf_level * 100)
            var_results[f'VaR_{int(conf_level*100)}'] = var_value
        
        # Expected Shortfall (Conditional VaR)
        var_5 = np.percentile(final_values, 5)
        expected_shortfall = final_values[final_values <= var_5].mean()
        
        # Probability of loss
        prob_loss = (final_values < initial_capital).mean()
        
        # Return statistics
        total_returns = (final_values - initial_capital) / initial_capital
        
        results = {
            'simulations_df': simulations_df,
            'final_values': final_values,
            'statistics': {
                'mean_final_value': final_values.mean(),
                'median_final_value': np.median(final_values),
                'std_final_value': final_values.std(),
                'min_final_value': final_values.min(),
                'max_final_value': final_values.max(),
                'mean_return': total_returns.mean(),
                'median_return': np.median(total_returns),
                'std_return': total_returns.std(),
                'probability_of_loss': prob_loss,
                'expected_shortfall': expected_shortfall,
                **var_results
            }
        }
        
        return results
    
    def bootstrap_strategy_performance(self, 
                                     strategy_returns: pd.Series,
                                     block_size: int = 22,
                                     n_bootstrap: int = 1000) -> Dict[str, Any]:
        """
        Bootstrap analysis of strategy performance
        
        Args:
            strategy_returns: Historical strategy returns
            block_size: Block size for block bootstrap (22 = ~1 month)
            n_bootstrap: Number of bootstrap samples
            
        Returns:
            Bootstrap analysis results
        """
        self.logger.info(f"Running bootstrap analysis with {n_bootstrap} samples")
        
        returns_array = strategy_returns.dropna().values
        n_periods = len(returns_array)
        
        bootstrap_metrics = {
            'annual_returns': [],
            'volatilities': [],
            'sharpe_ratios': [],
            'max_drawdowns': []
        }
        
        for i in range(n_bootstrap):
            # Block bootstrap sampling
            bootstrap_returns = self._block_bootstrap_sample(returns_array, block_size)
            
            # Calculate metrics
            annual_return = bootstrap_returns.mean() * 252
            volatility = bootstrap_returns.std() * np.sqrt(252)
            sharpe_ratio = annual_return / volatility if volatility > 0 else 0
            
            # Calculate max drawdown
            cumulative = (1 + bootstrap_returns).cumprod()
            rolling_max = np.maximum.accumulate(cumulative)
            drawdown = (cumulative - rolling_max) / rolling_max
            max_drawdown = drawdown.min()
            
            bootstrap_metrics['annual_returns'].append(annual_return)
            bootstrap_metrics['volatilities'].append(volatility)
            bootstrap_metrics['sharpe_ratios'].append(sharpe_ratio)
            bootstrap_metrics['max_drawdowns'].append(max_drawdown)
        
        # Calculate confidence intervals
        confidence_intervals = {}
        for metric, values in bootstrap_metrics.items():
            values = np.array(values)
            confidence_intervals[metric] = {
                'mean': values.mean(),
                'std': values.std(),
                'ci_5': np.percentile(values, 5),
                'ci_95': np.percentile(values, 95),
                'ci_25': np.percentile(values, 25),
                'ci_75': np.percentile(values, 75)
            }
        
        return {
            'bootstrap_metrics': bootstrap_metrics,
            'confidence_intervals': confidence_intervals
        }
    
    def _block_bootstrap_sample(self, returns: np.ndarray, block_size: int) -> np.ndarray:
        """Generate block bootstrap sample"""
        n_periods = len(returns)
        n_blocks = int(np.ceil(n_periods / block_size))
        
        bootstrap_sample = []
        
        for _ in range(n_blocks):
            # Random starting point
            start_idx = np.random.randint(0, max(1, n_periods - block_size + 1))
            end_idx = min(start_idx + block_size, n_periods)
            
            block = returns[start_idx:end_idx]
            bootstrap_sample.extend(block)
        
        # Trim to original length
        return np.array(bootstrap_sample[:n_periods])
    
    def stress_test_scenarios(self, 
                            strategy_returns: pd.Series,
                            scenarios: Optional[Dict[str, Dict]] = None) -> Dict[str, Any]:
        """
        Run stress test scenarios on strategy
        
        Args:
            strategy_returns: Historical strategy returns
            scenarios: Custom stress scenarios
            
        Returns:
            Stress test results
        """
        if scenarios is None:
            scenarios = self._get_default_stress_scenarios()
        
        stress_results = {}
        
        for scenario_name, scenario_params in scenarios.items():
            self.logger.info(f"Running stress test: {scenario_name}")
            
            # Apply stress scenario
            stressed_returns = self._apply_stress_scenario(strategy_returns, scenario_params)
            
            # Calculate performance under stress
            cumulative_return = (1 + stressed_returns).prod() - 1
            volatility = stressed_returns.std() * np.sqrt(252)
            max_drawdown = self._calculate_max_drawdown(stressed_returns)
            
            stress_results[scenario_name] = {
                'cumulative_return': cumulative_return,
                'volatility': volatility,
                'max_drawdown': max_drawdown,
                'worst_month': stressed_returns.min(),
                'best_month': stressed_returns.max()
            }
        
        return stress_results
    
    def _get_default_stress_scenarios(self) -> Dict[str, Dict]:
        """Define default stress test scenarios"""
        return {
            'market_crash': {
                'type': 'shock',
                'magnitude': -0.20,  # 20% drop
                'duration': 5  # 5 periods
            },
            'high_volatility': {
                'type': 'volatility_increase',
                'multiplier': 2.0  # Double volatility
            },
            'bear_market': {
                'type': 'trend',
                'drift': -0.001,  # Negative drift
                'duration': 60  # 60 periods
            },
            'flash_crash': {
                'type': 'shock',
                'magnitude': -0.10,  # 10% drop
                'duration': 1  # 1 period
            }
        }
    
    def _apply_stress_scenario(self, returns: pd.Series, scenario: Dict) -> pd.Series:
        """Apply stress scenario to returns"""
        stressed_returns = returns.copy()
        
        if scenario['type'] == 'shock':
            # Apply sudden shock
            shock_periods = min(scenario['duration'], len(returns))
            shock_per_period = scenario['magnitude'] / shock_periods
            
            for i in range(shock_periods):
                stressed_returns.iloc[i] += shock_per_period
                
        elif scenario['type'] == 'volatility_increase':
            # Increase volatility
            mean_return = returns.mean()
            excess_returns = returns - mean_return
            stressed_returns = mean_return + excess_returns * scenario['multiplier']
            
        elif scenario['type'] == 'trend':
            # Apply negative trend
            trend_periods = min(scenario['duration'], len(returns))
            for i in range(trend_periods):
                stressed_returns.iloc[i] += scenario['drift']
        
        return stressed_returns
    
    def _calculate_max_drawdown(self, returns: pd.Series) -> float:
        """Calculate maximum drawdown"""
        cumulative = (1 + returns).cumprod()
        rolling_max = cumulative.expanding().max()
        drawdown = (cumulative - rolling_max) / rolling_max
        return drawdown.min()
