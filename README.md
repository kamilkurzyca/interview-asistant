# 🎤 AI Interview Assistant

An intelligent, real-time AI assistant designed to help candidates during technical job interviews for AI Engineer and Data Scientist positions. The system proactively elaborates on technical topics, provides context, and generates expert-level answers to complex questions.

## 🌟 Overview

The assistant combines advanced AI agents, speech recognition, and intelligent conversation management to provide real-time support during technical interviews. It doesn't just answer questions - it actively helps you elaborate on technical topics as they come up in conversation.

## ✨ Key Features

### 🤖 Intelligent Agent Architecture
- **Dual-Agent System**: 
  - **Question Extractor Agent**: Analyzes conversations and proactively elaborates on technical topics
  - **AI Expert**: Provides deep technical answers for complex questions requiring detailed explanations
- **Context-Aware**: Maintains conversation history to provide relevant, contextual responses
- **Proactive Elaboration**: Automatically detects and elaborates on technical topics without waiting to be asked

### 🎯 Smart Question Processing
- Automatically identifies technical topics in conversations
- Differentiates between simple and complex questions
- Provides quick answers for straightforward topics
- Calls expert agent for complex technical deep-dives
- Handles coding questions, algorithms, system design, and more

### 🎙️ Real-Time Audio Capture
- **Multi-channel audio recording**: Captures from ALL available input sources
- Automatic audio mixing from multiple devices
- Continuous recording with real-time transcription
- Speech-to-text using OpenAI Whisper

### 💬 Modern Web Interface
- Beautiful Streamlit-based UI
- Real-time conversation display
- Live recording status indicators
- Clean, focused display (hides N/A fields)
- Easy-to-use controls for recording and chat management

### 🧠 Memory & Context Management
- Persistent conversation history across sessions
- Tracks previously discussed topics
- Provides context-aware responses
- Remembers when to elaborate vs. when to call expert

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Streamlit Web UI                       │
│                    (User Interface)                         │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│              Speech-to-Text Engine                          │
│           (Multi-channel Audio → Text)                      │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│              Question Extractor Agent                       │
│    • Detects technical topics                               │
│    • Elaborates on simple/moderate topics                   │
│    • Routes complex questions to expert                     │
│    • Maintains conversation memory                          │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ (Complex questions only)
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   AI Expert Agent                           │
│    • Deep technical explanations                            │
│    • Code examples and implementations                      │
│    • Mathematical proofs and formulas                       │
│    • Multi-approach solutions                               │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Installation

### Prerequisites
- Python 3.8+
- A working microphone
- API keys (OpenAI, Anthropic, or Google)

### Setup Steps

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
# Required for speech-to-text
OPENAI_API_KEY=your_openai_api_key_here

# Optional (for different LLM providers)
ANTHROPIC_API_KEY=your_anthropic_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
```

## 🎯 How to Run

### Running the Streamlit Web App

```bash
streamlit run app.py
```

This will:
- Launch a web interface in your browser (usually at `http://localhost:8501`)
- Show recording controls and conversation history
- Display real-time transcriptions and AI responses

### Running the Console Version

```bash
python controler.py
```

This will:
- Start continuous audio recording
- Print transcriptions and responses to the console
- Run until you press `Ctrl+C`

## 📖 Usage Guide

### Using the Web Interface

1. **Start the App**: Run `streamlit run app.py`
2. **Start Recording**: Click the "🎙️ Start Recording" button in the sidebar
3. **Speak Naturally**: The system captures all audio from your microphone
4. **View Responses**: AI responses appear in real-time in the chat interface
5. **Stop Recording**: Click "⏹️ Stop Recording" when done
6. **Clear History**: Use the "🗑️ Clear Chat History" button to reset

### How the AI Works

The system operates intelligently based on what you discuss:

#### ✅ Proactive Elaboration
When you mention technical topics (even casually), the AI will:
- Detect the technical concepts
- Provide helpful context and explanations
- Offer practical examples
- Enhance your understanding without waiting to be asked

**Example Topics:**
- AI/ML concepts (transformers, neural networks, CNN, RNN)
- Data structures and algorithms
- System design patterns
- Programming best practices
- Mathematical concepts

#### 🎯 Direct Answers
For simple to moderate technical questions, the AI answers directly:
- Definitions and explanations
- Basic comparisons
- Straightforward implementations
- Conceptual clarifications

#### 🧠 Expert Mode
For complex questions requiring deep thinking, the AI calls the expert:
- Multi-step algorithm implementations
- System design with trade-offs
- Extensive code examples (>20 lines)
- Mathematical proofs and formulas
- Multiple solution approaches
- Advanced optimization problems

### Audio Capture Features

#### Multi-Channel Recording
The system automatically captures from **ALL available input devices**:
- Microphone
- Line-in devices
- Virtual audio devices (like BlackHole)
- Any other input sources

#### Capturing System Audio (Optional)
To also capture interviewer's voice from video calls:

