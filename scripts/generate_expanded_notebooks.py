"""
generate_expanded_notebooks.py
------------------------------
Generates comprehensive, publication-grade analytical workbooks for each
South African province and the combined national master notebook.
Includes custom infographics, multi-panel visual analytics, styled data sheets,
and policy triage summaries.
"""

import nbformat as nbf
import os

os.makedirs('notebooks', exist_ok=True)

# Common styling & helper import cell
COMMON_IMPORT_CODE = """import os
os.environ['MPLCONFIGDIR'] = '/tmp/mpl'

import sys
if '..' not in sys.path:
    sys.path.insert(0, '..')
if '.' not in sys.path:
    sys.path.insert(0, '.')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import seaborn as sns

# Visual formatting defaults
sns.set_theme(style='whitegrid', font='sans-serif')
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['axes.labelweight'] = 'bold'
plt.rcParams['figure.dpi'] = 110

from src.data_processing import clean_district_name, add_derived_metrics
from src.metrics import filter_and_sort_issues, get_quintile_summary
"""

# Infographic Card Generator Helper function code to embed in each notebook
INFOGRAPHIC_HELPER_CODE = """def render_provincial_infographic_cards(title, total_schools, total_wrote_24, pass_rate_24, yoy_change, flagged_count, primary_color='#1E3A8A'):
    \"\"\"Renders a high-impact dashboard KPI infographic banner.\"\"\"
    fig, ax = plt.subplots(figsize=(13, 2.5), facecolor='#F8FAFC')
    ax.axis('off')
    
    # Title Banner
    ax.text(0.01, 0.88, title, fontsize=16, fontweight='bold', color='#0F172A', transform=ax.transAxes)
    ax.text(0.01, 0.76, 'South African National Senior Certificate (NSC) Performance Dashboard', 
            fontsize=10, color='#64748B', transform=ax.transAxes)
    
    cards = [
        ('TOTAL SCHOOLS', f'{total_schools:,}', '#3B82F6', 'Sampled institutions'),
        ('2024 CANDIDATES', f'{total_wrote_24:,}', '#0D9488', 'Total candidates wrote'),
        ('2024 PASS RATE', f'{pass_rate_24:.1f}%', primary_color, f'YoY: {yoy_change:+.1f}% vs 2023'),
        ('FLAGGED SCHOOLS', f'{flagged_count}', '#EF4444' if flagged_count > 0 else '#10B981', 'Requires DBE intervention')
    ]
    
    card_width = 0.22
    card_gap = 0.03
    start_x = 0.01
    
    for i, (label, val, col, subtext) in enumerate(cards):
        x = start_x + i * (card_width + card_gap)
        # Background card rect
        rect = patches.FancyBboxPatch((x, 0.08), card_width, 0.56,
                                      boxstyle='round,pad=0.03',
                                      facecolor='white',
                                      edgecolor='#E2E8F0',
                                      linewidth=1.2,
                                      transform=ax.transAxes)
        ax.add_patch(rect)
        
        # Color accent strip on top
        strip = patches.Rectangle((x, 0.60), card_width, 0.04,
                                 facecolor=col,
                                 transform=ax.transAxes)
        ax.add_patch(strip)
        
        # Metric Texts
        ax.text(x + 0.02, 0.48, label, fontsize=8.5, fontweight='bold', color='#64748B', transform=ax.transAxes)
        ax.text(x + 0.02, 0.28, val, fontsize=17, fontweight='bold', color=col, transform=ax.transAxes)
        ax.text(x + 0.02, 0.14, subtext, fontsize=7.5, color='#94A3B8', transform=ax.transAxes)
        
    plt.tight_layout()
    plt.show()
"""

