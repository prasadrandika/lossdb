"""A dict key such as py/object is dropped

package: jsonpickle
"""

import jsonpickle
data = {'py/object': 'x', 'b': 1}
lost = jsonpickle.decode(jsonpickle.encode(data, keys=True), keys=True) != data
