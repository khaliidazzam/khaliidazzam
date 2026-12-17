"""Transparent, self-contained SVGs for the profile README."""
from html import escape
from pathlib import Path
from math import sin

GOLD, BLUE, VIOLET, MINT, CORAL = '#ffbd35', '#459aff', '#aa83ff', '#28cfaa', '#ff755e'
COLORS = [GOLD, BLUE, VIOLET, MINT, CORAL, '#ea72bd']


def canvas(title, height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" font-family="Arial,sans-serif" text-anchor="middle">',
            f'<title>{escape(title)}</title>',
            '''<style>.ink{fill:#293952}.muted{fill:#576679}
@media(prefers-color-scheme:dark){.ink{fill:#e6edf6}.muted{fill:#acbbd0}}</style>
<defs>
<linearGradient id="light" x2=".35" y2="1"><stop stop-color="white" stop-opacity=".46"/><stop offset=".48" stop-color="white" stop-opacity="0"/><stop offset="1" stop-color="#101134" stop-opacity=".19"/></linearGradient>
<linearGradient id="glint"><stop stop-color="white" stop-opacity=".12"/><stop offset=".32" stop-color="white" stop-opacity=".62"/><stop offset=".6" stop-color="white" stop-opacity="0"/><stop offset="1" stop-color="#13143b" stop-opacity=".2"/></linearGradient>
</defs>''']


def save(name, items):
    Path(name+'.svg').write_text('\n'.join(items+['</svg>', '']))


