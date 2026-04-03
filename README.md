# 🔥 Jarvis Screen Assistant v1.2

A local AI-powered cybersecurity assistant that analyzes terminal output, logs, scan results, and screenshots using OCR + multimodal AI.

Built for **cybersecurity learning, analysis, and automation workflows**.

---

## 🛡️ Overview

Jarvis Screen Assistant is a **multimodal security analysis tool** that:

* Captures screen snippets (terminal, tools, logs)
* Extracts text using OCR
* Detects whether content is:

  * terminal output
  * scan results
  * logs/errors
  * UI/screenshots
* Uses local AI models to **analyze and explain findings**

Everything runs **locally using Ollama** — no cloud required.

---

## ⚡ Key Features

### 🔍 Intelligent Screen Analysis

* Auto-detects:

  * Text vs Image vs Mixed UI

* Routes intelligently:

  * Text → OCR + LLM
  * Images → Vision model
  * Mixed → Hybrid analysis

---

### 🧠 Cybersecurity-Oriented Understanding

* Detects:

  * Nmap scans
  * Open ports/services
  * Errors/logs
  * Code snippets

* Provides:

  * Meaning of output
  * Possible issues
  * Next commands

---

### 👁 Vision-Based Analysis

Uses LLaVA for:

* UI screenshots
* dashboards
* images
* tool outputs with poor OCR

---

### 🔐 Fully Local & Private

* No API keys
* No cloud calls
* Runs on local Ollama models

---

## 🧠 How It Works

```
Screenshot Capture
        ↓
Screen Type Detection (image / text / mixed)
        ↓
   ┌────┼────┐
   │    │    │
 Text Image Mixed
   │    │    │
  OCR Vision OCR→Vision
   │    │    │
   └────┼────┘
        ↓
 AI Analysis (Jarvis)
```

---

## 🛠 Use Cases (Cyber Focused)

* Analyze **Nmap scan results**
* Understand **open ports and services**
* Review **security tool outputs**
* Debug **Python scripts/tools**
* Inspect **logs and errors**
* Explain **terminal commands**
* Analyze **CTF challenges output**
* Understand **Linux/Windows CLI output**

---

## 📦 Requirements

* Python 3.10+
* Windows OS (Snipping Tool required)
* Tesseract OCR
* Ollama

---

## ⚙️ Installation

### 1. Clone the repo & install dependencies

```
git clone https://github.com/doolamdattatreya2025/jarvis-screen-assistant.git
cd jarvis-screen-assistant
pip install -r requirements.txt
```

---

### 2. Install Tesseract OCR

Download from:
https://github.com/UB-Mannheim/tesseract/wiki

Update path in `app.py` if needed:

```
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

---

### 3. Install Ollama & Models

Start Ollama:

```
ollama serve
```

Pull models:

```
ollama pull llama3:8b
ollama pull llava
```

---

## 🚀 Usage

Run the script:

```
python app.py
```

### Steps:

1. Press `Enter`
2. Select screen area (terminal/log/tool output)
3. Jarvis analyzes and explains the output

---

## 📊 Example Output

```
Type: Nmap scan output

Meaning: Shows open ports and services on target system

Details:
- Port 22 open (SSH)
- Port 80 open (HTTP)

Next step:
- nmap -sV -p 22,80 <target>
```

---

## ⚠️ Limitations

* Windows only (uses Snipping Tool)
* No real-time monitoring
* No persistent memory
* OCR accuracy depends on screenshot quality

---

## 🚀 Future Improvements

* 🎤 Voice commands (Jarvis mode)
* 🧠 Memory/context awareness
* 🖥 Real-time screen monitoring
* ⚙️ Automated actions (run commands)
* 📊 Better scan parsing (structured output)

---

## ⚖️ Disclaimer

This tool is for **educational and defensive security purposes only**.

Do not use it for unauthorized or illegal activities.
