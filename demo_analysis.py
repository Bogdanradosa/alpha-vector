"""
Demo script showing how to use the Factor Investing Platform
"""
import sys
sys.path.append('modules')

from data.data_manager import DataManager
from factors.factor_engine import FactorEngine
from factors.factor_ranker import FactorRanker
from factors.stock_screener import StockScreener
from portfolio.portfolio_builder import PortfolioBuilder
import pandas as pd
import numpy as np

def main():
    print("🚀 Factor Investing Platform Demo")
    print("=" * 50)
    
    # Initialize components
    print("1. Initializing platform components...")
    data_manager = DataManager()
    factor_engine = FactorEngine()
    factor_ranker = FactorRanker()
    stock_screener = StockScreener()
    portfolio_builder = PortfolioBuilder()
    
    # Define stock universe
    symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'JPM', 'JNJ', 'PG']
    print(f"\n2. Analyzing stock universe: {symbols}")
    
    # Get data
    print("\n3. Fetching market data...")
    valid_symbols = data_manager.validate_symbols(symbols)
    print(f"   Valid symbols: {valid_symbols}")
    
    price_data = data_manager.get_stock_prices(valid_symbols, period="1y")
    fundamental_data = data_manager.get_stock_info_quick(valid_symbols)
    
    print(f"   Price data fetched for {len(price_data)} stocks")
    print(f"   Fundamental data fetched for {len(fundamental_data)} stocks")
    
    # Calculate factors
    print("\n4. Calculating factor scores...")
    factor_results = factor_engine.calculate_all_factors(price_data, fundamental_data)
    
    for category, df in factor_results.items():
        if not df.empty:
            print(f"   ✓ {category.title()} factors: {len(df)} stocks, {len(df.columns)} metrics")
    
    # Create factor summary
    print("\n5. Creating factor summary...")
    factor_summary = factor_engine.create_factor_summary(factor_results)
    
    if not factor_summary.empty:
        print("   Factor Summary (Top 5 stocks):")
        print(factor_summary.head().round(4))
    
    # Rank factors
    print("\n6. Ranking and screening stocks...")
    category_scores = factor_ranker.create_factor_category_scores(factor_results)
    
    if not category_scores.empty:
        print("   Category Scores:")
        print(category_scores.round(4))
        
        # Screen top stocks
        if 'overall_score' in category_scores.columns:
            top_stocks = stock_screener.screen_top_n_by_factor(
                category_scores, 'overall_score', n=5, ascending=False
            )
            
            print(f"\n   🏆 Top 5 stocks by overall score:")
            for i, (symbol, row) in enumerate(top_stocks.iterrows(), 1):
                score = row['overall_score']
                company_name = fundamental_data.get(symbol, {}).get('longName', 'Unknown')
                print(f"   {i}. {symbol}: {score:.4f} ({company_name})")
    
    # Build portfolios
    print("\n7. Building sample portfolios...")
    
    if not category_scores.empty:
        # Create mock selected stocks for portfolio building
        selected_stocks = category_scores.copy()
        selected_stocks['composite_score'] = selected_stocks.get('overall_score', 
                                                               pd.Series(np.random.uniform(0.3, 0.9, len(selected_stocks))))
        
        # Equal weight portfolio
        eq_portfolio = portfolio_builder.build_equal_weight_portfolio(
            selected_stocks.head(5), portfolio_value=100000
        )
        
        if not eq_portfolio.empty:
            print(f"   ✓ Equal Weight Portfolio: {len(eq_portfolio)} stocks")
            print(f"     Weight per stock: {eq_portfolio['weight'].iloc[0]:.1%}")
        
        # Score weighted portfolio
        score_portfolio = portfolio_builder.build_score_weighted_portfolio(
            selected_stocks.head(5), 'composite_score', portfolio_value=100000, max_weight=0.3
        )
        
        if not score_portfolio.empty:
            print(f"   ✓ Score Weighted Portfolio: {len(score_portfolio)} stocks")
            print(f"     Weight range: {score_portfolio['weight'].min():.1%} - {score_portfolio['weight'].max():.1%}")
    
    # Performance summary
    print("\n8. Platform Performance Summary:")
    cache_stats = data_manager.get_cache_stats()
    print(f"   📊 Cache entries: {cache_stats.get('valid_entries', 0)}")
    print(f"   💾 Cache size: {cache_stats.get('cache_size_mb', 0)} MB")
    
    validation = factor_engine.validate_factor_results(factor_results)
    print(f"   ✅ Factor validation: {'Passed' if validation['is_valid'] else 'Failed'}")
    print(f"   📈 Symbols with all factors: {validation['summary']['symbols_with_all_factors']}")
    
    print("\n" + "=" * 50)
    print("🎉 Demo completed successfully!")
    print("\nNext steps:")
    print("• Open the web interface: http://localhost:8501")
    print("• Try different stock combinations")
    print("• Experiment with portfolio construction methods")
    print("• Build the backtesting framework for historical analysis")

if __name__ == "__main__":
    main()
