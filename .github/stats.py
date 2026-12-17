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


def matrix_card(title, height):
    """Keep the animated backdrop deterministic across daily refreshes."""
    from random import Random
    rng = Random(title)
    layers = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}">',
              f'<title>{title}</title>',
              f'<clipPath id="screen"><rect width="900" height="{height}" rx="18"/></clipPath>',
              '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 0H4" stroke="#59ffa2" opacity=".06"/></pattern>',
              f'<style>@keyframes rain{{from{{transform:translateY(-16px)}}to{{transform:translateY({height+128}px)}}}}@media (prefers-reduced-motion:no-preference){{.drop{{animation:rain linear infinite}}}}</style>',
              '<g clip-path="url(#screen)">',
              f'<rect width="900" height="{height}" fill="#000a05"/>',
              '<g font-family="monospace" font-size="12" text-anchor="middle" fill="#22ff73">']
    for x in range(10, 900, 16):
        duration = rng.uniform(5, 10)
        y = rng.randrange(height + 144)
        opacity = rng.uniform(.08, .22) if 32 < x < 868 else .38
        layers.append(f'<g transform="translate({x} 0)" opacity="{opacity:.2f}"><g class="drop" transform="translate(0 {y-16})" style="animation-duration:{duration:.2f}s;animation-delay:-{duration*y/(height+144):.2f}s">')
        for j in range(8):
            glyph = rng.choice("01アカキサナトミハロテネシリイユフヨタヘツオウコ3479")
            layers.append(f'<text y="{-14*j}" opacity="{.8**j:.2f}">{glyph}</text>')
        layers.append('</g></g>')
    layers.extend(['</g>', f'<rect width="900" height="{height}" fill="url(#scan)"/></g>',
                   f'<rect x=".7" y=".7" width="898.6" height="{height-1.4:.1f}" rx="17.3" stroke="#168946" stroke-opacity=".54" fill="none"/>'])
    return layers


svg = matrix_card("GitHub activity for Khalid Azzam", 246)
svg.append("""<g font-family="Menlo,Consolas,monospace" text-anchor="middle" fill="#d1ffde">
<path d="M300 30v86M600 30v86" stroke="#176b3b"/>
""")
for i, (value, label) in enumerate(metrics):
    x = i * 300 + 150
    color = ["#39ff82", "#8fffb4", "#b4ffcb"][i]
    svg.append(f'<text x="{x}" y="72" font-size="54" font-weight="bold" fill="{color}">{value:,}</text>')
    svg.append(f'<text x="{x}" y="110" font-size="25">{label}</text>')
svg.append('<text x="34" y="163" text-anchor="start" font-size="18" fill="#a1d8b7">Weekly contributions · past year</text>')
svg.append('<text x="866" y="163" text-anchor="end" font-size="18" fill="#a1d8b7">This week →</text></g>')
step = 836 / len(counts)
for i, n in enumerate(counts):
    height = 6 + 42 * (n / max(1, max(counts))) ** 0.5
    color = "#39ff82" if n else "#236443"
    svg.append(f'<rect x="{34+i*step:.2f}" y="{220-height:.2f}" width="{step-4:.2f}" height="{height:.2f}" rx="3" fill="{color}"/>')
Path("stats.svg").write_text("\n".join(svg + ["</svg>", ""]))

from collections import Counter
from html import escape
from math import sin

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

parts = totals.most_common()
if len(parts) > 6:
    parts = parts[:5] + [("Other", sum(n for _, n in parts[5:]))]
