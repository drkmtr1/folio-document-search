"""Exercise Folio in Chromium using a local file URL."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent


def run():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        page = browser.new_page(viewport={"width": 1400, "height": 950})
        page.set_default_timeout(4000)
        errors = []
        external = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda r: external.append(r.url) if r.url.startswith("http") else None)
        page.goto((ROOT / "index.html").as_uri())

        def ask(text):
            page.fill("#question", text)
            page.press("#question", "Enter")
            return page.inner_text("#answer")

        answer = page.inner_text("#answer")
        assert "department director" in answer
        assert answer == page.inner_text("mark")
        assert "Line 5" in page.inner_text("#cite")
        page.click("#next")
        assert "Booking Checklist" == page.inner_text("#page h2")
        page.click("#prev")
        assert answer == page.inner_text("mark")
        page.click("#hits button")
        assert "Booking Checklist" == page.inner_text("#page h2")
        page.click("#cite")
        assert answer == page.inner_text("mark")
        page.get_by_text("Lost receipts", exact=True).click()
        assert "signed expense declaration" in page.inner_text("#answer")
        page.get_by_text("Home office", exact=True).click()
        assert "$450" in page.inner_text("#answer")
        ask("zzzzzzzzz")
        assert page.is_disabled("#save") and not page.locator("mark").count()

        def fixture(name, data):
            return {"name": name, "mimeType": "text/plain", "buffer": data}

        text = 'Crates over 50 kg need a forklift. <img src="x" onerror="alert(1)">'
        page.set_input_files("#files", [
            fixture("Warehouse.md", ("# Dock\r\n\r\n"+text).encode()),
            fixture("Loading.txt", b"Return loaders to bay 8."),
        ])
        assert ask("forklift") == text
        assert not page.locator("img").count()
        assert "Line 3" in page.inner_text("#cite")
        with page.expect_download() as downloaded:
            page.click("#save")
        notes = downloaded.value.path().read_text("utf-8")
        assert "Warehouse.md" in notes and text in notes
        assert "bay 8" in ask("loaders")
        ask("Travel")
        assert not page.locator("mark").count()
        page.set_input_files("#files", fixture("Loading.txt", b"Other"))
        assert "Already imported" in page.inner_text("#notice")
        page.set_input_files("#files", fixture("Reject.txt", b"A"*200001))
        assert "limits" in page.inner_text("#notice")
        page.set_input_files("#files", fixture("Reject.pdf", b"test"))
        assert ".txt" in page.inner_text("#notice")
        page.click("#library")
        page.click('[aria-label="Remove Loading.txt"]')
        page.click("#clear")
        page.click("#close")
        assert answer == page.inner_text("mark")
        for width in (320, 390, 826, 1024):
            page.set_viewport_size({"width": width, "height": 844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        page.set_viewport_size({"width": 390, "height": 844})
        page.click("#cite")
        assert page.locator("mark").bounding_box()["y"] < 844
        page.click("#jump")
        assert not errors, errors
        assert not external, external
        browser.close()
        print("PASS: retrieval, citations, imports, export, isolation, layout and offline checks")


if __name__ == "__main__":
    run()
