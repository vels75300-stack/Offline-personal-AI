import cv2
import mediapipe as mp
import numpy as np
import pickle

FACE_DATA_FILE = "face_data.pkl"
MODEL_PATH = "face_landmarker.task"

with open(FACE_DATA_FILE, "rb") as f:
    registered_profile = pickle.load(f)

BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=VisionRunningMode.IMAGE,
    num_faces=1,
    min_face_detection_confidence=0.5,
)

cam = cv2.VideoCapture(0)

with FaceLandmarker.create_from_options(options) as landmarker:
    print("[TEST] Running... press Q to quit")
    while True:
        ret, frame = cam.read()
        if not ret:
            break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = landmarker.detect(mp_image)

        if result.face_landmarks:
            landmarks = result.face_landmarks[0]
            current = np.array([[lm.x, lm.y, lm.z] for lm in landmarks]).flatten()
            distance = np.linalg.norm(registered_profile - current)
            print(f"Distance: {distance:.6f}")
            cv2.putText(frame, f"Dist: {distance:.6f}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        else:
            print("No face detected")
            cv2.putText(frame, "No face detected", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        cv2.imshow("Distance Test", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cam.release()
cv2.destroyAllWindows()