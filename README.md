# 🛡️ Vulnerability Ticket Automator

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+"/>
  <img src="https://img.shields.io/badge/Streamlit-1.32%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/ServiceNow-REST%20API-62D84E?style=for-the-badge&logo=servicenow&logoColor=white" alt="ServiceNow"/>
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="MIT License"/>
</p>

<p align="center">
  <strong>Bulk-create ServiceNow incidents from vulnerability scan exports in seconds — not hours.</strong>
</p>

---

> **Real-world impact:** Our security team was spending **1,500+ minutes every month** manually raising vulnerability tickets in ServiceNow — one at a time. This tool reduced that to a single file upload and one button click.

---

## ✨ What it does

- 📥 Ingests vulnerability scan exports (`.xlsx`)
- ✅ Validates all required fields before processing — no silent failures
- 🎫 Creates one ServiceNow incident **per unique server** (vulnerability tickets) or **per unique caller** (normal tickets)
- 📎 Attaches a filtered Excel file of all vulnerabilities scoped to each incident automatically
- 📊 Shows a live progress bar and summarises all created incident numbers

---

## 📊 Impact

| Before | After |
|--------|-------|
| ~1,500 minutes of manual effort per month | Runs in seconds |
| Manual copy-paste errors | Validated, consistent payloads |
| Tickets created one by one | Bulk API creation with attachment upload |
| Context switching between spreadsheet and browser | Single-page Streamlit UI |

---

## 🏗️ Architecture

```
Excel Upload (.xlsx)
       │
       ▼
┌─────────────────┐
│ Pandas Validator│  ← checks all required columns are present
└────────┬────────┘
         │  per unique server / caller
         ▼
┌─────────────────┐       ┌──────────────────────────┐
│ Payload Builder │──────▶│ ServiceNow REST API (POST)│
└─────────────────┘       │  /api/now/table/incident  │
                          └──────────────┬───────────┘
                                         │ sys_id
                                         ▼
                          ┌──────────────────────────┐
                          │ Attachment Upload (POST)  │
                          │  /api/now/attachment/     │
                          │  upload  (.xlsx per host) │
                          └──────────────────────────┘
```

---

## 🚀 Quick Start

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

```env
SNOW_INSTANCE_URL=https://yourinstance.service-now.com
SNOW_USERNAME=your_username
SNOW_PASSWORD=your_password
```

> Credentials can also be entered at runtime via the app's sidebar — useful for demos.

### 3. Run

```bash
streamlit run app.py
```

### 4. Try it without a live ServiceNow instance

A sanitised sample file is included so you can explore the UI immediately:

```
sample_data/sample_vuln_export.xlsx
```

Upload the sample and inspect the UI without clicking **Create tickets**. There is no dry-run mode: if an instance URL and credentials are configured, clicking **Create tickets** sends real requests and can create incidents and attachments. Use a dedicated test instance and test data when exercising ticket creation. Duplicate detection is not currently implemented.

---

## 📋 Required Excel columns

### Normal tickets — one incident per unique Caller

| Column | Description |
|--------|-------------|
| `Caller` | Requester name (used as unique identifier) |
| `Area` | Business area |
| `Business service` | Affected service |
| `Configuration item` | CMDB CI name |
| `Impact` | `1` / `2` / `3` |
| `Urgency` | `1` / `2` / `3` |
| `Type` | Incident category |
| `Assignment group` | Resolver group |
| `Short description` | Brief summary |
| `Description` | Full description |

### Vulnerability tickets — one incident per unique server, with attachment

All **Normal** columns above, plus:

| Column | Description |
|--------|-------------|
| `ip address` | Server IP |
| `name` | Server hostname (used as unique identifier) |
| `operating system` | OS name and version |
| `ad status` | Active Directory status |
| `hardware status` | Physical/virtual hardware status |
| `operator` | Operating team |
| `supported by` | Support tier |
| `support group` | Resolver group |
| `severity` | Vulnerability severity (Critical / High / Medium) |
| `title` | CVE title |
| `cvss_score` | CVSS score (0–10) |
| `date_added` | Date vulnerability was first detected |
| `date_modified` | Date last updated |
| `solution_summary` | Vendor-recommended fix summary |
| `fix` | Specific remediation step |
| `Remediation Team's Comment` | Team notes |

---

## ⚙️ Configuration note

The `u_area` field in `build_ticket_payload()` requires the `sys_id` of your Area record in ServiceNow. Replace the placeholder in `app.py`:

```python
"u_area": "<REPLACE_WITH_YOUR_AREA_SYS_ID>"
```

Find this value by navigating to the Area record in your instance and copying the `sys_id` from the URL or record header.

---

## 🛠️ Tech stack

| Library | Purpose |
|---------|---------|
| [Streamlit](https://streamlit.io) | Web UI |
| [Pandas](https://pandas.pydata.org) | Data validation and transformation |
| [Requests](https://requests.readthedocs.io) | ServiceNow REST API calls |
| [openpyxl](https://openpyxl.readthedocs.io) | Excel attachment generation |
| [python-dotenv](https://pypi.org/project/python-dotenv/) | Environment variable management |

---

## 🗺️ Roadmap

- [ ] Jira ticket creation support
- [ ] CSV input support (in addition to `.xlsx`)
- [ ] Configurable field mapping via YAML (instead of hardcoded column names)
- [ ] Dry-run mode — validate and preview without creating tickets
- [ ] Docker image for zero-config deployment
- [ ] Multi-sheet Excel support
- [ ] Duplicate ticket detection before creation

Suggestions welcome — open an [issue](https://github.com/manavendrayadav/vuln-ticket-automator/issues).

---

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "feat: add my feature"`
4. Push and open a Pull Request

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

## 👤 Author

**Manavendra Yadav** — Security Engineer  
[LinkedIn](https://linkedin.com/in/manavendrayadav) · [GitHub](https://github.com/manavendrayadav)

---

<p align="center">If this saved you time, consider giving it a ⭐ — it helps others find it.</p>
