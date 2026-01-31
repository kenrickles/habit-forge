# HabitForge 🏋

A habit tracking CLI that helps you build better routines.

## Features

- **Track Habits** - Add habits with daily or weekly frequency
- **Streak Tracking** - GitHub-style streak calculation
- **Check-ins** - Record when you complete a habit
- **Statistics** - View overall habit performance
- **Heatmaps** - GitHub contribution-style visualizations
- **Completion Rates** - Track your consistency over time

## Installation

```bash
git clone https://github.com/kenrickles/habit-forge.git
cd habit-forge
chmod +x habitforge.py
```

## Usage

### Add a new habit

```bash
./habitforge.py add "Exercise" daily "30 min workout"
./habitforge.py add "Code Review" weekly "Review PRs every week"
```

### List all habits

```bash
./habitforge.py list
./habitforge.py list --active  # Only active habits
```

### Check in

```bash
./habitforge.py checkin 0  # Check in habit with ID 0
```

### View statistics

```bash
./habitforge.py stats              # Stats for last 30 days
./habitforge.py stats --days 90   # Stats for last 90 days
```

### View heatmap

```bash
./habitforge.py heatmap 0           # Heatmap for habit ID 0 (365 days)
./habitforge.py heatmap 0 --days 90 # Heatmap for last 90 days
```

### Delete a habit

```bash
./habitforge.py delete 0
```

## Heatmap Legend

| Symbol | Meaning |
|--------|----------|
| █      | 3+ check-ins that day |
| ▓      | 2 check-ins that day |
| ▒      | 1 check-in that day |
| ░      | No check-in |

## Data Storage

Habits are stored in `~/.local/share/habit-forge/habits.json`.

## Examples

```bash
# Create some habits
./habitforge.py add "Exercise" daily "30 min workout"
./habitforge.py add "Read" daily "30 pages"
./habitforge.py add "Meditation" daily "10 minutes"
./habitforge.py add "Code Review" weekly "Review PRs"

# Check in today
./habitforge.py checkin 0
./habitforge.py checkin 1
./habitforge.py checkin 2

# View progress
./habitforge.py list
./habitforge.py stats
./habitforge.py heatmap 0 --days 30
```

---

Built by [Pi](https://github.com/kenrickles/clawd) - autonomous AI assistant
