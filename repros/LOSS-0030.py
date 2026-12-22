"""A compiled regular expression loses its flags

package: jsonpickle
"""

import re
import jsonpickle
again = jsonpickle.decode(jsonpickle.encode(re.compile('a', re.IGNORECASE)))
lost = again.match('A') is None
