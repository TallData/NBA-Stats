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
    return html


def publish(dest, day=None):
    day = day or datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    (dest / "player-cards.js").write_bytes(Path("web/player-cards.js").read_bytes())

    def article(filename, html):
        tag = '<script defer src="player-cards.js"></script>'
        (dest / filename).write_text(html.replace("</body>", tag + "</body>") if "</body>" in html else html + tag)

    if day >= LAUNCH_DATE and LAUNCH.is_file():
        article("alien.html", LAUNCH.read_text())
    else:
        (dest / "alien.html").unlink(missing_ok=True)
    print("Eastern publication date", day)
    if day >= PACE_DATE:
        article("pace.html", Path("features/pace.html").read_text())
    article("index.html", render(day))


if __name__ == "__main__":
    import sys
    publish(Path(sys.argv[1]))
