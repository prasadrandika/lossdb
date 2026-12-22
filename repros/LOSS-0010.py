"""transform() turns expression defaults such as (1+2) into text

package: sqlite-utils
"""

import sqlite_utils
db = sqlite_utils.Database(memory=True)
db.conn.execute("create table t (id integer primary key, n int default (1+2), x int)")
db["t"].transform(rename={"x": "y"})
db.conn.execute("insert into t (id) values (1)")
lost = db.conn.execute("select n from t").fetchone()[0] != 3
