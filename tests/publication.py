"""Check the published landing page, dialogs, game rows and legacy links."""
import shutil
import sys
from playwright.sync_api import sync_playwright

url=sys.argv[1].rstrip('/')+'/'
with sync_playwright() as runtime:
    browser=runtime.chromium.launch(executable_path=shutil.which("chromium"))
    for width in (360,390,768,1280):
        errors=[]
        page=browser.new_page(viewport={"width":width,"height":950})
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url)
        page.locator('#feed details').first.wait_for()
        page.screenshot(path='/tmp/home%d.png'%width)
        def fits():
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
        fits()
        for name in ('magic','kobe','positions','wemby','curry','westbrook'):
            if not page.locator(f'template#{name}').count():
                assert not page.locator(f'a[href="#{name}"]').count()
                page.goto(url+'#'+name)
                assert not page.locator('dialog').is_visible()
                continue
            page.locator(f'a[href="#{name}"]').first.click()
            page.locator('dialog h2').wait_for()
            assert page.locator('dialog table caption:visible').count() == (2 if name == 'westbrook' else 1)
            assert page.locator('dialog tbody tr').count() >= 5
            assert page.locator('dialog').evaluate('e=>e.scrollWidth<=e.clientWidth')
            page.keyboard.press('Escape')
            page.locator('dialog').wait_for(state='hidden')
        page.locator('#scores a').first.click()
        page.locator('details[open] table').wait_for()
        fits()
        page.locator('#tools a[href="nba.html#classic"]').first.click()
        page.locator('.leaders button').first.wait_for()
        page.goto(url+'#careers')
        page.locator('#metric').wait_for()
        assert not errors,errors
        page.close()
        print(width,'passed')
    browser.close()
