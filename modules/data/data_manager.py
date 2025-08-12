"""
Main data manager that coordinates data fetching and caching
"""
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging
import concurrent.futures
import threading

from .yahoo_finance_client import YahooFinanceClient
from .alpha_vantage_client import AlphaVantageClient
from .cache_manager import CacheManager
from config import Config

class DataManager:
    """Main data manager for the factor investing platform"""
    
    def __init__(self):
        self.yahoo_client = YahooFinanceClient()
        self.alpha_vantage_client = AlphaVantageClient()
        self.cache_manager = CacheManager()
        self.logger = logging.getLogger(__name__)
        
        # Thread lock for cache operations
        self._cache_lock = threading.Lock()
    
    def get_stock_prices(self, 
                        symbols: List[str], 
                        period: str = "2y",
                        force_refresh: bool = False) -> Dict[str, pd.DataFrame]:
        """
        Get stock price data with caching
        
        Args:
            symbols: List of stock symbols
            period: Period for data
            force_refresh: Force refresh from API
            
        Returns:
            Dictionary mapping symbols to price DataFrames
        """
        results = {}
        symbols_to_fetch = []
        
        # Check cache first
        if not force_refresh:
            for symbol in symbols:
                with self._cache_lock:
                    cached_data = self.cache_manager.get_cached_data('prices', symbol, period=period)
                
                if cached_data is not None:
                    results[symbol] = cached_data
                    self.logger.info(f"Using cached price data for {symbol}")
                else:
                    symbols_to_fetch.append(symbol)
        else:
            symbols_to_fetch = symbols
        
        # Fetch missing data
        if symbols_to_fetch:
            self.logger.info(f"Fetching price data for {len(symbols_to_fetch)} symbols")
            fresh_data = self.yahoo_client.get_stock_prices(symbols_to_fetch, period=period)
            
            # Cache and add to results
            for symbol, data in fresh_data.items():
                with self._cache_lock:
                    self.cache_manager.cache_data(data, 'prices', symbol, period=period)
                results[symbol] = data
        
        return results
    
    def get_fundamental_data(self, 
                           symbols: List[str], 
                           force_refresh: bool = False) -> Dict[str, Dict[str, Any]]:
        """
        Get fundamental data with caching
        
        Args:
            symbols: List of stock symbols
            force_refresh: Force refresh from API
            
        Returns:
            Dictionary mapping symbols to fundamental data
        """
        results = {}
        symbols_to_fetch = []
        
        # Check cache first
        if not force_refresh:
            for symbol in symbols:
                with self._cache_lock:
                    cached_data = self.cache_manager.get_cached_data('fundamentals', symbol)
                
                if cached_data is not None:
                    results[symbol] = cached_data
                    self.logger.info(f"Using cached fundamental data for {symbol}")
                else:
                    symbols_to_fetch.append(symbol)
        else:
            symbols_to_fetch = symbols
        
        # Fetch missing data (sequentially due to Alpha Vantage rate limits)
        if symbols_to_fetch:
            self.logger.info(f"Fetching fundamental data for {len(symbols_to_fetch)} symbols")
            
            for symbol in symbols_to_fetch:
                try:
                    # Get data from both sources
                    yahoo_info = self.yahoo_client.get_stock_info([symbol])
                    alpha_data = self.alpha_vantage_client.get_all_fundamental_data(symbol)
                    
                    # Combine data
                    combined_data = {
                        'symbol': symbol,
                        'last_updated': datetime.now().isoformat(),
                        'yahoo_info': yahoo_info.get(symbol, {}),
                        'alpha_vantage': alpha_data
                    }
                    
                    # Cache and add to results
                    with self._cache_lock:
                        self.cache_manager.cache_data(combined_data, 'fundamentals', symbol)
                    
                    results[symbol] = combined_data
                    self.logger.info(f"Successfully fetched fundamental data for {symbol}")
                    
                except Exception as e:
                    self.logger.error(f"Error fetching fundamental data for {symbol}: {e}")
                    continue
        
        return results
    
    def get_stock_info_quick(self, symbols: List[str], force_refresh: bool = False) -> Dict[str, Dict[str, Any]]:
        """
        Get basic stock info quickly (Yahoo Finance only)
        
        Args:
            symbols: List of stock symbols
            force_refresh: Force refresh from API
            
        Returns:
            Dictionary mapping symbols to basic info
        """
        results = {}
        symbols_to_fetch = []
        
        # Check cache first
        if not force_refresh:
            for symbol in symbols:
                with self._cache_lock:
                    cached_data = self.cache_manager.get_cached_data('stock_info', symbol)
                
                if cached_data is not None:
                    results[symbol] = cached_data
                    self.logger.info(f"Using cached stock info for {symbol}")
                else:
                    symbols_to_fetch.append(symbol)
        else:
            symbols_to_fetch = symbols
        
        # Fetch missing data
        if symbols_to_fetch:
            self.logger.info(f"Fetching stock info for {len(symbols_to_fetch)} symbols")
            fresh_data = self.yahoo_client.get_stock_info(symbols_to_fetch)
            
            # Cache and add to results
            for symbol, data in fresh_data.items():
                with self._cache_lock:
                    self.cache_manager.cache_data(data, 'stock_info', symbol)
                results[symbol] = data
        
        return results
    
    def get_dividend_data(self, symbols: List[str], period: str = "2y", force_refresh: bool = False) -> Dict[str, pd.DataFrame]:
        """
        Get dividend data with caching
        
        Args:
            symbols: List of stock symbols
            period: Period for data
            force_refresh: Force refresh from API
            
        Returns:
            Dictionary mapping symbols to dividend DataFrames
        """
        results = {}
        symbols_to_fetch = []
        
        # Check cache first
        if not force_refresh:
            for symbol in symbols:
                with self._cache_lock:
                    cached_data = self.cache_manager.get_cached_data('dividends', symbol, period=period)
                
                if cached_data is not None:
                    results[symbol] = cached_data
                    self.logger.info(f"Using cached dividend data for {symbol}")
                else:
                    symbols_to_fetch.append(symbol)
        else:
            symbols_to_fetch = symbols
        
        # Fetch missing data
        if symbols_to_fetch:
            self.logger.info(f"Fetching dividend data for {len(symbols_to_fetch)} symbols")
            fresh_data = self.yahoo_client.get_dividends(symbols_to_fetch, period=period)
            
            # Cache and add to results
            for symbol, data in fresh_data.items():
                with self._cache_lock:
                    self.cache_manager.cache_data(data, 'dividends', symbol, period=period)
                results[symbol] = data
        
        return results
    
    def validate_symbols(self, symbols: List[str]) -> List[str]:
        """
        Validate symbols and return only valid ones
        
        Args:
            symbols: List of symbols to validate
            
        Returns:
            List of valid symbols
        """
        # Check cache first
        valid_symbols = []
        symbols_to_check = []
        
        for symbol in symbols:
            with self._cache_lock:
                cached_validation = self.cache_manager.get_cached_data('symbol_validation', symbol)
            
            if cached_validation is not None:
                if cached_validation.get('is_valid', False):
                    valid_symbols.append(symbol)
                    self.logger.info(f"Using cached validation for {symbol}: valid")
                else:
                    self.logger.info(f"Using cached validation for {symbol}: invalid")
            else:
                symbols_to_check.append(symbol)
        
        # Validate uncached symbols
        if symbols_to_check:
            self.logger.info(f"Validating {len(symbols_to_check)} symbols")
            newly_valid = self.yahoo_client.validate_symbols(symbols_to_check)
            
            # Cache validation results
            for symbol in symbols_to_check:
                is_valid = symbol in newly_valid
                validation_result = {
                    'is_valid': is_valid,
                    'validated_at': datetime.now().isoformat()
                }
                
                with self._cache_lock:
                    self.cache_manager.cache_data(validation_result, 'symbol_validation', symbol)
                
                if is_valid:
                    valid_symbols.append(symbol)
        
        return valid_symbols
    
    def update_all_data(self, symbols: List[str]) -> Dict[str, Any]:
        """
        Update all data for given symbols
        
        Args:
            symbols: List of symbols to update
            
        Returns:
            Summary of update results
        """
        self.logger.info(f"Starting full data update for {len(symbols)} symbols")
        
        results = {
            'symbols_processed': 0,
            'symbols_successful': 0,
            'symbols_failed': 0,
            'start_time': datetime.now().isoformat(),
            'errors': []
        }
        
        for symbol in symbols:
            try:
                results['symbols_processed'] += 1
                
                # Update prices
                price_data = self.get_stock_prices([symbol], force_refresh=True)
                
                # Update basic info
                info_data = self.get_stock_info_quick([symbol], force_refresh=True)
                
                # Update dividends
                dividend_data = self.get_dividend_data([symbol], force_refresh=True)
                
                if price_data or info_data or dividend_data:
                    results['symbols_successful'] += 1
                    self.logger.info(f"Successfully updated data for {symbol}")
                else:
                    results['symbols_failed'] += 1
                    results['errors'].append(f"No data retrieved for {symbol}")
                
            except Exception as e:
                results['symbols_failed'] += 1
                error_msg = f"Error updating {symbol}: {str(e)}"
                results['errors'].append(error_msg)
                self.logger.error(error_msg)
        
        results['end_time'] = datetime.now().isoformat()
        self.logger.info(f"Data update completed: {results['symbols_successful']}/{results['symbols_processed']} successful")
        
        return results
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return self.cache_manager.get_cache_stats()
    
    def clear_expired_cache(self):
        """Clear expired cache entries"""
        self.cache_manager.clear_expired_cache()
    
    def get_data_summary(self, symbols: List[str]) -> Dict[str, Any]:
        """
        Get summary of available data for symbols
        
        Args:
            symbols: List of symbols to check
            
        Returns:
            Summary of data availability
        """
        summary = {
            'total_symbols': len(symbols),
            'symbols_with_prices': 0,
            'symbols_with_fundamentals': 0,
            'symbols_with_dividends': 0,
            'last_updated': datetime.now().isoformat()
        }
        
        for symbol in symbols:
            # Check for cached data
            has_prices = self.cache_manager.is_cached('prices', symbol)
            has_fundamentals = self.cache_manager.is_cached('fundamentals', symbol)
            has_dividends = self.cache_manager.is_cached('dividends', symbol)
            
            if has_prices:
                summary['symbols_with_prices'] += 1
            if has_fundamentals:
                summary['symbols_with_fundamentals'] += 1
            if has_dividends:
                summary['symbols_with_dividends'] += 1
        
        return summary
