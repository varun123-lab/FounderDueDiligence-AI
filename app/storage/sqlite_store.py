import json
import sqlite3
from pathlib import Path
from typing import Any

from app.models import DeckUploadResponse, MemoResponse


class SQLiteStore:
    def __init__(self, db_path: str = "data/founder_diligence.db") -> None:
        self.db_path = Path(db_path)

    def initialize(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS decks (
                    deck_id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    page_count INTEGER NOT NULL,
                    character_count INTEGER NOT NULL,
                    raw_text TEXT NOT NULL,
                    sections_json TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS memos (
                    memo_id TEXT PRIMARY KEY,
                    company_name TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def ping(self) -> bool:
        try:
            self.initialize()
            with self._connect() as conn:
                conn.execute("SELECT 1").fetchone()
            return True
        except sqlite3.Error:
            return False

    def save_deck(self, *, deck: DeckUploadResponse, raw_text: str) -> None:
        self.initialize()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO decks (deck_id, filename, page_count, character_count, raw_text, sections_json)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    deck.deck_id,
                    deck.filename,
                    deck.page_count,
                    deck.character_count,
                    raw_text,
                    json.dumps([section.model_dump() for section in deck.sections]),
                ),
            )

    def get_deck(self, deck_id: str) -> dict[str, Any] | None:
        self.initialize()
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT deck_id, filename, page_count, character_count, raw_text, sections_json
                FROM decks
                WHERE deck_id = ?
                """,
                (deck_id,),
            ).fetchone()

        if row is None:
            return None
        return dict(row)

    def save_memo(self, memo: MemoResponse) -> None:
        self.initialize()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO memos (memo_id, company_name, payload_json)
                VALUES (?, ?, ?)
                """,
                (memo.memo_id, memo.company_name, memo.model_dump_json()),
            )

    def get_memo(self, memo_id: str) -> MemoResponse | None:
        self.initialize()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload_json FROM memos WHERE memo_id = ?",
                (memo_id,),
            ).fetchone()

        if row is None:
            return None
        return MemoResponse.model_validate_json(row["payload_json"])

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
