"""transform() removes CHECK constraints

package: sqlite-utils
"""

import sqlite_utils
db = sqlite_utils.Database(memory=True)
db.conn.execute("create table t (id integer primary key, age int check (age > 0), x int)")
db["t"].transform(rename={"x": "y"})
lost = "check" not in db.conn.execute("select sql from sqlite_master where name = 't'").fetchone()[0].lower()
