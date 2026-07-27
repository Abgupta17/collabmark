import { defineStore } from 'pinia';

const API = '/api/notes';

export const useNotesStore = defineStore('notes', {
  state: () => ({
    notes: [],
    activeNote: null,
    loading: false,
    error: null,
  }),

  actions: {
    async fetchNotes() {
      this.loading = true;
      this.error = null;
      try {
        const res = await fetch(API);
        if (!res.ok) throw new Error('Could not load notes');
        this.notes = await res.json();
      } catch (err) {
        this.error = err.message;
      } finally {
        this.loading = false;
      }
    },

    async createNote(title) {
      const res = await fetch(API, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title }),
      });
      if (!res.ok) throw new Error('Could not create note');
      const note = await res.json();
      this.notes.unshift(note);
      return note;
    },

    async openNote(id) {
      const res = await fetch(`${API}/${id}`);
      if (!res.ok) throw new Error('Could not open note');
      this.activeNote = await res.json();
    },

    async deleteNote(id) {
      const res = await fetch(`${API}/${id}`, { method: 'DELETE' });
      if (!res.ok) throw new Error('Could not delete note');
      this.notes = this.notes.filter((n) => n.id !== id);
      if (this.activeNote?.id === id) this.activeNote = null;
    },

    // Called by the WebSocket composable when remote edits arrive.
    applyRemoteEdit({ content, title, version }) {
      if (!this.activeNote) return;
      this.activeNote.content = content;
      if (title !== undefined) this.activeNote.title = title;
      this.activeNote.version = version;
    },
  },
});
