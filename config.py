"""Configuration for voice assistant"""

# Whisper settings
WHISPER_MODEL = "small"  # tiny, base, small, medium, large
WHISPER_DEVICE = "cpu"  # cuda or cpu
WHISPER_COMPUTE_TYPE = "float32"  # float16 for GPU, int8 for CPU

# Ollama settings
OLLAMA_MODEL = "llama3.2:3b"  # or phi3:mini
OLLAMA_HOST = "http://localhost:11434"

# Audio settings
SAMPLE_RATE = 16000
CHANNELS = 1

# Hotkey for recording (X11 keycode)
RECORD_HOTKEY = "Alt_R"  # Right Super/Windows key
# Alternative: use pynput Key.alt_r for Right Alt

# Browser settings
BROWSER_HEADLESS = False  # Set to True for headless mode
YOUTUBE_URL = "https://www.youtube.com"

# Action timeout (seconds)
ACTION_TIMEOUT = 30
