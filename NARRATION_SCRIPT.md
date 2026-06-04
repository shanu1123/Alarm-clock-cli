# Screen Recording Narration Script

Total target time: ~8–10 minutes

---

## [0:00 – 0:45] Introduction

"Hi, I'm Shanu. This is my walkthrough of the 24-hour alarm clock CLI exercise.

I want to start by explaining how I approached the problem — because the brief was
intentionally vague, and how I handled that ambiguity is more important than the
features I built."

---

## [0:45 – 2:00] Requirement Refinement with AI

"The first thing I did was treat the brief as a problem definition exercise, not a
coding task. I used AI to help me turn 'build an alarm clock CLI' into a structured
product requirement document.

That process surfaced questions I needed to answer before writing a line of code:
- What does 'persistent' mean? → JSON file in the user's home directory.
- What does 'repeat' mean? → Once vs daily. Daily alarms re-arm automatically.
- What is 'snooze' exactly? → Delay next trigger by N minutes, stored as a timestamp.
- How do I prevent an alarm from ringing 60 times in one minute? → Track last_triggered_at.

I also explicitly scoped out things that would waste time: no daemon, no GUI, no database,
no timezone support. Scoping out is as important as scoping in."

---

## [2:00 – 3:30] Architecture Walkthrough

"Let me show you the project structure."

*[Show terminal tree output]*

"I separated the code into five layers:
- `models.py` — the Alarm dataclass. All domain logic lives here: is_due(), ring(),
  snooze(), mark_triggered(). Zero I/O. Fully unit-testable.
- `storage.py` — reads and writes the JSON file. Handles corruption gracefully.
- `scheduler.py` — a simple polling loop. Every 30 seconds it calls _tick(), which
  asks each alarm 'are you due?' and rings the ones that say yes.
- `cli.py` — argparse commands that delegate to storage and scheduler.
- `validators.py` — time format, label length, snooze range.

The key design principle: keep I/O at the edges, keep domain logic pure."

---

## [3:30 – 5:00] Live Demo

*[Open two terminals side by side]*

"Let me add some alarms."

```bash
python -m alarm_clock add --time 07:00 --label "Morning coffee"
python -m alarm_clock add --time 09:00 --label "Stand-up" --repeat daily
python -m alarm_clock list
```

"Now I'll disable one and show it doesn't ring."

```bash
python -m alarm_clock disable <id>
python -m alarm_clock list
```

"I'll add an alarm for one minute from now, then start the scheduler."

```bash
python -m alarm_clock add --time HH:MM --label "Demo alarm"
python -m alarm_clock run
```

*[Wait for alarm to ring — terminal bell + printed message]*

"And now snooze it from the second terminal."

```bash
python -m alarm_clock snooze <id> --minutes 2
```

"The scheduler respects the snooze timestamp and skips it until it expires."

---

## [5:00 – 6:30] Internals Explanation

"Let me explain a few implementation decisions.

**Snooze**: When you snooze an alarm, we write a `snooze_until` ISO timestamp into the
JSON. The `is_due()` method checks `now < snooze_until` and returns False if so. When
the alarm finally triggers, `mark_triggered()` clears `snooze_until`.

**Deduplication**: The scheduler polls every 30 seconds. Without deduplication, a 07:00
alarm would ring twice in the same minute. `is_due()` compares `last_triggered_at` —
if it matches today's date and the same hour+minute, it returns False.

**Once vs daily**: Once alarms call `self.enabled = False` inside `mark_triggered()`.
Daily alarms don't. That's the entire difference.

**Storage**: Every write re-serialises the full list to JSON. This is fine for dozens of
alarms. At scale you'd want a proper database, but the brief explicitly ruled that out."

---

## [6:30 – 7:30] Test Walkthrough

*[Run pytest -v]*

"I wrote unit tests for each layer independently.

- `test_validators.py` — time format edge cases, label length, snooze bounds.
- `test_models.py` — is_due logic, snooze behavior, once vs daily repeat.
- `test_storage.py` — CRUD operations, corrupted file recovery.
- `test_scheduler.py` — tick triggers due alarms, skips disabled, persists state changes.
- `test_cli.py` — end-to-end command tests using a tmp_path storage fixture.

All tests use pytest's tmp_path — no writes to the real home directory."

---

## [7:30 – 8:30] Trade-offs and What I'd Improve

"The main trade-off in this design is the foreground scheduler. You have to keep a
terminal open. In a real product I'd register a launchd plist (macOS) or a systemd
service (Linux) to run it in the background. That's about 20 lines of platform-specific
code I consciously chose not to add in 24 hours.

Other trade-offs:
- Minute granularity is fine for an alarm clock but not for high-frequency scheduling.
- No timezone support — system local time only.
- Single-writer JSON — concurrent processes would corrupt state; a file lock would fix that.

What I'd add with more time:
1. Background service integration
2. Timezone-aware alarms
3. Sound file playback
4. A configurable poll interval

But within the 24-hour constraint, I focused on correctness, testability, and clean
architecture over feature count."

---

## [8:30 – 9:00] Closing

"The goal of this exercise, as I understood it, was not to build the most feature-rich
alarm clock — it was to demonstrate how I approach a vague problem: define it precisely,
scope it honestly, design before coding, use AI as a collaborator rather than a code
generator, validate with tests, and explain the trade-offs clearly.

Thank you for watching."
