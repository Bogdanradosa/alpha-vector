"""
Strategy framework for factor-based investment strategies
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
import logging
import sys
sys.path.append('..')
from factors.factor_engine import FactorEngine

class StrategyFramework:
    """
    Framework for creating and backtesting factor-based investment strategies
    """
    
    def __init__(self, factor_engine: FactorEngine):
        """
        Initialize strategy framework
        
        Args:
            factor_engine: Factor calculation engine
        """
        self.factor_engine = factor_engine
        self.logger = logging.getLogger(__name__)
        
    def create_factor_strategy(self, 
                             strategy_config: Dict[str, Any],
                             price_data: Dict[str, pd.DataFrame],
                             fundamental_data: Dict[str, Dict]) -> pd.DataFrame:
        """
        Create factor-based investment strategy
        
        Args:
            strategy_config: Strategy configuration
            price_data: Price data for stocks
            fundamental_data: Fundamental data for stocks
            
        Returns:
            DataFrame with strategy weights over time
        """
        self.logger.info(f"Creating factor strategy: {strategy_config.get('name', 'Unnamed')}")
        
        # Calculate factors
        factor_results = self.factor_engine.calculate_all_factors(price_data, fundamental_data)
        
        if not factor_results:
            self.logger.error("No factor results available")
            return pd.DataFrame()
        
        # Generate strategy signals based on configuration
        strategy_weights = self._generate_strategy_signals(factor_results, strategy_config)
        
        return strategy_weights
    
    def _generate_strategy_signals(self, 
                                 factor_results: Dict[str, pd.DataFrame],
                                 config: Dict[str, Any]) -> pd.DataFrame:
        """Generate strategy signals from factor results"""
        
        strategy_type = config.get('type', 'long_only')
        rebalance_freq = config.get('rebalance_frequency', 'monthly')
        
        if strategy_type == 'momentum_value':
            return self._momentum_value_strategy(factor_results, config)
        elif strategy_type == 'pure_momentum':
            return self._pure_momentum_strategy(factor_results, config)
        elif strategy_type == 'pure_value':
            return self._pure_value_strategy(factor_results, config)
        elif strategy_type == 'multi_factor':
            return self._multi_factor_strategy(factor_results, config)
        else:
            return self._equal_weight_strategy(factor_results, config)
    
    def _momentum_value_strategy(self, 
                               factor_results: Dict[str, pd.DataFrame],
                               config: Dict[str, Any]) -> pd.DataFrame:
        """Momentum + Value combined strategy"""
        
        # Get factor data
        momentum_df = factor_results.get('momentum', pd.DataFrame())
        value_df = factor_results.get('value', pd.DataFrame())
        
        if momentum_df.empty or value_df.empty:
            self.logger.warning("Missing momentum or value factors")
            return pd.DataFrame()
        
        # Combine factors
        combined_scores = pd.DataFrame(index=momentum_df.index)
        
        # Momentum weight
        momentum_weight = config.get('momentum_weight', 0.6)
        value_weight = config.get('value_weight', 0.4)
        
        if 'overall_momentum_score' in momentum_df.columns:
            combined_scores['momentum'] = momentum_df['overall_momentum_score']
        elif 'momentum_score' in momentum_df.columns:
            combined_scores['momentum'] = momentum_df['momentum_score']
        else:
            combined_scores['momentum'] = 0
        
        if 'value_score' in value_df.columns:
            combined_scores['value'] = value_df['value_score']
        else:
            combined_scores['value'] = 0
        
        # Normalize scores
        combined_scores['momentum'] = self._normalize_scores(combined_scores['momentum'])
        combined_scores['value'] = self._normalize_scores(combined_scores['value'])
        
        # Combined score
        combined_scores['total_score'] = (
            momentum_weight * combined_scores['momentum'] + 
            value_weight * combined_scores['value']
        )
        
        # Generate weights
        return self._scores_to_weights(combined_scores['total_score'], config)
    
    def _pure_momentum_strategy(self, 
                              factor_results: Dict[str, pd.DataFrame],
                              config: Dict[str, Any]) -> pd.DataFrame:
        """Pure momentum strategy"""
        
        momentum_df = factor_results.get('momentum', pd.DataFrame())
        
        if momentum_df.empty:
            return pd.DataFrame()
        
        # Use momentum score
        if 'overall_momentum_score' in momentum_df.columns:
            momentum_scores = momentum_df['overall_momentum_score']
        elif 'momentum_score' in momentum_df.columns:
            momentum_scores = momentum_df['momentum_score']
        else:
            momentum_scores = momentum_df.iloc[:, 0]  # First column
        
        return self._scores_to_weights(momentum_scores, config)
    
    def _pure_value_strategy(self, 
                           factor_results: Dict[str, pd.DataFrame],
                           config: Dict[str, Any]) -> pd.DataFrame:
        """Pure value strategy"""
        
        value_df = factor_results.get('value', pd.DataFrame())
        
        if value_df.empty:
            return pd.DataFrame()
        
        # Use value score (note: for value, lower is better, so invert)
        if 'value_score' in value_df.columns:
            value_scores = -value_df['value_score']  # Invert for value
        else:
            value_scores = value_df.iloc[:, 0]
        
        return self._scores_to_weights(value_scores, config)
    
    def _multi_factor_strategy(self, 
                             factor_results: Dict[str, pd.DataFrame],
                             config: Dict[str, Any]) -> pd.DataFrame:
        """Multi-factor strategy with custom weights"""
        
        factor_weights = config.get('factor_weights', {
            'momentum': 0.4,
            'value': 0.4,
            'quality': 0.2
        })
        
        combined_scores = pd.DataFrame()
        
        for factor_name, weight in factor_weights.items():
            if factor_name in factor_results:
                factor_df = factor_results[factor_name]
                
                # Get main score column
                if f'{factor_name}_score' in factor_df.columns:
                    score_col = f'{factor_name}_score'
                elif 'overall_momentum_score' in factor_df.columns and factor_name == 'momentum':
                    score_col = 'overall_momentum_score'
                else:
                    score_col = factor_df.columns[0]
                
                if combined_scores.empty:
                    combined_scores = pd.DataFrame(index=factor_df.index)
                    combined_scores['total_score'] = 0
                
                # Normalize and add
                normalized_scores = self._normalize_scores(factor_df[score_col])
                
                # For value factors, invert (lower is better)
                if factor_name == 'value':
                    normalized_scores = -normalized_scores
                
                combined_scores['total_score'] += weight * normalized_scores
        
        if combined_scores.empty:
            return pd.DataFrame()
        
        return self._scores_to_weights(combined_scores['total_score'], config)
    
    def _equal_weight_strategy(self, 
                             factor_results: Dict[str, pd.DataFrame],
                             config: Dict[str, Any]) -> pd.DataFrame:
        """Equal weight strategy"""
        
        # Get all available stocks
        all_stocks = set()
        for factor_df in factor_results.values():
            all_stocks.update(factor_df.index)
        
        if not all_stocks:
            return pd.DataFrame()
        
        # Create equal weights
        n_stocks = len(all_stocks)
        equal_weight = 1.0 / n_stocks
        
        weights_df = pd.DataFrame(index=list(all_stocks))
        weights_df['weight'] = equal_weight
        
        return weights_df
    
    def _normalize_scores(self, scores: pd.Series) -> pd.Series:
        """Normalize scores to z-scores"""
        return (scores - scores.mean()) / scores.std()
    
    def _scores_to_weights(self, scores: pd.Series, config: Dict[str, Any]) -> pd.DataFrame:
        """Convert scores to portfolio weights"""

        # Remove NaN scores
        clean_scores = scores.dropna()

        if clean_scores.empty:
            return pd.DataFrame()

        # Get top N stocks
        top_n = config.get('top_n_stocks', 10)
        long_only = config.get('long_only', True)

        if long_only:
            # Long-only strategy
            top_stocks = clean_scores.nlargest(top_n)

            # Equal weight or score-weighted
            if config.get('equal_weight', True):
                weights = pd.Series(1.0 / len(top_stocks), index=top_stocks.index)
            else:
                # Score-weighted (normalize positive scores)
                positive_scores = np.maximum(top_stocks, 0)
                if positive_scores.sum() > 0:
                    weights = positive_scores / positive_scores.sum()
                else:
                    weights = pd.Series(1.0 / len(top_stocks), index=top_stocks.index)
        else:
            # Long-short strategy
            long_stocks = clean_scores.nlargest(top_n // 2)
            short_stocks = clean_scores.nsmallest(top_n // 2)

            # Long weights (positive)
            long_weights = pd.Series(0.5 / len(long_stocks), index=long_stocks.index)

            # Short weights (negative)
            short_weights = pd.Series(-0.5 / len(short_stocks), index=short_stocks.index)

            weights = pd.concat([long_weights, short_weights])

        # Create DataFrame with proper column structure
        weights_df = pd.DataFrame(columns=weights.index)
        weights_df.loc[0] = weights.values

        return weights_df
    
    def get_predefined_strategies(self) -> Dict[str, Dict[str, Any]]:
        """Get predefined strategy configurations"""
        
        return {
            'momentum_value_combo': {
                'name': 'Momentum-Value Combination',
                'type': 'momentum_value',
                'momentum_weight': 0.6,
                'value_weight': 0.4,
                'top_n_stocks': 10,
                'long_only': True,
                'equal_weight': True,
                'rebalance_frequency': 'monthly'
            },
            'pure_momentum': {
                'name': 'Pure Momentum',
                'type': 'pure_momentum',
                'top_n_stocks': 15,
                'long_only': True,
                'equal_weight': False,
                'rebalance_frequency': 'monthly'
            },
            'value_investing': {
                'name': 'Value Investing',
                'type': 'pure_value',
                'top_n_stocks': 20,
                'long_only': True,
                'equal_weight': True,
                'rebalance_frequency': 'quarterly'
            },
            'multi_factor_balanced': {
                'name': 'Multi-Factor Balanced',
                'type': 'multi_factor',
                'factor_weights': {
                    'momentum': 0.4,
                    'value': 0.4,
                    'quality': 0.2
                },
                'top_n_stocks': 12,
                'long_only': True,
                'equal_weight': True,
                'rebalance_frequency': 'monthly'
            },
            'long_short_momentum': {
                'name': 'Long-Short Momentum',
                'type': 'pure_momentum',
                'top_n_stocks': 20,
                'long_only': False,
                'equal_weight': True,
                'rebalance_frequency': 'monthly'
            }
        }
