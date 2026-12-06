import time
import tkinter as tk
from tkinter import messagebox

# Define intervals in seconds
THIRTY_MINUTES = 30 * 60
TEN_MINUTES = 10 * 60

def show_reminder():
    # Create a hidden root window so the pop-up appears cleanly on top
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)  # Forces the alert above other windows

    # Returns True if 'Yes' is clicked; False if 'No' or the 'X' button is clicked
    drank_water = messagebox.askyesno(
        "Hydration Reminder",
        "Time to drink some water!\n\n"
        "Click YES if you drank water (next reminder in 30 mins).\n"
        "Click NO or close to snooze (remind again in 10 mins)."
    )
    
    root.destroy()
    return drank_water

def main():
    wait_time = THIRTY_MINUTES
    print("Hydration reminder started. Press Ctrl+C in the terminal to stop.")

    try:
        while True:
            time.sleep(wait_time)
            
            if show_reminder():
                print("Great! Next reminder in 30 minutes.")
                wait_time = THIRTY_MINUTES
            else:
                print("Snoozed! Reminding you again in 10 minutes.")
                wait_time = TEN_MINUTES
                
    except KeyboardInterrupt:
        print("\nHydration reminder stopped.")

if __name__ == "__main__":
    main()