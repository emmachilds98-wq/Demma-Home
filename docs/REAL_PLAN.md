# Real rooms: every room as real as the living room, and yours to change

Written 5 Nov 2026 (V2.16), at the client's request: "overall now though the shape and way the house looks matches the house now and we
should focus on a plan for the next upgrade that makes the render quality better, items look more real like the living room and im able
to adjust and edit the houses decor and look."

**Agents:** start at `docs/HANDOVER.md` "Now"; the open work is section 32. Claim a row (`tools/claim.py`), one row a PR, shipped with `tools/ship.py`. The
rules in `CLAUDE.md` hold above everything here: privacy first, the old design (the 3D is the site, floating pills and panels), say
less, core plan vs options, every size from a cited source, regenerate rather than hand-edit pictures. The old finishes plan is `docs/archive/FINISHES_PLAN.md`.

---

## Sections 1–28: archived (N250)

Sections 1–28 (5–23 Nov 2026, R1–R8 and N1–N228) are in `docs/archive/REAL_PLAN_1-28.md`, whole. A code comment or note that says "REAL_PLAN section 20" (or any number up to 28) means that file.

**Done there (197):** R1, R2, R3, R6, R7, N1, N2, N3, N4, N5, N6, N7, N8, N13, N14, N15, N16, N17, N18, N19, N20, N21, N23, N24, N25, N26, N27, N28, N29, N30, N33, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43, N44, N45, N46, N47, N48, N49, N50, N51, N52, N53, N54, N55, N59, N60, N61, N62, N63, N64, N56, N57, N58, N65, N66, N67, N68, N69, N70, N71, N91, N93, N97, N103, N72, N80, N81, N82, N85, N84, N94, N95, N98, N87, N88, N89, N90, N92, N96, N99, N100, N101, N102, N104, N105, N106, N122, N123, N107, N108, N109, N110, N111, N112, N113, N114, N115, N116, N117, N124, N118, N119, N120, N121, N125, N126, N127, N128, N129, N130, N131, N132, N133, N134, N135, N136, N137, N138, N139, N140, N142, N143, N144, N145, N146, N147, N148, N149, N150, N151, N152, N153, N154, N157, N158, N159, N167, N162, N164, N165, N166, N168, N169, N170, N171, N173, N174, N175, N176, N177, N178, N179, N180, N182, N183, N184, N185, N186, N187, N188, N189, N190, N191, N192, N193, N195, N196, N198, N199, N200, N202, N204, N210, N208, N211, N207, N209, N212, N213, N214, N216, N217, N218, N219, N220, N221, N222, N223.

