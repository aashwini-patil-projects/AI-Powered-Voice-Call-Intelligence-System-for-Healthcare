"""
Streamlit App for Call Quality Analysis
Upload audio or paste transcript to analyze call quality.
"""

import streamlit as st
import os
import tempfile
from transcribe import transcribe_audio
from inference import predict_call
from explain import explain_prediction

# Page configuration
st.set_page_config(
    page_title="Call Quality Analyzer",
    page_icon="🎤",
    layout="centered"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #333;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #1f77b4;
    }
    .result-box {
        padding: 2rem;
        border-radius: 15px;
        margin: 1.5rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .flag-box {
        background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
        border-left: 8px solid #f44336;
    }
    .no-flag-box {
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
        border-left: 8px solid #4caf50;
    }
    .metric-container {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border: 1px solid #dee2e6;
    }
    .example-box {
        background-color: #f0f7ff;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #2196f3;
        margin: 1rem 0;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3rem;
        font-weight: 600;
    }
    .upload-section {
        background-color: #fafafa;
        padding: 2rem;
        border-radius: 10px;
        border: 2px dashed #ccc;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🎤 Call Quality Analyzer</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">AI-powered call quality assessment with intelligent explanations</div>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Settings")
    
    st.markdown("---")
    st.markdown("### 📊 Model Info")
    st.info("""
    **XGBoost Classifier**
    - F1 Score: 0.86
    - Accuracy: 98%
    - Features: 23
    
    **Whisper Transcription**
    - Model: Base (optimized)
    - Accuracy: 98%
    """)
    
# Hardcode whisper model
whisper_model = "base"

# Main content
st.markdown('<div class="section-header">📥 Input Method</div>', unsafe_allow_html=True)
tab1, tab2 = st.tabs(["📁 Upload Audio", "📝 Paste Transcript"])

# Tab 1: Upload Audio
with tab1:
    st.markdown('<div class="upload-section">', unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Choose an audio file",
        type=["wav", "mp3", "m4a", "flac", "ogg"],
        help="Supported formats: WAV, MP3, M4A, FLAC, OGG",
        label_visibility="collapsed"
    )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if uploaded_file is not None:
        col1, col2 = st.columns([3, 1])
        
        with col1:
            # Display audio player
            st.audio(uploaded_file, format=f"audio/{uploaded_file.name.split('.')[-1]}")
        
        with col2:
            st.metric("File", uploaded_file.name.split('.')[-1].upper())
            st.metric("Size", f"{uploaded_file.size / 1024:.1f} KB")
        
        # Analyze button
        st.markdown("###")
        if st.button("🔍 Analyze Audio", type="primary", use_container_width=True, key="analyze_audio"):
            tmp_path = None
            with st.spinner("🎧 Processing audio file..."):
                try:
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = tmp_file.name
                    
                    # Step 1: Transcribe
                    with st.spinner("🎧 Transcribing audio with Whisper..."):
                        progress_bar = st.progress(0)
                        progress_bar.progress(10)
                        transcript = transcribe_audio(tmp_path, model_size=whisper_model)
                        progress_bar.progress(40)
                        st.success("✅ Transcription complete!")
                    
                    # Step 2: Predict with auto-estimation
                    with st.spinner("🤖 Analyzing call quality with ML model..."):
                        progress_bar.progress(60)
                        
                        from inference import CallPredictor
                        predictor = CallPredictor()
                        result = predictor.predict_call(
                            transcript,
                            call_duration=None,
                            whisper_mismatch_count=None,
                            response_completeness=None,
                            auto_estimate=True
                        )
                        
                        prediction = result['prediction']
                        probability = result['probability']
                        
                        progress_bar.progress(80)
                        st.success("✅ Analysis complete!")
                    
                    # Step 3: Explain
                    with st.spinner("💡 Generating intelligent explanation..."):
                        progress_bar.progress(90)
                        explanation = explain_prediction(transcript, prediction, probability)
                        progress_bar.progress(100)
                        st.success("✅ Explanation ready!")
                        progress_bar.empty()
                    
                    # Clean up temp file
                    if tmp_path and os.path.exists(tmp_path):
                        os.unlink(tmp_path)
                    
                    # Store results in session state
                    st.session_state['transcript'] = transcript
                    st.session_state['prediction'] = prediction
                    st.session_state['probability'] = probability
                    st.session_state['explanation'] = explanation
                    st.session_state['metadata'] = result['metadata_used']
                    st.session_state['metadata_source'] = result['metadata_source']
                    
                except Exception as e:
                    error_msg = str(e)
                    if "ffmpeg" in error_msg.lower() or "file specified" in error_msg.lower():
                        st.error("❌ FFmpeg is not installed. Audio upload requires FFmpeg.")
                        st.info("""
                        **Quick Fix:**
                        
                        1. Install FFmpeg: `choco install ffmpeg` (Windows)
                        2. Or use **Paste Transcript** tab instead (no FFmpeg needed)
                        
                        See FFMPEG_INSTALL.md for detailed instructions.
                        """)
                    else:
                        st.error(f"❌ Error: {error_msg}")
                    
                    if tmp_path and os.path.exists(tmp_path):
                        os.unlink(tmp_path)

# Tab 2: Paste Transcript
with tab2:
    # Example buttons with presets
    st.markdown("**Quick Examples:**")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📝 Normal", use_container_width=True):
            st.session_state['example_transcript'] = """[AGENT] Hello, this is a reminder about your appointment on Monday at 2 PM. Can you confirm you'll be attending?
[USER] Yes, thank you for the reminder. I'll be there.
[AGENT] Great! We look forward to seeing you. Have a nice day.
[USER] Thank you, you too!"""
            st.session_state['preset_duration'] = 45.0
            st.session_state['preset_mismatch'] = 0
            st.session_state['preset_completeness'] = 1.0
            if 'transcript' in st.session_state:
                del st.session_state['transcript']
    
    with col2:
        if st.button("⚠️ Stop Calling", use_container_width=True):
            st.session_state['example_transcript'] = """[AGENT] Hello, this is a reminder about your medication refill.
[USER] Stop calling me! I'm not interested in this anymore.
[AGENT] I understand, but this is important for your health.
[USER] I said stop! This is harassment. Wrong number!"""
            st.session_state['preset_duration'] = 25.0
            st.session_state['preset_mismatch'] = 0
            st.session_state['preset_completeness'] = 0.5
            if 'transcript' in st.session_state:
                del st.session_state['transcript']
    
    with col3:
        if st.button("🔊 Audio Issues", use_container_width=True):
            st.session_state['example_transcript'] = """[AGENT] Hello, can you hear me? [USER] What? I can't understand you. [AGENT] Let me repeat... [USER] Still can't hear properly. This connection is terrible."""
            st.session_state['preset_duration'] = 60.0
            st.session_state['preset_mismatch'] = 5
            st.session_state['preset_completeness'] = 0.6
            if 'transcript' in st.session_state:
                del st.session_state['transcript']
    
    with col4:
        if st.button("🗑️ Clear", use_container_width=True):
            st.session_state['example_transcript'] = ''
            for key in ['transcript', 'prediction', 'probability', 'explanation', 'metadata', 'preset_duration', 'preset_mismatch', 'preset_completeness']:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()
    
    transcript_input = st.text_area(
        "Enter call transcript",
        value=st.session_state.get('example_transcript', ''),
        height=200,
        placeholder="[AGENT] Hello, this is a reminder about your appointment.\n[USER] Thank you for calling.",
        help="Paste the call transcript here. Use [AGENT] and [USER] markers."
    )
    
    # Optional metadata inputs - COLLAPSED BY DEFAULT
    with st.expander("⚙️ Advanced: Call Metadata (Optional - For Testing Only)", expanded=False):
        st.markdown("""
        **ℹ️ What is this?**
        
        In production, these values come automatically from your call system. 
        Here you can manually adjust them to test different scenarios.
        
        **📊 Metadata Explained:**
        
        1. **Call Duration**: How long the call lasted
           - Short calls (<15s) often indicate hang-ups or wrong numbers
           - Very long calls might indicate confusion or complex issues
           
        2. **Whisper Mismatches**: Transcription quality issues
           - 0-2: Good audio quality
           - 3+: Poor audio, background noise, or technical issues
           - High mismatches (>2) automatically trigger review flag
           
        3. **Response Completeness**: How many questions were answered
           - 1.0 (100%): Patient answered all questions
           - 0.5 (50%): Patient answered half the questions
           - 0.0 (0%): Patient didn't answer any questions
           - Low completeness suggests disengagement or confusion
        
        ---
        """)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            duration_input = st.number_input(
                "Call Duration (seconds)",
                min_value=0.0,
                max_value=600.0,
                value=st.session_state.get('preset_duration', 60.0),
                help="How long the call lasted in seconds",
                key="duration_input"
            )
        
        with col2:
            mismatch_input = st.number_input(
                "Whisper Mismatches",
                min_value=0,
                max_value=20,
                value=st.session_state.get('preset_mismatch', 0),
                help="Number of transcription errors (0=good audio, 5+=poor audio)",
                key="mismatch_input"
            )
        
        with col3:
            completeness_input = st.number_input(
                "Response Completeness",
                min_value=0.0,
                max_value=1.0,
                value=st.session_state.get('preset_completeness', 1.0),
                step=0.1,
                help="Percentage of questions answered (1.0=100%, 0.0=0%)",
                key="completeness_input"
            )
        
        st.markdown("""
        **💡 Testing Scenarios:**
        - **Good call**: Duration=45s, Mismatches=0, Completeness=1.0
        - **Hang-up**: Duration=5s, Mismatches=0, Completeness=0.0
        - **Audio issues**: Duration=60s, Mismatches=5, Completeness=0.6
        - **Confused patient**: Duration=90s, Mismatches=1, Completeness=0.3
        """)
    
    st.markdown("###")
    if st.button("🔍 Analyze Transcript", type="primary", use_container_width=True, key="analyze_transcript"):
        if transcript_input.strip():
            with st.spinner("🤖 Analyzing transcript..."):
                try:
                    # Predict with auto-estimation
                    with st.spinner("🤖 Running ML prediction..."):
                        progress_bar = st.progress(0)
                        progress_bar.progress(30)
                        
                        from inference import CallPredictor
                        predictor = CallPredictor()
                        result = predictor.predict_call(
                            transcript_input,
                            call_duration=None,
                            whisper_mismatch_count=None,
                            response_completeness=None,
                            auto_estimate=True
                        )
                        
                        prediction = result['prediction']
                        probability = result['probability']
                        
                        progress_bar.progress(60)
                        st.success("✅ Prediction complete!")
                    
                    # Explain
                    with st.spinner("💡 Generating explanation..."):
                        progress_bar.progress(80)
                        explanation = explain_prediction(transcript_input, prediction, probability)
                        progress_bar.progress(100)
                        st.success("✅ Explanation ready!")
                        progress_bar.empty()
                    
                    # Store results in session state
                    st.session_state['transcript'] = transcript_input
                    st.session_state['prediction'] = prediction
                    st.session_state['probability'] = probability
                    st.session_state['explanation'] = explanation
                    st.session_state['metadata'] = result['metadata_used']
                    st.session_state['metadata_source'] = result['metadata_source']
                    
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        else:
            st.warning("⚠️ Please enter a transcript first.")

# Display results if available
if 'transcript' in st.session_state:
    st.markdown("---")
    st.markdown('<div class="section-header">📊 Analysis Results</div>', unsafe_allow_html=True)
    
    # Prediction result
    prediction = st.session_state['prediction']
    probability = st.session_state['probability']
    needs_flag = prediction == 1
    
    # Result box with color coding
    result_class = "flag-box" if needs_flag else "no-flag-box"
    result_icon = "🚩" if needs_flag else "✅"
    result_text = "NEEDS REVIEW" if needs_flag else "NO REVIEW NEEDED"
    result_color = "#d32f2f" if needs_flag else "#388e3c"
    
    st.markdown(f"""
        <div class="result-box {result_class}">
            <h1 style="margin: 0; color: {result_color}; text-align: center;">
                {result_icon} {result_text}
            </h1>
        </div>
    """, unsafe_allow_html=True)
    
    # Metrics in columns
    st.markdown('<div class="section-header">📈 Metrics</div>', unsafe_allow_html=True)
    
    # Show metadata used
    if 'metadata' in st.session_state:
        meta = st.session_state['metadata']
        source = st.session_state.get('metadata_source', 'estimated')
        if source == 'estimated':
            st.success(f"🤖 Auto-estimated from transcript: Duration={meta['call_duration']}s, Mismatches={meta['whisper_mismatch_count']}, Completeness={meta['response_completeness']}")
        else:
            st.info(f"📊 Provided metadata: Duration={meta['call_duration']}s, Mismatches={meta['whisper_mismatch_count']}, Completeness={meta['response_completeness']}")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="🎯 Prediction",
            value="Flag" if needs_flag else "No Flag",
            delta="Needs Review" if needs_flag else "OK",
            delta_color="inverse" if needs_flag else "normal"
        )
    
    with col2:
        st.metric(
            label="📊 Confidence",
            value=f"{probability:.1%}",
            delta=f"Score: {probability:.4f}",
            delta_color="off"
        )
    
    with col3:
        confidence_level = "High" if abs(probability - 0.5) > 0.3 else "Medium" if abs(probability - 0.5) > 0.15 else "Low"
        st.metric(
            label="🎚️ Certainty",
            value=confidence_level,
            delta=f"{abs(probability - 0.5):.2%} from threshold",
            delta_color="off"
        )
    
    # Explanation
    st.markdown('<div class="section-header">💡 Explanation</div>', unsafe_allow_html=True)
    st.markdown(f"""
        <div class="example-box">
            <p style="font-size: 1.2rem; margin: 0; line-height: 1.8; font-weight: 600; color: #1a1a1a;">
                {st.session_state['explanation']}
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Transcript
    st.markdown('<div class="section-header">📄 Full Transcript</div>', unsafe_allow_html=True)
    with st.expander("Click to view full transcript", expanded=False):
        st.text_area(
            "Transcript",
            value=st.session_state['transcript'],
            height=200,
            disabled=True,
            label_visibility="collapsed"
        )
    
    # Download results
    st.markdown("---")
    st.markdown('<div class="section-header">💾 Export Results</div>', unsafe_allow_html=True)
    
    # Prepare download data
    results_text = f"""Call Quality Analysis Results
{'='*50}

Prediction: {'NEEDS REVIEW' if needs_flag else 'NO REVIEW NEEDED'}
Confidence: {probability:.4f} ({probability:.1%})

Explanation:
{st.session_state['explanation']}

Transcript:
{st.session_state['transcript']}
"""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.download_button(
            label="📥 Download as TXT",
            data=results_text,
            file_name="call_analysis_results.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    with col2:
        # JSON export
        import json
        results_json = json.dumps({
            "prediction": "NEEDS REVIEW" if needs_flag else "NO REVIEW NEEDED",
            "confidence": probability,
            "explanation": st.session_state['explanation'],
            "transcript": st.session_state['transcript']
        }, indent=2)
        
        st.download_button(
            label="📥 Download as JSON",
            data=results_json,
            file_name="call_analysis_results.json",
            mime="application/json",
            use_container_width=True
        )

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #666; padding: 2rem 0;">
        <p>Call Quality Auto-Flagger | Powered by XGBoost & Whisper</p>
        <p style="font-size: 0.8rem;">Upload audio or paste transcript to analyze call quality</p>
    </div>
""", unsafe_allow_html=True)
