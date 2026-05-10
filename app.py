import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import os

st.set_page_config(
    page_title="Customer Segmentation & CLV",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .metric-card { background:#f0f9ff; border-radius:10px; padding:16px 20px; border-left:4px solid #0284c7; }
    .metric-card.green { background:#f0fdf4; border-left-color:#16a34a; }
    .metric-card.purple { background:#faf5ff; border-left-color:#7c3aed; }
    .metric-card.amber { background:#fffbeb; border-left-color:#d97706; }
    .metric-card.red { background:#fff1f2; border-left-color:#e11d48; }
    .metric-value { font-size:26px; font-weight:700; color:#111827; }
    .metric-label { font-size:12px; color:#6b7280; margin-top:3px; }
    .section-header { font-size:14px; font-weight:600; color:#111827; margin-bottom:8px; padding-bottom:5px; border-bottom:1px solid #e5e7eb; }
    .seg-pill { display:inline-block; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; margin:2px; }
    div[data-testid="stSidebar"] { background:#f8faff; }
</style>
""", unsafe_allow_html=True)

SEG_COLORS = {
    'Champions': '#16a34a', 'Loyal': '#2563eb', 'Potential Loyal': '#7c3aed',
    'New Customers': '#0891b2', 'Promising': '#0d9488',
    'At Risk': '#d97706', 'Cant Lose Them': '#ea580c',
    'Hibernating': '#9ca3af', 'Lost': '#e11d48'
}

SEG_DESCRIPTIONS = {
    'Champions': 'Bought recently, buy often, spend the most',
    'Loyal': 'Buy regularly, responsive to promotions',
    'Potential Loyal': 'Recent customers with average frequency',
    'New Customers': 'Bought most recently, but not often',
    'Promising': 'Recent shoppers, but not yet frequent',
    'At Risk': 'Used to be frequent, havent purchased recently',
    'Cant Lose Them': 'Made biggest purchases, but havent returned',
    'Hibernating': 'Last purchased long ago, low spend',
    'Lost': 'Lowest recency, frequency, and monetary scores',
}


@st.cache_data
def load_data():
    if not os.path.exists('data/customers.csv'):
        st.error("Run `python generate_data.py` first.")
        st.stop()
    customers = pd.read_csv('data/customers.csv')
    transactions = pd.read_csv('data/transactions.csv', parse_dates=['TXN_DATE'])
    cohorts = pd.read_csv('data/cohorts.csv')
    return customers, transactions, cohorts


customers, transactions, cohorts = load_data()

with st.expander("👋 Welcome — How to use this dashboard", expanded=False):
    st.markdown("""
    This dashboard applies **RFM (Recency, Frequency, Monetary) analysis** to segment 50,000+ customers
    into behavioral groups — the same methodology used by Amazon, Shopify, Salesforce, and every major
    retail and SaaS analytics team.

    **What is RFM?**
    - **Recency** — How recently did the customer buy? (lower = better)
    - **Frequency** — How often do they buy?
    - **Monetary** — How much do they spend in total?
    Each customer gets a score of 1–5 on each dimension, then gets assigned to a segment.

    **Start here:**
    - **Overview** — See the size and revenue of each segment at a glance
    - **RFM Analysis** — The 3D scatter is the money chart — Champions cluster top-right, Lost cluster bottom-left
    - **Customer Segments** — Deep dive each segment — who they are, what they spend, which channel they prefer
    - **Cohort Retention** — The heatmap shows how quickly customers stop buying after their first purchase
    - **CLV Explorer** — Which customers are worth the most over their lifetime?

    **Try these:**
    - In RFM Analysis, switch the bubble chart axes to see Recency vs Monetary — At Risk customers have high monetary but low recency
    - In Cohort Retention, look at Month 1 vs Month 6 — the drop-off tells you where to focus re-engagement campaigns
    - In Customer Segments, filter to **Champions** — check their preferred category and channel
    - In CLV Explorer, sort by predicted CLV descending — these are your VIP customers

    **Stack:** Python · Pandas · Plotly · Streamlit
    &nbsp;|&nbsp; **Built by** [Sanket Patil](https://linkedin.com/in/sanketpatil)
    &nbsp;|&nbsp; [GitHub](https://github.com/sankett2911/customer-segmentation)
    """)

with st.sidebar:
    st.markdown("## 👥 Customer Segmentation")
    st.markdown("*RFM Analysis · CLV · Cohort Retention*")
    st.markdown("---")

    segs = ["All Segments"] + sorted(customers['SEGMENT'].unique())
    sel_seg = st.selectbox("Segment", segs)

    regions = ["All Regions"] + sorted(customers['REGION'].unique())
    sel_region = st.selectbox("Region", regions)

    channels = ["All Channels"] + sorted(customers['CHANNEL'].unique())
    sel_channel = st.selectbox("Acquisition Channel", channels)

    age_groups = ["All Ages"] + sorted(customers['AGE_GROUP'].unique())
    sel_age = st.selectbox("Age Group", age_groups)

    st.markdown("---")
    st.caption("Built by Sanket Patil")
    st.markdown("[GitHub](https://github.com/sankett2911) | [LinkedIn](https://linkedin.com/in/sanketpatil)")


def filter_customers(df):
    f = df.copy()
    if sel_seg != "All Segments": f = f[f['SEGMENT'] == sel_seg]
    if sel_region != "All Regions": f = f[f['REGION'] == sel_region]
    if sel_channel != "All Channels": f = f[f['CHANNEL'] == sel_channel]
    if sel_age != "All Ages": f = f[f['AGE_GROUP'] == sel_age]
    return f


filt_cust = filter_customers(customers)
filt_txn = transactions[transactions['CUSTOMER_ID'].isin(filt_cust['CUSTOMER_ID'])]

total_custs = len(filt_cust)
total_rev = filt_cust['MONETARY'].sum()
avg_clv = filt_cust['CLV_PREDICTED'].mean()
avg_aov = filt_cust['AVG_ORDER_VALUE'].mean()
loyalty_pct = filt_cust['LOYALTY_MEMBER'].mean() * 100

st.title("Customer Segmentation & CLV Analytics")
st.markdown(f"**{total_custs:,} customers** | " +
            (f"**{sel_seg}**" if sel_seg != "All Segments" else "All Segments") +
            f" | {sel_region if sel_region != 'All Regions' else 'All Regions'}")

c1,c2,c3,c4,c5 = st.columns(5)
with c1:
    st.markdown(f'<div class="metric-card"><div class="metric-value">{total_custs:,}</div><div class="metric-label">Total Customers</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="metric-card green"><div class="metric-value">${total_rev/1e6:.1f}M</div><div class="metric-label">Total Revenue</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="metric-card purple"><div class="metric-value">${avg_clv:,.0f}</div><div class="metric-label">Avg Predicted CLV</div></div>', unsafe_allow_html=True)
with c4:
    st.markdown(f'<div class="metric-card amber"><div class="metric-value">${avg_aov:.0f}</div><div class="metric-label">Avg Order Value</div></div>', unsafe_allow_html=True)
with c5:
    st.markdown(f'<div class="metric-card red"><div class="metric-value">{loyalty_pct:.0f}%</div><div class="metric-label">Loyalty Members</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview", "📐 RFM Analysis", "👤 Customer Segments",
    "🔁 Cohort Retention", "💎 CLV Explorer"
])


with tab1:
    r1c1, r1c2 = st.columns(2)

    with r1c1:
        st.markdown('<div class="section-header">Customers by Segment</div>', unsafe_allow_html=True)
        seg_counts = filt_cust['SEGMENT'].value_counts().reset_index()
        seg_counts.columns = ['Segment', 'Count']
        fig = px.bar(seg_counts.sort_values('Count'),
                     x='Count', y='Segment', orientation='h',
                     color='Segment', color_discrete_map=SEG_COLORS,
                     labels={'Count':'Customers','Segment':''})
        fig.update_layout(height=320, margin=dict(t=10,b=10,l=10,r=10),
                          plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                          showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with r1c2:
        st.markdown('<div class="section-header">Revenue by Segment</div>', unsafe_allow_html=True)
        seg_rev = filt_cust.groupby('SEGMENT')['MONETARY'].sum().reset_index()
        fig2 = px.pie(seg_rev, values='MONETARY', names='SEGMENT',
                      color='SEGMENT', color_discrete_map=SEG_COLORS)
        fig2.update_layout(height=320, margin=dict(t=10,b=10,l=10,r=10),
                           paper_bgcolor='rgba(0,0,0,0)')
        fig2.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig2, use_container_width=True)

    r2c1, r2c2 = st.columns(2)

    with r2c1:
        st.markdown('<div class="section-header">Customer Acquisition by Month</div>', unsafe_allow_html=True)
        acq = filt_cust.groupby('ACQUISITION_MONTH').size().reset_index(name='count')
        acq = acq.sort_values('ACQUISITION_MONTH')
        fig3 = go.Figure(go.Scatter(x=acq['ACQUISITION_MONTH'], y=acq['count'],
                                     mode='lines+markers', fill='tozeroy',
                                     line=dict(color='#0284c7', width=2.5),
                                     fillcolor='rgba(2,132,199,0.08)'))
        fig3.update_layout(height=280, margin=dict(t=10,b=10,l=10,r=10),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           yaxis_title='New Customers')
        st.plotly_chart(fig3, use_container_width=True)

    with r2c2:
        st.markdown('<div class="section-header">Acquisition Channel Mix</div>', unsafe_allow_html=True)
        ch_counts = filt_cust.groupby(['CHANNEL','SEGMENT']).size().reset_index(name='count')
        ch_top = filt_cust['CHANNEL'].value_counts().reset_index()
        fig4 = px.bar(ch_top, x='CHANNEL', y='count',
                      color='CHANNEL',
                      color_discrete_sequence=['#0284c7','#16a34a','#7c3aed','#d97706'],
                      labels={'count':'Customers','CHANNEL':'Channel'})
        fig4.update_layout(height=280, margin=dict(t=10,b=10,l=10,r=10),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           showlegend=False)
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown('<div class="section-header">Segment Overview Table</div>', unsafe_allow_html=True)
    seg_table = filt_cust.groupby('SEGMENT').agg(
        Customers=('CUSTOMER_ID','count'),
        Avg_Recency=('RECENCY_DAYS','mean'),
        Avg_Frequency=('FREQUENCY','mean'),
        Avg_Monetary=('MONETARY','mean'),
        Avg_CLV=('CLV_PREDICTED','mean'),
        Loyalty_Pct=('LOYALTY_MEMBER','mean'),
    ).round(1).reset_index()
    seg_table['Avg_Recency'] = seg_table['Avg_Recency'].astype(int).astype(str) + 'd'
    seg_table['Avg_Monetary'] = seg_table['Avg_Monetary'].apply(lambda x: f'${x:,.0f}')
    seg_table['Avg_CLV'] = seg_table['Avg_CLV'].apply(lambda x: f'${x:,.0f}')
    seg_table['Loyalty_Pct'] = (seg_table['Loyalty_Pct']*100).round(0).astype(int).astype(str) + '%'
    seg_table.columns = ['Segment','Customers','Avg Recency','Avg Frequency','Avg Spend','Avg CLV','Loyalty %']
    st.dataframe(seg_table, use_container_width=True, hide_index=True)


with tab2:
    st.markdown('<div class="section-header">RFM Score Distribution</div>', unsafe_allow_html=True)

    r1c1, r1c2, r1c3 = st.columns(3)

    with r1c1:
        fig5 = px.histogram(filt_cust, x='R_SCORE', color='SEGMENT',
                            color_discrete_map=SEG_COLORS, nbins=5,
                            labels={'R_SCORE':'Recency Score (5=best)','count':'Customers'},
                            title='Recency Score Distribution')
        fig5.update_layout(height=260, margin=dict(t=30,b=10,l=10,r=10),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           showlegend=False)
        st.plotly_chart(fig5, use_container_width=True)

    with r1c2:
        fig6 = px.histogram(filt_cust, x='F_SCORE', color='SEGMENT',
                            color_discrete_map=SEG_COLORS, nbins=5,
                            labels={'F_SCORE':'Frequency Score (5=best)'},
                            title='Frequency Score Distribution')
        fig6.update_layout(height=260, margin=dict(t=30,b=10,l=10,r=10),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           showlegend=False)
        st.plotly_chart(fig6, use_container_width=True)

    with r1c3:
        fig7 = px.histogram(filt_cust, x='M_SCORE', color='SEGMENT',
                            color_discrete_map=SEG_COLORS, nbins=5,
                            labels={'M_SCORE':'Monetary Score (5=best)'},
                            title='Monetary Score Distribution')
        fig7.update_layout(height=260, margin=dict(t=30,b=10,l=10,r=10),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           showlegend=False)
        st.plotly_chart(fig7, use_container_width=True)

    st.markdown('<div class="section-header">RFM Bubble Chart — Recency vs Frequency (size = Monetary)</div>', unsafe_allow_html=True)
    x_axis = st.selectbox("X Axis", ['RECENCY_DAYS','FREQUENCY','MONETARY'], index=0,
                          format_func=lambda x: {'RECENCY_DAYS':'Recency (days)','FREQUENCY':'Frequency','MONETARY':'Monetary ($)'}[x])
    y_axis = st.selectbox("Y Axis", ['FREQUENCY','MONETARY','RECENCY_DAYS'], index=0,
                          format_func=lambda x: {'RECENCY_DAYS':'Recency (days)','FREQUENCY':'Frequency','MONETARY':'Monetary ($)'}[x])
    sample = filt_cust.sample(min(2000, len(filt_cust)), random_state=42)
    fig8 = px.scatter(sample, x=x_axis, y=y_axis,
                      color='SEGMENT', color_discrete_map=SEG_COLORS,
                      size='MONETARY', size_max=16, opacity=0.55,
                      hover_data=['CUSTOMER_ID','RECENCY_DAYS','FREQUENCY','MONETARY'],
                      labels={x_axis: x_axis.replace('_',' ').title(),
                              y_axis: y_axis.replace('_',' ').title()})
    fig8.update_layout(height=420, margin=dict(t=10,b=10,l=10,r=10),
                       plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig8, use_container_width=True)

    st.markdown('<div class="section-header">RFM Heatmap — Avg Monetary by R & F Score</div>', unsafe_allow_html=True)
    rfm_heat = filt_cust.groupby(['R_SCORE','F_SCORE'])['MONETARY'].mean().reset_index()
    rfm_pivot = rfm_heat.pivot(index='R_SCORE', columns='F_SCORE', values='MONETARY')
    fig9 = px.imshow(rfm_pivot, color_continuous_scale='Blues', aspect='auto',
                     labels={'color':'Avg Monetary ($)','x':'Frequency Score','y':'Recency Score'})
    fig9.update_layout(height=280, margin=dict(t=10,b=10,l=10,r=10),
                       paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig9, use_container_width=True)


with tab3:
    sel_seg_detail = st.selectbox("Select segment to analyze", sorted(customers['SEGMENT'].unique()),
                                   format_func=lambda x: f"{x} — {SEG_DESCRIPTIONS.get(x,'')}")
    seg_data = filt_cust[filt_cust['SEGMENT'] == sel_seg_detail]
    seg_txn = filt_txn[filt_txn['SEGMENT'] == sel_seg_detail]

    st.markdown(f"### {sel_seg_detail}")
    st.markdown(f"*{SEG_DESCRIPTIONS.get(sel_seg_detail, '')}*")

    m1,m2,m3,m4 = st.columns(4)
    with m1: st.metric("Customers", f"{len(seg_data):,}")
    with m2: st.metric("Avg Spend", f"${seg_data['MONETARY'].mean():,.0f}")
    with m3: st.metric("Avg Frequency", f"{seg_data['FREQUENCY'].mean():.1f}x")
    with m4: st.metric("Avg Recency", f"{seg_data['RECENCY_DAYS'].mean():.0f} days")

    r1c1, r1c2 = st.columns(2)

    with r1c1:
        st.markdown('<div class="section-header">Age Group Breakdown</div>', unsafe_allow_html=True)
        age_breakdown = seg_data['AGE_GROUP'].value_counts().reset_index()
        fig10 = px.bar(age_breakdown, x='AGE_GROUP', y='count',
                       color='AGE_GROUP',
                       color_discrete_sequence=px.colors.qualitative.Set2,
                       labels={'count':'Customers','AGE_GROUP':'Age Group'})
        fig10.update_layout(height=260, margin=dict(t=10,b=10,l=10,r=10),
                            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                            showlegend=False)
        st.plotly_chart(fig10, use_container_width=True)

    with r1c2:
        st.markdown('<div class="section-header">Preferred Category</div>', unsafe_allow_html=True)
        cat_pref = seg_data['PREFERRED_CATEGORY'].value_counts().reset_index()
        fig11 = px.pie(cat_pref, values='count', names='PREFERRED_CATEGORY',
                       color_discrete_sequence=px.colors.qualitative.Set2)
        fig11.update_layout(height=260, margin=dict(t=10,b=10,l=10,r=10),
                            paper_bgcolor='rgba(0,0,0,0)')
        fig11.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig11, use_container_width=True)

    r2c1, r2c2 = st.columns(2)

    with r2c1:
        st.markdown('<div class="section-header">Channel Preference</div>', unsafe_allow_html=True)
        ch_pref = seg_data['CHANNEL'].value_counts().reset_index()
        fig12 = px.bar(ch_pref, x='CHANNEL', y='count',
                       color='CHANNEL',
                       color_discrete_sequence=['#0284c7','#16a34a','#7c3aed','#d97706'],
                       labels={'count':'Customers','CHANNEL':'Channel'})
        fig12.update_layout(height=240, margin=dict(t=10,b=10,l=10,r=10),
                            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                            showlegend=False)
        st.plotly_chart(fig12, use_container_width=True)

    with r2c2:
        st.markdown('<div class="section-header">Spend Distribution</div>', unsafe_allow_html=True)
        fig13 = px.histogram(seg_data, x='MONETARY', nbins=40,
                             color_discrete_sequence=[SEG_COLORS.get(sel_seg_detail,'#0284c7')],
                             labels={'MONETARY':'Total Spend ($)'})
        fig13.update_layout(height=240, margin=dict(t=10,b=10,l=10,r=10),
                            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                            yaxis_title='Customers')
        st.plotly_chart(fig13, use_container_width=True)

    if not seg_txn.empty:
        st.markdown('<div class="section-header">Transaction Volume Over Time</div>', unsafe_allow_html=True)
        txn_monthly = seg_txn.groupby('TXN_MONTH').agg(
            txns=('TXN_ID','count'), revenue=('AMOUNT','sum')
        ).reset_index().sort_values('TXN_MONTH')
        fig14 = go.Figure()
        fig14.add_trace(go.Bar(x=txn_monthly['TXN_MONTH'], y=txn_monthly['txns'],
                                name='Transactions', marker_color=SEG_COLORS.get(sel_seg_detail,'#0284c7'),
                                opacity=0.8))
        fig14.update_layout(height=260, margin=dict(t=10,b=10,l=10,r=10),
                            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                            yaxis_title='Transactions')
        st.plotly_chart(fig14, use_container_width=True)


with tab4:
    st.markdown('<div class="section-header">Cohort Retention Heatmap</div>', unsafe_allow_html=True)
    st.markdown("Each row is a cohort (customers acquired that month). Each column is months since acquisition. The value shows % still active.")

    cohort_filt = cohorts[cohorts['MONTH_NUMBER'] <= 18].copy()
    pivot = cohort_filt.pivot_table(
        index='COHORT', columns='MONTH_NUMBER', values='RETENTION_RATE', aggfunc='mean'
    )
    pivot = pivot.iloc[:, :13]

    fig15 = px.imshow(
        pivot,
        color_continuous_scale=['#fef2f2','#fee2e2','#fecaca','#fca5a5','#f87171',
                                 '#ef4444','#dc2626','#b91c1c','#991b1b','#7f1d1d'],
        aspect='auto',
        labels={'color':'Retention %', 'x':'Month Number', 'y':'Cohort'},
        text_auto='.0f'
    )
    fig15.update_layout(height=520, margin=dict(t=10,b=10,l=10,r=10),
                        paper_bgcolor='rgba(0,0,0,0)')
    fig15.update_traces(textfont_size=9)
    st.plotly_chart(fig15, use_container_width=True)

    r1c1, r1c2 = st.columns(2)

    with r1c1:
        st.markdown('<div class="section-header">Avg Retention Curve</div>', unsafe_allow_html=True)
        avg_ret = cohort_filt.groupby('MONTH_NUMBER')['RETENTION_RATE'].mean().reset_index()
        fig16 = go.Figure(go.Scatter(
            x=avg_ret['MONTH_NUMBER'], y=avg_ret['RETENTION_RATE'],
            mode='lines+markers', fill='tozeroy',
            line=dict(color='#e11d48', width=2.5),
            fillcolor='rgba(225,29,72,0.08)'
        ))
        fig16.update_layout(height=280, margin=dict(t=10,b=10,l=10,r=10),
                            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                            xaxis_title='Month Since Acquisition',
                            yaxis_title='Avg Retention Rate (%)')
        st.plotly_chart(fig16, use_container_width=True)

    with r1c2:
        st.markdown('<div class="section-header">Cohort Revenue Over Time</div>', unsafe_allow_html=True)
        rev_cohort = cohort_filt[cohort_filt['COHORT'].isin(
            cohort_filt.groupby('COHORT')['COHORT_SIZE'].first().nlargest(6).index
        )]
        fig17 = px.line(rev_cohort, x='MONTH_NUMBER', y='REVENUE',
                        color='COHORT', markers=True,
                        labels={'REVENUE':'Revenue ($)','MONTH_NUMBER':'Month Since Acquisition'})
        fig17.update_layout(height=280, margin=dict(t=10,b=10,l=10,r=10),
                            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig17, use_container_width=True)


with tab5:
    st.markdown('<div class="section-header">Customer Lifetime Value Explorer</div>', unsafe_allow_html=True)

    r1c1, r1c2 = st.columns(2)

    with r1c1:
        st.markdown('<div class="section-header">CLV Distribution by Segment</div>', unsafe_allow_html=True)
        fig18 = px.box(filt_cust, x='SEGMENT', y='CLV_PREDICTED',
                       color='SEGMENT', color_discrete_map=SEG_COLORS,
                       labels={'CLV_PREDICTED':'Predicted CLV ($)','SEGMENT':'Segment'})
        fig18.update_layout(height=320, margin=dict(t=10,b=10,l=10,r=10),
                            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                            showlegend=False, xaxis_tickangle=-30)
        st.plotly_chart(fig18, use_container_width=True)

    with r1c2:
        st.markdown('<div class="section-header">CLV vs Frequency by Segment</div>', unsafe_allow_html=True)
        sample_clv = filt_cust.sample(min(1500, len(filt_cust)), random_state=10)
        fig19 = px.scatter(sample_clv, x='FREQUENCY', y='CLV_PREDICTED',
                           color='SEGMENT', color_discrete_map=SEG_COLORS,
                           opacity=0.6, size='MONETARY', size_max=12,
                           labels={'FREQUENCY':'Purchase Frequency','CLV_PREDICTED':'Predicted CLV ($)'})
        fig19.update_layout(height=320, margin=dict(t=10,b=10,l=10,r=10),
                            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig19, use_container_width=True)

    st.markdown('<div class="section-header">High-Value Customer List</div>', unsafe_allow_html=True)
    top_n_clv = st.slider("Show top N customers by CLV", 10, 100, 25, step=5)
    top_custs = filt_cust.nlargest(top_n_clv, 'CLV_PREDICTED')[
        ['CUSTOMER_ID','SEGMENT','REGION','AGE_GROUP','CHANNEL','PREFERRED_CATEGORY',
         'RECENCY_DAYS','FREQUENCY','MONETARY','CLV_PREDICTED','LOYALTY_MEMBER']
    ].copy()
    top_custs['MONETARY'] = top_custs['MONETARY'].apply(lambda x: f"${x:,.0f}")
    top_custs['CLV_PREDICTED'] = top_custs['CLV_PREDICTED'].apply(lambda x: f"${x:,.0f}")
    top_custs['LOYALTY_MEMBER'] = top_custs['LOYALTY_MEMBER'].apply(lambda x: '✓' if x else '')
    top_custs.columns = ['Customer ID','Segment','Region','Age','Channel','Top Category',
                          'Recency (d)','Frequency','Total Spend','Predicted CLV','Loyalty']
    st.dataframe(top_custs, use_container_width=True, height=400, hide_index=True)

    st.markdown('<div class="section-header">CLV by Region & Age Group</div>', unsafe_allow_html=True)
    clv_region_age = filt_cust.groupby(['REGION','AGE_GROUP'])['CLV_PREDICTED'].mean().reset_index()
    fig20 = px.bar(clv_region_age, x='REGION', y='CLV_PREDICTED', color='AGE_GROUP',
                   barmode='group',
                   color_discrete_sequence=px.colors.qualitative.Set2,
                   labels={'CLV_PREDICTED':'Avg Predicted CLV ($)','REGION':'Region','AGE_GROUP':'Age Group'})
    fig20.update_layout(height=300, margin=dict(t=10,b=10,l=10,r=10),
                        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig20, use_container_width=True)
