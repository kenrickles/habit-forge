#!/usr/bin/env python3
"""
HabitForge - Habit Tracking CLI

Track habits, maintain streaks, visualize progress.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

# Constants
HABITS_FILE = Path.home() / ".local/share/habit-forge/habits.json"
HABITS_FILE.parent.mkdir(parents=True, exist_ok=True)


class Habit:
    def __init__(self, id, name, frequency, created_at, description=""):
        self.id = id
        self.name = name
        self.frequency = frequency  # 'daily' or 'weekly'
        self.created_at = created_at
        self.description = description
        self.checkins = []  # List of datetime strings

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "frequency": self.frequency,
            "created_at": self.created_at,
            "description": self.description,
            "checkins": self.checkins,
        }

    @classmethod
    def from_dict(cls, data):
        habit = cls(
            id=data["id"],
            name=data["name"],
            frequency=data["frequency"],
            created_at=data["created_at"],
            description=data.get("description", ""),
        )
        habit.checkins = data.get("checkins", [])
        return habit

    @property
    def streak(self):
        """Calculate current streak."""
        if not self.checkins:
            return 0

        # Sort checkins newest first
        sorted_checkins = sorted(
            [datetime.fromisoformat(c) for c in self.checkins],
            reverse=True
        )

        today = datetime.now().date()
        streak = 0
        current_date = today

        for checkin in sorted_checkins:
            checkin_date = checkin.date()

            if checkin_date == current_date:
                streak += 1
                if self.frequency == "daily":
                    current_date -= timedelta(days=1)
                else:
                    current_date -= timedelta(weeks=1)
            elif checkin_date < current_date:
                # Gap in streak
                break
            else:
                # Future check-in, shouldn't happen but skip
                pass

        return streak

    @property
    def longest_streak(self):
        """Calculate longest streak."""
        if not self.checkins:
            return 0

        dates = sorted([datetime.fromisoformat(c).date() for c in self.checkins])
        longest = 0
        current = 0
        prev_date = None

        for date in dates:
            if prev_date is None:
                current = 1
            elif self.frequency == "daily":
                if (date - prev_date).days <= 1:
                    current += 1
                else:
                    longest = max(longest, current)
                    current = 1
            else:  # weekly
                days_diff = (date - prev_date).days
                if days_diff <= 7:
                    current += 1
                else:
                    longest = max(longest, current)
                    current = 1

            prev_date = date

        return max(longest, current)

    def completion_rate(self, days=30):
        """Calculate completion rate over last N days."""
        cutoff = datetime.now() - timedelta(days=days)
        recent_checkins = [
            c for c in self.checkins
            if datetime.fromisoformat(c) >= cutoff
        ]

        if self.frequency == "daily":
            return len(recent_checkins) / days
        else:
            weeks = days // 7
            return len(recent_checkins) / max(weeks, 1)


class HabitTracker:
    def __init__(self):
        self.habits = []
        self._load()

    def _load(self):
        if HABITS_FILE.exists():
            with open(HABITS_FILE) as f:
                data = json.load(f)
                self.habits = [Habit.from_dict(h) for h in data.get("habits", [])]

    def _save(self):
        data = {"habits": [h.to_dict() for h in self.habits]}
        HABITS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(HABITS_FILE, "w") as f:
            json.dump(data, f, indent=2)

    def add(self, name, frequency, description=""):
        """Add a new habit."""
        habit_id = len(self.habits)
        habit = Habit(
            id=habit_id,
            name=name,
            frequency=frequency,
            created_at=datetime.now().isoformat(),
            description=description,
        )
        self.habits.append(habit)
        self._save()
        return habit

    def checkin(self, habit_id):
        """Record a check-in for a habit."""
        habit = self.get(habit_id)
        if habit:
            now = datetime.now().isoformat()

            # Check if already checked in today
            today = datetime.now().date()
            recent_checkins = [
                c for c in habit.checkins
                if datetime.fromisoformat(c).date() == today
            ]

            if not recent_checkins:
                habit.checkins.append(now)
                self._save()
                return True
        return False

    def list_habits(self, active_only=False):
        """List all habits."""
        habits = self.habits
        if active_only:
            habits = [h for h in habits if h.streak > 0 or len(h.checkins) > 0]
        return habits

    def get(self, habit_id):
        """Get habit by ID."""
        for habit in self.habits:
            if habit.id == habit_id:
                return habit
        return None

    def delete(self, habit_id):
        """Delete a habit."""
        habit = self.get(habit_id)
        if habit:
            self.habits.remove(habit)
            self._save()
            return True
        return False

    def stats(self, days=30):
        """Show overall stats."""
        total_habits = len(self.habits)
        active_habits = [h for h in self.habits if h.streak > 0]
        avg_streak = sum(h.streak for h in active_habits) / len(active_habits) if active_habits else 0

        print(f"📊 Habit Statistics (last {days} days)")
        print("=" * 50)
        print(f"Total Habits: {total_habits}")
        print(f"Active Habits: {len(active_habits)}")
        print(f"Average Streak: {avg_streak:.1f}")
        print()

        # Best habits
        print("🔥 Best Streaks:")
        best = sorted(self.habits, key=lambda h: h.longest_streak, reverse=True)[:5]
        for habit in best:
            print(f"  {habit.name}: {habit.longest_streak}")

        print()

        # Most consistent
        print("✓ Most Consistent:")
        def get_completion_rate(h):
            return h.completion_rate(days)
        consistent = sorted(self.habits, key=get_completion_rate, reverse=True)[:5]
        for habit in consistent:
            rate = habit.completion_rate(days) * 100
            print(f"  {habit.name}: {rate:.0f}%")

    def heatmap(self, habit_id, days=365):
        """Generate heatmap for a habit (GitHub-style)."""
        habit = self.get(habit_id)
        if not habit:
            print(f"Habit {habit_id} not found")
            return

        # Create date grid
        today = datetime.now().date()
        start_date = today - timedelta(days=days)

        # Group checkins by date
        checkin_dates = set(datetime.fromisoformat(c).date() for c in habit.checkins)

        print(f"🔥 Heatmap: {habit.name}")
        print("=" * 50)
        print()

        # Print by week, 7 days per week
        weeks = []
        week = []

        for i in range(days):
            date = start_date + timedelta(days=i)
            has_checkin = date in checkin_dates

            # GitHub-style contributions
            if has_checkin:
                checkins_on_date = sum(
                    1 for c in habit.checkins
                    if datetime.fromisoformat(c).date() == date
                )
                if checkins_on_date >= 3:
                    level = "█"
                elif checkins_on_date == 2:
                    level = "▓"
                elif checkins_on_date == 1:
                    level = "▒"
                else:
                    level = "░"
            else:
                level = " "

            week.append((date, level))

            # New row every 7 days
            if len(week) == 7:
                weeks.append(week)
                week = []

        if week:
            weeks.append(week)

        # Print heatmap
        for week in weeks:
            date_str = week[0][0].strftime("%Y-%m-%d")
            heatmap_str = "".join(level for _, level in week)
            print(f" {heatmap_str}  {date_str}")

        print()
        print(f"Total check-ins: {len(habit.checkins)}")
        print(f"Current streak: {habit.streak}")
        print(f"Longest streak: {habit.longest_streak}")


def main():
    parser = argparse.ArgumentParser(
        description="HabitForge - Habit Tracking CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s add "Exercise" daily "30 min workout"
  %(prog)s list
  %(prog)s checkin 0
  %(prog)s heatmap 0 --days 90
  %(prog)s stats
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new habit")
    add_parser.add_argument("name", help="Habit name")
    add_parser.add_argument(
        "frequency", choices=["daily", "weekly"], help="Habit frequency"
    )
    add_parser.add_argument("description", nargs="?", default="", help="Habit description")

    # List command
    list_parser = subparsers.add_parser("list", help="List all habits")
    list_parser.add_argument("--active", action="store_true", help="Show only active habits")

    # Checkin command
    checkin_parser = subparsers.add_parser("checkin", help="Record a check-in")
    checkin_parser.add_argument("habit_id", type=int, help="Habit ID")

    # Delete command
    delete_parser = subparsers.add_parser("delete", help="Delete a habit")
    delete_parser.add_argument("habit_id", type=int, help="Habit ID")

    # Stats command
    stats_parser = subparsers.add_parser("stats", help="Show statistics")
    stats_parser.add_argument("--days", type=int, default=30, help="Days to analyze")

    # Heatmap command
    heatmap_parser = subparsers.add_parser("heatmap", help="Show heatmap visualization")
    heatmap_parser.add_argument("habit_id", type=int, help="Habit ID")
    heatmap_parser.add_argument("--days", type=int, default=365, help="Days to display")

    args = parser.parse_args()

    tracker = HabitTracker()

    if args.command == "add":
        habit = tracker.add(args.name, args.frequency, args.description)
        print(f"✅ Habit added: {habit.name}")
        print(f"   ID: {habit.id}")
        print(f"   Frequency: {habit.frequency}")

    elif args.command == "list":
        habits = tracker.list_habits(active_only=args.active)

        if not habits:
            print("No habits found")
            return

        print("📋 Habits")
        print("=" * 50)
        for habit in habits:
            streak_icon = "🔥" if habit.streak >= 7 else "✓" if habit.streak >= 1 else "○"
            print(f" [{habit.id}] {streak_icon} {habit.name} ({habit.frequency})")
            print(f"     Streak: {habit.streak} | Best: {habit.longest_streak} days")
            if habit.description:
                print(f"     {habit.description}")
            print()

    elif args.command == "checkin":
        success = tracker.checkin(args.habit_id)
        if success:
            habit = tracker.get(args.habit_id)
            print(f"✅ Checked in: {habit.name}")
            print(f"   Streak: {habit.streak} days")
        else:
            habit = tracker.get(args.habit_id)
            print(f"⚠️  Already checked in today: {habit.name}")

    elif args.command == "delete":
        if tracker.delete(args.habit_id):
            print(f"🗑️  Habit {args.habit_id} deleted")
        else:
            print(f"❌ Habit {args.habit_id} not found")

    elif args.command == "stats":
        tracker.stats(args.days)

    elif args.command == "heatmap":
        tracker.heatmap(args.habit_id, args.days)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
