"""
Inference module for single call prediction.
Applies same preprocessing and feature engineering as training pipeline.
"""

import joblib
import pandas as pd
import numpy as np
from typing import Dict, Tuple
from src.preprocess import clean_data
from src.features import create_features
from metadata_estimator import estimate_metadata_from_transcript


class CallPredictor:
    """
    Predictor class for healthcare call quality assessment.
    Loads trained model and applies consistent preprocessing.
    """
    
    def __init__(self, model_path: str = 'models/model.pkl', 
                 threshold_path: str = 'models/threshold.pkl',
                 feature_columns_path: str = 'models/feature_columns.pkl'):
        """
        Initialize predictor with saved model and configuration.
        
        Args:
            model_path: Path to trained XGBoost model
            threshold_path: Path to optimal threshold
            feature_columns_path: Path to feature column order
        """
        self.model = joblib.load(model_path)
        self.threshold_data = joblib.load(threshold_path)
        self.threshold = self.threshold_data['threshold']
        self.feature_data = joblib.load(feature_columns_path)
        self.feature_columns = self.feature_data['feature_columns']
        
    def predict_call(self, transcript: str, 
                     call_duration: float = None,
                     whisper_mismatch_count: int = None,
                     response_completeness: float = None,
                     auto_estimate: bool = True) -> Dict:
        """
        Predict whether a call needs human review.
        
        Args:
            transcript: Call transcript text
            call_duration: Duration of call in seconds (optional)
            whisper_mismatch_count: Number of whisper mismatches (optional)
            response_completeness: Response completeness score 0-1 (optional)
            auto_estimate: If True, estimate missing metadata from transcript (default: True)
            
        Returns:
            Dictionary containing:
                - prediction: 0 (no review) or 1 (needs review)
                - probability: Probability score (0-1)
                - needs_review: Boolean flag
                - confidence: Confidence level (Low/Medium/High)
                - metadata_source: 'provided' or 'estimated'
        """
        # Auto-estimate metadata if not provided and auto_estimate is True
        metadata_source = 'provided'
        if auto_estimate and (call_duration is None or whisper_mismatch_count is None or response_completeness is None):
            estimated = estimate_metadata_from_transcript(transcript)
            if call_duration is None:
                call_duration = estimated['call_duration']
                metadata_source = 'estimated'
            if whisper_mismatch_count is None:
                whisper_mismatch_count = estimated['whisper_mismatch_count']
                metadata_source = 'estimated'
            if response_completeness is None:
                response_completeness = estimated['response_completeness']
                metadata_source = 'estimated'
        
        # Create DataFrame with call data
        call_data = self._prepare_call_data(
            transcript, 
            call_duration, 
            whisper_mismatch_count, 
            response_completeness
        )
        
        # Apply preprocessing
        call_data = clean_data(call_data)
        
        # Engineer features
        features = create_features(call_data)
        
        # Ensure feature order matches training
        features = features[self.feature_columns]
        
        # Get prediction probability
        probability = self.model.predict_proba(features)[0, 1]
        
        # Apply threshold
        prediction = int(probability >= self.threshold)
        
        # Apply rule-based override
        if features['high_mismatch_flag'].values[0] == 1 or features['contains_stop_calling'].values[0] == 1:
            prediction = 1
        
        # Determine confidence level
        confidence = self._get_confidence_level(probability)
        
        return {
            'prediction': prediction,
            'probability': float(probability),
            'needs_review': bool(prediction),
            'confidence': confidence,
            'threshold_used': self.threshold,
            'metadata_source': metadata_source,
            'metadata_used': {
                'call_duration': call_duration,
                'whisper_mismatch_count': whisper_mismatch_count,
                'response_completeness': response_completeness
            }
        }
    
    def _prepare_call_data(self, transcript: str, 
                          call_duration: float,
                          whisper_mismatch_count: int,
                          response_completeness: float) -> pd.DataFrame:
        """
        Prepare call data as DataFrame with default values.
        
        Args:
            transcript: Call transcript text
            call_duration: Duration in seconds
            whisper_mismatch_count: Mismatch count
            response_completeness: Completeness score
            
        Returns:
            DataFrame with call data
        """
        # Set defaults if not provided
        if call_duration is None:
            call_duration = 60.0  # Default 60 seconds
        if whisper_mismatch_count is None:
            whisper_mismatch_count = 0
        if response_completeness is None:
            response_completeness = 1.0
        
        data = {
            'call_id': ['inference_call'],
            'transcript_text': [transcript],
            'call_duration': [call_duration],
            'whisper_mismatch_count': [whisper_mismatch_count],
            'response_completeness': [response_completeness]
        }
        
        return pd.DataFrame(data)
    
    def _get_confidence_level(self, probability: float) -> str:
        """
        Determine confidence level based on probability distance from threshold.
        
        Args:
            probability: Prediction probability
            
        Returns:
            Confidence level: 'Low', 'Medium', or 'High'
        """
        distance = abs(probability - self.threshold)
        
        if distance >= 0.3:
            return 'High'
        elif distance >= 0.15:
            return 'Medium'
        else:
            return 'Low'
    
    def predict_batch(self, calls: list) -> list:
        """
        Predict multiple calls at once.
        
        Args:
            calls: List of dictionaries with call data
                   Each dict should have: transcript, call_duration, 
                   whisper_mismatch_count, response_completeness
                   
        Returns:
            List of prediction dictionaries
        """
        results = []
        for call in calls:
            result = self.predict_call(
                transcript=call.get('transcript', ''),
                call_duration=call.get('call_duration'),
                whisper_mismatch_count=call.get('whisper_mismatch_count'),
                response_completeness=call.get('response_completeness')
            )
            result['call_id'] = call.get('call_id', f'call_{len(results)}')
            results.append(result)
        
        return results


