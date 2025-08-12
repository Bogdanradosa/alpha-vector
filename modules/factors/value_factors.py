"""
Value factor calculations
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import logging

class ValueFactors:
    """Calculate value-based factors for stocks"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def calculate_price_to_book(self, 
                              price_data: Dict[str, pd.DataFrame],
                              fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate Price-to-Book ratio
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of P/B ratios by symbol
        """
        pb_ratios = {}
        
        for symbol in price_data.keys():
            try:
                # Get current price
                if symbol in price_data and not price_data[symbol].empty:
                    current_price = price_data[symbol]['Close'].iloc[-1]
                else:
                    continue
                
                # Get book value per share
                book_value = self._get_book_value_per_share(symbol, fundamental_data)
                
                if book_value and book_value > 0:
                    pb_ratio = current_price / book_value
                    pb_ratios[symbol] = pb_ratio
                    self.logger.debug(f"{symbol} P/B: {pb_ratio:.2f}")
                else:
                    self.logger.warning(f"No valid book value for {symbol}")
                    
            except Exception as e:
                self.logger.error(f"Error calculating P/B for {symbol}: {e}")
                continue
        
        return pd.Series(pb_ratios, name='price_to_book')
    
    def calculate_price_to_earnings(self, 
                                  price_data: Dict[str, pd.DataFrame],
                                  fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate Price-to-Earnings ratio
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of P/E ratios by symbol
        """
        pe_ratios = {}
        
        for symbol in price_data.keys():
            try:
                # Get current price
                if symbol in price_data and not price_data[symbol].empty:
                    current_price = price_data[symbol]['Close'].iloc[-1]
                else:
                    continue
                
                # Get earnings per share (TTM)
                eps = self._get_earnings_per_share(symbol, fundamental_data)
                
                if eps and eps > 0:
                    pe_ratio = current_price / eps
                    pe_ratios[symbol] = pe_ratio
                    self.logger.debug(f"{symbol} P/E: {pe_ratio:.2f}")
                else:
                    self.logger.warning(f"No valid EPS for {symbol}")
                    
            except Exception as e:
                self.logger.error(f"Error calculating P/E for {symbol}: {e}")
                continue
        
        return pd.Series(pe_ratios, name='price_to_earnings')
    
    def calculate_price_to_sales(self, 
                               price_data: Dict[str, pd.DataFrame],
                               fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate Price-to-Sales ratio
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of P/S ratios by symbol
        """
        ps_ratios = {}
        
        for symbol in price_data.keys():
            try:
                # Get P/S ratio using available data
                ps_ratio = None

                if symbol in fundamental_data:
                    info = fundamental_data[symbol]

                    # Method 1: Direct P/S from Yahoo Finance
                    if 'priceToSalesTrailing12Months' in info and info['priceToSalesTrailing12Months']:
                        ps_ratio = float(info['priceToSalesTrailing12Months'])

                    # Method 2: Calculate from market cap and total revenue
                    elif 'marketCap' in info and 'totalRevenue' in info:
                        market_cap = info['marketCap']
                        total_revenue = info['totalRevenue']
                        if market_cap and total_revenue and total_revenue > 0:
                            ps_ratio = market_cap / total_revenue

                    # Method 3: Calculate from current price and revenue per share
                    elif 'currentPrice' in info and 'revenuePerShare' in info:
                        current_price = info['currentPrice']
                        revenue_per_share = info['revenuePerShare']
                        if current_price and revenue_per_share and revenue_per_share > 0:
                            ps_ratio = current_price / revenue_per_share

                if ps_ratio and ps_ratio > 0:
                    ps_ratios[symbol] = ps_ratio
                    self.logger.debug(f"{symbol} P/S: {ps_ratio:.2f}")
                else:
                    self.logger.warning(f"No valid P/S data for {symbol}")
                    
            except Exception as e:
                self.logger.error(f"Error calculating P/S for {symbol}: {e}")
                continue
        
        return pd.Series(ps_ratios, name='price_to_sales')
    
    def calculate_enterprise_value_to_revenue(self, 
                                            price_data: Dict[str, pd.DataFrame],
                                            fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate Enterprise Value to Revenue ratio
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of EV/Revenue ratios by symbol
        """
        ev_revenue_ratios = {}
        
        for symbol in price_data.keys():
            try:
                # Get EV/Revenue ratio using available data
                ev_revenue_ratio = None

                if symbol in fundamental_data:
                    info = fundamental_data[symbol]

                    # Method 1: Calculate from enterprise value and total revenue
                    if 'enterpriseValue' in info and 'totalRevenue' in info:
                        enterprise_value = info['enterpriseValue']
                        total_revenue = info['totalRevenue']
                        if enterprise_value and total_revenue and total_revenue > 0:
                            ev_revenue_ratio = enterprise_value / total_revenue

                    # Method 2: Use market cap as proxy for EV
                    elif 'marketCap' in info and 'totalRevenue' in info:
                        market_cap = info['marketCap']
                        total_revenue = info['totalRevenue']
                        if market_cap and total_revenue and total_revenue > 0:
                            ev_revenue_ratio = market_cap / total_revenue

                if ev_revenue_ratio and ev_revenue_ratio > 0:
                    ev_revenue_ratios[symbol] = ev_revenue_ratio
                    self.logger.debug(f"{symbol} EV/Revenue: {ev_revenue_ratio:.2f}")
                else:
                    self.logger.warning(f"No valid EV/Revenue data for {symbol}")
                    
            except Exception as e:
                self.logger.error(f"Error calculating EV/Revenue for {symbol}: {e}")
                continue
        
        return pd.Series(ev_revenue_ratios, name='ev_to_revenue')
    
    def calculate_price_to_cash_flow(self, 
                                   price_data: Dict[str, pd.DataFrame],
                                   fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate Price-to-Cash Flow ratio
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of P/CF ratios by symbol
        """
        pcf_ratios = {}
        
        for symbol in price_data.keys():
            try:
                # Get P/CF ratio using available data (use net income as proxy for cash flow)
                pcf_ratio = None

                if symbol in fundamental_data:
                    info = fundamental_data[symbol]

                    # Method 1: Use net income as proxy for operating cash flow
                    if 'marketCap' in info and 'netIncomeToCommon' in info:
                        market_cap = info['marketCap']
                        net_income = info['netIncomeToCommon']
                        if market_cap and net_income and net_income > 0:
                            # Operating cash flow is typically 1.2-1.5x net income for healthy companies
                            estimated_cf = net_income * 1.3
                            pcf_ratio = market_cap / estimated_cf

                    # Method 2: Calculate from current price and earnings (P/E proxy)
                    elif 'currentPrice' in info and 'trailingEps' in info:
                        current_price = info['currentPrice']
                        trailing_eps = info['trailingEps']
                        if current_price and trailing_eps and trailing_eps > 0:
                            # Use P/E as rough proxy for P/CF (CF typically 1.2-1.5x earnings)
                            pe_ratio = current_price / trailing_eps
                            pcf_ratio = pe_ratio / 1.3  # Adjust for CF being higher than earnings

                if pcf_ratio and pcf_ratio > 0:
                    pcf_ratios[symbol] = pcf_ratio
                    self.logger.debug(f"{symbol} P/CF: {pcf_ratio:.2f}")
                else:
                    self.logger.warning(f"No valid P/CF data for {symbol}")
                    
            except Exception as e:
                self.logger.error(f"Error calculating P/CF for {symbol}: {e}")
                continue
        
        return pd.Series(pcf_ratios, name='price_to_cash_flow')
    
    def calculate_dividend_yield(self, 
                               price_data: Dict[str, pd.DataFrame],
                               fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate dividend yield
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of dividend yields by symbol
        """
        dividend_yields = {}
        
        for symbol in price_data.keys():
            try:
                # Get current price
                if symbol in price_data and not price_data[symbol].empty:
                    current_price = price_data[symbol]['Close'].iloc[-1]
                else:
                    continue
                
                # Get dividend per share
                dividend_per_share = self._get_dividend_per_share(symbol, fundamental_data)
                
                if dividend_per_share and current_price > 0:
                    dividend_yield = dividend_per_share / current_price
                    dividend_yields[symbol] = dividend_yield
                    self.logger.debug(f"{symbol} Dividend Yield: {dividend_yield:.4f}")
                else:
                    dividend_yields[symbol] = 0.0  # No dividend
                    
            except Exception as e:
                self.logger.error(f"Error calculating dividend yield for {symbol}: {e}")
                continue
        
        return pd.Series(dividend_yields, name='dividend_yield')
    
    def calculate_all_value_factors(self, 
                                  price_data: Dict[str, pd.DataFrame],
                                  fundamental_data: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
        """
        Calculate all value factors
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            DataFrame with all value factors
        """
        self.logger.info("Calculating all value factors")
        
        factors = {}
        
        # Calculate individual factors
        factors['price_to_book'] = self.calculate_price_to_book(price_data, fundamental_data)
        factors['price_to_earnings'] = self.calculate_price_to_earnings(price_data, fundamental_data)
        factors['price_to_sales'] = self.calculate_price_to_sales(price_data, fundamental_data)
        factors['ev_to_revenue'] = self.calculate_enterprise_value_to_revenue(price_data, fundamental_data)
        factors['price_to_cash_flow'] = self.calculate_price_to_cash_flow(price_data, fundamental_data)
        factors['dividend_yield'] = self.calculate_dividend_yield(price_data, fundamental_data)
        
        # Combine into DataFrame
        value_factors_df = pd.DataFrame(factors)
        
        # Calculate composite value score (lower is better for ratios, higher for yield)
        value_factors_df['value_score'] = self._calculate_composite_value_score(value_factors_df)
        
        self.logger.info(f"Calculated value factors for {len(value_factors_df)} symbols")
        return value_factors_df
    
    def _get_book_value_per_share(self, symbol: str, fundamental_data: Dict[str, Dict[str, Any]]) -> Optional[float]:
        """Get book value per share from fundamental data"""
        if symbol not in fundamental_data:
            return None

        data = fundamental_data[symbol]

        # Try direct Yahoo Finance data
        if 'bookValue' in data and data['bookValue']:
            return float(data['bookValue'])

        # Try priceToBook ratio with current price
        if 'priceToBook' in data and data['priceToBook'] and 'currentPrice' in data:
            pb_ratio = float(data['priceToBook'])
            current_price = float(data['currentPrice'])
            if pb_ratio > 0:
                return current_price / pb_ratio

        # Calculate from total stockholder equity and shares outstanding
        if 'totalStockholderEquity' in data and 'sharesOutstanding' in data:
            equity = data['totalStockholderEquity']
            shares = data['sharesOutstanding']
            if equity and shares and shares > 0:
                return equity / shares

        # Estimate using market cap and P/B ratio
        if 'marketCap' in data and 'currentPrice' in data:
            # Use industry average P/B of 3.5 for tech stocks as fallback
            current_price = float(data['currentPrice'])
            return current_price / 3.5

        return None
    
    def _get_earnings_per_share(self, symbol: str, fundamental_data: Dict[str, Dict[str, Any]]) -> Optional[float]:
        """Get earnings per share from fundamental data"""
        if symbol not in fundamental_data:
            return None

        data = fundamental_data[symbol]

        # Try direct Yahoo Finance data
        if 'trailingEps' in data and data['trailingEps']:
            return float(data['trailingEps'])

        # Try forward EPS
        if 'forwardEps' in data and data['forwardEps']:
            return float(data['forwardEps'])

        # Calculate from P/E ratio and current price
        if 'trailingPE' in data and data['trailingPE'] and 'currentPrice' in data:
            pe_ratio = float(data['trailingPE'])
            current_price = float(data['currentPrice'])
            if pe_ratio > 0:
                return current_price / pe_ratio

        # Calculate from net income and shares outstanding
        if 'netIncomeToCommon' in data and 'sharesOutstanding' in data:
            net_income = data['netIncomeToCommon']
            shares = data['sharesOutstanding']
            if net_income and shares and shares > 0:
                return net_income / shares

        # Estimate using current price and industry average P/E
        if 'currentPrice' in data:
            current_price = float(data['currentPrice'])
            # Use industry average P/E of 25 for tech stocks as fallback
            return current_price / 25.0

        return None
    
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
        
        return None
    
    def _get_revenue(self, symbol: str, fundamental_data: Dict[str, Dict[str, Any]]) -> Optional[float]:
        """Get revenue (TTM) from fundamental data"""
        if symbol not in fundamental_data:
            return None

        data = fundamental_data[symbol]

        # Try direct Yahoo Finance data
        if 'totalRevenue' in data and data['totalRevenue']:
            return float(data['totalRevenue'])

        # Try revenue from quarterly data
        if 'quarterlyRevenue' in data and data['quarterlyRevenue']:
            return float(data['quarterlyRevenue']) * 4  # Annualize

        # Estimate from market cap and P/S ratio
        if 'marketCap' in data:
            market_cap = data['marketCap']
            if market_cap:
                # Use industry average P/S of 5 for tech stocks
                return market_cap / 5.0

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
        
        # Try Alpha Vantage
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        if 'EVToRevenue' in alpha_data and 'RevenueTTM' in alpha_data:
            ev_revenue = alpha_data['EVToRevenue']
            revenue = alpha_data['RevenueTTM']
            if ev_revenue and revenue:
                return float(ev_revenue) * float(revenue)
        
        return None
    
    def _get_operating_cash_flow(self, symbol: str, fundamental_data: Dict[str, Dict[str, Any]]) -> Optional[float]:
        """Get operating cash flow from fundamental data"""
        if symbol not in fundamental_data:
            return None

        data = fundamental_data[symbol]

        # Try direct Yahoo Finance data
        if 'operatingCashflow' in data and data['operatingCashflow']:
            return float(data['operatingCashflow'])

        # Try free cash flow as proxy
        if 'freeCashflow' in data and data['freeCashflow']:
            return float(data['freeCashflow'])

        # Estimate from net income (rough approximation)
        if 'netIncomeToCommon' in data and data['netIncomeToCommon']:
            # Operating cash flow is typically 1.2-1.5x net income for healthy companies
            return float(data['netIncomeToCommon']) * 1.3

        return None
    
    def _get_dividend_per_share(self, symbol: str, fundamental_data: Dict[str, Dict[str, Any]]) -> Optional[float]:
        """Get dividend per share from fundamental data"""
        if symbol not in fundamental_data:
            return None
        
        data = fundamental_data[symbol]
        
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'dividendYield' in yahoo_info and 'currentPrice' in yahoo_info:
            dividend_yield = yahoo_info['dividendYield']
            current_price = yahoo_info['currentPrice']
            if dividend_yield and current_price:
                return float(dividend_yield) * float(current_price)
        
        # Try Alpha Vantage
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        if 'DividendPerShare' in alpha_data and alpha_data['DividendPerShare']:
            return float(alpha_data['DividendPerShare'])
        
        return None
    
    def _calculate_composite_value_score(self, value_factors_df: pd.DataFrame) -> pd.Series:
        """Calculate composite value score"""
        # For value factors, lower ratios are better (except dividend yield)
        score_components = []
        
        # Invert ratios (lower is better)
        ratio_columns = ['price_to_book', 'price_to_earnings', 'price_to_sales', 'ev_to_revenue', 'price_to_cash_flow']
        
        for col in ratio_columns:
            if col in value_factors_df.columns:
                # Use negative log to invert (higher values become more negative)
                col_data = value_factors_df[col].replace(0, np.nan).dropna()
                if len(col_data) > 0:
                    inverted = -np.log(col_data)
                    score_components.append(inverted)
        
        # Dividend yield is positive (higher is better)
        if 'dividend_yield' in value_factors_df.columns:
            dividend_data = value_factors_df['dividend_yield'].dropna()
            if len(dividend_data) > 0:
                score_components.append(dividend_data)

        # Calculate average score
        if score_components:
            # Align all series to common index
            common_index = value_factors_df.index
            aligned_components = []
            for component in score_components:
                aligned = component.reindex(common_index)
                aligned_components.append(aligned)

            if aligned_components:
                scores_df = pd.concat(aligned_components, axis=1)
                composite_score = scores_df.mean(axis=1, skipna=True)
                return composite_score

        return pd.Series(index=value_factors_df.index, dtype=float)
