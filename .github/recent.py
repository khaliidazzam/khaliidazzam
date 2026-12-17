"""Refresh the public repository cards and the delimited activity list."""
import json
import re
import subprocess
from datetime import date
from html import escape
from pathlib import Path
from collections import defaultdict

start,end="<!-- recent:start -->","<!-- recent:end -->"
path=Path("README.md")
readme=path.read_text()
if start not in readme and end not in readme:
    raise SystemExit(0)

login = "khaliidazzam"
def api(path):
    return json.loads(subprocess.check_output(["gh", "api", path]))

def pin(filename, title, detail, stack, color, repo):
    stars = repo["stargazers_count"]
    forks = repo["forks_count"]
    Path(filename).write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" width="440" height="162" viewBox="0 0 440 162">
<title>{escape(title)} · {escape(detail)}</title>
<defs><linearGradient id="bg" x2="1" y2=".4"><stop stop-color="#101828"/><stop offset="1" stop-color="#20345a"/></linearGradient></defs>
<rect width="440" height="162" rx="16" fill="url(#bg)"/>
<g fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round">
<path d="M24 44V26q0-3 3-3h15v22H27a3 3 0 0 1 0-6h15M30 23v9l3-2 3 2v-9"/>
<path d="M393 44l18-18m-14 0h14v14"/></g>
<g font-family="Arial,sans-serif">
<text x="56" y="43" font-size="23" font-weight="bold" fill="{color}">{escape(title)}</text>
<text x="24" y="84" font-size="18" fill="#f2f6ff">{escape(detail)}</text>
<circle cx="30" cy="129" r="6" fill="{color}"/>
<g font-size="16" fill="#c2cee8"><text x="45" y="135">{escape(stack)}</text>
<text x="414" y="135" text-anchor="end">{stars:,} star{'s' if stars!=1 else ''}   ·   {forks:,} fork{'s' if forks!=1 else ''}</text></g></g></svg>
""")

items = []
def add(stamp, summary, url):
    day = date.fromisoformat(stamp[:10])
    items.append((stamp, f"- {day:%b %d, %Y} · [{summary}](https://github.com/{url})"))

repos = api(f"users/{login}/repos?type=owner&sort=pushed&per_page=100")
public = {r["name"]:r for r in repos if not r["private"] and not r["fork"]}
pin("pin-crud.svg","CRUD · Product Manager","Manage and search products in the browser.","JavaScript","#ffd190",public["CRUD"])
pin("pin-profile.svg","khaliidazzam","My profile, stats and contribution animations.","GitHub Actions","#66e3c4",public[login])

for repo in list(public.values())[:10]:
    name = repo["full_name"]
    try:
        commits = api(f"repos/{name}/commits?author={login}&per_page=100")
    except subprocess.CalledProcessError as exc:
        if b"Git Repository is empty" in exc.output:
            continue
        raise
    groups = defaultdict(list)
    for commit in commits:
        if (commit.get("author") or {}).get("login") != login:
            continue
        stamp = commit["commit"]["author"]["date"]
        groups[stamp[:10]].append((stamp,commit))
    for group in groups.values():
        stamp, latest = max(group,key=lambda pair:pair[0])
        title = latest["commit"]["message"].splitlines()[0].strip()
        title = re.sub(r"[^\w .,!?+:/’–-]", "", title).replace("https://","").replace("http://","")
        if len(title)>65:
            title=title[:64].rsplit(" ",1)[0]+"…"
        count = len(group)
        suffix = f" (+{count-1} more)" if count>1 else ""
        add(stamp, f"{repo['name']} · {title or 'Updated files'}{suffix}", f"{name}/commit/{latest['sha']}")

for event in api(f"users/{login}/events/public?per_page=100"):
    name=event["repo"]["name"]
    if not re.fullmatch(r"[\w.-]+/[\w.-]+",name) or not event["public"]:
        continue
    kind=event["type"]
    payload=event["payload"]
    stamp=event["created_at"]
    if kind=="WatchEvent":
        add(stamp,f"Starred {name}",name)
    elif kind=="PublicEvent":
        add(stamp,f"Made {name} public",name)
    elif kind in ("IssuesEvent","PullRequestEvent") and payload.get("action") in ("opened","closed","reopened"):
        pr=kind=="PullRequestEvent"
        number=payload.get("number") or payload.get("issue",{}).get("number")
        if isinstance(number,int):
            label="pull request" if pr else "issue"
            add(stamp,f"{payload['action'].capitalize()} {label} {name} #{number}",f"{name}/{'pull' if pr else 'issues'}/{number}")

before,rest=readme.split(start)
_,after=rest.split(end)
lines=[line for _,line in sorted(items,reverse=True)[:5]]
path.write_text(before+start+"\n"+("\n".join(lines) or "No recent public activity.")+"\n"+end+after)
