"""Build assets/stats.svg from the public GitHub contribution calendar.

Run by hand whenever you want fresh numbers:  python scripts/build_stats.py
No token needed. Counts include everything GitHub shows on the profile graph.
"""
import re, datetime as dt, urllib.request

USER = "arnavdeore25"
FIRST_YEAR = 2020  # earlier than the account; empty years simply add zero


def fetch_year(year):
    url = f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    cells = dict(re.findall(r'data-date="([\d-]+)" id="([^"]+)"', html))
    by_id = {v: k for k, v in cells.items()}
    days = {}
    for tid, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        date = by_id.get(tid)
        if not date:
            continue
        m = re.match(r"(\d+) contribution", text.strip())
        days[date] = int(m.group(1)) if m else 0
    return days


counts = {}
this_year = dt.date.today().year
for y in range(FIRST_YEAR, this_year + 1):
    counts.update(fetch_year(y))

today = dt.date.today()
dates = sorted(d for d in counts if dt.date.fromisoformat(d) <= today)
total = sum(counts[d] for d in dates)
active = [d for d in dates if counts[d] > 0]

# longest streak
longest = run = 0
prev = None
longest_end = None
for d in active:
    cur = dt.date.fromisoformat(d)
    run = run + 1 if prev and (cur - prev).days == 1 else 1
    if run > longest:
        longest, longest_end = run, cur
    prev = cur

# current streak (today may still be empty; yesterday keeps it alive)
cur_streak = 0
day = today if counts.get(today.isoformat(), 0) > 0 else today - dt.timedelta(days=1)
while counts.get(day.isoformat(), 0) > 0:
    cur_streak += 1
    day -= dt.timedelta(days=1)

last = dt.date.fromisoformat(active[-1]).strftime("%d %b %Y") if active else "n/a"
updated = today.strftime("%d %b %Y")

def tile(x, value, label, accent):
    return (f'<text x="{x}" y="78" class="v" fill="{accent}">{value}</text>'
            f'<text x="{x}" y="104" class="l">{label}</text>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="150" viewBox="0 0 840 150" role="img" aria-label="{total} contributions, {cur_streak} day current streak, {longest} day longest streak, last contribution {last}">
  <title>{total} contributions, {cur_streak} day current streak, {longest} day longest streak, last contribution {last}</title>
  <style>
    text {{ font-family: 'Segoe UI', Arial, sans-serif; text-anchor: middle; }}
    .v {{ font-size: 40px; font-weight: 700; }}
    .l {{ font-size: 14px; fill: #71717a; }}
    .h {{ font-size: 12px; fill: #71717a; text-anchor: start; letter-spacing: 1px; }}
    .f {{ font-size: 11px; fill: #71717a; text-anchor: end; }}
  </style>
  <rect x=".5" y=".5" width="839" height="149" rx="16" fill="#18181b" stroke="#3f3f46"/>
  <text class="h" x="28" y="32">CONTRIBUTIONS</text>
  {tile(140, total, "Total contributions", "#fafafa")}
  {tile(350, cur_streak, "Current streak (days)", "#10b981")}
  {tile(560, longest, "Longest streak (days)", "#f97316")}
  {tile(740, last.split(" 20")[0], "Last contribution", "#a1a1aa")}
  <line x1="245" y1="52" x2="245" y2="116" stroke="#3f3f46"/>
  <line x1="455" y1="52" x2="455" y2="116" stroke="#3f3f46"/>
  <line x1="650" y1="52" x2="650" y2="116" stroke="#3f3f46"/>
  <text class="f" x="812" y="138">Updated {updated}</text>
</svg>
'''
open("assets/stats.svg", "w", encoding="utf-8").write(svg)
print(dict(total=total, current=cur_streak, longest=longest, last=last))
