import sys
from pathlib import Path

tasks = Path("todo.txt")
command, *args = sys.argv[1:]

if command == "add":
    with tasks.open("a", encoding="utf-8") as out:
        print(" ".join(args), file=out)
elif command == "list":
    if tasks.exists():
        for number, task in enumerate(tasks.read_text(encoding="utf-8").splitlines(), 1):
            print(f"{number}. {task}")
else:
    sys.exit("usage: todo.py add TEXT | list")
