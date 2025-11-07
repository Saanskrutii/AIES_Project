# detect_plate.py
import cv2
import pytesseract
import numpy as np
import sqlite3
import csv
from pathlib import Path
from utils import resize, preprocess_for_contours, sort_contour_area
from rapidfuzz import process, fuzz
import datetime

DB_PATH = Path("plates.db")
LOG_PATH = Path("detections_log.csv")

# pytesseract path for mac (uncomment if needed)
# pytesseract.pytesseract.tesseract_cmd = "/opt/homebrew/bin/tesseract"

# -------------------------------
# Normalization and corrections
# -------------------------------
def normalize_plate(s: str) -> str:
    """Uppercase, remove non-alnum, and apply simple OCR corrections."""
    if not s:
        return s
    s = ''.join(ch for ch in s.upper() if ch.isalnum())
    fix_map = {
        'O': '0', 'Q': '0',
        'I': '1', 'L': '1',
        'Z': '2',
        'S': '5',
        'B': '8'
    }
    return ''.join(fix_map.get(ch, ch) for ch in s)

# -------------------------------
# Database query + fuzzy match
# -------------------------------
def get_owner_by_plate(plate: str, db_path=DB_PATH):
    plate_norm = normalize_plate(plate)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    # select totalfine as well
    cur.execute("SELECT owner_name, year_of_registration, notes, plate, totalfine FROM owners")
    rows = cur.fetchall()
    conn.close()

    # exact match
    for r in rows:
        if r[3] == plate_norm:
            return {"plate": plate_norm, "owner_name": r[0], "year": r[1], "notes": r[2], "totalfine": r[4]}

    # fuzzy match
    db_plates = [r[3] for r in rows]
    if not db_plates:
        return None
    match = process.extractOne(plate_norm, db_plates, scorer=fuzz.ratio)
    if match:
        matched_plate, score, idx = match
        if score >= 70:
            r = rows[idx]
            return {"plate": r[3], "owner_name": r[0], "year": r[1], "notes": r[2], "totalfine": r[4], "score": score}
    return None

