import json
import subprocess
from pathlib import Path

query = """query {
  user(login:"khaliidazzam") {
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions weeks { contributionDays { weekday contributionCount } } }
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
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="246" viewBox="0 0 900 246">
<title>GitHub activity for Khalid Azzam</title>
<defs><linearGradient id="bg" x2="1" y2=".4"><stop stop-color="#101828"/><stop offset="1" stop-color="#20345a"/></linearGradient></defs>
<rect width="900" height="246" rx="18" fill="url(#bg)"/>
<g font-family="Arial, sans-serif" text-anchor="middle" fill="#f2f6ff">
<path d="M300 30v86M600 30v86" stroke="#465979"/>
''']
for i, (value, label) in enumerate(metrics):
    x = i * 300 + 150
    color = ["#66e3c4", "#acbfff", "#ffd190"][i]
    svg.append(f'<text x="{x}" y="72" font-size="54" font-weight="bold" fill="{color}">{value:,}</text>')
    svg.append(f'<text x="{x}" y="110" font-size="25">{label}</text>')
svg.append('<text x="34" y="163" text-anchor="start" font-size="19" fill="#c2cee8">Weekly contributions · past year</text>')
svg.append('<text x="866" y="163" text-anchor="end" font-size="19" fill="#c2cee8">This week →</text></g>')
step = 836 / len(counts)
for i, n in enumerate(counts):
    height = 6 + 42 * (n / max(1, max(counts))) ** 0.5
    color = "#66e3c4" if n else "#516483"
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
            f'<title>{title}</title>', svg[0].splitlines()[2],
            f'<rect width="900" height="{height}" rx="18" fill="url(#bg)"/>']

parts = totals.most_common()
if len(parts) > 6:
    parts = parts[:5] + [("Other", sum(n for _, n in parts[5:]))]
palette = ['#ffd76a','#b69aff','#ff936e','#66e3c4','#93beff','#fda4cf']
colors = dict(zip(['JavaScript','CSS','HTML'],palette))
rows = max(1,(len(parts)+2)//3)
lang = card("Most used languages", 134+54*rows)
lang.append('<g font-family="Arial,sans-serif" fill="#f2f6ff"><text x="34" y="49" font-size="30" font-weight="bold">Most used languages</text><text x="866" y="47" text-anchor="end" fill="#c2cee8" font-size="19">Public code by bytes · forks excluded</text>')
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
snake = card("Contribution snake · past year",152)
for x,w in enumerate(weeks):
    for d in w["contributionDays"]:
        pos = x,d["weekday"]
        a,b = point(*pos)
        color = '#304665'
        cls = ''
        if pos in food:
            color = ['#64b6b3','#64ddc3','#94f2ca','#d5ffd8'][min(3,food[pos]-1)]
            i = route.index(pos)
            t = 100*i/(len(route)-1)
            styles.append(f'@keyframes eat{i}{{0%,{t-.3:.3f}%{{fill:{color}}}{t:.3f}%,97%{{fill:#304665}}100%{{fill:{color}}}}}.c{i}{{animation:eat{i} {duration:.3f}s linear infinite backwards}}')
            cls = f'class="c{i}"'
        snake.append(f'<rect {cls} x="{a-6:.2f}" y="{b-6}" width="12" height="12" rx="3" fill="{color}"/>')
snake.append('<style>@media (prefers-reduced-motion:no-preference){'+"".join(styles)+'}</style>')
for i in range(8,-1,-1):
    a,b = point(13-i,3)
    size = 16-i*.85
    color = '#ffd190' if not i else '#a5afff'
    snake.append(f'<g class="body" transform="translate({a} {b})" style="animation-delay:{i*duration/(len(route)-1):.4f}s"><rect x="{-size/2}" y="{-size/2}" width="{size}" height="{size}" rx="4" fill="{color}" opacity="{1-i*.06}"/>')
    if not i:
        snake.append('<g fill="#101828"><circle cx="3" cy="-3" r="1.6"/><circle cx="3" cy="3" r="1.6"/></g>')
    snake.append('</g>')
Path("snake.svg").write_text("\n".join(snake+["</svg>",""]))