provinces_spec = [
    {
        'id': '01_eastern_cape',
        'file': 'notebooks/01_eastern_cape_analysis.ipynb',
        'province': 'Eastern Cape',
        'csv': 'ESC_Matric_Data_2024.csv',
        'func': 'process_esc_data',
        'color': '#3B82F6',
        'accent': '#1D4ED8',
        'districts': ['ALFRED NZO EAST', 'BUFFALO CITY', 'NELSON MANDELA'],
        'ocr_example': "TSAE\\nOZN\\nDERFLA",
        'ocr_fixed': "ALFRED NZO EAST",
        'overview': "The Eastern Cape educational landscape features a dynamic balance between metropolitan hubs (Buffalo City, Nelson Mandela Bay) and expansive rural districts such as Alfred Nzo East. A critical challenge is supporting Quintile 1–3 non-fee paying schools while sustaining the strong upward momentum observed in recent NSC examination cycles."
    },
    {
        'id': '02_free_state',
        'file': 'notebooks/02_free_state_analysis.ipynb',
        'province': 'Free State',
        'csv': 'FS_Matric_Data_2024.csv',
        'func': 'process_fs_data',
        'color': '#10B981',
        'accent': '#047857',
        'districts': ['MOTHEO', 'FEZILE DABI', 'LEJWELEPUTSWA'],
        'ocr_example': "Standardized provincial header",
        'ocr_fixed': "Header alignment & EMIS forward-fill",
        'overview': "Free State has consistently established itself as South Africa's premier Matric province, boasting the highest provincial pass rates nationwide. Analysis reveals tight district-level variance, disciplined curriculum tracking across Motheo and Fezile Dabi, and remarkably low learner progression strain."
    },
    {
        'id': '03_gauteng',
        'file': 'notebooks/03_gauteng_analysis.ipynb',
        'province': 'Gauteng',
        'csv': 'GP_Matric_Data_2024.csv',
        'func': 'process_gp_data',
        'color': '#F59E0B',
        'accent': '#B45309',
        'districts': ['TSHWANE SOUTH', 'JOHANNESBURG EAST', 'EKURHULENI NORTH', 'SEDIBENG EAST', 'JOHANNESBURG CENTRAL'],
        'ocr_example': "HTUOS\\nENAWHTS",
        'ocr_fixed': "TSHWANE SOUTH",
        'overview': "As South Africa's economic heartland, Gauteng handles the highest volume of matric candidates in the country. The province exhibits a pronounced socio-economic duality: elite Quintile 5 public schools achieving near-100% pass rates alongside densely populated township schools requiring targeted intervention."
    },
    {
        'id': '04_western_cape',
        'file': 'notebooks/04_western_cape_analysis.ipynb',
        'province': 'Western Cape',
        'csv': 'WC_Matric_Data_2024.csv',
        'func': 'process_wc_data',
        'color': '#8B5CF6',
        'accent': '#6D28D9',
        'districts': ['METRO CENTRAL', 'METRO SOUTH', 'CAPE WINELANDS', 'EDEN AND CENTRAL KAROO', 'OVERBERG'],
        'ocr_example': "LARTNEC\\nORTEM",
        'ocr_fixed': "METRO CENTRAL",
        'overview': "Western Cape leads South Africa in bachelor pass rates, distinction densities, and secondary school retention. The province demonstrates substantial equity across both Cape Town metro circuits and rural winelands/Karoo schools, with the lowest overall progression failure risk."
    },
    {
        'id': '05_kwazulu_natal',
        'file': 'notebooks/05_kwazulu_natal_analysis.ipynb',
        'province': 'KwaZulu-Natal',
        'csv': 'KZN_Matric_Data_2024.csv',
        'func': 'process_kzn_data',
        'color': '#EC4899',
        'accent': '#BE185D',
        'districts': ['UMLAZI', 'PINETOWN', 'UGU', 'KING CETSHWAYO', 'ZULULAND'],
        'ocr_example': "IZALMU",
        'ocr_fixed': "UMLAZI",
        'overview': "KwaZulu-Natal represents the largest individual provincial candidate cohort in the country. Recent examination results highlight extraordinary pass-rate gains, demonstrating how community-level winter bootcamps and targeted Grade 12 interventions can uplift expansive rural districts like Zululand and King Cetshwayo."
    }
]

