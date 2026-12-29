"""Exercise the built ledger at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.wait_for_selector("#rows article")
                assert page.is_hidden("#vendor") and page.is_hidden("#clear")
                assert page.locator('#query').bounding_box()['y'] < 350
                assert page.locator('#rows .money').first.bounding_box()['y'] < 720
                page.fill('#query','zzno-match098')
                assert 'No matching filings' in page.inner_text('#count')
                assert page.locator('#export').is_disabled()
                assert page.is_visible('#clear')
                page.fill('#query','Microsoft')
                page.press('#query','Enter')
                assert page.evaluate("document.activeElement.id==='records'")
                assert 'Microsoft' not in page.url
                assert 'query=Microsoft' in page.locator('#share').get_attribute('href')
                assert page.locator('#rows article').count()==25
                page.click('#more')
                assert page.locator('#rows article').count()==75
                page.fill('#query','')
                page.click('#refine summary')
                page.select_option("#vendor","ThinkOn")
                page.fill("#query","C-2026-2027-Q2-00919")
                page.wait_for_function("document.querySelectorAll('#rows article').length === 1")
                page.locator("#rows summary").click()
                assert "$192,894.74" in page.locator("#rows").inner_text()
                page.fill("#query","")
                page.select_option("#instrument","A")
                assert "ThinkOn" in page.locator("#vendor").input_value()
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/?tag=Copilot#compare")
                page.wait_for_selector(".bar")
                assert page.locator('#refine').evaluate('e=>e.open')
                assert "music delegation" in page.inner_text("#selection")
                page.locator("#selection a").click()
                assert "Copilot said" in page.inner_text(".answer")
                assert not page.locator('details.lesson').evaluate('d=>d.open')
                page.locator('details.lesson summary').click()
                assert 'BIGSOUND' in page.inner_text('details.lesson')
                page.locator(".action").click()
                page.wait_for_selector("#rows mark")
                assert page.inner_text("#rows mark").lower()=="copilot"
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/?tag=Azure&dept=statcan#compare")
                page.wait_for_selector("#rows article")
                page.select_option("#by","year")
                assert "2023" in page.inner_text("#bars")
                page.locator('#rows a[href*="id=000013769"]').first.click()
                page.wait_for_selector("#rows article")
                assert "$41,634,882.77" in page.inner_text("#rows")
                assert "$41,079,398.50" in page.inner_text("#rows")
                page.select_option("#metric","change")
                assert "$73,200,701.66" in page.inner_text("#bars")
                page.locator("#bars a").first.click()
                page.wait_for_selector("#rows article")
                assert page.input_value("#instrument")=="A"
                page.screenshot(path=str(screenshots / "desktop.png"))
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.route("**/contracts.*.compact.gz",lambda r:r.fulfill(status=404))
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/?tag=Copilot#compare")
                page.wait_for_selector("#bars a")
                page.set_viewport_size({"width":320,"height":850})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                with page.expect_download() as info:
                    page.locator("#export").click()
                assert "Queensland Music Network" in info.value.path().read_text()
                page.screenshot(path=str(screenshots / "mobile.png"))
                page.set_viewport_size({"width":390,"height":844})
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.wait_for_selector('#rows article')
                assert page.locator('#query').bounding_box()['y'] < 300
                assert page.locator('#rows .money').first.bounding_box()['y'] < 760
                page.fill('#query','C-2025-2026-Q4-00081')
                assert '3 institutions' in page.inner_text('#active')
                assert 'Increase · $800.15' in page.locator('#rows .money').first.inner_text()
                assert page.locator('#rows .money').first.bounding_box()['y'] < 600
                assert page.locator('#rows .record .department').all_inner_texts()[0]=='Canadian Nuclear Safety Commission'
                page.locator('#rows a[href*="ref="]').first.click()
                page.wait_for_selector('#rows .amounts')
                assert '$800.15' in page.locator('#rows .amounts').first.inner_text()
                assert page.locator('#rows .amounts').first.bounding_box()['y'] < 500
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/?dept=statcan&ref=C-2025-2026-Q4-00081#records")
                page.wait_for_selector('#rows article')
                assert page.locator('#rows details').first.evaluate('e=>e.open')
                assert '$114,835,584.43' in page.inner_text('#rows')
                assert page.locator('#rows .money').first.bounding_box()['y'] < 560
                assert page.locator('#rows a[hreflang="fr"], #rows a[href*="rechercher.ouvert.canada.ca"]').count()==1
                page.locator('#rows a[href*="id=000013769"]').first.click()
                page.wait_for_selector("#rows article")
                assert page.locator('#rows article').count()==3
                assert page.is_disabled('#dept')
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                plain=browser.new_page(java_script_enabled=False,viewport={"width":320,"height":780})
                plain.goto(f"http://127.0.0.1:{server.server_port}/example-tool/stories/statcan-azure/")
                assert '$73.2 million' in plain.inner_text('.answer')
                assert plain.locator('.answer').bounding_box()['y'] < 375
                assert plain.locator('.filings .money').first.bounding_box()['y'] < 780
                assert plain.locator('#consumption .fiscal').count()==4
                assert '$156.9M' in plain.inner_text('#consumption')
                plain.locator('#consumption summary').click()
                assert '$14,656,000' in plain.inner_text('#consumption')
                assert "$114,835,584.43" in plain.inner_text("main")
                assert plain.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                plain.close()
                assert not errors, errors
                browser.close()
            print("Browser checks passed: published records, interactive filters and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
