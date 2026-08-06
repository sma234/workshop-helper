import os
import sys
from dotenv import load_dotenv
from core.graph.workflow import build_codelab_graph
from exporters.notebook_exporter import export_to_ipynb

def main():
    load_dotenv()
    
    if not os.getenv("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY variable not configured.")
        sys.exit(1)

    print("=== Multi-Agent Codelab Engine CLI ===")
    doc_input = input("Enter documentation text or topic: ").strip()
    audience = input("Audience level [Beginner/Intermediate/Advanced] (default: Intermediate): ").strip() or "Intermediate"
    duration = input("Workshop duration (default: 60 mins): ").strip() or "60 mins"

    print("\n[+] Initializing LangGraph agent graph...")
    graph = build_codelab_graph()

    initial_state = {
        "target_url_or_doc": doc_input,
        "audience_level": audience,
        "duration": duration,
        "research_notes": "",
        "draft_content": "",
        "code_snippets": [],
        "validation_errors": [],
        "retry_count": 0,
        "final_output": "",
        "status": "START"
    }

    final_state = graph.invoke(initial_state)
    output_md = final_state.get("final_output", "")

    os.makedirs("output", exist_ok=True)
    
    md_file = "output/generated_codelab.md"
    with open(md_file, "w", encoding="utf-8") as f:
        f.write(output_md)
    print(f"[✓] Markdown output saved to: {md_file}")

    nb_file = export_to_ipynb(output_md, "output/generated_codelab.ipynb")
    print(f"[✓] Notebook saved to: {nb_file}")

if __name__ == "__main__":
    main()