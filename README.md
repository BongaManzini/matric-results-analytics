# South African Matric Results & District Analytics

A data science, machine learning, and educational data intelligence platform for South African National Senior Certificate (Matric) examination results across provinces, districts, and schools (2022–2024).

---

## Key Features

- **Multi-Province Coverage**: Standardized datasets across **Eastern Cape**, **Free State**, **Gauteng**, **Western Cape**, and **KwaZulu-Natal**.
- **Automated OCR & Data Repair**: Intelligently identifies and resolves inverted, vertical, multi-line OCR artifacts from scanned government PDFs (e.g., `TSAE\nOZN\nDERFLA` -> `ALFRED NZO EAST`).
- **Dedicated Provincial & Master Notebooks**:
  - `notebooks/01_eastern_cape_analysis.ipynb`
  - `notebooks/02_free_state_analysis.ipynb`
  - `notebooks/03_gauteng_analysis.ipynb`
  - `notebooks/04_western_cape_analysis.ipynb`
  - `notebooks/05_kwazulu_natal_analysis.ipynb`
  - `matric_results_analysis.ipynb` (Combined Master Analysis)
- **School Triage & Issue Detection**:
  - Flags underperforming schools with pass rates below 65%.
  - Highlights schools with high progression strain (Grade 11 progressed candidates $\ge 10\%$).
  - Detects multi-year downward trends.
- **Predictive Machine Learning (`scikit-learn`)**:
  - Non-linear Random Forest and Gradient Boosting regression models ($R^2 > 0.94$).
  - Feature importance attribution across quintile, cohort size, and historical pass rates.
  - Interactive "What-If" school performance simulator.
- **Interactive Streamlit Web Dashboard**:
  - Full-featured multi-tab application with dynamic province/district/quintile filters and CSV export.

---

## Project Structure

```text
Matric-Results-Analytics/
├── app.py                           # Full interactive Streamlit application
├── requirements.txt                 # Python dependencies
├── README.md                        # Documentation
├── Cleaned_Matric_Data_2024.csv     # Master normalized longitudinal dataset
│
├── ESC_Matric_Data_2024.csv         # Raw Eastern Cape examination data
├── FS_Matric_Data_2024.csv          # Raw Free State examination data
├── GP_Matric_Data_2024.csv          # Raw Gauteng examination data
├── WC_Matric_Data_2024.csv          # Raw Western Cape examination data
├── KZN_Matric_Data_2024.csv         # Raw KwaZulu-Natal examination data
│
├── matric_results_analysis.ipynb    # Master interactive analytics notebook
│
├── notebooks/                       # Province-specific notebooks
│   ├── 01_eastern_cape_analysis.ipynb
│   ├── 02_free_state_analysis.ipynb
│   ├── 03_gauteng_analysis.ipynb
│   ├── 04_western_cape_analysis.ipynb
│   ├── 05_kwazulu_natal_analysis.ipynb
│   └── combined_matric_analysis.ipynb
│
├── src/                             # Reusable modular source package
│   ├── __init__.py
│   ├── data_processing.py           # OCR cleanup, schema normalization, ingestion
│   ├── metrics.py                   # KPI calculation, issue filtering, rankings
│   ├── models.py                    # Scikit-learn ML pipeline & simulation
│   └── visualizations.py            # Plotly interactive charting utilities
│
└── scripts/
    └── generate_notebooks.py        # Automated notebook builder
```

---

## Installation & Setup

1. **Clone the repository and create a virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Process the raw data**:
   ```bash
   python src/data_processing.py
   ```

---

## Running the Applications

### 1. Launch the Streamlit Web Dashboard
```bash
streamlit run app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser to access:
- **National & Provincial Overview**: Key KPI scorecards, pass rate rankings, and multi-year trajectory.
- **School Issues & Triage**: Searchable and sortable school issue detector with CSV download.
- **Quintile Equity Analytics**: Distribution of pass rates across Quintiles 1 to 5.
- **Predictive ML Simulator**: Live "What-If" school scenario testing.
- **OCR & Data Quality**: Inspection of raw OCR corrections and schema validations.

### 2. Run the Jupyter Notebooks
```bash
jupyter notebook
```
Navigate to `matric_results_analysis.ipynb` for the complete combined pipeline, or browse `notebooks/` for province-level investigations.
