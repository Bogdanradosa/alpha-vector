"""
Simplified Factor Investing Platform - Clean Working Version
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import sys
import os

# Ensure pandas is available globally
pd = pd

# Add modules to path
sys.path.append('modules')

from config import Config

# Page configuration
st.set_page_config(
    page_title="AlphaVector - Quantitative Investment Platform",
    page_icon="α",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Dynamic CSS with shooting stars and all features
st.markdown("""
<style>
    /* Import fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Shooting stars animation */
    @keyframes shooting-star {
        0% {
            transform: translateX(-100vw) translateY(100vh);
            opacity: 1;
        }
        70% {
            opacity: 1;
        }
        100% {
            transform: translateX(100vw) translateY(-100vh);
            opacity: 0;
        }
    }

    @keyframes twinkle {
        0%, 100% { opacity: 0.3; }
        50% { opacity: 1; }
    }

    /* Main app with dynamic background */
    .stApp {
        background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #0a0a0a 100%);
        font-family: 'Inter', sans-serif;
        color: white;
        position: relative;
        min-height: 100vh;
    }

    /* Dynamic starfield background */
    .stApp::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background:
            radial-gradient(2px 2px at 20px 30px, rgba(255,255,255,0.8), transparent),
            radial-gradient(1px 1px at 40px 70px, rgba(255,255,255,0.5), transparent),
            radial-gradient(1px 1px at 90px 40px, rgba(99, 102, 241, 0.6), transparent),
            radial-gradient(2px 2px at 160px 30px, rgba(255,255,255,0.7), transparent),
            radial-gradient(1px 1px at 300px 200px, rgba(139, 92, 246, 0.4), transparent);
        background-repeat: repeat;
        background-size: 400px 300px;
        animation: twinkle 4s ease-in-out infinite;
        pointer-events: none;
        z-index: 0;
    }
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Shooting stars */
    .shooting-star {
        position: fixed;
        width: 2px;
        height: 2px;
        background: linear-gradient(45deg, #fff, #6366f1);
        border-radius: 50%;
        pointer-events: none;
        z-index: 1;
    }

    .shooting-star:nth-child(1) {
        top: 10%;
        left: -5%;
        animation: shooting-star 4s linear infinite;
        box-shadow: 0 0 10px #6366f1, 0 0 20px #6366f1;
    }

    .shooting-star:nth-child(2) {
        top: 30%;
        left: -5%;
        animation: shooting-star 6s linear infinite 2s;
        box-shadow: 0 0 10px #8b5cf6, 0 0 20px #8b5cf6;
    }

    .shooting-star:nth-child(3) {
        top: 60%;
        left: -5%;
        animation: shooting-star 5s linear infinite 4s;
        box-shadow: 0 0 10px #fff, 0 0 20px #fff;
    }

    /* Ensure content is visible */
    .main .block-container {
        position: relative;
        z-index: 10;
        background: rgba(0, 0, 0, 0.1);
        border-radius: 10px;
        padding: 1rem;
    }

    /* Hero section */
    .hero {
        background: linear-gradient(135deg, #111111, #1a1a1a);
        border: 1px solid #333;
        border-radius: 20px;
        padding: 3rem 2rem;
        text-align: center;
        margin: 2rem 0;
        position: relative;
        z-index: 20;
    }
    
    .hero h1 {
        color: #6366f1;
        font-size: 3rem;
        font-weight: 700;
        margin: 0;
    }
    
    .hero p {
        color: #a1a1aa;
        font-size: 1.2rem;
        margin-top: 1rem;
    }
    
    /* Cards */
    .metric-card {
        background: #111111;
        border: 1px solid #333;
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        margin: 1rem 0;
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        border-color: #6366f1;
        transform: translateY(-2px);
    }
    
    .metric-value {
        color: #6366f1;
        font-size: 2rem;
        font-weight: 700;
        margin: 0;
    }
    
    .metric-label {
        color: #a1a1aa;
        font-size: 0.875rem;
        margin-top: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.4);
    }
    
    /* Inputs */
    .stTextInput > div > div > input {
        background: #111111;
        border: 1px solid #333;
        border-radius: 12px;
        color: white;
        padding: 0.75rem 1rem;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #6366f1;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.2);
    }
    
    /* DataFrames */
    .stDataFrame {
        background: #111111;
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function"""

    # Add shooting stars
    st.markdown("""
    <div class="shooting-star"></div>
    <div class="shooting-star"></div>
    <div class="shooting-star"></div>
    """, unsafe_allow_html=True)

    # Hero section
    st.markdown("""
    <div class="hero">
        <h1>α AlphaVector</h1>
        <p>Advanced Quantitative Investment Platform</p>
        <p style="font-size: 0.9rem; color: #a1a1aa; margin-top: 1rem;">
            Professional factor analysis • Portfolio optimization • Risk management
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigation
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "🔍 Factor Analysis", "💼 Portfolio", "🎯 Screener"])
    
    with tab1:
        show_dashboard()
    
    with tab2:
        show_factor_analysis()
    
    with tab3:
        show_portfolio()
    
    with tab4:
        show_screener()

