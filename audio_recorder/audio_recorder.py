import wave
import logging
import sounddevice as sd
import numpy as np
from typing import Optional, List, Dict
import threading

logger = logging.getLogger(__name__)


class AudioRecorder:
    def __init__(self, rate: int = 16000, channels: int = 1, chunk: int = 25, 
                 capture_all_inputs: bool = True):
        """
        Initialize AudioRecorder to capture audio from all available input channels.
        
        Args:
            rate: Sample rate in Hz
            channels: Number of audio channels for output
            chunk: Recording chunk size in seconds
            capture_all_inputs: If True, captures from ALL input devices and mixes them
        """
        self.rate = rate
        self.channels = channels
        self.chunk = chunk
        self.capture_all_inputs = capture_all_inputs
        
        logger.info(f"AudioRecorder initialized with rate={rate}Hz, channels={channels}, chunk={chunk}s")
        
        if capture_all_inputs:
            self.input_devices = self._get_all_input_devices()
            logger.info(f"Capture ALL inputs enabled. Found {len(self.input_devices)} input devices:")
            for dev_id, dev_info in self.input_devices.items():
                logger.info(f"  - [{dev_id}] {dev_info['name']} ({dev_info['channels']} channels)")
        else:
            self.input_devices = None
            logger.info("Using default input device only")
        
    def _get_all_input_devices(self) -> Dict[int, Dict]:
        """Get all available input devices."""
        devices = sd.query_devices()
        input_devices = {}
        
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                input_devices[i] = {
                    'name': device['name'],
                    'channels': device['max_input_channels'],
                    'sample_rate': device['default_samplerate']
                }
        
        return input_devices
    

    
    def record_chunk(self, duration: int = 5):
        """Record audio from all available input channels and mix them together."""
        try:
            if not self.capture_all_inputs or not self.input_devices:
                # Simple single-device recording (default device)
                return self._record_default_device(duration)
            else:
                # Record from all input devices simultaneously
                return self._record_all_devices(duration)
        except Exception as e:
            logger.error(f"Error during recording: {e}", exc_info=True)
            raise
    
    def _record_default_device(self, duration: int):
        """Record from default input device only."""
        logger.info(f"Recording from default input device for {duration} seconds...")
        recording = sd.rec(
            int(duration * self.rate), 
            samplerate=self.rate, 
            channels=self.channels
        )
        sd.wait()
        audio_data = np.int16(recording * 32767)
        logger.info(f"Recording completed. Captured {len(audio_data)} samples")
        return audio_data
    
    def _record_all_devices(self, duration: int):
        """Record from ALL input devices simultaneously and mix them together."""
        logger.info(f"Recording from {len(self.input_devices)} input devices for {duration} seconds...")
        
        # Dictionary to store buffers for each device
        device_buffers = {dev_id: [] for dev_id in self.input_devices.keys()}
        streams = []
        
        def create_callback(device_id):
            """Create a callback function for a specific device."""
            def callback(indata, frames, time_info, status):
                if status:
                    logger.warning(f"Device {device_id} status: {status}")
                device_buffers[device_id].append(indata.copy())
            return callback
        
        try:
            # Start a stream for each input device
            for dev_id, dev_info in self.input_devices.items():
                try:
                    stream = sd.InputStream(
                        samplerate=self.rate,
                        channels=min(self.channels, dev_info['channels']),  # Use min of requested and available
                        device=dev_id,
                        callback=create_callback(dev_id)
                    )
                    streams.append(stream)
                    logger.info(f"Started stream for device {dev_id}: {dev_info['name']}")
                except Exception as e:
                    logger.warning(f"Could not open device {dev_id} ({dev_info['name']}): {e}")
                    continue
            
            if not streams:
                logger.warning("No streams could be opened. Falling back to default device.")
                return self._record_default_device(duration)
            
            # Start all streams and record
            for stream in streams:
                stream.start()
            
            logger.info(f"Recording from {len(streams)} devices...")
            sd.sleep(int(duration * 1000))  # Duration in milliseconds
            
            # Stop all streams
            for stream in streams:
                stream.stop()
                stream.close()
            
            # Process and mix all device buffers
            mixed_audio = None
            active_devices = 0
            
            for dev_id, buffer in device_buffers.items():
                if not buffer:
                    logger.warning(f"No data captured from device {dev_id}")
                    continue
                
                try:
                    # Concatenate buffer chunks
                    device_audio = np.concatenate(buffer, axis=0)
                    
                    # Convert to mono if needed
                    if device_audio.ndim > 1 and device_audio.shape[1] > 1:
                        device_audio = np.mean(device_audio, axis=1, keepdims=True)
                    
                    # Initialize or add to mixed audio
                    if mixed_audio is None:
                        mixed_audio = device_audio.astype(np.float32)
                    else:
                        # Match lengths
                        min_len = min(len(mixed_audio), len(device_audio))
                        mixed_audio = mixed_audio[:min_len] + device_audio[:min_len].astype(np.float32)
                    
                    active_devices += 1
                    logger.info(f"Mixed audio from device {dev_id}: {len(device_audio)} samples")
                
                except Exception as e:
                    logger.warning(f"Error processing device {dev_id}: {e}")
                    continue
            
            if mixed_audio is None or active_devices == 0:
                logger.warning("No audio data captured from any device. Falling back to default.")
                return self._record_default_device(duration)
            
            # Average the mixed audio to prevent clipping
            mixed_audio = mixed_audio / max(active_devices, 1)
            
            # Convert to int16
            audio_data = np.int16(np.clip(mixed_audio * 32767, -32768, 32767))
            
            # Ensure correct shape
            if audio_data.ndim == 1:
                audio_data = audio_data.reshape(-1, 1)
            
            logger.info(f"Recording completed. Mixed {len(audio_data)} samples from {active_devices} devices")
            return audio_data
            
        except Exception as e:
            logger.error(f"Error in multi-device recording: {e}")
            logger.info("Falling back to default device...")
            # Clean up streams
            for stream in streams:
                try:
                    stream.close()
                except:
                    pass
            return self._record_default_device(duration)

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