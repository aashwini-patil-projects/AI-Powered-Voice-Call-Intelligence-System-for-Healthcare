"""
LLM-based Explanation Generator
Generates human-readable explanations for call quality predictions.
"""

import os
from typing import Dict, Optional
import re


class ExplanationGenerator:
    """
    Generate explanations for call quality predictions.
    Uses OpenAI API with fallback to rule-based explanations.
    """
    
    def __init__(self, api_key: Optional[str] = None, use_openai: bool = False):
        """
        Initialize explanation generator.
        
        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY env variable)
            use_openai: Whether to use OpenAI API (True) or rule-based (False)
        """
        self.use_openai = use_openai
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        
        if self.use_openai:
            try:
                import openai
                self.openai = openai
                if self.api_key:
                    self.openai.api_key = self.api_key
                    print("✓ OpenAI API initialized")
                else:
                    self.use_openai = False
            except ImportError:
                self.use_openai = False
    
    def generate_explanation(self, transcript: str, 
                           prediction: int, 
                           probability: float,
                           features: Dict = None) -> str:
        """
        Generate explanation for prediction.
        
        Args:
            transcript: Call transcript
            prediction: 0 or 1
            probability: Probability score
            features: Optional feature values
            
        Returns:
            Short explanation (2-3 lines)
        """
        if self.use_openai and self.api_key:
            try:
                return self._generate_openai_explanation(transcript, prediction, probability)
            except Exception as e:
                print(f"[WARNING] OpenAI API error: {str(e)}, falling back to rule-based")
                return self._generate_rule_based_explanation(transcript, prediction, probability, features)
        else:
            return self._generate_rule_based_explanation(transcript, prediction, probability, features)
    
    def _generate_openai_explanation(self, transcript: str, 
                                    prediction: int, 
                                    probability: float) -> str:
        """Generate explanation using OpenAI API."""
        
        needs_review = prediction == 1
        
        prompt = f"""You are analyzing a healthcare call transcript to explain why it {'needs' if needs_review else 'does not need'} human review.

Transcript: {transcript[:500]}...

Prediction: {'Needs Review' if needs_review else 'No Review Needed'}
Confidence: {probability:.2%}

Provide a brief 2-3 line explanation of why this call {'needs' if needs_review else 'does not need'} review. Focus on specific issues or positive indicators in the transcript.

Explanation:"""

        response = self.openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a healthcare call quality analyst. Provide concise, specific explanations."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=150,
            temperature=0.7
        )
        
        explanation = response.choices[0].message.content.strip()
        return explanation
    
    def _generate_rule_based_explanation(self, transcript: str, 
                                        prediction: int, 
                                        probability: float,
                                        features: Dict = None) -> str:
        """Generate explanation using rule-based logic."""
        
        needs_review = prediction == 1
        transcript_lower = transcript.lower()
        
        # Detect key issues
        issues = []
        positive_signs = []
        
        # Negative indicators
        if 'stop' in transcript_lower or 'stop calling' in transcript_lower:
            issues.append("patient requested to stop calls")
        
        if 'not interested' in transcript_lower:
            issues.append("patient expressed disinterest")
        
        if 'wrong number' in transcript_lower:
            issues.append("wrong number reported")
        
        if 'confused' in transcript_lower or "don't understand" in transcript_lower:
            issues.append("patient expressed confusion")
        
        if 'side effect' in transcript_lower:
            issues.append("side effects mentioned")
        
        if 'callback' in transcript_lower or 'call back' in transcript_lower:
            issues.append("callback requested")
        
        if 'complaint' in transcript_lower or 'complain' in transcript_lower:
            issues.append("complaint raised")
        
        if 'transfer' in transcript_lower or 'speak to' in transcript_lower:
            issues.append("transfer requested")
        
        # Check for very short calls
        if len(transcript) < 100:
            issues.append("very short call duration")
        
        # Positive indicators
        if 'thank you' in transcript_lower or 'thanks' in transcript_lower:
            positive_signs.append("patient expressed gratitude")
        
        if 'appointment' in transcript_lower and 'confirm' in transcript_lower:
            positive_signs.append("appointment confirmed")
        
        if 'reminder' in transcript_lower and len(issues) == 0:
            positive_signs.append("routine reminder call")
        
        # Generate explanation
        if needs_review:
            if issues:
                main_issues = ', '.join(issues[:2])
                explanation = f"This call likely needs review because the {main_issues}. "
                
                if probability > 0.8:
                    explanation += f"High confidence ({probability:.1%}) indicates significant quality concerns."
                else:
                    explanation += f"Moderate confidence ({probability:.1%}) suggests potential issues requiring verification."
            else:
                explanation = f"This call needs review based on pattern analysis. Confidence: {probability:.1%}. "
                explanation += "Manual verification recommended to identify specific concerns."
        else:
            if positive_signs:
                main_positive = ', '.join(positive_signs[:2])
                explanation = f"This call appears routine with {main_positive}. "
            else:
                explanation = f"This call shows no significant quality issues. "
            
            explanation += f"Low risk score ({probability:.1%}) indicates standard interaction without concerns."
        
        return explanation


