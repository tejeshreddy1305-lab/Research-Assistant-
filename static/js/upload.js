/* ==========================================================================
   ResearchMind AI - Document Drag & Drop File Upload Handler
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  initUploadHandlers();
});

function initUploadHandlers() {
  const dropZone = document.getElementById('drop-zone');
  const fileInput = document.getElementById('file-input');
  if (!dropZone || !fileInput) return;

  dropZone.addEventListener('click', () => fileInput.click());

  dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('drag-over');
  });

  dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('drag-over');
  });

  dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
    if (e.dataTransfer.files.length > 0) {
      handleFileUpload(e.dataTransfer.files[0]);
    }
  });

  fileInput.addEventListener('change', (e) => {
    if (fileInput.files.length > 0) {
      handleFileUpload(fileInput.files[0]);
    }
  });
}

async function handleFileUpload(file) {
  // Validate File Size (<= 20MB)
  if (file.size > 20 * 1024 * 1024) {
    showToast("File size exceeds 20MB limit", "error");
    return;
  }

  const progressCard = document.getElementById('upload-progress-card');
  const progressBar = document.getElementById('upload-progress-bar');
  const progressText = document.getElementById('upload-progress-text');
  const previewBox = document.getElementById('upload-preview-box');

  if (progressCard) progressCard.style.display = 'block';
  if (progressBar) progressBar.style.width = '20%';
  if (progressText) progressText.textContent = `Uploading ${file.name}...`;

  const formData = new FormData();
  formData.append('file', file);

  try {
    if (progressBar) progressBar.style.width = '60%';
    const res = await fetch('/api/upload', {
      method: 'POST',
      body: formData
    });

    const data = await res.json();

    if (!res.ok || data.error) {
      showToast(data.error || "Upload failed", "error");
      if (progressCard) progressCard.style.display = 'none';
      return;
    }

    if (progressBar) progressBar.style.width = '100%';
    if (progressText) progressText.textContent = "Processing & Extracting Document Text...";

    setTimeout(() => {
      if (progressCard) progressCard.style.display = 'none';
      showToast(`Successfully uploaded ${file.name}!`, "success");
      
      // Render Preview Card
      renderUploadedDocPreview(data.document);

      // Refresh Global State
      loadDocuments();
      fetchInitialStats();
    }, 600);

  } catch (err) {
    console.error("Upload failed", err);
    showToast("An unexpected error occurred during upload", "error");
    if (progressCard) progressCard.style.display = 'none';
  }
}

function renderUploadedDocPreview(doc) {
  const container = document.getElementById('upload-preview-box');
  if (!container) return;

  const meta = doc.metadata || {};
  container.innerHTML = `
    <div class="glass-panel animate-scale-up" style="margin-top: 24px;">
      <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px;">
        <div style="display: flex; align-items: center; gap: 14px;">
          <div class="stat-icon indigo" style="width: 52px; height: 52px; font-size: 1.5rem;">📄</div>
          <div>
            <h3 style="font-size: 1.2rem; font-weight: 700;">${doc.filename}</h3>
            <p style="color: var(--text-muted); font-size: 0.85rem;">Extracted Format: ${doc.file_type} • Uploaded just now</p>
          </div>
        </div>
        <button class="btn-primary" onclick="selectDocumentAndChat(${doc.id})">Start Research Chat 💬</button>
      </div>

      <div class="grid-4" style="margin-bottom: 0;">
        <div style="background: rgba(255,255,255,0.03); padding: 14px; border-radius: 12px;">
          <div style="color: var(--text-muted); font-size: 0.78rem;">Pages</div>
          <div style="font-weight: 700; font-size: 1.2rem; color: #A5B4FC;">${doc.page_count} Pages</div>
        </div>
        <div style="background: rgba(255,255,255,0.03); padding: 14px; border-radius: 12px;">
          <div style="color: var(--text-muted); font-size: 0.78rem;">Word Count</div>
          <div style="font-weight: 700; font-size: 1.2rem; color: #C084FC;">${doc.word_count.toLocaleString()} words</div>
        </div>
        <div style="background: rgba(255,255,255,0.03); padding: 14px; border-radius: 12px;">
          <div style="color: var(--text-muted); font-size: 0.78rem;">Est. Reading Time</div>
          <div style="font-weight: 700; font-size: 1.2rem; color: #34D399;">~${doc.reading_time} min</div>
        </div>
        <div style="background: rgba(255,255,255,0.03); padding: 14px; border-radius: 12px;">
          <div style="color: var(--text-muted); font-size: 0.78rem;">Author / Title</div>
          <div style="font-weight: 600; font-size: 0.9rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="${meta.author || 'Unknown'}">
            ${meta.author || 'Extracted Author'}
          </div>
        </div>
      </div>
    </div>
  `;
}
