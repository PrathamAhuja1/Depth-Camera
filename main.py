import os
import cv2
import time

# Fix for Linux/Wayland display crash
os.environ["QT_QPA_PLATFORM"] = "xcb"

def run_high_fps_setup():
    # --- CONFIGURATION ---
    # Check 'ls /dev/video*' in terminal if these IDs fail
    cameras = [
        {"name": "Front Left",   "id": 2}, 
        {"name": "Front Right",  "id": 4},
        {"name": "Bottom Cam",   "id": 6},
        {"name": "Rear Cam",     "id": 8}
    ]

    caps = []
    
    print("--- STARTING 480p @ 45 FPS MODE ---")
    print("Requesting 45 FPS. Cameras will snap to their nearest supported speed (30 or 60).")

    for cam in cameras:
        print(f"Opening {cam['name']} (ID {cam['id']})...")
        cap = cv2.VideoCapture(cam['id'])
        
        # --- 1. COMPRESSION (Crucial for 4 cameras) ---
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))

        # --- 2. SET STANDARD RESOLUTION (640x480) ---
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # --- 3. REQUEST HIGHER FPS (45) ---
        # Logitech will likely stay at 30. Sony might hit 45 or 60.
        cap.set(cv2.CAP_PROP_FPS, 45)

        # --- 4. LOCK FOCUS ---
        cap.set(cv2.CAP_PROP_AUTOFOCUS, 0) 
        cap.set(cv2.CAP_PROP_FOCUS, 0) # 0 = Infinity

        # Check connection
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                # Check what the camera ACTUALLY gave us
                actual_fps = cap.get(cv2.CAP_PROP_FPS)
                print(f"✅ Success: {cam['name']} running at {int(actual_fps)} FPS.")
                caps.append({"cap": cap, "name": cam['name']})
            else:
                print(f"⚠️  Warning: {cam['name']} opened but returned no frame.")
        else:
            print(f"❌ Error: Could not detect {cam['name']} at ID {cam['id']}")

        # Warmup delay
        time.sleep(0.5)

    if not caps:
        print("No cameras working.")
        return

    print(f"\n{len(caps)} cameras active. Press 'q' to quit.")

    while True:
        for cam_data in caps:
            try:
                ret, frame = cam_data['cap'].read()
                if ret:
                    cv2.imshow(cam_data['name'], frame)
            except Exception:
                pass

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    for cam_data in caps:
        cam_data['cap'].release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_high_fps_setup()