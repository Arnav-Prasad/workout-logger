# Workout Logger

A command-line tool for logging workouts and tracking progressive overload from session to session.

## The Problem

Progressive overload (gradually increasing load, repetitions, or achieving better form over time) is the primary driver of muscular hypertrophy, and lifters ensure they achieve it mainly through tracking their workouts and looking at general trends. Current tracking apps make it hard to see whether you've actually beaten your previous session, and their limited exercise selection makes it challenging to log the variations that many lifters use. Due to these flaws, many lifters end up stalling progression.

## How It Works

Version 1.0 (MVP) does 4 things:
- **Log a set:** record any exercise, set number, weight, and reps from the command line
- **Save and load history:** every set is stored as a row in a CSV file
- **Compare sessions:** compare an exercise's most recent session to the previous one
- **Flag progressive overload:** save whether overload was achieved and print the result

**How progressive overload is measured:** Each set is compared to the matching set from the previous session of the same exercise. A set counts as progressive overload if its weight or reps increased compared to the matching set from the previous session. Adding extra sets does not count. A session achieves progressive overload if at least one set does.

![System diagram](docs/WorkoutLoggerSystemDiagramCS193.png)

![Eisenhower matrix](docs/WorkoutLoggerEisenhowerMatrixCS193.png)

## Usage

```bash
pip install -r requirements.txt

# Log a set: exercise, set number, weight, reps
python tracker.py log "bench press" 1 185 8

# View past sets, optionally filtered
python tracker.py history --exercise "bench press" --date 2026-11-29

# Compare the last two sessions of an exercise
python tracker.py compare "bench press"

# Calculate your one rep max
python tracker.py e1rm "bench press"
```

## Future Plans

- [x] Estimated one-rep max calculation
- [ ] Log rest times / built-in rest stopwatch
- [ ] Progress charts per exercise

## Tech Stack

- **Language:** Python
- **Libraries:** pandas, argparse, datetime, matplotlib (post-MVP)
- **Data storage:** CSV file (one row per set)
- **Other tools:** Git and GitHub
