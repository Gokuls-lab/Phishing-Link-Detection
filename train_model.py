import kagglehub
from kagglehub import KaggleDatasetAdapter
import pandas as pd
import numpy as np
import joblib
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

def train():
    import os
    import shutil
    # 1. Data Loading
    dataset_dir = "dataset"
    csv_filename = "PhiUSIIL_Phishing_URL_Dataset.csv"
    local_csv_path = os.path.join(dataset_dir, csv_filename)
    
    if os.path.exists(local_csv_path):
        print(f"Loading dataset from local path: {local_csv_path}")
        df = pd.read_csv(local_csv_path)
    else:
        print("Downloading dataset via kagglehub...")
        path = kagglehub.dataset_download("ndarvind/phiusiil-phishing-url-dataset")
        downloaded_csv_path = os.path.join(path, csv_filename)
        
        print(f"Moving dataset to {local_csv_path}...")
        os.makedirs(dataset_dir, exist_ok=True)
        shutil.copy(downloaded_csv_path, local_csv_path)
        
        df = pd.read_csv(local_csv_path)
    print("Columns:", df.columns)
    
    # 2. Preprocessing
    print("Preprocessing...")
    # Drop 'URL' column - NO! We need it for re-featurization.
    # if 'URL' in df.columns:
    #     df = df.drop(columns=['URL'])
    
    # Identify target column (assuming 'label' or 'result', standardizing to 'label')
    target_col = None
    if 'label' in df.columns:
        target_col = 'label'
    elif 'result' in df.columns:
        target_col = 'result'
    else:
        # Fallback: check for the last column or specific known name
        # Based on dataset description usually it's label
        target_col = df.columns[-1]
        print(f"Warning: Could not find 'label' or 'result'. Using last column: {target_col}")

    # --- CRITICAL REFACTOR: Re-calculate features to ensure Consistency ---
    # We cannot trust the dataset's pre-calculated features because we don't know the exact logic 
    # (e.g., do they count 'http'? do they strip 'www'?).
    # So we will re-generate features using OUR FeatureExtractor logic.
    
    from feature_extractor import FeatureExtractor
    extractor = FeatureExtractor(model_columns_path=None) # Pass None as we are defining columns now
    
    print("Re-calculating features for the entire dataset to ensure training-inference consistency...")
    # This might take a moment but ensures 100% alignment
    
    # We need the 'URL' column. It should still be there as we haven't dropped it yet.
    if 'URL' not in df.columns:
        raise ValueError("URL column missing! Cannot re-featurize.")

    # Apply extraction ROW by ROW
    # Optimization: processing as list of dicts is faster than apply()
    urls = df['URL'].tolist()
    labels = df[target_col].tolist()
    
    # Extract features for all URLs
    features_list = []
    for u in urls:
        # We assume u is a string. If NaN, handle it.
        u_str = str(u) if pd.notna(u) else ""
        # extract_features returns a 1-row DataFrame. We want the dict.
        f_df = extractor.extract_features(u_str)
        features_list.append(f_df.iloc[0].to_dict())
        
    # Create new DataFrame from calculated features
    X = pd.DataFrame(features_list)
    y = pd.Series(labels)
    
    print(f"Generated features shape: {X.shape}")
    print("Columns:", X.columns.tolist())
    
    # Define model columns dynamically
    # lexical_features list strictly from what FeatureExtractor produces
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 3. Model Training
    print("Training XGBoost (Re-featurized)...")
    model = XGBClassifier(
        use_label_encoder=False, 
        eval_metric='logloss',
        n_estimators=200,      # Increased since we trust these features now
        max_depth=8,
        learning_rate=0.1
    )
    model.fit(X_train, y_train)
    
    # Evaluation
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    # accuracy should be lower than 100% now (maybe 80-95%) but REAL.
    print(f"Accuracy: {accuracy:.4f}")
    print("\nClassification Report:\n", classification_report(y_test, y_pred))
    
    # 4. Serialization
    print("Saving artifacts...")
    joblib.dump(model, 'phishing_model.joblib')
    joblib.dump(X.columns.tolist(), 'model_columns.joblib')
    
    print("Saved re-trained model.")

if __name__ == "__main__":
    train()
