# AI Interview Avatar - Clean Project Structure

## 📁 Project Structure
```
Meera/
├── 📁 assets/              # Avatar PNG files (16 files)
│   ├── baseface.png        # Base face layer
│   ├── eye_left_*.png      # Left eye states (3 files)
│   ├── eye_right_*.png     # Right eye states (3 files)
│   └── mouth_*.png         # Mouth visemes (9 files)
├── 📁 static/              # Web interface
│   └── index.html          # Main application
├── 📁 docs/                # Documentation
│   └── SYSTEM_DOCUMENTATION.md
├── 📁 frontend/            # Generated at runtime
│   ├── audio.wav           # AI speech
│   └── visemes.json        # Lip sync data
├── .env                    # OpenAI API key
├── server.py               # Flask web server
├── ai_interviewer.py       # AI logic
├── requirements.txt        # Dependencies
└── README.md               # Setup guide
```

## 🚀 Quick Start
1. `pip install -r requirements.txt`
2. `python server.py`
3. Open: http://localhost:5000

## 🔧 Core Files
- **server.py**: Web server + API endpoints
- **ai_interviewer.py**: OpenAI integration + lip sync
- **static/index.html**: Interactive avatar interface
- **assets/**: 16 PNG files for 2.5D animation

## 🎯 System Flow
1. User clicks "Start Interview"
2. AI generates question via GPT
3. OpenAI TTS creates speech + timing
4. Avatar lip syncs perfectly
5. User speaks response
6. OpenAI Whisper transcribes
7. AI asks follow-up question
8. Loop continues

Clean, organized, production-ready structure!