import os
import json
import re
from flask import Flask, render_template, request, jsonify, send_file, Response
from werkzeug.utils import secure_filename
from utils.database import (
    init_db, save_document, get_all_documents, get_document_by_id, delete_document,
    save_chat, get_chats_for_doc, clear_chats,
    save_summary, get_summaries,
    save_note, get_notes, update_note, delete_note,
    get_app_stats
)
from utils.pdf_parser import parse_document
from utils.ai_helper import (
    answer_question_with_context, explain_page_context,
    compare_documents, generate_ai_insights, generate_research_timeline
)
from utils.summarizer import generate_summary
from utils.citation import generate_citations
from utils.notes import generate_research_notes, export_to_pdf_bytes

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "researchmind_ai_secret_key_2026")

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # 20 MB Upload Limit

# Initialize SQLite tables
init_db()

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'md'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

# --- Document Upload & Management Endpoints ---

@app.route('/api/upload', methods=['POST'])
def upload_document():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Ensure unique filename if duplicate
        base, ext = os.path.splitext(filename)
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        counter = 1
        while os.path.exists(save_path):
            filename = f"{base}_{counter}{ext}"
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            counter += 1
            
        file.save(save_path)
        file_size = os.path.getsize(save_path)
        
        try:
            parsed = parse_document(save_path)
            doc_id = save_document(
                filename=filename,
                filepath=save_path,
                file_type=ext.lstrip('.').upper(),
                file_size=file_size,
                page_count=parsed['page_count'],
                word_count=parsed['word_count'],
                reading_time=parsed['reading_time'],
                metadata_dict=parsed['metadata'],
                raw_text=parsed['raw_text']
            )
            doc_data = get_document_by_id(doc_id)
            doc_data['pages'] = parsed['pages']
            return jsonify({"success": True, "document": doc_data}), 201
        except Exception as e:
            if os.path.exists(save_path):
                os.remove(save_path)
            return jsonify({"error": f"Failed to parse document: {str(e)}"}), 500
    
    return jsonify({"error": "Invalid file format. Supported: PDF, DOCX, TXT."}), 400

@app.route('/api/documents', methods=['GET'])
def list_documents():
    docs = get_all_documents()
    return jsonify({"documents": docs})

@app.route('/api/documents/<int:doc_id>', methods=['GET'])
def get_document(doc_id):
    doc = get_document_by_id(doc_id)
    if not doc:
        return jsonify({"error": "Document not found"}), 404
    # Re-parse or supply pages
    try:
        parsed = parse_document(doc['filepath'])
        doc['pages'] = parsed['pages']
    except Exception:
        doc['pages'] = [{"page": 1, "text": doc.get('raw_text', '')}]
    return jsonify({"document": doc})

@app.route('/api/documents/<int:doc_id>', methods=['DELETE'])
def remove_document(doc_id):
    doc = get_document_by_id(doc_id)
    if doc:
        if os.path.exists(doc['filepath']):
            try:
                os.remove(doc['filepath'])
            except Exception:
                pass
        delete_document(doc_id)
        return jsonify({"success": True, "message": "Document deleted"})
    return jsonify({"error": "Document not found"}), 404

# --- AI Chat & Q&A Endpoints ---

@app.route('/api/chat', methods=['POST'])
def chat_qa():
    data = request.json or {}
    user_query = data.get('query', '').strip()
    doc_id = data.get('document_id')

    if not user_query:
        return jsonify({"error": "Query cannot be empty"}), 400

    doc_context = ""
    doc_title = "General Research Assistant"
    
    if doc_id:
        doc = get_document_by_id(doc_id)
        if doc:
            doc_context = doc.get('raw_text', '')
            doc_title = doc.get('filename', '')

    # Check for specific page prompt e.g., "explain page 4"
    page_match = re.search(r'explain\s+page\s+(\d+)', user_query.lower())
    if page_match and doc_id:
        page_num = int(page_match.group(1))
        doc = get_document_by_id(doc_id)
        parsed = parse_document(doc['filepath'])
        target_page = next((p for p in parsed['pages'] if p['page'] == page_num), None)
        if target_page:
            ai_reply = explain_page_context(doc_title, page_num, target_page['text'])
        else:
            ai_reply = f"Page {page_num} could not be found in document '{doc_title}'. Total pages: {parsed['page_count']}."
    else:
        ai_reply = answer_question_with_context(doc_title, doc_context, user_query)

    save_chat(doc_id, user_query, ai_reply)
    return jsonify({"query": user_query, "response": ai_reply})

