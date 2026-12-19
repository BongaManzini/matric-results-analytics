"""
generate_notebooks.py
---------------------
Generates the 5 provincial analysis notebooks and the combined master notebook.
"""

import nbformat as nbf
import os

os.makedirs('notebooks', exist_ok=True)

provinces_config = [
    {
        'file': 'notebooks/01_eastern_cape_analysis.ipynb',
        'province': 'Eastern Cape',
        'csv': 'ESC_Matric_Data_2024.csv',
        'func': 'process_esc_data',
        'desc': 'Eastern Cape examination analytics, handling scanned multi-line reversed OCR artifacts (e.g., TSAE/OZN/DERFLA -> ALFRED NZO EAST), Quintile 1-3 rural disparities, and year-over-year recovery.'
    },
    {
        'file': 'notebooks/02_free_state_analysis.ipynb',
        'province': 'Free State',
        'csv': 'FS_Matric_Data_2024.csv',
        'func': 'process_fs_data',
        'desc': 'Free State examination analytics: consistently South Africa\'s top-performing Matric province, district-level consistency, and low progression failure rates.'
    },
    {
        'file': 'notebooks/03_gauteng_analysis.ipynb',
        'province': 'Gauteng',
        'csv': 'GP_Matric_Data_2024.csv',
        'func': 'process_gp_data',
        'desc': 'Gauteng examination analytics: highest candidate volume, urban school quintiles 4-5 concentration, township school performance, and OCR reversal repair (HTUOS/ENAWHTS).'
    },
    {
        'file': 'notebooks/04_western_cape_analysis.ipynb',
        'province': 'Western Cape',
        'csv': 'WC_Matric_Data_2024.csv',
        'func': 'process_wc_data',
        'desc': 'Western Cape examination analytics: high distinction rates, low progression strain, metro vs rural Karoo district equity, and OCR repair (LARTNEC/ORTEM).'
    },
    {
        'file': 'notebooks/05_kwazulu_natal_analysis.ipynb',
        'province': 'KwaZulu-Natal',
        'csv': 'KZN_Matric_Data_2024.csv',
        'func': 'process_kzn_data',
        'desc': 'KwaZulu-Natal examination analytics: high candidate volume, strong 2022-2024 pass rate momentum, rural district analysis, and OCR repair (IZALMU -> UMLAZI).'
    }
]

