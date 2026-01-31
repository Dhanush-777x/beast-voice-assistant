import sounddevice as sd
import numpy as np
from pynput import keyboard
import queue
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioCapture:
    def __init__(self, sample_rate=16000, channels=1, hotkey=keyboard.Key.alt_r):
        self.sample_rate = sample_rate
        self.channels = channels
        self.hotkey = hotkey
        
        self.is_recording = False
        self.audio_queue = queue.Queue()
        self.recorded_frames = []
        self.stream = None
        
    def on_press(self, key):
        if key == self.hotkey and not self.is_recording:
            logger.info("Recording started...")
            self.is_recording = True
            self.recorded_frames = []
            
    def on_release(self, key):
        if key == self.hotkey and self.is_recording:
            logger.info("Recording stopped")
            self.is_recording = False
            
            if self.recorded_frames:
                try:
                    audio_data = np.concatenate(self.recorded_frames, axis=0)
                    if audio_data.ndim > 1:
                        audio_data = audio_data.flatten()
                    
                    logger.info(f"Captured {len(audio_data)} samples ({len(audio_data)/self.sample_rate:.2f}s)")
                    logger.info(f"Max amplitude: {np.max(np.abs(audio_data)):.4f}")
                    
                    self.audio_queue.put(audio_data)
                    logger.info("Audio queued for processing")
                    
                except Exception as e:
                    logger.error(f"Error processing audio: {e}")
            else:
                logger.warning("No audio frames recorded!")
    
    def audio_callback(self, indata, frames, time, status):
        if status:
            logger.warning(f"Audio callback status: {status}")
            
        if self.is_recording:
            self.recorded_frames.append(indata.copy())
    
    def start(self):
        logger.info(f"Audio capture initialized. Hold {self.hotkey} to record.")
        
        listener = keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release
        )
        listener.start()
        
        try:
            self.stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                callback=self.audio_callback,
                dtype=np.float32,
                blocksize=8000
            )
            self.stream.start()
            logger.info("Audio stream started")
        except Exception as e:
            logger.error(f"Failed to start audio stream: {e}")
            raise
            
        return self.audio_queue
