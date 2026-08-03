/* ==========================================================================
   ResearchMind AI - Advanced Features Engine
   (Summarizer, Citations, Notes, Paper Comparison, Smart Search, Insights, Timeline)
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  initFeatureHandlers();
});

function initFeatureHandlers() {
  initSummarizer();
  initCitations();
  initNotes();
  initComparison();
  initSmartSearch();
  initInsightsAndTimeline();
}

// ==========================================
// 1. AI SUMMARIZER SUITE
// ==========================================
function initSummarizer() {
  const genBtn = document.getElementById('summarize-btn');
  const docSelect = document.getElementById('summarize-doc-select');
  const typeSelect = document.getElementById('summarize-type-select');
  const resultBox = document.getElementById('summary-result-box');

  if (genBtn) {
    genBtn.addEventListener('click', async () => {
      const docId = docSelect ? docSelect.value : null;
      const type = typeSelect ? typeSelect.value : 'detailed';

      if (!docId) {
        showToast("Please select a research paper first", "error");
        return;
      }

      resultBox.innerHTML = `
        <div class="skeleton" style="height: 180px; width: 100%;"></div>
        <p style="text-align: center; color: var(--text-muted); margin-top: 14px;">Generating ${type.toUpperCase()} Summary with Groq AI...</p>
      `;

      try {
        const res = await fetch('/api/summarize', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ document_id: docId, summary_type: type })
        });
        const data = await res.json();
        if (!res.ok || data.error) {
          resultBox.innerHTML = `<div class="empty-state">⚠️ ${data.error || 'Failed to generate summary'}</div>`;
        } else {
          resultBox.innerHTML = `
            <div class="animate-fade-in">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; border-bottom: 1px solid var(--border-color); padding-bottom: 12px;">
                <span class="hero-badge" style="margin: 0;">Summary Type: ${type.toUpperCase()}</span>
                <button class="btn-secondary" style="padding: 6px 14px; font-size: 0.8rem;" onclick="copyElementText('summary-content-body')">📋 Copy Summary</button>
              </div>
              <div id="summary-content-body" class="chat-content" style="background: transparent; border: none; padding: 0;">
                ${renderSimpleMarkdown(data.content)}
              </div>
            </div>
          `;
          fetchInitialStats();
        }
      } catch (err) {
        resultBox.innerHTML = `<div class="empty-state">⚠️ Connection Error</div>`;
      }
    });
  }
}

// ==========================================
// 2. CITATION GENERATOR
// ==========================================
function initCitations() {
  const genBtn = document.getElementById('citation-btn');
  const docSelect = document.getElementById('citation-doc-select');
  const resultBox = document.getElementById('citation-result-box');

  if (genBtn) {
    genBtn.addEventListener('click', async () => {
      const docId = docSelect ? docSelect.value : null;
      if (!docId) {
        showToast("Please select a paper to cite", "error");
        return;
      }

      resultBox.innerHTML = `<div class="skeleton" style="height: 140px;"></div>`;

      try {
        const res = await fetch('/api/citations', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ document_id: docId })
        });
        const data = await res.json();
        if (!res.ok || data.error) {
          resultBox.innerHTML = `<div class="empty-state">⚠️ Failed to generate citations</div>`;
        } else {
          const c = data.citations;
          resultBox.innerHTML = `
            <div class="animate-fade-in" style="display: flex; flex-direction: column; gap: 16px;">
              <div class="glass-panel" style="margin: 0;">
                <div style="font-weight: 700; color: #A5B4FC; margin-bottom: 6px;">APA (7th Edition)</div>
                <div style="font-family: var(--font-mono); font-size: 0.9rem; background: rgba(0,0,0,0.3); padding: 12px; border-radius: 8px;" id="cit-apa">${c.apa}</div>
                <button class="btn-secondary" style="margin-top: 8px; padding: 4px 10px; font-size: 0.75rem;" onclick="copyTextById('cit-apa')">Copy APA</button>
              </div>

              <div class="glass-panel" style="margin: 0;">
                <div style="font-weight: 700; color: #C084FC; margin-bottom: 6px;">MLA (9th Edition)</div>
                <div style="font-family: var(--font-mono); font-size: 0.9rem; background: rgba(0,0,0,0.3); padding: 12px; border-radius: 8px;" id="cit-mla">${c.mla}</div>
                <button class="btn-secondary" style="margin-top: 8px; padding: 4px 10px; font-size: 0.75rem;" onclick="copyTextById('cit-mla')">Copy MLA</button>
              </div>

              <div class="glass-panel" style="margin: 0;">
                <div style="font-weight: 700; color: #34D399; margin-bottom: 6px;">IEEE</div>
                <div style="font-family: var(--font-mono); font-size: 0.9rem; background: rgba(0,0,0,0.3); padding: 12px; border-radius: 8px;" id="cit-ieee">${c.ieee}</div>
                <button class="btn-secondary" style="margin-top: 8px; padding: 4px 10px; font-size: 0.75rem;" onclick="copyTextById('cit-ieee')">Copy IEEE</button>
              </div>

              <div class="glass-panel" style="margin: 0;">
                <div style="font-weight: 700; color: #FBBF24; margin-bottom: 6px;">BibTeX</div>
                <pre style="font-family: var(--font-mono); font-size: 0.85rem; background: rgba(0,0,0,0.4); padding: 12px; border-radius: 8px; overflow-x: auto;" id="cit-bib">${c.bibtex}</pre>
                <button class="btn-secondary" style="margin-top: 8px; padding: 4px 10px; font-size: 0.75rem;" onclick="copyTextById('cit-bib')">Copy BibTeX</button>
              </div>
            </div>
          `;
          fetchInitialStats();
        }
      } catch (err) {
        resultBox.innerHTML = `<div class="empty-state">⚠️ Error loading citations</div>`;
      }
    });
  }
}

// ==========================================
// 3. RESEARCH NOTES ENGINE
// ==========================================
function initNotes() {
  const genBtn = document.getElementById('gen-notes-btn');
  const docSelect = document.getElementById('notes-doc-select');

  if (genBtn) {
    genBtn.addEventListener('click', async () => {
      const docId = docSelect ? docSelect.value : null;
      if (!docId) {
        showToast("Please select a paper for notes generation", "error");
        return;
      }
      showToast("Generating structured study notes...", "info");
      try {
        const res = await fetch('/api/notes/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ document_id: docId })
        });
        const data = await res.json();
        if (res.ok) {
          showToast("Research Note Created!", "success");
          loadNotesList();
        }
      } catch (err) {
        showToast("Failed to generate note", "error");
      }
    });
  }
}

window.loadNotesList = async function() {
  const container = document.getElementById('notes-list-container');
  if (!container) return;

  try {
    const res = await fetch('/api/notes');
    const data = await res.json();

    if (!data.notes || data.notes.length === 0) {
      container.innerHTML = `
        <div class="empty-state">
          <div class="empty-icon">📝</div>
          <div class="empty-title">No Saved Research Notes</div>
          <p>Select a paper above and click 'Generate Study Notebook' to create editable study notes.</p>
        </div>
      `;
      return;
    }

    let html = '';
    data.notes.forEach(note => {
      html += `
        <div class="glass-panel animate-scale-up" style="margin-bottom: 20px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <h3 style="font-size: 1.15rem; font-weight: 700; color: #A5B4FC;">${note.title}</h3>
            <div style="display: flex; gap: 8px;">
              <button class="btn-secondary" style="padding: 4px 10px; font-size: 0.75rem;" onclick="exportNotePdf(${note.id}, '${note.title}')">📄 PDF Export</button>
              <button class="btn-secondary" style="padding: 4px 10px; font-size: 0.75rem; color: var(--danger);" onclick="deleteNote(${note.id})">🗑️ Delete</button>
            </div>
          </div>
          <div style="font-size: 0.95rem; line-height: 1.6;">
            ${renderSimpleMarkdown(note.content)}
          </div>
        </div>
      `;
    });
    container.innerHTML = html;
  } catch (err) {
    console.error(err);
  }
};

async function deleteNote(noteId) {
  if (!confirm("Are you sure you want to delete this note?")) return;
  await fetch(`/api/notes/${noteId}`, { method: 'DELETE' });
  showToast("Note deleted", "info");
  loadNotesList();
}

async function exportNotePdf(noteId, title) {
  const noteObj = (await (await fetch('/api/notes')).json()).notes.find(n => n.id === noteId);
  if (!noteObj) return;

  const res = await fetch('/api/export', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      format: 'pdf',
      title: title,
      content: noteObj.content
    })
  });
  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `${title}.pdf`;
  document.body.appendChild(a);
  a.click();
  a.remove();
}

// ==========================================
// 4. PAPER COMPARISON ENGINE
// ==========================================
function initComparison() {
  const compBtn = document.getElementById('compare-btn');
  const resultBox = document.getElementById('compare-result-box');

  if (compBtn) {
    compBtn.addEventListener('click', async () => {
      const doc1Id = document.getElementById('compare-doc1-select').value;
      const doc2Id = document.getElementById('compare-doc2-select').value;

      if (!doc1Id || !doc2Id) {
        showToast("Please select two distinct research papers to compare", "error");
        return;
      }
      if (doc1Id === doc2Id) {
        showToast("Please select two DIFFERENT papers", "error");
        return;
      }

      resultBox.innerHTML = `
        <div class="skeleton" style="height: 240px;"></div>
        <p style="text-align: center; color: var(--text-muted); margin-top: 14px;">Comparing Papers with Groq LLM...</p>
      `;

      try {
        const res = await fetch('/api/compare', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ doc1_id: doc1Id, doc2_id: doc2Id })
        });
        const data = await res.json();
        if (!res.ok || data.error) {
          resultBox.innerHTML = `<div class="empty-state">⚠️ ${data.error || 'Comparison failed'}</div>`;
        } else {
          resultBox.innerHTML = `
            <div class="glass-panel animate-fade-in" style="margin-top: 20px;">
              <h3 style="margin-bottom: 16px; color: #A5B4FC;">Comparative Peer Review Analysis</h3>
              <div>${renderSimpleMarkdown(data.comparison)}</div>
            </div>
          `;
        }
      } catch (err) {
        resultBox.innerHTML = `<div class="empty-state">⚠️ Connection error during comparison</div>`;
      }
    });
  }
}

// ==========================================
// 5. SMART IN-DOCUMENT SEARCH
// ==========================================
function initSmartSearch() {
  const searchBtn = document.getElementById('search-btn');
  const searchInput = document.getElementById('search-input');
  const docSelect = document.getElementById('search-doc-select');
  const resultBox = document.getElementById('search-results-box');

  if (searchBtn && searchInput) {
    const runSearch = async () => {
      const query = searchInput.value.trim();
      const docId = docSelect ? docSelect.value : null;

      if (!query) {
        resultBox.innerHTML = '';
        return;
      }

      resultBox.innerHTML = `<div class="skeleton" style="height: 100px;"></div>`;

      try {
        const res = await fetch('/api/search', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ query: query, document_id: docId })
        });
        const data = await res.json();

        if (data.results.length === 0) {
          resultBox.innerHTML = `
            <div class="empty-state">
              <div class="empty-title">No occurrences found</div>
              <p>No exact keyword matches found for "${query}".</p>
            </div>
          `;
          return;
        }

        let html = `<div style="font-weight: 700; margin-bottom: 14px;">Found ${data.total_matches} match(es) for "${query}":</div>`;
        data.results.forEach(item => {
          html += `
            <div class="glass-panel" style="margin-bottom: 14px; padding: 18px;">
              <div style="font-weight: 700; color: #A5B4FC; margin-bottom: 8px;">📄 ${item.filename} (${item.matches_count} matches)</div>
              <div style="display: flex; flex-direction: column; gap: 8px;">
          `;
          item.snippets.forEach(s => {
            const highlighted = s.snippet.replace(new RegExp(`(${query})`, 'gi'), '<mark style="background: var(--accent); color: #FFF; padding: 0 4px; border-radius: 4px;">$1</mark>');
            html += `
              <div style="background: rgba(0,0,0,0.3); padding: 8px 12px; border-radius: 6px; font-size: 0.88rem;">
                <span style="font-weight: 700; color: var(--primary);">Page ${s.page}:</span> ${highlighted}
              </div>
            `;
          });
          html += `</div></div>`;
        });
        resultBox.innerHTML = html;

      } catch (err) {
        resultBox.innerHTML = `<div class="empty-state">⚠️ Search failed</div>`;
      }
    };

    searchBtn.addEventListener('click', runSearch);
    searchInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') runSearch(); });
  }
}

// ==========================================
// 6. AI INSIGHTS & TIMELINE
// ==========================================
function initInsightsAndTimeline() {
  const insightsBtn = document.getElementById('insights-btn');
  const timelineBtn = document.getElementById('timeline-btn');
  const docSelect = document.getElementById('insights-doc-select');
  const displayBox = document.getElementById('insights-display-box');

  if (insightsBtn) {
    insightsBtn.addEventListener('click', async () => {
      const docId = docSelect ? docSelect.value : null;
      if (!docId) { showToast("Please select a paper", "error"); return; }
      
      displayBox.innerHTML = `<div class="skeleton" style="height: 200px;"></div>`;
      try {
        const res = await fetch('/api/insights', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ document_id: docId })
        });
        const data = await res.json();
        displayBox.innerHTML = `
          <div class="glass-panel animate-scale-up" style="margin-top: 16px;">
            <h3 style="color: #34D399; margin-bottom: 12px;">🌟 AI Research Insights & Innovation Breakthroughs</h3>
            <div>${renderSimpleMarkdown(data.insights)}</div>
          </div>
        `;
      } catch (e) { displayBox.innerHTML = `<div class="empty-state">⚠️ Insights extraction failed</div>`; }
    });
  }

  if (timelineBtn) {
    timelineBtn.addEventListener('click', async () => {
      const docId = docSelect ? docSelect.value : null;
      if (!docId) { showToast("Please select a paper", "error"); return; }

      displayBox.innerHTML = `<div class="skeleton" style="height: 200px;"></div>`;
      try {
        const res = await fetch('/api/timeline', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ document_id: docId })
        });
        const data = await res.json();
        displayBox.innerHTML = `
          <div class="glass-panel animate-scale-up" style="margin-top: 16px;">
            <h3 style="color: #A5B4FC; margin-bottom: 12px;">⏱️ Research Discovery & Methodology Timeline</h3>
            <div>${renderSimpleMarkdown(data.timeline)}</div>
          </div>
        `;
      } catch (e) { displayBox.innerHTML = `<div class="empty-state">⚠️ Timeline extraction failed</div>`; }
    });
  }
}

// Helpers
function copyTextById(id) {
  const el = document.getElementById(id);
  if (el) {
    navigator.clipboard.writeText(el.innerText).then(() => {
      showToast("Copied to clipboard!", "success");
    });
  }
}

function copyElementText(id) {
  copyTextById(id);
}
