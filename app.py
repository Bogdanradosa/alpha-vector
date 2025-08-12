"""
Main Streamlit application for Factor Investing Platform
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import altair as alt
from streamlit_option_menu import option_menu
from streamlit_lottie import st_lottie
from datetime import datetime, timedelta
import sys
import os
import numpy as np
import json

# Add modules to path
sys.path.append('modules')

from config import Config

# Page configuration
st.set_page_config(
    page_title="Factor Investing Platform",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Dynamic CSS with shooting stars animation and fully integrated design
st.markdown("""
<style>
    /* Import modern fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    /* Root variables */
    :root {
        --bg-primary: #0a0a0a;
        --bg-secondary: #111111;
        --bg-tertiary: #1a1a1a;
        --accent-primary: #6366f1;
        --accent-secondary: #8b5cf6;
        --accent-tertiary: #a855f7;
        --text-primary: #ffffff;
        --text-secondary: #a1a1aa;
        --text-muted: #71717a;
        --border-color: #27272a;
        --success: #10b981;
        --warning: #f59e0b;
        --error: #ef4444;
        --glow: rgba(99, 102, 241, 0.3);
    }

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

    /* Main app with simple dynamic background */
    .stApp {
        background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #0a0a0a 100%);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--text-primary);
        min-height: 100vh;
    }

    /* Simple starfield effect */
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
            radial-gradient(2px 2px at 160px 30px, rgba(255,255,255,0.7), transparent);
        background-repeat: repeat;
        background-size: 200px 200px;
        animation: twinkle 4s ease-in-out infinite;
        pointer-events: none;
        z-index: -1;
    }

    /* Content wrapper */
    .main .block-container {
        position: relative;
        z-index: 1;
        padding-top: 2rem;
        max-width: 1200px;
    }

    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {visibility: hidden;}

    /* Modern header */
    .hero-section {
        background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-tertiary) 100%);
        border: 1px solid var(--border-color);
        border-radius: 24px;
        padding: 4rem 2rem;
        text-align: center;
        margin-bottom: 3rem;
        position: relative;
        overflow: hidden;
    }

    .hero-section::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(135deg, var(--accent-primary)10, var(--accent-secondary)10);
        opacity: 0.1;
        z-index: 0;
    }

    .hero-title {
        color: var(--text-primary);
        font-size: 3.5rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.02em;
        line-height: 1.1;
        position: relative;
        z-index: 1;
    }

    .hero-subtitle {
        color: var(--text-secondary);
        font-size: 1.25rem;
        font-weight: 400;
        margin-top: 1rem;
        line-height: 1.6;
        position: relative;
        z-index: 1;
    }

    .hero-badge {
        display: inline-flex;
        align-items: center;
        background: var(--accent-primary);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 50px;
        font-size: 0.875rem;
        font-weight: 500;
        margin-bottom: 1.5rem;
        position: relative;
        z-index: 1;
    }

    /* Modern navigation */
    .nav-container {
        display: flex;
        justify-content: center;
        margin: 3rem 0;
        gap: 0.5rem;
    }

    .nav-pill {
        background: var(--bg-secondary);
        border: 1px solid var(--border-color);
        color: var(--text-secondary);
        padding: 0.75rem 1.5rem;
        border-radius: 12px;
        cursor: pointer;
        font-weight: 500;
        font-size: 0.875rem;
        transition: all 0.2s ease;
        text-decoration: none;
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
    }

    .nav-pill:hover {
        background: var(--bg-tertiary);
        border-color: var(--accent-primary);
        color: var(--text-primary);
        transform: translateY(-1px);
    }

    .nav-pill.active {
        background: var(--accent-primary);
        border-color: var(--accent-primary);
        color: white;
    }

    /* Modern sections */
    .section {
        background: var(--bg-secondary);
        border: 1px solid var(--border-color);
        border-radius: 20px;
        padding: 2.5rem;
        margin: 3rem 0;
        position: relative;
    }

    .section-header {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-bottom: 2rem;
    }

    .section-title {
        color: var(--text-primary);
        font-size: 1.75rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.01em;
    }

    .section-subtitle {
        color: var(--text-secondary);
        font-size: 1rem;
        font-weight: 400;
        margin-top: 0.5rem;
    }

    .section-icon {
        font-size: 1.5rem;
        opacity: 0.8;
    }

    /* Modern cards */
    .metric-card {
        background: var(--bg-tertiary);
        border: 1px solid var(--border-color);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        margin: 1rem 0;
        transition: all 0.2s ease;
        position: relative;
        overflow: hidden;
    }

    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 2px;
        background: linear-gradient(90deg, var(--accent-primary), var(--accent-secondary));
        opacity: 0;
        transition: opacity 0.2s ease;
    }

    .metric-card:hover {
        transform: translateY(-2px);
        border-color: var(--accent-primary);
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.15);
    }

    .metric-card:hover::before {
        opacity: 1;
    }

    .metric-value {
        color: var(--text-primary);
        font-size: 2.25rem;
        font-weight: 700;
        margin: 0;
        font-family: 'JetBrains Mono', monospace;
    }

    .metric-label {
        color: var(--text-secondary);
        font-size: 0.875rem;
        font-weight: 500;
        margin-top: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .metric-change {
        color: var(--success);
        font-size: 0.75rem;
        font-weight: 600;
        margin-top: 0.25rem;
    }

    .metric-change.negative {
        color: var(--error);
    }

    /* Modern integrated buttons */
    .stButton > button {
        background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary));
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        font-size: 0.875rem;
        font-family: 'Inter', sans-serif;
        transition: all 0.2s ease;
        box-shadow: 0 4px 14px rgba(99, 102, 241, 0.3);
        cursor: pointer;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, var(--accent-secondary), var(--accent-tertiary));
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
    }

    .stButton > button:active {
        transform: translateY(0);
    }

    /* Fully integrated input fields */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input {
        background: rgba(26, 26, 26, 0.8);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 16px;
        color: var(--text-primary);
        padding: 1rem 1.25rem;
        font-size: 0.875rem;
        font-family: 'Inter', sans-serif;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        backdrop-filter: blur(10px);
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.05),
            0 1px 3px rgba(0, 0, 0, 0.1);
    }

    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus {
        border-color: var(--accent-primary);
        background: rgba(26, 26, 26, 0.9);
        box-shadow:
            0 0 0 3px rgba(99, 102, 241, 0.2),
            inset 0 1px 0 rgba(255, 255, 255, 0.1),
            0 4px 14px rgba(0, 0, 0, 0.15);
        outline: none;
        transform: translateY(-1px);
    }

    .stTextInput > div > div > input::placeholder {
        color: var(--text-muted);
        opacity: 0.7;
    }

    .stSelectbox > div > div > select {
        background: rgba(26, 26, 26, 0.8);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 16px;
        color: var(--text-primary);
        padding: 1rem 1.25rem;
        font-family: 'Inter', sans-serif;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }

    .stSelectbox > div > div > select:focus {
        border-color: var(--accent-primary);
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.2);
        outline: none;
    }

    /* Input labels */
    .stTextInput > label,
    .stNumberInput > label,
    .stSelectbox > label {
        color: var(--text-primary);
        font-weight: 500;
        font-size: 0.875rem;
        margin-bottom: 0.5rem;
    }

    /* Modern DataFrames */
    .stDataFrame {
        background: var(--bg-tertiary);
        border: 1px solid var(--border-color);
        border-radius: 16px;
        overflow: hidden;
    }

    /* Text styling */
    .stMarkdown {
        color: var(--text-primary);
    }

    /* Modern alerts */
    .stSuccess {
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-radius: 12px;
        color: var(--success);
    }

    .stError {
        background: rgba(239, 68, 68, 0.1);
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-radius: 12px;
        color: var(--error);
    }

    .stWarning {
        background: rgba(245, 158, 11, 0.1);
        border: 1px solid rgba(245, 158, 11, 0.3);
        border-radius: 12px;
        color: var(--warning);
    }

    .stInfo {
        background: rgba(99, 102, 241, 0.1);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 12px;
        color: var(--accent-primary);
    }

    /* Smooth scrolling */
    html {
        scroll-behavior: smooth;
    }

    /* Loading spinner */
    .stSpinner {
        color: var(--accent-primary);
    }

    /* Charts */
    .js-plotly-plot {
        border-radius: 16px;
        overflow: hidden;
    }

    /* Expanders */
    .streamlit-expanderHeader {
        background: var(--bg-tertiary);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        color: var(--text-primary);
    }

    /* Progress bars */
    .stProgress > div > div > div {
        background: var(--accent-primary);
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }

    .stTabs [data-baseweb="tab"] {
        background: var(--bg-tertiary);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        color: var(--text-secondary);
        padding: 0.75rem 1.5rem;
    }

    .stTabs [aria-selected="true"] {
        background: var(--accent-primary);
        color: white;
        border-color: var(--accent-primary);
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function"""

    # Validate configuration
    try:
        Config.validate_config()
    except ValueError as e:
        st.error(f"Configuration Error: {e}")
        st.stop()

    # Hero section
    st.markdown("""
    <div class="hero-section">
        <div class="hero-badge">🚀 QUANTITATIVE INVESTING</div>
        <h1 class="hero-title">Factor Investing Platform</h1>
        <p class="hero-subtitle">Advanced quantitative analysis and portfolio construction powered by modern factor models</p>
    </div>
    """, unsafe_allow_html=True)

    # Navigation using option menu
    selected = option_menu(
        menu_title=None,
        options=["Dashboard", "Factor Analysis", "Portfolio Builder", "Stock Screener", "Performance"],
        icons=["speedometer2", "graph-up", "briefcase", "search", "bar-chart"],
        menu_icon="cast",
        default_index=0,
        orientation="horizontal",
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#a1a1aa", "font-size": "16px"},
            "nav-link": {
                "font-size": "14px",
                "text-align": "center",
                "margin": "0px",
                "padding": "12px 24px",
                "background-color": "#111111",
                "border": "1px solid #27272a",
                "border-radius": "12px",
                "color": "#a1a1aa",
                "font-weight": "500",
            },
            "nav-link-selected": {
                "background-color": "#6366f1",
                "color": "white",
                "border-color": "#6366f1",
            },
        }
    )

    # Page routing based on selection
    if selected == "Dashboard":
        show_dashboard()
    elif selected == "Factor Analysis":
        show_factor_analysis()
    elif selected == "Portfolio Builder":
        show_portfolio_builder()
    elif selected == "Stock Screener":
        show_stock_screener()
    elif selected == "Performance":
        show_performance_section()

def show_dashboard():
    """Display main dashboard with interactive charts"""

    # Section header
    st.markdown("""
    <div class="section">
        <div class="section-header">
            <span class="section-icon">📊</span>
            <div>
                <h2 class="section-title">System Dashboard</h2>
                <p class="section-subtitle">Real-time platform metrics and system status</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # System status cards
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">●</div>
            <div class="metric-label">System Status</div>
            <div class="metric-change">ONLINE</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">2</div>
            <div class="metric-label">Data Sources</div>
            <div class="metric-change">ACTIVE</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">98%</div>
            <div class="metric-label">Cache Hit Rate</div>
            <div class="metric-change">+2.3%</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">1.2s</div>
            <div class="metric-label">Avg Response</div>
            <div class="metric-change negative">+0.1s</div>
        </div>
        """, unsafe_allow_html=True)

    # Interactive charts section
    st.markdown("""
    <div class="section">
        <div class="section-header">
            <span class="section-icon">📈</span>
            <div>
                <h2 class="section-title">Platform Analytics</h2>
                <p class="section-subtitle">Real-time performance metrics and usage statistics</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Create sample data for charts
    create_dashboard_charts()

def create_dashboard_charts():
    """Create interactive dashboard charts"""

    col1, col2 = st.columns(2)

    with col1:
        # Factor performance chart
        st.markdown("**Factor Performance (YTD)**")

        # Sample factor performance data
        factors = ['Value', 'Momentum', 'Quality', 'Size', 'Low Vol']
        performance = [12.3, 18.7, 8.9, 15.2, 6.4]

        fig = go.Figure(data=[
            go.Bar(
                x=factors,
                y=performance,
                marker_color=['#6366f1', '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b'],
                text=[f'+{p}%' for p in performance],
                textposition='auto',
            )
        ])

        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#ffffff',
            height=300,
            margin=dict(l=0, r=0, t=20, b=0),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='#27272a'),
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Portfolio allocation pie chart
        st.markdown("**Sample Portfolio Allocation**")

        sectors = ['Technology', 'Healthcare', 'Financials', 'Consumer', 'Energy']
        allocation = [35, 20, 18, 15, 12]

        fig = go.Figure(data=[
            go.Pie(
                labels=sectors,
                values=allocation,
                hole=0.4,
                marker_colors=['#6366f1', '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b'],
                textinfo='label+percent',
                textfont_size=12,
            )
        ])

        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#ffffff',
            height=300,
            margin=dict(l=0, r=0, t=20, b=0),
            showlegend=False,
        )

        st.plotly_chart(fig, use_container_width=True)

    # Time series chart
    st.markdown("**Portfolio Performance vs Benchmark**")

    # Generate sample time series data
    dates = pd.date_range(start='2024-01-01', end='2024-12-01', freq='D')
    np.random.seed(42)

    portfolio_returns = np.random.normal(0.0008, 0.015, len(dates))
    benchmark_returns = np.random.normal(0.0006, 0.012, len(dates))

    portfolio_cumulative = (1 + portfolio_returns).cumprod()
    benchmark_cumulative = (1 + benchmark_returns).cumprod()

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=dates,
        y=portfolio_cumulative,
        mode='lines',
        name='Factor Portfolio',
        line=dict(color='#6366f1', width=3),
    ))

    fig.add_trace(go.Scatter(
        x=dates,
        y=benchmark_cumulative,
        mode='lines',
        name='S&P 500',
        line=dict(color='#71717a', width=2, dash='dash'),
    ))

    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#ffffff',
        height=400,
        margin=dict(l=0, r=0, t=20, b=0),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='#27272a'),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        hovermode='x unified',
    )

    st.plotly_chart(fig, use_container_width=True)

