import tkinter as tk
from tkinter import messagebox
import time
import threading

class PomodoroTimer:
    def __init__(self, root):
        self.root = root
        self.root.title("Pomodoro Timer")

        # Timer instellingen
        tk.Label(root, text="Werk minuten:").grid(row=0, column=0)
        self.work_entry = tk.Entry(root)
        self.work_entry.grid(row=0, column=1)
        self.work_entry.insert(0, "25")

        tk.Label(root, text="Korte pauze (min):").grid(row=1, column=0)
        self.short_break_entry = tk.Entry(root)
        self.short_break_entry.grid(row=1, column=1)
        self.short_break_entry.insert(0, "5")

        tk.Label(root, text="Lange pauze (min):").grid(row=2, column=0)
        self.long_break_entry = tk.Entry(root)
        self.long_break_entry.grid(row=2, column=1)
        self.long_break_entry.insert(0, "15")

        tk.Label(root, text="Aantal cycli:").grid(row=3, column=0)
        self.cycles_entry = tk.Entry(root)
        self.cycles_entry.grid(row=3, column=1)
        self.cycles_entry.insert(0, "4")

        # Timer display
        self.timer_label = tk.Label(root, text="00:00", font=("Helvetica", 48))
        self.timer_label.grid(row=4, column=0, columnspan=2, pady=20)

        # Knoppen
        self.start_button = tk.Button(root, text="Start", command=self.start_timer_thread)
        self.start_button.grid(row=5, column=0)

        self.pause_button = tk.Button(root, text="Pause", command=self.toggle_pause)
        self.pause_button.grid(row=5, column=1)

        self.skip_button = tk.Button(root, text="Skip", command=self.skip)
        self.skip_button.grid(row=6, column=0, columnspan=2, sticky="we")

        # Timer status
        self.paused = False
        self.skip_flag = False
        self.running = False

    def start_timer_thread(self):
        if not self.running:
            threading.Thread(target=self.run_pomodoro, daemon=True).start()

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_button.config(text="Resume" if self.paused else "Pause")

    def skip(self):
        self.skip_flag = True

    def countdown(self, minutes):
        total_seconds = minutes * 60
        while total_seconds > 0:
            if self.skip_flag:
                self.skip_flag = False
                break
            if not self.paused:
                mins, secs = divmod(total_seconds, 60)
                self.timer_label.config(text=f"{mins:02d}:{secs:02d}")
                time.sleep(1)
                total_seconds -= 1
            else:
                time.sleep(0.1)
        self.timer_label.config(text="00:00")

    def run_pomodoro(self):
        self.running = True
        try:
            work_minutes = int(self.work_entry.get())
            short_break = int(self.short_break_entry.get())
            long_break = int(self.long_break_entry.get())
            cycles = int(self.cycles_entry.get())
        except ValueError:
            messagebox.showerror("Fout", "Voer geldige getallen in!")
            self.running = False
            return

        for i in range(1, cycles + 1):
            self.timer_label.config(text=f"Pomodoro {i} - Werk")
            self.countdown(work_minutes)

            if i % cycles == 0:
                self.timer_label.config(text="Lange pauze")
                self.countdown(long_break)
            else:
                self.timer_label.config(text="Korte pauze")
                self.countdown(short_break)

        messagebox.showinfo("Klaar!", "Alle Pomodoro-cycli voltooid! Goed gedaan!")
        self.running = False

# Start de GUI
root = tk.Tk()
app = PomodoroTimer(root)
root.mainloop()
