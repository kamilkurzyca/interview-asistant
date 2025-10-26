import logging
import sys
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

speech_to_text_engine = SpeechToTextEngine()

print(speech_to_text_engine.transcribe_from_stream())