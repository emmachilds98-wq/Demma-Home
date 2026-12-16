# Handover: start here

Emma and Dave's whole house in 3D, in its upgraded state, to plan and track the upgrades. Live: https://emmachilds98-wq.github.io/Demma-Home/.
It must run well on an iPhone 15 Pro and an RTX 5070 PC (and Dave's iPhone 16 and RTX 3060). The version is in `VERSION`.

## Read first (in this order, then stop)
1. `CLAUDE.md`: the client's rules. **Privacy first: the address is never written anywhere.** Furniture and layouts are finished.
2. This page.
3. `docs/REAL_PLAN.md`: "Open rows" and the newest section. That is the open work; claim a row before building it.
4. `docs/STATE.md`: what's true now, a line a feature. `docs/HISTORY.md`: the last versions.
5. `docs/NOTES.md`: its "Short top", then only the section for the part you touch.

Reference when you need it: `docs/DECISIONS.md` (her decisions, her words), `docs/DESIGN.md` (design rules, cited; the page's words),
`docs/STORAGE.md` (the storage ideas' numbers), `house/HOUSE.md` and `house/EVIDENCE.md` (house facts and what each size rests on).
Old plans, reviews and full history: `docs/archive/` (never needed to start).

## Where we stopped (16 Dec 2026, V5.65, usage ran out)
Main is at V5.65; PR 477 (faster deploys) merged. Rules from Emma this round: every wall, ceiling and floor stays customisable;
light soft and natural, the same through doorways; parallel threads, rebase first, never undo another thread's fix; merge each PR to
`main` as soon as it's ready, without asking and without waiting for CI. Her "office" is bedroom 3.

Shipped today: V5.53 (PR 477), test prices (PR 487), V5.55 handles and vinyl wrap (PR 484, N398), V5.56 cooking options and the fridge in
the larder (PR 483, N395/N396), V5.57 breakfast bar replacements and boiler covers (PR 485, N396/N397), V5.58 sofa bed stools (PR 488,
N400), V5.59 living room basket and over-door shelf off by default (PR 489), V5.60 bifold knob flicker (PR 490), V5.61 top floor landing
ceiling, hatch and fanlights (PR 491), V5.62 bedroom 3 window 1.23 m wide, sill 80 cm a guess, book tower option gone (PR 493), V5.63
bathroom black column radiator (PR 492, N401), V5.64 bathroom window to the right wall (PR 496, N402), V5.65 bedroom 1's Designs card (PR 494, N410). Section 43 (kitchen) is done.

Open PRs to finish (each has its row; rebase on `main`, finish, merge): PR 497 (N405, N406: bedroom 3's two gaming PCs under the desk, a
slim mini fridge between the desks as options, the 80 × 60 folding table on industrial folding brackets, windows kept visible); PR 495
(N403: hold a piece and drag it into place, instead of the number menu); PR 465 (N381, older: the office bifold knob and the folding table; check against PR 497 before merging, one of them
may be superseded). Not started: N411, bedroom 2 (REAL_PLAN section 48).

Waiting on Emma: a screenshot of the living room's ceiling strip light, the one she says is missing (the spot bars and the red lamp checked fine; maybe the media wall's upright strips, dimmed today); the garden's length (Measure row "The
garden's length to the far fence"); the bin cupboard doors, flat, panelled or tongue-and-groove; bathroom radiator photos (width 42 is a
guess); a tape measure on the fridge's gap (about 55 cm, a 60 cm housing needs it) and the hob cut-out (56 cm against a 50 cm unit).

## How the work runs
- Claim a row: `python3 tools/claim.py N###` (its branch, the row marked Claimed, a draft PR). One row a PR, only its files.
- Per change: `python3 tools/checks.py --quick` and `python3 house/privacy_check.py`, at most one quick look; push every commit at once.
  CI runs the browser checks (about 10 to 15 minutes a PR). No long local Playwright runs, no polling CI.
- In the PR: tick the row in `REAL_PLAN.md`, update `STATE.md`'s lines for what changed. Not `VERSION` or `HISTORY.md`.
- Ship: `python3 tools/ship.py "words"`: merges main, takes the next free version, writes `VERSION` and one `HISTORY.md` line (only it
  writes those), quick checks, pushes, merges. Main's CI red? Fix it first, from one read of the failing job's log.
- If main changed the same code, keep main's change and build on it. Tell the coordinator when you change a file another running
  thread also edits (the 3D's `20_*.js`, the lighting and HD files).
- Visual changes: before and after screenshots at phone and PC size in the project files.

## Architecture (a line a part)
- `house/survey_data.py` (every size, with its source) → `house/model.py` (geometry, each piece an `o.item`) → `house/export_house.py`
  (the house file, `house.schema.json`). New guesses get a Measure row (`house/measure.py`).
- `media-wall/src/build_viewer.py` builds the one page; `page.css`, `room3d_page.py` (the dock and panels), `measure.js`.
- `media-wall/src/room3d/`: the 3D, 34 parts joined in order into one scope by `room3d_src.py` (a new top-level name can clash), minified
  by esbuild. Renderer `01`, textures `02`, materials `03`, catalogue `08`, house views `09`, walk `14`, cards `16`, render loop `17`,
  controls `19_*`, the house's materials `20_1`, outside `20_2`, shade `20_3`, build `20_4`, start `20_5`, finishes `23`, Ideas `24`,
  dock `25`.
- The living room is the media wall project (`geometry.py`, `fit.py` with every source, `build_doc.py` the PDFs).
- The baked light: `house/bake.py` (Blender's `bpy`), baked by CI when the house or its build changed.
- three.js 0.187 from npm, bundled at build. Photos: `house/textures/` (made here or CC0), `media-wall/inputs/` (the client's, EXIF stripped).

## Run, check, deploy
```bash
npm ci && python3 -m pip install -r media-wall/requirements.txt
python3 tools/build.py          # everything into _site/ (--fast skips renders and PDFs)
python3 tools/checks.py --quick # the checks without a browser (about 15 s)
python3 house/privacy_check.py  # before every commit
```
Sandbox: jsDelivr is blocked: set `THREE_LOCAL=node_modules/three` for a browser run; Playwright is pinned to match `/opt/pw-browsers`
(`docs/NOTES.md` section 1). Nothing built is committed: `.github/workflows/build.yml` builds, checks and publishes Pages on every push
to `main` (only the newest merge's run carries on). Cloud sessions: `gh pr` is refused there; `claim.py` and `ship.py` use `gh api`.

## Waiting on Emma
Her storage picks (N229), `?perf` → Send from her iPhone and PC (N234), the tape round (N235, N275), lighting "later" (N228, N270),
the S7 options (N340–N344), the questions in `docs/STATE.md` "Open with the client".
