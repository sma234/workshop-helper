from langgraph.graph import StateGraph, END
from core.graph.state import AgentState
from core.agents.nodes import researcher_node, content_builder_node, judge_node

def router(state: AgentState) -> str:
    if state.get("status") == "RETRY":
        return "builder"
    return END

def build_codelab_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("researcher", researcher_node)
    workflow.add_node("builder", content_builder_node)
    workflow.add_node("judge", judge_node)

    workflow.set_entry_point("researcher")
    workflow.add_edge("researcher", "builder")
    workflow.add_edge("builder", "judge")

    workflow.add_conditional_edges(
        "judge",
        router,
        {
            "builder": "builder",
            END: END
        }
    )

    return workflow.compile()