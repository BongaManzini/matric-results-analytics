# South African Matric Results Analytics

**Discipline:** AI & Data Science

Data cleaning, analysis, and pass-rate modeling for South African National Senior Certificate (Matric) examination results from 2022 to 2024. It repairs OCR artifacts from scanned provincial reports across five provinces and surfaces school performance trends through Jupyter notebooks and a Streamlit dashboard.

## What it does

- **Multi-province dataset normalization**: Standardizes raw 2024 examination CSVs across Eastern Cape, Free State, Gauteng, Western Cape, and KwaZulu-Natal into `Cleaned_Matric_Data_2024.csv`.
- **OCR artifact repair**: Fixes inverted, vertical, and multi-line text artifacts from scanned government PDFs (for example, `TSAE\nOZN\nDERFLA` -> `ALFRED NZO EAST`).
- **School triage and issue detection**: Flags schools with pass rates below 65%, high progression strain (Grade 11 progressed candidates >= 10%), and multi-year downward trends.
- **Pass-rate modeling**: Trains `scikit-learn` Random Forest and Gradient Boosting regression models ($R^2 > 0.94$) using quintile, cohort size, and historical pass rates, backing an interactive what-if performance simulator.
- **Provincial and combined notebooks**: Includes separate notebooks per province (`notebooks/01_eastern_cape_analysis.ipynb` through `notebooks/05_kwazulu_natal_analysis.ipynb`) alongside the combined pipeline in `matric_results_analysis.ipynb`.
- **Streamlit dashboard**: `app.py` provides province, district, and quintile filtering, school issue triage with CSV export, quintile comparisons, the what-if ML simulator, and an OCR quality inspection view.

## Stack

- Python
- Jupyter Notebook
- scikit-learn
- Plotly
- Streamlit

## Running locally

1. Clone the repository and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Process the raw provincial CSVs (optional if using the included `Cleaned_Matric_Data_2024.csv`):
   ```bash
   python src/data_processing.py
   ```

3. Launch the Streamlit dashboard at `http://localhost:8501`:
   ```bash
   streamlit run app.py
   ```

4. Or open the analysis notebooks:
   ```bash
   jupyter notebook
   ```
   Open `matric_results_analysis.ipynb` for the combined analysis or browse `notebooks/` for individual provinces.
