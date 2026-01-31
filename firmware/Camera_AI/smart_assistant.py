"""
Smart Voice Assistant: Timer, Temperature/Air Quality, Work Time Tracker
Integrates keyword spotting with real-time control logic
Uses AHT21 (temp/humidity) + ENS160 (air quality) sensors
Includes Text-to-Speech (TTS) feedback in Dutch
"""

import os
import time
import subprocess
import tempfile
from datetime import datetime, timedelta
from enum import Enum

import torch
import numpy as np
import librosa
import soundfile as sf
from scipy.special import softmax

import platform
import sounddevice as sd  # pip install sounddevice

# Sensor imports
try:
    import board
    import busio
    import adafruit_ens160
    import adafruit_ahtx0
    SENSORS_AVAILABLE = True
except ImportError:
    print("Warning: Sensor libraries not available (dev mode)")
    SENSORS_AVAILABLE = False

# Import model from training script
from train import SimpleCNN

# ============================================================================
# CONFIGURATION
# ============================================================================

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(SCRIPT_DIR, "kws_cnn.pt")  
SAMPLE_RATE = 44100
DURATION = 2.0
CONFIDENCE_THRESHOLD = 0.40

# Timer
TIMER_DURATION = 50 * 60  # 50 minutes in seconds (Pomodoro)

# Air Quality Thresholds
AQI_WARNING_THRESHOLD = 3  # AQI >= 3 = poor air quality
TVOC_WARNING_THRESHOLD = 500  # ppb

# Auto air quality check interval (seconds)
AIR_QUALITY_CHECK_INTERVAL = 30  # Check every 30 seconds

IS_WINDOWS = os.name == "nt"
IS_POSIX = os.name == "posix"

# ============================================================================
# TEXT-TO-SPEECH
# ============================================================================

class TTSEngine:
    """Handles Text-to-Speech in Dutch, with per-OS backend"""
    
    def __init__(self):
        self.initialized = True
        if IS_POSIX:
            print("TTS Engine initialized (espeak Dutch, synchronous)")
        elif IS_WINDOWS:
            print("TTS Engine initialized (Windows stub - replace with pyttsx3 or another engine)")
        else:
            print("TTS Engine initialized (generic stub)")
    
    def speak(self, text: str):
        """Speak Dutch text synchronously"""
        try:
            if IS_POSIX:
                # Linux / macOS with espeak installed
                cmd = ['espeak', '-v', 'nl', text]
                subprocess.call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(0.8)
            elif IS_WINDOWS:
                # TODO: replace with real TTS (e.g. pyttsx3) on Windows
                print(f"[TTS Windows] {text}")
                time.sleep(0.2)
            else:
                print(f"[TTS] {text}")
        except Exception as e:
            print(f"TTS error: {e}")

# ============================================================================
# SENSOR INITIALIZATION
# ============================================================================

class SensorManager:
    """Manages AHT21 + ENS160 sensors"""
    
    def __init__(self):
        self.aht = None
        self.ens = None
        self.initialized = False
        
        if SENSORS_AVAILABLE:
            try:
                i2c = busio.I2C(board.SCL, board.SDA)
                self.aht = adafruit_ahtx0.AHTx0(i2c)
                self.ens = adafruit_ens160.ENS160(i2c)
                self.initialized = True
                print("Sensors initialized (AHT21 + ENS160)")
            except Exception as e:
                print(f"Sensor init error: {e}")
    
    def read_environment(self):
        """Read temperature, humidity, and air quality"""
        if not self.initialized:
            return None, None, None, None, None
        
        try:
            temperature = self.aht.temperature
            humidity = self.aht.relative_humidity
            
            self.ens.temperature_compensation = temperature
            self.ens.humidity_compensation = humidity
            
            aqi = self.ens.AQI
            tvoc = self.ens.TVOC
            eco2 = self.ens.eCO2
            
            return temperature, humidity, aqi, tvoc, eco2
        
        except Exception as e:
            print(f"Sensor read error: {e}")
            return None, None, None, None, None
    
    def check_air_quality(self) -> tuple:
        temp, humidity, aqi, tvoc, eco2 = self.read_environment()
        
        if temp is None:
            return False, None, None
        
        needs_ventilation = aqi >= AQI_WARNING_THRESHOLD or tvoc >= TVOC_WARNING_THRESHOLD
        return needs_ventilation, aqi, tvoc