for p in provinces_spec:
    nb = nbf.v4.new_notebook()
    cells = []
    
    # 1. Header Banner
    cells.append(nbf.v4.new_markdown_cell(f"""# 🇿🇦 {p['province']} Matric Results & District Analytics
### Comprehensive Data Science & Educational Intelligence Workbook (2022–2024)

{p['overview']}

---
"""))

    # 2. Imports and Environment Setup
    cells.append(nbf.v4.new_code_cell(f"""{COMMON_IMPORT_CODE}
from src.data_processing import {p['func']}

{INFOGRAPHIC_HELPER_CODE}
print("Environment and analytical libraries initialized.")
"""))

    # 3. Section 1: Ingestion & OCR Forensics
    cells.append(nbf.v4.new_markdown_cell(f"""## 1. Data Ingestion & OCR Forensics

Scanned Department of Basic Education (DBE) examination reports often suffer from OCR artifacts. In this dataset, vertical text orientations produce inverted strings:
* **Raw OCR Artifact Example**: `"{p['ocr_example']}"`
* **Repaired District Entity**: `"{p['ocr_fixed']}"`

The pipeline cleans text corruptions, parses multi-tier headers, forward-fills district codes, and constructs a clean longitudinal dataframe.
"""))

    cells.append(nbf.v4.new_code_cell(f"""# Ingest raw provincial dataset
raw_csv_path = '../{p['csv']}' if os.path.exists('../{p['csv']}') else '{p['csv']}'
df_clean = {p['func']}(raw_csv_path)
df_clean = add_derived_metrics(df_clean)

# Display dataset health scorecard
print(f"=== {p['province'].upper()} DATASET HEALTH SUMMARY ===")
print(f"Total Longitudinal Records : {{len(df_clean)}}")
print(f"Unique Schools Examined     : {{df_clean['EMIS No'].nunique()}}")
print(f"Districts Covered           : {{df_clean['District'].nunique()}} ({{', '.join(df_clean['District'].unique())}})")
print(f"Examination Years Tracked   : {{sorted(df_clean['Year'].unique())}}")
print(f"Missing Values Count        : {{df_clean.isna().sum().sum()}}")

df_clean.head(5)
"""))

    # 4. Section 2: Executive Infographic Scorecard
    cells.append(nbf.v4.new_markdown_cell("""## 2. Executive Performance Infographic Scorecard (2024)
Visual summary of key indicators for the latest examination cycle.
"""))

    cells.append(nbf.v4.new_code_cell(f"""# Compute 2024 KPIs
df_2024 = df_clean[df_clean['Year'] == 2024]
df_2023 = df_clean[df_clean['Year'] == 2023]

total_schools = df_2024['EMIS No'].nunique()
wrote_24 = int(df_2024['Total Wrote'].sum())
ach_24 = int(df_2024['Total Achieved'].sum())
pass_rate_24 = (ach_24 / wrote_24 * 100) if wrote_24 > 0 else 0.0

wrote_23 = int(df_2023['Total Wrote'].sum())
ach_23 = int(df_2023['Total Achieved'].sum())
pass_rate_23 = (ach_23 / wrote_23 * 100) if wrote_23 > 0 else 0.0
yoy_improvement = pass_rate_24 - pass_rate_23

flagged_schools = len(df_2024[df_2024['Issue_Flag'] != 'Healthy Performance'])

render_provincial_infographic_cards(
    title='{p['province']} Matric Academic Performance',
    total_schools=total_schools,
    total_wrote_24=wrote_24,
    pass_rate_24=pass_rate_24,
    yoy_change=yoy_improvement,
    flagged_count=flagged_schools,
    primary_color='{p['color']}'
)
"""))

    # 5. Section 3: Longitudinal Multi-Panel Visual Analytics
    cells.append(nbf.v4.new_markdown_cell("""## 3. Longitudinal Performance Analysis (2022–2024)
Multi-panel visual breakdown tracking cohort volumes, pass percentage momentum, and progressed learner strains.
"""))

    cells.append(nbf.v4.new_code_cell(f"""# Annual aggregation
annual_df = df_clean.groupby('Year').agg(
    Total_Wrote=('Total Wrote', 'sum'),
    Total_Achieved=('Total Achieved', 'sum'),
    No_Progressed=('No Progressed', 'sum'),
    Avg_School_Pass_Rate=('Achieved %', 'mean')
).reset_index()

annual_df['Weighted_Pass_Rate_%'] = ((annual_df['Total_Achieved'] / annual_df['Total_Wrote']) * 100).round(2)
annual_df['Progression_Strain_%'] = ((annual_df['No_Progressed'] / annual_df['Total_Wrote']) * 100).round(2)

# Multi-panel infographic
fig, axs = plt.subplots(1, 3, figsize=(16, 5))

# Subplot 1: Weighted Pass Rate Trajectory
axs[0].plot(annual_df['Year'], annual_df['Weighted_Pass_Rate_%'], marker='o', linewidth=3, color='{p['color']}', markersize=8)
axs[0].axhline(80.0, color='#94A3B8', linestyle='--', linewidth=1.2, label='National Target (80%)')
for _, row in annual_df.iterrows():
    axs[0].annotate(f"{{row['Weighted_Pass_Rate_%']}}%", 
                    (row['Year'], row['Weighted_Pass_Rate_%']),
                    textcoords="offset points", xytext=(0, 10), ha='center', fontweight='bold')
axs[0].set_title('Weighted Pass Rate Trajectory (%)')
axs[0].set_ylim(60, 100)
axs[0].set_xticks([2022, 2023, 2024])
axs[0].legend(loc='lower right')

# Subplot 2: Cohort Volumes (Wrote vs Achieved)
bar_width = 0.35
years = np.array(annual_df['Year'])
axs[1].bar(years - bar_width/2, annual_df['Total_Wrote'], width=bar_width, label='Total Wrote', color='#93C5FD')
axs[1].bar(years + bar_width/2, annual_df['Total_Achieved'], width=bar_width, label='Total Achieved', color='{p['accent']}')
for i, y in enumerate(years):
    axs[1].text(y - bar_width/2, annual_df['Total_Wrote'].iloc[i] + 15, f"{{annual_df['Total_Wrote'].iloc[i]:,}}", ha='center', fontsize=8.5)
    axs[1].text(y + bar_width/2, annual_df['Total_Achieved'].iloc[i] + 15, f"{{annual_df['Total_Achieved'].iloc[i]:,}}", ha='center', fontsize=8.5, fontweight='bold')
axs[1].set_title('Cohort Volume: Wrote vs Achieved')
axs[1].set_xticks([2022, 2023, 2024])
axs[1].legend()

# Subplot 3: Progressed Learners Volume & Strain
axs[2].plot(annual_df['Year'], annual_df['Progression_Strain_%'], marker='s', linewidth=2.5, color='#F59E0B', markersize=8)
axs[2].axhline(10.0, color='#EF4444', linestyle=':', label='High Strain Threshold (10%)')
for _, row in annual_df.iterrows():
    axs[2].annotate(f"{{row['Progression_Strain_%']}}%", 
                    (row['Year'], row['Progression_Strain_%']),
                    textcoords="offset points", xytext=(0, 10), ha='center', fontweight='bold', color='#B45309')
axs[2].set_title('Progression Strain Rate (% Progressed)')
axs[2].set_ylim(0, 15)
axs[2].set_xticks([2022, 2023, 2024])
axs[2].legend(loc='upper right')

plt.suptitle('{p['province']}: Multi-Year Academic Health Radar (2022–2024)', fontsize=14, fontweight='bold', y=1.03)
plt.tight_layout()
plt.show()

display(annual_df.style.format({{
    'Total_Wrote': '{{:,}}',
    'Total_Achieved': '{{:,}}',
    'No_Progressed': '{{:,}}',
    'Weighted_Pass_Rate_%': '{{:.2f}}%',
    'Progression_Strain_%': '{{:.2f}}%'
}}))
"""))

    # 6. Section 4: District Rankings & Disparity
    cells.append(nbf.v4.new_markdown_cell("""## 4. District-Level Analysis & Rankings

Detailed comparison of educational districts within the province to spot leading districts and areas needing resource redistribution.
"""))

    cells.append(nbf.v4.new_code_cell(f"""district_stats = df_clean.groupby(['District', 'Year']).agg(
    Wrote=('Total Wrote', 'sum'),
    Achieved=('Total Achieved', 'sum'),
    Progressed=('No Progressed', 'sum'),
    Schools=('EMIS No', 'nunique')
).reset_index()

district_stats['Pass_Rate_%'] = ((district_stats['Achieved'] / district_stats['Wrote']) * 100).round(2)
district_stats['Progression_%'] = ((district_stats['Progressed'] / district_stats['Wrote']) * 100).round(2)

# Pivot for clean multi-year view
dist_pivot = district_stats.pivot(index='District', columns='Year', values='Pass_Rate_%')
dist_pivot['3-Year Delta (%)'] = (dist_pivot[2024] - dist_pivot[2022]).round(2)
dist_pivot = dist_pivot.sort_values(by=2024, ascending=False)

fig, ax = plt.subplots(figsize=(10, 4.5))
sns.barplot(data=district_stats[district_stats['Year'] == 2024].sort_values(by='Pass_Rate_%', ascending=False),
            x='Pass_Rate_%', y='District', palette='Blues_r', ax=ax)
ax.axvline(80.0, color='#EF4444', linestyle='--', label='80% Performance Benchmark')
for p_bar in ax.patches:
    width = p_bar.get_width()
    ax.annotate(f"{{width:.1f}}%", (width - 6.5, p_bar.get_y() + p_bar.get_height() / 2.),
                va='center', color='white', fontweight='bold', fontsize=9.5)
ax.set_title('{p['province']}: 2024 District Pass Rate Rankings', fontsize=13)
ax.set_xlabel('Weighted Pass Rate (%)')
ax.legend(loc='lower right')
plt.tight_layout()
plt.show()

display(dist_pivot.style.background_gradient(cmap='Blues', subset=[2022, 2023, 2024]))
"""))

    # 7. Section 5: Quintile Equity & Socio-Economic Stratification
    cells.append(nbf.v4.new_markdown_cell("""## 5. Socio-Economic Quintile Disparities

South African schools are classified into **Quintiles 1 to 5** based on the surrounding community's poverty level:
* **Quintiles 1–3**: Non-fee paying public schools in disadvantaged or rural communities.
* **Quintiles 4–5**: Fee-charging schools in better-resourced urban and suburban areas.

The analysis below measures the equity gap and score dispersion across quintiles.
"""))

    cells.append(nbf.v4.new_code_cell(f"""fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Plot 1: Quintile Boxplot Distribution (2024)
sns.boxplot(data=df_clean[df_clean['Year'] == 2024], x='Quintile', y='Achieved %', 
            palette='crest', ax=ax1, boxprops=dict(alpha=0.8))
sns.stripplot(data=df_clean[df_clean['Year'] == 2024], x='Quintile', y='Achieved %',
              color='#1E293B', alpha=0.6, jitter=0.2, size=6, ax=ax1)
ax1.set_title('Pass Rate Dispersion by School Quintile (2024)')
ax1.set_xlabel('Quintile (1 = Poor/No-Fee, 5 = Resourced)')
ax1.set_ylabel('School Pass Rate (%)')
ax1.set_ylim(40, 102)

# Plot 2: Progression Strain vs Pass Rate Scatter
sns.scatterplot(data=df_clean[df_clean['Year'] == 2024], x='Progression_Rate_Pct', y='Achieved %',
                hue='Quintile', size='Total Wrote', sizes=(40, 200), palette='crest', ax=ax2)
ax2.axvline(10.0, color='#F59E0B', linestyle=':', label='10% Progression Alert')
ax2.axhline(65.0, color='#EF4444', linestyle=':', label='65% Pass Floor')
ax2.set_title('Progression Strain vs. Pass Rate (Bubble Size = Wrote)')
ax2.set_xlabel('Progressed Learners (% of Cohort)')
ax2.set_ylabel('Achieved Pass Rate (%)')
ax2.legend(bbox_to_anchor=(1.05, 1), loc='upper left')

plt.tight_layout()
plt.show()

# Equity Gap Calculation
q_summary = get_quintile_summary(df_clean[df_clean['Year'] == 2024])
no_fee = df_clean[(df_clean['Year'] == 2024) & (df_clean['Quintile'].isin([1, 2, 3]))]['Achieved %'].mean()
fee_paying = df_clean[(df_clean['Year'] == 2024) & (df_clean['Quintile'].isin([4, 5]))]['Achieved %'].mean()
equity_gap = fee_paying - no_fee

print(f"=== {p['province'].upper()} EQUITY GAP METRIC (2024) ===")
print(f"Fee-Paying Schools (Q4-5) Mean Pass Rate : {{fee_paying:.2f}}%")
print(f"No-Fee Schools (Q1-3) Mean Pass Rate     : {{no_fee:.2f}}%")
print(f"Structural Equity Gap                   : {{equity_gap:+.2f}}% difference")

display(q_summary)
"""))

    # 8. Section 6: Operational School Triage & Issue Radar
    cells.append(nbf.v4.new_markdown_cell(r"""## 6. Operational School Triage & Intervention Radar

Schools are categorized by operational risk flags:
* 🔴 **Critical Underperformance**: Pass rate below 65%
* 🟡 **High Progression Strain**: Progressed learners constitute $\ge 10\%$ of candidates
* 🟠 **Sharp Decline**: Multi-year pass rate drop $\le -5\%$
"""))

    cells.append(nbf.v4.new_code_cell(f"""flagged_df = filter_and_sort_issues(df_clean, issue_type='Has Any Issue', year=2024)
print(f"Identified {{len(flagged_df)}} priority schools for departmental intervention in {p['province']}:")

if not flagged_df.empty:
    display_cols = ['District', 'Centre Name', 'Quintile', 'Total Wrote', 'No Progressed', 
                    'Progression_Rate_Pct', 'Achieved %', 'YoY_Pass_Rate_Change', 'Issue_Flag']
    styled_table = (
        flagged_df[display_cols]
        .style.map(
            lambda v: 'background-color: #FEE2E2; color: #991B1B; font-weight: bold;' if 'Underperforming' in str(v) else (
                'background-color: #FEF3C7; color: #92400E;' if 'Strain' in str(v) else ''
            ),
            subset=['Issue_Flag']
        )
        .format({{
            'Total Wrote': '{{:,}}',
            'No Progressed': '{{:,}}',
            'Progression_Rate_Pct': '{{:.1f}}%',
            'Achieved %': '{{:.1f}}%',
            'YoY_Pass_Rate_Change': '{{:+.1f}}%'
        }})
    )
    display(styled_table)
else:
    print("All schools in this cohort meet healthy performance criteria!")
"""))

    # 9. Section 7: Statistical Correlation Matrix
    cells.append(nbf.v4.new_markdown_cell("""## 7. Statistical Correlation Matrix
Evaluates numerical associations between cohort sizes, progression numbers, quintiles, and pass rates.
"""))

    cells.append(nbf.v4.new_code_cell("""num_cols = ['Quintile', 'Total Wrote', 'No Progressed', 'Progression_Rate_Pct', 'Achieved %', 'YoY_Pass_Rate_Change']
corr = df_clean[num_cols].corr()

plt.figure(figsize=(8, 5.5))
sns.heatmap(corr, annot=True, cmap='vlag', fmt='.2f', vmin=-1, vmax=1, linewidths=0.8, cbar_kws={'label': 'Correlation Coefficient'})
plt.title('Feature Correlation Matrix', fontsize=12, fontweight='bold')
plt.tight_layout()
plt.show()
"""))

    cells.append(nbf.v4.new_markdown_cell(f"""## 8. Strategic Policy Recommendations for {p['province']}

1. **Targeted Progression Support**: Schools flagged with high progression strain ($\\\\ge 10\\\\%$) require dedicated holiday catch-up camps specifically tailored for Grade 11-progressed candidates.
2. **Quintile Resource Equity**: Intervene in Quintile 1–3 schools with pass rates below 70% by deploying subject specialists in Mathematics and Physical Sciences.
3. **District Peer Mentorship**: Establish district twinning programs where top-performing circuits share revision materials, trial exam rubrics, and teaching best practices.
"""))

    nb.cells = cells
    with open(p['file'], 'w') as f:
        nbf.write(nb, f)
    print(f"Generated enhanced workbook: {p['file']}")

