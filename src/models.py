"""
models.py
---------
Scikit-learn predictive modeling pipeline for Matric Pass Rate prediction
and interactive 'What-If' school performance simulation.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

class MatricPassPredictor:
    def __init__(self, model_type='rf'):
        self.model_type = model_type
        self.pipeline = None
        self.metrics = {}
        self.feature_names = []
        self.feature_importances = {}
        
    def prepare_data(self, df):
        """Prepares feature matrix and target from cleaned matric dataset."""
        data = df.copy()
        
        # Add lagged previous year pass rate
        data = data.sort_values(by=['EMIS No', 'Year']).reset_index(drop=True)
        data['Lag_Pass_Rate'] = data.groupby('EMIS No')['Achieved %'].shift(1)
        # If first year (2022) with no lag, fill with school's own mean or current achieved
        data['Lag_Pass_Rate'] = data['Lag_Pass_Rate'].fillna(data['Achieved %'])
        
        feature_cols = ['Quintile', 'Total Wrote', 'No Progressed', 'Progression_Rate_Pct', 'Lag_Pass_Rate', 'Province']
        target_col = 'Achieved %'
        
        X = data[feature_cols]
        y = data[target_col]
        return X, y

    def train(self, df, test_size=0.2, random_state=42):
        """Trains the chosen machine learning model and calculates evaluation metrics."""
        X, y = self.prepare_data(df)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
        
        numeric_features = ['Quintile', 'Total Wrote', 'No Progressed', 'Progression_Rate_Pct', 'Lag_Pass_Rate']
        categorical_features = ['Province']
        
        preprocessor = ColumnTransformer(
            transformers=[
                ('num', 'passthrough', numeric_features),
                ('cat', OneHotEncoder(drop='first', sparse_output=False), categorical_features)
            ]
        )
        
        if self.model_type == 'rf':
            regressor = RandomForestRegressor(n_estimators=100, max_depth=6, random_state=random_state)
        elif self.model_type == 'gb':
            regressor = GradientBoostingRegressor(n_estimators=100, learning_rate=0.08, max_depth=4, random_state=random_state)
        else:
            regressor = Ridge(alpha=1.0)
            
        self.pipeline = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('regressor', regressor)
        ])
        
        self.pipeline.fit(X_train, y_train)
        
        y_pred = self.pipeline.predict(X_test)
        
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        self.metrics = {
            'mae': round(float(mae), 3),
            'rmse': round(float(rmse), 3),
            'r2': round(float(r2), 3),
            'train_size': len(X_train),
            'test_size': len(X_test)
        }
        
        # Extract feature importances if tree-based model
        if hasattr(regressor, 'feature_importances_'):
            cat_encoder = self.pipeline.named_steps['preprocessor'].named_transformers_['cat']
            cat_cols = list(cat_encoder.get_feature_names_out(categorical_features))
            all_cols = numeric_features + cat_cols
            importances = regressor.feature_importances_
            self.feature_importances = dict(zip(all_cols, [round(float(v), 4) for v in importances]))
            
        return self.metrics

    def predict_school(self, quintile, total_wrote, no_progressed, lag_pass_rate, province):
        """Simulates prediction for a specific hypothetical school profile."""
        if self.pipeline is None:
            raise ValueError("Model has not been trained yet. Call train() first.")
            
        prog_pct = round((no_progressed / total_wrote) * 100, 2) if total_wrote > 0 else 0.0
        
        input_df = pd.DataFrame([{
            'Quintile': int(quintile),
            'Total Wrote': int(total_wrote),
            'No Progressed': int(no_progressed),
            'Progression_Rate_Pct': float(prog_pct),
            'Lag_Pass_Rate': float(lag_pass_rate),
            'Province': province
        }])
        
        pred = self.pipeline.predict(input_df)[0]
        # Clip to realistic pass rate [0, 100]
        clamped_pred = max(0.0, min(100.0, round(float(pred), 2)))
        
        # Compute confidence interval heuristic based on model RMSE
        margin = self.metrics.get('rmse', 3.5)
        lower_bound = max(0.0, round(clamped_pred - margin, 1))
        upper_bound = min(100.0, round(clamped_pred + margin, 1))
        
        return {
            'predicted_pass_rate': clamped_pred,
            'confidence_interval': (lower_bound, upper_bound),
            'progression_rate_pct': prog_pct
        }

def train_and_evaluate_all_models(df):
    """Trains and compares Random Forest, Gradient Boosting, and Ridge models."""
    results = {}
    for m in ['rf', 'gb', 'ridge']:
        predictor = MatricPassPredictor(model_type=m)
        metrics = predictor.train(df)
        results[m] = {
            'predictor': predictor,
            'metrics': metrics
        }
    return results

if __name__ == '__main__':
    from data_processing import load_all_provincial_data
    df = load_all_provincial_data('.')
    predictor = MatricPassPredictor(model_type='rf')
    metrics = predictor.train(df)
    print("Trained Random Forest Pass Rate Predictor:")
    print(metrics)
    print("\nFeature Importances:")
    print(predictor.feature_importances)
    
    sim = predictor.predict_school(quintile=3, total_wrote=150, no_progressed=12, lag_pass_rate=80.0, province='Gauteng')
    print("\nSimulated School Prediction:", sim)
