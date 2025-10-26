import streamlit as st
import time
import logging
from dotenv import load_dotenv

load_dotenv()

from llm_utils.speach_to_text_engine import SpeechToTextEngine
from llm_utils.question_extractor import QuestionExtractor

# Configure logging
logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
    level=logging.INFO,
)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'question_extractor' not in st.session_state:
    st.session_state.question_extractor = QuestionExtractor()
if 'speech_to_text_engine' not in st.session_state:
    st.session_state.speech_to_text_engine = SpeechToTextEngine()
if 'recording_active' not in st.session_state:
    st.session_state.recording_active = False
if 'llm_processing' not in st.session_state:
    st.session_state.llm_processing = False
if 'pending_transcripts' not in st.session_state:
    st.session_state.pending_transcripts = []

st.title("🎤 AI Job Interview Assistant")
st.markdown("---")

# Sidebar controls
with st.sidebar:
    st.header("Controls")
    
    if not st.session_state.recording_active:
        if st.button("🎙️ Start Recording", use_container_width=True):
            st.session_state.recording_active = True
            st.session_state.speech_to_text_engine.start_continuous_recording()
            st.success("Recording started!")
            st.rerun()
    else:
        if st.button("⏹️ Stop Recording", use_container_width=True):
            st.session_state.recording_active = False
            st.session_state.speech_to_text_engine.stop_continuous_recording()
            st.info("Recording stopped!")
            st.rerun()
    
    st.markdown("---")
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.markdown(f"**Status:** {'🟢 Recording' if st.session_state.recording_active else '🔴 Stopped'}")
    st.markdown(f"**Processing:** {'⏳ Yes' if st.session_state.llm_processing else '✅ No'}")

# Display chat messages
st.subheader("Conversation History")
chat_container = st.container()

with chat_container:
    if len(st.session_state.messages) == 0:
        st.info("No messages yet. Start recording to capture interview questions!")
    else:
        for message in st.session_state.messages:
            if message['role'] == 'transcript':
                with st.chat_message("user", avatar="🎤"):
                    st.markdown(f"**Transcript:** {message['content']}")
            elif message['role'] == 'question':
                with st.chat_message("assistant", avatar="❓"):
                    st.markdown(f"**Question Detected:** {message['content']}")
            elif message['role'] == 'answer':
                with st.chat_message("assistant", avatar="🤖"):
                    # Check if this is a direct message or expert answer
                    if 'content' in message:
                        # Direct message from agent (simple elaboration)
                        st.markdown(f"**💬 Response:**\n\n{message['content']}")
                    else:
                        # Expert answer format - only display fields that are not N/A
                        question = message.get('question', 'N/A')
                        topic = message.get('topic', 'N/A')
                        answer = message.get('answer', 'N/A')
                        confidence = message.get('confidence', 'N/A')
                        
                        if question != 'N/A':
                            st.markdown(f"**📌 Question:** {question}")
                        if topic != 'N/A':
                            st.markdown(f"**🏷️ Topic:** {topic}")
                        if answer != 'N/A':
                            st.markdown(f"**💡 Answer:**\n\n{answer}")
                        if confidence != 'N/A':
                            st.markdown(f"**📊 Confidence:** {confidence}")
        
        # Add anchor element and auto-scroll script
        st.markdown('<div id="bottom-anchor"></div>', unsafe_allow_html=True)
        st.markdown("""
            <script>
                // Scroll to bottom when new messages appear
                const anchor = document.getElementById('bottom-anchor');
                if (anchor) {
                    anchor.scrollIntoView({ behavior: 'smooth', block: 'end' });
                }
            </script>
        """, unsafe_allow_html=True)

def process_llm(text):
    """Process LLM call and return result."""
    try:
        result = st.session_state.question_extractor.get_question(text)
        logging.info(f"LLM Result type: {type(result)}")
        logging.info(f"LLM Result: {result}")
        return result
    except Exception as e:
        logging.error(f"Error in LLM processing: {e}", exc_info=True)
        return {"error": str(e)}

# Background listening loop - check for new audio first
if st.session_state.recording_active and not st.session_state.llm_processing:
    # Check for new transcriptions
    text = st.session_state.speech_to_text_engine.transcribe_from_stream()
    if text and text.strip():
        # Add transcript to messages
        st.session_state.messages.append({
            "role": "transcript",
            "content": text
        })
        
        # Add to pending transcripts for processing
        st.session_state.pending_transcripts.append(text)
        
        # Rerun to process
        st.rerun()

# Process pending transcripts
if st.session_state.pending_transcripts and not st.session_state.llm_processing:
    st.session_state.llm_processing = True
    transcript = st.session_state.pending_transcripts.pop(0)
    
    with st.spinner("🤔 Processing..."):
        result = process_llm(transcript)
        
        # Handle different response types
        if isinstance(result, str):
            # Agent returned a string output
            st.session_state.messages.append({
                "role": "answer",
                "content": result
            })
        elif isinstance(result, dict):
            if "error" in result:
                st.session_state.messages.append({
                    "role": "answer",
                    "content": f"Error: {result['error']}"
                })
            # Check if it's a full answer from the expert
            elif "answer" in result:
                st.session_state.messages.append({
                    "role": "answer",
                    "question": result.get('question', 'N/A'),
                    "topic": result.get('topic', 'N/A'),
                    "answer": result.get('answer', 'N/A'),
                    "confidence": result.get('confidence', 'N/A')
                })
            elif result.get('question') == "":
                # No question detected - don't add to chat
                pass
            # Check if it's a direct message from the agent
            elif "message" in result:
                st.session_state.messages.append({
                    "role": "answer",
                    "content": result['message']
                })
            else:
                # Fallback for any other dict format
                st.session_state.messages.append({
                    "role": "answer",
                    "content": str(result)
                })
    
    st.session_state.llm_processing = False
    # Continue to check for more audio
    if st.session_state.recording_active:
        st.rerun()

# Keep checking for new audio when recording is active
if st.session_state.recording_active and not st.session_state.llm_processing and not st.session_state.pending_transcripts:
    time.sleep(0.5)  # Small delay to avoid too frequent checks
    st.rerun()
