import json
import subprocess
from pathlib import Path

query = """query {
  user(login:"khaliidazzam") {
    createdAt
    originals: repositories(privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) { totalCount }
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    contributionsCollection {
      contributionYears
      totalCommitContributions
      contributionCalendar { totalContributions weeks { contributionDays { date weekday contributionCount } } }
    }
  }
}"""
response = subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + query])
user = json.loads(response)["data"]["user"]
collection = user["contributionsCollection"]
calendar = collection["contributionCalendar"]
counts = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in calendar["weeks"]]
metrics = [(calendar["totalContributions"], "Contributions"),
           (collection["totalCommitContributions"], "Commits"),
           (user["repositories"]["totalCount"], "Public repos")]


from collections import Counter
from html import escape
from graphics import arcade, languages, statistics, trophies

def api(path):
    return json.loads(subprocess.check_output(["gh", "api", path]))

totals = Counter()
page = 1
while True:
    repos = api(f"users/khaliidazzam/repos?type=owner&per_page=100&page={page}")
    for repo in repos:
        if not repo["fork"] and not repo["private"] and repo["language"]:
            totals.update(api(f'repos/{repo["full_name"]}/languages'))
    if len(repos) < 100:
        break
    page += 1

def card(title, height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}">',
            f'<title>{title}</title>', '<defs><linearGradient id="bg" x2="1" y2=".4"><stop stop-color="#101828"/><stop offset="1" stop-color="#20345a"/></linearGradient></defs>',
            f'<rect width="900" height="{height}" rx="18" fill="url(#bg)"/>']

weeks = calendar["weeks"]
from datetime import date, timedelta

def streaks(days, today):
    run = best = 0
    last = None
    best_end = None
    for day in sorted(days):
        run = run + 1 if last and day == last + timedelta(days=1) else 1
        last = day
        if run > best:
            best, best_end = run, day
    current = run if last and last >= today - timedelta(days=1) else 0
    return current, last, best, best_end

today = max(date.fromisoformat(d["date"]) for w in weeks for d in w["contributionDays"])
history_counts = {}
for year in collection["contributionYears"]:
    history = """query($start: DateTime!, $end: DateTime!) {
      user(login:"khaliidazzam") {
        contributionsCollection(from:$start, to:$end) {
          contributionCalendar { weeks { contributionDays { date contributionCount } } }
        }
      }
    }"""
    until = min(today,date(year,12,31))
    if until.year != year:
        continue
    raw = subprocess.check_output(["gh","api","graphql","-f","query="+history,
          "-f",f"start={year}-01-01T00:00:00Z","-f",f"end={until}T23:59:59Z"])
    cal = json.loads(raw)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    history_counts.update((date.fromisoformat(d["date"]), d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]
                if d["contributionCount"] and date.fromisoformat(d["date"]) <= today)

lifetime = sum(history_counts.values())
current, last, best, best_end = streaks(history_counts,today)
# Profile trophies reflect public milestones, separate from GitHub's own badges.
joined = date.fromisoformat(user["createdAt"][:10])
years = today.year - joined.year - ((today.month,today.day)<(joined.month,joined.day))
trophies([("Tenure", years, "year"),
          ("Contributor", lifetime, "contribution"),
          ("Languages", len(totals), "language"),
          ("Builder", user["originals"]["totalCount"], "public repo")])
statistics(metrics, counts)
languages(totals)
arcade(weeks, current, best)

# Daily counts use the same calendar as the annual activity strip.
daily = {date.fromisoformat(d["date"]):d["contributionCount"]
         for w in weeks for d in w["contributionDays"]}
