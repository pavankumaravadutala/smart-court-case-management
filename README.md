# AI-Powered Smart Court – Complete Demo

## Start on Windows 11
1. Extract this ZIP.
2. Open PowerShell in the `smart_court_complete` folder (the folder containing `app.py`).
3. Run `python -m venv .venv` if you do not already have a virtual environment.
4. Activate it: ` .\.venv\Scripts\Activate.ps1 `
5. Install packages: `python -m pip install -r requirements.txt`
6. Start: `streamlit run app.py`

You can also double-click `run_windows.bat` after installing dependencies.

## Demo accounts
| Role | Username | Password |
|---|---|---|
| Judge | judge | judge123 |
| Advocate | advocate | adv123 |
| Police | police | police123 |
| Victim | victim | victim123 |
| Court Staff | court | court123 |

## Sample case files
The `case files` folder contains 20 fictional, text-based PDF scenarios across different case categories. Upload them one at a time from the relevant workspace. Tick the Police/Victim access options only when demonstrating those role views.

## Local storage only – no database
Cases and messages are stored in JSON files under `data/`; uploaded documents and generated reports are stored in local folders. Back up this folder before deleting or replacing the project. Avoid simultaneous multi-user use.

## Role workflows
- Judge: review all case records, summaries, indicators, timelines and reports.
- Advocate: upload and analyse client case PDFs; view owned cases and reports.
- Police: upload investigation PDFs and view cases shared with Police.
- Victim: view only case status/hearing details explicitly approved for Victim access.
- Court Staff: review case records and hearing schedule, and coordinate case-linked messages.

## Important limitations
This is an academic demonstration, not a production court system. Authentication is demo-only; local JSON storage is not encrypted or designed for concurrent multi-user access. PDF OCR for scanned files is not enabled. Indicators are heuristic and unvalidated. No live court integrations, verified precedent corpus, legal advice, automated judicial decisions or secure messaging are provided. Do not upload confidential real case records. A qualified human must verify every output against the source document.
