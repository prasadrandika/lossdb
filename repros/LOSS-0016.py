"""A new top-level value is written inside another table

package: tomlkit
"""

import json
import tomlkit
try:
    import tomllib
except ImportError:
    import tomli as tomllib
doc = tomlkit.parse('a.b = 1\n')
doc["a"]["c"] = {"d": 1}
doc["top"] = 2
in_memory = json.loads(json.dumps(doc))
written = tomllib.loads(tomlkit.dumps(doc))
lost = written != in_memory