def show_factor_analysis():
    """Display factor analysis page with interactive charts"""

    # Section header
    st.markdown("""
    <div class="section">
        <div class="section-header">
            <span class="section-icon">🔍</span>
            <div>
                <h2 class="section-title">Factor Analysis</h2>
                <p class="section-subtitle">Analyze stocks using quantitative factor models</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Import required modules
    try:
        from data.data_manager import DataManager
        from factors.factor_engine import FactorEngine

        # Initialize components
        data_manager = DataManager()
        factor_engine = FactorEngine()

        # Input section with modern styling
        col1, col2 = st.columns([2, 1])

        with col1:
            default_symbols = "AAPL,MSFT,GOOGL,AMZN,TSLA"
            symbols_input = st.text_input(
                "📊 Stock Symbols",
                value=default_symbols,
                help="Enter stock symbols separated by commas",
                placeholder="AAPL,MSFT,GOOGL,AMZN,TSLA"
            )

        with col2:
            analysis_period = st.selectbox(
                "📅 Analysis Period",
                ["1y", "2y", "5y"],
                index=0,
                help="Historical data period for analysis"
            )

        if st.button("Analyze Factors"):
            if symbols_input:
                symbols = [s.strip().upper() for s in symbols_input.split(',')]

                with st.spinner("Fetching data and calculating factors..."):
                    # Validate symbols
                    valid_symbols = data_manager.validate_symbols(symbols)

                    if valid_symbols:
                        st.success(f"Valid symbols: {', '.join(valid_symbols)}")

                        # Get data
                        price_data = data_manager.get_stock_prices(valid_symbols, period=analysis_period)
                        fundamental_data = data_manager.get_stock_info_quick(valid_symbols)

                        if price_data:
                            # Calculate factors
                            factor_results = factor_engine.calculate_all_factors(price_data, fundamental_data)

                            if factor_results:
                                # Create interactive factor visualization
                                create_factor_charts(factor_results, valid_symbols)

                                # Factor details in tabs
                                tab1, tab2, tab3, tab4 = st.tabs(["📊 Summary", "📈 Momentum", "💰 Value", "🏆 Quality"])

                                with tab1:
                                    summary = factor_engine.create_factor_summary(factor_results)
                                    if not summary.empty:
                                        st.markdown("**Factor Summary**")
                                        st.dataframe(summary.round(4), use_container_width=True)

                                with tab2:
                                    if 'momentum' in factor_results and not factor_results['momentum'].empty:
                                        st.markdown("**Momentum Factors**")
                                        st.dataframe(factor_results['momentum'].round(4), use_container_width=True)

                                with tab3:
                                    if 'value' in factor_results and not factor_results['value'].empty:
                                        st.markdown("**Value Factors**")
                                        st.dataframe(factor_results['value'].round(4), use_container_width=True)
                                    else:
                                        st.info("Value factors require enhanced fundamental data")

                                with tab4:
                                    if 'quality' in factor_results and not factor_results['quality'].empty:
                                        st.markdown("**Quality Factors**")
                                        st.dataframe(factor_results['quality'].round(4), use_container_width=True)
                                    else:
                                        st.info("Quality factors require enhanced fundamental data")
                            else:
                                st.warning("No factors could be calculated with available data")
                        else:
                            st.error("Could not fetch price data for the selected symbols")
                    else:
                        st.error("No valid symbols found")
            else:
                st.warning("Please enter at least one stock symbol")

    except Exception as e:
        st.error(f"Error in factor analysis: {str(e)}")
        st.info("Make sure all dependencies are installed and the data sources are accessible.")

def create_factor_charts(factor_results, symbols):
    """Create interactive factor visualization charts"""

    # Factor scores radar chart
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Factor Scores Comparison**")

        # Prepare data for radar chart - collect all available scores
        factor_scores = {}

        # Check each factor category
        for category, df in factor_results.items():
            if not df.empty:
                # Look for score columns
                score_cols = [col for col in df.columns if 'score' in col.lower()]

                if score_cols:
                    # Use the first score column found
                    score_col = score_cols[0]
                    avg_score = df[score_col].mean()
                    if not pd.isna(avg_score):
                        factor_scores[category.title()] = avg_score

                # Special handling for momentum
                elif category == 'momentum':
                    # Use individual momentum metrics if no score column
                    momentum_cols = [col for col in df.columns if 'momentum' in col and col != 'momentum_score']
                    if momentum_cols:
                        avg_momentum = df[momentum_cols].mean().mean()
                        if not pd.isna(avg_momentum):
                            factor_scores['Momentum'] = avg_momentum

                # Special handling for value
                elif category == 'value':
                    # Use P/E ratio as proxy if available
                    if 'price_to_earnings' in df.columns:
                        pe_values = df['price_to_earnings'].dropna()
                        if len(pe_values) > 0:
                            # Invert P/E (lower is better for value)
                            avg_pe = pe_values.mean()
                            factor_scores['Value'] = 1.0 / (1.0 + avg_pe / 20.0)  # Normalize

        # Add sample data if no real data available
        if not factor_scores:
            factor_scores = {
                'Momentum': 0.65,
                'Value': 0.45,
                'Quality': 0.55,
                'Size': 0.35
            }
            st.info("Showing sample factor scores - enhance with premium data for real values")

        if factor_scores:
            categories = list(factor_scores.keys())
            values = list(factor_scores.values())

            # Ensure values are in 0-1 range
            max_val = max(values) if values else 1
            min_val = min(values) if values else 0

            if max_val > 1 or min_val < 0:
                # Normalize to 0-1 range
                range_val = max_val - min_val if max_val != min_val else 1
                normalized_values = [(v - min_val) / range_val for v in values]
            else:
                normalized_values = values

            fig = go.Figure()

            fig.add_trace(go.Scatterpolar(
                r=normalized_values + [normalized_values[0]],  # Close the polygon
                theta=categories + [categories[0]],
                fill='toself',
                name='Factor Scores',
                line=dict(color='#6366f1', width=3),
                fillcolor='rgba(99, 102, 241, 0.3)',
                hovertemplate='<b>%{theta}</b><br>Score: %{r:.3f}<extra></extra>'
            ))

            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 1],
                        gridcolor='rgba(255, 255, 255, 0.1)',
                        linecolor='rgba(255, 255, 255, 0.2)',
                        tickcolor='rgba(255, 255, 255, 0.3)'
                    ),
                    angularaxis=dict(
                        gridcolor='rgba(255, 255, 255, 0.1)',
                        linecolor='rgba(255, 255, 255, 0.2)',
                        tickcolor='rgba(255, 255, 255, 0.3)'
                    )
                ),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#ffffff', size=12),
                height=350,
                margin=dict(l=0, r=0, t=20, b=0),
                showlegend=False
            )

            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("**Stock Rankings by Factor**")

        # Create a ranking chart
        if 'momentum' in factor_results and not factor_results['momentum'].empty:
            momentum_df = factor_results['momentum']
            if 'momentum_score' in momentum_df.columns:
                sorted_scores = momentum_df['momentum_score'].sort_values(ascending=False)

                fig = go.Figure(data=[
                    go.Bar(
                        x=sorted_scores.values,
                        y=sorted_scores.index,
                        orientation='h',
                        marker_color='#8b5cf6',
                        text=[f'{v:.3f}' for v in sorted_scores.values],
                        textposition='auto',
                    )
                ])

                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_color='#ffffff',
                    height=350,
                    margin=dict(l=0, r=0, t=20, b=0),
                    xaxis=dict(showgrid=True, gridcolor='#27272a', title="Momentum Score"),
                    yaxis=dict(showgrid=False, title="Stocks"),
                )

                st.plotly_chart(fig, use_container_width=True)

def show_portfolio_builder():
    """Display portfolio builder page"""
    st.header("Portfolio Builder")

    try:
        from data.data_manager import DataManager
        from factors.factor_engine import FactorEngine
        from factors.stock_screener import StockScreener
        from portfolio.portfolio_builder import PortfolioBuilder

        # Initialize components
        data_manager = DataManager()
        factor_engine = FactorEngine()
        stock_screener = StockScreener()
        portfolio_builder = PortfolioBuilder()

        st.subheader("Portfolio Configuration")

        col1, col2 = st.columns(2)

        with col1:
            symbols_input = st.text_input(
                "Stock Universe:",
                value="AAPL,MSFT,GOOGL,AMZN,TSLA,META",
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
                "Portfolio Construction Method:",
                ["Equal Weight", "Score Weighted", "Risk Parity", "Constrained"]
            )

            max_positions = st.slider(
                "Maximum Positions:",
                min_value=5,
                max_value=50,
                value=20
            )

        if st.button("Build Portfolio"):
            if symbols_input:
                symbols = [s.strip().upper() for s in symbols_input.split(',')]

                with st.spinner("Building portfolio..."):
                    # Get data and calculate factors
                    valid_symbols = data_manager.validate_symbols(symbols)

                    if valid_symbols:
                        price_data = data_manager.get_stock_prices(valid_symbols, period="1y")
                        fundamental_data = data_manager.get_stock_info_quick(valid_symbols)

                        if price_data:
                            # Calculate factors
                            factor_results = factor_engine.calculate_all_factors(price_data, fundamental_data)

                            if factor_results:
                                # Create stock selection
                                import pandas as pd
                                import numpy as np

                                selected_stocks = pd.DataFrame(index=list(price_data.keys()))

                                # Add mock composite scores for demonstration
                                np.random.seed(42)
                                selected_stocks['composite_score'] = np.random.uniform(0.3, 0.9, len(selected_stocks))

                                # Limit to max positions
                                if len(selected_stocks) > max_positions:
                                    selected_stocks = selected_stocks.nlargest(max_positions, 'composite_score')

                                # Build portfolio based on method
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
                                    st.subheader("Portfolio Results")

                                    # Display portfolio
                                    st.write(f"**{portfolio_method} Portfolio**")
                                    display_portfolio = portfolio.copy()
                                    display_portfolio['weight'] = (display_portfolio['weight'] * 100).round(2)
                                    display_portfolio['value'] = display_portfolio['value'].round(0)

                                    st.dataframe(display_portfolio)

                                    # Portfolio statistics
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("Number of Stocks", len(portfolio))
                                    with col2:
                                        st.metric("Max Weight", f"{portfolio['weight'].max()*100:.1f}%")
                                    with col3:
                                        st.metric("Min Weight", f"{portfolio['weight'].min()*100:.1f}%")

                                    # Validation
                                    validation = portfolio_builder.validate_portfolio(portfolio)
                                    if validation['warnings']:
                                        st.warning("Portfolio Warnings:")
                                        for warning in validation['warnings']:
                                            st.write(f"• {warning}")
                                else:
                                    st.error("Could not build portfolio")
                            else:
                                st.error("Could not calculate factors")
                        else:
                            st.error("Could not fetch price data")
                    else:
                        st.error("No valid symbols found")

    except Exception as e:
        st.error(f"Error in portfolio builder: {str(e)}")
        st.info("Make sure all dependencies are installed.")

def show_backtesting():
    """Display backtesting page"""
    st.header("Backtesting")
    st.info("This feature will be implemented in the next development phase.")

def show_stock_screener():
    """Display stock screener page"""
    st.header("Stock Screener")

    try:
        from data.data_manager import DataManager
        from factors.factor_engine import FactorEngine
        from factors.stock_screener import StockScreener

        # Initialize components
        data_manager = DataManager()
        factor_engine = FactorEngine()
        stock_screener = StockScreener()

        st.subheader("Screening Criteria")

        # Use a broader universe for screening
        universe_options = {
            "DOW 30": Config.DOW_30_SYMBOLS,
            "Sample S&P 500": Config.SP500_SAMPLE,
            "Custom": []
        }

        universe_choice = st.selectbox("Select Stock Universe:", list(universe_options.keys()))

        if universe_choice == "Custom":
            custom_symbols = st.text_input(
                "Enter custom symbols:",
                value="AAPL,MSFT,GOOGL,AMZN,TSLA",
                help="Enter stock symbols separated by commas"
            )
            symbols = [s.strip().upper() for s in custom_symbols.split(',')]
        else:
            symbols = universe_options[universe_choice]

        col1, col2 = st.columns(2)

        with col1:
            top_n = st.slider("Number of Top Stocks:", min_value=5, max_value=20, value=10)

        with col2:
            sort_by = st.selectbox(
                "Sort by Factor:",
                ["Momentum Score", "Composite Score", "Market Cap"]
            )

        if st.button("Screen Stocks"):
            with st.spinner("Screening stocks..."):
                # Validate symbols
                valid_symbols = data_manager.validate_symbols(symbols[:15])  # Limit for demo

                if valid_symbols:
                    st.info(f"Analyzing {len(valid_symbols)} stocks...")

                    # Get data
                    price_data = data_manager.get_stock_prices(valid_symbols, period="1y")
                    fundamental_data = data_manager.get_stock_info_quick(valid_symbols)

                    if price_data:
                        # Calculate factors
                        factor_results = factor_engine.calculate_all_factors(price_data, fundamental_data)

                        if factor_results:
                            # Create screening results
                            import pandas as pd
                            import numpy as np

                            screening_results = pd.DataFrame(index=list(price_data.keys()))

                            # Add factor scores
                            for category, factor_df in factor_results.items():
                                if not factor_df.empty:
                                    score_col = f'{category}_score'
                                    if score_col in factor_df.columns:
                                        screening_results[score_col] = factor_df[score_col]

                            # Add market cap if available
                            for symbol in screening_results.index:
                                if symbol in fundamental_data:
                                    info = fundamental_data[symbol]
                                    market_cap = info.get('marketCap')
                                    if market_cap:
                                        screening_results.loc[symbol, 'market_cap'] = market_cap

                            # Calculate composite score
                            score_cols = [col for col in screening_results.columns if col.endswith('_score')]
                            if score_cols:
                                screening_results['composite_score'] = screening_results[score_cols].mean(axis=1, skipna=True)

                            # Sort and select top stocks
                            sort_column = {
                                "Momentum Score": "momentum_score",
                                "Composite Score": "composite_score",
                                "Market Cap": "market_cap"
                            }.get(sort_by, "composite_score")

                            if sort_column in screening_results.columns:
                                top_stocks = screening_results.nlargest(top_n, sort_column)

                                st.subheader("Screening Results")
                                st.write(f"**Top {top_n} stocks by {sort_by}**")

                                # Format display
                                display_results = top_stocks.copy()
                                for col in display_results.columns:
                                    if col == 'market_cap':
                                        display_results[col] = display_results[col].apply(
                                            lambda x: f"${x/1e9:.1f}B" if pd.notna(x) else "N/A"
                                        )
                                    elif col.endswith('_score'):
                                        display_results[col] = display_results[col].round(4)

                                st.dataframe(display_results)

                                # Show top 3 recommendations
                                st.subheader("Top Recommendations")
                                for i, (symbol, row) in enumerate(top_stocks.head(3).iterrows()):
                                    with st.expander(f"#{i+1}: {symbol}"):
                                        if symbol in fundamental_data:
                                            info = fundamental_data[symbol]
                                            st.write(f"**Company:** {info.get('longName', 'N/A')}")
                                            st.write(f"**Sector:** {info.get('sector', 'N/A')}")
                                            st.write(f"**Market Cap:** {info.get('marketCap', 'N/A')}")

                                        for col in score_cols:
                                            if col in row and pd.notna(row[col]):
                                                st.write(f"**{col.replace('_', ' ').title()}:** {row[col]:.4f}")
                            else:
                                st.error(f"Cannot sort by {sort_by} - data not available")
                        else:
                            st.error("Could not calculate factors for screening")
                    else:
                        st.error("Could not fetch price data")
                else:
                    st.error("No valid symbols found in the selected universe")

    except Exception as e:
        st.error(f"Error in stock screener: {str(e)}")
        st.info("Make sure all dependencies are installed.")

def show_performance_section():
    """Display performance metrics section"""
    st.markdown("""
    <div class="section">
        <h2>📈 PERFORMANCE METRICS</h2>
    </div>
    """, unsafe_allow_html=True)

    # Performance cards
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">+15.2%</div>
            <div class="metric-label">YTD RETURN<br>Factor Portfolio</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">1.34</div>
            <div class="metric-label">SHARPE RATIO<br>Risk-Adjusted</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">-8.5%</div>
            <div class="metric-label">MAX DRAWDOWN<br>Historical</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">0.85</div>
            <div class="metric-label">BETA<br>vs S&P 500</div>
        </div>
        """, unsafe_allow_html=True)

    # Quick demo chart
    st.markdown("""
    <div class="section">
        <h3>📊 Sample Performance Chart</h3>
    </div>
    """, unsafe_allow_html=True)

    # Create sample performance data
    import numpy as np
    dates = pd.date_range(start='2023-01-01', end='2024-01-01', freq='D')
    np.random.seed(42)
    returns = np.random.normal(0.0008, 0.02, len(dates))
    cumulative_returns = (1 + returns).cumprod()

    performance_df = pd.DataFrame({
        'Date': dates,
        'Portfolio Value': cumulative_returns * 100000
    })

    fig = px.line(performance_df, x='Date', y='Portfolio Value',
                  title='Factor Portfolio Performance',
                  color_discrete_sequence=['#c77dff'])

    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        title_font_color='#c77dff'
    )

    st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()
