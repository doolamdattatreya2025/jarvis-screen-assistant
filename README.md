

\# 🔥 Jarvis Cyber Assistant v1.2



A local AI-powered cybersecurity assistant that analyzes terminal output, logs, scan results, and screenshots using OCR + Vision AI.



Built for \*\*cybersecurity learning, analysis, and automation workflows\*\*.



\---



\## 🛡️ Overview



Jarvis Cyber Assistant is a \*\*multimodal security analysis tool\*\* that:



\- Captures screen snippets (terminal, tools, logs)

\- Extracts text using OCR

\- Detects whether content is:

&#x20; - terminal output

&#x20; - scan results

&#x20; - logs/errors

&#x20; - UI/screenshots

\- Uses local AI models to \*\*analyze and explain findings\*\*



Everything runs \*\*locally using Ollama\*\* — no cloud required.



\---



\## ⚡ Key Features



\### 🔍 Intelligent Screen Analysis

\- Auto-detects:

&#x20; - Text vs Image vs Mixed UI

\- Routes intelligently:

&#x20; - Text → OCR + LLM

&#x20; - Images → Vision model

&#x20; - Mixed → Hybrid analysis



\### 🧠 Cybersecurity-Oriented Understanding

\- Detects:

&#x20; - Nmap scans

&#x20; - Open ports/services

&#x20; - Errors/logs

&#x20; - Code snippets

\- Provides:

&#x20; - Meaning of output

&#x20; - Possible issues

&#x20; - Next commands



\### 👁 Vision-Based Analysis

\- Uses LLaVA for:

&#x20; - UI screenshots

&#x20; - dashboards

&#x20; - images

&#x20; - tool outputs with poor OCR



\### 🔐 Fully Local \& Private

\- No API keys

\- No cloud calls

\- Runs on local Ollama models



\---



\## 🧠 How It Works



```text

&#x20;      Screenshot Capture

&#x20;              ↓

&#x20; Screen Type Detection (image / text / mixed)

&#x20;              ↓

&#x20;       ┌──────┼──────┐

&#x20;       │      │      │

&#x20;     Text   Image   Mixed

&#x20;       │      │      │

&#x20;      OCR   Vision  OCR → Vision

&#x20;       │      │      │

&#x20;       └──────┼──────┘

&#x20;              ↓

&#x20;     AI Analysis (Jarvis)

````



\-----



\## 🛠 Use Cases (Cyber Focused)



&#x20; - Analyze \*\*Nmap scan results\*\*

&#x20; - Understand \*\*open ports and services\*\*

&#x20; - Review \*\*security tool outputs\*\*

&#x20; - Debug \*\*Python scripts/tools\*\*

&#x20; - Inspect \*\*logs and errors\*\*

&#x20; - Explain \*\*terminal commands\*\*

&#x20; - Analyze \*\*CTF challenges output\*\*

&#x20; - Understand \*\*Linux/Windows CLI output\*\*



\-----



\## 📦 Requirements



&#x20; - Python 3.10+

&#x20; - Windows OS (Snipping Tool required)

&#x20; - Tesseract OCR

&#x20; - Ollama



\-----



\## ⚙️ Installation



\### 1\\. Clone the repo \& Install Dependencies



```bash

git clone \[https://github.com/your-username/jarvis-cyber-assistant.git](https://github.com/your-username/jarvis-cyber-assistant.git)

cd jarvis-cyber-assistant 

pip install -r requirements.txt

```



\### 2\\. Install Tesseract OCR



1\.  Download from: 👉 \[Tesseract OCR for Windows](https://www.google.com/search?q=https://github.com/UB-Mannheim/tesseract/wiki)

2\.  Update the path in `app.py` if you installed it to a custom location:



<!-- end list -->



```python

TESSERACT\_PATH = r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe"

```



\### 3\\. Install Ollama \& Pull Models



1\.  Download Ollama: 👉 \[Ollama.com](https://ollama.com)

2\.  Start the Ollama server (if not already running in the background):



<!-- end list -->



```bash

ollama serve

```



3\.  Pull the required models:



<!-- end list -->



```bash

ollama pull llama3:8b

ollama pull llava

```



\-----



\## 🚀 Usage



Run the script from your terminal:



```bash

python app.py

```



\*\*Steps:\*\*



1\.  Press `Enter` to start.

2\.  Select the screen area (terminal/log/tool output).

3\.  Jarvis analyzes and explains the output.



\### Example Output



```text

Type: Nmap scan output

Meaning: Shows open ports and services on target system

Details:

\- Port 22 open (SSH)

\- Port 80 open (HTTP)

Next step:

\- nmap -sV -p 22,80 <target>

```

⚠️ Limitations

* Windows only (uses Snipping Tool)
* No real-time monitoring
* No persistent memory
* OCR accuracy depends on screenshot quality

`

🚀 Future Improvements

* 🎤 Voice commands (Jarvis mode)
* 🧠 Memory/context awareness
* 🖥 Real-time screen monitoring
* ⚙️ Automated actions (run commands)
* 📊 Better scan parsing (structured output)



⚖️ Disclaimer



This tool is for educational and defensive security purposes only.



Do not use it for unauthorized or illegal activities.

