import cv2
import numpy as np
import time

# Initialize webcam
cap = cv2.VideoCapture(0)

pTime = 0
cTime = 0

print("Hand Tracking Application (OpenCV-based)")
print("Press 'q' to quit")

while True:
    success, img = cap.read()
    
    if not success:
        break
    
    h, w, c = img.shape
    
    # Hand detection using color-based segmentation
    # Convert to HSV for better skin color detection
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    # Define range for skin color in HSV (more permissive range)
    lower_skin = np.array([0, 10, 60], dtype=np.uint8)
    upper_skin = np.array([20, 255, 255], dtype=np.uint8)
    
    # Create mask for skin color
    mask = cv2.inRange(hsv, lower_skin, upper_skin)
    
    # Apply morphological operations to improve the mask
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    
    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    
    if contours:
        # Get the largest contour (assumed to be the hand)
        largest_contour = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest_contour)
        
        if area > 1000:  # Filter small contours
            # Draw the contour
            cv2.drawContours(img, [largest_contour], 0, (0, 255, 0), 2)
            
            # Get convex hull
            hull = cv2.convexHull(largest_contour)
            cv2.drawContours(img, [hull], 0, (255, 0, 0), 2)
            
            # Approximate contour to get corners (fingers)
            epsilon = 0.02 * cv2.arcLength(largest_contour, True)
            approx = cv2.approxPolyDP(largest_contour, epsilon, True)
            
            # Draw points on fingers/corners
            for point in approx:
                x, y = point[0]
                cv2.circle(img, (x, y), 5, (0, 0, 255), -1)
                print(f"Finger detected at: ({x}, {y})")
            
            # Get bounding rectangle
            x, y, w_rect, h_rect = cv2.boundingRect(largest_contour)
            cv2.rectangle(img, (x, y), (x + w_rect, y + h_rect), (255, 0, 255), 2)
            
            # Mark the centroid (wrist/palm center)
            M = cv2.moments(largest_contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                cv2.circle(img, (cx, cy), 10, (255, 0, 255), cv2.FILLED)
                print(f"Palm center: ({cx}, {cy})")
    
    # Calculate and display FPS
    cTime = time.time()
    fps = 1 / (cTime - pTime) if (cTime - pTime) > 0 else 0
    pTime = cTime
    
    cv2.putText(img, f"FPS: {int(fps)}", (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)
    
    # Display the frame
    cv2.imshow("Hand Tracking", img)
    
    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    
# Release the webcam and close the window
cap.release()
cv2.destroyAllWindows()