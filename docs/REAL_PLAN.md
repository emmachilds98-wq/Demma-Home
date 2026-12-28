# Real rooms: every room as real as the living room, and yours to change

Written 5 Nov 2026 (V2.16), at the client's request: "overall now though the shape and way the house looks matches the house now and we
should focus on a plan for the next upgrade that makes the render quality better, items look more real like the living room and im able
to adjust and edit the houses decor and look."

**Agents:** start at `docs/HANDOVER.md`. The open work is "Open rows" below and the newest section. Claim a row (`tools/claim.py N###`),
one row a PR, shipped with `tools/ship.py`. `CLAUDE.md`'s rules hold above everything here. A new row goes in the newest section
(a new section for a new round), its state ticked in the row's PR.

---

## Earlier sections: archived

Sections 1–28 (5–23 Nov) are in `docs/archive/REAL_PLAN_1-28.md`, sections 29–36 (23–27 Nov) in `docs/archive/REAL_PLAN_29-36.md`, whole.
A comment or note that says "REAL_PLAN section 20" (or any number up to 36) means those files; a done row's full text is in
`docs/archive/REAL_PLAN_done_rows.md`. Rows from 1–28 still open or in part are listed at the top of `REAL_PLAN_1-28.md`.

## Open rows from sections 29–36

Every row of 29–36 not done, whole. Section is where its background is (in the archive). Claim one with `tools/claim.py N###`.

| Row | What | Files or size | Section | State |
|---|---|---|---|---|
| N228 | **Lighting, room by room** (her "lighting later when the house is right"). Found: each ceiling's card has bulbs and a fitting (`finBulbTray`, `finFitTray`); no wall lights, lamps' light or a scene per room. Do: a room's light card: the fitting, wall lights, a lamp's glow, warmth and how bright; the living room's scenes as the model; with N201's check on her devices | `23_finish.js`, `09_house_views.js`, `11_lights.js` | 29 | Open (later) |
| N229 | **Her storage picks built.** Found: N223's 12 ideas are options to look at. Do: the ones she picks get the core plan's treatment: build steps, a cutting list from the oak boards, a buy list, the fit proof (CLAUDE.md) | `house/storage_ideas.py`, `house/build_report.py` | 29 | Open |
| N234 | **Her devices' check** (N201, with V4.45–V4.50). Found: nothing since V4.35 has been looked at on the iPhone 15 Pro or the RTX 5070: N214's float table (WebGL2 RGBA32F), the 16 px fields, the new oak pieces, the bake. Do: a short list for Emma (open, a room, a wall's colour, a swap, a look link, the storage ideas), what she sees noted; fixes as rows | `docs/HANDOVER.md` | 29 | Open |
| N235 | **The tape round.** Found: 39 sizes are still guesses (Measure). Do: Measure's list in the order that moves the plan most (the rooms in section 27's edits first), one evening's worth; the room gives way where it must (`survey_data.FIT`) | `house/measure.py`, `house/survey_data.py` | 29 | Open |
| N241 | **Storage for the living room and bedroom 3: books, things and drying** (Emma, 23 Nov: "i need various types of storage for various items and books as well as other things and drying clothes"). Suggestions in `docs/STORAGE.md` (the living room: a radiator shelf with fold-down drying rails, the window seat's drawers, book ledges, a tray drawer; the office: a ceiling pulley airer over the radiator or a wall radial airer, a frieze shelf for books, drawers and a cable tray, pegs), cited, options only | `docs/STORAGE.md`, then `house/storage_ideas.py` | 30 | In the 3D as options V4.56 (Emma: "add your picks into the 3D as options"): bedroom 3's Storage ideas: a ceiling pulley airer over the window (90 × 35, hoisted, `st_airer`, `fit.SOURCES` pulleyairer) and an oak book tower in the window's corner (50 × 30 × 200, `st_books`; a shelf over the door won't go: the bifold's swing and the fanlight); the living room's options (helper, `claude/n241-living`): an oak radiator shelf with four fold-down drying rails (145 × 10: deeper would stand through the drawn curtains) and the window seat with two drawers (98 × 46 × 45, 400 runners; one at a time in the window corner), both off; each fit-checked, cited, a card picture. Next: Emma's pick, then build steps and a buy list |
| N245 | **Ideas from N243's data.** Do: the Ideas pill fetches `data/ideas.json` when it first opens (cached), its pieces into `HCAT`/`HCAT_ADD`; set-ups put pieces in the room's spots by uses; a piece's ‹ › only `fits[spot]`; + Add storage the next free spot, a fitting piece; the living room its own Ideas pill from its three spots (a group of its own, its Edit mode untouched); today's ideas the fallback if the fetch fails | `room3d/24_ideas.js`; small hooks in `08_house_catalogue.js` (`syncAdds`), `09_house_views.js`, `tools/check_site.py` (IDEAS) | 31 | Started (N281, 24 Nov): the pieces load (`ixData`/`ixLoad` in `24_ideas.js`: fetched once when Ideas opens, a swap or add card opens, or a kept piece needs one; into `HCAT` and `HCAT_ADD`). Left: the spots (set-ups by spot, `ixFits` from the spot), the living room's own pill, the IDEAS check_site step. Was: no code yet. Read and planned: add a hook object in `08` (`ADDAT = { f, need }`): `syncAdds` places an add row in a spot when `f(v, C, r)` matches one (box, `ax` from the spot's back, `flip` for x1/z1), and calls `need()` when a row's value is an unknown `sh…` key, so a kept N243 piece loads after a reload. In `24_ideas.js`: `ixData()` (fetch once, `v:1` checked), `ixLoad` (rows into `HCAT` as `R.SHOP`'s, `idea` kind with the ideas' builders as `ideaOptKey`, `uses`/`on` kept, pushed to `HCAT_ADD` so `heOk` takes them), `ixPlace(spot, C)` (back on its wall, centred, floor or hung, `ST_CARRY` as tall as the spot; no turned pieces), a `u` (uses) per theme, set-up adds `[key, x, z, y]`; `ixFits` from the spot; `ixAdd` ideas → free spot → free floor. The living room (not in `R.HOUSE3.rooms`; its spots in its own cm, `v3`): a preview group drawn as `livSwapDraw` does, a row per spot ‹ ›, no Keep. Left: all of it, then the IDEAS check_site step (written, not run) |
| N256 | **C4 cache the app's code.** The 3D script, scene JSON and tour are inline in index.html, so every release re-downloads all of it. Do: hashed `room3d.<hash>.js` and `scene.<hash>.json` like three.js's; then load the customisation code on a card's first tap (N237's rest) | M | 32 | Part done (24 Nov 2026: `room3d.<hash>.js` and `scene.<hash>.json` on Pages, the scene preloaded; esbuild targets es2022 for its top-level await). Left: the customisation code on a card's first tap. Looked at after N254 (24 Nov): it isn't a cut-out piece. The 3D is one scope (`room3d_src.py` joins 32 parts), and `23_finish.js` (99 KB) and `08_house_catalogue.js` (82 KB) both run at the first picture (the plan's schemes for every room, her saved swaps). So it means splitting the 3D into real modules with exports, an L-size job that needs a browser run to prove the first picture. Do it as its own row, with a check that the first visit's MB drops |
| N258 | **C7–C10 build and CI hygiene.** JS inside Python strings is never linted; esbuild missing falls back to the CDN silently; `sizes` skips its catalogue checks with no site; the bake's cache key re-runs Blender on any comment edit; five CI jobs repeat their setup. Do: move the JS to `.js` files and lint them; fail on fallback under CI; run those checks first; key the bake on the geometry; one composite setup action, `hitch` only when JS or the house changed | M | 32 | Mostly done (G5, `claude/project-thread-ygxeo3`): one setup action (`.github/actions/setup`: Python, the font, the packages, Playwright's Chromium kept) for the build and every browser job; the build fails if `_site/three.*.js` is missing (vendor.py fell back to the CDN); the bake's key is house.json plus `20_*.js` through esbuild (comments dropped) and bake.py's tokens without comments, so a comment edit doesn't re-run Blender; `hitch` runs only when the 3D, the house, the speed budget, the packages or CI changed (the browser matrix comes from the build's `checks` output). `sizes` already runs on the built site in the build job, before the browser jobs. Left: the JS inside Python strings to `.js` files and linted (`room3d_page.py`, `build_viewer.py`: G4's files) |
| N260 | **C13–C15 lean.** Trailing version comments are ~17% of the source (lean counts whole lines only); 24 always-true `typeof` guards; one-off tools; the local server copied in six scripts. Do: count trailing comments, move history to HISTORY, a 200-character limit for new code; remove the guards and dead branch; `tools/dev/`; one `serve()` helper | S | 32 | Done in part (3 Dec): version tags cut from the head of comments (the 3D's 211 to 57, Python's too; the minified 3D and every Python file's AST unchanged), `lean` fails a new one; one `localcdn.serve()` for the eight local servers. 16 Dec: the last 56 version tags in the 3D's comments gone (2 left are variable names), the lamps' one-off through `store` (no `localStorage` outside it). Left: the `typeof` guards, `tools/dev/` |
| N262 | **U2–U3 one way to edit, one Ideas.** Storage ideas have five ways in; the living room edits through its own Edit mode and Look's paint while every other room uses cards. Do: the card everywhere (retire Edit and Look's paint block; Look = saved looks + "Tap any wall, floor or piece"); one Ideas pill in every room fed also by the living room's options, suggestions and ideas; drop the floor card's storage tray and the Ideas sheet | L | 32 | Open |
| N265 | **U9–U10 calmer panels and cards.** View holds 19 views, lights and a More of unrelated things; a piece's card up to 8 buttons, a wall's card four pickers and more. Do: View = views and lights; at most 3 main buttons + ⋯ on a card; walls one chip row Paint · Paper · Panels · Picture · Curtains | M | 32 | Cards done (G3): a wall's card one chip row Paint · Paper · Panels · Picture · Curtains (the living room's: Paint · Curtains), opening on Paint (`FIN_TAB`), the four pickers off its More; a card's More is ⋯ (still three buttons first). View done (G4, 24 Nov): the tape measure moved to Measure, the house's ceilings to Look; View is the views, the lights and their More. Checked: `checks.py --quick` 9 passed |
| N266 | **U7, U11, U12, U14 quick wins.** One word each ("The plan's", "Done", "Use this look", "Take it out"; "Tape measure" inside Measure); three chips on first entering a room and a "?" for keys on a PC; delete the retired shared page's buttons and the unused rail/bbar/places/moments; 44 px on the toast's button, the "Emma's look" bar below the rows | S | 32 | Words done (G3): the cards say "The plan's" (not "As planned"), "Done" to close a swap's or a shop piece's card, "Take it out" (not "Remove"). Rest done (G4, 24 Nov): three tips the first time in each room and a Keys button on a computer (`09_house_views.js`); the shared page's Save for both of you, Use the shared layout and Save for us gone; the rail, the bottom bar, the Menu bubble and the unused places and moments strips gone; the toast's button 44 px; Emma's look under the view's rows on a computer; "Tape measure" in Measure. Checked: `checks.py --quick` 9 passed |
| N267 | **U13 compare two looks.** Do: pick two in Look, an A/B pill with the cost difference | M | 32 | Open |
| N270 | **D3–D4 the bake wider and finer.** The living room's shell isn't baked (the light changes at its door); one 1024² atlas for the house (~8 cm a texel blurred); furniture gets no bounce and new pieces no contact shadow. Do: bake the living shell; 2048² or an atlas per floor; a per-room bounce level for pieces; a contact patch for every catalogue piece | M–L | 32 | Open |
| N273 | **D10–D11 the furniture they keep, better made.** "Still upgrade the furniture we have" (20 Nov) isn't done (N197 was closed): the pine bed is square slats and boxes; shop sofas and chairs are 6–10 boxes; the artisan oak has razor edges. Do: rounded slats, a moulded headboard rail, a mattress tick and piping, keeping sizes; crowned, piped cushions on the shop sofas; `artisan` in `ROUND` | M | 32 | Part done (G6, 24 Nov): the pine bed (`model.master`): round oval slats (were square boxes), a moulded cap and a bead along the headboard's top rail, turned caps on the posts, the mattress piped top and bottom (`piping`) with side vents; sizes kept. Left, outside G6's files: the shop sofas' and chairs' crowned, piped cushions (`08_house_catalogue.js`) and `artisan` in `ROUND` (`20_4_house_build.js`, G2's) |
| N274 | **D9 the kitchen handles' shapes** (N224's "Left"; the bathroom's taps, mirror and panel the review also listed are done in V4.56/V4.61). Do: bar, knob, cup, none as shapes, not only finishes | S | 32 | Closed (done as V5.55, 18 Dec) |
| N275 | **D13–D14 measured sizes, sharper shadows.** The ceilings (235), slabs (25), roof pitch (35°) and both flights are guesses (39 in Measure); a room seen from the next has no ceiling-light shadows; the sun's whole-house box softens its edges. Do: Measure ordered by how much each size moves the picture (ceilings and floor heights first); a second shadow slot for the room seen through a door, or a tight sun box plus a wide one | S–M | 32 | Open |
| N340 | **S7 Option: progress.** Each change Planned → Bought → Done; done ones shown as built; spend so far on the Plan card | new | 36 | Open |
| N341 | **S7 Option: a budget a room.** Ideas shows set-ups within it first | `24_ideas.js` | 36 | Open |
| N342 | **S7 Option: now and planned.** One switch for the whole house: as it is today, as planned | new | 36 | Open |
| N343 | **S7 Option: a piece in the room on the iPhone.** AR Quick Look at its real size | new | 36 | Open |
| N344 | **S7 Option: three hints on a first visit.** Walk in, tap a wall, open Plan; once | `room3d_page.py` | 36 | Open |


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
| N371 | **Main's browser checks green again.** A merge (V5.16) left `page.js` with a stray `});`, so the page's script stopped: no card buttons (`openCard`), Plan · Build · Buy dead. Fixed; the quick check now parses the page's scripts too. The phone's stick check follows N365 (none over the whole house). On a phone Undo · Redo hides while a toast has its own button (it sat over the toast's Undo); the taps check names the card when a button is missing. The whole house drew the living room's insides from outside since V4.127 (a lazily built piece showed them and N322's cached key never put them away): 535 draws to 203 on the PC's Fast path | `page.js`, `room3d_page.py`, `07_suggestions_ideas.js`, `checks.py`, `check_site.py`, `taptest.py` | | Done (this PR) |
| N373 | **The light bar option as one long pole.** Emma, 2 Dec: "The rotatable light bar is also still wrong it should be one long pole from front door end to the living room" (its listing's photos agree). Drawn as one 3 Ø black pole hung 6 under the ceiling on two wires down the hall, from the front wall to the shelf's place over the living room's door, fed from the ceiling point (no move); its strip turned about the pole: up the ceiling (default), to the tapestry, or down. Its light as bright as before | `survey_data.py`, `23_finish.js` | | Done |
| N372 | **The house's own pine boards, restored, as a floor option.** Emma, 2 Dec (photos under the carpet): "I'd like an option to switch to this in all areas but a refurbed nicer version of it". "Original pine, restored" in every room's Floors tray: about 10 cm pine boards, sanded and lacquered, rings, a few knots, nails over the joists; drawn (`build_textures.py --pine`), no photo; costed £15–35 a m² (`fit.SOURCES` pineold). An option, never the default | `build_textures.py`, `23_finish.js`, `16_cards.js`, `model.py`, `fit.py` | | Done (V5.26) |
| N377 | **The phone's checks green: its first picture's shaders and the drinks cabinet's tap.** The outside's materials (gardens, on by default) had 0 cutting planes and the house's 6, so three built a second shader for each: they now carry the house's six far planes (`noCut`, 20_2, 20_4); 29 programs to 25, the phone's budget 20 to 27 as the computer's for the gardens (NOTES §3). The taps check tapped the drinks cabinet while the plant stand slid past it to the corner: it waits for the stand to stop | `20_2_house_outside.js`, `20_4_house_build.js`, `taptest.py`, `perf_budget.json` | | Done (3 Dec) |
| N376 | **The PC's and the iPhone's speed back inside the budget.** On a real card (N299, every room drawn) the landing drew the whole living room under it (460 draws, budget 249); the whole house drew 205 against 163 since Gardens went on by default (N310 moved Fast's budget to 222, not HD's). Do: from upstairs the living room drawn only where the stairwell shows it (N188's test, each draw, the shadows kept), the display case's fills merged; HD's draws_house 222 as Fast's; the HD paths' shaders_first 60 (Gardens +14 there, before N377 shared the house's planes) | `09_house_views.js`, `07_suggestions_ideas.js`, `tools/perf_budget.json` | — | Done (3 Dec): landing about 246 on the RTX path (local) |
| N378 | **The hall's lights checked and its pieces finer.** Emma, 3 Dec: "confirm the sizings and fittings of the lights and increase their quality in the render to be more HD as well as the furniture in the hallway". Checked: the Annuschka 300 (ManoMano: 300 × 13 × 10.2, plate 13 × 13 × 3.5, steel, built-in LED 2100 lm warm white, IP20), the CorDuo set (Paulmann: cups 58 Ø, wires 160 apart, 10 m cable, 5 m span, 60 VA transformer 240 × 115 × 47, 12 V), the light bar (Purry Home: 12 W and 100 lm a metre). Drawn finer: the Annuschka's bars rounded with turned hinges; the cups matt chrome, clipped across both wires on a ball joint, a recessed lens; the pole rounder, its wires in ceiling cups; the racks' round tubes and footed posts, the mirror's moulded frame, the bench's plump cushions. No new materials (the draw budget); round tubes as smooth prisms (`Out.tube`, `Out.rbar`, `sm`) | `house/model.py`, `house/survey_data.py`, `20_4_house_build.js`, `23_finish.js`, `16_cards.js` | | Done at merge |
| N379 | **The taps check's drinks cabinet tap.** The plant stand slides to the corner past the cabinet's front; N377 waited for it to stand still, but CI's frames take seconds, so it looked still mid-slide and the tap opened its card (both widths red on main). Do: wait until the stand is clear of the cabinet | `media-wall/src/taptest.py` | — | Done (3 Dec) |

## 38. A lean repo for the next teams (2 Dec 2026, V5.25)
Emma, 2 Dec: "optimise the repo for future teams and make sure we don't run into things that slow us down or bulk the code".
No look, light or furniture changes.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N374 | **Lean docs to start from.** A new thread read about 270 KB of docs before working. HANDOVER one page (read-first order, how work runs); REAL_PLAN's sections 29–36 archived whole with their open rows kept here; HISTORY from V5 (older in the archive); NOTES' long-done row notes, REVIEW and the hall light plan archived | `docs/` | | Done at merge |
| N375 | **No version-line clashes, PRs from cloud sessions.** `ship.py` wrote STATE's and HANDOVER's version lines, so every branch touched them; now only `VERSION` and one HISTORY line. `claim.py` and `ship.py` open, ready and merge PRs with `gh api` (REST): `gh pr` needs GraphQL, which cloud sessions refuse | `tools/ship.py`, `tools/claim.py` | | Done at merge |


## 39. Two lamps to try round the house (12 Dec 2026)
Emma, 12 Dec: "Add these two lamps in the house somewhere appropriate with ability to take them off, add back on and move around the house
to test where it would be good to go." A furniture exception she asked for by name (like the stair curtain, V3.47, and the shoe pieces, V4.107).

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N380 | **Two lamps: the wooden walking-figure floor lamp (TANGZON, 77 × 25 × 162) and the gold RPG-7 lava lamp (DrMussy's print, built on a cross stand).** Each a catalogue lamp (`HCAT`, drawn into its floor's merged meshes: no new draws where its materials are already on that floor), placed once by default as added pieces; the added piece's card does the rest: Move (drag, snaps where a lamp goes), Take it out, Undo, Add a piece here → Lamps to put one back in any room. Glow on its own shade or lava only, no light of its own (the rooms' light stays the same) | `08_house_catalogue.js`, `16_cards.js`, `fit.py` (`hclamps`) | S | Done: in master bedroom's window corner and bedroom 2 beside the guitars (clear of Ideas' storage spots); no new draws but `brass` on the first floor; pictures in the project files (`lamps/`) |

## Bedroom 2's design (13 Dec 2026)
Emma, 13 Dec: "help pick the paint and design for the rest of the room ... I'd like you to do this further for the spare room too bedroom 2
and to improve the design but keep the carpet the original grey for now." She left the choices to us; the music room stays (DECISIONS).

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N390 | **Bedroom 2: one scheme.** Walls warm stone (#d6cdbf) with the slopes, the window wall deep teal (#2e4a48), warm bulbs (2700 K), grey carpet kept; oak slat acoustic panels on the front wall behind the chair-bed (B&Q, `fit.SOURCES` panels, two cut to width; they take the two panels that were there); the three reflection panels in one teal fabric; the L desk in oak to match; the chair-bed's cover charcoal. A changed plan colour now reaches a device still on the old one (`plan_finishes.json` `old`) | `survey_data.py` `MUSIC`, `model.py` `music`, `plan_finishes.json`, `20_4_house_build.js`, `export3d.py` | S | Done: pictures in the project files (`bedroom2/`) |


## 41. The entrance hall designed (13 Dec 2026)
Emma, 13 Dec: "I'm using the restored planks in the entrance hallway now for my main plan as well as the cable spots and I want you to help
pick the paint and design for the rest of the room. You don't have to keep any furniture that currently exists including the tapestry."
"Can you make stairs and upstairs hallways have the current carpet it has too."

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N385 | **The hall's plan.** Floor: original pine, restored; light: the CorDuo cable spots; Shaker panelling to 120 on the long garage-side wall in French Gray (F&B 18), School House White (F&B 291) on the rest; the peg rail and hat shelf over a made-to-fit shoe bench (oak top, two baskets), IKEA BISSA by the front door, a round black mirror (LINDBYN 60) over the radiator and its oak shelf, three black-framed prints on the stair box where the tapestry hung. The tapestry, both racks, the old bench and mirror gone. The landing's plan floor back to the stairs' grey carpet. `plan_finishes.json` carries the old values (`old`) for N390's update | `plan_finishes.json`, `survey_data.py`, `model.py`, `storage_ideas.py`, `fit.py`, `20_1`, `23_finish.js`, `14_views_walk.js` | | Done at merge |


## 42. Better textures across the house (16 Dec 2026)
Emma, 16 Dec: "i like your suggestions for a starter improvement of rooms can you add better textures wherever you can now too"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N392 | **Textures on the last flat surfaces.** Made here (no download, `build_textures.textiles`): the rugs' wool pile (the house's rugs and every rug picked in a room), sisal's and the jute rugs' flatweave, the fabric boxes', canvases' and tapestry's weave, the roof felt, the fences' featheredge boards, the earth, the porch's red quarry tiles; the painted doors, eaves, wardrobe backs, pegboard and timber onto the house's existing finishes. Every wall, ceiling and floor stays customisable. | `house/textures/`, `20_1`, `20_2`, `23_finish.js`, `house/SOURCES.md` | none | Done |
| N393 | **The front door and the bin cupboards.** Emma, 16 Dec: "i want front door and bin cupboards to have better texture". The front door's porch face a composite skin with an oak grain pressed in under the paint, and the hall side's four raised panels on it too; the bin cupboards' doors painted matchboard, 9.5 cm V-grooved boards (E: not in the photos). The front door's colour stays customisable. | `house/textures/`, `house/model.py`, `20_1` | none | Done |
| N399 | **Faster to live.** Emma, 16 Dec: "can we get things done and to be on live faster, seems slow to finish sometimes". Main publishes without waiting for the bake (the newest kept bake goes in; `bake` and `deploy-baked` publish the fresh one minutes later), and the speed budget only warns on main, so an overrun can't stop the site publishing (13 to 16 Dec). | `.github/workflows/build.yml` | none | Done |


## 43. The kitchen around the real sink (16 Dec 2026)
Emma, 16 Dec: "add my real double sink to the kitchen with the drainer and spray nozzle adjustable tap. from there you can make changes in
the kitchen to improve design, you must keep the sink and cabinets currently on there unless using vinyl sticker covers, the current doors
are gloss white doors, you can change handles, oven should have an option of current setup and improved gas hob and oven combo. i have a
mid oven for inbetween a tall cabinet so its raised in the air too and could have this somewhere instead too, you can adjust fridge
location maybe to the larder or other appropriate place so we could build this in. ill allow various changes other than changing main
cabinet layout other than putting in that oven because it will cost too much. the breakfast bar is removable but you need to suggest good
replacements. boiler cover ideas would be great too. the larder and cupboard that sticks out in the kitchen should be accessible in first
person roam around the house and need design also." Choices are options to pick from; the units' layout stays.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N394 | **The real sink, the larder and the cupboard.** The double-bowl inset sink with its ribbed drainer over the washer and a spring pull-down spray tap, where the sink was; the larder's and the cupboard's chalkboard doors swing (walk in); inside, a walk-in pantry (birch shelves past the door's swing, the washer dryer's corner kept) and a cleaning cupboard (shelves, vacuum, mop, ironing board) | `survey_data.py` `KITCHEN`, `LARDER`, `model.py` `kitchen`, `kitchen_stores` | none | Done |
| N395 | **Cooking, three ways.** As now (the electric cooker); a 50 cm gas cooker in its gap; her own oven raised in a tall housing where the fridge is, a gas hob over a pan drawer in the cooker's gap | `model.py`, `22_kitchen.js` | the fridge moved | Done (the Designs card: a tap on the cooker or fridge, or the units' card; slots 100, 101; `kopt.cook.*` in `model.kitchen_cooking`, hidden in `editedFloor` by `kitHidden`) |
| N396 | **The fridge and the bar.** The fridge into the larder; the bar's replacements (a slim oak counter, a round table for two, a tall larder unit and shelves) | `model.py`, `22_kitchen.js` | | Done: the fridge with N395 (slot 101); the bar's replacements in N397's PR (slot 102, `kopt.bar.*`) |
| N397 | **Boiler covers.** A slatted oak box, a gloss white housing to match the wall units, a chalkboard box like their doors; each with a lift-off front | `model.py`, `22_kitchen.js` | | Done: oak slats, gloss white, chalkboard (slot 103), the maker's service gaps kept, a lift-off front; Kitchen: designs card (a tap on the bar or the boiler, or Units → Designs) |
| N398 | **Handles and vinyl wrap.** Handle shapes (bar, knob, cup, none); the fronts' colours priced as vinyl wrap on the gloss doors, not new doors | `22_kitchen.js` | | Done: fronts as vinyl wrap (£6 a door yourself to £45 fitted; pale mint and matt black added), handle shapes bar, knob, cup, none (push to open) in slot 106 |
| N477 | **Cooking without gas, the hob's places, extractors** (Emma, 18 Dec: "i currently dont have gas where the oven is and maybe need other designs for where the hob could go especially if we use the midi oven", "put the extractor fan options in too"). Cooking adds a 50 cm electric cooker; gas choices say they need a pipe run from the boiler; with her raised oven a hob slot (108): induction in the gap (the plan's), gas in the gap, or induction over the 70 unit with a telescopic hood in the cupboard over; an extractor slot (105): none, a 60 chimney hood, angled black glass, on the tiles between the cupboards | `model.kitchen_cooking`, `22_kitchen.js`, `22_kitopts.js` | | Done |

