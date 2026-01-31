#!/usr/bin/env bash
set -e

# ------------------------------------------------------------------
# Move to project root (where this script lives)
# ------------------------------------------------------------------
cd "$(dirname "$0")"

# Local pyenv root inside project (no global install needed)
PYENV_ROOT="$PWD/.pyenv_local"
export PYENV_ROOT
export PATH="$PYENV_ROOT/bin:$PATH"

# ------------------------------------------------------------------
# Install build deps (Debian/Ubuntu) if apt-get exists
# ------------------------------------------------------------------
if command -v apt-get >/dev/null 2>&1; then
  echo "Ensuring build dependencies (apt)..."
  sudo apt-get update
  sudo apt-get install -y build-essential libssl-dev zlib1g-dev \
    libbz2-dev libreadline-dev libsqlite3-dev curl \
    libncursesw5-dev xz-utils tk-dev libxml2-dev libxmlsec1-dev \
    libffi-dev liblzma-dev i2c-tools
else
  echo "apt-get not found; skipping build-dependency install."
fi

# ------------------------------------------------------------------
# Install pyenv locally if not present
# ------------------------------------------------------------------
if [ ! -d "$PYENV_ROOT" ]; then
  echo "Installing local pyenv into $PYENV_ROOT..."
  curl https://pyenv.run | bash
fi

# Initialize pyenv (from local root)
eval "$(pyenv init -)"
eval "$(pyenv virtualenv-init -)"

# ------------------------------------------------------------------
# Ensure Python 3.10 is installed via pyenv
# ------------------------------------------------------------------
PY_VER="3.10.14"
ENV_NAME="swubot-3.10"

if ! pyenv versions --bare | grep -q "^${PY_VER}\$"; then
  echo "Installing Python ${PY_VER} with pyenv..."
  pyenv install "${PY_VER}"
fi

# ------------------------------------------------------------------
# Ensure project virtualenv exists
# ------------------------------------------------------------------
if ! pyenv virtualenvs --bare | grep -q "^${ENV_NAME}\$"; then
  echo "Creating pyenv virtualenv ${ENV_NAME}..."
  pyenv virtualenv "${PY_VER}" "${ENV_NAME}"
fi

# Activate this env for the current shell
pyenv shell "${ENV_NAME}"

echo "Using Python:"
python --version

# ------------------------------------------------------------------
# Install Python deps into this env
# ------------------------------------------------------------------
echo "Installing Python dependencies into pyenv env..."
pip install --upgrade pip
pip install \
  opencv-python mediapipe numpy joblib scikit-learn requests \
  sounddevice soundfile librosa torch flask flask-cors ics tqdm \
  adafruit-blinka adafruit-circuitpython-ahtx0 adafruit-circuitpython-ens160

# ------------------------------------------------------------------
# Start services
# ------------------------------------------------------------------

echo "Starting Smart Assistant API..."
python smart_assistant_api.py &
PID_ASSISTANT=$!

echo "Starting Planner API..."
python planner.py &
PID_PLANNER=$!

sleep 3

echo "Starting Camera AI..."
python "focus+center_camera.py" &
PID_CAMERA=$!

echo "Opening dashboard in browser..."
xdg-open "dashboard.html" >/dev/null 2>&1 &

echo "All processes started. Press Ctrl+C to stop."

# On Ctrl+C, kill children
trap "echo 'Stopping...'; kill $PID_ASSISTANT $PID_PLANNER $PID_CAMERA 2>/dev/null || true; exit" INT

# Wait forever (until Ctrl+C)
wait

#test
