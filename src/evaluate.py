from sklearn.metrics import f1_score, recall_score, precision_score, classification_report
import numpy as np

def evaluate_model(model, X_val, y_val, thresholds=[0.4, 0.5, 0.6, 0.7]):
    y_probs = model.predict_proba(X_val)[:, 1]
    
    print("\n" + "="*60)
    print("MODEL EVALUATION - THRESHOLD COMPARISON")
    print("="*60)
    
    best_threshold = 0.5
    best_f1 = 0
    
    for threshold in thresholds:
        y_pred = (y_probs >= threshold).astype(int)
        
        f1 = f1_score(y_val, y_pred)
        recall = recall_score(y_val, y_pred)
        precision = precision_score(y_val, y_pred)
        
        print(f"\nThreshold: {threshold}")
        print(f"  F1 Score:  {f1:.4f}")
        print(f"  Recall:    {recall:.4f}")
        print(f"  Precision: {precision:.4f}")
        
        if f1 > best_f1:
            best_f1 = f1
            best_threshold = threshold
            best_recall = recall
            best_precision = precision
    
    print("\n" + "="*60)
    print(f"BEST THRESHOLD: {best_threshold} (F1 Score: {best_f1:.4f})")
    print("="*60)
    
    y_pred_best = (y_probs >= best_threshold).astype(int)
    print("\nClassification Report (Best Threshold):")
    print(classification_report(y_val, y_pred_best))
    
    return best_threshold, y_probs