for cfg in provinces_config:
    nb = nbf.v4.new_notebook()
    nb.cells = [
        nbf.v4.new_markdown_cell(f"# 🇿🇦 {cfg['province']} Matric Results & District Analytics\n\n{cfg['desc']}\n\n---"),
        nbf.v4.new_code_cell(
            "import sys\n"
            "sys.path.append('..')\n\n"
            "import pandas as pd\n"
            "import numpy as np\n"
            "import matplotlib.pyplot as plt\n"
            "import seaborn as sns\n\n"
            f"from src.data_processing import {cfg['func']}, add_derived_metrics\n"
            "from src.metrics import filter_and_sort_issues\n\n"
            "sns.set_theme(style='whitegrid', palette='muted')\n"
            "plt.rcParams['figure.figsize'] = (10, 5)"
        ),
        nbf.v4.new_markdown_cell("## 1. Raw Data Ingestion & OCR Cleaning\n\nLoad the raw provincial CSV and transform multi-row headers into standardized long format records."),
        nbf.v4.new_code_cell(
            f"raw_path = '../{cfg['csv']}'\n"
            f"df_clean = {cfg['func']}(raw_path)\n"
            "df_clean = add_derived_metrics(df_clean)\n\n"
            f"print(f\"Loaded {{len(df_clean)}} records across {{df_clean['Centre Name'].nunique()}} schools.\")\n"
            "df_clean.head(6)"
        ),
        nbf.v4.new_markdown_cell("## 2. Longitudinal Performance Summary (2022–2024)\n\nTrack total candidates, pass percentages, and progression strain across examination years."),
        nbf.v4.new_code_cell(
            "annual_summary = df_clean.groupby('Year').agg(\n"
            "    Total_Wrote=('Total Wrote', 'sum'),\n"
            "    Total_Achieved=('Total Achieved', 'sum'),\n"
            "    Total_Progressed=('No Progressed', 'sum'),\n"
            "    Avg_Pass_Rate=('Achieved %', 'mean')\n"
            ").reset_index()\n"
            "annual_summary['Weighted_Pass_Rate_%'] = ((annual_summary['Total_Achieved'] / annual_summary['Total_Wrote']) * 100).round(2)\n"
            "annual_summary"
        ),
        nbf.v4.new_markdown_cell("## 3. District & Quintile Performance Disparities"),
        nbf.v4.new_code_cell(
            "fig, ax = plt.subplots(1, 2, figsize=(14, 5))\n\n"
            "# District pass rates\n"
            "dist_agg = df_clean.groupby('District')['Achieved %'].mean().sort_values(ascending=False)\n"
            "sns.barplot(x=dist_agg.values, y=dist_agg.index, ax=ax[0], palette='Blues_r')\n"
            "ax[0].set_title('Average Pass Rate by District (2022–2024)')\n"
            "ax[0].set_xlabel('Mean Pass Rate (%)')\n\n"
            "# Quintile distribution\n"
            "sns.boxplot(data=df_clean, x='Quintile', y='Achieved %', ax=ax[1], palette='Purples')\n"
            "ax[1].set_title('Pass Rate Distribution by School Quintile')\n"
            "ax[1].set_ylabel('Pass Rate (%)')\n"
            "ax[1].set_xlabel('Quintile (1 = Disadvantaged, 5 = Resourced)')\n\n"
            "plt.tight_layout()\n"
            "plt.show()"
        ),
        nbf.v4.new_markdown_cell("## 4. Operational Issue Detection & Triage\n\nIdentify schools needing urgent interventions (critical pass rates < 65% or progression strain >= 10%)."),
        nbf.v4.new_code_cell(
            "issues_df = filter_and_sort_issues(df_clean, issue_type='Has Any Issue', year=2024)\n"
            "print(f\"Identified {len(issues_df)} schools with performance flags in 2024:\")\n"
            "issues_df[['District', 'Centre Name', 'Quintile', 'Total Wrote', 'Achieved %', 'Progression_Rate_Pct', 'Issue_Flag']]"
        )
    ]
    with open(cfg['file'], 'w') as f:
        nbf.write(nb, f)
    print(f"Created notebook: {cfg['file']}")

