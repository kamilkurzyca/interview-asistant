from openai import OpenAI
import tempfile
import os
import threading
import queue
import logging
from audio_recorder.audio_recorder import AudioRecorder

logger = logging.getLogger(__name__)

class SpeechToTextEngine(AudioRecorder):
    def __init__(self, 
                 rate: int = 16000, 
                 channels: int = 1, 
                 chunk: int = 15,
                 capture_all_inputs: bool = True):
        """
        Initialize SpeechToTextEngine with audio recording and transcription capabilities.
        
        Args:
            rate: Sample rate in Hz
            channels: Number of audio channels
            chunk: Recording chunk size in seconds
            capture_all_inputs: If True, captures from ALL input devices automatically
        """
        super().__init__(
            rate=rate,
            channels=channels,
            chunk=chunk,
            capture_all_inputs=capture_all_inputs
        )
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = 'whisper-1'
        
        # Queue to hold recorded audio chunks
        self.audio_queue = queue.Queue()
        self.recording_active = False
        self.recording_thread = None
        
    def start_continuous_recording(self):
        """Start continuous background recording in a separate thread."""
        if self.recording_active:
            logger.warning("Recording already active")
            return
        
        self.recording_active = True
        self.recording_thread = threading.Thread(target=self._continuous_recording_loop, daemon=True)
        self.recording_thread.start()
        logger.info("Continuous recording started")
    
    def stop_continuous_recording(self):
        """Stop the continuous background recording."""
        self.recording_active = False
        if self.recording_thread:
            self.recording_thread.join(timeout=10)
        logger.info("Continuous recording stopped")
    
    def _continuous_recording_loop(self):
        """Background thread that continuously records audio chunks."""
        logger.info("Recording loop started")
        while self.recording_active:
            try:
                audio_data = self.record_chunk(duration=self.chunk)
                self.audio_queue.put(audio_data)
                logger.debug(f"Audio chunk added to queue. Queue size: {self.audio_queue.qsize()}")
            except Exception as e:
                logger.error(f"Error in recording loop: {e}", exc_info=True)
        logger.info("Recording loop ended")

    def transcribe_from_stream(self) -> str:
        """
        Get the latest audio chunk from the queue and transcribe it.
        Returns the transcription or empty string if no audio available.
        """
        try:
            # Get the latest audio chunk (non-blocking)
            audio_data = self.audio_queue.get(timeout=1)
            
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmpfile:
                tmpfile_path = tmpfile.name
            
            try:
                self.save_wav(tmpfile_path, audio_data)
                with open(tmpfile_path, "rb") as audio_file:
                    transcription = self.client.audio.transcriptions.create(
                        model=self.model,
                        file=audio_file
                    )
               
                return transcription.text
                
            finally:
                # Clean up temporary file
                if os.path.exists(tmpfile_path):
                    os.remove(tmpfile_path)
        
        except queue.Empty:
            logger.debug("No audio chunk available in queue")
            return ""
        except Exception as e:
            logger.error(f"Error during transcription: {e}", exc_info=True)
            return ""