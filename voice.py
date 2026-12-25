"""Spoken answers using the voice built into Windows (offline). Use: python app.py --voice"""
import subprocess
import sys

ENABLED = "--voice" in sys.argv
if ENABLED:
    sys.argv.remove("--voice")

SCRIPT = ("Add-Type -AssemblyName System.Speech; "
          "(New-Object System.Speech.Synthesis.SpeechSynthesizer)"
          ".Speak([Console]::In.ReadToEnd())")
_speaking = None


def stop():
    if _speaking and _speaking.poll() is None:
        _speaking.kill()


def goodbye():
    """Let the current sentence finish, then say goodbye."""
    if not ENABLED:
        return
    if _speaking:
        _speaking.wait()
    say("Goodbye. Jarvis signing off.")


def say(text):
    """Speak in the background. The text is sent as input, never run as a command."""
    global _speaking
    if not ENABLED:
        return
    stop()
    try:
        _speaking = subprocess.Popen(
            ["powershell", "-NoProfile", "-Command", SCRIPT], stdin=subprocess.PIPE)
        _speaking.stdin.write(text.replace("`", "").encode("ascii", "ignore"))
        _speaking.stdin.close()
    except OSError as e:
        print("⚠ Voice unavailable:", e)