# -------------------------------
# Logging
# -------------------------------
def log_detection(plate_text: str, found: bool, owner_info: dict = None, log_path=LOG_PATH):
    header = ["timestamp", "plate_text", "found_in_db", "owner_name", "year", "notes", "totalfine"]
    ts = datetime.datetime.now().isoformat()
    row = [ts, plate_text, str(found)]
    if owner_info:
        row += [owner_info.get("owner_name"), owner_info.get("year"), owner_info.get("notes"), owner_info.get("totalfine")]
    else:
        row += ["", "", "", ""]
    write_header = not log_path.exists()
    with open(log_path, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(header)
        writer.writerow(row)

# -------------------------------
# Plate detection helpers
# -------------------------------
def find_plate_contour(image):
    gray, edged = preprocess_for_contours(image)
    cnts, _ = cv2.findContours(edged.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    cnts = sort_contour_area(cnts)[:80]
    plate_cnt = None
    for c in cnts:
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4:
            (x, y, w, h) = cv2.boundingRect(approx)
            aspect_ratio = w / float(h) if h != 0 else 0
            if 2 < aspect_ratio < 6:
                plate_cnt = approx
                break
    return plate_cnt, gray

def crop_plate(image, plate_cnt):
    x, y, w, h = cv2.boundingRect(plate_cnt)
    plate = image[y:y+h, x:x+w]
    return plate, (x, y, w, h)

def ocr_plate_image(plate_image):
    plate_gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY)
    plate_gray = cv2.resize(plate_gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    _, plate_thresh = cv2.threshold(plate_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    config = "-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 --psm 7"
    text = pytesseract.image_to_string(plate_thresh, config=config)
    text = ''.join(ch for ch in text if ch.isalnum())
    return text, plate_thresh

# -------------------------------
# MAIN: process static image
# -------------------------------
def process_image_file(path):
    image = cv2.imread(path)
    if image is None:
        print("Failed to read image:", path)
        return

    image = resize(image, width=900)
    plate_cnt, gray = find_plate_contour(image)
    if plate_cnt is None:
        print("No plate found.")
        log_detection("", False, None)
        return

    plate_img, (x, y, w, h) = crop_plate(image, plate_cnt)
    text, _ = ocr_plate_image(plate_img)
    ocr_plate = text if text else "NO OCR"

    # Try DB lookup
    owner_info = get_owner_by_plate(ocr_plate) if text else None
    found = owner_info is not None
    matched_plate = owner_info["plate"] if found else ocr_plate

    cv2.drawContours(image, [plate_cnt], -1, (0, 255, 0), 2)

    # Prepare overlay text
    info_lines = [f"{matched_plate}"]
    if found:
        owner_line = f"{owner_info['owner_name']} ({owner_info['year']})"
        if owner_info.get("score") is not None:
            owner_line += f" [match {owner_info['score']}]"
        info_lines.append(owner_line)
        if owner_info.get("totalfine") is not None:
            info_lines.append(f"Total fine: {owner_info.get('totalfine')}")
        if ocr_plate != matched_plate:
            info_lines.append(f"OCR: {ocr_plate}")
    else:
        info_lines.append("Owner: NOT FOUND")
        if ocr_plate != "NO OCR":
            info_lines.append(f"OCR: {ocr_plate}")

    y0 = y - 10 if y - 10 > 20 else y + h + 25
    for i, line in enumerate(info_lines):
        cv2.putText(image, line, (x, y0 + i*30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

    # --- TERMINAL OUTPUT ---
    print("\n===============================")
    print(f"License Plate (OCR): {ocr_plate}")
    print(f"License Plate (matched): {matched_plate}")
    if found:
        print(f"Owner Found: {owner_info.get('owner_name')}")
        print(f"Year of Registration: {owner_info.get('year')}")
        print(f"Notes: {owner_info.get('notes')}")
        if owner_info.get("totalfine") is not None:
            print(f"Total fine: {owner_info.get('totalfine')}")
        if owner_info.get("score") is not None:
            print(f"Fuzzy match score: {owner_info.get('score')}")
    else:
        print("Owner not found in database.")
    print("===============================\n")

    # Display and log
    cv2.imshow("Result", image)
    cv2.imshow("Plate crop", plate_img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    log_detection(matched_plate, found, owner_info)

# -------------------------------
# Webcam
# -------------------------------
def run_on_webcam():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Cannot open webcam. Check camera permissions.")
        return
    print("Press 'q' to quit.")
    last_plate = None
    last_time = datetime.datetime.min

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = resize(frame, width=900)
        plate_cnt, _ = find_plate_contour(frame)
        display = frame.copy()

        if plate_cnt is not None:
            plate_img, (x, y, w, h) = crop_plate(frame, plate_cnt)
            text, _ = ocr_plate_image(plate_img)
            owner_info = get_owner_by_plate(text) if text else None
            found = owner_info is not None

            info_lines = [text if text else "NO OCR"]
            if found:
                owner_line = f"{owner_info['owner_name']} ({owner_info['year']})"
                if owner_info.get("score") is not None:
                    owner_line += f" [match {owner_info['score']}]"
                info_lines.append(owner_line)
                if owner_info.get("totalfine") is not None:
                    info_lines.append(f"Total fine: {owner_info.get('totalfine')}")
            else:
                info_lines.append("Owner: NOT FOUND")

            cv2.drawContours(display, [plate_cnt], -1, (0, 255, 0), 2)
            y0 = y - 10 if y - 10 > 20 else y + h + 25
            for i, line in enumerate(info_lines):
                cv2.putText(display, line, (x, y0 + i*30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

            now = datetime.datetime.now()
            if text and (text != last_plate or (now - last_time).total_seconds() > 5):
                log_detection(text, found, owner_info)
                print("\n[WEBcam DETECTION]")
                print(f"License Plate (OCR): {text}")
                if found:
                    print(f"Owner: {owner_info.get('owner_name')} ({owner_info.get('year')})")
                    if owner_info.get("totalfine") is not None:
                        print(f"Total fine: {owner_info.get('totalfine')}")
                else:
                    print("Owner not found in database.")
                print("-------------------------------\n")

                last_plate = text
                last_time = now

        cv2.imshow("Live - License Plate Detection", display)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

# -------------------------------
# CLI entry point
# -------------------------------
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", help="Path to image (overrides webcam)")
    parser.add_argument("--webcam", action="store_true", help="Run webcam demo")
    args = parser.parse_args()

    if args.image:
        process_image_file(args.image)
    elif args.webcam:
        run_on_webcam()
    else:
        process_image_file("demo_images/car1.jpg")
