"""Command line: lossdb check, lossdb list, lossdb show."""

import argparse
import json
import re
import sys
import tomllib
from importlib import metadata
from pathlib import Path

from lossdb import __version__, bugs, find, normalize_name

LOCK_FILES = ("uv.lock", "poetry.lock", "pdm.lock", "pylock.toml", "Pipfile.lock")
SKIP_DIRS = {"node_modules", "site-packages", "venv", "env", "__pycache__"}
PIN = re.compile(r"^\s*([A-Za-z0-9][\w.-]*)\s*(?:\[[^\]]*\])?\s*={2,3}\s*([^\s;#,*\\]+)\s*(?:(?:[;#\\]|--).*)?$")
NAME = re.compile(r"^\s*[A-Za-z0-9][\w.-]*")


def read_file(path: Path) -> tuple[dict[str, set[str]], int]:
    """Return pinned packages, and how many requirements had no exact version."""
    found: dict[str, set[str]] = {}
    unpinned = 0

    def add(name: str, version: str) -> None:
        found.setdefault(normalize_name(name), set()).add(version)

    text = path.read_text("utf-8-sig")
    if path.name == "Pipfile.lock":
        for section in ("default", "develop"):
            for name, info in json.loads(text).get(section, {}).items():
                if str(info.get("version", "")).startswith("=="):
                    add(name, info["version"][2:])
    elif path.suffix in (".lock", ".toml"):
        data = tomllib.loads(text)
        for package in data.get("package") or data.get("packages") or []:
            if "version" in package:
                add(package["name"], package["version"])
    else:
        for line in text.splitlines():
            if match := PIN.match(line):
                add(*match.groups())
            elif NAME.match(line):
                unpinned += 1
    return found, unpinned


def find_files(folder: Path) -> list[Path]:
    files = []
    for path in sorted(folder.rglob("*")):
        parents = path.relative_to(folder).parts[:-1]
        if any(p in SKIP_DIRS or p.startswith(".") for p in parents):
            continue
        if path.is_file() and (
            path.name in LOCK_FILES or re.fullmatch(r".*requirements.*\.txt", path.name)
        ):
            files.append(path)
    return files


def check(args: argparse.Namespace) -> int:
    sources: list[tuple[str, dict[str, set[str]], int]] = []
    if args.installed:
        installed = {d.metadata["Name"]: {d.version} for d in metadata.distributions() if d.metadata["Name"]}
        sources.append(("installed packages", installed, 0))
    else:
        path = Path(args.path)
        if not path.exists():
            print(f"lossdb: {path} does not exist", file=sys.stderr)
            return 2
        for file in [path] if path.is_file() else find_files(path):
            try:
                sources.append((str(file), *read_file(file)))
            except (ValueError, KeyError, AttributeError, TypeError) as ex:
                print(f"lossdb: could not read {file}: {ex}", file=sys.stderr)
                return 2
        if not sources:
            print(f"lossdb: no requirements or lock file in {path}. Try: lossdb check --installed", file=sys.stderr)
            return 2

    results = [
        {"file": name, "version": version, **{k: v for k, v in bug.items() if k != "affected"}}
        for name, packages, _ in sources
        for bug, version in find(packages)
    ]
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 1 if results else 0

    for name, packages, unpinned in sources:
        print(f"{name}: {len(packages)} packages checked" + (f", {unpinned} skipped (no exact version)" if unpinned else ""))
    for item in results:
        fix = f"Fixed in {item['fixed_in']}." if item["fixed_in"] else f"Not fixed in {item['newest_tested']}, the newest version tested."
        print(f"\n{item['id']}  {item['package']} {item['version']}  ({item['file']})")
        print(f"  {item['title']}")
        print(f"  When: {item['when']}")
        print(f"  Do:   {item['advice']} {fix}")
        print(f"  See:  {item['source']}")
    count = len(results)
    print(f"\n{count} known data bug{'' if count == 1 else 's'} found." if count else "\nNo known data bugs found.")
    return 1 if results else 0


def list_bugs(args: argparse.Namespace) -> int:
    for bug in bugs():
        if not args.package or normalize_name(args.package) == normalize_name(bug["package"]):
            print(f"{bug['id']}  {bug['package']:<14} {'fixed in ' + bug['fixed_in'] if bug['fixed_in'] else 'not fixed':<17} {bug['title']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="lossdb", description="Find known bugs in your Python packages that silently lose or change data.")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("check", help="check a project folder, a requirements file or a lock file")
    command.add_argument("path", nargs="?", default=".")
    command.add_argument("--installed", action="store_true", help="check the packages installed next to lossdb")
    command.add_argument("--json", action="store_true", help="print JSON")
    command.set_defaults(run=check)
    command = commands.add_parser("list", help="list every known bug")
    command.add_argument("package", nargs="?")
    command.set_defaults(run=list_bugs)
    args = parser.parse_args(argv)
    return args.run(args)
