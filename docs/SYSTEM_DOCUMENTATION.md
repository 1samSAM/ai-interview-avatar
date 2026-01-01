# AI Interview Avatar System - Complete Documentation

## System Overview
This is a real-time AI interviewer with a 2.5D animated avatar that uses OpenAI's GPT, TTS, and STT services for natural conversation with perfect lip sync.

## File Structure
```
Meera/
├── .env                    # OpenAI API key
├── requirements.txt        # Python dependencies
├── server.py              # Flask web server
├── ai_interviewer.py      # AI backend logic
├── ai_interview.html      # Frontend interface
├── README.md              # Setup instructions
├── baseface.png           # Base avatar layer
├── eye_left_open.png      # Left eye states (3 files)
├── eye_left_half.png
├── eye_left_close.png
├── eye_right_open.png     # Right eye states (3 files)
├── eye_right_half.png
├── eye_right_close.png
├── mouth_rest.png         # Mouth visemes (9 files)
├── mouth_00.png
├── mouth_E.png
├── mouth_FV.png
├── mouth_L.png
├── mouth_O.png
├── mouth_OH.png
├── mouth_S.png
├── mouth_TH.png
└── frontend/              # Generated at runtime
    ├── audio.wav          # AI speech audio
    └── visemes.json       # Lip sync timing data
```

## System Architecture

### 1. Backend Components

#### `.env`
```
OPENAI_API_KEY=your_api_key_here
```
- Stores OpenAI API credentials
- Loaded by python-dotenv

#### `ai_interviewer.py` - Core AI Logic
**Purpose**: Handles AI conversation and speech generation

**Key Classes**:
- `AIInterviewer`: Main class managing the interview process

**Key Methods**:
- `get_ai_response(user_input)`: Gets GPT response for interview questions
- `generate_openai_speech(text)`: Creates TTS audio + viseme timeline
- `create_viseme_timeline(text)`: Maps text to mouth movements
- `transcribe_audio(audio_file)`: Converts speech to text via Whisper
- `start_interview()`: Generates opening question
- `continue_interview(user_response)`: Processes user input and asks follow-up

**Viseme Mapping System**:
```python
VISEME_TIMING = {
    'a': '00',    # mouth_00.png (ah sound)
    'e': 'E',     # mouth_E.png (e sound)
    'o': 'O',     # mouth_O.png (o sound)
    'f': 'FV',    # mouth_FV.png (f/v sound)
    # ... complete phoneme mapping
}
```

**Timeline Generation**:
- Creates JSON timeline with start/end times for each viseme
- Adds rest pauses at sentence endings
- Ensures final rest position

#### `server.py` - Web Server
**Purpose**: Flask server connecting frontend to AI backend

**Endpoints**:
- `GET /`: Serves main HTML interface
- `POST /start_interview`: Generates opening AI question
- `POST /continue_interview`: Processes user response, generates follow-up
- `POST /transcribe_audio`: Converts recorded audio to text
- `GET /<filename>`: Serves static files (PNG, audio, JSON)

**Request Flow**:
1. Frontend sends request
2. Server calls AIInterviewer methods
3. AI generates response + audio + visemes
4. Server returns JSON response
5. Frontend plays audio with lip sync

### 2. Frontend Components

#### `ai_interview.html` - User Interface
**Purpose**: Interactive web interface with animated avatar

**Key Sections**:

**HTML Structure**:
```html
<canvas id="avatar" width="512" height="512"></canvas>  <!-- Avatar display -->
<div class="controls">
  <button onclick="startInterview()">Start Interview</button>
  <button onclick="listenForResponse()">Answer Question</button>
  <button onclick="stopInterview()">End Interview</button>
</div>
<div class="chat-area" id="chatArea"></div>  <!-- Conversation history -->
<audio id="audio"></audio>  <!-- TTS playback -->
```

**JavaScript Components**:

**Image Loading System**:
```javascript
const base = loadImage("baseface.png");
const eyes = {
  open: loadImage("eye_left_open.png"),
  half: loadImage("eye_left_half.png"),
  close: loadImage("eye_left_close.png")
};
const mouth = {
  rest: loadImage("mouth_rest.png"),
  "00": loadImage("mouth_00.png"),
  E: loadImage("mouth_E.png"),
  // ... all 9 mouth shapes
};
```

**Animation Engine**:
```javascript
function render() {
  // 1. Clear canvas
  // 2. Draw base face
  // 3. Draw blinking eyes
  // 4. Draw mouth based on current viseme
  // 5. Request next frame
}
```

**Lip Sync System**:
```javascript
function getCurrentViseme(time) {
  // Find viseme for current audio time
  for (let v of timeline) {
    if (time >= v.start && time <= v.end) {
      return v.viseme;  // Returns: "E", "O", "rest", etc.
    }
  }
  return "rest";
}
```

