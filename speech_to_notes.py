from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from av.error import FFmpegError
from faster_whisper import WhisperModel
from io import BytesIO
from xml.sax.saxutils import escape

from docx import Document
from flask import Flask, jsonify, render_template, request, send_file
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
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


def get_export_text() -> str:
    payload = request.get_json(silent=True)
    text = payload.get('text', '') if isinstance(payload, dict) else ''
    if not isinstance(text, str) or not text.strip():
        raise TranscriptionError('There is no transcript to export.')
    return text.strip()


@app.route('/export/docx', methods=['POST'])
def export_docx():
    try:
        text = get_export_text()
    except TranscriptionError as error:
        return jsonify(error=str(error)), 400

    document = Document()
    document.add_heading('Speechy Writer Transcript', level=1)
    for paragraph in text.splitlines():
        document.add_paragraph(paragraph if paragraph.strip() else '')

    output = BytesIO()
    document.save(output)
    output.seek(0)
    return send_file(
        output,
        as_attachment=True,
        download_name='speechy-transcript.docx',
        mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    )


@app.route('/export/pdf', methods=['POST'])
def export_pdf():
    try:
        text = get_export_text()
    except TranscriptionError as error:
        return jsonify(error=str(error)), 400

    output = BytesIO()
    document = SimpleDocTemplate(
        output,
        pagesize=LETTER,
        rightMargin=inch,
        leftMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph('Speechy Writer Transcript', styles['Heading1']),
        Spacer(1, 0.2 * inch),
    ]
    for paragraph in text.splitlines():
        story.append(Paragraph(escape(paragraph) or '&nbsp;', styles['BodyText']))
        story.append(Spacer(1, 0.08 * inch))

    document.build(story)
    output.seek(0)
    return send_file(
        output,
        as_attachment=True,
        download_name='speechy-transcript.pdf',
        mimetype='application/pdf',
    )

if __name__ == '__main__':
    app.run(debug=True)