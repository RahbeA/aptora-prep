"""scripts/rehearse_cutover.sh: a refused run must leave another run's server alone and exit fast."""
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

SCRIPT = Path(settings.BASE_DIR).parent / "scripts" / "rehearse_cutover.sh"

# Answers every GET with 200. Its command line carries the same text a real run's gunicorn has,
# so a `pkill -f "gunicorn config.wsgi --bind 0.0.0.0:PORT"` would match it.
FAKE_SERVER = """
import http.server, sys
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *a): pass
http.server.HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
"""


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class RefusedRunTests(SimpleTestCase):
    def test_refused_second_run_leaves_the_first_server_running_and_exits_fast(self):
        port = free_port()
        other = subprocess.Popen([sys.executable, "-c", FAKE_SERVER, str(port), "gunicorn", "config.wsgi",
                                  "--bind", f"0.0.0.0:{port}"])
        self.addCleanup(other.wait)
        self.addCleanup(other.kill)
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        work = tempfile.mkdtemp()
        t0 = time.monotonic()
        run = subprocess.run(["sh", str(SCRIPT), "/nonexistent.sqlite3", "postgres://x@127.0.0.1:1/none"],
                             env={"PATH": "/usr/bin:/bin", "PORT": str(port), "WORK": work, "PYTHON": sys.executable},
                             capture_output=True, text=True, timeout=60)
        elapsed = time.monotonic() - t0
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("already serving", run.stderr)
        self.assertIsNone(other.poll(), "the refused run killed the other run's server")
        self.assertLess(elapsed, 10, "the refused run waited for a server it never started")

    def test_refused_run_sharing_work_leaves_the_other_runs_pid_file(self):
        port = free_port()
        other = subprocess.Popen([sys.executable, "-c", FAKE_SERVER, str(port)])
        self.addCleanup(other.wait)
        self.addCleanup(other.kill)
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        work = Path(tempfile.mkdtemp())
        theirs = work / "server.pid"  # what another run using the same WORK left behind
        theirs.write_text(str(other.pid))
        run = subprocess.run(["sh", str(SCRIPT), "/nonexistent.sqlite3", "postgres://x@127.0.0.1:1/none"],
                             env={"PATH": "/usr/bin:/bin", "PORT": str(port), "WORK": str(work), "PYTHON": sys.executable},
                             capture_output=True, text=True, timeout=60)
        self.assertIn("already serving", run.stderr)
        self.assertTrue(theirs.exists(), "the refused run deleted another run's pid file")
        self.assertIsNone(other.poll())
