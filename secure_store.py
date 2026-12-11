"""Application boundary: deny by default and check the active server-side session."""
import core
import reporting
import audit_trail
import pandas as pd

class Gateway:
    def __init__(self,store,token,path):
        self.store,self.token,self.path=store,token,path

    def require(self,permission):
        return self.store.require(self.token,permission)

    def initialize(self):
        self.require("read")
        core.init(self.path)

    def snapshot(self):
        self.require("read")
        return core.snapshot(self.path)

    def save(self,table,row):
        principal=self.require("write")
        return core.save(table,row,self.path,actor=principal["username"],audit_required=True)

    def history(self):
        self.require("audit")
        _, rows = audit_trail.verified_history(self.path)
        return pd.DataFrame(rows, columns=list(audit_trail.FIELDS) + ["integrity_scope"])

    def audit_status(self):
        self.require("audit")
        return audit_trail.verify(self.path)

    def events(self):
        return self.store.events(self.token)

    def csv(self,frame):
        self.require("export")
        return reporting.safe_csv(frame)

    def pack(self,snapshot):
        self.require("export")
        return reporting.audit_pack(snapshot)
