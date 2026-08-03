# 🚀 ResearchMind AI — Premium AI-Powered Research Assistant

> **Transform your academic workflow with AI-driven paper parsing, Q&A, multi-level summarization, comparative analysis, and citation generation.**

![ResearchMind AI Tech Stack](https://img.shields.io/badge/Backend-Flask-000000?style=for-the-badge&logo=flask)
![Groq API](https://img.shields.io/badge/AI-Groq%20llama--3.3--70b--versatile-6366F1?style=for-the-badge)
![UI Aesthetics](https://img.shields.io/badge/Design-SaaS%20Glassmorphism-8B5CF6?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge)

---

## 🌟 Overview

**ResearchMind AI** is an intelligent academic research assistant engineered to help students, researchers, and engineers analyze, summarize, and synthesize complex research papers, PDFs, and technical documents.

Built with a high-end **SaaS dark glassmorphic design system** inspired by ChatGPT, Perplexity, Claude, and Linear, ResearchMind AI combines speed, elegant micro-animations, and Groq's high-throughput `llama-3.3-70b-versatile` LLM engine.

---

## ✨ Features & Capabilities

- 📄 **Multi-Format Document Parsing**: Drag-and-drop support for **PDF, DOCX, and TXT** documents (up to 20MB). Uses PyMuPDF (`fitz`) to compute word count, page breakdown, reading time estimates, and metadata extraction.
- 💬 **ChatGPT-Style AI Research Chat**: Interactive context-aware Q&A interface with suggested prompt chips (*"Summarize this paper"*, *"Explain methodology"*, *"Find limitations"*, *"Explain page X"*).
- ⚡ **Multi-Level AI Summarizer**: 11 summary depths including Executive Summaries, Bullet Breakdowns, Research Highlights, Methodology, Results, and Limitations.
- 📜 **Instant Citation Generator**: Auto-formats accurate academic citations in **APA (7th)**, **MLA (9th)**, **IEEE**, **Chicago**, and **BibTeX** with one-click copy and download.
- 📝 **Automated Study Notebooks**: Generates structured, editable research notes saved in SQLite, with instant downloadable **PDF export** rendered using ReportLab.
- 📊 **Side-by-Side Paper Comparison**: Analyzes two research papers simultaneously across Objectives, Methodology, Datasets, Accuracy, Limitations, and Strategic Takeaways.
- 🔍 **Smart In-Document Search**: High-speed keyword search across document text, providing highlighted snippets and exact page numbers.
- 💡 **AI Innovation Insights & Timeline**: Uncovers unaddressed research gaps, future research ideas, real-world industry applications, and chronological methodology flowcharts.

---

## 🛠️ Tech Stack

- **Frontend**: HTML5, Vanilla CSS3 (Dark Theme `#09090B`, Glassmorphism, CSS Keyframe Animations), Vanilla JavaScript (Modular ES6 State Manager)
- **Backend**: Python 3.10+ & Flask framework
- **AI Model**: **Groq API** (`llama-3.3-70b-versatile`)
- **Database**: SQLite3 (`database.db`)
- **Document Extractors**: PyMuPDF (`fitz`), `python-docx`
- **PDF Exporter**: ReportLab (`reportlab.platypus`)

---

## 📂 Project Structure

```
ResearchMindAI/
│
├── app.py                  # Primary Flask controller & REST API endpoints
├── requirements.txt        # Python package dependencies
├── .env.example            # Environment variables configuration template
├── database.db             # Auto-generated SQLite database
│
├── utils/
│   ├── database.py         # SQLite schema initialization and ORM queries
│   ├── pdf_parser.py       # PyMuPDF & DOCX text/metadata extractor
│   ├── ai_helper.py        # Groq client integration & prompt engines
│   ├── summarizer.py       # Multi-type summarization generator logic
│   ├── citation.py         # Citation formatter (APA, MLA, IEEE, BibTeX)
│   └── notes.py            # Study notebook generator & ReportLab PDF engine
│
├── static/
│   ├── css/
│   │   ├── style.css       # Core SaaS design system, layout, glassmorphism
│   │   └── animations.css  # Micro-animations, typing loaders, shimmer
│   └── js/
│       ├── app.js          # App state manager & tab router
│       ├── upload.js       # Drag & drop upload handler
│       ├── chat.js         # ChatGPT-style conversation engine
│       └── features.js     # Summarizer, Citations, Notes, Comparison, Search
│
├── templates/
│   └── index.html          # Main SPA interface container
│
└── uploads/                # Directory for uploaded document files
```

---

## ⚡ Quick Start & Setup

### 1. Clone or Open Project
Navigate to the root project directory in your terminal:
```bash
cd "e:/New folder/Projects/Research assistant"
```

### 2. Install Dependencies
Install all required Python packages:
```bash
pip install -r requirements.txt
```

### 3. Set Up Environment Variables
Copy `.env.example` to `.env` and add your **Groq API Key**:
```env
FLASK_ENV=development
SECRET_KEY=researchmind_ai_secret_key_2026

# Obtain a free key at https://console.groq.com
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Run Application
Launch the Flask dev server:
```bash
python app.py
```
Open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 📄 License

Distributed under the **MIT License**. Free for academic, commercial, and personal use.
