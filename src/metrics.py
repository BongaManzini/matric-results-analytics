"""
metrics.py
----------
Statistical aggregations, issue sorting, and provincial/district ranking utilities.
"""

import pandas as pd
import numpy as np

def compute_kpi_summary(df, year=None):
    """Computes high-level Key Performance Indicators for a specific year or all years."""
    data = df if year is None else df[df['Year'] == year]
    
    total_schools = data['EMIS No'].nunique()
    total_wrote = int(data['Total Wrote'].sum())
    total_achieved = int(data['Total Achieved'].sum())
    total_progressed = int(data['No Progressed'].sum())
    overall_pass_rate = round((total_achieved / total_wrote) * 100, 2) if total_wrote > 0 else 0.0
    overall_progression_rate = round((total_progressed / total_wrote) * 100, 2) if total_wrote > 0 else 0.0
    
    # Calculate provincial rankings
    prov_rank = (
        data.groupby('Province')
        .apply(lambda g: round((g['Total Achieved'].sum() / g['Total Wrote'].sum()) * 100, 2) if g['Total Wrote'].sum() > 0 else 0.0)
        .sort_values(ascending=False)
    )
    
    top_province = prov_rank.index[0] if not prov_rank.empty else "N/A"
    top_prov_rate = prov_rank.iloc[0] if not prov_rank.empty else 0.0
    
    return {
        'total_schools': total_schools,
        'total_wrote': total_wrote,
        'total_achieved': total_achieved,
        'total_progressed': total_progressed,
        'overall_pass_rate': overall_pass_rate,
        'overall_progression_rate': overall_progression_rate,
        'top_province': top_province,
        'top_prov_rate': top_prov_rate,
        'provincial_pass_rates': prov_rank.to_dict()
    }

def get_provincial_trend(df):
    """Returns annual pass rates grouped by province and year."""
    trend = (
        df.groupby(['Province', 'Year'])
        .apply(lambda g: round((g['Total Achieved'].sum() / g['Total Wrote'].sum()) * 100, 2) if g['Total Wrote'].sum() > 0 else 0.0)
        .reset_index(name='Pass_Rate_Pct')
    )
    return trend

def get_quintile_summary(df):
    """Calculates pass rate distributions across quintiles 1 to 5."""
    summary = (
        df.groupby('Quintile')
        .agg(
            Schools=('EMIS No', 'nunique'),
            Total_Wrote=('Total Wrote', 'sum'),
            Total_Achieved=('Total Achieved', 'sum'),
            Avg_Pass_Rate=('Achieved %', 'mean'),
            Median_Pass_Rate=('Achieved %', 'median')
        )
        .reset_index()
    )
    summary['Weighted_Pass_Rate'] = (
        (summary['Total_Achieved'] / summary['Total_Wrote']) * 100
    ).round(2)
    summary['Avg_Pass_Rate'] = summary['Avg_Pass_Rate'].round(2)
    summary['Median_Pass_Rate'] = summary['Median_Pass_Rate'].round(2)
    return summary

def filter_and_sort_issues(df, province=None, district=None, quintile=None, issue_type=None, year=2024, sort_by='Achieved %', ascending=True):
    """Filters schools by selected criteria and sorts by critical issues."""
    filtered = df.copy()
    if year:
        filtered = filtered[filtered['Year'] == year]
    if province and province != 'All':
        filtered = filtered[filtered['Province'] == province]
    if district and district != 'All':
        filtered = filtered[filtered['District'] == district]
    if quintile and quintile != 'All':
        filtered = filtered[filtered['Quintile'] == int(quintile)]
    if issue_type and issue_type != 'All':
        if issue_type == 'Has Any Issue':
            filtered = filtered[filtered['Issue_Flag'] != 'Healthy Performance']
        else:
            filtered = filtered[filtered['Issue_Flag'].str.contains(issue_type, na=False)]
            
    if sort_by in filtered.columns:
        filtered = filtered.sort_values(by=sort_by, ascending=ascending)
        
    return filtered
