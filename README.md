# CollabMark

Real-time collaborative markdown notes. Multiple people can open the same
note and see each other's edits, presence, and typing indicators live.

**Stack:** Vue 3 (Composition API) · Pinia · FastAPI · WebSockets · marked

## Features
- Live multi-user editing over WebSockets with per-note rooms
- Last-write-wins conflict handling with version numbers (stale clients auto-resync)
- Presence avatars and "X is typing…" indicators
- Debounced saves with save-state feedback and auto-reconnect (exponential backoff)
- Split-pane live markdown preview
- Dark mode with system preference detection and manual toggle
- Sidebar note search with real-time filtering
- Responsive layout, keyboard-focus styles, reduced-motion support

## Run locally

Backend:
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Frontend:
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in two browser windows, enter different names,
open the same note, and type.

## Deploy

The app is configured for one-click deploy on Render. Push to GitHub and
connect the repo — `render.yaml` handles the rest.

The backend serves the built frontend in production, so only one service
is needed. `build.sh` installs deps and runs `npm run build` during deploy.

## Architecture
- `backend/main.py` — REST CRUD for notes + `/ws/notes/{id}` WebSocket rooms.
  Each room tracks connections and fans out edits/presence/typing events.
  In production, also serves the Vue build as static files.
- `frontend/src/stores/notes.js` — Pinia store: note list, active note, REST calls.
- `frontend/src/composables/useNoteSocket.js` — WebSocket lifecycle: connect,
  reconnect with backoff, message routing, typing debounce.
- `frontend/src/components/` — NoteList (sidebar with search), NoteEditor
  (split-pane editor + preview + presence bar).

## Roadmap
- Replace last-write-wins with CRDT-based merging (Yjs) for character-level conflict resolution
- Swap JSON-file persistence for PostgreSQL + SQLAlchemy
- Auth (JWT) and per-note permissions
- Cursor position sharing (colored remote carets)
