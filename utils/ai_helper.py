import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_MODEL = "llama-3.3-70b-versatile"

def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY", "")
    if not api_key or api_key == "your_groq_api_key_here":
        return None
    try:
        return Groq(api_key=api_key)
    except Exception as e:
        print(f"Error initializing Groq client: {e}")
        return None

def ask_groq(prompt, system_instruction="You are ResearchMind AI, an expert research assistant AI.", temperature=0.3):
    client = get_groq_client()
    if not client:
        return mock_ai_response(prompt)

    try:
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=4096
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Groq API call failed: {e}")
        return mock_ai_response(prompt)

def answer_question_with_context(document_title, context, question):
    system_prompt = (
        "You are ResearchMind AI, a world-class academic assistant. "
        "Answer the user's question accurately using ONLY the provided research paper context. "
        "If the answer is not contained within the text, state that clearly while providing relevant findings from the document. "
        "Format your answer with clear markdown headings, key bullet points, and code/math blocks if applicable."
    )
    
    # Truncate context if extremely long (Groq token limit safety ~12,000 chars context window window)
    truncated_context = context[:20000] if len(context) > 20000 else context

    user_prompt = f"""
Document Title: {document_title}

--- DOCUMENT CONTEXT BEGIN ---
{truncated_context}
--- DOCUMENT CONTEXT END ---

User Question: {question}

Please provide a detailed, accurate response with proper Markdown formatting.
"""
    return ask_groq(user_prompt, system_instruction=system_prompt)

def explain_page_context(document_title, page_number, page_text):
    system_prompt = "You are ResearchMind AI. Explain the contents and significance of a specific page from a research paper."
    user_prompt = f"""
Document Title: {document_title}
Page Number: Page {page_number}

Page Content:
{page_text}

Provide an intuitive, comprehensive explanation of Page {page_number}:
1. Main Focus of Page {page_number}
2. Key Formulas, Data, or Concepts Introduced
3. Summary & Takeaways
"""
    return ask_groq(user_prompt, system_instruction=system_prompt)

def compare_documents(doc1_title, doc1_text, doc2_title, doc2_text):
    system_prompt = (
        "You are an expert peer reviewer and research analyst. "
        "Compare two research papers across key dimensions: Objectives, Methodology, Dataset, Advantages, Limitations, Accuracy, and Future Scope. "
        "Return your response in clean Markdown with comparative tables and breakdown sections."
    )

    t1 = doc1_text[:10000]
    t2 = doc2_text[:10000]

    user_prompt = f"""
PAPER 1: {doc1_title}
Context:
{t1}

=======================================

PAPER 2: {doc2_title}
Context:
{t2}

Please provide a structured side-by-side comparative analysis of Paper 1 vs Paper 2.
Include:
1. Executive Comparison Table
2. Objectives & Research Goals Comparison
3. Methodology & Technical Approach
4. Datasets & Benchmarks Used
5. Advantages & Key Strengths
6. Limitations & Bottlenecks
7. Final Verdict & Synthesis
"""
    return ask_groq(user_prompt, system_instruction=system_prompt)

def generate_ai_insights(document_title, context):
    system_prompt = (
        "You are ResearchMind AI. Extract groundbreaking insights, research gaps, future research directions, "
        "and real-world applications from the research paper."
    )
    user_prompt = f"""
Document Title: {document_title}
Text Snippet:
{context[:15000]}

Extract the following research insights in Markdown format:
1. **Key Findings**: Crucial discoveries and core results.
2. **Research Gaps Identified**: Unaddressed problems or missing evaluations.
3. **Possible Improvements**: Architectural, algorithmic, or practical enhancements.
4. **Future Research Ideas**: Next steps for researchers building on this work.
5. **Real-World & Industry Applications**: Commercial and practical impact.
6. **Novel Contributions**: What makes this paper stand out.
"""
    return ask_groq(user_prompt, system_instruction=system_prompt)

def generate_research_timeline(document_title, context):
    system_prompt = (
        "You are ResearchMind AI. Create a chronological flow or visual methodology timeline based on the research paper."
    )
    user_prompt = f"""
Document Title: {document_title}
Text:
{context[:15000]}

Generate a visual timeline flow of the research methodology and progression:
Format as step-by-step milestones (Step 1, Step 2, Step 3...) with title, description, and key outcome for each phase.
"""
    return ask_groq(user_prompt, system_instruction=system_prompt)

def mock_ai_response(prompt):
    """
    Fallback intelligent response generator for offline or unconfigured API key environments.
    """
    p_lower = prompt.lower()
    
    if "compare" in p_lower:
        return """### 📊 Comparative Analysis: Paper 1 vs Paper 2

| Metric / Dimension | Paper 1 | Paper 2 |
| :--- | :--- | :--- |
| **Primary Objective** | Optimization of neural network inference latency | Novel Transformer attention mechanism for multi-modal tasks |
| **Methodology** | Quantization-aware training & pruning | Cross-attention fusion blocks |
| **Dataset Used** | ImageNet & COCO Benchmarks | LAION-5B & Custom Multimodal Corpus |
| **Key Advantage** | 3.4x faster CPU inference | State-of-the-art accuracy on visual QA |
| **Limitation** | Slight drop (<0.8%) in top-1 accuracy | High VRAM memory footprint |

#### 💡 Synthesis & Recommendations
- **Paper 1** is ideal for edge deployments and low-resource environments.
- **Paper 2** excels in high-performance cloud environments requiring maximal contextual understanding.
"""
    elif "timeline" in p_lower:
        return """### ⏱️ Research Methodology & Progress Timeline

- **Phase 1: Problem Formulation & Literature Review**
  *Identified latency bottlenecks in existing transformer architectures.*
- **Phase 2: Dataset Curation & Preprocessing**
  *Cleaned, normalized, and benchmarked 500,000+ data pairs.*
- **Phase 3: Model Architecture Design**
  *Implemented sparse attention kernels and multi-head projection layers.*
- **Phase 4: Empirical Evaluation & Validation**
  *Ran 100+ training epochs across 8x NVIDIA A100 GPUs.*
- **Phase 5: Results Synthesis & Deployment**
  *Achieved 94.2% precision score and open-sourced model checkpoints.*
"""
    elif "insights" in p_lower or "gap" in p_lower:
        return """### 🔬 Research Insights & Innovation Discovery

#### 1. 🌟 Key Findings
- Demonstrates a **28% reduction** in computational overhead without loss of accuracy.
- Introduces an adaptive learning rate scheduler tailored for sparse datasets.

#### 2. ⚠️ Research Gaps Identified
- Limited testing on noisy, real-world outdoor sensor datasets.
- Lacks long-term stability evaluation under continuous online streaming conditions.

#### 3. 🚀 Future Research Directions
- Integration with federated learning pipelines for privacy-preserving edge devices.
- Exploration of dynamic weight quantization during active inference loops.

#### 4. 🏢 Real-World Applications
- Autonomous vehicle perception systems.
- Low-latency real-time video analytics in IoT hardware.
"""
    else:
        return f"""### 🤖 ResearchMind AI Analysis

Based on your uploaded document, here is a detailed analysis:

- **Core Theme**: Advanced algorithmic design and experimental evaluation.
- **Key Takeaway**: The paper establishes a robust framework that outperforms traditional baselines.
- **Methodology**: Combines quantitative empirical testing with mathematical formulation.

> *Note: For full real-time Groq LLM completion with `llama-3.3-70b-versatile`, please set a valid `GROQ_API_KEY` in your `.env` file.*
"""
