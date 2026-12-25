import os
import sys

import memory
import voice
import nmap_report
import re
import io
import time
import base64
import tempfile
from typing import Optional, Tuple, List

import requests
import pyautogui
import pytesseract
import pyperclip
from PIL import ImageGrab, ImageOps, ImageFilter, Image

# =========================
# CONFIG
# =========================
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

TEXT_MODEL_NAME = "llama3:8b"
VISION_MODEL_NAME = "llava:latest"

OLLAMA_BASE = "http://127.0.0.1:11434"
OLLAMA_GENERATE_URL = f"{OLLAMA_BASE}/api/generate"
OLLAMA_TAGS_URL = f"{OLLAMA_BASE}/api/tags"

CAPTURE_TIMEOUT = 20
OLLAMA_TIMEOUT = 120
OCR_MIN_WORDS = 5
OCR_NOISE_THRESHOLD = 0.45  # Increased to prevent false-positives on code snippets

APP_NAME = "Jarvis Screen Assistant v1.2"

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


# =========================
# CHECKS
# =========================
def check_tesseract() -> bool:
    if not os.path.exists(TESSERACT_PATH):
        print("❌ Tesseract not found at:")
        print(TESSERACT_PATH)
        return False
    return True


def get_installed_models() -> List[str]:
    response = requests.get(OLLAMA_TAGS_URL, timeout=8)
    response.raise_for_status()
    data = response.json()
    return [m.get("name", "") for m in data.get("models", [])]


def check_ollama() -> Tuple[bool, List[str]]:
    try:
        models = get_installed_models()
        print("✅ Ollama server reachable.")
        if models:
            print("Available models:")
            for name in models:
                print(" -", name)
        else:
            print("⚠ Ollama reachable, but no models were returned.")
        return True, models
    except requests.exceptions.RequestException as e:
        print("❌ Ollama API is not reachable.")
        print("Run: ollama serve")
        print("Error:", e)
        return False, []


def model_exists(model_name: str, installed_models: List[str]) -> bool:
    return any(name == model_name or name.startswith(f"{model_name}:") for name in installed_models)


# =========================
# SCREEN CAPTURE
# =========================
def capture(timeout: int = CAPTURE_TIMEOUT) -> str:
    print("\n✂ Opening Snipping Tool...")
    print("Select only the relevant part of the screen.")
    
    # Safely clear clipboard without crashing if it's locked by another app
    try:
        pyperclip.copy("")
    except Exception:
        pass

    pyautogui.hotkey("win", "shift", "s")
    time.sleep(0.8)

    start = time.time()
    last_error = None

    while time.time() - start < timeout:
        try:
            clip = ImageGrab.grabclipboard()

            if isinstance(clip, Image.Image):
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
                clip.save(tmp.name)
                print(f"✅ Screenshot captured: {tmp.name}")
                return tmp.name

        except Exception as e:
            last_error = e

        time.sleep(0.5)

    if last_error:
        raise TimeoutError(f"No screenshot detected or clipboard busy: {last_error}")

    raise TimeoutError("No screenshot detected")


# =========================
# IMAGE HELPERS
# =========================
def image_to_base64(path: str) -> str:
    with Image.open(path) as img:
        rgb = img.convert("RGB")
        buffer = io.BytesIO()
        rgb.save(buffer, format="JPEG", quality=90)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")


def preprocess(path: str) -> Image.Image:
    img = Image.open(path).convert("L")
    img = ImageOps.autocontrast(img, cutoff=2)
    img = img.resize((img.width * 2, img.height * 2), Image.Resampling.LANCZOS)
    img = img.filter(ImageFilter.SHARPEN)
    return img


# =========================
# OCR
# =========================
def clean_text(text: str) -> str:
    text = text.replace("\r", "")
    lines = [line.rstrip() for line in text.splitlines()]
    return "\n".join(lines).strip()