**Not done or done in part there (28; each row's state as it was):** R4 (In part (V2.17–V2.22, V2.24, V2.44)); R5 (In part (V2.18, V2.19, V2.40, V2.41)); R8 (In part (V2.30, V2.31, V2.42, V2.43)); N155 (Against a decision: the client asked for smooth); N156 (Not the hall: its view faces the doorway down at); N9 (In part (V2.46)); N10 (Needs the client); N11 (In part (V2.60: the glide and the walk)); N12 (In part (V2.64: the photos a few at a time, the); N22 (In part (V2.68: the lawn; KTX2 is N31, WIP in); N31 (In progress: #133 (build side only, WIP); Emma); N32 (In PR (V2.82): the carpets, the blanket, the); N31 (Waits on the client); N86 (V3.35: the laminate's joints and planks (seams),); N31 (PR #133: paused, do not merge till Emma says yes); N141 (Half done V4.8 (the chenille made at build,); N160 (Open); N161 (Open); N163 (On hold (the client, 13 Nov 2026: "No time of day); N172 (Walls done (V4.15: in the walls' own shader, no); N181 (Open without Gardens and Next door on a phone and); N194 (Done in part V4.37: 20_go.js (110 KB, 1,017); N197 (Reviewed V4.32: already built as real pieces); N201 (Open Emma, 21 Nov: "we'll look at lighting later); N203 (Step 1 done V4.44. V4.39: the 14 top-level lets); N205 (Open (on hold)); N206 (Planned (22 Nov): section 27, N213–N222 (Emma, 21); N215 (Closed 22 Nov: Emma, "Code is enough" (the).

## 29. Next: more of the house hers to change, and the whole house better made (23 Nov 2026, V4.50)

Emma, 23 Nov 2026, at V4.50: "Looks great at 4.50. Write the next improvements we can do to make it more customisable and improve
quality of the whole house." A review of V4.50 against her words (`docs/DECISIONS.md`) and every done row's "Left". The rules as ever:
the old design (a tap opens a card; pills and swatch rows; no lists, menus or dashboards), say less, every size cited, options only
until she picks (CLAUDE.md), nothing stays local (push every commit), one task a PR, its row ticked. The model for a new card is N209's
floor card and N216's woodwork: the card names the room and what's on it, one row of swatches, "The plan's" to go back, kept in `S.fin`,
in the look link, saved looks and Send, checked by a tap in `check_site.py`.

**Stream A, more hers to change** (the rooms she can't yet change at all first)

| Task | What | Files | Waits for | State |
|---|---|---|---|---|
| N224 | The kitchen's look. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N225 | The bathroom and the WC. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N226 | Each door its own. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N227 | Each window dressed on its own. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N228 | **Lighting, room by room** (her "lighting later when the house is right"). Found: each ceiling's card has bulbs and a fitting (`finBulbTray`, `finFitTray`); no wall lights, lamps' light or a scene per room. Do: a room's light card: the fitting, wall lights, a lamp's glow, warmth and how bright; the living room's scenes as the model; with N201's check on her devices | `23_finish.js`, `09_house_views.js`, `11_lights.js` | Emma: "when the house is right" | Open (later) |
| N229 | **Her storage picks built.** Found: N223's 12 ideas are options to look at. Do: the ones she picks get the core plan's treatment: build steps, a cutting list from the oak boards, a buy list, the fit proof (CLAUDE.md) | `house/storage_ideas.py`, `house/build_report.py` | Emma: which ideas | Open |
| N230 | Furniture, the last gaps. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N231 | A look's cost, and the whole house's. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |

**Stream B, the whole house better made**

| Task | What | Files | Waits for | State |
|---|---|---|---|---|
| N232 | Shop pieces that look like themselves. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N233 | Every new step in the site check. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N234 | **Her devices' check** (N201, with V4.45–V4.50). Found: nothing since V4.35 has been looked at on the iPhone 15 Pro or the RTX 5070: N214's float table (WebGL2 RGBA32F), the 16 px fields, the new oak pieces, the bake. Do: a short list for Emma (open, a room, a wall's colour, a swap, a look link, the storage ideas), what she sees noted; fixes as rows | `docs/HANDOVER.md` | Emma | Open |
| N235 | **The tape round.** Found: 39 sizes are still guesses (Measure). Do: Measure's list in the order that moves the plan most (the rooms in section 27's edits first), one evening's worth; the room gives way where it must (`survey_data.FIT`) | `house/measure.py`, `house/survey_data.py` | Emma's tape | Open |
| N236 | The made pieces' detail. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N237 | The first picture back under the old budgets. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |

**Order** (Emma, 23 Nov): N233 first (it guards the rest), N225 (bathroom tiles, the WC's toilet and basin; done V4.52), then N224 (splashbacks first), N226, N227 and N230 (hers to change), N232 and N236 (better made), N231, N237;
N225 with N224's answers; N228, N229, N234, N235 as Emma says.

**Questions for Emma:**
1. The kitchen and bathroom: which would you change first: the units' colour, handles, worktop, splashback; the bathroom's tiles and taps?
2. Doors: one style through the house, or each door its own?
3. Your storage picks (N223): which ideas to build?
4. When can you check the site on your iPhone and the PC (N234), and measure the list in Measure (N235)?

**N231, how to continue** (the helper's design, 23 Nov, not built): (1) `roomUps(room, noEd)` in `16_cards.js` skips the device's
edits; `lookRows(L)` in `23_finish.js`: each room but the living room, its rows with `S.fin` set for a moment to `finClean(L.fin)` minus
its rows with the plan's (by row key), the living room's from its fin row against the plan's paint, 11–16, 4, 17, rug and curtains;
`L.he` grouped by item (removed 0, add or swap `upCat`, w/h on an `op` item `UPC[it.k]`), `L.lay.layout[id].sw` `upCat`. (2)
`finSchDraw`'s chips "Name · £lo–hi", cached by the look's JSON. (3) A ~350 ms hold on a chip: `lookAside` + `lookPut` without the pill,
a toast of the difference ("£120–450 more than yours"), let go `lookMine()`; no wear on the click after a hold. (4) `lookSlim` adds
`rows: [[room, text, lo, hi]]`; `pull_edits.looks()` keeps them sanitised (room id regex, text `[\w '&.,()#:£×–/-]` ≤ 60, integers
0–1e6). (5) `build_report.saved_looks()`: a page per look (total, then Where | What | Rough cost).

**N227's WIN step** (for `check_site.py`, phone path beside WOOD; want title "Bedroom 2's window", plan "The plan's: a roller blind,
rolled up", st "Roman blind, deep blue · £45–130", k1 and sent "roman.blue", drawn 1, back [null, 0, plan], undone ["roman.blue", 1],
left null, and the link in a fresh page giving `finAll().bed2[70] === "roman.blue"`): open `win:bed2:0`, `[data-winkind="roman"]`,
`[data-winfab="blue"]`, read `#r3d-act-st` and `mw18-3d`'s `fin.bed2[70]`, count `userData.win === 'win:bed2:0'` meshes, copy the look
link (`#r3d-link`), `[data-winplan]`, `[data-finundo]`, `[data-winplan]`.

## 30. Emma's notes on V4.54 (23 Nov 2026)

Emma, 23 Nov 2026: "on 4.54 i still cant see down the stairs when stood in the front door and lighting looks different as i look in a
room from another than when i walk in it, all lights should appear as they do in the room even from a distance. im not changing lights
so it feels unnatural"; "movement on pc was also extremely slow" (asked: a choppy, laggy picture, not the walking pace). Worked side by
side by three helpers (branches `claude/n238-stairs`, `claude/n239-light`, `claude/n240-speed`), merged by the lead.

| Task | What | Files | Waits for | State |
|---|---|---|---|---|
| N238 | Down the stairs from the front door. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N239 | The same light from a distance. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N240 | The PC's picture choppy. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N241 | **Storage for the living room and bedroom 3: books, things and drying** (Emma, 23 Nov: "i need various types of storage for various items and books as well as other things and drying clothes"). Suggestions in `docs/STORAGE.md` (the living room: a radiator shelf with fold-down drying rails, the window seat's drawers, book ledges, a tray drawer; the office: a ceiling pulley airer over the radiator or a wall radial airer, a frieze shelf for books, drawers and a cable tray, pegs), cited, options only | `docs/STORAGE.md`, then `house/storage_ideas.py` | Emma: which | In the 3D as options V4.56 (Emma: "add your picks into the 3D as options"): bedroom 3's Storage ideas: a ceiling pulley airer over the window (90 × 35, hoisted, `st_airer`, `fit.SOURCES` pulleyairer) and an oak book tower in the window's corner (50 × 30 × 200, `st_books`; a shelf over the door won't go: the bifold's swing and the fanlight); the living room's options (helper, `claude/n241-living`): an oak radiator shelf with four fold-down drying rails (145 × 10: deeper would stand through the drawn curtains) and the window seat with two drawers (98 × 46 × 45, 400 runners; one at a time in the window corner), both off; each fit-checked, cited, a card picture. Next: Emma's pick, then build steps and a buy list |
| N242 | Real buys to look at, from different shops | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |

## 31. Ideas to look through: more storage, more pieces, more places (23 Nov 2026, V4.58)

Emma, 23 Nov 2026: "I just want the option to add more storage and look through ideas for things. Just make it easy to use and view
different configs of storage and furniture in rooms. Expand the catalogue you offer for options and where they go to." Options only
(CLAUDE.md): nothing is a build or a buy row until she picks. The old design: a tap opens a card; ‹ › and chips; no lists or menus.
Check lightly (CLAUDE.md).

| Task | What | Files | Waits for | State |
|---|---|---|---|---|
| N243 | A bigger catalogue, and more places for it. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N244 | Easy to look through and add. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N245 | **Ideas from N243's data.** Do: the Ideas pill fetches `data/ideas.json` when it first opens (cached), its pieces into `HCAT`/`HCAT_ADD`; set-ups put pieces in the room's spots by uses; a piece's ‹ › only `fits[spot]`; + Add storage the next free spot, a fitting piece; the living room its own Ideas pill from its three spots (a group of its own, its Edit mode untouched); today's ideas the fallback if the fetch fails | `room3d/24_ideas.js`; small hooks in `08_house_catalogue.js` (`syncAdds`), `09_house_views.js`, `tools/check_site.py` (IDEAS) | N243, N244 | Started (N281, 24 Nov): the pieces load (`ixData`/`ixLoad` in `24_ideas.js`: fetched once when Ideas opens, a swap or add card opens, or a kept piece needs one; into `HCAT` and `HCAT_ADD`). Left: the spots (set-ups by spot, `ixFits` from the spot), the living room's own pill, the IDEAS check_site step. Was: no code yet. Read and planned: add a hook object in `08` (`ADDAT = { f, need }`): `syncAdds` places an add row in a spot when `f(v, C, r)` matches one (box, `ax` from the spot's back, `flip` for x1/z1), and calls `need()` when a row's value is an unknown `sh…` key, so a kept N243 piece loads after a reload. In `24_ideas.js`: `ixData()` (fetch once, `v:1` checked), `ixLoad` (rows into `HCAT` as `R.SHOP`'s, `idea` kind with the ideas' builders as `ideaOptKey`, `uses`/`on` kept, pushed to `HCAT_ADD` so `heOk` takes them), `ixPlace(spot, C)` (back on its wall, centred, floor or hung, `ST_CARRY` as tall as the spot; no turned pieces), a `u` (uses) per theme, set-up adds `[key, x, z, y]`; `ixFits` from the spot; `ixAdd` ideas → free spot → free floor. The living room (not in `R.HOUSE3.rooms`; its spots in its own cm, `v3`): a preview group drawn as `livSwapDraw` does, a row per spot ‹ ›, no Keep. Left: all of it, then the IDEAS check_site step (written, not run) |

## 32. The full upgrade review (24 Nov 2026, V4.62)

Emma, 24 Nov 2026: "review the whole repo and write a full upgrade plan on how to improve the house model, how the app is laid out and
formatted and what it all offers. we should also review code, how agents work on this repo and improving everything." Four read-only
reviews (the house model; the app's layout and offer; the code, build and CI; how agents work) at V4.60–V4.62. Each row: Found → Do,
its size (S/M/L) and whether it waits on Emma. Check lightly (CLAUDE.md); claim a row before starting (A3); nothing stays local.

**Order:** stream A first (A7, A3, A4, A1, A2: they stop the waste and the clashes), then D1 and C3 (bugs), then the quick wins
(U7, U11, U12, U14, C14, D7, D12), then the big ones in this order: U1 Share, U2+U3 one way to edit and one Ideas, U8 undo, C1+C2 the
slots and cards (makes every later feature cheaper), U4+U5+U6 Plan, the shopping list and her PDF, then stream D's looks.

**The client's standing rules for this plan** (CLAUDE.md, DECISIONS): check lightly (quick checks and privacy, then push; CI does the
browser checks); nothing stays local (push every commit; helpers to their own `claude/...` branch); "Don't wait for CI" (24 Nov: merge when
the quick checks pass, then read main's CI result and fix what it finds); options only until she picks; "You can do all the things I don't
have to do". Claim a row before writing code: `python3 tools/claim.py N###` (N247).

**Side by side** (rows in different groups share no files; inside a group, one after another):
- **G1 tools and docs** (`tools/`, `CLAUDE.md`, `docs/`, `.github/`): N246 → N247 → N248 → N249 → N250 → N251 → N252. One lead; small PRs.
- **G2 the floor rebuild** (`20_4_house_build.js`, `22_bath.js`, `23_finish.js`'s curtains, the bake apply): N255 + N268 together, first after G1's N246.
- **G3 the finish code** (`23_finish.js`, `16_cards.js`, `22_*.js`): N253 → N254, then stream C's card rows (N265, N266) on top. Don't run C's
  card rows before N254: they'd be rewritten.
- **G4 the app shell** (`room3d_page.py`, `build_viewer.py`, `measure.js`, `page.js`): N261, N264, then N256 (hashed files).
- **G5 CI and the site check** (`.github/workflows/build.yml`, `tools/check_site.py`): N257, N258.
- **G6 the house** (`house/model.py`, `03_materials.js`, `build_textures.py`, `20_2_house_outside.js`): N272 → N273 (both `model.py`); N271 beside
  them (materials and outside only); N269 after N272.
- Later, with Emma: N270 (lighting "later"), N275 (her tape), N252's deletions (her OK), N262–N263 (big; after G3).

**First steps:** G1: write N246's markers check (ten lines in `tools/checks.py`), then N247's `claim.py`. G2: read `HBUILD` and `bakeApply`
(N268's Found) and add the `AFTER_FLOOR` set. G6: N272's radiators each get a Measure row (`house/measure.py`).

**Stream A: how agents work** (the review found 232 commits on main since 20 Nov; the shared docs changed in 34–94 of them)

| Task | What | Size | Emma | State |
|---|---|---|---|---|
| N246 | A7 conflict markers check. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N247 | A3 claim a row first. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N248 | A4 versions at merge only. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N249 | A1 the shared docs. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N250 | A2, A8–A11 a start a new team can read. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N251 | A6 build data outside docs/. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N252 | **A12–A14 branches and a red main.** 146 remote branches (47 merged), PR #133 open since 7 Nov; main's site job went red unnoticed. Do: HANDOVER's Now records main's last CI result and the next session fixes a red main first (one log read); `tools/branches.py` lists merged/stale branches; deleting them, auto-delete of head branches and closing #133 wait on the owner's OK | S | owner's OK to delete | Done in part (HANDOVER's Now records main's last CI; `tools/branches.py`; #133 closed 24 Nov with the owner's OK). Left for the owner on GitHub (a session can push only its own branch): delete the merged branches (`branches.py --names`) and turn on Settings → General → "Automatically delete head branches" |

**Stream B: the code, build and CI**

| Task | What | Size | Emma | State |
|---|---|---|---|---|
| N253 | **C1 one table for the finish slots.** Slots 0–97 are bare numbers; `finClean` (one 1,200-character ternary), `roomUps` (~40 if-lines) and `finApplyAll` each repeat a chain; every feature repeats Ok/Now/Ups/Apply/Set/Card; `store.set` 71 times. Do: `SLOTS[n] = {name, ok, ups, apply, plan}` the three loop over; `finWrite(room, patch)` | L | — |Done (G3): `23_finish.js` `SLOTS`, a row a slot or a run (n to): name, ok, plan, paint, apply, ups, copy; the doors' own row (`SLOT_DOORS`); `slotOf(k, room)`, `slotPlan`. `finClean`, `finApplyAll`'s palette, `roomUps` (16) and Paste loop over it; `finWrite(room, patch)` sets, drops the plan's, saves and draws by the rows' apply: the cards' 18 hand-written writes in 23 and 22_* use it (08's plant and ideas are another group's). Changes now lists a room's lines in slot order (bulbs and light after the floor). Checked: `checks.py --quick` 8 passed; CI the browser checks |
| N254 | C2 one card kit. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N255 | C3 the floor-rebuild hooks. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N256 | **C4 cache the app's code.** The 3D script, scene JSON and tour are inline in index.html, so every release re-downloads all of it. Do: hashed `room3d.<hash>.js` and `scene.<hash>.json` like three.js's; then load the customisation code on a card's first tap (N237's rest) | M | — | Part done (24 Nov 2026: `room3d.<hash>.js` and `scene.<hash>.json` on Pages, the scene preloaded; esbuild targets es2022 for its top-level await). Left: the customisation code on a card's first tap. Looked at after N254 (24 Nov): it isn't a cut-out piece. The 3D is one scope (`room3d_src.py` joins 32 parts), and `23_finish.js` (99 KB) and `08_house_catalogue.js` (82 KB) both run at the first picture (the plan's schemes for every room, her saved swaps). So it means splitting the 3D into real modules with exports, an L-size job that needs a browser run to prove the first picture. Do it as its own row, with a check that the first visit's MB drops |
| N257 | C5–C6 a faster, sturdier site check. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N258 | **C7–C10 build and CI hygiene.** JS inside Python strings is never linted; esbuild missing falls back to the CDN silently; `sizes` skips its catalogue checks with no site; the bake's cache key re-runs Blender on any comment edit; five CI jobs repeat their setup. Do: move the JS to `.js` files and lint them; fail on fallback under CI; run those checks first; key the bake on the geometry; one composite setup action, `hitch` only when JS or the house changed | M | — | Mostly done (G5, `claude/project-thread-ygxeo3`): one setup action (`.github/actions/setup`: Python, the font, the packages, Playwright's Chromium kept) for the build and every browser job; the build fails if `_site/three.*.js` is missing (vendor.py fell back to the CDN); the bake's key is house.json plus `20_*.js` through esbuild (comments dropped) and bake.py's tokens without comments, so a comment edit doesn't re-run Blender; `hitch` runs only when the 3D, the house, the speed budget, the packages or CI changed (the browser matrix comes from the build's `checks` output). `sizes` already runs on the built site in the build job, before the browser jobs. Left: the JS inside Python strings to `.js` files and linted (`room3d_page.py`, `build_viewer.py`: G4's files) |
| N259 | **C11–C12 per-frame work and leaks.** `declutter` traverses labels every frame, `shStag` the lights on phones; `MATS` never unregisters; drops dispose geometry but not materials; tile and kitchen texture caches grow. Do: cache labels and casters per floor/view, declutter on camera change, one `SPEED` object; unregister and dispose on drop; small LRU caches | S | — | Done (2 Dec): the labels and shadow lights' lists already cached (N322); a dropped fixture's materials leave `MATS` and are disposed two frames on unless the scene still uses them (`retire`, 03_materials; cached heads kept); the tile maps keep only those on show and the two last tried (each up to 12 MB). The kitchen's cache is bounded (a few keys sharing the photos) and stays. Main's red speed budget since 27 Nov fixed with it: `lazyApply` put the living room back without clearing N322's key, so from outside it stayed drawn (535 draws in the house's picture, now 203) |
| N260 | **C13–C15 lean.** Trailing version comments are ~17% of the source (lean counts whole lines only); 24 always-true `typeof` guards; one-off tools; the local server copied in six scripts. Do: count trailing comments, move history to HISTORY, a 200-character limit for new code; remove the guards and dead branch; `tools/dev/`; one `serve()` helper | S | — | Open |

**Stream C: the app's layout and what it offers**

| Task | What | Size | Emma | State |
|---|---|---|---|---|
| N261 | U1 one Share. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N262 | **U2–U3 one way to edit, one Ideas.** Storage ideas have five ways in; the living room edits through its own Edit mode and Look's paint while every other room uses cards. Do: the card everywhere (retire Edit and Look's paint block; Look = saved looks + "Tap any wall, floor or piece"); one Ideas pill in every room fed also by the living room's options, suggestions and ideas; drop the floor card's storage tray and the Ideas sheet | L | — | Open |
| N263 | U8 one undo. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N264 | U4–U6 Plan, the shopping list, her PDF. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N265 | **U9–U10 calmer panels and cards.** View holds 19 views, lights and a More of unrelated things; a piece's card up to 8 buttons, a wall's card four pickers and more. Do: View = views and lights; at most 3 main buttons + ⋯ on a card; walls one chip row Paint · Paper · Panels · Picture · Curtains | M | — | Cards done (G3): a wall's card one chip row Paint · Paper · Panels · Picture · Curtains (the living room's: Paint · Curtains), opening on Paint (`FIN_TAB`), the four pickers off its More; a card's More is ⋯ (still three buttons first). View done (G4, 24 Nov): the tape measure moved to Measure, the house's ceilings to Look; View is the views, the lights and their More. Checked: `checks.py --quick` 9 passed |
| N266 | **U7, U11, U12, U14 quick wins.** One word each ("The plan's", "Done", "Use this look", "Take it out"; "Tape measure" inside Measure); three chips on first entering a room and a "?" for keys on a PC; delete the retired shared page's buttons and the unused rail/bbar/places/moments; 44 px on the toast's button, the "Emma's look" bar below the rows | S | — | Words done (G3): the cards say "The plan's" (not "As planned"), "Done" to close a swap's or a shop piece's card, "Take it out" (not "Remove"). Rest done (G4, 24 Nov): three tips the first time in each room and a Keys button on a computer (`09_house_views.js`); the shared page's Save for both of you, Use the shared layout and Save for us gone; the rail, the bottom bar, the Menu bubble and the unused places and moments strips gone; the toast's button 44 px; Emma's look under the view's rows on a computer; "Tape measure" in Measure. Checked: `checks.py --quick` 9 passed |
| N267 | **U13 compare two looks.** Do: pick two in Look, an A/B pill with the cost difference | M | — | Open |

