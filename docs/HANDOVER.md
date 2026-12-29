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

## Take over now: 29 Dec 2026, main V7
**What is live (main, V7, 29 Dec):** everything to V6.100 plus V7 (PR 643: on a slow computer the warm-up no longer waits behind every
photo, N756). Versions now go V7, V7.01 ... (`ship.py` FROM = "7.00"). Since V6.91: V6.92 to V6.97 (HISTORY lines, the publish guard N754,
the walk's real hitch N755, bathroom tiles, plan tidy, drive tracks N733); V6.98 textures (white doors, mat pile, bathroom tiles); V6.99
upgrade tracking (planned, bought, done); V6.100 made to fit round 2. Emma: "Bathroom looks good at 6.99". Her V6.100 link had 0 page errors.

**Ship in this order** (one at a time; after each, merge main into the next): **650** (light files only, any time) → **647** → **645**
(both `base_edits.json` and `seedBase`; 645 alone touches `25_dock.js`) → **646** → **644** → **652** → **649** → the kitchen WIP branch
`claude/project-thread-gjhbo3-n795-wip` (the boxed strip over the back door and three more layouts; make it a PR after 646) → **648** last
(N800 tags every `KOPT()` group, so it goes after all the groups exist; it rebuilds the Designs card in `25_dock.js`). Every one from 646 to
the WIP branch edits `house/model.py`, `survey_data.py` and `22_kitopts.js`: expect small conflicts in the slot lists; keep both sides.

**Open PRs, in that order's detail** (each: merge main into it, renumber its section and rows if they clash with main, `tools/checks.py
--quick`, push, wait for CI green, then `python3 tools/ship.py "her words" --pr N`; never merge any other way):
1. **PR 647** (N758, branch `claude/project-thread-8s69xz`): her V6.100 link is the base: 6 larder rows in `house/base_edits.json` (40
   rows), her colours and Designs in `client_finishes.json` and the plan scheme v7 (`plan_finishes.json`), and `seedBase` gives each base row
   once, so devices seeded before get the new ones. Not taken: `kopt.larder.bags` (a piece no longer in the model). CI was running.
2. **PR 645** (N770, `claude/project-thread-udzyl1`): the WC mat fits round the pan and goes where the toilet goes; it drops the base's two
   mat rows (a "dropped" list in `seedBase`). Also built: N771 WC designs (slots 162 to 165: mirrors, over the door, half panelling, prints;
   toilet and basin untouched) and N772 the lower landing's side wall (slot 170), not looked at yet: stand in it facing x 467 once.
   Clashes with 647 in `base_edits.json` and `seedBase`: ship 647 first, then merge main here and keep both (each row once, and the dropped list).
3. **PR 644** (N780 door, `claude/project-thread-ttmgtv`): four kitchen door options on the kitchen's Designs (slot 180): slider on the
   wall (recommended: no building work, never covers her switch), pocket, bifold, concertina; her open frame stays the plan. Main merged at
   b34574d, CI pending. If PR 648 lands first, give group 180 its `part`.
4. **PR 646** (N790 to N794, `claude/project-thread-gjhbo3`): gas pipe from the boiler's gas to a gas hob or cooker, two more boiler covers,
   a layout in the bar's space keeping her two stools, the boiler's pipes stop at the bar (her words: none further down till her photo), the
   tall unit clear of her door. Shows "dirty": merge main and fix the conflict.
5. **PR 648** (N800 to N803, `claude/project-thread-sb9bn0`): the Designs menu by part of the room, then every menu the same way (N800 to N807,
   section 101 on its branch). Only the plan is pushed. Build N800 (each `KOPT()` group gets `part`) and ship it first, then N801 to N807 in order. N800 covers the groups the other PRs add: the WC's 162 to 165, the lower landing's 170, the door's 180, the litter trays' 148 and 196.
6. **PR 649** (N810, `claude/project-thread-vv2jni`): built-in litter trays, part built. The pieces are in `model.py` and
   `survey_data.LITTER` (a jumbo open tray, 60 × 42 × 14, with a 23 × 26 way in). The WC can't take one: only 34 cm is free beside her
   moved toilet. Recommended: a lift-lid tray in the hall's shoe bench (made 48 deep) and a pull-out drawer in the larder under the stairs.
   Left to do: the page slots in `22_kitopts.js` (196 larder, 148 hall), the hide list in `koptHidden`, `check_model`, one look, then ship.
   Kitchen thread: it touches the larder.
7. **PR 652** (`claude/project-thread-dul79w`; its rows N790 to N795 clash with PR 646's: renumber to N821 to N823's ids): larder
   `slim` and `coffee`; a cat flap in the vent (PetSafe Staywell 4-way, `survey_data.CAT_FLAP`, size assumed); a cats-and-cleaning
   layout `share`; her cat tree is slot 190's plan; the bowls (two steel wet, a china dry plate, steel water apart); `cupboard.socket`
   on the far wall 175 up (a guess from her words; fridge and pad share a double socket); a Pet Remedy low-voltage heated pad (42 × 38,
   15 W, viovet.co.uk) in place of the hammock. Left: the home and dens layouts still draw the old wall heater (swap for the pad or drop
   it); one look inside the tree layout; CI; ship. The oven needs its own supply (an electrician to confirm). Nothing of the cats' in the
   boiler cupboard.
8. **PR 499** (N270, bake the living room): old; overlaps N685. Close it unless a look shows the living room still differs.

9. **PR 650** (N824 here; its branch `claude/project-thread-layw95` says N780/N781, which clash with the door: renumber): lights fade
   between rooms instead of switching. Cause, confirmed: the phone's (and Fast's, `?pool`) 8 pooled lights were handed to the nearest
   rooms' lights at a doorway in one frame, and the warm-up's off-screen visits left the pool shuffled. Built: `fadeSet`/`fadeTick`/`fadeNow`
   (0.45 s each way), `poolPick` keeps a light in its slot, `poolKeep`/`poolBack` after a visit. Measured on the phone walk: 0 lights jump
   (41 on main). Left: CI, one look, ship. Its rows are section 100 now. Suspected, unchecked: by day on a phone the sun's shadow box switches at the living room door (`sunAt`).
   PR 649's section also says 101: renumber it.

**Her asks of 28 and 29 Dec as rows** (`docs/REAL_PLAN.md` section 104 has each brief: goal, files, what's decided, done when, clashes):
kitchen layouts and boiler covers (PR 646, then N820), the larder (N821), the cat cupboard's bowls (N822) and socket and a real heater
(N823), the kitchen door (PR 644), the WC mat and designs (PR 645, N771), litter trays (N810), light that never jumps between rooms
(N824, PR 650) and HD surfaces (N825), the Designs menu then every menu (PR 648, N800 to N803), more options elsewhere (N772).
Older open rows: N753 edge speckle (her picture), N731 front door colour, N732 grass depth, N677 brick, garage door, Georgian bars; N740 to
N746 made to fit round 2 (check what V6.100 built first).

**Can run side by side:** the Designs menu (N800s, `22_kitopts.js`/`25_dock.js`/`16_cards.js`), the light (N824, N825: render loop,
lights, materials), the cat cupboard (N822, N823) and the WC (N771) touch different files. **One after another:** everything in the kitchen
(PR 646, PR 644, N820, N821, N810's larder tray) shares `model.py`'s kitchen and larder and `22_kitopts.js`: one thread, in that order.
`base_edits.json` and `seedBase`: PR 647, then PR 645.

**Waiting on Emma** (ask once, short): the cat hole's size; a front garden photo; screenshots of the bathroom wall over bedroom 2's
doorway, any wall with two shades, and the speckled edges (room and device); a photo of the boiler pipes under the bar (N794); which litter
tray places she wants built first (she said the larder or the downstairs WC, and the hall).

**Start prompt for the next team** (Emma pastes this):
> Continue the Demma Home project in the GitHub repo emmachilds98-wq/Demma-Home. Read CLAUDE.md, then docs/HANDOVER.md "Take over now"
> and do it in its order: ship the open PRs (647 first) with tools/ship.py, then build the rows in docs/REAL_PLAN.md section 104. Use at
> most four threads, one for the kitchen and larder. Check lightly, push every commit, never write my address.

**Her rules (in her words in `docs/DECISIONS.md` and `CLAUDE.md`):** never write her address or anything that pins the house (run
`python3 house/privacy_check.py` before every commit; do not paste her Share links into the repo, read them with `tools/pull_edits.py
--link` and keep only the numbers); furniture and layouts are finished except what she asks for; lighting the same in every room, warm,
cosy, always on; every wall, ceiling and floor customisable; no time-of-day for outside beyond the evening look; she reports bugs, you
check lightly (`tools/checks.py --quick`, privacy check, one quick look, push, let CI run); few threads (3 to 5), plan rows first, push
at once; merge a completed green PR without asking (she said so).

**Checks and budgets:** `tools/perf_budget.json` is law: rtx draws house 175, landing 230, living 410, shaders on the spot 3; iPhone
landing 239, living 273, house 175; photos 9.2 MB, first visit 15 MB. **Never raise a budget yourself**: ask her (she has said yes only
case by case, e.g. the landing 256, photos 6.8 MB, then). CI runs: build, bake, page, site, features, taps-390, taps-1280, hitch-walk,
hitch-speed. A red check with numbers over budget is real; a screenshot timeout is the known one (PR 617). Row numbers: take the next free
number at the end of the plan and check the open PRs' rows first (the 680 clash above).

**Order:** the open PRs above, then section 104's rows; the parked rows below stay parked. Each team: claim with `python3 tools/claim.py N###`, build on its own `claude/...` branch, push every commit.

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
