# Attention \& Centering Vision Module

This project implements a complete pipeline to detect a user’s attention state (focused / tired / distracted) and whether their face is centered in the camera frame, and to stream this information to a smart assistant backend via HTTP. It covers three stages:

- Manual data collection and labeling.
- Model training and export.
- Realtime inference with webcam and API output.

The system uses facial landmarks from MediaPipe Face Mesh / Face Landmarker as the core input features.

***

## 1. Conceptual design

**Goal:** Build a small, self‑contained ML system that learns attention states from facial motion and posture, then runs in realtime on a Raspberry Pi or similar device.

### Core ideas

- Use dense facial landmarks as a generic representation of facial pose and micro‑movements instead of raw pixels.
- Label short clips (5 seconds) manually to get a manageable supervised dataset.
- Use simple, interpretable feature aggregation: mean and standard deviation of each landmark coordinate over the clip.
- Train a lightweight neural network classifier on those features.
- At runtime, reproduce the same feature pipeline on a sliding window over the webcam stream and feed it into the trained model.
- Add a separate “face centering” check with a standard face detector to provide positioning hints.

This creates a clear separation between **data → model** and **model → realtime behavior**, making it easier to swap out components or retrain on new data later.

***

## 2. Data collection \& labeling (`Manual_Data_classifier.py`)

**Goal:** Create labeled training data from real videos by sampling random clips and letting a human assign attention labels.

### What it does

- Scans a `Raw_data/` directory for `.mp4` videos.
- For each sample:
    - Picks a random video.
    - Reads video FPS and frame count.
    - Chooses a random 5‑second window inside that video.
    - Plays that window in an OpenCV window so the annotator can see what is happening.
- After the preview, prompts the user for a label:
    - `0` = focused.
    - `1` = tired.
    - `2` = distracted.
    - `s` = skip (if the clip is ambiguous or unusable).


### How it extracts features

- Rewinds to the chosen window for clips that are not skipped.
- Uses MediaPipe Face Mesh to detect a single face and extract landmarks in each frame.
- For each frame where a face is detected, it stores:
    - `frame_idx` (frame number within the video).
    - A flattened sequence of landmark coordinates: `x_0, y_0, x_1, y_1, ..., x_N, y_N`.
- The label is added as a column for every frame of that clip (same value for all rows).


### Output format

- Each clip becomes one CSV file in `Labeled_data/`.
- The header includes:
    - `frame_idx`.
    - Pairs of `x_i, y_i` columns for all landmarks.
    - `label`.
- The file name encodes:
    - Source video base name.
    - Clip ID.
    - Label value.
    - A numeric suffix to avoid collisions.

**Why this matters:**

- Every CSV is a self‑contained **clip**, with a clear label and a full time series of landmarks.
- The format is simple (rows = frames, columns = features) so it is easy to process with typical ML tools.

***

## 3. Feature engineering \& training (`Model_trainer.py`)

**Goal:** Turn the raw frame‑level landmarks into clip‑level feature vectors, train a model, and save it for later use.

### Loading the dataset

- Reads all CSV files from `Labeled_data/`.
- For each CSV:
    - Reads it into a table.
    - Extracts the clip’s label from the `label` column (same for all rows).
    - Drops `frame_idx` and `label`, leaving only numeric landmark features.
    - Produces a matrix of shape $(T, F)$ per clip:
        - $T$ = number of frames in the clip.
        - $F$ = number of numeric features per frame (2 × number of landmarks).


### Clip‑level feature aggregation

To train a standard classifier, each clip needs a fixed‑length vector:

- For each feature dimension (each `x_i` or `y_i` across time):
    - Compute the **mean** over all frames in the clip.
    - Compute the **standard deviation** over all frames in the clip.
- Concatenate all means and standard deviations into one vector of length $2F$.

This gives a compact summary of:

- Typical facial configuration over the clip (means).
- Variation / motion of each landmark (standard deviations).

These per‑clip vectors are stacked into one big feature matrix `X`, and the labels form a vector `y`.

### Train/test split and scaling

- Splits `X` and `y` into train and test sets (e.g. 80/20 split).
- Uses stratified splitting so each attention class has a similar proportion in train and test.
- Fits a `StandardScaler` on the training features:
    - Subtracts the mean of each feature.
    - Divides by its standard deviation.
- Applies the same transformation to the test features (reusing the training statistics).

**Why the scaler is critical:**

- It keeps all features on a similar numeric scale.
- It makes training more stable and improves convergence for neural networks.
- It must be reused at inference time so the runtime features match what the model saw during training.


### Model training and export

- Trains an `MLPClassifier` (multi‑layer perceptron) on the scaled training data:
    - Two hidden layers (e.g. 128 and 64 units).
    - ReLU activation.
    - Fixed random seed and iteration limit.
- Evaluates on the test set with a classification report:
    - Precision, recall, F1 score for each class (focused, tired, distracted).
- Saves:
    - The trained model to `model.joblib`.
    - The trained scaler to `scaler.joblib`.

