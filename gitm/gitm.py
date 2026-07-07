#!/usr/bin/env python3
"""gitm — interactive git commit with controlled timestamps."""
import argparse
import os
import random
import re
import subprocess
import sys
from datetime import datetime, timedelta


# Random expression constants (min/max range)
MIN_DAYS = 1
MAX_DAYS = 5
MIN_HRS = 0
MAX_HRS = 3
MIN_MINS = 5
MAX_MINS = 30
MIN_SECS = 10
MAX_SECS = 59


def generate_random_expression() -> str:
    # Always include sec and min; optionally day/hr
    parts = []
    if random.choice([True, False]):
        parts.append(f"{random.randint(MIN_DAYS, MAX_DAYS)}day")
    if random.choice([True, False]):
        parts.append(f"{random.randint(MIN_HRS, MAX_HRS)}hr")
    parts.append(f"{random.randint(MIN_MINS, MAX_MINS)}min")
    parts.append(f"{random.randint(MIN_SECS, MAX_SECS)}sec")
    # Randomly make some negative
    result = []
    for p in parts:
        if random.choice([True, False]):
            result.append("-" + p)
        else:
            result.append(p)
    return "/".join(result)


def get_previous_commit_datetime():
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%aI"],
            capture_output=True, text=True, check=True
        )
        ts = result.stdout.strip()
        if ts:
            return datetime.fromisoformat(ts)
    except Exception:
        pass
    return None


def parse_relative(expr: str) -> timedelta:
    total = timedelta()
    # Format: 2day/-10min/-20sec (optional leading + or - per part)
    parts = re.split(r"/", expr)
    for part in parts:
        part = part.strip()
        if not part:
            continue
        m = re.match(r"([+-]?)(\d+)(day|hr|min|sec)", part)
        if not m:
            raise ValueError(f"Invalid relative expression part: {part}")
        sign = -1 if m.group(1) == "-" else 1
        val, unit = sign * int(m.group(2)), m.group(3)
        if unit == "day":
            total += timedelta(days=val)
        elif unit == "hr":
            total += timedelta(hours=val)
        elif unit == "min":
            total += timedelta(minutes=val)
        elif unit == "sec":
            total += timedelta(seconds=val)
    return total


def prompt_initial_timestamp():
    print("Initial commit detected. Provide initial timestamp.")
    date_str = input("Date (dd-mm-yyyy or dd-mmm-yyyy): ").strip()
    for fmt in ("%d-%m-%Y", "%d-%b-%Y"):
        try:
            dt = datetime.strptime(date_str, fmt)
            dt = dt.replace(hour=datetime.now().hour, minute=datetime.now().minute, second=datetime.now().second)
            return dt
        except ValueError:
            continue
    raise ValueError("Could not parse date. Use dd-mm-yyyy or dd-mmm-yyyy.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-m", "--message", required=True)
    args = parser.parse_args()

    prev = get_previous_commit_datetime()
    if prev is None:
        dt = prompt_initial_timestamp()
    else:
        print("\n##git mod triggered##")
        # Highlight previous datetime in different color (ANSI cyan)
        print(f"\033[96mPrevious commit datetime: {prev.isoformat()}\033[0m\n")
        random_expr = generate_random_expression()
        random_delta = parse_relative(random_expr)
        random_dt = prev + random_delta
        # Show random expression with preview
        print(f"Random expression (if you don't type anything): {random_expr}")
        print(f"New commit datetime (if random used): {random_dt.isoformat()}")
        expr = input("Provide relative time (e.g. 2day/-10min/-20sec): ").strip()
        if not expr:
            expr = random_expr
            dt = random_dt
            print(f"Using random expression: {expr} -> {dt.isoformat()}")
        else:
            delta = parse_relative(expr)
            dt = prev + delta
        # Show computed datetime before confirmation
        print(f"Computed new commit datetime: {dt.isoformat()}")

    print(f"New commit timestamp: {dt.isoformat()}")
    if prev is not None and dt <= prev:
        print(f"Error: new timestamp ({dt.isoformat()}) must be greater than previous ({prev.isoformat()}).")
        sys.exit(1)
    confirm = input(f"Confirm new commit datetime ({dt.isoformat()})? (y/n): ").strip().lower()
    if confirm != "y":
        print("Aborted.")
        sys.exit(1)

    env_author = dt.strftime("%Y-%m-%dT%H:%M:%S%z")
    env_committer = env_author
    os.environ["GIT_AUTHOR_DATE"] = env_author
    os.environ["GIT_COMMITTER_DATE"] = env_committer
    try:
        subprocess.run(["git", "commit", "--allow-empty", "-m", args.message], check=True)
    finally:
        os.environ.pop("GIT_AUTHOR_DATE", None)
        os.environ.pop("GIT_COMMITTER_DATE", None)


if __name__ == "__main__":
    main()
