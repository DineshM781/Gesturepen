
import cv2
import numpy as np

class Canvas:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.img_canvas = np.zeros((self.height, self.width, 3), np.uint8)
        self.xp, self.yp = 0, 0

    def draw_line(self, p1, p2, color, thickness):
        """
        Draws a line on the canvas.
        p1, p2: (x, y) tuples
        """
        if self.xp == 0 and self.yp == 0:
            self.xp, self.yp = p1
        
        cv2.line(self.img_canvas, (self.xp, self.yp), p2, color, thickness)
        self.xp, self.yp = p2

    def reset_prev_point(self):
        self.xp, self.yp = 0, 0

    def clear(self):
        self.img_canvas = np.zeros((self.height, self.width, 3), np.uint8)

    def merge(self, img):
        img_gray = cv2.cvtColor(self.img_canvas, cv2.COLOR_BGR2GRAY)
        _, img_inv = cv2.threshold(img_gray, 50, 255, cv2.THRESH_BINARY_INV)
        img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR)
        
        # Ensure img is same size (cam resolution might differ slightly if not forced)
        # Assuming img matches canvas size for now.
        
        img = cv2.bitwise_and(img, img_inv)
        img = cv2.bitwise_or(img, self.img_canvas)
        return img
