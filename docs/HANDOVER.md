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

## Take over now: 28 Dec 2026, main V6.81
**What is live (main, V6.81):** Emma's own Measure version is the base the site opens with (V6.62, `house/base_edits.json`); the evening look; the
speed work of PR 611 (house pieces that differ only in colour share a draw on a PC); every door opens (room doors, back, garage, boiler
cupboard, kitchen cupboards and appliances, the bedroom 1 option doors; N650 to N669, rows done); looped carpet; gardens, front and back;
two more kitchen designs and the cat home; the hitch check split in two (`hitch-walk`, `hitch-speed`).

**Open PRs (all drafts; each needs main merged in, its rows renumbered if they clash, then `tools/ship.py`):**
- **PR 624** (N678): the pavement dark grey tarmac. Small; CI was still running. Merge first.
- **PR 617** (N680 to N685, lighting thread): no bloom, highlights the lamp's own size, one shade moving or still, the battens even, less blue,
  the living room lit the same from the hall. It carries the fix for the CI failure `Page.screenshot: Timeout` (taps-1280, sometimes site),
  which is also red on main. Conflicts with main. **Its N680 and N681 clash with the cat cupboard's N680/N681 already on main: renumber
  theirs.** It touches `01_renderer`, `09`, `11`, `12`, `16` to `19`, `20_3`, `20_5_go`.
- **PR 620** (N690 to N694): both bathrooms from her photos, roof tiles dark brown, the sloped ceiling hole closed, wall seams. Conflicts;
  one red check (taps-1280, the same screenshot timeout). Not yet looked at in a browser by its author.
- **PR 623** (N700 to N702, and the next storage designs as rows N730 to N736): more made-to-fit furniture and storage as new Designs choices (off by default). Conflicts. `names` fails only
  in a sandbox without node deps. Its N703 (look at it rendered) is not done.
- **PR 625** (the larder thread): replaces the larder bags layout and more larder designs; do not fold her larder-bags edit in until it lands.
- **PR 626** (N690, N692): mirrors reflect their room at rest, not only on a click, and the mirror's edge speckle; built on PR 617, so ship it after 617. **Its N690/N692 clash with PR 620's N690/N692: renumber one side.**
- **PR 628** (draft): the main bathroom's second round (after PR 620). **PR 629** (draft): the stairwell.
- **PR 499** (N270, bake the living room): old, conflicts. Do not merge as it stands; its piece (the living room's shell taking the baked light)
  overlaps PR 617's N685. Decide after 617 whether it is still needed.

**Open rows and the cause of each** (`docs/REAL_PLAN.md`; tick or fix the rows' states as you go: several still read "Built, PR open" for work
already merged, e.g. N620 to N622 and N634/N673):
- **N710, her kitchen door and switch as the base** (section 97): she widened the kitchen door to 80.4 and moved its switch; both are in her
  link only. Next step: put them in the base and sweep the swing. **N711, 8 page errors** in her link on PC (V6.79): next step: reproduce in her
  base, read the console. **N712, mirrors reflect only when clicked**: already built in PR 626 (N690): finish it, do not start again. **N713**: the rest of her saved edits (guitars,
  WC toilet and mat; not the larder bags, PR 625 replaces that layout) go into the base with N710: she said "do all my changes".
- **N601 bathroom tile ends, N603 paint splits, N605/N606 wall and stair line:** looked at 27 Dec; N601 and N603 are open (PR 620 may cover
  the bathroom).
- **N675 to N677 the outside's finishes** (brick courses, grass depth, roof tile, porch, garage door, front door) match her street picture
  (not stored): textures thread; N677 open.
- **N608 her look is the base:** part done (doors, office, mirror, finishes); the rest of her edits (out from wall, lamps, what she took out)
  were folded by hand; keep `base_edits.json` in step with her newest Share link only when she says "make this the base".
- Waiting on her: the cat hole's size and whether the boiler cupboard is for the cats (recommend no); her front garden photo; the
  rest of `docs/STATE.md` "Open with the client".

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

**Order:** 1) merge 624; 2) bring 617 up to main (renumber, resolve), ship; 3) 620, then 623 (each: merge main, quick checks, ship); 4) N710
(her kitchen door and switch), N711 (page errors), N712 (mirrors); 5) decide 499; 6) N601/N603 and the outside's finishes; 7) the parked
rows below stay parked. Each team: claim with `python3 tools/claim.py N###`, build on its own `claude/...` branch, push every commit.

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
