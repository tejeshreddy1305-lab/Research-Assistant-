/* ==========================================================================
   ResearchMind AI - ChatGPT Style AI Q&A Engine
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  initChatHandlers();
});

function initChatHandlers() {
  const sendBtn = document.getElementById('chat-send-btn');
  const chatInput = document.getElementById('chat-input');
  const clearBtn = document.getElementById('chat-clear-btn');
  const docSelect = document.getElementById('chat-doc-select');

  if (sendBtn && chatInput) {
    sendBtn.addEventListener('click', () => submitChatQuery());
    chatInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        submitChatQuery();
      }
    });
  }

  if (clearBtn) {
    clearBtn.addEventListener('click', async () => {
      const docId = docSelect ? docSelect.value : null;
      await fetch('/api/chats/clear', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ document_id: docId })
      });
      const history = document.getElementById('chat-history');
      if (history) history.innerHTML = renderDefaultChatWelcome();
      showToast("Chat history cleared", "info");
    });
  }

  if (docSelect) {
    docSelect.addEventListener('change', (e) => {
      loadChatHistoryForDoc(e.target.value);
    });
  }

  // Suggested prompt chips
  document.querySelectorAll('.prompt-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      const text = chip.textContent.trim();
      if (chatInput) {
        chatInput.value = text;
        submitChatQuery();
      }
    });
  });
}

async function loadChatHistoryForDoc(docId) {
  const history = document.getElementById('chat-history');
  if (!history) return;

  if (!docId) {
    history.innerHTML = renderDefaultChatWelcome();
    return;
  }

  try {
    const res = await fetch(`/api/chats?document_id=${docId}`);
    const data = await res.json();
    
    if (!data.chats || data.chats.length === 0) {
      history.innerHTML = renderDefaultChatWelcome();
      return;
    }

    history.innerHTML = '';
    data.chats.forEach(chat => {
      appendChatMessage('user', chat.user_query);
      appendChatMessage('ai', chat.ai_response);
    });
    scrollToBottom();
  } catch (err) {
    console.error("Error loading chats", err);
  }
}

function renderDefaultChatWelcome() {
  return `
    <div class="empty-state animate-fade-in" style="margin: auto;">
      <div class="empty-icon">🤖</div>
      <div class="empty-title">Ask ResearchMind AI Anything</div>
      <p style="max-width: 500px; margin: 0 auto 16px;">
        Upload a research paper or select one above to ask questions, explain methodology, find limitations, or explain specific pages.
      </p>
    </div>
  `;
}

async function submitChatQuery() {
  const chatInput = document.getElementById('chat-input');
  const docSelect = document.getElementById('chat-doc-select');
  if (!chatInput) return;

  const query = chatInput.value.strip ? chatInput.value.strip() : chatInput.value.trim();
  if (!query) return;

  const docId = docSelect ? docSelect.value : null;

  // Clear input
  chatInput.value = '';

  // Append user message
  appendChatMessage('user', query);
  scrollToBottom();

  // Show AI thinking indicator
  const indicatorId = showTypingIndicator();
  scrollToBottom();

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query: query,
        document_id: docId
      })
    });

    removeTypingIndicator(indicatorId);

    const data = await res.json();
    if (!res.ok || data.error) {
      appendChatMessage('ai', `⚠️ **Error**: ${data.error || 'Failed to generate AI response'}`);
    } else {
      appendChatMessage('ai', data.response);
      fetchInitialStats(); // Refresh stats
    }
    scrollToBottom();

  } catch (err) {
    removeTypingIndicator(indicatorId);
    appendChatMessage('ai', '⚠️ Connection error. Please check your server status.');
    scrollToBottom();
  }
}

function appendChatMessage(role, content) {
  const history = document.getElementById('chat-history');
  if (!history) return;

  // Remove empty welcome if present
  const welcome = history.querySelector('.empty-state');
  if (welcome) welcome.remove();

  const bubble = document.createElement('div');
  bubble.className = `chat-bubble ${role} animate-scale-up`;

  const formattedContent = renderSimpleMarkdown(content);

  bubble.innerHTML = `
    <div class="chat-avatar ${role}">
      ${role === 'user' ? '👤' : '🧠'}
    </div>
    <div class="chat-content">
      ${formattedContent}
      ${role === 'ai' ? `
        <div style="margin-top: 10px; display: flex; gap: 8px;">
          <button class="btn-ripple" style="background: rgba(255,255,255,0.05); border: 1px solid var(--border-color); border-radius: 6px; padding: 3px 8px; font-size: 0.75rem; cursor: pointer; color: var(--text-muted);" onclick="copyToClipboard(this)">📋 Copy</button>
        </div>
      ` : ''}
    </div>
  `;

  history.appendChild(bubble);
}

function showTypingIndicator() {
  const history = document.getElementById('chat-history');
  const id = 'typing-' + Date.now();
  const bubble = document.createElement('div');
  bubble.id = id;
  bubble.className = 'chat-bubble ai animate-fade-in';
  bubble.innerHTML = `
    <div class="chat-avatar ai">🧠</div>
    <div class="chat-content">
      <div class="typing-indicator">
        <span class="typing-dot"></span>
        <span class="typing-dot"></span>
        <span class="typing-dot"></span>
      </div>
    </div>
  `;
  history.appendChild(bubble);
  return id;
}

function removeTypingIndicator(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

function scrollToBottom() {
  const history = document.getElementById('chat-history');
  if (history) {
    history.scrollTop = history.scrollHeight;
  }
}

function renderSimpleMarkdown(text) {
  if (window.marked) {
    return marked.parse(text);
  }
  // Basic Regex Markdown converter fallback
  let html = text
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/^### (.*$)/gim, '<h3 style="margin-top: 12px; margin-bottom: 6px; font-size: 1.1rem; color: #A5B4FC;">$1</h3>')
    .replace(/^## (.*$)/gim, '<h2 style="margin-top: 14px; margin-bottom: 8px; font-size: 1.25rem; color: #C084FC;">$1</h2>')
    .replace(/^# (.*$)/gim, '<h1 style="margin-top: 16px; margin-bottom: 10px; font-size: 1.4rem;">$1</h1>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`([^`]+)`/g, '<code style="background: rgba(99,102,241,0.15); color: #A5B4FC; padding: 2px 6px; border-radius: 4px;">$1</code>')
    .replace(/^\- (.*$)/gim, '<li style="margin-left: 20px;">$1</li>')
    .replace(/\n\n/g, '<br/><br/>');
  return html;
}

function copyToClipboard(btn) {
  const contentEl = btn.closest('.chat-content');
  if (contentEl) {
    const text = contentEl.innerText.replace('📋 Copy', '').trim();
    navigator.clipboard.writeText(text).then(() => {
      showToast("Copied to clipboard!", "success");
    });
  }
}
