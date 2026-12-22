"""Control characters in text are changed into other text

package: toml
"""

import toml
data = {'a': 'x\x7fy'}
lost = toml.loads(toml.dumps(data)) != data
