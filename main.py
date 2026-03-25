from src.preprocess import load_data, clean_data, explore_data
from src.features import create_features
from src.train import train_model
from src.evaluate import evaluate_model
from src.predict import generate_predictions, create_submission
from src.validate import validate_submission
import joblib
import pandas as pd

def main():
    train_df = load_data('data/csv/hackathon_train.csv')
    val_df = load_data('data/csv/hackathon_val.csv')
    test_df = load_data('data/csv/hackathon_test.csv')
    
    explore_data(train_df, 'Training Data')
    explore_data(val_df, 'Validation Data')
    
    train_df = clean_data(train_df)
    val_df = clean_data(val_df)
    test_df = clean_data(test_df)
    
    X_train = create_features(train_df)
    X_val = create_features(val_df)
    X_test = create_features(test_df)
    y_train = train_df['has_ticket']
    y_val = val_df['has_ticket']
    
    X_val = X_val[X_train.columns]
    X_test = X_test[X_train.columns]
    
    print(f"\nX_train shape: {X_train.shape}")
    print(f"X_val shape: {X_val.shape}")
    print(f"X_test shape: {X_test.shape}")
    print(f"Feature columns: {X_train.columns.tolist()}")
    print(f"\ny_train distribution:\n{y_train.value_counts()}")
    print(f"\ny_val distribution:\n{y_val.value_counts()}")
    
    print("\nTraining XGBoost model...")
    model = train_model(X_train, y_train)
    
    train_score = model.score(X_train, y_train)
    val_score = model.score(X_val, y_val)
    
    print(f"\nTrain accuracy: {train_score:.4f}")
    print(f"Validation accuracy: {val_score:.4f}")
    
    best_threshold, y_probs = evaluate_model(model, X_val, y_val)
    
    joblib.dump(model, 'models/model.pkl')
    joblib.dump({'threshold': best_threshold}, 'models/threshold.pkl')
    joblib.dump({'feature_columns': X_train.columns.tolist()}, 'models/feature_columns.pkl')
    print("\nModel saved to models/model.pkl")
    print(f"Best threshold ({best_threshold}) saved to models/threshold.pkl")
    print(f"Feature columns saved to models/feature_columns.pkl")
    
    print("\n" + "="*60)
    print("GENERATING TEST PREDICTIONS")
    print("="*60)
    
    predictions_df = generate_predictions(model, X_test, test_df, best_threshold)
    predictions_df.to_csv('outputs/predictions.csv', index=False)
    print(f"\nPredictions saved to outputs/predictions.csv")
    print(f"Total predictions: {len(predictions_df)}")
    print(f"Flagged for review: {predictions_df['predicted_ticket'].sum()}")
    
    submission_df = create_submission(predictions_df)
    submission_df.to_csv('outputs/submission.csv', index=False)
    print(f"\nSubmission file saved to outputs/submission.csv")
    print(f"Submission shape: {submission_df.shape}")
    print(f"\nPrediction Distribution:")
    print(submission_df['predicted_ticket'].value_counts())
    print(f"\nSubmission preview:")
    print(submission_df.head(10))
    
    validate_submission(submission_df, test_df)

if __name__ == '__main__':
    main()
