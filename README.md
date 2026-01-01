# AI Interview Avatar System

## Installation
```bash
pip install -r requirements.txt
```

## Usage

### Start AI Interview Server
```bash
python server.py
```

### Open Browser
Go to: http://localhost:5000

## Features
✅ **AI-powered interviewer** using OpenAI GPT
✅ **Real-time speech recognition** 
✅ **Frame-accurate lip sync**
✅ **Natural conversation flow**
✅ **Professional avatar animation**

## How It Works
1. **Click "Start Interview"** - AI generates opening question
2. **Avatar speaks** with perfect lip sync
3. **Click "Answer Question"** - Speak your response
4. **AI processes** and asks follow-up questions
5. **Continue conversation** naturally

## Customization
Edit AI personality in `ai_interviewer.py` line 25:
```python
{"role": "system", "content": "Your custom interviewer personality"}
```