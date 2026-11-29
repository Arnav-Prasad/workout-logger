import os
import sys
import argparse
import pandas as pd
from datetime import date

CSV_PATH = "data/workouts.csv"
COLUMNS = ["date", "exercise", "set_num", "weight", "reps", "overload"]


def ensure_csv():
    # A fresh clone may not have the data folder or the CSV yet, so create them
    # with just a header row instead of crashing on the first command
    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
    if not os.path.exists(CSV_PATH):
        pd.DataFrame(columns=COLUMNS).to_csv(CSV_PATH, index=False)


def load_history():
    ensure_csv()
    try:
        return pd.read_csv(CSV_PATH)
    except pd.errors.EmptyDataError:
        # A completely empty file (no header) can't be parsed, so reset it
        # to a header-only CSV rather than failing
        pd.DataFrame(columns=COLUMNS).to_csv(CSV_PATH, index=False)
        return pd.DataFrame(columns=COLUMNS)
    except pd.errors.ParserError:
        print(f"Could not read {CSV_PATH}: the file is not valid CSV")
        sys.exit(1)


def save_set(session_date, exercise, set_num, weight, reps):
    # The overload flag starts empty because a set isn't judged until compare runs
    ensure_csv()
    entry = pd.DataFrame(columns=COLUMNS,
                         data=[[session_date, exercise, set_num, weight, reps, None]])
    entry.to_csv(CSV_PATH, mode="a", header=False, index=False)


def cmd_log(args):
    if not args.exercise.strip() or args.set_num <= 0 or args.weight < 0 or args.reps <= 0:
        print("Invalid information")
        return

    # Names are normalized so "Bench Press" and "bench press " count as one exercise
    name = args.exercise.strip().lower()
    # ISO dates (YYYY-MM-DD) sort correctly as plain text
    today = date.today().isoformat()

    # Sets must be logged in order. Comparison matches set 1 to set 1, set 2 to set 2, etc.
    df = load_history()
    today_sets = df[(df["exercise"] == name) & (df["date"] == today)]
    expected = len(today_sets) + 1

    if args.set_num != expected:
        print(f"Next set for {name} today is set {expected}")
        return

    save_set(today, name, args.set_num, args.weight, args.reps)
    print("Set logged")


def cmd_history(args):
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
    name = args.exercise.strip().lower()
    full = load_history()
    df = full[full["exercise"] == name]

    dates = sorted(df["date"].unique())
    if len(dates) < 2:
        print("Too few sessions")
        return

    prev_date, curr_date = dates[-2], dates[-1]
    prev = get_session(df, name, prev_date)
    curr = get_session(df, name, curr_date)

    # An inner merge on set_num keeps only sets that exist in both sessions, enforcing
    # the rule that adding extra sets is not progressive overload
    paired = pd.merge(prev, curr, on="set_num", suffixes=("_prev", "_curr"))

    if paired.empty:
        print("No matching sets to compare")
        return

    paired["overload"] = paired.apply(set_overloaded, axis=1)

    print(f"{name}: {prev_date} vs {curr_date}")
    for _, row in paired.iterrows():
        verdict = "overload" if row["overload"] else "no overload"
        print(f"Set {row['set_num']}: {row['weight_prev']} x {row['reps_prev']} "
              f"-> {row['weight_curr']} x {row['reps_curr']}   {verdict}")

    save_overload_flags(full, name, curr_date, paired)

    print(f"Top weight: {top_weight(prev)} -> {top_weight(curr)}")
    # Total volume is not used in the verdict for overload because adding sets
    # would inflate volume without overload
    print(f"Total volume: {add_set_volume(prev)['volume'].sum()} -> "
          f"{add_set_volume(curr)['volume'].sum()}")

    # One improved set is enough for the session to count as progress
    if paired["overload"].any():
        print("Progressive overload has been achieved")
    else:
        print("Progressive overload has not been achieved")


def save_overload_flags(full, name, session_date, paired):
    # Write back to the full history, not the filtered copy, so other
    # exercises aren't dropped from the file
    # The column is empty (NaN, a float) until flags exist, so convert it to
    # object first; otherwise pandas warns when True/False is stored in it
    full["overload"] = full["overload"].astype("object")
    for _, row in paired.iterrows():
        match = ((full["exercise"] == name) &
                 (full["date"] == session_date) &
                 (full["set_num"] == row["set_num"]))
        full.loc[match, "overload"] = row["overload"]
    full.to_csv(CSV_PATH, index=False)


def cmd_e1rm(args):
    name = args.exercise.strip().lower()
    df = load_history()
    df = df[df["exercise"] == name]

    if df.empty:
        print("No sessions found")
        return

    # Use the latest session so the estimate reflects current strength,
    # not an all-time best that could be months old
    latest = sorted(df["date"].unique())[-1]
    session = get_session(df, name, latest)

    # The best set gives the highest estimate, it isn't always set 1
    best = max(estimate_1rm(row["weight"], row["reps"]) for _, row in session.iterrows())
    print(f"{name} estimated 1RM ({latest}): {best:.1f}")


def add_set_volume(df):
    # Copy first so callers' DataFrames aren't modified behind their back
    df = df.copy()
    df["volume"] = df["weight"] * df["reps"]
    return df


def get_session(df, exercise, session_date):
    # Sorted by set number so sets line up in order when sessions are compared
    session = df[(df["exercise"] == exercise) & (df["date"] == session_date)]
    return session.sort_values("set_num")


def top_weight(df):
    return df["weight"].max()


def set_overloaded(row):
    # A heavier weight always counts, even with fewer reps, since moving up in
    # load is the main form of progression. More reps only count at the same
    # weight, dropping weight for more reps is not treated as overload
    if row["weight_curr"] > row["weight_prev"]:
        return True
    if row["weight_curr"] == row["weight_prev"] and row["reps_curr"] > row["reps_prev"]:
        return True
    return False


def estimate_1rm(weight, reps):
    # Epley formula. A 1-rep set is already a true max.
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

    history_parser = subparsers.add_parser("history", help="Show past sets")
    history_parser.add_argument("--exercise")
    history_parser.add_argument("--date")
    history_parser.set_defaults(func=cmd_history)

    compare_parser = subparsers.add_parser("compare", help="Compare the last two sessions")
    compare_parser.add_argument("exercise")
    compare_parser.set_defaults(func=cmd_compare)

    e1rm_parser = subparsers.add_parser("e1rm", help="Show estimated one-rep max from the latest session")
    e1rm_parser.add_argument("exercise")
    e1rm_parser.set_defaults(func=cmd_e1rm)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()