**How to build N395–N398 (the plan left for the next team, 16 Dec 2026):**
- **Options as slots:** each group a kitchen finish slot in `23_finish.js` `SLOTS` (free numbers 100–105: 100 cooking, 101 fridge, 102 bar,
  103 boiler cover, 104 larder, 105 cupboard; plan value "now"), so Share, Send, undo and Changes carry them. One "Designs" card (from
  `kitCard`'s buttons, and a tap on the cooker, fridge, bar or boiler) with a tray per group: one line each (what, size, rough cost, source).
- **Geometry:** draw every option in `model.py` as its own item (`kopt.<group>.<choice>...`), off by default. Hide what isn't picked in
  `08_house_edits.js` `editedFloor` (merge `{from: b, to: b, removed: true}` for the hidden ids with `HEDITS`); a pick rebuilds the lower
  floor (`HBUILD(fk, editedFloor(...))`, `solidDirty()`, `reshadow()`). The bake reads the page as built, so options stay out of it.
- **N395 cooking:** (a) as now; (b) a 50 cm freestanding gas cooker, twin cavity, black (Currys: Hotpoint HDG5GCB, Flavel MLB52NDK, 50 ×
  60 × 90) in the cooker's gap (`KITCHEN.east` −204 to −154); (c) her own built-in single oven raised in a 60 tall housing (B&Q / DIY
  Kitchens single oven housing) in the fridge's gap (`KITCHEN.south` 135–190, E 55: measure it, a housing needs 60), and in the cooker's
  gap a gas hob over a pan-drawer unit. (c) needs the fridge moved: picking it with the fridge "as now" moves the fridge to the larder.
- **N396 fridge:** (a) as now; (b) in the larder on its west wall, z 125–180 (past the door's swing, before the washer dryer's corner),
  the pantry shelves end at z 120 then (a socket needed). **Bar:** (a) as now; (b) a slim oak counter 30 deep at 92 on brackets over the
  radiator, two stools that tuck under; (c) a round table for two (70 Ø, 90 round it: DESIGN.md); (d) a tall gloss white larder unit at
  the door end of the bar's wall (z −183 to −123) and oak shelves over the radiator, clear of the boiler.
- **N397 boiler covers:** the Alpha E-Tec Plus stays as V5.47 drew it (`KITCHEN.boiler`); a box round it keeping the maker's service gaps
  (its manual) and a lift-off front, vented: slatted oak; gloss white to match the wall units; chalkboard like the cubby's doors.