palette = ['#39ff63','#19cfa0','#c3ffab','#39ff82','#84eb52','#81ffde']
colors = dict(zip(['JavaScript','CSS','HTML'],palette))
rows = max(1,(len(parts)+2)//3)
lang = matrix_card("Most used languages", 134+54*rows)
lang.append('<g font-family="Menlo,Consolas,monospace" fill="#d1ffde"><text x="34" y="49" font-size="30" font-weight="bold">Most used languages</text><text x="866" y="47" text-anchor="end" fill="#a1d8b7" font-size="18">Public code by bytes · forks excluded</text>')
lang.append('<clipPath id="bar"><rect x="34" y="78" width="832" height="20" rx="10"/></clipPath>')
offset = 34
for i,(name,n) in enumerate(parts):
    share = n/sum(totals.values())
    color = colors.get(name, palette[(i+3)%6])
    x,y = 44+280*(i%3), 143+54*(i//3)
    lang.append(f'<rect clip-path="url(#bar)" x="{offset}" y="78" width="{832*share}" height="20" fill="{color}"/>')
    offset += 832*share
    label = escape(name if len(name)<=12 else name[:11]+"…")
    lang.append(f'<circle cx="{x}" cy="{y}" r="8" fill="{color}"/><text x="{x+18}" y="{y+8}" font-size="22">{label}</text><text x="{x+239}" y="{y+8}" text-anchor="end" font-size="23" font-weight="bold" fill="{color}">{share:.1%}</text>')
if not parts:
    lang.append('<text x="34" y="146" font-size="22">No public language data yet</text>')
Path("languages.svg").write_text("\n".join(lang+["</g></svg>",""]))

weeks = calendar["weeks"]
food = {(x,d["weekday"]):d["contributionCount"] for x,w in enumerate(weeks)
        for d in w["contributionDays"] if d["contributionCount"]}
# Sweep each week once, visiting every active weekday before moving right.
route = []
y = 3
for x in range(-10,len(weeks)+11):
    route.append((x,y))
    targets = [r for r in range(7) if (x,r) in food]
    if not targets:
        targets = [round(3+2*sin(x*.39))]
    if abs(targets[-1]-y)<abs(targets[0]-y):
        targets.reverse()
    for target in targets:
        while y!=target:
            y += 1 if target>y else -1
            route.append((x,y))
assert food.keys() <= set(route)
step = 840/len(weeks)
def point(x,y):
    return (30+step*(x+.5),28+16*y)
duration = len(route)*.117
styles = ['@keyframes crawl {']
for i,pos in enumerate(route):
    a,b = point(*pos)
    styles.append(f'{100*i/(len(route)-1):.3f}%{{transform:translate({a:.2f}px,{b}px)}}')
styles += ['}',f'.body{{animation:crawl {duration:.3f}s linear infinite backwards}}']
snake = matrix_card("Contribution snake · past year",152)
for x,w in enumerate(weeks):
    for d in w["contributionDays"]:
        pos = x,d["weekday"]
        a,b = point(*pos)
        color = '#103d26'
        cls = ''
        if pos in food:
            color = ['#1ac46b','#58f28c','#93ff99','#effff0'][min(3,food[pos]-1)]
            i = route.index(pos)
            t = 100*i/(len(route)-1)
            styles.append(f'@keyframes eat{i}{{0%,{t-.3:.3f}%{{fill:{color}}}{t:.3f}%,97%{{fill:#103d26}}100%{{fill:{color}}}}}.c{i}{{animation:eat{i} {duration:.3f}s linear infinite backwards}}')
            cls = f'class="c{i}"'
        snake.append(f'<rect {cls} x="{a-6:.2f}" y="{b-6}" width="12" height="12" rx="3" fill="{color}"/>')
snake.append('<style>@media (prefers-reduced-motion:no-preference){'+"".join(styles)+'}</style>')
for i in range(8,-1,-1):
    a,b = point(13-i,3)
    size = 16-i*.85
    color = '#b4ffcb' if not i else '#24ff64'
    snake.append(f'<g class="body" transform="translate({a} {b})" style="animation-delay:{i*duration/(len(route)-1):.4f}s"><rect x="{-size/2}" y="{-size/2}" width="{size}" height="{size}" rx="4" fill="{color}" opacity="{1-i*.06}"/>')
    if not i:
        snake.append('<g fill="#000a05"><circle cx="3" cy="-3" r="1.6"/><circle cx="3" cy="3" r="1.6"/></g>')
    snake.append('</g>')
Path("snake.svg").write_text("\n".join(snake+["</svg>",""]))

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

def span(length, end):
    if not length:
        return "No active streak"
    start = end - timedelta(days=length-1)
    finish = end.strftime("%b %d, %Y")
    if length == 1:
        return finish
    return start.strftime("%b %d" if start.year == end.year else "%b %d, %Y") + " – " + finish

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
panel = matrix_card("GitHub contribution streaks",210)
panel.append("""<g font-family="Menlo,Consolas,monospace" text-anchor="middle" fill="#d1ffde">
<path d="M450 30V180" stroke="#176b3b"/>
<g transform="translate(450 105)">
<circle r="34" fill="#002818" stroke="#21aa5c" stroke-width="2"/>
<path fill="#1ef974" d="M0-23C4-10 19-7 16 7A17 17 0 0 1-16 7Q-19 0-10-11L-9-2Q0-10 0-23Z"/>
<path fill="#d5ffe5" d="M0-5Q13 9 5 16Q0 20-6 16Q-12 10 0-5Z"/>
</g>""")
for x,label,number,end,ink in [(225,"Current streak",current,last,"#39ff82"),
                               (675,"Longest streak",best,best_end,"#b4ffcb")]:
    unit = "day" if number==1 else "days"
    panel.append(f'<text x="{x}" y="49" font-size="25">{label}</text>')
    panel.append(f'<text x="{x}" y="119" font-size="54" font-weight="bold" fill="{ink}">{number} {unit}</text>')
    panel.append(f'<text x="{x}" y="168" font-size="20" fill="#a1d8b7">{span(number,end)}</text>')
Path("streak.svg").write_text("\n".join(panel+["</g></svg>",""]))

# Profile trophies reflect public milestones, separate from GitHub's own badges.
joined = date.fromisoformat(user["createdAt"][:10])
years = today.year - joined.year - ((today.month,today.day)<(joined.month,joined.day))
awards = [
    ("Tenure", years, "year", "#b4ffcb"),
    ("Contributor", lifetime, "contribution", "#39ff82"),
    ("Languages", len(totals), "language", "#19cfa0"),
    ("Builder", user["originals"]["totalCount"], "public repo", "#95ffae"),
]
cups = matrix_card("Custom trophies for GitHub milestones",214)
cups.append('<g font-family="Menlo,Consolas,monospace" text-anchor="middle">')
for i,(label,n,unit,color) in enumerate(awards):
    x = 112.5+225*i
    if i:
        cups.append(f'<path d="M{x-112.5} 32v150" stroke="#176b3b"/>')
    cups.append(f'''<g transform="translate({x} 28)" fill="{color}">
    <path d="M-24 9H-39Q-39 37-13 37M24 9H39Q39 37 13 37" stroke="{color}" stroke-width="5" fill="none"/>
    <path d="M-26 2H26Q25 44 5 49V59L18 65V69H-18V65L-5 59V49Q-25 44-26 2"/>
    <path d="M0 2H26Q25 44 5 49H0" fill="#000a05" opacity=".14"/>
    <rect x="-29" y="0" width="58" height="5" rx="2"/>
    <rect x="-22" y="73" width="44" height="5" rx="2"/>
    <path d="M0 11L4 19L13 20L6 27L8 36L0 31L-8 36L-6 27L-13 20L-4 19Z" fill="#00331c"/>
    </g>
    <text x="{x}" y="148" font-size="24" font-weight="bold" fill="{color}">{label}</text>
    <text x="{x}" y="181" font-size="17" fill="#d1ffde">{n:,} {unit}{"" if n==1 else "s"}</text>''')
Path("trophies.svg").write_text("\n".join(cups+["</g></svg>",""]))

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
