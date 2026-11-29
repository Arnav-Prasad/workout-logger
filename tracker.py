import os
import pandas as pd
import argparse
from datetime import date

CSV_PATH = "data/workouts.csv"
COLUMNS = ["date", "exercise", "set_num", "weight", "reps", "overload"]

def load_history():
    # If the file doesn't exist yet, return an empty DataFrame with COLUMNS
    # Otherwise, read the CSV into a DataFrame and return it
    os.makedirs("data", exist_ok=True)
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
                         data=[[date, exercise.strip().lower(), set_num, weight, reps, None]])
    entry.to_csv(CSV_PATH, 
                mode='a', 
                header=False,
                index=False)

def cmd_log(args):
    # Validate the arguments, then call save_set()
    # Sets must be logged in order: the next set is one more than today's count
    # Output "Set logged"
    if not args.exercise.strip() or args.set_num <= 0 or args.weight < 0 or args.reps <= 0:
        print("Invalid information")
        return
    
    name = args.exercise.strip().lower()
    today = date.today().isoformat()

    df = load_history()
    today_sets = df[(df["exercise"] == name) & (df["date"] == today)]
    expected = len(today_sets) + 1

    if args.set_num != expected:
        print(f"Next set for {name} today is set {expected}")
        return

    save_set(date.today(),
        args.exercise,
        args.set_num,
        args.weight,
        args.reps)
    print("Set logged")

def cmd_history(args):
    # Load the history using load_history()
    # If args.exercise is given, normalize and filter rows to it
    # If args.date is given, filter rows to that date
    df = load_history()
    if args.exercise is not None:
        name = args.exercise.strip().lower()
        df = df[df["exercise"] == name]

    if args.date is not None:
        df = df[df["date"] == args.date]

    if df.empty:
        print("No sessions found")
    else:
        print(df.to_string(index=False))

def cmd_compare(args):
    # Compare the two most recent instances of args.exercise
    # If fewer than 2, print "Too few sessions"
    full = load_history()
    df = full[full["exercise"] == args.exercise.strip().lower()]
    dates = sorted(df["date"].unique())
    if len(dates) < 2:
        print("Too few sessions")
        return
    
    prev = get_session(df, args.exercise.strip().lower(), dates[-2])
    curr = get_session(df, args.exercise.strip().lower(), dates[-1])
    paired = pd.merge(prev, curr, on="set_num", suffixes=("_prev", "_curr"))

    if paired.empty:
        print("No matching sets to compare")
        return

    paired["overload"] = paired.apply(set_overloaded, axis=1)

    print(f"{args.exercise.strip().lower()}: {dates[-2]} vs {dates[-1]}")
    
    full["overload"] = full["overload"].astype("object") # Convert to None/NaN
    for _, row in paired.iterrows():
        print(f"Set {row['set_num']}: {row['weight_prev']} x {row['reps_prev']} " +
              f"-> {row['weight_curr']} x {row['reps_curr']}")
        match = ((full["exercise"] == args.exercise.strip().lower()) & 
                 (full["date"] == dates[-1]) & 
                 (full["set_num"] == row["set_num"]))
        full.loc[match, "overload"] = row["overload"]
    full.to_csv(CSV_PATH, index=False)

    print(f"Top weight: {top_weight(prev)} -> {top_weight(curr)}")
    print(f"Total volume: {sum(add_set_volume(prev)['volume'])} -> {sum(add_set_volume(curr)['volume'])}")
    if paired["overload"].any():
        print("Progressive overload has been achieved")
    else:
        print("Progressive overload has not been achieved")

def cmd_e1rm(args):
    # Print the best estimated one-rep max for each session of an exercise
    df = load_history()
    df = df[df["exercise"] == args.exercise.strip().lower()]

    if df.empty:
        print("No sessions found")
        return

    latest = sorted(df["date"].unique())[-1]
    session = get_session(df, args.exercise.strip().lower(), latest)

    best = max(estimate_1rm(row["weight"], row["reps"]) for _, row in session.iterrows())
    print(f"{args.exercise.strip().lower()} estimated 1RM ({latest}): {best:.1f}")

def add_set_volume(df):
    # Add a "volume" column equal to weight * reps for each row
    # Return the resultant DataFrame
    df = df.copy()
    df["volume"] = df["weight"] * df["reps"]
    return df

def get_session(df, exercise, date):
    # Return only the rows for this exercise on this date
    # DataFrame is sorted by set_num
    df = df[(df["exercise"] == exercise) & (df["date"] == date)]
    return df.sort_values("set_num")
    
def top_weight(df):
    # Return top weight in df
    return df["weight"].max()

def set_overloaded(df):
    # Return whether df has overload or not
    if df["weight_curr"] > df["weight_prev"]:
        return True
    if df["weight_curr"] == df["weight_prev"] and df["reps_curr"] > df["reps_prev"]:
        return True
    return False

def estimate_1rm(weight, reps):
    # Epley formula
    # A 1-rep set is already a true max
    if reps == 1:
        return weight
    return weight * (1 + reps / 30)

def main():
    parser = argparse.ArgumentParser(description="Workout Logger")
    subparsers = parser.add_subparsers(dest="command", required=True)

    log_parser = subparsers.add_parser("log", help="Log a set")
    log_parser.add_argument("exercise")
    log_parser.add_argument("set_num", type=int)
    log_parser.add_argument("weight", type=float)
    log_parser.add_argument("reps", type=int)
    log_parser.set_defaults(func=cmd_log)

    history_parser = subparsers.add_parser("history", help="Load session history")
    history_parser.add_argument("--exercise")
    history_parser.add_argument("--date")
    history_parser.set_defaults(func=cmd_history)

    compare_parser = subparsers.add_parser("compare", help="Compare the last two sessions")
    compare_parser.add_argument("exercise")
    compare_parser.set_defaults(func=cmd_compare)

    e1rm_parser = subparsers.add_parser("e1rm", help="Show estimated one-rep max per session")
    e1rm_parser.add_argument("exercise")
    e1rm_parser.set_defaults(func=cmd_e1rm)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()