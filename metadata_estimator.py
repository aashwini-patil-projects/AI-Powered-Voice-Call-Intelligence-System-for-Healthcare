"""
Smart Metadata Estimator
Automatically estimates call metadata from transcript when not provided.
"""

import re

def estimate_metadata_from_transcript(transcript: str) -> dict:
    """
    Intelligently estimate call metadata from transcript text.
    
    Args:
        transcript: Call transcript text
        
    Returns:
        Dictionary with estimated metadata:
        - call_duration: Estimated duration in seconds
        - whisper_mismatch_count: Estimated transcription quality issues
        - response_completeness: Estimated response completeness
    """
    
    # Count turns and words
    agent_turns = len(re.findall(r'\[AGENT\]', transcript, re.IGNORECASE))
    user_turns = len(re.findall(r'\[USER\]', transcript, re.IGNORECASE))
    total_turns = agent_turns + user_turns
    
    words = transcript.split()
    word_count = len(words)
    
    # Extract user responses only
    user_parts = re.findall(r'\[USER\](.*?)(?=\[AGENT\]|\[USER\]|$)', transcript, re.IGNORECASE | re.DOTALL)
    user_text = ' '.join(user_parts).strip()
    user_word_count = len(user_text.split())
    
    # ===== 1. ESTIMATE CALL DURATION =====
    # Average speaking rate: 150 words per minute = 2.5 words per second
    # Add time for pauses between turns
    estimated_duration = (word_count / 2.5) + (total_turns * 2)  # 2 seconds pause per turn
    estimated_duration = max(5.0, min(600.0, estimated_duration))  # Clamp between 5-600 seconds
    
    # ===== 2. ESTIMATE WHISPER MISMATCHES (Audio Quality) =====
    # Look for indicators of poor audio quality in transcript
    audio_issue_keywords = [
        r'\bwhat\b', r'\bhuh\b', r'\bpardon\b', r'\brepeat\b',
        r'\bcan\'?t hear\b', r'\bhear me\b', r'\bconnection\b',
        r'\bbreaking up\b', r'\bstatic\b', r'\bnoise\b',
        r'\blouder\b', r'\bspeak up\b', r'\bgarbled\b',
        r'\bmuffled\b', r'\becho\b', r'\bfuzzy\b'
    ]
    
    mismatch_count = 0
    transcript_lower = transcript.lower()
    
    for keyword in audio_issue_keywords:
        matches = len(re.findall(keyword, transcript_lower))
        mismatch_count += matches
    
    # Additional indicators
    if 'terrible' in transcript_lower and ('connection' in transcript_lower or 'audio' in transcript_lower):
        mismatch_count += 2
    
    if '?' in transcript and transcript.count('?') > 3:  # Many questions = confusion
        mismatch_count += 1
    
    # Cap at reasonable maximum
    mismatch_count = min(mismatch_count, 10)
    
    # ===== 3. ESTIMATE RESPONSE COMPLETENESS =====
    # Based on user engagement and response quality
    
    # Factor 1: User participation ratio
    if total_turns > 0:
        user_participation = user_turns / total_turns
    else:
        user_participation = 0.0
    
    # Factor 2: User response length (engaged users give longer responses)
    if user_word_count > 0:
        avg_user_words_per_turn = user_word_count / max(user_turns, 1)
    else:
        avg_user_words_per_turn = 0
    
    # Factor 3: Check for disengagement keywords
    disengagement_keywords = [
        r'\bnot interested\b', r'\bdon\'?t know\b', r'\bmaybe\b',
        r'\bconfused\b', r'\bunsure\b', r'\bguess\b',
        r'\bnot sure\b', r'\bwhatever\b', r'\bbye\b',
        r'\bhang up\b', r'\bgotta go\b', r'\bin a hurry\b'
    ]
    
    disengagement_score = 0
    for keyword in disengagement_keywords:
        if re.search(keyword, user_text.lower()):
            disengagement_score += 0.15
    
    # Factor 4: Check for positive engagement
    engagement_keywords = [
        r'\byes\b', r'\bokay\b', r'\bsure\b', r'\bthank\b',
        r'\bconfirm\b', r'\bagree\b', r'\bunderstand\b',
        r'\bgot it\b', r'\bsounds good\b'
    ]
    
    engagement_score = 0
    for keyword in engagement_keywords:
        if re.search(keyword, user_text.lower()):
            engagement_score += 0.1
    
    # Calculate completeness
    completeness = 0.5  # Start at neutral
    
    # Adjust based on participation
    completeness += (user_participation - 0.5) * 0.4  # ±0.2
    
    # Adjust based on response length
    if avg_user_words_per_turn > 10:
        completeness += 0.2
    elif avg_user_words_per_turn > 5:
        completeness += 0.1
    elif avg_user_words_per_turn < 2:
        completeness -= 0.2
    
    # Adjust based on engagement
    completeness += engagement_score
    completeness -= disengagement_score
    
    # Special cases
    if user_turns == 0:  # No user response at all
        completeness = 0.0
    elif user_turns == 1 and user_word_count < 3:  # Single word response
        completeness = 0.2
    
    # Clamp between 0 and 1
    completeness = max(0.0, min(1.0, completeness))
    
    return {
        'call_duration': round(estimated_duration, 1),
        'whisper_mismatch_count': int(mismatch_count),
        'response_completeness': round(completeness, 2)
    }


