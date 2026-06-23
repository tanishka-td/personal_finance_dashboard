import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# PAGE CONFIG
st.set_page_config(
    page_title="Personal Finance Dashboard",
    layout="wide"
)


# CUSTOM CSS
st.markdown(
    """
    <style>
    /* Main background */
    .stApp {background-color: #0f1117;}

    /* Metric cards */
    [data-testid="metric-container"] {
        background: #1c1f2e;
        border: 1px solid #2e3250;
        border-radius: 12px;
        padding: 16px 20px;
    }
    [data-testid="metric-container"] label {
        color: #8b92b8 !important;
        font-size: 0.78rem !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #e8eaf6 !important;
        font-size: 1.15rem !important;
        font-weight: 700;
        white-space: nowrap;
        overflow: visible;
    }
    [data-testid="metric-container"] [data-testid="stMetricDelta"] {
        font-size: 0.8rem !important;
    }
 
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: #1c1f2e;
        border-radius: 10px;
        padding: 4px;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #8b92b8;
        font-weight: 500;
        border-radius: 8px;
        padding: 8px 20px;
    }
    .stTabs [aria-selected="true"] {
        background: #3d4fd6 !important;
        color: white !important;
    }
 
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #13151f;
        border-right: 1px solid #2e3250;
    }
    [data-testid="stSidebar"] .stMarkdown h2 {
        color: #e8eaf6;
    }
 
    /* Section headers */
    .section-header {
        color: #e8eaf6;
        font-size: 1rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 4px;
        padding-bottom: 6px;
        border-bottom: 1px solid #2e3250;
    }
 
    /* Insight box */
    .insight-box {
        background: #1c1f2e;
        border-left: 3px solid #3d4fd6;
        border-radius: 0 8px 8px 0;
        padding: 12px 16px;
        margin: 8px 0;
        color: #c5c9e0;
        font-size: 0.9rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# LOAD DATA
@st.cache_data
def load_data():
    df = pd.read_csv("Data/Personal_Finance_Dataset.csv")
    df.loc[df['Category'] == 'Salary', 'Type'] = 'Income'

    # Parse dates and engineering features
    df['Date'] = pd.to_datetime(df['Date'])
    df['Year'] = df['Date'].dt.year
    df['Month'] = df['Date'].dt.month
    df['Month_name'] = df['Date'].dt.strftime('%b')
    df['Month_Year'] = df['Date'].dt.to_period('M').astype(str)
    df['Day_of_Week'] = df['Date'].dt.day_name()
    return df
df = load_data()
EXPENSE_CATEGORIES = [c for c in df['Category'].unique() if c != 'Salary']
YEARS = sorted(df['Year'].unique().tolist())
DAY_ORDER = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
 
# Plotly theme shared across all charts
CHART_THEME = dict(
    plot_bgcolor  = '#1c1f2e',
    paper_bgcolor = '#1c1f2e',
    font_color    = '#c5c9e0',
    xaxis         = dict(gridcolor='#2e3250', linecolor='#2e3250'),
    yaxis         = dict(gridcolor='#2e3250', linecolor='#2e3250'),
)


#   SIDEBAR
with st.sidebar:
    st.markdown("## Filters")
    st.markdown("---")

    st.markdown("**Year**")
    selected_year = st.selectbox(
        label="year",
        options=["All Years"] + YEARS,
        label_visibility="collapsed"
    )

    st.markdown("**Date Range**")
    min_date = df['Date'].min().date()
    max_date = df['Date'].max().date()
    date_range = st.date_input(
        label="date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        label_visibility="collapsed"
    )

    st.markdown("**Expense Categories**")
    selected_cats = st.multiselect(
        label="categories",
        options=EXPENSE_CATEGORIES,
        default=EXPENSE_CATEGORIES,
        label_visibility="collapsed"
    )

    st.markdown("**Show**")
    show_toggle = st.radio(
        label="toggle",
        options=["Both", "Income Only", "Expense Only"],
        label_visibility="collapsed"
    )
 
    st.markdown("---")
    st.caption("Personal Finance Dashboard · 2020–2024")
 

 # FILTER DATA
filtered = df.copy()

#year
if selected_year != "All Years":
    filtered = filtered[filtered['Year'] == selected_year]

#date range
if len(date_range) == 2:
    start_date, end_date = date_range
    filtered = filtered[
        (filtered['Date'].dt.date >= start_date) &
        (filtered['Date'].dt.date <= end_date)
    ]
 
# Income/Expense toggle
if show_toggle == "Income Only":
    filtered = filtered[filtered['Type'] == 'Income']
elif show_toggle == "Expense Only":
    filtered = filtered[
        (filtered['Type'] == 'Expense') &
        (filtered['Category'].isin(selected_cats))
    ]
else:
    # Both: keep income + filtered expense categories
    income_rows  = filtered[filtered['Type'] == 'Income']
    expense_rows = filtered[
        (filtered['Type'] == 'Expense') &
        (filtered['Category'].isin(selected_cats))
    ]
    filtered = pd.concat([income_rows, expense_rows])

# Subsets
income_df  = filtered[filtered['Type'] == 'Income']
expense_df = filtered[filtered['Type'] == 'Expense']


# KPI METRICS
total_income  = income_df['Amount'].sum()
total_expense = expense_df['Amount'].sum()
total_savings = total_income - total_expense
savings_rate = (total_savings / total_income) * 100 if total_income > 0 else 0
avg_monthly_expense = expense_df.groupby('Month_Year')['Amount'].sum().mean() if not expense_df.empty else 0

st.markdown("# Personal Finance Dashboard")
st.markdown("<div style='color:#8b92b8; margin-bottom:24px'>5-year financial overview · Jan 2020 – Dec 2024</div>", unsafe_allow_html=True)
 
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Income", f"${total_income:,.0f}")
c2.metric("Total Expenses", f"${total_expense:,.0f}")
c3.metric("Net Savings", f"${total_savings:,.0f}", delta=f"{savings_rate:.1f}% savings rate", delta_color="normal" if savings_rate >= 0 else "inverse")
c4.metric("Avg Monthly Expenses", f"${avg_monthly_expense:,.0f}")
c5.metric("Transactions", f"{len(filtered):,}")

st.markdown("<br>", unsafe_allow_html=True)


# TABS
tab1, tab2, tab3, tab4 = st.tabs([
    "📈  Trends",
    "💸  Categories",
    "📅  Year-over-Year",
    "🗓️  Day of Week"
])

# TAB 1: TRENDS
with tab1:
    # Monthly aggregation
    monthly_inc = income_df.groupby('Month_Year')['Amount'].sum().reset_index().rename(columns={'Amount':'Income'})
    monthly_exp = expense_df.groupby('Month_Year')['Amount'].sum().reset_index().rename(columns={'Amount':'Expense'})
    monthly = pd.merge(monthly_inc, monthly_exp, on='Month_Year', how='outer').fillna(0).sort_values('Month_Year')
    monthly['Savings']      = monthly['Income'] - monthly['Expense']
    monthly['Savings_Rate'] = (monthly['Savings'] / monthly['Income'].replace(0, np.nan) * 100).fillna(0)

    # chart 1: Income vs Expenses
    st.markdown("<div class='section-header'>Monthly Income vs Expenses</div>", unsafe_allow_html=True)
 
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(
        x=monthly['Month_Year'], y=monthly['Income'],
        name='Income', mode='lines+markers',
        line=dict(color='#5c85ff', width=2),
        marker=dict(size=5)
    ))
    fig1.add_trace(go.Scatter(
        x=monthly['Month_Year'], y=monthly['Expense'],
        name='Expense', mode='lines+markers',
        line=dict(color="#f86565", width=2),
        marker=dict(size=5)
    ))
    fig1.update_layout(
        **CHART_THEME,
        height=320,
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(bgcolor='#1c1f2e', bordercolor='#2e3250'),
        hovermode='x unified',
        yaxis_tickprefix='$',
        yaxis_tickformat=',.0f'
    )
    # Reduce x-axis tick density
    tick_vals = monthly['Month_Year'].tolist()[::6]
    fig1.update_xaxes(tickvals=tick_vals, tickangle=-30)
    st.plotly_chart(fig1, use_container_width=True)

    # chart 2: Savings Rate
    st.markdown("<div class='section-header' style='margin-top:16px'>Monthly Savings Rate</div>", unsafe_allow_html=True)
 
    bar_colors = ['#4caf7d' if v >= 0 else '#ff6b6b' for v in monthly['Savings_Rate']]
    fig2 = go.Figure(go.Bar(
        x=monthly['Month_Year'],
        y=monthly['Savings_Rate'],
        marker_color=bar_colors,
        name='Savings Rate'
    ))
    fig2.add_hline(y=0, line_color='#8b92b8', line_width=1, line_dash='dash')
    fig2.update_layout(
        **CHART_THEME,
        height=260,
        margin=dict(l=0, r=0, t=10, b=0),
        yaxis_ticksuffix='%',
        showlegend=False
    )
    fig2.update_xaxes(tickvals=tick_vals, tickangle=-30)
    st.plotly_chart(fig2, use_container_width=True)
 
    # Insight
    best_month  = monthly.loc[monthly['Savings_Rate'].idxmax(), 'Month_Year']
    worst_month = monthly.loc[monthly['Savings_Rate'].idxmin(), 'Month_Year']
    positive_months = (monthly['Savings_Rate'] > 0).sum()
    st.markdown(f"""
    <div class='insight-box'>
        <b>Best month:</b> {best_month} &nbsp;·&nbsp;
        <b>Worst month:</b> {worst_month} &nbsp;·&nbsp;
        <b>Cash-positive months:</b> {positive_months} out of {len(monthly)}
    </div>
    """, unsafe_allow_html=True)

# TAB 2: CATEGORIES
with tab2:
    if expense_df.empty:
        st.info("No expense data to display. Adjust your filters to see category breakdowns.")
    else:
        cat_totals = expense_df.groupby('Category')['Amount'].sum().sort_values(ascending=True).reset_index()
 
        col_a, col_b = st.columns([1, 1])
 
        with col_a:
            st.markdown("<div class='section-header'>Total Spending by Category</div>", unsafe_allow_html=True)
            fig3 = px.bar(
                cat_totals, x='Amount', y='Category',
                orientation='h',
                color='Amount',
                color_continuous_scale='Blues',
                labels={'Amount': 'Total ($)', 'Category': ''}
            )
            fig3.update_layout(
                **CHART_THEME,
                height=380,
                margin=dict(l=0, r=0, t=10, b=0),
                coloraxis_showscale=False,
                xaxis_tickprefix='$',
                xaxis_tickformat=',.0f'
            )
            st.plotly_chart(fig3, use_container_width=True)
 
        with col_b:
            st.markdown("<div class='section-header'>Expense Distribution</div>", unsafe_allow_html=True)
            fig4 = px.pie(
                cat_totals, values='Amount', names='Category',
                hole=0.45,
                color_discrete_sequence=px.colors.sequential.Blues_r
            )
            fig4.update_layout(
                **CHART_THEME,
                height=380,
                margin=dict(l=0, r=0, t=10, b=0),
                legend=dict(bgcolor='#1c1f2e')
            )
            fig4.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig4, use_container_width=True)
 
        # Top category callout
        top_cat = cat_totals.iloc[-1]
        st.markdown(f"""
        <div class='insight-box'>
            <b>{top_cat['Category']}</b> is the biggest expense category at
            <b>${top_cat['Amount']:,.0f}</b>
            ({top_cat['Amount'] / cat_totals['Amount'].sum() * 100:.1f}% of total spending)
        </div>
        """, unsafe_allow_html=True)

# TAB 3: YEAR-OVER-YEAR
with tab3:
    st.markdown("<div class='section-header'>Year-over-Year: Income, Expenses & Savings</div>", unsafe_allow_html=True)
 
    yearly_inc = income_df.groupby('Year')['Amount'].sum().reset_index().rename(columns={'Amount':'Income'})
    yearly_exp = expense_df.groupby('Year')['Amount'].sum().reset_index().rename(columns={'Amount':'Expense'})
    yearly = pd.merge(yearly_inc, yearly_exp, on='Year', how='outer').fillna(0)
    yearly['Savings'] = yearly['Income'] - yearly['Expense']
    yearly['Year'] = yearly['Year'].astype(str)
    yearly['Savings_Pos'] = yearly['Savings'].clip(lower=0)
    yearly['Savings_Neg'] = yearly['Savings'].clip(upper=0)
 
    fig5 = go.Figure()
    fig5.add_trace(go.Bar(name='Income',  x=yearly['Year'], y=yearly['Income'],      marker_color='#5c85ff', width=0.22))
    fig5.add_trace(go.Bar(name='Expense', x=yearly['Year'], y=yearly['Expense'],     marker_color="#ff4b4b", width=0.22))
    fig5.add_trace(go.Bar(name='Savings', x=yearly['Year'], y=yearly['Savings_Pos'], marker_color='#4caf7d', width=0.22, legendgroup='savings'))
    fig5.add_trace(go.Bar(name='Savings (deficit)', x=yearly['Year'], y=yearly['Savings_Neg'], marker_color="#ef9d4f", width=0.22, legendgroup='savings', showlegend=False))

    fig5.update_layout(
        **CHART_THEME,
        barmode='group',
        height=380,
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(bgcolor='#1c1f2e', bordercolor='#2e3250'),
        yaxis_tickprefix='$',
        yaxis_tickformat=',.0f'
    )
    st.plotly_chart(fig5, use_container_width=True)
 
    # YoY growth table
    if len(yearly) > 1:
        yearly['Income Growth']  = yearly['Income'].pct_change().mul(100).round(1)
        yearly['Expense Growth'] = yearly['Expense'].pct_change().mul(100).round(1)
        display_cols = ['Year', 'Income', 'Expense', 'Savings', 'Income Growth', 'Expense Growth']
        st.dataframe(
            yearly[display_cols].style
                .format({'Income': '${:,.0f}', 'Expense': '${:,.0f}', 'Savings': '${:,.0f}', 'Income Growth': '{:.1f}%', 'Expense Growth': '{:.1f}%'})
                .map(lambda v: 'color: #4caf7d' if isinstance(v, float) and v > 0  else ('color: #ff6b6b' if isinstance(v, float) and v < 0 else ''), subset=['Savings', 'Income Growth', 'Expense Growth']), use_container_width=True, hide_index=True
        )

# TAB 4: DAY OF WEEK
with tab4:
    st.markdown("<div class='section-header'>Average Spending by Day of Week</div>", unsafe_allow_html=True)
 
    if expense_df.empty:
        st.info("No expense data for the selected filters.")
    else:
        day_data = (
            expense_df.groupby('Day_of_Week')['Amount']
            .mean()
            .reindex(DAY_ORDER)
            .reset_index()
        )
 
        fig6 = px.bar(
            day_data, x='Day_of_Week', y='Amount',
            color='Amount',
            color_continuous_scale='Blues',
            labels={'Day_of_Week': '', 'Amount': 'Avg Spending ($)'}
        )
        fig6.update_layout(
            **CHART_THEME,
            height=360,
            margin=dict(l=0, r=0, t=10, b=0),
            coloraxis_showscale=False,
            yaxis_tickprefix='$',
            yaxis_tickformat=',.0f'
        )
        st.plotly_chart(fig6, use_container_width=True)
 
        highest_day = day_data.loc[day_data['Amount'].idxmax(), 'Day_of_Week']
        lowest_day  = day_data.loc[day_data['Amount'].idxmin(), 'Day_of_Week']
        st.markdown(f"""
        <div class='insight-box'>
            Highest avg spending: <b>{highest_day}</b> &nbsp;·&nbsp;
            Lowest avg spending: <b>{lowest_day}</b>
        </div>
        """, unsafe_allow_html=True)
