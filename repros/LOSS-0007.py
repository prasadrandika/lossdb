"""delete_where() is silently undone when the connection closes

package: sqlite-utils
"""

import os, sqlite3, tempfile
import sqlite_utils
path = os.path.join(tempfile.mkdtemp(), 'x.db')
db = sqlite_utils.Database(path)
db["t"].insert_all([{"id": 1}, {"id": 2}], pk="id")
db.conn.commit()
db["t"].delete_where("id = 1")
db.conn.close()
lost = sqlite3.connect(path).execute("select count(*) from t").fetchone()[0] != 1
