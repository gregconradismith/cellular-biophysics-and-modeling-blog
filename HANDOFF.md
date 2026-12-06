# Course blog handoff

Updated 6 December 2026.

The public NSCI/APSC 351 blog has 24 permanent lecture study pages, with embedded current YouTube videos, exact production-slide PDF links, required and optional reading lists, DOI/private PDF links, 998 timestamped transcript sections, exact narration TXT downloads, and complete English SRT downloads. The shared Hemingway course-blog menu is preserved. Lecture 3 retains /lectures/compartment-modeling/. Lecture 19C remains the existing assigned Sherman and Connors talks in Blackboard.

## Current PDF access and reading audit

Greg chose both PDF routes. Student PDFs and assignment instructions use each lecture's Blackboard document, with existing course access. Individual PDF links also open the existing private GitHub companion, requiring separate repository access. The repository currently has no nonowner collaborators or teams; no permissions were changed. An enrolled-student account test was not performed, so do not claim that GitHub student access was verified.

All 24 live Blackboard lecture documents were audited. content/resources.json now preserves required/optional categories, reading summaries, annotated copies and unannotated originals from those documents. Forty-seven missing PDFs (70,317,754 bytes) were added to the existing private companion; all 164 PDF targets exist in its published tree. New PDF bytes matched both local SHA-256 and remote Git blob hashes. Payload commit: a5739ceb27ac78a7a8cc03150c6e14921721cdae; final private index commit: ba8c2961eb67d0ff614605aa4300163147a098a6. See docs/pdf-access-verification.json and the companion's docs/course-blog-pdf-audit-2026-12-05.json.

Resolved 6 December 2026 at Greg's request: the Lecture 4 reading is Choe (2002), Potassium channel structures, DOI 10.1038/nrn727. Blackboard's display name is corrected and reload verified. The catalog and private PDF filename are corrected in the current review batch; the older private PDF URL remains as an identical compatibility copy.

Home now links directly to the verified live Fall 2026 syllabus and calendar. The About page describes all 24 transcripts. Do not republish the local syllabus source's conflicting term label.

## Captions and permanent links

All 24 YouTube descriptions and Blackboard lecture entries have their permanent study-page links. Blackboard changes were verified after reload; YouTube saves were confirmed in Studio. Lectures 20A and 20B share one Blackboard document with separate study-page links. Lecture 21 uses a separate added link block, preserving its existing reading guide.

All 24 corrected English caption tracks are published. Public watch-page checks verified canonical captions on Lectures 1, 2 and 20B. Caption text is exactly the approved canonical manuscript, including the authorship/AI disclosure and Let's begin; scientific spelling remains canonical. No narration, audio, video or pronunciation was changed. Most caption timing uses preserved acoustic word anchors bound to the exact production WAV hashes; Lectures 1 and 20B use YouTube full-audio alignment. Three brief cues were joined to neighboring acoustic spans for readability and republished. SRT sources are content/captions/. docs/caption-verification.json records their fingerprints. The private instructor source commit dab3158d2cab6fd018a43203c870b37204db9ebd contains the full alignment provenance and rebuild helper; its course-blog-captions-2026-12-05 release preserves the additional timestamp inputs.

## Build, verify, publish

Edit content/lectures.json, content/resources.json, Markdown pages and shared templates; captions are source files under content/captions/. Build with scripts/build.py and validate with scripts/check_site.py using the pinned requirements. All 36 routes, 24 studies, 998 transcript sections, 24 exact narration downloads and 24 caption downloads pass local checks. No reading PDFs, private instructor history, assessments, voice references or production media are published here.

Push main, require the Pages workflow to succeed, then compare every live output file with dist/. Source sync alone is not live publication. Deployment verified: source commit d5af4ee39483aac24702e9d6e9be64d99a00d8f1, Pages workflow 47597393667 succeeded. All 114 live files returned HTTP 200 and exactly matched the local build, including all 24 SRT downloads. Native Chrome verified the live Lecture 2 PDF routes, optional reading groups, caption download and transcript, and the About page's direct Fall 2026 syllabus/calendar links. See docs/live-verification-access-captions.json and docs/browser-review-access-captions.json. A subsequent evidence-only commit must also complete its Pages workflow before final handoff. Stop any local preview server created for this task.

Site: https://gregconradismith.github.io/cellular-biophysics-and-modeling-blog/
Repository: https://github.com/gregconradismith/cellular-biophysics-and-modeling-blog

## Review cadence — 6 December 2026

Greg requested one suggestion at a time and commits/pushes after about five approved changes. The first five-change batch is approved and validated: (1) correct Lecture 4 to Choe (2002), retaining the older private PDF URL as an identical compatibility copy; (2) explicitly direct students to Blackboard for PDFs, retaining private GitHub access for repository members; (3) collapsible transcripts with Expand all/Collapse all controls; (4) timestamps in collapsed section titles; (5) Back to transcript contents links beneath all 998 passages. Blackboard's Choe display name was already saved and reload verified. Publish the private companion first, then this public site.

