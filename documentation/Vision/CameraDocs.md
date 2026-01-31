This project has three scripts that together handle: manual data labeling, model training, and realtime attention + centering over webcam, with a JSON API output. The sections below describe each part without any code.

***

# Overall pipeline

- Collect labeled 5‑second clips from raw videos (face landmarks + attention label).
- Train a classifier on those labeled clips to recognize attention state.
- Run a realtime webcam loop that:
    - Estimates current attention (focused / tired / distracted).
    - Checks if your face is centered in the frame.
    - Sends the state to a local backend via HTTP.

***

# Manual_Data_classifier.py — manual clip labeling

**Goal:** Turn raw videos into labeled landmark CSV clips.

## Input folder

- Reads `.mp4` videos from a configured `Raw_data` directory.
- Assumes this directory contains your recorded attention videos.


## Random clip selection

- Chooses a random video from `Raw_data`.
- Computes FPS and total number of frames for that video.
- Picks a random 5‑second window inside the video (start and end frame).


## Preview

- Plays the selected window in an OpenCV preview window.
- Lets you press ESC to stop the preview early if needed.


## Label input

- After the preview, asks you to type a label for the clip, for example:
    - `0` = focused
    - `1` = tired
    - `2` = distracted
    - `s` = skip this sample (if unclear or unusable)


## Landmark extraction

- Rewinds to the chosen start frame for clips that are not skipped.
- Processes frames in the selected window with MediaPipe Face Mesh.
- For each frame with a detected face, it:
    - Stores the frame index.
    - Stores all landmark coordinates as normalized `x, y` pairs.


## CSV output

- Builds a header with:
    - `frame_idx`
    - All `x_i, y_i` landmark columns
    - A `label` column
- Writes one CSV per labeled clip into `Labeled_data`.
- Names each file using:
    - Source video name
    - Clip index
    - Label
    - A numeric suffix to avoid name collisions


## Loop

- Repeats the process for a configured number of random samples.
- Skips videos that are too short to contain a full 5‑second clip.

***

# Model_trainer.py — feature building and training

**Goal:** Train a classifier and scaler from the labeled CSV clips.

## Dataset loading

- Scans the `Labeled_data` folder for all CSV files.
- For each CSV:
    - Reads the full clip into a table.
    - Takes the clip label from the `label` column (same for all rows).
    - Drops `frame_idx` and `label`, leaving only numeric landmark features.
    - Obtains a $(T, F)$ matrix:
        - $T$ = number of frames
        - $F$ = features per frame


## Clip‑level feature aggregation

- For each clip, it:
    - Computes the **mean** of each feature across frames.
    - Computes the **standard deviation** of each feature across frames.
    - Concatenates mean and std into a single feature vector of length $2F$.


## Dataset assembly

- Stacks all clip feature vectors into an array `X`.
- Stacks all labels into an array `y`.
- Prints dataset shape to confirm number of samples and features.
- Raises an error if no CSVs are found, so missing data is caught early.


## Train / test split

- Splits `X, y` into train and test sets with:
    - A fixed test fraction (e.g. 20%).
    - Stratified labels, so label proportions stay similar in train and test.


## Scaling

- Fits a `StandardScaler` on the training features.
- Applies the same scaler to both train and test features.


## Classifier

- Uses an `MLPClassifier` with for example:
    - Hidden layers of 128 and 64 units.
    - ReLU activations.
    - A max iteration limit and fixed random seed.
- Trains the classifier on the scaled training set.


## Evaluation

- Predicts labels on the test set.
- Prints a classification report (precision, recall, F1 for each class).


## Model export

- Saves the trained classifier to `model.joblib`.
- Saves the fitted scaler to `scaler.joblib`.
- These files are later loaded by the realtime script.

***

# focus+center_camera.py — realtime attention + centering

**Goal:** Use webcam + trained model to detect attention state and whether the face is centered, and send it to an API.

## Setup and dependencies

### Paths

- Uses its own directory as the base directory.
- Expects:
    - `model.joblib` and `scaler.joblib` from `Model_trainer.py`.
    - `face_landmarker.task` model file for the face‑landmark detector.


### Webcam

- Opens the default camera (index 0).
- Reads FPS; falls back to a default value if unavailable.
- Computes how many frames correspond to the configured sliding window (e.g. 5 seconds).


### Buffers

- Keeps a fixed‑length buffer of recent per‑frame landmark features.
- Tracks timestamps to:
    - Limit how often predictions are made.
    - Limit how often centering checks run.
    - Limit how often data is sent to the backend.


## Attention estimation

### Per frame

- Flips the image horizontally (mirror).
- Converts to the correct color format for the landmark model.
- Feeds the image to a face‑landmarker in video mode.
- If a face is found:
    - Extracts normalized 2D landmarks.
    - Flattens them into a single per‑frame feature vector.
    - Appends the vector to the sliding window buffer.


### Periodic prediction

- Every configured number of seconds, if enough frames are buffered, it:
    - Aggregates buffered vectors with the same mean + std scheme as `Model_trainer.py`.
    - Applies the saved scaler.
    - Feeds the result to the saved classifier.
    - Gets:
        - Predicted class (0, 1, or 2).
        - Class probabilities.
    - Maps class to:
        - FOCUSED
        - TIRED
        - DISTRACTED
    - Builds a display string like `FOCUSED (0.87)`.


### Display

- Renders the current attention string at the top of the frame.


## Face‑centering feedback

### Detection

- Uses a Haar cascade frontal face detector from OpenCV.
- Converts the frame to grayscale.
- Detects faces and uses the first detected bounding box.


### Center logic

- Computes frame center coordinates.
- Checks if the frame center lies inside the face bounding box.
- If no face:
    - Sets a message like “no face detected” (in Dutch in your implementation).
- If face centered:
    - Sets a message describing correct center alignment.
- If off‑center:
    - Compares frame center to box edges.
    - Builds messages like “move head left/right/up/down” (also in Dutch).


### Overlay

- Draws:
    - A blue crosshair at frame center.
    - A green rectangle around the detected face.
    - The centering message text on the frame.


## API integration and lifecycle

### API

- Maintains a target URL, e.g. `http://localhost:5000/api/vision`.
- Every fixed interval, it:
    - Builds a JSON payload containing:
        - `attention_state`: current attention string.
        - `center_status`: current centering message.
        - `timestamp`: current time.
    - Sends it via HTTP POST with a short timeout to keep the loop responsive.
    - Catches any errors to avoid breaking the vision loop if the backend is down.


### UI and exit

- Shows the processed frame in a window (e.g. “Webcam Attention + Centering”).
- Lets you exit by pressing ESC or a designated key.
- On exit, it:
    - Releases the camera.
    - Closes all display windows cleanly.

***

# End‑to‑end workflow

## Step 1 – Create labeled clips

- Put raw attention videos in `Raw_data`.
- Run `Manual_Data_classifier.py`.
- Watch each 5‑second clip preview and label it (or skip).
- Collect enough labeled CSVs in `Labeled_data`.


## Step 2 – Train the model

- Run `Model_trainer.py`.
- Check:
    - Dataset shape log.
    - Classification report quality.
- Confirm `model.joblib` and `scaler.joblib` are created.


## Step 3 – Run realtime attention

- Ensure `model.joblib`, `scaler.joblib`, and `face_landmarker.task` are next to `focus+center_camera.py`.
- Make sure a backend is listening on the configured HTTP endpoint.
- Run `focus+center_camera.py`.
- Observe:
    - Live attention label + confidence.
    - Centering guidance text.
    - API receiving JSON updates on each interval.