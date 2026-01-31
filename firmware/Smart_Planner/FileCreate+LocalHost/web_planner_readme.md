# My Planner

This project is a **web-based planner** with a dynamic iCal feed. You can add and remove appointments via a web form, and the feed can be imported into calendar apps like Google Calendar or Outlook.

---

## Features

1. **Add appointments:** via a simple web form.
2. **Remove appointments:** using a button next to each appointment.
3. **Generate iCal feed:** all appointments are converted into an iCal file that can be automatically synced in calendar apps.
4. **Database:** appointments are stored in a SQLite database (`planner.db`).

---

## Requirements

- Python 3.x
- Libraries:
  ```bash
  pip install flask ics
  ```

SQLite comes standard with Python, so no separate installation is needed.

---

## Files

- `planner.py` → main script of the application.
- `planner.db` → SQLite database, automatically created on first run.

---

## Usage

1. **Start the server:**
```bash
python planner.py
```

2. **Open the planner:**
- Go to `http://127.0.0.1:5000/` in your browser.

3. **Add appointments:**
- Enter title, start time, end time, and location.
- Click **Add**.

4. **Remove appointments:**
- Click **Remove** next to an appointment.

5. **Use the iCal feed:**
- The feed is available at `http://127.0.0.1:5000/ical`
- Add this URL to Google Calendar or Outlook:
  - **Google Calendar:** Add calendar → From URL → paste feed URL
  - **Outlook:** Open calendar → Add calendar → From Internet → paste feed URL

---

## Technical Explanation

1. **Flask** is used to run a web server and display web pages/forms.
2. **SQLite** stores appointments in a table with columns:
   - id (INTEGER PRIMARY KEY)
   - title (TEXT)
   - start (TEXT, format: `YYYY-MM-DD HH:MM`)
   - end (TEXT, format: `YYYY-MM-DD HH:MM`)
   - location (TEXT)
3. **ics library** converts all appointments into an iCal feed that can be synced with calendar apps.
4. **HTML template** in Flask displays an overview of appointments and a form to add new appointments.

---

## Future Extensions (optional)

- Add recurring appointments (e.g., weekly classes).
- Improved web interface with CSS.
- Hosting on an external server so the feed is always available.
- Extra fields like description, color, or category for appointments.
