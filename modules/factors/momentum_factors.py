"""
Momentum factor calculations
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import logging
import sys
sys.path.append('../utils')
from utils.financial_calculations import FinancialCalculations

class MomentumFactors:
    """Calculate momentum-based factors for stocks"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.default_periods = [21, 63, 126, 252]  # 1M, 3M, 6M, 12M in trading days
    
    def calculate_price_momentum(self, 
                               price_data: Dict[str, pd.DataFrame],
                               periods: Optional[List[int]] = None,
                               skip_recent_days: int = 21) -> pd.DataFrame:
        """
        Calculate price momentum over multiple periods
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            periods: List of periods in trading days (default: [21, 63, 126, 252])
            skip_recent_days: Days to skip from recent data to avoid short-term reversals
            
        Returns:
            DataFrame with momentum factors for each period
        """
        if periods is None:
            periods = self.default_periods
        
        momentum_data = {}
        
        for symbol, df in price_data.items():
            if df.empty or len(df) < 50:  # Reduced minimum data requirement
                self.logger.warning(f"Insufficient data for {symbol}")
                continue
            
            try:
                symbol_momentum = {}
                
                # Use adjusted close if available, otherwise close
                price_col = 'Adj Close' if 'Adj Close' in df.columns else 'Close'
                prices = df[price_col]
                
                for period in periods:
                    # Calculate momentum with available data
                    required_length = min(period + skip_recent_days, len(prices) - 1)
                    if len(prices) > required_length:
                        end_idx = max(len(prices) - skip_recent_days - 1, 0)
                        start_idx = max(end_idx - period, 0)

                        if start_idx < end_idx:
                            end_price = prices.iloc[end_idx]
                            start_price = prices.iloc[start_idx]

                            if start_price > 0:
                                momentum = (end_price / start_price) - 1
                                symbol_momentum[f'momentum_{period}d'] = momentum
                            else:
                                symbol_momentum[f'momentum_{period}d'] = np.nan
                        else:
                            symbol_momentum[f'momentum_{period}d'] = np.nan
                    else:
                        symbol_momentum[f'momentum_{period}d'] = np.nan
                
                momentum_data[symbol] = symbol_momentum
                self.logger.debug(f"Calculated momentum for {symbol}")
                
            except Exception as e:
                self.logger.error(f"Error calculating momentum for {symbol}: {e}")
                continue
        
        momentum_df = pd.DataFrame(momentum_data).T
        
        # Calculate composite momentum score
        momentum_df['momentum_score'] = self._calculate_composite_momentum_score(momentum_df)
        
        self.logger.info(f"Calculated momentum factors for {len(momentum_df)} symbols")
        return momentum_df
    
    def calculate_risk_adjusted_momentum(self, 
                                       price_data: Dict[str, pd.DataFrame],
                                       periods: Optional[List[int]] = None) -> pd.DataFrame:
        """
        Calculate risk-adjusted momentum (momentum / volatility)
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            periods: List of periods in trading days
            
        Returns:
            DataFrame with risk-adjusted momentum factors
        """
        if periods is None:
            periods = self.default_periods
        
        risk_adj_momentum = {}
        
        for symbol, df in price_data.items():
            if df.empty or len(df) < max(periods) + 21:
                continue
            
            try:
                symbol_data = {}
                
                price_col = 'Adj Close' if 'Adj Close' in df.columns else 'Close'
                prices = df[price_col]
                returns = prices.pct_change().dropna()
                
                for period in periods:
                    if len(returns) > period:
                        # Calculate momentum
                        period_returns = returns.iloc[-period:]
                        momentum = (1 + period_returns).prod() - 1
                        
                        # Calculate volatility
                        volatility = period_returns.std() * np.sqrt(252)
                        
                        if volatility > 0:
                            risk_adj_mom = momentum / volatility
                            symbol_data[f'risk_adj_momentum_{period}d'] = risk_adj_mom
                        else:
                            symbol_data[f'risk_adj_momentum_{period}d'] = np.nan
                    else:
                        symbol_data[f'risk_adj_momentum_{period}d'] = np.nan
                
                risk_adj_momentum[symbol] = symbol_data
                
            except Exception as e:
                self.logger.error(f"Error calculating risk-adjusted momentum for {symbol}: {e}")
                continue
        
        risk_adj_df = pd.DataFrame(risk_adj_momentum).T
        
        # Calculate composite score
        risk_adj_df['risk_adj_momentum_score'] = self._calculate_composite_momentum_score(risk_adj_df)
        
        return risk_adj_df
    
    def calculate_relative_strength(self, 
                                  price_data: Dict[str, pd.DataFrame],
                                  benchmark_data: pd.DataFrame,
                                  periods: Optional[List[int]] = None) -> pd.DataFrame:
        """
        Calculate relative strength vs benchmark
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            benchmark_data: Benchmark price DataFrame
            periods: List of periods in trading days
            
        Returns:
            DataFrame with relative strength factors
        """
        if periods is None:
            periods = self.default_periods
        
        if benchmark_data.empty:
            self.logger.error("Benchmark data is empty")
            return pd.DataFrame()
        
        rel_strength_data = {}
        
        # Get benchmark returns
        benchmark_col = 'Adj Close' if 'Adj Close' in benchmark_data.columns else 'Close'
        benchmark_prices = benchmark_data[benchmark_col]
        benchmark_returns = benchmark_prices.pct_change().dropna()
        
        for symbol, df in price_data.items():
            if df.empty:
                continue
            
            try:
                symbol_data = {}
                
                price_col = 'Adj Close' if 'Adj Close' in df.columns else 'Close'
                prices = df[price_col]
                returns = prices.pct_change().dropna()
                
                # Align dates with benchmark
                aligned_data = pd.concat([returns, benchmark_returns], axis=1, join='inner')
                if aligned_data.empty:
                    continue
                
                stock_returns_aligned = aligned_data.iloc[:, 0]
                benchmark_returns_aligned = aligned_data.iloc[:, 1]
                
                for period in periods:
                    if len(stock_returns_aligned) > period:
                        # Calculate relative performance
                        stock_period_return = (1 + stock_returns_aligned.iloc[-period:]).prod() - 1
                        benchmark_period_return = (1 + benchmark_returns_aligned.iloc[-period:]).prod() - 1
                        
                        relative_strength = stock_period_return - benchmark_period_return
                        symbol_data[f'rel_strength_{period}d'] = relative_strength
                    else:
                        symbol_data[f'rel_strength_{period}d'] = np.nan
                
                rel_strength_data[symbol] = symbol_data
                
            except Exception as e:
                self.logger.error(f"Error calculating relative strength for {symbol}: {e}")
                continue
        
        rel_strength_df = pd.DataFrame(rel_strength_data).T
        
        # Calculate composite score
        rel_strength_df['rel_strength_score'] = self._calculate_composite_momentum_score(rel_strength_df)
        
        return rel_strength_df
    
    def calculate_momentum_consistency(self, 
                                     price_data: Dict[str, pd.DataFrame],
                                     period: int = 252) -> pd.Series:
        """
        Calculate momentum consistency (percentage of positive return periods)
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            period: Period to analyze in trading days
            
        Returns:
            Series of momentum consistency scores
        """
        consistency_scores = {}
        
        for symbol, df in price_data.items():
            if df.empty or len(df) < period:
                continue
            
            try:
                price_col = 'Adj Close' if 'Adj Close' in df.columns else 'Close'
                prices = df[price_col].iloc[-period:]
                
                # Calculate rolling monthly returns
                monthly_returns = prices.resample('M').last().pct_change().dropna()
                
                if len(monthly_returns) > 0:
                    positive_months = (monthly_returns > 0).sum()
                    total_months = len(monthly_returns)
                    consistency = positive_months / total_months
                    consistency_scores[symbol] = consistency
                
            except Exception as e:
                self.logger.error(f"Error calculating momentum consistency for {symbol}: {e}")
                continue
        
        return pd.Series(consistency_scores, name='momentum_consistency')
    
    def calculate_trend_strength(self, 
                               price_data: Dict[str, pd.DataFrame],
                               short_window: int = 50,
                               long_window: int = 200) -> pd.Series:
        """
        Calculate trend strength based on moving averages
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            short_window: Short-term moving average window
            long_window: Long-term moving average window
            
        Returns:
            Series of trend strength scores
        """
        trend_scores = {}
        
        for symbol, df in price_data.items():
            if df.empty or len(df) < long_window:
                continue
            
            try:
                price_col = 'Adj Close' if 'Adj Close' in df.columns else 'Close'
                prices = df[price_col]
                
                # Calculate moving averages
                short_ma = prices.rolling(window=short_window).mean()
                long_ma = prices.rolling(window=long_window).mean()
                
                if not short_ma.empty and not long_ma.empty:
                    # Current trend strength
                    current_price = prices.iloc[-1]
                    current_short_ma = short_ma.iloc[-1]
                    current_long_ma = long_ma.iloc[-1]
                    
                    # Trend strength score
                    if current_long_ma > 0:
                        price_vs_long_ma = (current_price / current_long_ma) - 1
                        ma_trend = (current_short_ma / current_long_ma) - 1
                        
                        trend_strength = (price_vs_long_ma + ma_trend) / 2
                        trend_scores[symbol] = trend_strength
                
            except Exception as e:
                self.logger.error(f"Error calculating trend strength for {symbol}: {e}")
                continue
        
        return pd.Series(trend_scores, name='trend_strength')

    def calculate_risk_adjusted_momentum(self, price_data: Dict[str, pd.DataFrame]) -> pd.Series:
        """Calculate risk-adjusted momentum (momentum / volatility)"""
        risk_adj_scores = {}

        for symbol, df in price_data.items():
            try:
                if df.empty or len(df) < 63:  # Need at least 3 months of data
                    continue

                # Calculate 3-month momentum
                returns = df['Close'].pct_change().dropna()
                if len(returns) >= 63:
                    momentum_3m = (df['Close'].iloc[-1] / df['Close'].iloc[-63]) - 1
                    volatility_3m = returns.tail(63).std() * np.sqrt(252)  # Annualized volatility

                    if volatility_3m > 0:
                        risk_adj_momentum = momentum_3m / volatility_3m
                        risk_adj_scores[symbol] = risk_adj_momentum

            except Exception as e:
                self.logger.error(f"Error calculating risk-adjusted momentum for {symbol}: {e}")
                continue

        return pd.Series(risk_adj_scores, name='risk_adj_momentum')

    def calculate_all_momentum_factors(self,
                                     price_data: Dict[str, pd.DataFrame],
                                     benchmark_data: Optional[pd.DataFrame] = None) -> pd.DataFrame:
        """
        Calculate all momentum factors
        
        Args:
            price_data: Dictionary of price DataFrames by symbol
            benchmark_data: Optional benchmark data for relative strength
            
        Returns:
            DataFrame with all momentum factors
        """
        self.logger.info("Calculating all momentum factors")
        
        # Basic momentum
        momentum_df = self.calculate_price_momentum(price_data)
        
        # Risk-adjusted momentum
        risk_adj_df = self.calculate_risk_adjusted_momentum(price_data)
        
        # Relative strength (if benchmark provided)
        if benchmark_data is not None and not benchmark_data.empty:
            rel_strength_df = self.calculate_relative_strength(price_data, benchmark_data)
        else:
            rel_strength_df = pd.DataFrame()
        
        # Momentum consistency
        consistency_series = self.calculate_momentum_consistency(price_data)
        
        # Trend strength
        trend_series = self.calculate_trend_strength(price_data)

        # Risk-adjusted momentum
        risk_adj_series = self.calculate_risk_adjusted_momentum(price_data)

        # Combine all factors
        all_factors = [momentum_df, risk_adj_df]
        
        if not rel_strength_df.empty:
            all_factors.append(rel_strength_df)
        
        # Combine DataFrames
        combined_df = pd.concat(all_factors, axis=1, sort=False)
        
        # Add series data
        if not consistency_series.empty:
            combined_df['momentum_consistency'] = consistency_series
        
        if not trend_series.empty:
            combined_df['trend_strength'] = trend_series

        if not risk_adj_series.empty:
            combined_df['risk_adj_momentum'] = risk_adj_series

        # Calculate overall momentum score
        combined_df['overall_momentum_score'] = self._calculate_overall_momentum_score(combined_df)
        
        self.logger.info(f"Calculated all momentum factors for {len(combined_df)} symbols")
        return combined_df
    
    def _calculate_composite_momentum_score(self, momentum_df: pd.DataFrame) -> pd.Series:
        """Calculate composite momentum score from individual period scores"""
        # Get momentum columns (exclude any score columns)
        momentum_cols = [col for col in momentum_df.columns if 'momentum' in col and 'score' not in col]

        if not momentum_cols:
            return pd.Series(index=momentum_df.index, dtype=float)

        # Weight recent periods more heavily
        if len(momentum_cols) >= 4:
            weights = np.array([0.4, 0.3, 0.2, 0.1])[:len(momentum_cols)]
        else:
            # Equal weights if fewer periods
            weights = np.ones(len(momentum_cols)) / len(momentum_cols)

        # Calculate weighted average, handling NaN values
        momentum_values = momentum_df[momentum_cols].fillna(0).values
        weighted_momentum = np.average(momentum_values, axis=1, weights=weights)

        return pd.Series(weighted_momentum, index=momentum_df.index, name='momentum_score')
    
    def _calculate_overall_momentum_score(self, factors_df: pd.DataFrame) -> pd.Series:
        """Calculate overall momentum score from all momentum factors"""
        score_columns = [col for col in factors_df.columns if 'score' in col]
        
        if not score_columns:
            return pd.Series(index=factors_df.index, dtype=float)
        
        # Equal weight all score components
        overall_score = factors_df[score_columns].mean(axis=1, skipna=True)
        
        return overall_score
