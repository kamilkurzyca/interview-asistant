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
- The application will continuously listen and transcribe
- Press `Ctrl+C` to stop the application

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

