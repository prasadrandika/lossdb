"""update() on an out-of-order table drops sibling keys

package: tomlkit
"""

import json
import tomlkit
try:
    import tomllib
except ImportError:
    import tomli as tomllib
doc = tomlkit.parse("[a.b]\nx = 1\n[z]\nq = 1\n[a.c]\ny = 2\n[a.d]\nk = 3\n")
doc["a"].update({"c": {"y": 5}})
written = tomllib.loads(tomlkit.dumps(doc))
lost = written.get("a") != {"b": {"x": 1}, "c": {"y": 5}, "d": {"k": 3}} or written.get("z") != {"q": 1}
