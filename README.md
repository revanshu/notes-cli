# notes-cli

A small command-line notes app written in Python. Notes are stored in a JSON file, and the project is fully typed and tested.

## Setup

Requires Python 3.10+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone <your-repo-url>
cd notes-cli
uv sync
```

## Usage

```bash
# add a note (repeat -t for several tags)
uv run python -m notes_cli add "buy milk" -t home -t errands

# list all notes, or only those with one tag
uv run python -m notes_cli list
uv run python -m notes_cli list --tag home

# search note text and tags (case-insensitive)
uv run python -m notes_cli search milk

# delete a note by its id
uv run python -m notes_cli delete 1
```

Example output:

```
[1] buy milk #errands #home (2026-12-29)
```

Errors (empty text, unknown id, corrupt file) are printed to stderr and the command exits with code 1.

## Where notes are stored

By default, notes live in `~/.notes.json`. To use a different file:

- Pass `--file` before the command: `uv run python -m notes_cli --file work.json list`
- Or set the `NOTES_FILE` environment variable.

If both are set, `--file` wins.

## Development

```bash
uv run pytest -q            # run the tests
uv run mypy --strict src tests   # type-check
```

## How it is built

- `src/notes_cli/store.py`: the `Note` dataclass and `NoteStore`, which reads and writes the JSON file. It contains all the logic and does no printing.
- `src/notes_cli/cli.py`: the `argparse` commands that call the store and print results.
- `tests/`: storage tests and CLI tests, each using a temporary file so real notes are never touched.