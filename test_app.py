import sys, types, unittest

# Stand-ins so the tests run without a screen or OCR installed
for name in ("requests", "pyautogui", "pytesseract", "pyperclip"):
    try:
        __import__(name)
    except Exception:
        sys.modules[name] = types.SimpleNamespace(pytesseract=types.SimpleNamespace())

import app


class DetectionTests(unittest.TestCase):
    def test_nmap_is_a_scan(self):
        self.assertEqual(app.classify("22/tcp open ssh"), "scan output")

    def test_the_word_open_is_not_a_scan(self):
        self.assertNotEqual(app.classify("Failed to open the port settings"), "scan output")

    def test_mentioning_google_is_not_a_google_page(self):
        self.assertIsNone(app.detect_ui("error: google auth token expired"))

    def test_google_search_address(self):
        self.assertEqual(app.detect_ui("https://www.google.com/search?q=nmap"), "google")

    def test_vision_only_when_ocr_fails(self):
        self.assertTrue(app.should_use_vision("", True))
        self.assertFalse(app.should_use_vision("Host is up and port 22 is open", True))

    def test_low_confidence_junk_is_not_text(self):
        self.assertFalse(app.looks_like_text([12, 30, 71, 5, 44]))
        self.assertTrue(app.looks_like_text([95, 91, 88, 40]))


if __name__ == "__main__":
    unittest.main()