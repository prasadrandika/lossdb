"""fields.TimeDelta cuts off the part after the decimal point

package: marshmallow
"""

import datetime
from marshmallow import fields
lost = fields.TimeDelta().deserialize(1.5) == datetime.timedelta(seconds=1)
