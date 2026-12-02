import csv
import os
import sqlite3
from datetime import datetime
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(override=True)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Swap this if Step 1 printed a different Flash model (strip "models/")
MODEL_ID = "gemini-3.5-flash-lite"

def check_project_budget(project_code: str) -> dict:
    """Looks up the remaining GBP budget for a given project code (e.g. INT-101)."""
    conn = sqlite3.connect("projects.db")
    cur = conn.cursor()
    cur.execute(
        "SELECT client_name, category, remaining_budget_gbp FROM project_budgets WHERE project_code = ?",
        (project_code.upper(),)
    )
    row = cur.fetchone()
    conn.close()
    if not row:
        return {"found": False, "error": f"Project code {project_code} not found."}
    return {
        "found": True,
        "project_code": project_code.upper(),
        "client_name": row[0],
        "category": row[1],
        "remaining_budget_gbp": row[2],
    }

def log_quote_to_tracker(
    project_code: str,
    supplier_name: str,
    item_summary: str,
    total_gbp: float,
    lead_time_days: int,
    status: str,
) -> str:
    """Logs a parsed supplier quote into quotes_tracker.csv for commercial review."""
    file_exists = os.path.isfile("quotes_tracker.csv")
    with open("quotes_tracker.csv", mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Timestamp", "Project", "Supplier", "Items", "Total_GBP", "Lead_Days", "Status"])
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M"),
            project_code,
            supplier_name,
            item_summary,
            f"{total_gbp:.2f}",
            lead_time_days,
            status,
        ])
    return f"Logged quote from {supplier_name} ({status}) to quotes_tracker.csv."

def draft_clarification_email(supplier_name: str, project_code: str, missing_details: str) -> str:
    """Saves a draft reply email when a supplier quote is missing mandatory info (e.g. lead time or VAT status)."""
    filename = f"draft_reply_{project_code}_{supplier_name.replace(' ', '_')}.txt"
    body = (
        f"Subject: Clarification Needed – Quote for Project {project_code}\n\n"
        f"Hi {supplier_name} Estimating Team,\n\n"
        f"Thanks for sending over your quote for {project_code}. Before we can log this for approval, "
        f"could you please confirm the following missing details:\n- {missing_details}\n\n"
        f"Kind regards,\nCommercial & Estimating Team"
    )
    with open(filename, "w", encoding="utf-8") as f:
        f.write(body)
    return f"Saved clarification email draft to {filename}."

SYSTEM_PROMPT = """
You are an Interiors & Construction Quote Triage Assistant.
When given a supplier quote email:
1. Extract the project code, supplier name, item description, total GBP cost, and delivery lead time.
2. Check if mandatory details (project code, total cost, and delivery lead time) are present.
   - If lead time or pricing is missing, call `draft_clarification_email` and log the quote with status 'PENDING_INFO' (use 0 for missing numbers).
3. If complete, call `check_project_budget` to verify remaining funds.
   - If total_gbp <= remaining_budget_gbp, log it with status 'WITHIN_BUDGET'.
   - If total_gbp > remaining_budget_gbp, log it with status 'OVER_BUDGET_FLAGGED'.
4. Provide a concise summary of the actions taken.
"""

SAMPLE_EMAILS = [
    """From: sales@clydesideflooring.co.uk
    Hi team, quote for project INT-101: 400m2 heavy-duty acoustic carpet tiles at £22/m2 = £8,800 ex VAT. Delivery to site in 10 working days. Cheers, Mark.""",

    """From: quotes@scotceilings.co.uk
    Ref INT-102 - Supply of MF suspended ceiling grid and mineral tiles. Lump sum £5,400. Lead time 7 days.""",

    """From: estimating@alba-partitions.co.uk
    Morning, price for INT-103 glazed partitioning package is £6,200 total. Let us know if you want to proceed."""
]

def run():
    for i, email in enumerate(SAMPLE_EMAILS, start=1):
        print(f"\n--- Processing Inbound Email #{i} ---")
        chat = client.chats.create(
            model=MODEL_ID,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=[check_project_budget, log_quote_to_tracker, draft_clarification_email],
                temperature=0.1,
            ),
        )
        response = chat.send_message(email)
        print(response.text)

if __name__ == "__main__":
    run()