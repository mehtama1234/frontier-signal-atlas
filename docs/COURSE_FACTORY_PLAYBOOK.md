# End-to-End Course Factory Playbook (Signal-Desk OS)

Use this 8-phase pipeline to turn any university course, technical conference, or expert post series into a verified, plain-English, presentation-ready GitHub course repository.

## Core Writing & Quality Standard (Mandatory Across Every File)
- **Assume zero prior background knowledge.** Open the README, landing page, whitepaper, and Slide 02 of the deck with a "Start Here (In 5 Plain Steps)" primer.
- **Plain everyday words only:** Zero analogies/metaphors (no "notebook", "bucket brigade", "black box", "microscope", "war room", "dreaming", "like a...", "think of it as", "imagine a..."), zero clichés (no "revolutionary", "paradigm", "state-of-the-art", "seamless", "holistic", "synergy", "epistemic", "robust", "scalable"), zero unexplained acronyms. State the exact physical or mathematical mechanism directly.
- **Short sentences:** Target average 12–17 words/sentence (MML Layer 1 strictly <= 26 avg, <= 35 max).
- **Deep first principles:** Every module must state (1) what happens, (2) why it works, (3) why it breaks (mapped to 1 of the 6 fundamental limits: `information`, `waiting_or_movement`, `feedback_or_delay`, `sample_support`, `boundary_constraint`, `incentive_or_proxy_gap`), and (4) the exact disproof test.
- **Strict honesty & provenance:** Pin every source with exact path/URL + SHA-256 hash. Never invent numbers. Separate `[Lab Check]`, `[Published Paper]`, and `[3–5 Year Outlook]`. Keep `review_status: "draft_awaiting_meaning_review"` and `claims_allowed: false` until human Meaning Review.
- **Visual design:** Warm coffee-cream-espresso palette (`#f4ede1` cream, `#fbf8f2` sheet, `#3a2e26` espresso, `#9b4019` rust, `#e3b98f` crema, `#266541` forest green), bespoke 2.5D architectural plates (zero text inside generated images), and crisp responsive inline SVG charts.

## The 8 Phases

### Phase 1 — Repo Creation, Bootstrap & Primary Source Pinning
1. Create GitHub repo `mehtama1234/<slug>-concepts-research` (`auto_init: false`).
2. Pull canonical engine and bootstrap:
   ```bash
   git -C frontier-signal-atlas pull --ff-only
   python3 frontier-signal-atlas/engine/bootstrap_new_course.py \
     --name <slug>-concepts-research --url <PRIMARY_URL> --type course
   ```
3. Save any uploaded PDFs, slides, screenshots, or scraped LinkedIn posts into `raw-material/uploaded/` and hash all files into `index.json`.
   - For LinkedIn expert series, mine posts directly via ScrapeCreators (`SCRAPECREATORS_API_KEY` in env or `~/.env`):
     ```bash
     python3 frontier-signal-atlas/engine/mine_linkedin_scrapecreators.py \
       --target <TARGET_REPO> --mode search \
       --query "<Author> <SeriesHashtag>" --author-filter "<handle>" --max-pages 5
     ```
     This writes SHA-256-pinned Markdown files into `raw-material/uploaded/linkedin/`, updates `index.json`, and extracts outbound `arXiv`/GitHub/PDF links into `phase2_seed_urls.json`.

### Phase 2 — External State-of-the-Field Frontier Scan
1. Gather verified primary sources across 3 lenses: Academia (theorems/bounds/negative results), Industrial Labs (scaling/architecture recipes), and Industry Production (latency/cost/failure modes).
2. Save verified excerpts under `raw-material/frontier-sources/*.md` + SHA-256 `raw-material/frontier-sources/index.json`.

### Phase 3 — Unified Syllabus & 3-Lens Survey
1. Write `analysis/syllabus/unified-course-lecture-structure.md` (with 5-step zero-background primer + 8 core modules).
2. Write `analysis/survey/themes-and-3-lens-survey.md` (8 thematic pillars, each with Course Anchor, Academia Signal, Industrial Lab Signal, Industry Production Signal, Gap Diagnosis, and Fundamental Limit).

### Phase 4 — Wave 1 (Themes 1–4): Deep Surveys, Validated MML Briefs & Zero-GPU Labs
For each of Themes 1–4 (`<slug>`):
1. Write `research/deep-surveys/<slug>.md` citing only pinned local sources.
2. Scaffold, fill, validate (`exit 0`), and render MML brief:
   ```bash
   python3 frontier-signal-atlas/engine/why_ladder.py scaffold \
     --id "domain_synthesis:<slug>" --title "<Everyday Question>" \
     --source "research/deep-surveys/<slug>.md" --kind domain_synthesis --out "mml/<slug>.json"
   python3 frontier-signal-atlas/engine/why_ladder.py validate "mml/<slug>.json"
   python3 frontier-signal-atlas/engine/why_ladder.py render "mml/<slug>.json" --out "mml/<slug>.md"
   ```
3. Write pure-Python deterministic Zero-GPU lab `labs/lab0N_<slug>.py` exposing `simulate() -> dict` (`lab_id`, `topic`, `fundamental_limit`, `metrics`, `takeaway`).

### Phase 5 — Wave 2 (Themes 5–8)
Repeat Phase 4 for Themes 5–8 (`lab05`–`lab08`). Run `python3 labs/run_all_labs.py` to generate `data/exports/lab-verification-results.json` (`8/8` passing).

### Phase 6 — NotebookLM Kits, Whitepaper, Keynote Deck, Visuals & Landing Page
1. Generate 24 NotebookLM podcast kit files + Active Learning Workbench (`site/learn.html`):
   ```bash
   python3 frontier-signal-atlas/engine/backfill_content.py --target .
   python3 frontier-signal-atlas/engine/build_repo_pack.py --target .
   ```
2. Generate 3 bespoke coffee-cream-espresso 2.5D architectural plates (zero text in image) into `site/assets/` and `whitepaper/assets/`.
3. Build:
   - `whitepaper/<slug>-big-picture-whitepaper.md` + `site/whitepaper.html` (including a **"Next 3–5 Years (2027–2031) & Commercial Opportunities"** chapter tagged `[3–5 Year Outlook]` + custom SVG charts).
   - `slides/conference-keynote-deck.md` + `site/deck.html` (16–18 slides, keyboard nav, speaker notes, overview grid, print-to-PDF, custom SVG charts).
   - `site/index.html` + `README.md` (5-step beginner orientation, 3 bespoke plates, verified lab numbers, links to whitepaper, deck, and learn workbench).

### Phase 7 — Google Drive Subfolder Sync (when Google Drive plugin is connected)
```bash
python3 frontier-signal-atlas/engine/sync_drive_subfolder.py --target .
```

### Phase 8 — Real-Browser Audit, Final Validation & GitHub Push
1. Validate all 8 MML packets (`why_ladder.py validate` exit 0) and run `python3 labs/run_all_labs.py` (`8/8` passing).
2. Run a headless Chrome / Playwright audit across `site/index.html`, `site/whitepaper.html`, and all slides of `site/deck.html` verifying:
   - `0` banned analogy/cliché/acronym hits
   - `0` SVG `<text>` bounding-box overlaps
   - `allImgsOk: true`, `0` console/page errors
   - `0px` Desktop (`1440×900`) and Mobile (`390×844`) horizontal overflow.
3. Commit and push `main` to GitHub, and verify CI workflow status (`gh workflow list`).
