from openai import OpenAI
import tempfile
import os
import time
from audio_recorder.audio_recorder import AudioRecorder

class SpeechToTextEngine(AudioRecorder):
    def __init__(self, 
                 rate: int = 16000, 
                 channels: int = 1, 
                 chunk: int = 5,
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


    def transcribe_from_stream(self) -> str:
        """
        Continuously record audio and transcribe it using OpenAI Whisper.
        Returns the first non-empty transcription.
        """
        while True:
            audio_data = self.record_chunk()
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmpfile:
                tmpfile_path = tmpfile.name
            
            try:
                self.save_wav(tmpfile_path, audio_data)
                with open(tmpfile_path, "rb") as audio_file:
                    transcription = self.client.audio.transcriptions.create(
                        model=self.model,
                        file=audio_file
                    )
                if transcription.text:
                    return transcription.text
                else:
                    time.sleep(1)
            finally:
                # Clean up temporary file
                if os.path.exists(tmpfile_path):
                    os.remove(tmpfile_path)