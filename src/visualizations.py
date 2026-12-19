"""
visualizations.py
-----------------
Interactive Plotly visual components for Streamlit dashboard
and Jupyter notebook analytics.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

COLOR_PALETTE = {
    'primary': '#1E3A8A',     # Deep Blue
    'secondary': '#0D9488',   # Teal
    'accent': '#F59E0B',      # Amber
    'danger': '#EF4444',      # Red
    'success': '#10B981',     # Green
    'background': '#F8FAFC'
}

PROVINCE_COLORS = {
    'Eastern Cape': '#3B82F6',
    'Free State': '#10B981',
    'Gauteng': '#F59E0B',
    'Western Cape': '#8B5CF6',
    'KwaZulu-Natal': '#EC4899'
}

def plot_provincial_trends(df):
    """Line chart tracking provincial pass rates over years."""
    annual_data = (
        df.groupby(['Province', 'Year'])
        .apply(lambda g: round((g['Total Achieved'].sum() / g['Total Wrote'].sum()) * 100, 2) if g['Total Wrote'].sum() > 0 else 0.0)
        .reset_index(name='Pass Rate (%)')
    )
    
    fig = px.line(
        annual_data,
        x='Year',
        y='Pass Rate (%)',
        color='Province',
        markers=True,
        title='<b>Provincial Matric Pass Rate Trajectory (2022–2024)</b>',
        color_discrete_map=PROVINCE_COLORS
    )
    fig.update_layout(
        xaxis=dict(tickmode='linear', tick0=2022, dtick=1),
        yaxis=dict(title='Pass Rate (%)', range=[60, 100]),
        legend_title_text='Province',
        hovermode='x unified',
        template='plotly_white',
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

def plot_quintile_distribution(df, year=2024):
    """Box plot of school pass rates broken down by school quintile."""
    data = df[df['Year'] == year] if year else df
    
    fig = px.box(
        data,
        x='Quintile',
        y='Achieved %',
        color='Quintile',
        points='all',
        hover_data=['Centre Name', 'District', 'Province', 'Total Wrote'],
        title=f'<b>Matric Pass Rate Distribution by School Quintile ({year if year else "All Years"})</b>',
        color_discrete_sequence=px.colors.sequential.Teal
    )
    fig.update_layout(
        xaxis=dict(title='School Quintile (1 = Most Disadvantaged, 5 = Wealthiest)'),
        yaxis=dict(title='Pass Rate (%)', range=[40, 102]),
        showlegend=False,
        template='plotly_white',
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

def plot_progression_vs_achievement(df, year=2024):
    """Scatter plot examining correlation between progression rate and pass rate."""
    data = df[df['Year'] == year] if year else df
    
    fig = px.scatter(
        data,
        x='Progression_Rate_Pct',
        y='Achieved %',
        size='Total Wrote',
        color='Province',
        color_discrete_map=PROVINCE_COLORS,
        hover_name='Centre Name',
        hover_data=['District', 'Quintile', 'No Progressed', 'Total Wrote'],
        title=f'<b>Progression Rate Strain vs. Pass Rate ({year if year else "All Years"})</b>'
    )
    fig.update_layout(
        xaxis=dict(title='Progression Rate (% of Cohort Progressed from Gr11)'),
        yaxis=dict(title='Achieved Pass Rate (%)'),
        template='plotly_white',
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

def plot_issue_breakdown(df, year=2024):
    """Horizontal bar chart showing counts of identified school issues."""
    data = df[df['Year'] == year] if year else df
    
    issues_list = []
    for val in data['Issue_Flag']:
        for item in val.split('; '):
            issues_list.append(item)
            
    issue_counts = pd.Series(issues_list).value_counts().reset_index()
    issue_counts.columns = ['Issue Category', 'School Count']
    
    colors = [
        '#10B981' if cat == 'Healthy Performance' else '#EF4444' if 'Underperforming' in cat else '#F59E0B'
        for cat in issue_counts['Issue Category']
    ]
    
    fig = px.bar(
        issue_counts,
        x='School Count',
        y='Issue Category',
        orientation='h',
        title=f'<b>Identified Performance Issues & Health Triage ({year if year else "All Years"})</b>',
        color='Issue Category',
        color_discrete_sequence=colors
    )
    fig.update_layout(
        showlegend=False,
        template='plotly_white',
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

def plot_feature_importances(importances_dict):
    """Bar chart visualizing top driver features from predictive ML model."""
    df_imp = pd.DataFrame(list(importances_dict.items()), columns=['Feature', 'Importance'])
    df_imp = df_imp.sort_values(by='Importance', ascending=True)
    
    fig = px.bar(
        df_imp,
        x='Importance',
        y='Feature',
        orientation='h',
        title='<b>Machine Learning Feature Drivers of School Pass Rates</b>',
        color='Importance',
        color_continuous_scale='Blues'
    )
    fig.update_layout(
        template='plotly_white',
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig
