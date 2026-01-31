import logging
import time
import signal
import sys
import numpy as np
from pynput import keyboard

shutdown_requested = False

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    from audio_capture import AudioCapture
    from transcriber import Transcriber
    from llm_planner import LLMPlanner
    from keybinding_helper import KeybindingSuggester
    from visual_overlay import OverlayController
    from config import RECORD_HOTKEY
except ImportError as e:
    logger.error(f"Failed to import components: {e}")
    logger.error("Make sure all required files are in the same directory")
    sys.exit(1)

sys.path.insert(0, '/home/claude')
from action_dispatcher import ActionDispatcher
from tts_engine import TTSEngine

def signal_handler(sig, frame):
    global shutdown_requested
    logger.info("\nShutting down...")
    shutdown_requested = True

overlay = None
tts = None


def is_question(text: str) -> bool:
    text_lower = text.lower().strip()
    
    question_words = [
        'what', 'who', 'where', 'when', 'why', 'how',
        'can you', 'could you', 'would you', 'do you',
        'is', 'are', 'does', 'did', 'will', 'should',
        'explain', 'tell me', 'define'
    ]
    
    for word in question_words:
        if text_lower.startswith(word):
            return True
    
    if text.strip().endswith('?'):
        return True
    
    return False


def is_keybinding_request(text: str) -> bool:
    text_lower = text.lower()
    return any(phrase in text_lower for phrase in [
        'how do i', 'how to', 'how can i', 'what is the keybinding',
        'which key', 'what key', 'keybinding for', 'shortcut for',
        'how do you', 'what\'s the shortcut', 'what is the shortcut'
    ])


def questions_are_related(current_q: str, prev_q: str, prev_a: str) -> bool:
    current_lower = current_q.lower().strip()
    prev_q_lower = prev_q.lower().strip()
    prev_a_lower = prev_a.lower().strip()
    
    follow_up_indicators = [
        'it', 'that', 'this', 'them', 'they', 'those',
        'more', 'also', 'example', 'simple', 'detail',
        'explain', 'elaborate', 'clarify'
    ]
    
    has_follow_up_word = any(word in current_lower.split()[:5] for word in follow_up_indicators)
    
    if has_follow_up_word:
        return True
    
    current_words = set(current_lower.split())
    prev_words = set(prev_q_lower.split()) | set(prev_a_lower.split())
    common_words = current_words & prev_words
    
    stopwords = {'what', 'who', 'where', 'when', 'why', 'how', 'is', 'are', 'the', 'a', 'an', 'in', 'on', 'at', 'to', 'of', 'for', 'and', 'or', 'but'}
    common_words = common_words - stopwords
    
    if len(common_words) >= 2:
        return True
    
    return False


