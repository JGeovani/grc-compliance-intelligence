"""Test harness regressions; no Playwright install or application data needed."""
import unittest
from unittest.mock import Mock, patch

import runtime_security as runtime


class RuntimeHarnessTests(unittest.TestCase):
    def test_http_request_uses_stdlib_client_and_closes_connection(self):
        with patch.object(runtime.http_client, "HTTPConnection") as factory:
            conn = factory.return_value
            response = conn.getresponse.return_value
            response.status = 200
            response.getheaders.return_value = [("Content-Type", "text/plain")]
            response.read.return_value = b"ok"
            result = runtime.http_request(12345, "GET", "/_stcore/health")
            self.assertEqual(result, (200, {"content-type": "text/plain"}, b"ok"))
            factory.assert_called_once_with("127.0.0.1", 12345, timeout=5)
            conn.request.assert_called_once_with("GET", "/_stcore/health", body=None, headers={})
            conn.close.assert_called_once()

    def test_http_request_closes_connection_on_error(self):
        with patch.object(runtime.http_client, "HTTPConnection") as factory:
            conn = factory.return_value
            conn.getresponse.side_effect = runtime.http_client.HTTPException("synthetic")
            with self.assertRaises(runtime.http_client.HTTPException):
                runtime.http_request(12345, "GET", "/_stcore/health")
            conn.close.assert_called_once()

    def test_readiness_retries_protocol_error(self):
        proc = Mock()
        proc.poll.return_value = None
        with patch.object(runtime, "http_request", side_effect=[
            runtime.http_client.HTTPException("synthetic"),
            (200, {}, b"ok"),
        ]) as request, patch.object(runtime.time, "sleep"):
            runtime.ready(proc, 12345)
            self.assertEqual(request.call_count, 2)

    def test_document_export_validates_schema_and_synthetic_row(self):
        import csv
        import io
        out = io.StringIO(newline="")
        writer = csv.writer(out)
        writer.writerow(["id", "title", "version", "owner", "review_due", "status"])
        writer.writerow(["D01", runtime.HTML, "1.0", "GRC", "2027-01-01", "Aprovado"])
        data = out.getvalue().encode("utf-8-sig")
        self.assertTrue(runtime.valid_documents_csv("documents.csv", data))
        self.assertFalse(runtime.valid_documents_csv("history.csv", data))
        self.assertFalse(runtime.valid_documents_csv("documents.csv", b"id,title\nD01,wrong"))
        self.assertFalse(runtime.valid_documents_csv("documents.csv", b"\xff"))

    def test_upgrade_does_not_read_frames(self):
        with patch.object(runtime.http_client, "HTTPConnection") as factory:
            conn = factory.return_value
            response = conn.getresponse.return_value
            response.status = 101
            response.getheaders.return_value = []
            self.assertEqual(runtime.http_request(12345, "GET", "/_stcore/stream"), (101, {}, b""))
            response.read.assert_not_called()
            conn.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
