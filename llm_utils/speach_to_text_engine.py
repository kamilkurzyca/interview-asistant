from openai import OpenAI
import tempfile
import os
import time
from audio_recorder.audio_recorder import AudioRecorder

class SpeechToTextEngine(AudioRecorder):
    def __init__(self):
        super().__init__()
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model='whisper-1'        


    def transcribe_from_stream(self) -> str:
        while True:
            audio_data = self.record_chunk()
            with tempfile.NamedTemporaryFile(suffix=".wav") as tmpfile:
                self.save_wav(tmpfile.name, audio_data)
                transcription = self.client.audio.transcriptions.create(
                    model=self.model,
                    file=open(tmpfile.name, "rb")
                )
                if transcription.text:
                    return transcription.text
                else:
                    time.sleep(1)