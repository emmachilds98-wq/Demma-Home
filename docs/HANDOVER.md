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

## Take over now: 29 Dec 2026, after main V7.07 (written at about 85% usage)
**Live:** main is V7.07 (V7.01 to V7.07: lights fade between rooms, the WC mat and designs, the kitchen door options, the kitchen gas pipe and boiler covers, and her V6.100, V7.01 and V7.03 Share links as the base: `house/base_edits.json` 49 rows, `client_finishes.json`, `plan_finishes.json`). The site republishes on every push to `main`; one run at a time matters, because a merge **cancels the running publish**. Merge in groups, let each finish (about 35 min once it starts; a queue of PR checks can delay it for ten more).

**Rules learned today (do these):**
1. Ship from a checkout with the **PR's own branch name** (`git checkout -B <the PR's head> origin/<head>`, then `python3 tools/ship.py "words" --pr N`). Shipping from a renamed local branch merged the PR without its VERSION line (fixed by PR 664).
2. `python3 tools/checks.py --quick` needs `npm ci` first (the `names` check).
3. A browser check that fails once gets one re-run of the failed job; `hitch-walk` "the warm-up never finished" came and went on the same code (photos stuck in the queue, `D.loop.photos`; PR 665 is the fix, N870 to N873).
4. Merge main into a branch, keep both sides in docs and plan rows, and renumber rows that clash. Never revert another thread's work.
5. Perf limits are hers to raise; she said yes to phone `draws_house` 228 (29 Dec) and earlier to rtx landing 256.

**Open PRs and the exact next step (each body has its own notes):**
- **PR 666, release 1** (branch `claude/release-v7-08`): 657 garage, 656 office fridges and screens, 659 blinds, 660 office light, 654 bin cupboard depth, 655 weakest surfaces and speckled edges, 665 photo queue, merged in one branch. Next: wait for CI green, merge only after V7.07 is deployed, then `ship.py --pr 666` from branch `claude/release-v7-08`. Its parts' PRs (657, 656, 659, 660, 654, 655, 665) close when it merges.
- **PR 658** (upstairs bathroom: steel fittings, centred taps, flexible rail and opening curtain, light choices): code conflicts with 655 in `16_cards.js` and `23_finish.js`. Next: after 666 merges, merge main into it, keep both sides, CI, ship. Her asks: skirting glitch by the sink, taps centre back, plug in the middle, steel sinks and bath with plug holes and overflow, a ceiling-fixed flexible rail with a white curtain, lights that don't collide, several bathroom light options.
- **PR 661** (N810, N821-N823: larder, litter trays, cat homes; it merges 652 and 649): wait for its pictures and CI; ship after 666. Then close 652, 649 and the WIP branch `claude/project-thread-gjhbo3-n795-wip` if folded in.
- **PR 663** (one menu for the whole house; N800 to N804, N806, N807; its thread merges main once after 661 to place the new groups) and **PR 648** (the plan it grew from; close when 663 ships).
- **PR 662** (made-to-fit round 2, N742, N743, N745; swaps not wired): draft for the next team, after 663.
- Closed: 499 (reason on the PR). PR 654 is in release 1.

**Known faults and how to test them:** `hitch-walk` stalls (see rule 3; test: CI's `browser (hitch-walk)`); the stair wall's two shades and speckled edges (655 works on them: look from the stairs at the edge of thin pieces); PR 658's glitch on the skirting beside the sink (look from the sink toward the bath). Test a base change by opening the site in a fresh browser profile (the base seeds once per row).

**Waiting on Emma:** the cat hole's size; a front garden photo; the boiler pipes' photo; screenshots of any two-shade wall and speckled edge with room and device; which litter tray. Parked by her: N229, N234, N235/N275, N228, N262, N267, N340-N344.

**Order to work in:** 666, 658, 661, 663 (then close 648), 662, then Opus rows (light and surfaces N825 to N781 follow-ups, N731 front door, N732 grass, N677 brick, garage door), then N740-N746 made to fit where not done. Kitchen, larder and cats share `model.py`, `22_kitopts.js` and `survey_data.py`: one thread, in order. The Designs menu files (`22_kitopts.js`, `25_dock.js`, `16_cards.js`) clash with every new design group: land 663 before adding groups.

**A short, honest review of the project.** Works well: the one-file 3D site opens on the whole house, every piece is an item tagged with its source, her Share links turn into the base in one step (`base_edits.json`), CI covers phone and PC walks and the features, and the plan and history are in the repo. Weak or risky: (a) the perf budget is nearly spent (landing draws, first-visit MB, shaders), so each new design group costs draws and she is asked to raise limits; (b) CI's browser jobs are slow (35 to 40 min) and share runners, so parallel PRs make publishing late and merges cancel each other's publish; (c) the same few files (`22_kitopts.js`, `25_dock.js`, `model.py`, `survey_data.py`, `REAL_PLAN.md`) conflict in nearly every PR; (d) the sizes marked E (guessed) and the assumed doors and pipes need her measurements; (e) the hitch-walk check is timing-sensitive; (f) not looked at on a real phone by the team: mirrors by day and the living room mirror, the stairwell colour, the main bath finish. Priorities: 1) land the queue in groups and keep the site live; 2) the one Designs menu (663), because it decides where all new options go; 3) keep draws and the first visit within budget (merge small pieces, N424); 4) HD surfaces and light that holds still; 5) get her real measurements and photos for the E sizes.

## Earlier next-team note (18 Dec 2026, V6.07; superseded by the section above)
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
vs Ideas, Plan takes you there); N416/N417 main's checks.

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
