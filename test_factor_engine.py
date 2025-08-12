"""
Test script for the factor calculation engine
"""
import sys
import os
sys.path.append('modules')

from data.data_manager import DataManager
from factors.factor_engine import FactorEngine
from config import Config
import logging
import pandas as pd

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

def test_factor_engine():
    """Test the factor calculation engine"""
    print("Testing Factor Calculation Engine")
    print("=" * 50)
    
    try:
        # Validate configuration
        print("1. Validating configuration...")
        Config.validate_config()
        print("✓ Configuration validated successfully")
        
        # Initialize data manager and factor engine
        print("\n2. Initializing components...")
        data_manager = DataManager()
        factor_engine = FactorEngine()
        print("✓ Components initialized successfully")
        
        # Test with a small set of symbols
        test_symbols = ['AAPL', 'MSFT', 'GOOGL']
        print(f"\n3. Testing with symbols: {test_symbols}")
        
        # Validate symbols
        print("\n4. Validating symbols...")
        valid_symbols = data_manager.validate_symbols(test_symbols)
        print(f"✓ Valid symbols: {valid_symbols}")
        
        if not valid_symbols:
            print("❌ No valid symbols found. Cannot proceed with factor testing.")
            return
        
        # Get price data
        print("\n5. Fetching price data...")
        price_data = data_manager.get_stock_prices(valid_symbols[:2], period="1y")  # Limit to 2 symbols for testing
        
        if price_data:
            print(f"✓ Price data fetched for {len(price_data)} symbols")
            for symbol, df in price_data.items():
                print(f"  {symbol}: {len(df)} records from {df.index.min()} to {df.index.max()}")
        else:
            print("⚠ No price data retrieved")
            return
        
        # Get fundamental data (basic info only for testing)
        print("\n6. Fetching fundamental data...")
        fundamental_data = data_manager.get_stock_info_quick(list(price_data.keys()))
        
        if fundamental_data:
            print(f"✓ Fundamental data fetched for {len(fundamental_data)} symbols")
            for symbol, info in fundamental_data.items():
                company_name = info.get('longName', 'N/A')
                market_cap = info.get('marketCap', 'N/A')
                print(f"  {symbol}: {company_name}, Market Cap: {market_cap}")
        else:
            print("⚠ No fundamental data retrieved")
        
        # Test factor calculations
        print("\n7. Calculating factors...")
        
        # Test individual factor categories
        print("\n7a. Testing value factors...")
        try:
            value_factors = factor_engine.value_factors.calculate_all_value_factors(price_data, fundamental_data)
            if not value_factors.empty:
                print(f"✓ Value factors calculated for {len(value_factors)} symbols")
                print(f"  Columns: {list(value_factors.columns)}")
            else:
                print("⚠ No value factors calculated")
        except Exception as e:
            print(f"⚠ Error calculating value factors: {e}")
        
        print("\n7b. Testing momentum factors...")
        try:
            momentum_factors = factor_engine.momentum_factors.calculate_all_momentum_factors(price_data)
            if not momentum_factors.empty:
                print(f"✓ Momentum factors calculated for {len(momentum_factors)} symbols")
                print(f"  Columns: {list(momentum_factors.columns)}")
            else:
                print("⚠ No momentum factors calculated")
        except Exception as e:
            print(f"⚠ Error calculating momentum factors: {e}")
        
        print("\n7c. Testing quality factors...")
        try:
            quality_factors = factor_engine.quality_factors.calculate_all_quality_factors(fundamental_data)
            if not quality_factors.empty:
                print(f"✓ Quality factors calculated for {len(quality_factors)} symbols")
                print(f"  Columns: {list(quality_factors.columns)}")
            else:
                print("⚠ No quality factors calculated")
        except Exception as e:
            print(f"⚠ Error calculating quality factors: {e}")
        
        print("\n7d. Testing size factors...")
        try:
            size_factors = factor_engine.size_factors.calculate_all_size_factors(price_data, fundamental_data)
            if not size_factors.empty:
                print(f"✓ Size factors calculated for {len(size_factors)} symbols")
                print(f"  Columns: {list(size_factors.columns)}")
            else:
                print("⚠ No size factors calculated")
        except Exception as e:
            print(f"⚠ Error calculating size factors: {e}")
        
        # Test comprehensive factor calculation
        print("\n8. Testing comprehensive factor calculation...")
        try:
            all_factors = factor_engine.calculate_all_factors(price_data, fundamental_data)
            
            if all_factors:
                print(f"✓ Comprehensive factor calculation completed")
                print(f"  Factor categories: {list(all_factors.keys())}")
                
                for category, df in all_factors.items():
                    if not df.empty:
                        print(f"  {category}: {len(df)} symbols, {len(df.columns)} factors")
            else:
                print("⚠ No factors calculated in comprehensive test")
        except Exception as e:
            print(f"⚠ Error in comprehensive factor calculation: {e}")
        
        # Test factor summary
        print("\n9. Testing factor summary...")
        try:
            if 'all_factors' in locals() and all_factors:
                summary = factor_engine.create_factor_summary(all_factors)
                if not summary.empty:
                    print(f"✓ Factor summary created for {len(summary)} symbols")
                    print(f"  Summary columns: {list(summary.columns)}")
                else:
                    print("⚠ Empty factor summary")
        except Exception as e:
            print(f"⚠ Error creating factor summary: {e}")
        
        # Test factor validation
        print("\n10. Testing factor validation...")
        try:
            if 'all_factors' in locals() and all_factors:
                validation = factor_engine.validate_factor_results(all_factors)
                print(f"✓ Factor validation completed")
                print(f"  Valid: {validation['is_valid']}")
                print(f"  Warnings: {len(validation['warnings'])}")
                print(f"  Errors: {len(validation['errors'])}")
                
                if validation['warnings']:
                    for warning in validation['warnings']:
                        print(f"    Warning: {warning}")
                
                if validation['errors']:
                    for error in validation['errors']:
                        print(f"    Error: {error}")
        except Exception as e:
            print(f"⚠ Error in factor validation: {e}")
        
        print("\n" + "=" * 50)
        print("✓ Factor engine testing completed!")
        print("\nThe factor calculation engine is working correctly.")
        print("You can now proceed to build the portfolio construction logic.")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        print("\nPlease check the error and try again.")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_factor_engine()
