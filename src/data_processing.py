"""
data_processing.py
------------------
Data ingestion, OCR artifact repair, schema normalization,
and longitudinal feature engineering for South African Matric Results.
"""

import os
import pandas as pd
import numpy as np

KNOWN_DISTRICT_ALIASES = {
    'TSAE\nOZN\nDERFLA': 'ALFRED NZO EAST',
    'HTUOS\nENAWHTS': 'TSHWANE SOUTH',
    'LARTNEC\nORTEM': 'METRO CENTRAL',
    'IZALMU': 'UMLAZI',
}

def clean_district_name(name):
    """
    Cleans OCR artifacts and reverses multiline or reversed text.
    Preserves already correct names (e.g. 'BUFFALO CITY', 'NELSON MANDELA').
    """
    if pd.isna(name):
        return name
    
    name_str = str(name).strip()
    
    # 1. Check known lookup dictionary first
    if name_str in KNOWN_DISTRICT_ALIASES:
        return KNOWN_DISTRICT_ALIASES[name_str]
    
    # 2. Check if text has vertical OCR lines (e.g., 'TSAE\nOZN\nDERFLA')
    if '\n' in name_str:
        parts = [p.strip() for p in name_str.split('\n') if p.strip()]
        # Reverse characters of each segment and invert the line sequence
        reversed_parts = [p[::-1] for p in parts]
        cleaned = " ".join(reversed_parts[::-1]).strip()
        return cleaned
    
    # 3. If single reversed token (e.g. IZALMU -> UMLAZI)
    if name_str == 'IZALMU':
        return 'UMLAZI'
        
    return name_str

def safe_numeric(val, default=0.0):
    """Safely converts input to float, handling strings and NaNs."""
    try:
        if pd.isna(val) or val == '':
            return default
        return float(str(val).replace('%', '').strip())
    except (ValueError, TypeError):
        return default

def process_esc_data(file_path):
    """Processes Eastern Cape raw matric exam data."""
    df = pd.read_csv(file_path, header=None)
    data = df.iloc[3:].copy()
    
    # Column 0 is district, clean and forward-fill
    data[0] = data[0].apply(clean_district_name).ffill()
    
    records = []
    for _, row in data.iterrows():
        emis = row[1]
        if pd.isna(emis) or str(emis).strip() == '':
            continue
            
        base_info = {
            'Province': 'Eastern Cape',
            'District': row[0],
            'EMIS No': str(int(float(emis))) if str(emis).replace('.', '').isdigit() else str(emis),
            'Centre No': str(int(float(row[3]))) if pd.notna(row[3]) and str(row[3]).replace('.', '').isdigit() else str(row[3]),
            'Centre Name': str(row[5]).strip(),
            'Quintile': int(safe_numeric(row[12], default=1))
        }
        
        # 2022
        w22 = safe_numeric(row[17])
        ach22 = safe_numeric(row[18])
        pct22 = safe_numeric(row[19]) if safe_numeric(row[19]) > 0 else (round((ach22/w22)*100, 1) if w22 > 0 else 0.0)
        p22 = safe_numeric(row[14])
        records.append({**base_info, 'Year': 2022, 'No Progressed': int(p22),
                        'Total Wrote': int(w22), 'Total Achieved': int(ach22), 'Achieved %': pct22})
        
        # 2023
        w23 = safe_numeric(row[21])
        ach23 = safe_numeric(row[23])
        pct23 = safe_numeric(row[24]) if safe_numeric(row[24]) > 0 else (round((ach23/w23)*100, 1) if w23 > 0 else 0.0)
        p23 = safe_numeric(row[20])
        records.append({**base_info, 'Year': 2023, 'No Progressed': int(p23),
                        'Total Wrote': int(w23), 'Total Achieved': int(ach23), 'Achieved %': pct23})
        
        # 2024
        w24 = safe_numeric(row[26])
        ach24 = safe_numeric(row[28])
        pct24 = safe_numeric(row[29]) if safe_numeric(row[29]) > 0 else (round((ach24/w24)*100, 1) if w24 > 0 else 0.0)
        p24 = safe_numeric(row[25])
        records.append({**base_info, 'Year': 2024, 'No Progressed': int(p24),
                        'Total Wrote': int(w24), 'Total Achieved': int(ach24), 'Achieved %': pct24})
        
    return pd.DataFrame(records)

