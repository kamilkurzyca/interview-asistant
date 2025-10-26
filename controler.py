import logging
import sys
import time

logging.basicConfig(
    stream=sys.stdout,
    format="%(asctime)s,%(msecs)d %(name)s %(levelname)s [%(module)s:%(funcName)s] %(message)s",
    datefmt="%H:%M:%S",
    level=logging.INFO,
    force=True,
)
from dotenv import load_dotenv
load_dotenv()


from llm_utils.speach_to_text_engine import SpeechToTextEngine
from llm_utils.question_extractor import QuestionExtractor
import threading


question_extractor = QuestionExtractor()
speech_to_text_engine = SpeechToTextEngine()

# Start continuous recording in background
speech_to_text_engine.start_continuous_recording()

# Flag to track if LLM is processing
llm_processing = False

def process_llm(text):
    """Process LLM call in a separate thread to avoid blocking recording."""
    global llm_processing
    try:
        result = question_extractor.get_question(text)
        
        # Check if we got an answer from the expert
        if isinstance(result, str):
            # Agent returned a string output
            print(f"\n{'='*60}")
            print(f"Agent Response: {result}")
            print(f"{'='*60}\n")
        elif isinstance(result, dict):
            # Check if it's a full answer from the expert
            if "answer" in result:
                print(f"\n{'='*60}")
                print(f"Question: {result.get('question', 'N/A')}")
                print(f"Topic: {result.get('topic', 'N/A')}")
                print(f"Answer: {result.get('answer', 'N/A')}")
                print(f"Confidence: {result.get('confidence', 'N/A')}")
                print(f"{'='*60}\n")
            elif result.get('question') == "":
                print(f"No question detected in the transcript.")
            else:
                print(f"LLM Response: {result}")
        else:
            print(f"LLM Response: {result}")
            
    except Exception as e:
        logging.error(f"Error in LLM processing: {e}", exc_info=True)
    finally:
        llm_processing = False

try:
    while True:
        text = speech_to_text_engine.transcribe_from_stream()
        if text:
            print(f"Transcription: {text}")
            
            # Start LLM processing in background thread if not already processing
            if not llm_processing:
                llm_processing = True
                llm_thread = threading.Thread(target=process_llm, args=(text,), daemon=True)
                llm_thread.start()
        else:
            time.sleep(0.1)  # Short sleep to avoid busy waiting

except KeyboardInterrupt:
    print("\nStopping...")
    speech_to_text_engine.stop_continuous_recording()
    print("Stopped.")

