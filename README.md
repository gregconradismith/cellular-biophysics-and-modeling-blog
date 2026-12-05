# Cellular Biophysics and Modeling course blog

Public course-blog pilot for **NSCI/APSC 351**, Greg Conradi Smith, William & Mary.

[Open the published course blog](https://gregconradismith.github.io/cellular-biophysics-and-modeling-blog/).

The pilot provides a homepage and dated course update; current course/resource navigation; three unit directories; all 24 updated lecture video links; the existing Lecture 19C assigned-talks link; a complete Lecture 3 page with the approved video, 45 timestamped transcript sections and exact canonical TXT download; readings, models/games, local search, RSS, sitemap and 404 page. The existing evergreen course site and Blackboard remain unchanged.

## Editing

- `content/lectures.json`: public lecture IDs, titles, units, current YouTube IDs and Blackboard resource URLs. Update a video once here.
- `content/pages/*.md`: editable course, reading and model prose.
- `content/posts/*.md`: course posts; the pilot's post metadata is in `scripts/build.py`.
- `content/transcripts/`: approved canonical narration and its slide-linked section data. Keep canonical scientific spelling, not TTS pronunciation substitutions.
- `templates/page.html`: shared header, navigation, sidebar and footer.
- `theme/assets/course.css` and `course.js`: responsive layout, mobile menu and browser-local search.
- `docs/provenance.json`: source and asset fingerprints.

The source files are authoritative. `dist/` is generated and ignored.

## Build and check

Requires Python 3.11 or newer.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build.py
.venv/bin/python scripts/check_site.py
python3 -m http.server 8766 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8766/. Validation checks local HTML/CSS links and fragments, unique video IDs, exact canonical transcript bytes and sections, asset hashes, XML feeds and the public-file boundary. Live desktop/mobile behavior and YouTube embedding require browser checks as well.

## GitHub Pages

A push to `main` builds and checks the site, then deploys the checked output with GitHub Actions. Pull requests build and check without deploying. The repository's Pages publishing source is GitHub Actions. Read the Actions result and inspect the live site before claiming publication.

## Public and restricted materials

This repository contains only the selected public site content. It contains no reading PDFs, slides PDFs, instructor assessments, answer keys, rosters, student records, voice conditioning inputs, audio caches or raw production exports. Restricted reading/slide links open the existing Blackboard lecture document and use existing course access. The existing instructor repository remains private, with its complete media backups.

Videos stream from YouTube. Students need no GitHub account for the public pages, search or transcripts. Blackboard requires their normal course access. RSS is a static feed; email subscriptions and comments are not implemented. No old office-hour announcements, calendar dates or WordPress password forms were copied.

## Next extension

Expand approved study pages and public reading citations across the remaining lectures, using the current catalog. Retain Lecture 19C's assigned talks. Add a full current syllabus/calendar only from the approved course documents. This pilot does not automatically publish new scholarly interpretations or rewrite the approved narration.