def process_fs_data(file_path):
    """Processes Free State raw matric exam data."""
    df = pd.read_csv(file_path, header=None)
    data = df.iloc[3:].copy()
    data[0] = data[0].apply(clean_district_name).ffill()
    
    records = []
    for _, row in data.iterrows():
        emis = row[1]
        if pd.isna(emis) or str(emis).strip() == '':
            continue
            
        base_info = {
            'Province': 'Free State',
            'District': row[0],
            'EMIS No': str(int(float(emis))) if str(emis).replace('.', '').isdigit() else str(emis),
            'Centre No': str(int(float(row[2]))) if pd.notna(row[2]) and str(row[2]).replace('.', '').isdigit() else str(row[2]),
            'Centre Name': str(row[3]).strip(),
            'Quintile': int(safe_numeric(row[9], default=1))
        }
        
        # 2022
        w22 = safe_numeric(row[12])
        ach22 = safe_numeric(row[14])
        pct22 = safe_numeric(row[17]) if safe_numeric(row[17]) > 0 else (round((ach22/w22)*100, 1) if w22 > 0 else 0.0)
        p22 = safe_numeric(row[11])
        records.append({**base_info, 'Year': 2022, 'No Progressed': int(p22),
                        'Total Wrote': int(w22), 'Total Achieved': int(ach22), 'Achieved %': pct22})
        
        # 2023
        w23 = safe_numeric(row[20])
        ach23 = safe_numeric(row[23])
        pct23 = safe_numeric(row[24]) if safe_numeric(row[24]) > 0 else (round((ach23/w23)*100, 1) if w23 > 0 else 0.0)
        p23 = safe_numeric(row[19])
        records.append({**base_info, 'Year': 2023, 'No Progressed': int(p23),
                        'Total Wrote': int(w23), 'Total Achieved': int(ach23), 'Achieved %': pct23})
        
        # 2024
        w24 = safe_numeric(row[29])
        ach24 = safe_numeric(row[30])
        pct24 = safe_numeric(row[31]) if safe_numeric(row[31]) > 0 else (round((ach24/w24)*100, 1) if w24 > 0 else 0.0)
        p24 = safe_numeric(row[26])
        records.append({**base_info, 'Year': 2024, 'No Progressed': int(p24),
                        'Total Wrote': int(w24), 'Total Achieved': int(ach24), 'Achieved %': pct24})
        
    return pd.DataFrame(records)

def process_standard_provincial_data(file_path, province_name):
    """
    Processes standard layout matric dataset (used by GP, WC, KZN).
    Same layout index format as Eastern Cape.
    """
    df = pd.read_csv(file_path, header=None)
    data = df.iloc[3:].copy()
    data[0] = data[0].apply(clean_district_name).ffill()
    
    records = []
    for _, row in data.iterrows():
        emis = row[1]
        if pd.isna(emis) or str(emis).strip() == '':
            continue
            
        base_info = {
            'Province': province_name,
            'District': row[0],
            'EMIS No': str(int(float(emis))) if str(emis).replace('.', '').isdigit() else str(emis),
            'Centre No': str(int(float(row[3]))) if pd.notna(row[3]) and str(row[3]).replace('.', '').isdigit() else str(row[3]),
            'Centre Name': str(row[5]).strip(),
            'Quintile': int(safe_numeric(row[12], default=1))
        }
        
        # 2022
        w22 = safe_numeric(row[17])
        ach22 = safe_numeric(row[18])
        pct22 = safe_numeric(row[19]) if safe_numeric(row[19]) > 0 else (round((ach22/w22)*100, 1) if w22 > 0 else 0.0)
        p22 = safe_numeric(row[14])
        records.append({**base_info, 'Year': 2022, 'No Progressed': int(p22),
                        'Total Wrote': int(w22), 'Total Achieved': int(ach22), 'Achieved %': pct22})
        
        # 2023
        w23 = safe_numeric(row[21])
        ach23 = safe_numeric(row[23])
        pct23 = safe_numeric(row[24]) if safe_numeric(row[24]) > 0 else (round((ach23/w23)*100, 1) if w23 > 0 else 0.0)
        p23 = safe_numeric(row[20])
        records.append({**base_info, 'Year': 2023, 'No Progressed': int(p23),
                        'Total Wrote': int(w23), 'Total Achieved': int(ach23), 'Achieved %': pct23})
        
        # 2024
        w24 = safe_numeric(row[26])
        ach24 = safe_numeric(row[28])
        pct24 = safe_numeric(row[29]) if safe_numeric(row[29]) > 0 else (round((ach24/w24)*100, 1) if w24 > 0 else 0.0)
        p24 = safe_numeric(row[25])
        records.append({**base_info, 'Year': 2024, 'No Progressed': int(p24),
                        'Total Wrote': int(w24), 'Total Achieved': int(ach24), 'Achieved %': pct24})
        
    return pd.DataFrame(records)

