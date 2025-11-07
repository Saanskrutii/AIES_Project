# utils.py
import cv2
import imutils
import numpy as np

def resize(image, width=600):
    """Resize while keeping aspect ratio using imutils."""
    return imutils.resize(image, width=width)

def preprocess_for_contours(image):
    """
    Convert to grayscale, denoise and run Canny to find strong edges.
    Returns (gray, edged).
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.bilateralFilter(gray, 11, 17, 17)  # reduce noise, preserve edges
    edged = cv2.Canny(gray, 30, 200)
    return gray, edged

def sort_contour_area(cnts):
    """Sort contours by contourArea (largest first)."""
    return sorted(cnts, key=cv2.contourArea, reverse=True)
