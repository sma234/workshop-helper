import os
import re
import time
from dotenv import load_dotenv

# Φόρτωση των μεταβλητών περιβάλλοντος πριν τον ορισμό των LLMs
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from core.tools.ast_validator import validate_python_ast
from core.graph.state import AgentState

# --- 1. ΟΡΙΣΜΟΣ MODELS ΜΕ RATE LIMIT PROTECTION ---

# A. Groq (Llama 3.3)
groq_llm = ChatGroq(
    model_name="llama-3.3-70b-versatile",
    temperature=0.2,
    groq_api_key=os.getenv("GROQ_API_KEY")
) if os.getenv("GROQ_API_KEY") else None

# B. OpenRouter (Open-source free models)
openrouter_llm = ChatOpenAI(
    model="meta-llama/llama-3.3-70b-instruct:free",
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    temperature=0.2
) if os.getenv("OPENROUTER_API_KEY") else None

# C. Google Gemini (1.5 Flash με max_retries)
gemini_llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0.2,
    max_retries=5
)

# --- 2. FALLBACK CHAIN ---
fallback_list = [m for m in [groq_llm, openrouter_llm] if m is not None]
unified_llm = gemini_llm.with_fallbacks(fallback_list) if fallback_list else gemini_llm


# --- 3. AGENT NODES ---

def researcher_node(state: AgentState) -> AgentState:
    llm_to_use = groq_llm or unified_llm
    
    prompt = f"""
    Analyze the technical documentation provided below. Extract core architecture primitives, 
    prerequisites, and code examples suitable for an educational workshop.

    Source Input: {state['target_url_or_doc']}
    Target Audience Level: {state['audience_level']}

    Output a clean, structured technical briefing.
    """
    response = llm_to_use.invoke([HumanMessage(content=prompt)])
    state["research_notes"] = response.content
    time.sleep(1)
    return state


def content_builder_node(state: AgentState) -> AgentState:
    llm_to_use = unified_llm
    
    feedback = ""
    if state.get("validation_errors"):
        errors_str = "\n".join(state["validation_errors"])
        feedback = f"\n\nCRITICAL FIX REQUIRED: Previous code failed syntax checking with errors:\n{errors_str}\nCorrect all python code blocks!"

    prompt = f"""
    Build a step-by-step Codelab in Markdown format using the technical briefing below.

    Briefing:
    {state['research_notes']}

    Workshop Duration: {state['duration']}

    Requirements:
    - Include Step Objectives, Explanations, Code Snippets in ```python blocks, and Expected Outputs.{feedback}
    """
    response = llm_to_use.invoke([HumanMessage(content=prompt)])
    content = response.content
    
    python_blocks = re.findall(r"```python(.*?)```", content, re.DOTALL)
    
    state["draft_content"] = content
    state["code_snippets"] = [block.strip() for block in python_blocks]
    time.sleep(1)
    return state


def judge_node(state: AgentState) -> AgentState:
    errors = []
    for idx, snippet in enumerate(state.get("code_snippets", []), start=1):
        if not snippet:
            continue
        res = validate_python_ast(snippet)
        if not res["valid"]:
            errors.append(f"Snippet #{idx}: {res['error']}")

    state["retry_count"] = state.get("retry_count", 0) + 1

    if errors and state["retry_count"] <= 3:
        state["validation_errors"] = errors
        state["status"] = "RETRY"
    else:
        state["validation_errors"] = []
        state["final_output"] = state["draft_content"]
        state["status"] = "APPROVED"
        
    return state
