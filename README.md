# Jarvis Cyber Assistant

A local AI tool that looks at your terminal output, logs, scan results, and
screenshots, and explains what they mean. Built to help with learning
cybersecurity and speeding up day-to-day analysis work.

## What it does

Jarvis takes a screenshot of something on your screen — a terminal, a scan
result, a log file, anything — and:

- Reads the text using OCR (text recognition)
- Figures out what kind of content it is: terminal output, scan results,
  logs/errors, or just a regular screenshot
- Uses a local AI model to explain what it means

Everything runs on your own computer using Ollama. Nothing gets sent to
the cloud, and you don't need any API keys.

## Main features

**Smart screen analysis**
It checks if the screenshot is mostly text, mostly an image, or a mix of
both, and picks the right method:
- Text → OCR, then the language model reads it
- Image → sent to a vision model instead
- Mixed → both, one after the other

**Understands security tools**
It can recognize things like Nmap scans, open ports and services, error
logs, and code snippets — then tells you what the output means, points out
possible problems, and suggests a next command to try.

**Vision-based reading**
For things OCR struggles with — dashboards, UI screenshots, tool output
that doesn't extract cleanly as text — it uses LLaVA (a vision model) to
read the image directly.

**Fully local**
No API keys, no cloud calls. Everything runs on Ollama models on your own
machine.

## How it works

```text
      Screenshot Capture
              ↓
 Screen Type Detection (image / text / mixed)
              ↓
       ┌──────┼──────┐
       │      │      │
     Text   Image   Mixed
       │      │      │
      OCR   Vision  OCR → Vision
       │      │      │
       └──────┼──────┘
              ↓
     AI Analysis (Jarvis)
```

## What I use it for

- Reading Nmap scan results
- Understanding which ports and services are open
- Reviewing output from other security tools
- Debugging my own Python scripts
- Checking logs and error messages
- Getting terminal commands explained
- Working through CTF challenge output
- Reading Linux/Windows command-line output I don't fully understand yet

## What you need

- Python 3.10 or newer
- Windows (it uses the built-in Snipping Tool)
- Tesseract OCR
- Ollama

## Setup

**1. Clone the repo and install dependencies**

```bash
git clone https://github.com/doolamdattatreya2025/jarvis-screen-assistant.git
cd jarvis-screen-assistant
pip install -r requirements.txt
```

**2. Install Tesseract OCR**

Download it from [UB-Mannheim's Tesseract build for Windows](https://github.com/UB-Mannheim/tesseract/wiki).

If you install it somewhere other than the default location, update the
path in `app.py`:

```python
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

**3. Install Ollama and pull the models**

Download Ollama from [ollama.com](https://ollama.com), then start it:

```bash
ollama serve
```

Then pull the two models Jarvis needs:

```bash
ollama pull llama3:8b
ollama pull llava
```

## Running it

```bash
python app.py
```

Steps:
1. Press `Enter` to start
2. Select the area of the screen you want it to read (terminal, log, tool
   output, whatever it is)
3. Jarvis reads it and explains what it means

### Example

```text
Type: Nmap scan output
Meaning: Shows open ports and services on target system
Details:
- Port 22 open (SSH)
- Port 80 open (HTTP)
Next step:
- nmap -sV -p 22,80 <target>
```

## Limitations right now

- Windows only, since it depends on the Snipping Tool
- No real-time monitoring — you capture one screenshot at a time
- No memory between runs — it doesn't remember past analyses
- OCR accuracy depends on how clear the screenshot is

## What I want to add next

- Voice commands
- Some kind of memory so it remembers earlier context in a session
- Real-time screen monitoring instead of manual captures
- Letting it actually run suggested commands (with confirmation)
- Better structured parsing for scan output instead of relying on the LLM
  to interpret raw text every time

## Disclaimer

Built for learning and defensive security work. Don't use it for anything
unauthorized or illegal.

## Author

Built by [Dattatreya](https://github.com/doolamdattatreya2025) — cybersecurity student.
