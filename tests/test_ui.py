from playwright.sync_api import sync_playwright


def test_console():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.set_default_timeout(12000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto("http://127.0.0.1:8765/")

        def hit(label):
            page.get_by_role("button", name=label, exact=True).click()

        page.get_by_text("API online", exact=False).wait_for()
        page.screenshot(path="docs/console.png")
        hit("Run agent")
        page.get_by_text("success", exact=True).wait_for()
        assert page.locator("img").count() == 1
        hit("DOM")
        assert "Atlas" in page.locator("pre").inner_text()
        page.locator("select").nth(1).select_option("crm")
        hit("Run agent")
        hit("approve")
        page.get_by_text("success", exact=True).wait_for()
        hit("Workflows")
        page.locator(".react-flow__node").first.wait_for()
        hit("+ validate")
        hit("Save v1")
        page.get_by_text("Run validated chain").click()
        hit("reject")
        page.get_by_text("URL and title verified", exact=True).wait_for()
        page.get_by_text("rejected", exact=True).wait_for()
        hit("Benchmarks")
        page.locator(".recharts-wrapper").wait_for()
        hit("Run history")
        page.locator(".row").first.click()
        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path="docs/mobile.png", full_page=True)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors
        browser.close()