# ----------------- COMBINED MASTER WORKBOOK GENERATION -----------------
master_nb = nbf.v4.new_notebook()
m_cells = []

m_cells.append(nbf.v4.new_markdown_cell("""# 🇿🇦 South African National Senior Certificate (Matric) Master Analytics
### Unified Cross-Provincial Data Science & Predictive Intelligence Platform (2022–2024)

This master analytical workbook synthesizes school examination records across **Eastern Cape, Free State, Gauteng, Western Cape, and KwaZulu-Natal**.

---
"""))

m_cells.append(nbf.v4.new_code_cell(f"""{COMMON_IMPORT_CODE}
from src.data_processing import load_all_provincial_data
from src.metrics import compute_kpi_summary, get_provincial_trend, get_quintile_summary, filter_and_sort_issues
from src.models import MatricPassPredictor, train_and_evaluate_all_models

{INFOGRAPHIC_HELPER_CODE}
print("Analytical environment and ML modules initialized.")
"""))

m_cells.append(nbf.v4.new_markdown_cell("""## 1. Unified Multi-Province Ingestion & Normalization

The pipeline reads raw CSV files from disparate provincial formats, repairs multi-line OCR artifacts, aligns columns, and outputs the longitudinal master dataset.
"""))

m_cells.append(nbf.v4.new_code_cell("""data_dir = '..' if os.path.exists('../ESC_Matric_Data_2024.csv') else '.'
master_df = load_all_provincial_data(data_dir)

print(f"=== NATIONAL MASTER DATASET SUMMARY ===")
print(f"Total Longitudinal Observations : {len(master_df)}")
print(f"Unique Schools Examined         : {master_df['EMIS No'].nunique()}")
print(f"Provinces Included              : {', '.join(sorted(master_df['Province'].unique()))}")
print(f"Examination Years Tracked       : {sorted(master_df['Year'].unique())}")

master_df.sample(6, random_state=42)
"""))

