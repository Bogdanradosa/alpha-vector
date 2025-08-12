"""
Yahoo Finance data client
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import logging
import time

class YahooFinanceClient:
    """Client for fetching data from Yahoo Finance"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.rate_limit_delay = 0.1  # Delay between requests to avoid rate limiting
    
    def get_stock_prices(self, 
                        symbols: List[str], 
                        period: str = "2y",
                        start_date: Optional[str] = None,
                        end_date: Optional[str] = None) -> Dict[str, pd.DataFrame]:
        """
        Fetch stock price data for multiple symbols
        
        Args:
            symbols: List of stock symbols
            period: Period for data (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            Dictionary mapping symbols to price DataFrames
        """
        results = {}
        
        for symbol in symbols:
            try:
                self.logger.info(f"Fetching price data for {symbol}")
                
                ticker = yf.Ticker(symbol)
                
                if start_date and end_date:
                    data = ticker.history(start=start_date, end=end_date)
                else:
                    data = ticker.history(period=period)
                
                if not data.empty:
                    # Clean and standardize the data
                    data = data.round(4)
                    data.index.name = 'Date'
                    results[symbol] = data
                    self.logger.info(f"Successfully fetched {len(data)} price records for {symbol}")
                else:
                    self.logger.warning(f"No price data found for {symbol}")
                
                # Rate limiting
                time.sleep(self.rate_limit_delay)
                
            except Exception as e:
                self.logger.error(f"Error fetching price data for {symbol}: {e}")
                continue
        
        return results
    
    def get_stock_info(self, symbols: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        Fetch basic stock information
        
        Args:
            symbols: List of stock symbols
            
        Returns:
            Dictionary mapping symbols to info dictionaries
        """
        results = {}
        
        for symbol in symbols:
            try:
                self.logger.info(f"Fetching info for {symbol}")
                
                ticker = yf.Ticker(symbol)
                info = ticker.info
                
                if info:
                    # Extract key information
                    key_info = {
                        'symbol': symbol,
                        'longName': info.get('longName', ''),
                        'sector': info.get('sector', ''),
                        'industry': info.get('industry', ''),
                        'marketCap': info.get('marketCap'),
                        'enterpriseValue': info.get('enterpriseValue'),
                        'trailingPE': info.get('trailingPE'),
                        'forwardPE': info.get('forwardPE'),
                        'priceToBook': info.get('priceToBook'),
                        'priceToSalesTrailing12Months': info.get('priceToSalesTrailing12Months'),
                        'pegRatio': info.get('pegRatio'),
                        'beta': info.get('beta'),
                        'dividendYield': info.get('dividendYield'),
                        'payoutRatio': info.get('payoutRatio'),
                        'currentPrice': info.get('currentPrice'),
                        'targetHighPrice': info.get('targetHighPrice'),
                        'targetLowPrice': info.get('targetLowPrice'),
                        'targetMeanPrice': info.get('targetMeanPrice'),
                        'recommendationMean': info.get('recommendationMean'),
                        'numberOfAnalystOpinions': info.get('numberOfAnalystOpinions'),
                        'totalCash': info.get('totalCash'),
                        'totalDebt': info.get('totalDebt'),
                        'totalRevenue': info.get('totalRevenue'),
                        'revenuePerShare': info.get('revenuePerShare'),
                        'returnOnAssets': info.get('returnOnAssets'),
                        'returnOnEquity': info.get('returnOnEquity'),
                        'grossProfitMargin': info.get('grossProfitMargin'),
                        'operatingMargin': info.get('operatingMargin'),
                        'profitMargin': info.get('profitMargin'),
                        'earningsGrowth': info.get('earningsGrowth'),
                        'revenueGrowth': info.get('revenueGrowth'),
                        'currentRatio': info.get('currentRatio'),
                        'quickRatio': info.get('quickRatio'),
                        'debtToEquity': info.get('debtToEquity'),
                        'bookValue': info.get('bookValue'),
                        'priceToBook': info.get('priceToBook'),
                        'lastFiscalYearEnd': info.get('lastFiscalYearEnd'),
                        'nextFiscalYearEnd': info.get('nextFiscalYearEnd'),
                        'mostRecentQuarter': info.get('mostRecentQuarter'),
                        'earningsQuarterlyGrowth': info.get('earningsQuarterlyGrowth'),
                        'netIncomeToCommon': info.get('netIncomeToCommon'),
                        'trailingEps': info.get('trailingEps'),
                        'forwardEps': info.get('forwardEps'),
                        'lastUpdated': datetime.now().isoformat()
                    }
                    
                    results[symbol] = key_info
                    self.logger.info(f"Successfully fetched info for {symbol}")
                else:
                    self.logger.warning(f"No info found for {symbol}")
                
                # Rate limiting
                time.sleep(self.rate_limit_delay)
                
            except Exception as e:
                self.logger.error(f"Error fetching info for {symbol}: {e}")
                continue
        
        return results
    
    def get_financial_statements(self, symbol: str) -> Dict[str, pd.DataFrame]:
        """
        Fetch financial statements for a symbol
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dictionary with income statement, balance sheet, and cash flow
        """
        try:
            self.logger.info(f"Fetching financial statements for {symbol}")
            
            ticker = yf.Ticker(symbol)
            
            statements = {}
            
            # Income Statement
            try:
                income_stmt = ticker.financials
                if not income_stmt.empty:
                    statements['income_statement'] = income_stmt
            except Exception as e:
                self.logger.warning(f"Could not fetch income statement for {symbol}: {e}")
            
            # Balance Sheet
            try:
                balance_sheet = ticker.balance_sheet
                if not balance_sheet.empty:
                    statements['balance_sheet'] = balance_sheet
            except Exception as e:
                self.logger.warning(f"Could not fetch balance sheet for {symbol}: {e}")
            
            # Cash Flow
            try:
                cash_flow = ticker.cashflow
                if not cash_flow.empty:
                    statements['cash_flow'] = cash_flow
            except Exception as e:
                self.logger.warning(f"Could not fetch cash flow for {symbol}: {e}")
            
            self.logger.info(f"Successfully fetched {len(statements)} financial statements for {symbol}")
            return statements
            
        except Exception as e:
            self.logger.error(f"Error fetching financial statements for {symbol}: {e}")
            return {}
    
    def get_dividends(self, symbols: List[str], period: str = "2y") -> Dict[str, pd.DataFrame]:
        """
        Fetch dividend data for symbols
        
        Args:
            symbols: List of stock symbols
            period: Period for data
            
        Returns:
            Dictionary mapping symbols to dividend DataFrames
        """
        results = {}
        
        for symbol in symbols:
            try:
                self.logger.info(f"Fetching dividend data for {symbol}")
                
                ticker = yf.Ticker(symbol)
                dividends = ticker.dividends
                
                if not dividends.empty:
                    # Filter by period if needed
                    if period != "max":
                        end_date = datetime.now()
                        if period.endswith('y'):
                            years = int(period[:-1])
                            start_date = end_date - timedelta(days=years*365)
                        elif period.endswith('mo'):
                            months = int(period[:-2])
                            start_date = end_date - timedelta(days=months*30)
                        else:
                            start_date = end_date - timedelta(days=365)  # Default to 1 year
                        
                        dividends = dividends[dividends.index >= start_date]
                    
                    if not dividends.empty:
                        results[symbol] = dividends.to_frame('Dividend')
                        self.logger.info(f"Successfully fetched {len(dividends)} dividend records for {symbol}")
                    else:
                        self.logger.info(f"No dividend data in period for {symbol}")
                else:
                    self.logger.info(f"No dividend data found for {symbol}")
                
                # Rate limiting
                time.sleep(self.rate_limit_delay)
                
            except Exception as e:
                self.logger.error(f"Error fetching dividend data for {symbol}: {e}")
                continue
        
        return results
    
    def validate_symbols(self, symbols: List[str]) -> List[str]:
        """
        Validate that symbols exist and have data
        
        Args:
            symbols: List of symbols to validate
            
        Returns:
            List of valid symbols
        """
        valid_symbols = []
        
        for symbol in symbols:
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                
                # Check if we got valid info
                if info and 'symbol' in info:
                    valid_symbols.append(symbol)
                    self.logger.info(f"Validated symbol: {symbol}")
                else:
                    self.logger.warning(f"Invalid symbol: {symbol}")
                
                # Rate limiting
                time.sleep(self.rate_limit_delay)
                
            except Exception as e:
                self.logger.warning(f"Could not validate symbol {symbol}: {e}")
                continue
        
        return valid_symbols
