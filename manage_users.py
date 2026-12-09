"""Offline provisioning; passwords are prompted, never command-line arguments."""
import argparse
import getpass
import sqlite3
from security import AuthStore,ROLES

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    add=sub.add_parser("add")
    add.add_argument("username")
    add.add_argument("--role",choices=ROLES,required=True)
    disable=sub.add_parser("disable")
    disable.add_argument("username")
    args=parser.parse_args()
    store=AuthStore()
    try:
        if args.command=="add":
            password=getpass.getpass("Senha (15 a 128 caracteres): ")
            if password!=getpass.getpass("Confirme: "):
                parser.error("Senhas diferentes.")
            store.provision()
            store.add_user(args.username,args.role,password)
        else:
            store.disable_user(args.username)
    except (ValueError,PermissionError,sqlite3.Error,OSError) as exc:
        parser.exit(1,"Não foi possível concluir a operação: "+str(exc)+"\n")
    print("Operação concluída.")

if __name__=="__main__":
    main()
