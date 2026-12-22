"""transform() removes COLLATE, so case-insensitive columns become case-sensitive

package: sqlite-utils
"""

import sqlite_utils
db = sqlite_utils.Database(memory=True)
db.conn.execute("create table t (id integer primary key, name text collate nocase, x int)")
db.conn.execute("insert into t values (1, 'Cleo', 1)")
db["t"].transform(rename={"x": "y"})
lost = db.conn.execute("select count(*) from t where name = 'cleo'").fetchone()[0] != 1
