"""Run against a loopback MCP fixture. No production writes or external API keys."""
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = {
    "npm": [os.getenv("NPM_BIN", "node"), *([] if "NPM_BIN" in os.environ else ["npm/dist/index.js"])],
    "python": [os.environ["PY_BIN"]] if "PY_BIN" in os.environ else [sys.executable, "-m", "fbetter_components_mcp"],
}


if target := os.getenv("RELEASE_TEST_TARGET"):
    key = {"npm": "npm", "pypi": "python"}[target]
    COMMANDS = {key: COMMANDS[key]}


class Server(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.send_error(405)

    def do_POST(self):
        msg = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if "id" not in msg:
            self.send_response(202)
            self.end_headers()
            return
        method = msg["method"]
        results = {
            "initialize": {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}, "resources": {}},
                           "serverInfo": {"name": "fixture", "version": "1.0.0"}},
            "tools/list": {"tools": [{"name": "echo", "inputSchema": {"type": "object"}}]},
            "tools/call": {"content": [{"type": "text", "text": json.dumps(msg["params"], ensure_ascii=False)}]},
            "resources/list": {"resources": [{"name": "example", "uri": "test://example"}]},
            "resources/read": {"contents": [{"uri": "test://example", "blob": "YWJj"}]},
        }
        result = {"id": msg["id"], "jsonrpc": "2.0"}
        if method in results:
            result["result"] = results[method]
        else:
            result["error"] = {"code": -32601, "message": "Unknown method"}
        data = json.dumps(result)
        sse = method == "tools/call"
        body = (f"event: message\ndata: {data}\n\n" if sse else data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream" if sse else "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Bridge(unittest.TestCase):
    def exercise(self, cmd, fixture=None):
        env = dict(os.environ, FBETTER_MCP_URL="https://unused.invalid/mcp")
        if "PY_BIN" not in env:
            env["PYTHONPATH"] = str(ROOT / "python/src")
        if fixture:
            env["TEST_FIXTURE"] = fixture
            if cmd == COMMANDS.get("npm"):
                env["NODE_OPTIONS"] = "--import=" + (ROOT / "tests/fixture.mjs").as_uri()
            else:
                env["PYTHONPATH"] = os.pathsep.join(filter(None, [
                    str(ROOT / "tests/fixture"), env.get("PYTHONPATH")
                ]))
        with subprocess.Popen(cmd, cwd=ROOT, env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, text=True, encoding="utf-8") as proc:
            replies = queue.Queue()
            def reader():
                for line in proc.stdout:
                    replies.put(line)
                replies.put(None)
            threading.Thread(target=reader, daemon=True).start()

            def rpc(method, params, id=None):
                obj = dict(jsonrpc="2.0", method=method, params=params)
                if id is not None:
                    obj["id"] = id
                print(json.dumps(obj), file=proc.stdin, flush=True)
                if id is None:
                    return
                line = replies.get(timeout=25)
                self.assertIsNotNone(line, "connector exited early")
                msg = json.loads(line)
                self.assertEqual(msg["id"], id)
                return msg

            try:
                init = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                           "clientInfo": {"name": "bridge-test", "version": "1.0"}}, 1)
                self.assertIn("serverInfo", init["result"])
                rpc("notifications/initialized", {})
                names = [t["name"] for t in rpc("tools/list", {}, 2)["result"]["tools"]]
                resources = rpc("resources/list", {}, 3)["result"]["resources"]
                if not fixture:
                    print(cmd[0], names, len(resources))
                    self.assertTrue(names)
                    return
                self.assertEqual(names, ["echo"])
                params = {"name": "echo", "arguments": {"query": "电容"}}
                self.assertEqual(json.loads(rpc("tools/call", params, 4)["result"]["content"][0]["text"]), params)
                self.assertEqual(rpc("resources/read", {"uri": resources[0]["uri"]}, 5)["result"]["contents"][0]["blob"], "YWJj")
                self.assertEqual(rpc("missing", {}, 6)["error"]["code"], -32601)
            finally:
                proc.stdin.close()
                try:
                    self.assertEqual(proc.wait(timeout=6), 0)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    raise

    def test_bridges(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), Server) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                for key, cmd in COMMANDS.items():
                    with self.subTest(package=key):
                        self.exercise(cmd, f"http://127.0.0.1:{server.server_port}/mcp")
            finally:
                server.shutdown()

    @unittest.skipUnless(os.getenv("FBETTER_LIVE_TEST") == "1", "optional read-only live check")
    def test_live(self):
        for key, cmd in COMMANDS.items():
            with self.subTest(package=key):
                self.exercise(cmd)


if __name__ == "__main__":
    unittest.main()
