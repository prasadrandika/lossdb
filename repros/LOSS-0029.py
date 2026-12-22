"""A bytearray loses its contents

package: jsonpickle
"""

import jsonpickle
lost = jsonpickle.decode(jsonpickle.encode(bytearray(b'abc'))) != bytearray(b'abc')
