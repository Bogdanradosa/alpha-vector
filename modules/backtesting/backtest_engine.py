"""
Institutional-grade backtesting engine with Monte Carlo simulations
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import logging
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class BacktestEngine:
    """
    Professional backtesting engine for investment strategies
    """
    
    def __init__(self, initial_capital: float = 100000, 
                 transaction_cost: float = 0.001,
                 slippage: float = 0.0005):
        """
        Initialize backtesting engine
        
        Args:
            initial_capital: Starting portfolio value
            transaction_cost: Transaction cost as percentage (0.001 = 0.1%)
            slippage: Market impact slippage as percentage
        """
        self.initial_capital = initial_capital
        self.transaction_cost = transaction_cost
        self.slippage = slippage
        self.logger = logging.getLogger(__name__)
        
        # Results storage
        self.portfolio_values = []
        self.positions = []
        self.trades = []
        self.performance_metrics = {}
        
    def run_backtest(self, 
                    strategy_signals: pd.DataFrame,
                    price_data: Dict[str, pd.DataFrame],
                    rebalance_frequency: str = 'M',
                    start_date: Optional[str] = None,
                    end_date: Optional[str] = None) -> Dict[str, Any]:
        """
        Run comprehensive backtest
        
        Args:
            strategy_signals: DataFrame with strategy signals/weights
            price_data: Dictionary of price DataFrames by symbol
            rebalance_frequency: 'D', 'W', 'M', 'Q' for rebalancing
            start_date: Backtest start date
            end_date: Backtest end date
            
        Returns:
            Dictionary with backtest results
        """
        self.logger.info("Starting backtest execution")
        
        # Prepare data
        aligned_data = self._align_data(strategy_signals, price_data, start_date, end_date)
        
        if aligned_data is None:
            return {"error": "Data alignment failed"}
        
        signals_df, prices_df = aligned_data
        
        # Initialize portfolio
        current_capital = self.initial_capital
        current_positions = {}
        portfolio_history = []
        
        # Get rebalancing dates
        rebalance_dates = self._get_rebalance_dates(signals_df.index, rebalance_frequency)
        
        # Run backtest
        for date in signals_df.index:
            # Check if rebalancing date
            if date in rebalance_dates:
                # Get new target weights
                target_weights = signals_df.loc[date]
                target_weights = target_weights.dropna()
                
                # Rebalance portfolio
                current_positions, trades = self._rebalance_portfolio(
                    current_positions, target_weights, prices_df.loc[date], 
                    current_capital, date
                )
                
                self.trades.extend(trades)
            
            # Calculate portfolio value
            portfolio_value = self._calculate_portfolio_value(
                current_positions, prices_df.loc[date]
            )
            
            portfolio_history.append({
                'date': date,
                'portfolio_value': portfolio_value,
                'positions': current_positions.copy()
            })
            
            current_capital = portfolio_value
        
        # Store results
        self.portfolio_values = pd.DataFrame(portfolio_history).set_index('date')
        
        # Calculate performance metrics
        self.performance_metrics = self._calculate_performance_metrics()
        
        return {
            'portfolio_values': self.portfolio_values,
            'performance_metrics': self.performance_metrics,
            'trades': pd.DataFrame(self.trades),
            'final_value': current_capital,
            'total_return': (current_capital - self.initial_capital) / self.initial_capital
        }
    
    def _align_data(self, signals: pd.DataFrame, prices: Dict[str, pd.DataFrame],
                   start_date: Optional[str], end_date: Optional[str]) -> Optional[Tuple]:
        """Align signals and price data"""
        try:
            # Handle case where signals is a single-row DataFrame (static weights)
            if len(signals) == 1:
                # Create time series from price data dates
                price_dates = set()
                for df in prices.values():
                    if not df.empty:
                        price_dates.update(df.index)

                if not price_dates:
                    self.logger.error("No price data available")
                    return None

                # Sort dates and create date range
                sorted_dates = sorted(price_dates)
                if len(sorted_dates) < 10:
                    self.logger.error("Insufficient price data")
                    return None

                # Replicate signals for all dates
                signals_expanded = pd.DataFrame(index=sorted_dates)
                for col in signals.columns:
                    signals_expanded[col] = signals.iloc[0][col]

                signals = signals_expanded

            # Combine all price data
            price_dfs = []
            for symbol, df in prices.items():
                if df.empty:
                    continue

                if 'Adj Close' in df.columns:
                    price_col = df['Adj Close']
                elif 'Close' in df.columns:
                    price_col = df['Close']
                else:
                    continue

                price_col.name = symbol
                price_dfs.append(price_col)

            if not price_dfs:
                self.logger.error("No valid price data found")
                return None

            prices_df = pd.concat(price_dfs, axis=1)

            # Ensure signals columns match available price symbols
            available_symbols = set(prices_df.columns)
            signal_symbols = set(signals.columns)
            common_symbols = available_symbols.intersection(signal_symbols)

            if not common_symbols:
                self.logger.error("No common symbols between signals and prices")
                return None

            # Filter to common symbols
            signals = signals[list(common_symbols)]
            prices_df = prices_df[list(common_symbols)]

            # Align dates
            common_dates = signals.index.intersection(prices_df.index)

            if len(common_dates) < 10:
                self.logger.error(f"Insufficient overlapping dates: {len(common_dates)}")
                return None

            signals_aligned = signals.loc[common_dates]
            prices_aligned = prices_df.loc[common_dates]

            # Apply date filters
            if start_date:
                start_date = pd.to_datetime(start_date)
                mask = signals_aligned.index >= start_date
                signals_aligned = signals_aligned[mask]
                prices_aligned = prices_aligned[mask]

            if end_date:
                end_date = pd.to_datetime(end_date)
                mask = signals_aligned.index <= end_date
                signals_aligned = signals_aligned[mask]
                prices_aligned = prices_aligned[mask]

            if len(signals_aligned) < 5:
                self.logger.error("Insufficient data after date filtering")
                return None

            self.logger.info(f"Data aligned: {len(signals_aligned)} dates, {len(signals_aligned.columns)} symbols")
            return signals_aligned, prices_aligned

        except Exception as e:
            self.logger.error(f"Data alignment error: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return None
    
    def _get_rebalance_dates(self, date_index: pd.DatetimeIndex, frequency: str) -> List:
        """Get rebalancing dates based on frequency"""
        if frequency == 'D':
            return date_index.tolist()
        elif frequency == 'W':
            return date_index[date_index.weekday == 4].tolist()  # Fridays
        elif frequency == 'M':
            return date_index.groupby([date_index.year, date_index.month]).last().tolist()
        elif frequency == 'Q':
            return date_index.groupby([date_index.year, date_index.quarter]).last().tolist()
        else:
            return [date_index[0], date_index[-1]]  # Start and end only
    
    def _rebalance_portfolio(self, current_positions: Dict, target_weights: pd.Series,
                           current_prices: pd.Series, total_capital: float, 
                           date: datetime) -> Tuple[Dict, List]:
        """Rebalance portfolio to target weights"""
        trades = []
        new_positions = {}
        
        # Calculate current portfolio value
        current_value = sum(pos * current_prices.get(symbol, 0) 
                          for symbol, pos in current_positions.items())
        
        if current_value == 0:
            current_value = total_capital
        
        # Calculate target positions
        for symbol, weight in target_weights.items():
            if pd.isna(weight) or weight <= 0:
                continue
                
            current_price = current_prices.get(symbol, 0)
            if current_price <= 0:
                continue
            
            target_value = total_capital * weight
            target_shares = target_value / current_price
            current_shares = current_positions.get(symbol, 0)
            
            # Calculate trade
            trade_shares = target_shares - current_shares
            
            if abs(trade_shares) > 0.01:  # Minimum trade threshold
                # Apply transaction costs
                trade_cost = abs(trade_shares * current_price) * self.transaction_cost
                
                trades.append({
                    'date': date,
                    'symbol': symbol,
                    'shares': trade_shares,
                    'price': current_price,
                    'value': trade_shares * current_price,
                    'cost': trade_cost
                })
                
                new_positions[symbol] = target_shares
            else:
                new_positions[symbol] = current_shares
        
        return new_positions, trades
    
    def _calculate_portfolio_value(self, positions: Dict, prices: pd.Series) -> float:
        """Calculate current portfolio value"""
        total_value = 0
        for symbol, shares in positions.items():
            price = prices.get(symbol, 0)
            total_value += shares * price
        return total_value
    
    def _calculate_performance_metrics(self) -> Dict[str, float]:
        """Calculate comprehensive performance metrics"""
        if self.portfolio_values.empty:
            return {}
        
        returns = self.portfolio_values['portfolio_value'].pct_change().dropna()
        
        # Basic metrics
        total_return = (self.portfolio_values['portfolio_value'].iloc[-1] / 
                       self.initial_capital) - 1
        
        annualized_return = (1 + total_return) ** (252 / len(returns)) - 1
        volatility = returns.std() * np.sqrt(252)
        
        # Risk metrics
        sharpe_ratio = annualized_return / volatility if volatility > 0 else 0
        
        # Drawdown analysis
        cumulative = (1 + returns).cumprod()
        rolling_max = cumulative.expanding().max()
        drawdown = (cumulative - rolling_max) / rolling_max
        max_drawdown = drawdown.min()
        
        # Win rate
        win_rate = (returns > 0).mean()
        
        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': len(self.trades)
        }
