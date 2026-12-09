import sqlite3
import pandas as pd

DB_PATH = "database/dora.db"
SQL_PATH = "src/analysis_queries.sql"

# Verilənlər bazasına qoşuluruq
conn = sqlite3.connect(DB_PATH)

# SQL faylını oxuyuruq
with open(SQL_PATH, "r", encoding="utf-8") as file:
    sql_content = file.read()

# Sorğuları ayrı-ayrılıqda icra etmək üçün bölürük
queries = [
    query.strip()
    for query in sql_content.split(";")
    if query.strip()
]

# Hər sorğunu icra edirik
for i, query in enumerate(queries, start=1):
    print(f"\n===== SQL SORĞUSU {i} =====")

    result = pd.read_sql_query(query, conn)
    print(result.to_string(index=False))

conn.close()

print("\nBütün SQL sorğuları uğurla icra edildi!")