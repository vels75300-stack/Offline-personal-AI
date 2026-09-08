import cv2
import mediapipe as mp
import numpy as np
import pickle
import os
import sys

FACE_DATA_FILE = "face_data.pkl"
MODEL_PATH = "face_landmarker.task"
MATCH_THRESHOLD = 3.0
MAX_ATTEMPTS = 100
REQUIRED_MATCHES = 5

def load_face_profile():
    if not os.path.exists(FACE_DATA_FILE):
        print("[JARVIS] No face profile found. Run register_face.py first.")
        sys.exit(1)
    with open(FACE_DATA_FILE, "rb") as f:
        return pickle.load(f)

def compare_faces(profile, current):
    return np.linalg.norm(profile - current)

def authenticate():
    print("[JARVIS] Initializing face authentication...")
    registered_profile = load_face_profile()

    BaseOptions = mp.tasks.BaseOptions
    FaceLandmarker = mp.tasks.vision.FaceLandmarker
    FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
    VisionRunningMode = mp.tasks.vision.RunningMode

    options = FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=MODEL_PATH),
        running_mode=VisionRunningMode.IMAGE,
        num_faces=1,
        min_face_detection_confidence=0.7,
    )

    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("[ERROR] Cannot access webcam.")
        sys.exit(1)

    attempts = 0
    match_streak = 0
    authenticated = False

    with FaceLandmarker.create_from_options(options) as landmarker:
        while attempts < MAX_ATTEMPTS:
            ret, frame = cam.read()
            if not ret:
                break

            attempts += 1
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            result = landmarker.detect(mp_image)

            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (640, 80), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

            if result.face_landmarks:
                landmarks = result.face_landmarks[0]

                for lm in landmarks:
                    h, w, _ = frame.shape
                    x, y = int(lm.x * w), int(lm.y * h)
                    cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)

                current = np.array([[lm.x, lm.y, lm.z] for lm in landmarks]).flatten()
                distance = compare_faces(registered_profile, current)

                if distance < MATCH_THRESHOLD:
                    match_streak += 1
                    color = (0, 255, 0)
                    status = f"Verifying... {match_streak}/{REQUIRED_MATCHES}"
                else:
                    match_streak = 0
                    color = (0, 165, 255)
                    status = f"Scanning... (dist: {distance:.4f})"

                cv2.putText(frame, status, (15, 35),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, 2)

                if match_streak >= REQUIRED_MATCHES:
                    authenticated = True
                    cv2.putText(frame, "ACCESS GRANTED", (15, 65),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    cv2.imshow("JARVIS - Authentication", frame)
                    cv2.waitKey(1200)
                    break
            else:
                match_streak = 0
                cv2.putText(frame, "No face detected — move closer", (15, 35),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

            bar_progress = int((attempts / MAX_ATTEMPTS) * 200)
            cv2.rectangle(frame, (0, 470), (bar_progress, 480), (0, 80, 255), -1)
            cv2.putText(frame, "JARVIS Face Authentication", (15, 65),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)
            cv2.imshow("JARVIS - Authentication", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cam.release()
    cv2.destroyAllWindows()

    if authenticated:
        print("[JARVIS] Authentication successful. Welcome.")
        return True
    else:
        print("[JARVIS] Authentication failed. Access denied.")
        sys.exit(1)