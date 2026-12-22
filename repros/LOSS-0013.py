"""Emptying an array of tables removes the key from the file

package: tomlkit
"""

import json
import tomlkit
try:
    import tomllib
except ImportError:
    import tomli as tomllib
doc = tomlkit.parse('[[a]]\nx = 1\n')
del doc["a"][0]
in_memory = json.loads(json.dumps(doc))
written = tomllib.loads(tomlkit.dumps(doc))
lost = written != in_memory
