"""Real-browser verification of a disposable, loopback-only Streamlit instance.

Run explicitly: python tests/runtime_security.py
No production database, credentials, keys, screenshots, traces or raw responses.
"""
import base64
import csv
import io
from importlib.metadata import version
import platform
from http import client as http_client
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import traceback
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
HOST = "127.0.0.1"
MARKER = "GRC_RUNTIME_PRIVATE_SENTINEL"
HTML = '<img src="invalid-runtime-image" onerror="window.__grcRuntimeExecuted=1">'
TOTAL = 12


def failure_location(exc):
    """Report only the exception type and line in this test harness."""
    for frame in reversed(traceback.extract_tb(exc.__traceback__)):
        if (Path(frame.filename).resolve() == Path(__file__).resolve()
                and frame.name != "require"):
            return f"{type(exc).__name__}; runtime_security.py:{frame.lineno}"
    return type(exc).__name__


def require(condition):
    if not condition:
        raise AssertionError("Runtime assertion failed.")


def http_request(port, method, path, headers=None, body=None):
    conn = http_client.HTTPConnection(HOST, port, timeout=5)
    try:
        conn.request(method, path, body=body, headers=headers or {})
        response = conn.getresponse()
        # Do not read upgraded WebSocket frames or print response contents.
        data = b"" if response.status == 101 else response.read(2 * 1024 * 1024)
        return response.status, dict((k.lower(), v) for k, v in response.getheaders()), data
    finally:
        conn.close()


def offline(work, env, code):
    subprocess.run([sys.executable, "-c", code], cwd=work, env=env,
                   check=True, timeout=60, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)


def ready(proc, port):
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        require(proc.poll() is None)
        try:
            status, _, body = http_request(port, "GET", "/_stcore/health")
            if status == 200 and body.strip() == b"ok":
                return
        except (OSError, http_client.HTTPException):
            pass
        time.sleep(0.25)
    raise TimeoutError("Local server did not become ready.")


def login(page, role, password):
    from playwright.sync_api import expect

    page.get_by_label("Username", exact=True).fill("runtime-" + role)
    page.get_by_label("Password", exact=True).fill(password)
    page.get_by_role("button", name="Sign in", exact=True).click()
    expect(page.get_by_text("Executive Overview", exact=True)).to_be_visible()


def module(page, name):
    page.get_by_test_id("stSidebar").get_by_text(name, exact=True).click()


def signout(page):
    from playwright.sync_api import expect

    page.get_by_role("button", name="Sign out", exact=True).click()
    expect(page.get_by_role("button", name="Sign in", exact=True)).to_be_visible()
    expect(page.get_by_text("Executive Overview", exact=True)).to_have_count(0)


def valid_documents_csv(filename, data):
    """Require the original document schema and the authenticated synthetic row."""
    if filename != "documents.csv":
        return False
    try:
        reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
        if reader.fieldnames != ["id", "title", "version", "owner", "review_due", "status"]:
            return False
        return any(row["id"] == "D01" and row["title"] == HTML for row in reader)
    except (UnicodeError, csv.Error):
        return False


def login_diagnostics(page, sockets, proc, private):
    """Only fixed labels, counts and booleans; no DOM text, URLs or secrets."""
    print("BRS-A05 diagnostics: server_alive=" + str(proc.poll() is None)
          + " isms_exists=" + str((private / "isms.db").exists())
          + " websocket_opened=" + str(sockets["opened"])
          + " websocket_closed=" + str(sockets["closed"]), flush=True)
    try:
        for label, locator in (
            ("login_button", page.get_by_role("button", name="Sign in", exact=True)),
            ("username_input", page.get_by_label("Username", exact=True)),
            ("password_input", page.get_by_label("Password", exact=True)),
            ("local_signin_title", page.get_by_text("GRC Compliance Intelligence — Local Sign-in", exact=True)),
            ("provisioning_warning", page.get_by_text("Authentication not provisioned.", exact=False)),
            ("dashboard", page.get_by_text("Executive Overview", exact=True)),
            ("streamlit_exception", page.get_by_test_id("stException")),
        ):
            print("BRS-A05 " + label + "_count=" + str(locator.count()), flush=True)
    except Exception:
        print("BRS-A05 DOM diagnostics unavailable", flush=True)


