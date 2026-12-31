# State: what's true now

**29 Dec 2026 (end of the day):** main is V7.07 and live. Release 1 (PR 666: garage, office, blinds, bin cupboards, surfaces, photo queue, upstairs bathroom) and release 2 (PR 663: one menu with a tab a room, with the larder, litter trays and cat homes) are open; see `docs/HANDOVER.md` for the next step of each.

Kept current by each row's PR (its feature's lines changed, not appended), under 150 lines, a line a feature. What happened when is in `docs/HISTORY.md`;
where each feature's code lives and what the threads learned is in `docs/NOTES.md`. The client's rules: `CLAUDE.md`.

**Version:** in `VERSION` (each version's line: `docs/HISTORY.md`; only `tools/ship.py` writes them).
Earlier versions: `docs/HISTORY.md`. The version shows faintly by "Home Plan" top left and in Plan as a refresh button ("V4.129 ↻"): on the home-screen app, tap it to get the newest.

**Work from:** `docs/HANDOVER.md`, then `docs/REAL_PLAN.md`'s open rows.

- **28 Dec paint, curtain, switch (N640-N643):** bedroom 2's slope strip fixed (cheek plaster off the slope plane); stair curtain pleats stay clear of the bannister; every light switch 123 up, clear of the hall panelling. Bedroom 1's wedge under its window is baked shade (textures thread).

## Where it lives
- **The site:** https://emmachilds98-wq.github.io/Demma-Home/, built and published by `.github/workflows/build.yml` on every push to
  `main` (about 30 minutes). `plan.html` is a step to it for old links. A `v*` tag puts that version's PDFs on a Release.
- **No claude.ai copy** (4 Nov): Measure keeps rows on the device and Send makes a link (`tools/pull_edits.py --link`). The old repo
  `DIY` (rounds 1–82) is read-only.

## Handover: kitchen, larder, cat homes (PR 661, 29 Dec 2026)
Built: PRs 652 and 649 merged in; larder litter drawer (slot 196) and hall litter benches (slot 148) on their Designs cards (a choice's 7th item lists what it hides); home and dens cat layouts carry the heated pad. Left: before/after pictures (none taken; `R3D.set({aim:{eye,at,fov}})` with `THREE_LOCAL` works for shooting), the pull-out basket pantry and split larder (N821), CI not yet run. Estimates unconfirmed: cat hole 26 x 28, pipe box 8 x 12, bags 36 x 25 x 55, socket 175 up.
- The larder under the stairs (N920, 29 Dec): her plan is the made-to-fit cupboards (slot 104 custom); every stair-wall design stands 36 back under the flight, stepped to the soffit (`model._UnderSlope`); the beige patch on the larder fridge is its water dispenser. The lower landing has a slim oak shoe cabinet design (N927, slot 170). Every cat cupboard layout has her bowls (N923, `cat_feed`: raised feeder, tray and fountain, mat). Boiler covers: also sage Shaker doors and oak with spice rails (N924). The WC: also an oak roll cubby, an oak-framed mirror with a ledge, oak slat panelling (N926).

## Build, check, round
```bash
npm ci && python3 -m pip install -r media-wall/requirements.txt   # three.js and esbuild; Playwright 1.63.0 for the browser checks
python3 tools/build.py            # everything into _site/ (about 3 min; --fast keeps the renders and PDFs)
python3 tools/checks.py           # every check, one verdict (--quick: no browser; lean: nothing unused). Paste its lines in the PR.
python3 tools/round.py "words"    # a client round: version up, pull their numbers, build, check, HISTORY
python3 tools/pull_edits.py --link URL   # the client's numbers and ticks from a Send link
python3 house/privacy_check.py    # before every commit
```
In a sandbox that can't reach jsDelivr set `THREE_LOCAL` to `node_modules/three` (after `npm ci`) and
`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers` (`docs/NOTES.md` section 1).

## What's where
| Path | What |
|---|---|
| `media-wall/src/` | The site: `build_viewer.py` (the page, the sheets, offline, icons), `page.css`, `room3d_page.py` (the dock, its panels, the stickers), `room3d/` (the 3D in 28 parts joined by `room3d_src.py`), `measure.js`; the living room's project (`geometry.py`, `fit.py` with every source, `build_doc.py` the PDFs, `clash.py`) |
| `house/` | `survey_data.py` (sizes, sourced) → `model.py` (geometry, `MATS`) → `export_house.py` (the house file); `measure.py` (guesses: Measure's rows); `textures/` (made here or CC0); `HOUSE.md`, `EVIDENCE.md`, `SURVEY.md` |
| `media-wall/inputs/` | The client's photos and plans (EXIF stripped) |
| The 3D's comments | No version tags (history is in `HISTORY.md` and git; `lean` fails a new one); the device keeps things only through `store` in `00_setup.js` |
| `tools/` | `build.py`, `checks.py`, `check_site.py`, `gallery.py` (every room's shot), `compare.py` and `camfit.py` (photos beside the 3D), `pull_edits.py`, `round.py` |
| `docs/` | `HANDOVER.md` (start here), `REAL_PLAN.md` (the open rows), this file, `NOTES.md`, `DECISIONS.md`, `DESIGN.md`, `HISTORY.md`; `archive/` the old plans |
| `_site/` (built, never committed) | `index.html`, `sheet.<plan|build|buy|ideas>.<hash>.html` and `sheetjs.<hash>.json` (N326), `sw.js`, `version.txt`, `three.<hash>.js`, `addon.<name>.<hash>.js` (KTX2 loader, the area lights' tables: fetched only when used), `tex/` (a photo a file), `data/`, the PDFs |

## The site now

- Her saved edits (27 Dec, two Share links from her PC) are the base: doors 80 wide, the cupboard door 60, her finishes in `house/client_finishes.json`. Bedroom 2's door has no cap over its head (N607). The rest of her moves: REAL_PLAN N608.
- Walls and tiles (27 Dec, V6.55 on): same-plane wall paint pieces are merged into slabs, so no seam lines; the kitchen's metro tiles run to the window wall; the bathroom's bath-wall and sink-wall tiles run to the door wall. Open: the bathroom wall at bedroom 2's door and the stair wall's bake step (REAL_PLAN N605, N606).
- Walls and tiles (27 Dec, V6.55 on): same-plane wall paint pieces are merged into slabs, so no seam lines; the kitchen's metro tiles run to the window wall; the bathroom's bath-wall and sink-wall tiles run to the door wall. The bathroom's wall tiles (`stone`) take the baked light as the walls do and its shaded faces follow the room's mean tile light (N598); the stair wall takes the living room's lights and the house's, one shade to the landing (N611). Open: the bathroom wall at bedroom 2's door (REAL_PLAN N605).
- Landing and stairs (27 Dec, PR open, N620-N622): the landing's plan floor is her looped carpet, made from Emma's own photo (`carpet_loop`, N650); the landing's floor card also offers it and the restored pine, and two tray rows pick each flight's treads (down to the kitchen: grey carpet, looped, pine, oak; up from the living room: oak, looped, grey, pine). Slots 135/136 on `landing`.
- Speed (29 Dec, N870 to N873): the photos no longer queue behind the warm-up, a swinging door doesn't restart the mirrors, lamps out of reach aren't worked out; the hitch check's speed line says how long the photos took.
- **Browsing and editing designs (N1000-N1005, 31 Dec):** a room's Designs has All, Made to fit, Shops, In the room. A part's card steps ‹ › (or a swipe on a phone) through its choices live in the room, with Take it out, Move or resize and Next. Storage ideas and made-to-fit places are rows like any other. In the room lists every piece (move, swap, Take out, Put back); a PC's Edit opens it in a house room (the living room keeps its edit mode). Whole-room ideas have Add to my room. Walls show every colour first; Changes undoes a line that isn't the plan's; The plan's on a wall is her plan's colour.
**The frame (the old design):**
- A cream first screen, then the whole house; a welcome card once a device (Walk in · Look round; the name brings it back).
- Pills over the 3D: the brand, Plan · Build · Buy; two rows at most under them (views, floors, Whole house, Hide); a floor's rooms.
  A row with more to slide to fades at that end; the chosen floor slides into view (V3.79).
- **Items more real (N960-N963, 29 Dec):** the pine and oak photos toned to how the wood looks in a room (`build_textures.py --grade`, once a key); gloss units and the fridge smooth (normal 0.3); black and white plastics on the wardrobes' foil (`melamine`) in their own colour, black still lifted; books on the canvas weave. No new photo or shader kind.
- **One menu for the whole house (N800–N807, 29 Dec):** Rooms in the dock opens it on the room you're in; a tab a room (the grid button shows all, by floor), then Designs (by part of the room), Walls, Floor, Lights, Changes. A tab takes you there; walking moves it. The old room card and Designs cards are gone: "Designs card `fin:...`" in older lines below means the room's Designs here. N900-N903 (29 Dec): Plan marks follow her plan (`plan_finishes.json`, `koptPlan`), Today on the first choice; designs moved round her radiator, toilet and monitors; the office tab "Office". N904-N907: the first-room tips never over a card or panel; each row opens scrolled to what is picked; Walls has no Curtains chip in a house room (Designs has them); Floor and Walls name the plan's floor and colour; N908: where you stand is the smallest room round you (the cat cupboard, not the kitchen), so its tab stays.
- **The main buttons (planned 29 Dec, not built):** down to View, Rooms, Edit, Plan; REAL_PLAN section 118, N970-N978.
- The dock: View · Rooms · Look · Measure, then Edit on a computer or Plan on a phone; the figure drops you in where you let go.
- Easier to use (REAL_PLAN section 71, N491–N501, 18 Dec): planned from a review of V6.06, Emma picked all three batches (A, B, C) in order. Done: N491 (the open dock button has an ink ring; Room lit while its card is up); N492 (one Undo · Redo pill; no gear: Share and Settings and help at the foot of ⋯); N493 (a slow start says "Getting the house ready" after 6 s); N494 (keys 1–5 press the dock; the phone's top pills 44 px). N495 (a computer's panels open bottom right by the dock; the pills stay put); N496 (a computer's cards from the dock open bottom right too); N497 (a phone's sheet goes low after a pick: low · half · full by swiping); N498 (a phone's Designs card shows every spot). N499 (Designs swatches show an icon of the piece); N500 (a room's card says Designs are made to fit, Ideas from the shops); N501 (Plan's room rows already take you there); N502 (a phone's pick really drops the sheet low; a computer's Undo · Redo beside the dock). Section 71 done. One place for changes (N551–N553, section 79): every house room's card opens Designs first, which holds its made-to-fit designs, rug, plant, storage ideas and the shops (set-ups, add a piece, your own); Walls and Floor are surfaces only, Lights its light; rooms without made-to-fit designs have a Designs card too (`fin:<room>:199`). N554: the site check picks the plant from Designs once the card has drawn, and the floor from the floor's own card.
- On a touch screen the stick, bottom left, walks, moves the map or glides, by view; on a computer it shows only once you walk (N331); a card or panel puts it away. The figure says "Be there" under it; "Building the house…" shows until the first picture; a touch computer's pills are 40 px high.
- Screen readers (N332): one hidden h1; the 3D's name says where you are; a polite line (`#r3d-where`) says the new place when it changes.
- The page's words (N333): one word each (The plan's, Take it out, Done ...), the list in `docs/DESIGN.md`; `checks.py`'s `words` check fails on a retired one.
- The page's CSS and its Measure module are files named by their contents (`page.<hash>.css`, `page.<hash>.js`, N325), kept by the service worker till they change; `index.html` is about 166 KB.
- The UI's finish (N503, 18 Dec): one soft ink-tinted lift with a hairline edge on everything floating, pressed buttons shrink a touch, hover lifts only with a mouse, More rows a chevron line, plain lines for dashed (`page.css`'s last blocks). N504: a Designs card's group names bold with the chosen line muted under, swatch names wrap by word, More a chevron, a phone's first tips under the top pills. N505: the ⋯ menu ticks what's on, a card's first button filled, its More small chips. N506: Designs and Ideas in one place: a room's Designs card ends with From the shops (Shop set-ups, Add a piece, Your own piece).
- A tap's card stands beside its piece on a PC; on a phone it's a sheet over the dock, a swipe down closes it (V3.88).
- Try options' Back to my plan sits top left; on a phone under the view pills, never behind them (N293).
- **Places (N286):** every room has its places (`house/places.py`: a named area inside its real walls, what belongs there, what never, why), in `data/ideas.json` v2. Ideas (N287) puts a piece only in a place that takes it; + Add names what it adds; a moved piece snaps to a place or says why.
- **The shops' best (N288):** each place's best pieces from the catalogue, ranked by fit, style and price (`places.best()`), or its gap (`places.gaps()`: nothing fits well); in `data/ideas.json` (`best`, `gap`).
- **Made to fit (N289):** `house/bespoke.py`, a piece drawn to each gap's place and the plan's named ones (over-door shelves, records unit, under-slope cupboard, pull-outs, hall bench, alcove units), costed; builders `mf_*` in `08_house_catalogue.js`; `data/ideas.json` `made`. N700 to N702 (28 Dec): a place can offer several pieces (`bespoke.EXTRA`, ids `mf_<place>_<type>`); new options: full-height cupboard and shelves (landing x3, master), lit glass display cabinet (landing), tall pantry (kitchen), hall bench (hall), workshop wall (garage). Options only, off by default. N740 to N744 (28 Dec): `places.MADE` (a place for one piece, tested against the house but what it goes over): bedroom 1's bench over the radiator and bed-head bridge with lit shelves; the office's lit display tower. No window seat in bedroom 2 or the living room (the desk, the sofa), no eaves doors (the Kallax): later swaps if she asks. The kitchen's Designs card has a one-line pull-out bin idea (N722).
- **Better set-ups, places on screen (N290, N291):** Ideas shows the plan's then the best three set-ups (scored on room to open, light, colours, the house's look; a "Made to fit" one); its places glow on the floor, Places on its card shows what fits each and puts it there.
- **Her two lamps (N380, 12 Dec 2026):** the wooden walking-figure lamp (master bedroom, by the window) and the gold RPG-7 lava lamp
  (bedroom 2, in the corner beside the guitars), catalogue lamps put in once a device as added pieces (`LAMPS_AT`, `lampsOnce` in `08_house_catalogue.js`).
  Tap one: Move or resize, Change piece, Take it out, Undo; Add a piece here → Lamps puts one in any room. Their shade and lava glow; no light of their own.
- **Mirror glass (N551, 18 Dec 2026):** the painted sheen on every mirror without a live room probe is a soft room reflection (warm light, a pale window, a darker floor, vignette, bevel edge) instead of a grey ramp. Texture only; no new shader or map.
- **The landing (N520, 18 Dec 2026):** the beer shelf runs the whole wall (293, floating, no brackets over the frames), 35 bottles; the mirror 65 × 150 or a 78 × 196 floor-to-ceiling HOVET; display boxes on the wall ahead.
- **The landing's designs (N470, 17 Dec 2026):** Designs card `fin:landing:130` (first on the landing's card from the dock): the mirror
  (none · NISSEDAL 40 × 150 white or black on the right at the top), the wall ahead (peg rail and shelf · big print), up the stairs
  (gallery · picture ledges), over the stairwell (big print · three prints); bare walls the plan. The landing's pendant: Dunelm Phuket, olive (her photo).
- **Bedroom 2's designs (N450, 17 Dec 2026):** Designs card `fin:bed2:120` (also first on the room's card from the dock, as the kitchen's,
  bedroom 1's and the office's): Layout (music room · her leather bed by the door · her bed head to the front wall), the Kallax (as now ·
  all drawers · doors on top), over the door (nothing · oak shelf · cupboard). Pieces `kopt.bed2.*` (`model.bed2_options`, `BED2_OPTS`);
  Measure rows for her bed's length and width.
  N456: her bed's lid lifts from the foot on its card (parts `bed2_lift_door`, `bed2_lift_wall`; axis "x" parts now turn); a bed layout moves an added piece under it (the lava lamp) beside it (`koptMoved`); the monitor on a stand; the slot by the desk's end filled.
- **Bedroom 2's fixes (N411, 16 Dec 2026):** the closed-off corner by the window in the room's paint (was the eaves' white); the dormer side's plaster down to the slope's underside and, by the alcove, to the floor (no white strip or dark slot); the panel over the desk's end gone; the riser, monitors and screen 20 cm off the window (`MUSIC pull`).
- **Bedroom 2's design (N390, 13 Dec 2026):** the music room in warm stone with a deep teal window wall, an oak slat acoustic wall
  behind the chair-bed, teal panels, an oak L desk; grey carpet kept. A plan colour changed in `plan_finishes.json` (with its `old`) reaches
  a device still on the old one.
- Back, Esc and Tab each go one layer at a time; every tap is 44 px on a touch screen; the panels are cream.

**Moving round:**
- A room: Be there · In it · Above · On its own. In it uses each view's own lens (`VIEWS`): the small rooms 68–70° from a corner (V4.11).
  The living room's Above is fitted to the screen (`fitRoomView`, V4.23): on a phone along the room from over the PC wall, a longer lens.
- Walking: WASD, the arrows, the wheel, a double-tap walks you to a spot; on a PC hold a mouse button and move to look (the way you move, V4.42). You pass over low furniture, not wardrobes,
  and doors open as you reach them. Both flights walk and run up and down (N347: no skirting across the kitchen flight's foot, the feet keep up with the treads, a wall's handrail never stops the hip).
- The house from outside, on its own (Gardens, on at every open since N310, brings our drive, paths, fences and gardens, its plain pieces one draw a material (V4.122); Next door, off at every open, brings the neighbours; both built the first time they show and stand back for it; a phone opens on it at about 70% of the width; framed by `fitHouseView` the same on every way in, V4.25): a PC's left-drag swings the view round the
  spot grabbed, the way you drag (V4.1), and a right-drag pans; a double-click on its outside centres there, one on a room's floor
  stands you in it (V4.5); a phone drags, pinches and twists. A floor on its own is cut a
  metre under the eye.
- Glides ease the same at any frame rate; the wheel eases each notch.

**Light and looks:**
- One exposure a time of day for the whole house. Every room's lights are always on, each set by its own room.
- Every light shows its bulb lit (N345): the living room's spot heads and lamp a lit bulb face with a soft glow in its own colour; the bedrooms' drum shades and the lower landing's glass dome glow from inside; Ideas' paper lamp shades lit. No light level changed.
- Every room's ceiling light has a lit fitting (N346): the bathroom, the garage and the stores a flush dome; the WC's bulb under its shade; each house bulb and dome a soft glow round it (stronger by evening, faint by day); Look's globe and dome softly lit. No light level changed.
- HD on a real graphics card and the iPhones: soft shadows, windows' daylight; a PC's GTAO. Fast keeps the rest.
- Windows' daylight (N582, 27 Dec): each window's light lies flat on the wall's inner face, so it reaches the ceiling and leaves no burnt wedge in the recess or dark slant beside it.
- Beds' covers (N580, 27 Dec): one duvet cloth over the top, sides and foot, turned down at the pillows, and a throw on the same surface (`bedCovers` in `20_4_house_build.js`, read from the model's duvet and throw boxes; every bed drawn that way).
- Office chairs (N583, 27 Dec): backs and seats in a dark woven cloth (`chair_cloth`), shaded smooth; the walking-figure lamp's limbs one piece each.
- Cloth, cooker, window frames (N585-N587, 27 Dec): garments wear a drawn weave (`wornMap`); the cooker is gloss black enamel with dark glass and hotplates; from inside a room the window frames and sills are lifted to a soft white (`frameLift` in `09_house_views.js`), the same in every room.
- **Mirrors (N630, N690, 28 Dec):** every mirror shows its own room in HD, drawn ahead and kept (`mirrorStep`, `mirDraw` in `09`), so none waits for a stop or a click; `mirGlass` (`07`) finds the room the glass faces and looks it up where the reflected ray meets that room's box. A new mirror material goes through `mirGlass`. A view change that leaves the room as it was calls `viewShadow`, not `reshadow` (which has the mirrors drawn again). `?nomirror` for the painted sheen.
- **Clear glass (N631, N632, 28 Dec):** the house's clear panes, the glass case and the drinking glasses go through `clearGlass` (`03`): almost nothing square on, reflections added over what's behind. New glass goes through it, not a pale colour with an opacity.
- **The soft shade (N633, 28 Dec):** GTAO is still worked out at half size; `aoSharp` (`01`) lays it on by depth, so it stays on its own surface (no pale fringe). The bedding is our washed cotton (`build_textures.bedding`), the green sofa's sheen its own green.
- **Wood and walls (N650-N653, 28 Dec):** every wood part's grain follows its longer side (`GRAIN_ALONG`, which photo runs which way). A wall piece crossing two rooms takes one baked light (`bakeJoin`). The bake counts a face's unlit texels as its own (`cover`), so dim ceilings have no smudges.
- White woodwork, rugs, chalkboard doors, slopes (N588, N589, N596, N597, 27 Dec): painted wood takes most of the light's brightness without its tint and is lifted from inside a room; the two bedroom rugs wear a drawn weave (`rugMap`); a chalkboard door has one drawing for its height; without the bake, slopes and boxed vents take a share of the room's fill.
- Shade bands where walls meet floors, ceilings and corners on every path, and shade round each piece's foot.
- The ceiling bulbs lit and warm, with a faint glow on the ceiling round each pendant, seen from in a room (V3.76).
- **The bathroom radiator (N401, 16 Dec):** a tall black radiator with horizontal bars, 120 high, bars in groups of four with gaps, 10 up to 155, its top just under the mirror's top (N490, her 24 Dec photos), 42 wide (E) on the stairs' wall past the vanity; the client's photos will fix its width and place.
- **Both bathrooms moulded as the photos (N694, 28 Dec):** the basins, bath, toilets, cisterns and curtain are lofts (`model.py` `loft`: rings skinned smooth), not boxes; the stone tile has ragged lines and dark grout; the roof tiles are dark brown (N691).
- **The bathroom window (N402, 16 Dec):** runs to the right-hand wall over the bath.
- **The bathroom door and vent (N475, N476, 17 Dec):** the front wall 2.2 back, the door stops on the bath's end at about 76°; a 40 wide vent box (E) across the bathroom at the dormer's front, on through bedroom 2, full-height ceiling either side.
- **Doors that open (N650 to N655, 28 Dec):** the back door has a lever each face and opens on a tap; the garage door lifts up under its ceiling on a tap; the boiler cupboard's door swings out onto the landing (white frame, chalkboard, short white panel with a square vent; shut until tapped; inside, floor clear, two copper pipes and the pump 2.5 up); the bathroom door carries the toilet signs (black outlines) on its landing face.
- **Kitchen without the bar (N820, PR 671):** the kitchen's Breakfast bar group (slot 102) also offers a high bistro table by the radiator, an oak trolley island on castors and a fold-down counter on the cupboard's kitchen wall, each with her two stools, both doors and the radiator clear; the ceiling pipe box runs on over the back door to x 334 in every option.
- **Kitchen cupboard doors open (N656, 28 Dec):** the five door-and-drawer base units' doors and the eight wall cupboards' doors are hinged parts (tap one, Open it); each unit is hollow with a shelf. The fridge, washer, dishwasher and drawers are fixed.
- Appliance doors open (N666, 28 Dec): the fridge's two doors, the washer's round door and the dishwasher's drop-down door are parts (tap only), with a white lining, drum and tub behind; the larder's fridge options stay fixed.
- Boiler cupboard door at the landing face, chalkboard the whole upper door (N667, 28 Dec); the garage door 5 nearer the front.
- **Bedroom 2's door at the bathroom's corner (N530, 18 Dec):** its frame starts at the corner (no stub), the boiler cupboard's door and cupboard 5.2 along with it.
- **The bathroom's pull cord (18 Dec):** just inside on the left as you walk in (the stairs' side).
- **Office screens and fridges (N830, 29 Dec):** every monitor is 27-inch (the office's side-by-side pair 123 wide, the music room's screen 59.8 × 33.6); each keyboard and mouse is its own piece; the mini fridge choices add Subcold Eco50 and Eco75 (under the desk, 71 clear).
- **Blinds and curtains move (N831-N834, 29 Dec):** the office's blackout blind sits in the window recess (0.2 clear each side) and bedroom 2's blind are parts (`office_blind`, `bed2_blind`, the screen's `roll`): the window card's Pull it down / Roll it up (S.blinds) lowers both. Bedroom 1's curtains are two `cx` parts (`curtain.master.l/r`): tap them, Draw / Open, kept in `S.doors`. A window she dresses (curtains, roller, Roman) has a drawn/down look too: its card's Draw them / Pull it down (`S.wshut`); shutters stay. Closing a blind doesn't darken the room's light (steady-light). N940-N942 (29 Dec): bedroom 1's curtain panels are one waved cloth each (`prism` along y: no slits from the side); bedroom 2's blind sits in its reveal as the office's (`roller_in_recess`); a roller or Roman she picks on a window's card fits inside the opening under the head (`winGeos`, `w.rev` the reveal's depth), not face-fixed over it.
- **The office's ceiling light (N836, 29 Dec):** Dunelm's Wolston 3-light (H 20.5 × dia 41; sage, dusty teal and mustard shades, oak-look necks) is the plan's light for bedroom 3 (`plan_finishes` v7) and a Light fitting chip in every room, with its Dunelm link; the old pendant is the chip "The old pendant". Heads fixed (two tilted out, one down).
- **Bedroom radiators (17 Dec):** the office's centred under its window. The master's from the client's photos (17 Dec): a 1200 × 600 panel centred under the window, 17 short of it each side.
- **The air vent boxing (N556, 18 Dec):** a plain rectangle, 40 wide, straight sides, one run through bedroom 2 and the bathroom (E).
- **Bedroom 2's radiator (N555, 18 Dec):** a 60 wide panel on the wall shared with bedroom 1 (x 201–261, 15 up), beside the bed; not on the landing wall by the door (E: width; where: the client).
- **Bedroom 2's door (N558, 18 Dec):** the boiler cupboard face meets the frame (z 50.3); one switch, inside, right of the frame (none on the landing trim).
- **Bathroom tiles (N557, 18 Dec):** the wall behind the bath and the wall by the sink tiled to the ceiling (up the slope, under the vent).
- **The master from the client's photos (17 Dec):** the window 163 wide, 40 from the left wall and 47 from the stick-out wall, sill 90, head 215; the bed's frame 199 long, about 50 to walk past its foot. The stick-out by the door kept (19 out, 42 past the door frame): the photos agree within a few cm.
- **The hall's plan (N385, 13 Dec):** the house's pine boards restored, the CorDuo cable spots (5 cups), Shaker panelling to 120 on the garage-side wall in French Gray (F&B 18), School House White (F&B 291) elsewhere; a made-to-fit shoe bench (oak top, baskets) with the peg rail over it, IKEA BISSA by the front door, a round black mirror over the radiator and its shelf, three black-framed prints down the stair box. The tapestry and the shoe racks gone. The landing and stairs keep their grey carpet.
- The hall's light option, the black Annuschka as its listing, three slim lit bars hinged end to end, the 300 one, from the ceiling point to just short of the living room's door (N370).
- The hall's lights checked against their shops (N378, 3 Dec); its lights, racks, mirror and bench drawn finer (round tubes, rounded bars, turned hinges, chrome cups).
- The hall's light bar option: one long black pole the hall's length, its strip turned up the ceiling, to the prints, to the far wall or down, its glow following (N373, N486).
- **Light and edges (N753, N781, N825, 29 Dec):** every living room view uses one fill and its ceiling is white like the house's (`CEIL_LIFT`); kitchen units, gloss, landing rails and door grooves keep their own white (finish kind 3.5, `FIN.kind`); a view held still for a quarter of a second smooths its thin lines over 8 draws (`ssStep`).
- Each wall, ceiling and slope one even baked light (no line where two pieces of a wall meet); ceilings keep none of the lights' warmth (N455).
- Every ceiling white unless picked otherwise: the living room's in Look or its card, the house's in View or a ceiling's card (N370).
- The walls' emulsion smooth but not flat: a faint tone across a wall and a soft sheen in the roller's laps, worked out in the walls' shader (V4.15). The garage's slab has its joint, tyre tracks and an oil mark, its walls a cooler masonry paint (V4.18).
- **The garage (N445, 17 Dec):** the office's old L desk (223 with its 1 m return, 60 deep: E) in the back corner on the alley side, the run down the side wall, the return on the back wall; four Screwfix 5-tier boltless units (90 × 45 × 180) with totes down the hall wall, a pegboard over the desk, two 122 × 61 ceiling racks over the back half (clear of the door's track and the access cover). Each piece drags.
- The artex finer and softer (V3.76). Floors and tiles made here: laminate planks, marble, metro, herringbone, LVT, porcelain, the house's own pine boards restored (N372, a Floors option in every room).
- Doors' painted grain, gloss brush strokes, uPVC's peel. Frosted glass glows by day. Mirrors reflect the room in HD standing still.
- Every surface textured (N392): rugs' wool pile and the jute rugs' flatweave (Ideas' rugs too), sisal, fabric boxes, canvases and the tapestry woven, the roof felt, featheredge fences, earth, red quarry tiles in the porch; painted doors, eaves and wardrobe backs on the house's finishes. The front door a grained composite with four raised panels outside, the bin cupboards' doors painted matchboard (N393).
- Room views sit on the page's cream, not black.
- Outside: a real sky with soft cloud (V3.92) that fades into the haze at the horizon, so the ground has no hard edge (V4.6), a patchwork lawn that evens out far off (V4.19), with tufts, drier patches and blades up close (N732), the garage door's 14 pressed ribs (N677), the back garden as its photos (17.5 m to the far fence; the conifer and the end trees stand 2 m in front of it, N634, with a rotary dryer on the lawn, a timber gate in the east fence, and the front garden's low brick wall with piers and shrubs, no fence on the drive's right: one value, `survey_data.GARDEN_DEPTH`, until the client measures), trees with crowns darker inside and their bark (V4.19), a stand-in street out front
  (not the real one).

**Change the house** (`23_finish.js`, `docs/NOTES.md` section 5 for Look's rows):
- **Your plans (N541):** Look's named plans keep the whole build (every room's colours, floors and Designs picks, piece edits, the living room's picks and lights); a tap switches, Put back undoes, 12 on this device.
- Tap a wall, ceiling or floor for its colours card: paints, floors, bulbs and fittings, rug, curtains, bedding, a picture, a plant,
  wallpaper, panelling. Look saves schemes. The living room is on the same rows.
- The kitchen's units (a unit's card → Fronts and worktop): the fronts' colour as vinyl wrap on the gloss doors, the handles' shape (bar, knob, cup, none) and finish, the worktop (V4.55, N398).
- The kitchen door (N780, 28 Dec): her open frame stays the plan; on the kitchen's Designs card (slot 180 on `kitchen`): a sliding door on the wall (parks on the bare wall toward the store; her switch is on the bar's side), a pocket door into the stair wall, a bifold folding against the bar's end, a concertina. Each a part `door.kdoor_*` (axes "sz" slide, "cz" squash in `partPose`), opens as you walk up or tap it. A hinged door either way and a slider on the landing face don't fit (bar, way to the store, WC door, stairs' foot).
- The kitchen's designs (tap the cooker or fridge → Designs): cooking as now, a 50 cm electric cooker (no gas there now: N477), a 50 cm gas cooker (with a gas pipe run), or her own oven raised in a tall housing in the fridge's gap with a gas hob over pan drawers in the cooker's gap; the fridge where it is or in the larder (raising the oven moves it there); with the raised oven the hob is induction in the gap, gas in the gap, or induction over the 70 unit with a hood in its cupboard; an extractor (none, chimney, angled glass) over the cooker; each with a line and a rough cost in Changes (N395).
- Kitchen: designs (tap the bar or the boiler, or Units → Designs): the bar as it is, a slim oak counter, a round table for two or a tall larder unit with shelves; the boiler on show, or in oak slats, gloss white or chalkboard, each a lift-off front keeping its service gaps (N396, N397). More (N790 to N793, 28 Dec): the bar shorter with the tall unit by the door; the boiler also in wall-unit doors or oak and cane; the gas cooker or gas hob shows its gas pipe from the boiler (new, drawn yellow: teed off the boiler's gas pipe from the ceiling, past any cover, over the back door, down by the window, low behind the units; Gas Safe fitted); the boiler's own pipes stop at the bar's top, the gas pipe down from the ceiling to its yellow valve (Emma's photos, 29 Dec); the tall larder unit 35 wide, clear of her door.
- Office (bedroom 3): two standard mid-tower gaming PCs under the desk, one at each end (Corsair 4000D size, 45 × 23 × 47); the window on the right of the seats kept clear. Designs card (tap the desk, a PC or the cubes → Designs; N485 adds under the cubes: nothing, low push-to-open oak cupboards or open shelves with boxes, 20 deep so 60 stays to walk behind the chairs, clear of the bifold, the folding table and the radiator; over the door: nothing, an oak shelf or a white cupboard). Mini fridge: none, Subcold Pro 15 or Baridi 25 L under the desk between the seats, or Subcold Pro 4 on the desk between the screens, each priced in Changes (N405). The fold-down table 80 × 60 on industrial folding brackets (N406).
- Bedroom 1's designs (tap a wardrobe, a bedside, the chest or the print → Designs): wardrobe doors (open as now, white hinged, mirror sliders); inside (as now, a double rail in wardrobe 1, plus a drawer tower in wardrobe 2); bedsides (as now, taller pine, wall-hung oak with baskets); under the window (the chest, a lift-lid window seat, a long low chest); over the bed (the print, an oak shelf, wall cupboards). The bed and the two frames stay put; the plan is as it is (N410).
- Bedroom walls and made-to-fit pieces (N950-N958, 29 Dec): new choices in the groups that hold each spot, off by default. Bedroom 1 over the bed (114): an oak slat wall on black felt with a lit cap shelf, or white cupboards round a lit oak niche; by the wardrobes (119): a jewellery cabinet with a mirror door. Bedroom 2's side wall (123): oak-fronted cupboards over a lit record ledge, or face-out record ledges. Office: a lit oak display box over the door (109), low oak drawers under the cubes (108). Hall corridor (142): a drop-zone ledge; landing ahead (131): a lit niche; bathroom mirror (151): an oak cabinet with a cubby. Sizes `survey_data.BEDWALL_OPTS`, `BESPOKE_OPTS`; pieces `model.py` `bedroom_walls`, `bespoke_more`. The living room takes no Designs yet (its pieces aren't house pieces, N745).
- Wall storage options (N464, 17 Dec 2026), nothing the plan: bedroom 1 facing the bed (oak shelves, a peg rail) and over the door (a shelf, a cupboard); bedroom 2's side wall (a high shelf, wall cupboards) and over the radiator (a pegboard, two shelves); the hall's own Designs card `fin:hall:140` (over the bench, over the living room door, the corridor wall). Sizes in `survey_data.WALL_OPTS`, pieces in `model.py` `wall_store_first`/`wall_store_hall`.
- The kitchen's sink is a 1.5-bowl inset (the big bowl on the right, the half bowl on the left, both 18 deep; 18 Dec) with its drainer and a spring pull-down spray tap; the larder's and the cupboard's doors swing, a walk-in pantry and a cleaning cupboard inside (N394). The larder's shelves are on the stair wall, over the washer dryer's corner and high over the way in, its doorway clear; the fridge in the larder goes in that back corner (N448). Designs also offers pull-outs under the stairs in place of the stair wall's shelves (N480). Both start shut every visit and open on a tap only, not walking up or Open every door; oak-nosed shelves, a warm strip under the larder's top shelf (N413).
- Tap a door: its leaf and handle, This door or All doors (V4.54).
- Tap the kitchen's splashback: the same tiles, or a glass panel (V4.53). A saved look's chip in Look says its rough cost; hold it to compare with yours.
- Tap the bathroom's or the WC's tiles: five tiles (white or sage metro, white square, zellige, large white) and a grout each, costed
  by the tiled area with a tiler (V4.52, `22_bath.js`). Their toilets and basins swap for real Wickes ones (Swap it on the piece).
- The WC (16 Dec): its rectangular basin by the door, a real low-level pan (pedestal, bowl, seat and lid), a slim mirror over the tiles.
- The WC door (18 Dec): 71 wide (a standard door), its frame against the outside wall; a slim 40 × 20 basin, clear of its swing; no radiator (N653, 28 Dec: taken out).
- Options (18 Dec, N481/N482): the landing's Designs card has a beer shelf over the three doors (26 UK bottles, slot 134); bedroom 1's has a 150 wide pull-down projector screen on the wall facing the bed, its case flush with the ceiling, Edit moving it left and right (slot 117, N509) and the projector on a shelf over the head or hung from the ceiling (slot 118). Nothing is the plan.
- The WC pipe box (18 Dec): in the back left corner as the living room's, the window and toilet beside it.
- Bathroom and WC Designs cards (N510): the bathroom over the radiator (towel rail and shelf, or a slim cabinet), a mirror cabinet, over the bath (glass shelves, or a caddy); the WC beside the toilet (a slim cabinet or two shelves, clear of the open door), by the basin (a shelf or a basket); N771: the WC's mirror (round, arched oak, a mirror cabinet), over the door (an oak shelf or a white cupboard), half panelling on the side wall (white or sage), two prints. N772: the lower landing's side wall (a tall mirror, picture ledges, or a peg rail and shelf). Every Designs choice is checked clear of its room's pieces and the other choices (check_model).
- A piece moves or resizes only from its card's Edit (N508, Emma: "dont move items unless i click and choose edit"): drag the piece to move it (against a wall within 15 cm), its round ↔ handle to resize its width and ↕ its height; the card's steppers split into Size and Place. No hold-to-drag or drag without a card any more.
- Tap a piece: its size, Edit (typed, or drag it on the floor, V3.91), Turn, Swap it, Take it out (its toast puts it
  back; the room's floor card lists what's out, a tap each to put back, V3.80; Measure's list too).
- Tap a floor: Add a piece here (31 catalogue pieces, each a real product's size, cited, in its oak, cloth, weave or metal, V3.83).
- A room's Changes card ticks each change done with a rough cost; Plan leads with the whole house's changes and their total.
- As it is (the view's row): the house without Look's colours and Edit's changes; tap again for your plan (V3.90).

**The living room (the media wall project):**
- The grey corner sofa bed (BTM, `SOFABED2`) is the room's sofa since N890 (29 Dec, her link), with Card Room Green walls and her Film lighting (`00_setup.js` `MINE29`); the green sofa bed (Lovesofas Amelia, an option, no buy rows) and your own are a swap away,
  upholstered the same way (V3.86). Its card says if its biggest box goes in the doors (`fit.sofabed_fit_line`, Measure's rows; V4.17).
- N440: a third sofa to try, Room → The sofa → Grey corner: the BTM 6603G (261 × 203 × 88, `geometry.SOFABED2`, `fit` "btm"), its loose
  ottoman, the tray and reading light on its arm; Pull the bed out slides its 55 × 114.5 out beside the side seats (2.5 clear of the coffee table).
  Its card: Make up the bed, Fold the tray out (`S.gtray`), Open the storage (the ottoman's and the arm's lids, `S.lid`), Watch the bed open
  (`06` `greySteps`); its fabric is `slub` (build_textures `--slub`), seven back cushions as the photo.
  Each sofa's card has the same Yours · Green sofa bed · Grey corner row (`16` `sofaRow`); the tray swings out flat from the arm's front;
  the ottoman (55 square, 24 deep) and the arm (8.5 × 54, 22 deep) are hollow and lined inside (`hollow`).
- Its bed pulls out and lifts on a scissor frame; its five headrests flip up on hinges; its stools slide out; its chaise lifts.
  Its cushions carry their own shade where they meet (V3.81), piping in their edges and buttons in dimples (V3.85). Pulled out,
  Make up the bed lays a duvet and pillows on it; the chaise's storage holds the bedding (V3.82).
- The lift-top coffee table is the plan's, in oak, on four legs, its top's shadow line (V3.83); the record table is an option.
- One undo (N263): every change (colours, floors, moves, adds, swaps, Ideas) on one history; an Undo · Redo pill after a change; Ctrl+Z / Ctrl+Shift+Z anywhere.
- Edit: one bar (Done · + Add · Undo, ⋯); drag a piece, turn it by its ⟳ handle (its size shows over it), nudge, recolour,
  Take it out from its sheet over the dock (V3.87); + Add has the catalogue and what's out at its head.
- Any piece standing in the room has Take it out on its card. Room → Taken out lists what's out, a tap each to put it back.
- Room: Set it for, The sofa, Taken out, then the table · Drawers out · Top up in one row; the rest under More (V3.89).
  Try options, Save my plan, Watch it open (the dining cabinet, the sofa bed).
- Its lights are layered (`geometry.LIGHT_AIMS`); each spot bar turns and each head aims, dims and colours from its card.
- Plan · Build · Buy: the plan, the build guide and the buy list for the media wall, PDFs on the site.
- Designs added (N593 to N595, 27 Dec): the landing's over-the-doors slot gains lidded storage boxes, the bathroom's mirror a round one, and over the bath a ledge with hooks. Defaults unchanged.
- Picture and upscaling (N590, N591, 27 Dec): the plan's TV and AV section has a "Picture and upscaling" table (who scales each source, what to set): the RetroTINK-6X CE scales the PS2 and PS1 to 1080p60 (an exact 2 times to the 4K TV), the TV scales the rest; Game Optimizer, ALLM, VRR, HGiG. The 6X CE takes SCART only, so the PS2's component lead has a YPbPr-to-SCART adapter in the buy list.

**Tracking and Measure:**
- Measure lists the sizes still guessed, room by room, and the colours' m² and litres. Send makes a link of every change, the
  ticks and this device's speed. Another device opening it merges them; `pull_edits.py` keeps them in `house/client_progress.json`.

**Speed** (`tools/perf_budget.json`, in the checks; `docs/NOTES.md` section 3):
- The first picture builds few shaders and fetches what it shows first; rooms are warmed before you reach them.
- **Light holds still (N680-N684, 28 Dec):** nothing is left out or added as you move. No camera glow (bloom); the drawn edge shade always on, a PC's live shade (GTAO) at half strength over it, a phone's off; a lamp's highlight has the lamp's size and stays in its own room (`softLamps`, `01`).
- **The living room looks the same from the hall as from inside (N685):** its own lights are on in every view, on phones too; its door, window view and sun patches are the same from both sides. A phone holds the eight nearest house lights; the kitchen's first light is the only one casting shadows, wherever you are. The sun's shadows come from one box round the whole house in every room, the living room too (N887), so they don't change at its door. A PC with a graphics card draws 8 samples a pixel, so thin edges break up less while moving (N888).
- How hard the 3D works is one table: `TIERS` and `STEP` at the top of `01_renderer.js`, the live state in `Q`; `?q=pc|phone|low|other` forces a tier (N320).
- The tier is a first guess from the chip's name; the speed check's verdict is kept for the next visit (an Intel, AMD, Snapdragon X or Apple M that draws HD quickly gets the pc row, N323).
- Still, the 3D rests: no frame asked 2 s after the last draw with nothing due; a touch, key, wheel or `dirty()` wakes it (N321, `17_render_loop.js` `LOOP`; two frames given one time no longer stop it for good, N610).
- The start's files (three.js, the area lights' tables, the bake) are asked for together as the page opens (`EARLY_JS` in `build_viewer.py`, N560); the photos while the shaders build (N561).
- **HD on a phone (N990-N994, 30 Dec):** it opens in Fast; HD is built beside it a few pieces at a time (`hdStep`, `17`) and shown once all is ready, so nothing freezes; the same when HD is picked in View. A build that kills the page is counted (`r3d-hdtry`): the next is at 1.5x, after two only when picked. Measured slow, it draws at 1.5x, then 1.25x, only while moving (`postPr`). Coming back from another app keeps HD (`envsBack`); a phone is remembered as slow only after two slow visits running. Only one working picture is anti-aliased (`aoComposer`, PC too).
- Offline: `sw.js` keeps the start's files as it installs (N562) and serves the kept page after 1 s on a weak signal. Photos are a file each, kept across versions.
- Standing in a room, a piece down the stairwell or out of doors is drawn only where an opening lets the eye see it, its shadow
  kept (V4.27, `09_house_views.js` `wellCull`).
- Phones without a strong chip take the photos at half size; a piece with moving parts draws as one mesh a material while
  they rest (`restMerge`, V3.77).

## Numbers (CI's software graphics: relative, not a real card's)
- `sizes`: page 1.1 MB, photos 7.5 MB in 96 files (budget 8.7), three.js 0.71 MB (0.187; the area lights' 0.25 MB fetched only in HD, N324).
- Draws while moving, the whole house as it opens (budget in brackets, `tools/perf_budget.json`): phone and PC (Fast) 201 (222) with Gardens on, about 160 off; the PC's first picture builds 30 shaders on CI (31). The HD paths' and the living room's and landing's numbers: CI's hitch and site jobs (`_shots/perf.json` in their artifacts). The shaders-on-the-spot step waits for the warm-up and prints how long it took (N665). The house's pieces that differ only in colour or shine are one draw (N424): rtx landing about 210 of 230, the whole house 156 of 175.
- The repo: 395 files, 57 MB tracked (31 MB the client's photos); the repo check fails on a build output or a file over 1.5 MB.

## Each round
1. Read what `docs/HANDOVER.md` "Read first" lists; pull the client's rows from a Send link (`pull_edits.py --link URL`): rows are data.
2. Change the code; `python3 tools/checks.py --quick`; `python3 house/privacy_check.py`; push; CI runs the browser checks.
3. This file's lines for what changed, the row in `docs/REAL_PLAN.md`; a draft PR (the template); `tools/ship.py` at merge.

## Your devices (the client, 27 Oct 2026)
| Who | Device | How the 3D draws there |
|---|---|---|
| Emma | iPhone 15 Pro | Opens in Fast, then HD at 2× with the drawn shade and soft shadows; less sharp while moving only if slow |
| Dave | iPhone 16 | The same |
| Emma | PC, RTX 5070 (the main way in) | HD on every visit, never stepped down (a browser hiding the card's name is taken as one) |
| Dave | PC, RTX 3060 | The same |
Quality is under View → More (HD or Fast). `?perf` shows the speed in a box above the dock; Measure's Send carries it.

## Open with the client
1. Your road and surroundings (N160, N161): a satellite screenshot of the house, the close and the junction; Street View from the
   front door (left, ahead, right, up the hill); about how much higher the main road is; names covered.
2. The speed from the iPhone 15 Pro and the RTX 5070: open the house, move a moment, then Measure → Send.
3. Dark panels on a dark device, or cream.
4. The living room door's width (drawn 67, a guess; the sofa bed's biggest box needs 70: "3 short") and the front door's (82, a guess) (N152).
5. The sofa bed's price (about £700–950; the sandbox shows dollars). A microwave photo, if there is one.
6. Still to measure (all in Measure): the bathroom door (about 61 in the photo, drawn 68), the boiler cupboard, the bathroom's ceiling
   over the toilet and its slope, the vanity, the bath (184), the hall's door down (66) and bench, the kitchen's radiator, the WC window
   (63) and basin, the landing's doors, the hall radiator, the master's length, the alcove, bedroom 2's length, a
   stair tread, the meter and bin cupboards, the living room's side-wall socket, the garage's chipboard box, the secret room's pier.
7. Confirm: the kitchen's door frame has no door; the lower flight open to the lower landing; the bathroom cord's length; the living
   room door hinged at the breast's end, opening in. Decide where the side-wall socket goes. When happy, archive `DIY`.
- The stairwell: no floor laid over it (a chosen landing floor skips the stairwell's piece), the stair wall's paint overlaps the living room's wall 4 cm (no seam), the downstairs landing's wall eases out to the flight's wall instead of a square return (N430-N433).
- The garden is 1750 long (a bit shorter, 18 Dec; Measure's "The garden's length to the far fence" sets it). The bin cupboards' doors are plain wood with a chrome handle (N419).
- **Kitchen and larder (N570-N572, 27 Dec):** every kitchen unit's plinth is flush with its doors (was set back 5). The larder's "Under the stairs" design card (slot 104) has two more choices: Bins and a store (two pull-out bins, three cupboards to the soffit) and Made-to-fit cupboards (base cupboards 28 deep, worktop, oak shelves, a tall slim cupboard); sizes in `survey_data.LARDER["bins"/"custom"]`.
- **Pipe box, larder, cat cupboard (N660-N664, 28 Dec):** a clad pipe box across the kitchen's window wall at the ceiling (base). The fridge slot (101) has "Built in, in the larder" (a gloss housing); Under the stairs (104) has Recycling bag bays and Bags, bin and tall cupboard (the council's 50 L white and blue bags, folded size E); the cleaning cupboard has a Cat home choice (slot 190) and an open vent hole low in its kitchen-side wall (`survey_data.WALL_HOLES`, E 26 x 28), framed as an arch in the cat design.
- **Cat cupboard round 3 (N670-N672, 28 Dec):** the vent hole is now central on the cupboard's kitchen-side wall and starts at the floor (about 26 x 31, E); the Designs card has three cat layouts (stair, tree and ledges, cosy dens), each with a clear lobby inside the way in. Option only; the kitchen's pedal bin stands near the hole (move it in Edit).
- **Larder and cupboard designs on their own cards (N680, 28 Dec):** the Store's Designs card now shows the fridge and the larder designs, the Cupboard's shows cleaning or the cat layouts (they were only on the Kitchen's card). Taps: Lower > Store (or Cupboard) > Room > Designs.
- **Cat cupboard, every layout up a level (N681, 28 Dec):** each of the three layouts has a thermostatic wall heater (a low-watt, pet-safe panel with its cable boxed up into the ceiling; E: a real one needs a suitable supply and ventilation), a warm pendant light (a piece; the room's lighting is unchanged), two beds (rimmed or round), a rope, tunnel or sisal cube to play on, and 4 scratching areas (post, boards, carpet strip, sisal mat). Way in and lobby stay clear.
- **Upstairs bathroom (N880-N884, 29 Dec):** the ceiling box 10 further toward the door and 5 lower, with Measure rows (forward, drop, width) that move bathroom and bedroom 2 together; the bath's taps and shower on the back wall's middle, plug in the tub's middle, every fitting stainless (bodies still white); a PVC-covered rail hung from the ceiling and a white curtain that a tap draws back or across (`door.bath_curtain`, starts drawn back); the ceiling light moved to x 412 (clear of the rail) and three flush choices on its Lights card (E sizes). Skirting glitch by the sink not found (N881 open). **Downstairs WC (N885):** basin 6 nearer the door, tiles and mirror follow it.

- Living room window bench (N745, 29 Dec): the sofa row's fourth choice "Window bench, no sofa", off by default (100 × 40 × 78 oak over the radiator, x 152 to 252, clear of rear speaker 2). Pictures at phone and PC size taken (project files).
