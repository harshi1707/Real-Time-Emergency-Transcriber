# Real-Time Emergency Call Transcriber

## Project Description

This project is a web-based application that provides real-time transcription of emergency calls using advanced AI speech recognition. It captures audio from the user's microphone, transcribes it live using OpenAI's Whisper model via faster-whisper, and generates summaries of the conversation. The application is designed for emergency response scenarios where quick and accurate transcription is critical.

## Features

- **Real-Time Transcription**: Continuous live transcription of audio input with minimal latency.
- **Microphone Input**: Captures audio directly from the user's microphone using Web Audio API.
- **Live Display**: Real-time updates of transcription text in blue and summary in red.
- **WebSocket Communication**: Bidirectional real-time communication between frontend and backend.
- **AI-Powered**: Utilizes faster-whisper for efficient speech-to-text conversion.
- **Automatic Summarization**: Generates concise summaries of transcribed conversations.
- **Cross-Platform**: Runs in any modern web browser with microphone access.

## Prerequisites

- Python 3.8 or higher
- A modern web browser with microphone access (Chrome, Firefox, Edge, etc.)
- Microphone or audio input device
- Sufficient RAM (at least 4GB recommended for Whisper model)
- GPU recommended for faster transcription (optional, CPU fallback available)

## Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd Real_Time_Emergency_Call_Transcriber
   ```

2. Create a virtual environment:
   ```
   python -m venv transcriber_env
   ```

3. Activate the virtual environment:
   - On Windows: `transcriber_env\Scripts\activate`
   - On macOS/Linux: `source transcriber_env/bin/activate`

4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

5. (Optional) If using GPU, ensure CUDA is installed and configured.

## Usage

1. Activate the virtual environment if not already active.

2. Run the application:
   ```
   python app.py
   ```

3. Open a web browser and navigate to `http://localhost:5002`

4. Click "Start Recording" to begin capturing audio from your microphone.

5. Speak into the microphone - transcription will appear in blue text in real-time.

6. Summaries will be generated and displayed in red text.

7. Click "Stop Recording" to end the session.

## Architecture Overview

The application follows a client-server architecture with real-time streaming:

### Backend
- **Flask Web Framework**: Serves the web interface and handles HTTP requests.
- **Flask-SocketIO**: Manages WebSocket connections for real-time communication.
- **Audio Processing**: Receives audio chunks, buffers them, and processes in overlapping windows.
- **Transcription Engine**: Uses faster-whisper (based on OpenAI Whisper) for speech-to-text conversion.
- **Summarization**: Integrates a summarization model to generate concise summaries.

### Frontend
- **HTML/CSS/JavaScript**: Simple web interface with start/stop controls.
- **Web Audio API**: Captures microphone audio and streams it in real-time.
- **Socket.IO Client**: Establishes WebSocket connection to the backend.
- **Live Display**: Updates transcription (blue) and summary (red) in real-time.

### Data Flow
1. User clicks "Start Recording"
2. Browser requests microphone access and begins streaming audio chunks via WebSocket
3. Backend buffers audio and processes in 1-second windows with overlap
4. Each window is transcribed using faster-whisper
5. Transcriptions are sent back via WebSocket and displayed in blue
6. Accumulated text is summarized periodically and displayed in red

## Troubleshooting

### Microphone Access Issues
- Ensure your browser has permission to access the microphone.
- Check that no other applications are using the microphone.
- Try refreshing the page and granting permissions when prompted.

### Application Won't Start
- Verify Python version is 3.8+.
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check for port conflicts (default port 5002).

### Poor Transcription Quality
- Speak clearly and close to the microphone.
- Reduce background noise.
- Ensure stable internet connection for model downloads.

### High Latency
- Use a GPU-enabled system for faster processing.
- Close other resource-intensive applications.
- Consider using a smaller Whisper model if accuracy allows.

### WebSocket Connection Errors
- Ensure firewall allows WebSocket connections on port 5002.
- Try a different browser.
- Check console for JavaScript errors.

For additional support, check the application logs in the terminal where the app is running.