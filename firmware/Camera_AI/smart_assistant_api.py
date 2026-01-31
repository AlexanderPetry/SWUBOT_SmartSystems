# py -3.10 "C:\Users\alexa\Documents\SWUBOT\firmware\Camera_AI\smart_assistant_api.py"

# chmod +x smart_assistant_api.py
# !/usr/bin/env python3

"""
smart_assistant_api.py

Wrapper rond de SmartAssistant class die REST API endpoints exposeert.
Staat toe dat je web interface real-time status van de assistant kan zien.

Architecture:
- Flask server op port 5000
- Routes voor status, timer, sensors, commands
- Draait SmartAssistant in aparte thread zodat voice recognition niet wordt geblokkeerd
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import threading
import time
from datetime import datetime
import json
import webbrowser
from threading import Timer

# Import your existing SmartAssistant
from smart_assistant import SmartAssistant, TimerState

# ============================================================================
# GLOBAL STATE (assistant + vision)
# ============================================================================

# Global assistant instance
assistant = None
assistant_lock = threading.Lock()  # Thread-safe access

# Global vision results (for dashboard)
vision_result = None
vision_lock = threading.Lock()

# ============================================================================
# FLASK APP SETUP
# ============================================================================

app = Flask(__name__)
CORS(app)  # Enable cross-origin requests voor web interface

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get complete status of the assistant"""
    with assistant_lock:
        if not assistant:
            return jsonify({"error": "Assistant not initialized"}), 500

        # Get timer info
        timer_display = assistant.get_timer_display()
        timer_state = assistant.timer_state.name

        # Calculate remaining time
        if assistant.timer_state == TimerState.RUNNING:
            elapsed = time.time() - assistant.timer_start_time - assistant.timer_paused_duration
            remaining = max(0, assistant.timer_duration - elapsed)
        elif assistant.timer_state == TimerState.PAUSED:
            remaining = max(
                0,
                assistant.timer_duration
                - (assistant.timer_pause_time - assistant.timer_start_time - assistant.timer_paused_duration),
            )
        else:
            remaining = assistant.timer_duration

        # Get work time
        work_time_display = assistant.get_total_work_time_display()

        # Get sensor data
        temp, humidity, aqi, tvoc, eco2 = assistant.sensors.read_environment()

    # Read vision data outside assistant_lock, with its own lock
    with vision_lock:
        current_vision = vision_result

    return jsonify({
        "timer_state": timer_state.lower(),
        "timer_display": timer_display,
        "timer_remaining_seconds": int(remaining),
        "timer_total_seconds": int(assistant.timer_duration),
        "timer_elapsed_seconds": int(max(0, assistant.timer_duration - remaining)),
        "work_time_display": work_time_display,
        "temperature": round(temp, 2) if temp is not None else None,
        "humidity": round(humidity, 2) if humidity is not None else None,
        "aqi": aqi,
        "tvoc": tvoc,
        "eco2": eco2,
        "last_command": getattr(assistant, 'last_command', None),
        "last_confidence": round(getattr(assistant, 'last_confidence', 0), 2),
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "vision_result": current_vision,
    })


@app.route('/api/timer', methods=['GET'])
def get_timer():
    """Get timer-specific info"""
    with assistant_lock:
        if not assistant:
            return jsonify({"error": "Assistant not initialized"}), 500

        timer_display = assistant.get_timer_display()

        if assistant.timer_state == TimerState.RUNNING:
            elapsed = time.time() - assistant.timer_start_time - assistant.timer_paused_duration
            remaining = max(0, assistant.timer_duration - elapsed)
        elif assistant.timer_state == TimerState.PAUSED:
            remaining = max(
                0,
                assistant.timer_duration
                - (assistant.timer_pause_time - assistant.timer_start_time - assistant.timer_paused_duration),
            )
        else:
            remaining = assistant.timer_duration

        return jsonify({
            "state": assistant.timer_state.name.lower(),
            "display": timer_display,
            "remaining_seconds": int(remaining),
            "total_seconds": int(assistant.timer_duration),
            "elapsed_seconds": int(max(0, assistant.timer_duration - remaining)),
            "is_finished": assistant.timer_finished,
        })


@app.route('/api/sensors', methods=['GET'])
def get_sensors():
    """Get sensor data"""
    with assistant_lock:
        if not assistant:
            return jsonify({"error": "Assistant not initialized"}), 500

        temp, humidity, aqi, tvoc, eco2 = assistant.sensors.read_environment()

        return jsonify({
            "temperature": round(temp, 2) if temp is not None else None,
            "humidity": round(humidity, 2) if humidity is not None else None,
            "aqi": aqi,
            "tvoc": tvoc,
            "eco2": eco2,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        })


