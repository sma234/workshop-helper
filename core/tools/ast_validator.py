import ast
from typing import Dict, Any

def validate_python_ast(code_snippet: str) -> Dict[str, Any]:
    """
    Parses a Python code snippet into an Abstract Syntax Tree (AST)
    to deterministically check for syntax errors.
    """
    try:
        ast.parse(code_snippet)
        return {
            "valid": True,
            "error": None,
            "message": "Syntax validation passed successfully."
        }
    except SyntaxError as err:
        return {
            "valid": False,
            "error": f"SyntaxError on line {err.lineno}: {err.msg}",
            "message": f"Code snippet failed AST validation: {err.text}"
        }
    except Exception as err:
        return {
            "valid": False,
            "error": str(err),
            "message": "Unexpected error during AST parsing."
        }