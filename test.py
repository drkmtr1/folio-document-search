"""Exercise Folio in Chromium using a local file URL."""
import os
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent


# Fixed illustrative cases against the six built-in documents.
# Expected outputs are exact filename and physical line, not result substrings.
CASES = [
    ("Who approves travel over $2,500?", "Travel & Expenses", 5),
    ("What if I lose a receipt?", "Travel & Expenses", 12),
    ("Can I book business class?", "Travel & Expenses", 8),
    ("hotel allowance", "Travel & Expenses", 9),
    ('"international trips" itinerary', "Travel & Expenses", 6),
    ('"ten business days" expense report', "Booking Checklist", 5),
    ("refunds unused tickets", "Booking Checklist", 6),
    ("Who do I notify for a lost card?", "Corporate Cards", 7),
    ("temporary card increase", "Corporate Cards", 2),
    ("home office allowance", "Equipment Requests", 2),
    ("return equipment project ends", "Equipment Requests", 6),
    ("vendor intake form", "Vendor Onboarding", 2),
    ('"purchase order" software', "Vendor Onboarding", 4),
    ("venue deposit approval", "Event Planning", 2),
    ("catering quantities", "Event Planning", 4),
    ("corporate card limit", "Corporate Cards", 2),
    ("How do I get a refund for unused tickets?", "Booking Checklist", 6),
]
NEGATIVES = [
    "travel insurance",
    "expense cryptocurrency",
    "dental allowance",
    "department director salary",
    "travel over $7,800",
    '"home office catering"',
    '"approval written"',
    '"budget owner" parking',
    '"travel over $2,500" taxicab',
    "who is it",
    "Is travel insurance included for pets?",
    "Who approves dinosaur adoption?",
    "What is the travel allowance for lunar missions?",
    "Who approves $2,700 travel?",
    "What if a stolen vehicle was recovered during travel?",
]