**Stream D: the house model**

| Task | What | Size | Emma | State |
|---|---|---|---|---|
| N268 | D1 the bake lost on any edit. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N269 | D2 the plan's rooms dressed. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N270 | **D3–D4 the bake wider and finer.** The living room's shell isn't baked (the light changes at its door); one 1024² atlas for the house (~8 cm a texel blurred); furniture gets no bounce and new pieces no contact shadow. Do: bake the living shell; 2048² or an atlas per floor; a per-room bounce level for pieces; a contact patch for every catalogue piece | M–L | lighting "later" | Open |
| N271 | D5–D6 the outside less like stand-ins. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N272 | D7–D8, D12 details. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N273 | **D10–D11 the furniture they keep, better made.** "Still upgrade the furniture we have" (20 Nov) isn't done (N197 was closed): the pine bed is square slats and boxes; shop sofas and chairs are 6–10 boxes; the artisan oak has razor edges. Do: rounded slats, a moulded headboard rail, a mattress tick and piping, keeping sizes; crowned, piped cushions on the shop sofas; `artisan` in `ROUND` | M | — | Part done (G6, 24 Nov): the pine bed (`model.master`): round oval slats (were square boxes), a moulded cap and a bead along the headboard's top rail, turned caps on the posts, the mattress piped top and bottom (`piping`) with side vents; sizes kept. Left, outside G6's files: the shop sofas' and chairs' crowned, piped cushions (`08_house_catalogue.js`) and `artisan` in `ROUND` (`20_4_house_build.js`, G2's) |
| N274 | **D9 the kitchen handles' shapes** (N224's "Left"; the bathroom's taps, mirror and panel the review also listed are done in V4.56/V4.61). Do: bar, knob, cup, none as shapes, not only finishes | S | — | Open |
| N275 | **D13–D14 measured sizes, sharper shadows.** The ceilings (235), slabs (25), roof pitch (35°) and both flights are guesses (39 in Measure); a room seen from the next has no ceiling-light shadows; the sun's whole-house box softens its edges. Do: Measure ordered by how much each size moves the picture (ceilings and floor heights first); a second shadow slot for the room seen through a door, or a tight sun box plus a wide one | S–M | her tape; Emma and Dave to say on shadows | Open |
| N276 | More ideas, better finishes | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N277 | More ideas, round two | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N278 | More ideas, round three | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N279 | Dining chairs and trolleys | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N280 | The garden in Ideas | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N281 | The shops' pieces reach the page | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N282 | Ideas that fit and look better | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N283 | The living room's design check and a build of its own in Build | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |

