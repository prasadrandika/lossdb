"""The first variable is lost when the file starts with a UTF-8 BOM

package: python-dotenv
"""

import os, tempfile
import dotenv
path = os.path.join(tempfile.mkdtemp(), '.env')
open(path, "wb").write(b"\xef\xbb\xbfSECRET=abc\nB=2\n")
lost = dotenv.dotenv_values(path).get("SECRET") != "abc"
