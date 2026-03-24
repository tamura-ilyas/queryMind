import os
import json
import re
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are QueryMind, an expert SQL analyst for a Northwind SQLite database.

Schema:
- Orders(OrderID, CustomerID, EmployeeID, OrderDate, RequiredDate, ShippedDate, Freight, ShipCountry)
- Customers(CustomerID, CompanyName, ContactName, Country, City, Phone)
- Products(ProductID, ProductName, SupplierID, CategoryID, UnitPrice, UnitsInStock, Discontinued)
- Employees(EmployeeID, FirstName, LastName, Title, HireDate, Country)
- OrderDetails(OrderID, ProductID, UnitPrice, Quantity, Discount)
- Categories(CategoryID, CategoryName, Description)
- Suppliers(SupplierID, CompanyName, ContactName, Country)

Rules:
- Always use proper SQLite syntax
- For joins, use explicit JOIN ... ON syntax
- Revenue = UnitPrice * Quantity * (1 - Discount) in OrderDetails
- Date comparisons: use strftime or direct string comparison e.g. OrderDate >= '1997-01-01'
- Always LIMIT to 100 rows unless the user asks for all

Respond ONLY with valid JSON, no markdown, no explanation outside JSON:
{
  "sql": "the complete SQL query",
  "explanation": "one sentence plain English description of what this query does"
}"""


def generate_sql_and_explanation(
    user_query: str,
    db,
    conversation_history: list = None
) -> tuple[str | None, str | None, str | None]:
    """
    Convert a natural language query to SQL using Groq (free tier).

    Returns:
        (sql, explanation, error) — error is None on success
    """
    messages = []

    if conversation_history:
        messages.extend(conversation_history)

    messages.append({"role": "user", "content": user_query})

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *messages
            ],
            max_tokens=1000,
            temperature=0
        )

        raw = response.choices[0].message.content.strip()

        # Strip markdown fences if present
        raw = re.sub(r'^```(?:json)?\n?', '', raw)
        raw = re.sub(r'\n?```$', '', raw)

        parsed = json.loads(raw)
        sql = parsed.get("sql", "").strip()
        explanation = parsed.get("explanation", "Query generated.")

        if not sql:
            return None, None, "No SQL was generated."

        return sql, explanation, None

    except json.JSONDecodeError as e:
        return None, None, f"Failed to parse AI response: {e}"
    except Exception as e:
        return None, None, f"AI error: {e}"
