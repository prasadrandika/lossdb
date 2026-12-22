"""Known bugs that silently lose or change your data."""

import json
import re
from importlib import resources

__version__ = "0.1.0"


def bugs() -> list[dict]:
    return json.loads(resources.files(__name__).joinpath("bugs.json").read_text("utf-8"))


def normalize_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def normalize_version(version: str) -> str:
    return re.sub(r"(\.0)+$", "", version.strip().lower().removeprefix("v"))


def find(packages: dict[str, set[str]]) -> list[tuple[dict, str]]:
    """Return (bug, version) for each known bug in ``{package name: versions}``."""
    wanted = {
        normalize_name(name): {normalize_version(v): v for v in versions}
        for name, versions in packages.items()
    }
    found = []
    for bug in bugs():
        affected = {normalize_version(v) for v in bug["affected"]}
        for normal, version in sorted(wanted.get(normalize_name(bug["package"]), {}).items()):
            if normal in affected:
                found.append((bug, version))
    return found
