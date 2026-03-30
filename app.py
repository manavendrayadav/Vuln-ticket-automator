import streamlit as st
import pandas as pd
import requests
import io
import os
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Configuration — loaded from environment variables or .env file
# Never hardcode credentials. See README.md for setup instructions.
# ---------------------------------------------------------------------------
load_dotenv()

INSTANCE_URL = os.getenv("SNOW_INSTANCE_URL", "")
USERNAME     = os.getenv("SNOW_USERNAME", "")
PASSWORD     = os.getenv("SNOW_PASSWORD", "")

# Allow runtime override via sidebar (useful for local dev / demo)
with st.sidebar:
    st.header("ServiceNow Connection")
    INSTANCE_URL = st.text_input("Instance URL", value=INSTANCE_URL,
                                  placeholder="https://yourinstance.service-now.com")
    USERNAME     = st.text_input("Username", value=USERNAME)
    PASSWORD     = st.text_input("Password", value=PASSWORD, type="password")

TABLE_NAME = "incident"
URL        = f"{INSTANCE_URL}/api/now/table/{TABLE_NAME}" if INSTANCE_URL else ""
HEADERS    = {"Content-Type": "application/json", "Accept": "application/json"}

# ---------------------------------------------------------------------------
# Field definitions
# ---------------------------------------------------------------------------
NORMAL_FIELDS = [
    "Caller", "Area", "Business service", "Configuration item",
    "Impact", "Urgency", "Type", "Assignment group",
    "Short description", "Description"
]

VULNERABILITY_FIELDS = [
    "ip address", "name", "operating system", "ad status", "hardware status",
    "operator", "supported by", "support group", "severity", "title",
    "cvss_score", "date_added", "date_modified", "solution_summary",
    "fix", "Remediation Team's Comment"
] + NORMAL_FIELDS

