"""string() drops the first newline of a multiline string

package: tomlkit
"""

import json
import tomlkit
try:
    import tomllib
except ImportError:
    import tomli as tomllib
doc = tomlkit.document()
doc["s"] = tomlkit.string("\nhello", multiline=True)
lost = tomllib.loads(tomlkit.dumps(doc))["s"] != "\nhello"
