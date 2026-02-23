const form = document.getElementById('chat-form');
const input = document.getElementById('user-input');
const chatBox = document.getElementById('chat-box');
const typingIndicator = document.getElementById('typing-indicator');

// Scroll helper
function scrollToBottom() {
  chatBox.scrollTop = chatBox.scrollHeight;
}

// Function to create and render a message bubble
function appendMessage(sender, text) {
  const msgWrapper = document.createElement('div');
  msgWrapper.classList.add('message', sender);

  const msgContent = document.createElement('div');
  msgContent.classList.add('message-content');
  msgContent.textContent = text;

  msgWrapper.appendChild(msgContent);
  chatBox.appendChild(msgWrapper);

  scrollToBottom();
  return msgContent; // Return the inner content div if needed (e.g., to to modify it later)
}

form.addEventListener('submit', async function (e) {
  e.preventDefault();

  const userMessage = input.value.trim();
  if (!userMessage) return;

  // Add user message to UI
  appendMessage('user', userMessage);
  input.value = '';
  input.blur(); // Dismiss mobile keyboard momentarily

  // Show premium typing indicator
  typingIndicator.classList.remove('hidden');
  scrollToBottom();

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: userMessage }),
    });

    const data = await res.json();

    // Hide typing indicator before showing response
    typingIndicator.classList.add('hidden');

    if (res.ok) {
      appendMessage('bot', data.reply);
    } else {
      appendMessage('bot', data.error || 'Terjadi kesalahan, mohon coba lagi.');
    }
  } catch (err) {
    typingIndicator.classList.add('hidden');
    appendMessage('bot', 'Gagal terhubung ke server. Periksa koneksi Anda.');
  } finally {
    input.focus();
    scrollToBottom();
  }
});
