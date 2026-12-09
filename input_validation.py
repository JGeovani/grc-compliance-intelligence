"""Server-side validation for new ISMS writes; keep v0.4 schema and enums."""
import re
from datetime import date
from numbers import Integral

MAX_TEXT = 4096
MAX_ID = 128
INTEGER_FIELDS = {"applicable", "probability", "impact", "residual_p", "residual_i", "target", "completed"}
DATE_FIELDS = {"due", "review_due", "collected", "valid_until"}
REQUIRED_TEXT = {"id", "owner", "description", "title", "finding", "action", "campaign", "asset", "audience", "reference", "version"}
REFERENCE_FIELDS = {"control_id", "risk_id"}

def validate_row(table, row, columns):
    if not isinstance(row, dict) or set(row) != set(columns):
        raise ValueError("Invalid record fields.")
    result = {}
    for field, value in row.items():
        if field in INTEGER_FIELDS:
            if isinstance(value, bool) or not isinstance(value, Integral):
                raise ValueError(f"{field}: integer required.")
            value = int(value)
            if not -(2**63) <= value < 2**63:
                raise ValueError(f"{field}: integer outside SQLite range.")
        elif field in REFERENCE_FIELDS and value is None and table != "evidence":
            pass
        else:
            if not isinstance(value, str):
                raise ValueError(f"{field}: text required.")
            if len(value) > (MAX_ID if field == "id" or field in REFERENCE_FIELDS else MAX_TEXT):
                raise ValueError(f"{field}: text exceeds length limit.")
            if any(ord(c) < 32 and c not in "\t\r\n" or ord(c) == 127 for c in value):
                raise ValueError(f"{field}: unsupported control character.")
            if field in REQUIRED_TEXT and not value.strip():
                raise ValueError(f"{field}: required.")
            if field == "id" or field in REFERENCE_FIELDS:
                if not value.strip() or value != value.strip() or any(c in "\t\r\n" for c in value):
                    raise ValueError(f"{field}: invalid identifier.")
            if field in DATE_FIELDS:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                    raise ValueError(f"{field}: use YYYY-MM-DD.")
                date.fromisoformat(value)
        result[field] = value
    return result