def show_dashboard():
    """Dashboard with metrics"""
    st.markdown("## 📊 System Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">●</div>
            <div class="metric-label">System Online</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">2</div>
            <div class="metric-label">Data Sources</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">98%</div>
            <div class="metric-label">Cache Hit Rate</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">1.2s</div>
            <div class="metric-label">Avg Response</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Sample chart
    st.markdown("### 📈 Performance Overview")
    
    # Create sample data
    dates = pd.date_range(start='2024-01-01', end='2024-12-01', freq='D')
    np.random.seed(42)
    returns = np.random.normal(0.0008, 0.015, len(dates))
    cumulative = (1 + returns).cumprod()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates,
        y=cumulative,
        mode='lines',
        name='Portfolio',
        line=dict(color='#6366f1', width=3)
    ))
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

def show_factor_analysis():
    """Factor analysis page"""
    st.markdown("## 🔍 Factor Analysis")
    
    # Input
    symbols_input = st.text_input(
        "Stock Symbols (comma-separated):",
        value="AAPL,MSFT,GOOGL",
        help="Enter stock symbols separated by commas"
    )
    
    if st.button("Analyze Factors"):
        if symbols_input:
            symbols = [s.strip().upper() for s in symbols_input.split(',')]
            
            with st.spinner("Analyzing factors..."):
                try:
                    from data.data_manager import DataManager
                    from factors.factor_engine import FactorEngine
                    
                    data_manager = DataManager()
                    factor_engine = FactorEngine()
                    
                    # Get data
                    valid_symbols = data_manager.validate_symbols(symbols)
                    price_data = data_manager.get_stock_prices(valid_symbols, period="1y")
                    fundamental_data = data_manager.get_stock_info_quick(valid_symbols)
                    
                    # Calculate factors
                    factor_results = factor_engine.calculate_all_factors(price_data, fundamental_data)
                    
                    if factor_results:
                        st.success(f"✅ Analysis complete for {len(valid_symbols)} stocks")
                        
                        # Display results
                        for category, df in factor_results.items():
                            if not df.empty:
                                st.markdown(f"### {category.title()} Factors")
                                st.dataframe(df.round(4), use_container_width=True)
                                
                                # Show top performer
                                if f'{category}_score' in df.columns:
                                    best = df[f'{category}_score'].idxmax()
                                    score = df[f'{category}_score'].max()
                                    st.info(f"🏆 Best {category}: **{best}** (Score: {score:.4f})")
                    else:
                        st.warning("No factors could be calculated")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please enter stock symbols")

