# ⚡ QueryMind — AI SQL Data Analyst

> Ask your database anything in plain English. QueryMind generates the SQL, shows you exactly what it's about to run, and waits for your approval before touching any data.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red?logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLaMA_3.3_70B-orange)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-green)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## What is this?

QueryMind is a natural language SQL analyst with a **Human-in-the-Loop (HITL)** safety layer. It solves a real problem in enterprise AI: companies want AI that can talk to their databases, but they're terrified of it deleting tables.

Type a question in plain English. QueryMind generates the SQL using LLaMA 3.3 70B (via Groq), classifies the risk level, and either:

- ✅ **Runs it automatically** — for read-only `SELECT` queries
- ⚠️ **Asks for approval first** — for `INSERT` and `UPDATE` operations
- 🔴 **Flags it as dangerous** — for `DELETE`, `DROP`, and `TRUNCATE` statements

No destructive query ever runs without you explicitly clicking **Approve**.

---

## Demo

![QueryMind Demo](assets/ss1.JPG)
![Delete and Update Query](assets/ss2.JPG)

## Features

- **Natural language to SQL** — powered by LLaMA 3.3 70B on Groq (free tier)
- **Human-in-the-Loop approval** — WRITE and DANGER queries require explicit user sign-off
- **Risk classification** — every query is automatically labelled READ / WRITE / DANGER
- **Affected row preview** — before you approve a write operation, see exactly which rows will be changed
- **Query audit log** — every approved, rejected, and auto-executed query is recorded in a log tab
- **Schema explorer** — browse all tables and columns in the sidebar
- **Example queries** — one-click examples including ones that trigger the HITL flow
- **Zero-setup database** — Northwind sample data is seeded automatically on first run

---

## Tech Stack

| Layer          | Technology                        |
| -------------- | --------------------------------- |
| UI             | Streamlit                         |
| LLM            | LLaMA 3.3 70B via Groq API (free) |
| ORM / Database | SQLAlchemy + SQLite               |
| Sample Data    | Northwind database                |
| Safety Pattern | Human-in-the-Loop (HITL)          |

---

## Project Structure

```
querymind/
├── app.py                    # Streamlit app — UI, chat loop, HITL flow
├── requirements.txt
├── .env.example              # Copy to .env and add your key
│
├── agent/
│   ├── sql_agent.py          # Groq API call — natural language → SQL
│   ├── risk_classifier.py    # Classifies SQL as READ / WRITE / DANGER
│   └── hitl_guard.py         # Executes approved queries via SQLAlchemy
│
└── db/
    └── setup.py              # Creates and seeds the Northwind SQLite database
```

---

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/tamura-ilyas/queryMind.git
cd queryMind
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Get a free Groq API key

Go to [console.groq.com](https://console.groq.com) → sign up → API Keys → Create key. No credit card required.

### 4. Set your API key

Copy the example env file:

```bash
cp .env.example .env
```

Open `.env` and add your key:

```
GROQ_API_KEY=your_key_here
```

### 5. Run

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. The Northwind database is created and seeded automatically on first run — no manual setup needed.

---

## How the HITL Flow Works

```
User types a question
        ↓
LLaMA 3.3 70B generates SQL + explanation
        ↓
Risk classifier checks the statement type
        ↓
    SELECT?          WRITE/DANGER?
       ↓                  ↓
Auto-execute      Show SQL to user
Show results      Show affected rows preview
                       ↓
                  Approve → Execute → Log
                  Reject  → Discard → Log
```

This pattern ensures a human is always accountable for any data modification. No `UPDATE` or `DELETE` ever runs silently.

---

## Example Queries to Try

| Query                                 | Risk      | Behaviour         |
| ------------------------------------- | --------- | ----------------- |
| Top 10 customers by total order value | 🟢 READ   | Auto-executes     |
| Monthly sales totals for 1997         | 🟢 READ   | Auto-executes     |
| Which products are low in stock?      | 🟢 READ   | Auto-executes     |
| Update the price of Chai to $25.00    | 🟡 WRITE  | Requires approval |
| Delete all orders from Germany        | 🔴 DANGER | Requires approval |

---

## Why This Project

Human-in-the-Loop is one of the biggest trends in enterprise AI right now. Businesses want the productivity gains of AI agents, but they need safety guardrails before those agents touch production data.

This project demonstrates:

- How to build a safe AI agent that never acts unilaterally on destructive operations
- SQL generation and intent parsing with a modern open-source LLM
- Risk classification as a first-class engineering concern
- Audit logging for compliance and accountability
- Production-ready patterns using industry-standard tooling (SQLAlchemy, Streamlit)

---

## License

MIT — free to use, fork, and build on.