@app.route('/api/chats', methods=['GET'])
def fetch_chats():
    doc_id = request.args.get('document_id', type=int)
    chats = get_chats_for_doc(doc_id)
    return jsonify({"chats": chats})

@app.route('/api/chats/clear', methods=['POST'])
def clear_chat_history():
    data = request.json or {}
    doc_id = data.get('document_id')
    clear_chats(doc_id)
    return jsonify({"success": True})

# --- Summarizer Endpoints ---

@app.route('/api/summarize', methods=['POST'])
def run_summarizer():
    data = request.json or {}
    doc_id = data.get('document_id')
    summary_type = data.get('summary_type', 'detailed')

    if not doc_id:
        return jsonify({"error": "Please select a document first"}), 400

    doc = get_document_by_id(doc_id)
    if not doc:
        return jsonify({"error": "Document not found"}), 404

    content = generate_summary(doc['filename'], doc['raw_text'], summary_type)
    save_summary(doc_id, summary_type, content)

    return jsonify({
        "document_id": doc_id,
        "summary_type": summary_type,
        "content": content
    })

@app.route('/api/summaries', methods=['GET'])
def list_summaries():
    doc_id = request.args.get('document_id', type=int)
    summaries = get_summaries(doc_id)
    return jsonify({"summaries": summaries})

# --- Citation Generator Endpoints ---

@app.route('/api/citations', methods=['POST'])
def get_paper_citations():
    data = request.json or {}
    doc_id = data.get('document_id')
    if not doc_id:
        return jsonify({"error": "Document ID required"}), 400

    doc = get_document_by_id(doc_id)
    if not doc:
        return jsonify({"error": "Document not found"}), 404

    citations = generate_citations(doc['filename'], doc['metadata'], doc['raw_text'])
    return jsonify({"citations": citations, "document": doc})

# --- Research Notes Endpoints ---

@app.route('/api/notes/generate', methods=['POST'])
def create_ai_notes():
    data = request.json or {}
    doc_id = data.get('document_id')
    if not doc_id:
        return jsonify({"error": "Document ID required"}), 400

    doc = get_document_by_id(doc_id)
    if not doc:
        return jsonify({"error": "Document not found"}), 404

    notes_content = generate_research_notes(doc['filename'], doc['raw_text'])
    title = f"Study Notes: {doc['filename']}"
    note_id = save_note(doc_id, title, notes_content, tags="AI-Generated, Paper Review")

    return jsonify({"id": note_id, "title": title, "content": notes_content, "document_id": doc_id})

@app.route('/api/notes', methods=['GET'])
def fetch_notes():
    notes = get_notes()
    return jsonify({"notes": notes})

@app.route('/api/notes/<int:note_id>', methods=['PUT'])
def edit_note(note_id):
    data = request.json or {}
    title = data.get('title', 'Untitled Note')
    content = data.get('content', '')
    tags = data.get('tags', '')
    update_note(note_id, title, content, tags)
    return jsonify({"success": True})

@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
def remove_note(note_id):
    delete_note(note_id)
    return jsonify({"success": True})

# --- Paper Comparison Endpoint ---

