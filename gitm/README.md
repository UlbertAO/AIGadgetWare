# gitm — Interactive Git Commit with Controlled Timestamps

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A globally-installable Python CLI tool that creates Git commits with custom, controlled timestamps. It sets `GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE` (always equal), runs `git commit`, then unsets the variables. Ensures commit times are monotonically increasing and prompts for the initial commit timestamp.

---

## 🎯 Features

- **Global Installation** — Install once via `pip`, use anywhere on your system
- **Controlled Timestamps** — Set custom author/committer dates for each commit
- **Monotonic Time Enforcement** — Each commit timestamp must be greater than the previous one
- **Interactive Prompts** — Guided workflow for initial and subsequent commits
- **Relative Time Expressions** — Use intuitive formats like `2day/-10min/-20sec`
- **Random Time Generation** — Auto-generates varied timestamps if you don't specify one
- **Confirmation Before Commit** — Review the computed timestamp before committing
- **Clean Environment** — Sets and unsets environment variables automatically

---

## 📦 Installation

### Prerequisites

- Python 3.10 or higher
- Git installed and available in PATH

### Install from Source

```bash
# Clone the repository
git clone https://github.com/UlbertAO/AIGadgetWare.git
cd gitm

# Install in development mode (editable)
python -m pip install -e .
```

### Install from PyPI (when published)

```bash
python -m pip install gitm
```

After installation, the `gitm` command is available globally in your terminal.

---

## 🚀 Quick Start

```bash
# Navigate to any git repository
cd my-project

# Make your first commit with gitm
gitm -m "Initial commit"

# Make subsequent commits
gitm -m "Add feature X"
gitm -m "Fix bug Y"
```

---

## 📖 Usage Guide

### Basic Syntax

```bash
gitm -m "Your commit message"
```

The `-m` / `--message` flag is **required** and accepts the commit message as-is.

---

### First Commit (Initial Commit)

When `gitm` detects no previous commits in the repository, it prompts for an **absolute timestamp**:

```
Initial commit detected. Provide initial timestamp.
Date (dd-mm-yyyy or dd-mmm-yyyy): 11-09-2026
```

**Supported date formats:**
| Format | Example | Description |
|--------|---------|-------------|
| `dd-mm-yyyy` | `11-09-2026` | Day-Month-Year (numeric) |
| `dd-mmm-yyyy` | `11-sep-2026` | Day-Month-Year (abbreviated month name) |

The time component (hour, minute, second) is automatically taken from your system's current time.

---

### Subsequent Commits

For commits after the first one, `gitm` shows the previous commit's timestamp and asks for a **relative time expression**:

```
##git mod triggered##

Previous commit datetime: 2026-09-11T10:00:00+05:30

Random expression (if you don't type anything): 2day/3hr/15min/30sec
New commit datetime (if random used): 2026-09-13T13:15:30+05:30

Provide relative time (e.g. 2day/-10min/-20sec): 1day
Computed new commit timestamp: 2026-09-12T10:00:00+05:30
Confirm new commit datetime (2026-09-12T10:00:00+05:30)? (y/n): y
```

#### Relative Time Expression Format

```
[+/-]Nday/[+/-]Nhr/[+/-]Nmin/[+/-]Nsec
```

**Components:**
| Unit | Suffix | Example |
|------|--------|---------|
| Days | `day` | `2day`, `-3day` |
| Hours | `hr` | `5hr`, `-2hr` |
| Minutes | `min` | `30min`, `-10min` |
| Seconds | `sec` | `45sec`, `-20sec` |

**Rules:**

- Parts are separated by `/`
- Each part can be positive or negative (prefix with `-` for negative)
- Order doesn't matter
- At least one component is required
- Final computed timestamp **must be greater than** the previous commit

**Examples:**
| Expression | Meaning |
|------------|---------|
| `1day` | 1 day after previous commit |
| `2day/3hr` | 2 days and 3 hours after |
| `-30min` | 30 minutes before (if still > previous) |
| `1day/-2hr/30min` | 1 day later, minus 2 hours, plus 30 minutes |
| `5min/10sec` | 5 minutes and 10 seconds after |

---

### Random Expression (Auto-Generated)

If you press **Enter** without typing a relative expression, `gitm` generates a random one using these ranges:

| Component | Min | Max |
| --------- | --- | --- |
| Days      | 1   | 5   |
| Hours     | 0   | 3   |
| Minutes   | 5   | 30  |
| Seconds   | 10  | 59  |

The random expression **always includes minutes and seconds**, and randomly includes days/hours. Some components may be negative to create natural variation in commit history.

---

### Confirmation Step

Before committing, `gitm` always shows the final computed timestamp and asks for confirmation:

```
Confirm new commit datetime (2026-09-12T10:00:00+05:30)? (y/n): y
```

- Type `y` or `Y` to proceed with the commit
- Type anything else to abort

---

## 🔧 How It Works

### Technical Overview

1. **Reads Previous Commit** — Uses `git log -1 --format=%aI` to get the last commit's author date in ISO 8601 format
2. **Computes New Timestamp** — Parses your relative expression (or generates a random one) and adds it to the previous timestamp
3. **Validates Monotonicity** — Ensures the new timestamp is strictly greater than the previous one
4. **Sets Environment Variables** — Sets `GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE` to the same ISO 8601 timestamp with timezone
5. **Runs Git Commit** — Executes `git commit --allow-empty -m "your message"`
6. **Cleans Up** — Unsets the environment variables immediately after