- **N398:** handle shapes (bar, knob, cup, none) on `khandle` (also N274); the fronts' colours (`KIT_FRONTS`) priced as vinyl wrap
  (d-c-fix 67.5 cm rolls; Checkatrade's wrapping guide for a fitter) on the gloss doors, not new doors (she keeps the cabinets).

## 44. The sofa bed's stools (16 Dec 2026)
Emma, 16 Dec: "the stools when tucked into the sofa bed in the living room overlap the back boards, can you find the source item and fix this to be to scale where possible and not have that issue"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N400 | **The stools fit under the arm.** The two footstools (38 × 42, scaled off the listing's photos) ran 13 into the back frame and 3 into the arm's inner panel. Sized from the arm's own bay instead (the listing gives no stool size): between the back frame and the arm's front panel, inside the inner panel, 2 proud of the arm's side | `geometry.py`, `12_furniture_options.js`, `clash.py` | | Done |

## 45. The bathroom radiator (16 Dec 2026)
Emma, 16 Dec: "my bathroom radiator is a larger black radiator raised about 10cm off the ground and is roughly 1.2m tall maybe. ill get more images soon but change this"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N401 | **A tall black radiator.** The chrome towel ladder (42 × 100, 20 up) gone; a black column radiator, two rows of tubes, 10 up and 120 high, 42 wide where it was (width and place E until her photos) | `survey_data.py`, `model.py`, `measure.py` | her photos | Done |

## 46. The bathroom window (16 Dec 2026)
Emma, 16 Dec: "bathroom window goes all the way to the right hand wall also"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N402 | **The window to the wall.** The bathroom's frosted window ran from 294; now from the bath's side wall (282.7) to 394, the tile strip beside it gone | `survey_data.py`, `model.py` | | Done |

## 47. Bedroom 1's storage and layouts (16 Dec 2026)
Emma, 16 Dec: "can you improve storage solutions in the bedroom and layout without removing wardrobe or bed but you can change the
wardrobe layout if wanted, keep current as default and add options to look at other layouts, same goes for the other furniture"
("bedroom 1": the master). Options only, one line each; the plan stays as it is.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N410 | **Bedroom 1's Designs card.** Wardrobe doors (white hinged, mirror sliders); the insides (a double rail, a drawer tower); taller or wall-hung bedsides; a window seat or a long low chest under the window; an oak shelf or wall cupboards over the bed. Each a `kopt.bed1.*` piece, slots 110-114 | `model.py`, `survey_data.py`, `22_kitopts.js` | | Done: options on the Designs card, the plan as it is |

## 48. Rooms in progress when usage ran out (16 Dec 2026; all done by V5.104, see HANDOVER)
These rows were being built in their own PRs when the session stopped; their full text is on those PRs' branches. Rebase each on
`main`, finish, merge. `docs/HANDOVER.md` "Where we stopped" lists what shipped and what waits on Emma.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N403 | **Drag a piece into place.** Hold a piece and drag it, instead of the number menu | `room3d/` | | Done (section 50, PR 495) |
| N405, N406 | **The office's desks.** Two gaming PCs under the desk, a slim mini fridge between the desks (options), a folding table 80 × 60 on industrial folding brackets; the windows kept visible | `model.py`, `room3d/` | | In progress, PR 497 (check PR 465, N381, for overlap) |
| N411 | **Bedroom 2's fixes.** The sloped corner's colours overlap; lay the room out around the canvas; the monitor is too close to the window (rain concern) | `model.py`, `23_finish.js` | | Done |
| N413 | **The larder and the cupboard, finished and shut.** Emma (16 Dec 2026): "make larder and cupboard design better and leave the doors shut until i open". Their doors start shut every visit, aren't remembered, open on a tap only (not walking up, not Open every door); oak-nosed shelves, a warm strip under the larder's top shelf | `model.py`, `14_views_walk.js`, `19_controls.js`, `20_4_house_build.js` | | Done (PR 503) |
| N412 | **Emma's answers.** Garden length (Measure), bin cupboard door style, her screenshot of the living room's ceiling strip light, bathroom radiator photos, the fridge gap and hob cut-out on the tape | `house/survey_data.py`, `house/measure.py` | her answers | Waiting on Emma |

## 49. The living room stairwell tidied (16 Dec 2026)
Emma, 16 Dec: "the line sticking out the stairwell is still there", "floor has also reglitched into view over the stair well as you walk
up from the living room, it looks like a hatch almost", "living room wall paint also still not one consistent all the way up the stairs",
"double wall in downstairs stairwell". No furniture moves; the lighting and bake files are left to N270's thread.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N430 | **The line out of the stairwell.** A thin strip sticks out of the stairwell's edge over the living room stairs: find it and trim it to the wall | `house/model.py` | | Done: the stair wall's paint runs 4 into the room's wall, no crack |
| N431 | **No floor over the stairwell.** Walking up from the living room, the landing's floor shows across the stairwell like a hatch: the opening stays open from below | `export3d.py`, `23_finish.js` | | Done: the laid landing floor skips the stairwell's piece |
| N432 | **One paint up the stairs.** The living room's wall colour runs the whole stair wall to the landing, one colour, one finish | `house/model.py` | | Done with N430 (the seam was the tone break) |
| N433 | **No double wall on the kitchen stairs.** The downstairs stairwell shows two walls one in front of the other: one wall | `house/model.py` | | Done: the landing's wall eases out to the flight's, no square return |

## 50. Furniture dragged into place (16 Dec 2026)
Emma, 16 Dec: "can you make furniture grabbable and movable so i dont have to use the current menu to adjust with the numbers"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N403 | **Hold a piece and drag it.** Press and hold any piece (about a third of a second) and it lifts: drag it over the floor, let go and it's there (snaps to a wall within 15 cm; an added piece to a spot that takes it). With its card open a press drags at once. A plain drag still looks round | `08_house_edits.js`, `room3d_page.py` | | Done |

## 52. The office's PCs and mini fridge (16 Dec 2026)
Emma, 16 Dec: "office 3 should just have 2 standard size gaming PCs under the desk. windows are on the right side and should be visible where possible so design in best way. we also debated a skinny mini fridge between us at the desks"; "the folding table in bed 3 still looks off i bought industrial folding brackets for the holding it but its roughly 80cm wide by 60cm"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N405 | **Two standard PCs, a mini fridge to pick.** Both PCs a standard mid-tower (Corsair 4000D Airflow, 453 × 230 × 466), one at each end of the desk, the legroom between kept; the desk along the party wall leaves the new window clear. The fridge on its own Designs card (slot 107, `kopt.ofridge.*`): none (the plan), Subcold Pro 15 or Baridi DH57 under the desk between the seats, Subcold Pro 4 on the desk between the screens. The slim 15 cm Baridi DH76 is 87 high, too tall for under the desk | `survey_data.py`, `model.py`, `22_kitopts.js`, `23_finish.js`, `16_cards.js` | Her pick | Done |
| N406 | **The fold-down table 80 × 60** on two industrial folding brackets (her size), folded down under the cube shelves | `survey_data.py`, `model.py` | | Done |

## 53. Picking up where the last team stopped (16 Dec 2026)
Emma, 16 Dec: "continue from last team"; "write all work in plans first then work". The next batch, one thread each, written here before it starts:

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N413 | **Finish the open PRs.** PR 497 (N405, N406) and PR 495 (N403): main merged into each (bedroom 1's designs kept beside the mini fridge), shipped when CI is green; PR 465 (N381) closed, PR 497 has its table and V5.60 its knob | PRs 495, 497 | CI | Done (PRs 495, 497, V5.69, V5.70) |
| N414 | **The last lean leftovers.** The 3D's last version tags out of comments, the lamps' one-off through `store` (N260's rest; section 36's deferred items otherwise done: no empty catches, N339 done) | `room3d/*.js` comments, `08_house_catalogue.js` | | Done (PR 498) |
| N411 | Bedroom 2's fixes (section 48), its own thread | `model.py`, `23_finish.js` | | Done |
| N415 | **The same light through the living room's door** (N270's first part): the living room's shell baked like the rest of the house, so the light doesn't change at its door | `house/bake.py`, lighting files | | Starting |
| N416 | **Main's red checks (found 16 Dec).** The page check failed on the chimney breast's empty place (fixed, PR 504, V5.68). The site check still fails: the phone's first visit is 6.54 MB against the 6.0 budget (photo sets 42 to 51 since 12 Dec). Cut photos or raise `tools/perf_budget.json` (her call: the photos budget) | `tools/perf_budget.json`, `house/textures/` | Emma | Done (Emma, 18 Dec: "raise budget": the phone's first visit 7.0 MB, every photo kept) |
| N417 | **Main red on V5.75 (found 16 Dec, run 49774923093).** (a) features: the bedroom 2 bookcase check finds no bare floor to tap since V5.66 moved the room's pieces: more spots tried (`tools/check_site.py` ADD). (b) hitch: the PC's landing draws 251 over the 249 limit (V5.67's stairwell or V5.73's hall). (c) site: the hall's mouse drag at 1920 doesn't turn the view (V5.73's hall?). (b) and (c) are for the threads that changed those | `tools/check_site.py`, `20_*.js` | | (a) in PR; (b), (c) open. 18 Dec: features failed on the card's Undo, gone since N492: the checks press the floating Undo (`#r3d-hist`) |
| N418a | **Main's checks again (18 Dec).** Emma: "just raise for now, fix the site check yes": the rtx landing draws limit 249 to 252 (her two lamps; `tools/perf_budget.json`). The features check's Ideas-in-bedroom-2 step clicked a missing + Add storage button (bedroom 2's Designs took its free spots): the step now allows no button. The site check's three steps (overhead first floor, master double-tap, the hall's 1920 drag) are next, from the CI log | `tools/check_site.py`, `tools/perf_budget.json` | | Done (this PR) |
| N419 | **Her answers, 18 Dec.** The living room's ceiling strip light: fine now, closed (N412). The garden: "just shorten the garden a bit for now or give me ability to adjust and eyeball it": its length adjustable in the room's card (a slider), else a bit shorter. The bin cupboard doors: "just wood with a metal handle for now but we can upgrade them": plain wood doors, a metal handle | `house/survey_data.py`, `house/model.py`, `23_finish.js` | | Done: the garden 120 shorter (1870 to 1750; Measure's row sets it), the bin doors plain wood with the chrome handle; the ceiling light closed (PR 539) |
| N420 | **Older open rows parked (Emma, 18 Dec: "Park them all"; only the quality fixes go ahead).** N228, N229, N234, N235, N262, N267, N270 (PR 499 is its first part), N275, N340 to N344, N245, N256, N258, N260, N265. N274 is closed: done as V5.55. Rewrite HANDOVER's "Where we stopped" | `docs/HANDOVER.md`, this file | | Done (HANDOVER rewritten V6.00) |
| N421 | **Her photo and tape items: estimates (Emma, 18 Dec: "Use estimates").** The bathroom radiator's width, the fridge's gap (about 55 cm) and the hob cut-out (56 against a 50 cm unit) stay as the current sizes, "estimated, can be corrected later"; no geometry changes. Closed in HANDOVER's waiting list | `docs/HANDOVER.md` | | Done (HANDOVER) |
| N422 | **Draggable menus** (Emma, 18 Dec: "make menus draggable across the screen so i can use it while seeing what im doing"). Cards and panels (a piece's or room's card, the dock's panels, Ideas) can be dragged by their heading on phone and PC, kept inside the screen, back in place on close; no new buttons | `room3d_page.py` (CSS), `16_cards.js`, `25_dock.js` | | Done V6.04 as N487 (section 70, `26_drag_menus.js`); marked done by mistake before it shipped |
| N423 | **Version 6** (Emma, 18 Dec: "make it v6 now"). The next merge is V6.00 (`tools/ship.py ... --version 6.00`), later ones V6.01, V6.02 ... Emma reviews when everything is live; bedroom 1 and the open questions wait for that | `VERSION`, `docs/HISTORY.md` | | In PR 539 |
| N424 | **Fewer draws on the landing.** rtx landing draws crept 250 to 255 over 16 to 18 Dec (about ten small pieces, each its own mesh and material): the limit is now 256 (Emma: "just raise for now"). Do: merge same-material meshes across a floor in `20_4_house_build.js` so the count falls, then lower the limit again; no change to the look | `20_4_house_build.js`, `tools/perf_budget.json` | | Done (28 Dec). First, 18 Dec: the living room's back-bar bottles one mesh (vertex colours, were six draws): the rtx landing 240 → 236 locally, the living room 5 fewer. Found, the rest of the landing's view: the living room's spot bars (a sprite, glow and head each), the back-bar's oak pieces (each its own material for its variant colour). **28 Dec: pieces that differ only in colour, gloss, metal or reflection (books, clothes, storage, handles, frames) are one draw** (`joinBuild`, `plainMat`): rtx landing 256 → 210, the whole house 221 → 156, kitchen 286 → 232. Limits lowered: rtx landing 230, house 175 (rtx, iphone) |

## 54. A grey corner sofa bed to try (16 Dec 2026)
Emma, 16 Dec: "can you please add this sofa to the living room as another option to the current build, it shouldnt be the default though just ability to switch this one in and view ... get the sizing and textures the same as the real product to scale in my living room so i know if it will fit" (a BTM L-shaped sofa bed on Amazon UK; its drawing, from her screenshot: 261 × 203 × 88).

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N440 | **The BTM grey corner sofa bed, a third sofa.** Room → The sofa: Yours · Green sofa bed · Grey corner (the green stays the default). Built to the listing's drawing: 261 along the window, 203 down the side, 88 high, seat 44 high and 60 deep, arms 12.5 wide and 60 high, a loose storage ottoman 61.5 square, a pull-out 55 × 114.5 at seat height beside the side run, a fold-down wood tray and a reading light on the arm, three 40 cushions, dark grey chenille. An option: no buy rows | `geometry.py`, `fit.py`, `12_furniture_options.js`, `room3d_page.py`, `19_controls.js` | | Done |

## 55. The office's L desk to the garage, with storage (17 Dec 2026)
Emma, 17 Dec: "i currently have an L desk in the office that covers the whole wall where pc is and has a 1m stick out against the window for the L side. when we fit the oak desk we're going to put this in the garage. assess best spot to put it and add appropriate garage storage to make the most of the space. make sure furniture is movable as usual"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N445 | **The L desk in the garage, and its storage.** The desk (223 + a 100 return, 60 deep: E) in the back corner on the alley side; four 5-tier boltless units (Screwfix 957RK) with totes down the hall wall; a pegboard over the desk; two ceiling racks over the back half. Every piece its own item, so it drags; Measure rows for the desk | `survey_data.py`, `model.py`, `measure.py`, `storage_ideas.py`, `fit.py` | Her desk's depth | Done |
| N447 | **The WC door clear of the basin.** The client: the frame starts at the wall, not 10 off it, which made the door hit the sink. The frame (58) now against the outside wall it hinges on, its swing clear of the basin; the WC radiator (E) moved under the shelf past the basin, out of the swing | `survey_data.py`, `model.py` | | Done |

## 56. The bathroom radiator's bars (17 Dec 2026)
Emma, 17 Dec: "radiator still appears with the verticals bars too, mine have horizontal bars and is raised"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N446 | **Horizontal bars.** N401 drew it as vertical tubes; now two side columns with flat black bars across, 6 apart, still 10 up and 120 high | `model.py` | her photos for the width | Done |

## 57. The larder clear of its doorway (17 Dec 2026)
Emma, 17 Dec: "larder storage sticks in the doorway, make custom furniture and storage in there or use items you can find listings for to redecorate that room"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N448 | **The larder's storage clear of its door.** Its door is 71 of the room's 89, so the west (latch) side stays bare to head height. Fitted birch ply shelves 28 deep on the stair wall (the hinge side, 13 past the jamb), past the door's swing to the back wall, five levels, three veg crates under; three shelves 30 deep over the washer dryer's corner on the back wall; one high shelf at 200 over the way in. The way to the back 61 wide. The fridge in the larder (Designs) now in that back corner, facing the door, the corner's shelves off. Each piece its own item, so it drags | `survey_data.py` `LARDER`, `model.py` `kitchen_stores`, `22_kitchen.js`, `storage_ideas.py` | | Done |
## 58. The bedroom radiators under the windows (17 Dec 2026)
Emma, 17 Dec: "radiators in the bedroom 3/office and bedroom 1 should both be under the window and the bedroom 1 rad should go along the width of the whole window"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N449 | **Under the windows.** The office's (85 wide) centred under its window; the master's the window's full width (183), 15 up, 45 high under the 75 sill; the chest stays in front of it (pulling it out left 34 to the bed) | `survey_data.py` | | Done |

## 59. Bedroom 2: her leather bed back, layouts and storage (17 Dec 2026)
Emma, 17 Dec: "add option to put the original black leather double storage bed back into bedroom 2, make sure design and placement fit while still keeping what we can in the room other than the chair. make it easy to switch between designs in the menu. recommend other layouts and add more storage in that room i can review for the plans"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N450 | **Bedroom 2's Designs card.** Layout: the music room (plan) · her black leather ottoman double by the door (foot at the door's swing; amp by the Kallax, guitars on wall hooks) · head to the front wall (guitars' stand beside it). The Kallax: all drawers · doors on top. Over the door: an oak shelf · a cupboard. Designs first on each room's card from the dock. Slots 120-122, `kopt.bed2.*` | `survey_data.py`, `model.py`, `measure.py`, `check_model.py`, `22_kitopts.js`, `23_finish.js`, `16_cards.js`, `25_dock.js` | her bed's size (Measure) | Done |

## 60. Walls one shade, ceilings white (17 Dec 2026)
Emma, 17 Dec: "fix other wall paint issues with walls occasionally showing straight lines in the middle of a wall and colours changing slightly when they are the same wall and set at the same colour. white ceilings also need to appear properly like the entrance hall, still some yellowing in areas"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N455 | **One light a wall, white ceilings.** The bake lit each piece of a wall as its own island (its own grain, a JPEG atlas), so two pieces of one wall met at a line in two shades. Each wall (its room, side and line), ceiling and slope now takes one baked light, the mean of its pieces' (a strip under the atlas, `bakeFlat`); floors keep theirs. Ceilings take the light's brightness and none of its tint (was 80% out) | `20_4_house_build.js`, `20_1_house_materials.js` | | Done |

## 61. The master's bedding without clipping (17 Dec 2026)
Emma, 17 Dec: "fix the main bedroom bedding also, some clipping on the colours"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N461 | **The throw rides the duvet.** The duvet's top lofts and folds (up to ~6 cm, clothBox) but the throw across its foot was a flat box at the duvet's line, so the white duvet showed through the throw's colour in patches, and its sides pushed through the throw's hanging edges. A cloth laid on a duvet now takes the duvet's own move at the nearest point of it (a hair proud), so it follows the folds over the top and down the sides | `20_4_house_build.js` | | Done |

## 62. Bedroom 2's leather bed lifts, the monitor's stand, the wall's slot (17 Dec 2026)
Emma, 17 Dec: "bedroom 2's original bed should be able to lift from the end up to view the storage, move the lava lamp rpg when we put this design in too, put the monitor in that room on a stand too. fix the gap in the wall shown in the pic too"; "bedroom 2 bed covers could be improved too"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N456 | **Her leather bed lifts, and the rest.** The ottoman's lid (rim, mattress, bedding) lifts 50° from the foot (its card: Lift the bed), four boxes and a spare duvet inside; the bedding as the master's (lofty duvet turned down, draped, a throw, plump pillows). With a bed layout the lava lamp moves out from under it. The monitor on a stand (a foot and a neck). The slot between the desk's end and the closed-off corner filled | `model.py`, `survey_data.py`, `19_controls.js`, `16_cards.js`, `22_kitopts.js`, `08_house_catalogue.js` | | Done |

## 63. The top floor's landing and stair walls (17 Dec 2026)
Emma, 17 Dec: "at the top of the stairs on the top floor id like a long mirror on the right side that is affordable and large enough to view a whole outfit in, then design what else can go here and on the long wall up the stairs and above the stair well hole in the empty wall next to the bathroom"; "keep original plans for now but make it an option"; "Green Phuket dunelm shade in top floor hallway too"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N470 | **The landing's Designs card** `fin:landing:130` (slots 130-133, `kopt.landing.*`, `LANDING_OPTS`): the mirror (none · IKEA NISSEDAL 40 × 150 white or black, on the stair wall at the top, the right coming up, its foot 40 up); the wall ahead (nothing · oak peg rail and shelf · a 50 × 70 print); up the stairs (nothing · four RÖDALM 30 × 40 stepped with the flight · three MOSSLANDA ledges); over the stairwell (nothing · a 50 × 70 · three 21 × 30). The landing's pendant now her olive Phuket shade (plan) | `survey_data.py`, `model.py`, `22_kitopts.js`, `23_finish.js`, `25_dock.js`, `fit.py` | | Done |
| N520 | **The beer shelf the whole wall, real bottles; a bigger mirror.** Emma, 18 Dec: "make the beer shelf cover that whole wall and bottles look more realistic. make sure shelf brackets dont clip through door frames"; "bigger upstairs mirror and more ideas for storage and display". The shelf 293 long (the bathroom's glass frame to the office's), floating on hidden fixings just over the doors' caps (the frames fill the wall under it, so no bracket clears them); 35 turned 330 ml bottles, longnecks and stubbies, labels, neck foils, crown caps. The mirror NISSEDAL 65 × 150 (the wall's width) or HOVET 78 × 196; the gallery and ledges moved down the flight clear of it; display boxes on the wall ahead | `survey_data.py`, `model.py`, `22_kitopts.js` | | Done |

## 64. The bathroom's door, front wall and vent boxing (17 Dec 2026)
Emma, 17 Dec: "bathroom sticks out causing wall issues, my actual bathroom door doesnt open all the way because of my bath, which might be the issue" (a picture from above, a red line where her door stops), and "the air vent ceiling boxes in bathroom are shaped slightly different coming across the room close the door leaving full height ceiling either side ... It links the same in bedroom 2" (two photos).

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N475 | **The bathroom's front wall back, its door stops on the bath.** The wall 2.2 back (its room side on the stairwell's edge, -41), so the door stops where its edge meets the bath's end, about 76° (was 84°, 15 off the wall behind it). Bedroom 2's frame now 5 off the corner. | survey_data, model, check_model | — | Done |
| N476 | **The vent's boxing.** A 40 wide box across the bathroom at the dormer's front edge (underside 219, sides splayed up), on through bedroom 2; the ceiling full height either side (the low dormer ceiling over the bath and toilet gone). Width E. | survey_data (VENT), model | her tape on its width | Done |

## 65. Wall storage ideas as options (17 Dec 2026)
Emma, 17 Dec: "id also like more wall storage ideas in bedroom 2, bedroom 1, and the entrance hall. keep original plans for now but make it an option view these designs like the bedroom 2 bed"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N464 | **Wall storage on the Designs cards, nothing the plan.** Bedroom 2: side wall (a high oak shelf at 198 past the slope · three METOD wall cupboards), over the radiator (a SKÅDIS pegboard · two oak shelves). Bedroom 1: facing the bed (two oak shelves · a peg rail with a shelf, shallow: 39 to the bed's foot), over the door (an oak shelf · a cupboard). The hall gets a Designs card (`fin:hall:140`): over the bench (shelf and coat hooks · a wall cabinet), over the living room door (a shelf · a cupboard), the corridor wall past the door's swing (picture ledges · a slim cabinet). Slots 115-116, 123-124, 140-142; `kopt.bed1.facing/door.*`, `kopt.bed2.side/rad.*`, `kopt.hall.*` | `survey_data.py`, `model.py`, `22_kitopts.js`, `23_finish.js`, `16_cards.js`, `25_dock.js` | | Done |
| N477 | **A smaller WC basin, a full-size WC door.** The client: "make the lower bathroom sink smaller so the doorframe can be larger to match real life". The door 71 (a standard 686 leaf, E; was 58), the basin a slim 40 × 20 (E; was 46 × 30), its swing clear | `survey_data.py` | The door's and basin's real sizes | Done |
| N478 | **The WC's pipe box.** The client: "the bathroom has the same stick out wall covering pipes as the living room, so downstairs bathroom on the back left". The living room's 22 × 23 box under it, full height, the riser inside; the window 5 off its side, the toilet and cistern centred under the window, the bin by the box | `survey_data.py`, `model.py`, `storage_ideas.py` | The box's size in the WC | Done |

## 66. The space under the stairs, from the larder (18 Dec 2026)
Emma, 18 Dec: "i see what youve done with the larder and think this is great but is there anyway we can utilise the under stair space, happy to have another seperate design"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N480 | **Pull-outs under the stairs, an option.** Designs (kitchen card, slot 104): Shelves (as now, the plan) · Pull-outs under the stairs: the void under the lower flight (85 wide, its soffit 61 up at the larder's front to 207 at the back) opened as five pull-outs 80 deep, flush birch fronts stepped to the slope, the middle one shown out; the stair wall's shelves off with it. Look only (E, made to fit, £700–1,300) | `survey_data.py` `LARDER["under"]`, `model.py` `kitchen_stores`, `22_kitopts.js`, `23_finish.js`, `22_kitchen.js` | | Done |

## 67. Beer shelf, projector screen, odd-space storage (18 Dec 2026)
Emma, 18 Dec: "add a shelf that can go above all the upstairs 3 doors together and give it various beer and pale ale bottles from UK. add a small projector pull down screen for the bedroom 1 that would go infront of any shelves etc opposite the bed and the projector would be somewhere above the bed but we will explore options or give some if easy. make more custom furniture and storage solutions or find more that fit with my room shapes and small spaces making sure we take account for space to walk and radiators"; "the bathroom has the same stick out wall covering pipes as the living room, so downstairs bathroom on the back left. larger sink is right side and smaller on the left". She asked for these, so the frozen-furniture rule does not apply to them. All are options (nothing the plan), on Designs cards. The WC's pipe box is N478 and the kitchen's larger-right, smaller-left sink is already in (`LARDER`/kitchen `sink`, 18 Dec): checked, nothing new. The draggable menus are another thread's.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N481 | **A beer shelf over the three landing doors.** Landing Designs card (slot 134): nothing (plan) · one long oak shelf over bedroom 2's, the airing cupboard's and bedroom 1's doors together, UK beer and pale ale bottles on it (Hobgoblin, Doom Bar, Tribute, Old Speckled Hen, London Pride, Punk IPA, Neck Oil, Camden Hells, Landlord, Spitfire, Bishops Finger, Greene King IPA), a few on their sides | `survey_data.py` `LANDING_OPTS["beer"]`, `model.py`, `22_kitopts.js`, `23_finish.js` | | Done |
| N482 | **A pull-down projector screen in bedroom 1, and where the projector goes.** Bedroom 1's card (slots 117 screen, 118 projector): screen: none (plan) · a 150 wide pull-down on the wall opposite the bed, hung in front of any shelves, drawn half pulled; projector: none · on a shelf over the bed's head · hung from the ceiling over the bed · on the headboard wall at the bed's foot... options only | `survey_data.py` `PROJ_OPTS`, `model.py`, `22_kitopts.js`, `23_finish.js` | her screen and throw | Done: the screen 150 × 84 on the facing wall in front of the shelves; the projector on a shelf over the head or hung 40 off the head wall |
| N483 | **More small-space storage as options** that keep the walking space and clear the radiators: the WC's over-toilet shelf and a slim pole-wall cupboard beside the pipe box; others if room in budget | `survey_data.py`, `model.py`, `22_kitopts.js` | her answer: bedroom 1, bathroom left as it is | Done: bedroom 1 (slot 119): a shelf over each bedside, or a high shelf by the wardrobes, wall-hung on the head wall |

## 69. The office's small spaces (18 Dec 2026)
Emma, 18 Dec: "make more custom furniture and storage solutions or find more that fit with my room shapes and small spaces making sure we take account for space to walk and radiators etc". Bedroom 1 got its own in N483 and the bathroom stays as it is, so this round is the office (bedroom 3), the room with no storage options yet.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N485 | **The office's Designs card gets storage** (slots 108-109, `kopt.office.*`, `OFFICE_OPTS`): under the cubes (nothing · two low push-to-open oak cupboards · two low open shelves with boxes), 60 high and 20 deep either side of the folding table, so 60 stays to walk behind a seated chair, clear of the bifold's fold, the table's drop and the radiator (a check proves it); over the door (nothing · an oak shelf at 211 · a white cupboard 208 to 232). The card is now "Office: designs" with the mini fridge. Look only (E, made to fit) | `survey_data.py`, `model.py`, `check_model.py`, `22_kitopts.js`, `23_finish.js`, `16_cards.js` | | Done |

## 68. The landing's door frames clipping (18 Dec 2026)
Emma, 18 Dec: "bathroom and bedroom 2 walls and doorway are overlapping and bugged" (a picture from the landing looking into bedroom 2's door: doubled frame edges, speckled strips, a fuzzy edge by the light switch). No layout change.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N484 | **Frames without overlap, the switch clear of the trim.** Every door's architrave legs ran up through the head board, so each top corner (6.8 × 6.8) drew two woodwork faces in one plane (bedroom 2's, the bathroom's, the airing cupboard's, all of them): the legs now stop where the head starts. Bedroom 2's switch on the landing sat 3.8 under the airing cupboard's trim (frames meet, no wall between): it is now on the trim, proud 0.9, 6.4 wide | `model.py` (`_door_face`, `switches`), `survey_data.py` (`SWITCH_ON_TRIM`) | | Done |

## 70. Menus that drag (18 Dec 2026)
Emma, 18 Dec: "make menus draggable across the screen so i can use it while seeing what im doing"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N487 | **Menus drag out of the way** (shipped labelled N485, a number section 69 also used). On a computer or wide tablet (900 px up) the dock's panel, a piece's card and a sticker's card drag by their top; each stays where it's put (this visit and the next), a double-click on its top puts it back. A moved card loses its arrow and stays put while you work. Phones keep their sheets | `26_drag_menus.js`, `16_cards.js`, `15_tour_link_stickers.js`, `room3d_page.py` | | Done |
| N486 | **The hall light bar aims to either side as well.** Emma, 16 Dec: it should spin about its own long axis to aim the light up, down or at the room's sides, not turn across the room. It already turned about the pole (N373) but only up, to the prints or down. Adds straight up and to the far wall; the bulb glow now follows the aim. Option only, no furniture change | `23_finish.js` | Done V6.05 (PR 510) |

## 71. Easier to use on phone and PC (18 Dec 2026)
Emma, 18 Dec: "review all of the app and how our menus interact with the designs and app of the house, how can you make this design easier
to use and give it a full upgrade, write plans first". A review of V6.06 on the live site at PC (1024 × 768) and phone (390 × 844) size
(a design critique: first look, usability, hierarchy, consistency, access). Page and card code only: no furniture or layout change, no
new 3D draws or textures (`tools/perf_budget.json` untouched). Nothing here is built until Emma picks. Three batches, one PR a row.

What works: the house fills the screen, five round dock buttons with the same meaning in every room, short words, a room's card with its
changes and cost, Designs as swatches with the plan's choice ringed, Measure's list by room with "you're here", drag on a computer.

What gets in the way: the dock's buttons don't always show or open what they say (two lit at once, a first tap that does nothing); on a
computer a panel opens top right, far from its button and over Be there · Above · Whole house, which jump side to side as panels open and
close; a Designs card sits over the wall it changes, its last row runs under the dock, and on a phone it shows only the first spot; two
Undos (the card's and the floating pill), four "more" menus (the gear, the top More, View's +More, a card's More); Designs and Ideas side
by side with no hint of the difference; swatches are plain colour dots; dragging only on a computer; a blank loading screen.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| **A** | **Quick fixes (S each)** | | | |
| N491 | **The dock tells the truth.** The open button plain to see (an ink ring and bold label; the old lit shade was too close to unlit to tell), Room lit while its card is up. Checked on the live site: one button is lit at a time and one tap opens (the review's "two lit" was Look's own mint, the "two taps" didn't come back) | `25_dock.js`, `room3d_page.py` | | Done |
| N492 | **One Undo, one menu.** Undo · Redo only on the floating pill (the card's Undo gone; on a phone with a card open the pill moves up under the pills instead of hiding); the gear is gone: Share and "Settings and help" are the last rows of ⋯ | `16_cards.js`, `19_view_controls.js`, `room3d_page.py` | | Done |
| N493 | **Says what it's doing while it loads.** After 6 s (a quick start stays wordless, as the client asked of the landing) one line fades in under the bar: "Getting the house ready. The first visit takes longest." No % (the bar isn't a real count); nothing new loads | `build_viewer.py`, `page.css` | | Done |
| N494 | **Keys and reach.** 1–5 press the dock's buttons (in Keys too, with Ctrl+Z); the phone's round top pills 44 px (were 40). Esc, Ctrl+Z / Ctrl+Shift+Z and the focus ring were already there; the captions' grey (#645d73 on cream) is about 5.9:1, so it stays | `25_dock.js`, `09_house_views.js`, `room3d_page.py` | | Done |
| **B** | **Menus work with the house, not over it (M each)** | | | |
| N495 | **Panels open by their button.** On a computer the dock's panels stand bottom right just above the dock (were top right over the view's pills), as tall as the space under the pills; the pills no longer shift left when a panel opens; the first-time tips sit under the pills (they already fade at 6 s). A dragged panel still stays where it was put | `room3d_page.py` (CSS) | | Done |
| N496 | **A card never hides what it changes.** On a computer a card opened from the dock (a room's card, its Designs, lights, walls) stands bottom right by the dock, as the panels do, with no arrow, so the middle of the view stays clear (it sat in the middle over the wall it changed). A piece's card still stands beside its piece; picking an option already turns the view to it; a card's rows scroll inside above the dock | `16_cards.js`, `25_dock.js`, `room3d_page.py` | | Done |
| N497 | **Phone sheets in three heights.** Low (title, what's chosen, a strip of the card, 150 px), half (as before), full; a swipe up goes a step up, down a step down, down from low closes. Picking a swatch or option drops it low so the change shows above it; drag up to pick again | `16_cards.js` | | Done |
| N498 | **Every spot on a phone's Designs card.** A Designs card (slots 100 up) no longer folds its spots after the first under More on a phone: all of them show, the sheet scrolls (N497's heights) | `16_cards.js` | | Done |
| **C** | **Clearer choices (S–M)** | | | |
| N499 | **Swatches that show the thing.** Each Designs swatch carries an icon of what it is on its colour (nothing, shelf, cupboard, hooks, drawers and boxes, screen, beer, light, table, bed, kitchen kit), picked from its name (`KOPT_IC`); 11 icons added to the font's subset. The price stays on the picked one's line (say less) | `22_kitopts.js`, `build_viewer.py`, `room3d_page.py` | | Done |
| N490 | **The bathroom radiator as her photos.** 16 and 24 Dec: "raise the bathroom radiator ... just below height as the mirror"; her photos show black ladder bars in groups of four with gaps between, 10 up, top just under the mirror: 10 to 155. The upstairs door already stops on the bath end, as her photo 24 Dec (75.9°); main's WC door fix (N447, N477) stays | `survey_data.py`, `model.py` | | Done |
| N500 | **Designs and Ideas, told apart.** A room's card with both says, in one line over its buttons: "Designs: made to fit. Ideas: from the shops." The buttons keep their words. N262's one Ideas stays parked | `25_dock.js` | | Done |
| N501 | **Plan takes you there.** Found already there: a room's row in Plan (Kitchen · 0/3 …) closes Plan, takes you into that room and opens its Changes card (`upsGo`). Now that card stands by the dock on a computer (N496). The living room isn't a row because its work is the media wall's line under it; kept so | `16_cards.js` | | Done |
| N502 | **Two fixes from the after-look.** A phone's pick didn't drop the sheet low (the cards' router stops the click first: listen in capture); on a computer the Undo · Redo pill sat under a card or panel by the dock: it moves beside the dock | `16_cards.js`, `room3d_page.py`, `23_finish.js` | | Done |


## 72. The UI refresh (18 Dec 2026)

Emma, 18 Dec: "start upgrading ui design now you have more skills and plugins". A design-skills review (hierarchy, elevation, feedback,
motion) of V6.21 at phone and PC size; the old style kept (CLAUDE.md), nothing moved, no new words.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N503 | **A finer finish.** One soft, ink-tinted lift with a hairline edge for everything floating on the 3D (the pills, dock, panels, menus: was a heavy black drop that smudged on grass and vanished in dark rooms); the dock solid cream; a press you can feel (buttons 96 %, dock and swatches 92 %); hover lifts only with a mouse (a phone kept them after a tap); the dashed lines plain; a More row a 44 px line with a turning chevron (was "+ More"); headings a touch tighter, prices in even figures, captions wrap evenly; Be there's label readable. One block at the end of `page.css` | `page.css` | | Done |
| N504 | **Cards and Designs easier to read** (Emma, 18 Dec: "review and upgrade how we use the app ... better looking as well as easier to use"). From a review of V6.25 at phone and PC size: a Designs card's group names (Cooking, Breakfast bar …) now bold ink with space above, the line saying what's chosen muted under its row (they looked the same, so the card read as one list); swatch names wrap between words (were broken mid-word: "Ch arcoal boar d") with a little more width; More's "▾" the same turning chevron as the panels'; a phone's first-time tips under the top pills (they sat over Be there and the walking stick) | `page.css` | | Done |
| N505 | **Slimmer, clearer menus** (Emma, 18 Dec: "our drop downs and menus just seem bulky and sometimes confusing"). The ⋯ menu: what's on gets a green tick at the row's end (Wide view and Gardens were both dark bars, so it read as two picks at once), rows 40 px (44 on a phone); a card's main button (its first) filled in the card's colour, the rest plain; a card's More a quiet "More" line with the chevron (the computer's said only ⋯), and what's under it small wrapping chips instead of a grid of big buttons | `page.css` | | Done |
| N506 | **Designs and Ideas in one place** (Emma, 18 Dec: "ideas and designs are kind of the same can we merge all the different things we can add in and change out"). A room with Designs: its card has one way in, Designs ("everything to add or swap here"; the Ideas button and the "made to fit / from the shops" line gone); the Designs card ends with From the shops: Shop set-ups (the old Ideas), Add a piece, Your own piece. The set-ups card is called Set-ups. Rooms without Designs (and the garden) keep Ideas as before. Found on the way: a shelf of books drawn at a fitted width threw (`stBooks`' seed fractional) | `25_dock.js`, `16_cards.js`, `24_ideas.js`, `08_house_catalogue.js`, `page.css`, `tools/check_site.py` (IDEAS goes through Designs) | | Done |

## 73. Drag any piece with the mouse (18 Dec 2026)

Emma, 18 Dec: "all items should be able to be clicked and dragged with the mouse to adjust placement also".

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N507 | **Click and drag any piece with the mouse.** On a PC a press on a piece and a drag moves it at once (no hold, no card, no Edit): the house's pieces (N403's drag, snapping to a wall within 15 cm) and the living room's own (the plant and vinyl stands, the lamp, added pieces). A click without moving still opens its card; a drag off the pieces still looks round; a finger still holds a moment first | `08_house_edits.js`, `13_edit_room.js` | | Done |
| N508 | **Move or resize only from Edit, with handles.** Emma, 18 Dec: "can we also make resizing vs moving easier so i dont have to fiddle with the item box to work it out", then "dont move items unless i click and choose edit ... or resize". N403's hold-to-drag and N507's mouse drag go; a piece's card button is Edit (was Move or resize). In Edit: drag the piece to move it, a round ↔ handle at its end resizes its width, ↕ on its top its height, its size on the tag as you drag; the steppers under Size and Place | `08_house_edits.js`, `16_cards.js`, `13_edit_room.js`, `room3d_page.py` | | Done |
| N509 | **Bedroom 1's projector screen moves.** Emma, 18 Dec: "projector isnt movable and i cant get it slightly to the left and flush with the ceiling". The screen and both projectors were tagged as if their wall ran along x, so Edit's "along the wall" pushed them into the wall: now along z (left and right). The screen 10 to the left as you face it, its case flush with the ceiling; the hung projector up against the ceiling (no drop pole) | `house/model.py`, `house/survey_data.py`, `22_kitopts.js` | | Done |

## 74. Storage and display fitted to every room, without clashes (18 Dec 2026)
Emma, 18 Dec: "more ideas for storage and display, make them more fit to go in the rooms exactly wherever you can and improve the existing ones to stop clashes. this goes for all rooms design. then expand ideas and improve". The bigger landing mirror is the landing thread's.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N510 | **Designs without clashes, and the bathroom's and WC's.** Fixed: bedroom 1's window seat and long chest stood over the radiator (now a slatted oak radiator cover with a deep top, or a slim chest left of it, 60 to walk past the bed); the wardrobe doors cut through the insides' pulls; the projector shelf hit the wall cupboards and print (now floating at 214); the high shelf by the wardrobes hit the mirror sliders. Bedroom 2: her bed ran into the oak slat panels; the pegboard and shelves over the radiator hit the acoustic panels (now 56 wide); the guitars hit the side wall cupboards (now two). Kitchen: the tall larder unit sat on the radiator (now 45 wide). New: the bathroom's card (`fin:bathroom:150`: over the radiator a towel rail and shelf or a slim cabinet; a mirror cabinet; over the bath glass shelves or a caddy) and the WC's (`fin:wc:160`: beside the toilet a slim cabinet or two shelves, past the open door; over the radiator a shelf or a wall basket). `check_model.py` now fails on any choice that clashes with its room's pieces or another slot's choice | `survey_data.py`, `model.py`, `check_model.py`, `22_kitopts.js`, `23_finish.js`, `16_cards.js`, `25_dock.js` | | Done |
| N511 | **Bedroom 1 under the window, better than the pine chest.** Emma, 18 Dec: "pine chest was a suggestion and we should build better design options". The plan's chest is now slim (54 × 30 × 110, four drawers) in the corner left of the radiator, 62 from the bed, clear of the radiator; the choices add over the radiator a slatted oak cover with a deep top, or a deep oak sill on brackets 12 over it, each with the slim chest kept | `survey_data.py`, `model.py`, `check_model.py`, `storage_ideas.py`, `22_kitopts.js` | | Done |

## 75. Bedroom 2's door to the bathroom's corner (18 Dec 2026)
Emma, 18 Dec: "the bathroom wall also still appears to stick out too far, can you adjust the right hand bathroom wall so it aligns or shares with the bedroom 2 wall and there is no overlap. same goes for the floating light switch" (picked "B: by bedroom 2's door").

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N530 | **No stub at the corner.** Bedroom 2's door 5.2 along so its frame starts at the bathroom's front corner; the boiler cupboard's door with it (frames edge to edge) and the cupboard 5.2 further into bedroom 2; bedroom 2's switch on plain wall past the frame; the books over the doors clear of the corner. | survey_data, check_model, storage_ideas | — | Done |

## 76. Bedroom 1's screen pulls down and rolls up (18 Dec 2026)
Emma, 18 Dec: "ive adjusted the projector can you please now also make it possible to pull down and put up"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N535 | **The screen rolls.** Its cloth a part that rolls up into the case from its top (scale), the bar and cord riding up with it at their own size; its card's "Roll it up" / "Pull it down". Edit's move or resize carries a part's own parts too now (they stayed behind) | `model.py`, `08_house_edits.js`, `16_cards.js`, `19_controls.js` | | Done |

## 77. Save and name build plans (18 Dec 2026)
Emma, 18 Dec: "i also want ability to save my current build plan and name it so i can try various configs"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N541 | **Your plans.** Look's saved looks become named build plans: each one also keeps the living room's picks, lights and decor (the look link's own, no view or camera), with the rooms' colours, floors, Designs picks and piece edits it already held. Save this plan, tap a chip to switch (Put back on the toast), × to delete; 12 on this device | `23_finish.js`, `24_ideas.js`, `room3d_page.py` | | Done |

## 78. The stairwell's paint one shade from both ends (18 Dec 2026)
Emma, 18 Dec: "living room wall at the back is still making a square that differs in shade to the upper stairwell sharing the same wall, then the stairwell wall on the left as you walk up appears the wrong colour then glitches to the right colour when at the top, shifts as you walk around"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N550 | **One shade up the stairs.** From the stairs (the landing's view, a quarter of the way up on) the living room's spot bar was stood in for by a light 54 cm off the stair wall: a bright square on the room's part of that wall, and the far stairwell wall lit, which the living room's own view never lights, so it changed shade at the hand-over. The stand-ins now sit 120 cm in from either side wall | `09_house_views.js` (`livStand`) | | Done |

## 82. The picture could freeze (27 Dec 2026)
Main's site check had failed on and off since at least 18 Dec (the hall's stick and drag, the figure dropped in, the double-tap: the camera never moved).

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N610 | **The 3D freezing till a reload.** Two frames given the same time by the browser stopped the drawing loop for good (in since N321, 27 Nov): the second was dropped and nothing could ask for the next. Now it asks again. The mouse-look check waits for the look to move, not 1.5 s | `17_render_loop.js`, `check_site.py` | | Done |

## 81. Open faster (27 Dec 2026)
Emma, 27 Dec: "make better textures and load time". Measured on V6.46 (a phone at 12 Mb/s, a PC at 40 Mb/s, software graphics): nothing big is
fetched needlessly; the start waits on files one after another (page, the 3D, three.js, the area lights' tables, the bake's list, the
bake's data, each found only when the last has arrived), the photos wait for the first picture, and a second visit asks the network again
for files the first one had. No picture changes: the same files, sooner.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N560 | **The start's files side by side.** three.js, the area lights' tables and the baked light asked for as the page opens, not one after another (the last two only on a device likely to open in HD) | `build_viewer.py`, `room3d_page.py`, `09_house_views.js` | | Done: an iPhone at 12 Mb/s starts building at 1.1 s (was 1.35), a PC at 40 Mb/s at 0.55 s (was 0.67) |
| N561 | **The photos during the shaders' wait.** Fetched and decoded while the shaders build, not after the first picture | `20_5_go.js` | | Done: on a PC the first photo is asked for at 2.5 s (was after the first picture, at 6.4 or later) |
| N562 | **A second visit from the device.** The service worker keeps the start's files as it installs (a first visit's were not kept); a weak signal waits 1 s for the page, not 2 | `build_viewer.py` | | Done: a second visit asks the site for the page and the bake only (was all nine files) |
| N563 | **The living room built when first seen.** About a third of the start's own work builds the living room, hidden from outside. L size, touches every part of it: a row of its own | `20_5_go.js`, `04` to `07` | | Left out (27 Dec), from the code and the start's timings, not a trial build. On a PC the living room's lights are in every view's set (N299, `lightIn`), so lights that come later rebuild the house's shaders. Its furniture is one block of about 0.27 s here and `setState` another 0.1 s, a freeze just as the house shows and she starts to drag. It would need the furniture's build and `setState` cut into small steps first, for about 0.6 s here (less on her devices). Look again only if her devices still open slowly |

## 80. Mirror textures (18 Dec 2026)
Emma, 18 Dec: "improve mirror textures"

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N551 | **Mirror glass reads as glass.** The painted sheen (`MIRROR_SHEEN`, used by every mirror that has no live room probe: the living room's, bedroom 1's sliders, the landing's, the floor mirror) is a flat grey gradient with two stripes. Redraw it, same canvas, same material (no new shader, no new map): a warm room glow and a pale window shape, a darker floor edge, a soft vignette and a faint bevel edge, a few fine streaks. Furniture and lighting untouched | `07_suggestions_ideas.js` | | Done at merge |

## 79. Every change for a room in one place (18 Dec 2026)
Emma, 18 Dec: "some ideas still cant be found in room design and changes, we need full collated menus for making changes so we dont have
mixed areas to do the same things". Found after N506: a room's rug, plant and storage ideas still sat under More on its Floor card; rooms
without made-to-fit designs (store, garage) had Ideas instead of Designs; the room card also had Add a piece and Your own piece, which
Designs repeats; a storage idea's card sent you to the Floor card. One rule now: **Designs = every thing you can add or swap in a room;
Walls, Floor (Look) = its surfaces; Lights = its light.** No furniture moved; nothing new drawn.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N551 | **Designs holds everything.** Every house room's Designs card (rooms without made-to-fit designs get one, `fin:<room>:199`) ends with its rug, a plant, its storage ideas, then From the shops (set-ups, add a piece, your own piece). The Floor card keeps only the floor | `16_cards.js`, `23_finish.js`, `25_dock.js` | | Done |
| N552 | **The room card without repeats.** Designs first in every room (Ideas, Add a piece and Your own piece live in Designs), then Lights, Walls, Floor, Taken out, Changes, Move a piece, Be there | `25_dock.js` | | Done |
| N553 | **Every way in leads to Designs.** A storage idea's card ("This room's ideas") and the floor tap's Add a piece here open the room's Designs card | `08_house_catalogue.js`, `16_cards.js` | | Done |
| N554 | **The site check follows Designs.** The features check opens bedroom 2's Designs card, waits for it to finish drawing before it picks the plant, then opens the floor's own card for the floor step (V6.39 turned main's features check red) | `tools/check_site.py` | | Done |
| N557 | **Bathroom tiles to the ceiling.** The wall behind the bath tiled all the way up (was 200 of 235). The wall by the sink tiled too, up the slope and under the vent to the ceiling | `survey_data.py` (BATH tiles), `model.py` | | Done |
| N555 | **Bedroom 2's radiator moves off the landing wall.** It sat beside bedroom 2's open door (the overlap she saw); now on the wall shared with bedroom 1, 60 wide at x 201–261, next to the bed (clear of the chair-bed, the slat panels and the plan's bed option) | `survey_data.py` (RADIATORS), `model.py`, `measure.py` | | Done |
| N556 | **The air vent's boxing is a rectangle.** Straight sides (the splay gone) and one run from bedroom 2 over the landing wall through the bathroom, no break between them | `model.py` (`vent_box`), `survey_data.py` (VENT) | | Done |






| N558 | **Bedroom 2's door: wall aligned, one switch.** The boiler cupboard's bedroom 2 face on the door frame's edge (was 2 off, a gap strip); the switch on the landing-side trim gone, the one inside right of the frame stays | `survey_data.py` (AIRING, SWITCH_ON_TRIM), `model.py` | | Done |

## 91. Wall joins, paint splits and tile ends (27 Dec 2026)
Emma, 27 Dec: "improve walls and the paint where we have odd connections and splits between walls ... improve kitchen and bathroom
tiles ending in the wrong places". Furniture and layouts stay as they are; every wall, ceiling and floor stays customisable. The
bathroom's newer tiles (the bath wall and the wall by the sink, to the ceiling, 18 Dec) stay: only where a tile run stops is fixed.
Her bathroom photos (24 Dec) are the reference: the window wall tiled to the sill, the box's side tiled to its top, the bath wall tiled
up, the grey tile top meeting white paint on a straight line. Walk of the built house on 27 Dec found (each a row below):
the bathroom's tile runs meet at corners with different depths (0.4 and 0.6 proud) so each end shows a step; the kitchen's splashback
stops at the fridge run's end and by the pipes' corner with a raw edge; the hall's stair wall changes colour at a vertical corner.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N600 | **Wall join list.** Walk every house room's corners (paint to paint, paint to tile, paint to brick, stairwell, dormer cheeks, sloped ceilings) and list each odd join or split here with the room and the fix; fix those that are geometry (a gap, a step, two coats) one row each | `model.py`, `20_4_house_build.js` | | Scanned 27 Dec: see below |
| N601 | **Bathroom tile ends.** One tile depth all round; the bath wall, window wall, box side and sink wall meet corner to corner with no step or gap; the sink wall's top meets the ceiling and the vent box with no strip; the tile top on the box and cheek level, as the photos | `survey_data.py` (BATH tiles), `model.py` | Her 24 Dec photos | Open |
| N602 | **Kitchen tile ends.** The splashback runs corner to corner on both runs (the pipes' corner, the fridge run's end), to the units' undersides and up behind the cooker; its edges return to the wall, not stop in the air | `survey_data.py` (KITCHEN), `model.py` | Her kitchen photos | Done: tiles run to the window wall (was from the corner unit's front) |
| N603 | **Paint splits.** Where one wall shows two shades or a line across it (a wall built of pieces, a corner where two rooms' paints meet) the paint is one colour to the corner; walls stay paintable per wall | `20_4_house_build.js`, `model.py` | | Open |
| N607 | **Bedroom 2's door head.** Emma, 27 Dec: "remove the random bar above bedroom 2's door frame, should match height of all other doors and be in line with each other": the moulded cap (`HEAD_CAP`) is gone | `survey_data.py` | | Done |
| N608 | **Her look is the base.** Emma, 27 Dec, a Share link from her PC at V6.56 ("here's my view now with it all fixed, make this version the base version you open in the site. the future plan look"): her Measure edits go into the model (bedroom 2 and the master door 80 wide, bedroom 2's radiator, the office, the keyboard, the landing mirror), her finishes and chosen designs into the plan's scheme; the "fold in by hand" rows by hand. Camera, time of day and Gardens stay as they are (asked) | `survey_data.py`, `client_finishes.json`, `client_edits.json` | | Part done (her second link, 23:43): the doors (bedroom 2 80 wide, the master's 80, the cupboard's 60 and 10 along), the office monitors and shelf, the landing mirror, all her finishes (`client_finishes.json`) and ticks are in. Her other 29 Measure rows (out from the wall, the lamps, what she took out: chest, print, larder shelves, left in the catalogue) are `house/base_edits.json`, seeded once per device by `seedBase` (08_house_edits.js; a device's own rows win). Her landing floor is carpet_loop once PR 598 is in (set it in `client_finishes.json`). Re-bake agreed with the render thread |
| N603 | **Paint splits.** Where one wall shows two shades or a line across it (a wall built of pieces, a corner where two rooms' paints meet) the paint is one colour to the corner; walls stay paintable per wall | `20_4_house_build.js`, `model.py` | | Done V6.55: same-plane wall pieces merged (kitchen door-side wall, hall, others) |
| N604 | **Bathroom tiles to every wall edge.** Emma, 27 Dec: "bathroom tile also still not all the way up to the wall": the short wall left of the vanity (where the sink wall's tiles stop) is tiled to the corner, and no tile run stops short of a corner, the door frame or the ceiling | `survey_data.py` (BATH), `model.py` | Her photos | Done: the bath wall's and the sink wall's tiles run to the door wall (they stopped 63 and 43 short) |
| N605 | **The bathroom's wall stops at bedroom 2's door frame.** Emma, 18 and 27 Dec: it still sticks out over the doorway; find why PRs 578 to 583 left it, line the wall up with the frame so the whole doorway is clear, the bathroom inside (tiles, vanity, radiator) still fits | `model.py`, `survey_data.py` | | Looked 27 Dec: the pier (x 282.7 to 290.2) and the two door casings meet edge to edge, nothing enters bedroom 2's doorway; waiting on Emma's view or screenshot before moving the pier. Open |
| N606 | **The stair wall's line.** Emma, 27 Dec: the line on the stairs up from the living room where the paint changes shade; one colour all the way up. Find what draws it (the unbaked stairpaint against a baked wall, or two pieces lit differently), look with and without the bake | `20_4_house_build.js`, `model.py` | | Looked 27 Dec: no split in the geometry or the paint (one `stairpaint` surface, same colour); the shade step is the unbaked stair wall against the baked living-room wall, so it needs the bake change in PR 499 (render thread), not a wall change. Open until that lands Done as N611 |

N600 scan, 27 Dec: every wall and ceiling painted a strong colour through the real path (`R3D.setFinishes`), each room looked at, the living
room from inside too. Every house room's walls, ceilings, slopes and the vent's boxing follow their room's paint edge to edge; no wall shows two
shades or a seam; same-material wall boxes overlap only inside corners (hidden). The one surface that does not follow a room is the stair wall
(`stairpaint`): by design the living room's wall carried up the stairs, one colour to the landing, painted from the living room (section 78); left
as it is unless Emma asks. The WC's pale triangle is the four white basin tiles (`tile_w`), by design. No tile end found wrong against her
bathroom photos or the kitchen's; waiting for her to point at spots. No code changed.

## 81. Media wall plan: picture and upscaling; designs (27 Dec 2026)
Emma, 27 Dec: "improve the media wall plan including technical info about upscaling ... improve designs as well". Read as: the media
wall's printed plan (`build_doc.py`, step 13 and the AV buy rows) gets a one-page "Picture and upscaling" chapter (which box scales what,
to what, with the settings to use); and the room Designs cards' weakest entries get better wording and sizes. No furniture moved.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N590 | **Picture and upscaling page.** Per source (PC, Series X, Xbox One/360, PS3, PS2, PS1): what it sends, who scales it (console, RetroTINK-6X CE, the TV), what the TV is sent, and the TV and RetroTINK settings. Cited facts (RetroTINK-6X CE: SCART-only input, 1080p60 default out, 1440p max; LG C6 Game Optimizer, ALLM, VRR, HGiG) go in Sources | `build_doc.py` (`picture_html`, step 13, `OTHER_SOURCES`) | | Done |
| N591 | **The RetroTINK's SCART-only input is in the buy list.** The PS2 component lead needs a YPbPr-to-SCART adapter (or an RGsB SCART lead); the row and its price say so | `build_doc.py` (TRACK) | | Done |
| N592 | **Designs wording.** The boiler cover choices (oak, gloss, chalkboard) had no size; each now says the boiler it goes round (40 × 70 × 30) and the 15 clear below and 2 at the front. The other kitchen, bedroom, office, hall and bathroom choices already give size, price and source; the larder's is with its own thread | `22_kitopts.js` | | Done |
| N593 | **Landing: lidded boxes over the three doors.** A second choice for slot 134: the beer shelf's wall and height, seven lidded boxes (spare bedding, towels, bags) instead of bottles. Default stays nothing | `model.py` (`landing_boxes`), `22_kitopts.js` | | Done |
| N594 | **Bathroom: a round mirror.** A second mirror choice (slot 151), 57 across in a thin black ring on the cabinet's spot (an oak frame was too like the plain one); the plain mirror stays the default | `model.py` (`bath_options`), `22_kitopts.js` | | Done |
| N595 | **Bathroom: ledge and hooks over the bath.** A third choice for slot 152 (60 × 8 oak ledge, basket, three hooks, a towel) beside the glass shelves and the caddy | `model.py` (`bath_options`), `22_kitopts.js` | | Done |
| N570 | **The kitchen plinth at the front of the unit.** Emma (27 Dec 2026): "fix the plinth in the kitchen to be at the front of the unit". The kickboard under each unit (and the tall oven housing's) was set back 5 behind the doors; now its face is flush with the doors' face, on all three runs. Appliances' own kicks unchanged | `model.py` (`kitchen` unit(), `kitchen_cooking` housing) | | Done (this PR) |
| N571 | **Larder design: bins and a store.** Slot 104 "Under the stairs" gains a design: two pull-out bin units (rubbish, recycling) by the door where the soffit is lowest, with a shallow made-to-fit cupboard behind, birch fronts flush with the stair wall (E, standard 2 x 35 L bins) | `model.py` (`kitchen_stores`), `22_kitopts.js` | | Done (this PR) |
| N572 | **Larder design: made-to-fit cupboards.** Slot 104 gains a second design: base cupboards 40 deep with a worktop landing for shopping, open oak shelves over, a slim tall cupboard for the vacuum, mop and ironing board at the back; the way in kept 60 wide and the washer dryer's corner clear (E) | `model.py` (`kitchen_stores`), `22_kitopts.js` | | Done (this PR) |

## 83. Render quality: what looked weakest, room by room (27 Dec 2026)
Emma, 27 Dec: "increase the quality of the render, make better textures" and "the bedroom 1 bed needs fixing with the covers again".
Every room pictured on V6.46 with its light baked. No furniture moved, no new shader, nothing added to the first visit. Not here: wall
joins and tile ends, the kitchen's plinth and larder, load time, the bathroom's radiator (their own threads).

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N580 | **Bedroom 1's covers as one cloth.** N461 stopped the duvet showing through the throw's top but left the covers as five separate boxes and the throw as three: the mattress's piping and gaps show where the top meets the sides, the foot's edge is ragged, the throw's sides hang off it with a dark line. One duvet cloth instead, over the top and down the sides and foot, turned down at the pillows; the throw a second cloth on the same surface. Every bed drawn that way takes it (bedroom 2's bed option, the shops' beds) | `20_4_house_build.js` | | Done |
| N581 | **The picture over bedroom 1's bed is blank.** Its print is drawn 0.2 thick and the model drops anything under 0.2: rounding loses it. Keep an exact 0.2: 17 thin pieces come back (the picture, the porch's trim, the landing options' mirror, the cube unit's handles, the kitchen's fine lines) | `house/model.py` | | Done |
| N582 | **Burnt white wedges at the windows.** The sides and sill of the bedrooms' and office's windows go pure white in hard triangles. Each window's light was tipped 22° at the floor, its foot out in the recess; now flat on the wall's inner face, which also ends the dark slant across the walls and ceiling beside a window | `09_house_views.js` | | Done |
| N583 | **The office chairs and the walking-figure lamp.** The chairs' backs are flat grey facets with no cloth: a woven cloth and smooth shading, their outline and size as they were. The lamp's arms and legs are stepped blocks: smooth limbs; the bar stools' backs too. Same size and place | `20_1`, `08_house_catalogue.js`, `house/model.py` (materials) | | Done |
| N584 | **White ceilings read grey by day.** Bring them up to a soft white in every room alike, the walls as they are. N582 did it: the windows' light now reaches the ceiling, and no other change was needed | `09_house_views.js` | N582 | Done |
| N585 | **The wardrobe's clothes as cloth.** They read as flat card: a weave you can see, drawn in the page (nothing to download), each garment its own colour as now. Everything in the house's cloth wears it. Materials only | `20_1_house_materials.js`, `MATS` | | Done |
| N586 | **The cooker.** A flat black block: glossy enamel, dark oven glass that reflects, matt hotplates in steel rims. Materials only, its parts and size as they are | `20_1`, `MATS` | | Done |
| N587 | **Window frames and sills white, not grey.** By day the frames read mid grey beside white walls; the same soft white in every room, the light as it is. Materials only | `09_house_views.js` (`frameLift`) | N582 | Done |
| N588 | **White doors, linings, skirting and rails read grey-brown.** Biggest on the landing, the halls and bedroom 1: the paint takes the warm bounce's tint and its grain shines in streaks. A satin white, the same in every room; a colour picked for a door stays as picked. Materials only | `20_1_house_materials.js`, `09_house_views.js`, `MATS` | N587 | Done |
| N589 | **The rugs in bedrooms 1 and 2.** Flat colour with a border: bedroom 2's gets rows of tufts, bedroom 1's a plaited jute. Drawn in the page, nothing to download | `20_1_house_materials.js` | | Done |
| N597 | **Sloped ceilings and boxed-in vents darker than the ceiling beside them** (bedroom 2, the office; from the wall joins thread). Only without the baked light (a laptop's own chip, or a test browser): with it they already match. The room's fill stands in for the missing bounce there, a little shade kept | `20_1_house_materials.js` | | Done |
| N598 | **The bathroom's tiles as one tile.** The box end by the vanity and the tiles under the window read brown beside the pale bath wall: the tiles' material was left out of the baked light the painted walls get. Bake them, and let the shaded faces follow the room's mean tile light. No light added or changed, no other room touched | `bake.py` (`SHELL`), `20_4_house_build.js` (`bakeFlat`, `bakePaint`) | N597 | Done |
| N611 | **The stair wall one shade from the living room to the top** (Emma, 27 Dec: "the line on the stairs going up from the living room where paint changes shade"; N606). Not the bake: on a computer's graphics card the wall's upper part took only the house's lights (N303), the room's own wall under it the living room's as well. It now takes both; its thin rim, a dark hairline at the join, isn't drawn. Still painted from the living room. Replaces PR 499's part for this wall | `01_renderer.js` (`ownLights`), `20_4_house_build.js` (`thinEdges`), `model.py` (`stair_wall`) | N550 | Done |
| N596 | **The chalkboard doors.** The doodles repeat like wallpaper and the paint is flecked with white: one drawing a door, wiped chalk dust instead of flecks (no words) | `20_1_house_materials.js` | | Done |

27 Dec, eye-height pass (V6.52): kitchen splashback fixed (N602). Not faults: the hall's pale rectangle over the stair door is the vent grille
(`grille`). The slopes and vent boxing: done (N597). The bathroom's brown
tiles: done (N598). Open (N603): thin vertical lines on the kitchen's door-side wall at
the wall pieces' joins (edge shade at a piece's end); cause not yet fixed.

## 92. Landing and stairs carpet, with the restored pine as a choice (27 Dec 2026)
Emma, 27 Dec, with a photo of the upstairs landing carpet (looped pile, mixed light and dark warm grey, diagonal ribs): "this carpet is on the
upstairs hallway landing area above the living room and the downward stairs to the kitchen, give both options to have the same restored wood
as the entrance hallway too"; "an option of the downward stairs matching the upwards stairs"; "same for going upstairs too". Layouts and
furniture stay; only the floor and tread finish changes, each stays customisable. The new carpet has its own name (`carpet_loop`), drawn in
code (no photo budget); the bedrooms' `carpet_grey` is untouched.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N620 | **The looped carpet.** `carpet_loop`: a drawn, tiling texture (map, normal, roughness) in her photo's colours; the landing and top landing take it as the plan's floor; it and the restored pine (`pine_old`) are choices on every floor card | `build_textures.py`, `textures.json`, `model.py` (MATS), `plan_finishes.json`, `23_finish.js`, `16_cards.js`, `storage_ideas.py` | Her photo | Done (on main, 28 Dec) |
| N621 | **Stairs down to the kitchen.** The flight's treads and risers take a choice: the looped carpet (the default, 28 Dec), grey carpet, restored pine, or the same as the stairs up (oak) | `model.py` (`stairs()`), `23_finish.js` (slot 136 on the landing's card) | | Done (on main, 28 Dec) |
| N622 | **Stairs up from the living room.** The same choices for the flight's treads: oak (as now), the looped carpet, grey carpet, restored pine | `04_living_shell.js`, `23_finish.js` (slot 135) | | Done (on main, 28 Dec) |

## 84. Mirrors, glass and the next materials (28 Dec 2026)
Emma, 27 Dec: "further work on shaders, textures and view of mirrors and through windows and display cases". One PR a topic, looked at on her
saved version once it's the base (N608). No shapes, no new lights, the light as it is; draws, first-load size and frame time within
`tools/perf_budget.json` on phone and PC. The outside keeps no time of day.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N630 | **Mirrors.** Only the hall's and the bathroom's drew their room, blurred round one point (a flat grey from most places); the rest showed a painted sheen. Every mirror (the WC's, the landing's, the living room's, a cabinet's mirror back, a piece added in Edit room) shows its own room, sharp and the right way round as you walk past: the room drawn once round the glass a face a still frame, again when the room or the light changes; no second draw of the house a frame | `09_house_views.js` (`mirrorStep`, `mirrorFind`), `07_suggestions_ideas.js` (`mirGlass`) | | Done |
| N631 | **Through the windows.** The house's clear panes were a pale see-through paint that greyed the view (brown by evening): now next to nothing square on, faint reflections over the view, more at a slant. The living room's window and the frosted panes as they were | `03_materials.js` (`clearGlass`), `20_4_house_build.js` | | Done |
| N632 | **Display cases.** The living room's glass case had a milky veil over its shelves: the same clear glass, so the things on them show in their own colours. The bar's drinking glasses too (they read white) | `07_suggestions_ideas.js`, `05_dining_cabinet.js` | N631 | Done |
| N633 | **The next weakest surfaces**, picked in every room of the client's own version (V6.62): no shapes, same light. (a) the soft shade (GTAO) leaves a pale blotchy fringe round every edge: gone; (b) the green sofa washed out to pale lime: its own green, the weave seen (the purple on its near cushions is the lamp's own light); (c) the bed covers and pillows read as smooth plastic: a cotton weave you can see | `01_renderer.js`, `12_furniture_options.js`, `20_1_house_materials.js` | N630-N632 | Done |
| N634 | **Gardens: trees in front of the fence, more of her garden's details** (Emma, 28 Dec: "back fence of garden in the right place now, put trees in the garden now where they should be infront of the new fence. try to add more of my gardens details. including the front garden"). (a) The back garden's conifer and the end trees stand in the garden, in front of the far fence (they stood 2.2 to 2.4 m out, past it), the lawn ending at them; (b) from her photos and HOUSE.md only: the back's rotary dryer on the lawn (the timber gate in the east fence waits: the RTX draw budget has no room for another piece); the front's low red-brick wall along the lawn's far side, the timber fence and young tree on the strip by the neighbour, the short timber post at the drive's corner, low shrubs along the pavement edge. Gardens off still hides the plants. No furniture or room change | `survey_data.py`, `model.py`, `20_2_house_outside.js`, `04_living_shell.js` | | Built; quick checks green, CI runs the browser ones (version taken at merge) |
| N650 | **The carpet, from her photo.** Emma, 28 Dec: "improve the new carpet texture too". The drawn loops came out blue-grey and blotchy. Now her own photo squared up, its lamp light taken out and made to tile: the real two-tone loops in slanting ribs, about 31 cm a copy, with a relief from the same loops; the landing, both flights' choice, and the treads' rounded front edges; read well close up and from standing height, phone and PC | `build_textures.py` (`carpet_loop`), `model.py`, `20_4_house_build.js` | N620 | Done |
| N651 | **The ceiling over the stairs down** showed round grey smudges. The bake left texels no sample had lit out of its smoothing, and black; now they count as their face's own | `house/bake.py` (`cover`, `smooth`) | | Done |
| N652 | **Wood grain along each piece's length.** Shelf edges, bench tops, drawers and rails had it running across; each wood photo's grain direction is named once and every part's follows its longer side | `20_2_house_outside.js` (`GRAIN_ALONG`), `20_4_house_build.js` (`put`) | | Done |
| N653 | **Bedroom 1's odd triangle under the window** (Emma, 28 Dec). The outside wall's piece runs on past the partition into the office, and its two halves took two rooms' baked light; a piece that crosses rooms is now one light, in every room | `20_4_house_build.js` (`bakeFlat`, `bakePaint`) | N650 | Done |
| N654 | **The smooth-walking check over two machines** (`hitch-speed`: the speed budget; `hitch-walk`: the walk). As one job a slow runner ran past its 40 minutes; both halves still check all they did | `check_site.py`, `checks.py`, `build.yml` | | Done (N666 to N669: every door and cupboard front gone through; the kitchen's empty frame, drawers and the larder's fridge options stay as they are) |
| N665 | **36 shaders built on the spot (main, 28 Dec): the check, not the page.** It gave the warm-up 300 s and stepped into the living room whether or not it was ready; a slow runner, building the 120-odd hidden parts one at a time, was not. Now it waits by the page's own word and fails with the reason if the warm-up never ends; the limit stays 3 | `check_site.py` | | Done |
| N690 | **The gap over the bathroom's sloped ceiling.** Beside the shower pole the roof's timbers showed through a triangle between the slope, the vent's box and the wall; then every sloped room looked over for the same | `model.py` (`roof`) | | Done |
| N691 | **The roof tiles' colour.** Pale and sandy; the client's own street picture shows a dark matt brown. The tile, its ridge and the first flash of colour before the photo loads | `build_textures.py`, `model.py` (MATS) | | Done: its mean halved to a dark matt brown (the gardens thread's N675 is this row) |
| N692 | **Thin pale lines on walls and ceilings** (over doors, across bedroom 2's and the hall's ceilings, round a mirror) where two pieces meet: find what makes each, one fix for all | `model.py`, `20_4_house_build.js` | | Done: a hidden end touching the seam showed through it. Ends against a neighbour of the same material are cut away, edges share every corner on them (`seamsOf`, `splitBox`) |
| N693 | **Speckled shade along edges.** With the lighting thread (N680-N683: whether the live corner shade stays) | `01_renderer.js` | | Theirs |
| N694 | **Both bathrooms as real life** (client, 28 Dec: "improve the bathroom furniture design and textures to be close to real life", "both bathrooms need the upgrades"): from her seven photos, each piece where it is and at its size. Upstairs: the basin's wave front and belly, drawers and doors, the vents' slots, the black waterfall tap, a moulded tub with its black plug at the shower's end, the toilet, the flat rail round to both walls, the curtain in folds, a bar mixer (E: no photo of it). WC: the yellow cistern, pan and basin moulded, the white trap, the mat in one piece. The stone tile's ragged lines and dark grout | `model.py` (`loft`), `20_4_house_build.js`, `build_textures.py` | | Built |
| N695 | **The stairwell down to the kitchen as one wall, one colour** (client, 28 Dec: "downward stairwell to the kitchen still has some shade differences on the paint where they should appear as one wall and one colour"): every wall piece down that flight one light top to bottom, by day and evening, both ways, PC and phone; with the lighting thread's branch (PR 617) in | `20_4_house_build.js` (`bakeFlat`), `bake.py`, `model.py` | N680 | Next, its own PR |

## 95. Every door opens; the WC's radiator out (28 Dec 2026)
Emma, 28 Dec (rows N650 to N655; numbers N640 to N643 are the wall-joins thread's): "backdoor needs a handle and ability to open. same goes for any other unopening doors" and "take rad out of downstairs bathroom" (read as the downstairs WC; the bathroom upstairs keeps its radiator, PR 500). Asked by her, so the furniture freeze doesn't stop it. A door opens the way the others do (tap it, its card, a walk up to it; kept on the device; SHUT list for ones that start shut). Draws stay inside `tools/perf_budget.json`; no new lights.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N650 | **The back door: a handle and it opens.** Find why the leaf (N310) doesn't open for her (tap, card, walk); a lever handle each face (the hall's brass, E), the leaf and frame as they are | `model.py` (`window` leaf), `19_controls.js` if the tap misses it | | Done: it already opened on a tap (card Open it / Shut it, checked in the browser); it had no handle, so a lever each face || Done: it already opened on a tap or a walk up to it (checked); it had no handle, so now a lever each face at the latch edge |
| N651 | **The boiler cupboard's door swings.** Upstairs, chalkboard, shut and fixed (`chalk_doors`): a leaf on its hinge like the kitchen's two, hinged at the landing side, its knob and vents on it | `model.py` (`DOOR_LEAF`, `door_leaves`), `survey_data.py` (`DOOR_HANG`, `CHALK_DOORS`) | | Done: swings out onto the landing, hinged on the bedroom 2 side, shut until tapped; the door is the chalkboard in its white frame from 52 up, a fixed white board under it with a square dark vent, a low hinge on the bathroom side, no handle (her photo); inside, floor clear to the door, two copper pipes and the pump 2.5 up (E sizes) |
| N652 | **The garage door.** The up-and-over is a fixed panel: it lifts up under the soffit on a tap, with a handle, and its card says Open or Shut | `model.py` (`_door_leaf`), `19_controls.js` | | Done: a part hinged at its head, tap lifts it under the garage ceiling, tap only, with a pull handle |
| N653 | **The WC's radiator out.** Gone from the downstairs WC (item, Measure row, any saved edit); the shelf and basin stay | `model.py` (`radiators`), `survey_data.py` (`RADIATORS`), `measure.py` | | Done |
| N654 | **The rest, found by going through every door.** Each door and cupboard door in the house listed with whether it opens (the kitchen's empty frame is her photo's: left). Built-in cupboard doors (the master's wardrobes, the kitchen's units): only if they open within the draws budget; else listed here for her to choose | `REAL_PLAN.md`, then the pieces | N650 to N652 | Open |
| N655 | **Toilet signs on the bathroom door (round heads, a flared dress, one thin line round each shape).** Emma, 28 Dec: the markers on her bathroom door, a woman over a man, "just black outline metal, no middle": black outlines, open middles, centred in the upper door on the landing face, swinging with the door | `model.py` (`door_leaves`) | | Done |
## 96. The kitchen's cupboard doors open (28 Dec 2026)
Emma, 28 Dec: "any other unopening doors". Split from section 95 (PR 606, the room, back, garage and boiler cupboard doors). Each cupboard door is a hinged part like the room doors (a tap opens it, tap only, not kept), its unit hollow with a plain inside (sides, back, floor, a shelf) so an open door shows a cupboard, not a block. Shut, a door adds no draws beyond the house's own join; measured in the kitchen view: 171 draws shut and 171 with all 14 open.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N656 | **The kitchen's base and wall cupboard doors.** The five door-and-drawer base units' doors and the eight wall cupboards' doors (14 parts), the inside of each unit built (the sink unit's without a shelf). Fridge, washer, dishwasher and the drawers stay fixed | `model.py` (`kitchen`: `cab_door`, `cab_hollow`), `14_views_walk.js` (`shutDoor`) | | Done (V6.65) |
| N657 | **Bedroom 1's wardrobe doors.** The plan's wardrobes are frames with no doors (her words), so nothing to open there; the Designs option "White doors on the wardrobes" (two hinged doors a frame) is four parts now, hinged at the frame's outer edges, swinging out into the room (tap only); the frames' insides behind them are built already | `model.py` (`bed1_options`) | N656 | Done (V6.69) |
| N666 | **The fridge-freezer, washing machine and dishwasher doors open.** Emma, 28 Dec: "any other unopening doors" (N654 left these three, as doors not drawers). The kitchen's fridge: its freezer and fridge doors, each a part hinged at its low-x edge, the cabinet behind a white lining with shelves; the washer: its round chrome-and-glass door hinged at its side, the drum's dark opening behind; the dishwasher: a drop-down door hinged at the foot, a plain tub behind. Tap only (SHUT, `door.cab_`), no new materials, parts at rest join the house. The larder's fridge options stay fixed (the larder thread's). Built on the join of PR 611 (draws) | `model.py` (`kitchen`, `fridge_freezer`) | N656, PR 611 | Done (V6.73) |
| N667 | **The boiler cupboard's door at the front, the chalkboard edge to edge.** Emma, 28 Dec: the door is "inset into the frame when it should sit at the front like other doors"; the chalkboard "is the whole of the upper door so there's no outline of the bottom wood around it". The leaf, the fixed lower board (vent) and the hinges move 7 out to the landing face (the hinge pivot with them); the chalk covers the upper leaf edge to edge. The garage door's 9 reveal cut to 4 (same fault). Against her photo | `model.py` (`door_leaves`, `_door_leaf`) | N651 | Done (V6.74) |
| N668 | **One more round on doors, in her own version.** Walk every door and cupboard front (room doors, the back and front doors, the garage, the store and cupboard chalkboard doors, the kitchen's, the appliances', the Designs option doors): fix any that sits wrong in its frame, clips when open, or has a handle, hinge or finish that isn't believable. Found by sweeping every room door's open leaf against the house file's pieces: bedroom 2's door opened to 90° 0.4 into its radiator, so it now opens to 95° (clear); the rest of the hits are Designs options (the larder bins, the cat home, bedroom wardrobes and beds) and the bath's own stop. The store's lever stays (her photo shows a small latch handle). Not the layout, the kitchen cat cupboard (larder thread) or the bathroom furniture (textures thread) | `model.py`, `survey_data.py` (`DOOR_HANG`) | N667 | Done (V6.77) |
| N669 | **Bedroom 2's door back to 90°.** Emma, 28 Dec: at 95° (N668) it "opens too far, merging into the wall for the boiler cupboard". The N668 radiator clip was in the clean house; in her own base the radiator is moved (`house/base_edits.json`: along 35, out 32), so 90° clips nothing. Every door's free end swept at its open angle sits inside the room it opens to (13 doors checked, handle 6 past the leaf) | `survey_data.py` (`DOOR_HANG`) | N668 | Done (V6.81) |

## 97. Her kitchen door and switch as the base; the page errors; the rest of her saved edits (28 Dec 2026)
Emma, 28 Dec 17:15, a Share link from her PC at V6.79: "ive adjusted the kitchen door size and the switch in my version can you see that? make a plan to put this in". Read from her link (values, not instructions): `kitchen_door` w 80.4 and along 178.5, `switch.kitchen_door.kitchen` along 155.9, all saved at 17:14. `along` counts from the back wall (z -309): the same law as her bedroom 2 door row already in `house/base_edits.json` (278.5 = -30.5 + 309), so the door is z -130.5 to -50.1 (now -115.5 to -52.1, 63.4 wide).

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N710 | **Her kitchen door and switch are the base.** The kitchen door 80.4 wide from z -130.5 to -50.1 (`FIT_DOORS["kitchen_door"]`, source "the client, in the app, 28 Dec"), the switch 155.9 along (its row into `house/base_edits.json` or `client_edits.json`, as N608 did for the rest). Then everything that hangs off the door follows: the leaf, frame (architrave both faces), opening and the wall pieces round it, skirting and thresholds, the handle both sides, the hinge side and swing (it must stop clear of the units, the worktop's end and the walls: sweep it as N668 did), the switch clear of the frame and at its height, and the hall side (the stairs landing) matching. The kitchen's own door frame has no door (her words) unless she says otherwise: check the leaf is still wanted before drawing one wider. Looked at open and shut in the kitchen and from the landing | `survey_data.py`, `base_edits.json`, `model.py` (`door_leaves`, `switches`) | N608 | Done, V6.85 (door 80.4 wide, z -130.5 to -50.1; the breakfast bar 15 shorter to meet its frame; the switch 155.9 along) |
| N711 | **The page errors in her link.** Her link at V6.79 on a PC reports `err 8` (R3D.perf: 8 page errors; draws 219, shaders 131, kitchen view). Find them: open the build at her Share state (the saved edits in `house/base_edits.json` plus the saved ones above), read the console, fix each cause, add a check that fails on a page error in the base view. Shaders 131 against a budget of 60 first-picture is a separate question: it is the count in the kitchen view after the warm-up, not the first picture; confirm | `check_site.py`, `room3d/*.js` | | Open |
| N712 | **Mirrors reflect only when clicked (Emma, 28 Dec, 16:28): already built as N690 in draft PR 626 (on PR 617), with the mirror's edge speckle as N692.** Nothing to start: finish and ship PR 626 after 617 (its N690/N692 clash with PR 620's N690/N692: renumber one side) | `room3d/` mirror probe | PR 617 | In PR 626 |
| N713 | **Her other saved edits go in the base too (Emma, 28 Dec 17:17: "do all my changes").** The guitars out -17 (`kopt.bed2.door.guitars`), the WC toilet along 17.9, the WC mat along 16.9 / out -7: into `house/base_edits.json` with N710 in one small PR (as PR 597 did for the rest). Not the larder bags (along 106.8 / out 75 / turn 3): the larder thread is replacing that layout in PR 625 | `base_edits.json` | N710 | Done, V6.85 (with N710; the larder bags left to PR 625) |

## 28 Dec 2026: the pipe box, the larder's fridge and bags, the cat cupboard
Emma (28 Dec): "above kitchen window i have a clad box across the ceiling on the wall to cover pipes ... connect with the pipes on the right side of the window down the side of the cupboard"; "increase larder design options with better ways to incorporate the fridge freezer and more storage, possibly for my canvas recycling bags white and blue"; "making the other cupboard that isnt the larder into a cat home for my 2 cats ... as an option"; "an air vent on the side that looks towards the back door, its big enough for them to climb through and it no longer has a cover". The council's published bag size: 50 litre white and 50 litre blue reusable bags (its waste requirements for new developments, 2.5); the bags' folded size is not published (E). No council or place names in the repo (privacy).
| N660 | **The clad pipe box over the kitchen window.** A boxed run along the back wall at ceiling level, from the corner's pipes over the window to the tap side (x 0 to 232, 12 tall, 8 deep, painted as the ceiling so Look can recolour it). Base house, not a choice | `model.py` (`kitchen`) | | Done (this PR) |
| N661 | **The fridge-freezer built in, in the larder.** A third fridge choice: in the larder's back corner inside a gloss housing (side panels, a cupboard over, a shelf beside), the same fridge and socket | `model.py` (`kopt.fridge.housing`), `22_kitchen.js` (`KIT_FRIDGE`, picks, hidden) | | Done (this PR) |
| N662 | **Recycling bags and more storage in the larder.** Two more choices for Under the stairs: the bag store (two frames for the 50 L white and blue bags, a bin, shelves over, E sizes) and the full store (bag frames, base cupboards, tall cupboard and shelves) | `survey_data.py` (`LARDER`), `model.py`, `22_kitopts.js` | | Done (this PR) |
| N663 | **The cat home (an option).** The second cupboard (the cleaning cupboard, 100 deep by 60 wide) as a sensory home for two cats, off until picked (Designs card, kitchen). No litter or food in it (too small; Emma's cats keep those elsewhere). Climbing: a stair of five shelves 38 apart (25 deep transit, 40 deep lounges), a sisal tree (85 tall, 30 base), two 85 scratcher boards, a hideaway cube, a lookout lounge by the door's high grille. Sensory: sisal, carpet and faux fur, a corner dome bed, a floor tunnel, cat grass, a bell and a ball on cords, a feather wand, a warm strip finish (no new light). The vent hole becomes a framed arch. Sources, read 28 Dec 2026: CatsPlay *Cat Wall Shelves* guide (30 to 45 cm between surfaces, 25 and 45 cm shelf depths, studs, 19 mm wood, 23 kg rated, no dead ends); Toronto Humane Society *Vertical Space for Cats* and *Sensory Enrichment Tips*; Catster *Best Tall Cat Scratching Posts* (80 to 85 cm posts, a big base). Estimates: 38 steps, the 40 lounge depth, all positions | `survey_data.py` (`CAT_HOME`), `model.py` (`kopt.cat.*`), `22_kitopts.js` (slot 190) | | Done (this PR) |
| N664 | **The cupboard's open vent.** The air vent hole in the cupboard's wall that faces the back door, its cover gone: an open hole the cats use as their way in (size E, 25 × 25) | `survey_data.py`, `model.py` | | Done (this PR) |
| N670 | **The cat way in, central and at floor level** (Emma, 28 Dec, later: "the hole on the side is more central on the wall on the floor for them to get in and out"). The vent hole moves to the middle of the cupboard's kitchen-side wall, starting at the floor (about 26 wide by 31 tall, E), with the arch kept. A clear lobby (about 30 deep) inside it in every cat design. | `survey_data.py` WALL_HOLES, `model.py` | 614 | Done (this PR) |
| N671 | **Better cat designs, three layouts.** The cat home is re-planned round the new way in (stair of shelves with the tree moved to the west corner), and two clearly different layouts are added to the cupboard's Designs card: a tall tree with ledges, and cosy dens (a bench with den cubes and soft shelves). Each in sisal, carpet, wood, soft beds and warm colour, for 2 cats, no litter or food. Option only, off by default. | `model.py`, `22_kitopts.js`, `survey_data.py` | 614 | Done (this PR) |
| N672 | **Seen from inside and from the kitchen** before publishing: a picture of each design from inside the cupboard and from the kitchen, at PC and phone size. | project files | 614 | Done (this PR) |
| N680 | **The larder's and the cupboard's designs on their own room cards** (Emma, 28 Dec: "the larder still needs the new designs i asked for too. i cant find them in the room menu"). Cause: the Store's and the Cupboard's Designs cards held only rug, plant and shop ideas; the larder choices (shelves, pull-outs, bins, made-to-fit, bag bays, bags and bin and tall cupboard, and the fridge built in) and the cat designs lived only on the Kitchen's card, and with her base removing the larder shelves there was nothing to tap. Fix: the Store's Designs card shows "The larder (under the stairs)" and the fridge, the Cupboard's shows "The cupboard", each with a picture-icon and a plain name; the Kitchen card keeps them too. | `22_kitopts.js`, `22_kitchen.js`, `25_dock.js` | 618 | Done (this PR) |
| N681 | **Cat cupboard, every layout up a level.** Each of the three layouts gets a pet-safe heater (a low-wattage thermostatic wall panel, cable covered and out of reach; E, a real one needs a suitable supply and ventilation), a light (a soft warm fitting), two proper beds, varied climbing and play apparatus, and several scratching areas, keeping the way in and the lobby clear. | `model.py`, `survey_data.py`, `22_kitopts.js` | 621 | Done (this PR) |
| N682 | **Looked at from inside at cat height** before shipping: a test camera in a local build (not shipped) to see each layout from inside the cupboard. | scratch | 621 | Done (this PR): the render call is overridden in a test page so the camera stays at the set spot; not shipped |

## 93. Paint glitches, stair curtain, front door switch (28 Dec 2026)

Emma, 28 Dec: "bedroom 1 paint right below window is different to the wall, triangle near floor. overlapping and glitching paint in bedroom 2 also (picture: the sloped ceiling meeting the window wall, tan strips over the pale wall). stop the curtain in the living room on the staircase clipping through the bannister when opened up. light switch near the front door needs raising higher to not clip with the wall decor." Each fault is found at its cause, then the same fault is looked for in the other rooms (slopes and window reveals, every curtain position, every switch and socket against decor). No furniture moves.

| Row | What | Owns | PR | Status |
|---|---|---|---|---|
| N640 | **Bedroom 2's paint overlap.** The strips where the slope meets the window wall (her picture); find the overlapping pieces, then scan every sloped room's window wall and reveals | `model.py` | | Done (V6.64): the cheek plaster no longer shares the slope underside's plane |
| N641 | **Bedroom 1's paint triangle** low under its window, different from the wall | `model.py` | | Done in N653. the dark wedge under the window is the baked light and shade (diagonal sun shadow), not a paint box; no paint piece overlaps there |
| N642 | **Stair curtain through the bannister** at every open position | the curtain code, `model.py` | | Done: open pleats were 8.3 deep against 4 cm of clearance; now 20% deeper at most (3.8), so none at any position |
| N643 | **Front door switch** raised clear of the wall decor; then every switch and socket against decor | `survey_data.py`, `model.py` | | Done: every switch now 123 up, above the shaker panelling rail (120) |
| N673 | **Gardens, round 2** (Emma, 28 Dec: "continue", then "my front drive has no fence between me and the right side"). (a) The timber gate in the east fence by the house, built into that fence's own mesh (no new draw); (b) the front matched to her street picture (never stored): the fence and post between the drive and the right-hand neighbour out (there is none), the young tree and the placeholder cone out, a brick pier at each end of the low wall; the neighbour's brown gate shows in the gap. The pavement shrubs out too (none in her picture); the lawn strip right of the drive stays (E). Roof tiles look paler than her picture's dark brown: for the textures thread | `04_living_shell.js`, `20_4_house_build.js`, `survey_data.py`, `model.py` | | Built; PR to merge after 611 |
| N674 | **Seeing out of the windows** (Emma, 28 Dec: "still cant see out the bathroom window upstairs, or the living room"). Find the one cause shared by the windows, then check every window: standing inside at PC size, the site as it first opens (Gardens off) and Gardens on, then phone. Each window clear glass with a real view; no layout change | `20_4_house_build.js`, `11_lights.js`, `09_house_views.js`, `03_materials.js` | N631 | Done (V6.76): the site opens in the evening, where the windows were a flat dark dusk (the living room's plain plane, a 68% dark veil elsewhere): now the modelled outside shows through a lighter dusk veil (40%) in every room; the upstairs bathroom's and the WC's panes were frosted (0.97 opaque): now clear |
| N675 | **Roof tiles in the dark brown** of her street picture (picture not stored: dark chocolate brown, matt). The textures thread has it in hand | `survey_data.py` / roof material | | Textures thread |
| N676 | **The outside's finishes** matched to her pictures, no layout change: brick, porch, front door, garage door, paving, grass | `model.py`, `20_2_house_outside.js`, materials | N674 | Done (this PR): from her street picture (not stored), colours only: the brick a deeper red-brown, the front door white (it read grey in the porch's shade), the pavement dark grey tarmac (the block paving in her picture is the neighbour's drive). Already as her picture: white pediment porch, terracotta step, white ribbed garage door, white frames. Left: the window bars (Georgian), the lawn's length | |
| N677 | **The outside's surfaces, round 2** (coordinator, 28 Dec, from her street picture): brick with courses, mortar and colour variation; grass with depth; the drive's and pavement's texture; the garage door's ribs and shine; white Georgian bars on the front windows that leave the view from inside clear. No photos added (the photo budget is full): drawn textures, same materials, so no new draws or shaders | `20_1_house_materials.js`, `model.py`, `03_materials.js` | N676 | Open |
| N730 | **Outside follow-up, part 1: the pavement** (28 Dec): the pavement in front of the plot was the pale paving slabs because `20_4_house_build.js` draws the front's ground pieces by colour (`TK` maps `#c9c5bd` to paving); now `#5b5b5e`, the road's dark grey tarmac, as her picture (not stored). The model's own pavement box (`model.py`, `o.box("paving"...)` near the drive's levels) is not what shows | `20_4_house_build.js` | N677 | Done (PR 624) |
| N731 | **The front door reads grey-blue in the porch's shade.** The leaf is white painted timber (`door_out` now maps to `joinery`) but it still renders grey-blue under the porch. Cause not found: probably the evening's blue ambient light in the porch's shadow (the lighting thread's PR 617 takes that cast off indoor walls near windows). Next: look again once 617 is merged, in the day and evening views, standing at the front; if it still shows, lift the porch recess's ambient or give the leaf a faint emissive | `20_1_house_materials.js`, `model.py` (`porch`, `door_out`), the lighting files | N677 | Open |
| N732 | **Grass with depth** (the picture's long, uneven lawn). The lawn is one photo (`lawn` in `20_1_house_materials.js`, `map.userData.grass`); next: a second slower tone and a faint blade relief in the same material (no new photo: the photo budget is full, no new draw or shader) | `20_1_house_materials.js`, `11_lights.js` (the ground's `lawn` quads) | N677 | Open |
| N733 | **The drive's texture** (the picture's drive is hidden by the grass and a car; the model's is smooth pale grey). Next: the `concrete` photo's weathering, a tyre-wear tint and a crack or two, drawn on the existing material, no new photo | `20_1_house_materials.js` (`weather` for concrete), `03_materials.js` | N677 | Open |

## 97. Light that holds still and falls naturally (28 Dec 2026)
Emma, 28 Dec: "make lighting and reflections of light feel more natural, lighting, lamps and more should not adjust and change in my vision
as i move around". Measured first: the same spots of each room pictured from one eye turned, tilted and moved. With the whole house lit (N299)
the lamps themselves hold; what moved is below. No furniture, no light added or taken away, the same warm level.

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N680 | **No camera glow.** The bloom pass spread what was brightest on screen over the rest: the kitchen's dark splashback and walls went brown and back as a ceiling light entered or left the view (a third of the picture by more than 6 levels of 255 on a tilt; none without it). Out, live and in saved pictures; every bulb, lamp and LED keeps its own glow (N345, N346, N348) | `01_renderer.js`, `12_furniture_options.js`, `17_render_loop.js`, `18_caption_hd.js` | | Done (28 Dec) |
| N681 | **Lamp reflections as a lamp's, not a point's.** Each lamp was a point with no size, so TVs, worktops and the splashback held a hard bright disc that slid as you walked; and with no shadows a lamp shone in the next room's gloss through the wall. A highlight now takes the lamp's size (wider, softer, dimmer) and stays in the lamp's own room | `01_renderer.js` (`softLamps`) | | Done (28 Dec) |
| N682 | **The soft shade steady.** A phone dropped it as you moved and put it back a quarter second after you stopped: a phone now keeps the drawn edge shade always. On a PC the live shade shifts at edges as you turn: about half as strong, over the drawn edge shade, which no longer goes | `01_renderer.js`, `20_3_house_shade.js` | N680 | Done (28 Dec) |
| N683 | **The kitchen's battens light the ceiling evenly.** Their light sat 12 cm under the ceiling: a burnt white spot in the middle of each. Lower, so the ceiling is lit softly along them; the same light in the room | `09_house_views.js` | | Done (28 Dec) |
| N684 | **Less blue from the windows by evening.** The dusk through the windows was a strong blue light: a purple living room ceiling and cold patches on the bathroom's cream walls. Less and greyer; the evening's fill warm. The rooms' ceilings stay white (Emma, 17 Dec) | `12_furniture_options.js` (`DUSK`), `09_house_views.js` | | Done (28 Dec) |
| N685 | **Nothing switches on as you walk in** (Emma, 28 Dec: "make living room lighting and all lamps and LEDs look the same from when in another room as it does when walking in, it looks like some lights switch on as i walk in, this should not happen"). Same spot, seen from the hall and as if inside: a phone changed 83% of the evening doorway (4 stand-in lights for the room's own 22), a PC 43% (the door dark then pale, the garden and the sun's patches only from inside). Now one set of lights in every view on a phone too, each room's pieces lit by their own; one door leaf; the window's outside and the sun the same from the hall. Under 1.5% on both. Every other door checked: PC steady; a phone holds eight house lights (six left the office's lamp off from the landing) and one fixed shadow lamp | `01_renderer.js` (`lightIn`, `ownLights`), `09_house_views.js` (`placeRoomLights`, `livSunCut`), `11_lights.js`, `12_furniture_options.js`, `16_cards.js`, `19_controls.js` (`livDoorPose`), `20_5_go.js` | N680 | Done (28 Dec) |
| N691 | **A check no longer stops on a picture.** CI's taps and site checks failed on main and three branches on 28 Dec: Chromium without a graphics card gave no screenshot in 2 to 5 minutes. Those pictures are for people, no check reads them: now a minute each, then a line in the log and on with the check | `pw.py` (`shot`), `check_site.py`, `taptest.py` | | Done (28 Dec) |

## 98. The walk's hitch from the hall's garden view (28 Dec 2026)

| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N750 | **No shader built mid-walk in the hall.** Since N685 the hall shows the living room's garden through its open door (11 liv), but the hall's warm-up only asked for what showed, so the garden's concrete built its shader on the walk (CI hitch-walk red on main from V6.84). The hall's warm-up now asks for the garden's ground in the hall's cuts too | `14_views_walk.js` (warmAt) | | Done (28 Dec) |

## 99. More made-to-fit designs: furniture and storage that hold and show more (28 Dec 2026)
Emma (28 Dec): "improve and expand designs. making bespoke when needed with designs more furniture and storage solutions that allow for more things to be stored or displayed as well as still keep the designs we discussed". An exception to the furniture freeze for NEW CHOICES only: every new piece is an option on its room's Designs card (made to fit, off by default). The base house (her own version), the media wall, the larder, the cat cupboard, the beer shelf, the projector and bedroom 1's storage stay as they are. Each piece is drawn to its place's size (`house/places.py`), costed from cited prices (`bespoke.py`), clear of doors, windows and radiators, with room left to walk.
| Row | What | Files | Needs | State |
|---|---|---|---|---|
| N700 | **More than one made-to-fit piece a place.** `bespoke.py` gives a place one piece; add `EXTRA` (place, type) so a place can offer several (ids `mf_<place>_<type>`), each its own line on the Designs card | `house/bespoke.py` | | Built |
| N701 | **Full-height joinery.** Floor-to-ceiling oak cupboard (doors below, open shelves and books above) for the landing's 80 and 60 wide places and the master's door-side place; a lit glass display cabinet (glazed doors, a lit shelf, her knick-knacks) for the landing; sizes from each place | `bespoke.py`, `08_house_catalogue.js` | N700 | Built |
| N702 | **A tall pantry for the kitchen** (70 × 60 × 210 place): slim shelves with baskets and a tray rail; **a workshop wall for the garage** (220 wide place): pegboard, deep shelves, bins; **boot bench and hall bench with drawers** for the hall and store | `bespoke.py`, `08_house_catalogue.js` | N700 | Built |
| N703 | **Looked at** from standing height in each room at PC and phone size; fixes to clearances; plan, STATE and the shop pages' counts updated | project files | N701, N702 | Done in part (28 Dec): all four draw in the built site with no error (`gallery.py --catalogue`); a place's own piece stays first, so each room's Made to fit set-up is as before. Standing in each room: hers to look at |
| N704 | **Next round: see section 100** (window seats, bed-head, eaves, living room, bedrooms 1 and 2, office). Needs new places in `places.py` first | `places.py` | N703 | Planned, rows in section 98 |

## 100. Next round of made-to-fit designs: planned, not built (28 Dec 2026)
For the next team. Same rules as section 99: options only on each room's Designs card, off by default, her base version and every existing design untouched, no layout change. Bathrooms are with the textures thread and the larder and cat cupboard with the kitchen/larder thread: not here. Bedroom 1 is `master`, the office is `bed3`. Sizes in cm, from `house/survey_data.py` windows and the room boxes; **E = check the piece clears the bed, desk, doors and radiators in the model (`places.py` + `check_model.py`) before building**. How: add the place to `house/places.py` (a `_nooks`-style entry with its box, back wall and kinds), a `TYPES` row and an `EXTRA` (place, type) in `house/bespoke.py`, a builder `mf_*` in `08_house_catalogue.js` (boxes only, existing materials, no new shader), then `python3 house/bespoke.py` and `tools/checks.py --quick`.
| Row | Room | What it holds | Size and place | Files | State |
|---|---|---|---|---|---|
| N740 | Bedroom 1 | **Window seat with drawers**: cushion seat on oak drawers and a lid bay; blankets, spare bedding, shoe boxes | master window x 41 to 204 (163 wide), sill 90, front wall z 499; seat 160 × 40 × 45 high; clear of the curtain track (E) | `places.py`, `bespoke.py`, `08_house_catalogue.js` | Planned |
| N741 | Bedroom 1 | **Bed-head storage**: a shallow bridge of cupboards over the headboard with a lit shelf each side; books, a lamp, keepsakes | over the bed's head wall, width of the bed plus 2 bedsides (E, read from the model), 30 deep, 45 high, bottom at 140; clear of the sloping ceiling (E) | same | Planned |
| N742 | Bedroom 2 (music room) | **Window seat with record bays**: LP bays under a cushion seat, her records face-out on a ledge each side | dormer window x 112 to 262 (150 wide), sill 90, side n; seat 148 × 38 × 45; LP bay inside 34 × 33 (sleeve 31.4) so about 4 bays, 50 LPs a bay; clear of the radiator and door swing (E) | same | Planned |
| N743 | Bedroom 2 | **Eaves cupboards** behind the low wall: shut doors on runners so the Kallax need not move; spare bedding, amps, boxes | behind the low wall: 98 wide, 90 deep, 43 to 150 high (STORAGE.md, 848 litres); two doors 49 wide | same | Planned |
| N744 | Bedroom 3 (office) | **Corner display tower and a slim printer cupboard**: lit shelves for her knick-knacks; a closed cupboard for paper and cables | office_low place 36 × 30 × 108 for the tower; under-window cupboard only if the radiator (x 323 to 408, y 15 to 65) allows, else none | same | Planned |
| N745 | Living room | **Window seat with storage** under the living window, only as an option beside the finished media wall: games, throws, toys | window x 73 to 308 (235 wide), sill 88, back wall; seat 150 to 230 wide × 35 deep × 45 high (E: the sofa and the radiator decide the width) | same | Planned |
| N746 | Every room above | **Seen from standing height** at PC and phone size, before and after pictures in the project files; counts in `STATE.md` | project files | N740 to N745 | Planned |
