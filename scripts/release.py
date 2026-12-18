"""Local, interactive releases. Neither Git nor MCP Registry is a release target."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import tomllib
from urllib.error import HTTPError
from urllib.request import urlopen
import zipfile

ROOT = Path(__file__).resolve().parents[1]
NAME = "fbetter-components-mcp"
NPM = "https://registry.npmjs.org/"
PYPI = "https://pypi.org/"
PY = sys.executable
VERSION = r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)"


def run(*cmd, cwd=ROOT, env=None):
    subprocess.run(cmd, cwd=cwd, check=True, env=env)


def read_json(path):
    return json.loads(path.read_text())


def registry(kind):
    url = NPM + NAME if kind == "npm" else PYPI + "pypi/" + NAME + "/json"
    try:
        with urlopen(url, timeout=20) as response:
            data = json.load(response)
    except HTTPError as error:
        if error.code == 404:
            return None, {}
        raise
    if kind == "npm":
        return data["dist-tags"].get("latest"), data["versions"]
    return data["info"]["version"], data["releases"]


def numbers(value):
    if not re.fullmatch(VERSION, value):
        raise ValueError("请使用三段式正式版本号，例如 1.2.3")
    return tuple(map(int, value.split(".")))


def select_version(local, latest):
    major, minor, patch = max(numbers(local), numbers(latest) if latest and re.fullmatch(VERSION, latest) else (0, 0, 0))
    choices = [f"{major}.{minor}.{patch+1}", f"{major}.{minor+1}.0", f"{major+1}.0.0"]
    print(f"1 Patch {choices[0]}   2 Minor {choices[1]}   3 Major {choices[2]}")
    answer = input("4 自定义   5 当前版本   0 取消\n请选择：").strip()
    if answer == "4":
        return input("版本号：").strip()
    if answer == "5":
        return local
    if answer in ("1", "2", "3"):
        return choices[int(answer)-1]
    sys.exit("已取消" if answer != "0" else 0)


def versions(root, kind, version):
    def write(path, obj):
        (root / path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")

    meta = read_json(root / "server.json")
    entry, = [p for p in meta["packages"] if p["registryType"] == kind]
    entry["version"] = version
    write("server.json", meta)
    if kind == "npm":
        for path in ["npm/package.json", "npm/package-lock.json"]:
            obj = read_json(root / path)
            obj["version"] = version
            if "packages" in obj:
                obj["packages"][""]["version"] = version
            write(path, obj)
    else:
        path = root / "python/pyproject.toml"
        text, count = re.subn(r'(?m)^version = "[^"]+"$', f'version = "{version}"', path.read_text())
        if count != 1 or tomllib.loads(text)["project"]["version"] != version:
            raise ValueError("无法更新 pyproject.toml")
        path.write_text(text)
    prefix = NAME + ("@" if kind == "npm" else "==")
    for path in [*root.rglob("*.md"), *(root / "examples").glob("*.json")]:
        path.write_text(re.sub(re.escape(prefix) + VERSION, prefix + version, path.read_text()))


def prepare(root, kind, version):
    # Disposable staging tree. No credentials, virtual environments or old artifacts.
    files = ["server.json", "README.md", "README.zh-CN.md", "INSTALL.md", "INSTALL.zh-CN.md",
             "npm/package.json", "npm/package-lock.json", "npm/README.md",
             "python/pyproject.toml", "python/README.md"]
    for pattern in ["examples/*.json", "tests/*.py", "tests/fixture.mjs", "tests/fixture/*.py"]:
        files.extend(str(p.relative_to(ROOT)) for p in ROOT.glob(pattern))
    original = {}
    for name in files:
        original[name] = (ROOT / name).read_bytes()
        (root / name).parent.mkdir(exist_ok=True, parents=True)
        (root / name).write_bytes(original[name])
    folder = "npm" if kind == "npm" else "python"
    for name in ["LICENSE"] + (["tsconfig.json"] if kind == "npm" else []):
        shutil.copy(ROOT / folder / name, root / folder / name)
    shutil.copytree(ROOT / folder / "src", root / folder / "src",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    versions(root, kind, version)
    run(PY, "-m", "unittest", "discover", "-s", "tests", "-p", "test_metadata.py", cwd=root)
    return {p: old for p, old in original.items() if old != (root / p).read_bytes()}


def check_files(files):
    for path in files:
        if path.suffix == ".whl":
            with zipfile.ZipFile(path) as archive:
                items = [(p, archive.read(p)) for p in archive.namelist()]
            allowed = r"fbetter_components_mcp/(?:__init__|__main__)\.py|fbetter_components_mcp-[^/]+\.dist-info/(?:METADATA|WHEEL|RECORD|entry_points.txt|licenses/LICENSE)"
        else:
            with tarfile.open(path) as archive:
                items = [(p.name, archive.extractfile(p).read() if p.isfile() else b"")
                         for p in archive if not p.isdir()]
            allowed = (r"package/(?:dist/index.js|README.md|LICENSE|package.json)" if path.suffix == ".tgz"
                       else r"fbetter_components_mcp-[^/]+/(?:src/fbetter_components_mcp/__(?:init|main)__\.py|\.gitignore|LICENSE|README.md|pyproject.toml|PKG-INFO)")
        for name, data in items:
            if not re.fullmatch(allowed, name) or re.search(rb"-----BEGIN [A-Z ]*PRIVATE KEY|(?:npm_|pypi-|ghp_)[\w-]{24,}|/Users/|FBETTER_MCP_URL", data):
                raise ValueError(f"发现非预期文件或敏感内容：{name}")
        print(path.name, len(items), "files", hashlib.sha256(path.read_bytes()).hexdigest())


def build(root, kind, version):
    if kind == "npm":
        project = root / "npm"
        run("npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--registry", NPM, cwd=project)
        run("npm", "pack", cwd=project)
        files = [project / f"{NAME}-{version}.tgz"]
        check_files(files)
        run("npm", "publish", files[0], "--access", "public", "--registry", NPM, "--dry-run", cwd=project)
    else:
        project = root / "python"
        if subprocess.call([PY, "-m", "pip", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL):
            run(PY, "-m", "ensurepip")
        run(PY, "-m", "pip", "install", "--quiet", "build>=1.2", "twine>=7", "hatchling>=1.27")
        run(PY, "-m", "build", "--no-isolation", cwd=project)
        files = sorted((project / "dist").iterdir())
        if len(files) != 2 or not files[0].name.endswith(".whl") or not files[1].name.endswith(".tar.gz"):
            raise ValueError("缺少 wheel 或源码包")
        check_files(files)
        run(PY, "-m", "twine", "check", "--strict", *files)
    return files


def install_test(root, kind, package, target):
    env = dict(os.environ, RELEASE_TEST_TARGET=kind, FBETTER_LIVE_TEST="0")
    if kind == "npm":
        run("npm", "install", "--prefix", target, "--registry", NPM, "--no-fund",
            "--no-audit", "--ignore-scripts", package, cwd=root)
        env["NPM_BIN"] = str(target / "node_modules/.bin" / NAME)
    else:
        run(PY, "-m", "venv", target)
        run(target / "bin/python", "-m", "pip", "install", "--quiet", "--index-url",
            PYPI + "simple/", package, cwd=root)
        env["PY_BIN"] = str(target / "bin" / NAME)
    run(PY, "-m", "unittest", "discover", "-s", "tests", "-p", "test_bridge.py", cwd=root, env=env)


def verify(kind, version, files):
    for delay in (0, 3, 6, 12, 24):
        time.sleep(delay)
        latest, releases = registry(kind)
        if version not in releases:
            continue
        if kind == "npm":
            if latest != version:
                continue
            if releases[version]["dist"]["shasum"] == hashlib.sha1(files[0].read_bytes()).hexdigest():
                return
        else:
            hashes = {p["filename"]: p["digests"]["sha256"] for p in releases[version]}
            if all(hashes.get(p.name) == hashlib.sha256(p.read_bytes()).hexdigest() for p in files):
                return
    raise RuntimeError("上传后未能确认线上文件校验值，请检查平台状态，切勿直接重发。")


def main():
    parser = argparse.ArgumentParser(description="Fbetter 独立发包工具")
    parser.add_argument("kind", choices=["npm", "pypi"], help=argparse.SUPPRESS)
    parser.add_argument("version", nargs="?")
    parser.add_argument("--dry-run", action="store_true", help="预演，不上传或改写项目版本")
    args = parser.parse_args()
    kind = args.kind
    if kind == "npm":
        run("node", "-e", "if(parseInt(process.versions.node)<20)throw Error('Node.js >=20 required')")
        run("npm", "--version")
        local = read_json(ROOT / "npm/package.json")["version"]
    else:
        local = tomllib.loads((ROOT / "python/pyproject.toml").read_text())["project"]["version"]
    latest, releases = registry(kind)
    print(f"{kind} · {NAME}   本地 {local}   线上 {latest or '暂无'}", flush=True)
    version = args.version or (local if args.dry_run else select_version(local, latest))
    numbers(version)
    if not args.dry_run:
        if version in releases:
            sys.exit("该版本已存在，已停止。")
        if latest and re.fullmatch(VERSION, latest) and numbers(version) <= numbers(latest):
            sys.exit("请使用高于线上最新版本的版本号。")
        if kind == "npm":
            if subprocess.call(["npm", "whoami", "--registry", NPM]):
                sys.exit("请先执行 npm login --registry=https://registry.npmjs.org/")
    with tempfile.TemporaryDirectory(prefix="fbetter-release-") as temp:
        root = Path(temp)
        changed = prepare(root, kind, version)
        files = build(root, kind, version)
        install_test(root, kind, files[0], root / "local")
        if args.dry_run:
            print(f"{kind} {version} 预演通过，未上传。")
            return
        confirm = f"{kind} {version}"
        if not sys.stdin.isatty() or input(f"确认公开发布 {NAME}？输入 {confirm} 继续：").strip() != confirm:
            print("已取消，未上传。")
            return
        if any((ROOT / p).read_bytes() != old for p, old in changed.items()):
            sys.exit("本地文件在预演期间有变更，已停止。")
        if version in registry(kind)[1]:
            sys.exit("版本已存在。")
        # Keep the exact artifacts for recovery even if an upload is interrupted.
        output = ROOT / ("npm" if kind == "npm" else "python/dist")
        output.mkdir(exist_ok=True, parents=True)
        for f in files:
            shutil.copy2(f, output / f.name)
        if kind == "npm":
            run("npm", "publish", files[0], "--access", "public", "--registry", NPM, cwd=root / "npm")
            spec = NAME + "@" + version
        else:
            run(PY, "-m", "twine", "upload", "--repository-url", "https://upload.pypi.org/legacy/",
                "--username", "__token__", *files)
            spec = NAME + "==" + version
        print("上传命令已完成，正在核对线上发行包。", flush=True)
        verify(kind, version, files)
        for p, old in changed.items():
            if (ROOT / p).read_bytes() != old:
                sys.exit(f"已发布，但 {p} 已被并行编辑，请手动核对本地版本。")
            (ROOT / p).write_bytes((root / p).read_bytes())
        print("已核对线上文件并同步本地版本，正在测试线上安装。", flush=True)
        install_test(root, kind, spec, root / "online")
        print(f"{spec} 已发布并通过安装测试。")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        sys.exit("操作中断。若上传已经开始，请先核对线上状态。")
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(f"发布流程停止：{error}")
