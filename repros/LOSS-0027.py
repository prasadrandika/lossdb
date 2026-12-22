"""The Jira export breaks rows when a value contains a pipe

package: tablib
"""

import tablib
out = tablib.Dataset(['k', 'a|b'], headers=['A', 'B']).export('jira')
row = out.splitlines()[1]
lost = row.replace('\\|', '').count('|') != 3
