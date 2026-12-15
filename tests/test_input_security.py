import tempfile
import unittest
from pathlib import Path
import core
import terminology
from input_validation import MAX_TEXT

class InputSecurityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "grc.db"
        core.init(self.path)

    def row(self, table):
        return core.read(table, self.path).iloc[0].to_dict()

    def reject(self, table, field, value):
        row = self.row(table)
        row[field] = value
        with self.assertRaises(ValueError):
            core.save(table, row, self.path)
        self.assertEqual(len(core.read("changes", self.path)), 0)

    def test_null_required_text(self):
        self.reject("documents", "title", None)

    def test_wrong_integer_type(self):
        for value in ("1", 1.5, True, 2**64):
            self.reject("risks", "probability", value)

    def test_oversized_and_control_characters(self):
        for value in ("a" * (MAX_TEXT + 1), "bad\x00input"):
            self.reject("documents", "title", value)

    def test_noncanonical_date(self):
        self.reject("documents", "review_due", "20261209")

    def test_unknown_field(self):
        self.reject("documents", "role", "admin")

    def test_sql_text_remains_data(self):
        row = self.row("documents")
        row["title"] = "O'Brien; SELECT 1"
        core.save("documents", row, self.path)
        self.assertEqual(self.row("documents")["title"], row["title"])
        self.assertEqual(len(core.read("controls", self.path)), 12)

    def test_display_does_not_change_storage(self):
        original = core.read("controls", self.path)
        display = terminology.display_frame(original)
        self.assertEqual(display.iloc[0]["Assessment"], "Conforming")
        self.assertEqual(original.iloc[0]["assessment"], "Conforme")
        self.assertEqual(display.iloc[0]["Description"], original.iloc[0]["description"])
        self.assertEqual(self.row("controls")["assessment"], "Conforme")

    def test_all_static_write_queries(self):
        for table in core.TABLES:
            with self.subTest(table=table):
                row = self.row(table)
                self.assertFalse(core.save(table, row, self.path))
                row["owner"] = "Regression owner"
                self.assertTrue(core.save(table, row, self.path))
                self.assertEqual(self.row(table), row)
        self.assertEqual(len(core.read("changes", self.path)), len(core.TABLES))

    def test_table_identifier_rejected(self):
        table = "controls; SELECT 1"
        with self.assertRaises(ValueError):
            core.read(table, self.path)
        with self.assertRaises(ValueError):
            core.save(table, {}, self.path)
        self.assertEqual(len(core.read("controls", self.path)), 12)
        self.assertEqual(len(core.read("changes", self.path)), 0)
