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
