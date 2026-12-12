# To-do manager: test plan

Copy sample_tasks.json to the name your program uses (for example tasks.json) and run these commands in order.

## 1. list
Pending tasks first, sorted by due date (tasks with no due date last), then the done tasks:

- [ ] 4: Pay the hostel mess bill (due 2026-12-08)
- [ ] 6: Practise the presentation (due 2026-12-10)
- [ ] 1: Buy notebooks (due 2026-12-12)
- [ ] 3: Revise chapter 4
- [x] 2: Submit the lab record (due 2026-12-09)
- [x] 5: Call home

## 2. More commands

| Command | Expected |
|---|---|
| `add Read the library book` (due 2026-12-11) | a new task with id 7, saved to the file at once |
| `done 4` | task 4 is marked done; it moves into the done group in `list` |
| `delete 3` | task 3 disappears; ids of the other tasks do not change |
| `done 99` | a message such as "No task with id 99", no crash |
| `delete abc` | a message such as "Use a number, for example: delete 3", no crash |
| `quit`, then start the program again and `list` | the same tasks as before you quit |

## 3. Damaged and missing files

- Replace your tasks file with damaged_tasks.json (it is cut off in the middle). The program must warn, start with an
  empty list and keep working. Tip: catch json.JSONDecodeError.
- Delete the tasks file. The program must start with an empty list (FileNotFoundError), without a traceback.
- Save safely: write to a temporary file first, then replace the real file (os.replace), so a crash while saving
  cannot leave a half-written file.
