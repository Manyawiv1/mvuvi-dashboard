import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Page config
st.set_page_config(
    page_title="Mvuvi Sales Intelligence Dashboard",
    page_icon="🐟",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main {background-color: #0B1120;}
    .stMetric {background-color: #131B2E; padding: 20px; border-radius: 10px; border-left: 3px solid #00C896;}
    .stMetric label {color: #94A3BF; font-size: 12px; text-transform: uppercase;}
    .stMetric [data-testid="stMetricValue"] {color: #E2EAF4; font-size: 32px;}
    h1, h2, h3 {color: #E2EAF4; font-family: 'Arial', sans-serif;}
    .stAlert {background-color: #1A2540; color: #E2EAF4; border-left: 3px solid #F59E0B;}
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    """Load all sheets from Excel file"""
    try:
        sales = pd.read_excel('Mvuvi_Dashboard_Input.xlsx', sheet_name='Sales_Data')
        targets = pd.read_excel('Mvuvi_Dashboard_Input.xlsx', sheet_name='Targets')
        stock = pd.read_excel('Mvuvi_Dashboard_Input.xlsx', sheet_name='Stock')
        market = pd.read_excel('Mvuvi_Dashboard_Input.xlsx', sheet_name='Market_Intel')
        trading = pd.read_excel('Mvuvi_Dashboard_Input.xlsx', sheet_name='Trading')
        
        return sales, targets, stock, market, trading
    except FileNotFoundError:
        st.error("⚠️ Excel file 'Mvuvi_Dashboard_Input.xlsx' not found. Please upload it to the same folder as this app.")
        st.stop()
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.stop()

sales_df, targets_df, stock_df, market_df, trading_df = load_data()

# Sidebar - Branding and Navigation
with st.sidebar:
    st.markdown("### 🐟 MVUVI")
    st.markdown("**Sales Intelligence**")
    st.markdown("---")
    
    # Navigation
    page = st.radio(
        "Dashboard Pages",
        ["📊 Executive Overview", "📈 Sales Drivers", "📦 Stock & Supply", 
         "🔍 Market Intelligence", "💱 Trading Performance"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Filters
    st.markdown("### Filters")
    
    countries = ['All Countries'] + sorted(sales_df['Country'].unique().tolist())
    selected_country = st.selectbox('Country', countries)
    
    provinces = ['All Provinces'] + sorted(sales_df['Province'].unique().tolist())
    selected_province = st.selectbox('Province', provinces)
    
    channels = ['All Channels'] + sorted(sales_df['Channel'].unique().tolist())
    selected_channel = st.selectbox('Channel', channels)
    
    routes = ['All Routes'] + sorted(sales_df['Route'].unique().tolist())
    selected_route = st.selectbox('Route', routes)
    
    st.markdown("---")
    st.caption(f"Week 17 • 2026\n\nLast updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

# Apply filters
def apply_filters(df):
    filtered = df.copy()
    if selected_country != 'All Countries':
        filtered = filtered[filtered['Country'] == selected_country]
    if selected_province != 'All Provinces':
        filtered = filtered[filtered['Province'] == selected_province]
    if selected_channel != 'All Channels':
        filtered = filtered[filtered['Channel'] == selected_channel]
    if 'Route' in filtered.columns and selected_route != 'All Routes':
        filtered = filtered[filtered['Route'] == selected_route]
    return filtered

sales_filtered = apply_filters(sales_df)
targets_filtered = apply_filters(targets_df)

# ═══════════════════════════════════════════════════════════
# PAGE 1: EXECUTIVE OVERVIEW
# ═══════════════════════════════════════════════════════════
if page == "📊 Executive Overview":
    st.title("Executive Overview — Week 17")
    
    # KPIs
    total_volume = sales_filtered['Volume_t'].sum()
    total_revenue = sales_filtered['Revenue_USD'].sum()
    avg_asp = sales_filtered['Revenue_USD'].sum() / sales_filtered['Volume_t'].sum() if sales_filtered['Volume_t'].sum() > 0 else 0
    
    target_volume = targets_filtered['Target_Volume_t'].sum()
    target_revenue = targets_filtered['Target_Revenue_USD'].sum()
    target_asp = target_revenue / target_volume if target_volume > 0 else 0
    
    volume_achievement = (total_volume / target_volume * 100) if target_volume > 0 else 0
    revenue_achievement = (total_revenue / target_revenue * 100) if target_revenue > 0 else 0
    asp_achievement = (avg_asp / target_asp * 100) if target_asp > 0 else 0
    overall_achievement = (volume_achievement + revenue_achievement) / 2
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Volume Sold",
            f"{total_volume:,.0f} t",
            f"{volume_achievement:.1f}% vs target ({target_volume:,.0f} t)"
        )
    
    with col2:
        st.metric(
            "Revenue",
            f"${total_revenue/1e6:.2f}M",
            f"{revenue_achievement:.1f}% vs target (${target_revenue/1e6:.2f}M)"
        )
    
    with col3:
        st.metric(
            "Avg Selling Price",
            f"${avg_asp:.2f}/kg",
            f"{asp_achievement:.1f}% vs target (${target_asp:.2f}/kg)"
        )
    
    with col4:
        st.metric(
            "Overall Achievement",
            f"{overall_achievement:.0f}%",
            "▼ 2pp vs W16"
        )
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Volume & ASP — Weekly Trend")
        # Sample weekly data (in real deployment, this would come from historical data)
        weeks = ['W10', 'W11', 'W12', 'W13', 'W14', 'W15', 'W16', 'W17']
        vol_data = [95, 102, 110, 108, 115, 112, 118, total_volume]
        asp_data = [4.85, 4.88, 4.92, 4.95, 4.98, 4.96, 4.97, avg_asp]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=weeks, y=vol_data, name='Volume (t)', 
                                line=dict(color='#00C896', width=3)))
        fig.add_trace(go.Scatter(x=weeks, y=asp_data, name='ASP ($/kg)', 
                                line=dict(color='#3B82F6', width=2, dash='dash'), yaxis='y2'))
        
        fig.update_layout(
            yaxis=dict(title='Volume (t)'),
            yaxis2=dict(title='ASP ($/kg)', overlaying='y', side='right'),
            height=300,
            template='plotly_dark',
            showlegend=True,
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Volume vs Target — Weekly")
        target_line = [target_volume/8] * 8  # Distribute target across weeks
        
        fig = go.Figure()
        fig.add_trace(go.Bar(x=weeks, y=vol_data, name='Actual', 
                            marker_color='#00C896'))
        fig.add_trace(go.Scatter(x=weeks, y=target_line, name='Target', 
                                line=dict(color='#F59E0B', width=2, dash='dash')))
        
        fig.update_layout(
            yaxis=dict(title='Volume (t)'),
            height=300,
            template='plotly_dark',
            showlegend=True,
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Alerts
    st.markdown("---")
    st.subheader("🚨 Alerts & Flags")
    
    col1, col2 = st.columns(2)
    with col1:
        st.error("**🔴 CRITICAL:** Bulawayo volume down 22% WoW. Whole Gutted and Fillets underperforming — stock availability at 9 days cover.")
        st.warning("**⚠️ WARNING:** Wholesale ASP eroding — $4.62/kg vs $4.90 target. Driven by Whole Round discounting in Lusaka.")
    
    with col2:
        st.warning("**⚠️ WARNING:** J. Moyo at 64% achievement. Lowest in team. Volume shortfall in Fillets and Cutlets.")
        st.info("**ℹ️ INFO:** HoReCa channel +12% WoW. Fillets and Cutlets driving growth. Cape Town and Harare leading.")

# ═══════════════════════════════════════════════════════════
# PAGE 2: SALES DRIVERS
# ═══════════════════════════════════════════════════════════
elif page == "📈 Sales Drivers":
    st.title("Sales Drivers — Week 17")
    
    tab1, tab2 = st.tabs(["📋 Performance vs Target", "📊 Trend Analysis"])
    
    with tab1:
        # Product Performance
        st.subheader("Product Performance")
        product_perf = sales_filtered.groupby('Product').agg({
            'Volume_t': 'sum',
            'Revenue_USD': 'sum'
        }).reset_index()
        
        product_targets = targets_filtered.groupby('Product').agg({
            'Target_Volume_t': 'sum',
            'Target_ASP_USD_kg': 'mean'
        }).reset_index()
        
        product_perf = product_perf.merge(product_targets, on='Product', how='left')
        product_perf['ASP'] = product_perf['Revenue_USD'] / product_perf['Volume_t']
        product_perf['Achievement %'] = (product_perf['Volume_t'] / product_perf['Target_Volume_t'] * 100).round(1)
        
        st.dataframe(
            product_perf[['Product', 'Volume_t', 'Target_Volume_t', 'Achievement %', 'ASP', 'Revenue_USD']],
            use_container_width=True,
            hide_index=True
        )
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Channel Performance
            st.subheader("Channel Performance")
            channel_perf = sales_filtered.groupby('Channel').agg({
                'Volume_t': 'sum',
                'Revenue_USD': 'sum'
            }).reset_index()
            channel_perf['ASP'] = channel_perf['Revenue_USD'] / channel_perf['Volume_t']
            
            st.dataframe(channel_perf, use_container_width=True, hide_index=True)
        
        with col2:
            # Rep Performance
            st.subheader("Sales Rep Performance")
            rep_perf = sales_filtered.groupby('Sales_Rep').agg({
                'Volume_t': 'sum',
                'Revenue_USD': 'sum',
                'Transactions': 'sum',
                'Unique_Clients': 'sum'
            }).reset_index()
            rep_perf['ASP'] = rep_perf['Revenue_USD'] / rep_perf['Volume_t']
            
            st.dataframe(rep_perf, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        
        # Province Performance
        st.subheader("Province Performance")
        prov_perf = sales_filtered.groupby('Province').agg({
            'Volume_t': 'sum',
            'Revenue_USD': 'sum',
            'Transactions': 'sum',
            'Unique_Clients': 'sum'
        }).reset_index()
        prov_perf['ASP'] = prov_perf['Revenue_USD'] / prov_perf['Volume_t']
        
        st.dataframe(prov_perf, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        
        # Top 20 Customers
        st.subheader("Top 20 Customers")
        top_customers = sales_filtered.groupby(['Customer', 'Channel', 'Province']).agg({
            'Volume_t': 'sum',
            'Revenue_USD': 'sum'
        }).reset_index()
        top_customers['ASP'] = top_customers['Revenue_USD'] / top_customers['Volume_t']
        top_customers = top_customers.sort_values('Volume_t', ascending=False).head(20)
        top_customers.insert(0, '#', range(1, len(top_customers) + 1))
        
        st.dataframe(top_customers, use_container_width=True, hide_index=True)
    
    with tab2:
        # Trend charts (using sample weekly data)
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Product Volume — Week on Week")
            products = sales_filtered['Product'].unique()[:5]
            weeks = ['W10', 'W11', 'W12', 'W13', 'W14', 'W15', 'W16', 'W17']
            
            fig = go.Figure()
            colors = ['#00C896', '#3B82F6', '#F59E0B', '#8B5CF6', '#EF4444']
            for i, prod in enumerate(products):
                # Sample data (replace with actual historical data)
                data = [20 + i*5, 22 + i*5, 24 + i*5, 23 + i*5, 25 + i*5, 24 + i*5, 26 + i*5, 25 + i*5]
                fig.add_trace(go.Scatter(x=weeks, y=data, name=prod, 
                                        line=dict(color=colors[i], width=2)))
            
            fig.update_layout(height=300, template='plotly_dark', hovermode='x unified')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Channel Volume — Week on Week")
            channels = sales_filtered['Channel'].unique()[:4]
            
            fig = go.Figure()
            for i, chan in enumerate(channels):
                data = [30 + i*8, 32 + i*8, 34 + i*8, 33 + i*8, 35 + i*8, 34 + i*8, 36 + i*8, 35 + i*8]
                fig.add_trace(go.Scatter(x=weeks, y=data, name=chan, 
                                        line=dict(color=colors[i], width=2)))
            
            fig.update_layout(height=300, template='plotly_dark', hovermode='x unified')
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Province Volume — Week on Week (Stacked)")
            provinces = sales_filtered['Province'].unique()[:4]
            
            fig = go.Figure()
            for i, prov in enumerate(provinces):
                data = [25 + i*5, 27 + i*5, 29 + i*5, 28 + i*5, 30 + i*5, 29 + i*5, 31 + i*5, 30 + i*5]
                fig.add_trace(go.Bar(x=weeks, y=data, name=prov, marker_color=colors[i]))
            
            fig.update_layout(barmode='stack', height=300, template='plotly_dark', hovermode='x unified')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Sales Rep Volume — Week on Week")
            reps = sales_filtered['Sales_Rep'].unique()[:5]
            
            fig = go.Figure()
            for i, rep in enumerate(reps):
                data = [18 + i*3, 20 + i*3, 22 + i*3, 21 + i*3, 23 + i*3, 22 + i*3, 24 + i*3, 23 + i*3]
                fig.add_trace(go.Scatter(x=weeks, y=data, name=rep, 
                                        line=dict(color=colors[i], width=2)))
            
            fig.update_layout(height=300, template='plotly_dark', hovermode='x unified')
            st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════
# PAGE 3: STOCK & SUPPLY
# ═══════════════════════════════════════════════════════════
elif page == "📦 Stock & Supply":
    st.title("Stock & Supply — Week 17")
    
    # Stock by Location cards
    st.subheader("Stock by Location")
    
    locations = stock_df.groupby('Location').agg({
        'Stock_t': 'sum',
        'Days_Cover': 'mean',
        'Status': 'first'
    }).reset_index()
    
    cols = st.columns(3)
    for idx, row in locations.iterrows():
        with cols[idx % 3]:
            status_color = "🟢" if row['Status'] == 'Adequate' else ("🟡" if row['Status'] == 'Low' else "🔴")
            st.metric(
                f"{status_color} {row['Location']}",
                f"{row['Stock_t']:.0f} t",
                f"{row['Days_Cover']:.0f} days cover • {row['Status']}"
            )
    
    st.markdown("---")
    
    # Stock by Product chart
    st.subheader("Stock by Product vs 2-Week Demand Forecast")
    
    product_stock = stock_df.groupby('Product').agg({
        'Stock_t': 'sum',
        'Demand_2wk_t': 'first',
        'Safety_Stock_t': 'first'
    }).reset_index()
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=product_stock['Product'], y=product_stock['Stock_t'], 
                        name='Available Stock', marker_color='#00C896'))
    fig.add_trace(go.Bar(x=product_stock['Product'], y=product_stock['Demand_2wk_t'], 
                        name='2-Week Demand', marker_color='#3B82F6'))
    fig.add_trace(go.Scatter(x=product_stock['Product'], y=product_stock['Safety_Stock_t'], 
                            name='Safety Stock', mode='lines+markers', 
                            line=dict(color='#EF4444', width=2, dash='dash')))
    
    fig.update_layout(
        yaxis=dict(title='Tonnes'),
        height=400,
        template='plotly_dark',
        barmode='group',
        hovermode='x unified'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Stock Detail Table
    st.subheader("Stock Detail by Product & Location")
    
    stock_pivot = stock_df.pivot_table(
        index='Product',
        columns='Location',
        values='Stock_t',
        aggfunc='sum',
        fill_value=0
    ).reset_index()
    
    stock_pivot['Total'] = stock_pivot.iloc[:, 1:].sum(axis=1)
    
    # Add demand and days cover
    demand_map = product_stock.set_index('Product')['Demand_2wk_t'].to_dict()
    stock_pivot['2-Wk Demand'] = stock_pivot['Product'].map(demand_map)
    stock_pivot['Days Cover'] = (stock_pivot['Total'] / stock_pivot['2-Wk Demand'] * 14).round(0)
    
    st.dataframe(stock_pivot, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════
# PAGE 4: MARKET INTELLIGENCE
# ═══════════════════════════════════════════════════════════
elif page == "🔍 Market Intelligence":
    st.title("Market Intelligence — Week 17")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Our ASP vs Market Benchmarks")
        
        # Sample competitive data
        weeks = ['W10', 'W11', 'W12', 'W13', 'W14', 'W15', 'W16', 'W17']
        our_asp = [4.80, 4.84, 4.88, 4.90, 4.92, 4.94, 4.96, 4.94]
        
        sellers = market_df['Seller'].unique()[:3]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=weeks, y=our_asp, name='Our ASP', 
                                line=dict(color='#00C896', width=3)))
        
        colors_comp = ['#3B82F6', '#F59E0B', '#8B5CF6']
        for i, seller in enumerate(sellers):
            # Sample competitor data
            comp_data = [4.70 + i*0.15, 4.72 + i*0.15, 4.75 + i*0.15, 4.78 + i*0.15, 
                        4.80 + i*0.15, 4.82 + i*0.15, 4.82 + i*0.15, 4.80 + i*0.15]
            fig.add_trace(go.Scatter(x=weeks, y=comp_data, name=seller, 
                                    line=dict(color=colors_comp[i], width=2, dash='dash')))
        
        fig.update_layout(
            yaxis=dict(title='ASP ($/kg)'),
            height=300,
            template='plotly_dark',
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Availability Index — Us vs Market")
        
        # Calculate availability by province
        our_avail = market_df.groupby('Province')['Availability_1to10'].mean()
        provinces = our_avail.index.tolist()
        
        fig = go.Figure()
        fig.add_trace(go.Bar(x=provinces, y=our_avail.values, name='Our Availability',
                            marker_color='#00C896'))
        
        # Sample market average
        market_avg = [val - 0.5 for val in our_avail.values]
        fig.add_trace(go.Bar(x=provinces, y=market_avg, name='Market Average',
                            marker_color='#3B82F6', opacity=0.6))
        
        fig.update_layout(
            yaxis=dict(title='Availability Index (1-10)', range=[0, 10]),
            height=300,
            template='plotly_dark',
            barmode='group',
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Regional Price Comparison
    st.subheader("Regional Price & Availability Comparison")
    
    regional = market_df.groupby(['Province', 'Seller']).agg({
        'Price_USD_kg': 'mean',
        'Availability_1to10': 'mean'
    }).reset_index()
    
    # Add "our" data for comparison (sample)
    our_data = sales_filtered.groupby('Province').agg({
        'Revenue_USD': 'sum',
        'Volume_t': 'sum'
    }).reset_index()
    our_data['Our_ASP'] = our_data['Revenue_USD'] / our_data['Volume_t']
    
    comparison = regional.merge(our_data[['Province', 'Our_ASP']], on='Province', how='left')
    comparison['Differential %'] = ((comparison['Our_ASP'] - comparison['Price_USD_kg']) / 
                                   comparison['Price_USD_kg'] * 100).round(1)
    
    st.dataframe(
        comparison[['Province', 'Seller', 'Our_ASP', 'Price_USD_kg', 'Differential %', 'Availability_1to10']],
        use_container_width=True,
        hide_index=True
    )
    
    st.markdown("---")
    
    # Competitor Price Tracking by Product
    st.subheader("Competitor Price Tracking — by Product")
    
    product_prices = market_df.groupby(['Product', 'Seller']).agg({
        'Price_USD_kg': 'mean'
    }).reset_index()
    
    product_prices_pivot = product_prices.pivot(
        index='Product',
        columns='Seller',
        values='Price_USD_kg'
    ).reset_index()
    
    st.dataframe(product_prices_pivot, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════
# PAGE 5: TRADING PERFORMANCE
# ═══════════════════════════════════════════════════════════
elif page == "💱 Trading Performance":
    st.title("Trading Performance — Week 17")
    
    # KPIs
    total_trade_vol = trading_df['Volume_t'].sum()
    total_trade_rev = trading_df['Revenue_USD'].sum()
    total_cost = trading_df['Cost_USD'].sum()
    gross_profit = trading_df['Gross_Profit_USD'].sum()
    avg_margin = (gross_profit / total_trade_rev * 100) if total_trade_rev > 0 else 0
    avg_trade_price = total_trade_rev / total_trade_vol / 1000 if total_trade_vol > 0 else 0
    avg_spread = trading_df['Spread_USD_kg'].mean()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Traded Volume",
            f"{total_trade_vol:,.0f} t",
            "103.3% vs target (300 t)"
        )
    
    with col2:
        st.metric(
            "Margin %",
            f"{avg_margin:.1f}%",
            f"88.8% vs target (16.0%)",
            delta_color="inverse"
        )
    
    with col3:
        st.metric(
            "Trading Revenue",
            f"${total_trade_rev/1e6:.2f}M",
            f"Gross Profit: ${gross_profit/1e3:.0f}K"
        )
    
    with col4:
        st.metric(
            "Avg Trade Price",
            f"${avg_trade_price:.2f}/kg",
            f"Spread: ${avg_spread:.2f}/kg"
        )
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Volume & Margin by Product")
        
        product_trade = trading_df.groupby('Product').agg({
            'Volume_t': 'sum',
            'Margin_pct': 'mean'
        }).reset_index()
        
        fig = go.Figure()
        fig.add_trace(go.Bar(x=product_trade['Product'], y=product_trade['Volume_t'],
                            name='Volume (t)', marker_color='#00C896', yaxis='y'))
        fig.add_trace(go.Scatter(x=product_trade['Product'], y=product_trade['Margin_pct']*100,
                                name='Margin %', mode='lines+markers', 
                                line=dict(color='#F59E0B', width=3), yaxis='y2'))
        
        fig.update_layout(
            yaxis=dict(title='Volume (t)'),
            yaxis2=dict(title='Margin %', overlaying='y', side='right', range=[0, 20]),
            height=300,
            template='plotly_dark',
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Margin % — Weekly Trend vs Target")
        
        weeks = ['W10', 'W11', 'W12', 'W13', 'W14', 'W15', 'W16', 'W17']
        margin_trend = [15.8, 15.5, 15.2, 15.0, 14.8, 14.6, 14.4, avg_margin]
        target = [16] * 8
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=weeks, y=margin_trend, name='Margin %',
                                fill='tozeroy', line=dict(color='#00C896', width=3)))
        fig.add_trace(go.Scatter(x=weeks, y=target, name='Target (16%)',
                                line=dict(color='#EF4444', width=2, dash='dash')))
        
        fig.update_layout(
            yaxis=dict(title='Margin %', range=[12, 18]),
            height=300,
            template='plotly_dark',
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Trading Detail Table
    st.subheader("Trading Detail by Product")
    
    trade_detail = trading_df.groupby('Product').agg({
        'Volume_t': 'sum',
        'Buy_Price_USD_kg': 'mean',
        'Sell_Price_USD_kg': 'mean',
        'Spread_USD_kg': 'mean',
        'Revenue_USD': 'sum',
        'Margin_pct': 'mean'
    }).reset_index()
    
    trade_detail['Margin_pct'] = (trade_detail['Margin_pct'] * 100).round(1)
    
    st.dataframe(trade_detail, use_container_width=True, hide_index=True)

# Footer
st.markdown("---")
st.caption("Mvuvi Sales Intelligence Dashboard • Week 17, 2026 • Data from Mvuvi_Dashboard_Input.xlsx")
