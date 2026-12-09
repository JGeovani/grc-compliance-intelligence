"""Offline evidence key provisioning. Never print or overwrite the key."""
import argparse
import sqlite3
import core
import evidence_vault

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["init-key"])
    parser.parse_args()
    try:
        if core.DB.is_file():
            # Do not recreate a lost key for an existing encrypted vault.
            with core.connect(core.DB) as db:
                exists = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='evidence_attachments'").fetchone()
                if exists and db.execute("SELECT 1 FROM evidence_attachments LIMIT 1").fetchone():
                    parser.exit(1, "Existing encrypted attachments: restore the original key; do not generate a replacement.\n")
        evidence_vault.provision_key(evidence_vault.key_path())
    except FileExistsError:
        parser.exit(1, "Evidence key already exists. Do not replace it.\n")
    except (OSError, sqlite3.Error):
        parser.exit(1, "Unable to provision the evidence key.\n")
    print("Evidence key created. Protect it and back it up separately.")

if __name__ == "__main__":
    main()
