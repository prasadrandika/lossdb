"""Replacing a dotted table with a normal table moves the next settings into it

package: tomlkit
"""

import json
import tomlkit
try:
    import tomllib
except ImportError:
    import tomli as tomllib
doc = tomlkit.parse('a.b = 1\nc = 2\n')
doc["a"] = {"z": 1}
in_memory = json.loads(json.dumps(doc))
written = tomllib.loads(tomlkit.dumps(doc))
lost = written != in_memory
