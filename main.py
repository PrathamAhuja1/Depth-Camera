import cv2
import threading
import time
import numpy as np

CAM_CONFIG = [
    # Front Cameras (Stereo)
    {"id": 2, "name": "Front_Left",  "w": 1280, "h": 720}, 
    {"id": 4, "name": "Front_Right", "w": 1280, "h": 720},
    
    # Bottom Camera
    {"id": 6, "name": "Bottom_Cam",  "w": 1280, "h": 720},
    
    # Back Camera
    {"id": 8, "name": "Back_Cam",    "w": 1280, "h": 720},
]

# Note: If ID 8 doesn't exist for you, change it to 0.

FPS_TARGET = 30

class CameraThread:
    def __init__(self, config):
        self.id = config["id"]
        self.name = config["name"]
        self.target_w = config["w"]
        self.target_h = config["h"]
        self.frame = None
        self.working = False
        self.stopped = False
        self.lock = threading.Lock()

    def start(self):
        threading.Thread(target=self.run, daemon=True).start()
        return self

    def run(self):
        while not self.stopped:
            cap = cv2.VideoCapture(self.id)
            
            cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
            
            # 2. Dimensions & Speed
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.target_w)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.target_h)
            cap.set(cv2.CAP_PROP_FPS, FPS_TARGET)
            
            # 3. Buffer Size 1: Always grab the freshest frame (No Lag)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

            if cap.isOpened():
                self.working = True
                print(f"✅ {self.name} (ID {self.id}) LIVE @ 720p 30FPS")
                
                while not self.stopped:
                    ret, frame = cap.read()
                    if not ret:
                        print(f"⚠️ {self.name} signal lost. Reconnecting...")
                        break
                    
                    with self.lock:
                        self.frame = frame
                
                self.working = False
                cap.release()
            else:
                pass
            
            if not self.stopped:
                time.sleep(1.0)

    def get_frame(self):
        with self.lock:
            if self.frame is not None:
                return self.frame
            else:
                # Return Black Placeholder
                img = np.zeros((720, 1280, 3), dtype=np.uint8)
                cv2.putText(img, "NO SIGNAL", (400, 360), 
                           cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 3)
                return img

    def stop(self):
        self.stopped = True

def main():
    
    cameras = []
    for cfg in CAM_CONFIG:
        cam = CameraThread(cfg).start()
        cameras.append(cam)
        time.sleep(0.5) 
    
    print("--- SYSTEM LIVE ---")

    try:
        while True:
            imgs_disp = []
            
            for cam in cameras:
                img = cam.get_frame()
                disp_frame = cv2.resize(img, (640, 360))
                
                # Label
                color = (0, 255, 0) if cam.working else (0, 0, 255)
                cv2.putText(disp_frame, f"{cam.name} (ID {cam.id})", (20, 40), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                
                imgs_disp.append(disp_frame)

            # Grid: 2x2
            top_row = np.hstack((imgs_disp[0], imgs_disp[1]))
            bot_row = np.hstack((imgs_disp[2], imgs_disp[3]))
            grid = np.vstack((top_row, bot_row))

            cv2.imshow("AUV Quad View", grid)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        pass
    finally:
        print("Stopping streams...")
        for cam in cameras:
            cam.stop()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()