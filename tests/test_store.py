import pytest
from pathlib import Path
from notes_cli.store import NoteStore

@pytest.fixture
def store(tmp_path: Path) -> NoteStore:
    return NoteStore(tmp_path/"notes.json")

def test_list_is_empty_initially(store: NoteStore) -> None:
    assert store.list_notes() == []

def test_add_assign_incrementing_id(store: NoteStore) -> None:
    first = store.add("Buy MILK", ["home"])
    second = store.add("call Sam", ["Work"])
    assert first.id == 1
    assert second.id == 2

def test_add_persist_notes_on_path(store: NoteStore) -> None:
    first = store.add("Buy MILK", ["home"])
    new_note_store = NoteStore(store.path)
    assert new_note_store.list_notes()[0] == first

def test_add_strip_whitespaces(store: NoteStore) -> None:
    first = store.add("  Buy MILK.   ", ["home"])
    assert first.text == "Buy MILK."

@pytest.mark.parametrize("bad", ["", "  ", "\n"])
def test_add_rejects_empty_text(store: NoteStore, bad: str) -> None:
    with pytest.raises(ValueError):
        store.add(bad)

def test_tags_are_cleaned_before_saving(store: NoteStore) -> None:
    first = store.add("Buy MILK", ["b", "a", "b"])
    assert first.tags == ["a", "b"]

def test_list_filter_by_tag(store: NoteStore) -> None:
    store.add("Buy MILK", ["home"])
    store.add("call Sam", ["Work"])
    notes =  store.list_notes("home")
    notes_text = [note.text for note in notes]
    assert notes_text == ["Buy MILK"]

def test_search_ignore_capital(store: NoteStore) -> None:
    store.add("Buy MILK", ["home"])
    store.add("call Sam", ["Work"])
    searched_notes =  store.search("milk")
    searched_notes_text = [note.text for note in searched_notes]
    assert searched_notes_text == ["Buy MILK"]

def test_search_matches_tags(store: NoteStore) -> None:
    store.add("Buy MILK", ["urgent"])
    store.add("call Sam", ["Work"])
    assert store.search("urgent")[0].text == "Buy MILK"

def test_delete_removes_a_note(store: NoteStore) -> None:
    store.add("Buy MILK", ["urgent"])
    store.add("call Sam", ["Work"])
    assert store.delete(1) is True
    assert store.search("urgent") == []

def test_doesnot_delete_missing_id(store: NoteStore) -> None:
    store.add("Buy MILK", ["urgent"])
    store.add("call Sam", ["Work"])
    assert store.delete(99) is False

def test_corrupt_file_gives_error(store: NoteStore) -> None:
    store.path.write_text("{not_json}")
    with pytest.raises(ValueError, match="not valid JSON"):
        store.list_notes()
    