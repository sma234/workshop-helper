import os
import io
import zipfile
import streamlit as st
from dotenv import load_dotenv

# Load environment configuration
load_dotenv()

from core.graph.workflow import build_codelab_graph
from exporters.notebook_exporter import export_to_ipynb

# Page setup with minimal layout
st.set_page_config(
    page_title="Codelab Engine",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------------------------
# Theme
#
# Palette:  ink #14110D · surface #1B160F · hairline #34291B
#           ember #E2A73B (signature accent) · sage #8FA876 (success)
#           rust #C1583C (error)
# Type:     IBM Plex Mono (labels, headings, data) + IBM Plex Sans (body)
#           — a real superfamily pairing, not a random serif/sans mashup.
# Signature: the pipeline strip below the header mirrors the actual
#           LangGraph stages (research -> draft -> validate -> export),
#           so it's structural, not decorative.
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap');

:root {
    --ink: #14110D;
    --surface: #1B160F;
    --surface-raised: #221B13;
    --hairline: #34291B;
    --hairline-soft: #2A2116;
    --text-primary: #F2E9DA;
    --text-secondary: #A99B87;
    --text-tertiary: #6E6252;
    --ember: #E2A73B;
    --ember-dim: rgba(226,167,59,0.14);
    --sage: #8FA876;
    --sage-dim: rgba(143,168,118,0.14);
    --rust: #C1583C;
    --font-mono: 'IBM Plex Mono', ui-monospace, 'SFMono-Regular', Menlo, monospace;
    --font-sans: 'IBM Plex Sans', -apple-system, 'Segoe UI', sans-serif;
}

html, body, [class*="css"] { font-family: var(--font-sans); }
#MainMenu, footer, header { visibility: hidden; }
.stApp { background-color: var(--ink); }

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: var(--surface);
    border-right: 1px solid var(--hairline);
}
section[data-testid="stSidebar"] * { color: var(--text-primary); }

/* Headings */
h1, h2, h3 {
    font-family: var(--font-mono);
    font-weight: 500;
    letter-spacing: -0.01em;
    color: var(--text-primary) !important;
}
h1 { font-size: 1.3rem; margin-bottom: 0 !important; }
h3 { font-size: 1rem; }
p, span, label, .stMarkdown, .stCaption { color: var(--text-secondary); }
hr { border-color: var(--hairline) !important; margin: 10px 0 !important; }

/* Trim Streamlit's default block spacing so everything fits one screen */
.block-container { padding-top: 2.4rem !important; padding-bottom: 1.5rem !important; max-width: 1180px !important; }
div[data-testid="stVerticalBlock"] { gap: 0.85rem; }

/* Eyebrow — a code-comment styled label rather than a badge chip */
.eyebrow {
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--ember);
    letter-spacing: 0.02em;
    margin-bottom: 2px;
}
.section-label {
    font-family: var(--font-mono);
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-tertiary);
    border-bottom: 1px solid var(--hairline-soft);
    padding-bottom: 4px;
    margin-bottom: 8px;
}

/* Sidebar status readout */
.metric-row {
    font-family: var(--font-mono);
    font-size: 12.5px;
    color: var(--text-secondary);
    display: flex;
    gap: 8px;
    padding: 3px 0;
}
.metric-row .dot { color: var(--sage); }
.metric-row .key { color: var(--text-tertiary); min-width: 62px; display: inline-block; }

/* Inputs */
.stTextArea textarea {
    background-color: var(--surface-raised);
    border: 1px solid var(--hairline);
    color: var(--text-primary);
    font-family: var(--font-mono);
    font-size: 13.5px;
    border-radius: 3px;
}
.stTextArea textarea:focus {
    border-color: var(--ember);
    box-shadow: 0 0 0 1px var(--ember);
}
.stTextArea textarea::placeholder { color: var(--text-tertiary); }

.stTextInput input {
    background-color: var(--surface-raised);
    border: 1px solid var(--hairline);
    color: var(--text-primary);
    font-family: var(--font-mono);
    font-size: 13px;
    border-radius: 3px;
}
.stTextInput input:focus {
    border-color: var(--ember);
    box-shadow: 0 0 0 1px var(--ember);
}

