import os
import sqlite3
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from agent.prompts import SQL_GENERATOR_PROMPT, ANALYST_PROMPT
from database.schema import DB_PATH

def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.environ.get("GEMINI_API_KEY"),
        temperature=0.1,
    )

# ── Node 1: SQL Generator ─────────────────────────────────────────────────────
def sql_generator_node(state: dict) -> dict:
    question = state["question"]
    llm      = get_llm()

    prompt = SQL_GENERATOR_PROMPT.replace("{question}", question)
    response = llm.invoke(prompt)
    sql_query = response.content.strip()

    # clean up any accidental markdown fences
    if sql_query.startswith("```"):
        sql_query = sql_query.strip("`").strip()
        if sql_query.lower().startswith("sql"):
            sql_query = sql_query[3:].strip()

    return {**state, "sql_query": sql_query}


# ── Node 2: DB Executor ───────────────────────────────────────────────────────
def db_executor_node(state: dict) -> dict:
    sql_query = state.get("sql_query", "")
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cur  = conn.cursor()
        cur.execute(sql_query)
        rows = cur.fetchall()
        conn.close()

        results = [dict(r) for r in rows]
        return {**state, "db_results": results, "db_error": None}
    except Exception as e:
        return {**state, "db_results": [], "db_error": str(e)}


# ── Node 3: Analyst ───────────────────────────────────────────────────────────
def analyst_node(state: dict) -> dict:
    question  = state["question"]
    sql_query = state.get("sql_query", "")
    db_results = state.get("db_results", [])
    db_error   = state.get("db_error")
    llm        = get_llm()

    if db_error:
        results_str = f"ERROR executing query: {db_error}"
    elif not db_results:
        results_str = "No rows returned."
    else:
        results_str = json.dumps(db_results[:50], indent=2, default=str)

    prompt = ANALYST_PROMPT.format(
        question=question,
        sql_query=sql_query,
        results=results_str,
    )
    response = llm.invoke(prompt)
    return {**state, "final_answer": response.content.strip()}