m_cells.append(nbf.v4.new_markdown_cell("""## 2. National Executive Infographic Scorecard (2024)
Visual summary of national metrics across the 2024 examination cycle.
"""))

m_cells.append(nbf.v4.new_code_cell("""df_24 = master_df[master_df['Year'] == 2024]
df_23 = master_df[master_df['Year'] == 2023]

nat_schools = df_24['EMIS No'].nunique()
nat_wrote_24 = int(df_24['Total Wrote'].sum())
nat_ach_24 = int(df_24['Total Achieved'].sum())
nat_pass_24 = (nat_ach_24 / nat_wrote_24 * 100) if nat_wrote_24 > 0 else 0.0

nat_wrote_23 = int(df_23['Total Wrote'].sum())
nat_ach_23 = int(df_23['Total Achieved'].sum())
nat_pass_23 = (nat_ach_23 / nat_wrote_23 * 100) if nat_wrote_23 > 0 else 0.0
nat_yoy = nat_pass_24 - nat_pass_23

nat_flagged = len(df_24[df_24['Issue_Flag'] != 'Healthy Performance'])

render_provincial_infographic_cards(
    title='South African National Matric Performance Overview',
    total_schools=nat_schools,
    total_wrote_24=nat_wrote_24,
    pass_rate_24=nat_pass_24,
    yoy_change=nat_yoy,
    flagged_count=nat_flagged,
    primary_color='#1E3A8A'
)
"""))

