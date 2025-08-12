"""
Factor ranking and scoring system
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Tuple
import logging
from scipy import stats

class FactorRanker:
    """Handles factor ranking, scoring, and standardization"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def rank_factors(self, 
                    factor_data: pd.DataFrame, 
                    method: str = 'percentile',
                    ascending_factors: Optional[List[str]] = None,
                    descending_factors: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Rank factors using specified method
        
        Args:
            factor_data: DataFrame with factor values
            method: Ranking method ('percentile', 'z_score', 'min_max')
            ascending_factors: Factors where lower values are better
            descending_factors: Factors where higher values are better
            
        Returns:
            DataFrame with ranked factors
        """
        if factor_data.empty:
            return pd.DataFrame()
        
        ranked_data = factor_data.copy()
        
        # Default factor directions if not specified
        if ascending_factors is None:
            ascending_factors = [
                'price_to_book', 'price_to_earnings', 'price_to_sales', 
                'ev_to_revenue', 'price_to_cash_flow', 'debt_to_equity'
            ]
        
        if descending_factors is None:
            descending_factors = [
                'dividend_yield', 'return_on_equity', 'return_on_assets',
                'gross_profit_margin', 'operating_margin', 'net_profit_margin',
                'current_ratio', 'quick_ratio', 'momentum_score', 'quality_score'
            ]
        
        for column in factor_data.columns:
            if factor_data[column].dtype not in ['float64', 'int64']:
                continue
            
            series = factor_data[column].dropna()
            if len(series) < 2:
                continue
            
            # Determine ranking direction
            ascending = any(factor in column.lower() for factor in ascending_factors)
            
            if method == 'percentile':
                if ascending:
                    # Lower values get higher ranks (better)
                    ranked_series = (1 - series.rank(pct=True)) * 100
                else:
                    # Higher values get higher ranks (better)
                    ranked_series = series.rank(pct=True) * 100
                
                ranked_data[f'{column}_rank'] = ranked_series
            
            elif method == 'z_score':
                z_scores = stats.zscore(series)
                if ascending:
                    z_scores = -z_scores  # Invert for ascending factors
                ranked_data[f'{column}_zscore'] = z_scores
            
            elif method == 'min_max':
                min_val = series.min()
                max_val = series.max()
                
                if max_val != min_val:
                    if ascending:
                        normalized = (max_val - series) / (max_val - min_val)
                    else:
                        normalized = (series - min_val) / (max_val - min_val)
                    
                    ranked_data[f'{column}_normalized'] = normalized * 100
        
        self.logger.info(f"Ranked {len(factor_data.columns)} factors using {method} method")
        return ranked_data
    
    def create_composite_scores(self, 
                              factor_data: pd.DataFrame,
                              factor_weights: Optional[Dict[str, float]] = None,
                              score_method: str = 'weighted_average') -> pd.Series:
        """
        Create composite scores from multiple factors
        
        Args:
            factor_data: DataFrame with factor values or ranks
            factor_weights: Dictionary of factor weights (default: equal weights)
            score_method: Method for combining scores ('weighted_average', 'geometric_mean')
            
        Returns:
            Series with composite scores
        """
        if factor_data.empty:
            return pd.Series(dtype=float)
        
        # Get numeric columns only
        numeric_columns = factor_data.select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_columns:
            self.logger.warning("No numeric columns found for composite scoring")
            return pd.Series(dtype=float)
        
        # Set default equal weights if not provided
        if factor_weights is None:
            factor_weights = {col: 1.0 / len(numeric_columns) for col in numeric_columns}
        
        # Filter weights to only include available columns
        available_weights = {col: weight for col, weight in factor_weights.items() 
                           if col in numeric_columns}
        
        if not available_weights:
            self.logger.warning("No valid factor weights found")
            return pd.Series(dtype=float)
        
        # Normalize weights to sum to 1
        total_weight = sum(available_weights.values())
        if total_weight > 0:
            available_weights = {col: weight / total_weight 
                               for col, weight in available_weights.items()}
        
        if score_method == 'weighted_average':
            composite_scores = pd.Series(0.0, index=factor_data.index)
            
            for factor, weight in available_weights.items():
                factor_values = factor_data[factor].fillna(0)  # Fill NaN with neutral score
                composite_scores += factor_values * weight
        
        elif score_method == 'geometric_mean':
            # For geometric mean, we need positive values
            positive_data = factor_data[list(available_weights.keys())].copy()
            
            # Shift to positive values if needed
            for col in positive_data.columns:
                min_val = positive_data[col].min()
                if min_val <= 0:
                    positive_data[col] = positive_data[col] - min_val + 1
            
            # Calculate weighted geometric mean
            log_sum = pd.Series(0.0, index=factor_data.index)
            for factor, weight in available_weights.items():
                log_sum += np.log(positive_data[factor].fillna(1)) * weight
            
            composite_scores = np.exp(log_sum)
        
        else:
            raise ValueError(f"Unknown score method: {score_method}")
        
        composite_scores.name = 'composite_score'
        self.logger.info(f"Created composite scores for {len(composite_scores)} symbols")
        return composite_scores
    
    def create_factor_category_scores(self, 
                                    factor_results: Dict[str, pd.DataFrame],
                                    category_weights: Optional[Dict[str, float]] = None) -> pd.DataFrame:
        """
        Create scores for each factor category
        
        Args:
            factor_results: Dictionary with factor DataFrames by category
            category_weights: Weights for each category (default: equal weights)
            
        Returns:
            DataFrame with category scores
        """
        category_scores = {}
        
        # Default equal weights
        if category_weights is None:
            category_weights = {category: 1.0 / len(factor_results) 
                              for category in factor_results.keys()}
        
        for category, factor_df in factor_results.items():
            if factor_df.empty:
                continue
            
            # Look for existing score column first
            score_column = None
            potential_score_cols = [f'{category}_score', 'composite_score', 'overall_score']
            
            for col in potential_score_cols:
                if col in factor_df.columns:
                    score_column = col
                    break
            
            if score_column:
                category_scores[f'{category}_score'] = factor_df[score_column]
            else:
                # Create composite score from all numeric columns
                numeric_cols = factor_df.select_dtypes(include=[np.number]).columns.tolist()
                if numeric_cols:
                    # Rank and average the factors
                    ranked_factors = self.rank_factors(factor_df[numeric_cols])
                    rank_cols = [col for col in ranked_factors.columns if col.endswith('_rank')]
                    
                    if rank_cols:
                        category_score = ranked_factors[rank_cols].mean(axis=1, skipna=True)
                        category_scores[f'{category}_score'] = category_score
        
        if category_scores:
            scores_df = pd.DataFrame(category_scores)
            
            # Create overall score
            if category_weights:
                overall_score = pd.Series(0.0, index=scores_df.index)
                total_weight = 0
                
                for category, weight in category_weights.items():
                    score_col = f'{category}_score'
                    if score_col in scores_df.columns:
                        overall_score += scores_df[score_col].fillna(0) * weight
                        total_weight += weight
                
                if total_weight > 0:
                    overall_score /= total_weight
                    scores_df['overall_score'] = overall_score
            
            return scores_df
        else:
            return pd.DataFrame()
    
    def rank_stocks_by_factor(self, 
                            factor_data: pd.DataFrame,
                            factor_name: str,
                            top_n: Optional[int] = None,
                            ascending: bool = False) -> pd.DataFrame:
        """
        Rank stocks by a specific factor
        
        Args:
            factor_data: DataFrame with factor values
            factor_name: Name of the factor to rank by
            top_n: Number of top stocks to return (None for all)
            ascending: Whether to sort in ascending order
            
        Returns:
            DataFrame with ranked stocks
        """
        if factor_name not in factor_data.columns:
            self.logger.error(f"Factor '{factor_name}' not found in data")
            return pd.DataFrame()
        
        # Sort by factor
        sorted_data = factor_data.sort_values(factor_name, ascending=ascending)
        
        # Add rank column
        sorted_data['rank'] = range(1, len(sorted_data) + 1)
        
        # Return top N if specified
        if top_n:
            sorted_data = sorted_data.head(top_n)
        
        return sorted_data
    
    def create_factor_quintiles(self, 
                              factor_data: pd.DataFrame,
                              factor_name: str) -> pd.Series:
        """
        Create quintile rankings for a factor
        
        Args:
            factor_data: DataFrame with factor values
            factor_name: Name of the factor
            
        Returns:
            Series with quintile assignments (1-5)
        """
        if factor_name not in factor_data.columns:
            return pd.Series(dtype=int)
        
        factor_values = factor_data[factor_name].dropna()
        
        if len(factor_values) < 5:
            return pd.Series(dtype=int)
        
        # Create quintiles
        quintiles = pd.qcut(factor_values, q=5, labels=[1, 2, 3, 4, 5], duplicates='drop')
        quintiles.name = f'{factor_name}_quintile'
        
        return quintiles
    
    def create_factor_deciles(self, 
                            factor_data: pd.DataFrame,
                            factor_name: str) -> pd.Series:
        """
        Create decile rankings for a factor
        
        Args:
            factor_data: DataFrame with factor values
            factor_name: Name of the factor
            
        Returns:
            Series with decile assignments (1-10)
        """
        if factor_name not in factor_data.columns:
            return pd.Series(dtype=int)
        
        factor_values = factor_data[factor_name].dropna()
        
        if len(factor_values) < 10:
            return pd.Series(dtype=int)
        
        # Create deciles
        deciles = pd.qcut(factor_values, q=10, labels=range(1, 11), duplicates='drop')
        deciles.name = f'{factor_name}_decile'
        
        return deciles
    
    def winsorize_factors(self, 
                         factor_data: pd.DataFrame,
                         lower_percentile: float = 0.05,
                         upper_percentile: float = 0.95) -> pd.DataFrame:
        """
        Winsorize factor data to handle outliers
        
        Args:
            factor_data: DataFrame with factor values
            lower_percentile: Lower percentile for winsorization
            upper_percentile: Upper percentile for winsorization
            
        Returns:
            DataFrame with winsorized factors
        """
        winsorized_data = factor_data.copy()
        
        for column in factor_data.columns:
            if factor_data[column].dtype in ['float64', 'int64']:
                series = factor_data[column].dropna()
                
                if len(series) > 0:
                    lower_bound = series.quantile(lower_percentile)
                    upper_bound = series.quantile(upper_percentile)
                    
                    winsorized_data[column] = factor_data[column].clip(
                        lower=lower_bound, 
                        upper=upper_bound
                    )
        
        self.logger.info(f"Winsorized {len(factor_data.columns)} factors")
        return winsorized_data
    
    def standardize_factors(self, 
                          factor_data: pd.DataFrame,
                          method: str = 'z_score') -> pd.DataFrame:
        """
        Standardize factor data
        
        Args:
            factor_data: DataFrame with factor values
            method: Standardization method ('z_score', 'min_max', 'robust')
            
        Returns:
            DataFrame with standardized factors
        """
        standardized_data = factor_data.copy()
        
        for column in factor_data.columns:
            if factor_data[column].dtype in ['float64', 'int64']:
                series = factor_data[column].dropna()
                
                if len(series) > 1:
                    if method == 'z_score':
                        standardized = (series - series.mean()) / series.std()
                    elif method == 'min_max':
                        standardized = (series - series.min()) / (series.max() - series.min())
                    elif method == 'robust':
                        median = series.median()
                        mad = (series - median).abs().median()
                        standardized = (series - median) / (1.4826 * mad) if mad > 0 else series
                    else:
                        raise ValueError(f"Unknown standardization method: {method}")
                    
                    standardized_data[column] = standardized
        
        self.logger.info(f"Standardized {len(factor_data.columns)} factors using {method}")
        return standardized_data
