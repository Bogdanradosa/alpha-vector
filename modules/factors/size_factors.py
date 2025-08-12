"""
Size factor calculations
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
import logging

class SizeFactors:
    """Calculate size-based factors for stocks"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def calculate_market_cap(self, 
                           price_data: Dict[str, pd.DataFrame],
                           fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate market capitalization
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of market cap values by symbol
        """
        market_caps = {}
        
        for symbol in price_data.keys():
            try:
                market_cap = self._get_market_cap(symbol, price_data, fundamental_data)
                if market_cap:
                    market_caps[symbol] = market_cap
                    self.logger.debug(f"{symbol} Market Cap: ${market_cap:,.0f}")
                
            except Exception as e:
                self.logger.error(f"Error calculating market cap for {symbol}: {e}")
                continue
        
        return pd.Series(market_caps, name='market_cap')
    
    def calculate_log_market_cap(self, 
                               price_data: Dict[str, pd.DataFrame],
                               fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate log of market capitalization (commonly used in academic research)
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of log market cap values by symbol
        """
        market_cap_series = self.calculate_market_cap(price_data, fundamental_data)
        
        if not market_cap_series.empty:
            log_market_cap = np.log(market_cap_series)
            log_market_cap.name = 'log_market_cap'
            return log_market_cap
        else:
            return pd.Series(dtype=float, name='log_market_cap')
    
    def calculate_enterprise_value(self, 
                                 price_data: Dict[str, pd.DataFrame],
                                 fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate enterprise value
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of enterprise value by symbol
        """
        enterprise_values = {}
        
        for symbol in price_data.keys():
            try:
                ev = self._get_enterprise_value(symbol, price_data, fundamental_data)
                if ev:
                    enterprise_values[symbol] = ev
                    self.logger.debug(f"{symbol} Enterprise Value: ${ev:,.0f}")
                
            except Exception as e:
                self.logger.error(f"Error calculating enterprise value for {symbol}: {e}")
                continue
        
        return pd.Series(enterprise_values, name='enterprise_value')
    
    def calculate_shares_outstanding(self, 
                                   fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate shares outstanding
        
        Args:
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of shares outstanding by symbol
        """
        shares_outstanding = {}
        
        for symbol, data in fundamental_data.items():
            try:
                shares = self._get_shares_outstanding(symbol, data)
                if shares:
                    shares_outstanding[symbol] = shares
                    self.logger.debug(f"{symbol} Shares Outstanding: {shares:,.0f}")
                
            except Exception as e:
                self.logger.error(f"Error getting shares outstanding for {symbol}: {e}")
                continue
        
        return pd.Series(shares_outstanding, name='shares_outstanding')
    
    def calculate_float_adjusted_market_cap(self, 
                                          price_data: Dict[str, pd.DataFrame],
                                          fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate float-adjusted market capitalization
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of float-adjusted market cap values by symbol
        """
        float_market_caps = {}
        
        for symbol in price_data.keys():
            try:
                # Get current price
                if symbol in price_data and not price_data[symbol].empty:
                    current_price = price_data[symbol]['Close'].iloc[-1]
                else:
                    continue
                
                # Get float shares (if available, otherwise use total shares)
                float_shares = self._get_float_shares(symbol, fundamental_data)
                if not float_shares:
                    float_shares = self._get_shares_outstanding(symbol, fundamental_data.get(symbol, {}))
                
                if float_shares and current_price > 0:
                    float_market_cap = current_price * float_shares
                    float_market_caps[symbol] = float_market_cap
                    self.logger.debug(f"{symbol} Float Market Cap: ${float_market_cap:,.0f}")
                
            except Exception as e:
                self.logger.error(f"Error calculating float market cap for {symbol}: {e}")
                continue
        
        return pd.Series(float_market_caps, name='float_market_cap')
    
    def calculate_size_percentiles(self, 
                                 price_data: Dict[str, pd.DataFrame],
                                 fundamental_data: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
        """
        Calculate size percentiles for different size metrics
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            DataFrame with size percentiles
        """
        size_metrics = {}
        
        # Market cap percentiles
        market_cap = self.calculate_market_cap(price_data, fundamental_data)
        if not market_cap.empty:
            size_metrics['market_cap_percentile'] = market_cap.rank(pct=True) * 100
        
        # Log market cap percentiles
        log_market_cap = self.calculate_log_market_cap(price_data, fundamental_data)
        if not log_market_cap.empty:
            size_metrics['log_market_cap_percentile'] = log_market_cap.rank(pct=True) * 100
        
        # Enterprise value percentiles
        enterprise_value = self.calculate_enterprise_value(price_data, fundamental_data)
        if not enterprise_value.empty:
            size_metrics['enterprise_value_percentile'] = enterprise_value.rank(pct=True) * 100
        
        return pd.DataFrame(size_metrics)
    
    def calculate_size_categories(self, 
                                price_data: Dict[str, pd.DataFrame],
                                fundamental_data: Dict[str, Dict[str, Any]],
                                large_cap_threshold: float = 10e9,
                                mid_cap_threshold: float = 2e9) -> pd.Series:
        """
        Categorize stocks by size (Large, Mid, Small cap)
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            large_cap_threshold: Threshold for large cap classification (default: $10B)
            mid_cap_threshold: Threshold for mid cap classification (default: $2B)
            
        Returns:
            Series of size categories by symbol
        """
        market_cap = self.calculate_market_cap(price_data, fundamental_data)
        
        if market_cap.empty:
            return pd.Series(dtype=str, name='size_category')
        
        size_categories = pd.Series(index=market_cap.index, dtype=str, name='size_category')
        
        # Categorize based on market cap
        size_categories[market_cap >= large_cap_threshold] = 'Large Cap'
        size_categories[(market_cap >= mid_cap_threshold) & (market_cap < large_cap_threshold)] = 'Mid Cap'
        size_categories[market_cap < mid_cap_threshold] = 'Small Cap'
        
        return size_categories
    
    def calculate_all_size_factors(self, 
                                 price_data: Dict[str, pd.DataFrame],
                                 fundamental_data: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
        """
        Calculate all size factors
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            DataFrame with all size factors
        """
        self.logger.info("Calculating all size factors")
        
        size_factors = {}
        
        # Basic size metrics
        market_cap = self.calculate_market_cap(price_data, fundamental_data)
        if not market_cap.empty:
            size_factors['market_cap'] = market_cap
        
        log_market_cap = self.calculate_log_market_cap(price_data, fundamental_data)
        if not log_market_cap.empty:
            size_factors['log_market_cap'] = log_market_cap
        
        enterprise_value = self.calculate_enterprise_value(price_data, fundamental_data)
        if not enterprise_value.empty:
            size_factors['enterprise_value'] = enterprise_value
        
        shares_outstanding = self.calculate_shares_outstanding(fundamental_data)
        if not shares_outstanding.empty:
            size_factors['shares_outstanding'] = shares_outstanding
        
        float_market_cap = self.calculate_float_adjusted_market_cap(price_data, fundamental_data)
        if not float_market_cap.empty:
            size_factors['float_market_cap'] = float_market_cap
        
        # Size percentiles
        percentiles_df = self.calculate_size_percentiles(price_data, fundamental_data)
        for col in percentiles_df.columns:
            size_factors[col] = percentiles_df[col]
        
        # Size categories
        size_categories = self.calculate_size_categories(price_data, fundamental_data)
        if not size_categories.empty:
            size_factors['size_category'] = size_categories
        
        # Create DataFrame
        if size_factors:
            size_factors_df = pd.DataFrame(size_factors)
            
            # Calculate size score (smaller companies get higher scores for size factor)
            if 'log_market_cap' in size_factors_df.columns:
                # Invert log market cap for size score (smaller = higher score)
                max_log_cap = size_factors_df['log_market_cap'].max()
                size_factors_df['size_score'] = max_log_cap - size_factors_df['log_market_cap']
            
            self.logger.info(f"Calculated size factors for {len(size_factors_df)} symbols")
            return size_factors_df
        else:
            return pd.DataFrame()
    
    def _get_market_cap(self, symbol: str, price_data: Dict[str, pd.DataFrame], fundamental_data: Dict[str, Dict[str, Any]]) -> Optional[float]:
        """Get market capitalization"""
        if symbol not in fundamental_data:
            return None
        
        data = fundamental_data[symbol]
        
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'marketCap' in yahoo_info and yahoo_info['marketCap']:
            return float(yahoo_info['marketCap'])
        
        # Try Alpha Vantage
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        if 'MarketCapitalization' in alpha_data and alpha_data['MarketCapitalization']:
            return float(alpha_data['MarketCapitalization'])
        
        # Calculate from price and shares if available
        if symbol in price_data and not price_data[symbol].empty:
            current_price = price_data[symbol]['Close'].iloc[-1]
            shares = self._get_shares_outstanding(symbol, data)
            
            if shares and current_price > 0:
                return current_price * shares
        
        return None
    
    def _get_enterprise_value(self, symbol: str, price_data: Dict[str, pd.DataFrame], fundamental_data: Dict[str, Dict[str, Any]]) -> Optional[float]:
        """Get enterprise value"""
        if symbol not in fundamental_data:
            return None
        
        data = fundamental_data[symbol]
        
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'enterpriseValue' in yahoo_info and yahoo_info['enterpriseValue']:
            return float(yahoo_info['enterpriseValue'])
        
        # Try to calculate: Market Cap + Total Debt - Cash
        market_cap = self._get_market_cap(symbol, price_data, fundamental_data)
        
        if market_cap:
            # Get debt and cash from balance sheet
            alpha_data = data.get('alpha_vantage', {})
            if 'balance_sheet' in alpha_data and alpha_data['balance_sheet'] is not None:
                balance_sheet = alpha_data['balance_sheet']
                if not balance_sheet.empty:
                    latest = balance_sheet.iloc[-1]
                    total_debt = latest.get('totalDebt', 0) or 0
                    cash = latest.get('cash', 0) or 0
                    
                    enterprise_value = market_cap + float(total_debt) - float(cash)
                    return enterprise_value
        
        return None
    
    def _get_shares_outstanding(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get shares outstanding"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'sharesOutstanding' in yahoo_info and yahoo_info['sharesOutstanding']:
            return float(yahoo_info['sharesOutstanding'])
        
        # Try Alpha Vantage
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        if 'SharesOutstanding' in alpha_data and alpha_data['SharesOutstanding']:
            return float(alpha_data['SharesOutstanding'])
        
        return None
    
    def _get_float_shares(self, symbol: str, fundamental_data: Dict[str, Dict[str, Any]]) -> Optional[float]:
        """Get float shares (shares available for public trading)"""
        if symbol not in fundamental_data:
            return None
        
        data = fundamental_data[symbol]
        
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'floatShares' in yahoo_info and yahoo_info['floatShares']:
            return float(yahoo_info['floatShares'])
        
        # Float shares are often not directly available, so return None
        # In practice, many data sources don't provide this distinction
        return None
