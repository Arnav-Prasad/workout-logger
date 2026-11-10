import os
import pandas as pd

CSV_PATH = "data/workouts.csv"
COLUMNS = ["date", "exercise", "set", "weight", "reps", "overload"]

def load_history():
    # If the file doesn't exist yet, return an empty DataFrame with COLUMNS
    # Otherwise, read the CSV into a DataFrame and return it
    if not os.path.exists(CSV_PATH):
        pd.DataFrame(columns=COLUMNS).to_csv(CSV_PATH, index=False)
    try:
        log = pd.read_csv(CSV_PATH)
    except FileNotFoundError:
        log = pd.DataFrame(columns=COLUMNS)
        log.to_csv(CSV_PATH)

    return log

def save_set(date, exercise, set_num, weight, reps):
    # Build a one-row DataFrame from the arguments (overload left empty)
    # Append it to the CSV, writing the header only if the file is new
    if not os.path.exists(CSV_PATH):
        pd.DataFrame(columns=COLUMNS).to_csv(CSV_PATH, index=False)
    entry = pd.DataFrame(columns=COLUMNS,
                         data=[[date, exercise.lower(), set_num, weight, reps, None]])
    entry.to_csv(CSV_PATH, 
                mode='a', 
                header=False,
                index=False)

# tests (ignore)
# if __name__ == "__main__":
#     save_set("2026-11-12", "Bench Press", 1, 185, 8)
#     save_set("2026-11-12", "bench press ", 2, 185, 7)
#     print(load_history())