### Environment Variables

```bash
# Both are always set to the same value
GIT_AUTHOR_DATE="2026-09-12T10:00:00+05:30"
GIT_COMMITTER_DATE="2026-09-12T10:00:00+05:30"
```

### Why Both Variables?

- **GIT_AUTHOR_DATE** — When the change was originally authored
- **GIT_COMMITTER_DATE** — When the commit was created

Setting both to the same value ensures consistency in Git history viewers.

---

## 📝 Complete Example Walkthrough

```bash
# Initialize a new repo
mkdir my-project && cd my-project
git init

# First commit - prompted for absolute date
$ gitm -m "Initial commit"
Initial commit detected. Provide initial timestamp.
Date (dd-mm-yyyy or dd-mmm-yyyy): 01-01-2026
New commit timestamp: 2026-01-01T14:30:00+05:30
Confirm new commit datetime (2026-01-01T14:30:00+05:30)? (y/n): y
[main (root-commit) abc1234] Initial commit

# Second commit - relative expression
$ gitm -m "Add README"
##git mod triggered##

Previous commit datetime: 2026-01-01T14:30:00+05:30

Random expression (if you don't type anything): 3day/2hr/10min/45sec
New commit datetime (if random used): 2026-01-04T16:40:45+05:30

Provide relative time (e.g. 2day/-10min/-20sec): 2day
Computed new commit timestamp: 2026-01-03T14:30:00+05:30
Confirm new commit datetime (2026-01-03T14:30:00+05:30)? (y/n): y
[main def5678] Add README

# Third commit - using random (press Enter)
$ gitm -m "Update docs"
##git mod triggered##

Previous commit datetime: 2026-01-03T14:30:00+05:30

Random expression (if you don't type anything): 1day/5min/20sec
New commit datetime (if random used): 2026-01-04T14:35:20+05:30

Provide relative time (e.g. 2day/-10min/-20sec):
Using random expression: 1day/5min/20sec -> 2026-01-04T14:35:20+05:30
Computed new commit datetime: 2026-01-04T14:35:20+05:30
Confirm new commit datetime (2026-01-04T14:35:20+05:30)? (y/n): y
[main ghi9012] Update docs

# Verify the commit history
$ git log --format=fuller
commit ghi9012...
Author:     Your Name <email@example.com>
AuthorDate: Sun Jan 4 14:35:20 2026 +0530
Commit:     Your Name <email@example.com>
CommitDate: Sun Jan 4 14:35:20 2026 +0530

    Update docs

commit def5678...
Author:     Your Name <email@example.com>
AuthorDate: Sat Jan 3 14:30:00 2026 +0530
Commit:     Your Name <email@example.com>
CommitDate: Sat Jan 3 14:30:00 2026 +0530

    Add README

commit abc1234...
Author:     Your Name <email@example.com>
AuthorDate: Thu Jan 1 14:30:00 2026 +0530
Commit:     Your Name <email@example.com>
CommitDate: Thu Jan 1 14:30:00 2026 +0530

    Initial commit
```

---

## ⚙️ Configuration

### Constants (in `gitm.py`)

You can modify the random expression ranges by editing these constants at the top of `gitm.py`:

```python
MIN_DAYS = 1
MAX_DAYS = 5
MIN_HRS = 0
MAX_HRS = 3
MIN_MINS = 5
MAX_MINS = 30
MIN_SECS = 10
MAX_SECS = 59
```

### No Persistent Config File

By design, `gitm` does not use a configuration file. All behavior is controlled via:

- Command-line arguments (`-m`)
- Interactive prompts
- Source code constants (for random generation ranges)

---

## 🛠️ Development

### Project Structure

```
gitm/
├── gitm.py           # Main CLI entry point
├── pyproject.toml    # Package configuration
├── README.md         # This file
└── LICENSE           # MIT License
```

### Building the Package

```bash
# Build wheel and sdist
python -m build

# Output in dist/
```

### Running Tests

```bash
# No formal test suite yet - manual testing recommended
# Run the script directly for development
python gitm.py -m "test commit"
```

### Dependencies

- **Zero runtime dependencies** — Uses only Python standard library
- **Build dependency**: `hatchling` (specified in `pyproject.toml`)

---

## 📋 Requirements

- Python ≥ 3.10
- Git (any recent version)
- Terminal with ANSI color support (for highlighted output)

---

## 🐛 Troubleshooting

### "Error: new timestamp must be greater than previous"

The computed timestamp is not strictly after the previous commit. Use a larger positive relative expression.

### "Could not parse date. Use dd-mm-yyyy or dd-mmm-yyyy."

Check your date format. Examples: `11-09-2026` or `11-sep-2026`.

### "git: command not found"

Ensure Git is installed and in your system PATH.

### "Permission denied" on install

Try: `python -m pip install --user -e .`

### Colors not showing

The previous commit timestamp uses ANSI cyan (`\033[96m`). If your terminal doesn't support colors, the output will still work but without highlighting.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`gitm -m "Add amazing feature"`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

**Made with ❤️ for developers who need control over their Git history timestamps.**
