# Cellular Biophysics and Modeling course blog

[Open the course blog](https://gregconradismith.github.io/nsci-apsc351-cellular-biophysics-and-modeling-blog/).

Public course blog for **NSCI/APSC 351**, Greg Conradi Smith, William & Mary. The shared Hemingway Rewritten menu has Home, Unit 1, Unit 2, Unit 3 and Resources dropdowns, matching the other course blogs.

All 24 narrated lectures have a permanent study page with their current YouTube video, exact production slides PDF, reading citations with DOI and private PDF links, approved slide-linked transcript, and canonical TXT download. The site also provides three unit directories, a combined readings bibliography, models/games, local transcript search, RSS, sitemap and a 404 page. The assigned Lecture 19C Sherman and Connors talks remain on Blackboard.

## Editing

- `content/lectures.json`: IDs, titles, units, YouTube IDs, study routes, slide PDFs and Blackboard resource links. Change a video once here.
- `content/resources.json`: per-lecture reading citations, core/required-summary/recommended groups, DOI links, full-paper PDFs and reading-summary PDFs. Use `public_full_text_url` for a verified public original while retaining assigned PDFs. When a retained DOI identifies another edition, give it an explicit `doi_label` and `doi_description`. Each entry has a permanent `reading_id` used by citation search links. Keep it when editing/reordering an entry; give new entries a unique ID.
- `content/bibliography.json`: stable work IDs, author sorting and complete reading-ID membership for the author view. Keep chapters and editions separate; retain IDs when editing. Course summaries and alternate copies belong with their source work. Entries without a named author appear by title.
- `content/transcripts/`: canonical narration and sanitized section data. Keep scientific spelling and approved wording.
- `content/pages/*.md`: course and models prose. Readings are generated from resources.json.
- `content/posts/*.md`: course updates; current post metadata is in scripts/build.py.
- `templates/page.html`: shared page structure and sidebar. The catalog generates the menu in scripts/build.py.
- `theme/assets/course.css` and `course.js`: shared-theme overrides, keyboard/mobile dropdowns and browser-local search.
- `docs/`: provenance, import fingerprints and validation records.

`dist/` is generated and ignored. Requires Python 3.11 or newer:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build.py
.venv/bin/python scripts/check_site.py
python3 -m http.server 8766 --bind 127.0.0.1 --directory dist
```

The optional `scripts/import_published_transcripts.py --source-root /path/to/cbm-nsci351` updates the explicitly selected published narration from the private instructor checkout. It verifies publication hashes, video IDs and timing sequences and exports no raw media. A normal site build requires only this public repository and the pinned Python dependency.

## Publication and checks

Pushes to main build/check then deploy the checked output through GitHub Actions. Pull requests build/check without deploying. Verify the Actions result and live pages. Local checks cover every transcript paragraph, timestamp and exact downloadable TXT, all internal HTML/CSS links and fragments, resource links, asset hashes, XML and the public-file boundary. Inspect representative desktop/mobile pages as well.

## Private PDFs

Individual slide and reading PDFs link to the existing [private PDF companion](https://github.com/gregconradismith/nsci-apsc351-cellular-biophysics-and-modeling-private). Current additions are under docs/wp-content/uploads/2026/12/ there, with per-lecture indexes and a checksum manifest. Existing archive paths are reused for available readings. GitHub access remains necessary; Blackboard retains current assignment instructions and highlighted excerpts. Required-summary labels for 20A and 21 follow the course reading guides. Related full articles are listed as recommended; 20B recommendations do not create a new required assignment.

This public repository contains no reading/slide PDFs, voice inputs, production media, assessments, answer keys, rosters, student records or private history. The private companion stays private. The older evergreen course site and Blackboard content are unchanged. RSS is available; comments and email subscriptions are not implemented.

## Student PDFs and caption editing

Each lecture links to Blackboard for student PDF access and also retains individual private GitHub PDF links for readers with separate repository access. Fall 2026 syllabus and calendar links are in the Home menu. The reading catalog follows the live Blackboard required/optional groups, including annotated and unannotated copies. Complete English caption sources are in `content/captions/`; edit those SRT files and rebuild to update downloadable copies. YouTube caption publication remains a separate explicit action. See `HANDOFF.md` for the reading audit and provenance.

## Browsing filters

Models & Games is grouped by unit and lecture order; preserve all existing tool destinations when reorganizing it. Search result types distinguish the 25 lecture/talk entries, 158 reading/resource citations and 998 transcript passages. Search query, unit and type use the URL parameters `q`, `unit` and `type`.

The reading-index checkbox filters only existing core/required groups from `content/resources.json`; it does not redefine assignments or affect individual lecture-page reading lists. `?required=1` restores this view. Direct links to optional citation fragments reveal the full bibliography so their targets remain visible. Without JavaScript the entire bibliography is shown.

Search submissions and filter changes create distinct browser-history entries; Back/Forward restores the query, unit, result type and results. Transcript results retain the query in their destination URL. Only narration paragraphs in the opened passage receive literal term highlights; the shared Unicode matcher preserves scientific spelling, punctuation, accents and superscripts. Canonical HTML text, TXT/SRT downloads, timestamps and navigation are unchanged.

Transcript timestamps use documented embedded-player start/autoplay parameters after a normal click, retain a timestamped YouTube link for fallback/modified clicks, and expose a return link to the selected passage beside the player. The initial page load does not autoplay. Search-loading failures clear any unusable cached index, offer Retry using the current query/filters, and link directly to lectures/readings. Mobile navigation uses explicit submenu state rather than sticky touch hover.

The reading index also accepts `unit=1`, `unit=2` or `unit=3`, combined with `required=1`. It filters lecture sections and the matching lecture selector, preserves assignment categories, and reveals direct citation targets by selecting their unit when needed. Search excerpts expand to whitespace boundaries so scientific terms, accents and Unicode are not clipped.

## External-link audit

After building, run `python scripts/audit_external_links.py --output /tmp/cbm-external-links.json`. The standard-library audit requests external anchor destinations with bounded concurrency/timeouts and reads only a short response prefix. It ignores fragment offsets and deduplicates YouTube timestamps for requests, while preserving original links and source-page references in the report. It does not edit destinations.

Known private GitHub, Blackboard and W&M proxy routes are recorded as requiring access rather than checked anonymously. Public HTTP 404/410 are reported as broken; HTTP 403, rate limits, server failures and network errors are separate review categories. Redirect destinations/chains are recorded. A reachable metadata page does not verify student full-text access. Reports stay outside `dist/`; the audit does not gate Pages publication on transient external services. CI runs `scripts/check_external_audit.py` offline to verify these distinctions.

Reading search results show a single complete, highlighted citation and its unit/category. Transcript results retain context excerpts. The author bibliography is linked from Readings and Resources; it reuses the permanent reading destinations rather than adding duplicate search hits.

The author bibliography has a browser-local author/title filter with shareable `?q=` URLs, visible counts, Clear filter and bookmark recovery. It requires no search service; without JavaScript the complete list remains visible. Search labels external games/tools/videos as Resources and uses a combined Readings & resources filter, retaining the same indexed IDs and original assignment categories.

Interior pages use a compact masthead only at phone widths (600px or less); homepage artwork, desktop mastheads and shared menus remain intact. Print the current Readings/Bibliography selection using the browser's Print command. Printed lists identify the active unit/required or author/title selection and entry count; without JavaScript they identify the complete static list. Interactive filters and jump menus are omitted, and citations avoid page breaks where practical.

Every page has a distinct description derived from existing catalog titles/course information and matching Open Graph title/description, canonical URL and the existing public banner image. Homepage browser title identifies the course and NSCI/APSC 351. Reading/source links retain their compact visible labels and existing tooltips, while accessible names append the relevant citation on study, reading and author-bibliography pages. Both reading filters include Print / Save PDF buttons; these open browser printing for the current selection and are hidden with inactive controls without JavaScript. Social clients may cache or choose their own preview snippets.