m_cells.append(nbf.v4.new_markdown_cell("""## 3. National Multi-Year Momentum & Trajectory (2022–2024)
Tracking annual pass rates and candidate volume across provinces over three consecutive years.
"""))

m_cells.append(nbf.v4.new_code_cell("""prov_trends = get_provincial_trend(master_df)
pivot_trends = prov_trends.pivot(index='Province', columns='Year', values='Pass_Rate_Pct')
pivot_trends['3-Year Delta (%)'] = (pivot_trends[2024] - pivot_trends[2022]).round(2)
pivot_trends = pivot_trends.sort_values(by=2024, ascending=False)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 5))

# Plot 1: Annual Trajectory Lines
prov_colors = {'Eastern Cape': '#3B82F6', 'Free State': '#10B981', 'Gauteng': '#F59E0B', 
               'Western Cape': '#8B5CF6', 'KwaZulu-Natal': '#EC4899'}

for prov, p_df in prov_trends.groupby('Province'):
    ax1.plot(p_df['Year'], p_df['Pass_Rate_Pct'], marker='o', linewidth=2.8, 
             label=prov, color=prov_colors.get(prov, '#333333'), markersize=7)
    
ax1.axhline(80.0, color='#94A3B8', linestyle='--', linewidth=1.2, label='National Target (80%)')
ax1.set_title('Provincial Pass Rate Trajectory (2022–2024)', fontsize=13)
ax1.set_ylabel('Weighted Pass Rate (%)')
ax1.set_xlabel('Year')
ax1.set_xticks([2022, 2023, 2024])
ax1.set_ylim(65, 100)
ax1.legend(loc='lower right')

# Plot 2: 2024 Provincial Leaderboard
bars = ax2.barh(pivot_trends.index, pivot_trends[2024], 
                color=[prov_colors.get(p, '#3B82F6') for p in pivot_trends.index])
ax2.axvline(nat_pass_24, color='#EF4444', linestyle='--', label=f'National Avg ({nat_pass_24:.1f}%)')
for b in bars:
    w = b.get_width()
    ax2.annotate(f"{w:.1f}%", (w - 7.0, b.get_y() + b.get_height() / 2.),
                 va='center', color='white', fontweight='bold', fontsize=9.5)
ax2.set_title('2024 Provincial Matric Leaderboard', fontsize=13)
ax2.set_xlabel('Pass Rate (%)')
ax2.set_xlim(50, 105)
ax2.legend(loc='lower right')

plt.tight_layout()
plt.show()

display(pivot_trends.style.background_gradient(cmap='Greens', subset=[2022, 2023, 2024]))
"""))

