import sqlite3
import random

def init_db():
    conn = sqlite3.connect("health_data.db")
    # Enable foreign key support in SQLite
    conn.execute("PRAGMA foreign_keys = ON;")
    cursor = conn.cursor()

    # -----------------------
    # DROP OLD/EXISTING TABLES
    # -----------------------
    tables = [
        "fact_population", "fact_disease", "fact_hospital", "fact_vaccination",
        "dim_region", "dim_disease", "dim_vaccine"
    ]
    for table in tables:
        cursor.execute(f"DROP TABLE IF EXISTS {table}")

    # -----------------------
    # 1. CREATE DIMENSION TABLES
    # -----------------------
    cursor.execute("""
        CREATE TABLE dim_region (
            region_id INTEGER PRIMARY KEY AUTOINCREMENT,
            region_name TEXT UNIQUE NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE dim_disease (
            disease_id INTEGER PRIMARY KEY AUTOINCREMENT,
            disease_name TEXT UNIQUE NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE dim_vaccine (
            vaccine_id INTEGER PRIMARY KEY AUTOINCREMENT,
            vaccine_name TEXT UNIQUE NOT NULL
        )
    """)

    # -----------------------
    # 2. CREATE FACT TABLES
    # -----------------------
    cursor.execute("""
        CREATE TABLE fact_population (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            region_id INTEGER,
            year INTEGER,
            total_population INTEGER,
            male_population INTEGER,
            female_population INTEGER,
            FOREIGN KEY(region_id) REFERENCES dim_region(region_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE fact_disease (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            disease_id INTEGER,
            region_id INTEGER,
            year INTEGER,
            total_cases INTEGER,
            total_deaths INTEGER,
            recovery_rate FLOAT,
            FOREIGN KEY(disease_id) REFERENCES dim_disease(disease_id),
            FOREIGN KEY(region_id) REFERENCES dim_region(region_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE fact_hospital (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            region_id INTEGER,
            year INTEGER,
            number_of_hospitals INTEGER,
            available_beds INTEGER,
            doctors_count INTEGER,
            nurses_count INTEGER,
            FOREIGN KEY(region_id) REFERENCES dim_region(region_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE fact_vaccination (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vaccine_id INTEGER,
            region_id INTEGER,
            year INTEGER,
            vaccinated_population INTEGER,
            coverage_percentage FLOAT,
            FOREIGN KEY(vaccine_id) REFERENCES dim_vaccine(vaccine_id),
            FOREIGN KEY(region_id) REFERENCES dim_region(region_id)
        )
    """)

    # -----------------------
    # 3. POPULATE DIMENSIONS
    # -----------------------
    regions = ["Addis Ababa", "Oromia", "Amhara", "Tigray", "SNNPR", "Afar", "Somali"]
    diseases = ["Malaria", "Diabetes", "HIV", "Tuberculosis", "Pneumonia"]
    vaccines = ["COVID-19", "Measles"]

    for r in regions: cursor.execute("INSERT INTO dim_region (region_name) VALUES (?)", (r,))
    for d in diseases: cursor.execute("INSERT INTO dim_disease (disease_name) VALUES (?)", (d,))
    for v in vaccines: cursor.execute("INSERT INTO dim_vaccine (vaccine_name) VALUES (?)", (v,))

    # Fetch IDs to use for fact generation
    cursor.execute("SELECT region_name, region_id FROM dim_region")
    region_map = dict(cursor.fetchall())
    
    cursor.execute("SELECT disease_name, disease_id FROM dim_disease")
    disease_map = dict(cursor.fetchall())
    
    cursor.execute("SELECT vaccine_name, vaccine_id FROM dim_vaccine")
    vaccine_map = dict(cursor.fetchall())

    # -----------------------
    # 4. POPULATE FACT TABLES
    # -----------------------
    years = list(range(2015, 2024))
    
    for r_name, r_id in region_map.items():
        # Population & Hospitals
        pop = 5000000 + random.randint(-1000000, 5000000)
        for y_idx, year in enumerate(years):
            if y_idx > 0: pop = int(pop * 1.02)
            
            cursor.execute("""
                INSERT INTO fact_population (region_id, year, total_population, male_population, female_population)
                VALUES (?, ?, ?, ?, ?)
            """, (r_id, year, pop, int(pop * 0.49), int(pop * 0.51)))

            hospitals = int(10 + y_idx * 1.5)
            cursor.execute("""
                INSERT INTO fact_hospital (region_id, year, number_of_hospitals, available_beds, doctors_count, nurses_count)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (r_id, year, hospitals, hospitals * 50, hospitals * 8, hospitals * 15))

        # Diseases
        for d_name, d_id in disease_map.items():
            cases = random.randint(1000, 5000)
            for year in years:
                cases = int(cases * random.uniform(0.9, 1.1))
                deaths = int(cases * random.uniform(0.01, 0.05))
                recovery = round(random.uniform(85.0, 98.0), 2)
                cursor.execute("""
                    INSERT INTO fact_disease (disease_id, region_id, year, total_cases, total_deaths, recovery_rate)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (d_id, r_id, year, cases, deaths, recovery))

        # Vaccines
        for v_name, v_id in vaccine_map.items():
            coverage = 40.0
            for y_idx, year in enumerate(years):
                coverage = min(98.0, coverage + (y_idx * 4.5))
                vaxxed = int(pop * (coverage / 100))
                cursor.execute("""
                    INSERT INTO fact_vaccination (vaccine_id, region_id, year, vaccinated_population, coverage_percentage)
                    VALUES (?, ?, ?, ?, ?)
                """, (v_id, r_id, year, vaxxed, coverage))

    conn.commit()
    conn.close()
    print("✅ Star Schema Database created successfully with IDs.")

if __name__ == "__main__":
    init_db()