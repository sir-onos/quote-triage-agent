\# Interiors \& Construction Quote Triage Agent



An autonomous Python procurement and estimating assistant built with the \*\*Google GenAI SDK (`google-genai`)\*\*. It reads unstructured inbound subcontractor quote emails, validates project budgets against a SQLite ledger, logs commercial tracking records to CSV, and drafts supplier clarification emails whenever mandatory information is missing.



\## Business Problem \& Value



Commercial estimators and quantity surveyors spend hours manually reading supplier emails, cross-checking job budgets across spreadsheets, and chasing missing delivery or pricing details. This agent automates the initial triage loop:



\- \*\*Prevents Budget Overspends:\*\* Automatically compares quoted totals against remaining project funds before commercial approval (`WITHIN\_BUDGET` vs. `OVER\_BUDGET\_FLAGGED`).

\- \*\*Eliminates Bottlenecks on Incomplete Quotes:\*\* Detects missing mandatory fields (such as delivery lead times) and immediately drafts a structured follow-up email to the supplier (`PENDING\_INFO`).

\- \*\*Audit-Ready Commercial Tracking:\*\* Standardizes every inbound quote into a structured CSV ledger (`quotes\_tracker.csv`) ready for Excel or BI reporting.



\## Architecture \& Decision Workflow



```text

Inbound Supplier Quote Email

&#x20;            │

&#x20;            ▼

┌──────────────────────────────┐

│  Gemini Agent (Tool Router)  │

└──────────────┬───────────────┘

&#x20;              │

&#x20;      ┌───────┴────────┐

&#x20;      ▼                ▼

\[Missing Details]  \[Complete Quote]

&#x20;      │                │

&#x20;      ▼                ▼

draft\_clarification   check\_project\_budget (SQLite)

\_email (.txt)           │

&#x20;      │        ┌───────┴───────┐

&#x20;      │        ▼               ▼

&#x20;      │   \[<= Budget]     \[> Budget]

&#x20;      │        │               │

&#x20;      ▼        ▼               ▼

┌──────────────────────────────────────┐

│    log\_quote\_to\_tracker (CSV Log)    │

│ PENDING\_INFO | WITHIN | OVER\_BUDGET  │

└──────────────────────────────────────┘



```



\## Project Structure



\* `setup\_db.py` — Initializes `projects.db` (SQLite) and seeds active fit-out project budgets (`INT-101`, `INT-102`, `INT-103`) for offline deterministic testing.

\* `agent.py` — Core agent loop using Gemini tool calling (`check\_project\_budget`, `log\_quote\_to\_tracker`, `draft\_clarification\_email`).

\* `requirements.txt` — Python dependencies (`google-genai`, `python-dotenv`).

\* `.gitignore` — Excludes `.env`, `venv/`, local SQLite databases, and generated runtime outputs from version control.



\## Quickstart



1\. \*\*Clone the repository and activate a virtual environment:\*\*

```bash

git clone \[https://github.com/YOUR\_USERNAME/quote-triage-agent.git](https://github.com/YOUR\_USERNAME/quote-triage-agent.git)

cd quote-triage-agent

python -m venv venv

.\\venv\\Scripts\\Activate.ps1  # On macOS/Linux: source venv/bin/activate

pip install -r requirements.txt



```





2\. \*\*Add your Gemini API key:\*\*

Create a `.env` file in the project root:

```env

GEMINI\_API\_KEY=your\_api\_key\_here



```





3\. \*\*Seed the project database and run the agent:\*\*

```bash

python setup\_db.py

python agent.py



```







\## Sample Output



Running `python agent.py` processes three realistic supplier scenarios:



1\. \*\*`INT-101` (Clydeside Flooring — £8,800, 10 days):\*\* Verified against £12,000 remaining budget → logged as `WITHIN\_BUDGET`.

2\. \*\*`INT-102` (Scot Ceilings — £5,400, 7 days):\*\* Exceeds £4,500 remaining budget → logged as `OVER\_BUDGET\_FLAGGED`.

3\. \*\*`INT-103` (Alba Partitions — £6,200, no lead time):\*\* Missing delivery lead time → logged as `PENDING\_INFO` and saved `draft\_reply\_INT-103\_Alba\_Partitions.txt`.



\## Production Roadmap



\* Replace the local SQLite ledger in `check\_project\_budget()` with a live read/write connection to PostgreSQL or ERP/accounting APIs (e.g., Sage, Xero, Procore).

\* Connect `SAMPLE\_EMAILS` to a live IMAP/Microsoft Graph webhook to triage real incoming estimating inbox traffic automatically.





