# My Planner - Flask Application

This simple planner application allows you to add, delete, and export
appointments as an iCal feed. The app is built with Python, Flask,
SQLite, and the `ics` module.

------------------------------------------------------------------------

## Requirements

-   Python 3.7 or higher
-   Pip (Python package manager)

### Required Python Packages

The app uses the following packages:

-   Flask
-   ics
-   sqlite3 (included with Python)

You can install the packages with:

``` bash
pip install Flask ics
```

------------------------------------------------------------------------

## Files

-   `app.py`: Main application file containing the Flask code.
-   `planner.db`: SQLite database file (automatically created on first
    run).

------------------------------------------------------------------------

## Database Initialization

The application automatically initializes the database at startup if it
doesn't exist yet. No separate setup is required.

The database contains one table:

  ------------------------------------------------------------------------
  Column                Type            Description
  --------------------- --------------- ----------------------------------
  id                    INTEGER PRIMARY Unique ID for the appointment
                        KEY             
                        AUTOINCREMENT   

  title                 TEXT            Title of the appointment

  start                 TEXT            Start date and time (YYYY-MM-DD
                                        HH:MM)

  end                   TEXT            End date and time (YYYY-MM-DD
                                        HH:MM)

  location              TEXT            Location of the appointment
  ------------------------------------------------------------------------

------------------------------------------------------------------------

## Starting the Application

Start the Flask application by running the following command:

``` bash
python app.py
```

By default, the application runs on <http://127.0.0.1:5000> in debug
mode.

------------------------------------------------------------------------

## Usage

1.  **Add a new appointment**
    -   Go to the home page `/`.\
    -   Enter title, start time, end time, and location.\
    -   Click "Add".
2.  **View appointments**
    -   On the home page, you'll see a list of all appointments.\
    -   Click "Delete" to remove an appointment.
3.  **iCal Feed**
    -   Go to `/ical` to generate an iCal feed of all appointments.\
    -   This URL can be used in calendar apps such as Google Calendar or
        Outlook.

------------------------------------------------------------------------

## Example URLs

-   Home page: <http://127.0.0.1:5000/>
-   iCal feed: <http://127.0.0.1:5000/ical>

------------------------------------------------------------------------

## Notes

-   Dates must be entered in the format `YYYY-MM-DD HH:MM`.
-   The application runs locally and uses a SQLite database
    (`planner.db`).
-   For production use, it's recommended to disable debug mode and use a
    production web server such as Gunicorn.
