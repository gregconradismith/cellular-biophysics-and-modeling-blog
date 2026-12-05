# Course blog pilot handoff

Prepared 5 December 2026 for Greg Conradi Smith, NSCI/APSC 351.

## Scope

A fresh public repository hosts the curated blog; the private instructor source, evergreen course site and Blackboard remain unchanged. The public pilot has 12 routes, all 24 current video links, three current unit directories and the existing assigned Lecture 19C talks link. Lecture 3 has its complete approved narration in 45 timestamped sections, the updated video opening and exact canonical TXT download. The readings pilot contains Lecture 3 citations and a link to the existing full bibliography; the remaining 23 complete study pages have not been migrated.

## Editing and validation

README.md describes the source structure and reproducible Python build. Modify the catalog once to change a video URL. Rebuild and run scripts/check_site.py; inspect representative desktop/mobile pages before publication. GitHub Actions builds and checks main before deploying dist/ to Pages; pull requests only build/check. Action references are pinned to verified official tag commit SHAs; Python Markdown is pinned in requirements.txt.

Local checks passed: 12 routes, 343 internal HTML references, 24 unique video IDs, all 45 canonical transcript sections and exact TXT bytes, manifest hashes and XML parsing. Browser observations are in docs/browser-review.json. The mobile footer width inherited from the legacy theme was reset to prevent overflow. The mobile menu was expanded and its Videos link opened the catalog. The embedded Lecture 3 player advanced and displayed the textbook-cover opening. Search for efflux returned the Lecture 3 study page.

## Public boundary

No reading/slide PDFs, private production media, voice inputs, student records or assessments are copied. Blackboard links use existing access. Theme/font and book-artwork provenance are recorded in theme/CREDITS.md and docs/provenance.json. No old private repository history is carried into this fresh repository. No email, comments or subscription form is implemented; the update feed is RSS.

## Publication

Target: https://gregconradismith.github.io/cellular-biophysics-and-modeling-blog/
Repository: https://github.com/gregconradismith/cellular-biophysics-and-modeling-blog

Publication is being configured; verify a successful Pages workflow and live bytes before reporting the pilot as live.