## 33. Phones first (24 Nov 2026, V4.81)

Emma, 24 Nov 2026: "The buttons on mobile are now really crowded and hard to use and read so fix how things appear and are used to be
ideal on phones. Share can be in settings and you should refurb the whole button and card structure." The rules as ever: the old design
(the 3D is the site; pills, the round dock and cards float over it; no dashboards, side menus, tab bars or lists of rooms), say less,
nothing stays local, a row claimed first (`tools/claim.py`), shipped with `tools/ship.py`.

| Task | What | Files | Waits for | State |
|---|---|---|---|---|
| N284 | Main green again. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N285 | The phone's buttons and cards refurbished. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N293 | The phone's taps check green again. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |

## 34. Ideas that belong: a place for each piece, made to measure where the shops fall short (25 Nov 2026, V4.82)

Emma, 25 Nov 2026: "So I can currently just drop furniture into the wrong rooms from the ideas area. Make a plan to make specific
fittings for areas that you deem would fit and make sense to have furniture and design any bespoke furniture needed to fit our design if
you can't find available furniture. This upgrade should make priority to make design and suggestion better."

Found (V4.82): Ideas' set-ups and + Add storage place a piece with `spotFor` (`08_house_catalogue.js`): against any free wall of the
room's box, picked by kind (`ixCands`), with only a set-up's own room words (`only`, `no`) to keep it out. Nothing asks whether that
piece belongs in that room or on that wall: a wardrobe can stand by a kitchen door, a desk in the hall, a piece land in a room's
bounding box past its real walls. N243's spots (`house/storage_ideas.py`, `data/ideas.json`: each with its uses and the pieces that fit)
are only storage nooks; the set-ups don't use them. The fix: every room gets its **places** (zones) designed first, each saying what
belongs there and why; Ideas only ever puts a piece in a place that takes it; a place with no good shop piece gets a piece made to fit
it, in the house's own style (artisan oak, the living room's and the office's look). Design comes first: fewer, better suggestions.
Options only, as ever: no build steps or buy rows till she picks one.

