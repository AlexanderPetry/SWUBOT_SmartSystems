import cv2
import mediapipe as mp
import numpy as np
import random
import csv
import os
import glob

VIDEO_DIR = "Raw_data"       # folder with .mp4 files
OUTPUT_DIR = "Labeled_data"
CLIP_LEN_SEC = 5
NUM_SAMPLES = 10             # how many random 5s clips to label

os.makedirs(OUTPUT_DIR, exist_ok=True)
mp_face = mp.solutions.face_mesh

def list_videos(video_dir):
    vids = glob.glob(os.path.join(video_dir, "*.mp4"))
    return vids

def get_video_info(cap):
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps
    return fps, total_frames, duration

def extract_landmarks_from_window(video_path, start_frame, end_frame):
    """Return list of frames' landmarks for [start_frame, end_frame)."""
    landmarks_window = []  # each element: [frame_idx, x1,y1,x2,y2,...]

    cap = cv2.VideoCapture(video_path)

    with mp_face.FaceMesh(max_num_faces=1, refine_landmarks=True) as face_mesh:
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        frame_idx = start_frame

        while frame_idx < end_frame:
            ret, frame = cap.read()
            if not ret:
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb)

            if results.multi_face_landmarks:
                face = results.multi_face_landmarks[0].landmark
                row = [frame_idx]
                for lm in face:
                    row.append(lm.x)
                    row.append(lm.y)
                landmarks_window.append(row)

            frame_idx += 1

    cap.release()
    return landmarks_window

def play_clip(cap, start_frame, end_frame, fps, window_name="Clip preview"):
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    frame_idx = start_frame
    delay = int(1000 / fps) if fps > 0 else 33

    while frame_idx < end_frame:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.imshow(window_name, frame)
        if cv2.waitKey(delay) & 0xFF == 27:  # ESC to break early
            break
        frame_idx += 1

    cv2.destroyWindow(window_name)

def get_next_filename(output_dir, base_name):
    """Return a filename that does not exist yet by incrementing an index."""
    idx = 0
    while True:
        filename = os.path.join(output_dir, f"{base_name}_{idx:04d}.csv")
        if not os.path.exists(filename):
            return filename
        idx += 1

def save_landmarks_csv(landmarks_window, label, video_name, sample_global_id):
    if not landmarks_window:
        print("No landmarks found for this clip, nothing saved.")
        return

    num_landmarks = (len(landmarks_window[0]) - 1) // 2  # x,y pairs
    header = ["frame_idx"]
    for i in range(num_landmarks):
        header.append(f"x_{i}")
        header.append(f"y_{i}")
    header.append("label")

    # base name includes video and label and a global sample ID
    base = f"{os.path.splitext(os.path.basename(video_name))[0]}_clip_{sample_global_id:03d}_label_{label}"
    filename = get_next_filename(OUTPUT_DIR, base)

    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row in landmarks_window:
            writer.writerow(row + [label])

    print(f"Saved {len(landmarks_window)} landmark frames to {filename}")

def main():
    videos = list_videos(VIDEO_DIR)
    if not videos:
        print("No .mp4 files found in", VIDEO_DIR)
        return

    print("Found videos:")
    for v in videos:
        print(" -", v)

    sample_global_id = 0

    for n in range(NUM_SAMPLES):
        # pick random video
        video_path = random.choice(videos)
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print("Could not open video:", video_path)
            continue

        fps, total_frames, duration = get_video_info(cap)
        clip_frames = int(CLIP_LEN_SEC * fps)
        max_start = total_frames - clip_frames - 1
        if max_start <= 0:
            print(f"Video {video_path} too short for one {CLIP_LEN_SEC}s clip, skipping.")
            cap.release()
            continue

        start_frame = random.randint(0, max_start)
        end_frame = start_frame + clip_frames

        print(f"\nSample {n+1}/{NUM_SAMPLES}")
        print(f"Video: {video_path}")
        print(f"Frames {start_frame} to {end_frame} "
              f"({start_frame/fps:.1f}s to {end_frame/fps:.1f}s)")

        # 1) Play preview
        play_clip(cap, start_frame, end_frame, fps, window_name="Clip preview")

        # 2) Ask for label
        label = input("Label this clip (0=focused, 1=tired, 2=distracted, s=skip): ").strip()
        cap.release()

        if label.lower() == "s":
            print("Skipped.")
            continue

        # 3) Extract landmarks for this window
        print("Extracting landmarks, please wait...")
        landmarks_window = extract_landmarks_from_window(video_path, start_frame, end_frame)

        # 4) Save to CSV (avoid name collisions)
        save_landmarks_csv(landmarks_window, label, video_path, sample_global_id)
        sample_global_id += 1

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