@app.route('/api/compare', methods=['POST'])
def run_paper_comparison():
    data = request.json or {}
    doc1_id = data.get('doc1_id')
    doc2_id = data.get('doc2_id')

    if not doc1_id or not doc2_id:
        return jsonify({"error": "Please select two documents to compare"}), 400

    doc1 = get_document_by_id(doc1_id)
    doc2 = get_document_by_id(doc2_id)

    if not doc1 or not doc2:
        return jsonify({"error": "One or both documents not found"}), 404

    comparison_md = compare_documents(
        doc1['filename'], doc1['raw_text'],
        doc2['filename'], doc2['raw_text']
    )

    return jsonify({
        "doc1": doc1,
        "doc2": doc2,
        "comparison": comparison_md
    })

# --- Smart Search Endpoint ---

@app.route('/api/search', methods=['POST'])
def smart_search():
    data = request.json or {}
    query = data.get('query', '').strip()
    doc_id = data.get('document_id')

    if not query:
        return jsonify({"results": [], "total_matches": 0})

    docs_to_search = []
    if doc_id:
        doc = get_document_by_id(doc_id)
        if doc:
            docs_to_search.append(doc)
    else:
        docs_to_search = get_all_documents()

    results = []
    total_matches = 0

    for doc in docs_to_search:
        try:
            parsed = parse_document(doc['filepath'])
            doc_matches = []
            for p in parsed['pages']:
                lines = p['text'].split('\n')
                for line in lines:
                    if query.lower() in line.lower():
                        total_matches += 1
                        doc_matches.append({
                            "page": p['page'],
                            "snippet": line.strip()
                        })
            if doc_matches:
                results.append({
                    "document_id": doc['id'],
                    "filename": doc['filename'],
                    "matches_count": len(doc_matches),
                    "snippets": doc_matches[:10]  # Top 10 snippets per doc
                })
        except Exception:
            continue

    return jsonify({"query": query, "results": results, "total_matches": total_matches})

# --- AI Insights & Timeline Endpoints ---

@app.route('/api/insights', methods=['POST'])
def fetch_ai_insights():
    data = request.json or {}
    doc_id = data.get('document_id')
    if not doc_id:
        return jsonify({"error": "Please select a document first"}), 400

    doc = get_document_by_id(doc_id)
    if not doc:
        return jsonify({"error": "Document not found"}), 404

    insights = generate_ai_insights(doc['filename'], doc['raw_text'])
    return jsonify({"insights": insights, "document": doc})

@app.route('/api/timeline', methods=['POST'])
def fetch_timeline():
    data = request.json or {}
    doc_id = data.get('document_id')
    if not doc_id:
        return jsonify({"error": "Please select a document first"}), 400

    doc = get_document_by_id(doc_id)
    if not doc:
        return jsonify({"error": "Document not found"}), 404

    timeline = generate_research_timeline(doc['filename'], doc['raw_text'])
    return jsonify({"timeline": timeline, "document": doc})

# --- Export Endpoint ---

@app.route('/api/export', methods=['POST'])
def export_file():
    data = request.json or {}
    export_format = data.get('format', 'txt').lower()
    title = data.get('title', 'ResearchMind_Export')
    content = data.get('content', '')

    safe_title = secure_filename(title) or "export"

    if export_format == 'pdf':
        pdf_bytes = export_to_pdf_bytes(title, content)
        return Response(
            pdf_bytes,
            mimetype='application/pdf',
            headers={'Content-Disposition': f'attachment;filename={safe_title}.pdf'}
        )
    elif export_format == 'md':
        return Response(
            content,
            mimetype='text/markdown',
            headers={'Content-Disposition': f'attachment;filename={safe_title}.md'}
        )
    else:
        return Response(
            content,
            mimetype='text/plain',
            headers={'Content-Disposition': f'attachment;filename={safe_title}.txt'}
        )

# --- App Statistics Endpoint ---

@app.route('/api/stats', methods=['GET'])
def get_stats():
    return jsonify(get_app_stats())

if __name__ == '__main__':
    port = int(os.getenv("PORT", 5001))
    print(f"🚀 Starting ResearchMind AI Server on http://127.0.0.1:{port}")
    app.run(debug=True, port=port)