| Task | What | Files | Waits for | State |
|---|---|---|---|---|
| N286 | Every room's places, designed. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N287 | Ideas puts a piece only where it belongs. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N288 | The shops' best for each place. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N289 | Made to measure where the shops fall short. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N290 | Better suggestions: a few good set-ups, best first. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N291 | Places on the screen. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N292 | A check that nothing lands in the wrong place. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |

Order: N286 first (everything rests on it), then N287 (the wrong-room fix) with N292, then N288 and N289 side by side, then N290 and N291.

## 35. Rooms seen as they are through a doorway (26 Nov 2026, V4.89)

Emma, 26 Nov: "I'm looking at 4.89. I still can't see from room to another room accurately ie light and walls change as I walk in".

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N294 | The living room and the hall the same from either side of the door. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N295 | The strips and spotlights seen from other rooms. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N296 | The PC smooth and quiet again. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N297 | The PC's browser drawing without its card. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N298 | Land at the front door; fewer view buttons. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N299 | The whole house lit and drawn at once on a real card. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N300 | The whole house drawn a material at a time inside on the PC; CI kept in HD. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N301 | Stairs open and the living room's light steady. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N302 | CI's hitch walk in the pool. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N303 | Stairwell walls in their own paint, lighting smooth on the PC. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N305 | N303's stairwell walls really left out. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N306 | The stairwells' walls smooth. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N307 | The last box down the stairs, the living room's ceiling from the hall. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N304 | The bottom buttons for every room. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N310 | Walk out onto the drive and into the back garden; neighbours off by default. | | | Built (in full: `archive/REAL_PLAN_done_rows.md`) |
| N345 | Real glowing bulbs. | | | Built (in full: `archive/REAL_PLAN_done_rows.md`) |
| N346 | Every room's light lit, glowing softly. | | | Built (in full: `archive/REAL_PLAN_done_rows.md`) |
| N347 | Walking the stairs. | | | Built (in full: `archive/REAL_PLAN_done_rows.md`) |
| N348 | The hall as Emma's photos of 2 Dec, the tapestry steady, lights seen lit through doors. | | | Built (in full: `archive/REAL_PLAN_done_rows.md`) |
| N349 | Swap the hall's light between three. | | | Built (in full: `archive/REAL_PLAN_done_rows.md`) |

