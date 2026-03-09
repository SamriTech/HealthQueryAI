import sqlite3

def verify_data():
    conn = sqlite3.connect("health_data.db")
    cursor = conn.cursor()

    print("--- 1. DISEASE STATISTICS (First 5 Rows) ---")
    # Using COLLATE NOCASE handles 'hiv' vs 'HIV'
    cursor.execute("""
        SELECT year, disease_name, region, total_cases 
        FROM disease_statistics 
        WHERE disease_name = 'HIV' COLLATE NOCASE
        LIMIT 5
    """)
    rows = cursor.fetchall()
    print("Year | Disease | Region | Cases")
    for row in rows:
        print(f"{row[0]} | {row[1]} | {row[2]} | {row[3]}")

    print("\n--- 2. VACCINATION COVERAGE (Addis Ababa) ---")
    cursor.execute("""
        SELECT year, vaccine_name, coverage_percentage 
        FROM vaccination_records 
        WHERE region = 'Addis Ababa' 
        LIMIT 5
    """)
    for row in cursor.fetchall():
        print(f"{row[0]} | {row[1]} | {row[2]}%")

    conn.close()

if __name__ == "__main__":
    verify_data()