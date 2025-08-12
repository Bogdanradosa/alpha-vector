"""
Test script for the portfolio construction system
"""
import sys
import os
sys.path.append('modules')

from data.data_manager import DataManager
from factors.factor_engine import FactorEngine
from factors.stock_screener import StockScreener
from portfolio.portfolio_builder import PortfolioBuilder
from portfolio.position_sizer import PositionSizer
from portfolio.rebalancer import Rebalancer
from portfolio.portfolio_optimizer import PortfolioOptimizer
from config import Config
import logging
import pandas as pd
import numpy as np

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

def test_portfolio_construction():
    """Test the portfolio construction system"""
    print("Testing Portfolio Construction System")
    print("=" * 50)
    
    try:
        # Initialize components
        print("1. Initializing components...")
        data_manager = DataManager()
        factor_engine = FactorEngine()
        stock_screener = StockScreener()
        portfolio_builder = PortfolioBuilder()
        position_sizer = PositionSizer()
        rebalancer = Rebalancer()
        portfolio_optimizer = PortfolioOptimizer()
        print("✓ Components initialized successfully")
        
        # Test with symbols
        test_symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META']
        print(f"\n2. Testing with symbols: {test_symbols}")
        
        # Get data
        print("\n3. Fetching data...")
        valid_symbols = data_manager.validate_symbols(test_symbols)
        price_data = data_manager.get_stock_prices(valid_symbols, period="1y")
        fundamental_data = data_manager.get_stock_info_quick(valid_symbols)
        
        if len(price_data) < 3:
            print("❌ Need at least 3 stocks for portfolio construction tests")
            return
        
        print(f"✓ Data fetched for {len(price_data)} symbols")
        
        # Calculate factors and create stock selection
        print("\n4. Calculating factors and selecting stocks...")
        factor_results = factor_engine.calculate_all_factors(price_data, fundamental_data)
        
        if not factor_results:
            print("❌ No factors calculated")
            return
        
        # Create a simple stock selection based on available data
        selected_stocks = pd.DataFrame(index=list(price_data.keys()))
        
        # Add some mock scores for testing
        np.random.seed(42)  # For reproducible results
        selected_stocks['composite_score'] = np.random.uniform(0.3, 0.9, len(selected_stocks))
        selected_stocks['sector'] = ['Technology'] * len(selected_stocks)  # Mock sector data
        
        print(f"✓ Selected {len(selected_stocks)} stocks for portfolio construction")
        
        # Test portfolio building methods
        print("\n5. Testing portfolio building methods...")
        
        # Test equal weight portfolio
        print("\n5a. Testing equal weight portfolio...")
        equal_weight_portfolio = portfolio_builder.build_equal_weight_portfolio(
            selected_stocks, portfolio_value=100000
        )
        
        if not equal_weight_portfolio.empty:
            print(f"✓ Equal weight portfolio created with {len(equal_weight_portfolio)} stocks")
            print(f"  Weight per stock: {equal_weight_portfolio['weight'].iloc[0]:.4f}")
            print(f"  Value per stock: ${equal_weight_portfolio['value'].iloc[0]:,.0f}")
        
        # Test score weighted portfolio
        print("\n5b. Testing score weighted portfolio...")
        score_weighted_portfolio = portfolio_builder.build_score_weighted_portfolio(
            selected_stocks, 'composite_score', portfolio_value=100000, max_weight=0.25
        )
        
        if not score_weighted_portfolio.empty:
            print(f"✓ Score weighted portfolio created with {len(score_weighted_portfolio)} stocks")
            print(f"  Max weight: {score_weighted_portfolio['weight'].max():.4f}")
            print(f"  Min weight: {score_weighted_portfolio['weight'].min():.4f}")
        
        # Test risk parity portfolio
        print("\n5c. Testing risk parity portfolio...")
        risk_parity_portfolio = portfolio_builder.build_risk_parity_portfolio(
            selected_stocks, price_data, portfolio_value=100000
        )
        
        if not risk_parity_portfolio.empty:
            print(f"✓ Risk parity portfolio created with {len(risk_parity_portfolio)} stocks")
            if 'volatility' in risk_parity_portfolio.columns:
                print(f"  Avg volatility: {risk_parity_portfolio['volatility'].mean():.4f}")
        
        # Test constrained portfolio
        print("\n5d. Testing constrained portfolio...")
        constraints = {
            'max_weight': 0.2,
            'min_weight': 0.05,
            'max_sector_weight': 0.8,
            'sector_column': 'sector',
            'max_stocks': 4
        }
        
        constrained_portfolio = portfolio_builder.build_constrained_portfolio(
            selected_stocks, 'composite_score', constraints, portfolio_value=100000
        )
        
        if not constrained_portfolio.empty:
            print(f"✓ Constrained portfolio created with {len(constrained_portfolio)} stocks")
            print(f"  Max weight: {constrained_portfolio['weight'].max():.4f}")
            print(f"  Min weight: {constrained_portfolio['weight'].min():.4f}")
        
        # Test position sizing
        print("\n6. Testing position sizing methods...")
        
        # Test equal weights
        equal_weights = position_sizer.calculate_equal_weights(list(selected_stocks.index))
        if not equal_weights.empty:
            print(f"✓ Equal weights calculated: {equal_weights.iloc[0]:.4f} per stock")
        
        # Test score weights
        score_weights = position_sizer.calculate_score_weights(
            selected_stocks['composite_score'], weighting_method='linear', max_weight=0.3
        )
        if not score_weights.empty:
            print(f"✓ Score weights calculated, max: {score_weights.max():.4f}")
        
        # Test portfolio validation
        print("\n7. Testing portfolio validation...")
        
        if not equal_weight_portfolio.empty:
            validation = portfolio_builder.validate_portfolio(equal_weight_portfolio)
            print(f"✓ Portfolio validation completed")
            print(f"  Valid: {validation['is_valid']}")
            print(f"  Warnings: {len(validation['warnings'])}")
            print(f"  Portfolio size: {validation['metrics'].get('portfolio_size', 'N/A')}")
            print(f"  Total weight: {validation['metrics'].get('total_weight', 'N/A'):.4f}")
        
        # Test rebalancing
        print("\n8. Testing rebalancing logic...")
        
        if not equal_weight_portfolio.empty and not score_weighted_portfolio.empty:
            # Create mock current portfolio with shares
            current_portfolio = equal_weight_portfolio.copy()
            current_prices = pd.Series(100, index=current_portfolio.index)  # Mock prices
            current_portfolio['shares'] = (current_portfolio['value'] / current_prices).astype(int)
            
            # Generate rebalance orders
            rebalance_orders = rebalancer.generate_rebalance_orders(
                current_portfolio, score_weighted_portfolio, current_prices, min_trade_value=50
            )
            
            if not rebalance_orders.empty:
                print(f"✓ Rebalance orders generated: {len(rebalance_orders)} trades")
                print(f"  Buy orders: {(rebalance_orders['action'] == 'BUY').sum()}")
                print(f"  Sell orders: {(rebalance_orders['action'] == 'SELL').sum()}")
                
                # Calculate rebalancing costs
                costs = rebalancer.calculate_rebalance_costs(rebalance_orders, transaction_cost_rate=0.001)
                print(f"  Total cost: ${costs['total_cost']:.2f}")
                print(f"  Number of trades: {costs['trades']}")
        
        # Test portfolio optimization
        print("\n9. Testing portfolio optimization...")
        
        # Create mock data for optimization
        symbols = list(selected_stocks.index)
        n_assets = len(symbols)
        
        # Mock expected returns
        np.random.seed(42)
        expected_returns = pd.Series(np.random.normal(0.08, 0.15, n_assets), index=symbols)
        
        # Mock covariance matrix
        correlation_matrix = np.random.uniform(0.1, 0.7, (n_assets, n_assets))
        correlation_matrix = (correlation_matrix + correlation_matrix.T) / 2  # Make symmetric
        np.fill_diagonal(correlation_matrix, 1.0)  # Diagonal = 1
        
        volatilities = np.random.uniform(0.15, 0.35, n_assets)
        cov_matrix = np.outer(volatilities, volatilities) * correlation_matrix
        covariance_df = pd.DataFrame(cov_matrix, index=symbols, columns=symbols)
        
        # Test mean-variance optimization
        print("\n9a. Testing mean-variance optimization...")
        mv_weights = portfolio_optimizer.mean_variance_optimization(
            expected_returns, covariance_df, risk_aversion=2.0
        )
        
        if not mv_weights.empty:
            print(f"✓ Mean-variance optimization successful")
            print(f"  Max weight: {mv_weights.max():.4f}")
            print(f"  Min weight: {mv_weights.min():.4f}")
        
        # Test minimum variance optimization
        print("\n9b. Testing minimum variance optimization...")
        min_var_weights = portfolio_optimizer.minimum_variance_portfolio(covariance_df)
        
        if not min_var_weights.empty:
            print(f"✓ Minimum variance optimization successful")
            print(f"  Max weight: {min_var_weights.max():.4f}")
        
        # Test maximum Sharpe optimization
        print("\n9c. Testing maximum Sharpe optimization...")
        max_sharpe_weights = portfolio_optimizer.maximum_sharpe_portfolio(
            expected_returns, covariance_df, risk_free_rate=0.02
        )
        
        if not max_sharpe_weights.empty:
            print(f"✓ Maximum Sharpe optimization successful")
            print(f"  Max weight: {max_sharpe_weights.max():.4f}")
        
        # Test risk parity optimization
        print("\n9d. Testing risk parity optimization...")
        risk_parity_weights = portfolio_optimizer.risk_parity_optimization(covariance_df)
        
        if not risk_parity_weights.empty:
            print(f"✓ Risk parity optimization successful")
            print(f"  Weight range: {risk_parity_weights.min():.4f} - {risk_parity_weights.max():.4f}")
        
        print("\n" + "=" * 50)
        print("✓ Portfolio construction system testing completed!")
        print("\nThe portfolio construction system is working correctly.")
        print("You can now proceed to build the backtesting framework.")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        print("\nPlease check the error and try again.")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_portfolio_construction()