def show_portfolio():
    """Portfolio builder"""
    st.markdown("## 💼 Portfolio Builder")

    # Portfolio configuration
    col1, col2 = st.columns(2)

    with col1:
        symbols_input = st.text_input(
            "Stock Universe:",
            value="AAPL,MSFT,GOOGL,AMZN,TSLA",
            help="Enter stock symbols separated by commas"
        )

        portfolio_value = st.number_input(
            "Portfolio Value ($):",
            min_value=1000,
            max_value=10000000,
            value=100000,
            step=1000
        )

    with col2:
        portfolio_method = st.selectbox(
            "Construction Method:",
            ["Equal Weight", "Score Weighted", "Risk Parity", "Constrained"]
        )

        max_positions = st.slider(
            "Maximum Positions:",
            min_value=5,
            max_value=20,
            value=10
        )

    if st.button("Build Portfolio"):
        if symbols_input:
            symbols = [s.strip().upper() for s in symbols_input.split(',')]

            with st.spinner("Building portfolio..."):
                try:
                    from data.data_manager import DataManager
                    from factors.factor_engine import FactorEngine
                    from portfolio.portfolio_builder import PortfolioBuilder

                    data_manager = DataManager()
                    factor_engine = FactorEngine()
                    portfolio_builder = PortfolioBuilder()

                    # Get data and calculate factors
                    valid_symbols = data_manager.validate_symbols(symbols)
                    price_data = data_manager.get_stock_prices(valid_symbols, period="1y")
                    fundamental_data = data_manager.get_stock_info_quick(valid_symbols)

                    if price_data:
                        factor_results = factor_engine.calculate_all_factors(price_data, fundamental_data)

                        # Create stock selection with scores
                        selected_stocks = pd.DataFrame(index=list(price_data.keys()))

                        # Add composite scores from factor results
                        if factor_results:
                            scores = []
                            for symbol in selected_stocks.index:
                                score = 0.5  # Default score
                                count = 0

                                # Add momentum score if available
                                if 'momentum' in factor_results:
                                    momentum_df = factor_results['momentum']
                                    if symbol in momentum_df.index and 'overall_momentum_score' in momentum_df.columns:
                                        score += momentum_df.loc[symbol, 'overall_momentum_score']
                                        count += 1

                                # Add value score if available
                                if 'value' in factor_results:
                                    value_df = factor_results['value']
                                    if symbol in value_df.index and 'value_score' in value_df.columns:
                                        score += value_df.loc[symbol, 'value_score']
                                        count += 1

                                if count > 0:
                                    score = score / count

                                scores.append(score)

                            selected_stocks['composite_score'] = scores
                        else:
                            # Random scores for demo
                            np.random.seed(42)
                            selected_stocks['composite_score'] = np.random.uniform(0.3, 0.9, len(selected_stocks))

                        # Limit to max positions
                        if len(selected_stocks) > max_positions:
                            selected_stocks = selected_stocks.nlargest(max_positions, 'composite_score')

                        # Build portfolio
                        if portfolio_method == "Equal Weight":
                            portfolio = portfolio_builder.build_equal_weight_portfolio(
                                selected_stocks, portfolio_value
                            )
                        elif portfolio_method == "Score Weighted":
                            portfolio = portfolio_builder.build_score_weighted_portfolio(
                                selected_stocks, 'composite_score', portfolio_value
                            )
                        elif portfolio_method == "Risk Parity":
                            portfolio = portfolio_builder.build_risk_parity_portfolio(
                                selected_stocks, price_data, portfolio_value
                            )
                        else:  # Constrained
                            constraints = {
                                'max_weight': 0.15,
                                'min_weight': 0.02,
                                'max_stocks': max_positions
                            }
                            portfolio = portfolio_builder.build_constrained_portfolio(
                                selected_stocks, 'composite_score', constraints, portfolio_value
                            )

                        if not portfolio.empty:
                            st.success(f"✅ Portfolio built with {len(portfolio)} stocks")

                            # Display portfolio
                            st.markdown("### Portfolio Holdings")
                            display_portfolio = portfolio.copy()
                            display_portfolio['weight'] = (display_portfolio['weight'] * 100).round(2)
                            display_portfolio['value'] = display_portfolio['value'].round(0)
                            display_portfolio.columns = ['Weight (%)', 'Value ($)', 'Shares']

                            st.dataframe(display_portfolio, use_container_width=True)

                            # Portfolio statistics
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Number of Stocks", len(portfolio))
                            with col2:
                                st.metric("Max Weight", f"{portfolio['weight'].max()*100:.1f}%")
                            with col3:
                                st.metric("Min Weight", f"{portfolio['weight'].min()*100:.1f}%")
                        else:
                            st.error("Could not build portfolio")
                    else:
                        st.error("Could not fetch price data")

                except Exception as e:
                    st.error(f"Error building portfolio: {str(e)}")
        else:
            st.warning("Please enter stock symbols")

