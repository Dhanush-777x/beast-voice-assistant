"""Speech-to-text using faster-whisper"""

from faster_whisper import WhisperModel
import numpy as np
import logging
from config import WHISPER_MODEL, WHISPER_DEVICE, WHISPER_COMPUTE_TYPE, SAMPLE_RATE

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Transcriber:
    def __init__(self):
        logger.info(f"Loading Whisper model: {WHISPER_MODEL} on {WHISPER_DEVICE}")
        self.model = WhisperModel(
            WHISPER_MODEL,
            device=WHISPER_DEVICE,
            compute_type=WHISPER_COMPUTE_TYPE
        )
        logger.info("Whisper model loaded")
        
    def transcribe(self, audio_data: np.ndarray) -> str:
        """
        Transcribe audio data to text
        
        Args:
            audio_data: numpy array of audio samples (float32, mono)
            
        Returns:
            Transcribed text
        """
        # Ensure audio is float32 and 1D
        if audio_data.ndim > 1:
            audio_data = audio_data.flatten()
        
        # faster-whisper expects float32
        audio_data = audio_data.astype(np.float32)
        
        # Transcribe
        segments, info = self.model.transcribe(
            audio_data,
            beam_size=5,
            language="en",  # Set to None for auto-detection
            vad_filter=True,  # Voice activity detection
        )
        
        # Combine segments
        text = " ".join([segment.text for segment in segments]).strip()
        
        logger.info(f"Transcribed: '{text}'")
        return text


if __name__ == "__main__":
    # Test transcription with a dummy audio
    transcriber = Transcriber()
    
    # Create 3 seconds of silence for testing
    dummy_audio = np.zeros(SAMPLE_RATE * 3, dtype=np.float32)
    result = transcriber.transcribe(dummy_audio)
    print(f"Result: {result}")
