"""
app.py
------
Streamlit Interactive Dashboard for South African Matric Results Analytics.
Provides provincial exploration, school issue triage, quintile equity analysis,
and machine learning scenario simulation.
"""

import streamlit as st
import pandas as pd
import numpy as np
import os
import plotly.express as px
import plotly.graph_objects as go

from src.data_processing import load_all_provincial_data, KNOWN_DISTRICT_ALIASES
from src.metrics import compute_kpi_summary, get_provincial_trend, get_quintile_summary, filter_and_sort_issues
from src.visualizations import (
    plot_provincial_trends, plot_quintile_distribution,
    plot_progression_vs_achievement, plot_issue_breakdown,
    plot_feature_importances, PROVINCE_COLORS
)
from src.models import MatricPassPredictor

# Page Configuration
st.set_page_config(
    page_title="South African Matric Results Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 16px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .metric-val {
        font-size: 26px;
        font-weight: 700;
        color: #1E3A8A;
    }
    .metric-label {
        font-size: 13px;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 8px 16px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def get_data():
    """Cached data loading and processing."""
    if not os.path.exists('Cleaned_Matric_Data_2024.csv'):
        return load_all_provincial_data('.')
    return pd.read_csv('Cleaned_Matric_Data_2024.csv')

@st.cache_resource
def get_trained_model(model_type='rf'):
    """Cached ML model training."""
    df = get_data()
    predictor = MatricPassPredictor(model_type=model_type)
    predictor.train(df)
    return predictor

# Load Data
df = get_data()

# Sidebar Controls
st.sidebar.title("🎓 Matric Analytics")
st.sidebar.caption("South African National Senior Certificate (NSC) Data Intelligence")
st.sidebar.markdown("---")

# Province filter
provinces = ['All'] + sorted(df['Province'].unique().tolist())
selected_province = st.sidebar.selectbox("📍 Select Province", provinces)

# District filter (dynamic)
if selected_province == 'All':
    districts = ['All'] + sorted(df['District'].unique().tolist())
else:
    districts = ['All'] + sorted(df[df['Province'] == selected_province]['District'].unique().tolist())
selected_district = st.sidebar.selectbox("🏛️ Select District", districts)

# Year filter
years = [2024, 2023, 2022, 'All']
selected_year = st.sidebar.selectbox("📅 Examination Year", years, index=0)

# Quintile filter
quintiles = ['All', '1', '2', '3', '4', '5']
selected_quintile = st.sidebar.selectbox("🏷️ School Quintile (1 = Poor, 5 = Wealthy)", quintiles)

# Issue type filter
issue_options = [
    'All',
    'Has Any Issue',
    'Underperforming Pass Rate (<65%)',
    'High Progression Strain (>=10%)',
    'Sharp Pass Rate Decline (>=5% drop)',
    'Healthy Performance'
]
selected_issue = st.sidebar.selectbox("⚠️ Issue Triage Filter", issue_options)

# School Name Search
search_term = st.sidebar.text_input("🔍 Search School / EMIS", "").strip().lower()

st.sidebar.markdown("---")
st.sidebar.info("💡 **DBE NSC Analytics**: Integrates data from Eastern Cape, Free State, Gauteng, Western Cape, and KwaZulu-Natal across 2022–2024.")

# Filter Data according to sidebar
filtered_df = filter_and_sort_issues(
    df,
    province=selected_province,
    district=selected_district,
    quintile=selected_quintile,
    issue_type=selected_issue,
    year=None if selected_year == 'All' else selected_year,
    sort_by='Achieved %',
    ascending=True
)

if search_term:
    filtered_df = filtered_df[
        filtered_df['Centre Name'].str.lower().str.contains(search_term, na=False) |
        filtered_df['EMIS No'].astype(str).str.contains(search_term, na=False)
    ]

# Header Title
st.title("🇿🇦 South African Matric Results & District Analytics")
st.markdown("A unified educational data intelligence and machine learning platform tracking multi-year provincial performance, school-level equity, and operational triage.")

# KPI Scorecards
kpi_data = compute_kpi_summary(df if selected_province == 'All' else df[df['Province'] == selected_province], 
                               year=None if selected_year == 'All' else selected_year)

col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Total Candidates</div>
        <div class="metric-val">{kpi_data['total_wrote']:,}</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Overall Pass Rate</div>
        <div class="metric-val">{kpi_data['overall_pass_rate']}%</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Progressed Learners</div>
        <div class="metric-val">{kpi_data['total_progressed']:,}</div>
    </div>
    """, unsafe_allow_html=True)
with col4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Progression Strain</div>
        <div class="metric-val">{kpi_data['overall_progression_rate']}%</div>
    </div>
    """, unsafe_allow_html=True)
