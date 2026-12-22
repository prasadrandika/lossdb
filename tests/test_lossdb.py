import json

import pytest

from lossdb import bugs, find, normalize_version
from lossdb.cli import main, read_file


def write(path, text):
    path.write_text(text)
    return path


def test_every_bug_is_complete():
    ids = [b["id"] for b in bugs()]
    assert len(ids) == len(set(ids)) >= 28
    for bug in bugs():
        assert bug["affected"] and bug["when"] and bug["advice"] and bug["source"].startswith("https://")
        assert bug["effect"] in {"lost", "changed", "moved", "undone"}
        assert bug["fixed_in"] not in bug["affected"]
        assert bug["fixed_in"] or bug["advice"] != "Upgrade."


@pytest.mark.parametrize("version,expected", [("4.2.1", True), ("4.2.2", False), ("4.4", False), ("99.0", False)])
def test_find_uses_exact_tested_versions(version, expected):
    ids = {b["id"] for b, _ in find({"SQLite_Utils": {version}})}
    assert ("LOSS-0002" in ids) is expected


def test_trailing_zero_versions_match():
    assert normalize_version("3.10.0") == normalize_version("3.10") != normalize_version("3.1")
    assert find({"tablib": {"3.10"}})


def test_requirements_file(tmp_path):
    path = write(tmp_path / "requirements.txt", "# c\nsqlite-utils[x] == 4.2.1 ; python_version > '3'\ntoml>=0.10\n-r other.txt\nPython_Dotenv==1.2.2 --hash=sha256:aa\ntomlkit==0.15.0 \\\n    --hash=sha256:bb\nicalendar==7.*\n")
    packages, unpinned = read_file(path)
    assert packages["sqlite-utils"] == {"4.2.1"}
    assert packages["tomlkit"] == {"0.15.0"}
    assert packages["python-dotenv"] == {"1.2.2"}
    assert unpinned == 2


@pytest.mark.parametrize("name,text", [
    ("uv.lock", '[[package]]\nname = "toml"\nversion = "0.10.2"\n[[package]]\nname = "me"\nsource = { editable = "." }\n'),
    ("poetry.lock", '[[package]]\nname = "toml"\nversion = "0.10.2"\n'),
    ("pylock.toml", 'lock-version = "1.0"\n[[packages]]\nname = "toml"\nversion = "0.10.2"\n'),
    ("Pipfile.lock", json.dumps({"default": {"toml": {"version": "==0.10.2"}, "x": {"git": "u"}}})),
])
def test_lock_files(tmp_path, name, text):
    assert read_file(write(tmp_path / name, text))[0] == {"toml": {"0.10.2"}}


def test_check_exit_codes(tmp_path, capsys):
    assert main(["check", str(tmp_path)]) == 2
    path = write(tmp_path / "requirements.txt", "toml==0.10.2\n")
    assert main(["check", str(tmp_path)]) == 1
    assert "LOSS-0024" in capsys.readouterr().out
    write(path, "requests==2.0\n")
    assert main(["check", str(tmp_path)]) == 0
    write(tmp_path / "uv.lock", "not toml [")
    assert main(["check", str(tmp_path)]) == 2


def test_json_and_skipped_folders(tmp_path, capsys):
    write(tmp_path / "requirements-dev.txt", "toml==0.10.2\n")
    (tmp_path / ".venv").mkdir()
    write(tmp_path / ".venv" / "requirements.txt", "tablib==3.10.0\n")
    assert main(["check", str(tmp_path), "--json"]) == 1
    assert {r["package"] for r in json.loads(capsys.readouterr().out)} == {"toml"}


def test_list(capsys):
    assert main(["list", "toml"]) == 0
    out = capsys.readouterr().out
    assert "LOSS-0024" in out and "tomlkit" not in out
