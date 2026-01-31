# py -3.10 -m pip install opencv-python mediapipe numpy joblib scikit-learn requests sounddevice soundfile librosa torch
# py -3.10 "C:\Users\alexa\Documents\SWUBOT\firmware\Camera_AI\focus+center_camera.py"

import cv2
import mediapipe as mp
import numpy as np
import joblib
import time
import requests
import os
from collections import deque
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# ---------- Paths / Config (cross‑platform) ----------

# Base directory = folder where this script lives
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR, "model.joblib")
SCALER_PATH = os.path.join(BASE_DIR, "scaler.joblib")
FACE_LANDMARKER_MODEL = os.path.join(BASE_DIR, "face_landmarker.task")

WINDOW_SEC = 5.0            # sliding window length for attention
PREDICT_EVERY_SEC = 1.0     # how often to run attention inference

CENTER_CHECK_INTERVAL = 2.0 # how often (in seconds) to check if face is centered

# How often to push data to Flask API (in seconds)
VISION_API_PUSH_INTERVAL = 1.0
VISION_API_URL = "http://localhost:5000/api/vision"

CLASS_NAMES = {
    0: "FOCUSED",
    1: "TIRED",
    2: "DISTRACTED",
}

# ---------- Setup ----------

# OpenCV Haar cascade for face centering check
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

def extract_frame_features(landmarks):
    feats = []
    for lm in landmarks:
        feats.append(lm.x)
        feats.append(lm.y)
    return np.array(feats, dtype=np.float32)

def compute_clip_features(frames_feats):
    feats = np.stack(frames_feats, axis=0)   # (T, F)
    mean = feats.mean(axis=0)
    std = feats.std(axis=0)
    return np.concatenate([mean, std], axis=0)

def push_vision_state_to_api(attention_pred, center_status):
    """
    Send the current attention / centering state to the Flask API.
    This relies on /api/vision in your smart_assistant_api.
    """
    payload = {
        "attention_state": attention_pred,   # e.g. "FOCUSED (0.87)"
        "center_status": center_status,      # e.g. "Gezicht in het midden ..."
        "timestamp": time.time(),
    }
    try:
        requests.post(VISION_API_URL, json=payload, timeout=0.5)
    except Exception:
        # Soft-fail: do not crash vision loop if API is down
        pass

def main():
    # ----- Load model and scaler -----
    if not os.path.exists(MODEL_PATH):
        print("Model file not found:", MODEL_PATH)
        return
    if not os.path.exists(SCALER_PATH):
        print("Scaler file not found:", SCALER_PATH)
        return
    if not os.path.exists(FACE_LANDMARKER_MODEL):
        print("Face landmarker model not found:", FACE_LANDMARKER_MODEL)
        return

    clf = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)

    # ----- Webcam -----
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Could not open webcam.")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30.0
    print("Using FPS:", fps)

    max_frames = int(WINDOW_SEC * fps)
    buffer_feats = deque(maxlen=max_frames)

    last_pred_time = time.time()
    current_pred = "N/A"

    # for the center-check logic
    last_center_check = time.time()
    status_text = ""  # centering status line

    # for API push logic
    last_api_push = 0.0

    # ----- MediaPipe Face Landmarker setup -----
    BaseOptions = python.BaseOptions
    FaceLandmarker = vision.FaceLandmarker
    FaceLandmarkerOptions = vision.FaceLandmarkerOptions
    VisionRunningMode = vision.RunningMode

    base_options = BaseOptions(model_asset_path=FACE_LANDMARKER_MODEL)
    options = FaceLandmarkerOptions(
        base_options=base_options,
        running_mode=VisionRunningMode.VIDEO,
        num_faces=1,
    )

    MPImage = mp.Image  # from mediapipe as mp

    with FaceLandmarker.create_from_options(options) as face_landmarker:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # Mirror for a more natural view
            frame = cv2.flip(frame, 1)

            now = time.time()

            # --- Attention detection via Face Landmarker ---
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = MPImage(image_format=mp.ImageFormat.SRGB, data=rgb)

            # timestamp in ms for VIDEO mode
            timestamp_ms = int(now * 1000)
            result = face_landmarker.detect_for_video(mp_image, timestamp_ms)

            if result.face_landmarks:
                # take first face
                face = result.face_landmarks[0]  # list of NormalizedLandmark
                feats = extract_frame_features(face)
                buffer_feats.append(feats)

            # Run attention prediction every PREDICT_EVERY_SEC
            if (now - last_pred_time) >= PREDICT_EVERY_SEC and len(buffer_feats) > 10:
                last_pred_time = now
                clip_feat = compute_clip_features(list(buffer_feats))
                clip_feat_scaled = scaler.transform(clip_feat.reshape(1, -1))
                pred_class = int(clf.predict(clip_feat_scaled)[0])
                proba = clf.predict_proba(clip_feat_scaled)[0]
                current_pred = f"{CLASS_NAMES.get(pred_class, pred_class)} ({proba[pred_class]:.2f})"
                print("Prediction:", current_pred)

            # --- Face-centering check every CENTER_CHECK_INTERVAL seconds ---
            if (now - last_center_check) >= CENTER_CHECK_INTERVAL:
                last_center_check = now

                h, w, _ = frame.shape
                frame_center_x = w // 2
                frame_center_y = h // 2

                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(60, 60),
                )

                if len(faces) == 0:
                    status_text = "Geen gezicht gedetecteerd"
                else:
                    x, y, fw, fh = faces[0]
                    inside_rect = (x <= frame_center_x <= x + fw) and \
                                  (y <= frame_center_y <= y + fh)

                    if inside_rect:
                        status_text = "Gezicht in het midden (blauw kruis in groen vlak)"
                    else:
                        msgs = []
                        if frame_center_x < x:
                            msgs.append("Verplaats je hoofd naar links")
                        elif frame_center_x > x + fw:
                            msgs.append("Verplaats je hoofd naar rechts")

                        if frame_center_y < y:
                            msgs.append("Verplaats je hoofd iets omhoog")
                        elif frame_center_y > y + fh:
                            msgs.append("Verplaats je hoofd iets omlaag")

                        if msgs:
                            status_text = " en ".join(msgs)
                        else:
                            status_text = "Corrigeer je positie lichtjes"

            # --- Push state to Flask API periodically ---
            if (now - last_api_push) >= VISION_API_PUSH_INTERVAL:
                last_api_push = now
                push_vision_state_to_api(
                    attention_pred=current_pred,
                    center_status=status_text,
                )

            # --- Drawing overlay (every frame) ---

            cv2.putText(
                frame,
                current_pred,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 255, 0),
                2,
            )

            h, w, _ = frame.shape
            frame_center_x = w // 2
            frame_center_y = h // 2

            # blue crosshair
            cv2.line(
                frame,
                (frame_center_x - 10, frame_center_y),
                (frame_center_x + 10, frame_center_y),
                (255, 0, 0),
                1,
            )
            cv2.line(
                frame,
                (frame_center_x, frame_center_y - 10),
                (frame_center_x, frame_center_y + 10),
                (255, 0, 0),
                1,
            )

            # draw face box
            gray_draw = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces_for_draw = face_cascade.detectMultiScale(
                gray_draw,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(60, 60),
            )
            if len(faces_for_draw) > 0:
                x, y, fw, fh = faces_for_draw[0]
                cv2.rectangle(frame, (x, y), (x + fw, y + fh), (0, 255, 0), 2)

            if status_text:
                cv2.putText(
                    frame,
                    status_text,
                    (10, 80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2,
                )

            cv2.imshow("Webcam Attention + Centering", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == 27 or key == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
