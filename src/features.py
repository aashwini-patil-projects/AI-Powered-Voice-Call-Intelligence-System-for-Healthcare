import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

def create_features(df):
    features = pd.DataFrame()
    
    transcript_col = 'transcript_text' if 'transcript_text' in df.columns else 'transcript'
    
    # A. Metadata Features
    features['call_duration'] = df['call_duration']
    features['whisper_mismatch_count'] = df['whisper_mismatch_count']
    features['response_completeness'] = df['response_completeness']
    
    # B. Transcript Features
    features['transcript_length'] = df[transcript_col].str.len()
    features['word_count'] = df[transcript_col].str.split().str.len()
    features['num_agent_turns'] = df[transcript_col].str.count(r'\[AGENT\]')
    features['num_user_turns'] = df[transcript_col].str.count(r'\[USER\]')
    
    # C. Keyword Features (expanded)
    features['contains_not_interested'] = df[transcript_col].str.contains('not interested', case=False, na=False).astype(int)
    features['contains_wrong_number'] = df[transcript_col].str.contains('wrong number', case=False, na=False).astype(int)
    features['contains_stop'] = df[transcript_col].str.contains('stop', case=False, na=False).astype(int)
    features['contains_stop_calling'] = df[transcript_col].str.contains('stop calling|stop contacting|don\'t call|do not call|remove.*list|take.*off.*list', case=False, na=False, regex=True).astype(int)
    features['contains_side_effect'] = df[transcript_col].str.contains('side effect', case=False, na=False).astype(int)
    features['contains_medication'] = df[transcript_col].str.contains('medication', case=False, na=False).astype(int)
    features['contains_callback'] = df[transcript_col].str.contains('call back|callback', case=False, na=False).astype(int)
    features['contains_complaint'] = df[transcript_col].str.contains('complaint|complain', case=False, na=False).astype(int)
    features['contains_confused'] = df[transcript_col].str.contains('confused|don\'t understand', case=False, na=False).astype(int)
    features['contains_transfer'] = df[transcript_col].str.contains('transfer|speak to', case=False, na=False).astype(int)
    
    # D. Rule-Based Features
    features['missing_questions_flag'] = (df['response_completeness'] < 1).astype(int)
    features['high_mismatch_flag'] = (df['whisper_mismatch_count'] > 2).astype(int)
    features['short_call_flag'] = (df['call_duration'] < 30).astype(int)
    features['very_short_call_flag'] = (df['call_duration'] < 15).astype(int)
    features['low_engagement_flag'] = ((features['num_agent_turns'] + features['num_user_turns']) < 5).astype(int)
    
    return features.fillna(0)

def extract_features(df):
    vectorizer = TfidfVectorizer(max_features=100)
    text_features = vectorizer.fit_transform(df['transcript'])
    return text_features, vectorizer
