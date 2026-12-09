from datetime import date
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import tempfile
import unittest
import pandas as pd
import core
import reporting
import iso_catalog

class ReportingTests(unittest.TestCase):
    def test_csv_formula_neutralization(self):
        data = pd.DataFrame({'text':['=1+1',' +SUM(A1)','@SUM(A1)','-10','\tcommand','normal'], 'number':[-5,1,2,3,4,5]})
        result = pd.read_csv(BytesIO(reporting.safe_csv(data)), keep_default_na=False)
        self.assertEqual(result.text.tolist(), ["'=1+1","' +SUM(A1)","'@SUM(A1)","'-10","'\tcommand",'normal'])
        self.assertEqual(result.number.iloc[0], -5)

    def test_pack_manifest_and_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.db'; today=date(2026,12,9)
            core.init(path,today); snapshot=core.snapshot(path)
            with ZipFile(BytesIO(reporting.audit_pack(snapshot,today))) as archive:
                manifest=json.loads(archive.read('manifest.json'))
                self.assertEqual(set(archive.namelist()),set(manifest['files'])|{'manifest.json'})
                self.assertTrue(manifest['synthetic_data'])
                self.assertEqual(len(pd.read_csv(BytesIO(archive.read('catalogo-iso.csv')))),93)
                self.assertEqual(len(pd.read_csv(BytesIO(archive.read('checklist-iso.csv')))),30)
                self.assertEqual(json.loads(archive.read('cobertura-iso.json')),iso_catalog.coverage(snapshot))
                for filename,digest in manifest['files'].items():
                    self.assertEqual(hashlib.sha256(archive.read(filename)).hexdigest(),digest)
                self.assertEqual(json.loads(archive.read('indicadores.json')),core.metrics(snapshot,today))

    def test_export_does_not_mutate_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.db'; core.init(path)
            snapshot=core.snapshot(path); original=snapshot['controls'].copy(deep=True)
            reporting.audit_pack(snapshot)
            pd.testing.assert_frame_equal(original,snapshot['controls'])