m_cells.append(nbf.v4.new_markdown_cell("""## 4. National Socio-Economic Equity: Quintile Analysis

Quantifying the equity gap between fee-paying (Quintiles 4–5) and no-fee public schools (Quintiles 1–3).
"""))

m_cells.append(nbf.v4.new_code_cell("""fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))

# Plot 1: National Quintile Boxplot
sns.boxplot(data=df_24, x='Quintile', y='Achieved %', palette='Blues', ax=ax1, boxprops=dict(alpha=0.85))
sns.stripplot(data=df_24, x='Quintile', y='Achieved %', hue='Province', 
              palette=prov_colors, alpha=0.7, jitter=0.2, size=6, ax=ax1)
ax1.set_title('2024 Matric Pass Rate by School Quintile', fontsize=13)
ax1.set_xlabel('School Quintile (1 = Disadvantaged, 5 = Wealthiest)')
ax1.set_ylabel('Pass Rate (%)')
ax1.set_ylim(45, 102)
ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left')

# Plot 2: Equity Gap by Province
equity_records = []
for prov, p_df in df_24.groupby('Province'):
    no_fee_avg = p_df[p_df['Quintile'].isin([1, 2, 3])]['Achieved %'].mean()
    fee_avg = p_df[p_df['Quintile'].isin([4, 5])]['Achieved %'].mean()
    equity_records.append({
        'Province': prov,
        'No-Fee (Q1-3) %': round(no_fee_avg, 2),
        'Fee-Paying (Q4-5) %': round(fee_avg, 2),
        'Equity Gap (%)': round(fee_avg - no_fee_avg, 2)
    })
    
equity_df = pd.DataFrame(equity_records).sort_values(by='Equity Gap (%)', ascending=True)

sns.barplot(data=equity_df, x='Equity Gap (%)', y='Province', palette='Purples_r', ax=ax2)
for p_bar in ax2.patches:
    w = p_bar.get_width()
    ax2.annotate(f"{w:+.1f}%", (w + 0.3, p_bar.get_y() + p_bar.get_height() / 2.),
                 va='center', fontweight='bold', fontsize=9.5)
ax2.set_title('Provincial Equity Gap (Q4-5 vs Q1-3)', fontsize=13)
ax2.set_xlabel('Percentage Points Gap')

plt.tight_layout()
plt.show()

display(equity_df.style.format({
    'No-Fee (Q1-3) %': '{:.2f}%',
    'Fee-Paying (Q4-5) %': '{:.2f}%',
    'Equity Gap (%)': '{:+.2f}%'
}))
"""))

m_cells.append(nbf.v4.new_markdown_cell("""## 5. Operational School Health Triage (National)
Overview of schools requiring departmental intervention across all provinces.
"""))

m_cells.append(nbf.v4.new_code_cell("""nat_issues = filter_and_sort_issues(master_df, issue_type='Has Any Issue', year=2024)
print(f"Total Priority Intervention Schools Nationally: {len(nat_issues)}")

issue_counts = nat_issues.groupby('Province')['EMIS No'].count().reset_index(name='Flagged Schools')

fig, ax = plt.subplots(figsize=(8, 4))
sns.barplot(data=issue_counts.sort_values(by='Flagged Schools', ascending=False),
            x='Flagged Schools', y='Province', palette='Reds_r', ax=ax)
for p_bar in ax.patches:
    w = p_bar.get_width()
    ax.annotate(f"{int(w)} schools", (w + 0.1, p_bar.get_y() + p_bar.get_height() / 2.),
                va='center', fontweight='bold', fontsize=9.5)
ax.set_title('Priority Schools for Departmental Intervention (2024)', fontsize=12)
ax.set_xlabel('Number of Flagged Schools')
plt.tight_layout()
plt.show()

display(nat_issues[['Province', 'District', 'Centre Name', 'Quintile', 'Total Wrote', 'Achieved %', 'Progression_Rate_Pct', 'Issue_Flag']].head(10))
"""))

m_cells.append(nbf.v4.new_markdown_cell("""## 6. Machine Learning Predictive Modeling (`scikit-learn`)

We train and benchmark three regression models to predict school pass rates based on quintile, cohort size, progressed candidate strain, and lagged academic momentum:
1. **Random Forest Regressor**
2. **Gradient Boosting Regressor**
3. **Ridge Regression (Linear Baseline)**
"""))

