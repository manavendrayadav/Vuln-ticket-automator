"""
Unit tests for vuln-ticket-automator.

Tests cover:
  - validate_file()        : field presence checking
  - build_ticket_payload() : payload construction from a dataframe row

No network calls are made. Streamlit is mocked so tests run in plain pytest
without a running Streamlit server.
"""

import sys
import types
import pandas as pd
import pytest

# ---------------------------------------------------------------------------
# Mock Streamlit before importing app — app.py executes sidebar UI at module
# level, so we stub every st.* call that runs on import.
# ---------------------------------------------------------------------------

def _make_streamlit_mock():
    st = types.ModuleType("streamlit")

    # Sidebar context manager
    class _Sidebar:
        def __enter__(self): return self
        def __exit__(self, *_): pass
        def header(self, *a, **kw): pass
        def text_input(self, label, value="", **kw): return value

    st.sidebar = _Sidebar()

    # Common UI stubs — return sensible defaults so module-level code works
    st.text_input   = lambda label, value="", **kw: value
    st.header       = lambda *a, **kw: None
    st.error        = lambda *a, **kw: None
    st.success      = lambda *a, **kw: None
    st.warning      = lambda *a, **kw: None
    st.info         = lambda *a, **kw: None
    st.progress     = lambda *a, **kw: type("P", (), {"progress": lambda self, *a: None})()
    st.markdown     = lambda *a, **kw: None
    st.write        = lambda *a, **kw: None
    st.caption      = lambda *a, **kw: None
    st.title        = lambda *a, **kw: None
    st.radio        = lambda *a, **kw: ""
    st.button       = lambda *a, **kw: False
    st.expander     = lambda *a, **kw: type("E", (), {
        "__enter__": lambda s, *a: s,
        "__exit__":  lambda s, *a: None,
    })()
    st.file_uploader = lambda *a, **kw: None
    st.set_page_config = lambda *a, **kw: None

    return st

sys.modules["streamlit"] = _make_streamlit_mock()

# Now it's safe to import the application module
import app  # noqa: E402  (import after sys.modules patch)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_row(overrides: dict = {}) -> pd.Series:
    """Return a minimal valid dataframe row for build_ticket_payload()."""
    base = {
        "Caller":             "jane.doe",
        "Area":               "Cyber Security",
        "Business service":   "IT Security Services",
        "Configuration item": "SRV-PROD-WEB-01",
        "Impact":             "2",
        "Urgency":            "1",
        "Type":               "Security",
        "Assignment group":   "Security-Remediation",
        "Short description":  "Vulnerability Remediation",
        "Description":        "Critical CVE detected on server.",
    }
    base.update(overrides)
    return pd.Series(base)


# ---------------------------------------------------------------------------
# validate_file()
# ---------------------------------------------------------------------------

class TestValidateFile:

    def test_returns_empty_list_when_all_fields_present(self):
        """All required columns present → no missing fields."""
        df = pd.DataFrame(columns=app.NORMAL_FIELDS)
        assert app.validate_file(df, app.NORMAL_FIELDS) == []

    def test_detects_single_missing_field(self):
        fields = app.NORMAL_FIELDS.copy()
        fields.remove("Caller")
        df = pd.DataFrame(columns=fields)
        missing = app.validate_file(df, app.NORMAL_FIELDS)
        assert missing == ["Caller"]

    def test_detects_multiple_missing_fields(self):
        df = pd.DataFrame(columns=["Caller", "Area"])  # only 2 of 10
        missing = app.validate_file(df, app.NORMAL_FIELDS)
        assert "Business service" in missing
        assert "Impact" in missing
        assert "Caller" not in missing      # Caller IS present
        assert "Area" not in missing        # Area IS present

    def test_extra_columns_are_ignored(self):
        """Columns beyond the required set should not cause failures."""
        extra_cols = app.NORMAL_FIELDS + ["extra_col_1", "extra_col_2"]
        df = pd.DataFrame(columns=extra_cols)
        assert app.validate_file(df, app.NORMAL_FIELDS) == []

    def test_empty_dataframe_reports_all_fields_missing(self):
        df = pd.DataFrame()
        missing = app.validate_file(df, app.NORMAL_FIELDS)
        assert set(missing) == set(app.NORMAL_FIELDS)

    def test_vulnerability_fields_superset_of_normal_fields(self):
        """VULNERABILITY_FIELDS must include everything in NORMAL_FIELDS."""
        for field in app.NORMAL_FIELDS:
            assert field in app.VULNERABILITY_FIELDS, (
                f"NORMAL_FIELDS field '{field}' is missing from VULNERABILITY_FIELDS"
            )

    def test_case_sensitive_column_matching(self):
        """Column matching is case-sensitive — 'caller' != 'Caller'."""
        df = pd.DataFrame(columns=["caller", "area"])   # wrong case
        missing = app.validate_file(df, app.NORMAL_FIELDS)
        assert "Caller" in missing
        assert "Area" in missing


# ---------------------------------------------------------------------------
# build_ticket_payload()
# ---------------------------------------------------------------------------

class TestBuildTicketPayload:

    def test_returns_dict(self):
        row = _make_row()
        payload = app.build_ticket_payload(row, "SRV-PROD-WEB-01")
        assert isinstance(payload, dict)

    def test_identifier_appended_to_short_description(self):
        row = _make_row({"Short description": "Vuln Remediation"})
        payload = app.build_ticket_payload(row, "SRV-PROD-WEB-01")
        assert "SRV-PROD-WEB-01" in payload["short_description"]
        assert "Vuln Remediation" in payload["short_description"]

    def test_caller_mapped_correctly(self):
        row = _make_row({"Caller": "john.smith"})
        payload = app.build_ticket_payload(row, "any-server")
        assert payload["caller_id"] == "john.smith"

    def test_impact_and_urgency_passed_through(self):
        row = _make_row({"Impact": "1", "Urgency": "3"})
        payload = app.build_ticket_payload(row, "any-server")
        assert payload["impact"] == "1"
        assert payload["urgency"] == "3"

    def test_all_required_keys_present(self):
        expected_keys = {
            "caller_id", "u_area", "business_service", "cmdb_ci",
            "impact", "urgency", "category", "assignment_group",
            "short_description", "description",
        }
        row = _make_row()
        payload = app.build_ticket_payload(row, "SRV-01")
        assert expected_keys.issubset(payload.keys())

    def test_different_identifiers_produce_different_descriptions(self):
        row = _make_row()
        p1 = app.build_ticket_payload(row, "SRV-PROD-WEB-01")
        p2 = app.build_ticket_payload(row, "SRV-PROD-DB-01")
        assert p1["short_description"] != p2["short_description"]

    def test_description_field_preserved_verbatim(self):
        desc = "Critical CVE-2023-44487 detected. Patch immediately."
        row = _make_row({"Description": desc})
        payload = app.build_ticket_payload(row, "srv")
        assert payload["description"] == desc
