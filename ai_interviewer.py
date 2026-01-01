import openai
import os
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Improved viseme mapping for better lip sync
VISEME_TIMING = {
    # Vowels
    'a': '00', 'A': '00',
    'e': 'E', 'E': 'E', 'i': 'E', 'I': 'E',
    'o': 'O', 'O': 'O',
    'u': 'OH', 'U': 'OH',
    # Consonants
    'f': 'FV', 'F': 'FV', 'v': 'FV', 'V': 'FV',
    'l': 'L', 'L': 'L',
    's': 'S', 'S': 'S', 'z': 'S', 'Z': 'S',
    't': 'TH', 'T': 'TH', 'd': 'TH', 'D': 'TH',
    'th': 'TH', 'TH': 'TH',
    'p': 'rest', 'P': 'rest', 'b': 'rest', 'B': 'rest', 'm': 'rest', 'M': 'rest',
    'w': 'OH', 'W': 'OH', 'r': 'OH', 'R': 'OH',
    'n': 'TH', 'N': 'TH', 'k': 'rest', 'K': 'rest', 'g': 'rest', 'G': 'rest',
    'h': 'rest', 'H': 'rest', 'y': 'E', 'Y': 'E',
    'j': 'E', 'J': 'E', 'c': 'rest', 'C': 'rest',
    'q': 'OH', 'Q': 'OH', 'x': 'S', 'X': 'S',
    ' ': 'rest', '.': 'rest', ',': 'rest', '!': 'rest', '?': 'rest'
}

class AIInterviewer:
    def __init__(self):
        self.conversation_history = []
        
    def get_ai_response(self, user_input=""):
        """Get AI interviewer response"""
        if not user_input:
            prompt = "Ask a brief opening interview question (under 20 words)."
        else:
            prompt = f"The candidate said: '{user_input}'. Ask a brief follow-up question (under 20 words)."
        
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a professional interviewer. Ask clear, brief questions."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=50,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI API Error: {e}")
            return "Tell me about your background."
    
    def generate_openai_speech(self, text, output_dir="frontend"):
        """Generate speech using OpenAI TTS"""
        os.makedirs(output_dir, exist_ok=True)
        
        try:
            # Generate speech with OpenAI TTS
            response = client.audio.speech.create(
                model="tts-1",
                voice="alloy",
                input=text,
                speed=1.2  # Faster speech
            )
            
            # Save audio
            wav_path = f"{output_dir}/audio.wav"
            response.stream_to_file(wav_path)
            
            # Get actual audio duration
            import wave
            try:
                with wave.open(wav_path, 'rb') as wav_file:
                    frames = wav_file.getnframes()
                    sample_rate = wav_file.getframerate()
                    audio_duration = frames / float(sample_rate)
            except:
                # Fallback estimation
                audio_duration = len(text) * 0.08 + 1.0
            
            # Create timeline matching actual audio duration
            timeline = self.create_viseme_timeline(text, audio_duration)
            
            # Save timeline
            with open(f"{output_dir}/visemes.json", "w") as f:
                json.dump(timeline, f, indent=2)
            
            print(f"Audio duration: {audio_duration:.2f}s, Timeline entries: {len(timeline)}")
            return timeline
            
        except Exception as e:
            print(f"OpenAI TTS Error: {e}")
            return []
    
    def create_viseme_timeline(self, text, audio_duration=None):
        """Create simple but effective viseme timeline"""
        if audio_duration is None:
            audio_duration = len(text) * 0.08 + 1.0
        
        timeline = []
        
        # Simple approach: alternate between talking and rest based on speech patterns
        words = text.split()
        if not words:
            return [{"start": 0.0, "end": audio_duration, "viseme": "rest"}]
        
        current_time = 0.0
        speaking_duration = audio_duration - 0.5  # Leave 0.5s for final rest
        time_per_segment = speaking_duration / (len(words) * 2)  # word + pause
        
        # Initial rest
        timeline.append({"start": 0.0, "end": 0.3, "viseme": "rest"})
        current_time = 0.3
        
        # Create talking segments
        viseme_cycle = ["00", "E", "O", "TH", "rest"]  # Common mouth shapes
        viseme_index = 0
        
        for i, word in enumerate(words):
            # Speaking phase - cycle through visemes
            word_duration = time_per_segment * 1.5
            segments_per_word = max(2, len(word) // 2)
            segment_duration = word_duration / segments_per_word
            
            for j in range(segments_per_word):
                viseme = viseme_cycle[viseme_index % len(viseme_cycle)]
                timeline.append({
                    "start": current_time,
                    "end": current_time + segment_duration,
                    "viseme": viseme
                })
                current_time += segment_duration
                viseme_index += 1
            
            # Rest between words
            if i < len(words) - 1:
                rest_duration = time_per_segment * 0.5
                timeline.append({
                    "start": current_time,
                    "end": current_time + rest_duration,
                    "viseme": "rest"
                })
                current_time += rest_duration
        
        # Final rest - ensure long rest at end
        final_rest_start = current_time
        final_rest_duration = max(1.5, audio_duration - current_time)  # Minimum 1.5s rest
        timeline.append({
            "start": final_rest_start,
            "end": audio_duration + 0.5,  # Extend beyond audio
            "viseme": "rest"
        })
        
        return timeline
    
    def transcribe_audio(self, audio_file):
        """Transcribe audio using OpenAI Whisper"""
        try:
            with open(audio_file, "rb") as f:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=f,
                    response_format="text"
                )
            return transcript
        except Exception as e:
            print(f"OpenAI STT Error: {e}")
            return ""
    
    def start_interview(self):
        """Generate opening question"""
        question = self.get_ai_response()
        print(f"AI Interviewer: {question}")
        self.generate_openai_speech(question)
        return question
    
    def continue_interview(self, user_response):
        """Continue interview with follow-up"""
        question = self.get_ai_response(user_response)
        print(f"AI Interviewer: {question}")
        self.generate_openai_speech(question)
        return question

if __name__ == "__main__":
    interviewer = AIInterviewer()
    
    # Start interview
    print("Starting AI Interview with OpenAI TTS...")
    opening_question = interviewer.start_interview()
    print(f"Generated: frontend/audio.wav + visemes.json")
    print(f"Question: {opening_question}")