These two artifacts are what the realtime system depends on:

- **Model:** mapping from standardized clip‑level features to attention classes.
- **Scaler:** mapping from raw clip‑level features to standardized inputs expected by the model.

***

## 4. Realtime inference \& centering (`focus+center_camera.py`)

**Goal:** Run the trained model on a sliding window over a webcam stream and expose the vision state to a backend.

### Runtime inputs

The script expects to find in its directory:

- `model.joblib` (trained MLP).
- `scaler.joblib` (trained `StandardScaler`).
- `face_landmarker.task` (MediaPipe Tasks face landmarker model file).

It:

- Opens the default webcam and determines FPS (falling back to a default value if needed).
- Computes a maximum buffer length of frames equal to a time window (e.g. 5 seconds × FPS).


### Reproducing the feature pipeline

Per frame:

- Captures a frame from the webcam.
- Horizontally flips the frame for a mirror effect.
- Converts it to the correct format for the face‑landmarker.
- Sends it to the MediaPipe Face Landmarker in video mode to detect a face and its landmarks.
- If a face is found:
    - Extracts normalized 2D coordinates of all landmarks.
    - Flattens them into a per‑frame feature vector.
    - Appends this vector to a fixed‑length buffer (older frames drop out).

Periodically (e.g. once per second), if the buffer has enough frames:

- Stacks the per‑frame vectors into a $(T, F)$ matrix.
- Computes mean and standard deviation per feature across time.
- Concatenates mean and std into a clip‑level feature vector (same structure as training).
- Applies the saved scaler to standardize the vector.
- Passes it to the loaded MLP to get:
    - Predicted class index.
    - Class probabilities.
- Maps the class index back to human‑readable labels:
    - `0` → FOCUSED.
    - `1` → TIRED.
    - `2` → DISTRACTED.
- Builds a display string including the predicted class and its probability.

This strictly mirrors the training pipeline, ensuring the model sees the same type of features at runtime as it did during training.

### Face centering logic

In addition to attention, the script checks if the user’s face is centered:

- Uses OpenCV’s Haar cascade frontal face detector.
- Every few seconds:
    - Converts the current frame to grayscale.
    - Detects faces and picks the first bounding box.
    - Computes the frame center point.
- If no face:
    - Sets a “no face detected” message.
- If a face is found:
    - Checks whether the frame center lies inside the face box.
    - If inside:
        - Sets a message indicating good centering (e.g. “face in the middle”).
    - If outside:
        - Compares center vs. face box edges.
        - Builds directional guidance messages (move head left/right/up/down, in Dutch in your implementation).

The script overlays:

- The attention label + confidence.
- The centering guidance message.
- A crosshair at the frame center.
- A rectangle around the detected face.

***

## API integration

To integrate with the rest of the smart assistant:

- The script defines a local API endpoint URL (e.g. `http://localhost:5000/api/vision`).
- At a fixed interval, it constructs a JSON object with:
    - `attention_state`: the current label + probability string.
    - `center_status`: the current centering guidance text.
    - `timestamp`: the current time.
- It sends this JSON via HTTP POST to the endpoint, with a short timeout to avoid blocking the main loop.
- Any errors from the network or backend are caught and ignored so the camera loop continues.

This lets any local server process the vision state (for example, to adapt speech output, UI, or other behaviors based on how focused and well‑positioned the user is).

***

## 5. Recreating the system from scratch

To rebuild the project without this repository, someone would:

### Set up environment

- Install Python 3.x and required libraries:
    - OpenCV for video capture and Haar cascades.
    - MediaPipe for Face Mesh / Face Landmarker.
    - NumPy, pandas for data handling.
    - scikit‑learn and joblib for model training and persistence.
    - Requests for HTTP communication.


### Implement data labeling script

- Read `.mp4` videos and sample 5‑second windows.
- Preview windows with OpenCV.
- Use MediaPipe Face Mesh to extract landmarks per frame.
- Save per‑frame landmarks and a single clip label to one CSV per window.


### Implement model training script

- Load all clip CSVs.
- Aggregate each clip to mean + std features.
- Build `X` and `y`.
- Split into train/test with stratification.
- Fit a `StandardScaler` and `MLPClassifier`.
- Evaluate with a classification report.
- Save model and scaler.


### Implement realtime script

- Open webcam and read frames continuously.
- Use MediaPipe Face Landmarker to get per‑frame landmarks.
- Maintain a sliding window buffer of frame features.
- Periodically aggregate to mean + std, scale, and classify with the saved model.
- Implement face centering check with a Haar cascade.
- Draw overlays (labels, crosshair, bounding box, guidance text).
- Periodically send JSON with attention + centering + timestamp to an HTTP endpoint.


### Optionally set up Raspberry Pi

- Install Raspberry Pi OS and dependencies.
- Clone the repository or copy the scripts.
- Use shell scripts to install requirements and run the components.

This description gives another developer enough context to re‑implement the full pipeline—data collection, training, and runtime behavior—without the original code, using only the high‑level logic and component interactions.
