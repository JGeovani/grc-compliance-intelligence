"""Read-only audit presentation regression tests."""
import copy
import unittest
import pandas as pd
import audit_ui
import terminology

class AuditPresentationTests(unittest.TestCase):
    def test_field_diff_and_immutability(self):
        event = {"operation": "UPDATE", "old_data": '{"version":"1.2","owner":"GRC","nested":{"a":1,"b":2}}',
                 "new_data": '{"version":"1.3","owner":"GRC","nested":{"b":2,"a":1}}'}
        original = copy.deepcopy(event)
        fields = {f["Field"]: f for f in audit_ui.change_details(event)}
        self.assertEqual(fields["version"]["Change"], "Changed")
        self.assertEqual(fields["version"]["Previous value"], '"1.2"')
        self.assertEqual(fields["owner"]["Change"], "Unchanged")
        self.assertEqual(fields["nested"]["Change"], "Unchanged")
        self.assertEqual(event, original)

    def test_noop_and_insert(self):
        fields = audit_ui.change_details({"operation":"UPDATE","old_data":'{"a":1}',"new_data":'{"a":1}'})
        self.assertEqual(fields[0]["Change"], "Unchanged")
        fields = audit_ui.change_details({"operation":"INSERT","old_data":None,"new_data":'{"a":null}'})
        self.assertEqual(fields[0]["Change"], "Added")
        self.assertEqual(fields[0]["Previous value"], "(not present)")
        self.assertEqual(fields[0]["New value"], "null")

    def test_removed_null_and_type_difference(self):
        fields = {f["Field"]:f for f in audit_ui.change_details(
            {"operation":"UPDATE","old_data":'{"a":null,"b":1}',"new_data":'{"b":true,"c":null}'})}
        self.assertEqual(fields["a"]["Change"], "Removed")
        self.assertEqual(fields["b"]["Change"], "Changed")
        self.assertEqual(fields["c"]["Change"], "Added")

    def test_invalid_legacy_data(self):
        for bad in (None, "not JSON", "[]", '{"x":1,"x":2}', '{"x":NaN}', '{"x":1e999}'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                audit_ui.change_details({"operation":"UPDATE","old_data":bad,"new_data":"{}"})

    def test_utc_timestamp_and_invalid_values(self):
        self.assertEqual(audit_ui.utc_timestamp(0), "1970-01-01T00:00:00.000Z")
        self.assertEqual(audit_ui.utc_timestamp(0.125), "1970-01-01T00:00:00.125Z")
        for bad in (None, True, "0", float("nan"), float("inf"), 10**100):
            self.assertEqual(audit_ui.utc_timestamp(bad), "Unavailable")

    def test_display_labels_and_raw_values_preserved(self):
        events = [{"id":1,"at":0.125,"actor":"analyst","event":"LOGIN_OK"}]
        original = copy.deepcopy(events)
        frame = audit_ui.authentication_display(events)
        self.assertEqual(frame.iloc[0]["Timestamp (UTC)"], "1970-01-01T00:00:00.125Z")
        self.assertEqual(events, original)
        history = pd.DataFrame([{"changed_at":"2026-12-10 12:29:01","integrity_scope":"PROTECTED_EVENT"}])
        display = terminology.display_frame(history)
        self.assertEqual(display.iloc[0]["Integrity Scope"], "PROTECTED_EVENT")
        self.assertEqual(display.iloc[0]["Changed at (UTC)"], history.iloc[0]["changed_at"])
        self.assertIn("integrity_scope", history.columns)