**Audio Recording**:
```javascript
function listenForResponse() {
  // 1. Access microphone
  // 2. Record audio using MediaRecorder
  // 3. Send audio blob to server
  // 4. Get transcription from OpenAI Whisper
  // 5. Send transcript to AI for response
}
```

### 3. Data Flow

#### Interview Start Sequence:
```
1. User clicks "Start Interview"
   ↓
2. Frontend → POST /start_interview
   ↓
3. Server → AIInterviewer.start_interview()
   ↓
4. AI generates question via OpenAI GPT
   ↓
5. Question → OpenAI TTS → audio.wav
   ↓
6. Text → viseme mapping → visemes.json
   ↓
7. Server returns question text
   ↓
8. Frontend loads audio.wav + visemes.json
   ↓
9. Avatar speaks with perfect lip sync
```

#### User Response Sequence:
```
1. User clicks "Answer Question"
   ↓
2. Browser records audio via MediaRecorder
   ↓
3. Audio blob → POST /transcribe_audio
   ↓
4. Server → OpenAI Whisper → transcript
   ↓
5. Transcript → POST /continue_interview
   ↓
6. Server → AIInterviewer.continue_interview()
   ↓
7. AI generates follow-up question
   ↓
8. Repeat TTS + viseme generation
   ↓
9. Avatar asks follow-up question
```

### 4. Avatar Animation System

#### 2.5D Layer Composition:
```
Layer 4: mouth_*.png     (Top - changes for speech)
Layer 3: eye_right_*.png (Right eye - blinks)
Layer 2: eye_left_*.png  (Left eye - blinks)
Layer 1: baseface.png    (Bottom - static)
```

#### Blinking Logic:
```javascript
function getBlinkState() {
  const blinkCycle = Math.floor(Date.now() / 100) % 40;
  if (blinkCycle === 0) return "close";      // Frame 0: closed
  if (blinkCycle === 1) return "half";       // Frame 1: half-open
  return "open";                             // Frames 2-39: open
}
// Result: Natural blink every 4 seconds
```

#### Lip Sync Timing:
```json
// Example visemes.json
[
  {"start": 0.0, "end": 0.3, "viseme": "rest"},
  {"start": 0.3, "end": 0.4, "viseme": "TH"},    // "Tell"
  {"start": 0.4, "end": 0.5, "viseme": "E"},     // "me"
  {"start": 0.5, "end": 0.6, "viseme": "00"},    // "about"
  {"start": 0.6, "end": 1.0, "viseme": "rest"}   // pause
]
```

### 5. OpenAI Integration

#### GPT-3.5 for Conversation:
```python
response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "system", "content": "You are a professional interviewer"},
        {"role": "user", "content": prompt}
    ],
    max_tokens=50,
    temperature=0.7
)
```

#### TTS for Speech Generation:
```python
response = client.audio.speech.create(
    model="tts-1",
    voice="alloy",
    input=text,
    speed=0.9
)
response.stream_to_file("frontend/audio.wav")
```

#### Whisper for Speech Recognition:
```python
with open(audio_file, "rb") as f:
    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=f,
        response_format="text"
    )
```

### 6. Performance Optimizations

#### Image Loading:
- All PNG files preloaded on page start
- Render only starts after all images loaded
- Image loading tracked with counters

#### Audio Sync:
- Uses `audio.currentTime` for frame-perfect sync
- No setTimeout delays - pure time-based animation
- RequestAnimationFrame for smooth 60fps rendering

#### Memory Management:
- Temporary audio files cleaned up after transcription
- Canvas cleared and redrawn each frame
- No memory leaks in animation loop

### 7. Error Handling

#### Network Errors:
- API failures show user-friendly messages
- Fallback responses if OpenAI unavailable
- Retry logic for temporary failures

#### Audio Errors:
- Microphone permission handling
- Audio format compatibility checks
- Graceful degradation if audio fails

#### Image Errors:
- Missing PNG files detected
- Fallback to rest mouth if viseme missing
- Debug logging for troubleshooting

### 8. Customization Points

#### AI Personality:
```python
# In ai_interviewer.py, modify system prompt:
{"role": "system", "content": "Your custom interviewer personality"}
```

#### Viseme Mapping:
```python
# Add new phoneme mappings:
VISEME_TIMING['new_sound'] = 'target_viseme'
```

#### Animation Timing:
```python
# Adjust speech speed:
duration_per_char = 0.10  # Slower = more visible mouth movements
```

#### Visual Styling:
```css
/* In ai_interview.html, modify CSS */
#avatar { border-radius: 20px; }  /* Rounded avatar */
```

## System Requirements
- Python 3.7+
- Modern web browser with MediaRecorder support
- Microphone access
- Internet connection for OpenAI API
- OpenAI API key with credits

## Troubleshooting
- Check browser console for debug messages
- Verify all PNG files are in correct directory
- Ensure OpenAI API key is valid
- Test microphone permissions
- Check network connectivity

This system provides a complete AI interviewer experience with professional-quality avatar animation and natural conversation flow.