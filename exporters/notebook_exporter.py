import re
import nbformat as nbf
from pathlib import Path

def export_to_ipynb(markdown_text: str, output_filepath: str) -> str:
    """
    Parses Markdown content and transforms Python code blocks into a native executable .ipynb file.
    """
    nb = nbf.v4.new_notebook()
    cells = []

    pattern = r"(```python.*?```)"
    parts = re.split(pattern, markdown_text, flags=re.DOTALL)

    for part in parts:
        item = part.strip()
        if not item:
            continue
        
        if item.startswith("```python") and item.endswith("```"):
            code_block = item[9:-3].strip()
            cells.append(nbf.v4.new_code_cell(code_block))
        else:
            cells.append(nbf.v4.new_markdown_cell(item))

    nb["cells"] = cells

    out_path = Path(output_filepath)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(out_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    return str(out_path)