def looks_like_text(confidences) -> bool:
    """Real text is read with high confidence; leaves and grass are not."""
    scores = [float(c) for c in confidences if float(c) >= 0]
    if not scores:
        return False
    sure = sum(1 for c in scores if c >= 60)
    return sure >= 3 and sure / len(scores) >= 0.5


def extract_text(path: str) -> str:
    img = preprocess(path)

    data = pytesseract.image_to_data(img, config="--oem 3 --psm 6",
                                     output_type=pytesseract.Output.DICT)
    confidences = [c for c, word in zip(data["conf"], data["text"]) if word.strip()]
    if not looks_like_text(confidences):
        return ""

    text_psm6 = pytesseract.image_to_string(img, config="--oem 3 --psm 6")
    text_psm4 = pytesseract.image_to_string(img, config="--oem 3 --psm 4")

    text_psm6 = clean_text(text_psm6)
    text_psm4 = clean_text(text_psm4)

    return text_psm6 if len(text_psm6) >= len(text_psm4) else text_psm4


# =========================
# DETECTION
# =========================
def is_noisy(text: str) -> bool:
    if not text:
        return True

    words = text.split()
    if len(words) < OCR_MIN_WORDS:
        return True

    weird = sum(1 for c in text if not (c.isalnum() or c.isspace()))
    ratio = weird / max(len(text), 1)

    return ratio > OCR_NOISE_THRESHOLD


def detect_ui(text: str) -> Optional[str]:
    """Match web addresses only, not a passing mention of a name."""
    t = (text or "").lower()
    sites = {
        "google": r"google\.[a-z.]+/search",
        "youtube": r"youtube\.com/",
        "images": r"(wikipedia\.org|nationalgeographic\.com)/",
        "shopping": r"(amazon|flipkart|myntra)\.(com|in)\b",
    }
    return next((name for name, p in sites.items() if re.search(p, t)), None)


def classify(text: str) -> str:
    t = text.lower()

    code_indicators = [
        "def ", "import ", "try:", "except", "finally:",
        "print(", "return ", "if __name__", "class "
    ]
    if sum(1 for x in code_indicators if x in t) >= 2:
        return "python code"

    scan_patterns = [
        r"\bnmap scan report\b", r"\bstarting nmap\b",
        r"\b\d{1,5}/(tcp|udp)\s+(open|closed|filtered)\b"
    ]
    if any(re.search(pattern, t) for pattern in scan_patterns):
        return "scan output"

    python_error_patterns = [
        r"\btraceback\b", r"\bsyntaxerror\b", r"\bnameerror\b",
        r"\btypeerror\b", r"\bvalueerror\b", r"\bmodulenotfounderror\b",
        r"\bindentationerror\b"
    ]
    if any(re.search(pattern, t) for pattern in python_error_patterns):
        return "python error"

    error_patterns = [r"\berror\b", r"\bexception\b", r"\bfailed\b", r"\bdenied\b"]
    if any(re.search(pattern, t) for pattern in error_patterns):
        return "error/log"

    return "general"


def should_use_vision(text: str, vision_available: bool) -> bool:
    """Use the vision model only when OCR could not read the screen."""
    return vision_available and is_noisy(text)


# =========================
# LOCAL HINTS
# =========================
def local_summary(text: str) -> str:
    c = classify(text)
    hints = {
        "python code": "Python code detected",
        "scan output": "Network scan output detected",
        "python error": "Python traceback or runtime error detected",
        "error/log": "Error or log output detected"
    }
    return hints.get(c, "General text detected")


def ui_summary(ui: str) -> Optional[str]:
    hints = {
        "google": "Google page detected",
        "youtube": "YouTube page detected",
        "images": "Image-heavy page detected",
        "shopping": "Shopping page detected"
    }
    return hints.get(ui)


