"""
Speech-to-Text module using OpenAI Whisper.
Transcribes audio files (.wav, .mp3, etc.) to text locally.
"""

import whisper
import os
from typing import Optional, Dict
import warnings
warnings.filterwarnings("ignore")


class AudioTranscriber:
    """
    Audio transcription using OpenAI Whisper.
    Supports multiple audio formats and model sizes.
    """
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize transcriber with specified Whisper model.
        
        Args:
            model_size: Whisper model size
                - "tiny": Fastest, least accurate (~1GB RAM)
                - "base": Good balance (~1GB RAM) [DEFAULT]
                - "small": Better accuracy (~2GB RAM)
                - "medium": High accuracy (~5GB RAM)
                - "large": Best accuracy (~10GB RAM)
        """
        self.model_size = model_size
        print(f"Loading Whisper model '{model_size}'...")
        self.model = whisper.load_model(model_size)
        print(f"Model loaded successfully!")
    
    def transcribe_audio(self, file_path: str, 
                        language: Optional[str] = None,
                        verbose: bool = False) -> str:
        """
        Transcribe audio file to text.
        
        Args:
            file_path: Path to audio file (.wav, .mp3, .m4a, etc.)
            language: Language code (e.g., 'en', 'es', 'fr'). Auto-detect if None.
            verbose: Print detailed transcription info
            
        Returns:
            Transcribed text as string
            
        Raises:
            FileNotFoundError: If audio file doesn't exist
            ValueError: If file format is not supported
        """
        # Validate file exists
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Audio file not found: {file_path}")
        
        # Validate file extension
        valid_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.ogg', '.mp4', '.avi']
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext not in valid_extensions:
            raise ValueError(f"Unsupported file format: {file_ext}. Supported: {valid_extensions}")
        
        if verbose:
            print(f"Transcribing: {file_path}")
            print(f"Model: {self.model_size}")
            if language:
                print(f"Language: {language}")
        
        # Transcribe
        result = self.model.transcribe(
            file_path,
            language=language,
            verbose=verbose
        )
        
        transcript = result["text"].strip()
        
        if verbose:
            print(f"Detected language: {result.get('language', 'unknown')}")
            print(f"Transcript length: {len(transcript)} characters")
        
        return transcript
    
    def transcribe_with_details(self, file_path: str, 
                               language: Optional[str] = None) -> Dict:
        """
        Transcribe audio with detailed information.
        
        Args:
            file_path: Path to audio file
            language: Language code (optional)
            
        Returns:
            Dictionary with:
                - text: Transcribed text
                - language: Detected language
                - segments: List of segments with timestamps
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Audio file not found: {file_path}")
        
        result = self.model.transcribe(
            file_path,
            language=language,
            verbose=False
        )
        
        return {
            'text': result['text'].strip(),
            'language': result.get('language', 'unknown'),
            'segments': result.get('segments', [])
        }


def transcribe_audio(file_path: str, model_size: str = "base") -> str:
    """
    Simple function to transcribe audio file to text.
    
    Args:
        file_path: Path to audio file (.wav, .mp3, etc.)
        model_size: Whisper model size ("tiny", "base", "small", "medium", "large")
        
    Returns:
        Transcribed text as string
        
    Example:
        >>> transcript = transcribe_audio("call_recording.wav")
        >>> print(transcript)
    """
    transcriber = AudioTranscriber(model_size=model_size)
    return transcriber.transcribe_audio(file_path)


if __name__ == '__main__':
    print("="*60)
    print("AUDIO TRANSCRIPTION - DEMO")
    print("="*60)
    
    # Example 1: Simple transcription
    print("\n--- Example 1: Simple Transcription ---")
    print("Usage:")
    print("  from transcribe import transcribe_audio")
    print("  transcript = transcribe_audio('audio.wav')")
    print()
    
    # Example 2: Using AudioTranscriber class
    print("--- Example 2: AudioTranscriber Class ---")
    print("Usage:")
    print("  from transcribe import AudioTranscriber")
    print("  transcriber = AudioTranscriber(model_size='base')")
    print("  transcript = transcriber.transcribe_audio('audio.wav')")
    print()
    
    # Example 3: With details
    print("--- Example 3: Detailed Transcription ---")
    print("Usage:")
    print("  result = transcriber.transcribe_with_details('audio.wav')")
    print("  print(result['text'])")
    print("  print(result['language'])")
    print("  print(result['segments'])  # Timestamps")
    print()
    
    # Model size comparison
    print("--- Model Size Guide ---")
    print("  tiny   - Fastest, ~1GB RAM, good for testing")
    print("  base   - Balanced, ~1GB RAM, recommended [DEFAULT]")
    print("  small  - Better accuracy, ~2GB RAM")
    print("  medium - High accuracy, ~5GB RAM")
    print("  large  - Best accuracy, ~10GB RAM")
    print()
    
    print("="*60)
    print("To test with your audio file:")
    print("  python transcribe.py your_audio.wav")
    print("="*60)
    
    # If audio file provided as argument
    import sys
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]
        print(f"\nTranscribing: {audio_file}")
        print("-"*60)
        
        try:
            transcriber = AudioTranscriber(model_size="base")
            transcript = transcriber.transcribe_audio(audio_file, verbose=True)
            
            print("\n" + "="*60)
            print("TRANSCRIPT:")
            print("="*60)
            print(transcript)
            print("="*60)
            
        except Exception as e:
            print(f"Error: {str(e)}")
