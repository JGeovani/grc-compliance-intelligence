"""Smoke tests de interface, usando banco temporário isolado."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import core
try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None

@unittest.skipIf(AppTest is None, 'Streamlit não instalado')
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        db_patch = patch.object(core, 'DB', Path(self.tmp.name)/'test.db')
        db_patch.start(); self.addCleanup(db_patch.stop)
        self.at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'), default_timeout=30)

    def test_dashboard(self):
        self.at.run()
        self.assertFalse(self.at.exception)
        self.assertEqual(len(self.at.metric),8)

    def test_all_modules(self):
        self.at.run()
        for module in self.at.sidebar.radio[0].options:
            with self.subTest(module=module):
                self.at.sidebar.radio[0].set_value(module).run()
                self.assertFalse(self.at.exception)
