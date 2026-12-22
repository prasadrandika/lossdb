"""URL escapes in a description are decoded, which changes links

package: icalendar
"""

from icalendar import Calendar, Event
def trip(text):
    raw = ('BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:x\r\nBEGIN:VEVENT\r\nUID:1\r\n' + text + '\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n').encode()
    return Calendar.from_ical(raw)
cal = trip("DESCRIPTION:https://example.com/?u=a%3Ab%2Cc")
got = str(cal.walk("VEVENT")[0]["description"])
lost = got != "https://example.com/?u=a%3Ab%2Cc"
