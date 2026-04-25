from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional, List
from agent.nodes import sql_generator_node, db_executor_node, analyst_node


class AgentState(TypedDict):
    question:     str
    sql_query:    Optional[str]
    db_results:   Optional[List[dict]]
    db_error:     Optional[str]
    final_answer: Optional[str]


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("sql_generator", sql_generator_node)
    graph.add_node("db_executor",   db_executor_node)
    graph.add_node("analyst",       analyst_node)

    graph.set_entry_point("sql_generator")
    graph.add_edge("sql_generator", "db_executor")
    graph.add_edge("db_executor",   "analyst")
    graph.add_edge("analyst",       END)

    return graph.compile()


# singleton
_app = None

def get_agent():
    global _app
    if _app is None:
        _app = build_graph()
    return _app


def run_agent(question: str) -> dict:
    agent  = get_agent()
    result = agent.invoke({"question": question})
    return {
        "question":     result.get("question"),
        "sql_query":    result.get("sql_query"),
        "db_results":   result.get("db_results", []),
        "final_answer": result.get("final_answer"),
        "db_error":     result.get("db_error"),
    }
