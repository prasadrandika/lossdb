"""set_key() corrupts values that contain backslashes

package: python-dotenv
"""

import os, tempfile
import dotenv
path = os.path.join(tempfile.mkdtemp(), '.env')
open(path, "w").write("A=1\n")
value = "C:\\new\\table\\"
dotenv.set_key(path, "P", value)
lost = dotenv.dotenv_values(path) != {"A": "1", "P": value}
