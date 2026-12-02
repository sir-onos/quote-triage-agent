import sqlite3

def init_db():
    conn = sqlite3.connect("projects.db")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS project_budgets (
            project_code TEXT PRIMARY KEY,
            client_name TEXT,
            category TEXT,
            remaining_budget_gbp REAL
        )
    """)
    projects = [
        ("INT-101", "Clydebank Office Fit-Out", "Acoustic Flooring", 12000.00),
        ("INT-102", "Merchant City Retail Unit", "Suspended Ceilings", 4500.00),
        ("INT-103", "West End Clinic Refurb", "Partitioning & Drywall", 8000.00),
    ]
    cur.executemany("INSERT OR REPLACE INTO project_budgets VALUES (?, ?, ?, ?)", projects)
    conn.commit()
    conn.close()
    print("Seeded projects.db successfully.")

if __name__ == "__main__":
    init_db()