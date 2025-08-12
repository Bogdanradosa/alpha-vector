"""
Data validation utilities
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
import logging
from datetime import datetime, timedelta

class DataValidator:
    """Validates financial data for quality and completeness"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def validate_price_data(self, data: pd.DataFrame, symbol: str) -> Dict[str, Any]:
        """
        Validate price data quality
        
        Args:
            data: Price DataFrame with OHLCV columns
            symbol: Stock symbol
            
        Returns:
            Validation results dictionary
        """
        results = {
            'symbol': symbol,
            'is_valid': True,
            'warnings': [],
            'errors': [],
            'data_quality_score': 100,
            'record_count': len(data),
            'date_range': None,
            'missing_data_pct': 0,
            'anomalies': []
        }
        
        if data.empty:
            results['is_valid'] = False
            results['errors'].append("No price data available")
            results['data_quality_score'] = 0
            return results
        
        # Check required columns
        required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        missing_columns = [col for col in required_columns if col not in data.columns]
        
        if missing_columns:
            results['errors'].append(f"Missing required columns: {missing_columns}")
            results['data_quality_score'] -= 20
        
        # Date range
        if not data.empty:
            results['date_range'] = {
                'start': data.index.min().strftime('%Y-%m-%d'),
                'end': data.index.max().strftime('%Y-%m-%d'),
                'days': (data.index.max() - data.index.min()).days
            }
        
        # Check for missing data
        missing_data = data.isnull().sum().sum()
        total_data_points = data.size
        missing_pct = (missing_data / total_data_points) * 100 if total_data_points > 0 else 0
        results['missing_data_pct'] = round(missing_pct, 2)
        
        if missing_pct > 5:
            results['warnings'].append(f"High missing data percentage: {missing_pct:.1f}%")
            results['data_quality_score'] -= min(20, missing_pct)
        
        # Check for price anomalies
        if 'Close' in data.columns:
            close_prices = data['Close'].dropna()
            
            if len(close_prices) > 1:
                # Check for extreme price movements (>50% in one day)
                daily_returns = close_prices.pct_change().dropna()
                extreme_moves = daily_returns[abs(daily_returns) > 0.5]
                
                if len(extreme_moves) > 0:
                    results['anomalies'].append({
                        'type': 'extreme_price_movements',
                        'count': len(extreme_moves),
                        'dates': extreme_moves.index.strftime('%Y-%m-%d').tolist()
                    })
                    results['warnings'].append(f"Found {len(extreme_moves)} extreme price movements (>50%)")
                    results['data_quality_score'] -= min(10, len(extreme_moves) * 2)
                
                # Check for zero or negative prices
                invalid_prices = close_prices[close_prices <= 0]
                if len(invalid_prices) > 0:
                    results['errors'].append(f"Found {len(invalid_prices)} zero or negative prices")
                    results['data_quality_score'] -= 30
                    results['is_valid'] = False
        
        # Check OHLC consistency
        if all(col in data.columns for col in ['Open', 'High', 'Low', 'Close']):
            # High should be >= Open, Close, Low
            high_violations = ((data['High'] < data['Open']) | 
                             (data['High'] < data['Close']) | 
                             (data['High'] < data['Low'])).sum()
            
            # Low should be <= Open, Close, High
            low_violations = ((data['Low'] > data['Open']) | 
                            (data['Low'] > data['Close']) | 
                            (data['Low'] > data['High'])).sum()
            
            total_violations = high_violations + low_violations
            if total_violations > 0:
                results['warnings'].append(f"Found {total_violations} OHLC consistency violations")
                results['data_quality_score'] -= min(15, total_violations)
        
        # Check volume data
        if 'Volume' in data.columns:
            volume_data = data['Volume'].dropna()
            zero_volume_days = (volume_data == 0).sum()
            
            if zero_volume_days > len(volume_data) * 0.1:  # More than 10% zero volume
                results['warnings'].append(f"High number of zero volume days: {zero_volume_days}")
                results['data_quality_score'] -= 10
        
        # Final validation
        if results['data_quality_score'] < 50:
            results['is_valid'] = False
        
        results['data_quality_score'] = max(0, results['data_quality_score'])
        
        return results
    
    def validate_fundamental_data(self, data: Dict[str, Any], symbol: str) -> Dict[str, Any]:
        """
        Validate fundamental data quality
        
        Args:
            data: Fundamental data dictionary
            symbol: Stock symbol
            
        Returns:
            Validation results dictionary
        """
        results = {
            'symbol': symbol,
            'is_valid': True,
            'warnings': [],
            'errors': [],
            'data_quality_score': 100,
            'data_sources': [],
            'key_metrics_available': [],
            'missing_metrics': []
        }
        
        if not data:
            results['is_valid'] = False
            results['errors'].append("No fundamental data available")
            results['data_quality_score'] = 0
            return results
        
        # Check data sources
        if 'yahoo_info' in data and data['yahoo_info']:
            results['data_sources'].append('yahoo_finance')
        
        if 'alpha_vantage' in data and data['alpha_vantage']:
            results['data_sources'].append('alpha_vantage')
        
        if not results['data_sources']:
            results['errors'].append("No valid data sources found")
            results['data_quality_score'] -= 50
        
        # Key metrics to check for
        key_metrics = {
            'market_cap': ['marketCap', 'MarketCapitalization'],
            'pe_ratio': ['trailingPE', 'PERatio'],
            'book_value': ['bookValue', 'BookValue'],
            'revenue': ['totalRevenue', 'RevenueTTM'],
            'profit_margin': ['profitMargin', 'ProfitMargin'],
            'roe': ['returnOnEquity', 'ReturnOnEquityTTM'],
            'debt_to_equity': ['debtToEquity', 'DebtToEquityRatio']
        }
        
        # Check Yahoo Finance data
        yahoo_data = data.get('yahoo_info', {})
        alpha_data = data.get('alpha_vantage', {}).get('overview', {})
        
        for metric_name, field_names in key_metrics.items():
            found = False
            
            for field in field_names:
                if (field in yahoo_data and yahoo_data[field] is not None) or \
                   (field in alpha_data and alpha_data[field] is not None):
                    results['key_metrics_available'].append(metric_name)
                    found = True
                    break
            
            if not found:
                results['missing_metrics'].append(metric_name)
        
        # Score based on available metrics
        metrics_score = (len(results['key_metrics_available']) / len(key_metrics)) * 30
        results['data_quality_score'] = 70 + metrics_score
        
        if len(results['missing_metrics']) > len(key_metrics) * 0.5:
            results['warnings'].append(f"Missing many key metrics: {results['missing_metrics']}")
            results['data_quality_score'] -= 20
        
        # Check for data freshness
        last_updated = data.get('last_updated')
        if last_updated:
            try:
                update_date = datetime.fromisoformat(last_updated.replace('Z', '+00:00'))
                days_old = (datetime.now() - update_date.replace(tzinfo=None)).days
                
                if days_old > 30:
                    results['warnings'].append(f"Data is {days_old} days old")
                    results['data_quality_score'] -= min(10, days_old / 10)
            except Exception:
                results['warnings'].append("Could not parse last updated date")
        
        # Final validation
        if results['data_quality_score'] < 40:
            results['is_valid'] = False
        
        results['data_quality_score'] = max(0, round(results['data_quality_score'], 1))
        
        return results
    
    def validate_symbol_list(self, symbols: List[str]) -> Dict[str, Any]:
        """
        Validate a list of stock symbols
        
        Args:
            symbols: List of symbols to validate
            
        Returns:
            Validation results
        """
        results = {
            'total_symbols': len(symbols),
            'valid_symbols': [],
            'invalid_symbols': [],
            'duplicate_symbols': [],
            'warnings': []
        }
        
        # Check for duplicates
        seen = set()
        for symbol in symbols:
            if symbol in seen:
                results['duplicate_symbols'].append(symbol)
            else:
                seen.add(symbol)
        
        # Basic symbol format validation
        for symbol in set(symbols):  # Remove duplicates for validation
            if self._is_valid_symbol_format(symbol):
                results['valid_symbols'].append(symbol)
            else:
                results['invalid_symbols'].append(symbol)
        
        if results['duplicate_symbols']:
            results['warnings'].append(f"Found duplicate symbols: {results['duplicate_symbols']}")
        
        if results['invalid_symbols']:
            results['warnings'].append(f"Invalid symbol formats: {results['invalid_symbols']}")
        
        return results
    
    def _is_valid_symbol_format(self, symbol: str) -> bool:
        """Check if symbol has valid format"""
        if not symbol or not isinstance(symbol, str):
            return False
        
        # Basic checks
        symbol = symbol.strip().upper()
        
        # Length check (1-5 characters typically)
        if len(symbol) < 1 or len(symbol) > 10:
            return False
        
        # Character check (letters, numbers, dots, hyphens)
        if not all(c.isalnum() or c in '.-' for c in symbol):
            return False
        
        return True
    
    def generate_data_quality_report(self, 
                                   price_validations: Dict[str, Dict[str, Any]], 
                                   fundamental_validations: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate comprehensive data quality report
        
        Args:
            price_validations: Price validation results by symbol
            fundamental_validations: Fundamental validation results by symbol
            
        Returns:
            Comprehensive quality report
        """
        report = {
            'generated_at': datetime.now().isoformat(),
            'summary': {
                'total_symbols': 0,
                'symbols_with_valid_prices': 0,
                'symbols_with_valid_fundamentals': 0,
                'average_price_quality_score': 0,
                'average_fundamental_quality_score': 0
            },
            'issues': {
                'high_priority': [],
                'medium_priority': [],
                'low_priority': []
            },
            'recommendations': []
        }
        
        all_symbols = set(list(price_validations.keys()) + list(fundamental_validations.keys()))
        report['summary']['total_symbols'] = len(all_symbols)
        
        price_scores = []
        fundamental_scores = []
        
        for symbol in all_symbols:
            # Price data analysis
            if symbol in price_validations:
                price_val = price_validations[symbol]
                if price_val['is_valid']:
                    report['summary']['symbols_with_valid_prices'] += 1
                price_scores.append(price_val['data_quality_score'])
                
                # Categorize issues
                if not price_val['is_valid']:
                    report['issues']['high_priority'].append(f"{symbol}: Invalid price data")
                elif price_val['data_quality_score'] < 70:
                    report['issues']['medium_priority'].append(f"{symbol}: Low price data quality ({price_val['data_quality_score']})")
            
            # Fundamental data analysis
            if symbol in fundamental_validations:
                fund_val = fundamental_validations[symbol]
                if fund_val['is_valid']:
                    report['summary']['symbols_with_valid_fundamentals'] += 1
                fundamental_scores.append(fund_val['data_quality_score'])
                
                # Categorize issues
                if not fund_val['is_valid']:
                    report['issues']['high_priority'].append(f"{symbol}: Invalid fundamental data")
                elif fund_val['data_quality_score'] < 70:
                    report['issues']['medium_priority'].append(f"{symbol}: Low fundamental data quality ({fund_val['data_quality_score']})")
        
        # Calculate averages
        if price_scores:
            report['summary']['average_price_quality_score'] = round(sum(price_scores) / len(price_scores), 1)
        
        if fundamental_scores:
            report['summary']['average_fundamental_quality_score'] = round(sum(fundamental_scores) / len(fundamental_scores), 1)
        
        # Generate recommendations
        if report['summary']['average_price_quality_score'] < 80:
            report['recommendations'].append("Consider refreshing price data for better quality")
        
        if report['summary']['average_fundamental_quality_score'] < 80:
            report['recommendations'].append("Consider updating fundamental data sources")
        
        if len(report['issues']['high_priority']) > 0:
            report['recommendations'].append("Address high priority data issues before analysis")
        
        return report