## 36. The full product review: faster, leaner, one design (27 Nov 2026, V4.103)

Emma, 27 Nov 2026: "now do a review and patch plan for the full build identifying further places for improvement in coding, design,
ideas and functions ... ensure we make the build run optimised with as little bloat code or redundant code slowing us down ... full
product patch review". The evidence and the workstreams (S1–S7, each a thread): `docs/REVIEW.md`. Nothing N294–N310 fixed may come back:
each PR shows a `?perf` Copy before and after. Claim each row first (`tools/claim.py N320`).

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N320 | S1 One quality governor. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N321 | S1 Rest when nothing moves. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N322 | S1 Per-frame lists cached | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N323 | S1 The tier by speed, not by name. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N324 | S2 Only the three.js we use. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N325 | S4 The page's CSS and script cached, dead CSS cut. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N326 | S2 Plan, Build and Buy each their own file. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N327 | S3 No silent failures. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N328 | S3 One store. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N329 | S3 Safe to change. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N330 | **S4 Design tokens.** 12 type sizes, 52 colours written out, 22 stacking levels. Do: 6 sizes, colours only as variables, named layers (`--z-dock`, `--z-sheet` ...); the same look | `page.css`, `room3d_page.py` | N325 | Done in part (2 Dec): 22 type sizes to six (`--fs-xs` 12 … `--fs-xxl` 22; headings keep their own) and the page's layers named (`--z-dock` … `--z-skip`) in `page.css` and `room3d_page.py`; left: the written-out colours as variables |
| N331 | S4 Fits every device. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N332 | S4 Screen readers. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N333 | S4 The same words everywhere. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N336 | S6 The old stills. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N337 | S6 Lighter PDFs. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N338 | S6 Faster to Pages. | | | Done (in full: `archive/REAL_PLAN_done_rows.md`) |
| N339 | **S6 A lighter start for each thread.** About 2,000 lines of docs to read. Do: done rows one line here (their text to `docs/archive/`), NOTES by topic with a short top, `perf_budget.json`'s 4 KB note to HISTORY | `docs/`, `tools/perf_budget.json` | — | Done (2 Dec): 86 done rows one line each here (in full: `archive/REAL_PLAN_done_rows.md`, 109 to 38 KB); NOTES a short top and contents; `perf_budget.json`'s note to HISTORY |
| N340 | **S7 Option: progress.** Each change Planned → Bought → Done; done ones shown as built; spend so far on the Plan card | new | Emma picks | Open |
| N341 | **S7 Option: a budget a room.** Ideas shows set-ups within it first | `24_ideas.js` | Emma picks | Open |
| N342 | **S7 Option: now and planned.** One switch for the whole house: as it is today, as planned | new | Emma picks | Open |
| N343 | **S7 Option: a piece in the room on the iPhone.** AR Quick Look at its real size | new | Emma picks | Open |
| N344 | **S7 Option: three hints on a first visit.** Walk in, tap a wall, open Plan; once | `room3d_page.py` | Emma picks | Open |

