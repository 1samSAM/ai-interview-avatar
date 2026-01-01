from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from ai_interviewer import AIInterviewer
import os
import tempfile
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize AI Interviewer
interviewer = AIInterviewer()

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/assets/<path:filename>')
def serve_assets(filename):
    return send_from_directory('assets', filename)

@app.route('/frontend/<path:filename>')
def serve_frontend(filename):
    return send_from_directory('frontend', filename)

@app.route('/start_interview', methods=['POST'])
def start_interview():
    try:
        question = interviewer.start_interview()
        return jsonify({
            'success': True,
            'question': question
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/continue_interview', methods=['POST'])
def continue_interview():
    try:
        data = request.get_json()
        user_response = data.get('user_response', '')
        
        question = interviewer.continue_interview(user_response)
        return jsonify({
            'success': True,
            'question': question
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/transcribe_audio', methods=['POST'])
def transcribe_audio():
    try:
        if 'audio' not in request.files:
            return jsonify({'success': False, 'error': 'No audio file'}), 400
        
        audio_file = request.files['audio']
        if audio_file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        # Save temporary file with proper format
        filename = secure_filename(audio_file.filename)
        temp_path = os.path.join(tempfile.gettempdir(), f"recording_{os.getpid()}.webm")
        audio_file.save(temp_path)
        
        try:
            # Transcribe using OpenAI Whisper
            transcript = interviewer.transcribe_audio(temp_path)
            
            return jsonify({
                'success': True,
                'transcript': transcript
            })
        finally:
            # Clean up temp file
            if os.path.exists(temp_path):
                os.unlink(temp_path)
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("Starting AI Interview Server with OpenAI TTS/STT...")
    print("Open browser to: http://localhost:5000")
    app.run(debug=True, port=5000)