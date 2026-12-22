"""Run a few bugs on real releases and save what goes in and what comes out.

The page shows this output. Each demo prints two JSON lists of text lines:
the data that should be there, and the data that is there afterwards.
"""
import json, subprocess, sys
from pathlib import Path

from verify import install

HERE = Path(__file__).parent
FLAT = """
def flat(value, key=""):
    if isinstance(value, dict):
        return [line for k, v in value.items() for line in flat(v, f"{key}.{k}" if key else k)]
    return [f"{key} = {value!r}"]
"""
ROWS = """
def rows():
    cursor = db.conn.execute("select * from t order by id")
    names = [d[0] for d in cursor.description]
    return [f"row {r[0]}   {n} = {'NULL' if v is None else repr(v)}" for r in cursor for n, v in list(zip(names, r))[1:]]
"""
# bug, version, tab, code shown on the page, setup, call, expression for expected, expression for actual
DEMOS = [
 ("LOSS-0002", "4.2.1", "Database rows",
  'table.upsert_all([\n  {"id": 1, "email": "new@x.com"},\n  {"id": 2, "phone": "555-0199"},\n], pk="id")',
  'import sqlite_utils\ndb = sqlite_utils.Database(memory=True)\ndb["t"].insert_all([{"id": 1, "email": "old@x.com", "phone": "555-0101"}, {"id": 2, "email": "bo@x.com", "phone": "555-0102"}], pk="id")' + ROWS,
  'db["t"].upsert_all([{"id": 1, "email": "new@x.com"}, {"id": 2, "phone": "555-0199"}], pk="id")',
  '["row 1   email = \'new@x.com\'", "row 1   phone = \'555-0101\'", "row 2   email = \'bo@x.com\'", "row 2   phone = \'555-0199\'"]', "rows()"),
 ("LOSS-0001", "4.4", "Database column",
  'table.transform(\n  rename={"note": "comment"}\n)',
  'import sqlite_utils\ndb = sqlite_utils.Database(memory=True)\ndb.conn.execute("create table t (id integer primary key, price int, qty int, total int as (price * qty) stored, note text)")\ndb.conn.execute("insert into t (id, price, qty, note) values (1, 5, 3, \'gift\')")' + ROWS + 'before = [l.replace("note", "comment") for l in rows()]',
  'db["t"].transform(rename={"note": "comment"})', "before", "rows()"),
 ("LOSS-0011", "0.15.3", "Config file",
  'doc["log"]["file"] = {"size": 10}',
  'import json, tomllib, tomlkit' + FLAT + "doc = tomlkit.parse('log.level = \"info\"\\nport = 8080\\ndebug = false\\n')",
  'doc["log"]["file"] = {"size": 10}', "flat(json.loads(json.dumps(doc)))", "flat(tomllib.loads(tomlkit.dumps(doc)))"),
 ("LOSS-0018", "1.2.2", "Secret key",
  'dotenv_values(".env")\n# saved on Windows with a byte order mark',
  'import os, tempfile, dotenv\npath = os.path.join(tempfile.mkdtemp(), ".env")\nopen(path, "wb").write(b"\\xef\\xbb\\xbfAPI_KEY=k-example\\nDEBUG=0\\n")',
  "got = dotenv.dotenv_values(path)", '["API_KEY = \'k-example\'", "DEBUG = \'0\'"]',
  '[f"{k} = {v!r}" for k, v in got.items() if k.isidentifier()]'),
 ("LOSS-0021", "6.3.1", "Calendar",
  'event.add("categories",\n  ["Lunch, Ana", "Work"])\nEvent.from_ical(event.to_ical())',
  'from icalendar import Event\nevent = Event()',
  'event.add("categories", ["Lunch, Ana", "Work"])\nagain = Event.from_ical(event.to_ical())',
  '["category: Lunch, Ana", "category: Work"]', '["category: " + str(c) for c in again["categories"].cats]'),
 ("LOSS-0026", "3.10.0", "Export",
  'dataset.export("jira")',
  "import tablib\nd = tablib.Dataset(['Mugs', 12], ['Lamps', 0], headers=['Item', 'Stock'])",
  "out = d.export('jira').splitlines()", "['|Mugs|12|', '|Lamps|0|']", "out[1:]"),
]

def main():
    bugs = {b["id"]: b for b in json.loads((HERE / "src/lossdb/bugs.json").read_text())}
    saved = []
    for bug_id, version, tab, shown, setup, call, expected, actual in DEMOS:
        assert version in bugs[bug_id]["affected"]
        code = f"import sys; sys.path.insert(0, sys.argv[1])\n{setup}\n{call}\nimport json\nprint(json.dumps([{expected}, {actual}]))"
        target = install(bugs[bug_id]["package"], version)
        out = subprocess.run([sys.executable, "-W", "ignore", "-c", code, str(target)], capture_output=True, text=True, check=True).stdout
        before, after = json.loads(out.splitlines()[-1])
        assert before != after, bug_id
        saved.append({"id": bug_id, "tab": tab, "version": version, "code": shown, "expected": before, "actual": after})
    (HERE / "demos.json").write_text(json.dumps(saved, indent=1, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    main()
