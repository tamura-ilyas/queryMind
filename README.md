# ⚡ QueryMind — Enterprise SQL Agent with Human-in-the-Loop Governance

> A production-pattern AI agent that translates natural language into SQL with mandatory human approval gates for all data-mutating operations — demonstrating safe, auditable AI in regulated data environments.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red?logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLaMA_3.3_70B-orange)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-green)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## Overview

QueryMind addresses a core challenge in enterprise AI adoption: how do you give business users natural language access to a database without exposing the organisation to the risk of uncontrolled data mutation?

The solution is a **Human-in-the-Loop (HITL) governance layer** — an approval workflow that intercepts any write operation before execution, presents the generated SQL and a preview of affected rows to a human reviewer, and only proceeds on explicit confirmation. Every decision is recorded in a tamper-evident audit log.

This pattern mirrors the approval workflows used in enterprise tools like Snowflake, dbt, and AWS Glue — where no transformation reaches production without a human sign-off.

---

## Screenshots

```markdown
![Natural Language Query](assets/ss1.JPG)
![HITL Approval Gate](assets/ss2.JPG)
```

---

## How the Governance Layer Works

```
User submits natural language query
              ↓
    LLaMA 3.3 70B generates SQL
    + plain English explanation
              ↓
     Risk Classifier evaluates
     the statement type
              ↓
┌─────────────┬──────────────────────┐
│   SELECT    │   INSERT / UPDATE /  │
│             │   DELETE / DROP      │
│     ↓       │          ↓           │
│ Auto-execute│  Present SQL +       │
│ Show results│  affected row preview│
│ Write to    │  to human reviewer   │
│ audit log   │          ↓           │
│             │  Approve → Execute   │
│             │  Reject  → Discard   │
│             │  Both → Audit log    │
└─────────────┴──────────────────────┘
```

No `UPDATE`, `DELETE`, or `DROP` statement ever executes without an explicit human decision. This is not a soft suggestion — it is enforced at the execution layer in `hitl_guard.py`, which is the only path to the database.

---

## Features

- **Natural language to SQL** — powered by LLaMA 3.3 70B on Groq (free tier, no credit card)
- **HITL approval gate** — all WRITE and DANGER operations are intercepted before execution
- **Three-tier risk classification** — every query is automatically labelled READ / WRITE / DANGER by an independent classifier module
- **Affected row preview** — before approving a write operation, the reviewer sees exactly which rows will be impacted
- **Audit log** — every query decision (approved, rejected, auto-executed) is logged with SQL, risk level, and row count
- **Schema explorer** — full table and column reference in the sidebar
- **Zero-setup database** — Northwind sample data is seeded automatically on first run, no external database required

---

## Tech Stack

| Layer          | Technology             | Rationale                                                  |
| -------------- | ---------------------- | ---------------------------------------------------------- |
| UI             | Streamlit              | Rapid iteration on data-facing interfaces                  |
| LLM            | LLaMA 3.3 70B via Groq | State-of-the-art open-source model, free tier, low latency |
| ORM            | SQLAlchemy 2.0         | Industry-standard Python ORM, database-agnostic            |
| Database       | SQLite (Northwind)     | Self-contained, no infrastructure required for local dev   |
| Safety Pattern | Human-in-the-Loop      | Mandatory approval gate for all data-mutating operations   |

---

## Project Structure

```
querymind/
├── app.py                    # Streamlit application — UI, chat loop, HITL orchestration
├── requirements.txt
├── .env.example
│
├── agent/
│   ├── sql_agent.py          # LLM interface — natural language → SQL + explanation
│   ├── risk_classifier.py    # Independent safety module — classifies SQL as READ / WRITE / DANGER
│   └── hitl_guard.py         # Execution layer — the only path to the database
│
└── db/
    └── setup.py              # SQLAlchemy engine + Northwind schema and seed data
```

The safety logic is deliberately separated across three layers: **classification** (`risk_classifier.py`), **approval orchestration** (`app.py`), and **execution** (`hitl_guard.py`). This separation means each layer is independently testable and the risk rules can evolve without touching the execution logic.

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

### 4. Configure environment

```bash
cp .env.example .env
```

Open `.env` and set your key:

```
GROQ_API_KEY=your_key_here
```

### 5. Run

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`. The Northwind database is created and seeded automatically on first run.

---

## Risk Classification Reference

| SQL Operation | Risk Level | Behaviour                                             |
| ------------- | ---------- | ----------------------------------------------------- |
| `SELECT`      | 🟢 READ    | Auto-executes, results displayed immediately          |
| `INSERT`      | 🟡 WRITE   | Intercepted — requires human approval                 |
| `UPDATE`      | 🟡 WRITE   | Intercepted — requires human approval                 |
| `CREATE`      | 🟡 WRITE   | Intercepted — requires human approval                 |
| `DELETE`      | 🔴 DANGER  | Intercepted — flagged as high risk, requires approval |
| `DROP`        | 🔴 DANGER  | Intercepted — flagged as high risk, requires approval |
| `TRUNCATE`    | 🔴 DANGER  | Intercepted — flagged as high risk, requires approval |
| `ALTER`       | 🔴 DANGER  | Intercepted — flagged as high risk, requires approval |

---

## Design Decisions

**Why Human-in-the-Loop over full autonomy?**
Fully autonomous SQL agents are a liability in any environment where data has compliance, legal, or business value. HITL introduces a control plane that preserves AI productivity while keeping humans accountable for mutations — aligning with GDPR data integrity principles and internal audit requirements.

**Why risk classification as a separate module?**
Separating `risk_classifier.py` from the agent and execution layers follows the single-responsibility principle and makes the safety logic independently testable and replaceable. In a production deployment, risk rules evolve with policy — this architecture supports that without requiring changes to the LLM or execution layers.

**Why an audit log?**
Every approved, rejected, and auto-executed query is recorded with its SQL, risk classification, and row count. In a production deployment this would feed into a SIEM or data governance platform. Even at prototype scale, it demonstrates that observability was a first-class concern from day one — not an afterthought.

**Why SQLAlchemy over raw queries?**
SQLAlchemy's parameterised query execution provides a baseline defence against SQL injection at the execution layer, independent of whatever the LLM generates. The ORM abstraction also means swapping SQLite for PostgreSQL or Snowflake requires only a connection string change.

---

## Possible Extensions

- **PostgreSQL / Supabase backend** — swap the SQLite connection string for a production database
- **Role-based approval** — different users have different approval authority based on risk level
- **Slack / email notifications** — notify a data team when a DANGER query is submitted for approval
- **Query correction loop** — if a query returns unexpected results, let the user flag it and have the LLM regenerate
- **Policy-as-code** — define approval rules in a config file rather than hardcoding the READ/WRITE/DANGER split

---

## License

MIT — free to use, fork, and build on.