def get_estimation_confidence(transcript: str) -> str:
    """
    Determine confidence level of metadata estimation.
    
    Args:
        transcript: Call transcript text
        
    Returns:
        Confidence level: 'High', 'Medium', or 'Low'
    """
    word_count = len(transcript.split())
    turn_count = len(re.findall(r'\[(AGENT|USER)\]', transcript, re.IGNORECASE))
    
    # More data = higher confidence
    if word_count > 100 and turn_count > 6:
        return 'High'
    elif word_count > 50 and turn_count > 3:
        return 'Medium'
    else:
        return 'Low'


if __name__ == '__main__':
    # Test the estimator
    print("="*70)
    print("METADATA ESTIMATOR - TEST CASES")
    print("="*70)
    
    # Test 1: Normal call
    print("\n--- Test 1: Normal Call ---")
    transcript1 = "[AGENT] Hello, this is a reminder about your appointment on Monday at 2 PM. Can you confirm you'll be attending? [USER] Yes, thank you for the reminder. I'll be there. [AGENT] Great! We look forward to seeing you. Have a nice day. [USER] Thank you, you too!"
    meta1 = estimate_metadata_from_transcript(transcript1)
    conf1 = get_estimation_confidence(transcript1)
    print(f"Transcript: {transcript1[:80]}...")
    print(f"Estimated Duration: {meta1['call_duration']}s")
    print(f"Estimated Mismatches: {meta1['whisper_mismatch_count']}")
    print(f"Estimated Completeness: {meta1['response_completeness']}")
    print(f"Confidence: {conf1}")
    
    # Test 2: Audio quality issues
    print("\n--- Test 2: Audio Quality Issues ---")
    transcript2 = "[AGENT] Hello, can you hear me? [USER] What? I can't understand you. [AGENT] Let me repeat... Can you hear me now? [USER] Still can't hear properly. This connection is terrible."
    meta2 = estimate_metadata_from_transcript(transcript2)
    conf2 = get_estimation_confidence(transcript2)
    print(f"Transcript: {transcript2[:80]}...")
    print(f"Estimated Duration: {meta2['call_duration']}s")
    print(f"Estimated Mismatches: {meta2['whisper_mismatch_count']}")
    print(f"Estimated Completeness: {meta2['response_completeness']}")
    print(f"Confidence: {conf2}")
    
    # Test 3: Stop calling
    print("\n--- Test 3: Stop Calling ---")
    transcript3 = "[AGENT] Hello, this is a reminder about your medication. [USER] Stop calling me! I'm not interested. [AGENT] I understand. [USER] Remove me from your list!"
    meta3 = estimate_metadata_from_transcript(transcript3)
    conf3 = get_estimation_confidence(transcript3)
    print(f"Transcript: {transcript3[:80]}...")
    print(f"Estimated Duration: {meta3['call_duration']}s")
    print(f"Estimated Mismatches: {meta3['whisper_mismatch_count']}")
    print(f"Estimated Completeness: {meta3['response_completeness']}")
    print(f"Confidence: {conf3}")
    
    # Test 4: Confused patient
    print("\n--- Test 4: Confused Patient ---")
    transcript4 = "[AGENT] Do you have any questions about your medication? [USER] I'm confused about the side effects. I don't know if I should take it. [AGENT] I understand your concern. [USER] I'm not sure what to do."
    meta4 = estimate_metadata_from_transcript(transcript4)
    conf4 = get_estimation_confidence(transcript4)
    print(f"Transcript: {transcript4[:80]}...")
    print(f"Estimated Duration: {meta4['call_duration']}s")
    print(f"Estimated Mismatches: {meta4['whisper_mismatch_count']}")
    print(f"Estimated Completeness: {meta4['response_completeness']}")
    print(f"Confidence: {conf4}")
    
    # Test 5: Quick hang-up
    print("\n--- Test 5: Quick Hang-up ---")
    transcript5 = "[AGENT] Hello? [USER] Wrong number. *click*"
    meta5 = estimate_metadata_from_transcript(transcript5)
    conf5 = get_estimation_confidence(transcript5)
    print(f"Transcript: {transcript5[:80]}...")
    print(f"Estimated Duration: {meta5['call_duration']}s")
    print(f"Estimated Mismatches: {meta5['whisper_mismatch_count']}")
    print(f"Estimated Completeness: {meta5['response_completeness']}")
    print(f"Confidence: {conf5}")
    
    print("\n" + "="*70)
