"""Replacing a dotted value with a table moves its siblings into that table

package: tomlkit
"""

import json
import tomlkit
try:
    import tomllib
except ImportError:
    import tomli as tomllib
doc = tomlkit.parse('a.b = 1\na.c = 2\na.d = 3\n')
doc["a"]["b"] = {"x": 9}
in_memory = json.loads(json.dumps(doc))
written = tomllib.loads(tomlkit.dumps(doc))
lost = written != in_memory
