"""conversions= are applied twice when upsert() updates a row

package: sqlite-utils
"""

import sqlite_utils
db = sqlite_utils.Database(memory=True)
db["t"].insert({"id": 1, "price": 1}, pk="id")
db["t"].upsert({"id": 1, "price": 5}, pk="id", conversions={"price": "? * 100"})
lost = db.conn.execute("select price from t").fetchone()[0] != 500
