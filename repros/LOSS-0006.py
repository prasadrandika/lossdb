"""transform() removes ON DELETE CASCADE from foreign keys

package: sqlite-utils
"""

import sqlite_utils
db = sqlite_utils.Database(memory=True)
db.conn.execute("create table p (id integer primary key)")
db.conn.execute("create table t (id integer primary key, p int references p(id) on delete cascade, x int)")
db["t"].transform(rename={"x": "y"})
lost = "cascade" not in db.conn.execute("select sql from sqlite_master where name = 't'").fetchone()[0].lower()
