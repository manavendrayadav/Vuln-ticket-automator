# Vulnerability Ticket Automator

Automates bulk ServiceNow incident creation from vulnerability scan exports.

Built to solve a real problem: our team was spending **1,500+ minutes every month** manually creating vulnerability tickets in ServiceNow — one at a time. This tool reduced that to seconds.

---

## What it does

- Ingests vulnerability scan exports (`.xlsx`)
- Validates required fields before processing
- Creates one ServiceNow incident **per unique server** (vulnerability tickets) or **per unique caller** (normal tickets)
- Attaches a filtered Excel file of all vulnerabilities to each incident automatically
- Shows a live progress bar and summarises all created incident numbers

## Impact

| Before | After |
|--------|-------|
| ~1,500 minutes of manual effort per month | Runs in seconds |
| Manual copy-paste errors | Validated, consistent payloads |
| Tickets created one by one | Bulk API creation with attachment upload |

---

## Setup

### 1. Clone and install

```bash
git clone https://github.com/manavendrayadav/vuln-ticket-automator.git
cd vuln-ticket-automator
pip install -r requirements.txt
```

### 2. Configure credentials

```bash
cp .env.example .env
```

Edit `.env` with your ServiceNow details:

```
SNOW_INSTANCE_URL=https://yourinstance.service-now.com
SNOW_USERNAME=your_username
SNOW_PASSWORD=your_password
```

> Credentials can also be entered at runtime via the app's sidebar — useful for demos.

### 3. Run

```bash
streamlit run app.py
```

---

## Required Excel columns

**Normal tickets** — one incident per unique Caller:

| Column | Description |
|--------|-------------|
| Caller | Requester name (used as unique identifier) |
| Area | Business area |
| Business service | Affected service |
| Configuration item | CMDB CI name |
| Impact | 1 / 2 / 3 |
| Urgency | 1 / 2 / 3 |
| Type | Incident category |
| Assignment group | Resolver group |
| Short description | Brief summary |
| Description | Full description |

**Vulnerability tickets** — one incident per unique server, with attachment — includes all Normal fields plus:

`ip address`, `name`, `operating system`, `ad status`, `hardware status`, `operator`, `supported by`, `support group`, `severity`, `title`, `cvss_score`, `date_added`, `date_modified`, `solution_summary`, `fix`, `Remediation Team's Comment`

---

## Configuration note

The `u_area` field in `build_ticket_payload()` requires the sys_id of your Area record in ServiceNow. Replace the placeholder in `app.py`:

```python
"u_area": "<REPLACE_WITH_YOUR_AREA_SYS_ID>"
```

Find this by navigating to the Area record in your instance and copying its sys_id from the URL or record header.

---

## Tech stack

- [Streamlit](https://streamlit.io) — UI
- [Pandas](https://pandas.pydata.org) — data validation and transformation
- [Requests](https://requests.readthedocs.io) — ServiceNow REST API calls
- [openpyxl](https://openpyxl.readthedocs.io) — Excel attachment generation

---

## Author

**Manavendra Yadav** — Security Engineer  
[LinkedIn](https://linkedin.com/in/manavendrayadav) · [GitHub](https://github.com/manavendrayadav)
