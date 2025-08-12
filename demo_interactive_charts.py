"""
Demo script showing the interactive charts and modern UI
"""
import sys
sys.path.append('modules')

from data.data_manager import DataManager
from factors.factor_engine import FactorEngine
import pandas as pd
import numpy as np

def main():
    print("🎨 Interactive Charts & Modern UI Demo")
    print("=" * 50)
    
    # Initialize components
    print("1. Initializing platform components...")
    data_manager = DataManager()
    factor_engine = FactorEngine()
    
    # Test with popular tech stocks
    symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA']
    print(f"\n2. Analyzing: {symbols}")
    
    # Get data
    print("\n3. Fetching market data...")
    valid_symbols = data_manager.validate_symbols(symbols)
    price_data = data_manager.get_stock_prices(valid_symbols, period="1y")
    fundamental_data = data_manager.get_stock_info_quick(valid_symbols)
    
    print(f"   ✓ Data fetched for {len(price_data)} stocks")
    
    # Calculate factors
    print("\n4. Calculating factor scores...")
    factor_results = factor_engine.calculate_all_factors(price_data, fundamental_data)
    
    # Display results
    print("\n5. 📊 FACTOR ANALYSIS RESULTS")
    print("=" * 40)
    
    for category, df in factor_results.items():
        if not df.empty:
            print(f"\n🔍 {category.upper()} FACTORS:")
            print("-" * 30)
            
            # Show key metrics
            if category == 'momentum' and 'momentum_score' in df.columns:
                print("Momentum Scores:")
                for symbol, score in df['momentum_score'].items():
                    print(f"  {symbol}: {score:.4f}")
                    
                # Show best performer
                best_momentum = df['momentum_score'].idxmax()
                best_score = df['momentum_score'].max()
                print(f"\n🏆 Best Momentum: {best_momentum} ({best_score:.4f})")
            
            elif category == 'value' and len(df.columns) > 0:
                print(f"Available metrics: {list(df.columns)}")
            
            elif category == 'quality' and len(df.columns) > 0:
                print(f"Available metrics: {list(df.columns)}")
            
            elif category == 'size' and len(df.columns) > 0:
                print(f"Available metrics: {list(df.columns)}")
    
    # Create factor summary
    print("\n6. 📈 FACTOR SUMMARY")
    print("=" * 40)
    
    summary = factor_engine.create_factor_summary(factor_results)
    if not summary.empty:
        print("Overall Factor Scores:")
        for symbol in summary.index:
            scores = []
            if 'momentum_score' in summary.columns:
                scores.append(f"Momentum: {summary.loc[symbol, 'momentum_score']:.3f}")
            if 'overall_factor_score' in summary.columns:
                scores.append(f"Overall: {summary.loc[symbol, 'overall_factor_score']:.3f}")
            
            print(f"  {symbol}: {' | '.join(scores)}")
        
        # Top stock
        if 'overall_factor_score' in summary.columns:
            top_stock = summary['overall_factor_score'].idxmax()
            top_score = summary['overall_factor_score'].max()
            print(f"\n🥇 Top Rated Stock: {top_stock} (Score: {top_score:.4f})")
    
    print("\n" + "=" * 50)
    print("🎉 Demo completed!")
    print("\n🌐 INTERACTIVE WEB INTERFACE:")
    print("   Open: http://localhost:8501")
    print("   Features:")
    print("   • Modern black/purple UI inspired by natively.dev")
    print("   • Interactive charts and visualizations")
    print("   • Radar charts for factor comparison")
    print("   • Real-time factor analysis")
    print("   • Portfolio performance tracking")
    print("   • Responsive design with smooth animations")

if __name__ == "__main__":
    main()
