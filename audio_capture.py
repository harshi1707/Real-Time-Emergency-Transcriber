import sounddevice as sd
import numpy as np
import torch
import torchaudio

def record_audio_chunk(duration=5, sample_rate=16000):
    """
    Records a chunk of live audio for the specified duration at 16kHz mono,
    suitable for Whisper ASR, and returns it as a torch tensor.

    Args:
        duration (float): Duration of the audio chunk in seconds (default: 5).
        sample_rate (int): Sample rate in Hz (default: 16000 for Whisper compatibility).

    Returns:
        torch.Tensor: Audio data as a 1D torch tensor (mono, 16kHz).
    """
    # Record audio from the default input device
    audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='float32')
    sd.wait()  # Wait for recording to finish

    # Convert numpy array to torch tensor and squeeze to 1D
    audio_tensor = torch.from_numpy(audio).squeeze()

    return audio_tensor

# Example usage for testing (can be removed in production)
if __name__ == "__main__":
    print("Recording 5 seconds of audio...")
    audio_chunk = record_audio_chunk(duration=5)
    print(f"Recorded audio shape: {audio_chunk.shape}")
    print(f"Sample rate: 16000 Hz, Mono channel")