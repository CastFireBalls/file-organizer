#!/usr/bin/env python3
"""
File Organizer — A Python CLI that organizes files in a directory by type.

Usage:
    organize.py [DIRECTORY] [--dry-run] [--undo] [--log LOG_PATH]

Examples:
    organize.py                     # Organize current directory
    organize.py ~/Downloads         # Organize a specific directory
    organize.py . --dry-run         # Preview what would be moved
    organize.py . --undo            # Reverse the last operation
    organize.py . --log ~/moves.json  # Custom log file path
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

# ── Default rules ──────────────────────────────────────────────────────────
DEFAULT_RULES = {
    "images":    {".jpg", ".jpeg", ".png", ".gif", ".webp"},
    "documents": {".pdf", ".docx", ".txt", ".md"},
    "code":      {".py", ".js", ".html", ".css", ".json"},
    "videos":    {".mp4", ".mov"},
    "archives":  {".zip", ".tar.gz", ".rar"},
}
# Everything else goes to "other"

CONFIG_PATH = Path.home() / ".organizer_rules.json"
DEFAULT_LOG_PATH = Path.home() / ".organizer_log.json"


# ── Helpers ────────────────────────────────────────────────────────────────

def load_rules(path: Path = CONFIG_PATH) -> dict[str, set[str]]:
    """Load rules from config file if it exists, otherwise return defaults."""
    if path.exists():
        try:
            with open(path) as f:
                data = json.load(f)
            return {k: set(v) for k, v in data.items()}
        except (json.JSONDecodeError, TypeError):
            print(f"Warning: invalid config at {path}, using defaults.", file=sys.stderr)
    return DEFAULT_RULES


def get_category(filename: str, rules: dict[str, set[str]]) -> str:
    """Return the target category folder name for a given filename."""
    lower = filename.lower()

    # Check for compound extensions first (e.g. .tar.gz)
    for ext_set in rules.values():
        for ext in ext_set:
            if ext.startswith(".") and lower.endswith(ext):
                # Match the longest extension first
                pass

    # Sort extensions by length descending so .tar.gz matches before .gz
    all_exts = sorted(
        [(ext, cat) for cat, exts in rules.items() for ext in exts],
        key=lambda x: len(x[0]),
        reverse=True,
    )
    for ext, cat in all_exts:
        if lower.endswith(ext):
            return cat
    return "other"


def log_move(log_path: Path, entry: dict):
    """Append a move entry to the log file."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    if log_path.exists():
        with open(log_path) as f:
            try:
                log = json.load(f)
            except json.JSONDecodeError:
                log = []
    else:
        log = []
    log.append(entry)
    with open(log_path, "w") as f:
        json.dump(log, f, indent=2)


def read_log(log_path: Path) -> list[dict]:
    """Read the move log."""
    if not log_path.exists():
        return []
    with open(log_path) as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def clear_log(log_path: Path):
    """Clear the move log."""
    if log_path.exists():
        log_path.unlink()


# ── Core operations ────────────────────────────────────────────────────────

def organize_directory(
    directory: Path,
    rules: dict[str, set[str]],
    dry_run: bool = False,
    log_path: Path = DEFAULT_LOG_PATH,
) -> list[dict]:
    """
    Organize files in `directory` into category subfolders.
    Returns a list of move records.
    """
    if not directory.is_dir():
        print(f"Error: '{directory}' is not a directory.", file=sys.stderr)
        sys.exit(1)

    directory = directory.resolve()
    moves: list[dict] = []

    for entry in directory.iterdir():
        if not entry.is_file():
            continue

        filename = entry.name
        category = get_category(filename, rules)
        target_dir = directory / category

        if entry.parent.resolve() == target_dir.resolve():
            # Already in the right place
            continue

        src = str(entry)
        dst = str(target_dir / filename)

        record = {"src": src, "dst": dst, "category": category}

        if dry_run:
            print(f"[DRY RUN] Would move: {filename}  →  {category}/")
            moves.append(record)
            continue

        target_dir.mkdir(parents=True, exist_ok=True)

        if Path(dst).exists():
            print(f"Warning: '{dst}' already exists. Skipping '{filename}'.", file=sys.stderr)
            continue

        shutil.move(src, dst)
        print(f"Moved: {filename}  →  {category}/")
        moves.append(record)

    # Save the log only for actual moves (not dry-run)
    if moves and not dry_run:
        log_move(log_path, {"directory": str(directory), "moves": moves})

    if not moves:
        print("Nothing to organize — all files are already in place.")
    elif dry_run:
        print(f"\nDry run complete. {len(moves)} file(s) would be moved.")

    return moves


def undo_last(log_path: Path = DEFAULT_LOG_PATH):
    """Reverse the last organization operation by reading the log and moving files back."""
    log = read_log(log_path)
    if not log:
        print("Nothing to undo — the log is empty.")
        return

    last = log.pop()
    directory = Path(last["directory"])
    moves = last["moves"]

    for record in moves:
        src = Path(record["dst"])  # now the current location of the file
        dst = Path(record["src"])  # original location

        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            print(f"Undone: {src.name}  ←  {record['category']}/")
        else:
            print(f"Warning: '{src}' not found, cannot undo move of '{src.name}'.", file=sys.stderr)

    # Write back the log without the undone operation
    with open(log_path, "w") as f:
        json.dump(log, f, indent=2)

    print(f"Undo complete. {len(moves)} move(s) reversed.")


# ── CLI ────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Organize files in a directory by type (images, documents, code, videos, archives, other)."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Directory to organize (default: current directory)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview what would be moved without actually moving anything",
    )
    parser.add_argument(
        "--undo",
        action="store_true",
        help="Reverse the last organization operation",
    )
    parser.add_argument(
        "--log",
        type=str,
        default=None,
        help=f"Path to the move log JSON file (default: {DEFAULT_LOG_PATH})",
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help=f"Path to custom rules JSON file (default: {CONFIG_PATH})",
    )
    args = parser.parse_args()

    log_path = Path(args.log) if args.log else DEFAULT_LOG_PATH
    config_path = Path(args.config) if args.config else CONFIG_PATH

    if args.undo:
        undo_last(log_path)
        return

    rules = load_rules(config_path)
    directory = Path(args.directory).resolve()

    moves = organize_directory(
        directory=directory,
        rules=rules,
        dry_run=args.dry_run,
        log_path=log_path,
    )

    if moves and not args.dry_run:
        print(f"\nDone! {len(moves)} file(s) organized. Use --undo to reverse.")


if __name__ == "__main__":
    main()
