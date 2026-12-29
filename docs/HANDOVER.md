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

## Take over now: 29 Dec 2026 night, main V7.25 (read this part first)
**Planned next (29 Dec, her words: "plan that for next team"):** the blinds and window dressings look buggy, the office (bedroom 3) roller blind most. Plan only, nothing built: `REAL_PLAN.md` section 117, rows N966 (see the fault first, phone and PC, open and closed, inside and from the doorway) to N969.

**State at 19:55, the client at 98% usage.** Main is V7.25 (V7.23 item textures, V7.24 the larder under the stairs with the ninth design "oak crates", boiler covers, cat cupboard bowls and the WC designs, V7.25 the living room window bench). V7.25's publishing run was still going at 19:55: a merge to `main` cancels the running publish, so merge nothing until it finishes (about 35 min once started).
**Open PRs and what each needs (merge main in first, take the next version at merge with `tools/ship.py` from the PR's own branch name, merge in one group):**
- **679** (N950-N958, bedroom wall cupboards and features): conflicts with main, and its `browser (site)` check fails on every run: a tap on Bedroom 2's walls opens no card at all (reproduced locally; master and kitchen work, main passes). Cause not found; look at its new bed2 items being visible or pickable by default and at the `slotOf` room filter in `23_finish.js`. Another thread was fixing it.
- **685** (N909, N966-N969: lighter checks and the blinds plan): draft, held. Her card "loosen the checks?" is unanswered.
- **687** (docs only, N970-N978: the main buttons' plan): draft; her card "which main buttons?" is unanswered, so the section may change. Nothing built.
- **688** (N932, N933: the shops' pieces in each room's Designs list by part, rugs, plants, lamps, dressers; with labels on, a shop piece says its shop and price): checks were not finished; the label tag (`shopTags` in `27_house_menu.js`) was still hidden in a test, probably because it is drawn only when a frame is (see its last commit); look at it in a room with labels on. Phone picture still to take. Pictures in project files `shop-pieces-n932/` (won't carry over).
- **689** (N970: the stair wall's lowest picture ledge shows whole from the living room): the wall paint must stay clipped and the ledges must not move.
**Cheap rules:** push every commit; `[skip ci]` in a commit starts no checks; a failing check gets one re-run; her usage is nearly spent.

## Earlier: 29 Dec 2026 evening, main V7.20
**Update after V7.20 (29 Dec, 17:45, the client at 89% usage):** shipped today after V7.13: V7.14 shower curtain (672), her Share link as everyone's base (673, N890), the Designs Plan marks (674, N900), V7.19 menus (677), V7.20 the bathroom's ceiling box off the slope's top and its light over the bath where she circled (678; both E, `survey_data.VENT`, `LIGHT_AT`). On their last CI checks, shipping themselves: 680 (N940-N942 curtains with no gaps, blinds in the window) and 679 (N950-N958 bedroom wall cupboards, wall features, made-to-fit). 681 (N960-N964 textures: calmer wood, smoother gloss and fridge, plastics and books on shared textures) is on CI and ships itself; what's left is in REAL_PLAN N964. Draft, its thread saved the work: 682 (N920-N939 larder under the stairs, cats, boiler, WC, garage designs; **she chose the made-to-fit larder cupboards as the plan**). **Next team, first:** check whether 680, 679 and 681 merged and ship (`ship.py`) any that did not; then finish 682 and the menus draft: merge main in, `checks.py --quick`, push, let CI go green, `ship.py`. New ask, not started: **ideas listed under the part of the room they go on**, in every room (e.g. the hall display case under the wall opposite the stairs). Not started: the living room bench and wall designs, which need the sofa and media wall rebuilt as house items first (N745).

**Next for the menus (29 Dec, planned, not built):** the main buttons go down to View, Rooms, Edit and Plan. What moves where, and the order: `REAL_PLAN.md` section 118 (N970-N978), after N909 and N932 land.

**Earlier the same day (V7.13):**
The last team's queue is all shipped: release 1 (PR 666, V7.08: garage, office, blinds, bin cupboards, surfaces, photo queue, upstairs bathroom), the one menu for the whole house with the larder, litter trays and cat homes (PR 663, V7.09), the kitchen layouts without the bar (PR 671, V7.10), the outside's lawn, garage door and front door (PR 668, V7.11), steady shadows and smoother thin lines (PR 670, V7.12), and made-to-fit round 2's bedroom 2 window seat and eaves doors (PR 662, V7.13). Every part PR and old draft is closed (654-661, 665, 648, 649, 652). No PR is open from that queue. Still open from it: N745, the living room window bench (the sofa must become house pieces first so the menu can hide it); N881 the skirting glitch by the upstairs sink (needs her picture). Branches: this environment can't delete them; about 50 are merged into main and safe to delete, by her on GitHub (or turn on automatic deletion of head branches).

**Live:** main is V7.13 (see above); at V7.07 (V7.01 to V7.07: lights fade between rooms, the WC mat and designs, the kitchen door options, the kitchen gas pipe and boiler covers, and her V6.100, V7.01 and V7.03 Share links as the base: `house/base_edits.json` 49 rows, `client_finishes.json`, `plan_finishes.json`). The site republishes on every push to `main`; one run at a time matters, because a merge **cancels the running publish**. Merge in groups, let each finish (about 35 min once it starts; a queue of PR checks can delay it for ten more).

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

**Waiting on her (ask once, as a pop-up choice):** the front door's width; whether the skirting flicker by the upstairs sink is gone; whether the bathroom's ceiling box (now off the slope's top, toward the door) and light (over the bath) sit right; the cat hole's size; how fast textures load on her PC and iPhone (open the site twice and say the seconds); also a front garden photo, the boiler pipes' photo, screenshots of any two-shade wall or speckled edge.

**Watch out for:** a commit with `[skip ci]` in its message starts no checks, so push one normal commit; every merge to `main` cancels the publishing run before it (merge in groups, let one finish: about 35 minutes once started; runs queue behind PR checks); always `git checkout` the PR's own branch name before `ship.py` (a renamed local branch merged a PR without its VERSION, fixed by PR 664); run `npm ci` once so `checks.py --quick` can run its `names` check.

**Later work (not started):** outside finishes (front door colour, grass depth, brick, garage door, Georgian bars, porch), the basket pantry, a split larder, the living room bench (662), N805 (Walls, Floor and Lights cards in the new look), edges breaking up while moving (speckle, N753), mirror checks by day, on a phone and in the living room, the stairwell down to the kitchen as one colour, the main bath's finish, HD surfaces (N825).

**Only in the old project's files (won't carry over):** before and after pictures at phone and PC size (folders such as `bathrooms/`, `larder-cat2/`, `garden-trees/`), a few WIP patches, and the chat. Anything that matters is in this repo's docs; take new pictures as you go and attach them to the PR.

**Known faults and how to test them:** `hitch-walk` stalls (see rule 3; test: CI's `browser (hitch-walk)`); the stair wall's two shades and speckled edges (655 works on them: look from the stairs at the edge of thin pieces); PR 658's glitch on the skirting beside the sink (look from the sink toward the bath). Test a base change by opening the site in a fresh browser profile (the base seeds once per row).

**Waiting on Emma:** the cat hole's size; a front garden photo; the boiler pipes' photo; screenshots of any two-shade wall and speckled edge with room and device; which litter tray. Parked by her: N229, N234, N235/N275, N228, N262, N267, N340-N344.

**Order to work in:** (the queue 666 to 662 is shipped) Opus rows (light and surfaces N825 to N781 follow-ups, N731 front door, N732 grass, N677 brick, garage door), then N740-N746 made to fit where not done. Kitchen, larder and cats share `model.py`, `22_kitopts.js` and `survey_data.py`: one thread, in order. The Designs menu files (`22_kitopts.js`, `25_dock.js`, `16_cards.js`) clash with every new design group: land 663 before adding groups.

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
- Checks cost (29 Dec, client: "make this how all future teams run"): look at CI once when it should be done; re-run a failed job at most
  once, only for a shown flake; group finished PRs into few releases. Docs-only PRs and main merges that equal a green PR's tree skip the
  browser checks (N909, `build.yml`). The full rule is in `CLAUDE.md` ("How checks run").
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
