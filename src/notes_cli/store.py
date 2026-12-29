import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

@dataclass
class Note:
    id: int
    text: str
    tags: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=_now)


class NoteStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def _load(self) -> list[Note]:
        if not self.path.exists():
            return []

        text = self.path.read_text()

        if not text.strip():
            return []
        
        try:
            data = json.loads(text)
        except json.JSONDecodeError as e:
            raise ValueError(f"{self.path} is not valid JSON") from e

        return [Note(**d) for d in data]
    
    def _save(self, notes: list[Note]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)

        data =  [asdict(note) for note in notes]
        text = json.dumps(data, indent=2)
        self.path.write_text(text)

    def add(self, text: str, tags: list[str] | None = None) -> Note:
        text = text.strip()
        tags = sorted(set(tags or []))

        if not text:
            raise ValueError("text can't be empty")

        notes = self._load()
        next_id = max((note.id for note in notes), default=0) + 1

        note_new = Note(next_id, text, tags)
        notes.append(note_new)
        self._save(notes)

        return note_new

    def list_notes(self, tag: str | None = None) -> list[Note]:
        notes = self._load()

        if tag is None:
            return notes

        return [note for note in notes if tag in note.tags]

    def search(self, query: str) -> list[Note]:
        notes = self._load()
        query = query.lower()

        return [
            note 
            for note in notes 
            if query in note.text.lower() 
            or any(query in tag.lower() for tag in note.tags)
            ]

    def delete(self, note_id: int) -> bool:
        notes = self._load()
        updated_notes = [note for note in notes if note.id != note_id]

        if len(updated_notes) < len(notes):
            self._save(updated_notes)
            return True

        return False