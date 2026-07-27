import { ref, onBeforeUnmount } from 'vue';

/**
 * useNoteSocket — connects to the note's WebSocket room.
 * Handles: live edits (last-write-wins w/ versions), presence, typing.
 */
export function useNoteSocket(noteId, user, { onRemoteEdit, onSync }) {
  const presence = ref([]);
  const typingUser = ref(null);
  const connected = ref(false);

  let ws = null;
  let typingTimer = null;
  let reconnectDelay = 1000;

  function connect() {
    const proto = location.protocol === 'https:' ? 'wss' : 'ws';
    const params = new URLSearchParams({ name: user.name, color: user.color });
    ws = new WebSocket(`${proto}://${location.host}/ws/notes/${noteId}?${params}`);

    ws.onopen = () => {
      connected.value = true;
      reconnectDelay = 1000;
    };

    ws.onmessage = (event) => handleMessage(JSON.parse(event.data));

    ws.onclose = () => {
      connected.value = false;
      // Exponential backoff reconnect, capped at 10s.
      setTimeout(connect, reconnectDelay);
      reconnectDelay = Math.min(reconnectDelay * 2, 10000);
    };
  }

  function handleMessage(msg) {
    if (msg.type === 'presence') {
      presence.value = msg.users;
    } else if (msg.type === 'edit') {
      onRemoteEdit(msg);
    } else if (msg.type === 'sync') {
      onSync(msg.note);
    } else if (msg.type === 'typing') {
      showTyping(msg.name);
    }
  }

  function showTyping(name) {
    typingUser.value = name;
    clearTimeout(typingTimer);
    typingTimer = setTimeout(() => (typingUser.value = null), 1500);
  }

  function sendEdit({ content, title, version }) {
    if (ws?.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ type: 'edit', content, title, version }));
    }
  }

  function sendTyping() {
    if (ws?.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ type: 'typing' }));
    }
  }

  connect();

  onBeforeUnmount(() => {
    ws.onclose = null; // prevent reconnect after unmount
    ws.close();
  });

  return { presence, typingUser, connected, sendEdit, sendTyping };
}
