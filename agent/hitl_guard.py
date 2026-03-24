import pandas as pd
from sqlalchemy import text


def hitl_gate(sql: str, db) -> tuple[pd.DataFrame | None, str | None]:
    """
    Execute a SQL query against the database.

    This function is called ONLY after the HITL approval step
    has been passed (or for READ queries that don't need approval).

    Returns:
        (dataframe, error) — error is None on success
        For non-SELECT queries (UPDATE, DELETE etc.), dataframe will be None.
    """
    try:
        with db.connect() as conn:
            stripped = sql.strip().upper()

            if stripped.startswith("SELECT"):
                result = conn.execute(text(sql))
                rows = result.fetchall()
                cols = result.keys()
                df = pd.DataFrame(rows, columns=list(cols))
                return df, None
            else:
                conn.execute(text(sql))
                conn.commit()
                return None, None

    except Exception as e:
        return None, str(e)
