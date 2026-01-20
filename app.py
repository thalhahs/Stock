"""
IDX Multibagger Stock Screener
A simple web application for screening and monitoring potential multibagger stocks in IDX/IHSG
"""

import streamlit as st
import pandas as pd
import os
from datetime import datetime
from screener import StockScreener
from utils.alerts import AlertManager, format_alert_for_display

# Page configuration
st.set_page_config(
    page_title="IDX Multibagger Screener",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'screener' not in st.session_state:
    st.session_state.screener = StockScreener(data_dir="data")
    st.session_state.screener.load_data()

if 'alert_manager' not in st.session_state:
    st.session_state.alert_manager = AlertManager()

if 'previous_rankings' not in st.session_state:
    st.session_state.previous_rankings = []


def get_chart_link(stock_code: str, provider: str = "tradingview") -> str:
    """Generate external chart link for stock."""
    if provider == "tradingview":
        return f"https://www.tradingview.com/chart/?symbol=IDX:{stock_code}"
    elif provider == "yahoo":
        return f"https://finance.yahoo.com/quote/{stock_code}.JK"
    else:
        return "#"


def format_score(score):
    """Format score for display."""
    if score is None:
        return "Rejected"
    if score == -999:
        return "Auto-Reject"
    return f"{score}"


def main():
    """Main application function."""
    
    # Header
    st.title("📈 IDX Multibagger Stock Screener")
    st.markdown("""
    A decision-support screening dashboard for identifying potential multibagger stocks 
    in the Indonesian Stock Exchange (IDX/IHSG).
    
    ⚠️ **Disclaimer**: This tool is for educational purposes only. It does not provide 
    buy/sell advice. Always conduct your own research before making investment decisions.
    """)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Refresh button
        if st.button("🔄 Refresh Data", type="primary"):
            st.session_state.screener.load_data()
            st.rerun()
        
        st.markdown("---")
        
        # Alert thresholds
        st.subheader("Alert Thresholds")
        enter_threshold = st.slider(
            "Entry Threshold",
            min_value=0,
            max_value=10,
            value=st.session_state.alert_manager.threshold_enter,
            help="Minimum score to enter multibagger board"
        )
        exit_threshold = st.slider(
            "Exit Threshold",
            min_value=0,
            max_value=10,
            value=st.session_state.alert_manager.threshold_exit,
            help="Minimum score to stay on board"
        )
        
        st.session_state.alert_manager.threshold_enter = enter_threshold
        st.session_state.alert_manager.threshold_exit = exit_threshold
        
        st.markdown("---")
        
        # Filter options
        st.subheader("🔍 Filters")
        min_score = st.slider(
            "Minimum Score",
            min_value=0,
            max_value=10,
            value=0,
            help="Filter stocks by minimum total score"
        )
        
        show_rejected = st.checkbox("Show Rejected Stocks", value=False)
        
        risk_filter = st.multiselect(
            "Risk Level",
            options=["LOW RISK", "MEDIUM RISK", "HIGH RISK"],
            default=["LOW RISK", "MEDIUM RISK", "HIGH RISK"]
        )
        
        phase_filter = st.multiselect(
            "Phase",
            options=["Early Phase", "Post Discovery"],
            default=["Early Phase", "Post Discovery"]
        )
        
        st.markdown("---")
        
        # Info
        st.info("""
        **How it works:**
        1. Loads data from CSV files in `/data` directory
        2. Calculates scores based on fundamentals, technicals, volume, and news
        3. Ranks stocks by total score
        4. Generates alerts for significant changes
        """)
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Rankings", "🚨 Alerts", "📈 Stock Details", "📁 Data Info"])
    
    # Tab 1: Rankings
    with tab1:
        st.header("Stock Rankings")
        
        # Screen all stocks
        with st.spinner("Screening stocks..."):
            rankings = st.session_state.screener.screen_all_stocks()
        
        if not rankings:
            st.warning("No stock data available. Please ensure CSV files are present in the `/data` directory.")
            st.info("""
            **Required CSV files:**
            - `fundamentals.csv`: Stock fundamental data
            - `prices.csv`: Price and technical data
            - `news_flags.csv`: News and FCA flags
            """)
        else:
            # Generate alerts
            alerts = st.session_state.alert_manager.generate_alerts(
                rankings,
                st.session_state.previous_rankings
            )
            st.session_state.previous_rankings = rankings.copy()
            
            # Apply filters
            filtered_rankings = rankings.copy()
            
            if not show_rejected:
                filtered_rankings = [r for r in filtered_rankings if r['total_score'] is not None]
            
            filtered_rankings = [r for r in filtered_rankings if (r['total_score'] or 0) >= min_score]
            filtered_rankings = [r for r in filtered_rankings if r['risk_flag'] in risk_filter]
            filtered_rankings = [r for r in filtered_rankings if r['phase'] in phase_filter]
            
            # Display summary stats
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Stocks", len(rankings))
            with col2:
                qualified = len([r for r in rankings if r['total_score'] is not None and r['total_score'] >= enter_threshold])
                st.metric("Qualified", qualified)
            with col3:
                rejected = len([r for r in rankings if r['total_score'] is None])
                st.metric("Rejected", rejected)
            with col4:
                fca_count = len([r for r in rankings if r['fca_detected']])
                st.metric("FCA Detected", fca_count)
            
            # Create display DataFrame
            display_data = []
            for stock in filtered_rankings:
                display_data.append({
                    'Rank': stock['rank'],
                    'Stock Code': stock['stock_code'],
                    'Total Score': format_score(stock['total_score']),
                    'Fundamental': stock['fundamental_score'],
                    'Technical': stock['technical_score'],
                    'Volume': stock['volume_score'],
                    'News': stock['news_score'],
                    'Risk': stock['risk_flag'],
                    'Phase': stock['phase'],
                    'Price': f"{stock['current_price']:,.0f}" if stock['current_price'] > 0 else "N/A",
                    'EPS': f"{stock['eps']:,.0f}" if stock['eps'] != 0 else "N/A",
                    'DER': f"{stock['der']:.2f}" if stock['der'] != 999 else "N/A",
                    'FCA': "Yes" if stock['fca_detected'] else "No",
                    'Chart': stock['stock_code']
                })
            
            df = pd.DataFrame(display_data)
            
            if not df.empty:
                # Display table
                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )
                
                # Download button
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Rankings (CSV)",
                    data=csv,
                    file_name=f"idx_multibagger_rankings_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
                
                # Chart links for top stocks
                if len(filtered_rankings) > 0:
                    st.subheader("📊 Quick Chart Links (Top 10)")
                    top_10 = filtered_rankings[:10]
                    
                    chart_provider = st.selectbox(
                        "Chart Provider",
                        options=["TradingView", "Yahoo Finance"],
                        index=0
                    )
                    
                    cols = st.columns(5)
                    for i, stock in enumerate(top_10):
                        with cols[i % 5]:
                            provider = "tradingview" if chart_provider == "TradingView" else "yahoo"
                            chart_url = get_chart_link(stock['stock_code'], provider)
                            st.markdown(f"[{stock['stock_code']}]({chart_url})")
            else:
                st.info("No stocks match the current filters.")
    
    # Tab 2: Alerts
    with tab2:
        st.header("🚨 Alerts")
        
        # Show recent alerts
        recent_alerts = st.session_state.alert_manager.get_recent_alerts(limit=20)
        
        if recent_alerts:
            st.subheader(f"Recent Alerts ({len(recent_alerts)})")
            
            # Group alerts by type
            alert_types = {
                'ENTER': [],
                'EXIT': [],
                'FCA': [],
                'BREAKDOWN': []
            }
            
            for alert in recent_alerts:
                alert_types[alert.alert_type].append(alert)
            
            # Display alerts by type
            for alert_type, alerts_list in alert_types.items():
                if alerts_list:
                    st.subheader(f"{alert_type} Alerts ({len(alerts_list)})")
                    for alert in alerts_list:
                        st.markdown(f"- {format_alert_for_display(alert)}")
            
            # Clear alerts button
            if st.button("Clear Alert History"):
                st.session_state.alert_manager.clear_history()
                st.rerun()
        else:
            st.info("No alerts generated yet. Alerts will appear when stocks enter/exit the multibagger board or when FCA is detected.")
    
    # Tab 3: Stock Details
    with tab3:
        st.header("📈 Stock Details")
        
        # Stock selector
        stock_codes = sorted([stock['stock_code'] for stock in rankings if stock['total_score'] is not None])
        
        if stock_codes:
            selected_stock = st.selectbox(
                "Select Stock",
                options=stock_codes
            )
            
            if selected_stock:
                breakdown = st.session_state.screener.get_stock_breakdown(selected_stock)
                
                # Display score breakdown
                st.subheader(f"Score Breakdown: {selected_stock}")
                
                col1, col2, col3, col4, col5 = st.columns(5)
                
                with col1:
                    st.metric("Total Score", format_score(breakdown['total_score']))
                with col2:
                    st.metric("Fundamental", breakdown['fundamental_score'])
                with col3:
                    st.metric("Technical", breakdown['technical_score'])
                with col4:
                    st.metric("Volume", breakdown['volume_score'])
                with col5:
                    st.metric("News", breakdown['news_score'])
                
                # Display detailed metrics
                st.subheader("Fundamental Metrics")
                fund_col1, fund_col2, fund_col3, fund_col4 = st.columns(4)
                with fund_col1:
                    st.metric("EPS", f"{breakdown['fundamental_data']['eps']:,.0f}" if breakdown['fundamental_data']['eps'] != 0 else "N/A")
                with fund_col2:
                    st.metric("Net Income", f"{breakdown['fundamental_data']['net_income']:,.0f}" if breakdown['fundamental_data']['net_income'] != 0 else "N/A")
                with fund_col3:
                    st.metric("DER", f"{breakdown['fundamental_data']['der']:.2f}" if breakdown['fundamental_data']['der'] != 999 else "N/A")
                with fund_col4:
                    st.metric("Loss 3 Years", "Yes" if breakdown['fundamental_data']['loss_3years'] else "No")
                
                st.subheader("Technical Metrics")
                tech_col1, tech_col2, tech_col3, tech_col4 = st.columns(4)
                with tech_col1:
                    st.metric("Price > MA20", "Yes" if breakdown['price_data']['price_above_ma20'] else "No")
                with tech_col2:
                    st.metric("Higher Low", "Yes" if breakdown['price_data']['higher_low'] else "No")
                with tech_col3:
                    st.metric("Volume Trend", "Yes" if breakdown['price_data']['volume_trend'] else "No")
                with tech_col4:
                    st.metric("Long Downtrend", "Yes" if breakdown['price_data']['long_downtrend'] else "No")
                
                st.subheader("Volume Metrics")
                vol_col1, vol_col2, vol_col3 = st.columns(3)
                with vol_col1:
                    st.metric("One-Day Spike", "Yes" if breakdown['volume_data']['one_day_spike'] else "No")
                with vol_col2:
                    st.metric("Gradual Increase", "Yes" if breakdown['volume_data']['gradual_increase'] else "No")
                with vol_col3:
                    st.metric("Low Liquidity", "Yes" if breakdown['volume_data']['low_liquidity'] else "No")
                
                st.subheader("News & FCA")
                news_col1, news_col2, news_col3 = st.columns(3)
                with news_col1:
                    st.metric("Positive Keywords", breakdown['news_data']['positive_keywords'])
                with news_col2:
                    st.metric("Negative Keywords", breakdown['news_data']['negative_keywords'])
                with news_col3:
                    st.metric("FCA Detected", "Yes" if breakdown['fca_detected'] else "No")
                
                # Chart links
                st.subheader("Chart Links")
                chart_col1, chart_col2 = st.columns(2)
                with chart_col1:
                    tv_link = get_chart_link(selected_stock, "tradingview")
                    st.markdown(f"[TradingView Chart]({tv_link})")
                with chart_col2:
                    yahoo_link = get_chart_link(selected_stock, "yahoo")
                    st.markdown(f"[Yahoo Finance]({yahoo_link})")
        else:
            st.info("No stocks available for detailed view.")
    
    # Tab 4: Data Info
    with tab4:
        st.header("📁 Data Information")
        
        st.subheader("Data Sources")
        st.markdown("""
        This application reads data from CSV files in the `/data` directory:
        
        - **fundamentals.csv**: Fundamental financial data
        - **prices.csv**: Price and technical indicators
        - **news_flags.csv**: News sentiment and FCA flags
        """)
        
        # Show data status
        st.subheader("Data Status")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if not st.session_state.screener.fundamentals_df.empty:
                st.success(f"✅ fundamentals.csv: {len(st.session_state.screener.fundamentals_df)} rows")
            else:
                st.error("❌ fundamentals.csv: Not loaded")
        
        with col2:
            if not st.session_state.screener.prices_df.empty:
                st.success(f"✅ prices.csv: {len(st.session_state.screener.prices_df)} rows")
            else:
                st.error("❌ prices.csv: Not loaded")
        
        with col3:
            if not st.session_state.screener.news_df.empty:
                st.success(f"✅ news_flags.csv: {len(st.session_state.screener.news_df)} rows")
            else:
                st.error("❌ news_flags.csv: Not loaded")
        
        # Show data structure
        st.subheader("Expected CSV Structure")
        
        st.markdown("**fundamentals.csv columns:**")
        st.code("""
stock_code,eps,net_income,loss_3years,der
BBRI,150,1000000000000,False,1.5
""")
        
        st.markdown("**prices.csv columns:**")
        st.code("""
stock_code,current_price,price_above_ma20,higher_low,volume_trend,long_downtrend,one_day_spike,gradual_increase,low_liquidity
BBRI,5000,True,True,True,False,False,True,False
""")
        
        st.markdown("**news_flags.csv columns:**")
        st.code("""
stock_code,positive_keywords,negative_keywords,fca_detected
BBRI,2,0,False
""")


if __name__ == "__main__":
    main()
