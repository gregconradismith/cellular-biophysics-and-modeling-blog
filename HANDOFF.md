# Course blog handoff

Updated 5 December 2026.

## Completed expansion

All 24 current narrated lectures now have permanent study pages: embedded YouTube video and direct watch link, exact production-slide PDF in the existing private course companion, core/required-summary and recommended reading lists with DOI/private PDF links, complete canonical narration in 998 timestamped sections and exact TXT downloads. Lecture 3 retains its original pilot URL. The existing Lecture 19C Sherman and Connors talks remain linked through Blackboard.

The menu now uses the shared Hemingway course-blog format: Home, Unit 1, Unit 2, Unit 3 and Resources, with uppercase links, slash separators, desktop dropdowns and a mobile toggle. Unit dropdowns open individual lecture pages. This follows Greg's explicit request to use the menu bar and private reading links the same way as his other course blogs.

The 36-route site includes the combined readings bibliography, video library, unit directories, models/games, search across all narration, course update, RSS, sitemap and 404 page. README.md describes editable source and build/deployment steps. The importer verifies each canonical manuscript against its current publication hash and pairs every section with the actual with-opening timeline; offsets are not assumed to be uniform.

## Source fidelity and access

Canonical narration wording and scientific spelling are unchanged. No new explanatory caveats or assigned readings were invented. Core reading groups come from the existing course pages and current source maps. Required-summary labels for 20A and 21 follow the course reading guides; full articles are recommended. 20B recommendations do not assign new required reading. DOI matches were checked from PDF title pages or publisher/PubMed title records; mismatched Crossref results were rejected. Current assignment instructions and highlighted selections remain in Blackboard.

The public repository contains citations, URLs and selected narration, not reading/slide PDFs or production media. All PDF links target the existing private cellular-biophysics-and-modeling-private companion. Existing permissions remain necessary. The instructor repository and evergreen public course site are unchanged.

## Private PDF publication

Private companion commit: 20cbf5ee52477b5ea1fb066b99099381fa4d94c7. Added 65 PDFs, 311601741 bytes: all 24 production slide decks, primer chapters/preface, required summaries and missing recommended readings. Existing archive PDFs are reused. The additions live under docs/wp-content/uploads/2026/12/; per-lecture indexes are docs/_materials/course-blog-lecture-*.md. The private source manifest records origin paths and SHA-256 values.

Verified every new PDF's local SHA-256 and remote Git blob SHA/size, and all 120 individual PDF link targets against the authenticated remote tree. Private repository visibility remains private; local/tracking/live main match. See docs/private-pdf-verification.json. No private Pages hosting or access grants were added.

## Validation and publication

All-page validation passes: 36 routes, 2993 local HTML references, 24 unique current videos, 24 full study pages, 998 exact manuscript sections and timestamp links, exact canonical downloads, source asset fingerprints, XML feeds and no public PDFs. The browser review confirmed desktop keyboard dropdowns and a 390-pixel mobile menu leading from Unit 2 to Lecture 9; Lecture 21 showed required summaries and optional full-paper links. See docs/browser-review-expanded.json.

Expanded publication verified: source commit 13845c5ace0aba1d7d0f5d399ffbd11da6f5180e; workflow 47586909810 completed both build and deploy successfully. All 90 live files returned HTTP 200 and matched the checked local build byte for byte. Live Lecture 21 displayed the required summaries, DOI links and private PDF links. Its slide PDF rendered in the authenticated GitHub browser session. Live search for homoclinic returned five results with Lecture 14 first and Lecture 15 also present. See docs/live-verification-expanded.json; docs/live-verification.json retains the earlier pilot evidence. A subsequent evidence-only commit must also complete its workflow before final handoff. Source sync alone is not deployment verification.

Public site: https://gregconradismith.github.io/cellular-biophysics-and-modeling-blog/
Repository: https://github.com/gregconradismith/cellular-biophysics-and-modeling-blog
