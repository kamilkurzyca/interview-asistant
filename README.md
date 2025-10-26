# AI-Based Job Interview Assistant

This project is an AI-powered job interview assistant designed to help candidates answer questions asked by HR in real-time during interviews.

## Overview

The assistant leverages:
- **AI Agents**: Intelligent agents that process and generate appropriate responses to interview questions
- **Speech-to-Text**: Real-time audio transcription to capture HR questions as they are asked
- **Text-to-Speech**: Converts generated responses back to audio for natural conversation flow

## Key Features

- Real-time question processing and response generation
- Agent-based architecture for intelligent decision-making
- Speech recognition for seamless audio input
- **Multi-channel audio capture**: Automatically records from ALL available input sources on your computer
- Natural language processing for context-aware responses
- Designed to assist with common HR interview scenarios

## Project Status

This project is currently under development.

## Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd interview-asistant
```

2. **Create a virtual environment** (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**:
Create a `.env` file in the project root with your API keys:
```bash
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here  # Optional
GOOGLE_API_KEY=your_google_api_key_here  # Optional
```

## How It Works

The AudioRecorder now **automatically captures from ALL available input channels** on your computer:
- Microphone
- Line-in devices
- Virtual audio devices (like BlackHole for system audio)
- Any other input sources

All audio streams are mixed together automatically - no manual configuration needed!

## How to Run

### Running the Interview Assistant

To start the interview assistant application:

```bash
python app.py
```

**What it does:**
- Starts listening to your microphone for audio input
- Transcribes speech in real-time using speech-to-text
- Processes interview questions and generates appropriate responses

**Requirements:**
- A working microphone connected to your computer
- Stable internet connection for API calls
- Valid API keys configured in `.env` file

**Usage Tips:**
- Speak clearly into your microphone
- The application automatically captures from ALL input devices
- The system will mix audio from all sources (mic, system audio, etc.)
- Press `Ctrl+C` to stop the application

**Capturing System Audio (Optional):**
If you want to also capture what you hear (e.g., interviewer's voice in a video call):
1. Install BlackHole: `brew install blackhole-2ch`
2. Set your system output to include BlackHole
3. The AudioRecorder will automatically detect and capture from it!

No manual device configuration needed - it just works!

### Troubleshooting

**Microphone not detected:**
- Check your system audio settings
- Ensure your microphone has proper permissions
- On macOS: System Preferences → Security & Privacy → Microphone
- On Windows: Settings → Privacy → Microphone

**Import errors:**
- Make sure you've activated your virtual environment
- Reinstall dependencies: `pip install -r requirements.txt`

**API errors:**
- Verify your API keys in the `.env` file
- Check your internet connection
- Ensure you have sufficient API credits

**Multi-channel capture issues:**
- The system automatically captures from all available input devices
- To see which devices are being used, check the logs when starting the app
- If a specific device isn't being captured, check it's properly configured as an input device
- For system audio capture: Install BlackHole (`brew install blackhole-2ch`)

## Advanced Usage

### Programmatic Usage

You can use the audio recorder directly in your code:

```python
from audio_recorder.audio_recorder import AudioRecorder

# Capture from ALL input devices (default behavior)
recorder = AudioRecorder(capture_all_inputs=True)
audio_data = recorder.record_chunk(duration=5)
recorder.save_wav("all_inputs.wav", audio_data)

# Or use only the default input device
recorder = AudioRecorder(capture_all_inputs=False)
audio_data = recorder.record_chunk(duration=5)
recorder.save_wav("default_only.wav", audio_data)
```

### With Speech-to-Text

```python
from llm_utils.speach_to_text_engine import SpeechToTextEngine

# Capture and transcribe from ALL input devices (default)
engine = SpeechToTextEngine(capture_all_inputs=True)
text = engine.transcribe_from_stream()
print(text)  # Contains audio from all sources mixed together

# Or use only the default input device
engine = SpeechToTextEngine(capture_all_inputs=False)
text = engine.transcribe_from_stream()
```

### List Available Devices

```python
from audio_recorder.audio_recorder import AudioRecorder

# See all available audio devices
AudioRecorder.list_devices()
```

## Project Structure

```
interview-asistant/
├── app.py                          # Main application entry point
├── audio_recorder/
│   └── audio_recorder.py          # Multi-channel audio recording
├── llm_utils/
│   ├── llm_engine.py              # LLM integration
│   ├── prompts.py                 # Prompt templates
│   └── speach_to_text_engine.py   # Speech-to-text with Whisper
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