@app.route('/api/work-time', methods=['GET'])
def get_work_time():
    """Get work time tracking info"""
    with assistant_lock:
        if not assistant:
            return jsonify({"error": "Assistant not initialized"}), 500

        current_session = assistant.get_current_session_time()
        total_seconds = assistant.total_work_time + current_session

        hours, remainder = divmod(total_seconds, 3600)
        mins, secs = divmod(remainder, 60)

        display = f"{hours:02d}:{mins:02d}:{secs:02d}"

        return jsonify({
            "total_seconds": int(total_seconds),
            "display": display,
            "hours": int(hours),
            "minutes": int(mins),
            "seconds": int(secs),
            "session_active": assistant.session_start_time is not None,
            "current_session_seconds": int(current_session),
        })


@app.route('/api/command', methods=['POST', 'OPTIONS'])
def send_command():
    """Send a command to the assistant"""
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        return '', 200

    try:
        data = request.get_json()
        command = data.get('command')

        if not command:
            return jsonify({"success": False, "message": "No command provided"}), 400

        with assistant_lock:
            if not assistant:
                return jsonify({"error": "Assistant not initialized"}), 500

            # Execute command
            if command == "start_timer":
                assistant.start_work_session()
                assistant.start_timer()
                message = "Timer started"
            elif command == "pause_timer":
                assistant.pause_timer()
                message = "Timer paused"
            elif command == "room_temp":
                assistant.announce_environment()
                message = "Environment announced"
            elif command == "work_timer":
                work_time_text = assistant.get_work_time_for_tts()
                assistant.tts.speak(f"Je hebt gewerkt voor {work_time_text}")
                message = f"Work time announced: {work_time_text}"
            else:
                return jsonify({"success": False, "message": f"Unknown command: {command}"}), 400

        # Build status response
        status_data = {
            "timer_state": assistant.timer_state.name.lower(),
            "timer_display": assistant.get_timer_display(),
            "work_time_display": assistant.get_total_work_time_display(),
            "last_command": command,
            "last_confidence": getattr(assistant, 'last_confidence', 0),
        }

        return jsonify({
            "success": True,
            "message": message,
            "status": status_data,
        }), 200

    except Exception as e:
        print(f"Command error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/vision', methods=['POST', 'OPTIONS'])
def update_vision():
    """Update vision model output for dashboard display"""
    if request.method == 'OPTIONS':
        return '', 200

    try:
        data = request.get_json() or {}
        # Example expected payload: { "attention_state": "...", "center_status": "...", ... }
        with vision_lock:
            global vision_result
            vision_result = {
                "data": data,
                "updated_at": datetime.utcnow().isoformat() + "Z",
            }

        return jsonify({"success": True}), 200

    except Exception as e:
        print(f"Vision hook error: {e}")
        return jsonify({"success": False, "message": str(e)}), 500


# ============================================================================
# BACKGROUND ASSISTANT THREAD
# ============================================================================

def run_assistant():
    """Run the SmartAssistant in background thread"""
    global assistant
    try:
        assistant = SmartAssistant()

        print("\n" + "=" * 60)
        print("Smart Voice Assistant Started (with API)")
        print("=" * 60)
        print("API Server: http://localhost:5000")
        print("Commands:")
        print(" 'start_timer' - Start or resume 50-minute timer")
        print(" 'pause_timer' - Pause timer")
        print(" 'room_temp' - Check temperature & air quality")
        print(" 'work_timer' - Show total work time")
        print("\nAir quality is checked automatically every 30 seconds")
        print("Press CTRL+C to stop\n")

        # Main listening loop
        try:
            while True:
                # Check if timer finished
                assistant.check_timer_finished()

                # Auto-check air quality
                assistant.check_and_announce_air_quality(force=False)

                # Listen for command
                label, score = assistant.recognize_command()

                if label is not None:
                    # Store last command for API
                    assistant.last_command = label
                    assistant.last_confidence = score

                    assistant.process_command(label, score)

                # Show status (only in terminal, not blocking)
                print(f" {assistant.get_timer_display()} | {assistant.get_total_work_time_display()}")
                print()

        except KeyboardInterrupt:
            print("\nAssistant stopped")
            assistant.stop_timer()
            assistant.end_work_session()

    except Exception as e:
        print(f"Assistant error: {e}")
        import traceback
        traceback.print_exc()


# ============================================================================
# MAIN
# ============================================================================

def main():
    # Start assistant in background thread
    assistant_thread = threading.Thread(target=run_assistant, daemon=True)
    assistant_thread.start()

    # Give assistant time to initialize
    time.sleep(2)

    # Start Flask server
    print("\nStarting Flask API server on port 5000...")
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)


if __name__ == '__main__':
    main()