def main():
    global overlay, tts
    
    logger.info("Starting Beast - Voice Assistant")
    logger.info("Ask questions: 'What is AI?' then 'Explain in simple terms'")
    logger.info("Give commands: 'Open YouTube', 'Play music'")
    logger.info("Ask for help: 'How do I switch workspace?'")
    logger.info("Hold hotkey while speaking to interrupt TTS")
    
    try:
        overlay = OverlayController()
        overlay.start()
        logger.info("Visual overlay started")
        
        tts = TTSEngine()
        logger.info("TTS engine initialized")
        
        conversation_history = []
        MAX_HISTORY = 5
        
        hotkey_map = {
            'Super_R': keyboard.Key.cmd_r,
            'Alt_R': keyboard.Key.alt_r,
            'Alt_L': keyboard.Key.alt_l,
            'Control_R': keyboard.Key.ctrl_r,
        }
        hotkey = hotkey_map.get(RECORD_HOTKEY, keyboard.Key.alt_r)
        
        audio_capture = AudioCapture(hotkey=hotkey)
        transcriber = Transcriber()
        
        keybinding_suggester = KeybindingSuggester()
        planner = LLMPlanner()
        dispatcher = ActionDispatcher()
        
        audio_queue = audio_capture.start()
        logger.info("All components initialized")
        logger.info(f"Hold {RECORD_HOTKEY} to speak")
        
    except Exception as e:
        logger.error(f"Failed to initialize: {e}")
        import traceback
        traceback.print_exc()
        return
    
    is_recording = False
    
    def on_press(key):
        nonlocal is_recording
        if key == hotkey and not is_recording:
            is_recording = True
            overlay.start_listening()
            if tts.is_speaking():
                logger.info("User started speaking - stopping TTS")
                tts.stop()
            
    def on_release(key):
        nonlocal is_recording
        if key == hotkey and is_recording:
            is_recording = False
            overlay.stop_listening()
    
    listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.start()
    
    try:
        while not shutdown_requested:
            try:
                audio_data = audio_queue.get(timeout=0.5)
            except:
                continue
            
            logger.info("Processing audio...")
            
            max_amplitude = np.max(np.abs(audio_data))
            duration = len(audio_data) / 16000
            
            logger.info(f"Audio: {duration:.2f}s, max amplitude: {max_amplitude:.4f}")
            
            if max_amplitude < 0.001:
                logger.warning("Audio too quiet - speak louder or check mic")
                overlay.show_error("Audio too quiet")
                continue
            
            if duration < 0.3:
                logger.warning("Audio too short - hold the key longer")
                overlay.show_error("Audio too short")
                continue
            
            logger.info("Transcribing with Whisper...")
            start_time = time.time()
            text = transcriber.transcribe(audio_data)
            transcribe_time = time.time() - start_time
            logger.info(f"Transcription complete in {transcribe_time:.2f}s")
            
            if not text or len(text.strip()) == 0:
                logger.warning("No speech detected in audio")
                overlay.show_error("No speech detected")
                continue
            
            logger.info(f"You said: '{text}'")
            overlay.show_transcription(text)
            time.sleep(1)
            
            if is_keybinding_request(text):
                logger.info("User asking for keybinding...")
                tts.speak("Looking up keybinding", wait=True)
                
                suggestion = keybinding_suggester.suggest(text)
                
                if suggestion:
                    logger.info(f"Found keybinding:\n{suggestion}")
                    overlay.show_result(suggestion)
                    tts.speak(suggestion, wait=True)
                    time.sleep(3)
                else:
                    logger.warning("No keybinding found for this action")
                    overlay.show_error("No keybinding found")
                    tts.speak("No keybinding found for that action", wait=True)
                    time.sleep(2)
                continue
            
            if is_question(text):
                logger.info("User asking a question...")
                overlay.show_result("Thinking...")
                tts.speak("Let me think", wait=True)
                
                try:
                    relevant_history = []
                    if conversation_history:
                        last_exchange = conversation_history[-1]
                        if questions_are_related(text, last_exchange['question'], last_exchange['answer']):
                            relevant_history = conversation_history
                            logger.info(f"Question is related - using {len(relevant_history)} previous exchanges")
                        else:
                            logger.info("Question is unrelated - starting fresh context")
                    
                    answer = planner.answer_question(text, relevant_history)
                    
                    if answer:
                        logger.info(f"Answer: {answer}")
                        overlay.show_result("✓ Answer ready")
                        
                        conversation_history.append({
                            'question': text,
                            'answer': answer
                        })
                        
                        if len(conversation_history) > MAX_HISTORY:
                            conversation_history.pop(0)
                        
                        logger.info(f"Conversation history now has {len(conversation_history)} exchanges")
                        
                        tts.speak(answer, wait=False)
                        estimated_seconds = len(answer.split()) * 0.4
                        time.sleep(max(estimated_seconds, 3))
                    else:
                        logger.warning("Could not answer question")
                        overlay.show_error("Could not answer")
                        tts.speak("I'm not sure about that", wait=True)
                        time.sleep(2)
                except Exception as e:
                    logger.error(f"Failed to answer: {e}")
                    overlay.show_error("Answer failed")
                    tts.speak("Sorry, I had trouble answering that", wait=True)
                    time.sleep(2)
                continue
            
            logger.info("Executing command...")
            
            logger.info("Planning actions with LLM...")
            start_time = time.time()
            action_plan = planner.plan(text)
            plan_time = time.time() - start_time
            logger.info(f"Planning complete in {plan_time:.2f}s")
            
            if not action_plan or not action_plan.get('actions'):
                logger.warning("No valid actions planned")
                overlay.show_error("Could not understand command")
                tts.speak("I didn't understand that command", wait=True)
                time.sleep(2)
                continue
            
            logger.info(f"Action plan: {action_plan}")
            
            spoken_response = action_plan.get('spoken_response', '')
            
            if spoken_response:
                tts.speak(spoken_response, wait=True)
            
            logger.info("Executing actions...")
            try:
                dispatcher.dispatch(action_plan)
                overlay.show_result("✓ Done")
                logger.info("Actions completed successfully\n")
                
                if not spoken_response:
                    tts.speak("Done", wait=True)
                    
            except Exception as e:
                logger.error(f"Execution failed: {e}")
                import traceback
                traceback.print_exc()
                overlay.show_error("Execution failed")
                tts.speak("Command failed", wait=True)
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("\nShutting down...")
        sys.exit(0)


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal_handler)
    main()
