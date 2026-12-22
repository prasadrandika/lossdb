"""transform() deletes generated columns

package: sqlite-utils
"""

import sqlite_utils
db = sqlite_utils.Database(memory=True)
db.conn.execute("create table t (id integer primary key, a int, b int as (a * 2) stored, n text)")
db.conn.execute("insert into t (id, a, n) values (1, 5, 'x')")
db["t"].transform(rename={"n": "m"})
row = dict(zip([d[0] for d in db.conn.execute("select * from t").description], db.conn.execute("select * from t").fetchone()))
lost = "b" not in row
