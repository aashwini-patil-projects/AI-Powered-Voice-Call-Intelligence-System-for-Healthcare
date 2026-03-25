from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
import joblib

def train_model(X_train, y_train):
    # Calculate optimal scale_pos_weight
    neg_count = (y_train == 0).sum()
    pos_count = (y_train == 1).sum()
    scale_pos_weight = neg_count / pos_count
    
    print(f"\nClass distribution: Negative={neg_count}, Positive={pos_count}")
    print(f"Calculated scale_pos_weight: {scale_pos_weight:.2f}")
    
    model = XGBClassifier(
        n_estimators=500,
        max_depth=7,
        learning_rate=0.05,
        min_child_weight=1,
        subsample=0.8,
        colsample_bytree=0.8,
        scale_pos_weight=scale_pos_weight,
        random_state=42,
        eval_metric='logloss'
    )
    model.fit(X_train, y_train)
    return model