div[data-baseweb="select"] > div {
    background-color: var(--surface-raised);
    border-color: var(--hairline);
    color: var(--text-primary);
    font-family: var(--font-mono);
    border-radius: 3px;
}

/* Primary button */
div.stButton > button:first-child {
    background-color: var(--ember);
    color: var(--ink);
    border: none;
    border-radius: 3px;
    font-family: var(--font-mono);
    font-weight: 600;
    font-size: 13px;
    letter-spacing: 0.02em;
    padding: 10px 16px;
    width: 100%;
    transition: background-color .15s ease, transform .1s ease;
}
div.stButton > button:first-child,
div.stButton > button:first-child p {
    color: var(--ink) !important;
}
div.stButton > button:first-child:hover { background-color: #EEBB55; }
div.stButton > button:first-child:active { transform: scale(0.99); }
div.stButton > button:first-child:focus-visible {
    outline: 2px solid var(--text-primary);
    outline-offset: 2px;
}

/* Download buttons */
.stDownloadButton button {
    background-color: transparent;
    border: 1px solid var(--hairline);
    color: var(--text-primary);
    font-family: var(--font-mono);
    font-size: 12.5px;
    border-radius: 3px;
}
.stDownloadButton button,
.stDownloadButton button p {
    color: var(--text-primary) !important;
}
.stDownloadButton button:hover { border-color: var(--ember); color: var(--ember) !important; }
.stDownloadButton button:hover p { color: var(--ember) !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid var(--hairline); }
.stTabs [data-baseweb="tab"] {
    font-family: var(--font-mono);
    font-size: 12.5px;
    color: var(--text-tertiary);
    background: transparent;
}
.stTabs [aria-selected="true"] {
    color: var(--ember) !important;
    border-bottom-color: var(--ember) !important;
}

/* Alerts */
div[data-testid="stAlert"] {
    background-color: var(--surface-raised) !important;
    border: 1px solid var(--hairline) !important;
    border-radius: 4px !important;
    font-family: var(--font-sans);
    font-size: 13.5px;
}
div[data-testid="stAlert"] p { color: var(--text-primary) !important; }
div[data-testid="stAlert"] svg { fill: var(--ember) !important; }

/* Column cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--surface) !important;
    border: 1px solid var(--hairline) !important;
    border-radius: 6px !important;
}
div[data-testid="stVerticalBlockBorderWrapper"] > div {
    background-color: transparent !important;
}
.pipeline-strip {
    display: flex;
    align-items: center;
    background-color: var(--surface);
    border: 1px solid var(--hairline);
    border-radius: 4px;
    padding: 8px 16px;
    margin: 8px 0;
}
.pipeline-node {
    display: flex;
    align-items: center;
    gap: 6px;
    min-width: fit-content;
}
.pipeline-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background-color: var(--hairline);
    border: 1px solid var(--text-tertiary);
    flex-shrink: 0;
}
.pipeline-label {
    font-family: var(--font-mono);
    font-size: 10px;
    letter-spacing: 0.06em;
    color: var(--text-tertiary);
    white-space: nowrap;
}
.pipeline-connector {
    flex: 1;
    height: 1px;
    background-color: var(--hairline);
    margin: 0 10px;
}
.pipeline--running .pipeline-dot {
    background-color: var(--ember);
    border-color: var(--ember);
    animation: pulse 1.2s ease-in-out infinite;
}
.pipeline--running .pipeline-label { color: var(--ember); }
.pipeline--running .pipeline-connector { background-color: var(--ember-dim); }
.pipeline--done .pipeline-dot { background-color: var(--sage); border-color: var(--sage); }
.pipeline--done .pipeline-label { color: var(--sage); }
.pipeline--done .pipeline-connector { background-color: var(--sage-dim); }

@media (prefers-reduced-motion: no-preference) {
    @keyframes pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.5; transform: scale(1.3); }
    }
}
@media (prefers-reduced-motion: reduce) {
    .pipeline--running .pipeline-dot { animation: none; }
}

@media (max-width: 640px) {
    .pipeline-label { display: none; }
    .pipeline-strip { padding: 14px; }
}
</style>
""", unsafe_allow_html=True)


def render_pipeline(placeholder, state="idle"):
    """Renders the 4-stage pipeline strip into a persistent placeholder so
    its visual state (idle / running / done) can be updated in place as the
    graph executes, without re-flowing the rest of the page."""
    stages = ["Research", "Draft", "Validate", "Export"]
    nodes_html = ""
    for i, stage in enumerate(stages):
        nodes_html += (
            f'<div class="pipeline-node">'
            f'<div class="pipeline-dot" style="animation-delay:{i * 0.12}s"></div>'
            f'<div class="pipeline-label">{stage.upper()}</div>'
            f'</div>'
        )
        if i < len(stages) - 1:
            nodes_html += '<div class="pipeline-connector"></div>'
    placeholder.markdown(
        f'<div class="pipeline-strip pipeline--{state}">{nodes_html}</div>',
        unsafe_allow_html=True
    )


# Sidebar
with st.sidebar:
    st.markdown('<div class="section-label">Credentials &amp; Runtime</div>', unsafe_allow_html=True)

    api_key_input = st.text_input(
        "Google API Key",
        type="password",
        value=os.getenv("GOOGLE_API_KEY", ""),
        help="Loaded automatically if set in .env."
    )
    if api_key_input:
        os.environ["GOOGLE_API_KEY"] = api_key_input

# Main header
st.markdown('<div class="eyebrow">// codelab engine</div>', unsafe_allow_html=True)
st.title("Autonomous Technical Codelab Engine")

pipeline_placeholder = st.empty()
render_pipeline(pipeline_placeholder, "idle")

# Input / output grid
col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    card_left = st.container(border=True)
    with card_left:
        st.markdown('<div class="section-label">01 — Source</div>', unsafe_allow_html=True)

        doc_input = st.text_area(
            "Documentation input or GitHub repository URL",
            height=320,
            placeholder="Paste documentation text, a repository URL, or architecture notes…"
        )

        c1, c2 = st.columns(2)
        with c1:
            audience = st.selectbox("Audience level", ["Beginner", "Intermediate", "Advanced"], index=1)
        with c2:
            duration = st.selectbox("Workshop duration", ["30 mins", "45 mins", "60 mins", "90 mins"], index=2)

        generate_btn = st.button("Run generation pipeline")

with col_right:
    card_right = st.container(border=True)
    with card_right:
        st.markdown('<div class="section-label">02 — Output</div>', unsafe_allow_html=True)

        if generate_btn:
            if not os.getenv("GOOGLE_API_KEY"):
                st.error("Add a Google API key in the sidebar to continue.")
            elif not doc_input.strip():
                st.warning("Add source documentation or a repository URL to continue.")
            else:
                render_pipeline(pipeline_placeholder, "running")

                with st.spinner("Running research, draft, and validation stages…"):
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
                    markdown_res = final_state.get("final_output", "")

                    nb_path = export_to_ipynb(markdown_res, "output/generated_codelab.ipynb")

                render_pipeline(pipeline_placeholder, "done")

                retries = final_state.get('retry_count', 1) - 1
                pass_label = "validation pass" if retries == 1 else "validation passes"
                st.success(f"Done — codelab generated after {retries} {pass_label}.")

                with open(nb_path, "rb") as f:
                    notebook_bytes = f.read()

                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
                    zf.writestr("codelab.md", markdown_res)
                    zf.writestr("codelab.ipynb", notebook_bytes)

                st.download_button(
                    label="Download both (.zip)",
                    data=zip_buffer.getvalue(),
                    file_name="codelab.zip",
                    mime="application/zip",
                    use_container_width=True
                )

                st.markdown('<div class="section-label" style="margin-top:14px;">Markdown</div>', unsafe_allow_html=True)
                st.text_area("Generated markdown", markdown_res, height=220, label_visibility="collapsed")
                st.download_button(
                    label="Download .md",
                    data=markdown_res,
                    file_name="codelab.md",
                    mime="text/markdown"
                )

                st.markdown('<div class="section-label" style="margin-top:14px;">Notebook (.ipynb)</div>', unsafe_allow_html=True)
                st.caption(f"Saved to `{nb_path}`")
                st.download_button(
                    label="Download .ipynb",
                    data=notebook_bytes,
                    file_name="codelab.ipynb",
                    mime="application/x-ipynb+json"
                )
        else:
            st.info("Ready — output will appear here once the pipeline runs.")
