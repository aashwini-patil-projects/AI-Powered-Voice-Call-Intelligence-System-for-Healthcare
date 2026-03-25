import pandas as pd

def validate_submission(submission_df, test_df):
    print("\n" + "="*60)
    print("SUBMISSION VALIDATION")
    print("="*60)
    
    checks_passed = True
    
    # Check 1: Row count matches test dataset
    test_rows = len(test_df)
    submission_rows = len(submission_df)
    if submission_rows == test_rows:
        print(f"[PASS] Row count matches: {submission_rows} rows")
    else:
        print(f"[FAIL] Row count mismatch: Expected {test_rows}, got {submission_rows}")
        checks_passed = False
    
    # Check 2: No missing values
    missing_count = submission_df.isnull().sum().sum()
    if missing_count == 0:
        print(f"[PASS] No missing values")
    else:
        print(f"[FAIL] Missing values found: {missing_count}")
        print(submission_df.isnull().sum())
        checks_passed = False
    
    # Check 3: Correct column names
    expected_columns = ['call_id', 'predicted_ticket']
    actual_columns = submission_df.columns.tolist()
    if actual_columns == expected_columns:
        print(f"[PASS] Correct column names: {actual_columns}")
    else:
        print(f"[FAIL] Column name mismatch: Expected {expected_columns}, got {actual_columns}")
        checks_passed = False
    
    # Check 4: No extra columns
    if len(actual_columns) == 2:
        print(f"[PASS] No extra columns")
    else:
        print(f"[FAIL] Extra columns found: {len(actual_columns)} columns instead of 2")
        checks_passed = False
    
    # Check 5: predicted_ticket is boolean
    if submission_df['predicted_ticket'].dtype == bool:
        print(f"[PASS] predicted_ticket is boolean type")
    else:
        print(f"[FAIL] predicted_ticket type is {submission_df['predicted_ticket'].dtype}, expected bool")
        checks_passed = False
    
    print("\n" + "="*60)
    if checks_passed:
        print("[PASS] ALL VALIDATION CHECKS PASSED")
    else:
        print("[FAIL] SOME VALIDATION CHECKS FAILED")
    print("="*60)
    
    return checks_passed