with col5:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Top Province</div>
        <div class="metric-val">{kpi_data['top_province']}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Main Application Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 National & Provincial Overview",
    "🚨 School Issues & Triage",
    "⚖️ Quintile Equity Analytics",
    "🤖 Predictive ML Simulator",
    "🔍 OCR & Data Pipeline"
])

# ----------------- TAB 1: OVERVIEW -----------------
with tab1:
    st.subheader("Provincial Trajectory & Multi-Year Trends")
    c1, c2 = st.columns([3, 2])
    
    with c1:
        st.plotly_chart(plot_provincial_trends(df), use_container_width=True)
        
    with c2:
        st.write("#### 🏆 Provincial Rankings")
        prov_summary = (
            df.groupby('Province')
            .agg(
                Total_Wrote=('Total Wrote', 'sum'),
                Total_Achieved=('Total Achieved', 'sum'),
                Avg_Quintile=('Quintile', 'mean')
            )
            .reset_index()
        )
        prov_summary['Pass_Rate_Pct'] = ((prov_summary['Total_Achieved'] / prov_summary['Total_Wrote']) * 100).round(2)
        prov_summary = prov_summary.sort_values(by='Pass_Rate_Pct', ascending=False)
        
        st.dataframe(
            prov_summary[['Province', 'Pass_Rate_Pct', 'Total_Wrote', 'Total_Achieved']].style.format({
                'Pass_Rate_Pct': '{:.2f}%',
                'Total_Wrote': '{:,}',
                'Total_Achieved': '{:,}'
            }),
            use_container_width=True
        )
        
        st.info("📌 **Key Takeaway**: Free State and Gauteng maintain top pass percentages, while Eastern Cape and KwaZulu-Natal demonstrate substantial growth and resilience across the 2022–2024 examination cycles.")

# ----------------- TAB 2: ISSUES & TRIAGE -----------------
with tab2:
    st.subheader("School-Level Issue Detection & Intervention Triage")
    st.markdown("Identifies schools experiencing critical pass rate distress (<65%), excessive progression strains (>=10%), or multi-year declines.")
    
    col_a, col_b = st.columns([1, 2])
    with col_a:
        st.plotly_chart(plot_issue_breakdown(df, year=2024 if selected_year == 'All' else selected_year), use_container_width=True)
        
    with col_b:
        st.write(f"#### Filtered Schools ({len(filtered_df)} matches)")
        
        # Display styled table
        display_cols = ['Province', 'District', 'Centre Name', 'Quintile', 'Year', 'Total Wrote', 'No Progressed', 'Achieved %', 'Issue_Flag']
        st.dataframe(
            filtered_df[display_cols].style.map(
                lambda val: 'background-color: #FEE2E2; color: #991B1B;' if 'Underperforming' in str(val) else (
                    'background-color: #FEF3C7; color: #92400E;' if 'Strain' in str(val) or 'Decline' in str(val) else ''
                ),
                subset=['Issue_Flag']
            ),
            height=380,
            use_container_width=True
        )
        
        # CSV Export
        csv_data = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Filtered Data as CSV",
            data=csv_data,
            file_name="filtered_matric_results.csv",
            mime="text/csv"
        )

# ----------------- TAB 3: QUINTILE EQUITY -----------------
with tab3:
    st.subheader("Socio-Economic Quintile Disparities")
    st.markdown("South African schools are categorized into **Quintiles 1 to 5** based on the poverty level of the surrounding community. Quintiles 1–3 are fee-free schools, while Quintiles 4–5 are fee-charging.")
    
    col_q1, col_q2 = st.columns(2)
    with col_q1:
        st.plotly_chart(plot_quintile_distribution(df, year=2024 if selected_year == 'All' else selected_year), use_container_width=True)
    with col_q2:
        st.plotly_chart(plot_progression_vs_achievement(df, year=2024 if selected_year == 'All' else selected_year), use_container_width=True)
        
    st.write("#### 📋 Quintile Statistical Breakdown")
    q_summary = get_quintile_summary(df)
    st.dataframe(q_summary.style.format({
        'Total_Wrote': '{:,}',
        'Total_Achieved': '{:,}',
        'Avg_Pass_Rate': '{:.2f}%',
        'Median_Pass_Rate': '{:.2f}%',
        'Weighted_Pass_Rate': '{:.2f}%'
    }), use_container_width=True)

