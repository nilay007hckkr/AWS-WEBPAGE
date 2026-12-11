#!/usr/bin/env python3
"""The "Add to calendar" file for the Next launch card (index.html, #next).
  python3 tools/ics.py NAME START END PLACE URL > events/name.ics
START and END are the card's data-start / data-end, e.g. 2027-01-18T14:00+05:30 (the +05:30 is required).
  python3 tools/ics.py --check FILE    checks a file: CRLF line ends, no line over 75 bytes, the properties calendar apps need (RFC 5545)."""
import sys, re, datetime as dt
NEED = ('BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:', 'BEGIN:VEVENT', 'UID:', 'DTSTAMP:', 'DTSTART:', 'DTEND:', 'SUMMARY:', 'LOCATION:', 'URL:', 'END:VEVENT', 'END:VCALENDAR')
def utc(s):
    t = dt.datetime.fromisoformat(s)
    assert t.tzinfo, s + ': add the time zone, like +05:30'
    return t.astimezone(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
esc = lambda s: re.sub(r'([\;,])', r'\\\1', s).replace('\n', '\\n')
def fold(line):  # no line over 75 bytes: the rest continues on a new line that starts with a space
    out, cur = [], ''
    for ch in line:
        if len((cur + ch).encode()) > 75: out.append(cur); cur = ' '
        cur += ch
    return '\r\n'.join(out + [cur])
def make(name, start, end, place, url):
    assert utc(start) < utc(end), 'the event ends before it starts'
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//AWS Student Builder Group GEHU//Next launch//EN', 'BEGIN:VEVENT',
             f'UID:{utc(start)}-{slug}@awsclubgehu.in', 'DTSTAMP:' + dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'),
             'DTSTART:' + utc(start), 'DTEND:' + utc(end), 'SUMMARY:' + esc(name), 'LOCATION:' + esc(place), 'URL:' + url, 'END:VEVENT', 'END:VCALENDAR']
    return ''.join(fold(l) + '\r\n' for l in lines)
def check(text):
    assert text.endswith('\r\n') and '\n' not in text.replace('\r\n', ''), 'every line must end in CRLF'
    assert all(len(l.encode()) <= 75 for l in text.split('\r\n')), 'a line is over 75 bytes'
    lines = text.replace('\r\n ', '').split('\r\n')
    for n in NEED: assert any(l.startswith(n) for l in lines), 'missing ' + n
if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--check': check(open(sys.argv[2], newline='', encoding='utf-8').read()); print('ok')
    elif len(sys.argv) == 6: text = make(*sys.argv[1:]); check(text); sys.stdout.buffer.write(text.encode())
    else: sys.exit(__doc__)
