# Smart Assistant + Planner Integration

Complete setup guide voor je geïntegreerde Smart Assistant en Planner systeem met web dashboard.

---

## Inhoudsopgave

1. [Quick Start](#-quick-start)
2. [Bestandsbeschrijving](#-bestandsbeschrijving)
3. [Installatie](#-installatie)
4. [Hoe te runnen](#-hoe-te-runnen)
5. [API Endpoints](#-api-endpoints)
6. [Troubleshooting](#-troubleshooting)
7. [Architectuur](#-architectuur)

---

## Quick Start

### Voor haastige mensen (5 minuten)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Terminal 1 - Start Smart Assistant API
cd firmware/Speech/src
python3.10 smart_assistant_api.py

# 3. Terminal 2 - Start Planner
cd planner
python3.10 planner.py

# 4. Open dashboard in browser
# Double-click: unified_dashboard.html
# OF: file:///path/to/unified_dashboard.html
```

**Klaar!**

---

## Bestandsbeschrijving

### **1. smart_assistant_api.py**
**Locatie:** `firmware/Speech/src/smart_assistant_api.py`

**Wat doet het:**
- Flask server op **poort 5000**
- Wrapper rond je bestaande `SmartAssistant` class
- Draait SmartAssistant in aparte thread (non-blocking)
- Exposeert REST API endpoints

**Features:**
- Timer management
- Sensor monitoring
- Voice commands
- Work time tracking
- Thread-safe operations

**Je hoeft er niks aan te veranderen** - het importeert automatisch je `SmartAssistant` klasse.

---

### **2. planner.py**
**Locatie:** `planner/planner.py`

**Wat doet het:**
- Flask appointment manager op **poort 5001**
- SQLite database (auto-created: `planner.db`)
- Web interface + API
- iCal export voor kalender apps

**Features:**
- Voeg afspraken toe
- Bekijk alle afspraken
- Bekijk vandaag's afspraken
- Verwijder afspraken
- Export naar iCal format

---

### **3. unified_dashboard.html**
**Locatie:** Root folder

**Wat doet het:**
- Single-file web interface
- Real-time dashboard
- Combines beide servers
- Mobile responsive

**Features:**
- Live timer display
- Sensor readings (temperatuur, humidity, etc.)
- Work time tracking
- Appointment management
- Connection status indicator
- Beautiful gradient UI

**Hoe te openen:**
- Double-click het bestand
- OF: Sleep naar browser
- OF: `file:///absolute/path/to/unified_dashboard.html`

---

### **4. requirements.txt**
**Locatie:** Root folder

**Bevat:**
```
flask==2.3.3
flask-cors==4.0.0
ics==0.7
torch>=1.9.0
numpy>=1.21.0
librosa>=0.9.2
soundfile>=0.12.1
sounddevice>=0.4.5
```

**Install:**
```bash
pip install -r requirements.txt
```

---

## Installatie

### **Stap 1: Download bestanden**

Je hebt al gekregen:
-  `smart_assistant_api.py`
-  `planner.py`
-  `unified_dashboard.html`
-  `requirements.txt`

Plaats ze in de juiste folders:
```
your-project/
├── firmware/Speech/src/
│   └── smart_assistant_api.py    
│
├── planner/
│   └── planner.py                
│
└── unified_dashboard.html         
└── requirements.txt               
```

### **Stap 2: Installeer Python dependencies**

```bash
pip install -r requirements.txt
```

**Dit installeert:**
- Flask (web server)
- Flask-CORS (cross-origin requests)
- ics (iCal export)
- Plus je bestaande dependencies (torch, numpy, etc.)

### **Stap 3: Verifieer je SmartAssistant**

Zorg dat je bestaande bestanden aanwezig zijn:
```
firmware/Speech/src/
├── smart_assistant.py      
├── train.py                
└── models/
    └── kws_cnn.pt          
```

---

##  Hoe te runnen
### Handmatig (3 terminals)**

**Terminal 1 - Smart Assistant API:**
```bash
cd firmware/Speech/src
python3.10 smart_assistant_api.py
```

Output:
```
============================================================
Smart Voice Assistant Started (with API)
============================================================
API Server: http://localhost:5000
Commands:
 'start_timer' - Start or resume 50-minute timer
 'pause_timer' - Pause timer
 'room_temp' - Check temperature & air quality
 'work_timer' - Show total work time

Air quality is checked automatically every 30 seconds
Press CTRL+C to stop
```

**Terminal 2 - Planner:**
```bash
cd planner
python3.10 planner.py
```

Output:
```
============================================================
 Planner Server Started
============================================================
Web Interface: http://127.0.0.1:5001
iCal Feed: http://127.0.0.1:5001/ical

API Endpoints:
 GET  /api/afspraken           → Alle afspraken
 POST /api/afspraken           → Voeg afspraak toe
 GET  /api/afspraken/vandaag   → Vandaag's afspraken
 DEL  /api/afspraken/<id>      → Verwijder afspraak
============================================================
```

**Terminal 3 (optioneel) - Open dashboard:**
```bash
# Linux
xdg-open unified_dashboard.html

# macOS
open unified_dashboard.html

# Windows
start unified_dashboard.html

# OF: Sleep naar browser
# OF: Ctrl+O in browser en select het bestand
```
---

##  API Endpoints

### **Smart Assistant API (Port 5000)**

#### GET `/api/status`
Full status van je assistant
```bash
curl http://localhost:5000/api/status
```
Response:
```json
{
  "timer_state": "running",
  "timer_display": "00:45:30",
  "timer_remaining_seconds": 2730,
  "work_time_display": "01:23:45",
  "temperature": 22.5,
  "humidity": 55.3,
  "aqi": 45,
  "tvoc": 320,
  "last_command": "start_timer",
  "last_confidence": 0.95,
  "timestamp": "2025-12-24T15:12:00Z"
}
```

#### GET `/api/timer`
Alleen timer info
```bash
curl http://localhost:5000/api/timer
```

#### GET `/api/sensors`
Alleen sensor data
```bash
curl http://localhost:5000/api/sensors
```

#### GET `/api/work-time`
Werk tijd info
```bash
curl http://localhost:5000/api/work-time
```

#### POST `/api/command`
Stuur command
```bash
curl -X POST http://localhost:5000/api/command \
  -H "Content-Type: application/json" \
  -d '{"command": "start_timer"}'
```

**Beschikbare commands:**
- `start_timer` - Start timer
- `pause_timer` - Pause timer
- `room_temp` - Check environment
- `work_timer` - Show work time

#### GET `/api/health`
Health check
```bash
curl http://localhost:5000/api/health
```

---

### **Planner API (Port 5001)**

#### GET `/api/afspraken`
Alle afspraken
```bash
curl http://localhost:5001/api/afspraken
```

#### POST `/api/afspraken`
Voeg afspraak toe
```bash
curl -X POST http://localhost:5001/api/afspraken \
  -H "Content-Type: application/json" \
  -d '{
    "titel": "Werken",
    "start": "2025-12-24 14:00",
    "einde": "2025-12-24 16:00",
    "locatie": "Thuis"
  }'
```

#### GET `/api/afspraken/vandaag`
Vandaag's afspraken
```bash
curl http://localhost:5001/api/afspraken/vandaag
```

#### DELETE `/api/afspraken/{id}`
Verwijder afspraak
```bash
curl -X DELETE http://localhost:5001/api/afspraken/1
```

#### GET `/ical`
iCal export (voor calendars)
```bash
curl http://localhost:5001/ical
```

#### GET `/api/health`
Health check
```bash
curl http://localhost:5001/api/health
```

---

## Troubleshooting

### **Port already in use**

**Linux/macOS:**
```bash
# Find what's using port 5000
lsof -i :5000

# Kill it
kill -9 <PID>

# Or use different port in code
```

**Windows:**
```bash
# Find process
netstat -ano | findstr :5000

# Kill it
taskkill /PID <PID> /F
```

---

### **Module not found errors**

```bash
# Reinstall everything
pip install --upgrade -r requirements.txt

# Or specific modules
pip install flask flask-cors ics
```

---

### **SmartAssistant import error**

**Error:** `ModuleNotFoundError: No module named 'smart_assistant'`

**Oplossing:**
1. Zorg dat `smart_assistant.py` bestaat in `firmware/Speech/src/`
2. Check dat je in de juiste directory bent
3. Verifieer het import path in `smart_assistant_api.py`

---

### **Dashboard shows "offline"**

**Controleert:**
1. Beide servers draaien?
   ```bash
   # Check port 5000
   curl http://localhost:5000/api/health
   
   # Check port 5001
   curl http://localhost:5001/api/health
   ```

2. Firewall blokkeert niet?
   - Windows: Check Windows Defender Firewall
   - Linux: Check UFW/iptables

3. Browser cache leegmaken
   - Ctrl+Shift+Del → Clear cache

4. Browser console errors
   - Press F12 → Console tab

---

### **Planner database error**

```bash
# Delete old database
rm planner/planner.db

# Restart planner - creates new database
python3.10 planner.py
```

---

### **CORS errors**

**Error:** `Access to fetch... has been blocked by CORS policy`

**Oplossing:**
- Flask-CORS is geinstalleerd
- Beide servers draaien
- Browser cache leeg
- Correct poorten (5000, 5001)

---

### **SmartAssistant crashes**

**Check logs in Terminal 1:**
```
Assistant error: [error message]
```

**Controleer:**
1. Zijn je sensoren aangesloten?
2. Werkt je audio-input?
3. Is je model-bestand aanwezig?
4. Python 3.10 used?

---

## Architectuur

```
┌─────────────────────────────────────────────┐
│     unified_dashboard.html (Browser)        │
│  - Real-time UI updates                     │
│  - Buttons & Forms                          │
│  - Connection status                        │
└──────┬─────────────────────┬────────────────┘
       │                     │
    HTTP (fetch)         HTTP (fetch)
       │                     │
       │                     │
   ┌───▼──────────┐     ┌────▼──────────┐
   │  Port 5000   │     │  Port 5001    │
   │              │     │               │
   │ Smart        │     │ Planner       │
   │ Assistant    │     │ (Flask)       │
   │ API (Flask)  │     │               │
   │              │     │ - SQLite DB   │
   │ - Runs your  │     │ - iCal export │
   │   existing   │     └───────────────┘
   │   Assistant  │
   └──────────────┘
        ↓
    SmartAssistant.py
    (Your existing code)
        ↓
    Sensors & Audio
```

---

## Data Flow

```
1. Browser loads dashboard (HTML)
   ↓
2. JavaScript starts polling:
   - Every 1 second: GET /api/status
   - Every 5 seconds: GET /api/afspraken
   ↓
3. User clicks button
   → POST /api/command
   ↓
4. SmartAssistant executes command
   ↓
5. Next poll returns updated status
   ↓
6. UI updates automatically
```

---

## Dashboard Features

### **Links Panel: Voice Assistant**
- Timer display (real-time)
- Start/Resume button
- Pause button
- Work time tracking
- Sensor readings (4 values)
- Announce buttons
- Command confidence scores

### **Rechts Panel: Planner**
- Add new appointment form
- List of all appointments
- Today's appointments
- Delete buttons
- Location support
- Time display

### **Global**
- Connection status indicator
- Success messages
- Error messages
- Mobile responsive
- Beautiful gradient UI

---

## Update & Maintenance

### **Update dependencies**
```bash
pip install --upgrade -r requirements.txt
```

### **Check for updates**
```bash
pip list --outdated
```

### **Clean up**
```bash
# Remove old database if needed
rm planner/planner.db

# Clear Python cache
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete
```

---

## Tips & Tricks

### **Run in background (Linux/macOS)**
```bash
nohup python3.10 smart_assistant_api.py > assistant.log 2>&1 &
nohup python3.10 planner.py > planner.log 2>&1 &

# Check logs
tail -f assistant.log
tail -f planner.log
```

### **Run with auto-restart on crash**
```bash
# Install supervisor
pip install supervisor

# Then configure .conf files
```

### **Monitor resource usage**
```bash
# Top
top

# Or specific process
ps aux | grep python
```
---

## Support

**Als iets niet werkt:**

1. Controleer **Terminal output** - waar is de error?
2. Test **API endpoints** met curl
3. Check **browser console** (F12)
4. Verify **ports** zijn vrij
5. Verify **files** zijn aanwezig
6. Reinstall **dependencies**

```bash
# Full restart
pkill -f "python3.10"
pip install --upgrade -r requirements.txt
# Then restart servers
```

---
