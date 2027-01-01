"""Run locally with the approved launch file staged. No network or Pages writes."""
import sys
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
sys.path.insert(0, "scripts")
from research import publish, LAUNCH
from restore_launch import DIGEST

assert hashlib.sha256(LAUNCH.read_bytes()).hexdigest() == DIGEST
schedule = dict(magic='03-01', alien='03-01', kobe='03-08', positions='03-15',
                wemby='03-22', curry='03-29', westbrook='04-05', lebron='04-26', pace='05-07')
days = sorted({(date.fromisoformat('2027-'+v)+timedelta(days=i)).isoformat()
               for v in schedule.values() for i in (-1,0,1)})
with TemporaryDirectory() as tmp:
    dest = Path(tmp)
    for day in days:
        publish(dest, day)
        html = (dest/'index.html').read_text()
        for slug, release in schedule.items():
            due = day >= '2027-'+release
            if slug in ('alien','pace'):
                path = dest/(slug+'.html')
                assert path.exists() == due, (day,slug)
                href = path.name
            else:
                href = '#'+slug
                assert (f'<template id="{slug}">' in html) == due, (day,slug)
            assert (f'href="{href}"' in html) == due, (day,href)
        if day >= '2027-03-01':
            assert '<h1>How an Alien Stole Christmas</h1>' in (dest/'alien.html').read_text()
print(len(days)*len(schedule), 'calendar checks passed')
