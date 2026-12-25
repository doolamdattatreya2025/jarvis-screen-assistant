# Jarvis Screen Assistant

A Windows screen assistant that explains code, errors, screenshots and Nmap results using AI models on your own PC.

## Features
- Capture part of the screen and get an explanation (OCR, with LLaVA for pictures)
- Dark desktop window with voice input, spoken answers and follow-up questions
- Nmap XML report mode: ports are read by code, then explained by AI
- Local history

Works offline after the one-time downloads. AI answers can be wrong, so verify them.

## Setup
1. Install Python, [Ollama](https://ollama.com/download) and [Tesseract](https://github.com/UB-Mannheim/tesseract/wiki) (to `C:\Program Files\Tesseract-OCR`).
2. Run:

```
ollama pull llama3:8b
ollama pull llava
pip install -r requirements.txt
```

The first voice start also downloads the Whisper `base.en` model.

## Use
| Command | What it does |
|---|---|
| `python jarvis_gui.py` | Window with voice assistant |
| `python app.py` | Terminal mode (add `--voice` for speech) |
| `python app.py scan.xml` | Explain an Nmap report |
| `python app.py history` | Show recent answers |
| `python app.py clear` | Delete history |

Voice commands: **start, stop, OK, hello, help, exit**. For questions, say "Jarvis" first. **Ctrl+Alt+J** captures while the window is open.

To try the report mode: `python app.py sample_scan.xml`. Only scan systems you have permission to test.

## Privacy
History is saved unencrypted in `jarvis_history.db`. Do not capture passwords or keys.

## Tests
```
python -m unittest test_app
```
