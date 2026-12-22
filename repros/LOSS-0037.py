"""Extra name and address parts in a contact are dropped

package: vobject
"""

import vobject
text = 'BEGIN:VCARD\r\nVERSION:4.0\r\nFN:A\r\nN:Family;Given;Middle;Dr;PhD;Second;Junior\r\nEND:VCARD\r\n'
card = vobject.readOne(text)
lost = 'Second' not in card.serialize(validate=False)
