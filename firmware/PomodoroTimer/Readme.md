# Pomodoro Timer (Python)

A **Pomodoro timer** in Python with two versions:  
1. **Console version** — runs in the terminal, with commands for pause and skip.  
2. **GUI version** — simple interface with buttons and a visual timer.

------------------------------------------------------------------------

## Installation

You only need **Python 3**.  
The GUI version uses **Tkinter**, which comes standard with Python.

``` bash
git clone <repository-url>
cd pomodoro-timer
```

------------------------------------------------------------------------

## 🖥️ Console Version (no UI)

### Starting

``` bash
python pomodoro_console.py
```

### Features

-   Set **work time, short break, long break, and number of cycles** via the terminal.  
-   Timer counts **down** (mm:ss) in the console.  
-   Controls during countdown:
    -   Type `p` + Enter → **pause/resume**  
    -   Type `s` + Enter → **skip to next phase**

### Example

``` text
How many minutes do you want to work? 25
How many minutes for a short break? 5
How many minutes for a long break? 15
Number of Pomodoro cycles? 4

Pomodoro 1: Work
Work 24:59
...
```

------------------------------------------------------------------------

## 🖱️ GUI Version (with Tkinter UI)

### Starting

``` bash
python pomodoro_gui.py
```

### Features

-   **Input fields** for work time, short break, long break, and number of cycles.  
-   **Visual timer** counting down in minutes:seconds.  
-   Buttons:
    -   **Start** → starts the timer  
    -   **Pause/Resume** → pauses or resumes  
    -   **Skip** → jumps directly to the next phase  
-   Notifications when all Pomodoros are completed.

### Screenshot (conceptual)

    Work minutes: [25]
    Short break:  [5]
    Long break:   [15]
    Number of cycles: [4]

            24:59

    [ Start ] [ Pause/Resume ] [ Skip ]

------------------------------------------------------------------------

## 📂 Files

-   `pomodoro_console.py` → console version  
-   `pomodoro_gui.py` → GUI version with Tkinter

------------------------------------------------------------------------

## 📖 About the Pomodoro Technique

-   **25 minutes** of focused work  
-   **5-minute break** (short break)  
-   After **4 Pomodoros** → a longer break of **15 minutes**

