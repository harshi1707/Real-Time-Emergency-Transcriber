# Real-Time Transcription System Design Specification

## Overview
This document outlines the design for upgrading the Real-Time Emergency Call Transcriber from a chunk-based (5-second intervals) system to a true real-time continuous transcription system with live display updates.

## Current Architecture Analysis
- **Frontend**: Browser-based recording using MediaRecorder API, sends 5-second WebM chunks via HTTP POST to `/transcribe` endpoint.
- **Backend**: Flask app receives audio files, processes (resample to 16kHz mono), transcribes using Whisper (openai/whisper-small), summarizes, returns JSON.
- **Limitations**: 
  - 5-second latency minimum
  - No continuous streaming
  - HTTP polling model
  - Full chunk transcription (no incremental processing)
  - No real-time feedback

## Proposed Architecture

### Technology Stack
- **WebSockets**: Flask-SocketIO for bidirectional real-time communication
- **Audio Processing**: Faster-Whisper for reduced latency transcription
- **Streaming Model**: Incremental transcription with overlapping windows
- **Frontend**: Web Audio API for continuous streaming

### System Components

#### 1. Backend Modifications
- **WebSocket Server**: Handle client connections, receive audio streams, send transcription updates
- **Audio Stream Processor**: Buffer incoming audio, manage transcription windows
- **Incremental Transcriber**: Process audio in 1-2 second windows with 0.5s overlap
- **Transcription Manager**: Maintain session state, handle partial results

#### 2. Frontend Changes
- **WebSocket Client**: Establish connection to server
- **Audio Streamer**: Continuous audio capture and streaming via WebSocket
- **Live Display**: Real-time updates of transcription and summary
- **Connection Management**: Handle reconnection, buffering

#### 3. Integration Points
- **Audio Data Flow**: Browser → WebSocket → Server Buffer → Transcriber → WebSocket → Browser Display
- **Control Flow**: Start/Stop commands via WebSocket messages
- **Error Handling**: Graceful degradation, retry mechanisms

## Detailed Design

### Backend Architecture

#### WebSocket Events
- `connect`: Client connects, initialize session
- `start_recording`: Begin audio stream processing
- `audio_chunk`: Receive binary audio data
- `stop_recording`: End session, finalize transcription
- `disconnect`: Cleanup resources

#### Audio Processing Pipeline
1. **Audio Reception**: Receive PCM audio chunks (100-200ms packets at 16kHz mono) via WebSocket binary messages
2. **Buffering Strategy**:
   - Maintain a circular buffer for incoming audio data
   - Use overlapping windows: 1.5-second transcription windows with 0.5-second overlap
   - Example: Window 1: 0-1.5s, Window 2: 1.0-2.5s, Window 3: 2.0-3.5s, etc.
3. **Preprocessing**:
   - Normalize audio levels
   - Apply voice activity detection (VAD) to skip silent segments
   - Resample if necessary (ensure 16kHz)
4. **Transcription**:
   - Use Faster-Whisper with VAD-enabled pipeline
   - Process each window independently
   - Generate text with confidence scores
5. **Post-processing**:
   - Apply text normalization (punctuation, capitalization)
   - Handle word-level timestamps for alignment
   - Detect and merge overlapping transcriptions
6. **Incremental Updates**:
   - Send partial results immediately after each window
   - Use sequence numbers for ordering
   - Support text replacement for corrections
7. **Summary Integration**:
   - Accumulate transcription text
   - Trigger summary updates every 10-15 seconds or on silence detection

#### Faster-Whisper Integration
- Replace transformers pipeline with faster-whisper
- Use VAD (Voice Activity Detection) for better segmentation
- Optimize for real-time: disable timestamps, use float16

### Frontend Architecture

#### Audio Streaming
- Use Web Audio API's MediaStreamAudioSourceNode
- ScriptProcessorNode or AudioWorklet for processing
- Send audio data in small chunks (100-200ms) via WebSocket

#### Real-Time Display
- Append transcription text as received
- Update summary incrementally
- Handle text replacement for corrections

### Data Flow Diagram
```mermaid
sequenceDiagram
    participant B as Browser
    participant WS as WebSocket
    participant SB as Server Buffer
    participant TW as Transcription Window
    participant FW as Faster-Whisper
    participant D as Display

    B->>WS: Audio chunks (100ms)
    WS->>SB: Stream audio data
    SB->>TW: Accumulate to 1.5s window
    TW->>FW: Transcribe window
    FW->>WS: Transcription result
    WS->>D: Update display
```

### Performance Optimizations
- **Latency Targets**: <500ms end-to-end latency
- **Audio Format**: 16kHz mono PCM
- **Chunk Size**: 100ms audio packets
- **Transcription Windows**: 1.5s with 0.5s overlap
- **Model**: faster-whisper medium (balance speed/accuracy)
- **Hardware**: GPU acceleration for transcription

### Error Handling & Resilience
- WebSocket reconnection logic
- Audio buffer management for network jitter
- Graceful degradation to chunk-based fallback
- Session state persistence

### Security Considerations
- HTTPS/WebSocket Secure (WSS)
- Audio data encryption in transit
- Rate limiting for WebSocket connections
- Input validation for audio data

### Deployment Considerations
- Gunicorn with eventlet for WebSocket support
- Nginx proxy for WebSocket upgrade
- Horizontal scaling with Redis for session state
- Monitoring: latency metrics, transcription accuracy

## Implementation Phases
1. **Phase 1**: Add WebSocket infrastructure
2. **Phase 2**: Implement audio streaming pipeline
3. **Phase 3**: Integrate Faster-Whisper
4. **Phase 4**: Add incremental transcription logic
5. **Phase 5**: Frontend streaming and display updates
6. **Phase 6**: Testing and optimization

## Dependencies to Add
- flask-socketio
- python-socketio
- faster-whisper
- eventlet (for async WebSocket)

## Migration Strategy
- Maintain existing `/transcribe` endpoint for compatibility
- Add new WebSocket endpoints alongside
- Gradual rollout with feature flags