import pandas as pd

def load_data(filepath):
    return pd.read_csv(filepath)

def explore_data(df, name='Dataset'):
    print(f"\n{'='*50}")
    print(f"{name} - Shape: {df.shape}")
    print(f"{'='*50}")
    print("\nColumn Names:")
    print(df.columns.tolist())
    print("\nMissing Values:")
    print(df.isnull().sum())
    print("\nTarget Distribution (has_ticket):")
    if 'has_ticket' in df.columns:
        print(df['has_ticket'].value_counts())
    return df

def clean_data(df):
    text_cols = df.select_dtypes(include=['object']).columns
    for col in text_cols:
        if col != 'has_ticket':
            df[col] = df[col].fillna('')
    
    numeric_cols = ['call_duration', 'whisper_mismatch_count', 'response_completeness']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    if 'has_ticket' in df.columns:
        df['has_ticket'] = df['has_ticket'].fillna(False).astype(int)
    
    return df