# ----------------- TAB 4: PREDICTIVE ML -----------------
with tab4:
    st.subheader("Machine Learning Pass-Rate Predictor & What-If Simulator")
    st.markdown("Uses `scikit-learn` models to learn non-linear relationships between quintile, cohort size, progressed learners, and historical performance.")
    
    col_m1, col_m2 = st.columns([1, 2])
    with col_m1:
        st.write("#### ⚙️ Model Setup")
        m_choice = st.selectbox("Select ML Regressor", [
            ("rf", "Random Forest Regressor"),
            ("gb", "Gradient Boosting Regressor")
        ], format_func=lambda x: x[1])
        
        predictor = get_trained_model(m_choice[0])
        st.success(f"**Model**: {m_choice[1]}")
        st.metric("Model R² Score", f"{predictor.metrics['r2']:.3f}")
        st.metric("Mean Absolute Error (MAE)", f"{predictor.metrics['mae']:.2f}%")
        st.metric("Root Mean Squared Error (RMSE)", f"{predictor.metrics['rmse']:.2f}%")
        
    with col_m2:
        if predictor.feature_importances:
            st.plotly_chart(plot_feature_importances(predictor.feature_importances), use_container_width=True)

    st.markdown("---")
    st.write("#### 🔮 Interactive School What-If Simulator")
    st.caption("Adjust hypothetical school inputs below to predict expected Matric pass rate:")
    
    s_col1, s_col2, s_col3, s_col4, s_col5 = st.columns(5)
    with s_col1:
        sim_prov = st.selectbox("Province", ['Eastern Cape', 'Free State', 'Gauteng', 'Western Cape', 'KwaZulu-Natal'])
    with s_col2:
        sim_q = st.slider("Quintile", 1, 5, 3)
    with s_col3:
        sim_wrote = st.slider("Total Candidates Wrote", 50, 400, 160)
    with s_col4:
        sim_prog = st.slider("No. Progressed Learners", 0, 50, 12)
    with s_col5:
        sim_lag = st.slider("Prior Year Pass Rate (%)", 40.0, 100.0, 78.5, step=0.5)
        
    sim_result = predictor.predict_school(
        quintile=sim_q,
        total_wrote=sim_wrote,
        no_progressed=sim_prog,
        lag_pass_rate=sim_lag,
        province=sim_prov
    )
    
    res_c1, res_c2, res_c3 = st.columns(3)
    with res_c1:
        st.metric("Predicted Pass Rate", f"{sim_result['predicted_pass_rate']}%")
    with res_c2:
        st.metric("Estimated 95% Confidence Band", f"[{sim_result['confidence_interval'][0]}% — {sim_result['confidence_interval'][1]}%]")
    with res_c3:
        st.metric("Progression Strain Ratio", f"{sim_result['progression_rate_pct']}%")

# ----------------- TAB 5: OCR & PIPELINE -----------------
with tab5:
    st.subheader("Data Engineering, OCR Repair & Schema Normalization")
    st.markdown("""
    Scanned Department of Basic Education PDF/OCR records frequently contain corrupted, multi-line vertical strings.
    The automated pipeline normalizes disparate structures into a clean schema.
    """)
    
    st.write("#### 🔧 Repaired OCR Artifacts Sample")
    ocr_examples = [
        {"Raw OCR Scanned String": "TSAE\\nOZN\\nDERFLA", "Cleaned District": "ALFRED NZO EAST", "Province": "Eastern Cape"},
        {"Raw OCR Scanned String": "HTUOS\\nENAWHTS", "Cleaned District": "TSHWANE SOUTH", "Province": "Gauteng"},
        {"Raw OCR Scanned String": "LARTNEC\\nORTEM", "Cleaned District": "METRO CENTRAL", "Province": "Western Cape"},
        {"Raw OCR Scanned String": "IZALMU", "Cleaned District": "UMLAZI", "Province": "KwaZulu-Natal"}
    ]
    st.table(pd.DataFrame(ocr_examples))
    
    schema_df = pd.DataFrame({
        'Column Name': df.columns,
        'Data Type': [str(t) for t in df.dtypes],
        'Sample Value': [str(df[col].iloc[0]) for col in df.columns]
    })
    st.dataframe(schema_df, use_container_width=True)