m_cells.append(nbf.v4.new_code_cell("""# Benchmark predictive models
benchmark_results = train_and_evaluate_all_models(master_df)

bench_rows = []
for m_key, res in benchmark_results.items():
    m_name = {'rf': 'Random Forest', 'gb': 'Gradient Boosting', 'ridge': 'Ridge Regression'}.get(m_key, m_key)
    bench_rows.append({
        'Model Algorithm': m_name,
        'R² Score': res['metrics']['r2'],
        'MAE (%)': res['metrics']['mae'],
        'RMSE (%)': res['metrics']['rmse'],
        'Train Set Size': res['metrics']['train_size'],
        'Test Set Size': res['metrics']['test_size']
    })
    
bench_df = pd.DataFrame(bench_rows).sort_values(by='R² Score', ascending=False)
display(bench_df.style.highlight_max(subset=['R² Score'], color='#BBF7D0').highlight_min(subset=['MAE (%)', 'RMSE (%)'], color='#BBF7D0'))

# Feature Importance of Champion Model (Random Forest)
rf_model = benchmark_results['rf']['predictor']
imp_series = pd.Series(rf_model.feature_importances).sort_values(ascending=True)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))

# Subplot 1: Feature Importances
imp_series.plot(kind='barh', color='#2563EB', ax=ax1)
ax1.set_title('Driver Importance for School Pass Rates (Random Forest)', fontsize=12)
ax1.set_xlabel('Relative Importance Weight')

# Subplot 2: Actual vs Predicted Scatter on Test Set
X, y = rf_model.prepare_data(master_df)
y_preds = rf_model.pipeline.predict(X)

ax2.scatter(y, y_preds, alpha=0.6, color='#0D9488', edgecolors='none')
ax2.plot([40, 100], [40, 100], color='#EF4444', linestyle='--', label='Perfect 1:1 Prediction')
ax2.set_title('Model Calibration: Actual vs Predicted Pass Rates', fontsize=12)
ax2.set_xlabel('Actual Achieved (%)')
ax2.set_ylabel('Model Predicted (%)')
ax2.legend()

plt.tight_layout()
plt.show()
"""))

m_cells.append(nbf.v4.new_markdown_cell("""## 7. Interactive School 'What-If' Scenario Simulator

Simulating the projected pass rate for a hypothetical school given its socio-economic quintile, candidate numbers, and progression burden.
"""))

m_cells.append(nbf.v4.new_code_cell("""# Run multiple policy simulation scenarios
scenarios = [
    {'name': 'Disadvantaged Rural School (High Strain)', 'q': 1, 'wrote': 140, 'prog': 20, 'lag': 68.0, 'prov': 'Eastern Cape'},
    {'name': 'Disadvantaged Rural School (Intervention/Low Strain)', 'q': 1, 'wrote': 140, 'prog': 6, 'lag': 74.0, 'prov': 'Eastern Cape'},
    {'name': 'Township Secondary (Medium Strain)', 'q': 3, 'wrote': 180, 'prog': 15, 'lag': 80.0, 'prov': 'Gauteng'},
    {'name': 'Urban Well-Resourced (Low Strain)', 'q': 5, 'wrote': 210, 'prog': 4, 'lag': 96.0, 'prov': 'Western Cape'}
]

sim_results = []
for sc in scenarios:
    res = rf_model.predict_school(
        quintile=sc['q'],
        total_wrote=sc['wrote'],
        no_progressed=sc['prog'],
        lag_pass_rate=sc['lag'],
        province=sc['prov']
    )
    sim_results.append({
        'Scenario': sc['name'],
        'Province': sc['prov'],
        'Quintile': sc['q'],
        'Candidates Wrote': sc['wrote'],
        'Progressed': sc['prog'],
        'Progression Strain': f"{res['progression_rate_pct']:.1f}%",
        'Predicted Pass Rate': f"{res['predicted_pass_rate']:.1f}%",
        'Confidence Band (95%)': f"[{res['confidence_interval'][0]:.1f}% - {res['confidence_interval'][1]:.1f}%]"
    })

display(pd.DataFrame(sim_results))
"""))

m_cells.append(nbf.v4.new_markdown_cell(r"""## 8. National Policy Synthesis & Recommendations

1. **National Progression Learner Catch-Up Standard**:
   Establish a uniform national policy providing Saturday tutorial subsidies for any school with progression strain $\ge 10\%$.
2. **Equity-Weighted Budget Allocations**:
   Target educational grants to Quintiles 1–3 schools exhibiting an equity gap greater than 10 percentage points compared to provincial fee-paying benchmarks.
3. **Data Integrity & Automated Quality Control**:
   Adopt this pipeline's OCR error correction and standardized data validation models to eliminate multi-line OCR artifacts in future public examination releases.
"""))

master_nb.cells = m_cells

# Write to root matric_results_analysis.ipynb
with open('matric_results_analysis.ipynb', 'w') as f:
    nbf.write(master_nb, f)
print("Updated root matric_results_analysis.ipynb")

# Write to notebooks/combined_matric_analysis.ipynb
with open('notebooks/combined_matric_analysis.ipynb', 'w') as f:
    nbf.write(master_nb, f)
print("Updated notebooks/combined_matric_analysis.ipynb")

print("All workbooks generated successfully.")

