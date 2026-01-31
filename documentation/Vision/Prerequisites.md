# Prerequisites

## Hardware

- Raspberry Pi 4 or Raspberry Pi 5 (both tested).


## Operating system

- Raspberry Pi OS (Bookworm or newer).
- 32‑bit or 64‑bit, as supported by your board.


## Network

- Working internet connection (Ethernet or Wi‑Fi) so the Pi can install packages and reach Git.

***

## 1. Prepare Raspberry Pi OS

- Boot Raspberry Pi OS and log in (desktop or SSH).
- Update the system:
    - Update package lists.
    - Upgrade installed packages.
- Confirm tools:
    - Ensure `git` is installed.
    - Ensure `python3` (and `pip`/`pip3`) are installed (usually present on standard Raspberry Pi OS images).

***

## 2. Get the repository

- Open a terminal on the Pi.
- Clone the project repository, for example:
    - `git clone https://github.com/Empel06/SWUBOT.git` into a directory of your choice.
- Change into the cloned project folder.
- You should now see:
    - The Python scripts:
        - `Manual_Data_classifier.py`
        - `Model_trainer.py`
        - `focus+center_camera.py`
    - One or more `.sh` scripts used for setup and running.

***

## 3. Run the provided `start_assistant_and_camera.sh` script

- Make shell scripts executable (one‑time):
    - Run `chmod +x *.sh` or make specific scripts executable.
- Typical responsibilities of the start script (names may vary in your repo):
    - Install Python dependencies with `pip` / `pip3`.
    - Install system packages (e.g. OpenCV dependencies) if needed.
    - Activate the Python environment (if the project uses one).
    - Start the Flask/backend service.
    - Launch `focus+center_camera.py`.
- Run the main start script from the repo root:
    - `./start_assistant_and_camera.sh`
- Keep the Pi connected to the internet while the setup part installs packages.

***

## 4. Place data and models

### Raw videos

- Copy your `.mp4` attention videos into the `Raw_data` directory on the Pi.
- Create `Raw_data` if it does not exist.


### Labeled data

- Will be generated into `Labeled_data` by `Manual_Data_classifier.py`.
- The script will create `Labeled_data` if needed.


### Face landmark model

- Ensure `face_landmarker.task` is present in the same folder as `focus+center_camera.py` (and the model/scaler files).

***

## 5. Typical usage on Raspberry Pi

### Label data

- Run `Manual_Data_classifier.py` (directly or via a helper `.sh` script).
- Use the Pi’s screen or a remote desktop session to see the preview window while labeling.


### Train model

- Run `Model_trainer.py`.
- Wait for training to finish and confirm:
    - `model.joblib` is created.
    - `scaler.joblib` is created.


### Run realtime vision

- Run `focus+center_camera.py` (directly or via `start_assistant_and_camera.sh`).
- Confirm:
    - Webcam feed shows the overlay window.
    - Attention state and centering messages are updating.
    - The backend (on the Pi or another machine) is receiving HTTP vision updates at the configured endpoint.

***

This flow has been tested on Raspberry Pi OS for both Pi 4 and Pi 5, assuming internet access and that the provided shell scripts handle dependency installation and launching of the assistant and camera services.