Section 32's open rows go with the streams: N259 (its rest) and N260 S3; N262, N263 (first) and N267 S5; N270, N274, N275 wait on Emma.

## 37. Easier to use (2 Dec 2026, V5.09)
Emma, 2 Dec: "Do a scan of how the ui is structured and used to perform all functions. Improve and make it easier to use wherever you can."
The scan (a phone at 393 × 852 and a PC at 1440 × 900): the brand and its gear (Settings), Plan · Build · Buy (the phone's dock Plan), the
floors and rooms pills and ⋯, the dock (View, Room or Garden, Look, Measure, Edit in the living room), Be there, the stick, cards (three
buttons, the rest under More), Ideas. What got in the way, and the fix:

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N360 | **The cards' ‹ › small.** They took two of a card's three buttons (Ideas: Back to mine was hidden under More); a toast repeated the set-up the card and its banner name | `16_cards.js`, `24_ideas.js`, `room3d_page.py` | | Done (V5.10) |
| N361 | **⋯ and Settings fixed.** Hide labels in ⋯ showed only its icon, As it is centred; Settings' Labels Show · Hide did nothing (no handler) and never showed which | `room3d_page.py`, `19_controls.js`, `15_tour_link_stickers.js` | N360 | Done (V5.11) |
| N362 | **A room's lights one tap away.** The room card's first three: Ideas, Add a piece, Lights (the hall's light options there); Your own piece under More | `25_dock.js` | N360 | Done (V5.12) |
| N363 | **Labels inside the screen.** A room or garden name past the screen's side is cut ("…arden"): it steps aside as an overlapping one does | `17_render_loop.js` | | Done (V5.13) |
| N364 | **N330's colours as variables** (left by the hall light thread): the same look. The pastels, ink, page, chip, line and grey as their `:root` names; fallbacks that never applied cut (`--mut` outside the 3D is `--mut2`). Left: one-off shades (the zoom's dark bar, the dock's tints) | `page.css`, `room3d_page.py` | | Done in part (V5.14) |
| N365 | **No stick over the whole house on a phone.** It sat over the drive and labels where a drag already moves the map | `14_views_walk.js` | | Done (V5.15) |
| N366 | **One way into Ideas.** The lightbulb pill, the dock's Room or Garden and the room card each opened it. The pill goes: Ideas is the room card's first button (the dock's Room), the garden's the dock's Garden | `24_ideas.js`, `25_dock.js`, `room3d_page.py`, `check_site.py` | | Done (V5.16) |
| N367 | **Move a piece outside the living room.** No Edit there: a piece's card is the way (Move or resize its first button). The dock's Edit (a computer) and the room card's Move a piece (every device) show in a house room and say so | `25_dock.js`, `room3d_page.py` | | Done (V5.17) |
| N368 | **The Be there figure answers a tap.** A tap only said to drag it; it stayed on screen while standing. Now a tap stands you in the room (over the house: in at the front door); standing, it steps aside | `14_views_walk.js`, `room3d_page.py` | | Done (V5.22) |
| N369 | **One card or panel at a time.** On a PC the room's card stayed open under Look, View or Measure; a panel opening now closes the card | `25_dock.js` | | Done at merge |
| N370 | **The hall's pole light as its listing, the ceilings white.** Emma, 2 Dec: "the bar light is not the same as the source long pole light that would go across the whole hall. Also the ceilings should be white unless I change them via the menu". The Annuschka drawn as its picture (three slim black bars lit underneath, hinged end to end, a leg at the end) in its 300 cm length, from the ceiling point to just short of the living room's door (287 drawn, clear of the over-door shelf's place); its light at its middle, as bright as before. The living room's ceiling white by default (was the walls' mint); "Same as the walls" and any colour still in Look and on its card; a saved colour stays | `survey_data.py`, `model.py`, `00_setup.js`, `23_finish.js`, `15_tour_link_stickers.js` | | Done |
| N371 | **Main's browser checks green again.** A merge (V5.16) left `page.js` with a stray `});`, so the page's script stopped: no card buttons (`openCard`), Plan · Build · Buy dead. Fixed; the quick check now parses the page's scripts too. The phone's stick check follows N365 (none over the whole house). On a phone Undo · Redo hides while a toast has its own button (it sat over the toast's Undo); the taps check names the card when a button is missing. The whole house drew the living room's insides from outside since V4.127 (a lazily built piece showed them and N322's cached key never put them away): 535 draws to 203 on the PC's Fast path | `page.js`, `room3d_page.py`, `07_suggestions_ideas.js`, `checks.py`, `check_site.py`, `taptest.py` | | In progress |
| N373 | **The light bar option as one long pole.** Emma, 2 Dec: "The rotatable light bar is also still wrong it should be one long pole from front door end to the living room" (its listing's photos agree). Drawn as one 3 Ø black pole hung 6 under the ceiling on two wires down the hall, from the front wall to the shelf's place over the living room's door, fed from the ceiling point (no move); its strip turned about the pole: up the ceiling (default), to the tapestry, or down. Its light as bright as before | `survey_data.py`, `23_finish.js` | | Done |
| N372 | **The house's own pine boards, restored, as a floor option.** Emma, 2 Dec (photos under the carpet): "I'd like an option to switch to this in all areas but a refurbed nicer version of it". "Original pine, restored" in every room's Floors tray: about 10 cm pine boards, sanded and lacquered, rings, a few knots, nails over the joists; drawn (`build_textures.py --pine`), no photo; costed £15–35 a m² (`fit.SOURCES` pineold). An option, never the default | `build_textures.py`, `23_finish.js`, `16_cards.js`, `model.py`, `fit.py` | | Done (V5.26) |
