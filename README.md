# Alarm Clock CLI

A Python CLI alarm clock built as a 24-hour take-home engineering exercise.  
Zero external runtime dependencies. Persists state in a local JSON file.

---

## Problem Interpretation

The brief said "build an alarm clock CLI". That's intentionally vague — the interesting
engineering challenge is in _defining_ the problem well before writing code.

Key questions I resolved up-front (with AI-assisted requirement refinement):
- **Persistence**: alarms must survive process restarts → local JSON file in `~/.alarm_clock/`
- **Scheduler model**: foreground polling loop (no daemon, no background process) — simpler,
  auditable, and sufficient for the use-case
- **Repeat semantics**: `once` alarms auto-disable after first trigger; `daily` alarms repeat
  every day at the same time
- **Snooze**: sets a `snooze_until` timestamp; scheduler skips the alarm until that time passes
- **Deduplication**: `last_triggered_at` prevents re-ringing within the same minute even if
  the scheduler loop overlaps

---

## AI-Assisted Process

1. Used AI to turn the vague "alarm clock CLI" brief into a structured PRD with in-scope /
   out-of-scope features, functional and non-functional requirements, and edge cases.
2. Used AI to propose and review the architecture before writing a single line of code.
3. Used AI to generate initial implementations, then critically reviewed each file for bugs,
   missing edge cases, and over-engineering.
4. All AI output was reviewed, tested, and adjusted — not blindly accepted.

---

## Features

- Add one-time or daily-recurring alarms
- List all alarms with status
- Enable / disable alarms
- Delete alarms
- Run foreground scheduler (polls every 30 s)
- Ring via terminal bell `\a` and printed message
- Snooze alarm by ID for N minutes
- Persistent JSON storage (`~/.alarm_clock/alarms.json`)
- Input validation with clear error messages
- Soft duplicate detection (warning, not hard block)

---

## Architecture

```
alarm_clock/
  __main__.py     Entry point  (python -m alarm_clock)
  cli.py          argparse commands → delegates to storage/scheduler
  models.py       Alarm dataclass — is_due(), ring(), snooze(), mark_triggered()
  storage.py      JSON read/write CRUD
  scheduler.py    Foreground polling loop
  validators.py   parse_time(), validate_label(), validate_snooze_minutes()
  constants.py    Shared defaults

tests/
  test_validators.py
  test_models.py
  test_storage.py
  test_scheduler.py
  test_cli.py
```

Layers are intentionally separated so each can be unit-tested independently.  
`models.py` has zero I/O — all domain logic is pure and deterministic.

---

## CLI Commands

```bash
# Add a one-time alarm
python -m alarm_clock add --time 07:30 --label "Wake up"

# Add a daily recurring alarm
python -m alarm_clock add --time 18:00 --label "Gym" --repeat daily

# List all alarms
python -m alarm_clock list

# Enable / disable an alarm
python -m alarm_clock enable <id>
python -m alarm_clock disable <id>

# Delete an alarm
python -m alarm_clock delete <id>

# Snooze an alarm (default 5 minutes)
python -m alarm_clock snooze <id>
python -m alarm_clock snooze <id> --minutes 10

# Start the scheduler (foreground, Ctrl+C to stop)
python -m alarm_clock run
```

---

## Installation

```bash
git clone <repo-url>
cd alarm-clock-cli

# (Optional) create a virtual environment
python3 -m venv .venv && source .venv/bin/activate

pip install -e .
pip install -r requirements.txt   # pytest only, for tests
```

Requires Python 3.11+. No other runtime dependencies.

---

## Usage Examples

```bash
# Add alarms
python -m alarm_clock add --time 07:00 --label "Morning coffee"
python -m alarm_clock add --time 09:00 --label "Stand-up" --repeat daily
python -m alarm_clock add --time 17:30 --label "EOD wrap-up" --repeat daily

# Check what's set
python -m alarm_clock list
# ID         TIME   REPEAT  STATUS    LABEL
# -------------------------------------------------------
# a1b2c3d4   07:00  once    enabled   Morning coffee
# e5f6a7b8   09:00  daily   enabled   Stand-up
# c9d0e1f2   17:30  daily   enabled   EOD wrap-up

# Disable one
python -m alarm_clock disable e5f6a7b8

# Start the scheduler
python -m alarm_clock run
# Alarm scheduler running. Press Ctrl+C to stop.
# [09:00:02] Checking alarms... none due.
# ========================================
#   🔔  ALARM: Stand-up  [09:00]  (id: e5f6a7b8)
# ========================================

# Snooze from another terminal
python -m alarm_clock snooze e5f6a7b8 --minutes 5
```

---

## Running Tests

```bash
pytest
# or with verbose output:
pytest -v
```

All tests use `tmp_path` fixtures — no state written to your home directory.

### Manual CLI Testing Checklist

- [ ] Add alarm with valid time → confirm `[ok]` and appears in `list`
- [ ] Add alarm with bad time (e.g. `7:30`) → confirm `[error]`
- [ ] Add alarm with blank label → confirm `[error]`
- [ ] Disable alarm → `list` shows `disabled`; `run` does not ring it
- [ ] Enable it back → `run` rings it
- [ ] Delete alarm → no longer in `list`
- [ ] Delete non-existent id → confirm `[error]`
- [ ] `run` with no alarms → shows heartbeat line
- [ ] Set alarm 1–2 min from now, `run` → rings with bell and message
- [ ] Snooze that alarm → `run` does not ring until snooze expires
- [ ] Add `--repeat daily` alarm, trigger it, verify it stays enabled

---

## Design Decisions

| Decision | Rationale |
|---|---|
| Foreground polling, no daemon | Simpler, no OS-specific process management, easy to observe |
| JSON file storage | Zero dependencies; human-readable; trivial to inspect/reset |
| `~/.alarm_clock/alarms.json` | Per-user, doesn't pollute project directory |
| 30-second poll interval | Reasonable UX; halves worst-case latency vs 1-minute alarm granularity |
| `dataclasses` not Pydantic | Keeps runtime dependencies at zero |
| `argparse` not Click/Typer | Stdlib only; no install friction |
| Soft duplicate warning | Blocks are annoying when user deliberately sets two alarms close together |

---

## Trade-offs

- **No true background daemon**: the scheduler must stay open in a terminal. A production
  version would use `launchd`/`systemd`/`cron` to run as a service.
- **Minute-granularity**: alarms ring when HH:MM matches. Seconds are ignored. A 30s poll
  means ≤30s of latency — fine for a clock, not for ms-precision scheduling.
- **No timezone support**: uses system local time. Multi-timezone support would require
  `zoneinfo` (Python 3.9+ stdlib) and storing tz in the model.
- **Single JSON file**: concurrent writes from two processes would corrupt state. In practice
  only one CLI session runs at a time; a file lock would be the minimal fix.

---

## Future Improvements

1. `cron`/`launchd`/`systemd` integration to run as a background service
2. Timezone-aware alarms (`zoneinfo`)
3. Sound file playback (`playsound` or `afplay` on macOS)
4. `alarm-clock` console script entry point (already wired in `pyproject.toml`)
5. File locking for concurrent-safe writes
6. Configurable poll interval via CLI flag
7. Rich terminal output with `rich` (optional dependency)

---

## Screen Recording Walkthrough Script

> See `NARRATION_SCRIPT.md` for the full narration.