def label(x, y, text, size=22, weight=600, ink='class="ink"', anchor="middle"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" {ink} text-anchor="{anchor}">{escape(str(text))}</text>'


def raised(shape, color, depth=4, gloss='light'):
    return (f'<g fill="{color}"><g transform="translate(0 {depth})"><{shape}/><{shape} fill="#131436" opacity=".38"/></g>'
            f'<{shape}/><{shape} fill="url(#{gloss})"/></g>')


def trophies(awards):
    art = canvas('GitHub milestones', 166)
    for i, (title, count, unit) in enumerate(awards):
        x = 112.5+225*i
        color = [GOLD, MINT, VIOLET, CORAL][i]
        art.append(f'<g transform="translate({x} 10)">')
        art.append(f'<path d="M-20 8H-36Q-35 33-12 33M20 8H36Q35 33 12 33" fill="none" stroke="{color}" stroke-width="6" stroke-linejoin="round"/>')
        art.append(raised('path d="M-24 1H24Q23 39 5 43V53L15 58V61H-15V58L-5 53V43Q-23 39-24 1"',color,3,'glint'))
        art.append(raised('rect x="-27" width="54" height="5" rx="2.5"',color,1))
        art.append(raised('rect x="-21" y="59" width="42" height="7" rx="3"',color,3))
        art.append('<path d="M0 10L3 17L11 18L5 24L7 31L0 27L-7 31L-5 24L-11 18L-3 17Z" fill="#fffbea"/></g>')
        art += [label(x,113,title,24,700),label(x,143,f'{count:,} {unit}'+('' if count==1 else 's'),20,500,'class="muted"')]
    save('trophies',art)


def statistics(metrics, counts):
    art = canvas('GitHub statistics and weekly contributions', 182)
    for i, (n, name) in enumerate(metrics):
        color = [MINT, BLUE, VIOLET][i]
        x = i*300+150
        art += [label(x,53,f'{n:,}',50,800,f'fill="{color}"'),label(x,53,f'{n:,}',50,800,'fill="#181a44" opacity=".37"'),
                label(x,50,f'{n:,}',50,800,f'fill="{color}"'),label(x,50,f'{n:,}',50,800,'fill="url(#light)"'),label(x,85,name,22)]
    art += [label(10,127,'Weekly contributions',18,500,'class="muted"','start'),label(890,127,'This week →',18,500,'class="muted"','end')]
    for i,n in enumerate(counts):
        step = 880/len(counts)
        h = 5+29*(n/max(1,max(counts)))**.5
        shape = f'rect x="{10+i*step:.2f}" y="{168-h:.2f}" width="{step-4:.2f}" height="{h:.2f}" rx="2"'
        art.append(raised(shape,[MINT,BLUE,VIOLET][i%3],3) if n else f'<{shape} fill="#8195b5" opacity=".42"/>')
    save('stats',art)


def logo(name,color):
    if name in ('HTML','CSS'):
        mark = ('M-15-15H15L14-8H-7L-6-2H13L11 15L0 19L-11 15L-12 6H-5L-4 10L0 12L5 10L6 4H-13Z'
                if name=='HTML' else 'M-15-15H15L12 15L0 19L-11 15L-12 6H-5L-4 10L0 12L5 10L6 3H-9L-10-3H7L8-8H-14Z')
        return (raised('path d="M-28-28H28L23 22L0 29L-23 22Z"',color)
                + '<path d="M0-24H23L19 19L0 25Z" fill="white" opacity=".15"/>'
                + f'<path d="{mark}" fill="white"/>')
    initials = {'JavaScript':'JS','TypeScript':'TS','Python':'Py','Rust':'Rs','Ruby':'Rb','Kotlin':'Kt','Swift':'Sw'}.get(name,name[:3])
    return raised('rect x="-28" y="-28" width="56" height="56" rx="11"',color)+label(1,14,initials,28 if len(initials)<3 else 21,800,'fill="#191c2d"')


def languages(totals):
    parts = totals.most_common()
    rows = max(1,(len(parts)+2)//3)
    art = canvas('Most used languages by bytes of public code', 83+rows*90)
    art.append(label(10,30,'Most used languages',26,700,anchor='start'))
    art.append(label(890,29,'Public repositories · excluding forks',17,500,'class="muted"','end'))
    offset = 10
    for i,(name,n) in enumerate(parts):
        share = n/sum(totals.values())
        color = {'JavaScript':'#f7d632','HTML':'#f35a28','CSS':'#238ff2','TypeScript':'#4fafff'}.get(name,COLORS[(i+3)%len(COLORS)])
        x,y = 10+300*(i%3), 88+90*(i//3)
        art += [f'<g transform="translate({x+34} {y})">',logo(name,color),'</g>',
                label(x+80,y-2,name,min(23,310/len(name)),700,anchor='start'),
                label(x+80,y+26,f'{share:.1%}' if share>=.0005 else '<0.1%',20,500,'class="muted"','start')]
        width = 880*share
        art.append(raised(f'rect x="{offset:.2f}" y="{52+rows*90}" width="{width:.2f}" height="12" rx="2"',color,3))
        offset += width
    if not parts:
        art.append(label(450,94,'No public language data yet'))
    save('languages',art)


def arcade(weeks, current, best):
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
    step = 882/len(weeks)
    def point(x,y):
        return (9+step*(x+.5),17+16*y)
    duration = len(route)*.11
    styles = ['@keyframes crawl {']
    for i,pos in enumerate(route):
        a,b = point(*pos)
        styles.append(f'{100*i/(len(route)-1):.3f}%{{transform:translate({a:.2f}px,{b}px)}}')
    styles += ['}',f'.body{{animation:crawl {duration:.3f}s linear infinite backwards}}']
    def days(n):
        return f'{n} day' + ('' if n == 1 else 's')

    summary = f'Current streak: {days(current)}  ·  Longest streak: {days(best)}'
    art = canvas('Contribution snake · '+summary, 174)
    art.append('<defs><rect id="cell" width="13" height="13" rx="2"/><path id="shine" d="M1 2H12" stroke="white" opacity=".32"/></defs>')
    for x, week in enumerate(weeks):
        for day in week["contributionDays"]:
            pos = x,day["weekday"]
            a,b = point(*pos)
            shade = ['#548cec','#886ee5','#c569cd','#e68a69','#e7b847','#51bb91','#41abe0'][pos[1]]
            art.append(f'<g transform="translate({a-6.5:.2f} {b-6.5})">')
            art.append(f'<use href="#cell" fill="{shade}" opacity=".27"/>')
            if pos in food:
                i = route.index(pos)
                t = 100*i/(len(route)-1)
                styles.append(f'@keyframes eat{i}{{0%,{t-.25:.3f}%{{opacity:1}}{t:.3f}%,97%{{opacity:0}}100%{{opacity:1}}}}.c{i}{{animation:eat{i} {duration:.3f}s linear {-24*duration/(len(route)-1):.4f}s infinite}}')
                color = [MINT,BLUE,CORAL,GOLD][min(3,food[pos]-1)]
                art.append(f'<g class="c{i}"><use href="#cell" fill="{color}"/><use href="#shine"/><path d="M6.5 2L8 5L11 6.5L8 8L6.5 11L5 8L2 6.5L5 5Z" fill="white"/></g>')
            art.append('</g>')
    art.append('<style>@media(prefers-reduced-motion:no-preference){'+''.join(styles)+'}</style>')
    rainbow = ['#ffdf39','#ffad29','#ff7146','#ff4585','#d556ff','#8566ff','#479bff','#29dcec','#33eca2','#a7ef49']
    for i in reversed(range(len(rainbow))):
        a,b = point(13-i,3)
        size = 17 if i==0 else 15 if i<8 else 13
        delay = (i-24)*duration/(len(route)-1)
        art.append(f'<g class="body" transform="translate({a} {b})" style="animation-delay:{delay:.4f}s">')
        art.append(f'<rect x="{-size/2}" y="{-size/2}" width="{size}" height="{size}" rx="3" fill="{rainbow[i]}" stroke="#171328" stroke-width="1.25"/>')
        art.append('<path d="M-5-5H4" stroke="white" stroke-width="1.5" opacity=".65"/>')
        if not i:
            art.append('<path fill="#161429" d="M1-6h4v4H1zM1 2h4v4H1z"/>')
        art.append('</g>')
    art.append(label(450,158,'🔥 '+summary,19,600))
    save('snake',art)
