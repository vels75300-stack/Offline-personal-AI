import cv2
import mediapipe as mp
import numpy as np
import pickle

FACE_DATA_FILE = "face_data.pkl"
CAPTURE_COUNT = 30

def extract_landmarks(detection):
    """Extract landmark coordinates as flat numpy array."""
    landmarks = []
    for landmark in detection.face_landmarks:
        landmarks.append([landmark.x, landmark.y, landmark.z])
    return np.array(landmarks).flatten()

def register_face():
    print("[JARVIS] Face Registration Started...")
    print("[JARVIS] Look straight at the camera. Hold still.")

    BaseOptions = mp.tasks.BaseOptions
    FaceLandmarker = mp.tasks.vision.FaceLandmarker
    FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
    VisionRunningMode = mp.tasks.vision.RunningMode

    import urllib.request, os
    model_path = "face_landmarker.task"
    if not os.path.exists(model_path):
        print("[JARVIS] Downloading face model... (one time only)")
        urllib.request.urlretrieve(
            "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
            model_path
        )
        print("[JARVIS] Model downloaded!")

    options = FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=model_path),
        running_mode=VisionRunningMode.IMAGE,
        num_faces=1,
        min_face_detection_confidence=0.7,
    )

    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("[ERROR] Cannot access webcam.")
        return

    samples = []
    sample_count = 0

    with FaceLandmarker.create_from_options(options) as landmarker:
        while True:
            ret, frame = cam.read()
            if not ret:
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            result = landmarker.detect(mp_image)

            progress = int((sample_count / CAPTURE_COUNT) * 100)
            filled = progress // 5
            bar = f"[{'█' * filled}{' ' * (20 - filled)}] {progress}%"

            if result.face_landmarks:
                landmarks = result.face_landmarks[0]

                # Draw dots on face
                for lm in landmarks:
                    h, w, _ = frame.shape
                    x, y = int(lm.x * w), int(lm.y * h)
                    cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)

                if sample_count < CAPTURE_COUNT:
                    arr = np.array([[lm.x, lm.y, lm.z] for lm in landmarks]).flatten()
                    samples.append(arr)
                    sample_count += 1
                    cv2.putText(frame, f"Capturing... {bar}", (10, 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                else:
                    cv2.putText(frame, "Done! Saving...", (10, 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 100), 2)
                    cv2.imshow("JARVIS - Face Registration", frame)
                    cv2.waitKey(1000)
                    break
            else:
                cv2.putText(frame, "No face detected - move closer", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

            cv2.putText(frame, "Press Q to cancel", (10, 460),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)
            cv2.imshow("JARVIS - Face Registration", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("[JARVIS] Registration cancelled.")
                cam.release()
                cv2.destroyAllWindows()
                return

    cam.release()
    cv2.destroyAllWindows()

    if samples:
        face_profile = np.mean(samples, axis=0)
        with open(FACE_DATA_FILE, "wb") as f:
            pickle.dump(face_profile, f)
        print(f"[JARVIS] Face registered successfully -> '{FACE_DATA_FILE}'")
    else:
        print("[JARVIS] No face data captured.")

if __name__ == "__main__":
    register_face()