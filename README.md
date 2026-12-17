# Folio · Document intelligence

Who approves travel over $2,500? Folio locates the director’s sign-off rule and the booking checklist, highlights each passage in its source and lets an operations team collect both citations in one notebook.

**[Try the live demo ↗](https://drkmtr1.github.io/folio-document-search/)**  ·  [View source](index.html)  ·  [Inspect tests](test.py)

[![Folio showing the travel approval rule and its highlighted source](preview.webp)](https://drkmtr1.github.io/folio-document-search/)

## Try it in a minute

Download [index.html](index.html) and open it in a modern browser. The file includes the reader, search engine and six fictional business documents. It runs offline with no setup or API keys.

1. Start with **Who approves travel over $2,500?** The highlighted passage is on line 5 of *Travel & Expenses*.
2. Click **Save** in the source reader. Open the *Booking Checklist* result to see where to attach the approval and save that passage too.
3. Search for `"corporate card limit"` and save the line showing $3,000. Open **Notebook** to compare all three citations, reopen any excerpt or download the collection as plain text. **Export notes** exports just the current search results.
4. Try `travel insurance`. The sample library mentions travel without covering insurance, so Folio returns no excerpts.
5. Try your own example. Save the following as `Warehouse.md`, choose **Import**, then ask **Which crates need a forklift?**

```md
# Loading dock
Crates over 50 kg need a forklift.
Use bay 3 for incoming shipments.
```

## How it works

- Text stays in the browser tab. Imports automatically switch search to **My files**, keeping sample answers out of personal results. Open **Library** to browse one file, change collections or remove imports. Reloading clears the session. Downloaded notes remain on disk.
- Put a phrase in double quotes to require its literal wording, ignoring case. Combine phrases and keywords, for example `"ten business days" expense report`. Each eligible passage must contain every quoted substring and every remaining content term after normalization. Common filler words drop out. A small English vocabulary groups variants such as *approves* and *approval*.
- Folio ranks eligible passages using BM25-style term weights, heading context and a boost for adjacent words in query order. The reader shows up to five excerpts with their original line numbers. Select a citation to open its full source.
- The notebook spans collections. Removing an imported file also removes its saved passages. Export before closing the tab and check for sensitive excerpts before sharing.
- Folio retrieves text without a generative model. Strict matching can miss paraphrases or information split across paragraphs. Shorten the query to keywords if needed. A match cannot establish that the policy applies to your situation. Folio does not evaluate thresholds, contradictions, dates or eligibility. A search for $2,700 cannot infer a rule from the phrase “over $2,500.”

## Retrieval checks

The [test fixtures](test.py) cover the six synthetic documents. In a Chromium run, the first result matched the expected document and physical line for **17 of 17** examples. **15 of 15** negative controls returned no matching passage. Examples include an unsupported policy topic, reversed quoted words and a dollar figure absent from the text. These small development checks measure regression behavior only. Results on other document sets will vary.

## Inputs and limits

Use UTF-8 `.txt` or `.md` files with unique names. The library accepts 20 imports, up to 200,000 bytes and 3,000 lines per file, with a combined limit of 1,000,000 bytes. Use one paragraph per line. Long lines split into excerpts of up to 680 UTF-16 code units. Markdown headings provide context. Other markup is displayed as text. Search vocabulary is tuned for English. Images, PDFs, OCR and rich text are outside this demo.

## Browser tests

With Python 3.10+ installed, run from this folder.

```sh
python -m pip install playwright
python -m playwright install chromium
python test.py
```

Set `CHROMIUM_PATH` to use an existing Chromium executable. Tests check citation navigation, exact phrases, missing matches, import isolation, inert HTML, notebook retention and cleanup, both text exports, responsive layouts and absence of HTTP requests during local use.

An AI-assisted portfolio demonstration with synthetic documents. All policies and financial thresholds are fictional.
