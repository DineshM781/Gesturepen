
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import math
import time

# Standard Hand Connections
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (0, 17), (17, 18), (18, 19), (19, 20)
]

class HandTracker:
    def __init__(self, model_path="hand_landmarker.task", num_hands=1, detection_con=0.5):
        # Create an options object
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=num_hands,
            min_hand_detection_confidence=detection_con,
            min_hand_presence_confidence=detection_con,
            min_tracking_confidence=0.5
        )
        # Create Landmarker
        self.landmarker = vision.HandLandmarker.create_from_options(options)
        self.results = None

    def find_hands(self, img, timestamp_ms, draw=True):
        """
        Processes the image to find hands.
        img: OpenCV BGR image
        timestamp_ms: monotonically increasing timestamp
        """
        # Convert to MP Image (RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        
        # Detect
        self.results = self.landmarker.detect_for_video(mp_image, timestamp_ms)

        # Draw
        if draw and self.results.hand_landmarks:
            for hand_landmarks in self.results.hand_landmarks:
                self.draw_landmarks_manually(img, hand_landmarks)
        
        return img

    def draw_landmarks_manually(self, img, landmarks):
        """
        Draws landmarks and connections manually using OpenCV.
        landmarks: List of NormalizedLandmark
        """
        h, w, c = img.shape
        # Convert normalized to pixel coordinates
        px_landmarks = []
        for lm in landmarks:
            px_landmarks.append((int(lm.x * w), int(lm.y * h)))

        # Draw Connections
        for p1_idx, p2_idx in HAND_CONNECTIONS:
            if p1_idx < len(px_landmarks) and p2_idx < len(px_landmarks):
                cv2.line(img, px_landmarks[p1_idx], px_landmarks[p2_idx], (255, 255, 255), 2)
        
        # Draw Points
        for x, y in px_landmarks:
            cv2.circle(img, (x, y), 4, (0, 0, 255), cv2.FILLED)

    def find_position(self, img, hand_no=0, draw=True):
        """
        Returns a list of landmarks [id, x, y] for the specified hand.
        """
        lm_list = []
        if self.results and self.results.hand_landmarks:
            if hand_no < len(self.results.hand_landmarks):
                my_hand = self.results.hand_landmarks[hand_no]
                h, w, c = img.shape
                for id, lm in enumerate(my_hand):
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    lm_list.append([id, cx, cy])
                    if draw and id in [4, 8]: # Thumb, Index
                         cv2.circle(img, (cx, cy), 8, (255, 0, 255), cv2.FILLED)
        
        return lm_list

    def get_distance(self, p1, p2, img=None):
        length = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        if img is not None:
             pass 
        return length, [p1[0], p1[1], p2[0], p2[1], (p1[0]+p2[0])//2, (p1[1]+p2[1])//2]
