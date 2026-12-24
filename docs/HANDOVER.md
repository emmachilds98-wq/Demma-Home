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

## Next team: start here (18 Dec 2026, V6.07)
Emma's standing rules: the address is never written; every wall, ceiling and floor stays customisable; light soft and natural, the same
through doorways; few parallel threads (3 to 5), plan rows written first, push early and often (she is near her weekly limit); merge each
green PR to `main` when ready. Versions are V6.xx (N423). Her "office" is bedroom 3. Options stay options; the plan stays as it is.

Done to V6.07: the kitchen, bedrooms 1 and 2's Designs cards, the office's PCs, mini fridge, fold-down table, drag a piece into place,
draggable menus (N481/N422, one copy: `26_drag_menus.js`), the grey corner sofa bed, radiators, the bathroom, the landing and stair walls,
wall storage ideas, the office's small-space storage (N485), garden 1750 long, bin doors plain wood. `docs/HISTORY.md` has each line.

**0. Done: section 71 (easier to use) and section 79 (every change for a room in one place: Designs = things, Walls and Floor = surfaces, Lights = light).** New ways to add or swap go in the room's Designs card (`designsAll` in `25_dock.js`), never a new button elsewhere. The living room keeps its own panels (its Room panel is its one place).

**1. Open PRs, owners to merge main in and ship:** PR 499 (N270 bake the living room), PR 500 (N490 bathroom radiator raised), PR 503
(N413 larder, doors shut until tapped). Each conflicts with main in REAL_PLAN/STATE/`model.py`/`20_4_house_build.js`: keep main's side
and add yours. PR 510 (N418 hall light bar) if still open.

**2. Open rows in `docs/REAL_PLAN.md`:** the UI batches N491 to N501 (dock tells the truth, one Undo and menu, loading message, keys and
reach, panels by their button, camera framing, phone sheet heights, every spot on the phone card, swatches that show the thing, Designs
vs Ideas, Plan takes you there); N424 merge same-material meshes on the landing to cut draws (rtx limit now 256); N416/N417 main's checks.

**3. Parked by Emma (don't start):** N228, N229, N234, N235, N245, N256, N258, N260, N262, N265, N267, N270 (until its PR), N275, N340 to N344.

**4. Waiting on Emma** (ask once): bathroom radiator photos (width 42 a guess); the fridge gap (about 55) and hob cut-out (56 against 50)
on the tape; the rest of Measure's guesses (`docs/STATE.md` "Open with the client" item 6). Sizes stay estimates until she measures.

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
