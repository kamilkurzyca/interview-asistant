import wave
import logging
import sounddevice as sd
import numpy as np

logger = logging.getLogger(__name__)


class AudioRecorder:
    def __init__(self, rate: int = 16000, channels: int = 1, chunk: int = 5):
        self.rate = rate
        self.channels = channels
        self.chunk = chunk
        logger.info(f"AudioRecorder initialized with rate={rate}Hz, channels={channels}, chunk={chunk}s")
    
    def record_chunk(self, duration: int = 5):
        try:
            logger.info(f"Starting audio recording for {duration} seconds...")
            recording = sd.rec(int(duration * self.rate), samplerate=self.rate, channels=self.channels)
            sd.wait()
            audio_data = np.int16(recording * 32767)
            logger.info(f"Recording completed successfully. Captured {len(audio_data)} samples")
            return audio_data
        except Exception as e:
            logger.error(f"Error during recording: {e}", exc_info=True)
            raise

    def save_wav(self, filename: str, data: np.ndarray):
        try:
            logger.info(f"Saving audio to {filename}...")
            with wave.open(filename, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(2)
                wf.setframerate(self.rate)
                wf.writeframes(data.tobytes())
            logger.info(f"Audio file saved successfully: {filename} ({len(data)} samples)")
        except Exception as e:
            logger.error(f"Error saving audio file {filename}: {e}", exc_info=True)
            raise