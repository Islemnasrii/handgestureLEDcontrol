import queue
import threading

import cv2
import mediapipe as mp
import requests
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


ESP32_IP = "http://192.168.X.X"   
MODEL_PATH = "hand_landmarker.task"
CAMERA_INDEXES = [0, 1, 2]        


FINGERS = {
    "thumb":  (4, 3),    
    "index":  (8, 6),    
    "middle": (12, 10),
    "ring":   (16, 14),
    "pinky":  (20, 18),
}

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17),
]

cmd_queue = queue.Queue()
last_sent = {}          
#last_response = ""    


def sender_worker():
    global last_response
    while True:
        finger, on = cmd_queue.get()
        if finger is None:
            break
        url = f"{ESP32_IP}/led/{finger}/{'on' if on else 'off'}"
        try:
            r = requests.get(url, timeout=1.0)
            last_response = r.text.strip()
            print(f"{url} -> {r.status_code} {last_response}")
        except Exception as e:
            last_response = "ESP32 unreachable"
            print(f"Failed: {url} ({e})")


def update_leds(finger_status):
    """Send a command only when a finger's state changes."""
    for finger, on in finger_status.items():
        if last_sent.get(finger) != on:
            last_sent[finger] = on
            cmd_queue.put((finger, on))


def get_finger_status(hand_landmarks, handedness_label):
    status = {}
    for name, (tip, joint) in FINGERS.items():
        if name == "thumb":
            
            def dist(a, b):
                return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5
            pinky_base = hand_landmarks[17]
            d_tip = dist(hand_landmarks[tip], pinky_base)
            d_ip = dist(hand_landmarks[joint], pinky_base)
            status[name] = d_tip > d_ip * 1.1  
        else:
            status[name] = hand_landmarks[tip].y < hand_landmarks[joint].y
    return status


def draw_landmarks(frame, hand_landmarks):
    h, w, _ = frame.shape
    for a, b in HAND_CONNECTIONS:
        p1, p2 = hand_landmarks[a], hand_landmarks[b]
        cv2.line(frame, (int(p1.x * w), int(p1.y * h)),
                 (int(p2.x * w), int(p2.y * h)), (0, 255, 0), 2)
    for lm in hand_landmarks:
        cv2.circle(frame, (int(lm.x * w), int(lm.y * h)), 4, (0, 0, 255), -1)


def open_camera():
    for idx in CAMERA_INDEXES:
        
        for backend in (cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY):
            cap = cv2.VideoCapture(idx, backend)
            if cap.isOpened():
                ok, _ = cap.read()
                if ok:
                    print(f"Camera opened: index {idx}, backend {backend}")
                    return cap
            cap.release()
    return None


def main():
    base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
    options = vision.HandLandmarkerOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.IMAGE,
        num_hands=1,
    )
    detector = vision.HandLandmarker.create_from_options(options)

    cap = open_camera()
    if cap is None:
        print("ERROR: could not open any camera. Close other apps using it "
              "(Zoom, Teams, browser) and check Windows camera privacy settings.")
        detector.close()
        return

    threading.Thread(target=sender_worker, daemon=True).start()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to read frame from camera")
            break

        frame = cv2.flip(frame, 1)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        result = detector.detect(mp_image)

        if result.hand_landmarks:
            landmarks = result.hand_landmarks[0]
            label = result.handedness[0][0].category_name  # "Left" or "Right"
            draw_landmarks(frame, landmarks)
            status = get_finger_status(landmarks, label)
            update_leds(status)

            y = 30
            for name, on in status.items():
                cv2.putText(frame, f"{name}: {'ON' if on else 'OFF'}", (10, y),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                            (0, 255, 0) if on else (0, 0, 255), 2)
                y += 28
        else:
            update_leds({name: False for name in FINGERS})

        

        cv2.imshow("Hand Gesture Recognition", frame)
        if cv2.waitKey(1) & 0xFF == 27:  
            break

    cmd_queue.put((None, None))
    cap.release()
    cv2.destroyAllWindows()
    detector.close()


if __name__ == "__main__":
    main()