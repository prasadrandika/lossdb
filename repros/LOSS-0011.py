"""Adding a table under a dotted key moves the settings after it into the new table

package: tomlkit
"""

import json
import tomlkit
try:
    import tomllib
except ImportError:
    import tomli as tomllib
doc = tomlkit.parse('a.b = 1\nname = "x"\nport = 80\n')
doc["a"]["new"] = {"m": 1}
in_memory = json.loads(json.dumps(doc))
written = tomllib.loads(tomlkit.dumps(doc))
lost = written != in_memory
