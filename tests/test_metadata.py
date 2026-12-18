import json
from pathlib import Path
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Metadata(unittest.TestCase):
    def test_identity(self):
        server = json.loads((ROOT / "server.json").read_text())
        node = json.loads((ROOT / "npm/package.json").read_text())
        python = tomllib.loads((ROOT / "python/pyproject.toml").read_text())["project"]
        self.assertEqual(server["name"], node["mcpName"])
        self.assertIn("mcp-name: " + server["name"], (ROOT / "python/README.md").read_text())
        self.assertEqual({p["registryType"] for p in server["packages"]}, {"npm", "pypi"})
        versions = {pkg["registryType"]: pkg["version"] for pkg in server["packages"]}
        self.assertEqual(node["version"], versions["npm"])
        self.assertEqual(python["version"], versions["pypi"])
        for pkg in [node, python, *server["packages"]]:
            self.assertEqual(pkg.get("identifier", pkg.get("name")), server["name"].split("/")[1])
        for path in (ROOT / "examples").glob("*.json"):
            config = json.loads(path.read_text())
            entry = next(iter(config.values()))["fbetter-components"]
            if "url" in entry:
                self.assertEqual(entry["url"], server["remotes"][0]["url"])
            else:
                sep = "==" if entry["command"] == "uvx" else "@"
                self.assertEqual(entry["args"][-1], node["name"] + sep + versions["pypi" if sep == "==" else "npm"])
