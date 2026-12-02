# Notes for rows long done (moved from `docs/NOTES.md` by N371, 2 Dec 2026)

### Section 30, Emma's notes on V4.54 (V4.56)
- **Seeing down a flight (N238):** a flight that "can't be seen" though its treads are drawn: check the sightline before the culling. With
  the eye on the line through the nosings every tread lines up edge-on. Raycast a pixel column from the eye (`intersectObjects` honours
  `roomCull`'s draw ranges) and list each hit's material and height. The lower flight's top step is at the hall's door down
  (`model.hall_door_z()`), its goings fitted from the plan's foot (about 24.6, a Measure row `lower_tread`).
- **The same light from a distance (N239):** in a house room the lights' set is kept while every room seen has its own on, swapped slot by
  slot (`09` `poolPick`), ranked by doors away (`roomCost`), never by distance from your room alone; point and window lights cast no
  shadows (`01_renderer` `adoptLight`), so a light lights next door through the wall. One sun over the house (`sunHouse`), never re-centred
  per room: the front rooms lost their floor patch. `bake.py` used to collect the sun once a room (each re-centred sun a new light, the
  same direction): it now multiplies the one sun by the rooms visited, so the bake stays as V4.35 tuned it (V4.59). To compare a room from outside
  and inside: the same camera standing in the room behind, then in the room looked into; the mean picture difference under 1.
- **A slow real PC (N240):** two helpers in two sessions found the same: no regression since V4.35 on the RTX path (draws, triangles, JS a
  frame). The parallel session's fix is the one on main (V4.58: sharpness down while moving over 28 ms, the walk by the frame's real time);
  this session's `claude/n240-speed` (a 1× step and the house's shade off; Send's worst gap) stays on its branch, not merged. To count
  shadow redraws wrap `gl.shadowMap.render` and count only calls with `needsUpdate || autoUpdate`.

### The design, as researched (kept for reference)
- **Found:** the bathroom's wall tiles are model material `stone` (60 × 30, `build_textures.TILED`, only the bathroom uses it), the WC's
  splashback `tile_w` (15 × 15, one panel, `gridFrom`). Both are items of kind `finish` (`bath.tiles`, `wc.tiles`), not in the house file's
  `items` (`export_house.EDITABLE`), so a tap on them opens no card today (`pickItem`: `HIT` misses, `finAt` skips non-palette keys).
- **Tiles, the plan:** a new part `room3d/24_bath.js`. Slots `S.fin[room][90]` (style key) and `[91]` (grout key); they pass
  `pull_edits.finishes` (two digits) and never clash with the walls' 30 + n. Draw a tile by swapping the material's own `map`,
  `normalMap` and `roughnessMap` (only those it already has: adding one is a new program) for canvas textures drawn at the tile's size,
  `texture.repeat` = the photo's metres over the pattern's (no new shader; check `gl.info.programs` before and after); `color` white while
  shown, the originals kept for "The plan's". Hooks (one line each, merge-friendly): `finAt` (a hit on `stone`/`tile_w` → slot 90),
  `finCard` (slot 90 → the tile card), `finClean` (a line before `if (ok)`), `finLook` (`|| tileLook(s, v)`), `finApplyAll` and `finHold`
  (call the apply), `roomUps` (the cost: area from the house file's `stone`/`tile_w` boxes, two largest sides, × 1.1 × £/m² plus a
  tiler's £20–50/m²). Card id `fin:<room>:90` so Undo, Hold to compare and Changes work as on a wall's card. ESLint's `no-func-assign`
  rules out wrapping `finClean`.
- **The WC's suite, the plan:** HCAT pieces of kinds `toilet` and `basin` (names via a non-enumerable `HCAT_KINDS` entry so the add card's
  chips don't show them), `shop: "Wickes"`, `p`, `url` so `hcLine`, the shop link and `upCat` work as N219's. Hook `swapKind` (a first line:
  `wc.toilet`, `bath.toilet` → toilet; `wc.basin`, `bath.vanity` → basin: the basin's `up` 64 fails its > 20 test) and `swapBox` (a line
  after `b[4] = ...`: a floor piece from the floor, `it.b[1] - it.s[2]`; a hung basin's rim where the old one's was, 80 in the WC, 86 in
  the bathroom (`survey_data`); a corner basin to the nearer end of its wall). `checks.py sizes` and `pull_edits` read the catalogue's
  keys from `08_house_catalogue.js` only: add `24_bath.js` to both regexes. WC: x 374.6–467, z −309 to −134.6; its door's swing a quarter of
  58 from the hinge at x 448 into the room (z to −191): a corner basin by the door hits it, by the back wall the toilet.
- **Cited, read 23 Nov:** `fit.SOURCES` `n225tiles` (white metro 15 × 7.5 £23, square 10 × 10 £48, large 60 × 30 £16, sage metro
  15 × 7.5 £21.33, zellige-look 10 × 10 £36.86; grout white, grey, charcoal; a tiler £20–50/m²) and `n225suites` (Portland, Cleveland,
  Nuie Bliss back-to-wall, Siena wall-hung on a Duplo One 82 frame; Emma pedestal, Galeria semi-pedestal, Newport corner, compact vanity).

### Section 34 (N286–N292, 25 Nov 2026): where to start, for the team that builds it
- **The cause of "furniture in the wrong rooms":** `ixSetups` and `ixAdd` (`media-wall/src/room3d/24_ideas.js`) pick a piece by kind
  (`ixCands`: any `HCAT_ADD` piece of that `k`, its words first) and place it with `ixSpot` → `spotFor` (`08_house_catalogue.js` ~578):
  every 5 cm along each of the four sides of `H3R(room)` (the room's box `[x0, x1, z0, z1, y]`, not its real outline), the first clear
  of the room's pieces and `roomWhy` (walls, notches, eaves, roof). Nothing asks whether the piece suits that room or that wall. The only
  guard is each `IX_THEMES` row's `only` / `no` regex on the room id; `+ Add storage` (`IX_STORE`: shelves, chest, shoes, wardrobe, unit)
  has none. Rooms in two parts (`master` + `master_1`, `bathroom` + `bathroom_1`) and L shapes rest on `R.HOUSE3.fit.notch`.
- **What to build on:** N243's spots (`house/storage_ideas.py`: `_spots()`, `fits_spot()`, `_tester()` the shared fit test, `reserves()`
  the walks kept clear; `checks()` run by `check_model.py`) are storage nooks only; N286's places extend the same data (one list, one
  tester), shipped in `data/ideas.json` (bump `v`, keep `ixLoad` reading v1 rows). The kinds' clearances are `DZ` (24_ideas.js) and
  `docs/DESIGN.md` (cited): use one table for both, from Python into the JSON.
