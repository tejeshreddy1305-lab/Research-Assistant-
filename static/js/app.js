/* ==========================================================================
   ResearchMind AI - Main Application Router & State Manager
   ========================================================================== */

const AppState = {
  activeView: 'dashboard',
  selectedDocumentId: null,
  documents: [],
  currentDoc: null
};

document.addEventListener('DOMContentLoaded', () => {
  initNavigation();
  initSidebarToggle();
  fetchInitialStats();
  loadDocuments();
});

// --- Tab Routing ---
function initNavigation() {
  const navItems = document.querySelectorAll('.nav-item[data-view]');
  navItems.forEach(item => {
    item.addEventListener('click', (e) => {
      e.preventDefault();
      const targetView = item.getAttribute('data-view');
      switchView(targetView);
    });
  });
}

function switchView(viewName) {
  AppState.activeView = viewName;

  // Update active sidebar nav
  document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
  const activeNav = document.querySelector(`.nav-item[data-view="${viewName}"]`);
  if (activeNav) activeNav.classList.add('active');

  // Update view containers
  document.querySelectorAll('.page-view').forEach(view => {
    view.classList.remove('active-view');
    view.classList.remove('animate-fade-in');
  });

  const targetViewEl = document.getElementById(`view-${viewName}`);
  if (targetViewEl) {
    targetViewEl.classList.add('active-view');
    targetViewEl.classList.add('animate-fade-in');
  }

  // View specific refresh routines
  if (viewName === 'documents') {
    loadDocuments();
  } else if (viewName === 'dashboard') {
    fetchInitialStats();
  } else if (viewName === 'notes') {
    if (window.loadNotesList) window.loadNotesList();
  }
}

// --- Sidebar Collapse ---
function initSidebarToggle() {
  const toggleBtn = document.getElementById('sidebar-toggle');
  const sidebar = document.getElementById('sidebar');
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('collapsed');
    });
  }
}

// --- App Stats Fetcher ---
async function fetchInitialStats() {
  try {
    const res = await fetch('/api/stats');
    if (!res.ok) return;
    const stats = await res.json();

    animateCounter('stat-papers', stats.papers_count || 0);
    animateCounter('stat-questions', stats.questions_asked || 0);
    animateCounter('stat-summaries', stats.summaries_generated || 0);
    animateCounter('stat-citations', stats.citations_extracted || 0);
  } catch (err) {
    console.error("Failed to load app stats", err);
  }
}

function animateCounter(elementId, targetValue) {
  const el = document.getElementById(elementId);
  if (!el) return;
  let current = 0;
  const increment = Math.max(1, Math.ceil(targetValue / 20));
  const timer = setInterval(() => {
    current += increment;
    if (current >= targetValue) {
      current = targetValue;
      clearInterval(timer);
    }
    el.textContent = current.toLocaleString();
  }, 30);
}

// --- Documents Fetcher & Selector ---
async function loadDocuments() {
  try {
    const res = await fetch('/api/documents');
    const data = await res.json();
    AppState.documents = data.documents || [];
    
    updateDocumentDropdowns();
    renderRecentDocumentsGrid();
    
    // Update badge count
    const badge = document.getElementById('badge-doc-count');
    if (badge) badge.textContent = AppState.documents.length;
  } catch (err) {
    console.error("Error fetching documents", err);
  }
}

function updateDocumentDropdowns() {
  const selectors = document.querySelectorAll('.document-select');
  selectors.forEach(select => {
    const prevVal = select.value;
    select.innerHTML = '<option value="">-- Select a Research Paper --</option>';
    AppState.documents.forEach(doc => {
      const opt = document.createElement('option');
      opt.value = doc.id;
      opt.textContent = `${doc.filename} (${doc.page_count} pages)`;
      select.appendChild(opt);
    });
    if (prevVal) select.value = prevVal;
  });
}

function renderRecentDocumentsGrid() {
  const container = document.getElementById('recent-docs-grid');
  if (!container) return;

  if (AppState.documents.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">📄</div>
        <div class="empty-title">No documents uploaded yet</div>
        <p>Upload your first research paper to unlock AI analysis, Q&A, and summaries.</p>
        <button class="btn-primary" style="margin-top: 16px;" onclick="switchView('upload')">Upload Paper</button>
      </div>
    `;
    return;
  }

  let html = '';
  AppState.documents.slice(0, 6).forEach(doc => {
    html += `
      <div class="stat-card animate-scale-up" style="cursor: pointer;" onclick="selectDocumentAndChat(${doc.id})">
        <div class="stat-header">
          <div class="stat-icon indigo">📖</div>
          <span style="font-size: 0.75rem; color: var(--text-muted);">${doc.file_type} • ${doc.page_count} pgs</span>
        </div>
        <div style="font-weight: 700; font-size: 1rem; margin-bottom: 6px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
          ${doc.filename}
        </div>
        <div style="font-size: 0.82rem; color: var(--text-muted); display: flex; gap: 12px;">
          <span>⏱️ ${doc.reading_time} min read</span>
          <span>📝 ${doc.word_count} words</span>
        </div>
      </div>
    `;
  });
  container.innerHTML = html;
}

function selectDocumentAndChat(docId) {
  AppState.selectedDocumentId = docId;
  const select = document.getElementById('chat-doc-select');
  if (select) select.value = docId;
  switchView('chat');
}

// --- Toast Notifications Engine ---
function showToast(message, type = 'info') {
  let toastBox = document.getElementById('toast-box');
  if (!toastBox) {
    toastBox = document.createElement('div');
    toastBox.id = 'toast-box';
    toastBox.style.cssText = 'position: fixed; bottom: 24px; right: 24px; z-index: 9999; display: flex; flex-direction: column; gap: 10px;';
    document.body.appendChild(toastBox);
  }

  const toast = document.createElement('div');
  const bg = type === 'success' ? 'rgba(16, 185, 129, 0.9)' : type === 'error' ? 'rgba(239, 68, 68, 0.9)' : 'rgba(99, 102, 241, 0.9)';
  toast.style.cssText = `background: ${bg}; color: #FFF; padding: 12px 20px; border-radius: 12px; font-weight: 600; box-shadow: 0 10px 25px rgba(0,0,0,0.3); backdrop-filter: blur(10px); display: flex; align-items: center; gap: 10px; opacity: 0; transform: translateY(20px); transition: all 0.3s ease;`;
  
  toast.innerHTML = `<span>${type === 'success' ? '✅' : type === 'error' ? '⚠️' : 'ℹ️'}</span><span>${message}</span>`;
  toastBox.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '1';
    toast.style.transform = 'translateY(0)';
  }, 10);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(20px)';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}
