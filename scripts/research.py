"""Render only released features into the Pages homepage."""
from datetime import datetime
from pathlib import Path
import re
from zoneinfo import ZoneInfo

LAUNCH_DATE = "2027-03-01"
LAUNCH = Path("features/alien.html")
PACE_DATE = "2027-05-07"
PACE_CARD = """<a class="story" href="pace.html"><div class="eyebrow">May 7 · Interactive</div>
<h3>Did NBA players get better, or just faster?</h3>
<p>Compare three decades of scoring, pace and shooting efficiency. See who led TPVI Classic each year.</p></a>"""
DATES = {"magic": "2027-03-01", "kobe": "2027-03-08", "positions": "2027-03-15", "wemby": "2027-03-22", "curry": "2027-03-29", "westbrook": "2027-04-05", "lebron": "2027-04-26"}
INTRO = """<article class="lead" id="spotlight">
<div class="eyebrow">TallData research · Coming March 1, 2027</div>
<h1>How do you measure a great NBA season?</h1>
<p>Our weekly research series starts March 1. Until then, explore 75 seasons of player ratings or compare two careers side by side.</p>
<a class="read" href="nba.html#classic">Explore season leaders →</a>
</article>"""


def render(day):
    html = Path("web/index.html").read_text()
    for key, release in DATES.items():
        if day >= release:
            continue
        html, count = re.subn(f'<template id="{key}">.*?</template>', '', html, flags=re.S)
        if count != 1:
            raise ValueError(key)
        if key == "magic":
            html, count = re.subn('<article class="lead">\\s*<a href="#magic">.*?</article>', INTRO, html, flags=re.S)
        else:
            html, count = re.subn(f'<a class="story" href="#{key}">.*?</a>', '', html, flags=re.S)
        if count != 1 or f'href="#{key}"' in html:
            raise ValueError(key)
    if day >= PACE_DATE:
        marker = '<aside><h2>From the lab</h2>'
        if html.count(marker) != 1:
            raise ValueError("Missing research section")
        html = html.replace(marker, marker + PACE_CARD)
    if day >= LAUNCH_DATE and LAUNCH.is_file():
        marker = '<aside><h2>From the lab</h2>'
        if html.count(marker) != 1:
            raise ValueError("Missing research section")
        card = ('<a class="story" href="alien.html"><div class="eyebrow">March 1 · Interactive</div>'
                '<h3>' + re.search(r'<h1>([^<]+)</h1>', LAUNCH.read_text()).group(1) + '</h3>'
                '<p>Explore the numbers behind a Christmas Day win in four charts.</p></a>')
        html = html.replace(marker, marker + card)
    return front_page(html,day)

# Editorial artwork is explicit. Never infer the subject from incidental names.
PORTRAITS = {"kobe":110, "wemby":5104157, "westbrook":3468, "curry":3975, "lebron":1966}

def front_page(html, day):
    """Select only from the articles that survived the release checks."""
    if day < LAUNCH_DATE:
        return html
    stories = []
    for key, date in sorted(DATES.items(), key=lambda pair:pair[1], reverse=True):
        if date<=day:
            title=re.search(f'<template id="{key}">.*?<h2>(.*?)</h2>',html,re.S)[1]
            stories.append((key,'#'+key,title,date))
    if day>=PACE_DATE:
        stories.insert(0,('pace','pace.html','Did NBA players get better, or just faster?',PACE_DATE))
    if 'href="alien.html"' in html:
        stories.append(('alien','alien.html',re.search('<a class="story" href="alien.html">.*?<h3>(.*?)</h3>',html,re.S)[1],LAUNCH_DATE))
    key,url,title,date=stories.pop(0)
    def stamp(date):
        return datetime.fromisoformat(date).strftime('%b %d, %Y')
    def card(item):
        _,link,name,day=item
        return f'<a class="story" href="{link}"><small>{stamp(day)}</small><h3>{name}</h3></a>'
    if key in PORTRAITS:
        art=f'<img referrerpolicy="no-referrer" src="https://a.espncdn.com/i/headshots/nba/players/full/{PORTRAITS[key]}.png" alt="">'
    elif key=='magic':
        art='<img src="playmaker.svg" alt="">'
    elif key=='positions':
        art='<p>Chris Paul’s three-year peak rank</p>'+''.join(f'<div>{name} · #{n}<div style="background:#ff9256;height:10px;width:{n*2}%"></div></div>' for name,n in [('Classic',50),('By position',16)])
    else:
        import json
        values=json.loads(re.search('const data=(.*)',Path('features/pace.html').read_text())[1])
        points=' '.join(f'{i*20},{155-(r[1]-98)*6:.2f}' for i,r in enumerate(values))
        art=f'''<p>Team points per 100 possessions</p>
        <svg viewBox="0 0 500 180" role="img" aria-label="From {values[0][1]} in 2000–01 to {values[-1][1]} in 2025–26">
        <path stroke="#ffffff44" d="M0 23H500M0 80H500M0 136H500"/>
        <polyline fill="none" stroke="#ff9256" stroke-width="5" points="{points}"/>
        <g fill="white" font-size="17"><text y="110">{values[0][1]}</text><text x="498" text-anchor="end" y="27">{values[-1][1]}</text>
        <text y="176">2000–01</text><text text-anchor="end" x="500" y="176">2025–26</text></g></svg>'''
    mode='photo' if key in PORTRAITS or key=='magic' else 'graph'
    lead=f'''<article class="featured {mode}"><a href="{url}"><div class="eyebrow">Featured research · {stamp(date)}</div>
    <h1>{title}</h1>{art}<span>Read the feature →</span></a></article>'''
    cards=list(map(card,stories))
    if len(cards)<3:
        cards.append('<a class="story" href="nba.html#players"><small>Interactive</small><h3>LeBron vs. Jordan, Season by Season →</h3></a>')
    sidebar='<aside><h2>More to explore</h2>'+''.join(cards[:3])+'</aside></div>'
    rail='<h2 id="archive">More from TallData</h2><div class="archive">'+''.join(cards[3:])+'</div>' if len(cards)>3 else ''
    return html[:html.index('<article class="lead">')]+lead+sidebar+rail+html[html.index('<section id="tools"'):]


def publish(dest, day=None):
    day = day or datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    (dest / "player-cards.js").write_bytes(Path("web/player-cards.js").read_bytes())

    def article(filename, html):
        tag = '<script defer src="player-cards.js"></script>'
        (dest / filename).write_text(html.replace("</body>", tag + "</body>") if "</body>" in html else html + tag)

    if day >= LAUNCH_DATE and LAUNCH.is_file():
        article("alien.html", LAUNCH.read_text())
    elif day < LAUNCH_DATE:
        (dest / "alien.html").unlink(missing_ok=True)
    print("Eastern publication date", day)
    if day >= PACE_DATE:
        article("pace.html", Path("features/pace.html").read_text())
    article("index.html", render(day))


if __name__ == "__main__":
    import sys
    publish(Path(sys.argv[1]))
