from flask import Flask, request, jsonify, send_file
from flask_socketio import SocketIO, emit
import torch
import torchaudio
import torchaudio.transforms
import io
import os
import subprocess
import traceback
import uuid
import numpy as np
import threading
import queue
import eventlet
from whisper_transcribe import transcribe_audio
from summarizer import summarize_text

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Global variables for real-time transcription
audio_buffers = {}  # sid -> audio buffer
transcription_threads = {}  # sid -> thread
stop_events = {}  # sid -> threading.Event
@app.route('/')
def root():
    return send_file('index.html')


@app.route('/transcribe', methods=['POST'])
def transcribe():
    """
    POST endpoint to transcribe and summarize an uploaded audio file.
    Accepts audio file via multipart/form-data with key 'audio'.
    Returns JSON with 'transcription' and 'summary'.
    For live streaming, the client can send audio chunks repeatedly.
    """
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    file = request.files['audio']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    try:
        # Save uploaded file temporarily with unique name
        temp_input = f'temp_input_{uuid.uuid4().hex}.webm'
        file.save(temp_input)
        print(f"Saved file to {temp_input}")

        # Load the audio directly with torchaudio
        audio, sr = torchaudio.load(temp_input)
        print(f"Loaded audio: shape {audio.shape}, sr {sr}")

        # Resample to 16kHz if necessary
        if sr != 16000:
            resampler = torchaudio.transforms.Resample(sr, 16000)
            audio = resampler(audio)

        # Convert to mono if necessary
        if audio.shape[0] > 1:
            audio = audio.mean(dim=0, keepdim=True)

        print(f"Processed audio: shape {audio.shape}, sr 16000")

        # Clean up temp file
        os.remove(temp_input)

        # Transcribe the audio
        transcription = transcribe_audio(audio)
        print(f"Transcription result: '{transcription}'")

        # Summarize the transcription if not empty
        if transcription.strip():
            summary = summarize_text(transcription)
            print(f"Summary result: '{summary}'")
        else:
            summary = ''
            print("Transcription is empty, no summary generated")

        return jsonify({'transcription': transcription, 'summary': summary})

    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()
        # Clean up temp file if it exists
        if 'temp_input' in locals() and os.path.exists(temp_input):
            try:
                os.remove(temp_input)
            except Exception as cleanup_e:
                print(f"Error cleaning up {temp_input}: {cleanup_e}")
        return jsonify({'error': str(e)}), 500

# WebSocket event handlers for real-time transcription
@socketio.on('connect')
def handle_connect():
    print(f"Client connected: {request.sid}")
    audio_buffers[request.sid] = []
    stop_events[request.sid] = threading.Event()

@socketio.on('disconnect')
def handle_disconnect():
    print(f"Client disconnected: {request.sid}")
    if request.sid in stop_events:
        stop_events[request.sid].set()
    if request.sid in audio_buffers:
        del audio_buffers[request.sid]
    if request.sid in stop_events:
        del stop_events[request.sid]

@socketio.on('start_recording')
def handle_start_recording():
    print(f"Starting recording for {request.sid}")
    # Start transcription green thread
    transcription_threads[request.sid] = eventlet.spawn(transcription_worker, request.sid)
    print(f"Green thread spawned for {request.sid}")

@socketio.on('audio_chunk')
def handle_audio_chunk(data):
    print(f"Received audio_chunk for {request.sid}, data length: {len(data)} bytes")
    # data is binary audio data
    # Convert to numpy array (assuming 16-bit PCM)
    audio_np = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
    print(f"Converted to numpy array, shape: {audio_np.shape}, max abs: {np.max(np.abs(audio_np))}")
    audio_buffers[request.sid].append(audio_np)

@socketio.on('stop_recording')
def handle_stop_recording():
    print(f"Stopping recording for {request.sid}")
    if request.sid in stop_events:
        stop_events[request.sid].set()

def transcription_worker(sid):
    print(f"Starting transcription worker for {sid}")
    buffer = audio_buffers[sid]
    stop_event = stop_events[sid]
    sample_rate = 16000
    window_size = int(1 * sample_rate)  # 1 second
    overlap = int(0.3 * sample_rate)  # 0.3 seconds
    step = window_size - overlap

    accumulated_audio = np.array([], dtype=np.float32)

    while not stop_event.is_set():
        # Collect new audio
        chunks_collected = 0
        while buffer:
            chunk = buffer.pop(0)
            accumulated_audio = np.concatenate([accumulated_audio, chunk])
            chunks_collected += 1

        if chunks_collected > 0:
            print(f"Collected {chunks_collected} chunks, accumulated length: {len(accumulated_audio)}")

        if len(accumulated_audio) >= window_size:
            print(f"Processing window, accumulated length: {len(accumulated_audio)}")
            # Extract window
            window = accumulated_audio[:window_size]
            accumulated_audio = accumulated_audio[step:]  # Keep overlap

            # Transcribe
            audio_tensor = torch.from_numpy(window).unsqueeze(0)
            print("Calling transcribe_audio...")
            transcription = transcribe_audio(audio_tensor)
            print(f"Transcription result: '{transcription}'")

            if transcription.strip():
                print(f"Emitting transcription: '{transcription}'")
                # Send to client
                socketio.emit('transcription', {'text': transcription}, to=sid)
            else:
                print("Transcription is empty, not emitting")

        # Small delay to prevent busy loop
        eventlet.sleep(0.1)

    print(f"Transcription worker stopping for {sid}")
    # Final transcription on remaining audio
    if len(accumulated_audio) > 0:
        print(f"Final transcription on remaining {len(accumulated_audio)} samples")
        audio_tensor = torch.from_numpy(accumulated_audio).unsqueeze(0)
        transcription = transcribe_audio(audio_tensor)
        print(f"Final transcription: '{transcription}'")
        if transcription.strip():
            socketio.emit('transcription', {'text': transcription}, to=sid)

if __name__ == '__main__':
    socketio.run(app, debug=True, port=5002)