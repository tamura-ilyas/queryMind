import streamlit as st
from agent.sql_agent import generate_sql_and_explanation
from agent.risk_classifier import classify_sql_risk, RiskLevel
from agent.hitl_guard import hitl_gate
from db.setup import get_database, init_db

# ── PAGE CONFIG ──
st.set_page_config(
    page_title="QueryMind — AI SQL Analyst",
    page_icon="⚡",
    layout="wide"
)

# ── STYLES ──
st.markdown("""
<style>
    .risk-read   { color: #00e5a0; font-weight: bold; }
    .risk-write  { color: #f5a623; font-weight: bold; }
    .risk-danger { color: #ff4d6d; font-weight: bold; }
    .sql-box { background: #0d1117; border-radius: 8px; padding: 12px; }
    .stChatMessage { border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

# ── INIT ──
init_db()
db = get_database()

# ── SIDEBAR ──
with st.sidebar:
    st.markdown("## ⚡ QueryMind")
    st.caption("AI SQL Analyst · Human-in-the-Loop")
    st.divider()

    st.markdown("### 🗃 Schema")
    with st.expander("Orders", expanded=False):
        st.code("OrderID, CustomerID, EmployeeID\nOrderDate, Freight, ShipCountry", language="sql")
    with st.expander("Customers", expanded=False):
        st.code("CustomerID, CompanyName\nContactName, Country", language="sql")
    with st.expander("Products", expanded=False):
        st.code("ProductID, ProductName\nUnitPrice, UnitsInStock", language="sql")
    with st.expander("Employees", expanded=False):
        st.code("EmployeeID, FirstName, LastName\nTitle, HireDate", language="sql")
    with st.expander("OrderDetails", expanded=False):
        st.code("OrderID, ProductID\nUnitPrice, Quantity, Discount", language="sql")

    st.divider()
    st.markdown("### 💡 Try These")
    examples = [
        "Top 10 customers by total order value",
        "Monthly sales totals for 1997",
        "Which products are low in stock?",
        "Update the price of Chai to $25.00",
        "Delete all orders from Germany",
        "Which employees processed the most orders?",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True):
            st.session_state["prefill"] = ex

    st.divider()
    st.markdown("### 🛡 HITL Status")
    st.success("Human-in-the-Loop: **ACTIVE**")
    st.caption("All WRITE and DANGER queries require your approval before execution.")

    if st.button("🗑 Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.audit_log = []
        st.rerun()

# ── SESSION STATE ──
if "messages" not in st.session_state:
    st.session_state.messages = []
if "audit_log" not in st.session_state:
    st.session_state.audit_log = []
if "pending" not in st.session_state:
    st.session_state.pending = None  # holds {sql, explanation, risk} awaiting decision

# ── HEADER ──
st.title("⚡ QueryMind")
st.caption("Natural language → SQL · with Human-in-the-Loop safety for write operations")

tab_chat, tab_audit = st.tabs(["💬 Chat", "📋 Audit Log"])

# ── CHAT TAB ──
with tab_chat:

    # Render chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"], unsafe_allow_html=True)
            if "dataframe" in msg:
                st.dataframe(msg["dataframe"], use_container_width=True)

    # Handle pending approval (persisted across reruns)
    if st.session_state.pending:
        p = st.session_state.pending
        risk = p["risk"]

        icon = "☠️" if risk == RiskLevel.DANGER else "⚠️"
        color = "#ff4d6d" if risk == RiskLevel.DANGER else "#f5a623"

        st.warning(f"{icon} **{risk.value} operation detected — your approval is required before execution.**")

        st.markdown("**Generated SQL:**")
        st.code(p["sql"], language="sql")
        st.caption(p["explanation"])

        if p.get("preview") is not None:
            st.markdown("**Preview of affected rows:**")
            st.dataframe(p["preview"], use_container_width=True)

        col1, col2, _ = st.columns([1, 1, 3])
        with col1:
            approve = st.button("✅ Approve & Execute", type="primary", use_container_width=True)
        with col2:
            reject = st.button("🚫 Reject", type="secondary", use_container_width=True)

        if approve:
            result_df, error = hitl_gate(p["sql"], db)
            if error:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"❌ **Execution error:** `{error}`"
                })
            else:
                log_entry = {
                    "decision": "APPROVED",
                    "sql": p["sql"],
                    "risk": p["risk"].value,
                    "rows_affected": len(result_df) if result_df is not None else 0
                }
                st.session_state.audit_log.append(log_entry)
                content = f"✅ **Query approved and executed.**\n\n{p['explanation']}"
                entry = {"role": "assistant", "content": content}
                if result_df is not None and len(result_df) > 0:
                    entry["dataframe"] = result_df
                st.session_state.messages.append(entry)
            st.session_state.pending = None
            st.rerun()

        if reject:
            log_entry = {
                "decision": "REJECTED",
                "sql": p["sql"],
                "risk": p["risk"].value,
                "rows_affected": 0
            }
            st.session_state.audit_log.append(log_entry)
            st.session_state.messages.append({
                "role": "assistant",
                "content": "🚫 **Query rejected.** No changes were made to the database."
            })
            st.session_state.pending = None
            st.rerun()

    # Input
    prefill = st.session_state.pop("prefill", "")
    prompt = st.chat_input("Ask a question about your data...", disabled=st.session_state.pending is not None)

    if not prompt and prefill:
        prompt = prefill

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Generating SQL..."):
                sql, explanation, error = generate_sql_and_explanation(prompt, db)

            if error:
                st.error(f"Could not generate SQL: {error}")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"❌ {error}"
                })
            else:
                risk = classify_sql_risk(sql)

                st.markdown(f"**Intent:** {explanation}")
                st.code(sql, language="sql")

                risk_labels = {
                    RiskLevel.READ:   "🟢 READ — executing automatically",
                    RiskLevel.WRITE:  "🟡 WRITE — approval required",
                    RiskLevel.DANGER: "🔴 DANGER — approval required",
                }
                st.caption(risk_labels[risk])

                if risk == RiskLevel.READ:
                    result_df, exec_error = hitl_gate(sql, db)
                    if exec_error:
                        st.error(exec_error)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": f"❌ {exec_error}"
                        })
                    else:
                        log_entry = {
                            "decision": "AUTO-EXECUTED",
                            "sql": sql,
                            "risk": risk.value,
                            "rows_affected": len(result_df) if result_df is not None else 0
                        }
                        st.session_state.audit_log.append(log_entry)

                        if result_df is not None and len(result_df) > 0:
                            st.dataframe(result_df, use_container_width=True)
                            entry = {
                                "role": "assistant",
                                "content": f"**{explanation}**\n\n```sql\n{sql}\n```\n\n✅ {len(result_df)} rows returned.",
                                "dataframe": result_df
                            }
                        else:
                            entry = {
                                "role": "assistant",
                                "content": f"**{explanation}**\n\n```sql\n{sql}\n```\n\nNo rows returned."
                            }
                        st.session_state.messages.append(entry)
                else:
                    # Get preview of affected rows before asking for approval
                    preview_df = None
                    try:
                        import re
                        # Build a SELECT preview of what would be affected
                        preview_sql = None
                        where_match = re.search(r'WHERE\s+(.+?)(?:;|$)', sql, re.IGNORECASE | re.DOTALL)
                        table_match = re.search(r'(?:UPDATE|DELETE\s+FROM|INSERT\s+INTO)\s+(\w+)', sql, re.IGNORECASE)
                        if table_match and where_match:
                            table = table_match.group(1)
                            where = where_match.group(1).strip()
                            preview_sql = f"SELECT * FROM {table} WHERE {where} LIMIT 10"
                        elif table_match:
                            table = table_match.group(1)
                            preview_sql = f"SELECT * FROM {table} LIMIT 10"

                        if preview_sql:
                            preview_df, _ = hitl_gate(preview_sql, db)
                    except Exception:
                        pass

                    # Store pending and rerun so approval UI appears cleanly
                    st.session_state.pending = {
                        "sql": sql,
                        "explanation": explanation,
                        "risk": risk,
                        "preview": preview_df
                    }
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"**{explanation}**\n\n```sql\n{sql}\n```\n\n⏳ Awaiting your approval..."
                    })
                    st.rerun()

# ── AUDIT LOG TAB ──
with tab_audit:
    st.markdown("### 📋 Query Audit Log")
    st.caption("Every query that ran through QueryMind is recorded here.")

    if not st.session_state.audit_log:
        st.info("No queries yet. Start chatting to see the audit log.")
    else:
        import pandas as pd
        log_df = pd.DataFrame(st.session_state.audit_log)
        log_df.index += 1

        def color_decision(val):
            colors = {
                "APPROVED": "color: #00e5a0",
                "REJECTED": "color: #ff4d6d",
                "AUTO-EXECUTED": "color: #8892a0"
            }
            return colors.get(val, "")

        def color_risk(val):
            colors = {
                "READ": "color: #00e5a0",
                "WRITE": "color: #f5a623",
                "DANGER": "color: #ff4d6d"
            }
            return colors.get(val, "")

        styled = log_df.style.applymap(color_decision, subset=["decision"]) \
                             .applymap(color_risk, subset=["risk"])
        st.dataframe(styled, use_container_width=True)