def explain_prediction(transcript: str, 
                      prediction: int, 
                      probability: float,
                      api_key: Optional[str] = None) -> str:
    """
    Simple function to generate explanation.
    
    Args:
        transcript: Call transcript
        prediction: 0 or 1
        probability: Probability score
        api_key: OpenAI API key (optional)
        
    Returns:
        Explanation string
        
    Example:
        >>> explanation = explain_prediction(transcript, 1, 0.95)
        >>> print(explanation)
    """
    generator = ExplanationGenerator(api_key=api_key)
    return generator.generate_explanation(transcript, prediction, probability)


if __name__ == '__main__':
    print("="*60)
    print("EXPLANATION GENERATOR - DEMO")
    print("="*60)
    
    # Example 1: Call needing review
    print("\n--- Example 1: Call Needing Review ---")
    transcript1 = "[AGENT] Hello, this is a reminder about your medication. [USER] Stop calling me! I'm not interested in this."
    prediction1 = 1
    probability1 = 0.95
    
    generator = ExplanationGenerator(use_openai=False)  # Use rule-based for demo
    explanation1 = generator.generate_explanation(transcript1, prediction1, probability1)
    
    print(f"Transcript: {transcript1}")
    print(f"Prediction: {prediction1} (Needs Review)")
    print(f"Probability: {probability1:.2%}")
    print(f"\nExplanation:")
    print(explanation1)
    
    # Example 2: Normal call
    print("\n--- Example 2: Normal Call ---")
    transcript2 = "[AGENT] Hello, this is a reminder about your appointment on Monday at 2 PM. [USER] Thank you for the reminder. I'll be there."
    prediction2 = 0
    probability2 = 0.05
    
    explanation2 = generator.generate_explanation(transcript2, prediction2, probability2)
    
    print(f"Transcript: {transcript2}")
    print(f"Prediction: {prediction2} (No Review)")
    print(f"Probability: {probability2:.2%}")
    print(f"\nExplanation:")
    print(explanation2)
    
    # Example 3: Using simple function
    print("\n--- Example 3: Simple Function ---")
    transcript3 = "[AGENT] Can you confirm your medication? [USER] I'm confused about the side effects. Can someone call me back?"
    explanation3 = explain_prediction(transcript3, 1, 0.87)
    
    print(f"Transcript: {transcript3}")
    print(f"\nExplanation:")
    print(explanation3)
    
    print("\n" + "="*60)
    print("\nTo use OpenAI API:")
    print("  1. Install: pip install openai")
    print("  2. Set API key: export OPENAI_API_KEY='your-key'")
    print("  3. Run with use_openai=True")
    print("="*60)
