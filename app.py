import os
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
from PIL import ImageGrab, ImageOps, ImageFilter, Image, ImageStat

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
# SCREEN TYPE DETECTION
# =========================
def detect_screen_type(image_path: str) -> str:
    """
    Decide whether the screenshot is mostly text, mostly image, or mixed UI
    using fast image statistics (zero OCR delay).
    """
    img = Image.open(image_path).convert("RGB")
    width, height = img.size

    if width < 220 or height < 120:
        return "image"

    gray = img.convert("L")
    stat = ImageStat.Stat(gray)
    stddev = stat.stddev[0] if stat.stddev else 0

    edges = gray.filter(ImageFilter.FIND_EDGES)
    edge_stat = ImageStat.Stat(edges)
    edge_mean = edge_stat.mean[0] if edge_stat.mean else 0

    # High edges and high variance usually mean a complex photo/video
    if edge_mean > 25 and stddev > 40:
        return "image"

    # Low variance or low edge density usually points to terminal/editor backgrounds
    if stddev < 20 or edge_mean < 15:
        return "text"

    return "mixed"


# =========================
# OCR
# =========================
def clean_text(text: str) -> str:
    text = text.replace("\r", "")
    lines = [line.rstrip() for line in text.splitlines()]
    return "\n".join(lines).strip()


def extract_text(path: str) -> str:
    img = preprocess(path)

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
    if not text:
        return None

    t = text.lower()

    if "google" in t or "google.com/search" in t:
        return "google"
    if "youtube" in t:
        return "youtube"
    if "wikipedia" in t or "national geographic" in t:
        return "images"
    if "amazon" in t or "flipkart" in t or "myntra" in t:
        return "shopping"

    return None


def classify(text: str) -> str:
    t = text.lower()

    code_indicators = [
        "def ", "import ", "try:", "except", "finally:",
        "print(", "return ", "if __name__", "class "
    ]
    if sum(1 for x in code_indicators if x in t) >= 2:
        return "python code"

    scan_patterns = [
        r"\bnmap\b", r"\b\d{1,5}/tcp\b", r"\b\d{1,5}/udp\b", r"\bport\b",
        r"\bports\b", r"\bopen\b", r"\bfiltered\b", r"\bscan report\b", r"\bhost is up\b"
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


def should_use_vision(screen_type: str, text: str, ui: Optional[str], vision_available: bool) -> bool:
    if not vision_available:
        return False

    if screen_type == "image":
        return True

    if ui is not None:
        return True

    if screen_type == "mixed" and is_noisy(text):
        return True

    return False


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
- Always give useful next steps.

Context:
UI: {ui}
Local hint: {summary}

Reply exactly in this format:

Type: <what this is>
Meaning: <plain-English explanation>
Details:
- <important point 1>
- <important point 2>
Next step:
- <exact next action 1>
- <exact next action 2>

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
                "stream": False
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
                "stream": False
            },
            timeout=OLLAMA_TIMEOUT
        )
        response.raise_for_status()
        return response.json().get("response", "")
    except requests.exceptions.RequestException as e:
        return f"❌ Vision model request failed: {e}"


# =========================
# MAIN
# =========================
def main() -> None:
    print(f"🔥 {APP_NAME}")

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

    input("Press Enter... ")

    image_path = None

    try:
        image_path = capture()

        print("\n🧠 Detecting screen type...")
        screen_type = detect_screen_type(image_path)
        print(f"Detected screen type: {screen_type}")

        text = ""
        ui = None
        summary = None

        if screen_type == "image" and vision_available:
            print("\n👁 Vision mode (image-first):\n")
            # Safe to call without ui/summary since we bypassed OCR
            print(ask_vision_model(image_path))
            return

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

        if should_use_vision(screen_type, text, ui, vision_available):
            print("\n👁 Vision mode (with text hints):\n")
            print(ask_vision_model(image_path, ui, summary))
            return

        if is_noisy(text):
            print("\n⚠ OCR is too noisy, and vision mode was not used.")
            print("👉 Capture a smaller text area or enable a vision model.")
            return

        print("\n🤖 Jarvis:\n")
        print(ask_text_model(text, ui, summary))

    except TimeoutError as e:
        print("\n❌", e)

    except Exception as e:
        print("\n❌ Unexpected Error:", e)

    finally:
        if image_path and os.path.exists(image_path):
            try:
                os.remove(image_path)
            except OSError:
                pass


if __name__ == "__main__":
    main()