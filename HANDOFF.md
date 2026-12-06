# Course blog handoff

Updated 5 December 2026.

The public NSCI/APSC 351 blog has 24 permanent lecture study pages, with embedded current YouTube videos, exact production-slide PDF links, required and optional reading lists, DOI/private PDF links, 998 timestamped transcript sections, exact narration TXT downloads, and complete English SRT downloads. The shared Hemingway course-blog menu is preserved. Lecture 3 retains /lectures/compartment-modeling/. Lecture 19C remains the existing assigned Sherman and Connors talks in Blackboard.

## Current PDF access and reading audit

Greg chose both PDF routes. Student PDFs and assignment instructions use each lecture's Blackboard document, with existing course access. Individual PDF links also open the existing private GitHub companion, requiring separate repository access. The repository currently has no nonowner collaborators or teams; no permissions were changed. An enrolled-student account test was not performed, so do not claim that GitHub student access was verified.

All 24 live Blackboard lecture documents were audited. content/resources.json now preserves required/optional categories, reading summaries, annotated copies and unannotated originals from those documents. Forty-seven missing PDFs (70,317,754 bytes) were added to the existing private companion; all 164 PDF targets exist in its published tree. New PDF bytes matched both local SHA-256 and remote Git blob hashes. Payload commit: a5739ceb27ac78a7a8cc03150c6e14921721cdae; final private index commit: ba8c2961eb67d0ff614605aa4300163147a098a6. See docs/pdf-access-verification.json and the companion's docs/course-blog-pdf-audit-2026-12-05.json.

Review item: the Lecture 4 Blackboard item labelled Clapham (2002), Signalling Through Ion Channels, contains Choe (2002), Potassium channel structures. The actual Blackboard download matches the local PDF. The public bibliography states both; the original Blackboard item remains for Greg's decision.

Home now links directly to the verified live Fall 2026 syllabus and calendar. The About page describes all 24 transcripts. Do not republish the local syllabus source's conflicting term label.

## Captions and permanent links

All 24 YouTube descriptions and Blackboard lecture entries have their permanent study-page links. Blackboard changes were verified after reload; YouTube saves were confirmed in Studio. Lectures 20A and 20B share one Blackboard document with separate study-page links. Lecture 21 uses a separate added link block, preserving its existing reading guide.

All 24 corrected English caption tracks are published. Public watch-page checks verified canonical captions on Lectures 1, 2 and 20B. Caption text is exactly the approved canonical manuscript, including the authorship/AI disclosure and Let's begin; scientific spelling remains canonical. No narration, audio, video or pronunciation was changed. Most caption timing uses preserved acoustic word anchors bound to the exact production WAV hashes; Lectures 1 and 20B use YouTube full-audio alignment. Three brief cues were joined to neighboring acoustic spans for readability and republished. SRT sources are content/captions/. docs/caption-verification.json records their fingerprints. The private instructor source commit dab3158d2cab6fd018a43203c870b37204db9ebd contains the full alignment provenance and rebuild helper; its course-blog-captions-2026-12-05 release preserves the additional timestamp inputs.

## Build, verify, publish

Edit content/lectures.json, content/resources.json, Markdown pages and shared templates; captions are source files under content/captions/. Build with scripts/build.py and validate with scripts/check_site.py using the pinned requirements. All 36 routes, 24 studies, 998 transcript sections, 24 exact narration downloads and 24 caption downloads pass local checks. No reading PDFs, private instructor history, assessments, voice references or production media are published here.

Push main, require the Pages workflow to succeed, then compare every live output file with dist/. Source sync alone is not live publication. Deployment verified: source commit d5af4ee39483aac24702e9d6e9be64d99a00d8f1, Pages workflow 47597393667 succeeded. All 114 live files returned HTTP 200 and exactly matched the local build, including all 24 SRT downloads. Native Chrome verified the live Lecture 2 PDF routes, optional reading groups, caption download and transcript, and the About page's direct Fall 2026 syllabus/calendar links. See docs/live-verification-access-captions.json and docs/browser-review-access-captions.json. A subsequent evidence-only commit must also complete its Pages workflow before final handoff. Stop any local preview server created for this task.

Site: https://gregconradismith.github.io/cellular-biophysics-and-modeling-blog/
Repository: https://github.com/gregconradismith/cellular-biophysics-and-modeling-blog
