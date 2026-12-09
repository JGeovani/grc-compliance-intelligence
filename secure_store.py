"""Application boundary: deny by default and check the active server-side session."""
import core
import reporting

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
        core.save(table,row,self.path,actor=principal["username"])

    def history(self):
        self.require("audit")
        return core.read("changes",self.path)

    def events(self):
        return self.store.events(self.token)

    def csv(self,frame):
        self.require("export")
        return reporting.safe_csv(frame)

    def pack(self,snapshot):
        self.require("export")
        return reporting.audit_pack(snapshot)
