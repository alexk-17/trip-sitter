"""A pocket todo list. Run python todo.py add 'water the fern'."""

import argparse
import json
from pathlib import Path

STORE = Path("todos.json")


def show(tasks, include_done):
    visible = [task for task in tasks if include_done or not task["done"]]
    for task in visible:
        mark = "x" if task["done"] else " "
        print(f'{task["id"]:>3} [{mark}] {task["title"]}')
    if not visible:
        print("Nothing left here.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("title")
    listing = commands.add_parser("list")
    listing.add_argument("--all", action="store_true")
    for verb in ("done", "undo", "drop"):
        commands.add_parser(verb).add_argument("id", type=int)
    args = parser.parse_args()

    tasks = json.loads(STORE.read_text(encoding="utf-8")) if STORE.exists() else []
    if args.command == "list":
        show(tasks, args.all)
        return

    if args.command == "add":
        title = args.title.strip()
        if not title:
            parser.error("Give the task a name.")
        next_id = max((task["id"] for task in tasks), default=0) + 1
        task = {"id": next_id, "title": title, "done": False}
        tasks.append(task)
    else:
        task = next((task for task in tasks if task["id"] == args.id), None)
        if task is None:
            parser.error(f"No task numbered {args.id}.")
        if args.command == "drop":
            tasks.remove(task)
        else:
            task["done"] = args.command == "done"

    temp = STORE.with_suffix(".tmp")
    temp.write_text(json.dumps(tasks, indent=2) + "\n", encoding="utf-8")
    temp.replace(STORE)
    print(f'{args.command} #{task["id"]} — {task["title"]}')


if __name__ == "__main__":
    main()
