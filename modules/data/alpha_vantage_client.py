"""
Alpha Vantage data client for fundamental data
"""
import requests
import pandas as pd
import json
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging
import time

from config import Config

class AlphaVantageClient:
    """Client for fetching fundamental data from Alpha Vantage"""
    
    def __init__(self):
        self.api_key = Config.ALPHA_VANTAGE_API_KEY
        self.base_url = Config.ALPHA_VANTAGE_BASE_URL
        self.logger = logging.getLogger(__name__)
        self.rate_limit_delay = 12  # Alpha Vantage free tier: 5 calls per minute
        
        if not self.api_key:
            raise ValueError("Alpha Vantage API key is required")
    
    def _make_request(self, params: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """Make API request with error handling"""
        params['apikey'] = self.api_key
        
        try:
            self.logger.info(f"Making Alpha Vantage request: {params.get('function', 'unknown')}")
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Check for API errors
            if 'Error Message' in data:
                self.logger.error(f"Alpha Vantage API error: {data['Error Message']}")
                return None
            
            if 'Note' in data:
                self.logger.warning(f"Alpha Vantage rate limit: {data['Note']}")
                return None
            
            return data
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request error: {e}")
            return None
        except json.JSONDecodeError as e:
            self.logger.error(f"JSON decode error: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            return None
    
    def get_company_overview(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get company overview data
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dictionary with company overview data
        """
        params = {
            'function': 'OVERVIEW',
            'symbol': symbol
        }
        
        data = self._make_request(params)
        
        if data and 'Symbol' in data:
            # Convert numeric strings to floats where appropriate
            numeric_fields = [
                'MarketCapitalization', 'EBITDA', 'PERatio', 'PEGRatio', 'BookValue',
                'DividendPerShare', 'DividendYield', 'EPS', 'RevenuePerShareTTM',
                'ProfitMargin', 'OperatingMarginTTM', 'ReturnOnAssetsTTM',
                'ReturnOnEquityTTM', 'RevenueTTM', 'GrossProfitTTM', 'DilutedEPSTTM',
                'QuarterlyEarningsGrowthYOY', 'QuarterlyRevenueGrowthYOY', 'AnalystTargetPrice',
                'TrailingPE', 'ForwardPE', 'PriceToSalesRatioTTM', 'PriceToBookRatio',
                'EVToRevenue', 'EVToEBITDA', 'Beta', '52WeekHigh', '52WeekLow',
                '50DayMovingAverage', '200DayMovingAverage', 'SharesOutstanding'
            ]
            
            for field in numeric_fields:
                if field in data and data[field] not in ['None', '-', '']:
                    try:
                        data[field] = float(data[field])
                    except (ValueError, TypeError):
                        data[field] = None
            
            data['LastUpdated'] = datetime.now().isoformat()
            self.logger.info(f"Successfully fetched overview for {symbol}")
            
            # Rate limiting
            time.sleep(self.rate_limit_delay)
            return data
        
        self.logger.warning(f"No overview data found for {symbol}")
        time.sleep(self.rate_limit_delay)
        return None
    
    def get_income_statement(self, symbol: str) -> Optional[pd.DataFrame]:
        """
        Get annual income statement data
        
        Args:
            symbol: Stock symbol
            
        Returns:
            DataFrame with income statement data
        """
        params = {
            'function': 'INCOME_STATEMENT',
            'symbol': symbol
        }
        
        data = self._make_request(params)
        
        if data and 'annualReports' in data:
            reports = data['annualReports']
            
            if reports:
                df = pd.DataFrame(reports)
                df['fiscalDateEnding'] = pd.to_datetime(df['fiscalDateEnding'])
                df = df.set_index('fiscalDateEnding').sort_index()
                
                # Convert numeric columns
                numeric_columns = df.columns.drop(['reportedCurrency'])
                for col in numeric_columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                
                self.logger.info(f"Successfully fetched income statement for {symbol}")
                time.sleep(self.rate_limit_delay)
                return df
        
        self.logger.warning(f"No income statement data found for {symbol}")
        time.sleep(self.rate_limit_delay)
        return None
    
    def get_balance_sheet(self, symbol: str) -> Optional[pd.DataFrame]:
        """
        Get annual balance sheet data
        
        Args:
            symbol: Stock symbol
            
        Returns:
            DataFrame with balance sheet data
        """
        params = {
            'function': 'BALANCE_SHEET',
            'symbol': symbol
        }
        
        data = self._make_request(params)
        
        if data and 'annualReports' in data:
            reports = data['annualReports']
            
            if reports:
                df = pd.DataFrame(reports)
                df['fiscalDateEnding'] = pd.to_datetime(df['fiscalDateEnding'])
                df = df.set_index('fiscalDateEnding').sort_index()
                
                # Convert numeric columns
                numeric_columns = df.columns.drop(['reportedCurrency'])
                for col in numeric_columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                
                self.logger.info(f"Successfully fetched balance sheet for {symbol}")
                time.sleep(self.rate_limit_delay)
                return df
        
        self.logger.warning(f"No balance sheet data found for {symbol}")
        time.sleep(self.rate_limit_delay)
        return None
    
    def get_cash_flow(self, symbol: str) -> Optional[pd.DataFrame]:
        """
        Get annual cash flow data
        
        Args:
            symbol: Stock symbol
            
        Returns:
            DataFrame with cash flow data
        """
        params = {
            'function': 'CASH_FLOW',
            'symbol': symbol
        }
        
        data = self._make_request(params)
        
        if data and 'annualReports' in data:
            reports = data['annualReports']
            
            if reports:
                df = pd.DataFrame(reports)
                df['fiscalDateEnding'] = pd.to_datetime(df['fiscalDateEnding'])
                df = df.set_index('fiscalDateEnding').sort_index()
                
                # Convert numeric columns
                numeric_columns = df.columns.drop(['reportedCurrency'])
                for col in numeric_columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                
                self.logger.info(f"Successfully fetched cash flow for {symbol}")
                time.sleep(self.rate_limit_delay)
                return df
        
        self.logger.warning(f"No cash flow data found for {symbol}")
        time.sleep(self.rate_limit_delay)
        return None
    
    def get_earnings(self, symbol: str) -> Optional[Dict[str, pd.DataFrame]]:
        """
        Get earnings data (annual and quarterly)
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dictionary with annual and quarterly earnings DataFrames
        """
        params = {
            'function': 'EARNINGS',
            'symbol': symbol
        }
        
        data = self._make_request(params)
        
        if data:
            results = {}
            
            # Annual earnings
            if 'annualEarnings' in data and data['annualEarnings']:
                annual_df = pd.DataFrame(data['annualEarnings'])
                annual_df['fiscalDateEnding'] = pd.to_datetime(annual_df['fiscalDateEnding'])
                annual_df = annual_df.set_index('fiscalDateEnding').sort_index()
                annual_df['reportedEPS'] = pd.to_numeric(annual_df['reportedEPS'], errors='coerce')
                results['annual'] = annual_df
            
            # Quarterly earnings
            if 'quarterlyEarnings' in data and data['quarterlyEarnings']:
                quarterly_df = pd.DataFrame(data['quarterlyEarnings'])
                quarterly_df['fiscalDateEnding'] = pd.to_datetime(quarterly_df['fiscalDateEnding'])
                quarterly_df = quarterly_df.set_index('fiscalDateEnding').sort_index()
                
                numeric_cols = ['reportedEPS', 'estimatedEPS', 'surprise', 'surprisePercentage']
                for col in numeric_cols:
                    if col in quarterly_df.columns:
                        quarterly_df[col] = pd.to_numeric(quarterly_df[col], errors='coerce')
                
                results['quarterly'] = quarterly_df
            
            if results:
                self.logger.info(f"Successfully fetched earnings for {symbol}")
                time.sleep(self.rate_limit_delay)
                return results
        
        self.logger.warning(f"No earnings data found for {symbol}")
        time.sleep(self.rate_limit_delay)
        return None
    
    def get_all_fundamental_data(self, symbol: str) -> Dict[str, Any]:
        """
        Get all available fundamental data for a symbol
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dictionary with all fundamental data
        """
        self.logger.info(f"Fetching all fundamental data for {symbol}")
        
        results = {
            'symbol': symbol,
            'last_updated': datetime.now().isoformat()
        }
        
        # Company overview
        overview = self.get_company_overview(symbol)
        if overview:
            results['overview'] = overview
        
        # Financial statements
        income_statement = self.get_income_statement(symbol)
        if income_statement is not None:
            results['income_statement'] = income_statement
        
        balance_sheet = self.get_balance_sheet(symbol)
        if balance_sheet is not None:
            results['balance_sheet'] = balance_sheet
        
        cash_flow = self.get_cash_flow(symbol)
        if cash_flow is not None:
            results['cash_flow'] = cash_flow
        
        # Earnings
        earnings = self.get_earnings(symbol)
        if earnings:
            results['earnings'] = earnings
        
        self.logger.info(f"Completed fetching fundamental data for {symbol}")
        return results