- **Drawing a made-to-fit piece (N289):** `hcMake(kind, look, mat, mat2, count)` and the builders at the top of `08_house_catalogue.js`
  (`hcChest` etc.) draw a box-built piece from W, H, D; the house's oak is the `woodwork` material (`house/model.py`, FIN kind 3). A
  new builder that reuses existing materials adds no shader programs (`tools/perf_budget.json`'s `shaders_first`); a new material does.
  Its cost rows and sources go in `media-wall/src/fit.py` (`SOURCES`), one line each, options only (no `UPC` build or buy rows).
- **Moving a piece (N287):** the drag is in `13_edit_room.js`; `clashes(id)` and `roomWhy` say what it hits. Snap to a place there.
- **Phones:** cards use N285's one structure (`renderAct` in `16_cards.js`: a bottom sheet, one sliding row of choices). Keep Ideas'
  card to it; `check_site.py`'s PHONEUI step fails a control under 44 px or overlapping.
- **Checks:** `check_site.py`'s IDEAS step (N284 fixed it) opens Ideas in bedroom 2; N292 adds IDEAS2 for every room.
- **N290, N291 built:** `ixScore`, `ixMadeSetup`, `madeSpot` (24_ideas.js); made rows become HCAT entries keyed by their id (`pr` their price range, `upCat` reads it; `made` their place). `ixGlow(room)` the floor glow (one MeshBasicMaterial while Ideas is open), `ixPlaceCard` (card id `ixpl:room:i`), `ixPlaceSel` outlines with `selPiece`, `ixPut` puts a piece in a place. An under-slope piece is drawn square (its `ends` not used yet).
- **N287 built:** `placeSpot(rid, key, ...)` (08_house_catalogue.js) is `spotFor` limited to `HPL` (N286's places, set by `ixLoad` from ideas.json v2); `syncAdds` backs a piece on its place's wall (`placeAt`), so an L-shaped room's inner wall works. The house's drag is in `08_house_edits.js` (`hdragEnd`), not 13_edit_room.js. `R3D._dbg` has `placeAt`, `roomWhy`, `HPL`, `HCAT`. Places are few in the full bedrooms (bed2, master: lamps and plants only): honest, they're furnished.
- **N288, the shops' best (done):** `places.best(pid)` and `places.gaps()`; the catalogue is `places._cat()` (N219, N242, N243, N288 rows by
  `fit.shop_key`, plus HCAT's own pieces read from `08_house_catalogue.js` by key, no price). A nook takes what `storage_ideas.spot_fits()`
  says; a wall place what its `kinds` take at its size. Shop rows of kind "plant" have no `hcMake` builder: plants come from HCAT's four.
- **N289, made to fit (done):** `bespoke.pieces()`; each piece's `look` is an HCAT builder (`st_*` reused, `mf_*` new, all `k: "idea"`, the
  artisan oak). `mf_slope` takes a 6th argument `lo`, its height at u = 0 (its top rises to H at u = W); `made` rows carry `ends` (the
  roof's height at the wall's low and high coordinate) so the placer can turn it. Nothing shows them yet: N290/N291 put them on screen.

