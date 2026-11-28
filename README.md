# Speechy Writer

Speechy Writer is a web application that turns class or lecture audio into a readable transcript. You can upload an existing audio recording or record audio directly from your microphone. The transcript can then be downloaded as a Word document or PDF.

## Languages and technologies

- **Python** - runs the Flask web server, transcribes audio, and creates Word and PDF exports.
- **HTML** - provides the page structure and forms.
- **CSS** - styles the interface using the styles embedded in the HTML templates.
- **JavaScript** - handles microphone recording, live waveforms, transcript display, uploads, and downloads.
- **Faster Whisper** - provides the speech-to-text transcription model.
- **Flask** - serves the website and its upload/export endpoints.

The project also uses `python-docx` for Word files and ReportLab for PDF files.

## Requirements

- Windows
- Python 3.14 or earlier
- A microphone for live recording
- Internet access on the first run if the Whisper model needs to be downloaded

## Run the website

From the project folder in PowerShell:

```powershell
# Create a virtual environment
python -m venv .venv

# Activate the virtual environment
.venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Start the Flask app
python speech_to_notes.py
```

If PowerShell prevents activation, allow scripts for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. Stop the server with `Ctrl+C`.

## How to use the website

### Record with a microphone

1. Select **Record** on the home page.
2. Allow microphone access in your browser.
3. Select **Start Recording**, speak or play the lecture, and select **Stop Recording**.
4. Wait for the transcript to finish.
5. Play or download the original recording, or use **Download Word** or **Download PDF** to export the transcript.

Microphone recording works best in a browser that supports `MediaRecorder`, such as a current version of Chrome or Edge.

### Upload an existing recording

1. Select **Upload Audio** on the home page.
2. Choose an audio file in the file picker.
3. Select **Transcribe Audio** and wait for processing.
4. Use **Download Word** or **Download PDF** to save the transcript.
