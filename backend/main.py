"""CollabMark backend — FastAPI REST + WebSocket rooms.

Run:  uvicorn main:app --reload --port 8000
"""
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

DATA_FILE = Path(__file__).parent / "notes.json"
STATIC_DIR = Path(__file__).parent.parent / "frontend" / "dist"

app = FastAPI(title="CollabMark API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Persistence (simple JSON file; swap for Postgres later) ----------
def load_notes() -> dict:
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text())
    return {}


def save_notes(notes: dict) -> None:
    DATA_FILE.write_text(json.dumps(notes, indent=2))


notes_db: dict = load_notes()


# ---------- Models ----------
class NoteCreate(BaseModel):
    title: str


class NoteUpdate(BaseModel):
    title: str | None = None
    content: str | None = None


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# ---------- REST endpoints ----------
@app.get("/api/notes")
def list_notes():
    return sorted(notes_db.values(), key=lambda n: n["updated_at"], reverse=True)


@app.post("/api/notes", status_code=201)
def create_note(payload: NoteCreate):
    note_id = str(uuid.uuid4())
    note = {
        "id": note_id,
        "title": payload.title,
        "content": "",
        "version": 0,
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }
    notes_db[note_id] = note
    save_notes(notes_db)
    return note


@app.get("/api/notes/{note_id}")
def get_note(note_id: str):
    note = notes_db.get(note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@app.delete("/api/notes/{note_id}", status_code=204)
def delete_note(note_id: str):
    if note_id not in notes_db:
        raise HTTPException(status_code=404, detail="Note not found")
    del notes_db[note_id]
    save_notes(notes_db)


# ---------- WebSocket room management ----------
class Room:
    """All live connections editing one note, with presence tracking."""

    def __init__(self) -> None:
        self.connections: Dict[WebSocket, dict] = {}

    def presence(self) -> List[dict]:
        return list(self.connections.values())

    async def broadcast(self, message: dict, exclude: WebSocket | None = None):
        dead = []
        for ws in self.connections:
            if ws is exclude:
                continue
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.connections.pop(ws, None)


rooms: Dict[str, Room] = {}


def get_room(note_id: str) -> Room:
    if note_id not in rooms:
        rooms[note_id] = Room()
    return rooms[note_id]


async def handle_edit(note_id: str, room: Room, ws: WebSocket, msg: dict):
    """Apply an edit with last-write-wins versioning and fan out."""
    note = notes_db.get(note_id)
    if not note:
        return
    client_version = msg.get("version", 0)
    if client_version < note["version"]:
        # Stale client: send them the authoritative state instead.
        await ws.send_json({"type": "sync", "note": note})
        return
    note["content"] = msg.get("content", note["content"])
    if msg.get("title") is not None:
        note["title"] = msg["title"]
    note["version"] += 1
    note["updated_at"] = now_iso()
    save_notes(notes_db)
    await room.broadcast(
        {"type": "edit", "content": note["content"], "title": note["title"],
         "version": note["version"], "author": room.connections[ws]["name"]},
        exclude=ws,
    )
    await ws.send_json({"type": "ack", "version": note["version"]})


@app.websocket("/ws/notes/{note_id}")
async def note_ws(ws: WebSocket, note_id: str, name: str = "Anonymous", color: str = "#888888"):
    await ws.accept()
    room = get_room(note_id)
    room.connections[ws] = {"name": name, "color": color}
    await room.broadcast({"type": "presence", "users": room.presence()})
    await ws.send_json({"type": "presence", "users": room.presence()})
    try:
        while True:
            msg = await ws.receive_json()
            msg_type = msg.get("type")
            if msg_type == "edit":
                await handle_edit(note_id, room, ws, msg)
            elif msg_type == "typing":
                await room.broadcast(
                    {"type": "typing", "name": room.connections[ws]["name"]},
                    exclude=ws,
                )
    except WebSocketDisconnect:
        room.connections.pop(ws, None)
        await room.broadcast({"type": "presence", "users": room.presence()})


# ---------- Serve frontend build (production) ----------
if STATIC_DIR.exists():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file = STATIC_DIR / full_path
        if file.is_file():
            return FileResponse(file)
        return FileResponse(STATIC_DIR / "index.html")
