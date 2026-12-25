# Jarvis Screen Assistant

A Windows screen assistant that explains code, errors, screenshots and Nmap results using AI models on your own PC.

## Features
- Capture part of the screen and get an explanation (OCR, with LLaVA for pictures)
- Dark desktop window with voice input, spoken answers and follow-up questions
- Nmap XML report mode: ports are read by code, then explained by AI
- Local history

Works offline after the one-time downloads. AI answers can be wrong, so verify them.

## System requirements (estimated)
- Windows 10 or 11, 64-bit
- RAM: 8 GB minimum, 16 GB recommended
- Free storage: at least 15 GB
- Microphone and speakers (headset recommended)
- Graphics card optional; it speeds up answers

**Runs offline:** internet is needed only for the first setup and model downloads. After that, Jarvis processes your screen and voice on your own PC.

## Setup
### 1. Python
Download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer. Tick **Add python.exe to PATH**, then click **Install Now**.

### 2. Ollama
Download the Windows installer from [ollama.com/download](https://ollama.com/download) and run it.

### 3. Tesseract OCR
Open the [UB Mannheim Tesseract page](https://github.com/UB-Mannheim/tesseract/wiki), download the 64-bit Windows installer and run it. Keep the default folder, `C:\Program Files\Tesseract-OCR`.

### 4. Check the installs
Open a **new** PowerShell window:

```
python --version
ollama --version
Test-Path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

The first two should show a version and the last should show `True`.

### 5. Download Jarvis and its models
On this repository page, click **Code > Download ZIP** and extract it. Open the extracted folder, type `powershell` in the File Explorer address bar, press Enter, and run:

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
