"""
Institutional-grade performance analytics and reporting
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import logging
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

class PerformanceAnalytics:
    """
    Comprehensive performance analytics for institutional reporting
    """
    
    def __init__(self, benchmark_returns: Optional[pd.Series] = None):
        """
        Initialize performance analytics
        
        Args:
            benchmark_returns: Benchmark returns for comparison (e.g., S&P 500)
        """
        self.benchmark_returns = benchmark_returns
        self.logger = logging.getLogger(__name__)
        
    def generate_performance_report(self, 
                                  portfolio_returns: pd.Series,
                                  portfolio_values: pd.Series,
                                  trades_df: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
        """
        Generate comprehensive institutional performance report
        
        Args:
            portfolio_returns: Portfolio return series
            portfolio_values: Portfolio value series
            trades_df: Trading activity DataFrame
            
        Returns:
            Complete performance report
        """
        self.logger.info("Generating institutional performance report")
        
        report = {
            'summary_statistics': self._calculate_summary_statistics(portfolio_returns),
            'risk_metrics': self._calculate_risk_metrics(portfolio_returns),
            'performance_attribution': self._calculate_performance_attribution(portfolio_returns),
            'drawdown_analysis': self._analyze_drawdowns(portfolio_returns),
            'rolling_metrics': self._calculate_rolling_metrics(portfolio_returns),
            'benchmark_comparison': self._compare_to_benchmark(portfolio_returns),
            'trade_analysis': self._analyze_trades(trades_df) if trades_df is not None else {},
            'charts': self._generate_performance_charts(portfolio_returns, portfolio_values)
        }
        
        return report
    
    def _calculate_summary_statistics(self, returns: pd.Series) -> Dict[str, float]:
        """Calculate comprehensive summary statistics"""
        returns_clean = returns.dropna()
        
        # Basic statistics
        total_return = (1 + returns_clean).prod() - 1
        annualized_return = (1 + total_return) ** (252 / len(returns_clean)) - 1
        volatility = returns_clean.std() * np.sqrt(252)
        
        # Risk-adjusted metrics
        sharpe_ratio = annualized_return / volatility if volatility > 0 else 0
        
        # Calculate Sortino ratio (downside deviation)
        downside_returns = returns_clean[returns_clean < 0]
        downside_deviation = downside_returns.std() * np.sqrt(252)
        sortino_ratio = annualized_return / downside_deviation if downside_deviation > 0 else 0
        
        # Skewness and Kurtosis
        skewness = returns_clean.skew()
        kurtosis = returns_clean.kurtosis()
        
        # Win/Loss statistics
        win_rate = (returns_clean > 0).mean()
        avg_win = returns_clean[returns_clean > 0].mean()
        avg_loss = returns_clean[returns_clean < 0].mean()
        win_loss_ratio = abs(avg_win / avg_loss) if avg_loss != 0 else 0
        
        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'skewness': skewness,
            'kurtosis': kurtosis,
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'win_loss_ratio': win_loss_ratio,
            'best_day': returns_clean.max(),
            'worst_day': returns_clean.min()
        }
    
    def _calculate_risk_metrics(self, returns: pd.Series) -> Dict[str, float]:
        """Calculate comprehensive risk metrics"""
        returns_clean = returns.dropna()
        
        # Value at Risk (VaR)
        var_95 = np.percentile(returns_clean, 5)
        var_99 = np.percentile(returns_clean, 1)
        
        # Expected Shortfall (Conditional VaR)
        es_95 = returns_clean[returns_clean <= var_95].mean()
        es_99 = returns_clean[returns_clean <= var_99].mean()
        
        # Maximum Drawdown
        cumulative = (1 + returns_clean).cumprod()
        rolling_max = cumulative.expanding().max()
        drawdown = (cumulative - rolling_max) / rolling_max
        max_drawdown = drawdown.min()
        
        # Calmar Ratio
        annualized_return = (1 + ((1 + returns_clean).prod() - 1)) ** (252 / len(returns_clean)) - 1
        calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # Beta (if benchmark available)
        beta = np.nan
        if self.benchmark_returns is not None:
            aligned_returns, aligned_benchmark = self._align_series(returns_clean, self.benchmark_returns)
            if len(aligned_returns) > 10:
                covariance = np.cov(aligned_returns, aligned_benchmark)[0, 1]
                benchmark_variance = np.var(aligned_benchmark)
                beta = covariance / benchmark_variance if benchmark_variance > 0 else np.nan
        
        return {
            'var_95': var_95,
            'var_99': var_99,
            'expected_shortfall_95': es_95,
            'expected_shortfall_99': es_99,
            'max_drawdown': max_drawdown,
            'calmar_ratio': calmar_ratio,
            'beta': beta
        }
    
    def _calculate_performance_attribution(self, returns: pd.Series) -> Dict[str, Any]:
        """Calculate performance attribution analysis"""
        returns_clean = returns.dropna()
        
        # Monthly performance
        monthly_returns = returns_clean.resample('M').apply(lambda x: (1 + x).prod() - 1)
        
        # Yearly performance
        yearly_returns = returns_clean.resample('Y').apply(lambda x: (1 + x).prod() - 1)
        
        # Rolling performance
        rolling_12m = returns_clean.rolling(252).apply(lambda x: (1 + x).prod() - 1)
        
        return {
            'monthly_returns': monthly_returns.to_dict(),
            'yearly_returns': yearly_returns.to_dict(),
            'rolling_12m_returns': rolling_12m.dropna().to_dict(),
            'best_month': monthly_returns.max(),
            'worst_month': monthly_returns.min(),
            'positive_months': (monthly_returns > 0).sum(),
            'negative_months': (monthly_returns < 0).sum()
        }
    
    def _analyze_drawdowns(self, returns: pd.Series) -> Dict[str, Any]:
        """Comprehensive drawdown analysis"""
        returns_clean = returns.dropna()
        cumulative = (1 + returns_clean).cumprod()
        rolling_max = cumulative.expanding().max()
        drawdown = (cumulative - rolling_max) / rolling_max
        
        # Find drawdown periods
        drawdown_periods = []
        in_drawdown = False
        start_date = None
        
        for date, dd in drawdown.items():
            if dd < 0 and not in_drawdown:
                # Start of drawdown
                in_drawdown = True
                start_date = date
            elif dd == 0 and in_drawdown:
                # End of drawdown
                in_drawdown = False
                if start_date:
                    period_dd = drawdown[start_date:date]
                    drawdown_periods.append({
                        'start': start_date,
                        'end': date,
                        'duration': len(period_dd),
                        'max_drawdown': period_dd.min()
                    })
        
        # Statistics
        if drawdown_periods:
            avg_duration = np.mean([dd['duration'] for dd in drawdown_periods])
            avg_drawdown = np.mean([dd['max_drawdown'] for dd in drawdown_periods])
            max_duration = max([dd['duration'] for dd in drawdown_periods])
        else:
            avg_duration = avg_drawdown = max_duration = 0
        
        return {
            'max_drawdown': drawdown.min(),
            'current_drawdown': drawdown.iloc[-1],
            'drawdown_periods': len(drawdown_periods),
            'avg_drawdown_duration': avg_duration,
            'avg_drawdown_magnitude': avg_drawdown,
            'max_drawdown_duration': max_duration,
            'time_underwater_pct': (drawdown < 0).mean()
        }
    
    def _calculate_rolling_metrics(self, returns: pd.Series, window: int = 252) -> Dict[str, pd.Series]:
        """Calculate rolling performance metrics"""
        returns_clean = returns.dropna()
        
        rolling_return = returns_clean.rolling(window).apply(lambda x: (1 + x).prod() - 1)
        rolling_volatility = returns_clean.rolling(window).std() * np.sqrt(252)
        rolling_sharpe = rolling_return / rolling_volatility
        
        return {
            'rolling_return': rolling_return.dropna(),
            'rolling_volatility': rolling_volatility.dropna(),
            'rolling_sharpe': rolling_sharpe.dropna()
        }
    
    def _compare_to_benchmark(self, returns: pd.Series) -> Dict[str, Any]:
        """Compare performance to benchmark"""
        if self.benchmark_returns is None:
            return {'error': 'No benchmark provided'}
        
        # Align series
        aligned_returns, aligned_benchmark = self._align_series(returns, self.benchmark_returns)
        
        if len(aligned_returns) < 10:
            return {'error': 'Insufficient overlapping data'}
        
        # Calculate metrics
        portfolio_total = (1 + aligned_returns).prod() - 1
        benchmark_total = (1 + aligned_benchmark).prod() - 1
        excess_return = portfolio_total - benchmark_total
        
        # Tracking error
        excess_returns = aligned_returns - aligned_benchmark
        tracking_error = excess_returns.std() * np.sqrt(252)
        
        # Information ratio
        information_ratio = excess_returns.mean() / excess_returns.std() * np.sqrt(252) if excess_returns.std() > 0 else 0
        
        # Up/Down capture
        up_periods = aligned_benchmark > 0
        down_periods = aligned_benchmark < 0
        
        up_capture = aligned_returns[up_periods].mean() / aligned_benchmark[up_periods].mean() if up_periods.any() else 0
        down_capture = aligned_returns[down_periods].mean() / aligned_benchmark[down_periods].mean() if down_periods.any() else 0
        
        return {
            'portfolio_return': portfolio_total,
            'benchmark_return': benchmark_total,
            'excess_return': excess_return,
            'tracking_error': tracking_error,
            'information_ratio': information_ratio,
            'up_capture': up_capture,
            'down_capture': down_capture
        }
    
    def _analyze_trades(self, trades_df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze trading activity"""
        if trades_df.empty:
            return {}
        
        # Trade statistics
        total_trades = len(trades_df)
        total_volume = trades_df['value'].abs().sum()
        avg_trade_size = trades_df['value'].abs().mean()
        
        # Transaction costs
        total_costs = trades_df['cost'].sum() if 'cost' in trades_df.columns else 0
        cost_ratio = total_costs / total_volume if total_volume > 0 else 0
        
        return {
            'total_trades': total_trades,
            'total_volume': total_volume,
            'avg_trade_size': avg_trade_size,
            'total_transaction_costs': total_costs,
            'cost_ratio': cost_ratio
        }
    
    def _generate_performance_charts(self, returns: pd.Series, values: pd.Series) -> Dict[str, go.Figure]:
        """Generate performance visualization charts"""
        charts = {}

        # Cumulative performance chart
        cumulative_returns = (1 + returns.fillna(0)).cumprod()

        fig_cumulative = go.Figure()
        fig_cumulative.add_trace(go.Scatter(
            x=cumulative_returns.index,
            y=cumulative_returns.values,
            mode='lines',
            name='Strategy',
            line=dict(color='#6366f1', width=2)
        ))

        if self.benchmark_returns is not None:
            aligned_returns, aligned_benchmark = self._align_series(returns, self.benchmark_returns)
            benchmark_cumulative = (1 + aligned_benchmark.fillna(0)).cumprod()

            fig_cumulative.add_trace(go.Scatter(
                x=benchmark_cumulative.index,
                y=benchmark_cumulative.values,
                mode='lines',
                name='Benchmark',
                line=dict(color='#ef4444', width=2, dash='dash')
            ))

        fig_cumulative.update_layout(
            title='Cumulative Performance',
            xaxis_title='Date',
            yaxis_title='Cumulative Return',
            template='plotly_dark',
            height=400
        )
        charts['cumulative_performance'] = fig_cumulative

        # Drawdown chart
        cumulative = (1 + returns.fillna(0)).cumprod()
        rolling_max = cumulative.expanding().max()
        drawdown = (cumulative - rolling_max) / rolling_max

        fig_drawdown = go.Figure()
        fig_drawdown.add_trace(go.Scatter(
            x=drawdown.index,
            y=drawdown.values,
            mode='lines',
            fill='tonexty',
            name='Drawdown',
            line=dict(color='#ef4444'),
            fillcolor='rgba(239, 68, 68, 0.3)'
        ))

        fig_drawdown.update_layout(
            title='Drawdown Analysis',
            xaxis_title='Date',
            yaxis_title='Drawdown (%)',
            template='plotly_dark',
            height=300
        )
        charts['drawdown_chart'] = fig_drawdown

        return charts
    
    def _align_series(self, series1: pd.Series, series2: pd.Series) -> Tuple[pd.Series, pd.Series]:
        """Align two time series"""
        common_dates = series1.index.intersection(series2.index)
        return series1.loc[common_dates], series2.loc[common_dates]
