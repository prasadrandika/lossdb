"""load() returns wrong data for files larger than 4096 bytes

package: cbor2
"""

import io
import cbor2
lost = False
for data in ([str(i) * 7 for i in range(3000)], {str(i): i * 1.5 for i in range(3000)}, ['x' * 5000, 'y' * 3000, 7], [b'z' * 4090, 'end' * 9, list(range(400))]):
    try:
        lost = lost or cbor2.load(io.BytesIO(cbor2.dumps(data))) != data
    except cbor2.CBORDecodeError:
        pass