def predict_call(transcript: str, 
                 call_duration: float = None,
                 whisper_mismatch_count: int = None,
                 response_completeness: float = None) -> Tuple[int, float]:
    """
    Standalone function for single call prediction.
    
    Args:
        transcript: Call transcript text
        call_duration: Duration of call in seconds (optional)
        whisper_mismatch_count: Number of whisper mismatches (optional)
        response_completeness: Response completeness score 0-1 (optional)
        
    Returns:
        Tuple of (prediction, probability)
            - prediction: 0 (no review) or 1 (needs review)
            - probability: Probability score (0-1)
    """
    predictor = CallPredictor()
    result = predictor.predict_call(
        transcript, 
        call_duration, 
        whisper_mismatch_count, 
        response_completeness
    )
    return result['prediction'], result['probability']


if __name__ == '__main__':
    # Example usage
    print("="*60)
    print("CALL QUALITY PREDICTOR - INFERENCE DEMO")
    print("="*60)
    
    # Initialize predictor
    predictor = CallPredictor()
    
    # Example 1: Normal call
    print("\n--- Example 1: Normal Call ---")
    transcript1 = "[AGENT] Hello, this is a reminder about your appointment. [USER] Yes, thank you. [AGENT] Great, see you then."
    result1 = predictor.predict_call(
        transcript=transcript1,
        call_duration=45.0,
        whisper_mismatch_count=0,
        response_completeness=1.0
    )
    print(f"Transcript: {transcript1[:80]}...")
    print(f"Prediction: {result1['prediction']} (Needs Review: {result1['needs_review']})")
    print(f"Probability: {result1['probability']:.4f}")
    print(f"Confidence: {result1['confidence']}")
    
    # Example 2: Problematic call
    print("\n--- Example 2: Problematic Call ---")
    transcript2 = "[AGENT] Hello? [USER] Stop calling me! I'm not interested. [AGENT] I understand. [USER] Wrong number!"
    result2 = predictor.predict_call(
        transcript=transcript2,
        call_duration=15.0,
        whisper_mismatch_count=3,
        response_completeness=0.2
    )
    print(f"Transcript: {transcript2[:80]}...")
    print(f"Prediction: {result2['prediction']} (Needs Review: {result2['needs_review']})")
    print(f"Probability: {result2['probability']:.4f}")
    print(f"Confidence: {result2['confidence']}")
    
    # Example 3: Using standalone function
    print("\n--- Example 3: Standalone Function ---")
    transcript3 = "[AGENT] Can you confirm your medication? [USER] I'm confused about the side effects."
    prediction, probability = predict_call(
        transcript=transcript3,
        call_duration=90.0,
        whisper_mismatch_count=1,
        response_completeness=0.8
    )
    print(f"Transcript: {transcript3[:80]}...")
    print(f"Prediction: {prediction}")
    print(f"Probability: {probability:.4f}")
    
    # Example 4: Batch prediction
    print("\n--- Example 4: Batch Prediction ---")
    calls = [
        {
            'call_id': 'call_001',
            'transcript': '[AGENT] Appointment reminder. [USER] Thank you.',
            'call_duration': 30.0,
            'whisper_mismatch_count': 0,
            'response_completeness': 1.0
        },
        {
            'call_id': 'call_002',
            'transcript': '[AGENT] Hello? [USER] Stop! Wrong number!',
            'call_duration': 10.0,
            'whisper_mismatch_count': 2,
            'response_completeness': 0.0
        }
    ]
    
    batch_results = predictor.predict_batch(calls)
    for result in batch_results:
        print(f"\nCall ID: {result['call_id']}")
        print(f"  Needs Review: {result['needs_review']}")
        print(f"  Probability: {result['probability']:.4f}")
        print(f"  Confidence: {result['confidence']}")
    
    print("\n" + "="*60)
