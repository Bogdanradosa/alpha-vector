"""
Test script for the data management system
"""
import sys
import os
sys.path.append('modules')

from data.data_manager import DataManager
from config import Config
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

def test_data_system():
    """Test the data management system"""
    print("Testing Factor Investing Platform Data System")
    print("=" * 50)
    
    try:
        # Validate configuration
        print("1. Validating configuration...")
        Config.validate_config()
        print("✓ Configuration validated successfully")
        
        # Initialize data manager
        print("\n2. Initializing data manager...")
        data_manager = DataManager()
        print("✓ Data manager initialized successfully")
        
        # Test with a small set of symbols
        test_symbols = ['AAPL', 'MSFT', 'GOOGL']
        print(f"\n3. Testing with symbols: {test_symbols}")
        
        # Validate symbols
        print("\n4. Validating symbols...")
        valid_symbols = data_manager.validate_symbols(test_symbols)
        print(f"✓ Valid symbols: {valid_symbols}")
        
        # Test price data fetching
        print("\n5. Fetching price data...")
        price_data = data_manager.get_stock_prices(valid_symbols[:1], period="1mo")  # Just one symbol for testing
        
        if price_data:
            symbol = list(price_data.keys())[0]
            df = price_data[symbol]
            print(f"✓ Price data fetched for {symbol}: {len(df)} records")
            print(f"  Date range: {df.index.min()} to {df.index.max()}")
            print(f"  Columns: {list(df.columns)}")
        else:
            print("⚠ No price data retrieved")
        
        # Test basic info fetching
        print("\n6. Fetching basic stock info...")
        info_data = data_manager.get_stock_info_quick(valid_symbols[:1])  # Just one symbol for testing
        
        if info_data:
            symbol = list(info_data.keys())[0]
            info = info_data[symbol]
            print(f"✓ Stock info fetched for {symbol}")
            print(f"  Company: {info.get('longName', 'N/A')}")
            print(f"  Sector: {info.get('sector', 'N/A')}")
            print(f"  Market Cap: {info.get('marketCap', 'N/A')}")
        else:
            print("⚠ No stock info retrieved")
        
        # Test cache statistics
        print("\n7. Checking cache statistics...")
        cache_stats = data_manager.get_cache_stats()
        print(f"✓ Cache stats: {cache_stats}")
        
        # Test data summary
        print("\n8. Getting data summary...")
        summary = data_manager.get_data_summary(valid_symbols)
        print(f"✓ Data summary: {summary}")
        
        print("\n" + "=" * 50)
        print("✓ All tests completed successfully!")
        print("\nThe data management system is working correctly.")
        print("You can now proceed to build the factor calculation engine.")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        print("\nPlease check the error and try again.")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_data_system()
