from utils.ai_helper import ask_groq

SUMMARY_PROMPTS = {
    "short": "Provide a concise, 2-3 sentence high-level executive summary of this paper.",
    "detailed": "Provide an in-depth comprehensive summary of this research paper covering background, methods, experiments, and conclusions.",
    "bullet": "Summarize the key points of this research paper as clean, well-formatted bullet points.",
    "executive": "Write an Executive Summary suitable for C-level executives and research directors, highlighting key metrics, ROI, and strategic takeaways.",
    "highlights": "Extract the top 5-7 Research Highlights and breakthrough moments from this paper.",
    "contributions": "Detail the Novel Contributions and key scientific advancements proposed by the authors.",
    "limitations": "Identify and explain all Limitations, assumptions, and potential failure modes mentioned or implicit in the paper.",
    "future": "Detail the Future Work, open research questions, and upcoming extensions mentioned in the paper.",
    "methodology": "Explain the exact Methodology, architecture, algorithms, and theoretical formulations used in detail.",
    "dataset": "Describe the Datasets, benchmarks, sample sizes, preprocessing steps, and data splits used in the research.",
    "results": "Detail the experimental Results, quantitative metrics, ablation studies, and baseline comparisons."
}

def generate_summary(doc_title, doc_text, summary_type="detailed"):
    prompt_instruction = SUMMARY_PROMPTS.get(summary_type.lower(), SUMMARY_PROMPTS["detailed"])
    
    system_instruction = (
        "You are ResearchMind AI, an elite academic summarizer. "
        "Summarize the provided research paper strictly based on its context. "
        "Use modern markdown with clear bold headers, tables where appropriate, and crisp bullet lists."
    )
    
    truncated_text = doc_text[:20000] if len(doc_text) > 20000 else doc_text

    user_prompt = f"""
Document Title: {doc_title}
Summary Type Requested: {summary_type.upper()}

Instructions:
{prompt_instruction}

--- RESEARCH PAPER TEXT ---
{truncated_text}
--- END RESEARCH PAPER TEXT ---
"""
    return ask_groq(user_prompt, system_instruction=system_instruction)