# Now generate the combined master notebook
combined_nb = nbf.v4.new_notebook()
combined_nb.cells = [
    nbf.v4.new_markdown_cell(
        "# 🇿🇦 South African National Senior Certificate (Matric) Master Analytics\n\n"
        "Unified cross-provincial analysis covering **Eastern Cape, Free State, Gauteng, Western Cape, and KwaZulu-Natal** (2022–2024).\n\n"
        "Features:\n"
        "- Automated multi-province ingestion & OCR artifact correction\n"
        "- Cross-provincial leaderboard and longitudinal trajectory\n"
        "- Quintile socio-economic equity modeling\n"
        "- Machine Learning predictive modeling (`scikit-learn` Random Forest & Gradient Boosting)\n\n---"
    ),
    nbf.v4.new_code_cell(
        "import sys, os\n"
        "if '.' not in sys.path: sys.path.insert(0, '.')\n"
        "if '..' not in sys.path: sys.path.insert(0, '..')\n\n"
        "import pandas as pd\n"
        "import numpy as np\n"
        "import matplotlib.pyplot as plt\n"
        "import seaborn as sns\n\n"
        "from src.data_processing import load_all_provincial_data\n"
        "from src.metrics import compute_kpi_summary, get_provincial_trend, get_quintile_summary, filter_and_sort_issues\n"
        "from src.models import MatricPassPredictor, train_and_evaluate_all_models\n"
        "from src.visualizations import plot_provincial_trends, plot_quintile_distribution\n\n"
        "sns.set_theme(style='whitegrid', palette='muted')\n"
        "plt.rcParams['figure.figsize'] = (11, 5)"
    ),
    nbf.v4.new_markdown_cell("## 1. Unified Multi-Province Ingestion & Normalization\n\nLoad and process all 5 provincial datasets into a single standardized master DataFrame."),
    nbf.v4.new_code_cell(
        "# Load and clean all provinces with path detection\n"
        "data_dir = '..' if os.path.exists('../ESC_Matric_Data_2024.csv') else '.'\n"
        "master_df = load_all_provincial_data(data_dir)\n"
        "print(f\"Master dataset loaded: {len(master_df)} rows across {master_df['Province'].nunique()} provinces.\")\n"
        "master_df.sample(8)"
    ),
    nbf.v4.new_markdown_cell("## 2. National Performance Trajectory (2022–2024)"),
    nbf.v4.new_code_cell(
        "# Provincial trends\n"
        "trends = get_provincial_trend(master_df)\n"
        "pivot_trends = trends.pivot(index='Province', columns='Year', values='Pass_Rate_Pct')\n"
        "pivot_trends['3-Year Gain (%)'] = (pivot_trends[2024] - pivot_trends[2022]).round(2)\n"
        "pivot_trends = pivot_trends.sort_values(by=2024, ascending=False)\n"
        "pivot_trends"
    ),
    nbf.v4.new_code_cell(
        "plt.figure(figsize=(10, 5))\n"
        "sns.lineplot(data=trends, x='Year', y='Pass_Rate_Pct', hue='Province', marker='o', linewidth=2.5)\n"
        "plt.title('Provincial Matric Pass Rate Momentum (2022–2024)', fontsize=14, fontweight='bold')\n"
        "plt.ylabel('Pass Rate (%)')\n"
        "plt.xlabel('Year')\n"
        "plt.xticks([2022, 2023, 2024])\n"
        "plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')\n"
        "plt.tight_layout()\n"
        "plt.show()"
    ),
    nbf.v4.new_markdown_cell("## 3. Educational Equity: Quintile Analysis"),
    nbf.v4.new_code_cell(
        "q_stats = get_quintile_summary(master_df)\n"
        "print('Summary by Quintile:')\n"
        "display(q_stats)\n\n"
        "plt.figure(figsize=(9, 5))\n"
        "sns.boxplot(data=master_df[master_df['Year'] == 2024], x='Quintile', y='Achieved %', palette='Blues')\n"
        "plt.title('2024 Pass Rate Distribution across School Quintiles', fontsize=13, fontweight='bold')\n"
        "plt.xlabel('Quintile (1 = Poor/No-Fee, 5 = Affluent/Fee-Paying)')\n"
        "plt.ylabel('Matric Pass Rate (%)')\n"
        "plt.show()"
    ),
    nbf.v4.new_markdown_cell("## 4. Machine Learning Pass-Rate Modeling (`scikit-learn`)\n\nTrain and evaluate Random Forest, Gradient Boosting, and Ridge regression models."),
    nbf.v4.new_code_cell(
        "# Train predictive models\n"
        "models = train_and_evaluate_all_models(master_df)\n"
        "for m_name, res in models.items():\n"
        "    print(f\"--- Model: {m_name.upper()} ---\")\n"
        "    for k, v in res['metrics'].items():\n"
        "        print(f\"  {k}: {v}\")\n\n"
        "# Feature Importance of Random Forest\n"
        "rf_model = models['rf']['predictor']\n"
        "imp_df = pd.DataFrame(list(rf_model.feature_importances.items()), columns=['Feature', 'Importance']).sort_values(by='Importance', ascending=False)\n"
        "print('\\nFeature Importances:')\n"
        "display(imp_df)"
    ),
    nbf.v4.new_markdown_cell("## 5. School 'What-If' Simulation\n\nPredict pass rate for a hypothetical school profile given its quintile, candidates, and progressed students."),
    nbf.v4.new_code_cell(
        "test_sim = rf_model.predict_school(\n"
        "    quintile=3,\n"
        "    total_wrote=160,\n"
        "    no_progressed=14,\n"
        "    lag_pass_rate=81.5,\n"
        "    province='Gauteng'\n"
        ")\n"
        "print('Hypothetical Simulation Result:')\n"
        "print(f\"  Predicted Pass Rate: {test_sim['predicted_pass_rate']}%\")\n"
        "print(f\"  95% Confidence Range: {test_sim['confidence_interval'][0]}% - {test_sim['confidence_interval'][1]}%\")\n"
        "print(f\"  Progression Strain: {test_sim['progression_rate_pct']}%\")"
    )
]

# Write combined notebook to both matric_results_analysis.ipynb and notebooks/combined_matric_analysis.ipynb
with open('matric_results_analysis.ipynb', 'w') as f:
    nbf.write(combined_nb, f)
print("Updated root matric_results_analysis.ipynb")

with open('notebooks/combined_matric_analysis.ipynb', 'w') as f:
    nbf.write(combined_nb, f)
print("Created notebooks/combined_matric_analysis.ipynb")

print("All notebooks generated successfully.")
