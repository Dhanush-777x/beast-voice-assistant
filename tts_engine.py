import logging
import subprocess
import threading
import os
import shutil
import tempfile

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TTSEngine:
    def __init__(self):
        self.engine_type = None
        self.piper_model = None
        self.piper_bin = None
        self.pyttsx3_engine = None
        self._speaking_lock = threading.Lock()
        
        self._speaking = False
        self._current_piper_process = None
        self._current_aplay_process = None
        self._interrupt_flag = threading.Event()
        
        if self._init_piper():
            self.engine_type = 'piper'
            logger.info("TTS Engine initialized with Piper (high quality)")
        elif self._init_pyttsx3():
            self.engine_type = 'pyttsx3'
            logger.info("TTS Engine initialized with espeak (basic quality)")
        else:
            self.engine_type = None
            logger.error("No TTS engine available")


    def _init_piper(self):
        try:
            self.piper_bin = None

            system_candidates = [
                "/usr/sbin/piper-tts",
                "/usr/bin/piper-tts",
                "/usr/bin/piper",
            ]

            for path in system_candidates:
                if os.path.isfile(path) and os.access(path, os.X_OK):
                    self.piper_bin = path
                    break

            if not self.piper_bin:
                for candidate in ("piper-tts", "piper"):
                    path = shutil.which(candidate)
                    if path:
                        self.piper_bin = path
                        break

            if not self.piper_bin:
                logger.info("Piper binary not found")
                return False

            model_paths = [
                os.path.expanduser("~/.local/share/piper/voices/en_US-lessac-medium.onnx"),
                os.path.expanduser("~/.local/share/piper/voices/en_US-amy-medium.onnx"),
                "/usr/share/piper/voices/en_US-lessac-medium.onnx",
            ]

            for model in model_paths:
                if os.path.exists(model):
                    self.piper_model = model
                    logger.info(f"Found Piper model: {model}")
                    logger.info(f"Using Piper binary: {self.piper_bin}")
                    return True

            logger.info("Piper binary found but no voice model installed")
            return False

        except Exception as e:
            logger.error(f"Failed to initialize Piper: {e}")
            return False

    def _init_pyttsx3(self):
        try:
            import pyttsx3
            self.pyttsx3_engine = pyttsx3.init()
            
            voices = self.pyttsx3_engine.getProperty('voices')
            if voices and len(voices) > 0:
                self.pyttsx3_engine.setProperty('voice', voices[0].id)
            
            self.pyttsx3_engine.setProperty('rate', 150)
            self.pyttsx3_engine.setProperty('volume', 0.9)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize pyttsx3: {e}")
            return False
    
    def is_speaking(self) -> bool:
        return self._speaking
    
    def stop(self):
        logger.info("Stopping TTS")
        self._interrupt_flag.set()
        
        if self._current_piper_process and self._current_piper_process.poll() is None:
            try:
                self._current_piper_process.terminate()
                self._current_piper_process.wait(timeout=0.5)
            except:
                try:
                    self._current_piper_process.kill()
                except:
                    pass
        
        if self._current_aplay_process and self._current_aplay_process.poll() is None:
            try:
                self._current_aplay_process.terminate()
                self._current_aplay_process.wait(timeout=0.5)
            except:
                try:
                    self._current_aplay_process.kill()
                except:
                    pass
        
        if self.pyttsx3_engine:
            try:
                self.pyttsx3_engine.stop()
            except:
                pass
        
        self._speaking = False
    
    def speak(self, text: str, wait: bool = False):
        if not self.engine_type:
            logger.warning(f"TTS engine not available - would have said: '{text}'")
            return
        
        self.stop()
        self._interrupt_flag.clear()
        
        text = text.replace('*', '').replace('`', '').replace('#', '').strip()
        if not text:
            return
        
        try:
            logger.info(f"Speaking: '{text}'")
            
            if self.engine_type == 'piper':
                if wait:
                    self._speak_piper(text)
                else:
                    thread = threading.Thread(target=self._speak_piper, args=(text,))
                    thread.daemon = False
                    thread.start()
            else:
                if wait:
                    self._speaking = True
                    self.pyttsx3_engine.say(text)
                    self.pyttsx3_engine.runAndWait()
                    self._speaking = False
                else:
                    thread = threading.Thread(target=self._speak_pyttsx3, args=(text,))
                    thread.daemon = False
                    thread.start()
                    
        except Exception as e:
            logger.error(f"TTS failed: {e}")
            import traceback
            traceback.print_exc()
            self._speaking = False
    
    def _speak_piper(self, text: str):
        with self._speaking_lock:
            self._speaking = True
            wav_path = None
            
            try:
                if self._interrupt_flag.is_set():
                    logger.info("Speech interrupted before starting")
                    self._speaking = False
                    return
                
                wav_fd, wav_path = tempfile.mkstemp(suffix='.wav')
                os.close(wav_fd)

                piper_cmd = [
                    self.piper_bin,
                    '--model', self.piper_model,
                    '--output_file', wav_path
                ]

                self._current_piper_process = subprocess.Popen(
                    piper_cmd,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE
                )

                self._current_piper_process.stdin.write(text.encode('utf-8'))
                self._current_piper_process.stdin.close()
                self._current_piper_process.wait()
                
                if self._interrupt_flag.is_set():
                    logger.info("Speech interrupted during generation")
                    self._speaking = False
                    return

                self._current_aplay_process = subprocess.Popen(
                    ['aplay', '-q', wav_path],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                self._current_aplay_process.wait()
                
                if self._interrupt_flag.is_set():
                    logger.info("Speech interrupted during playback")
                else:
                    logger.info("Piper TTS playback complete")

            except Exception as e:
                if not self._interrupt_flag.is_set():
                    logger.error(f"Piper TTS failed: {e}")
                    import traceback
                    traceback.print_exc()
            finally:
                if self._current_aplay_process and self._current_aplay_process.poll() is None:
                    try:
                        self._current_aplay_process.kill()
                    except:
                        pass
                
                if self._current_piper_process and self._current_piper_process.poll() is None:
                    try:
                        self._current_piper_process.kill()
                    except:
                        pass
                
                if wav_path and os.path.exists(wav_path):
                    try:
                        os.unlink(wav_path)
                    except:
                        pass
                
                self._speaking = False
                self._current_piper_process = None
                self._current_aplay_process = None

    def _speak_pyttsx3(self, text: str):
        self._speaking = True
        try:
            self.pyttsx3_engine.say(text)
            self.pyttsx3_engine.runAndWait()
        except Exception as e:
            if not self._interrupt_flag.is_set():
                logger.error(f"pyttsx3 TTS thread failed: {e}")
        finally:
            self._speaking = False


if __name__ == "__main__":
    import time
    
    tts = TTSEngine()
    
    print("\nTesting TTS engine...")
    print(f"Using engine: {tts.engine_type}\n")
    
    print("Test 1: Short phrase (blocking)")
    tts.speak("Hello! I am Beast, your voice assistant.", wait=True)
    time.sleep(0.5)
    
    print("\nTest 2: Long text (non-blocking)")
    long_text = ("Artificial intelligence is the ability of computers and machines "
                 "to perform tasks that typically require human intelligence, such as "
                 "learning, reasoning, and problem-solving. It powers things like voice "
                 "assistants, recommendation systems, and self-driving cars.")
    tts.speak(long_text, wait=False)
    
    print("Waiting 2 seconds then interrupting...")
    time.sleep(2)
    tts.stop()
    print("Interrupted!")
    
    time.sleep(1)
    print("\nTest 3: After interruption")
    tts.speak("This is after the interruption.", wait=True)
    
    print("\nTTS test complete!")
