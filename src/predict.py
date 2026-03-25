import joblib
import pandas as pd

def generate_predictions(model, X_test, test_df, threshold):
    y_probs = model.predict_proba(X_test)[:, 1]
    predicted_ticket = (y_probs >= threshold).astype(int)
    
    # Rule-Based Override (only for extreme cases)
    high_mismatch_flag = X_test['high_mismatch_flag'].values
    stop_calling_flag = X_test['contains_stop_calling'].values
    
    override_mask = (high_mismatch_flag == 1) | (stop_calling_flag == 1)
    predicted_ticket[override_mask] = 1
    
    predictions_df = pd.DataFrame({
        'call_id': test_df['call_id'] if 'call_id' in test_df.columns else range(len(test_df)),
        'probability': y_probs,
        'predicted_ticket': predicted_ticket
    })
    
    return predictions_df

def create_submission(predictions_df):
    submission_df = pd.DataFrame({
        'call_id': predictions_df['call_id'],
        'predicted_ticket': predictions_df['predicted_ticket'].astype(bool)
    })
    return submission_df

def predict(model, X):
    return model.predict(X)

def predict_proba(model, X):
    return model.predict_proba(X)
