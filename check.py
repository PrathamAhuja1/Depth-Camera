import cv2

# Potential IDs based on your 'ls' output
# We check the EVEN numbers first, as they are usually the video streams
POTENTIAL_IDS = [ 2, 4, 6, 8]

print("--- CHECKING CAMERAS ---")

for cam_id in POTENTIAL_IDS:
    cap = cv2.VideoCapture(cam_id)
    # Force MJPEG to ensure it opens even if bandwidth is tight
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
    
    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            print(f"✅ ID {cam_id} is ACTIVE.")
            # Add text to identifying the camera
            cv2.putText(frame, f"ID: {cam_id}", (50, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.imshow(f"Camera ID {cam_id}", frame)
            cv2.waitKey(2000) # Show for 2 seconds then close
            cv2.destroyAllWindows()
        else:
            print(f"⚠️ ID {cam_id} opened but returned no frame.")
    else:
        print(f"❌ ID {cam_id} failed to open.")
    cap.release()

print("--- CHECK COMPLETE ---")