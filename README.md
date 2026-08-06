# Autonomous Multi-Agent Codelab Engine

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/Engine-LangGraph-orange.svg)](https://github.com/langchain-ai/langgraph)
[![AST Verification](https://img.shields.io/badge/Code_Audit-Deterministic_AST-green.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An enterprise-grade multi-agent AI system that parses technical documentation and GitHub repositories to generate AST-validated educational codelabs and executable Jupyter notebooks (`.ipynb`).

---

<p align="center">
  <img src=".github/assets/dashboard-preview.png" width="49%" />
  <img src=".github/assets/output-preview.png" width="49%" />
</p>

---

## Overview

Preparing high-quality, hands-on technical workshops traditionally requires hours of manually parsing documentation, structuring code steps, and validating syntax correctness.

This project addresses two of the most common failure modes in LLM-generated technical content — hallucinated APIs and broken code examples — by combining **LangGraph state reflection loops** with **deterministic Python Abstract Syntax Tree (AST) validation**. Every code snippet produced by the pipeline is parsed and checked before it is ever shown to a user.

---

## Architecture and Reflection Loop

The system runs as a finite state machine in which agents interact sequentially and enter self-correction cycles whenever validation fails.

```mermaid
graph TD
    A[Source Input / Doc / Repo] --> B[Researcher Agent]
    B --> C[Content Builder Agent]
    C --> D[Judge Agent]
    D -->|AST Check Failed| E{Retry Count <= 3?}
    E -->|Yes: Feedback Traceback| C
    E -->|No: Exhausted| F[Output Partial Spec]
    D -->|AST Check Passed| G[Approved Version]
    G --> H[Markdown Exporter]
    G --> I[Jupyter .ipynb Exporter]
```

1. **Researcher Agent** ingests the source (documentation URL or GitHub repository) and extracts the relevant technical content.
2. **Content Builder Agent** structures the material into a step-by-step codelab, generating explanatory text and code snippets.
3. **Judge Agent** parses every generated code snippet into an AST and rejects the output if it fails to compile.
4. On failure, the traceback is fed back into the Content Builder Agent for up to three retries. If validation still fails, a partial spec is returned rather than a broken one.
5. Once approved, the content is exported both as Markdown and as a native, executable Jupyter notebook.

---

## Key Engineering Features

- **LangGraph state machine** — controls workflow execution with state reflection and error-driven retry loops.
- **Deterministic AST validation** — intercepts LLM-generated code snippets and parses them into Abstract Syntax Trees to guarantee syntax validity before approval.
- **Multi-provider LLM redundancy** — automatic model fallback across Google Gemini, Groq (Llama 3.3), and OpenRouter, eliminating single-provider quota bottlenecks.
- **Dual exporter pipeline** — transforms generated Markdown into native, executable Jupyter notebooks (`.ipynb`) with separate markdown and code cells.
- **Minimal developer dashboard** — a clean, unstyled Streamlit interface built for engineering environments rather than end-user polish.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Orchestration | LangGraph, LangChain Core |
| LLMs & APIs | Google Gemini 1.5 / 2.0, Groq (Llama 3.3 Versatile), OpenRouter |
| Static Analysis | Native Python `ast` module |
| Exporters | `nbformat` (Jupyter protocol) |
| UI & Dashboard | Streamlit (custom dark CSS) |

---

## Getting Started

### Prerequisites

- Python 3.10 or newer
- API keys for at least one of the supported LLM providers (Google Gemini, Groq, or OpenRouter)

### Installation

```bash
git clone https://github.com/sma234/workshop-helper.git
cd workshop-helper
python -m venv venv
source venv/bin/activate   # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the project root and add the credentials for whichever providers you intend to use:

```env
GOOGLE_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
OPENROUTER_API_KEY=your_openrouter_api_key
```

The system will automatically fall back to the next configured provider if one fails or hits a rate limit.

### Running the Dashboard

```bash
streamlit run ui/app.py
```

Open the URL shown in the terminal (typically `http://localhost:8501`) and provide a documentation link or GitHub repository as input to generate a codelab.

### Running via CLI

```bash
python main.py
```

---

## Project Structure

```
workshop-helper/
├── .github/
│   └── assets/
│       ├── dashboard-preview.png    # Screenshot of the Streamlit UI
│       └── output-preview.png       # Screenshot of a generated codelab
│
├── core/
│   ├── agents/
│   │   └── nodes.py                 # LLM agents (Researcher, Builder, Judge) and fallback logic
│   ├── graph/
│   │   ├── state.py                 # LangGraph AgentState definitions
│   │   └── workflow.py              # LangGraph state machine and execution graph
│   └── tools/
│       └── ast_validator.py         # Static code analysis and AST parser validation
│
├── exporters/
│   └── notebook_exporter.py         # Native .ipynb Jupyter notebook generation engine
│
├── output/                          # Local generated outputs (gitignored)
│   ├── generated_codelab.md
│   └── generated_codelab.ipynb
│
├── ui/
│   └── app.py                       # Streamlit developer dashboard (dark minimal theme)
│
├── .env                             # Local API keys (never commit)
├── .env.example                     # Public API key template
├── .gitignore
├── LICENSE                          # MIT License
├── main.py                          # Command line interface entry point
├── README.md
└── requirements.txt
```

---

## Roadmap

- [ ] Support for additional export formats (reveal.js slides, HTML)
- [ ] Caching layer for repeated source parsing
- [ ] Automated evaluation suite for generated codelab quality

---

## Contributing

Contributions are welcome. Please open an issue to discuss significant changes before submitting a pull request, and make sure any new code passes the existing validation checks.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes
4. Open a pull request

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