def run(work):
    from playwright.sync_api import expect, sync_playwright

    expect.set_options(timeout=30000)
    print(f"Runtime environment: {platform.system()} Python {platform.python_version()} "
          f"Streamlit {version('streamlit')} Playwright {version('playwright')}", flush=True)

    # Copy only application source and declared config, never local data or .git.
    for source in ROOT.glob("*.py"):
        shutil.copy2(source, work / source.name)
    (work / ".streamlit").mkdir()
    shutil.copy2(ROOT / ".streamlit" / "config.toml", work / ".streamlit" / "config.toml")
    shutil.copytree(ROOT / "docs" / "demo", work / "docs" / "demo")
    for folder in (".git", "static"):
        (work / folder).mkdir()
        (work / folder / "runtime-marker.txt").write_text(MARKER, encoding="utf-8")
    private = work / "private"
    private.mkdir()
    home = work / "home"
    home.mkdir()
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("GRC_", "STREAMLIT_")) and k != "PYTHONPATH"}
    env.update(HOME=str(home), USERPROFILE=str(home),
               GRC_DB_PATH=str(private / "isms.db"),
               GRC_AUTH_DB_PATH=str(private / "auth.db"),
               GRC_AUDIT_KEY_PATH=str(private / "audit.key"),
               GRC_EVIDENCE_KEY_PATH=str(private / "evidence.key"))
    passwords = {role: secrets.token_urlsafe(24) for role in ("viewer", "analyst", "admin")}
    provision_env = dict(env, **{"RUNTIME_" + r.upper(): p for r, p in passwords.items()})
    offline(work, provision_env, """
import os
from security import AuthStore
store = AuthStore()
store.provision()
for role in ("viewer", "analyst", "admin"):
    store.add_user("runtime-" + role, role, os.environ["RUNTIME_" + role.upper()])
""")
    # Allocate an ephemeral port. The server must subsequently pass readiness.
    with socket.socket() as sock:
        sock.bind((HOST, 0))
        port = sock.getsockname()[1]
    base = f"http://{HOST}:{port}"
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py",
         "--server.headless=true", f"--server.port={port}"],
        cwd=work, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    passed = []
    current = "STARTUP"

    def mark():
        passed.append(current)
        print(current + " PASS", flush=True)

    try:
        ready(proc, port)
        current = "BRS-A01"
        status, headers, _ = http_request(port, "GET", "/")
        require(status == 200 and "text/html" in headers.get("content-type", "").lower())
        require("charset=" in headers.get("content-type", "").lower())
        mark()

        current = "BRS-A02"
        for path in ("/.git/runtime-marker.txt", "/app/static/runtime-marker.txt",
                     "/static/runtime-marker.txt", "/private/auth.db", "/app.py"):
            status, _, body = http_request(port, "GET", path)
            require(status < 500 and MARKER.encode() not in body
                    and b"SQLite format 3" not in body
                    and b"from secure_store import Gateway" not in body)
        mark()

        current = "BRS-A03"
        status, _, _ = http_request(port, "GET", "/_stcore/stream", {
            "Origin": "http://untrusted.invalid",
            "Connection": "Upgrade", "Upgrade": "websocket",
            "Sec-WebSocket-Version": "13",
            "Sec-WebSocket-Key": base64.b64encode(secrets.token_bytes(16)).decode("ascii"),
            "Sec-WebSocket-Protocol": "streamlit"})
        require(status == 403)
        mark()

        current = "BRS-A04"
        status, _, _ = http_request(port, "PUT", "/_stcore/upload_file/runtime-invalid/runtime-invalid",
                            {"Content-Type": "application/octet-stream",
                             "Origin": "http://untrusted.invalid"}, b"synthetic")
        require(status == 403)
        mark()

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            print("Chromium version: " + browser.version, flush=True)
            try:
                viewer = browser.new_context()
                analyst = browser.new_context()
                admin = browser.new_context()
                page = viewer.new_page()
                current = "BRS-A05"
                sockets = {"opened": 0, "closed": 0}

                def websocket_opened(ws):
                    sockets["opened"] += 1

                    def websocket_closed(_ws):
                        sockets["closed"] += 1

                    ws.on("close", websocket_closed)

                page.on("websocket", websocket_opened)
                try:
                    page.goto(base)
                    expect(page.get_by_role("button", name="Sign in", exact=True)).to_be_visible()
                    expect(page.get_by_label("Password", exact=True)).to_have_attribute("type", "password")
                    expect(page.get_by_text("Executive Overview", exact=True)).to_have_count(0)
                    require(not (private / "isms.db").exists())
                except Exception:
                    login_diagnostics(page, sockets, proc, private)
                    raise
                mark()

                current = "BRS-A06"
                page.get_by_label("Username", exact=True).fill("runtime-viewer")
                page.get_by_label("Password", exact=True).fill(secrets.token_urlsafe(24))
                page.get_by_role("button", name="Sign in", exact=True).click()
                expect(page.get_by_text("Sign-in denied or rate limit reached.", exact=False)).to_be_visible()
                expect(page.get_by_text("Executive Overview", exact=True)).to_have_count(0)
                require(not (private / "isms.db").exists())
                login(page, "viewer", passwords["viewer"])
                require(not urlsplit(page.url).query)
                mark()

                current = "BRS-A07"
                sidebar = page.get_by_test_id("stSidebar")
                for name in ("Secure Evidence Management", "GRC Assistant", "Audit Trail & Exports"):
                    expect(sidebar.get_by_text(name, exact=True)).to_have_count(0)
                module(page, "Documents & Policies")
                expect(page.get_by_text("Read-only access.", exact=True)).to_be_visible()
                for name in ("Save record", "Export CSV"):
                    expect(page.get_by_text(name, exact=True)).to_have_count(0)
                mark()

                current = "BRS-A08"
                signout(page)
                page.reload()
                expect(page.get_by_role("button", name="Sign in", exact=True)).to_be_visible()
                expect(page.get_by_text("Executive Overview", exact=True)).to_have_count(0)
                mark()

                # Seed only the disposable ISMS with an inert HTML test string.
                # Enrollment and the change are authenticated using a disposable key.
                offline(work, dict(env, RUNTIME_HTML=HTML), """
import os
import core
import audit_trail
core.init(core.DB)
audit_trail.initialize(core.DB)
row = core.read("documents", core.DB).iloc[0].to_dict()
row["title"] = os.environ["RUNTIME_HTML"]
core.save("documents", row, core.DB, actor="runtime-admin", audit_required=True)
""")
                ap = analyst.new_page()
                current = "BRS-A09"
                ap.goto(base)
                login(ap, "analyst", passwords["analyst"])
                expect(ap.get_by_test_id("stSidebar").get_by_text("Audit Trail & Exports", exact=True)).to_have_count(0)
                module(ap, "Documents & Policies")
                expect(ap.get_by_role("button", name="Save record", exact=True)).to_be_visible()
                expect(ap.get_by_text("Export CSV", exact=True)).to_have_count(0)
                mark()

                current = "BRS-A10"
                record = ap.get_by_test_id("stSelectbox").filter(
                    has=ap.get_by_text("Record", exact=True))
                expect(record).to_have_count(1)
                record.locator("input").click()
                ap.get_by_role("option", name="D01", exact=True).click()
                # The New form and selected-record form can briefly coexist
                # during a Streamlit rerun. Bind to the existing-record form,
                # identified by its disabled ID input, not the stale New form.
                forms = ap.get_by_test_id("stForm")
                selected_form = forms.filter(has=ap.locator("input:disabled").and_(
                    ap.get_by_label("ID", exact=True)))
                try:
                    expect(selected_form).to_have_count(1, timeout=30000)
                    expect(selected_form.get_by_label("ID", exact=True)).to_have_value("D01", timeout=30000)
                    expect(selected_form.get_by_label("Title", exact=True)).to_have_value(HTML, timeout=30000)
                    require(ap.evaluate("() => window.__grcRuntimeExecuted !== 1"))
                    expect(ap.locator('img[src="invalid-runtime-image"]')).to_have_count(0)
                except Exception:
                    # Only counts and booleans; never print field contents.
                    try:
                        print("BRS-A10 diagnostics: forms=" + str(forms.count())
                              + " selected_forms=" + str(selected_form.count())
                              + " title_inputs=" + str(ap.get_by_label("Title", exact=True).count())
                              + " matching_images=" + str(ap.locator('img[src="invalid-runtime-image"]').count())
                              + " script_marker=" + str(ap.evaluate("() => window.__grcRuntimeExecuted === 1")),
                              flush=True)
                    except Exception:
                        print("BRS-A10 DOM diagnostics unavailable", flush=True)
                    raise
                mark()

                current = "BRS-A11"
                offline(work, env, 'from security import AuthStore; AuthStore().disable_user("runtime-analyst")')
                # Force a new server execution, not just a visual client-side change.
                module(ap, "Dashboard")
                expect(ap.get_by_role("button", name="Sign in", exact=True)).to_be_visible()
                expect(ap.get_by_text("Executive Overview", exact=True)).to_have_count(0)
                mark()

                current = "BRS-A12"
                # Provision and seed a synthetic attachment in the isolated vault.
                offline(work, dict(env, RUNTIME_PASSWORD=passwords["admin"]), """
import os
import core
import evidence_vault
from security import AuthStore
from secure_store import Gateway
store = AuthStore()
token = store.login("runtime-admin", os.environ["RUNTIME_PASSWORD"])
try:
    evidence_vault.provision_key(evidence_vault.key_path())
    evidence_vault.EvidenceVault(Gateway(store, token, core.DB)).upload(
        "E02", "runtime.txt", b"synthetic runtime evidence", synthetic=True)
finally:
    store.logout(token)
""")
                dp = admin.new_page()
                dp.goto(base)
                login(dp, "admin", passwords["admin"])
                module(dp, "Audit Trail & Exports")
                dp.get_by_role("button", name="Verify ISMS audit trail", exact=True).click()
                expect(dp.get_by_text("Audit trail verified:", exact=False)).to_be_visible()
                expect(dp.get_by_text("Authenticated local CLI exports only.", exact=False)).to_be_visible()
                expect(dp.get_by_test_id("stDownloadButton")).to_have_count(0)
                # Visit the other protected export surfaces, including AI session JSON.
                for name, ready_text in (
                    ("Documents & Policies", "Create or Update Record"),
                    ("ISO Coverage", "ISO 27001 Coverage — Catalog & Detailed Checklist"),
                    ("Intelligence & Alerts", "AI Prompt Preparation"),
                    ("GRC Assistant", "GRC Assistant — Evidence Analysis"),
                ):
                    module(dp, name)
                    expect(dp.get_by_text(ready_text, exact=True)).to_be_visible()
                    expect(dp.get_by_test_id("stDownloadButton")).to_have_count(0)
                dp.get_by_role("button", name="Analyze evidence", exact=True).click()
                expect(dp.get_by_text("Copy analysis JSON from this authenticated session", exact=False)).to_be_visible()
                expect(dp.get_by_test_id("stDownloadButton")).to_have_count(0)
                with browser.new_context() as anonymous:
                    anon = anonymous.new_page()
                    anon.goto(base)
                    expect(anon.get_by_role("button", name="Sign in", exact=True)).to_be_visible()
                    expect(anon.get_by_text("Copy analysis JSON from this authenticated session", exact=False)).to_have_count(0)
                module(dp, "Secure Evidence Management")
                expect(dp.get_by_text("Export verified original bytes using the authenticated local CLI: attachment.", exact=True)).to_be_visible()
                expect(dp.get_by_test_id("stDownloadButton")).to_have_count(0)
                signout(dp)
                expect(dp.get_by_test_id("stDownloadButton")).to_have_count(0)
                expect(dp.get_by_text("Copy analysis JSON from this authenticated session", exact=False)).to_have_count(0)
                # No media URL exists to replay. Do not claim HTTP denial.
                print("BRS-D01/D02: NOT_APPLICABLE_NO_PROTECTED_MEDIA (sampled UI; see static regression)", flush=True)
                # Stop the disposable server before CLI login.
                proc.terminate()
                proc.wait(timeout=10)
                with tempfile.TemporaryDirectory(prefix="grc-runtime-export-") as output:
                    offline(work, dict(env, RUNTIME_PASSWORD=passwords["admin"], RUNTIME_OUTPUT=output), """
import os
from unittest.mock import patch
import manage_exports
import core
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
with core.connect(core.DB) as db:
    attachment = db.execute("SELECT attachment_id FROM evidence_attachments").fetchone()[0]
args = ["--username", "runtime-admin", "--out-dir", os.environ["RUNTIME_OUTPUT"]]
with patch("getpass.getpass", return_value=os.environ["RUNTIME_PASSWORD"]):
    manage_exports.main(["documents", *args])
    manage_exports.main(["review", *args])
    manage_exports.main(["attachment", *args, "--attachment-id", attachment])
root = Path(os.environ["RUNTIME_OUTPUT"])
with ZipFile(next(root.glob("grc-review-*.zip"))) as z:
    manifest = json.loads(z.read("manifest.json"))
    if not all(hashlib.sha256(z.read(name)).hexdigest() == digest for name, digest in manifest["files"].items()):
        raise AssertionError("Manifest mismatch")
""")
                    exported = Path(output) / "documents.csv"
                    require(valid_documents_csv(exported.name, exported.read_bytes()))
                    require((Path(output) / "runtime.txt").read_bytes() == b"synthetic runtime evidence")
                mark()
            finally:
                browser.close()
    except Exception as exc:
        # Avoid Playwright call logs, raw responses and credential-bearing traces.
        print(current + " FAIL (" + failure_location(exc) + ")", flush=True)
        print(f"Blocking runtime checks: {len(passed)}/{TOTAL} PASS; remaining not executed.", flush=True)
        return 1
    finally:
        if proc.poll() is None:
            proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=10)
    print(f"Blocking runtime checks: {len(passed)}/{TOTAL} PASS", flush=True)
    print("Runtime samples and CLI positive control are not ASVS compliance.", flush=True)
    return 0 if len(passed) == TOTAL else 1


if __name__ == "__main__":
    # All paths are generated by TemporaryDirectory; no user-supplied target.
    with tempfile.TemporaryDirectory(prefix="grc-browser-runtime-") as directory:
        try:
            result = run(Path(directory))
        except Exception as exc:
            print("Runtime setup/cleanup failed (" + failure_location(exc) + ")", flush=True)
            result = 1
    sys.exit(result)
