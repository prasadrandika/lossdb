"""lookup() adds a duplicate row every time a value is None

package: sqlite-utils
"""

import sqlite_utils
db = sqlite_utils.Database(memory=True)
db["t"].lookup({"name": "a", "kind": None})
db["t"].lookup({"name": "a", "kind": None})
lost = db.conn.execute("select count(*) from t").fetchone()[0] != 1
