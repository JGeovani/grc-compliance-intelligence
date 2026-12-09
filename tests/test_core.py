from datetime import date, timedelta
import sqlite3
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import core

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'grc.db'; self.today=date.today(); core.init(self.path,self.today)
    def row(self,table,id): return core.read(table,self.path).set_index('id').loc[id].to_dict() | {'id':id}
    def test_seed_idempotent(self):
        core.init(self.path); self.assertEqual(len(core.read('controls',self.path)),12)
    def test_metrics(self):
        m=core.metrics(core.snapshot(self.path),self.today)
        self.assertAlmostEqual(m['compliance'],54.5); self.assertEqual(m['coverage'],90.9); self.assertEqual(m['evidence'],54.5); self.assertEqual(m['overdue'],1); self.assertEqual(m['critical'],2); self.assertEqual(m['training'],86.7); self.assertEqual(m['docs_overdue'],1)
    def test_soa_exclusion(self):
        row=self.row('controls','A.7.4'); row['assessment']='Conforme'
        with self.assertRaises(sqlite3.IntegrityError): core.save('controls',row,self.path)
    def test_justification_required(self):
        row=self.row('controls','A.7.4'); row['justification']=' '
        with self.assertRaises(sqlite3.IntegrityError): core.save('controls',row,self.path)
    def test_foreign_key(self):
        row=self.row('evidence','E01'); row['control_id']='INVALID'
        with self.assertRaises(sqlite3.IntegrityError): core.save('evidence',row,self.path)
    def test_closure_requires_verification(self):
        row=self.row('actions','AC01'); row['status']='Concluída'
        with self.assertRaises(sqlite3.IntegrityError): core.save('actions',row,self.path)
    def test_update_persists_and_logs(self):
        row=self.row('actions','AC01'); row.update(status='Concluída',verification='Evidência simulada revisada')
        core.save('actions',row,self.path); self.assertEqual(self.row('actions','AC01')['status'],'Concluída'); self.assertEqual(len(core.read('changes',self.path)),1); self.assertEqual(core.metrics(core.snapshot(self.path))['overdue'],0)
    def test_expired_evidence_alert(self):
        self.assertIn('E02',core.alerts(core.snapshot(self.path)).Registro.tolist())
    def test_future_evidence(self):
        row=self.row('evidence','E01'); row['collected']=(self.today+timedelta(days=1)).isoformat()
        with self.assertRaises(ValueError): core.save('evidence',row,self.path)
    def test_missing_evidence_alert(self):
        row=self.row('controls','A.5.9'); row['assessment']='Conforme'; core.save('controls',row,self.path)
        self.assertIn('A.5.9',core.alerts(core.snapshot(self.path)).Registro.tolist())
    def test_training_bounds(self):
        row=self.row('awareness','T01'); row['completed']=41
        with self.assertRaises(sqlite3.IntegrityError): core.save('awareness',row,self.path)
    def test_risk_bounds(self):
        row=self.row('risks','R01'); row['probability']=6
        with self.assertRaises(sqlite3.IntegrityError): core.save('risks',row,self.path)
    def test_create(self):
        row=self.row('documents','D01'); row['id']='D99'; core.save('documents',row,self.path)
        self.assertEqual(len(core.read('documents',self.path)),4); self.assertEqual(core.read('changes',self.path).iloc[0].operation,'INSERT')
if __name__=='__main__': unittest.main()
