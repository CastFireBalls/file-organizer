# 📁 File Organizer

A Python CLI tool that organizes files in a directory by type. Files are sorted into category folders: `images/`, `documents/`, `code/`, `videos/`, `archives/`, and `other/`.

## Quick Start

```bash
# Organize the current directory
python3 organize.py

# Organize a specific directory
python3 organize.py ~/Downloads
```

## Features

- **Auto-categorization** — detects file types by extension and moves them to matching subfolders
- **Dry run** — preview changes with `--dry-run` before committing
- **Undo** — reverse your last organization with `--undo`
- **Custom rules** — define your own categories via `~/.organizer_rules.json`
- **Move log** — every operation is logged to `~/.organizer_log.json` for audit and undo

## Default Rules

| Category     | Extensions                              |
|--------------|-----------------------------------------|
| `images`     | `.jpg`, `.png`, `.gif`, `.webp`         |
| `documents`  | `.pdf`, `.docx`, `.txt`, `.md`          |
| `code`       | `.py`, `.js`, `.html`, `.css`, `.json`  |
| `videos`     | `.mp4`, `.mov`                          |
| `archives`   | `.zip`, `.tar.gz`, `.rar`               |
| `other`      | *anything else*                         |

## Usage

```
usage: organize.py [DIRECTORY] [--dry-run] [--undo] [--log LOG_PATH] [--config CONFIG_PATH]
```

### Examples

**Organize current directory:**
```bash
python3 organize.py
```

**Preview without moving:**
```bash
python3 organize.py --dry-run
```

**Organize a specific folder:**
```bash
python3 organize.py ~/Downloads
```

**Undo the last operation:**
```bash
python3 organize.py --undo
```

**Use a custom log file:**
```bash
python3 organize.py . --log ~/my_moves.json
```

**Use custom categorization rules:**
```bash
python3 organize.py . --config ~/my_rules.json
```

## Custom Rules

Create `~/.organizer_rules.json` to override the default categories:

```json
{
  "images":    [".jpg", ".png", ".gif", ".webp", ".svg"],
  "documents": [".pdf", ".docx", ".txt", ".md", ".odt"],
  "code":      [".py", ".js", ".ts", ".html", ".css", ".json"],
  "music":     [".mp3", ".wav", ".flac"],
  "videos":    [".mp4", ".mov", ".avi"],
  "archives":  [".zip", ".tar.gz", ".rar", ".7z"]
}
```

Any file that doesn't match a rule goes to `other/`.

## How Undo Works

Each move operation is logged as a JSON entry in `~/.organizer_log.json`. The `--undo` flag reads the most recent entry and moves every file back to its original location.

## Requirements

- Python 3.7+

## License

MIT
