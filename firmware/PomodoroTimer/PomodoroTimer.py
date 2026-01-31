import time
import threading

# Timerstatus
paused = False
skip = False

def countdown(minutes, phase_name=""):
    """Aftellende timer in de console"""
    global paused, skip
    total_seconds = minutes * 60
    while total_seconds > 0:
        if skip:
            skip = False
            break
        if not paused:
            mins, secs = divmod(total_seconds, 60)
            print(f"{phase_name} {mins:02d}:{secs:02d}", end='\r')
            time.sleep(1)
            total_seconds -= 1
        else:
            time.sleep(0.2)
    print(f"{phase_name} 00:00")

def control():
    """Luistert naar gebruiker input voor pauze of skip"""
    global paused, skip
    while True:
        command = input().lower()
        if command == 'p':
            paused = not paused
            status = "pauze" if paused else "doorgaan"
            print(f"\nTimer {status}")
        elif command == 's':
            skip = True
            print("\nTimer overgeslagen!")

def pomodoro():
    """Hoofd Pomodoro logica"""
    work_minutes = int(input("Hoeveel minuten wil je werken? "))
    short_break = int(input("Hoeveel minuten korte pauze? "))
    long_break = int(input("Hoeveel minuten lange pauze? "))
    cycles = int(input("Aantal Pomodoro-cycli? "))

    # Start control thread
    threading.Thread(target=control, daemon=True).start()

    for i in range(1, cycles + 1):
        print(f"\nPomodoro {i}: Werk")
        countdown(work_minutes, "Werk")

        if i % cycles == 0:
            print(f"\nLange pauze")
            countdown(long_break, "Pauze")
        else:
            print(f"\nKorte pauze")
            countdown(short_break, "Pauze")

    print("\nAlle Pomodoro-cycli voltooid! Goed gedaan!")

# Start de timer
pomodoro()
