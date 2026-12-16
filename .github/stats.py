import json
import subprocess
from pathlib import Path

query = """query {
  user(login:"khaliidazzam") {
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions weeks { contributionDays { contributionCount } } }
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
