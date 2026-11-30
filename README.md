# Workout Logger

A command-line tool for logging workouts and tracking progressive overload from session to session.

## The Problem

Progressive overload (gradually increasing load, repetitions, or achieving better form over time) is the primary driver of muscular hypertrophy, and lifters ensure they achieve it mainly through tracking their workouts and looking at general trends. Current tracking apps make it hard to see whether you've actually beaten your previous session, and their limited exercise selection makes it challenging to log the variations that many lifters use. Due to these flaws, many lifters end up stalling progression.

## How It Works

The tool has four commands:
- **`log`:** record a set (any exercise name, set number, weight, reps) for today. Sets must be logged in order so they can be matched across sessions.
- **`history`:** view past sets, optionally filtered by exercise and/or date
- **`compare`:** compare an exercise's most recent session to the previous one, set by set, flag whether progressive overload was achieved, and save the result to the CSV
- **`e1rm`:** estimate your one-rep max from the best set of your latest session (Epley formula)

**How progressive overload is measured:** each set is compared to the matching set (set 1 vs. set 1, set 2 vs. set 2) from the previous session of the same exercise. A set counts as progressive overload if its weight increased, or if its weight stayed the same and its reps increased. Adding extra sets does not count. A session achieves progressive overload if at least one set does.

![System diagram](docs/WorkoutLoggerSystemDiagramCS193.png)

![Eisenhower matrix](docs/WorkoutLoggerEisenhowerMatrixCS193.png)

## Setup

Requires Python 3.

```bash
git clone https://github.com/Arnav-Prasad/workout-logger
cd workout-logger
pip install -r requirements.txt
```

If `python` isn't found, use `python3` and `pip3` instead.

Workout data is stored in `data/workouts.csv`. The file is created automatically the first time you run a command.

## Usage

```bash
# Log a set for today: exercise, set number, weight, reps
python tracker.py log "bench press" 1 185 8

# View past sets, optionally filtered by exercise and/or date
python tracker.py history --exercise "bench press" --date 2026-11-29

# Compare the last two sessions of an exercise
python tracker.py compare "bench press"

# Estimate your one-rep max from the latest session
python tracker.py e1rm "bench press"
```

### Example

```
$ python tracker.py compare "bench press"
bench press: 2026-11-28 vs 2026-11-29
Set 1: 185.0 x 8 -> 190.0 x 6   overload
Set 2: 185.0 x 7 -> 185.0 x 8   overload
Set 3: 185.0 x 6 -> 175.0 x 10   no overload
Top weight: 185.0 -> 190.0
Total volume: 3885.0 -> 5295.0
Progressive overload has been achieved

$ python tracker.py e1rm "bench press"
bench press estimated 1RM (2026-11-28): 234.3
```

## Demo

[Video walkthrough](https://www.youtube.com/watch?v=1VTYt4MUFUE)

## Roadmap

- [x] Log sets from the command line
- [x] Save and load workout history (CSV)
- [x] Compare sessions set by set
- [x] Flag progressive overload and save the result
- [x] Estimated one-rep max calculation
- [ ] Log rest times / built-in rest stopwatch
- [ ] Progress charts per exercise

## Tech Stack

- **Language:** Python 3
- **Libraries:** pandas (data handling), argparse and datetime (Python standard library)
- **External tools:** none; all data is entered by the user
- **Data storage:** local CSV file (`data/workouts.csv`), one row per set
- **Version control:** Git and GitHub