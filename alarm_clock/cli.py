import argparse
import sys
from datetime import datetime

from .models import Alarm
from .storage import Storage
from .scheduler import Scheduler
from .validators import parse_time, validate_label, validate_snooze_minutes
from .constants import DEFAULT_SNOOZE_MINUTES


def cmd_add(args: argparse.Namespace, storage: Storage) -> None:
    try:
        parse_time(args.time)
        label = validate_label(args.label)
    except ValueError as exc:
        sys.exit(f"[error] {exc}")

    # Soft duplicate warning
    existing = [a for a in storage.get_all() if a.time == args.time and a.label == label]
    if existing:
        print(f"[warn] An alarm for {args.time} with label '{label}' already exists (id: {existing[0].id}).")

    alarm = Alarm(time=args.time, label=label, repeat=args.repeat)
    storage.add(alarm)
    print(f"[ok] Alarm added — id: {alarm.id}  time: {alarm.time}  repeat: {alarm.repeat}")


def cmd_list(args: argparse.Namespace, storage: Storage) -> None:
    alarms = storage.get_all()
    if not alarms:
        print("No alarms set.")
        return
    header = f"{'ID':<10} {'TIME':<6} {'REPEAT':<7} {'STATUS':<9} LABEL"
    print(header)
    print("-" * 55)
    for a in alarms:
        status = "enabled" if a.enabled else "disabled"
        snooze_note = f" [snoozed until {a.snooze_until}]" if a.snooze_until else ""
        print(f"{a.id:<10} {a.time:<6} {a.repeat:<7} {status:<9} {a.label}{snooze_note}")


def cmd_enable(args: argparse.Namespace, storage: Storage) -> None:
    _set_enabled(args.id, True, storage)


def cmd_disable(args: argparse.Namespace, storage: Storage) -> None:
    _set_enabled(args.id, False, storage)


def _set_enabled(alarm_id: str, state: bool, storage: Storage) -> None:
    alarm = storage.get_by_id(alarm_id)
    if not alarm:
        sys.exit(f"[error] No alarm found with id '{alarm_id}'.")
    alarm.enabled = state
    storage.update(alarm)
    print(f"[ok] Alarm {alarm_id} {'enabled' if state else 'disabled'}.")


def cmd_delete(args: argparse.Namespace, storage: Storage) -> None:
    if not storage.delete(args.id):
        sys.exit(f"[error] No alarm found with id '{args.id}'.")
    print(f"[ok] Alarm {args.id} deleted.")


def cmd_snooze(args: argparse.Namespace, storage: Storage) -> None:
    try:
        minutes = validate_snooze_minutes(args.minutes)
    except ValueError as exc:
        sys.exit(f"[error] {exc}")

    alarm = storage.get_by_id(args.id)
    if not alarm:
        sys.exit(f"[error] No alarm found with id '{args.id}'.")
    alarm.snooze(minutes, datetime.now())
    storage.update(alarm)
    print(f"[ok] Alarm {args.id} snoozed for {minutes} minute(s) until {alarm.snooze_until}.")


def cmd_run(args: argparse.Namespace, storage: Storage) -> None:
    Scheduler(storage).run()


# ------------------------------------------------------------------ #
# Parser                                                               #
# ------------------------------------------------------------------ #

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alarm_clock",
        description="A simple CLI alarm clock.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # add
    p_add = sub.add_parser("add", help="Add a new alarm.")
    p_add.add_argument("--time", required=True, help="Alarm time in HH:MM format.")
    p_add.add_argument("--label", required=True, help="Short description for the alarm.")
    p_add.add_argument("--repeat", choices=["once", "daily"], default="once", help="Repeat type (default: once).")

    # list
    sub.add_parser("list", help="List all alarms.")

    # enable / disable / delete
    for cmd in ("enable", "disable", "delete"):
        p = sub.add_parser(cmd, help=f"{cmd.capitalize()} an alarm by ID.")
        p.add_argument("id", help="Alarm ID.")

    # snooze
    p_snooze = sub.add_parser("snooze", help="Snooze an alarm.")
    p_snooze.add_argument("id", help="Alarm ID.")
    p_snooze.add_argument("--minutes", type=int, default=DEFAULT_SNOOZE_MINUTES, help="Snooze duration in minutes.")

    # run
    sub.add_parser("run", help="Start the alarm scheduler (foreground).")

    return parser


COMMAND_MAP = {
    "add": cmd_add,
    "list": cmd_list,
    "enable": cmd_enable,
    "disable": cmd_disable,
    "delete": cmd_delete,
    "snooze": cmd_snooze,
    "run": cmd_run,
}


def main(storage: Storage | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args()
    store = storage or Storage()
    COMMAND_MAP[args.command](args, store)