def benchmark(page):
    correct = 0
    rejected = 0
    for query, title, line in CASES:
        match = page.evaluate("q => rank(q).map(p => [p.doc.title,p.line])", query)
        if match and match[0] == [title, line]:
            correct += 1
        else:
            print("Unexpected result", query, match)
    for query in NEGATIVES:
        if not page.evaluate("q => rank(q).length", query):
            rejected += 1
        else:
            print("Unexpected hit", query)
    print(f"Retrieval fixtures: {correct}/{len(CASES)} first citations, "
          f"{rejected}/{len(NEGATIVES)} negative controls rejected")
    assert correct == len(CASES) and rejected == len(NEGATIVES)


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

        def load_brief():
            with page.expect_download() as export:
                page.click("#exportBrief")
            assert export.value.suggested_filename == "folio-brief.html"
            html = export.value.path().read_text("utf-8")
            assert html.startswith("<!doctype html>")
            brief = browser.new_page()
            brief.set_default_timeout(3000)
            brief.on("pageerror", lambda error: errors.append(str(error)))
            brief.on("request", lambda request: external.append(request.url))
            brief.set_content(html)
            assert not brief.locator("script,img,iframe,link,form,object").count()
            assert brief.locator('meta[http-equiv="Content-Security-Policy"]').count() == 1
            return brief

        benchmark(page)
        answer = page.inner_text("#answer")
        assert "department director" in answer
        assert answer == page.inner_text("mark")
        assert "Line 5" in page.inner_text("#cite")
        page.click("#compare")
        assert page.locator("#panels .focus").count() == 2
        assert page.locator("#panels .focus p").first.inner_text() == answer
        assert "attach the director" in page.locator("#panels .focus p").last.inner_text()
        assert page.locator("#panels .passage").count() > 2
        page.uncheck("#context")
        assert page.locator("#panels .passage").count() == 2
        page.locator("#panels .cite").last.click()
        assert "Booking Checklist" == page.inner_text("#page h2")
        page.click("#prev")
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
        ask("approval")
        page.click("#compare")
        page.locator("#panels select").last.select_option("3")
        assert page.locator("#panels select").first.locator('option[value="3"]').is_disabled()
        assert page.locator("#panels .focus p").last.inner_text() == page.evaluate("hits[3].text")
        page.click("#closeCompare")
        ask("zzzzzzzzz")
        assert not page.is_visible("#compare")
        assert page.is_disabled("#save") and not page.locator("mark").count()

        # Recovery stays separate from ranking, and never silently changes the query.
        ask("travel insurance")
        assert not page.is_visible("#clip") and page.is_disabled("#save")
        assert "Leaves out · insurance" in page.inner_text("#recovery")
        page.locator("#recovery button").first.click()
        assert page.input_value("#question") == "travel"
        assert "Original question — travel insurance" in page.inner_text("#recovery")
        page.click("#recovery button")
        assert page.input_value("#question") == "travel insurance"
        assert page.is_disabled("#save")
        ask("corporate card cap")
        assert "cap → limit" in page.inner_text("#recovery")
        page.locator("#recovery button").first.click()
        assert "$3,000" in page.inner_text("#answer")
        ask('“home office” allowannce')
        assert page.locator("#recovery button").first.inner_text() == '"home office" allowance'
        page.locator("#recovery button").first.click()
        assert "$450" in page.inner_text("#answer")
        for query in ('"dental allowance" office', "travel not covered", "travel over $7,800"):
            ask(query)
            assert not page.is_visible("#recovery")
        assert "eight hours" in ask("What flights qualify for business class?")
        assert "$3,000" in ask("corporate card limit")
        assert "thresholds" in ask("Who approves $2,700 travel?")
        assert "No source selected" in page.inner_text("#page")
        assert not page.is_visible("#clip")
        assert not page.locator("mark").count()
        assert "paired quotation" in ask('"half phrase')
        assert "budget owner" in ask('“budget owner” intake')
        assert "temporary increase" in ask('"CORPORATE CARD LIMIT"')
        page.click("#clip")
        assert "unused tickets" in ask("How do I get a refund for unused tickets?")
        page.click("#clip")
        assert page.inner_text("#bookCount") == "2"
        page.click("#openBook")
        assert page.locator("#clippings article").count() == 2
        page.fill("#briefTitle", "Finance desk · Travel")
        annotation = "Review the monthly cap separately.\nConfirm the balance."
        page.locator("#clippings textarea").first.fill(annotation)
        page.click("#closeBook")
        page.click("#openBook")
        assert page.locator("#clippings textarea").first.input_value() == annotation
        brief = load_brief()
        assert brief.title() == "Finance desk · Travel"
        assert brief.locator("article").count() == 2
        assert brief.locator(".note p").all_text_contents() == [annotation]
        assert brief.locator("aside h2").all_text_contents() == ["Corporate Cards", "Booking Checklist"]
        assert brief.locator("aside small").all_text_contents() == [
            "Line 2 · Synthetic sample", "Line 6 · Synthetic sample"
        ]
        assert brief.locator("blockquote").all_text_contents() == page.locator("#clippings article p").all_text_contents()
        assert "refund for unused tickets" in brief.locator(".query").last.inner_text()
        brief.emulate_media(media="print")
        assert brief.evaluate("getComputedStyle(document.querySelector('article')).breakInside") == "avoid"
        brief.emulate_media(media="screen")
        brief.set_viewport_size({"width": 320, "height": 700})
        assert brief.evaluate("document.documentElement.scrollWidth <= innerWidth")
        brief.close()
        with page.expect_download() as exported:
            page.click("#downloadBook")
        book = exported.value.path().read_text("utf-8")
        assert annotation in book
        assert "Corporate Cards · Line 2" in book and "$3,000" in book
        assert "Booking Checklist · Line 6" in book and "unused tickets" in book
        assert "How do I get a refund for unused tickets?" in book
        page.locator("#clippings .cite").first.click()
        assert "$3,000" in page.inner_text("mark")
        assert page.inner_text("#label").lower() == "saved passage"
        page.click("#clip")
        assert page.inner_text("#bookCount") == "1"
        page.click("#openBook")
        page.locator("#clippings button.small").click()
        assert page.is_disabled("#downloadBook") and page.is_disabled("#exportBrief")
        assert page.input_value("#briefTitle") == ""
        assert page.evaluate("annotations.size") == 0
        page.click("#closeBook")

        def fixture(name, data):
            return {"name": name, "mimeType": "text/plain", "buffer": data}

        text = 'Crates over 50 kg need a forklift. <img src="x" onerror="alert(1)">'
        page.set_input_files("#files", [
            fixture("Warehouse.md", ("# Dock\r\n\r\n"+text).encode()),
            fixture("Loading.txt", b"Return loaders to bay 8."),
        ])
        expect(page.locator("#filelabel")).to_have_text("(8)")
        ask("forklift insurance")
        assert "Leaves out · insurance" in page.inner_text("#recovery")
        assert "Corporate Cards" not in page.inner_text("#recovery")
        assert ask("forklift") == text
        assert not page.locator("img").count()
        assert "Line 3" in page.inner_text("#cite")
        with page.expect_download() as downloaded:
            page.click("#save")
        notes = downloaded.value.path().read_text("utf-8")
        assert "Warehouse.md" in notes and text in notes
        page.click("#clip")
        assert "bay 8" in ask("loaders")
        page.click("#clip")
        assert page.inner_text("#bookCount") == "2"
        page.click("#openBook")
        markup = '</title><script>alert(1)</script><img src="invalid">'
        page.fill("#briefTitle", markup)
        page.locator("#clippings textarea").last.fill(markup)
        brief = load_brief()
        assert brief.title() == markup
        assert brief.locator(".note p").inner_text() == markup
        assert brief.locator("blockquote").first.text_content() == text
        assert brief.locator("aside small").first.inner_text() == "Line 3 · Imported file"
        brief.close()
        page.click("#closeBook")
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
        assert page.inner_text("#bookCount") == "1"
        assert page.evaluate("annotations.size") == 0
        page.click("#clear")
        assert page.inner_text("#bookCount") == "0"
        page.click("#close")
        assert answer == page.inner_text("mark")
        for width in (320, 390, 826, 1024):
            page.set_viewport_size({"width": width, "height": 844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
            assert page.evaluate("document.querySelector('.tools').scrollWidth <= document.querySelector('.tools').clientWidth"), width
        page.set_viewport_size({"width": 390, "height": 844})
        page.click("#cite")
        assert page.locator("mark").bounding_box()["y"] < 844
        page.click("#jump")
        page.click("#compare")
        assert not page.is_checked("#context")
        assert page.evaluate("document.querySelector('#comparison').scrollWidth <= document.querySelector('#comparison').clientWidth")
        page.click("#savePair")
        assert page.inner_text("#bookCount") == "2"
        page.click("#savePair")
        assert page.locator("#clippings article").count() == 2
        page.click("#closeBook")
        page.reload()
        page.click("#clip")
        page.click("#openBook")
        assert page.is_visible("#downloadBook") and page.is_visible("#exportBrief")
        assert page.evaluate("document.querySelector('#notebook').scrollWidth <= document.querySelector('#notebook').clientWidth")
        page.locator("#clippings .cite").click()
        assert page.inner_text("mark") == answer
        page.reload()
        assert page.inner_text("#bookCount") == "0"
        assert not errors, errors
        assert not external, external
        browser.close()
        print("PASS: citations, comparison, query recovery, notebook, standalone brief, "
              "inert markup, imports, mobile, print styling and offline checks")


if __name__ == "__main__":
    run()
