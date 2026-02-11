
import cv2
import time
import numpy as np
import math

from config import *
from hand_tracker import HandTracker
from canvas import Canvas
from ui_manager import UIManager

def main():
    # 1. Setup Camera
    cap = cv2.VideoCapture(0)
    cap.set(3, CAM_WIDTH)
    cap.set(4, CAM_HEIGHT)
    
    # Read one frame to get actual size
    success, img = cap.read()
    if not success:
        print("Error: Camera not found.")
        return

    h, w, c = img.shape
    
    # 2. Initialize Modules
    # Pass model path if needed, default is "hand_landmarker.task"
    tracker = HandTracker(detection_con=0.5) 
    canvas = Canvas(w, h)
    ui_manager = UIManager(w, h, PALETTE_COLORS)
    
    # State
    draw_color = RED 
    brush_thickness = DRAW_THICKNESS
    p_time = 0
    
    cloc_x, cloc_y = 0, 0
    ploc_x, ploc_y = 0, 0
    smoothening = SMOOTHING_FACTOR

    print("GesturePen YOLO Started (Tasks API)")
    print("Press 'q' to exit")

    start_time = time.time() * 1000

    while True:
        # A. Capture Frame
        success, img = cap.read()
        if not success:
            break
            
        img = cv2.flip(img, 1)
        
        # Calculate timestamp for Tasks API
        # Monotonically increasing.
        frame_timestamp_ms = int(time.time() * 1000)
        
        # B. Hand Tracking
        img = tracker.find_hands(img, frame_timestamp_ms, draw=True)
        lm_list = tracker.find_position(img, draw=False)
        
        if len(lm_list) != 0:
            x1, y1 = lm_list[4][1], lm_list[4][2] # Thumb
            x2, y2 = lm_list[8][1], lm_list[8][2] # Index
            
            # Smoothing
            if ploc_x == 0 and ploc_y == 0:
                ploc_x, ploc_y = x2, y2
            
            cloc_x = int(ploc_x + (x2 - ploc_x) / smoothening)
            cloc_y = int(ploc_y + (y2 - ploc_y) / smoothening)
            ploc_x, ploc_y = cloc_x, cloc_y
            
            curr_x, curr_y = cloc_x, cloc_y

            length, info = tracker.get_distance((x1, y1), (x2, y2))
            is_pinched = length < PINCH_THRESHOLD
            
            # C. UI Interaction
            ui_manager.update_hover(curr_x, curr_y)
            
            interaction = "NONE"
            if is_pinched:
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                cv2.circle(img, (cx, cy), 10, GREEN, cv2.FILLED)
                
                action, value = ui_manager.check_interaction(curr_x, curr_y)
                
                if action == "EXPAND":
                    ui_manager.state = "EXPANDED"
                    canvas.reset_prev_point() 
                elif action == "COLLAPSE":
                    ui_manager.state = "COLLAPSED"
                    canvas.reset_prev_point()
                elif action == "COLOR":
                    draw_color = value
                    canvas.reset_prev_point() 
                elif action == "CLEAR":
                    canvas.clear()
                    canvas.reset_prev_point()
                
                interaction = action
            
            # D. Drawing Logic
            if ui_manager.state == "COLLAPSED":
                if is_pinched and interaction == "NONE":
                    canvas.draw_line((curr_x, curr_y), (curr_x, curr_y), draw_color, brush_thickness)
                else:
                    canvas.reset_prev_point()
            else:
                canvas.reset_prev_point()

        else:
            canvas.reset_prev_point()
            ploc_x, ploc_y = 0, 0

        # E. Merge
        img = canvas.merge(img)
        img = ui_manager.draw(img)
        
        # FPS
        c_time = time.time()
        fps = 1 / (c_time - p_time) if (c_time - p_time) > 0 else 0
        p_time = c_time
        cv2.putText(img, f'FPS: {int(fps)}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (100, 255, 0), 2)
        
        cv2.imshow("GesturePen YOLO", img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
