"""Offline audit enrollment, verification and external checkpoint operations."""
import argparse
import json
import sqlite3

import audit_trail
import core

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    commands.add_parser("verify")
    create = commands.add_parser("create-checkpoint")
    create.add_argument("--out", required=True)
    verify = commands.add_parser("verify-checkpoint")
    verify.add_argument("--file", required=True)
    args = parser.parse_args()
    try:
        if args.command == "init":
            result = audit_trail.initialize(core.DB)
        elif args.command == "verify":
            result = audit_trail.verify(core.DB)
        elif args.command == "create-checkpoint":
            result = audit_trail.write_checkpoint(core.DB, args.out)
        else:
            result = audit_trail.verify_checkpoint(core.DB, audit_trail.read_checkpoint(args.file))
        print(json.dumps(result, indent=2))
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(1, f"Audit operation failed: {exc}\n")

if __name__ == "__main__":
    main()
