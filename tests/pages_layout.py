"""Responsive smoke tests. Pass a served Pages build URL."""
import sys
import shutil
from playwright.sync_api import sync_playwright

with sync_playwright() as runtime:
    browser = runtime.chromium.launch(executable_path=shutil.which('chromium'))
    for width in (360,390,768,1280):
        page = browser.new_page(viewport={"width":width,"height":900})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(sys.argv[1].rstrip("/")+"/nba.html")
        page.locator(".leaders button").first.wait_for(timeout=15000)
        for tab in ("classic","careers","players","defense","analysis","methods"):
            page.locator('nav a[href="#'+tab+'"]').click()
            page.locator("nav a[aria-current][href='#"+tab+"']").wait_for()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(width,tab)
            if tab=="classic":
                assert page.locator(".leaders tbody tr").count()==25
                page.screenshot(path=f"/tmp/court-{width}.png")
                page.locator("#query").fill("Kobe Bryant")
                page.locator(".leaders button").first.click()
                assert "Kobe" in page.locator(".curve").inner_text()
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            if tab=="methods":
                assert "Johnson" in page.locator("article").inner_text()
        page.locator("nav a[href='#current']").click()
        page.locator(".live-table tbody tr").first.wait_for()
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),width
        page.screenshot(path=f"/tmp/thisseason{width}.png")
        page.locator("#query").fill("Reaves")
        assert "Reaves" in page.locator(".live-table").inner_text()
        assert not errors,errors
        page.close()
        print(width,"passed")
    browser.close()
