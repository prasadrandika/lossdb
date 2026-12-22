"""Repeated text comes back as different text with string_referencing=True

package: cbor2
"""

import cbor2
data = ['\u00e9\u00e9', 'aaaa', 'bbbb', 'aaaa', 'bbbb', '\u00e9\u00e9']
try:
    lost = cbor2.loads(cbor2.dumps(data, string_referencing=True)) != data
except cbor2.CBORDecodeError:
    lost = False
