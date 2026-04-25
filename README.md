# 💄 Glamora — AI Data Assistant

A full-stack AI chat system for a cosmetics company, powered by:
- **Flask** (Python backend)
- **SQLite** (database with 500+ rows)
- **LangGraph** (3-node agent pipeline)
- **Gemini 2.0 Flash** (LLM)
- **ReportLab** (PDF export)

---

## 📁 Project Structure

```
cosmetics_chat/
├── app.py                  ← Flask entry point & PDF export route
├── .env                    ← Your Gemini API key goes here
├── requirements.txt
├── database/
│   ├── schema.py           ← Table definitions + SCHEMA_DESCRIPTION string
│   └── seed.py             ← 500+ rows of realistic cosmetics data
├── agent/
│   ├── graph.py            ← LangGraph graph (3 nodes)
│   ├── nodes.py            ← Node logic: SQL gen, DB exec, analyst
│   └── prompts.py          ← All LLM prompts
└── templates/
    └── index.html          ← Chat UI (dark pink theme)
```

---

## 🚀 Setup

### 1. Add your Gemini API key
Edit `.env`:
```
GEMINI_API_KEY=your_actual_key_here
```
Get a free key at: https://aistudio.google.com/app/apikey

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

---

## 🧠 How the Agent Works

```
User Question
     │
     ▼
┌─────────────────────┐
│  Node 1: SQL Gen    │  ← Gemini reads schema + question → generates SQL
└─────────────────────┘
     │
     ▼
┌─────────────────────┐
│  Node 2: DB Exec    │  ← Runs SQL against SQLite, returns rows
└─────────────────────┘
     │
     ▼
┌─────────────────────┐
│  Node 3: Analyst    │  ← Gemini reads results → writes insight + answer
└─────────────────────┘
     │
     ▼
   Chat UI  →  Export PDF
```

---

## 📊 Database Tables

| Table            | Rows (approx) |
|------------------|---------------|
| departments      | 6             |
| employees        | ~40           |
| suppliers        | 7             |
| categories       | 15            |
| products         | 30            |
| inventory        | 30            |
| customers        | 80            |
| orders           | 200           |
| order_items      | ~500          |
| sales            | ~140          |
| revenue_reports  | ~24           |

---

## 💡 Example Questions
- "What are the top 5 best-selling products?"
- "Show me total revenue by month in 2024"
- "Which customers have the highest loyalty points?"
- "What products are below reorder level?"
- "Show average salary by department"
- "Which payment method is most popular?"
- "What is the gross profit margin per category?"
