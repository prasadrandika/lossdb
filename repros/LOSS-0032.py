"""timedelta values are written as null with unpicklable=False

package: jsonpickle
"""

import datetime
import json
import jsonpickle
out = json.loads(jsonpickle.encode({'wait': datetime.timedelta(seconds=90)}, unpicklable=False))
lost = out['wait'] is None