Native Chrome verified Lecture 12 batch controls, keyboard activation, initial and repeated section fragments, browser Find revealing a collapsed passage, and readable wrapping at 390px. The return link scrolls and moves keyboard focus to transcript contents. Without JavaScript passages remain open. Printing code expands passages and restores their screen state afterward; actual print output was not tested. All 36 routes, 24 lecture pages, 998 canonical sections and exact narration/caption downloads pass validation. No narration wording, audio or video changed. Temporary preview tab/server closed. See docs/transcript-disclosures-review-2026-12-06.json and docs/review-batch-2026-12-06.json.

Require successful Pages deployment and verify live output against dist after push. Final publication evidence is recorded in the instructor repository at docs/course-blog-review-2026-12-06/publication-verification.json. Further suggestions require Greg's review before implementation.

## Second review batch — 6 December 2026

Five further changes are approved and locally validated: (6) search results open individual timestamped transcript passages; (7) Show more results reveals batches of 30 with visible/total counts and keyboard focus on the first new result; (8) matching words are always highlighted in excerpts, per Greg’s “Yes. Always” preference; (9) search can be filtered by unit, with query/selection retained in the URL and restored after return/reload; (10) Previous/Next and unit links appear below the video as well as after the transcript on every lecture page.

All 36 routes, 24 lecture pages, 998 canonical passages/search destinations and exact narration/caption downloads pass validation. Every lecture and passage has its catalog unit. All 24 near-video/end navigation pairs have correct neighbors, including first/last and split lectures. No narration, captions, audio, video or PDF access permissions changed. Native Chrome verified direct passage results, pagination through all 132 calcium matches, resets/small/empty results, persistent unit selections, repeated/multiword highlighting, and navigation from Lecture 12 to 13. Representative 390px layouts were reviewed. Seven focused cases check highlighting preserves accents, superscripts, Unicode offsets, overlaps and literal text. Preview tabs/server closed; Keynote was not used.

Review evidence: docs/search-passages-review-2026-12-06.json, docs/search-show-more-review-2026-12-06.json, docs/search-highlights-review-2026-12-06.json, docs/search-unit-filter-review-2026-12-06.json, docs/lecture-navigation-review-2026-12-06.json. Batch ledger: docs/review-batch-2-2026-12-06.json. Publish this completed five-change batch, require successful Pages deployment and compare all live files to dist. Final publication/Git evidence goes in the instructor repository at docs/course-blog-review-2026-12-06/batch-2-publication-verification.json. Continue one suggestion at a time; seek Greg’s review before further feature changes.

## Third review batch — 6 December 2026

Five more changes are approved and locally validated: (11) sidebar course-search forms on all 36 pages; (12) Unit 2 and Unit 3 links alongside Unit 1 in the sidebar; (13) seven approved Models & Games lecture/topic labels with study-page links; (14) six missing interactive-tool links on the relevant lecture pages; (15) descriptive clickable names for all nine interactive resources, replacing generic Source links for those tools.

The approved model mapping is PolyQual 2, Current–Voltage Relation 7, Voltage Clamp 9, Morris–Lecar 13, Slow Passage Through Hopf 13, FitzHugh–Nagumo Network 17A, and MIT Phase-Lines 3. Lecture 3 retains one Phase Lines link. Six new simulation entries use the optional resource lists; existing reading citations/PDF/DOI links are preserved. source_title identifies the clickable tool name and must be a literal prefix of citation; the build preserves the remaining citation text. Literature source links retain their existing format. The shared reading index uses the same resource catalog.

All 36 routes, form destinations, sidebar unit links, seven model-to-lecture links, nine descriptive tool links, 998 canonical passages/search destinations and exact narration/caption downloads pass checks. Native Chrome reviewed sidebar submission from Lecture 12 and a 390px mobile Nernst search, model-label wrapping at 390px, Lecture 13 resource entries and named links, and opening the Slow Passage Through Hopf simulator. The sidebar input overrides the inherited content-box sizing and has a keyboard focus outline. Preview tabs/server closed; Keynote was not used. No narration, captions, audio, video or PDF permissions changed.

Review evidence is in docs/sidebar-search-review-2026-12-06.json, docs/sidebar-unit-links-review-2026-12-06.json, docs/model-lecture-labels-review-2026-12-06.json, docs/lecture-tool-links-review-2026-12-06.json, and docs/clickable-tool-names-review-2026-12-06.json. Batch ledger: docs/review-batch-3-2026-12-06.json. Publish this five-change batch, require successful Pages deployment, and compare every live output file to dist. Final publication/Git evidence goes in the instructor repository at docs/course-blog-review-2026-12-06/batch-3-publication-verification.json. Greg requested the website link while publication was in progress; provide the live site in the final response. Continue further review one suggestion at a time after the current delivery.
