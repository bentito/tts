import os
import re
from google import genai
from google.genai import types
from pydub import AudioSegment
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("Error: GEMINI_API_KEY not found in environment.")
    exit(1)

client = genai.Client(api_key=api_key)

# Configuration for audio format
SAMPLE_RATE = 24000

def parse_time_to_ms(timestamp_str):
    """Converts a timestamp string (e.g., '1:30') to milliseconds."""
    parts = timestamp_str.split(':')
    if len(parts) == 2:
        minutes, seconds = map(int, parts)
        return (minutes * 60 + seconds) * 1000
    return 0

def parse_script(file_path):
    """Parses the script.txt file into a list of (timestamp_ms, text) tuples."""
    script_data = []
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            match = re.match(r'^(\d+:\d+)\s+(.*)', line)
            if match:
                timestamp_str = match.group(1)
                text = match.group(2)
                timestamp_ms = parse_time_to_ms(timestamp_str)
                script_data.append((timestamp_ms, text))
    return script_data

def generate_audio_gemini(voice_name, text):
    """Generates audio bytes for a given text using Gemini TTS."""
    print(f"  Generating with Gemini ({voice_name}): {text[:30]}...")
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash-preview-tts',
            contents=f"Please read this text with a professional, engaging tone matched to the content: '{text}'",
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name=voice_name
                        )
                    )
                )
            )
        )
        
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    # Assuming format is audio/L16;codec=pcm;rate=24000
                    return part.inline_data.data
        print(f"  No audio data returned for text: {text[:20]}")
        return None
    except Exception as e:
        print(f"  Gemini Error: {e}")
        return None

def create_track_for_voice(voice_name, script_data):
    full_audio = AudioSegment.empty()
    
    for timestamp_ms, text in script_data:
        # Calculate needed silence
        current_len = len(full_audio)
        silence_needed = timestamp_ms - current_len
        
        if silence_needed > 0:
            full_audio += AudioSegment.silent(duration=silence_needed)
            
        audio_bytes = generate_audio_gemini(voice_name, text)
        
        if audio_bytes:
            # Create AudioSegment from raw PCM
            # Config: 16-bit PCM, 24kHz, 1 channel (usually)
            segment = AudioSegment(
                data=audio_bytes,
                sample_width=2,  # 16-bit = 2 bytes
                frame_rate=SAMPLE_RATE,
                channels=1
            )
            full_audio += segment
        else:
            print(f"  Skipping line due to generation failure.")
            
    return full_audio

def main():
    script_path = 'script.txt'
    if not os.path.exists(script_path):
        print(f"Error: {script_path} not found.")
        return

    script_data = parse_script(script_path)
    if not script_data:
        print("No valid script lines found.")
        return

    # Gemini voices
    voices = ['Puck', 'Aoede', 'Charon'] 
    
    for voice in voices:
        print(f"Processing voice: {voice}")
        audio_track = create_track_for_voice(voice, script_data)
        output_file = f"google_output_{voice}.mp3"
        audio_track.export(output_file, format="mp3")
        print(f"Saved {output_file}")

if __name__ == "__main__":
    main()
