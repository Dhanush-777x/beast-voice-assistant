# Beast Voice Assistant

A powerful, context-aware voice assistant for Linux (bspwm) with natural language understanding, web search capabilities, and system control.

## Features

- 🎤 **Push-to-talk voice input** with Whisper transcription
- 🧠 **Smart LLM-powered planning** using Ollama
- 🔊 **High-quality text-to-speech** using Piper TTS
- 🌐 **Web search integration** for current information
- 🎹 **Keybinding suggestions** for system shortcuts
- 💬 **Context-aware conversations** with intelligent relevance detection
- ⚡ **System automation** - control workspaces, apps, and browser
- 🎬 **YouTube integration** - search and play videos hands-free

> [!NOTE]
>
> - Beast is built around my personal workflows. Feel free to clone it and customize it for your use case.

## Requirements

### System Dependencies

```bash
# Audio
sudo pacman -S portaudio python-sounddevice

# Speech recognition
pip install openai-whisper --break-system-packages

# TTS (choose one)
sudo pacman -S piper-tts          # Recommended - high quality
# OR
pip install pyttsx3 --break-system-packages  # Fallback

# System control
sudo pacman -S xdotool

# LLM
# Install Ollama from https://ollama.ai
ollama pull llama3.2:3b
```

### Python Dependencies

```bash
pip install numpy pynput requests ollama --break-system-packages
```

## Installation

1. **Clone or download** all files to a directory

2. **Create a config.py file:**

```python
OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_HOST = "http://localhost:11434"
RECORD_HOTKEY = "Alt_R"
```

## Usage

### Starting Beast

```bash
python main.py
```

### Basic Controls

- **Hold Alt_R (Right Alt)** - Start recording
- **Release Alt_R** - Stop recording and process

### Example Commands

#### Questions (with context)

```
You: "What is artificial intelligence?"
Beast: "Artificial intelligence is the ability of computers..."

You: "Explain it in simple terms"  ← Uses context from previous answer
Beast: "Think of AI as teaching computers to learn from examples..."

You: "Who is the current president of India?"  ← New topic, fresh context
Beast: [Searches web for current information]
```

#### System Commands

```
"Open YouTube"
"Play relaxing music on YouTube"
"Switch to workspace 2"
"Open kitty"
```

#### Keybinding Help

```
"How do I take a screenshot?"
"How do I open file manager?"
```

## How It Works

### Smart Context Detection

Beast intelligently determines if your question is related to previous conversation:

- **Uses context** if question contains follow-up words ("it", "that", "explain more")
- **Uses context** if question shares meaningful words with previous Q&A
- **Starts fresh** if question is about a completely different topic

This prevents outdated context from contaminating new questions!

### Web Search Integration

Beast automatically searches the web when:

- You ask about current events or news
- You need recent information (after December 2023)
- The question requires facts Beast doesn't know

## Configuration

### Changing the Hotkey

Edit `config.py`:

```python
RECORD_HOTKEY = "Alt_R"      # Right Alt (default)
# RECORD_HOTKEY = "Alt_L"    # Left Alt
# RECORD_HOTKEY = "Super_R"  # Right Super/Windows
# RECORD_HOTKEY = "Control_R" # Right Control
```

### Changing the LLM Model

Edit `config.py`:

```python
OLLAMA_MODEL = "llama3.2:3b"    # Fast, good quality
# OLLAMA_MODEL = "llama3.1:8b"  # Better quality, slower
# OLLAMA_MODEL = "mistral"      # Alternative
```

### Adding Custom Keybindings

Edit `keybinding_helper.py`, add to the `_init_default_keybindings()` method:

```python
{
    "keys": "super + t",
    "action": "Your custom action",
    "keywords": ["keyword1", "keyword2", "trigger phrase"]
}
```

## Troubleshooting

### "Audio too quiet"

- Check your microphone volume in `pavucontrol`
- Speak closer to the microphone
- Adjust input levels in system settings

### "No speech detected"

- Hold the hotkey longer (minimum 0.3 seconds)
- Ensure microphone is not muted
- Check microphone selection in system settings

### TTS not working

1. **Check Piper installation:**
   ```bash
   which piper-tts
   ls ~/.local/share/piper/voices/
   ```
2. **If Piper is missing**, install it:
   ```bash
   sudo pacman -S piper-tts
   ```
3. **Fallback to espeak:**
   ```bash
   pip install pyttsx3 --break-system-packages
   ```

### LLM errors

1. **Ensure Ollama is running:**
   ```bash
   systemctl status ollama
   # or
   ollama serve
   ```
2. **Check model is downloaded:**
   ```bash
   ollama list
   ```

### YouTube search not working

- Ensure browser is Brave (or modify `browser_executor.py` for your browser)
- Check that `xdotool` is installed
- Verify browser is on workspace 2 (or update `browser_workspace` variable)

## Tips

1. **Speak clearly** and at normal pace
2. **Questions vs Commands**: Beast automatically detects if you're asking a question or giving a command
3. **Related questions**: Follow-up questions automatically use context from previous answers

## License

Free to use and modify for personal use.
