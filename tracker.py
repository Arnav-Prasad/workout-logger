import os
import pandas as pd
import argparse
from datetime import date

CSV_PATH = "data/workouts.csv"
COLUMNS = ["date", "exercise", "set_num", "weight", "reps", "overload"]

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

def cmd_log(args):
    # Validate the arguments, then call save_set()
    # Output "Set logged"
    if not args.exercise.strip() or args.set_num <= 0 or args.weight < 0 or args.reps <= 0:
        print("Invalid information")
    else:
        save_set(date.today(),
            args.exercise,
            args.set_num,
            args.weight,
            args.reps)
        print("Set logged")

# tests (ignore)
# def main():
#     parser = argparse.ArgumentParser(description="Workout Logger")
#     subparsers = parser.add_subparsers(dest="command", required=True)

#     log_parser = subparsers.add_parser("log", help="Log a set")
#     log_parser.add_argument("exercise")
#     log_parser.add_argument("set_num", type=int)
#     log_parser.add_argument("weight", type=float)
#     log_parser.add_argument("reps", type=int)
#     log_parser.set_defaults(func=cmd_log)

#     args = parser.parse_args()
#     args.func(args)

# if __name__ == "__main__":
#     main()