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
 ("LOSS-0002", "4.2.1", "Customer list",
  'customers.upsert_all([\n  {"id": 1, "town": "Colombo"},\n  {"id": 2, "phone": "077-555-0999"},\n], pk="id")',
  'import sqlite_utils\ndb = sqlite_utils.Database(memory=True)\nt = db["customers"]\nt.insert_all([{"id": 1, "name": "Nimal", "phone": "071-555-0101", "town": "Kandy"}, {"id": 2, "name": "Kamala", "phone": "077-555-0102", "town": "Galle"}], pk="id")',
  't.upsert_all([{"id": 1, "town": "Colombo"}, {"id": 2, "phone": "077-555-0999"}], pk="id")',
  '[["Nimal", "071-555-0101", "Colombo"], ["Kamala", "077-555-0999", "Galle"]]',
  '[list(r) for r in db.conn.execute("select name, phone, town from customers order by id")]'),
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
 ("LOSS-0036", "4.9.0", "Open a file",
  'db = TinyDB("orders.json")\ndb.table("orders", persist_empty=True)',
  "import os, tempfile\nfrom tinydb import TinyDB\npath = os.path.join(tempfile.mkdtemp(), 'orders.json')\ndb = TinyDB(path)\ndb.table('orders').insert_multiple([{'item': 'Mugs', 'qty': 12}, {'item': 'Lamps', 'qty': 3}, {'item': 'Chairs', 'qty': 4}])\ndb.close()\nread = lambda: [f\"{d['item']}   {d['qty']}\" for d in TinyDB(path).table('orders')]\nbefore = read()",
  "db = TinyDB(path)\ndb.table('orders', persist_empty=True)\ndb.close()", "before", "read()"),
 ("LOSS-0026", "3.10.0", "Export",
  'dataset.export("jira")',
  "import tablib\nd = tablib.Dataset(['Mugs', 12], ['Lamps', 0], headers=['Item', 'Stock'])",
  "out = d.export('jira').splitlines()", "['|Mugs|12|', '|Lamps|0|']", "out[1:]"),
]

# What the user does, in plain words. The first demo is shown as a table.
SAY = {
 "LOSS-0002": "A shop changes the town for Nimal and the phone number for Kamala. Nothing else.",
 "LOSS-0001": "You rename the column note to comment. Nothing else.",
 "LOSS-0011": "You add one log setting to a config file.",
 "LOSS-0018": "You read an .env file that was saved on Windows.",
 "LOSS-0036": "You open a file with three orders. You do not change anything.",
 "LOSS-0026": "You export a stock list. There are 0 lamps left.",
}
COLUMNS = {"LOSS-0002": ["Customer", "Phone", "Town"]}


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
        saved.append({"id": bug_id, "tab": tab, "version": version, "say": SAY[bug_id], "columns": COLUMNS.get(bug_id), "code": shown, "expected": before, "actual": after})
    (HERE / "demos.json").write_text(json.dumps(saved, indent=1, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    main()
