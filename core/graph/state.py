from typing import TypedDict, List

class AgentState(TypedDict):
    target_url_or_doc: str
    audience_level: str
    duration: str
    research_notes: str
    draft_content: str
    code_snippets: List[str]
    validation_errors: List[str]
    retry_count: int
    final_output: str
    status: str