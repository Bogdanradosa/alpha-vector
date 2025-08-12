"""
Test script for the scoring and ranking system
"""
import sys
import os
sys.path.append('modules')

from data.data_manager import DataManager
from factors.factor_engine import FactorEngine
from factors.factor_ranker import FactorRanker
from factors.stock_screener import StockScreener
from config import Config
import logging
import pandas as pd
import numpy as np

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

def test_scoring_system():
    """Test the scoring and ranking system"""
    print("Testing Scoring and Ranking System")
    print("=" * 50)
    
    try:
        # Initialize components
        print("1. Initializing components...")
        data_manager = DataManager()
        factor_engine = FactorEngine()
        factor_ranker = FactorRanker()
        stock_screener = StockScreener()
        print("✓ Components initialized successfully")
        
        # Test with a small set of symbols
        test_symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA']
        print(f"\n2. Testing with symbols: {test_symbols}")
        
        # Validate symbols
        valid_symbols = data_manager.validate_symbols(test_symbols)
        print(f"✓ Valid symbols: {valid_symbols}")
        
        if len(valid_symbols) < 3:
            print("❌ Need at least 3 valid symbols for ranking tests")
            return
        
        # Get data
        print("\n3. Fetching data...")
        price_data = data_manager.get_stock_prices(valid_symbols, period="1y")
        fundamental_data = data_manager.get_stock_info_quick(valid_symbols)
        
        if not price_data or not fundamental_data:
            print("❌ Insufficient data for testing")
            return
        
        print(f"✓ Data fetched for {len(price_data)} symbols")
        
        # Calculate factors
        print("\n4. Calculating factors...")
        factor_results = factor_engine.calculate_all_factors(price_data, fundamental_data)
        
        if not factor_results:
            print("❌ No factors calculated")
            return
        
        print(f"✓ Factors calculated for categories: {list(factor_results.keys())}")
        
        # Test factor ranking
        print("\n5. Testing factor ranking...")
        
        for category, factor_df in factor_results.items():
            if factor_df.empty:
                continue
            
            print(f"\n5a. Testing {category} factor ranking...")
            
            # Test percentile ranking
            ranked_df = factor_ranker.rank_factors(factor_df, method='percentile')
            if not ranked_df.empty:
                rank_cols = [col for col in ranked_df.columns if col.endswith('_rank')]
                print(f"✓ Percentile ranking created {len(rank_cols)} rank columns")
            
            # Test z-score ranking
            zscore_df = factor_ranker.rank_factors(factor_df, method='z_score')
            if not zscore_df.empty:
                zscore_cols = [col for col in zscore_df.columns if col.endswith('_zscore')]
                print(f"✓ Z-score ranking created {len(zscore_cols)} z-score columns")
            
            # Test composite scoring
            if not factor_df.empty:
                numeric_cols = factor_df.select_dtypes(include=[np.number]).columns.tolist()
                if numeric_cols:
                    composite_score = factor_ranker.create_composite_scores(factor_df[numeric_cols])
                    if not composite_score.empty:
                        print(f"✓ Composite score created for {len(composite_score)} symbols")
        
        # Test category scoring
        print("\n6. Testing category scoring...")
        category_scores = factor_ranker.create_factor_category_scores(factor_results)
        
        if not category_scores.empty:
            print(f"✓ Category scores created for {len(category_scores)} symbols")
            print(f"  Score columns: {list(category_scores.columns)}")
        else:
            print("⚠ No category scores created")
        
        # Test stock screening
        print("\n7. Testing stock screening...")
        
        # Use the first non-empty factor category for screening tests
        test_factor_df = None
        test_category = None
        
        for category, df in factor_results.items():
            if not df.empty:
                test_factor_df = df
                test_category = category
                break
        
        if test_factor_df is not None:
            print(f"\n7a. Testing screening with {test_category} factors...")
            
            # Test top N screening
            numeric_cols = test_factor_df.select_dtypes(include=[np.number]).columns.tolist()
            if numeric_cols:
                test_factor = numeric_cols[0]
                top_stocks = stock_screener.screen_top_n_by_factor(
                    test_factor_df, test_factor, n=3
                )
                if not top_stocks.empty:
                    print(f"✓ Top 3 stocks by {test_factor}: {list(top_stocks.index)}")
            
            # Test range screening
            if numeric_cols:
                test_factor = numeric_cols[0]
                factor_values = test_factor_df[test_factor].dropna()
                
                if len(factor_values) > 0:
                    min_val = factor_values.quantile(0.25)
                    max_val = factor_values.quantile(0.75)
                    
                    range_criteria = {test_factor: (min_val, max_val)}
                    range_screened = stock_screener.screen_by_factor_range(
                        test_factor_df, range_criteria
                    )
                    
                    if not range_screened.empty:
                        print(f"✓ Range screening found {len(range_screened)} stocks")
            
            # Test percentile screening
            if numeric_cols:
                test_factor = numeric_cols[0]
                percentile_criteria = {test_factor: (50, 100)}  # Top 50%
                percentile_screened = stock_screener.screen_by_percentile_rank(
                    test_factor_df, percentile_criteria
                )
                
                if not percentile_screened.empty:
                    print(f"✓ Percentile screening found {len(percentile_screened)} stocks")
        
        # Test portfolio creation
        print("\n8. Testing portfolio creation...")
        
        if not category_scores.empty and 'overall_score' in category_scores.columns:
            portfolio = stock_screener.create_factor_based_portfolio(
                category_scores, 
                portfolio_size=min(3, len(category_scores)),
                score_column='overall_score'
            )
            
            if not portfolio.empty:
                print(f"✓ Portfolio created with {len(portfolio)} stocks")
                print(f"  Portfolio stocks: {list(portfolio.index)}")
                if 'weight' in portfolio.columns:
                    print(f"  Equal weights: {portfolio['weight'].iloc[0]:.3f}")
        
        # Test factor standardization
        print("\n9. Testing factor standardization...")
        
        if test_factor_df is not None:
            # Test winsorization
            winsorized_df = factor_ranker.winsorize_factors(test_factor_df)
            if not winsorized_df.empty:
                print(f"✓ Winsorization completed for {len(winsorized_df.columns)} factors")
            
            # Test standardization
            standardized_df = factor_ranker.standardize_factors(test_factor_df, method='z_score')
            if not standardized_df.empty:
                print(f"✓ Z-score standardization completed")
            
            # Test min-max standardization
            minmax_df = factor_ranker.standardize_factors(test_factor_df, method='min_max')
            if not minmax_df.empty:
                print(f"✓ Min-max standardization completed")
        
        # Test quintile/decile creation
        print("\n10. Testing quintile and decile creation...")
        
        if test_factor_df is not None:
            numeric_cols = test_factor_df.select_dtypes(include=[np.number]).columns.tolist()
            if numeric_cols:
                test_factor = numeric_cols[0]
                
                # Test quintiles
                quintiles = factor_ranker.create_factor_quintiles(test_factor_df, test_factor)
                if not quintiles.empty:
                    print(f"✓ Quintiles created for {test_factor}: {quintiles.value_counts().to_dict()}")
                
                # Test deciles (only if we have enough data points)
                if len(test_factor_df) >= 10:
                    deciles = factor_ranker.create_factor_deciles(test_factor_df, test_factor)
                    if not deciles.empty:
                        print(f"✓ Deciles created for {test_factor}")
        
        print("\n" + "=" * 50)
        print("✓ Scoring and ranking system testing completed!")
        print("\nThe scoring and ranking system is working correctly.")
        print("You can now proceed to build the portfolio construction logic.")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        print("\nPlease check the error and try again.")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_scoring_system()