ATTACHMENT_FIELDS = [
    "ip address", "name", "operating system", "ad status", "hardware status",
    "operator", "supported by", "support group", "severity", "title",
    "cvss_score", "date_added", "date_modified", "solution_summary", "fix"
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def validate_file(df: pd.DataFrame, required_fields: list) -> list:
    """Return a list of required fields missing from the dataframe columns."""
    return [f for f in required_fields if f not in df.columns]


def create_incident(data: dict) -> tuple[str | None, str | None]:
    """
    POST a new incident to ServiceNow.
    Returns (incident_number, sys_id) on success, (None, None) on failure.
    """
    if not INSTANCE_URL or not USERNAME or not PASSWORD:
        st.error("ServiceNow credentials are not configured. Check the sidebar or your .env file.")
        return None, None

    try:
        response = requests.post(
            URL,
            auth=(USERNAME, PASSWORD),
            headers=HEADERS,
            json=data,
            timeout=30
        )
        response.raise_for_status()
        result = response.json().get("result", {})
        return result.get("number"), result.get("sys_id")
    except requests.exceptions.RequestException as exc:
        st.error(f"Request failed: {exc}")
        return None, None


def upload_attachment(file_content: io.BytesIO, file_name: str, incident_sys_id: str) -> bool:
    """
    Attach an Excel file to an existing ServiceNow incident.
    Returns True on success, False otherwise.
    """
    attachment_url = f"{INSTANCE_URL}/api/now/attachment/upload"
    files = {
        "uploadFile": (
            file_name,
            file_content,
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    }
    data = {"table_name": "incident", "table_sys_id": incident_sys_id}

    try:
        response = requests.post(
            attachment_url,
            auth=(USERNAME, PASSWORD),
            files=files,
            data=data,
            timeout=30
        )
        if response.status_code == 201:
            st.success(f"Attachment uploaded for incident {incident_sys_id}")
            return True
        else:
            st.error(f"Attachment upload failed (HTTP {response.status_code})")
            return False
    except requests.exceptions.RequestException as exc:
        st.error(f"Attachment upload error: {exc}")
        return False


def build_ticket_payload(row: pd.Series, identifier: str) -> dict:
    """
    Construct the ServiceNow incident payload from a dataframe row.

    NOTE: The 'u_area' field below uses a placeholder sys_id.
    Replace it with the correct sys_id from your ServiceNow instance.
    You can find it by navigating to the Area record and copying its sys_id.
    """
    return {
        "caller_id":        row["Caller"],
        "u_area":           "<REPLACE_WITH_YOUR_AREA_SYS_ID>",  # e.g. "3732b249db9bea40e16c3b4ffe9619d7"
        "business_service": row["Business service"],
        "cmdb_ci":          row["Configuration item"],
        "impact":           row["Impact"],
        "urgency":          row["Urgency"],
        "category":         row["Type"],
        "assignment_group": row["Assignment group"],
        "short_description": f"{row['Short description']} - {identifier}",
        "description":      row["Description"]
    }


def process_tickets(df: pd.DataFrame, is_vulnerability: bool = False) -> None:
    """
    Create one ServiceNow incident per unique server name (vulnerability tickets)
    or per unique caller (normal tickets). Attaches filtered vulnerability data
    as an Excel file when is_vulnerability=True.
    """
    df.columns = df.columns.str.strip()

    required = VULNERABILITY_FIELDS if is_vulnerability else NORMAL_FIELDS
    missing  = validate_file(df, required)
    if missing:
        st.error(f"Missing required columns: {', '.join(missing)}")
        return

    id_col  = "name" if is_vulnerability else "Caller"
    results = []

    progress = st.progress(0)
    unique_ids = df[id_col].unique()

    for i, identifier in enumerate(unique_ids):
        subset    = df[df[id_col] == identifier]
        first_row = subset.iloc[0]

        payload = build_ticket_payload(first_row, identifier)
        incident_number, incident_sys_id = create_incident(payload)

        if incident_number and incident_sys_id:
            results.append(f"**{incident_number}** — {identifier}")

            if is_vulnerability:
                attachment_df = subset[ATTACHMENT_FIELDS]
                if not attachment_df.empty:
                    output = io.BytesIO()
                    attachment_df.to_excel(output, index=False, engine="openpyxl")
                    output.seek(0)
                    upload_attachment(output, f"{identifier}_vulns.xlsx", incident_sys_id)
                else:
                    st.warning(f"No attachment data for {identifier}")
        else:
            st.error(f"Failed to create ticket for {identifier}")

        progress.progress((i + 1) / len(unique_ids))

    if results:
        st.success(f"Created {len(results)} incident(s)")
        st.markdown("### Created incidents")
        for r in results:
            st.markdown(f"- {r}")


# ---------------------------------------------------------------------------
# Main UI
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(page_title="Vuln Ticket Automator", page_icon="🛡️", layout="wide")
    st.title("🛡️ Vulnerability Ticket Automator")
    st.caption("Automates bulk ServiceNow incident creation from vulnerability scan exports.")

    with st.expander("Required column reference", expanded=False):
        st.markdown(f"""
**Normal tickets** — one incident per unique Caller:
`{', '.join(NORMAL_FIELDS)}`

**Vulnerability tickets** — one incident per unique server name, with attachment:
`{', '.join(VULNERABILITY_FIELDS)}`
        """)

    uploaded_file = st.file_uploader("Upload vulnerability export (.xlsx)", type=["xlsx"])

    if not uploaded_file:
        st.info("Upload an Excel file to get started.")
        return

    df = pd.read_excel(uploaded_file)
    st.write(f"Loaded **{len(df)} rows** × **{len(df.columns)} columns**")

    ticket_type = st.radio(
        "Ticket type",
        ("Normal tickets", "Vulnerability tickets"),
        horizontal=True
    )
    is_vuln = ticket_type == "Vulnerability tickets"

    if st.button("Create tickets", type="primary"):
        if not INSTANCE_URL:
            st.error("Configure your ServiceNow instance URL in the sidebar first.")
        else:
            process_tickets(df, is_vulnerability=is_vuln)


if __name__ == "__main__":
    main()
