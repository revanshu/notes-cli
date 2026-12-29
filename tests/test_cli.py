import pytest
from pathlib import Path
from notes_cli.cli import main


def run(tmp_path: Path, *args: str) -> int:
    return main(["--file", str(tmp_path / "n.json"), *args])

def test_note_addition(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = run(tmp_path, "add", "buy milk", "-t", "home")
    assert code == 0
    main(["--file", str(tmp_path / "n.json"), "list"])
    captured = capsys.readouterr()
    assert "buy milk" in captured.out
    assert "#home" in captured.out

def test_no_notes_return_message(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    run(tmp_path, "list")
    captured = capsys.readouterr()
    assert "No notes found" in captured.out

def test_search_find_notes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    run(tmp_path, "add", "buy milk", "-t", "home")
    run(tmp_path, "add", "buy grocery", "-t", "home")
    capsys.readouterr()   
    main(["--file", str(tmp_path / "n.json"), "search", "milk"])
    captured = capsys.readouterr()
    assert "buy milk" in captured.out
    assert "buy grocery" not in captured.out

def test_note_deletion(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    main(["--file", str(tmp_path / "n.json"), "add", "buy milk", "-t", "home"])
    code = main(["--file", str(tmp_path / "n.json"), "delete", "1"])
    assert code == 0
    captured = capsys.readouterr()
    assert "deleted" in captured.out

def test_note_deletion_missing_id(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    main(["--file", str(tmp_path / "n.json"), "add", "buy milk", "-t", "home"])
    code = main(["--file", str(tmp_path / "n.json"), "delete", "99"])
    assert code == 1
    captured = capsys.readouterr()
    assert "No note with id 99" in captured.err

def test_note_addition_empty_text(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["--file", str(tmp_path / "n.json"), "add", "   ", "-t", "home"])
    assert code == 1
    captured = capsys.readouterr()
    assert "Error: text can't be empty" in captured.err