dates = [today-timedelta(days=i) for i in range(30,-1,-1)]
values = [daily[d] for d in dates]
tick = max(1,(max(values)+3)//4)
graph = card("Daily contributions over the last 31 days",320)
graph.append('''<defs><linearGradient id="area" x2="0" y2="1"><stop stop-color="#66e3c4" stop-opacity=".45"/><stop offset="1" stop-color="#66e3c4" stop-opacity=".04"/></linearGradient></defs>
<g font-family="Arial,sans-serif" fill="#c2cee8" font-size="19">
<text x="32" y="47" font-weight="bold" font-size="27" fill="#f2f6ff">Daily contributions</text>''')
graph.append(f'<text x="866" y="47" text-anchor="end" fill="#66e3c4" font-size="22">{sum(values):,} in the last 31 days</text>')
for i in range(5):
    y = 260-43*i
    graph.append(f'<path d="M63 {y}H843" stroke="#405473" stroke-dasharray="4 5"/><text x="47" y="{y+6}" text-anchor="end">{tick*i}</text>')
points = [(63+i*26,260-43*v/tick) for i,v in enumerate(values)]
line = ' '.join(f'{x},{y:.2f}' for x,y in points)
graph.append(f'<polygon points="63,260 {line} 843,260" fill="url(#area)"/><polyline points="{line}" stroke="#66e3c4" stroke-width="3.5" stroke-linejoin="round" fill="none"/>')
for i,(x,y) in enumerate(points):
    if i%5==0:
        graph.append(f'<text x="{x}" y="295" text-anchor="middle">{dates[i]:%b %d}</text>')
    if values[i]:
        graph.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#ffd190" stroke="#15243c" stroke-width="2"><title>{dates[i]} · {values[i]}</title></circle>')
    else:
        graph.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#66e3c4"/>')
Path("activity.svg").write_text("\n".join(graph+["</g></svg>",""]))

# Oblique projection of the calendar. Draw back rows and distant weeks first.
sky = card("3D contribution calendar over the past year", 400)
sky.append(f'''<g font-family="Arial,sans-serif" fill="#f2f6ff">
<text x="32" y="45" font-size="27" font-weight="bold">A year in contributions</text>
<text x="866" y="44" text-anchor="end" font-size="21" fill="#9debdc">{sum(daily.values()):,} contributions</text>
<text x="32" y="80" fill="#c2cee8" font-size="18">Each block is one day. Height shows activity.</text>''')
peak = max(1,max(daily.values()))
dx,dy = 726/len(weeks),118/len(weeks)
def xy(col,row):
    return (31+dx*col+15*row, 284-dy*col+10*row)
def vertex(col,row,z=0):
    x,y = xy(col,row)
    return f"{x:.2f},{y-z:.2f}"
for r in range(7):
    for c in reversed(range(len(weeks))):
        day = next((d for d in weeks[c]["contributionDays"] if d["weekday"]==r),None)
        if not day:
            continue
        n = day["contributionCount"]
        h = 4+94*n/peak
        top,left,right = ("#395574","#263d5a","#1a304c")
        if n:
            top,left,right = ("#9df9df","#3ab8ab","#248589") if n<peak else ("#ffe3a8","#f1a85b","#ce724b")
        a,b,e,f = [(c+u,r+v) for u,v in [(0,0),(.91,0),(.91,.91),(0,.91)]]
        sky.append(f'<g><title>{day["date"]} · {n}</title>')
        for color,face in [(left,[(a,h),(f,h),(f,0),(a,0)]),
                           (right,[(f,h),(e,h),(e,0),(f,0)]),
                           (top,[(a,h),(b,h),(e,h),(f,h)])]:
            coords = " ".join(vertex(*pt,z) for pt,z in face)
            sky.append(f'<polygon points="{coords}" fill="{color}"/>')
        sky.append('</g>')
for c in range(0,len(weeks)-2,9):
    x,y = xy(c,7)
    stamp = date.fromisoformat(weeks[c]["contributionDays"][0]["date"])
    sky.append(f'<text x="{x:.1f}" y="{y+27:.1f}" fill="#c2cee8" font-size="17">{stamp:%b %Y}</text>')
if any(daily.values()):
    sky.append(f'<circle cx="626" cy="360" r="6" fill="#ffe3a8"/><text x="642" y="367" font-size="19" fill="#e7ecff">Peak · {peak:,} in one day</text>')
Path("calendar-3d.svg").write_text("\n".join(sky+["</g></svg>",""]))

# Daily shuffled decks. Keep the same selection on reruns of the same day.
import random

# https://go-proverbs.github.io/ and https://peps.python.org/pep-0020/
pike = "Rob Pike  ·  Go Proverbs"
peters = "Tim Peters  ·  The Zen of Python"
quotes = [
    ("Clear is better than clever.", pike),
    ("Make the zero value useful.", pike),
    ("The bigger the interface, the weaker the abstraction.", pike),
    ("Reflection is never clear.", pike),
    ("Simple is better than complex.", peters),
    ("Explicit is better than implicit.", peters),
    ("Beautiful is better than ugly.", peters),
    ("Flat is better than nested.", peters),
]
jokes = [
    ("I gave my CSS a day off.", "It still showed up for work. It had a fixed position."),
    ("I asked Git for a little space.", "It suggested a separate branch."),
    ("My browser and I started a book club.", "We both have 47 tabs open and read none of them."),
    ("I wrote a joke about asynchronous JavaScript.", "The punchline is still pending."),
    ("Why did the developer bring a ladder?", "The bug was in the top-level component."),
    ("I named my last bug “Final” to tempt fate.", "Today I met Final_v2."),
    ("My code passed every test on the first try.", "Then I saved the file."),
    ("I asked my rubber duck for a second opinion.", "It said I was repeating myself. It said I was repeating myself."),
    ("I tried to tell a joke about a memory leak.", "I keep losing the thread."),
    ("My button finally works on every screen size.", "Now I just have to find it."),
    ("I built a website for a bakery.", "They rejected all the cookies."),
]
def draw_daily(items, name, day):
    cycle, slot = divmod(day.toordinal(), len(items))
    def shuffled(index):
        deck = items.copy()
        random.Random(f"{name}/{index}").shuffle(deck)
        return deck
    deck = shuffled(cycle)
    if deck[0] == shuffled(cycle-1)[-1]:
        deck[0], deck[1] = deck[1], deck[0]
    return deck[slot]

def daily_panel(name, label, color, icon, line, detail):
    panel = card(escape(f"{label} — {line} {detail}"),166)
    panel.append(f"""<g font-family="Arial,sans-serif">
<g transform="translate(34 25)" fill="{color}">{icon}</g>
<text x="76" y="45" fill="{color}" font-size="18" letter-spacing="2" font-weight="bold">{label.upper()}</text>
<path d="M340 39H865" stroke="#405574"/>
<text x="34" y="92" fill="#f2f6ff" font-size="29" font-weight="bold">{escape(line)}</text>
<text x="34" y="133" fill="{color}" font-size="23">{escape(detail)}</text>
</g></svg>""")
    Path(name+".svg").write_text("\n".join(panel)+"\n")

quote, author = draw_daily(quotes, "quotes", today)
daily_panel("quote", "Developer quote", "#66e3c4",
            '<path d="M0 22V12Q0 1 12 0V5Q6 6 6 12H12V22ZM17 22V12Q17 1 29 0V5Q23 6 23 12H29V22Z"/>',
            f"“{quote}”", author)
daily_panel("joke", "Programming joke", "#ffd190",
            '<path d="M1 3L11 12L1 21M15 21H28" stroke="#ffd190" stroke-width="4" stroke-linecap="round" fill="none"/>',
            *draw_daily(jokes, "jokes", today))
