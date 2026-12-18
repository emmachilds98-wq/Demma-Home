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

## Next team: start here (18 Dec 2026, V6.03)
Emma's standing rules: the address is never written; every wall, ceiling and floor stays customisable; light soft and natural, the same
through doorways; parallel threads, rebase first, never undo another thread's fix; merge each PR to `main` when ready, without asking
and without waiting for CI. Versions are V6.xx now (N423). Her "office" is bedroom 3. Options stay options; the plan stays as it is.

Done to V6.03: the kitchen (section 43 and V5.104's cookers), bedrooms 1 and 2's Designs cards, the office's PCs, mini fridge, fold-down
table and L desk in the garage, drag a piece into place, the grey corner sofa bed, radiators under the windows, the bathroom (radiator,
window, door, vent boxing), the landing and stair walls, wall storage ideas, pull-outs under the stairs. `docs/HISTORY.md` has each line.

**0. In progress: REAL_PLAN section 71 (easier to use, N491–N501).** Emma picked all of it, A then B then C, one PR a row; the rows
not marked Done are next, in order. The review's sketches: the project files' `ui-upgrade/plan.md`.

**1. Finish the open PRs first** (rebase on `main`, finish, merge): PR 543 (N422 menus draggable by their heading), PR 510 (N418 hall
light bar aims either side), PR 503 (N413 larder and cupboard, doors shut until tapped), PR 500 (N490 bathroom radiator raised, top just
under the mirror), PR 499 (N270/N415 bake the living room so its light matches the rest through its door).

**2. Then the open rows in `docs/REAL_PLAN.md`:** N481 beer shelf over the three landing doors, N482 bedroom 1 pull-down projector
screen, N483 more small-space storage (sections 67); N484 door frames without overlap (68) if not merged; N416, N417, N418a, N424
(main's checks: phone first-visit size, landing draw count, now limit 256); older open rows at the top of the plan (N228 lighting room by
room, N229 storage picks built, N234 her devices' check, N235 the tape round, N245 Ideas from data).

**3. Waiting on Emma** (don't guess, ask once): a screenshot of the living room's ceiling strip light she says is missing (spot bars and
red lamp check fine; maybe the media wall's upright strips); bathroom radiator photos (width 42 a guess); the fridge gap (about 55, a
60 housing needs it) and the hob cut-out (56 against 50) on the tape; the rest of Measure's guesses (`docs/STATE.md` "Open with the
client" item 6). Answered: the garden is 1750 long; the bin cupboard doors are plain wood with a chrome handle.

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
