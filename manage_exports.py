"""Authenticated offline export for the local synthetic laboratory.

Stop Streamlit before use. The local OS operator and destination directory are trusted.
Never publish output files or pass passwords on the command line.
"""
import argparse
from datetime import date
import getpass
import os
from pathlib import Path
import re
import sqlite3
import warnings

import core
import iso_catalog
import reporting
import security
from evidence_vault import EvidenceVault
from secure_store import Gateway

KINDS = tuple(core.TABLES) + ("history", "alerts", "catalog", "checklist", "review", "prompt", "attachment")


def destination(directory):
    """Existing operator-selected directory outside the repository."""
    root = Path(directory).resolve(strict=True)
    if not root.is_dir() or root.is_relative_to(Path(__file__).resolve().parent):
        raise ValueError("Select an existing protected directory outside the repository.")
    return root


def write_exclusive(directory, filename, data):
    # Only fixed names or authenticated, simple evidence names; never overwrite.
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", filename) or ".." in filename:
        raise ValueError("Invalid export filename.")
    if filename.split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}:
        raise ValueError("Reserved export filename.")
    target = directory / filename
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
    except BaseException:
        # Trusted directory: remove only the newly created incomplete file.
        target.unlink(missing_ok=True)
        raise
    return target


def export_file(gateway, kind, directory, attachment_id=None):
    """Check permission before data access and again immediately before delivery."""
    if kind not in KINDS or (kind == "attachment") != (attachment_id is not None):
        raise ValueError("Invalid export selection.")
    permission = "evidence_download" if kind == "attachment" else "export"
    gateway.require(permission)
    if kind == "history":
        gateway.require("audit")
    root = destination(directory)
    if not Path(gateway.path).is_file():
        raise ValueError("Existing ISMS database required; export never initializes it.")
    if kind == "attachment":
        meta, data = EvidenceVault(gateway).prepare_download(attachment_id)
        filename = meta["filename"]
    elif kind == "history":
        filename, data = "history.csv", gateway.csv(gateway.history())
    else:
        snapshot = gateway.snapshot()
        if kind in core.TABLES:
            filename, data = kind + ".csv", gateway.csv(snapshot[kind])
        elif kind == "alerts":
            filename, data = "alerts.csv", gateway.csv(core.alerts(snapshot))
        elif kind == "catalog":
            filename, data = "catalogo-iso.csv", gateway.csv(iso_catalog.control_view(snapshot))
        elif kind == "checklist":
            filename, data = "checklist-iso.csv", gateway.csv(iso_catalog.requirement_view(snapshot))
        elif kind == "review":
            filename, data = f"grc-review-{date.today().isoformat()}.zip", gateway.pack(snapshot)
        elif kind == "prompt":
            filename, data = "grc_prompt.txt", reporting.alert_prompt(core.alerts(snapshot)).encode("utf-8")
        else:
            raise ValueError("Invalid export selection.")
    if kind == "history":
        gateway.require("audit")
    gateway.require(permission)
    return write_exclusive(root, filename, data)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=KINDS)
    parser.add_argument("--username", required=True)
    parser.add_argument("--out-dir", required=True, help="Existing protected directory outside the repository")
    parser.add_argument("--attachment-id", help="Required only for attachment")
    args = parser.parse_args(argv)
    if (args.kind == "attachment") != (args.attachment_id is not None):
        parser.error("--attachment-id is required only for attachment.")
    store = security.AuthStore()
    token = None
    try:
        # Fail closed if getpass cannot disable echo (including redirected input).
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            password = getpass.getpass("Password: ")
        try:
            token = store.login(args.username, password)
        finally:
            del password
        if token is None:
            raise security.AccessDenied("Sign-in denied.")
        try:
            export_file(Gateway(store, token, core.DB), args.kind, args.out_dir, args.attachment_id)
        finally:
            store.logout(token)
    except (ValueError, OSError, sqlite3.Error, getpass.GetPassWarning, EOFError, KeyboardInterrupt):
        parser.exit(1, "Export denied or unavailable. Check credentials, permissions, integrity and destination. A prepared custody event may remain; inspect the destination locally.\n")
    print("Export completed. Protect the local file; no browser media was created.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
