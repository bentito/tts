import os
import re
from openai import OpenAI
from pydub import AudioSegment
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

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
            # Regex to match timestamp at start of line (e.g., "0:00 ")
            match = re.match(r'^(\d+:\d+)\s+(.*)', line)
            if match:
                timestamp_str = match.group(1)
                text = match.group(2)
                timestamp_ms = parse_time_to_ms(timestamp_str)
                script_data.append((timestamp_ms, text))
    return script_data

def generate_audio_for_voice(voice_name, script_data):
    """Generates a complete audio track for a specific voice using the script data."""
    print(f"Generating audio for voice: {voice_name}")
    full_audio = AudioSegment.empty()
    
    for timestamp_ms, text in script_data:
        # Calculate needed silence
        current_len = len(full_audio)
        silence_needed = timestamp_ms - current_len
        
        if silence_needed > 0:
            full_audio += AudioSegment.silent(duration=silence_needed)
        
        print(f"  Generating: [{timestamp_ms}ms] {text[:30]}...")
        
        try:
            # unique voice specification for audio preview model if supported, 
            # otherwise we might just be using the default voice of the model 
            # or we need to specify it in the voice param if the API allows.
            # actually gpt-4o-audio-preview supports 'voice' param in 'audio' dict.
            
            completion = client.chat.completions.create(
                model="gpt-4o-audio-preview",
                modalities=["text", "audio"],
                audio={"voice": voice_name, "format": "mp3"},
                messages=[
                    {
                        "role": "system",
                        "content": "Perform the text exactly as written. Do not add any intro or outro. Use a professional, engaging tone."
                    },
                    {
                        "role": "user",
                        "content": f"Perform this text: '{text}'"
                    }
                ]
            )
            
            # Validation: Check transcript
            transcript = completion.choices[0].message.audio.transcript
            # Normalize for comparison (remove punctuation/case)
            def normalize(s):
                return "".join(c.lower() for c in s if c.isalnum())
            
            if normalize(text) not in normalize(transcript):
                print(f"  [Warning] Transcript mismatch. Input: '{text}' vs Output: '{transcript}'. Fallback.")
                raise ValueError("Transcript mismatch")

            # Extract audio data
            audio_b64 = completion.choices[0].message.audio.data
            import base64
            audio_bytes = base64.b64decode(audio_b64)
            
            # Save temp file
            temp_file = f"temp_{voice_name}.mp3"
            with open(temp_file, "wb") as f:
                f.write(audio_bytes)
            
            # Load audio segment
            segment = AudioSegment.from_mp3(temp_file)
            full_audio += segment
            
            # Cleanup
            if os.path.exists(temp_file):
                os.remove(temp_file)

        except Exception as e:
            print(f"  Error/Fallback ({e}). Switching to tts-1.")
            # Fallback to standard TTS
            temp_file = f"temp_{voice_name}_fb.mp3"
            with client.audio.speech.with_streaming_response.create(
                model="tts-1",
                voice=voice_name,
                input=text
            ) as response:
                response.stream_to_file(temp_file)
            segment = AudioSegment.from_mp3(temp_file)
            full_audio += segment
            if os.path.exists(temp_file): 
                os.remove(temp_file)
            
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

    voices = ['alloy', 'echo', 'shimmer']
    
    for voice in voices:
        audio_track = generate_audio_for_voice(voice, script_data)
        output_file = f"output_{voice}.mp3"
        audio_track.export(output_file, format="mp3")
        print(f"Saved {output_file}")

if __name__ == "__main__":
    main()
