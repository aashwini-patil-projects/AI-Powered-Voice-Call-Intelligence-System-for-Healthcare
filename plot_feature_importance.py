import joblib
import matplotlib.pyplot as plt
import pandas as pd

model = joblib.load('models/model.pkl')
feature_data = joblib.load('models/feature_columns.pkl')
feature_names = feature_data['feature_columns']

importances = model.feature_importances_
feature_importance_df = pd.DataFrame({
    'feature': feature_names,
    'importance': importances
}).sort_values('importance', ascending=False).head(10)

plt.figure(figsize=(10, 6))
plt.barh(range(len(feature_importance_df)), feature_importance_df['importance'])
plt.yticks(range(len(feature_importance_df)), feature_importance_df['feature'])
plt.xlabel('Importance')
plt.title('Top 10 Feature Importances - XGBoost Model')
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig('outputs/feature_importances.png', dpi=300, bbox_inches='tight')
print("Feature importances saved to outputs/feature_importances.png")
print("\nTop 10 Features:")
print(feature_importance_df.to_string(index=False))
