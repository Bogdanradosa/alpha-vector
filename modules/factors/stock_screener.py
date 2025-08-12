"""
Stock screening based on factor scores
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Tuple, Union
import logging

class StockScreener:
    """Screen stocks based on factor criteria"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def screen_by_factor_range(self, 
                             factor_data: pd.DataFrame,
                             factor_criteria: Dict[str, Tuple[float, float]]) -> pd.DataFrame:
        """
        Screen stocks by factor value ranges
        
        Args:
            factor_data: DataFrame with factor values
            factor_criteria: Dictionary with factor names and (min, max) tuples
            
        Returns:
            DataFrame with stocks meeting criteria
        """
        if factor_data.empty:
            return pd.DataFrame()
        
        mask = pd.Series(True, index=factor_data.index)
        
        for factor_name, (min_val, max_val) in factor_criteria.items():
            if factor_name not in factor_data.columns:
                self.logger.warning(f"Factor '{factor_name}' not found in data")
                continue
            
            factor_mask = (factor_data[factor_name] >= min_val) & (factor_data[factor_name] <= max_val)
            mask = mask & factor_mask
        
        screened_stocks = factor_data[mask]
        self.logger.info(f"Screened {len(screened_stocks)} stocks from {len(factor_data)} using range criteria")
        
        return screened_stocks
    
    def screen_by_percentile_rank(self, 
                                factor_data: pd.DataFrame,
                                rank_criteria: Dict[str, Tuple[float, float]]) -> pd.DataFrame:
        """
        Screen stocks by percentile ranks
        
        Args:
            factor_data: DataFrame with factor values
            rank_criteria: Dictionary with factor names and (min_percentile, max_percentile) tuples
            
        Returns:
            DataFrame with stocks meeting rank criteria
        """
        if factor_data.empty:
            return pd.DataFrame()
        
        mask = pd.Series(True, index=factor_data.index)
        
        for factor_name, (min_percentile, max_percentile) in rank_criteria.items():
            if factor_name not in factor_data.columns:
                self.logger.warning(f"Factor '{factor_name}' not found in data")
                continue
            
            # Calculate percentile ranks
            percentile_ranks = factor_data[factor_name].rank(pct=True) * 100
            
            rank_mask = (percentile_ranks >= min_percentile) & (percentile_ranks <= max_percentile)
            mask = mask & rank_mask
        
        screened_stocks = factor_data[mask]
        self.logger.info(f"Screened {len(screened_stocks)} stocks from {len(factor_data)} using percentile criteria")
        
        return screened_stocks
    
    def screen_top_n_by_factor(self, 
                             factor_data: pd.DataFrame,
                             factor_name: str,
                             n: int,
                             ascending: bool = False) -> pd.DataFrame:
        """
        Screen top N stocks by a specific factor
        
        Args:
            factor_data: DataFrame with factor values
            factor_name: Name of the factor to rank by
            n: Number of top stocks to return
            ascending: Whether to sort in ascending order (lower is better)
            
        Returns:
            DataFrame with top N stocks
        """
        if factor_name not in factor_data.columns:
            self.logger.error(f"Factor '{factor_name}' not found in data")
            return pd.DataFrame()
        
        # Sort and take top N
        sorted_data = factor_data.sort_values(factor_name, ascending=ascending)
        top_stocks = sorted_data.head(n)
        
        self.logger.info(f"Selected top {len(top_stocks)} stocks by {factor_name}")
        return top_stocks
    
    def screen_by_composite_score(self, 
                                factor_data: pd.DataFrame,
                                score_column: str = 'composite_score',
                                min_score: Optional[float] = None,
                                top_n: Optional[int] = None) -> pd.DataFrame:
        """
        Screen stocks by composite score
        
        Args:
            factor_data: DataFrame with factor values and scores
            score_column: Name of the composite score column
            min_score: Minimum score threshold
            top_n: Number of top stocks to return
            
        Returns:
            DataFrame with stocks meeting score criteria
        """
        if score_column not in factor_data.columns:
            self.logger.error(f"Score column '{score_column}' not found in data")
            return pd.DataFrame()
        
        screened_data = factor_data.copy()
        
        # Apply minimum score filter
        if min_score is not None:
            screened_data = screened_data[screened_data[score_column] >= min_score]
        
        # Sort by score (higher is better)
        screened_data = screened_data.sort_values(score_column, ascending=False)
        
        # Take top N if specified
        if top_n is not None:
            screened_data = screened_data.head(top_n)
        
        self.logger.info(f"Screened {len(screened_data)} stocks by composite score")
        return screened_data
    
    def screen_by_multiple_factors(self, 
                                 factor_data: pd.DataFrame,
                                 screening_rules: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Screen stocks using multiple factor rules
        
        Args:
            factor_data: DataFrame with factor values
            screening_rules: List of screening rule dictionaries
                Each rule should have: {'factor': str, 'operator': str, 'value': float}
                Operators: '>', '<', '>=', '<=', '==', '!='
            
        Returns:
            DataFrame with stocks meeting all criteria
        """
        if factor_data.empty:
            return pd.DataFrame()
        
        mask = pd.Series(True, index=factor_data.index)
        
        for rule in screening_rules:
            factor_name = rule.get('factor')
            operator = rule.get('operator')
            value = rule.get('value')
            
            if not all([factor_name, operator, value is not None]):
                self.logger.warning(f"Invalid screening rule: {rule}")
                continue
            
            if factor_name not in factor_data.columns:
                self.logger.warning(f"Factor '{factor_name}' not found in data")
                continue
            
            factor_series = factor_data[factor_name]
            
            # Apply operator
            if operator == '>':
                rule_mask = factor_series > value
            elif operator == '<':
                rule_mask = factor_series < value
            elif operator == '>=':
                rule_mask = factor_series >= value
            elif operator == '<=':
                rule_mask = factor_series <= value
            elif operator == '==':
                rule_mask = factor_series == value
            elif operator == '!=':
                rule_mask = factor_series != value
            else:
                self.logger.warning(f"Unknown operator: {operator}")
                continue
            
            mask = mask & rule_mask
        
        screened_stocks = factor_data[mask]
        self.logger.info(f"Screened {len(screened_stocks)} stocks from {len(factor_data)} using {len(screening_rules)} rules")
        
        return screened_stocks
    
    def screen_by_factor_combination(self, 
                                   factor_results: Dict[str, pd.DataFrame],
                                   combination_rules: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
        """
        Screen stocks using combination of factors from different categories
        
        Args:
            factor_results: Dictionary with factor DataFrames by category
            combination_rules: Rules for each category
                Format: {'value': {'top_percentile': 20}, 'momentum': {'min_score': 0.5}}
            
        Returns:
            DataFrame with stocks meeting combination criteria
        """
        # Get all symbols that appear in all categories
        all_symbols = None
        for category, df in factor_results.items():
            if not df.empty:
                if all_symbols is None:
                    all_symbols = set(df.index)
                else:
                    all_symbols = all_symbols.intersection(set(df.index))
        
        if not all_symbols:
            return pd.DataFrame()
        
        # Apply rules for each category
        valid_symbols = set(all_symbols)
        
        for category, rules in combination_rules.items():
            if category not in factor_results or factor_results[category].empty:
                continue
            
            category_df = factor_results[category]
            category_valid = set()
            
            for rule_type, rule_value in rules.items():
                if rule_type == 'top_percentile':
                    # Get top percentile of stocks
                    score_col = self._get_score_column(category_df, category)
                    if score_col:
                        threshold = category_df[score_col].quantile(1 - rule_value / 100)
                        category_valid.update(
                            category_df[category_df[score_col] >= threshold].index
                        )
                
                elif rule_type == 'min_score':
                    # Minimum score threshold
                    score_col = self._get_score_column(category_df, category)
                    if score_col:
                        category_valid.update(
                            category_df[category_df[score_col] >= rule_value].index
                        )
                
                elif rule_type == 'top_n':
                    # Top N stocks
                    score_col = self._get_score_column(category_df, category)
                    if score_col:
                        top_stocks = category_df.nlargest(rule_value, score_col)
                        category_valid.update(top_stocks.index)
            
            # Intersect with valid symbols
            if category_valid:
                valid_symbols = valid_symbols.intersection(category_valid)
        
        # Create result DataFrame
        if valid_symbols:
            result_data = {}
            for category, df in factor_results.items():
                if not df.empty:
                    score_col = self._get_score_column(df, category)
                    if score_col:
                        result_data[f'{category}_score'] = df[score_col]
            
            if result_data:
                result_df = pd.DataFrame(result_data)
                result_df = result_df.loc[list(valid_symbols)]
                
                # Calculate overall score
                result_df['overall_score'] = result_df.mean(axis=1, skipna=True)
                result_df = result_df.sort_values('overall_score', ascending=False)
                
                self.logger.info(f"Combination screening found {len(result_df)} stocks")
                return result_df
        
        return pd.DataFrame()
    
    def create_factor_based_portfolio(self, 
                                    factor_data: pd.DataFrame,
                                    portfolio_size: int = 30,
                                    score_column: str = 'composite_score',
                                    diversification_rules: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """
        Create a factor-based portfolio with optional diversification rules
        
        Args:
            factor_data: DataFrame with factor values and scores
            portfolio_size: Target portfolio size
            score_column: Column to rank stocks by
            diversification_rules: Optional diversification constraints
            
        Returns:
            DataFrame with portfolio stocks
        """
        if score_column not in factor_data.columns:
            self.logger.error(f"Score column '{score_column}' not found")
            return pd.DataFrame()
        
        # Start with top-ranked stocks
        ranked_stocks = factor_data.sort_values(score_column, ascending=False)
        
        if diversification_rules is None:
            # Simple top N selection
            portfolio = ranked_stocks.head(portfolio_size)
        else:
            # Apply diversification rules
            portfolio = self._apply_diversification_rules(
                ranked_stocks, portfolio_size, diversification_rules
            )
        
        # Add portfolio weights (equal weight for now)
        portfolio['weight'] = 1.0 / len(portfolio)
        
        self.logger.info(f"Created portfolio with {len(portfolio)} stocks")
        return portfolio
    
    def _get_score_column(self, df: pd.DataFrame, category: str) -> Optional[str]:
        """Get the appropriate score column for a factor category"""
        potential_cols = [
            f'{category}_score',
            'composite_score',
            'overall_score',
            'score'
        ]
        
        for col in potential_cols:
            if col in df.columns:
                return col
        
        return None
    
    def _apply_diversification_rules(self, 
                                   ranked_stocks: pd.DataFrame,
                                   portfolio_size: int,
                                   diversification_rules: Dict[str, Any]) -> pd.DataFrame:
        """Apply diversification rules to portfolio selection"""
        portfolio_stocks = []
        
        # Get diversification constraints
        max_sector_weight = diversification_rules.get('max_sector_weight', 0.3)
        max_single_stock_weight = diversification_rules.get('max_single_stock_weight', 0.1)
        sector_column = diversification_rules.get('sector_column', 'sector')
        
        sector_counts = {}
        max_stocks_per_sector = int(portfolio_size * max_sector_weight)
        
        for idx, (symbol, row) in enumerate(ranked_stocks.iterrows()):
            if len(portfolio_stocks) >= portfolio_size:
                break
            
            # Check sector diversification
            if sector_column in row:
                sector = row[sector_column]
                if sector in sector_counts and sector_counts[sector] >= max_stocks_per_sector:
                    continue
                
                sector_counts[sector] = sector_counts.get(sector, 0) + 1
            
            portfolio_stocks.append(symbol)
        
        return ranked_stocks.loc[portfolio_stocks]
