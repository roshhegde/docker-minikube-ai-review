import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from scripts import ai_review as ar

SAMPLE_DIFF = """diff --git a/app/main.py b/app/main.py
index 1111111..2222222 100644
--- a/app/main.py
+++ b/app/main.py
@@ -1,2 +1,3 @@
+import os
 def healthz():
diff --git a/poetry.lock b/poetry.lock
index 3333333..4444444 100644
--- a/poetry.lock
+++ b/poetry.lock
@@ -1 +1 @@
-old
+new
diff --git a/logo.png b/logo.png
Binary files a/logo.png and b/logo.png differ
"""


def test_filter_keeps_code_and_skips_lock_and_binary_files():
    text, skipped, truncated = ar.filter_diff(SAMPLE_DIFF, max_bytes=100_000)
    assert truncated is False
    assert "app/main.py" in text
    assert "poetry.lock" not in text
    assert "logo.png" not in text
    assert skipped == ["poetry.lock", "logo.png"]


def test_filter_truncates_large_diffs():
    text, _, truncated = ar.filter_diff(SAMPLE_DIFF, max_bytes=120)
    assert truncated is True
    assert len(text.encode("utf-8")) <= 120


def test_file_path_from_chunk():
    assert ar.file_path_from_chunk("diff --git a/x/y.py b/x/y.py\n") == "x/y.py"


def test_comment_has_marker_and_notes():
    body = ar.build_comment(
        "- [low] a.py:1 - nit", "llama3.2:3b", ["poetry.lock"], truncated=True
    )
    assert body.startswith(ar.MARKER)
    assert "`poetry.lock`" in body
    assert "only its first part" in body
    assert "does not approve, block or merge" in body


class _FakeOllama(BaseHTTPRequestHandler):
    seen: dict = {}

    def do_POST(self):  # noqa: N802 - name required by http.server
        length = int(self.headers["Content-Length"])
        _FakeOllama.seen = json.loads(self.rfile.read(length))
        reply = json.dumps(
            {
                "response": "- [high] app/main.py:1 - example",
                "prompt_eval_count": 7,
                "eval_count": 3,
            }
        )
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(reply.encode())

    def log_message(self, *args):
        pass


def test_call_ollama_sends_diff_and_returns_review():
    server = HTTPServer(("127.0.0.1", 0), _FakeOllama)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}"
        review = ar.call_ollama(
            url, "llama3.2:3b", ar.build_prompt("+import os"), ar.SYSTEM_PROMPT
        )
    finally:
        server.shutdown()
        server.server_close()
    assert review == "- [high] app/main.py:1 - example"
    assert _FakeOllama.seen["model"] == "llama3.2:3b"
    assert _FakeOllama.seen["stream"] is False
    assert _FakeOllama.seen["options"]["num_ctx"] == 16384
    assert "+import os" in _FakeOllama.seen["prompt"]


def test_dry_run_without_code_changes(monkeypatch, capsys):
    monkeypatch.setattr(
        ar,
        "get_diff",
        lambda base: SAMPLE_DIFF.split("diff --git a/poetry.lock")[0] and "",
    )
    assert ar.main(["--dry-run"]) == 0
    out = capsys.readouterr().out
    assert ar.NO_CODE_MESSAGE in out
    assert out.startswith(ar.MARKER)
