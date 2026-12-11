"""Read-only audit presentation; never rewrite persisted history or exports."""
import json
import math
from datetime import datetime, timezone
from numbers import Real

import pandas as pd
import terminology

MISSING = object()

def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field.")
        result[key] = value
    return result

def _reject_constant(value):
    raise ValueError("Non-finite JSON value.")

def _record(value):
    if value is None:
        return {}
    if not isinstance(value, str):
        raise ValueError("Expected JSON object.")
    parsed = json.loads(value, object_pairs_hook=_unique_object, parse_constant=_reject_constant)
    if not isinstance(parsed, dict):
        raise ValueError("Expected JSON object.")
    return parsed

def _value(value):
    if value is MISSING:
        return "(not present)"
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)

def change_details(event):
    """Compare JSON fields; distinguish missing, null, types and nested values."""
    operation = event["operation"]
    if operation not in ("INSERT", "UPDATE"):
        raise ValueError("Unsupported operation.")
    if event["new_data"] is None or (operation == "UPDATE" and event["old_data"] is None):
        raise ValueError("Missing record data.")
    if operation == "INSERT" and event["old_data"] is not None:
        raise ValueError("Unexpected previous data for INSERT.")
    before, after = _record(event["old_data"]), _record(event["new_data"])
    fields = []
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key, MISSING), after.get(key, MISSING)
        old_text, new_text = _value(old), _value(new)
        if old is MISSING:
            status = "Added"
        elif new is MISSING:
            status = "Removed"
        elif old_text != new_text:
            status = "Changed"
        else:
            status = "Unchanged"
        fields.append({"Field": key, "Previous value": old_text, "New value": new_text, "Change": status})
    return fields

def utc_timestamp(value):
    """Format Unix seconds for display only; invalid legacy values remain unavailable."""
    if isinstance(value, bool) or not isinstance(value, Real):
        return "Unavailable"
    try:
        if not math.isfinite(value):
            return "Unavailable"
        return datetime.fromtimestamp(value, tz=timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    except (ValueError, OverflowError, OSError):
        return "Unavailable"

def authentication_display(events):
    frame = pd.DataFrame(events, columns=["id", "at", "actor", "event"])
    frame["at"] = frame["at"].map(utc_timestamp)
    return terminology.display_frame(frame)

def render_change_viewer(history):
    import streamlit as st
    st.subheader("Structured Change Viewer")
    st.caption("Read-only field comparison of verified history. Legacy baseline records are not individually attested.")
    if history.empty:
        st.info("No audit events recorded.")
        return
    selected = st.selectbox("Audit event ID", history["id"].tolist(), key="audit_event_id")
    event = history.loc[history["id"] == selected].iloc[0].to_dict()
    st.text(f"Entity: {event['entity']} | Record ID: {event['record_id']} | Operation: {event['operation']}")
    st.text(f"Actor: {event['actor']} | Changed at (UTC): {event['changed_at']} | Integrity Scope: {event['integrity_scope']}")
    try:
        fields = change_details(event)
    except (ValueError, TypeError, RecursionError, OverflowError):
        st.warning("Structured comparison unavailable for this record. Original verified history remains unchanged.")
        return
    changed = [field for field in fields if field["Change"] != "Unchanged"]
    if not changed and event["operation"] == "UPDATE":
        st.info("Historical no-op update: previous and new records are identical.")
    else:
        st.caption(f"{len(changed)} field(s) added, removed or changed.")
    show_unchanged = st.checkbox("Show unchanged fields", value=False, key="audit_show_unchanged")
    visible = fields if show_unchanged else changed
    st.dataframe(pd.DataFrame(visible, columns=["Field", "Previous value", "New value", "Change"]), hide_index=True)
