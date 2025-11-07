<<<<<<< HEAD
# 🚗 License Plate Detection — AI & Expert Systems Mini Project

## 🧠 Project Overview
This mini project detects **vehicle license plates** from images or webcam video using **Python, OpenCV, and Tesseract OCR**.  
It extracts the plate text, matches it with a small **SQLite database** of registered owners, and displays the corresponding owner details on the image and in the terminal.

---

## ⚙️ Technologies Used
- **Python 3.13**
- **OpenCV** – for image preprocessing and contour detection  
- **Tesseract OCR** – for character recognition from the number plate  
- **SQLite3** – to store and retrieve owner details  
- **RapidFuzz** – for fuzzy string matching between OCR text and stored plate numbers  
- **Imutils** – for image resizing and preprocessing utilities  

---

## 📁 Folder Structure
aies_miniproject/
│
├── createdb.py # Creates and fills the SQLite database
├── detect_plate.py # Main detection + OCR + matching logic
├── utils.py # Helper functions for preprocessing
├── plates.db # Local database storing demo vehicle info
├── detections_log.csv # Automatically logs all detections
│
├── demo_images/
│ └── car1.jpg # Sample test image
│
├── best_crop.png # Cropped license plate (debug proof)
├── debug_contours.png # Shows contour detection result
├── pad_crop_upscaled.png # Upscaled image used for OCR clarity
│
└── venv/ # Virtual environment (for demo run)

yaml
Copy code

---

## 🔧 Setup & Installation (macOS)
1. **Activate virtual environment**
   ```bash
   source venv/bin/activate
Install dependencies

bash
Copy code
pip install --upgrade pip
pip install opencv-python numpy pytesseract imutils rapidfuzz
Check Tesseract installation

bash
Copy code
tesseract --version
If not found, install via Homebrew:

bash
Copy code
brew install tesseract
💾 Database Setup
Initialize the sample database (only once):

bash
Copy code
python create_db.py
This creates plates.db containing:

Plate No.	Owner Name	Year	Notes
RJ14CV0002	John Doe	2018	Demo car
MH12CD5678	Jane Smith	2020	Demo vehicle

🚀 How to Run
▶️ 1. Test on Image
bash
Copy code
python detect_plate.py --image demo_images/car1.jpg
Expected output:

yaml
Copy code
===============================
License Plate (OCR): RJ140V0002
License Plate (matched): RJ14CV0002
Owner Found: John Doe
Year of Registration: 2018
Notes: Demo car
Fuzzy match score: 90.0
===============================
The detected plate and owner info appear:

✅ On the image (green text overlay)

✅ In the terminal

✅ Logged into detections_log.csv

📷 2. Test Live via Webcam
bash
Copy code
python detect_plate.py --webcam
Press q to quit the webcam.

Make sure camera permission is enabled for VS Code or Terminal.

🧩 Output Example
Image Output:

Green rectangle around license plate

Text overlay showing:

java
Copy code
RJ14CV0002
John Doe (2018)
Terminal Output:

yaml
Copy code
License Plate (OCR): RJ140V0002
License Plate (matched): RJ14CV0002
Owner Found: John Doe
Year of Registration: 2018
Notes: Demo car
📓 Logs
All detections are stored in detections_log.csv:

sql
Copy code
timestamp,plate_text,found_in_db,owner_name,year,notes
2025-10-11T16:15:30,RJ14CV0002,True,John Doe,2018,Demo car
🧠 Future Improvements
Integrate deep learning for more accurate plate localization

Build a front-end dashboard for displaying detection logs

Add voice alerts when an unregistered plate is detected
=======
# AIES_Project
>>>>>>> origin/main