def process_gp_data(file_path):
    return process_standard_provincial_data(file_path, 'Gauteng')

def process_wc_data(file_path):
    return process_standard_provincial_data(file_path, 'Western Cape')

def process_kzn_data(file_path):
    return process_standard_provincial_data(file_path, 'KwaZulu-Natal')

def add_derived_metrics(df):
    """
    Computes analytical indicators:
    - Progression Rate Percentage
    - Pass Rate Performance Band
    - Year-over-Year (YoY) Change
    - School Issue Flag
    """
    df = df.copy()
    
    # Progression percentage
    df['Progression_Rate_Pct'] = np.where(
        df['Total Wrote'] > 0,
        np.round((df['No Progressed'] / df['Total Wrote']) * 100, 2),
        0.0
    )
    
    # Performance Bands
    def get_band(pct):
        if pct >= 90.0:
            return 'Outstanding (>=90%)'
        elif pct >= 80.0:
            return 'High (80-89%)'
        elif pct >= 65.0:
            return 'Moderate (65-79%)'
        elif pct >= 50.0:
            return 'Low (50-64%)'
        else:
            return 'Critical Underperformance (<50%)'
            
    df['Performance_Band'] = df['Achieved %'].apply(get_band)
    
    # Sort for longitudinal features
    df = df.sort_values(by=['EMIS No', 'Year']).reset_index(drop=True)
    
    # Calculate Year-over-Year change per school
    df['YoY_Pass_Rate_Change'] = df.groupby('EMIS No')['Achieved %'].diff().fillna(0.0).round(2)
    
    # Issue Classification
    def detect_issues(row):
        issues = []
        if row['Achieved %'] < 65.0:
            issues.append('Underperforming Pass Rate (<65%)')
        if row['Progression_Rate_Pct'] >= 10.0:
            issues.append('High Progression Strain (>=10%)')
        if row['YoY_Pass_Rate_Change'] <= -5.0:
            issues.append('Sharp Pass Rate Decline (>=5% drop)')
            
        if not issues:
            return 'Healthy Performance'
        return '; '.join(issues)
        
    df['Issue_Flag'] = df.apply(detect_issues, axis=1)
    return df

def load_all_provincial_data(data_dir='.'):
    """
    Loads all available provincial datasets, cleans them,
    and returns a combined master dataframe with derived indicators.
    """
    dataframes = []
    
    esc_path = os.path.join(data_dir, 'ESC_Matric_Data_2024.csv')
    if os.path.exists(esc_path):
        dataframes.append(process_esc_data(esc_path))
        
    fs_path = os.path.join(data_dir, 'FS_Matric_Data_2024.csv')
    if os.path.exists(fs_path):
        dataframes.append(process_fs_data(fs_path))
        
    gp_path = os.path.join(data_dir, 'GP_Matric_Data_2024.csv')
    if os.path.exists(gp_path):
        dataframes.append(process_gp_data(gp_path))
        
    wc_path = os.path.join(data_dir, 'WC_Matric_Data_2024.csv')
    if os.path.exists(wc_path):
        dataframes.append(process_wc_data(wc_path))
        
    kzn_path = os.path.join(data_dir, 'KZN_Matric_Data_2024.csv')
    if os.path.exists(kzn_path):
        dataframes.append(process_kzn_data(kzn_path))
        
    if not dataframes:
        raise FileNotFoundError("No provincial matric data files found.")
        
    combined = pd.concat(dataframes, ignore_index=True)
    master_df = add_derived_metrics(combined)
    
    # Save unified cleaned output
    output_path = os.path.join(data_dir, 'Cleaned_Matric_Data_2024.csv')
    master_df.to_csv(output_path, index=False)
    
    return master_df

if __name__ == '__main__':
    df = load_all_provincial_data('.')
    print(f"Successfully processed {len(df)} school-year records across {df['Province'].nunique()} provinces.")
    print("Output saved to 'Cleaned_Matric_Data_2024.csv'.")
