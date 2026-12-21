import sys
sys.path.insert(0, "scripts")
from research import render

for day, count in [('02-28',0), ('03-01',1), ('03-07',1), ('03-08',2),
                   ('03-14',2), ('03-15',3), ('04-01',3)]:
    html = render('2027-'+day)
    for i, key in enumerate(('magic','kobe','positions')):
        assert (f'<template id="{key}">' in html) == (i < count)
        assert (f'href="#{key}"' in html) == (i < count)
    assert html.count('<h1>') == 1
    print(day, count)
