import cv2
import mediapipe as mp
import numpy as np
import joblib
import time
from collections import deque

MODEL_PATH = "model.joblib"
SCALER_PATH = "scaler.joblib"

WINDOW_SEC = 5          # sliding window length
PREDICT_EVERY_SEC = 1   # how often to run inference

# map class index -> label text
CLASS_NAMES = {
    0: "FOCUSED",
    1: "TIRED",
    2: "DISTRACTED",
}

mp_face = mp.solutions.face_mesh

def extract_frame_features(landmarks):
    """
    landmarks: list of 468 mediapipe landmarks for one frame
    returns 1D np.array [x0, y0, x1, y1, ...]
    """
    feats = []
    for lm in landmarks:
        feats.append(lm.x)
        feats.append(lm.y)
    return np.array(feats, dtype=np.float32)

def compute_clip_features(frames_feats):
    """
    frames_feats: list of per-frame feature vectors (T x F)
    returns 1D vector [mean(F), std(F)] = 2F
    """
    feats = np.stack(frames_feats, axis=0)   # (T, F)
    mean = feats.mean(axis=0)
    std = feats.std(axis=0)
    return np.concatenate([mean, std], axis=0)

def main():
    # load model and scaler
    clf = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)

    cap = cv2.VideoCapture(0)  # 0 = default webcam
    if not cap.isOpened():
        print("Could not open webcam.")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30.0  # fallback
    print("Using FPS:", fps)

    # buffer for last WINDOW_SEC seconds of frame features
    max_frames = int(WINDOW_SEC * fps)
    buffer_feats = deque(maxlen=max_frames)

    last_pred_time = time.time()
    current_pred = "N/A"

    with mp_face.FaceMesh(max_num_faces=1, refine_landmarks=True) as face_mesh:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb)

            if results.multi_face_landmarks:
                face = results.multi_face_landmarks[0].landmark
                feats = extract_frame_features(face)
                buffer_feats.append(feats)

            # run prediction every PREDICT_EVERY_SEC if we have enough data
            now = time.time()
            if (now - last_pred_time) >= PREDICT_EVERY_SEC and len(buffer_feats) > 10:
                last_pred_time = now
                clip_feat = compute_clip_features(list(buffer_feats))
                clip_feat_scaled = scaler.transform(clip_feat.reshape(1, -1))
                pred_class = int(clf.predict(clip_feat_scaled)[0])
                proba = clf.predict_proba(clip_feat_scaled)[0]
                current_pred = f"{CLASS_NAMES.get(pred_class, pred_class)}  ({proba[pred_class]:.2f})"
                print("Prediction:", current_pred)

            # overlay current prediction on video
            cv2.putText(frame, current_pred, (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
            cv2.imshow("Webcam Attention Test", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == 27:   # ESC
                break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
