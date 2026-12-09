"""Offline evidence key provisioning. Never print or overwrite the key."""
import argparse
import evidence_vault

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["init-key"])
    parser.parse_args()
    try:
        evidence_vault.provision_key(evidence_vault.key_path())
    except FileExistsError:
        parser.exit(1, "Evidence key already exists. Do not replace it.\n")
    except OSError:
        parser.exit(1, "Unable to provision the evidence key.\n")
    print("Evidence key created. Protect it and back it up separately.")

if __name__ == "__main__":
    main()
