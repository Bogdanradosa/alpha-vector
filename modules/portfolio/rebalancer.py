"""
Portfolio rebalancing logic
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List, Tuple
import logging
from datetime import datetime, timedelta

class Rebalancer:
    """Handle portfolio rebalancing operations"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def generate_rebalance_orders(self, 
                                current_portfolio: pd.DataFrame,
                                target_portfolio: pd.DataFrame,
                                current_prices: pd.Series,
                                min_trade_value: float = 100) -> pd.DataFrame:
        """
        Generate buy/sell orders to rebalance portfolio
        
        Args:
            current_portfolio: Current portfolio with shares and values
            target_portfolio: Target portfolio with weights
            current_prices: Current stock prices
            min_trade_value: Minimum trade value to execute
            
        Returns:
            DataFrame with rebalancing orders
        """
        if target_portfolio.empty:
            return pd.DataFrame()
        
        # Calculate current portfolio value
        if 'shares' in current_portfolio.columns and not current_portfolio.empty:
            current_values = current_portfolio['shares'] * current_prices
            total_value = current_values.sum()
        else:
            # If no current portfolio, use target portfolio value
            total_value = target_portfolio['value'].sum() if 'value' in target_portfolio.columns else 100000
        
        # Calculate target values
        target_values = target_portfolio['weight'] * total_value
        
        # Calculate current values for all symbols
        all_symbols = set(target_portfolio.index)
        if not current_portfolio.empty:
            all_symbols.update(current_portfolio.index)
        
        orders = []
        
        for symbol in all_symbols:
            current_value = 0
            current_shares = 0
            
            if symbol in current_portfolio.index and not current_portfolio.empty:
                if 'shares' in current_portfolio.columns:
                    current_shares = current_portfolio.loc[symbol, 'shares']
                    current_value = current_shares * current_prices.get(symbol, 0)
                elif 'value' in current_portfolio.columns:
                    current_value = current_portfolio.loc[symbol, 'value']
                    current_shares = current_value / current_prices.get(symbol, 1) if current_prices.get(symbol, 0) > 0 else 0
            
            target_value = target_values.get(symbol, 0)
            current_price = current_prices.get(symbol, 0)
            
            if current_price <= 0:
                continue
            
            target_shares = int(target_value / current_price)
            shares_diff = target_shares - current_shares
            trade_value = abs(shares_diff * current_price)
            
            if trade_value >= min_trade_value:
                order = {
                    'symbol': symbol,
                    'action': 'BUY' if shares_diff > 0 else 'SELL',
                    'shares': abs(shares_diff),
                    'price': current_price,
                    'value': trade_value,
                    'current_shares': current_shares,
                    'target_shares': target_shares,
                    'current_value': current_value,
                    'target_value': target_value
                }
                orders.append(order)
        
        orders_df = pd.DataFrame(orders)
        
        if not orders_df.empty:
            orders_df['order_date'] = datetime.now().isoformat()
            self.logger.info(f"Generated {len(orders_df)} rebalancing orders")
        
        return orders_df
    
    def calculate_rebalance_costs(self, 
                                orders: pd.DataFrame,
                                transaction_cost_rate: float = 0.001,
                                fixed_cost_per_trade: float = 0) -> Dict[str, float]:
        """
        Calculate transaction costs for rebalancing
        
        Args:
            orders: DataFrame with rebalancing orders
            transaction_cost_rate: Transaction cost as percentage of trade value
            fixed_cost_per_trade: Fixed cost per trade
            
        Returns:
            Dictionary with cost breakdown
        """
        if orders.empty:
            return {'total_cost': 0, 'variable_cost': 0, 'fixed_cost': 0, 'trades': 0}
        
        variable_cost = (orders['value'] * transaction_cost_rate).sum()
        fixed_cost = len(orders) * fixed_cost_per_trade
        total_cost = variable_cost + fixed_cost
        
        costs = {
            'total_cost': total_cost,
            'variable_cost': variable_cost,
            'fixed_cost': fixed_cost,
            'trades': len(orders),
            'total_trade_value': orders['value'].sum()
        }
        
        self.logger.info(f"Calculated rebalancing costs: ${total_cost:.2f} for {len(orders)} trades")
        return costs
    
    def should_rebalance(self, 
                        current_portfolio: pd.DataFrame,
                        target_portfolio: pd.DataFrame,
                        current_prices: pd.Series,
                        rebalance_threshold: float = 0.05,
                        min_days_since_last: int = 30,
                        last_rebalance_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Determine if portfolio should be rebalanced
        
        Args:
            current_portfolio: Current portfolio
            target_portfolio: Target portfolio
            current_prices: Current prices
            rebalance_threshold: Threshold for weight deviation
            min_days_since_last: Minimum days since last rebalance
            last_rebalance_date: Date of last rebalance
            
        Returns:
            Dictionary with rebalancing decision and metrics
        """
        decision = {
            'should_rebalance': False,
            'reasons': [],
            'metrics': {},
            'weight_deviations': {}
        }
        
        # Check time constraint
        if last_rebalance_date:
            days_since_last = (datetime.now() - last_rebalance_date).days
            decision['metrics']['days_since_last_rebalance'] = days_since_last
            
            if days_since_last < min_days_since_last:
                decision['reasons'].append(f"Only {days_since_last} days since last rebalance (min: {min_days_since_last})")
                return decision
        
        if current_portfolio.empty or target_portfolio.empty:
            decision['should_rebalance'] = True
            decision['reasons'].append("Current portfolio is empty or target portfolio is empty")
            return decision
        
        # Calculate current weights
        if 'shares' in current_portfolio.columns:
            current_values = current_portfolio['shares'] * current_prices
            total_value = current_values.sum()
            current_weights = current_values / total_value if total_value > 0 else pd.Series()
        else:
            current_weights = pd.Series()
        
        target_weights = target_portfolio['weight']
        
        # Calculate weight deviations
        all_symbols = set(current_weights.index).union(set(target_weights.index))
        max_deviation = 0
        total_deviation = 0
        
        for symbol in all_symbols:
            current_weight = current_weights.get(symbol, 0)
            target_weight = target_weights.get(symbol, 0)
            deviation = abs(current_weight - target_weight)
            
            decision['weight_deviations'][symbol] = {
                'current_weight': current_weight,
                'target_weight': target_weight,
                'deviation': deviation
            }
            
            max_deviation = max(max_deviation, deviation)
            total_deviation += deviation
        
        decision['metrics']['max_weight_deviation'] = max_deviation
        decision['metrics']['total_weight_deviation'] = total_deviation
        decision['metrics']['avg_weight_deviation'] = total_deviation / len(all_symbols) if all_symbols else 0
        
        # Check rebalancing criteria
        if max_deviation > rebalance_threshold:
            decision['should_rebalance'] = True
            decision['reasons'].append(f"Max weight deviation {max_deviation:.3f} exceeds threshold {rebalance_threshold}")
        
        # Additional criteria could be added here (e.g., portfolio drift, risk metrics)
        
        return decision
    
    def create_rebalance_schedule(self, 
                                start_date: datetime,
                                end_date: datetime,
                                frequency: str = 'quarterly') -> List[datetime]:
        """
        Create a rebalancing schedule
        
        Args:
            start_date: Start date
            end_date: End date
            frequency: Rebalancing frequency ('monthly', 'quarterly', 'semi-annually', 'annually')
            
        Returns:
            List of rebalancing dates
        """
        schedule = []
        current_date = start_date
        
        if frequency == 'monthly':
            delta = timedelta(days=30)
        elif frequency == 'quarterly':
            delta = timedelta(days=90)
        elif frequency == 'semi-annually':
            delta = timedelta(days=180)
        elif frequency == 'annually':
            delta = timedelta(days=365)
        else:
            raise ValueError(f"Unknown frequency: {frequency}")
        
        while current_date <= end_date:
            schedule.append(current_date)
            current_date += delta
        
        self.logger.info(f"Created {frequency} rebalancing schedule with {len(schedule)} dates")
        return schedule
    
    def simulate_rebalancing_impact(self, 
                                  portfolio_history: pd.DataFrame,
                                  rebalance_dates: List[datetime],
                                  transaction_cost_rate: float = 0.001) -> pd.DataFrame:
        """
        Simulate the impact of rebalancing on portfolio performance
        
        Args:
            portfolio_history: Historical portfolio values
            rebalance_dates: Dates when rebalancing occurred
            transaction_cost_rate: Transaction cost rate
            
        Returns:
            DataFrame with performance impact analysis
        """
        if portfolio_history.empty:
            return pd.DataFrame()
        
        # This is a simplified simulation
        # In practice, you'd need more detailed portfolio composition data
        
        results = []
        
        for i, rebalance_date in enumerate(rebalance_dates):
            if rebalance_date not in portfolio_history.index:
                continue
            
            # Calculate performance before and after rebalance
            if i > 0:
                prev_date = rebalance_dates[i-1]
                if prev_date in portfolio_history.index:
                    period_return = (portfolio_history.loc[rebalance_date] / 
                                   portfolio_history.loc[prev_date]) - 1
                    
                    # Estimate transaction costs (simplified)
                    portfolio_value = portfolio_history.loc[rebalance_date]
                    estimated_turnover = 0.5  # Assume 50% turnover on rebalance
                    transaction_cost = portfolio_value * estimated_turnover * transaction_cost_rate
                    
                    result = {
                        'rebalance_date': rebalance_date,
                        'portfolio_value': portfolio_value,
                        'period_return': period_return,
                        'transaction_cost': transaction_cost,
                        'cost_as_pct_of_value': transaction_cost / portfolio_value if portfolio_value > 0 else 0
                    }
                    results.append(result)
        
        results_df = pd.DataFrame(results)
        
        if not results_df.empty:
            results_df['cumulative_costs'] = results_df['transaction_cost'].cumsum()
            results_df['net_return'] = results_df['period_return'] - results_df['cost_as_pct_of_value']
            
            self.logger.info(f"Simulated rebalancing impact for {len(results_df)} periods")
        
        return results_df
    
    def optimize_rebalance_frequency(self, 
                                   portfolio_returns: pd.Series,
                                   transaction_cost_rate: float = 0.001,
                                   frequencies: List[str] = ['monthly', 'quarterly', 'semi-annually']) -> Dict[str, Any]:
        """
        Optimize rebalancing frequency based on returns and costs
        
        Args:
            portfolio_returns: Historical portfolio returns
            transaction_cost_rate: Transaction cost rate
            frequencies: List of frequencies to test
            
        Returns:
            Dictionary with optimization results
        """
        results = {}
        
        for frequency in frequencies:
            # Estimate rebalancing impact for each frequency
            if frequency == 'monthly':
                rebalance_periods = 12
            elif frequency == 'quarterly':
                rebalance_periods = 4
            elif frequency == 'semi-annually':
                rebalance_periods = 2
            else:
                rebalance_periods = 1
            
            # Simplified calculation
            annual_return = portfolio_returns.mean() * 252
            annual_volatility = portfolio_returns.std() * np.sqrt(252)
            
            # Estimate transaction costs
            estimated_turnover = 0.3  # 30% turnover per rebalance
            annual_transaction_costs = rebalance_periods * estimated_turnover * transaction_cost_rate
            
            # Net return after costs
            net_annual_return = annual_return - annual_transaction_costs
            
            # Simple Sharpe ratio
            sharpe_ratio = net_annual_return / annual_volatility if annual_volatility > 0 else 0
            
            results[frequency] = {
                'gross_return': annual_return,
                'transaction_costs': annual_transaction_costs,
                'net_return': net_annual_return,
                'volatility': annual_volatility,
                'sharpe_ratio': sharpe_ratio,
                'rebalances_per_year': rebalance_periods
            }
        
        # Find optimal frequency (highest Sharpe ratio)
        optimal_frequency = max(results.keys(), key=lambda x: results[x]['sharpe_ratio'])
        
        optimization_result = {
            'optimal_frequency': optimal_frequency,
            'frequency_analysis': results,
            'recommendation': f"Optimal rebalancing frequency is {optimal_frequency}"
        }
        
        self.logger.info(f"Optimized rebalancing frequency: {optimal_frequency}")
        return optimization_result