# =========================
# PROMPTS
# =========================
# Facts the model is given so it does not guess what a tool is
TOOL_FACTS = {
    "ollama": "Ollama runs AI language models locally; 'ollama list' shows downloaded models, not containers.",
    "llava": "LLaVA is a vision model: it reads images and text. 'llava' and 'llava:latest' are the same model.",
    "llama3": "Llama 3 (llama3:8b) is a text-only language model; it cannot see images.",
    "nmap": "Nmap scans hosts for open ports and services.",
    "pip": "pip installs Python packages.",
    "git": "Git is a version control tool.",
    "docker": "Docker runs containers.",
}


def known_facts(text: str) -> str:
    found = [fact for name, fact in TOOL_FACTS.items()
             if re.search(rf"\b{name}\b", text.lower())]
    return "\n".join(found) or "None"


def build_text_prompt(text: str, ui: Optional[str], summary: Optional[str]) -> str:
    return f"""
You are Jarvis, a smart assistant.

Rules:
- Identify what this is clearly.
- If this is UI/web content, do NOT say hacking tools or scans unless clearly visible.
- If OCR is messy, ignore broken parts and explain only what is readable.
- If the local hint conflicts with the visible text, trust the visible text more than the hint.
- Be natural, direct, and practical.
- Do not hallucinate.
- Use the Known facts below. If you do not know what a command or tool does, say so.
- Do not mention tools that are not in the text.
- Suggest a next step only if one is needed; otherwise write "None needed".

Context:
UI: {ui}
Local hint: {summary}
Known facts:
{known_facts(text)}

Reply exactly in this format:

Type: <what this is>
Meaning: <plain-English explanation>
Details:
- <important point 1>
- <important point 2>
Next step:
- <next action, or "None needed">

Text:
{text}
""".strip()


def build_vision_prompt(ui: Optional[str] = None, summary: Optional[str] = None) -> str:
    context_block = ""
    if ui or summary:
        context_block = "\nHints from preliminary text scan:\n"
        if ui: context_block += f"- UI Context: {ui}\n"
        if summary: context_block += f"- Content Hint: {summary}\n"

    return f"""
You are Jarvis, a smart visual desktop assistant.

Analyze the screenshot directly.{context_block}

Rules:
- Identify what kind of screen this is.
- Explain what the user is looking at in plain English.
- If it is a browser page, app UI, image results, terminal, code editor, dashboard, media page, or photo, say that clearly.
- If it is a photo or animal image, describe it directly.
- Do NOT invent security scans, hacking tools, or errors unless they are actually visible.
- Be concise, practical, and natural.

Reply exactly in this format:

Type: <what this is>
Meaning: <plain-English explanation>
Details:
- <important point 1>
- <important point 2>
Next step:
- <exact next action 1>
- <exact next action 2>
""".strip()


# =========================
# OLLAMA
# =========================
def ask_text_model(text: str, ui: Optional[str], summary: Optional[str]) -> str:
    try:
        response = requests.post(
            OLLAMA_GENERATE_URL,
            json={
                "model": TEXT_MODEL_NAME,
                "prompt": build_text_prompt(text, ui, summary),
                "stream": False,
                "options": {"temperature": 0}
            },
            timeout=OLLAMA_TIMEOUT
        )
        response.raise_for_status()
        return response.json().get("response", "")
    except requests.exceptions.RequestException as e:
        return f"❌ Ollama request failed: {e}"


def ask_vision_model(image_path: str, ui: Optional[str] = None, summary: Optional[str] = None) -> str:
    try:
        image_b64 = image_to_base64(image_path)
        response = requests.post(
            OLLAMA_GENERATE_URL,
            json={
                "model": VISION_MODEL_NAME,
                "prompt": build_vision_prompt(ui, summary),
                "images": [image_b64],
                "stream": False,
                "options": {"temperature": 0}
            },
            timeout=OLLAMA_TIMEOUT
        )
        response.raise_for_status()
        return response.json().get("response", "")
    except requests.exceptions.RequestException as e:
        return f"❌ Vision model request failed: {e}"


