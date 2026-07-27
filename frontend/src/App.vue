<script setup>
import { onMounted, ref } from 'vue';
import { useNotesStore } from './stores/notes';
import NoteList from './components/NoteList.vue';
import NoteEditor from './components/NoteEditor.vue';

const store = useNotesStore();
const userName = ref(localStorage.getItem('collabmark:name') || '');
const nameEntered = ref(!!userName.value);

// ---------- Dark mode ----------
const savedTheme = localStorage.getItem('collabmark:theme');
const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
const dark = ref(savedTheme ? savedTheme === 'dark' : prefersDark);

function applyTheme() {
  document.documentElement.setAttribute('data-theme', dark.value ? 'dark' : 'light');
  localStorage.setItem('collabmark:theme', dark.value ? 'dark' : 'light');
}
function toggleDark() {
  dark.value = !dark.value;
  applyTheme();
}
applyTheme();

const PALETTE = ['#2F6F4F', '#B3552D', '#3D5A80', '#7B4B94', '#946B2D'];
const userColor =
  localStorage.getItem('collabmark:color') ||
  PALETTE[Math.floor(Math.random() * PALETTE.length)];
localStorage.setItem('collabmark:color', userColor);

function saveName() {
  if (!userName.value.trim()) return;
  localStorage.setItem('collabmark:name', userName.value.trim());
  nameEntered.value = true;
}

onMounted(() => store.fetchNotes());
</script>

<template>
  <div v-if="!nameEntered" class="gate">
    <div class="gate__card">
      <h1 class="gate__logo">Collab<span>Mark</span></h1>
      <p class="gate__tag">Markdown notes, written together in real time.</p>
      <form @submit.prevent="saveName">
        <input
          v-model="userName"
          class="gate__input"
          placeholder="Your name"
          maxlength="24"
          autofocus
        />
        <button class="btn btn--primary" type="submit">Start writing</button>
      </form>
    </div>
  </div>

  <div v-else class="shell">
    <aside class="sidebar">
      <div class="sidebar__top">
        <h1 class="sidebar__logo">Collab<span>Mark</span></h1>
        <button class="theme-toggle" :title="dark ? 'Light mode' : 'Dark mode'" @click="toggleDark">
          {{ dark ? '\u2600' : '\u263E' }}
        </button>
      </div>
      <NoteList />
    </aside>
    <main class="workspace">
      <NoteEditor
        v-if="store.activeNote"
        :key="store.activeNote.id"
        :user="{ name: userName, color: userColor }"
      />
      <div v-else class="empty">
        <p class="empty__title">No note open</p>
        <p class="empty__hint">Pick a note on the left, or create one to start writing.</p>
      </div>
    </main>
  </div>
</template>

<style>
:root,
:root[data-theme="light"] {
  --paper: #faf8f3;
  --surface: #fffdf9;
  --ink: #1c1a17;
  --ink-soft: #6b6459;
  --rule: #e4ddd0;
  --accent: #2f6f4f;
  --accent-soft: #e5efe9;
  --danger: #b3552d;
  --font-display: 'Fraunces', serif;
  --font-body: 'Inter', system-ui, sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
}
:root[data-theme="dark"] {
  --paper: #1a1714;
  --surface: #211d18;
  --ink: #ece5d8;
  --ink-soft: #a99e8c;
  --rule: #38312a;
  --accent: #79c79a;
  --accent-soft: #20302a;
  --danger: #e2915f;
}

* { box-sizing: border-box; margin: 0; }

body {
  font-family: var(--font-body);
  background: var(--paper);
  color: var(--ink);
}

/* ---------- name gate ---------- */
.gate {
  min-height: 100vh;
  display: grid;
  place-items: center;
}
.gate__card { text-align: center; max-width: 340px; padding: 24px; }
.gate__logo {
  font-family: var(--font-display);
  font-size: 2.4rem;
  font-weight: 700;
}
.gate__logo span { color: var(--accent); font-style: italic; }
.gate__tag { color: var(--ink-soft); margin: 8px 0 28px; }
.gate__input {
  width: 100%;
  padding: 12px 14px;
  font: inherit;
  border: 1px solid var(--rule);
  border-radius: 8px;
  background: var(--surface);
  color: var(--ink);
  margin-bottom: 12px;
}
.gate__input:focus { outline: 2px solid var(--accent); outline-offset: 1px; }

/* ---------- shell ---------- */
.shell {
  display: grid;
  grid-template-columns: 280px 1fr;
  height: 100vh;
}
.sidebar {
  border-right: 1px solid var(--rule);
  padding: 20px 16px;
  overflow-y: auto;
}
.sidebar__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}
.sidebar__logo {
  font-family: var(--font-display);
  font-size: 1.4rem;
  font-weight: 700;
}
.sidebar__logo span { color: var(--accent); font-style: italic; }
.theme-toggle {
  border: 1px solid var(--rule);
  background: var(--surface, var(--paper));
  color: var(--ink);
  font-size: 1.1rem;
  width: 34px;
  height: 34px;
  border-radius: 8px;
  cursor: pointer;
  display: grid;
  place-items: center;
}
.theme-toggle:hover { background: var(--accent-soft); }
.theme-toggle:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.workspace { overflow: hidden; display: flex; flex-direction: column; }

.empty {
  flex: 1;
  display: grid;
  place-content: center;
  text-align: center;
}
.empty__title { font-family: var(--font-display); font-size: 1.5rem; }
.empty__hint { color: var(--ink-soft); margin-top: 6px; }

/* ---------- shared ---------- */
.btn {
  font: inherit;
  font-weight: 500;
  border: 1px solid var(--rule);
  background: var(--surface);
  color: var(--ink);
  border-radius: 8px;
  padding: 10px 16px;
  cursor: pointer;
}
.btn:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.btn--primary {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
  width: 100%;
}
.btn--primary:hover { filter: brightness(1.08); }

@media (max-width: 720px) {
  .shell { grid-template-columns: 1fr; grid-template-rows: auto 1fr; }
  .sidebar { border-right: none; border-bottom: 1px solid var(--rule); }
}
@media (prefers-reduced-motion: reduce) {
  * { transition: none !important; animation: none !important; }
}
</style>
