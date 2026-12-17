# Folio · Document intelligence

A travel policy says who signs off. A separate checklist says where to attach the approval. Can a reviewer verify both without hunting through the files?

**[Try the live demo](https://drkmtr1.github.io/folio-document-search/)** · **[See the sample cited brief](https://drkmtr1.github.io/folio-document-search/example.html)** · [Source](index.html) · [Tests](test.py)

Select **Compare sources** to read both excerpts in context. Save them together and add notes in the notebook. The original wording stays visible alongside each note.

The example pairs two passages from fictional documents with source names, line numbers and separate reviewer notes.

*AI-assisted portfolio demo using synthetic data. Files are processed in your browser.*

[![Folio showing the travel approval rule and its highlighted source](preview.webp)](https://drkmtr1.github.io/folio-document-search/)

## Try it in a minute

Download [index.html](index.html) and open it in a modern browser. The file includes the reader, search engine and six fictional business documents. It runs offline with no setup or API keys.

1. Start with **Who approves travel over $2,500?** The highlighted passage is on line 5 of *Travel & Expenses*.
2. Choose **Compare sources**. Read the rule beside the booking checklist, toggle nearby passages for context, then **Save both matches**. Only the two highlighted matches go into the notebook. If there are more hits, use either selector to change the pair.
3. Search for `"corporate card limit"` and save the line showing $3,000. Open **Notebook**, enter a title and add notes beside any excerpts. Choose **Download HTML brief**. Open the downloaded file in a browser and use Print to create a PDF. The brief includes three citations and separates your interpretation from each quotation.
4. Try `travel insurance`. The library mentions travel without covering insurance, so Folio returns no excerpts. Select the suggested search for travel alone, see the omitted term, then restore the original question. Try `corporate card cap` to explore alternate wording.
5. Try your own example. Save the following as `Warehouse.md`, choose **Import**, then ask **Which crates need a forklift?**

```md
# Loading dock
Crates over 50 kg need a forklift.
Use bay 3 for incoming shipments.
```

## What you can take away

| Action | Contents |
| --- | --- |
| **Export notes** under the search box | Up to five passages for the current query, with original line numbers. |
| **Plain text** in Notebook | Saved passages across searches, source names, line references, queries and your optional notes. |
| **Download HTML brief** in Notebook | A standalone, printable document with per-source labels, excerpts and separate annotations. No scripts, fonts to download or external dependencies. |

The HTML file contains only the selected excerpts and their metadata, including searches, source file names and user notes. It does not embed the complete library. Inspect every export for confidential material before sharing. Keep the source documents for verification.

## How it works

- Text stays in the browser tab. Imports automatically switch search to **My files**, keeping sample answers out of personal results. Open **Library** to browse one file, change collections or remove imports. Reloading clears the session. Downloaded notes remain on disk.
- Put a phrase in double quotes to require its literal wording, ignoring case. Combine phrases and keywords, for example `"ten business days" expense report`. Each eligible passage must contain every quoted substring and every remaining content term after normalization. Common filler words drop out. A small English vocabulary groups variants such as *approves* and *approval*.
- When strict retrieval fails, Folio can suggest alternate wording from a small dictionary, a unique one-edit spelling correction or a shorter search grounded in the active collection. The suggestions display normalized terms and only run if selected. Quoted phrases and numeric terms stay required. A revised search can answer a different question. Verify the source before relying on it.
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

Set `CHROMIUM_PATH` to use an existing Chromium executable. Tests check citation navigation, context comparison, suggested searches, import isolation, notebook cleanup and both text exports. They reopen a generated HTML brief, check excerpts, source references, print styling and mobile layout, and verify that input containing HTML tags stays inert. The local run also checks for HTTP requests.

All policies and financial thresholds are fictional.
