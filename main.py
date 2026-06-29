from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from database import get_conn, init_db
from models import NoteCreate, NoteResponse, NoteUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # create the table when the server starts
    yield


app = FastAPI(title="Notes API", lifespan=lifespan)


@app.get("/notes", response_model=list[NoteResponse])
def list_notes():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM notes ORDER BY id").fetchall()
    return [dict(row) for row in rows]


@app.post("/notes", response_model=NoteResponse, status_code=201)
def create_note(note: NoteCreate):
    with get_conn() as conn:
        cursor = conn.execute(
            "INSERT INTO notes (title, content) VALUES (?, ?)",
            (note.title, note.content),
        )
        row = conn.execute(
            "SELECT * FROM notes WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return dict(row)


@app.get("/notes/{note_id}", response_model=NoteResponse)
def get_note(note_id: int):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM notes WHERE id = ?", (note_id,)
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Note not found")
    return dict(row)


@app.put("/notes/{note_id}", response_model=NoteResponse)
def update_note(note_id: int, update: NoteUpdate):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM notes WHERE id = ?", (note_id,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Note not found")
        new_title = update.title if update.title is not None else row["title"]
        new_content = update.content if update.content is not None else row["content"]
        conn.execute(
            "UPDATE notes SET title = ?, content = ? WHERE id = ?",
            (new_title, new_content, note_id),
        )
        row = conn.execute(
            "SELECT * FROM notes WHERE id = ?", (note_id,)
        ).fetchone()
    return dict(row)


@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM notes WHERE id = ?", (note_id,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Note not found")
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
