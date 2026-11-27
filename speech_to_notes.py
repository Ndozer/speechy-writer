from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from av.error import FFmpegError
from faster_whisper import WhisperModel
from flask import Flask, jsonify, render_template, request
from werkzeug.datastructures import FileStorage

app = Flask(__name__)


class TranscriptionError(Exception):
    pass


@lru_cache(maxsize=1)
def get_transcription_model() -> WhisperModel:
    return WhisperModel('base', device='cpu', compute_type='int8')


def transcribe_audio(audio_file: FileStorage) -> str:
    with TemporaryDirectory(prefix='speechy-') as temp_dir:
        audio_path = Path(temp_dir) / 'audio'
        audio_file.save(audio_path)
        try:
            segments, _ = get_transcription_model().transcribe(str(audio_path), vad_filter=True)
            transcript = ' '.join(segment.text.strip() for segment in segments).strip()
        except (FFmpegError, OSError, RuntimeError, ValueError) as error:
            app.logger.exception('Audio transcription failed')
            raise TranscriptionError('Could not decode or transcribe that audio file.') from error

    if not transcript:
        raise TranscriptionError('No speech was detected in the audio.')

    return transcript


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/record')
def record():
    return render_template('record.html')


@app.route('/upload')
def upload():
    return render_template('upload.html')


@app.route('/submit', methods=['POST'])
def submit():
    audio = request.files.get('audio')
    if audio is None or not audio.filename:
        return jsonify(error='Choose an audio file first.'), 400

    try:
        transcript = transcribe_audio(audio)
    except TranscriptionError as error:
        return jsonify(error=str(error)), 422

    return jsonify(text=transcript)

if __name__ == '__main__':
    app.run(debug=True)