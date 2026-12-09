
import sqlite3
import pandas as pd

DB_PATH = "database/dora.db"


# ===== 1. CƏDVƏLLƏRİN YARADILMASI =====

def create_tables():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dora_raw_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            week_ending TEXT,
            team TEXT,
            deploys INTEGER,
            failed_deploys INTEGER,
            changes_merged INTEGER,
            total_lead_time_hours REAL,
            incidents INTEGER,
            total_restore_hours REAL,
            change_failure_rate_pct REAL,
            average_lead_time_hours REAL,
            time_to_restore_hours REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS team_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team TEXT UNIQUE,
            total_deployments INTEGER,
            total_failed_deployments INTEGER,
            total_incidents INTEGER,
            total_changes INTEGER,
            total_lead_hours REAL,
            total_restore_hours REAL,
            deployment_frequency REAL,
            change_failure_rate REAL,
            average_lead_time REAL,
            average_recovery_time REAL,
            deployment_score REAL,
            lead_time_score REAL,
            failure_rate_score REAL,
            recovery_score REAL,
            total_score REAL,
            performance_level TEXT,
            recommendations TEXT
        )
    """)

    connection.commit()
    connection.close()

    print("Cədvəllər uğurla yaradıldı!")


# ===== 2. İLKİN MƏLUMATLARIN BAZAYA YAZILMASI =====

def save_raw_data():

    connection = sqlite3.connect(DB_PATH)

    df = pd.read_csv("data/dora_metrics_cleaned.csv")

    df.to_sql(
        "dora_raw_data",
        connection,
        if_exists="replace",
        index=False
    )

    connection.close()

    print("İlkin məlumatlar SQLite bazasına yazıldı!")
    print("Məlumat sayı:", len(df))


# ===== 3. KOMANDA NƏTİCƏLƏRİNİN BAZAYA YAZILMASI =====

def save_team_metrics():

    connection = sqlite3.connect(DB_PATH)

    df = pd.read_csv("data/dora_team_metrics.csv")

    df.to_sql(
        "team_metrics",
        connection,
        if_exists="replace",
        index=False
    )

    connection.close()

    print("Komanda nəticələri SQLite bazasına yazıldı!")
    print("Komandaların sayı:", len(df))


# ===== 4. BAZADAKI MƏLUMATLARIN YOXLanMASI =====

def check_database():

    connection = sqlite3.connect(DB_PATH)

    print("\n===== İLKİN MƏLUMATLAR =====")

    raw_df = pd.read_sql_query(
        "SELECT * FROM dora_raw_data LIMIT 5",
        connection
    )

    print(raw_df.to_string(index=False))

    print("\n===== KOMANDA NƏTİCƏLƏRİ =====")

    team_df = pd.read_sql_query(
        """
        SELECT Team, Total_Score, Performance_Level
        FROM team_metrics
        ORDER BY Total_Score DESC
        """,
        connection
    )

    print(team_df.to_string(index=False))

    connection.close()


# ===== 5. PROQRAMIN İŞƏ SALINMASI =====

if __name__ == "__main__":

    create_tables()
    save_raw_data()
    save_team_metrics()
    check_database()
