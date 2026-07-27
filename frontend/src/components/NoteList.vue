<script setup>
import { ref, computed } from 'vue';
import { useNotesStore } from '../stores/notes';

const store = useNotesStore();
const newTitle = ref('');
const search = ref('');

async function create() {
  const title = newTitle.value.trim();
  if (!title) return;
  const note = await store.createNote(title);
  newTitle.value = '';
  store.openNote(note.id);
}

const filtered = computed(() => {
  const q = search.value.trim().toLowerCase();
  if (!q) return store.notes;
  return store.notes.filter((n) => n.title.toLowerCase().includes(q));
});

function formatDate(iso) {
  return new Date(iso).toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
  });
}
</script>

<template>
  <form class="create" @submit.prevent="create">
    <input
      v-model="newTitle"
      class="create__input"
      placeholder="New note title…"
      maxlength="80"
    />
    <button class="create__btn" type="submit" aria-label="Create note">+</button>
  </form>

  <input
    v-if="store.notes.length"
    v-model="search"
    class="search__input"
    placeholder="Search notes…"
    type="search"
  />

  <p v-if="store.loading" class="state">Loading notes…</p>
  <p v-else-if="store.error" class="state state--error">{{ store.error }}</p>
  <p v-else-if="!store.notes.length" class="state">
    Nothing here yet — create your first note above.
  </p>
  <p v-else-if="search && !filtered.length" class="state">
    No notes matching "{{ search }}"
  </p>

  <ul class="list">
    <li
      v-for="note in filtered"
      :key="note.id"
      class="list__item"
      :class="{ 'list__item--active': store.activeNote?.id === note.id }"
    >
      <button class="list__open" @click="store.openNote(note.id)">
        <span class="list__title">{{ note.title }}</span>
        <span class="list__date">{{ formatDate(note.updated_at) }}</span>
      </button>
      <button
        class="list__delete"
        aria-label="Delete note"
        @click="store.deleteNote(note.id)"
      >
        ×
      </button>
    </li>
  </ul>
</template>

<style scoped>
.create { display: flex; gap: 8px; margin-bottom: 16px; }
.create__input {
  flex: 1;
  font: inherit;
  font-size: 0.9rem;
  padding: 8px 10px;
  border: 1px solid var(--rule);
  border-radius: 8px;
  background: var(--surface, #fff);
  color: var(--ink);
}
.create__input:focus { outline: 2px solid var(--accent); outline-offset: 1px; }
.create__btn {
  width: 36px;
  border: 1px solid var(--accent);
  background: var(--accent);
  color: #fff;
  border-radius: 8px;
  font-size: 1.1rem;
  cursor: pointer;
}

.search__input {
  width: 100%;
  font: inherit;
  font-size: 0.85rem;
  padding: 8px 10px;
  border: 1px solid var(--rule);
  border-radius: 8px;
  background: var(--surface, #fff);
  color: var(--ink);
  margin-bottom: 12px;
}
.search__input:focus { outline: 2px solid var(--accent); outline-offset: 1px; }

.state { color: var(--ink-soft); font-size: 0.9rem; padding: 8px 4px; }
.state--error { color: var(--danger); }

.list { list-style: none; padding: 0; }
.list__item {
  display: flex;
  align-items: center;
  border-radius: 8px;
}
.list__item--active { background: var(--accent-soft); }
.list__open {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  text-align: left;
  font: inherit;
  border: none;
  background: none;
  padding: 10px 10px;
  cursor: pointer;
}
.list__title { font-weight: 500; font-size: 0.92rem; }
.list__date { color: var(--ink-soft); font-size: 0.75rem; font-family: var(--font-mono); }
.list__delete {
  border: none;
  background: none;
  color: var(--ink-soft);
  font-size: 1rem;
  padding: 6px 10px;
  cursor: pointer;
  opacity: 0;
}
.list__item:hover .list__delete,
.list__delete:focus-visible { opacity: 1; }
.list__delete:hover { color: var(--danger); }
</style>
