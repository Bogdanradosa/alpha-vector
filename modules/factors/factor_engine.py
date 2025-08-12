"""
Main factor calculation engine
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime

from .value_factors import ValueFactors
from .momentum_factors import MomentumFactors
from .quality_factors import QualityFactors
from .size_factors import SizeFactors

class FactorEngine:
    """Main engine for calculating all factor scores"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize factor calculators
        self.value_factors = ValueFactors()
        self.momentum_factors = MomentumFactors()
        self.quality_factors = QualityFactors()
        self.size_factors = SizeFactors()
    
    def calculate_all_factors(self, 
                            price_data: Dict[str, pd.DataFrame],
                            fundamental_data: Dict[str, Dict[str, Any]],
                            benchmark_data: Optional[pd.DataFrame] = None) -> Dict[str, pd.DataFrame]:
        """
        Calculate all factor scores for given data
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            benchmark_data: Optional benchmark data for relative calculations
            
        Returns:
            Dictionary with factor DataFrames by category
        """
        self.logger.info("Starting comprehensive factor calculation")
        
        factor_results = {}
        
        try:
            # Calculate value factors
            self.logger.info("Calculating value factors...")
            value_df = self.value_factors.calculate_all_value_factors(price_data, fundamental_data)
            if not value_df.empty:
                factor_results['value'] = value_df
                self.logger.info(f"Value factors calculated for {len(value_df)} symbols")
            else:
                self.logger.warning("No value factors calculated")
        
        except Exception as e:
            self.logger.error(f"Error calculating value factors: {e}")
        
        try:
            # Calculate momentum factors
            self.logger.info("Calculating momentum factors...")
            momentum_df = self.momentum_factors.calculate_all_momentum_factors(price_data, benchmark_data)
            if not momentum_df.empty:
                factor_results['momentum'] = momentum_df
                self.logger.info(f"Momentum factors calculated for {len(momentum_df)} symbols")
            else:
                self.logger.warning("No momentum factors calculated")
        
        except Exception as e:
            self.logger.error(f"Error calculating momentum factors: {e}")
        
        try:
            # Calculate quality factors
            self.logger.info("Calculating quality factors...")
            quality_df = self.quality_factors.calculate_all_quality_factors(fundamental_data)
            if not quality_df.empty:
                factor_results['quality'] = quality_df
                self.logger.info(f"Quality factors calculated for {len(quality_df)} symbols")
            else:
                self.logger.warning("No quality factors calculated")
        
        except Exception as e:
            self.logger.error(f"Error calculating quality factors: {e}")
        
        try:
            # Calculate size factors
            self.logger.info("Calculating size factors...")
            size_df = self.size_factors.calculate_all_size_factors(price_data, fundamental_data)
            if not size_df.empty:
                factor_results['size'] = size_df
                self.logger.info(f"Size factors calculated for {len(size_df)} symbols")
            else:
                self.logger.warning("No size factors calculated")
        
        except Exception as e:
            self.logger.error(f"Error calculating size factors: {e}")
        
        self.logger.info(f"Factor calculation completed. Categories calculated: {list(factor_results.keys())}")
        return factor_results
    
    def create_factor_summary(self, factor_results: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Create a summary DataFrame with key factor scores
        
        Args:
            factor_results: Dictionary with factor DataFrames by category
            
        Returns:
            Summary DataFrame with key factor scores
        """
        summary_data = {}
        
        # Extract key scores from each factor category
        if 'value' in factor_results:
            value_df = factor_results['value']
            if 'value_score' in value_df.columns:
                summary_data['value_score'] = value_df['value_score']
        
        if 'momentum' in factor_results:
            momentum_df = factor_results['momentum']
            if 'overall_momentum_score' in momentum_df.columns:
                summary_data['momentum_score'] = momentum_df['overall_momentum_score']
            elif 'momentum_score' in momentum_df.columns:
                summary_data['momentum_score'] = momentum_df['momentum_score']
        
        if 'quality' in factor_results:
            quality_df = factor_results['quality']
            if 'quality_score' in quality_df.columns:
                summary_data['quality_score'] = quality_df['quality_score']
        
        if 'size' in factor_results:
            size_df = factor_results['size']
            if 'size_score' in size_df.columns:
                summary_data['size_score'] = size_df['size_score']
        
        if summary_data:
            summary_df = pd.DataFrame(summary_data)
            
            # Calculate overall factor score
            summary_df['overall_factor_score'] = self._calculate_overall_factor_score(summary_df)
            
            # Add metadata
            summary_df['calculation_date'] = datetime.now().isoformat()
            
            return summary_df
        else:
            return pd.DataFrame()
    
    def rank_factors(self, factor_results: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
        """
        Convert factor scores to percentile ranks
        
        Args:
            factor_results: Dictionary with factor DataFrames by category
            
        Returns:
            Dictionary with ranked factor DataFrames
        """
        ranked_results = {}
        
        for category, df in factor_results.items():
            if df.empty:
                ranked_results[category] = df
                continue
            
            ranked_df = df.copy()
            
            # Rank numeric columns
            for col in df.columns:
                if df[col].dtype in ['float64', 'int64'] and col not in ['calculation_date']:
                    # For value factors, lower is better (except dividend yield)
                    if category == 'value' and col != 'dividend_yield':
                        ranked_df[f'{col}_rank'] = (1 - df[col].rank(pct=True)) * 100
                    else:
                        # For other factors, higher is generally better
                        ranked_df[f'{col}_rank'] = df[col].rank(pct=True) * 100
            
            ranked_results[category] = ranked_df
        
        return ranked_results
    
    def create_factor_loadings(self, factor_results: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Create factor loadings matrix for portfolio construction
        
        Args:
            factor_results: Dictionary with factor DataFrames by category
            
        Returns:
            DataFrame with factor loadings
        """
        loadings_data = {}
        
        # Get all symbols
        all_symbols = set()
        for df in factor_results.values():
            all_symbols.update(df.index)
        
        all_symbols = sorted(list(all_symbols))
        
        # Create loadings for each factor
        for category, df in factor_results.items():
            if df.empty:
                continue
            
            # Use the main score column for each category
            score_col = None
            if category == 'value' and 'value_score' in df.columns:
                score_col = 'value_score'
            elif category == 'momentum':
                if 'overall_momentum_score' in df.columns:
                    score_col = 'overall_momentum_score'
                elif 'momentum_score' in df.columns:
                    score_col = 'momentum_score'
            elif category == 'quality' and 'quality_score' in df.columns:
                score_col = 'quality_score'
            elif category == 'size' and 'size_score' in df.columns:
                score_col = 'size_score'
            
            if score_col:
                # Standardize the scores (z-score)
                scores = df[score_col].dropna()
                if len(scores) > 1:
                    standardized = (scores - scores.mean()) / scores.std()
                    loadings_data[f'{category}_loading'] = standardized
        
        if loadings_data:
            loadings_df = pd.DataFrame(loadings_data)
            
            # Fill missing values with 0 (neutral loading)
            loadings_df = loadings_df.fillna(0)
            
            return loadings_df
        else:
            return pd.DataFrame()
    
    def get_factor_statistics(self, factor_results: Dict[str, pd.DataFrame]) -> Dict[str, Dict[str, Any]]:
        """
        Get statistical summary of factor results
        
        Args:
            factor_results: Dictionary with factor DataFrames by category
            
        Returns:
            Dictionary with statistics by factor category
        """
        statistics = {}
        
        for category, df in factor_results.items():
            if df.empty:
                statistics[category] = {'status': 'no_data'}
                continue
            
            category_stats = {
                'symbol_count': len(df),
                'factor_count': len(df.columns),
                'missing_data_pct': (df.isnull().sum().sum() / df.size) * 100,
                'factors': {}
            }
            
            # Statistics for each factor
            for col in df.columns:
                if df[col].dtype in ['float64', 'int64']:
                    col_stats = {
                        'mean': df[col].mean(),
                        'median': df[col].median(),
                        'std': df[col].std(),
                        'min': df[col].min(),
                        'max': df[col].max(),
                        'missing_count': df[col].isnull().sum(),
                        'missing_pct': (df[col].isnull().sum() / len(df)) * 100
                    }
                    category_stats['factors'][col] = col_stats
            
            statistics[category] = category_stats
        
        return statistics
    
    def validate_factor_results(self, factor_results: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """
        Validate factor calculation results
        
        Args:
            factor_results: Dictionary with factor DataFrames by category
            
        Returns:
            Validation results
        """
        validation = {
            'is_valid': True,
            'warnings': [],
            'errors': [],
            'summary': {
                'total_categories': len(factor_results),
                'categories_with_data': 0,
                'total_symbols': 0,
                'symbols_with_all_factors': 0
            }
        }
        
        if not factor_results:
            validation['is_valid'] = False
            validation['errors'].append("No factor results provided")
            return validation
        
        all_symbols = set()
        categories_with_data = 0
        
        for category, df in factor_results.items():
            if not df.empty:
                categories_with_data += 1
                all_symbols.update(df.index)
            else:
                validation['warnings'].append(f"No data for {category} factors")
        
        validation['summary']['categories_with_data'] = categories_with_data
        validation['summary']['total_symbols'] = len(all_symbols)
        
        # Check for symbols with all factors
        if all_symbols:
            symbols_with_all_factors = 0
            for symbol in all_symbols:
                has_all_factors = True
                for df in factor_results.values():
                    if df.empty or symbol not in df.index:
                        has_all_factors = False
                        break
                
                if has_all_factors:
                    symbols_with_all_factors += 1
            
            validation['summary']['symbols_with_all_factors'] = symbols_with_all_factors
            
            # Warning if few symbols have all factors
            coverage_pct = (symbols_with_all_factors / len(all_symbols)) * 100
            if coverage_pct < 50:
                validation['warnings'].append(f"Only {coverage_pct:.1f}% of symbols have all factor categories")
        
        # Error if no categories have data
        if categories_with_data == 0:
            validation['is_valid'] = False
            validation['errors'].append("No factor categories have data")
        
        return validation
    
    def _calculate_overall_factor_score(self, summary_df: pd.DataFrame) -> pd.Series:
        """Calculate overall factor score from individual factor scores"""
        score_columns = [col for col in summary_df.columns if col.endswith('_score') and col != 'overall_factor_score']
        
        if not score_columns:
            return pd.Series(index=summary_df.index, dtype=float)
        
        # Equal weight all factor scores
        overall_score = summary_df[score_columns].mean(axis=1, skipna=True)
        
        return overall_score
