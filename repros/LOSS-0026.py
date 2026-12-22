"""The Jira export leaves the cell empty when the value is 0 or False

package: tablib
"""

import tablib
out = tablib.Dataset(['k', 0], headers=['A', 'B']).export('jira')
lost = '0' not in out
