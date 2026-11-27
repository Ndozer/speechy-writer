async function animateTyping(element, text) {
    element.replaceChildren();
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        element.textContent = text;
        return;
    }

    const typedText = document.createElement('span');
    typedText.className = 'typing-cursor';
    const textNode = document.createTextNode('');
    typedText.appendChild(textNode);
    element.appendChild(typedText);

    for (const character of text) {
        textNode.appendData(character);
        const delay = /[.!?]/.test(character) ? 150 : /[,;:]/.test(character) ? 75 : 10;
        await new Promise((resolve) => window.setTimeout(resolve, delay));
    }

    typedText.classList.add('typing-complete');
}

async function transcribeAndAnimate(file, filename, status, output) {
    status.textContent = 'Uploading and transcribing audio…';
    output.textContent = '';

    try {
        const formData = new FormData();
        formData.append('audio', file, filename);

        const response = await fetch('/submit', { method: 'POST', body: formData });
        const contentType = response.headers.get('content-type') || '';
        const result = contentType.includes('application/json') ? await response.json() : null;

        if (!response.ok) {
            throw new Error(result?.error || `Transcription failed (HTTP ${response.status}). Check the server logs.`);
        }
        if (!result || typeof result.text !== 'string' || !result.text.trim()) {
            throw new Error('The server returned no transcription text.');
        }

        status.textContent = 'Transcription complete. Revealing text…';
        await animateTyping(output, result.text);
        status.textContent = 'Transcription complete.';
    } catch (error) {
        status.textContent = error instanceof Error ? error.message : 'Could not transcribe the audio.';
    }
}

window.transcribeAndAnimate = transcribeAndAnimate;
