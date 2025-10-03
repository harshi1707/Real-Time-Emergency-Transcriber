import torch
from faster_whisper import WhisperModel

# Load the Faster-Whisper model (use "small" for balance of speed/accuracy)
model = WhisperModel("small", device="auto", compute_type="float16" if torch.cuda.is_available() else "float32")

def transcribe_audio(audio):
    """
    Transcribes audio from a torch tensor (16kHz mono) using Faster-Whisper.

    Args:
        audio (torch.Tensor): Audio tensor in 16kHz mono format.

    Returns:
        str: Transcribed text.
    """
    # Convert torch tensor to numpy array
    audio_np = audio.squeeze().numpy()
    segments, info = model.transcribe(audio_np, beam_size=5, vad_filter=True, vad_parameters=dict(threshold=0.5, min_speech_duration_ms=250))
    text = ""
    for segment in segments:
        text += segment.text
    return text.strip()