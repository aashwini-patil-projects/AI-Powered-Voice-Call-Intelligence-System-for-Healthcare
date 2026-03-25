#!/usr/bin/env python3
"""Test examples for Call Quality Auto-Flagger"""

import sys
import io
from inference import CallPredictor

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def print_result(name, result):
    """Print formatted result"""
    flag = "FLAGGED" if result['needs_review'] else "NO FLAG"
    prob = result['probability'] * 100
    
    print(f"\n{'='*60}")
    print(f"Test: {name}")
    print(f"{'='*60}")
    print(f"Result: {flag}")
    print(f"Probability: {prob:.1f}%")
    print(f"Confidence: {result['confidence']}")
    print(f"Metadata: {result['metadata_source']}")

def main():
    predictor = CallPredictor()
    
    # Test 1: Normal call
    print_result("Normal Call", predictor.predict_call(
        transcript="[AGENT] Hello, this is a reminder about your appointment. [USER] Yes, thank you. I'll be there.",
        auto_estimate=True
    ))
    
    # Test 2: Opt-out request
    print_result("Opt-Out Request", predictor.predict_call(
        transcript="[USER] please stop calling this",
        auto_estimate=True
    ))
    
    # Test 3: Audio issues
    print_result("Audio Quality Issues", predictor.predict_call(
        transcript="[AGENT] Hello, can you hear me? [USER] What? I can't understand you. [USER] This connection is terrible.",
        auto_estimate=True
    ))
    
    # Test 4: Wrong number
    print_result("Wrong Number", predictor.predict_call(
        transcript="[AGENT] Is this John? [USER] No, wrong number. [AGENT] Sorry.",
        auto_estimate=True
    ))
    
    # Test 5: Confused patient
    print_result("Confused Patient", predictor.predict_call(
        transcript="[AGENT] Do you remember your appointment? [USER] What appointment? I don't know what you're talking about.",
        auto_estimate=True
    ))
    
    # Test 6: Quick hang-up
    print_result("Quick Hang-Up", predictor.predict_call(
        transcript="[AGENT] Hello? [USER] [silence]",
        auto_estimate=True
    ))
    
    print(f"\n{'='*60}")
    print("All tests completed!")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
