"""
Financial calculation utilities
"""
import pandas as pd
import numpy as np
from typing import Union, Optional, List
import logging

class FinancialCalculations:
    """Common financial calculations for factor analysis"""
    
    @staticmethod
    def calculate_returns(prices: pd.Series, periods: int = 1) -> pd.Series:
        """
        Calculate returns over specified periods
        
        Args:
            prices: Price series
            periods: Number of periods for return calculation
            
        Returns:
            Returns series
        """
        return prices.pct_change(periods=periods)
    
    @staticmethod
    def calculate_log_returns(prices: pd.Series, periods: int = 1) -> pd.Series:
        """
        Calculate log returns over specified periods
        
        Args:
            prices: Price series
            periods: Number of periods for return calculation
            
        Returns:
            Log returns series
        """
        return np.log(prices / prices.shift(periods))
    
    @staticmethod
    def calculate_volatility(returns: pd.Series, annualize: bool = True, trading_days: int = 252) -> float:
        """
        Calculate volatility from returns
        
        Args:
            returns: Returns series
            annualize: Whether to annualize the volatility
            trading_days: Number of trading days per year
            
        Returns:
            Volatility value
        """
        vol = returns.std()
        if annualize:
            vol *= np.sqrt(trading_days)
        return vol
    
    @staticmethod
    def calculate_sharpe_ratio(returns: pd.Series, 
                             risk_free_rate: float = 0.02, 
                             trading_days: int = 252) -> float:
        """
        Calculate Sharpe ratio
        
        Args:
            returns: Returns series
            risk_free_rate: Annual risk-free rate
            trading_days: Number of trading days per year
            
        Returns:
            Sharpe ratio
        """
        excess_returns = returns - (risk_free_rate / trading_days)
        return excess_returns.mean() / excess_returns.std() * np.sqrt(trading_days)
    
    @staticmethod
    def calculate_max_drawdown(prices: pd.Series) -> dict:
        """
        Calculate maximum drawdown
        
        Args:
            prices: Price series
            
        Returns:
            Dictionary with max drawdown info
        """
        cumulative = (1 + prices.pct_change()).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        
        max_dd = drawdown.min()
        max_dd_date = drawdown.idxmin()
        
        # Find the peak before the max drawdown
        peak_date = running_max.loc[:max_dd_date].idxmax()
        
        # Find recovery date (if any)
        recovery_date = None
        if max_dd_date < drawdown.index[-1]:
            recovery_series = drawdown.loc[max_dd_date:]
            recovery_mask = recovery_series >= 0
            if recovery_mask.any():
                recovery_date = recovery_series[recovery_mask].index[0]
        
        return {
            'max_drawdown': max_dd,
            'peak_date': peak_date,
            'trough_date': max_dd_date,
            'recovery_date': recovery_date,
            'duration_days': (max_dd_date - peak_date).days if peak_date else None
        }
    
    @staticmethod
    def calculate_beta(stock_returns: pd.Series, market_returns: pd.Series) -> float:
        """
        Calculate beta relative to market
        
        Args:
            stock_returns: Stock returns series
            market_returns: Market returns series
            
        Returns:
            Beta value
        """
        # Align the series
        aligned_data = pd.concat([stock_returns, market_returns], axis=1).dropna()
        if len(aligned_data) < 2:
            return np.nan
        
        stock_aligned = aligned_data.iloc[:, 0]
        market_aligned = aligned_data.iloc[:, 1]
        
        covariance = np.cov(stock_aligned, market_aligned)[0, 1]
        market_variance = np.var(market_aligned)
        
        if market_variance == 0:
            return np.nan
        
        return covariance / market_variance
    
    @staticmethod
    def calculate_momentum_score(prices: pd.Series, 
                               periods: List[int] = [21, 63, 126, 252],
                               weights: Optional[List[float]] = None) -> float:
        """
        Calculate momentum score based on multiple periods
        
        Args:
            prices: Price series
            periods: List of periods to calculate momentum over
            weights: Weights for each period (if None, equal weights)
            
        Returns:
            Weighted momentum score
        """
        if weights is None:
            weights = [1.0 / len(periods)] * len(periods)
        
        if len(weights) != len(periods):
            raise ValueError("Weights must match number of periods")
        
        momentum_scores = []
        
        for period in periods:
            if len(prices) > period:
                # Skip the most recent month for momentum (common practice)
                skip_recent = min(21, period // 4)
                end_price = prices.iloc[-(skip_recent + 1)]
                start_price = prices.iloc[-(period + skip_recent + 1)]
                
                if start_price > 0:
                    momentum = (end_price / start_price) - 1
                    momentum_scores.append(momentum)
                else:
                    momentum_scores.append(0)
            else:
                momentum_scores.append(0)
        
        # Calculate weighted average
        weighted_momentum = sum(score * weight for score, weight in zip(momentum_scores, weights))
        return weighted_momentum
    
    @staticmethod
    def calculate_rsi(prices: pd.Series, window: int = 14) -> pd.Series:
        """
        Calculate Relative Strength Index
        
        Args:
            prices: Price series
            window: RSI window period
            
        Returns:
            RSI series
        """
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_moving_average(prices: pd.Series, window: int) -> pd.Series:
        """
        Calculate simple moving average
        
        Args:
            prices: Price series
            window: Moving average window
            
        Returns:
            Moving average series
        """
        return prices.rolling(window=window).mean()
    
    @staticmethod
    def calculate_bollinger_bands(prices: pd.Series, 
                                window: int = 20, 
                                num_std: float = 2) -> dict:
        """
        Calculate Bollinger Bands
        
        Args:
            prices: Price series
            window: Moving average window
            num_std: Number of standard deviations for bands
            
        Returns:
            Dictionary with upper, middle, and lower bands
        """
        middle = prices.rolling(window=window).mean()
        std = prices.rolling(window=window).std()
        
        upper = middle + (std * num_std)
        lower = middle - (std * num_std)
        
        return {
            'upper': upper,
            'middle': middle,
            'lower': lower
        }
    
    @staticmethod
    def calculate_price_to_moving_average_ratio(prices: pd.Series, window: int = 200) -> pd.Series:
        """
        Calculate ratio of current price to moving average
        
        Args:
            prices: Price series
            window: Moving average window
            
        Returns:
            Price to MA ratio series
        """
        ma = FinancialCalculations.calculate_moving_average(prices, window)
        return prices / ma
    
    @staticmethod
    def calculate_percentile_rank(series: pd.Series, value: float) -> float:
        """
        Calculate percentile rank of a value in a series
        
        Args:
            series: Data series
            value: Value to rank
            
        Returns:
            Percentile rank (0-100)
        """
        if pd.isna(value) or series.empty:
            return np.nan
        
        rank = (series <= value).sum()
        total = len(series)
        
        return (rank / total) * 100
    
    @staticmethod
    def winsorize(series: pd.Series, limits: tuple = (0.05, 0.05)) -> pd.Series:
        """
        Winsorize a series by capping extreme values
        
        Args:
            series: Data series
            limits: Lower and upper percentile limits
            
        Returns:
            Winsorized series
        """
        lower_limit = series.quantile(limits[0])
        upper_limit = series.quantile(1 - limits[1])
        
        return series.clip(lower=lower_limit, upper=upper_limit)
    
    @staticmethod
    def z_score(series: pd.Series) -> pd.Series:
        """
        Calculate z-scores for a series
        
        Args:
            series: Data series
            
        Returns:
            Z-score series
        """
        return (series - series.mean()) / series.std()
    
    @staticmethod
    def rank_normalize(series: pd.Series) -> pd.Series:
        """
        Normalize series to ranks (0-1)
        
        Args:
            series: Data series
            
        Returns:
            Rank-normalized series
        """
        return series.rank(pct=True)
    
    @staticmethod
    def calculate_information_ratio(active_returns: pd.Series) -> float:
        """
        Calculate information ratio
        
        Args:
            active_returns: Active returns (portfolio - benchmark)
            
        Returns:
            Information ratio
        """
        if active_returns.std() == 0:
            return np.nan
        
        return active_returns.mean() / active_returns.std() * np.sqrt(252)