def explain_scan(path: str) -> None:
    try:
        table = nmap_report.as_table(nmap_report.read_scan(path))
    except (OSError, nmap_report.ET.ParseError) as e:
        print("❌ Could not read the scan file:", e)
        return

    print("\n📋 Open ports (read directly from the file):\n")
    print(table)

    if table.startswith("No open ports"):
        return

    try:
        response = requests.post(
            OLLAMA_GENERATE_URL,
            json={"model": TEXT_MODEL_NAME, "prompt": nmap_report.explain_prompt(table),
                  "stream": False, "options": {"temperature": 0}},
            timeout=OLLAMA_TIMEOUT
        )
        response.raise_for_status()
        print("\n🤖 Explanation (AI, please verify):\n")
        answer = response.json().get("response", "")
        print(answer)
        memory.follow_up(table, answer, ask_follow_up)
    except requests.exceptions.RequestException as e:
        print("❌ Ollama request failed:", e)


def ask_follow_up(prompt: str) -> str:
    try:
        response = requests.post(
            OLLAMA_GENERATE_URL,
            json={"model": TEXT_MODEL_NAME, "prompt": prompt, "stream": False,
                  "options": {"temperature": 0}},
            timeout=OLLAMA_TIMEOUT
        )
        response.raise_for_status()
        return response.json().get("response", "")
    except requests.exceptions.RequestException as e:
        return f"❌ Ollama request failed: {e}"


# =========================
# MAIN
# =========================
def main() -> None:
    print(f"🔥 {APP_NAME}")

    # python app.py scan.xml  ->  Nmap report mode
    if len(sys.argv) > 1 and sys.argv[1] == "history":
        memory.show()
        return
    if len(sys.argv) > 1 and sys.argv[1] == "clear":
        memory.clear()
        return
    if len(sys.argv) > 1:
        explain_scan(sys.argv[1])
        return

    if not check_tesseract():
        return

    ok, installed_models = check_ollama()
    if not ok:
        return

    if not model_exists(TEXT_MODEL_NAME, installed_models):
        print(f"❌ Text model not found: {TEXT_MODEL_NAME}")
        return

    vision_available = model_exists(VISION_MODEL_NAME, installed_models)
    if vision_available:
        print(f"✅ Vision model available: {VISION_MODEL_NAME}")
    else:
        print(f"⚠ Vision model not installed: {VISION_MODEL_NAME}")
        print("The app will use OCR-only mode until a vision model is installed.")

    voice.say("Hi, I am Jarvis. Press Enter, then select the part of the screen you want me to read.")
    input("Press Enter... ")

    image_path = None

    try:
        image_path = capture()

        text = ""
        ui = None
        summary = None

        voice.say("Screen captured. Analyzing it now.")
        print("\n🔍 OCR...")
        text = extract_text(image_path)

        # Optional: Print raw text to terminal for debugging
        # print("\n📄 TEXT:\n", text if text else "[No text detected]")

        ui = detect_ui(text)
        summary = local_summary(text)

        if ui:
            print("\n🧠 UI:", ui_summary(ui))

        if summary:
            print("\n🛠 Hint:", summary)

        if should_use_vision(text, vision_available):
            print("\n👁 Vision mode (with text hints):\n")
            answer = ask_vision_model(image_path, ui, summary)
            print(answer)
            memory.follow_up("(a picture; only your description is available)", answer, ask_follow_up)
            return

        if is_noisy(text):
            print("\n⚠ OCR is too noisy, and vision mode was not used.")
            print("👉 Capture a smaller text area or enable a vision model.")
            return

        print("\n🤖 Jarvis:\n")
        answer = ask_text_model(text, ui, summary)
        print(answer)
        memory.follow_up(f"{text}\n\nKnown facts:\n{known_facts(text)}", answer, ask_follow_up)

    except TimeoutError as e:
        print("\n❌", e)

    except Exception as e:
        print("\n❌ Unexpected Error:", e)
        voice.say("Sorry, something went wrong.")

    finally:
        if image_path and os.path.exists(image_path):
            try:
                os.remove(image_path)
            except OSError:
                pass


if __name__ == "__main__":
    main()
    voice.goodbye()