**On macOS:**
```bash
brew install blackhole-2ch
```

**On Windows:**
Install VB-Audio Virtual Cable

The AudioRecorder will automatically detect and use these virtual devices!

## 🛠️ Advanced Usage

### Using Components Programmatically

#### Audio Recording
```python
from audio_recorder.audio_recorder import AudioRecorder

# Capture from ALL input devices (default)
recorder = AudioRecorder(capture_all_inputs=True)
audio_data = recorder.record_chunk(duration=5)
recorder.save_wav("recording.wav", audio_data)

# List available devices
AudioRecorder.list_devices()
```

#### Speech-to-Text
```python
from llm_utils.speach_to_text_engine import SpeechToTextEngine

engine = SpeechToTextEngine()
engine.start_continuous_recording()

# Get transcription
text = engine.transcribe_from_stream()
print(text)

engine.stop_continuous_recording()
```

#### Question Extraction and Processing
```python
from llm_utils.question_extractor import QuestionExtractor

extractor = QuestionExtractor()

# Process text and get AI response
result = extractor.get_question("What is a transformer architecture?")
print(result)

# Clear conversation memory
extractor.clear_memory()
```

#### AI Expert
```python
from llm_utils.ai_expert import AIExpert

expert = AIExpert()

# Get expert answer for complex questions
answer = expert.get_answer("Implement a binary search tree with AVL balancing")
print(answer)
```

## 📁 Project Structure

```
interview-asistant/
├── app.py                              # Streamlit web application
├── controler.py                        # Console-based controller
├── audio_recorder/
│   └── audio_recorder.py               # Multi-channel audio recording
├── llm_utils/
│   ├── llm_engine.py                   # LLM integration (OpenAI, Anthropic, Google)
│   ├── prompts.py                      # Prompt templates for agents
│   ├── question_extractor.py           # Question extraction agent
│   ├── ai_expert.py                    # Expert answer agent
│   └── speach_to_text_engine.py        # Speech-to-text with Whisper
├── abstracts/
│   └── abstracts.py                    # Data models (Question, QuestionAndAnswer)
├── requirements.txt                     # Python dependencies
├── .env                                # API keys (create this)
└── README.md                           # This file
```

## 🐛 Troubleshooting

### Microphone Issues
**Problem**: Microphone not detected
- Check system audio settings
- Grant microphone permissions:
  - **macOS**: System Preferences → Security & Privacy → Microphone
  - **Windows**: Settings → Privacy → Microphone
  - **Linux**: Check PulseAudio/ALSA settings

### API Errors
**Problem**: API key errors or rate limits
- Verify API keys in `.env` file
- Check internet connection
- Ensure sufficient API credits
- Try switching LLM providers (edit `llm_engine.py`)

### Import Errors
**Problem**: Module not found errors
- Activate virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`
- Ensure Python 3.8+ is installed

### Audio Capture Issues
**Problem**: Audio not being captured
- Check that devices are configured as input devices
- Run `python -c "from audio_recorder.audio_recorder import AudioRecorder; AudioRecorder.list_devices()"`
- For system audio, ensure BlackHole/VB-Cable is installed
- Check logs when starting the app for device detection

### Streamlit Issues
**Problem**: Streamlit not launching
- Install streamlit: `pip install streamlit`
- Try: `python -m streamlit run app.py`
- Check port 8501 is not in use

## 🔧 Configuration

### Changing LLM Providers

Edit the model in respective files:

**Question Extractor** (`llm_utils/question_extractor.py`):
```python
self.engine = Engine()  # Uses default: Google Gemini Flash
```

**AI Expert** (`llm_utils/ai_expert.py`):
```python
self.engine = Engine(model_type="google", model_name="gemini-2.5-pro")
```

Available options:
- `model_type`: "openai", "anthropic", "google"
- `model_name`: e.g., "gpt-4", "claude-3-sonnet", "gemini-2.5-pro"

### Adjusting Agent Behavior

Edit prompts in `llm_utils/prompts.py`:
- `get_agent_prompt()`: Controls question extraction and elaboration
- `get_answer_prompt()`: Controls expert answer generation

## 🎓 Use Cases

- **Technical Interview Preparation**: Practice with real-time AI feedback
- **Learning Tool**: Get instant explanations of technical concepts
- **Interview Support**: Real-time assistance during actual interviews
- **Knowledge Checking**: Verify your understanding of topics
- **Concept Elaboration**: Deep-dive into technical subjects

## ⚖️ Ethical Considerations

This tool is designed for:
- ✅ Learning and practice
- ✅ Interview preparation
- ✅ Technical education

**Please use responsibly**. Using AI assistance during actual job interviews without disclosure may be considered dishonest by employers.

## 🚧 Project Status

**Active Development** - This project is continuously being improved with new features and enhancements.

## 📝 License

[Add your license here]

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Contact

[Add your contact information here]

---

**Made with ❤️ to help candidates ace technical interviews**
