
import cv2
import math
import numpy as np

class UIManager:
    def __init__(self, width, height, colors):
        self.width = width
        self.height = height
        self.colors = colors
        
        # State
        self.state = "COLLAPSED" # "COLLAPSED" or "EXPANDED"
        self.hover_element = None # Track what is being hovered
        
        # Ball Config
        self.ball_pos = (int(width / 2), 50) # Top center
        self.ball_radius = 35
        self.ball_color = (200, 200, 200)
        self.ball_hover_color = (230, 230, 250)
        
        # Palette Config
        self.palette_height = 80
        self.palette_margin = 15
        self.color_radius = 30
        
        # Calculate Palette Layout
        # N colors + 1 clear button
        num_items = len(self.colors) + 1
        self.palette_width = num_items * (2 * self.color_radius + self.palette_margin) + self.palette_margin
        self.palette_x = int((self.width - self.palette_width) / 2)
        self.palette_y = 10
        self.palette_rect = (self.palette_x, self.palette_y, self.palette_width, self.palette_height)

        # Precompute positions for hit testing
        self.ui_elements = []
        
        current_x = self.palette_x + self.palette_margin + self.color_radius
        base_y = self.palette_y + self.palette_height // 2
        
        # Color Buttons
        for i, color_data in enumerate(self.colors):
            self.ui_elements.append({
                "type": "COLOR",
                "center": (current_x, base_y),
                "radius": self.color_radius,
                "color": color_data["color"],
                "name": color_data["name"]
            })
            current_x += (2 * self.color_radius + self.palette_margin)
            
        # Clear Button
        self.ui_elements.append({
            "type": "CLEAR",
            "center": (current_x, base_y),
            "radius": self.color_radius,
            "color": (255, 255, 255),
            "name": "Clear"
        })

    def update_hover(self, x, y):
        """
        Updates the hover state based on finger position.
        """
        self.hover_element = None
        
        if self.state == "COLLAPSED":
            bx, by = self.ball_pos
            if math.hypot(x - bx, y - by) < self.ball_radius:
                self.hover_element = "BALL"
                
        elif self.state == "EXPANDED":
            for elem in self.ui_elements:
                cx, cy = elem["center"]
                if math.hypot(x - cx, y - cy) < elem["radius"]:
                    self.hover_element = elem # Store reference to the element dict
                    break

    def draw(self, img):
        overlay = img.copy()
        alpha = 0.7 

        if self.state == "COLLAPSED":
            color = self.ball_hover_color if self.hover_element == "BALL" else self.ball_color
            
            # Draw Floating Ball
            cv2.circle(overlay, self.ball_pos, self.ball_radius, color, cv2.FILLED)
            cv2.circle(overlay, self.ball_pos, self.ball_radius, (255, 255, 255), 3) 
            # Icon
            cv2.line(overlay, (self.ball_pos[0]-15, self.ball_pos[1]), (self.ball_pos[0]+15, self.ball_pos[1]), (50, 50, 50), 3)
            cv2.line(overlay, (self.ball_pos[0], self.ball_pos[1]-15), (self.ball_pos[0], self.ball_pos[1]+15), (50, 50, 50), 3)

        elif self.state == "EXPANDED":
            # Draw Palette Background
            x, y, w, h = self.palette_rect
            cv2.rectangle(overlay, (x, y), (x + w, y + h), (245, 245, 245), cv2.FILLED)
            cv2.rectangle(overlay, (x, y), (x + w, y + h), (200, 200, 200), 2)

            for elem in self.ui_elements:
                cx, cy = elem["center"]
                radius = elem["radius"]
                
                # Check if this element is hovered
                is_hovered = (self.hover_element == elem)
                
                if is_hovered:
                    radius += 5 # Pop effect
                    
                if elem["type"] == "COLOR":
                    # Draw Color Circle
                    cv2.circle(overlay, (cx, cy), radius, elem["color"], cv2.FILLED)
                    cv2.circle(overlay, (cx, cy), radius, (200, 200, 200), 2)
                
                elif elem["type"] == "CLEAR":
                    # Draw Clear Button
                    cv2.circle(overlay, (cx, cy), radius, (255, 255, 255), cv2.FILLED)
                    cv2.circle(overlay, (cx, cy), radius, (50, 50, 50), 2)
                    # X icon
                    cv2.line(overlay, (cx-10, cy-10), (cx+10, cy+10), (0, 0, 255), 2)
                    cv2.line(overlay, (cx-10, cy+10), (cx+10, cy-10), (0, 0, 255), 2)
                    if is_hovered:
                        cv2.putText(overlay, "Clear", (cx-20, cy+45), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0,0,0), 1)

        cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0, img)
        return img

    def check_interaction(self, x, y):
        """
        Returns: action, value
        """
        if self.state == "COLLAPSED":
            if self.hover_element == "BALL":
                return "EXPAND", None
        
        elif self.state == "EXPANDED":
            if self.hover_element:
                elem = self.hover_element
                if elem["type"] == "COLOR":
                    return "COLOR", elem["color"]
                elif elem["type"] == "CLEAR":
                    return "CLEAR", None
            
            # Check interaction outside
            px, py, pw, ph = self.palette_rect
            # If click is NOT inside rect, it's a collapse interaction
            if not (px < x < px + pw and py < y < py + ph):
                return "COLLAPSE", None

        return "NONE", None
