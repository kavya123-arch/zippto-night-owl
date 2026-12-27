
import json
import re
from pathlib import Path

import duckdb
from langchain_ollama import ChatOllama

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

FILES = {
    "cleaned_orders": "cleaned_orders.csv",
    "delivered_orders": "delivered_orders.csv",
    "refund_transactions": "refund_transactions.csv",
    "cancelled_orders": "cancelled_orders.csv",
    "customers": "customers.csv",
    "stores": "stores.csv",
    "riders": "riders.csv",
    "cost_rider_by_hour": "cost_rider_by_hour.csv",
    "experiment_assignment": "experiment_assignment.csv"
}

TABLES = list(FILES.keys())

llm = ChatOllama(
    model="llama3.2:latest",
    temperature=0,
    format="json"
)


# ==========================================
# 2. CREATE DUCKDB CONNECTION
# ==========================================

def create_connection():

    con = duckdb.connect(database=":memory:")

    for table, filename in FILES.items():

        path = BASE_DIR / filename

        if not path.exists():
            raise FileNotFoundError(
                f"Dataset missing: {filename}"
            )

        safe_path = str(path).replace("\\", "/").replace("'", "''")

        con.execute(
            f"""
            CREATE VIEW {table} AS
            SELECT *
            FROM read_csv_auto('{safe_path}', header=true)
            """
        )

    return con


# ==========================================
# 3. GENERATE SQL USING OLLAMA
# ==========================================

def generate_sql(question):

    prompt = f"""
You are a professional DuckDB SQL analyst
for the Zippto Night Owl project.

Convert the user's question into one valid
DuckDB SELECT query.

AVAILABLE TABLES:

cleaned_orders:
order_id, customer_id, store_id, rider_id,
city, created_at, source_system, status,
gmv, discount, delivery_fee, promo_code,
promised_minutes, delivered_minutes,
is_test, created_ist

delivered_orders:
Same columns as cleaned_orders.

refund_transactions:
Same columns as cleaned_orders.

cancelled_orders:
Same columns as cleaned_orders.

customers:
customer_id, city, signup_date

stores:
store_id, city, night_enabled

riders:
rider_id, city

cost_rider_by_hour:
hour, rider_cost_per_order

experiment_assignment:
customer_id, experiment_group, assigned_at

BUSINESS RULES:

1. Night orders are from 00:00 to 03:59 IST.
2. Use created_ist for time analysis.
3. Since launch starts on 2026-09-28 00:00 IST.
4. Use delivered_orders for delivered order KPIs.
5. Use COUNT(*) for order counts.
6. Use SUM(gmv) for gross GMV.
7. Do not invent columns or tables.
8. Use only the available tables.
9. Return one SELECT query.
10. Add meaningful column aliases.
11. Limit results to 100 rows or fewer.
12. Do not invent profitability formulas.

Return JSON only:
{{"sql": "SELECT ..."}}

USER QUESTION:
{question}
"""

    response = llm.invoke(prompt)

    result = json.loads(response.content)

    query = result.get("sql", "").strip()

    if not query:
        raise ValueError("Ollama returned an empty SQL query.")

    return query


# ==========================================
# 4. VALIDATE SQL QUERY
# ==========================================

def validate_sql(query):

    query = query.strip()

    if query.endswith(";"):
        query = query[:-1].strip()

    if not re.match(r"(?is)^SELECT\b", query):
        raise ValueError("Only SELECT queries are allowed.")

    if ";" in query or "--" in query or "/*" in query:
        raise ValueError("Multiple SQL statements are not allowed.")

    forbidden = [
        "INSERT", "UPDATE", "DELETE", "DROP",
        "ALTER", "CREATE", "COPY", "ATTACH",
        "DETACH", "INSTALL", "LOAD", "EXPORT",
        "IMPORT", "PRAGMA", "SET", "READ_CSV",
        "READ_PARQUET", "PARQUET_SCAN", "GLOB",
        "READ_TEXT", "HTTPFS", "SQLITE_SCAN"
    ]

    for word in forbidden:

        if re.search(r"\b" + word + r"\b", query, re.IGNORECASE):
            raise ValueError(f"Blocked SQL operation: {word}")

    references = re.findall(
        r"\b(?:FROM|JOIN)\s+([a-zA-Z_][a-zA-Z0-9_]*)",
        query,
        re.IGNORECASE
    )

    if not references:
        raise ValueError("Query must use an approved dataset.")

    for table in references:

        if table.lower() not in TABLES:
            raise ValueError(f"Unapproved table: {table}")

    return query


# ==========================================
# 5. EXECUTE SQL USING DUCKDB
# ==========================================

def execute_sql(query):

    safe_query = validate_sql(query)

    con = create_connection()

    try:

        if not re.search(
            r"\bLIMIT\s+\d+\b",
            safe_query,
            re.IGNORECASE
        ):
            safe_query += " LIMIT 100"

        result = con.execute(safe_query).fetchdf()

        return result

    finally:
        con.close()


# ==========================================
# 6. COMPLETE AI SQL WORKFLOW
# ==========================================

def ask_zippto(question):

    print("\nGENERATING SQL WITH OLLAMA...")

    query = generate_sql(question)

    print("\nGENERATED SQL")
    print("=========================")
    print(query)

    print("\nEXECUTING QUERY IN DUCKDB...")

    result = execute_sql(query)

    print("\nQUERY RESULTS")
    print("=========================")

    if result.empty:
        print("No matching records found.")
    else:
        print(result.to_string(index=False))


# ==========================================
# 7. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    print("\n====================================")
    print(" ZIPPTO NIGHT OWL - AI SQL ENGINE")
    print("====================================")

    print("AI Model : llama3.2:latest")
    print("Database: DuckDB")
    print("Type exit to stop.")

    while True:

        question = input(
            "\nAsk a business question: "
        ).strip()

        if question.lower() == "exit":
            print("Agent stopped.")
            break

        if not question:
            continue

        try:

            ask_zippto(question)

        except Exception as error:

            print("\nERROR:", error)
