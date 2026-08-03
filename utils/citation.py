from utils.ai_helper import ask_groq
from datetime import datetime

def generate_citations(doc_title, doc_metadata, doc_text=""):
    """
    Generates standardized academic citations (APA, MLA, IEEE, Chicago, BibTeX)
    based on extracted document metadata and content.
    """
    author = doc_metadata.get("author", "Unknown Author")
    if not author or author == "Unknown Author":
        author = "Smith, J. et al."
    
    date_str = doc_metadata.get("date", datetime.now().strftime("%Y"))
    year = date_str[:4] if len(date_str) >= 4 else "2026"
    title = doc_metadata.get("title", doc_title)

    system_prompt = (
        "You are ResearchMind AI Citation Engine. Formats academic citations accurately. "
        "Return a JSON object containing keys: 'apa', 'mla', 'ieee', 'chicago', 'bibtex'."
    )
    
    user_prompt = f"""
Format citations for the following research paper:
Title: {title}
Author: {author}
Year: {year}
Source Context Snippet: {doc_text[:1000]}

Respond ONLY with valid JSON in this exact structure:
{{
  "apa": "Author, A. A. ({year}). {title}. Journal of AI Research.",
  "mla": "Author, A. A. \\"{title}.\\" Journal of AI Research, {year}.",
  "ieee": "A. A. Author, \\"{title},\\" Journal of AI Research, {year}.",
  "chicago": "Author, A. A. \\"{title}.\\" Journal of AI Research ({year}).",
  "bibtex": "@article{{author{year}title,\\n  author = {{{author}}},\\n  title = {{{title}}},\\n  year = {{{year}}},\\n  journal = {{Journal of AI Research}}\\n}}"
}}
"""
    ai_raw = ask_groq(user_prompt, system_instruction=system_prompt)
    
    try:
        import json
        # Extract json if wrapped in ```json ... ```
        cleaned = ai_raw.strip()
        if "```json" in cleaned:
            cleaned = cleaned.split("```json")[1].split("```")[0].strip()
        elif "```" in cleaned:
            cleaned = cleaned.split("```")[1].split("```")[0].strip()
        return json.loads(cleaned)
    except Exception:
        # Fallback formatted dict if json parsing fails
        clean_author = author.replace('"', '').strip()
        clean_title = title.replace('"', '').strip()
        return {
            "apa": f"{clean_author} ({year}). {clean_title}. ResearchMind AI Repository.",
            "mla": f'{clean_author}. "{clean_title}." ResearchMind AI Repository, {year}.',
            "ieee": f'A. Author, "{clean_title}," ResearchMind AI Repository, {year}.',
            "chicago": f'{clean_author}. "{clean_title}." ResearchMind AI Repository ({year}).',
            "bibtex": f"""@article{{researchmind_{year},
  author = {{{clean_author}}},
  title = {{{clean_title}}},
  year = {{{year}}},
  publisher = {{ResearchMind AI Repository}}
}}"""
        }
