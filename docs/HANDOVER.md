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

## Take over now: 29 Dec 2026, main V7.08 (written at about 85% usage)
**Update after V7.08:** release 1 (PR 666) is merged as V7.08: garage, office, blinds, bin cupboards, surfaces, photo queue, upstairs bathroom. Her yes: first-picture shaders limit raised by one (`shaders_first` phone 28, computer 32) for this release. **Next: PR 663 (release 2, one menu with 661 inside it)**: merge main into it once, place the new groups, normal push, full checks, ship with `--pr 663` from its own branch name. The PR 666 items below are done; the part PRs 657, 656, 659, 660, 654, 655, 665 and 658 are shipped in it (close any still open). 662 stays a draft.

**Live:** main is V7.07 (V7.01 to V7.07: lights fade between rooms, the WC mat and designs, the kitchen door options, the kitchen gas pipe and boiler covers, and her V6.100, V7.01 and V7.03 Share links as the base: `house/base_edits.json` 49 rows, `client_finishes.json`, `plan_finishes.json`). The site republishes on every push to `main`; one run at a time matters, because a merge **cancels the running publish**. Merge in groups, let each finish (about 35 min once it starts; a queue of PR checks can delay it for ten more).

**Rules learned today (do these):**
1. Ship from a checkout with the **PR's own branch name** (`git checkout -B <the PR's head> origin/<head>`, then `python3 tools/ship.py "words" --pr N`). Shipping from a renamed local branch merged the PR without its VERSION line (fixed by PR 664).
2. `python3 tools/checks.py --quick` needs `npm ci` first (the `names` check).
3. A browser check that fails once gets one re-run of the failed job; `hitch-walk` "the warm-up never finished" came and went on the same code (photos stuck in the queue, `D.loop.photos`; PR 665 is the fix, N870 to N873).
4. Merge main into a branch, keep both sides in docs and plan rows, and renumber rows that clash. Never revert another thread's work.
5. Perf limits are hers to raise; she said yes to phone `draws_house` 228 (29 Dec) and earlier to rtx landing 256.

### For a team that sees only this repo (no chat, no project memory, no project files)
**The client's standing instructions (project settings, in full; later decisions win where they differ):**
> Furniture and room layouts are finished. Do not add, remove, move or reshape furniture. Agents work only on improving visual quality (lighting, materials, textures, finishes, reflections, window views) and smoothness on mobile and PC, staying within `tools/perf_budget.json`. Customisation comes after the quality work. Lighting stays the same in every room (no light change when moving between rooms), and every room should feel cosy. PC movement must be smooth with no stutter. Plans on GitHub must stay up to date: every agent updates `docs/REAL_PLAN.md` (rows ticked, new rows added for work started) and `docs/STATE.md` in each PR. To stop agents undoing each other's work: read CLAUDE.md, HANDOVER, STATE, NOTES, REAL_PLAN and recent HISTORY lines first; merge main just before merging your PR and take the next free VERSION then, with one HISTORY line; if main changed the same code keep main's change and build on it, never revert another agent's work without the client's say-so; when changing a file another running agent also edits (especially `20_go.js` and the lighting and HD files) warn the others; one PR per task; paste `tools/checks.py` results and run `house/privacy_check.py` before merging; merge only when green; show visual changes with before and after pictures at phone and PC size. Usage: write the plan rows first and push them, push work in progress early and often, Sonnet-class for small fixes, a stronger model only for lighting or bake, performance or hard cross-file work, few threads, read only the files you need, don't repeat full checks.
**Where later decisions win:** the client has allowed furniture work she asked for herself (stair curtain, entrance shoe furniture, her two lamps, the beer shelf, projector and bedroom 1 storage, kitchen plinth, larder, cat home, bathroom furniture and textures, blinds, garage and office pieces, bin cupboards) and her own moved pieces (her Share links). Options are off by default; her base wins.

**Her rules (every one holds):** lights never change as she moves or turns; lights, lamps, glows and reflections look natural; Walls and Floor hold surfaces only, Lights holds light only, a room's Designs card is the one place to add or swap things; all walls, ceilings and floors stay customisable; ceilings stay white; no time of day outside yet, and Gardens and Next door start off; ask her questions as pop-up choices with a recommended option; "my changes" or "make this the base" means putting a Share link's edits into the base (`house/base_edits.json`, `client_finishes.json`, `plan_finishes.json`; the doors in `survey_data.FIT_DOORS`); a perf budget raise is her call each time and one yes covers that raise only; the home address and any Street View picture never go in the repo, in a file, a commit, a PR or a picture; furniture and layouts stay as she set them.

**Decisions from 29 Dec:** the bath and sinks stay white with steel-look fittings (taps centred at the back, plug in the middle, plug holes and overflow in steel); the upstairs bathroom has a flexible rail fixed to the ceiling with a white curtain and several light options that don't collide; the blackout blind doesn't change the room's light; one menu for the whole house with a tab a room (look approved, PR 663); the bin cupboards are measured across the porch, the meter side at most 40 cm deep and the bin side 60 cm or more; the mower, ladder, strimmer, shears and garden tools live in the garage.

**Waiting on her (ask once, as a pop-up choice):** the front door's width; whether the skirting flicker by the upstairs sink is gone; the ceiling box's position in the bathroom; the cat hole's size; how fast textures load on her PC and iPhone (open the site twice and say the seconds); also a front garden photo, the boiler pipes' photo, screenshots of any two-shade wall or speckled edge.

**Each open PR: state, next step, what to expect:**
- **PR 666, release 1** (branch `claude/release-v7-08`): parts 657 garage designs, 656 office fridges and screens, 659 blinds and curtains, 660 the office ceiling light, 654 bin cupboard depth, 655 weakest surfaces and speckled edges, 665 photo queue (the hitch-walk fix), 658 upstairs bathroom. State: merged together onto V7.07, quick checks 11/11, browser checks were running (29 Dec, 03:00). Next: when every browser job is green, `git checkout -B claude/release-v7-08 origin/claude/release-v7-08` then `python3 tools/ship.py "release 1: garage, office, blinds, bin cupboards, surfaces, photo queue, bathroom" --pr 666`, then close the part PRs 657, 656, 659, 660, 654, 655, 665, 658 with "shipped in 666". A red `hitch-walk` ("warm-up never finished") gets one re-run; PR 665 is its fix.
- **PR 663, release 2** (branch `claude/project-thread-0wqs14`, includes 661's larder, litter trays and cat homes at 80e91a87): one menu for the whole house, a tab a room (N800-N804, N806, N807). Its browser checks have never finished. Next: after 666 merges, merge main into it once (expect conflicts in `22_kitopts.js`, `23_finish.js`, `25_dock.js`: keep 663's menu code; `KOPT_CARDS`, `koptTrays`, `bedOptCard`, `officeCard`, `roomDesigns`, `koptPlan` are gone, so drop any line bringing them back; a new or changed group only needs a `part` in `KOPT()`), place 666's new groups (garage, office, blinds, bathroom lights), push a normal commit, wait for green, ship with `--pr 663`; close 661 and 648 as folded in.
- **PR 662** (made-to-fit round 2, N742, N743, N745): draft; the living room bench isn't wired and nothing has been looked at. After 663.
- **Old drafts to close once shipped:** 648 (plan only), 649, 652 (inside 661), the WIP branch `claude/project-thread-gjhbo3-n795-wip`.
- **Watch out for:** a commit with `[skip ci]` in its message starts no checks, so push one normal commit; every merge to `main` cancels the publishing run before it (merge in groups, let one finish: about 35 minutes once started; runs queue behind PR checks); always `git checkout` the PR's own branch name before `ship.py` (a renamed local branch merged a PR without its VERSION, fixed by PR 664); run `npm ci` once so `checks.py --quick` can run its `names` check.

**Later work (not started):** outside finishes (front door colour, grass depth, brick, garage door, Georgian bars, porch), the basket pantry, a split larder, the living room bench (662), N805 (Walls, Floor and Lights cards in the new look), edges breaking up while moving (speckle, N753), mirror checks by day, on a phone and in the living room, the stairwell down to the kitchen as one colour, the main bath's finish, HD surfaces (N825).

**Only in the old project's files (won't carry over):** before and after pictures at phone and PC size (folders such as `bathrooms/`, `larder-cat2/`, `garden-trees/`), a few WIP patches, and the chat. Anything that matters is in this repo's docs; take new pictures as you go and attach them to the PR.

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
