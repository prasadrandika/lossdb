"""Categories that contain a comma are split into separate categories

package: icalendar
"""

from icalendar import Calendar, Event
def trip(text):
    raw = ('BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:x\r\nBEGIN:VEVENT\r\nUID:1\r\n' + text + '\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n').encode()
    return Calendar.from_ical(raw)
event = Event()
event.add("uid", "1")
event.add("categories", ["Meeting, John", "Work"])
again = Event.from_ical(event.to_ical())
got = [str(c) for c in again["categories"].cats]
lost = got != ["Meeting, John", "Work"]
