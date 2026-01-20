# TTS Script Reader (OpenAI & Google Gemini)

This Python application generates emotional, "actor-like" voiceovers from a script file using either OpenAI's GPT-4o Audio or Google's Gemini TTS. It parses a script with timestamps and generates synchronized audio files.

## Features

### OpenAI Implementation (`main.py`)
- **Model**: `gpt-audio` (latest generation).
- **Voices**: `alloy`, `echo`, `shimmer`.
- **Key Features**: Highly emotive voices, strict script adherence checks, automatic duration validation.
- **Fallback**: Automatically falls back to standard `tts-1` if issues are detected.

### Google Gemini Implementation (`google_main.py`)
- **Model**: `gemini-2.5-flash-preview-tts`.
- **Voices**: `Puck`, `Aoede`, `Charon`.
- **Key Features**: Native, high-quality speech synthesis with professional inflection.

## Setup

1.  **Prerequisites**:
    -   Python 3.x
    -   FFmpeg installed (required for audio processing).
    -   API Keys (cached in environment):
        -   `OPENAI_API_KEY` (for OpenAI)
        -   `GEMINI_API_KEY` (for Google)

2.  **Installation**:
    ```bash
    # Create virtual environment
    python3 -m venv venv
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    pip install -r requirements.txt
    ```

## Usage

1.  **Prepare Script**: Ensure `script.txt` is in the project root with the format:
    ```text
    0:00 Line one content...
    0:05 Line two content...
    ```

2.  **Run OpenAI Version**:
    ```bash
    source venv/bin/activate
    python main.py
    ```
    *Output*: `output_alloy.mp3`, `output_echo.mp3`, etc.

3.  **Run Google Gemini Version**:
    ```bash
    source venv/bin/activate
    python google_main.py
    ```
    *Output*: `google_output_Puck.mp3`, `google_output_Aoede.mp3`, etc.
