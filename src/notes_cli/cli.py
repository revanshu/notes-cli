import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from notes_cli.store import NoteStore, Note

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="notes", description="notes manager")

    parser.add_argument("--file", type=Path, default=None)

    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add", help="add a note")
    list_cmd = sub.add_parser("list", help="list notes")
    search = sub.add_parser("search", help="search notes")
    delete = sub.add_parser("delete", help="delete a note")

    add.add_argument("text")
    add.add_argument("-t", "--tags", action="append", default=[])

    list_cmd.add_argument("-t", "--tag", default=None)

    search.add_argument("query")

    delete.add_argument("id", type=int)

    return parser

def format_note(note: Note) -> str:
    tags = ["#"+tag for tag in note.tags]
    tags_text = any(tags) and " ".join(tags)
    if not tags_text:
        return f"[{note.id}] {note.text} ({note.created_at[:10]})"
    else:
        return f"[{note.id}] {note.text} {tags_text} ({note.created_at[:10]})"

def print_notes(notes: list[Note]) -> None:
    if not notes:
       print("No notes found")
    else:
        for note in notes:
            print(format_note(note))

def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path = args.file or Path(os.environ.get("NOTES_FILE", Path.home() / ".notes.json"))
    note_store = NoteStore(path)

    try:
        if args.command == "add":
            note = note_store.add(args.text, args.tags)
            print(f"Added {format_note(note)}")
        elif args.command == "search":
            notes = note_store.search(args.query)
            print_notes(notes)
        elif args.command == "list":
            notes = note_store.list_notes(args.tag)
            print_notes(notes)
        elif args.command == "delete":
            if note_store.delete(args.id):
                print(f"Note deleted {args.id}")
            else:
                print(f"No note with id {args.id}", file=sys.stderr)
                return 1

    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())


# parser = build_parser()
# print(parser.parse_args(["add", "buy milk", "-t", "home", "-t", "errands"]))
# print(parser.parse_args(["--file", "work.json", "list"]))
# print(parser.parse_args(["delete", "3"]))
# print(parser.parse_args(["delete", "abc"]))
