from flask import Flask, Response
from ics import Calendar, Event
from datetime import datetime

app = Flask(__name__)

# Simpele "database" (lijst met afspraken)
afspraken = [
    {"titel": "Wiskunde", "start": "2025-10-07 08:00", "einde": "2025-10-07 10:00", "locatie": "Lokaal B102"},
    {"titel": "Projectmeeting", "start": "2025-10-08 13:00", "einde": "2025-10-08 14:00", "locatie": "Teams"}
]

@app.route("/ical")
def ical_feed():
    cal = Calendar()
    for afspraak in afspraken:
        e = Event()
        e.name = afspraak["titel"]
        e.begin = datetime.strptime(afspraak["start"], "%Y-%m-%d %H:%M")
        e.end = datetime.strptime(afspraak["einde"], "%Y-%m-%d %H:%M")
        e.location = afspraak["locatie"]
        cal.events.add(e)

    return Response(str(cal), mimetype="text/calendar")

if __name__ == "__main__":
    app.run(debug=True)