# ============================================================================
# TIMER & STATE MANAGEMENT
# ============================================================================

class TimerState(Enum):
    STOPPED = 0
    RUNNING = 1
    PAUSED = 2

class SmartAssistant:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None
        self.labels = None
        self.sensors = SensorManager()
        self.tts = TTSEngine()
        self.load_model()
        
        # Timer state
        self.timer_state = TimerState.STOPPED
        self.timer_duration = TIMER_DURATION
        self.timer_start_time = None
        self.timer_pause_time = None
        self.timer_paused_duration = 0
        self.timer_finished = False
        
        # Work tracking
        self.total_work_time = 0
        self.session_start_time = None
        self.session_paused_duration = 0
        
        # Air quality tracking
        self.last_air_quality_check = 0
        self.last_air_quality_warning = False
        
        print("Smart Assistant initialized")
        print(f"  Device: {self.device}")
        print(f"  Confidence threshold: {CONFIDENCE_THRESHOLD:.0%}")
        print(f"  Timer duration: {TIMER_DURATION // 60} minutes")
    
    # ========================================================================
    # MODEL LOADING
    # ========================================================================
    
    def load_model(self):
        """Load trained keyword spotting model"""
        if not os.path.exists(MODEL_PATH):
            print(f"Model not found at {MODEL_PATH}")
            return False
        
        ckpt = torch.load(MODEL_PATH, map_location=self.device)
        self.labels = ckpt["labels"]
        num_classes = len(self.labels)
        
        self.model = SimpleCNN(in_ch=1, num_classes=num_classes).to(self.device)
        self.model.load_state_dict(ckpt["model_state"])
        self.model.eval()
        
        print("Model loaded")
        print(f"  Labels: {self.labels}")
        return True
    
    # ========================================================================
    # AUDIO PROCESSING
    # ========================================================================
    
    def extract_log_mel(self, y, sr=SAMPLE_RATE, n_mels=40, hop_length=160, n_fft=512):
        mel = librosa.feature.melspectrogram(
            y=y, sr=sr, n_mels=n_mels, n_fft=n_fft, hop_length=hop_length
        )
        log_mel = librosa.power_to_db(mel)
        return log_mel
    
    def record_audio(self, duration=DURATION):
        """
        Record audio cross-platform using sounddevice.
        Returns path to WAV file or None on error.
        """
        try:
            frames = int(SAMPLE_RATE * duration)
            # mono recording
            audio = sd.rec(frames, samplerate=SAMPLE_RATE, channels=1, dtype="float32")
            sd.wait()
            
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                wav_path = f.name
            sf.write(wav_path, audio, SAMPLE_RATE)
            return wav_path
        except Exception as e:
            print(f"Recording error: {e}")
            return None
    
    def recognize_command(self) -> tuple:
        """
        Record and recognize spoken command
        Returns: (label, confidence_score)
        """
        print("Recording...")
        wav_path = self.record_audio()
        
        if wav_path is None:
            return None, 0.0
        
        try:
            y, sr = sf.read(wav_path)
            os.remove(wav_path)
            
            if y.ndim > 1:
                y = np.mean(y, axis=1)
            
            if sr != SAMPLE_RATE:
                y = librosa.resample(y, orig_sr=sr, target_sr=SAMPLE_RATE)
            
            if np.max(np.abs(y)) < 0.01:
                print("  [Silence detected, skipping]")
                return None, 0.0
            
            feats = self.extract_log_mel(y)
            x = torch.tensor(feats).unsqueeze(0).unsqueeze(0).float().to(self.device)
            
            with torch.no_grad():
                out = self.model(x)
                probs = softmax(out.cpu().numpy()[0])
                idx = int(np.argmax(probs))
                score = float(probs[idx])
                label = self.labels[idx]
            
            if score < CONFIDENCE_THRESHOLD:
                print(f"  [Uncertain: {label} {score:.2f}, threshold {CONFIDENCE_THRESHOLD:.0%}]")
                return None, 0.0
            
            return label, score
        
        except Exception as e:
            print(f"Inference error: {e}")
            return None, 0.0
    
    # ========================================================================
    # TIMER CONTROL
    # ========================================================================
    
    def start_timer(self):
        if self.timer_state == TimerState.RUNNING:
            print("Timer already running!")
            return
        
        if self.timer_state == TimerState.PAUSED:
            self.resume_timer()
            return
        
        self.timer_start_time = time.time()
        self.timer_pause_time = None
        self.timer_paused_duration = 0
        self.timer_state = TimerState.RUNNING
        self.timer_finished = False
        
        print("Timer started: 50:00 (Pomodoro mode)")
        self.tts.speak("Timer is gestart. Vijftig minuten.")
        self._play_sound("start")
    
    def resume_timer(self):
        if self.timer_state != TimerState.PAUSED:
            return
        
        pause_duration = time.time() - self.timer_pause_time
        self.timer_paused_duration += pause_duration
        self.timer_pause_time = None
        self.timer_state = TimerState.RUNNING
        print("Timer resumed")
        self.tts.speak("Timer is hervat.")
    
    def pause_timer(self):
        if self.timer_state == TimerState.STOPPED:
            print("No timer running!")
            return
        
        if self.timer_state == TimerState.RUNNING:
            self.timer_pause_time = time.time()
            self.timer_state = TimerState.PAUSED
            print("Timer paused")
            self.tts.speak("Timer staat op pauze.")
        elif self.timer_state == TimerState.PAUSED:
            print("Timer already paused")
    
    def stop_timer(self):
        if self.timer_state == TimerState.STOPPED:
            return
        
        self.timer_state = TimerState.STOPPED
        self.timer_start_time = None
        self.timer_pause_time = None
        print("Timer stopped")
    
    def get_timer_remaining(self) -> float:
        if self.timer_state == TimerState.STOPPED:
            return self.timer_duration
        
        if self.timer_state == TimerState.PAUSED:
            elapsed = self.timer_pause_time - self.timer_start_time - self.timer_paused_duration
        else:
            elapsed = time.time() - self.timer_start_time - self.timer_paused_duration
        
        remaining = max(0, self.timer_duration - elapsed)
        return remaining
    
    def get_timer_display(self) -> str:
        remaining = self.get_timer_remaining()
        mins, secs = divmod(int(remaining), 60)
        
        if self.timer_state == TimerState.STOPPED:
            return "[Stopped]"
        elif self.timer_state == TimerState.RUNNING:
            return f"{mins:02d}:{secs:02d}"
        else:
            return f"(PAUSED) {mins:02d}:{secs:02d}"
    
    def check_timer_finished(self):
        if self.timer_state == TimerState.RUNNING and not self.timer_finished:
            remaining = self.get_timer_remaining()
            
            if remaining <= 0:
                self.timer_finished = True
                self.timer_state = TimerState.STOPPED
                
                session_duration = self.timer_duration
                self.total_work_time += session_duration
                
                print("\n" + "="*60)
                print("TIMER FINISHED! 50 minutes completed!")
                self.announce_work_time()
                self.tts.speak("Timer afgelopen. Goed werk gedaan!")
                print("="*60)
                self._play_sound("finish")
    
    def _play_sound(self, sound_type):
        """
        Simple beeps: on Linux use 'beep' if present; on Windows use winsound;
        otherwise no-op. [web:41]
        """
        try:
            if IS_POSIX:
                if sound_type == "start":
                    os.system("beep -f 1000 -l 100")
                elif sound_type == "finish":
                    os.system("beep -f 800 -l 200 && beep -f 800 -l 200")
            elif IS_WINDOWS:
                import winsound
                if sound_type == "start":
                    winsound.Beep(1000, 100)
                elif sound_type == "finish":
                    winsound.Beep(800, 200)
                    winsound.Beep(800, 200)
        except Exception:
            pass
    
    # ========================================================================
    # TEMPERATURE & AIR QUALITY
    # ========================================================================
    
    def check_and_announce_air_quality(self, force=False):
        current_time = time.time()
        time_since_check = current_time - self.last_air_quality_check
        
        if not force and time_since_check < AIR_QUALITY_CHECK_INTERVAL:
            return
        
        self.last_air_quality_check = current_time
        
        needs_ventilation, aqi, tvoc = self.sensors.check_air_quality()
        
        if needs_ventilation:
            if not self.last_air_quality_warning:
                print("\n" + "!"*60)
                print("WARNING: Air quality is poor!")
                print(f"AQI: {aqi} | TVOC: {tvoc} ppb")
                print("Open a window or turn on ventilation!")
                print("!"*60 + "\n")
                self.tts.speak("Waarschuwing: Luchtkwaliteit is slecht. Zet een raam open of zet de ventilatie aan.")
                self._play_sound("start")
                self.last_air_quality_warning = True
        else:
            self.last_air_quality_warning = False
    
    def announce_environment(self):
        temp, humidity, aqi, tvoc, eco2 = self.sensors.read_environment()
        
        if temp is None:
            print("Could not read sensors")
            self.tts.speak("Kon sensoren niet uitlezen.")
            return
        
        print(f"\nTemperature: {temp:.1f}C")
        print(f"Humidity: {humidity:.1f}%")
        print(f"Air Quality Index: {aqi}")
        print(f"TVOC: {tvoc} ppb  |  eCO2: {eco2} ppm")
        
        temp_text = f"Kamertemperatuur: {temp:.1f} graden Celsius. Luchtvochtigheid: {humidity:.1f} procent."
        
        if aqi >= 3 or tvoc >= TVOC_WARNING_THRESHOLD:
            print("\nWARNING: Air quality is poor!")
            print("   Open a window or turn on ventilation")
            temp_text += " Waarschuwing: Luchtkwaliteit is slecht. Zet een raam open!"
            self._play_sound("start")
        else:
            print("Air quality is good")
            temp_text += " Luchtkwaliteit is goed."
        
        print()
        self.tts.speak(temp_text)
    
    # ========================================================================
    # WORK TIME TRACKING
    # ========================================================================
    
    def start_work_session(self):
        if self.session_start_time is not None:
            print("Work session already active!")
            return
        
        self.session_start_time = time.time()
        self.session_paused_duration = 0
        print("Work session started")
    
    def get_current_session_time(self) -> int:
        if self.session_start_time is None:
            return 0
        
        elapsed = time.time() - self.session_start_time - self.session_paused_duration
        return int(elapsed)
    
    def get_total_work_time_display(self) -> str:
        current_session = self.get_current_session_time()
        total = self.total_work_time + current_session
        
        hours, remainder = divmod(total, 3600)
        mins, secs = divmod(remainder, 60)
        
        return f"Total worked: {hours:02d}:{mins:02d}:{secs:02d}"
    
    def announce_work_time(self):
        display = self.get_total_work_time_display()
        print(display)
    
    def get_work_time_for_tts(self) -> str:
        current_session = self.get_current_session_time()
        total = self.total_work_time + current_session
        
        hours, remainder = divmod(total, 3600)
        mins, secs = divmod(remainder, 60)
        
        if hours > 0:
            return f"{hours} uur, {mins} minuten, {secs} seconden"
        elif mins > 0:
            return f"{mins} minuten, {secs} seconden"
        else:
            return f"{secs} seconden"
    
    def end_work_session(self):
        if self.session_start_time is None:
            return
        
        session_time = self.get_current_session_time()
        self.total_work_time += session_time
        self.session_start_time = None
        print(f"Session ended. Total work time: {self.get_total_work_time_display()}")
    
    # ========================================================================
    # MAIN LOOP
    # ========================================================================
    
    def process_command(self, label: str, score: float):
        print(f"Recognized: {label} ({score:.2f})")
        
        if label == "start_timer":
            self.start_work_session()
            self.start_timer()
        
        elif label == "pause_timer":
            self.pause_timer()
        
        elif label == "room_temp":
            self.announce_environment()
        
        elif label == "work_timer":
            work_time_text = self.get_work_time_for_tts()
            print(f"Work time: {work_time_text}")
            self.tts.speak(f"Je hebt gewerkt voor {work_time_text}")
            self.announce_work_time()
        
        elif label == "silence":
            pass
        
        else:
            print(f"Unknown command: {label}")
    
    def run(self):
        print("\n" + "="*60)
        print("Smart Voice Assistant Started")
        print("="*60)
        print("Commands:")
        print("  'start_timer'  - Start or resume 50-minute timer")
        print("  'pause_timer'  - Pause timer")
        print("  'room_temp'    - Check temperature & air quality")
        print("  'work_timer'   - Show total work time")
        print("\nAir quality is checked automatically every 30 seconds")
        print("Press CTRL+C to stop\n")
        
        try:
            while True:
                self.check_timer_finished()
                self.check_and_announce_air_quality(force=False)
                
                label, score = self.recognize_command()
                
                if label is not None:
                    self.process_command(label, score)
                
                print(f"  {self.get_timer_display()} | {self.get_total_work_time_display()}")
                print()
        
        except KeyboardInterrupt:
            print("\nStopped")
            self.stop_timer()
            self.end_work_session()

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    assistant = SmartAssistant()
    assistant.run()