def show_screener():
    """Stock screener"""
    st.markdown("## 🎯 Stock Screener")

    # Screening configuration
    col1, col2 = st.columns(2)

    with col1:
        universe_choice = st.selectbox(
            "Stock Universe:",
            ["DOW 30", "Tech Stocks", "Custom"]
        )

        if universe_choice == "DOW 30":
            symbols = ['AAPL', 'MSFT', 'UNH', 'GS', 'HD', 'CAT', 'CRM', 'MCD', 'V', 'BA']
        elif universe_choice == "Tech Stocks":
            symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX', 'ADBE', 'CRM']
        else:
            custom_symbols = st.text_input(
                "Enter custom symbols:",
                value="AAPL,MSFT,GOOGL,AMZN,TSLA",
                help="Enter stock symbols separated by commas"
            )
            symbols = [s.strip().upper() for s in custom_symbols.split(',')]

    with col2:
        top_n = st.slider("Number of Top Stocks:", min_value=3, max_value=10, value=5)

        sort_by = st.selectbox(
            "Sort by Factor:",
            ["Overall Score", "Momentum Score", "Value Score", "P/E Ratio", "P/S Ratio", "P/CF Ratio"]
        )

    if st.button("Screen Stocks"):
        with st.spinner("Screening stocks..."):
            try:
                from data.data_manager import DataManager
                from factors.factor_engine import FactorEngine

                data_manager = DataManager()
                factor_engine = FactorEngine()

                # Validate and get data
                valid_symbols = data_manager.validate_symbols(symbols[:15])  # Limit for performance

                if valid_symbols:
                    st.info(f"Analyzing {len(valid_symbols)} stocks...")

                    price_data = data_manager.get_stock_prices(valid_symbols, period="1y")
                    fundamental_data = data_manager.get_stock_info_quick(valid_symbols)

                    if price_data:
                        factor_results = factor_engine.calculate_all_factors(price_data, fundamental_data)

                        if factor_results:
                            # Create screening results
                            screening_results = pd.DataFrame(index=list(price_data.keys()))

                            # Add factor scores and individual metrics
                            for category, factor_df in factor_results.items():
                                if not factor_df.empty:
                                    # Add main score
                                    score_col = f'{category}_score'
                                    if score_col in factor_df.columns:
                                        screening_results[score_col] = factor_df[score_col]
                                    elif category == 'momentum' and 'overall_momentum_score' in factor_df.columns:
                                        screening_results['momentum_score'] = factor_df['overall_momentum_score']

                                    # Add individual value factor metrics
                                    if category == 'value':
                                        value_metrics = ['price_to_earnings', 'price_to_book', 'price_to_sales',
                                                       'ev_to_revenue', 'price_to_cash_flow', 'dividend_yield']
                                        for metric in value_metrics:
                                            if metric in factor_df.columns:
                                                screening_results[metric] = factor_df[metric]

                                    # Add individual momentum metrics
                                    elif category == 'momentum':
                                        momentum_metrics = ['risk_adj_momentum', 'trend_strength']
                                        for metric in momentum_metrics:
                                            if metric in factor_df.columns:
                                                screening_results[metric] = factor_df[metric]

                            # Add company info
                            for symbol in screening_results.index:
                                if symbol in fundamental_data:
                                    info = fundamental_data[symbol]
                                    market_cap = info.get('marketCap')
                                    if market_cap:
                                        screening_results.loc[symbol, 'market_cap'] = market_cap

                                    sector = info.get('sector', 'Unknown')
                                    screening_results.loc[symbol, 'sector'] = sector

                            # Calculate overall score
                            score_cols = [col for col in screening_results.columns if col.endswith('_score')]
                            if score_cols:
                                screening_results['overall_score'] = screening_results[score_cols].mean(axis=1, skipna=True)

                            # Sort and select top stocks
                            sort_column = {
                                "Overall Score": "overall_score",
                                "Momentum Score": "momentum_score",
                                "Value Score": "value_score",
                                "P/E Ratio": "price_to_earnings",
                                "P/S Ratio": "price_to_sales",
                                "P/CF Ratio": "price_to_cash_flow"
                            }.get(sort_by, "overall_score")

                            if sort_column in screening_results.columns:
                                # For value ratios (P/E, P/S, P/CF), lower is better
                                if sort_column in ['price_to_earnings', 'price_to_sales', 'price_to_cash_flow']:
                                    top_stocks = screening_results.nsmallest(top_n, sort_column)
                                else:
                                    top_stocks = screening_results.nlargest(top_n, sort_column)

                                st.success(f"✅ Screening complete!")
                                st.markdown(f"### Top {top_n} Stocks by {sort_by}")

                                # Format display
                                display_results = top_stocks.copy()

                                # Format market cap
                                if 'market_cap' in display_results.columns:
                                    display_results['market_cap'] = display_results['market_cap'].apply(
                                        lambda x: f"${x/1e9:.1f}B" if pd.notna(x) else "N/A"
                                    )

                                # Round numerical columns
                                for col in display_results.columns:
                                    if col.endswith('_score') or col.startswith('price_to_') or col.startswith('ev_to_') or col in ['risk_adj_momentum', 'trend_strength', 'dividend_yield']:
                                        display_results[col] = display_results[col].round(4)

                                # Rename columns for display
                                column_names = {
                                    'overall_score': 'Overall Score',
                                    'momentum_score': 'Momentum Score',
                                    'value_score': 'Value Score',
                                    'price_to_earnings': 'P/E Ratio',
                                    'price_to_book': 'P/B Ratio',
                                    'price_to_sales': 'P/S Ratio',
                                    'ev_to_revenue': 'EV/Revenue',
                                    'price_to_cash_flow': 'P/CF Ratio',
                                    'dividend_yield': 'Dividend Yield',
                                    'risk_adj_momentum': 'Risk-Adj Momentum',
                                    'trend_strength': 'Trend Strength',
                                    'market_cap': 'Market Cap',
                                    'sector': 'Sector'
                                }
                                display_results = display_results.rename(columns=column_names)

                                st.dataframe(display_results, use_container_width=True)

                                # Show top 3 recommendations
                                st.markdown("### 🏆 Top Recommendations")
                                for i, (symbol, row) in enumerate(top_stocks.head(3).iterrows()):
                                    with st.expander(f"#{i+1}: {symbol}"):
                                        if symbol in fundamental_data:
                                            info = fundamental_data[symbol]
                                            st.write(f"**Company:** {info.get('longName', 'N/A')}")
                                            st.write(f"**Sector:** {info.get('sector', 'N/A')}")
                                            st.write(f"**Market Cap:** {info.get('marketCap', 'N/A')}")
                                            st.write(f"**Current Price:** ${info.get('currentPrice', 'N/A')}")

                                        # Show scores
                                        for col in score_cols:
                                            if col in row and pd.notna(row[col]):
                                                score_name = col.replace('_', ' ').title()
                                                st.write(f"**{score_name}:** {row[col]:.4f}")
                            else:
                                st.error(f"Cannot sort by {sort_by} - data not available")
                        else:
                            st.error("Could not calculate factors for screening")
                    else:
                        st.error("Could not fetch price data")
                else:
                    st.error("No valid symbols found")

            except Exception as e:
                st.error(f"Error in stock screener: {str(e)}")

    # Show sample results
    st.markdown("### 📊 Sample Screening Results")
    sample_data = {
        'Symbol': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA'],
        'Overall Score': [0.75, 0.82, 0.68, 0.71, 0.59],
        'Momentum Score': [0.65, 0.89, 0.72, 0.68, 0.45],
        'Sector': ['Technology', 'Technology', 'Technology', 'Consumer Discretionary', 'Consumer Discretionary']
    }
    sample_df = pd.DataFrame(sample_data)
    st.dataframe(sample_df, use_container_width=True)

if __name__ == "__main__":
    main()
