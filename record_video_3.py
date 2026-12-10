import cv2
import os
import time
from datetime import datetime
from picamera2 import Picamera2

# Camera settings
WIDTH = 640
HEIGHT = 480
FPS = 5

# Record duration per file (120 = 2 mins, 3600 = 1 hour)
RECORD_SECONDS = 120

# Video storage directory
SAVE_DIR = "/home/dairylab/recordings"
os.makedirs(SAVE_DIR, exist_ok=True)

# Initialize Picamera2 (handles unicam + bcm2835-isp automatically)
picam2 = Picamera2()
config = picam2.create_video_configuration(
    main={"size": (WIDTH, HEIGHT), "format": "RGB888"},
    controls={"FrameRate": FPS}
)
picam2.configure(config)
picam2.start()

# Allow auto-exposure and white balance to settle
time.sleep(2)
print("Raspberry Pi CSI Camera started.")
print("Starting continuous MP4 recording...")

try:
    while True:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = os.path.join(SAVE_DIR, f"video_{timestamp}.mp4")

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(filename, fourcc, FPS, (WIDTH, HEIGHT))

        if not out.isOpened():
            print("ERROR: Cannot create MP4 file.")
            break

        print(f"Recording: {filename}")
        start_time = time.time()
        frame_interval = 1.0 / FPS

        try:
            while time.time() - start_time < RECORD_SECONDS:
                loop_start = time.time()

                # Grab frame directly from libcamera pipeline
                frame = picam2.capture_array()
                out.write(frame)

                # Maintain exact 5 FPS pacing
                elapsed = time.time() - loop_start
                sleep_time = frame_interval - elapsed
                if sleep_time > 0:
                    time.sleep(sleep_time)

        finally:
            out.release()

        print(f"Saved: {filename}")

except KeyboardInterrupt:
    print("\nRecording stopped by user.")

finally:
    picam2.stop()
    print("Camera released.")
