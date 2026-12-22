"""Opening a table with persist_empty=True deletes its data

package: tinydb
"""

import os
import tempfile
from tinydb import TinyDB
path = os.path.join(tempfile.mkdtemp(), 'db.json')
db = TinyDB(path)
db.table('t').insert({'a': 1})
db.close()
db = TinyDB(path)
db.table('t', persist_empty=True)
db.close()
lost = len(TinyDB(path).table('t')) != 1
