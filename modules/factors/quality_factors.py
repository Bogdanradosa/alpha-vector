"""
Quality factor calculations
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import logging

class QualityFactors:
    """Calculate quality-based factors for stocks"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def calculate_return_on_equity(self, 
                                 fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate Return on Equity (ROE)
        
        Args:
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of ROE values by symbol
        """
        roe_values = {}
        
        for symbol, data in fundamental_data.items():
            try:
                roe = self._get_return_on_equity(symbol, data)
                if roe is not None:
                    roe_values[symbol] = roe
                    self.logger.debug(f"{symbol} ROE: {roe:.4f}")
                
            except Exception as e:
                self.logger.error(f"Error calculating ROE for {symbol}: {e}")
                continue
        
        return pd.Series(roe_values, name='return_on_equity')
    
    def calculate_return_on_assets(self, 
                                 fundamental_data: Dict[str, Dict[str, Any]]) -> pd.Series:
        """
        Calculate Return on Assets (ROA)
        
        Args:
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            Series of ROA values by symbol
        """
        roa_values = {}
        
        for symbol, data in fundamental_data.items():
            try:
                roa = self._get_return_on_assets(symbol, data)
                if roa is not None:
                    roa_values[symbol] = roa
                    self.logger.debug(f"{symbol} ROA: {roa:.4f}")
                
            except Exception as e:
                self.logger.error(f"Error calculating ROA for {symbol}: {e}")
                continue
        
        return pd.Series(roa_values, name='return_on_assets')
    
    def calculate_profit_margins(self, 
                               fundamental_data: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
        """
        Calculate various profit margins
        
        Args:
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            DataFrame with profit margin metrics
        """
        margin_data = {}
        
        for symbol, data in fundamental_data.items():
            try:
                symbol_margins = {}
                
                # Gross profit margin
                gross_margin = self._get_gross_profit_margin(symbol, data)
                if gross_margin is not None:
                    symbol_margins['gross_profit_margin'] = gross_margin
                
                # Operating margin
                operating_margin = self._get_operating_margin(symbol, data)
                if operating_margin is not None:
                    symbol_margins['operating_margin'] = operating_margin
                
                # Net profit margin
                net_margin = self._get_net_profit_margin(symbol, data)
                if net_margin is not None:
                    symbol_margins['net_profit_margin'] = net_margin
                
                if symbol_margins:
                    margin_data[symbol] = symbol_margins
                
            except Exception as e:
                self.logger.error(f"Error calculating margins for {symbol}: {e}")
                continue
        
        return pd.DataFrame(margin_data).T
    
    def calculate_debt_ratios(self, 
                            fundamental_data: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
        """
        Calculate debt-related quality metrics
        
        Args:
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            DataFrame with debt ratio metrics
        """
        debt_data = {}
        
        for symbol, data in fundamental_data.items():
            try:
                symbol_debt = {}
                
                # Debt-to-equity ratio
                debt_to_equity = self._get_debt_to_equity(symbol, data)
                if debt_to_equity is not None:
                    symbol_debt['debt_to_equity'] = debt_to_equity
                
                # Current ratio
                current_ratio = self._get_current_ratio(symbol, data)
                if current_ratio is not None:
                    symbol_debt['current_ratio'] = current_ratio
                
                # Quick ratio
                quick_ratio = self._get_quick_ratio(symbol, data)
                if quick_ratio is not None:
                    symbol_debt['quick_ratio'] = quick_ratio
                
                # Interest coverage ratio
                interest_coverage = self._get_interest_coverage_ratio(symbol, data)
                if interest_coverage is not None:
                    symbol_debt['interest_coverage'] = interest_coverage
                
                if symbol_debt:
                    debt_data[symbol] = symbol_debt
                
            except Exception as e:
                self.logger.error(f"Error calculating debt ratios for {symbol}: {e}")
                continue
        
        return pd.DataFrame(debt_data).T
    
    def calculate_growth_metrics(self, 
                               fundamental_data: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
        """
        Calculate growth quality metrics
        
        Args:
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            DataFrame with growth metrics
        """
        growth_data = {}
        
        for symbol, data in fundamental_data.items():
            try:
                symbol_growth = {}
                
                # Revenue growth
                revenue_growth = self._get_revenue_growth(symbol, data)
                if revenue_growth is not None:
                    symbol_growth['revenue_growth'] = revenue_growth
                
                # Earnings growth
                earnings_growth = self._get_earnings_growth(symbol, data)
                if earnings_growth is not None:
                    symbol_growth['earnings_growth'] = earnings_growth
                
                # Quarterly earnings growth
                quarterly_earnings_growth = self._get_quarterly_earnings_growth(symbol, data)
                if quarterly_earnings_growth is not None:
                    symbol_growth['quarterly_earnings_growth'] = quarterly_earnings_growth
                
                if symbol_growth:
                    growth_data[symbol] = symbol_growth
                
            except Exception as e:
                self.logger.error(f"Error calculating growth metrics for {symbol}: {e}")
                continue
        
        return pd.DataFrame(growth_data).T
    
    def calculate_efficiency_metrics(self, 
                                   fundamental_data: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
        """
        Calculate operational efficiency metrics
        
        Args:
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            DataFrame with efficiency metrics
        """
        efficiency_data = {}
        
        for symbol, data in fundamental_data.items():
            try:
                symbol_efficiency = {}
                
                # Asset turnover
                asset_turnover = self._get_asset_turnover(symbol, data)
                if asset_turnover is not None:
                    symbol_efficiency['asset_turnover'] = asset_turnover
                
                # Inventory turnover
                inventory_turnover = self._get_inventory_turnover(symbol, data)
                if inventory_turnover is not None:
                    symbol_efficiency['inventory_turnover'] = inventory_turnover
                
                # Receivables turnover
                receivables_turnover = self._get_receivables_turnover(symbol, data)
                if receivables_turnover is not None:
                    symbol_efficiency['receivables_turnover'] = receivables_turnover
                
                if symbol_efficiency:
                    efficiency_data[symbol] = symbol_efficiency
                
            except Exception as e:
                self.logger.error(f"Error calculating efficiency metrics for {symbol}: {e}")
                continue
        
        return pd.DataFrame(efficiency_data).T
    
    def calculate_all_quality_factors(self, 
                                    fundamental_data: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
        """
        Calculate all quality factors
        
        Args:
            fundamental_data: Dictionary of fundamental data by symbol
            
        Returns:
            DataFrame with all quality factors
        """
        self.logger.info("Calculating all quality factors")
        
        # Calculate individual factor groups
        roe_series = self.calculate_return_on_equity(fundamental_data)
        roa_series = self.calculate_return_on_assets(fundamental_data)
        margins_df = self.calculate_profit_margins(fundamental_data)
        debt_df = self.calculate_debt_ratios(fundamental_data)
        growth_df = self.calculate_growth_metrics(fundamental_data)
        efficiency_df = self.calculate_efficiency_metrics(fundamental_data)
        
        # Combine all factors
        all_factors = []
        
        if not roe_series.empty:
            all_factors.append(roe_series.to_frame())
        
        if not roa_series.empty:
            all_factors.append(roa_series.to_frame())
        
        for df in [margins_df, debt_df, growth_df, efficiency_df]:
            if not df.empty:
                all_factors.append(df)
        
        if all_factors:
            quality_factors_df = pd.concat(all_factors, axis=1, sort=False)
            
            # Calculate composite quality score
            quality_factors_df['quality_score'] = self._calculate_composite_quality_score(quality_factors_df)
            
            self.logger.info(f"Calculated quality factors for {len(quality_factors_df)} symbols")
            return quality_factors_df
        else:
            return pd.DataFrame()
    
    def _get_return_on_equity(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get ROE from fundamental data"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'returnOnEquity' in yahoo_info and yahoo_info['returnOnEquity']:
            return float(yahoo_info['returnOnEquity'])
        
        # Try Alpha Vantage
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        if 'ReturnOnEquityTTM' in alpha_data and alpha_data['ReturnOnEquityTTM']:
            return float(alpha_data['ReturnOnEquityTTM'])
        
        return None
    
    def _get_return_on_assets(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get ROA from fundamental data"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'returnOnAssets' in yahoo_info and yahoo_info['returnOnAssets']:
            return float(yahoo_info['returnOnAssets'])
        
        # Try Alpha Vantage
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        if 'ReturnOnAssetsTTM' in alpha_data and alpha_data['ReturnOnAssetsTTM']:
            return float(alpha_data['ReturnOnAssetsTTM'])
        
        return None
    
    def _get_gross_profit_margin(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get gross profit margin from fundamental data"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'grossProfitMargin' in yahoo_info and yahoo_info['grossProfitMargin']:
            return float(yahoo_info['grossProfitMargin'])
        
        # Try Alpha Vantage
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        if 'GrossProfitTTM' in alpha_data and 'RevenueTTM' in alpha_data:
            gross_profit = alpha_data['GrossProfitTTM']
            revenue = alpha_data['RevenueTTM']
            if gross_profit and revenue and float(revenue) > 0:
                return float(gross_profit) / float(revenue)
        
        return None
    
    def _get_operating_margin(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get operating margin from fundamental data"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'operatingMargin' in yahoo_info and yahoo_info['operatingMargin']:
            return float(yahoo_info['operatingMargin'])
        
        # Try Alpha Vantage
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        if 'OperatingMarginTTM' in alpha_data and alpha_data['OperatingMarginTTM']:
            return float(alpha_data['OperatingMarginTTM'])
        
        return None
    
    def _get_net_profit_margin(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get net profit margin from fundamental data"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'profitMargin' in yahoo_info and yahoo_info['profitMargin']:
            return float(yahoo_info['profitMargin'])
        
        # Try Alpha Vantage
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        if 'ProfitMargin' in alpha_data and alpha_data['ProfitMargin']:
            return float(alpha_data['ProfitMargin'])
        
        return None
    
    def _get_debt_to_equity(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get debt-to-equity ratio from fundamental data"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'debtToEquity' in yahoo_info and yahoo_info['debtToEquity']:
            return float(yahoo_info['debtToEquity'])
        
        # Try Alpha Vantage balance sheet
        alpha_data = data.get('alpha_vantage', {})
        if 'balance_sheet' in alpha_data and alpha_data['balance_sheet'] is not None:
            balance_sheet = alpha_data['balance_sheet']
            if not balance_sheet.empty:
                latest = balance_sheet.iloc[-1]
                total_debt = latest.get('totalDebt', 0) or 0
                total_equity = latest.get('totalShareholderEquity', 0) or 0
                
                if float(total_equity) > 0:
                    return float(total_debt) / float(total_equity)
        
        return None
    
    def _get_current_ratio(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get current ratio from fundamental data"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'currentRatio' in yahoo_info and yahoo_info['currentRatio']:
            return float(yahoo_info['currentRatio'])
        
        # Try Alpha Vantage balance sheet
        alpha_data = data.get('alpha_vantage', {})
        if 'balance_sheet' in alpha_data and alpha_data['balance_sheet'] is not None:
            balance_sheet = alpha_data['balance_sheet']
            if not balance_sheet.empty:
                latest = balance_sheet.iloc[-1]
                current_assets = latest.get('totalCurrentAssets', 0) or 0
                current_liabilities = latest.get('totalCurrentLiabilities', 0) or 0
                
                if float(current_liabilities) > 0:
                    return float(current_assets) / float(current_liabilities)
        
        return None
    
    def _get_quick_ratio(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get quick ratio from fundamental data"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'quickRatio' in yahoo_info and yahoo_info['quickRatio']:
            return float(yahoo_info['quickRatio'])
        
        return None
    
    def _get_interest_coverage_ratio(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get interest coverage ratio from fundamental data"""
        # Try Alpha Vantage income statement
        alpha_data = data.get('alpha_vantage', {})
        if 'income_statement' in alpha_data and alpha_data['income_statement'] is not None:
            income_stmt = alpha_data['income_statement']
            if not income_stmt.empty:
                latest = income_stmt.iloc[-1]
                ebit = latest.get('ebit', 0) or 0
                interest_expense = latest.get('interestExpense', 0) or 0
                
                if float(interest_expense) > 0:
                    return float(ebit) / float(interest_expense)
        
        return None
    
    def _get_revenue_growth(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get revenue growth from fundamental data"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'revenueGrowth' in yahoo_info and yahoo_info['revenueGrowth']:
            return float(yahoo_info['revenueGrowth'])
        
        # Try Alpha Vantage
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        if 'QuarterlyRevenueGrowthYOY' in alpha_data and alpha_data['QuarterlyRevenueGrowthYOY']:
            return float(alpha_data['QuarterlyRevenueGrowthYOY'])
        
        return None
    
    def _get_earnings_growth(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get earnings growth from fundamental data"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'earningsGrowth' in yahoo_info and yahoo_info['earningsGrowth']:
            return float(yahoo_info['earningsGrowth'])
        
        return None
    
    def _get_quarterly_earnings_growth(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get quarterly earnings growth from fundamental data"""
        # Try Yahoo Finance first
        yahoo_info = data.get('yahoo_info', {})
        if 'earningsQuarterlyGrowth' in yahoo_info and yahoo_info['earningsQuarterlyGrowth']:
            return float(yahoo_info['earningsQuarterlyGrowth'])
        
        # Try Alpha Vantage
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        if 'QuarterlyEarningsGrowthYOY' in alpha_data and alpha_data['QuarterlyEarningsGrowthYOY']:
            return float(alpha_data['QuarterlyEarningsGrowthYOY'])
        
        return None
    
    def _get_asset_turnover(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get asset turnover from fundamental data"""
        # Calculate from revenue and total assets
        alpha_data = data.get('alpha_vantage', {})
        overview = alpha_data.get('overview', {})
        balance_sheet = alpha_data.get('balance_sheet')
        
        if overview and balance_sheet is not None and not balance_sheet.empty:
            revenue = overview.get('RevenueTTM')
            latest_bs = balance_sheet.iloc[-1]
            total_assets = latest_bs.get('totalAssets')
            
            if revenue and total_assets and float(total_assets) > 0:
                return float(revenue) / float(total_assets)
        
        return None
    
    def _get_inventory_turnover(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get inventory turnover from fundamental data"""
        # This would require cost of goods sold and inventory data
        # Implementation depends on data availability
        return None
    
    def _get_receivables_turnover(self, symbol: str, data: Dict[str, Any]) -> Optional[float]:
        """Get receivables turnover from fundamental data"""
        # This would require revenue and accounts receivable data
        # Implementation depends on data availability
        return None
    
    def _calculate_composite_quality_score(self, quality_df: pd.DataFrame) -> pd.Series:
        """Calculate composite quality score"""
        # Define positive and negative indicators
        positive_indicators = [
            'return_on_equity', 'return_on_assets', 'gross_profit_margin',
            'operating_margin', 'net_profit_margin', 'current_ratio', 'quick_ratio',
            'interest_coverage', 'revenue_growth', 'earnings_growth',
            'quarterly_earnings_growth', 'asset_turnover'
        ]
        
        negative_indicators = ['debt_to_equity']
        
        score_components = []
        
        # Positive indicators (higher is better)
        for indicator in positive_indicators:
            if indicator in quality_df.columns:
                normalized = quality_df[indicator].rank(pct=True)
                score_components.append(normalized)
        
        # Negative indicators (lower is better)
        for indicator in negative_indicators:
            if indicator in quality_df.columns:
                normalized = (1 - quality_df[indicator].rank(pct=True))
                score_components.append(normalized)
        
        # Calculate average score
        if score_components:
            composite_score = pd.concat(score_components, axis=1).mean(axis=1, skipna=True)
            return composite_score
        else:
            return pd.Series(index=quality_df.index, dtype=float)
