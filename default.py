import os
# Fix 1: Solves the "Could not find Qt platform plugin 'wayland'" error
os.environ["QT_QPA_PLATFORM"] = "xcb"

import cv2


camera_index = 2  
cap = cv2.VideoCapture(camera_index)

# Fix 3: Force MJPG video format. 
# Many USB cameras will HANG if you don't explicitly set this.
cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    print(f"Error: Could not open camera {camera_index}")
    exit()

print(f"Success! Camera {camera_index} is open. Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    
    if not ret:
        print("Error: Camera is connected but sending empty frames!")
        break
        
    cv2.imshow('Camera Feed', frame)
    
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()