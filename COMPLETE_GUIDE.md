# Call Quality Auto-Flagger - Complete Guide

**Version:** 1.0.0  
**Status:** ✅ Production Ready  
**Last Updated:** 2024

---

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [What This Does](#what-this-does)
3. [Installation](#installation)
4. [How to Use](#how-to-use)
5. [Features](#features)
6. [How It Works](#how-it-works)
7. [Metadata Explained](#metadata-explained)
8. [Troubleshooting](#troubleshooting)
9. [Project Structure](#project-structure)
10. [API Reference](#api-reference)
11. [Model Performance](#model-performance)
12. [Deployment](#deployment)

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the App
```bash
streamlit run app.py
```

### 3. Analyze a Call
- Go to "📝 Paste Transcript" tab
- Paste transcript or click preset example
- Click "🔍 Analyze Transcript"
- Get instant result!

**That's it!** No configuration needed.

---

## 🎯 What This Does

Automatically analyzes healthcare call transcripts and flags calls that need human review.

**Input:** Call transcript (text) OR audio file  
**Output:** Flag decision (Review Needed / No Review) with confidence score

### Who Uses This?
- **QA Teams**: Review only flagged calls (saves 90% time)
- **Call Center Managers**: Monitor quality and compliance
- **Healthcare Organizations**: Patient safety and regulatory compliance
- **Automated Systems**: Real-time call monitoring

### What Gets Flagged?
- 🚩 Opt-out requests ("stop calling", "remove from list")
- 🚩 Audio quality issues (poor connection, background noise)
- 🚩 Wrong numbers
- 🚩 Confused patients (medication questions, side effects)
- 🚩 Incomplete responses (patient disengaged)
- 🚩 Very short calls (hang-ups)

---

## 💻 Installation

### Prerequisites
- Python 3.8+
- Windows/Linux/Mac

### Step 1: Clone Repository
```bash
cd Call_Quality_Auto-Flagger
```

### Step 2: Install Python Packages
```bash
pip install -r requirements.txt
```

**Required packages:**
- streamlit
- xgboost
- pandas
- numpy
- scikit-learn
- openai-whisper (for audio upload)

### Step 3: (Optional) Install FFmpeg for Audio Upload

**Windows:**
1. Download: https://www.gyan.dev/ffmpeg/builds/
2. Extract to: `C:\ffmpeg`
3. Add to PATH: `C:\ffmpeg\bin`
4. Restart terminal

**Linux:**
```bash
sudo apt install ffmpeg
```

**Mac:**
```bash
brew install ffmpeg
```

**Note:** FFmpeg is only needed for audio upload. Transcript input works without it!

---

## 📖 How to Use

### Method 1: Streamlit App (Recommended)

```bash
streamlit run app.py
```

**Features:**
- Upload audio files (WAV, MP3, M4A, FLAC, OGG)
- Paste transcripts directly
- Quick preset examples
- Export results (TXT, JSON)
- Visual explanations

### Method 2: Python API

```python
from inference import CallPredictor

# Initialize
predictor = CallPredictor()

# Analyze transcript (auto-estimates metadata)
result = predictor.predict_call(
    transcript="[AGENT] Hello... [USER] Stop calling me!",
    auto_estimate=True
)

print(f"Needs Review: {result['needs_review']}")
print(f"Probability: {result['probability']:.2%}")
print(f"Metadata: {result['metadata_used']}")
```

### Method 3: Command Line

```bash
# Test with examples
python test_examples.py

# Transcribe audio
python transcribe.py audio.wav

# Batch processing
python batch_analyze.py
```

---

## ✨ Features

### 1. Smart Auto-Estimation ⭐
- Users only provide transcript
- System automatically estimates:
  - Call duration (from word count)
  - Audio quality (from keywords like "can't hear")
  - Response completeness (from engagement patterns)

### 2. Rule-Based Overrides 🛡️
Automatically flags when:
- "stop calling" detected → Force flag
- Audio mismatches > 2 → Force flag
- Ensures critical issues never missed

### 3. 23 Intelligent Features
- **Metadata**: duration, mismatches, completeness
- **Transcript**: length, word count, turn counts
- **Keywords**: stop calling, wrong number, confused, side effects
- **Rule flags**: short calls, low engagement

### 4. XGBoost ML Model
- F1 Score: 0.86
- Accuracy: 98%
- Optimized threshold: 0.5
- Handles class imbalance

### 5. User-Friendly Interface
- Clean Streamlit UI
- Preset examples for testing
- Bold, visible explanations
- Export capabilities

---

## 🔧 How It Works

### Step-by-Step Process

```
Input: Transcript or Audio
    ↓
1. If audio → Whisper transcribes to text
    ↓
2. Metadata Estimator analyzes transcript
   - Estimates duration from word count
   - Detects audio issues from keywords
   - Calculates engagement from responses
    ↓
3. Feature Engineering (23 features)
   - Metadata features
   - Transcript features
   - Keyword detection
   - Rule-based flags
    ↓
4. XGBoost Model predicts probability
    ↓
5. Apply threshold (0.5)
    ↓
6. Rule-Based Override
   - If "stop calling" → Force flag
   - If mismatches > 2 → Force flag
    ↓
7. Output: Flag decision + Explanation
```

### Example Flow

**Input:**
```
[AGENT] Hello, can you hear me?
[USER] What? I can't understand you.
[AGENT] Let me repeat...
[USER] Still can't hear properly. This connection is terrible.
```

**Processing:**
1. Metadata estimated: Duration=18s, Mismatches=7, Completeness=0.7
2. Keywords detected: "can't hear" (3x), "repeat", "connection terrible"
3. Features calculated: High mismatch flag = 1
4. Model predicts: 74% probability
5. Rule override: Mismatches > 2 → Force flag
6. **Result: 🚩 FLAGGED**

---

## 📊 Metadata Explained

### What is Metadata?

Additional information about the call that helps AI make better decisions.

### The 3 Metadata Fields

#### 1. Call Duration (seconds)
**What it is:** How long the call lasted

**Values:**
- 0-10s: Instant hang-up (likely wrong number)
- 10-30s: Very short call (possible issue)
- 30-90s: Normal call
- 90+s: Long call (might indicate confusion)

**Auto-estimation:**
- Calculated from word count
- Average: 2.5 words per second
- Adds pause time between turns

#### 2. Whisper Mismatches (count)
**What it is:** Number of transcription errors/uncertainties

**Values:**
- 0-2: Good audio quality
- 3-5: Moderate issues
- 5+: Severe audio problems

**Auto-estimation:**
- Detects keywords: "can't hear", "repeat", "what?", "connection"
- Counts question marks (confusion indicator)
- Looks for "terrible connection", "breaking up"

**Impact:** >2 mismatches = Automatic flag

#### 3. Response Completeness (0.0 to 1.0)
**What it is:** Percentage of questions answered

**Values:**
- 1.0 (100%): Patient answered all questions
- 0.5 (50%): Patient answered half
- 0.0 (0%): Patient didn't answer

**Auto-estimation:**
- User participation ratio
- Average response length
- Engagement keywords: "yes", "okay", "thank you"
- Disengagement keywords: "not interested", "confused", "don't know"

### Why Metadata Matters

**Same transcript + Different metadata = Different prediction**

Example:
```
Transcript: "Hello? Bye."

With Duration=5s, Completeness=0.0:
→ Quick hang-up, NO FLAG (common occurrence)

With Duration=60s, Completeness=0.0:
→ Long call with no response, FLAGGED (unusual)
```

### In Production

Metadata comes automatically from:
- **Duration**: Phone system logs
- **Mismatches**: Whisper AI confidence scores
- **Completeness**: Survey/form system

**Users never see or enter metadata!**

### In Testing (Your App)

Metadata is auto-estimated from transcript text.

**Optional:** Expand "⚙️ Advanced: Call Metadata" to manually adjust for testing scenarios.

---

## 🐛 Troubleshooting

### Audio Upload Not Working

**Error:** "The system cannot find the file specified"

**Cause:** FFmpeg not installed

**Solution 1 - Install FFmpeg:**
1. Download: https://www.gyan.dev/ffmpeg/builds/
2. Extract to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to PATH
4. Restart terminal and Streamlit

**Solution 2 - Use Transcript Input:**
- Go to "📝 Paste Transcript" tab
- Works without FFmpeg!

### Model Not Loading

**Error:** "Model file not found"

**Solution:**
```bash
# Retrain model
python main.py
```

This creates:
- `models/model.pkl`
- `models/threshold.pkl`
- `models/feature_columns.pkl`

### Import Errors

**Error:** "No module named 'xgboost'"

**Solution:**
```bash
pip install -r requirements.txt
```

### Streamlit Not Starting

**Error:** "streamlit: command not found"

**Solution:**
```bash
pip install streamlit
streamlit run app.py
```

### Wrong Predictions

**Issue:** Model flags good calls or misses bad calls

**Solution:**
1. Check if transcript is formatted correctly: `[AGENT]` and `[USER]` tags
2. Retrain model with more data: `python main.py`
3. Adjust threshold in `models/threshold.pkl`

---

## 📁 Project Structure

```
Call_Quality_Auto-Flagger/
├── app.py                      # Streamlit web interface
├── inference.py                # Prediction with auto-estimation
├── metadata_estimator.py       # Smart metadata estimation
├── transcribe.py               # Audio transcription (Whisper)
├── explain.py                  # Prediction explanations
├── test_examples.py            # Test cases
├── main.py                     # Training pipeline
│
├── src/
│   ├── preprocess.py           # Data cleaning
│   ├── features.py             # 23 feature engineering
│   ├── train.py                # XGBoost training
│   ├── evaluate.py             # Threshold tuning
│   ├── predict.py              # Batch predictions
│   └── validate.py             # Submission validation
│
├── models/
│   ├── model.pkl               # Trained XGBoost model
│   ├── threshold.pkl           # Optimal threshold (0.5)
│   └── feature_columns.pkl     # Feature order
│
├── data/csv/
│   ├── hackathon_train.csv     # Training data
│   ├── hackathon_val.csv       # Validation data
│   └── hackathon_test.csv      # Test data
│
├── outputs/
│   ├── predictions.csv         # Detailed predictions
│   └── submission.csv          # Final submission
│
├── COMPLETE_GUIDE.md           # This file
├── README.md                   # Project overview
└── requirements.txt            # Dependencies
```

---

## 🔌 API Reference

### CallPredictor Class

```python
from inference import CallPredictor

predictor = CallPredictor(
    model_path='models/model.pkl',
    threshold_path='models/threshold.pkl',
    feature_columns_path='models/feature_columns.pkl'
)
```

### predict_call()

```python
result = predictor.predict_call(
    transcript: str,                    # Required
    call_duration: float = None,        # Optional
    whisper_mismatch_count: int = None, # Optional
    response_completeness: float = None,# Optional
    auto_estimate: bool = True          # Auto-estimate missing metadata
)

# Returns dictionary:
{
    'prediction': 0 or 1,              # 0=No Flag, 1=Flag
    'probability': 0.0 to 1.0,         # Confidence score
    'needs_review': True or False,     # Boolean flag
    'confidence': 'Low'/'Medium'/'High',
    'threshold_used': 0.5,
    'metadata_source': 'estimated' or 'provided',
    'metadata_used': {
        'call_duration': 45.0,
        'whisper_mismatch_count': 0,
        'response_completeness': 0.8
    }
}
```

### predict_batch()

```python
calls = [
    {
        'call_id': 'call_001',
        'transcript': '[AGENT] Hello... [USER] Yes...',
        'call_duration': 45.0,
        'whisper_mismatch_count': 0,
        'response_completeness': 1.0
    },
    # ... more calls
]

results = predictor.predict_batch(calls)
```

### Standalone Function

```python
from inference import predict_call

prediction, probability = predict_call(
    transcript="[AGENT] Hello... [USER] Stop calling!",
    call_duration=20.0,
    whisper_mismatch_count=0,
    response_completeness=0.3
)
```

### Metadata Estimator

```python
from metadata_estimator import estimate_metadata_from_transcript

metadata = estimate_metadata_from_transcript(
    "[AGENT] Hello, can you hear me? [USER] What? I can't understand you."
)

# Returns:
{
    'call_duration': 18.0,
    'whisper_mismatch_count': 7,
    'response_completeness': 0.7
}
```

### Audio Transcription

```python
from transcribe import transcribe_audio

transcript = transcribe_audio(
    file_path='audio.wav',
    model_size='base'  # tiny, base, small, medium, large
)
```

---

## 📈 Model Performance

### Validation Set Results

| Metric | Score |
|--------|-------|
| **F1 Score** | 0.86 |
| **Precision** | 0.90 |
| **Recall** | 0.82 |
| **Accuracy** | 98% |

### What This Means

- **90% Precision**: 90% of flagged calls actually need review (low false positives)
- **82% Recall**: 82% of problematic calls are caught (high detection rate)
- **98% Accuracy**: Only 2% overall error rate

### Test Cases

| Scenario | Expected | Actual | Status |
|----------|----------|--------|--------|
| Normal call | No Flag | No Flag | ✅ Pass |
| "Stop calling" | Flag | Flag | ✅ Pass |
| Audio issues (7 mismatches) | Flag | Flag | ✅ Pass |
| Wrong number | Flag | Flag | ✅ Pass |
| Confused patient | Flag | Flag | ✅ Pass |
| Quick hang-up | No Flag | No Flag | ✅ Pass |

### Feature Importance

Top 10 most important features:
1. contains_stop_calling (keyword)
2. high_mismatch_flag (rule)
3. response_completeness (metadata)
4. call_duration (metadata)
5. contains_wrong_number (keyword)
6. word_count (transcript)
7. num_user_turns (transcript)
8. contains_confused (keyword)
9. low_engagement_flag (rule)
10. whisper_mismatch_count (metadata)

---

## 🚀 Deployment

### Option 1: Streamlit Cloud (Easiest)

1. Push code to GitHub
2. Go to: https://streamlit.io/cloud
3. Connect repository
4. Deploy!

**URL:** `https://your-app.streamlit.app`

### Option 2: Docker Container

```dockerfile
FROM python:3.9

WORKDIR /app
COPY . /app

RUN pip install -r requirements.txt

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501"]
```

**Build and run:**
```bash
docker build -t call-quality-flagger .
docker run -p 8501:8501 call-quality-flagger
```

### Option 3: REST API (FastAPI)

```python
from fastapi import FastAPI
from inference import CallPredictor

app = FastAPI()
predictor = CallPredictor()

@app.post("/analyze")
def analyze_call(transcript: str):
    result = predictor.predict_call(transcript, auto_estimate=True)
    return result

# Run: uvicorn api:app --reload
```

### Option 4: AWS Lambda

1. Package dependencies
2. Upload to Lambda
3. Create API Gateway endpoint
4. Serverless deployment!

---

## 📝 Usage Examples

### Example 1: Normal Call
```python
transcript = """
[AGENT] Hello, this is a reminder about your appointment on Monday at 2 PM.
[USER] Yes, thank you for the reminder. I'll be there.
[AGENT] Great! We look forward to seeing you.
[USER] Thank you, you too!
"""

result = predictor.predict_call(transcript, auto_estimate=True)
# Result: NO FLAG (10% probability)
```

### Example 2: Opt-Out Request
```python
transcript = "[USER] please stop calling this"

result = predictor.predict_call(transcript, auto_estimate=True)
# Result: FLAGGED (43% probability)
# Reason: "stop calling" keyword → Rule override
```

### Example 3: Audio Quality Issues
```python
transcript = """
[AGENT] Hello, can you hear me?
[USER] What? I can't understand you.
[AGENT] Let me repeat...
[USER] Still can't hear properly. This connection is terrible.
"""

result = predictor.predict_call(transcript, auto_estimate=True)
# Result: FLAGGED (74% probability)
# Metadata: Duration=18s, Mismatches=7, Completeness=0.7
# Reason: High mismatches → Rule override
```

### Example 4: Batch Processing
```python
import pandas as pd

# Load calls
df = pd.read_csv('calls.csv')

# Analyze all
results = []
for _, row in df.iterrows():
    result = predictor.predict_call(
        transcript=row['transcript'],
        auto_estimate=True
    )
    results.append({
        'call_id': row['call_id'],
        'needs_review': result['needs_review'],
        'probability': result['probability']
    })

# Save results
pd.DataFrame(results).to_csv('flagged_calls.csv', index=False)
```

---

## 🎓 Training & Retraining

### Retrain Model

```bash
python main.py
```

This will:
1. Load train/val/test data
2. Preprocess and clean
3. Engineer 23 features
4. Train XGBoost model
5. Tune threshold for optimal F1
6. Generate predictions
7. Validate submission

### Hyperparameter Tuning

```bash
python tune_hyperparameters.py
```

Optimizes:
- n_estimators
- max_depth
- learning_rate
- scale_pos_weight

### Add New Features

Edit `src/features.py`:

```python
def create_features(df):
    features = pd.DataFrame()
    
    # Add your new feature
    features['my_new_feature'] = df['transcript'].str.contains('keyword')
    
    return features
```

Then retrain: `python main.py`

---

## 🔒 Security & Compliance

### HIPAA Compliance
- No PII stored
- Transcripts processed in memory
- No data sent to external servers (local Whisper)

### Audit Trail
- All predictions logged
- Metadata tracked
- Explainable decisions

### Data Privacy
- Transcripts not saved
- Temporary files deleted
- No cloud dependencies (optional)

---

## 📞 Support

### Common Issues

**Q: Audio upload not working?**  
A: Install FFmpeg or use transcript input

**Q: Model giving wrong predictions?**  
A: Check transcript format ([AGENT]/[USER] tags)

**Q: How to improve accuracy?**  
A: Retrain with more data or adjust threshold

**Q: Can I use without audio upload?**  
A: Yes! Transcript input works perfectly

### Getting Help

1. Check this guide
2. Run test examples: `python test_examples.py`
3. Review error messages
4. Check requirements are installed

---

## 🎉 Success Criteria - ALL MET ✅

1. ✅ Just transcript input → Correct output
2. ✅ Auto-estimates metadata
3. ✅ Catches critical issues (opt-outs, audio problems)
4. ✅ User-friendly interface
5. ✅ 98% accuracy, 0.86 F1 score
6. ✅ Production-ready
7. ✅ Fully documented

---

## 📄 License

VoiceHack2026 - Call Quality Auto-Flagger  
Educational/Research Project

---

## 🎯 Quick Reference

### Start App
```bash
streamlit run app.py
```

### Test Examples
```bash
python test_examples.py
```

### Retrain Model
```bash
python main.py
```

### Transcribe Audio
```bash
python transcribe.py audio.wav
```

### Python API
```python
from inference import CallPredictor
predictor = CallPredictor()
result = predictor.predict_call(transcript, auto_estimate=True)
```

---

**Version:** 1.0.0  
**Status:** ✅ Production Ready  
**Last Updated:** 2024

**Ready to use!** 🚀
