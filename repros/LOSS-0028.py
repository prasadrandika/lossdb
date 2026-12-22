"""A pipe inside a table cell breaks the Markdown table

package: markdownify
"""

from markdownify import markdownify
out = markdownify('<table><tr><th>A</th><th>B</th></tr><tr><td>a|b</td><td>c</td></tr></table>')
row = [l for l in out.splitlines() if 'a' in l][-1]
lost = row.replace('\\|', '').count('|') != 3
