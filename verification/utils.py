"""
Plate detection + OCR + document-verification logic.

This replaces YOLOv4 with OpenCV's built-in Haar Cascade classifier for
license plates. It's a pretrained classical-CV detector (no training
required on your end) so it's much lighter to set up than a YOLO
pipeline, at the cost of some accuracy on cluttered/angled images.

Character recognition still uses Tesseract via pytesseract, same as
the original project.
"""
import time
import datetime
import cv2
import pytesseract
from django.conf import settings

from .models import VehicleRecord

if settings.TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD


def _find_plate_via_contours(gray, img_w, img_h):
    """
    Fallback detector used when the Haar Cascade finds nothing.

    The cascade was trained on full vehicle photos where the plate is a
    small region surrounded by car body/bumper context -- it doesn't
    reliably fire on close-up "just the plate" shots. This classical
    contour-based approach instead just looks for the largest bright,
    plate-shaped rectangle in the image, which handles close-up crops
    well.
    """
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    candidates = []
    for c in contours:
        x, y, w, h = cv2.boundingRect(c)
        if h == 0:
            continue
        aspect_ratio = w / float(h)
        relative_area = (w * h) / float(img_w * img_h)
        if 2.0 <= aspect_ratio <= 5.5 and 0.05 <= relative_area <= 0.9:
            candidates.append((x, y, w, h))

    if not candidates:
        return None

    x, y, w, h = max(candidates, key=lambda box: box[2] * box[3])
    pad_x, pad_y = int(w * 0.06), int(h * 0.12)
    x, y = x + pad_x, y + pad_y
    w, h = max(w - 2 * pad_x, 1), max(h - 2 * pad_y, 1)
    return gray[y : y + h, x : x + w]
    


def detect_plate_region(image_path):
    """
    Detects the plate region in an image. Tries the Haar Cascade first
    (best for full vehicle photos), then falls back to contour
    detection (best for close-up/isolated plate shots) if that finds
    nothing.

    Real plates have a fairly narrow range of width:height ratios and
    are never a huge fraction of the whole image. Without filtering on
    that, the cascade will happily "detect" grilles, bumpers, or
    branding banners that happen to look plate-shaped -- which is what
    was producing garbage OCR text and multi-minute processing times.
    """
    img = cv2.imread(str(image_path))
    if img is None:
        return None

    img_h, img_w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(str(settings.HAAR_CASCADE_PATH))
    plates = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

    candidates = []
    for (x, y, w, h) in plates:
        aspect_ratio = w / float(h)
        relative_width = w / float(img_w)
        if 2.0 <= aspect_ratio <= 5.0 and relative_width <= 0.5:
            candidates.append((x, y, w, h))

    if candidates:
        x, y, w, h = max(candidates, key=lambda box: box[2] * box[3])
        pad_x, pad_y = int(w * 0.06), int(h * 0.12)
        x, y = x + pad_x, y + pad_y
        w, h = max(w - 2 * pad_x, 1), max(h - 2 * pad_y, 1)
        return gray[y : y + h, x : x + w]
        

    # Haar Cascade found nothing plausible -- try the contour fallback.
    return _find_plate_via_contours(gray, img_w, img_h)


def extract_plate_text(plate_image):
    """
    Cleans up the cropped plate image and runs Tesseract OCR on it.
    Returns the cleaned, upper-cased alphanumeric string.
    """
    # Scale toward a consistent target width instead of a blanket 2x --
    # this both helps small crops (upscales them) and prevents huge
    # crops from being blown up further and slowing OCR to a crawl.
    target_width = 300
    crop_h, crop_w = plate_image.shape[:2]
    scale = target_width / float(crop_w)
    scale = max(0.5, min(scale, 3.0))  # never scale by more than 3x or less than 0.5x

    resized = cv2.resize(plate_image, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    _, thresh = cv2.threshold(resized, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    raw_text = pytesseract.image_to_string(
        thresh, config="--psm 8 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    )
    cleaned = "".join(ch for ch in raw_text if ch.isalnum()).upper()
    return cleaned



def verify_documents(plate_text):
    """
    Looks up the plate in the simulated database and checks license +
    registration expiry against today's date.
    Returns (status_code, matched_record_or_None).
    """
    if not plate_text:
        return "NO_PLATE_DETECTED", None

    try:
        record = VehicleRecord.objects.get(plate_number=plate_text)
    except VehicleRecord.DoesNotExist:
        return "NOT_FOUND", None

    today = datetime.date.today()
    license_expired = record.license_expiry < today
    registration_expired = record.registration_expiry < today

    if license_expired and registration_expired:
        return "EXPIRED_BOTH", record
    if license_expired:
        return "EXPIRED_LICENSE", record
    if registration_expired:
        return "EXPIRED_REGISTRATION", record
    return "VALID", record


def process_image(image_path):
    """
    Full pipeline: detect plate -> OCR -> verify against database.
    Returns a dict with everything the view/template needs.
    """
    start = time.time()

    plate_crop = detect_plate_region(image_path)
    if plate_crop is None:
        elapsed = time.time() - start
        return {
            "detected_plate_text": "",
            "status": "NO_PLATE_DETECTED",
            "matched_record": None,
            "processing_time_seconds": round(elapsed, 2),
        }

    plate_text = extract_plate_text(plate_crop)
    status, record = verify_documents(plate_text)
    elapsed = time.time() - start

    return {
        "detected_plate_text": plate_text,
        "status": status,
        "matched_record": record,
        "processing_time_seconds": round(elapsed, 2),
    }
