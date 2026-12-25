"""Offline listening with Whisper. Needs: pip install faster-whisper sounddevice"""
import collections
import re

RATE, BLOCK = 16000, 1600  # 0.1 second blocks
WAKE = re.compile(r"\b(?:jarvis|jervis|jarves|travis)\b[\s,.!?:]*(.*)", re.I)


def after_wake(text):
    """Return what was said after 'Jarvis', or None if it was not said."""
    match = WAKE.search(text)
    return match.group(1).strip(" .!?") if match else None


def load_model():
    from faster_whisper import WhisperModel
    options = {"device": "cpu", "compute_type": "int8"}
    try:  # already downloaded: no internet needed
        return WhisperModel("base.en", local_files_only=True, **options)
    except Exception:
        return WhisperModel("base.en", **options)


def listen(stop, on_text, on_status):
    """Record each spoken phrase and pass its text to on_text until stop is set."""
    import numpy as np
    import sounddevice as sd

    on_status("Loading speech model...")
    model = load_model()
    level = lambda block: float(np.sqrt(np.mean(block ** 2)))

    with sd.InputStream(samplerate=RATE, channels=1, dtype="float32", blocksize=BLOCK) as mic:
        read = lambda: mic.read(BLOCK)[0][:, 0].copy()
        on_status("Measuring room noise, stay quiet...")
        threshold = max(0.008, 3 * float(np.median([level(read()) for _ in range(10)])))
        on_status("Microphone ready")
        before, speech, quiet = collections.deque(maxlen=4), [], 0
        while not stop.is_set():
            block = read()
            loud = level(block) > threshold
            if not speech:
                before.append(block)
                if loud:
                    speech, quiet = list(before), 0
                continue
            speech.append(block)
            quiet = 0 if loud else quiet + 1
            if quiet >= 9 or len(speech) >= 120:  # 0.9 s pause, or 12 s
                segments, _ = model.transcribe(np.concatenate(speech), language="en",
                                               initial_prompt="Jarvis, capture.")
                text = " ".join(s.text.strip() for s in segments).strip()
                if text:
                    on_text(text)
                speech = []
                before.clear()
                while mic.read_available >= BLOCK:  # drop audio queued while busy
                    read()
