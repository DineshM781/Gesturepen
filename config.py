
import cv2
import numpy as np

# --- COLORS (BGR for OpenCV) ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (0, 0, 255)
GREEN = (0, 255, 0)
BLUE = (255, 0, 0)
YELLOW = (0, 255, 255)
PURPLE = (255, 0, 255)
CYAN = (255, 255, 0)
GRAY = (50, 50, 50)

# Palette Colors (Display Order)
PALETTE_COLORS = [
    {"name": "Red", "color": RED},
    {"name": "Green", "color": GREEN},
    {"name": "Blue", "color": BLUE},
    {"name": "Yellow", "color": YELLOW},
    {"name": "Purple", "color": PURPLE},
    {"name": "Black", "color": BLACK}, # Acts as Eraser if we want, but we have a dedicated Clear
]

# --- UI CONSTANTS ---
UI_BALL_RADIUS = 35
UI_BALL_COLOR = (200, 200, 200) # Light Gray
UI_BALL_HOVER_COLOR = (220, 220, 255)
UI_ICON_COLOR = (50, 50, 50)

PALETTE_HEIGHT = 80
PALETTE_MARGIN = 20
COLOR_BTN_RADIUS = 30
CLEAR_BTN_WIDTH = 80
CLEAR_BTN_HEIGHT = 60

# --- INTERACTION CONSTANTS ---
PINCH_THRESHOLD = 30  # Pixel distance between Thumb and Index tip
DRAW_THICKNESS = 5
ERASER_THICKNESS = 40
SMOOTHING_FACTOR = 5 # Used for exponential moving average or similar

# --- CAMERA ---
CAM_WIDTH = 1280
CAM_HEIGHT = 720
