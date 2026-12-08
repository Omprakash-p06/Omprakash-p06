---
status: complete
quick_id: 261208-nw1
date: 2026-12-08
---

# Quick Task 261208-nw1 Summary

## What Was Built
Redesigned the `Omprakash-p06` GitHub profile README after `iberezh/iberezh` using a true obsidian black default (`#050507`) paired with an electric cyan (`#22d3ee`), indigo-violet (`#818cf8`), and emerald mint (`#34d399`) highlight palette.

### Key Files
- `draw.py`: Fetches live GitHub GraphQL stats (contributions, repos, stars, languages, followers, active days, streaks) and generates 12 SVG cards in `src/`.
- `build.py`: Subsets and embeds SIL OFL fonts (`fonts/SchibstedGrotesk.woff2`, `fonts/JetBrainsMono.woff2`) into `img/*.svg`.
- `README.md`: Updated to display the modular SVG card layout (`hero`, action buttons, `stats`, `card-repos`, `card-activity`, `heatmap`, `months`, `terminal`, `projects`).
- `.github/workflows/build.yml` & `requirements.txt`: Updated nightly redraw workflow and dependencies (`fonttools`, `brotli`).

## Verification
- Ran `python3 draw.py && python3 build.py` cleanly against live GitHub GraphQL data (`2,765` yearly contributions, `932` best month, `25` repos, `17` stars, `191` active days).
- Parsed all 12 `img/*.svg` files with `xml.etree.ElementTree` to verify valid XML.
- Visually inspected rendered cards via `html_preview` and adjusted `hero.svg` pill width (`380px`) and `projects.svg` label length so all text fits cleanly.
