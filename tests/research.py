import sys
sys.path.insert(0, "scripts")
from research import render

for day, count in [('02-28',0), ('03-01',1), ('03-07',1), ('03-08',2),
                   ('03-14',2), ('03-15',3), ('03-21',3), ('03-22',4), ('03-28',4), ('03-29',5), ('04-01',5), ('04-04',5), ('04-05',6), ('04-06',6), ('04-25',6), ('04-26',7), ('04-27',7)]:
    html = render('2027-'+day)
    for i, key in enumerate(('magic','kobe','positions','wemby','curry','westbrook','lebron')):
        assert (f'<template id="{key}">' in html) == (i < count)
        assert (f'href="#{key}"' in html) == (i < count)
    assert html.count('<h1>') == 1
    print(day, count)

from pathlib import Path
from tempfile import TemporaryDirectory
from research import publish

with TemporaryDirectory() as tmp:
    dest = Path(tmp)
    for day in ('2027-05-06', '2027-05-07', '2027-05-08'):
        publish(dest, day)
        home = (dest / 'index.html').read_text()
        assert 'href="#lebron"' in home
        due = day >= '2027-05-07'
        assert home.count('href="pace.html"') == int(due)
        assert (dest / 'pace.html').exists() == due
        if due:
            assert 'id="leaders"' in (dest / 'pace.html').read_text()

from unittest.mock import patch
with TemporaryDirectory() as tmp:
    dest = Path(tmp)
    article = dest / "sample.html"
    with patch("research.LAUNCH", article):
        publish(dest, "2027-03-01")
        assert 'href="alien.html"' not in (dest / "index.html").read_text()
        article.write_text("<h1>Example feature</h1>")
        for date in ("2027-03-01", "2027-05-07", "2027-02-28"):
            publish(dest, date)
            due = date >= "2027-03-01"
            assert (dest / "alien.html").exists() == due
            assert (dest / "index.html").read_text().count('href="alien.html"') == int(due)

for date, mode, target in [('2027-03-08','photo','#kobe'),('2027-03-15','graph','#positions'),
                          ('2027-04-26','photo','#lebron'),('2027-05-07','graph','pace.html')]:
    page=render(date)
    assert f'class="featured {mode}"><a href="{target}"' in page
    assert page.count('href="'+target+'"')==1
    if date>='2027-04-26':
        assert page.count('class="archive"')==1
        assert page.split('<aside>')[1].split('</aside>')[0].count('class="story"')==3
