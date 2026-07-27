<script setup>
import { computed, ref } from 'vue';
import { marked } from 'marked';
import { useNotesStore } from '../stores/notes';
import { useNoteSocket } from '../composables/useNoteSocket';

const props = defineProps({
  user: { type: Object, required: true },
});

const store = useNotesStore();
const note = computed(() => store.activeNote);
const saved = ref(true);

const { presence, typingUser, connected, sendEdit, sendTyping } = useNoteSocket(
  note.value.id,
  props.user,
  {
    onRemoteEdit: (msg) => store.applyRemoteEdit(msg),
    onSync: (fresh) => (store.activeNote = fresh),
  },
);

let debounceTimer = null;

function onInput() {
  saved.value = false;
  sendTyping();
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    sendEdit({
      content: note.value.content,
      title: note.value.title,
      version: note.value.version,
    });
    saved.value = true;
  }, 400);
}

const rendered = computed(() => marked.parse(note.value.content || ''));
</script>

<template>
  <header class="bar">
    <input
      v-model="note.title"
      class="bar__title"
      maxlength="80"
      @input="onInput"
    />
    <div class="bar__meta">
      <span v-if="typingUser" class="bar__typing">{{ typingUser }} is typing…</span>
      <span class="bar__status" :class="{ 'bar__status--off': !connected }">
        {{ connected ? (saved ? 'Saved' : 'Saving…') : 'Reconnecting…' }}
      </span>
      <div class="avatars">
        <span
          v-for="(p, i) in presence"
          :key="i"
          class="avatars__dot"
          :style="{ background: p.color }"
          :title="p.name"
        >
          {{ p.name.slice(0, 1).toUpperCase() }}
        </span>
      </div>
    </div>
  </header>

  <div class="panes">
    <textarea
      v-model="note.content"
      class="panes__editor"
      placeholder="Write markdown here — it renders live on the right. Everyone in this note sees your changes instantly."
      spellcheck="false"
      @input="onInput"
    />
    <article class="panes__preview" v-html="rendered" />
  </div>
</template>

<style scoped>
.bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 22px;
  border-bottom: 1px solid var(--rule);
}
.bar__title {
  font-family: var(--font-display);
  font-size: 1.35rem;
  font-weight: 600;
  border: none;
  background: none;
  color: var(--ink);
  flex: 1;
  min-width: 0;
}
.bar__title:focus { outline: none; border-bottom: 2px solid var(--accent); }
.bar__meta { display: flex; align-items: center; gap: 14px; }
.bar__typing { color: var(--accent); font-size: 0.8rem; font-style: italic; }
.bar__status { font-family: var(--font-mono); font-size: 0.75rem; color: var(--ink-soft); }
.bar__status--off { color: var(--danger); }

.avatars { display: flex; }
.avatars__dot {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  color: #fff;
  font-size: 0.75rem;
  font-weight: 600;
  display: grid;
  place-items: center;
  border: 2px solid var(--paper);
  margin-left: -6px;
}

.panes {
  flex: 1;
  display: grid;
  grid-template-columns: 1fr 1fr;
  min-height: 0;
}
.panes__editor {
  font-family: var(--font-mono);
  font-size: 0.9rem;
  line-height: 1.7;
  padding: 24px;
  border: none;
  border-right: 1px solid var(--rule);
  background: var(--surface);
  color: var(--ink);
  resize: none;
}
.panes__editor:focus { outline: none; }
.panes__preview {
  padding: 24px 28px;
  overflow-y: auto;
  line-height: 1.7;
}
.panes__preview :deep(h1),
.panes__preview :deep(h2),
.panes__preview :deep(h3) {
  font-family: var(--font-display);
  margin: 1em 0 0.4em;
}
.panes__preview :deep(code) {
  font-family: var(--font-mono);
  font-size: 0.85em;
  background: var(--accent-soft);
  padding: 2px 5px;
  border-radius: 4px;
}
.panes__preview :deep(pre) {
  background: var(--rule);
  color: var(--ink);
  padding: 14px;
  border-radius: 8px;
  overflow-x: auto;
}
.panes__preview :deep(pre code) { background: none; padding: 0; }
.panes__preview :deep(blockquote) {
  border-left: 3px solid var(--accent);
  margin: 0.8em 0;
  padding-left: 14px;
  color: var(--ink-soft);
}

@media (max-width: 720px) {
  .panes { grid-template-columns: 1fr; grid-template-rows: 1fr 1fr; }
  .panes__editor { border-right: none; border-bottom: 1px solid var(--rule); }
}
</style>
