# api/validators/image_validators.py
from PIL import Image, ImageFilter, ImageStat, ImageOps
import io
import os
import numpy as np

# Optional: try to import pytesseract for simple OCR-based watermark/price detection
try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except Exception:
    TESSERACT_AVAILABLE = False

ALLOWED_FORMATS = ("JPEG", "JPG", "PNG")
MAX_SIZE_MB = 5
MAX_RESOLUTION = (5000, 5000)  # width, height

def check_format_and_size(f):
    """
    f is an InMemoryUploadedFile or file-like.
    Returns (ok: bool, reason: str|null)
    """
    # size
    f.seek(0, os.SEEK_END)
    size_bytes = f.tell()
    f.seek(0)
    if size_bytes > MAX_SIZE_MB * 1024 * 1024:
        return False, f"File exceeds max size {MAX_SIZE_MB} MB"

    try:
        img = Image.open(f)
        fmt = img.format.upper()
        if fmt not in ALLOWED_FORMATS:
            return False, f"Unsupported format: {fmt}"
        w, h = img.size
        if w > MAX_RESOLUTION[0] or h > MAX_RESOLUTION[1]:
            return False, f"Resolution too large: {w}x{h}"
        f.seek(0)
        return True, None
    except Exception as e:
        return False, "Invalid image file"


def is_blurry(pil_image, threshold=100.0):
    """
    Heuristic blur detection using variance of Laplacian approximation.
    If OpenCV present you can replace with cv2.Laplacian variance.
    Returns True if blurry.
    """
    try:
        # Convert to grayscale
        gray = pil_image.convert("L")
        # Approximate Laplacian using ImageFilter.FIND_EDGES then compute variance
        edges = gray.filter(ImageFilter.FIND_EDGES)
        stat = ImageStat.Stat(edges)
        var = stat.var[0]  # variance
        # Lower variance -> blurrier. Threshold is heuristic.
        return var < threshold, var
    except Exception:
        return False, None


def is_inverted(pil_image):
    """
    Simple heuristic: check if image is mostly dark or mostly bright then inverted
    Not perfect but helpful as filter.
    Returns True if likely inverted.
    """
    try:
        img = pil_image.convert("L").resize((100, 100))
        arr = np.array(img)
        mean = arr.mean()
        # if mean extremely high or low, it might be inverted; 128 is midpoint
        # We'll flag as inverted if mean > 240 (improbably bright) or < 15 (improbably dark)
        if mean > 240 or mean < 15:
            return True, mean
        return False, mean
    except Exception:
        return False, None


def detect_price_or_watermark(pil_image):
    """
    Use OCR if available to detect currency symbols or words like 'price', '₹', '$' etc.
    Returns (detected: bool, excerpt: str|null)
    """
    if not TESSERACT_AVAILABLE:
        return None, "ocr_not_available"
    try:
        text = pytesseract.image_to_string(pil_image)
        if not text:
            return False, ""
        text_lower = text.lower()
        keywords = ["price", "mrp", "₹", "rs.", "rs ", "₹ ", "$", "usd", "sale", "discount"]
        for kw in keywords:
            if kw in text_lower:
                return True, text[:200]
        # Basic logo/brand detection: check for uppercase words length > 2 (heuristic)
        # Not robust; better to integrate brand classifier
        return False, text[:200]
    except Exception as e:
        return None, str(e)


def validate_image_file(file_obj):
    """
    Full validation pipeline. Returns (ok: bool, reason: str|null, meta: dict)
    """
    ok, reason = check_format_and_size(file_obj)
    meta = {}
    if not ok:
        return False, reason, meta

    # Need PIL image; reopen from file-like
    file_obj.seek(0)
    try:
        img = Image.open(file_obj)
    except Exception:
        return False, "Could not open image", meta

    # Blur
    blurry, blur_metric = is_blurry(img)
    meta["blur_metric"] = blur_metric
    if blurry:
        return False, "Image appears blurry / pixelated", meta

    # Inverted
    inverted, inv_metric = is_inverted(img)
    meta["inverted_metric"] = inv_metric
    if inverted:
        return False, "Image appears inverted or abnormal brightness", meta

    # OCR-based price/watermark detection (best-effort)
    oc_result, oc_excerpt = detect_price_or_watermark(img)
    meta["ocr_excerpt"] = oc_excerpt
    if oc_result is True:
        return False, "Image contains price/watermark text", meta

    # Passed heuristics
    return True, None, meta
