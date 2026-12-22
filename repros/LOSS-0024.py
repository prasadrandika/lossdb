"""Tables inside a nested list lose their values

package: toml
"""

import toml
data = {'a': [[{'b': 1}, {'b': 2}]]}
lost = toml.loads(toml.dumps(data)) != data
