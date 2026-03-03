"""
ocr.py — Extracts Python code from a handwritten image using EasyOCR.
"""

import re
import cv2
import numpy as np
from PIL import Image
import easyocr

# Initialize the EasyOCR reader once (downloads model ~100MB on first run)
_reader = None

def _get_reader():
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(['en'], gpu=False)
    return _reader


# ─────────────────────────────────────────────
#  Image Preprocessing
# ─────────────────────────────────────────────

def preprocess_image(image_path: str) -> np.ndarray:
    """
    Convert the uploaded image to a clean grayscale version
    that OCR handles better.
    """
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Cannot read image at: {image_path}")

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Apply slight blur to remove noise
    gray = cv2.GaussianBlur(gray, (3, 3), 0)

    # Adaptive thresholding — handles uneven lighting / shadows on paper
    thresh = cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11, 2
    )

    return thresh


# ─────────────────────────────────────────────
#  OCR Extraction
# ─────────────────────────────────────────────

def extract_code(image_path: str) -> str:
    """
    Run EasyOCR on the (preprocessed) image and return the raw extracted text.
    """
    processed = preprocess_image(image_path)

    # Save processed image to a temp buffer for EasyOCR
    temp_path = image_path + "_processed.png"
    cv2.imwrite(temp_path, processed)

    reader = _get_reader()
    results = reader.readtext(temp_path, detail=0, paragraph=False)

    # Join lines in the order EasyOCR detected them (top-to-bottom)
    raw_text = "\n".join(results)
    return raw_text


# ─────────────────────────────────────────────
#  Code Cleaning
# ─────────────────────────────────────────────

# Common OCR character confusions in code
_REPLACEMENTS = [
    # Structural keywords
    (r'\bdet\b',   'def'),
    (r'\bdaf\b',   'def'),
    (r'\bdef\b',   'def'),         # keep correct ones
    (r'\breturn\b','return'),
    (r'\bFalse\b', 'False'),
    (r'\bTrue\b',  'True'),
    (r'\bNone\b',  'None'),
    # Number & symbol confusions
    (r'(?<!\w)l(?=\d)', '1'),      # letter l before digit → 1
    (r'(?<=\d)l(?!\w)', '1'),      # letter l after digit  → 1
    (r'(?<!\w)O(?=\d)', '0'),      # letter O before digit → 0
    (r'(?<=\d)O(?!\w)', '0'),      # letter O after digit  → 0
    (r'\|',        'l'),           # pipe → l (common in handwriting)
    (r'—',         '-'),           # em dash → minus
    (r'–',         '-'),           # en dash → minus
]

def _fix_common_errors(text: str) -> str:
    for pattern, replacement in _REPLACEMENTS:
        text = re.sub(pattern, replacement, text)
    return text


def _fix_indentation(lines: list[str]) -> list[str]:
    """
    EasyOCR often loses leading spaces. Re-infer indentation:
    - Lines starting with 'def', 'class', 'if', 'for', etc. → 0 indent
    - Lines immediately after a colon-ended line → 4-space indent
    """
    fixed = []
    indent_next = False

    for line in lines:
        stripped = line.strip()
        if not stripped:
            fixed.append("")
            continue

        # Determine whether this line should be indented
        if indent_next and not stripped.startswith(('def ', 'class ', 'return',
                                                    'if ', 'elif ', 'else',
                                                    'for ', 'while ', 'try',
                                                    'except', 'finally')):
            fixed.append("    " + stripped)
        else:
            fixed.append(stripped)

        indent_next = stripped.endswith(":")

    return fixed


def clean_code(raw_text: str) -> str:
    """
    Full cleaning pipeline:
    1. Fix OCR character errors
    2. Strip junk lines (very short noise)
    3. Re-infer indentation
    """
    text = _fix_common_errors(raw_text)

    lines = text.splitlines()

    # Remove very short noise lines (single chars, dashes etc.)
    lines = [l for l in lines if len(l.strip()) > 1 or l.strip() in (':', ',')]

    lines = _fix_indentation(lines)

    return "\n".join(lines)


# ─────────────────────────────────────────────
#  Public API
# ─────────────────────────────────────────────

def image_to_code(image_path: str) -> str:
    """
    Full pipeline: image → OCR → cleaned Python code string.
    """
    raw = extract_code(image_path)
    cleaned = clean_code(raw)
    return cleaned


# ─── Quick test ───────────────────────────────
if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "test.png"
    result = image_to_code(path)
    print("=== Extracted Code ===")
    print(result)
