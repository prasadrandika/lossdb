"""db.execute() writes are silently undone when the connection closes

package: sqlite-utils
"""

import os, sqlite3, tempfile
import sqlite_utils
path = os.path.join(tempfile.mkdtemp(), 'x.db')
db = sqlite_utils.Database(path)
db["t"].insert({"id": 1}, pk="id")
db.conn.commit()
db.execute("insert into t (id) values (2)")
db.conn.close()
lost = sqlite3.connect(path).execute("select count(*) from t").fetchone()[0] != 2
