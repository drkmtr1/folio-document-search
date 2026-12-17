# Folio · Document intelligence

Who approves a $2,700 trip? A corporate card may cover the charge, but the travel policy still requires a director’s sign-off. Folio puts the policy, the booking checklist and the exact supporting passages side by side so an operations team can verify the answer.

**[Try the live demo ↗](https://drkmtr1.github.io/folio-document-search/)**  ·  [View source](index.html)  ·  [Inspect tests](test.py)

[![Folio showing the travel approval rule and its highlighted source](preview.webp)](https://drkmtr1.github.io/folio-document-search/)

## Try it in a minute

Download [index.html](index.html) and open it in a modern browser. The file includes the reader, search engine and six fictional business documents. It runs offline with no setup or API keys.

1. Start with **Who approves travel over $2,500?** The highlighted passage is on line 5 of *Travel & Expenses*.
2. Choose the *Booking Checklist* result to see where to attach the approval. Use the arrows to compare sources, then the citation to return to the original rule.
3. Select **Lost receipts** and use **Export notes** to save the question, ranked excerpts, document names and source lines in a plain text file.
4. Try your own example. Save the following as `Warehouse.md`, choose **Import**, then ask **Which crates need a forklift?**

```md
# Loading dock
Crates over 50 kg need a forklift.
Use bay 3 for incoming shipments.
```

## How it works

- Text stays in the browser tab. Imports automatically switch search to **My files**, keeping sample answers out of personal results. Open **Library** to browse one file, change collections or remove imports. Reloading clears the session. Downloaded notes remain on disk.
- Folio breaks each document into passages with original line numbers. It tokenizes words, normalizes common variants such as *approves* and *approval*, and ranks passages by a BM25-style score with term coverage and heading context. The highest match and up to four alternatives point back to the same text objects in the reader.
- Answers are exact excerpts. There is no generative model, server or external search service. One shared term can produce a result. The algorithm cannot resolve conflicting rules, reason about numerical thresholds or guarantee that a passage answers a question. Verify surrounding conditions in the reader.

## Inputs and limits

Use UTF-8 `.txt` or `.md` files with unique names. The library accepts 20 imports, up to 200,000 bytes and 3,000 lines per file, with a combined limit of 1,000,000 bytes. Use one paragraph per line. Long lines split into excerpts of up to 680 UTF-16 code units. Markdown headings provide context. Other markup is displayed as text. Search vocabulary is tuned for English. Images, PDFs, OCR and rich text are outside this demo.

## Browser tests

With Python 3.10+ installed, run from this folder.

```sh
python -m pip install playwright
python -m playwright install chromium
python test.py
```

Set `CHROMIUM_PATH` to use an existing Chromium executable. Tests check source navigation, ranking, missing matches, file isolation, input validation, inert HTML, exports, responsive layouts and absence of HTTP requests.

An AI-assisted portfolio demonstration with synthetic documents. All policies and financial thresholds are fictional.
