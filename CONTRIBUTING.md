# Contributing to Vulnerability Ticket Automator

Thank you for taking the time to contribute! This guide covers everything you need to get from zero to a working pull request.

---

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Development Setup](#development-setup)
- [Running the App Locally](#running-the-app-locally)
- [Running Tests](#running-tests)
- [How to Contribute](#how-to-contribute)
- [Commit Message Style](#commit-message-style)
- [Code Style](#code-style)
- [Extending the Tool](#extending-the-tool)

---

## Code of Conduct

Be respectful and constructive. This is a professional security tooling project — treat every contributor and user accordingly.

---

## Getting Started

1. **Fork** the repository on GitHub
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/<your-username>/vuln-ticket-automator.git
   cd vuln-ticket-automator
   ```
3. **Create a branch** for your change:
   ```bash
   git checkout -b feature/your-feature-name
   ```

---

## Project Structure

```
vuln-ticket-automator/
├── app.py                  # Main Streamlit app — UI + business logic
├── requirements.txt        # Runtime dependencies
├── .env.example            # Environment variable template
├── sample_data/
│   └── sample_vuln_export.xlsx   # Fake scan export for testing
├── tests/
│   └── test_validators.py  # Unit tests (pytest)
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

---

## Development Setup

### Prerequisites

- Python 3.10+
- `pip`

### Install dependencies

```bash
pip install -r requirements.txt
pip install pytest        # for running tests
```

### Configure environment

```bash
cp .env.example .env
```

You don't need a live ServiceNow instance to develop or test. The app validates credentials before making any API calls, and the sample data file covers all field validation paths.

---

## Running the App Locally

```bash
streamlit run app.py
```

To explore the UI without ServiceNow credentials:

1. Upload `sample_data/sample_vuln_export.xlsx`
2. Select **Vulnerability tickets**
3. Leave the sidebar credentials blank — the app will show a validation error before attempting any API call

---

## Running Tests

```bash
pytest tests/
```

Tests cover field validation and payload construction. No network calls are made.

---

## How to Contribute

### Reporting a bug

Open an [issue](https://github.com/manavendrayadav/vuln-ticket-automator/issues) using the **Bug Report** template. Include:

- Steps to reproduce
- Expected vs actual behaviour
- Python version (`python --version`)
- Streamlit version (`streamlit --version`)
- Relevant error output (redact any credentials)

### Requesting a feature

Open an [issue](https://github.com/manavendrayadav/vuln-ticket-automator/issues) using the **Feature Request** template. Check the [Roadmap](README.md#roadmap) first — it may already be planned.

### Submitting a Pull Request

1. Make your changes on a feature branch
2. Add or update tests if your change affects `validate_file()` or `build_ticket_payload()`
3. Run `pytest tests/` and confirm all tests pass
4. Push your branch and open a PR against `main`
5. Fill in the PR template — describe what changed and why

PRs that include tests and a clear description are merged faster.

---

## Commit Message Style

Use [Conventional Commits](https://www.conventionalcommits.org/):

| Prefix | When to use |
|--------|-------------|
| `feat:` | New feature |
| `fix:` | Bug fix |
| `docs:` | Documentation only |
| `refactor:` | Code change with no behaviour change |
| `test:` | Adding or updating tests |
| `chore:` | Tooling, CI, dependencies |

**Examples:**
```
feat: add CSV input support alongside xlsx
fix: strip whitespace from column names before validation
docs: add Jira integration notes to roadmap
```

---

## Code Style

- Follow **PEP 8**
- Use **type hints** on all function signatures
- Keep functions focused — one responsibility per function
- Add a docstring to every new function, matching the existing style in `app.py`
- Never hardcode credentials, instance URLs, or sys_ids — use environment variables

---

## Extending the Tool

### Adding support for a new ITSM platform (e.g. Jira)

The cleanest approach is to:

1. Add a new `create_jira_issue(data: dict) -> tuple[str | None, str | None]` function mirroring `create_incident()`
2. Add a platform selector to the sidebar (`st.selectbox`)
3. Route `process_tickets()` to the correct creation function based on selection
4. Document any new environment variables in `.env.example`

### Adding new required columns

Update the relevant field list (`NORMAL_FIELDS` or `VULNERABILITY_FIELDS`) in `app.py`. The validator will automatically enforce the new column on upload.

---

*Questions? Open a [discussion](https://github.com/manavendrayadav/vuln-ticket-automator/discussions) or an issue.*
