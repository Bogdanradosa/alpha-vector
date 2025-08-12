"""
Configuration settings for the Factor Investing Platform
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Main configuration class"""
    
    # API Keys
    ALPHA_VANTAGE_API_KEY = os.getenv('ALPHA_VANTAGE_API_KEY')
    
    # Data Configuration
    DATA_UPDATE_FREQUENCY = os.getenv('DATA_UPDATE_FREQUENCY', 'daily')
    CACHE_DURATION_DAYS = int(os.getenv('CACHE_DURATION_DAYS', 7))
    
    # Portfolio Configuration
    DEFAULT_PORTFOLIO_SIZE = int(os.getenv('DEFAULT_PORTFOLIO_SIZE', 30))
    DEFAULT_REBALANCE_FREQUENCY = os.getenv('DEFAULT_REBALANCE_FREQUENCY', 'quarterly')
    DEFAULT_TRANSACTION_COST = float(os.getenv('DEFAULT_TRANSACTION_COST', 0.002))
    
    # Data Paths
    DATA_DIR = 'data'
    CACHE_DIR = os.path.join(DATA_DIR, 'cache')
    RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
    
    # API URLs
    ALPHA_VANTAGE_BASE_URL = 'https://www.alphavantage.co/query'
    
    # Stock Universe
    DOW_30_SYMBOLS = [
        'AAPL', 'MSFT', 'UNH', 'GS', 'HD', 'CAT', 'CRM', 'MCD', 'V', 'AXP',
        'BA', 'TRV', 'JPM', 'JNJ', 'PG', 'CVX', 'NKE', 'MRK', 'KO', 'IBM',
        'DIS', 'MMM', 'DOW', 'CSCO', 'HON', 'WMT', 'INTC', 'VZ', 'AMGN', 'WBA'
    ]
    
    SP500_SAMPLE = [
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'TSLA', 'META', 'BRK-B', 'UNH', 'JNJ',
        'V', 'PG', 'JPM', 'HD', 'CVX', 'MA', 'PFE', 'ABBV', 'BAC', 'KO',
        'AVGO', 'PEP', 'TMO', 'COST', 'WMT', 'DIS', 'ABT', 'DHR', 'VZ', 'ADBE'
    ]
    
    # Factor Configuration
    MOMENTUM_PERIODS = [21, 63, 126, 252]  # 1M, 3M, 6M, 12M in trading days
    REBALANCE_FREQUENCIES = ['monthly', 'quarterly', 'semi-annually', 'annually']
    
    # Backtesting Configuration
    BACKTEST_START_DATE = '2010-01-01'
    BENCHMARK_SYMBOL = 'SPY'
    
    @classmethod
    def validate_config(cls):
        """Validate that required configuration is present"""
        if not cls.ALPHA_VANTAGE_API_KEY:
            raise ValueError("ALPHA_VANTAGE_API_KEY is required")
        
        # Create directories if they don't exist
        os.makedirs(cls.CACHE_DIR, exist_ok=True)
        os.makedirs(cls.RAW_DATA_DIR, exist_ok=True)
        
        return True
