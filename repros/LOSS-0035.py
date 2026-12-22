"""Dates before 1970 are saved as the wrong time

package: msgpack
"""

import datetime
import msgpack
when = datetime.datetime(1969, 12, 31, 23, 59, 58, 500000, tzinfo=datetime.timezone.utc)
lost = msgpack.Timestamp.from_datetime(when).to_datetime() != when
