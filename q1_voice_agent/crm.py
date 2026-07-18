"""
Q1 - Optional business action: mock CRM lead creation.
Appends a JSON record per qualified/escalated lead to crm_leads.json,
simulating a CRM webhook/API call (documented as the production seam).
"""
import json
from datetime import datetime, timezone
from pathlib import Path

CRM_FILE = Path(__file__).resolve().parent / "crm_leads.json"


def create_lead(lead: dict) -> dict:
    """
    lead: dict with keys like name, age, city, phone, smoker, critical_illness,
    status (QUALIFIED/INCOMPLETE/ESCALATED), recommended_plan, call_id.
    In production this would be a POST to Salesforce/HubSpot/a webhook; here it's
    appended to a local JSON file so the action is inspectable and testable.
    """
    record = dict(lead)
    record["created_at"] = datetime.now(timezone.utc).isoformat()
    record["crm_lead_id"] = f"lead_{int(datetime.now().timestamp() * 1000)}"

    existing = []
    if CRM_FILE.exists():
        existing = json.loads(CRM_FILE.read_text())
    existing.append(record)
    CRM_FILE.write_text(json.dumps(existing, indent=2))
    return record
