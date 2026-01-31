from flask import Flask, request, redirect, render_template_string, Response, jsonify
from flask_cors import CORS
from ics import Calendar, Event
from datetime import datetime
import sqlite3

app = Flask(__name__)
CORS(app)

DB_FILE = "planner.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS afspraken (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titel TEXT,
            start TEXT,
            einde TEXT,
            locatie TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route("/", methods=["GET", "POST"])
def index():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    if request.method == "POST":
        titel = request.form["titel"]
        start = request.form["start"]
        einde = request.form["einde"]
        locatie = request.form["locatie"]
        c.execute(
            "INSERT INTO afspraken (titel, start, einde, locatie) VALUES (?, ?, ?, ?)",
            (titel, start, einde, locatie)
        )
        conn.commit()
        return redirect("/")
    
    c.execute("SELECT * FROM afspraken ORDER BY start")
    afspraken = c.fetchall()
    conn.close()
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Mijn Planner</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            input { padding: 8px; margin: 5px 0; width: 100%; box-sizing: border-box; }
            button { padding: 10px 20px; background: #007bff; color: white; border: none; border-radius: 5px; cursor: pointer; }
            button:hover { background: #0056b3; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; }
            th, td { padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background: #f0f0f0; }
            .delete-btn { background: #dc3545; padding: 5px 10px; color: white; border: none; border-radius: 3px; cursor: pointer; }
            .delete-btn:hover { background: #c82333; }
        </style>
    </head>
    <body>
        <h1>📅 Mijn Planner</h1>
        <h2>Nieuwe afspraak toevoegen</h2>
        <form method="POST">
            <label>Titel:</label>
            <input type="text" name="titel" required>
            <label>Start (YYYY-MM-DD HH:MM):</label>
            <input type="datetime-local" name="start" required>
            <label>Einde (YYYY-MM-DD HH:MM):</label>
            <input type="datetime-local" name="einde" required>
            <label>Locatie:</label>
            <input type="text" name="locatie">
            <button type="submit">Toevoegen</button>
        </form>
        <h2>Huidige afspraken</h2>
        {% if afspraken %}
            <table>
                <tr><th>Titel</th><th>Start</th><th>Einde</th><th>Locatie</th><th>Actie</th></tr>
                {% for af in afspraken %}
                <tr>
                    <td>{{ af[1] }}</td>
                    <td>{{ af[2] }}</td>
                    <td>{{ af[3] }}</td>
                    <td>{{ af[4] }}</td>
                    <td><form method="GET" action="/delete/{{ af[0] }}" style="display:inline;"><button type="submit" class="delete-btn">Verwijderen</button></form></td>
                </tr>
                {% endfor %}
            </table>
        {% else %}
            <p>Geen afspraken gepland.</p>
        {% endif %}
        <h2>iCal feed</h2>
        <p><a href="/ical">Download als iCal</a></p>
    </body>
    </html>
    """
    return render_template_string(html, afspraken=afspraken)

@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM afspraken WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/ical")
def ical():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM afspraken")
    afspraken = c.fetchall()
    conn.close()
    
    cal = Calendar()
    for af in afspraken:
        event = Event(name=af[1], begin=af[2], end=af[3], location=af[4])
        cal.events.add(event)
    
    return Response(str(cal), mimetype="text/calendar")

@app.route('/api/afspraken', methods=['GET'])
def get_afspraken_api():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM afspraken ORDER BY start")
    afspraken = c.fetchall()
    conn.close()
    
    result = [{'id': ap[0], 'titel': ap[1], 'start': ap[2], 'einde': ap[3], 'locatie': ap[4]} for ap in afspraken]
    return jsonify(result)

@app.route('/api/afspraken', methods=['POST'])
def add_afspraak_api():
    try:
        data = request.get_json()
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("INSERT INTO afspraken (titel, start, einde, locatie) VALUES (?, ?, ?, ?)",
                  (data['titel'], data['start'], data['einde'], data['locatie']))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Afspraak toegevoegd'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/afspraken/<int:id>', methods=['DELETE'])
def delete_afspraak_api(id):
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("DELETE FROM afspraken WHERE id = ?", (id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Afspraak verwijderd'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/afspraken/vandaag', methods=['GET'])
def get_afspraken_vandaag():
    vandaag = datetime.now().strftime('%Y-%m-%d')
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM afspraken WHERE DATE(start) = ? ORDER BY start", (vandaag,))
    afspraken = c.fetchall()
    conn.close()
    
    result = [{'id': ap[0], 'titel': ap[1], 'start': ap[2], 'einde': ap[3], 'locatie': ap[4]} for ap in afspraken]
    return jsonify(result)

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'planner'})

if __name__ == '__main__':
    print("\n" + "="*60)
    print("📅 Planner Server Started")
    print("="*60)
    print("Web Interface: http://127.0.0.1:5001")
    print("iCal Feed: http://127.0.0.1:5001/ical")
    print("\nAPI Endpoints:")
    print(" GET  /api/afspraken           → Alle afspraken")
    print(" POST /api/afspraken           → Voeg afspraak toe")
    print(" GET  /api/afspraken/vandaag   → Vandaag's afspraken")
    print(" DEL  /api/afspraken/<id>      → Verwijder afspraak")
    print("="*60 + "\n")
    app.run(host='0.0.0.0', port=5001, debug=False)