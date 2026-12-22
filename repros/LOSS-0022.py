"""A category that contains a colon loses the text before it

package: icalendar
"""

from icalendar import Calendar, Event
def trip(text):
    raw = ('BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:x\r\nBEGIN:VEVENT\r\nUID:1\r\n' + text + '\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n').encode()
    return Calendar.from_ical(raw)
cal = trip("CATEGORIES:CONFIDENTIAL,http://example.com/tag")
got = [str(c) for c in cal.walk("VEVENT")[0]["categories"].cats]
lost = got != ["CONFIDENTIAL", "http://example.com/tag"]
