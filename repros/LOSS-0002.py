"""upsert_all() overwrites values with NULL when records have different keys

package: sqlite-utils
"""

import sqlite_utils
db = sqlite_utils.Database(memory=True)
db["t"].insert_all([{"id": 1, "a": "keep", "b": "keep"}, {"id": 2, "a": "keep", "b": "keep"}], pk="id")
db["t"].upsert_all([{"id": 1, "a": "new"}, {"id": 2, "b": "new"}], pk="id")
rows = list(db.conn.execute("select id, a, b from t order by id"))
lost = rows != [(1, "new", "keep"), (2, "keep", "new")]
