"""To-Do Manager with file storage (VirtualWorks Python internship, Task 2).

Commands:  list | add <title> [--due YYYY-MM-DD] | done <id> | delete <id> | help | quit
Tasks are stored in a JSON file (default: tasks.json) and saved after every change.
"""

import json
import os
import sys
import tempfile
from datetime import datetime

TASKS_FILE = "tasks.json"


# ---------- storage ----------

def load_tasks(path=TASKS_FILE):
    """Return the list of tasks. Warn and return [] if the file is missing or damaged."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return []  # first run: no file yet, start empty
    except json.JSONDecodeError:
        print(f"Warning: {path} is damaged (cut off or invalid JSON). Starting with an empty list.")
        return []
    except OSError as err:
        print(f"Warning: could not read {path} ({err}). Starting with an empty list.")
        return []

    if not isinstance(data, list) or not all(_valid_task(t) for t in data):
        print(f"Warning: {path} does not have the expected format. Starting with an empty list.")
        return []
    return data


def _valid_task(t):
    return (
        isinstance(t, dict)
        and isinstance(t.get("id"), int)
        and isinstance(t.get("title"), str)
        and (t.get("due") is None or isinstance(t.get("due"), str))
        and isinstance(t.get("done"), bool)
    )


def save_tasks(tasks, path=TASKS_FILE):
    """Safe save: write to a temp file first, then replace the real file."""
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp_path = tempfile.mkstemp(dir=folder, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)  # atomic: never leaves a half-written file
    except OSError as err:
        print(f"Error: could not save tasks ({err}).")
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


# ---------- helpers ----------

def parse_due(text):
    """Return a YYYY-MM-DD string if valid, else None."""
    try:
        return datetime.strptime(text, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        return None


def next_id(tasks):
    return max((t["id"] for t in tasks), default=0) + 1


def sorted_for_list(tasks):
    """Pending first (by due date, no-due last), then done tasks."""
    def key(t):
        return (t["due"] is None, t["due"] or "")
    pending = sorted((t for t in tasks if not t["done"]), key=key)
    done = sorted((t for t in tasks if t["done"]), key=key)
    return pending + done


def format_task(t):
    box = "[x]" if t["done"] else "[ ]"
    due = f" (due {t['due']})" if t["due"] else ""
    return f"- {box} {t['id']}: {t['title']}{due}"


def parse_id(arg, command):
    try:
        return int(arg)
    except ValueError:
        print(f"Use a number, for example: {command} 3")
        return None


def find_task(tasks, task_id):
    for t in tasks:
        if t["id"] == task_id:
            return t
    return None


# ---------- commands ----------

def cmd_list(tasks):
    if not tasks:
        print("No tasks yet. Add one with: add <title>")
        return
    for t in sorted_for_list(tasks):
        print(format_task(t))


def cmd_add(tasks, arg, path):
    due = None
    if "--due" in arg:  # inline form: add Read the book --due 2026-12-11
        title, _, due_text = arg.partition("--due")
        title, due_text = title.strip(), due_text.strip()
        due = parse_due(due_text)
        if due is None:
            print("Invalid date. Use YYYY-MM-DD, for example: add Pay fees --due 2026-12-20")
            return
    else:
        title = arg.strip()

    if not title:
        print("Give a title, for example: add Read the library book")
        return

    if "--due" not in arg:  # interactive form: ask for the due date
        while True:
            text = input("Due date (YYYY-MM-DD, press Enter to skip): ").strip()
            if not text:
                break
            due = parse_due(text)
            if due:
                break
            print("Invalid date. Use YYYY-MM-DD, for example: 2026-12-11")

    task = {"id": next_id(tasks), "title": title, "due": due, "done": False}
    tasks.append(task)
    save_tasks(tasks, path)
    print(f"Added task {task['id']}: {title}")


def cmd_done(tasks, arg, path):
    task_id = parse_id(arg, "done")
    if task_id is None:
        return
    task = find_task(tasks, task_id)
    if task is None:
        print(f"No task with id {task_id}")
        return
    task["done"] = True
    save_tasks(tasks, path)
    print(f"Marked task {task_id} as done.")


def cmd_delete(tasks, arg, path):
    task_id = parse_id(arg, "delete")
    if task_id is None:
        return
    task = find_task(tasks, task_id)
    if task is None:
        print(f"No task with id {task_id}")
        return
    tasks.remove(task)
    save_tasks(tasks, path)
    print(f"Deleted task {task_id}.")


HELP = """Commands:
  list                       show all tasks (pending first, then done)
  add <title> [--due DATE]   add a task; DATE is YYYY-MM-DD (asked if not given)
  done <id>                  mark a task as done
  delete <id>                delete a task
  help                       show this message
  quit                       exit"""


def main(path=TASKS_FILE):
    tasks = load_tasks(path)
    print("To-Do Manager. Type 'help' for commands.")
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        command, _, arg = line.partition(" ")
        command = command.lower()

        if command == "list":
            cmd_list(tasks)
        elif command == "add":
            cmd_add(tasks, arg, path)
        elif command == "done":
            cmd_done(tasks, arg.strip(), path)
        elif command == "delete":
            cmd_delete(tasks, arg.strip(), path)
        elif command == "help":
            print(HELP)
        elif command in ("quit", "exit"):
            break
        else:
            print(f"Unknown command '{command}'. Type 'help' to see the commands.")
    print("Bye!")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else TASKS_FILE)
