"""Synthetic evidence management UI; no preview or execution of uploaded content."""
import sqlite3
import pandas as pd
import streamlit as st
from evidence_vault import EvidenceVault
from security import AccessDenied

def render(gateway, snapshot, permissions):
    st.subheader("Secure Evidence Management")
    st.warning("Synthetic text files only. Never upload real, personal or confidential information. Attachments are not sent to the LLM or included in the ISMS review package.")
    vault = EvidenceVault(gateway)
    try:
        records = vault.list()
    except FileNotFoundError:
        st.info("Evidence key not provisioned. Stop the application and run manage_evidence.py init-key as the local operator.")
        return
    except (ValueError, OSError, sqlite3.Error, AccessDenied):
        st.error("Evidence vault unavailable or integrity check failed. Contact the local operator.")
        return
    if "evidence_upload" in permissions:
        with st.form("evidence_upload", clear_on_submit=True):
            record = st.selectbox("Evidence record", snapshot["evidence"].id.tolist())
            file = st.file_uploader("Synthetic attachment (TXT, CSV, JSON; max 1 MiB)", type=["txt", "csv", "json"])
            consent = st.checkbox("I confirm this contains only synthetic data.")
            submitted = st.form_submit_button("Store encrypted evidence")
        if submitted:
            try:
                if file is None or file.size > 1024 * 1024:
                    raise ValueError("Select a file within the size limit.")
                vault.upload(record, file.name, file.getvalue(), synthetic=consent)
                st.success("Evidence stored. Integrity metadata and custody event recorded.")
                st.rerun()
            except (ValueError, OSError, sqlite3.Error, AccessDenied) as exc:
                st.error(str(exc) if isinstance(exc, ValueError) else "Evidence operation denied or unavailable.")
    if not records:
        st.info("No attachments available for this account.")
    else:
        st.dataframe(pd.DataFrame(records), hide_index=True)
        selected = st.selectbox("Attachment to verify", [r["attachment_id"] for r in records],
                                format_func=lambda key: next(r["filename"] + " — " + key for r in records if r["attachment_id"] == key))
        if st.button("Verify integrity"):
            try:
                vault.verify(selected)
                st.success("Authenticated encryption and SHA-256 verification passed.")
            except (ValueError, OSError, sqlite3.Error, AccessDenied):
                st.error("Integrity verification failed or access denied.")
        if "evidence_download" in permissions:
            if st.button("Prepare verified download"):
                try:
                    meta, data = vault.prepare_download(selected)
                    st.download_button("Download original bytes", data, file_name=meta["filename"], mime="application/octet-stream")
                    st.caption("Custody records preparation, not proof that bytes were downloaded.")
                except (ValueError, OSError, sqlite3.Error, AccessDenied):
                    st.error("Download preparation failed or access denied.")
    if "audit" in permissions:
        if st.button("Verify custody chain"):
            try:
                events = vault.custody()
                st.success(f"Custody chain verified: {len(events)} events. No external anchor.")
                st.dataframe(pd.DataFrame(events), hide_index=True)
            except (ValueError, OSError, sqlite3.Error, AccessDenied):
                st.error("Custody chain verification failed.")
