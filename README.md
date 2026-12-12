# To-Do Manager (Python, file storage)

A small command-line to-do manager that saves tasks to a JSON file.
Built for the VirtualWorks Python Development internship, Task 2.

## Features
- `list`, `add`, `done`, `delete` commands
- Pending tasks sorted by due date (no due date last), then done tasks
- Tasks saved to `tasks.json` immediately after every change
- Safe save: writes to a temp file, then `os.replace`, so a crash cannot leave a half-written file
- Missing file starts empty; damaged file shows a warning and starts empty (no traceback)
- Bad input (`done 99`, `delete abc`) shows a message instead of crashing

## Requirements
Python 3.10 or newer. No extra packages.

## Run
```bash
cp sample_tasks.json tasks.json     # optional: start with sample data
python todo.py                      # uses tasks.json
python todo.py other_file.json      # or pick another file
```

## Commands
| Command | What it does |
|---|---|
| `list` | Show all tasks |
| `add <title>` | Add a task (asks for an optional due date) |
| `add <title> --due 2026-12-11` | Add a task with a due date directly |
| `done <id>` | Mark a task as done |
| `delete <id>` | Delete a task (other ids do not change) |
| `help` | Show commands |
| `quit` | Exit |

## Example
```
> list
- [ ] 4: Pay the hostel mess bill (due 2026-12-08)
- [ ] 6: Practise the presentation (due 2026-12-10)
- [ ] 1: Buy notebooks (due 2026-12-12)
- [ ] 3: Revise chapter 4
- [x] 2: Submit the lab record (due 2026-12-09)
- [x] 5: Call home
> done 99
No task with id 99
> delete abc
Use a number, for example: delete 3
```

## Tests
```bash
python -m unittest -v
```
See `test_plan.md` for the manual checks, including the damaged and missing file cases
(`damaged_tasks.json` is a deliberately cut-off file).

## Files
- `todo.py` – the program
- `test_todo.py` – automated tests
- `sample_tasks.json` – 6 sample tasks
- `damaged_tasks.json` – broken file for testing the warning
- `test_plan.md` – manual test plan
