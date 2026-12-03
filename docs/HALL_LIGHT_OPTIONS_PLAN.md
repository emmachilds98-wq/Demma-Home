# Plan: switch the hall's ceiling light between three (N349)

**Built 2 Dec (options):** `survey_data.HALL_LIGHTS` / `HALL_LAMPS`, carried on the hall's light (`opt`, `lamps`); drawn in `23_finish.js` `finOptDraw` / `finLampDraw`; set-up slot 98, lamp slot 99; one point light still. Not built yet: dragging the run's ends and each cup (the chips set the set-ups). Emma's answers (2 Dec): the Cup Basic Set, 5 cups (Paulmann 94465, chrome matt, about £100, lamps apart); the bar's 4 m is the strip's length in all (the 43 × 37 frame, as drawn).

Emma, 2 Dec 2026: "Put a plan in the repo for the next team to build an option to exchange lights in the entrance way between the one
we just built and the two attached". Plan only: build it as its own row (`python3 tools/claim.py N349`). Options only: one line each,
no buy rows or build steps in the PDF until Emma picks one.

## The three lights

| | Light | What the shop says | Drawn as (E where the shop is silent) |
|---|---|---|---|
| A | **QAZQA Annuschka**, black, 150.8 cm, LED, 3-step dimmable, adjustable ([Lampandlight](https://www.lampandlight.co.uk/ceiling-light-black-150-8-cm-incl-led-3-step-dimmable-adjustable-annuschka)) | The 300 cm one (ManoMano): 13 wide, 10.2 high, a 13 × 13 × 3.5 plate, warm white, steel | **Built (N348, redrawn 2 Dec as Emma described it).** N370: three slim bars lit underneath, hinged end to end (the listing's picture), the 300 cm length straight down the hall from the plate to the living room's door, a leg up at its end, middle step (`survey_data.HALL_LIGHT`, `model.pendants` "bar") |
| B | **Paulmann CorDuo Cup** individual spot, GU5.3, max 10 W, 12 V, matt white/chrome, £28.95 each, no lamp ([Paulmann 94468](https://uk.paulmann.com/p/corduo-cable-system-cup-individual-spot-gu5-3-max.-10w-12v-matt-white-chrome/94468)) | 58 Ø, 124 × 100 × 58 mm, clips on a CorDuo two-wire cable (wires 160 mm apart), wall or ceiling; 12 V, so no wall dimmer; lamps sold apart (e.g. 28758, 6.5 W, 445 lm, 2700 K, 3-step dim, £10.95) | Needs the CorDuo cable set and its transformer (not on that page: E, ask Emma which set). Two wires 16 apart, about 10 under the ceiling, from the ceiling point down the hall's middle to about 30 short of the front wall; **four cups** (E) spaced along it, each tilted toward a wall it lights (the tapestry, the mirror, the racks, the front door) |
| C | **Purry Home 360° Rotatable light bar**, black or white, warm white / white / dimmable, from £133.95 (4 m) ([Purry Home](https://purryhome.com/products/360-rotatable-light-bar)) | Aluminium and acrylic, flat, "hugs the ceiling", pivoting LED strips, 12 W and 100 lm a metre, hardwired; sizes "43 37 6 cm" (axes not said), 4/6/8/10 m of strip | A flat black frame 43 × 37 × 6 on the ceiling point with its strips turned (E: four bars, each turnable), warm white, the shortest (4 m). **Ask Emma** what the 4 m means before drawing it bigger |

**N373 (Emma, 2 Dec): C is one long pole**, "from front door end to the living room" (the listing's photos: a slim black pole along a corridor's ceiling, its strip turning about it; sold by length, made to size). Drawn so: x 342, z 68 to 414, 3 Ø, 6 under the ceiling on two wires, fed from the ceiling point (it stays put); the strip up the ceiling by default, to the tapestry or down. The frame and the moved point below are replaced.

## Layouts: the best light for the hall (Emma, 2 Dec: "Plan how the one on a line should be designed to best light the hallway")

The hall (cm, the model's frame): the corridor x 303.5–380 from the living room's door (z 45) along the tapestry to the stair box's end
(about z 264), then the wider part by the front door, x 303.5–467, z 264–420 (bench and mirror on the party wall z 264–355, the wide rack
z 356–419, the tall rack in the front-left corner, the radiator on the other wall z 276–364). The ceiling point is at (345, 355).

**B, the CorDuo cable (its default set-up):**
- One straight run down the corridor's middle, x 345 (the wires at 337 and 353, 10 under the ceiling), from z 80 (a wall anchor clear of
  the living door's swing) to z 395 (an anchor on the front wall side, 25 short of it). The transformer at the ceiling point, its feed
  dropping onto the wires there; no second run (a cable can't turn a corner without a mid support, and one line reads calmer).
- **Five cups**, each a 445 lm, 2700 K lamp (28758, its middle step) so the hall stays soft:
  1. z 105, straight down: the living room's doorway.
  2. z 175, tilted 30° toward the tapestry (+x): the tree, from the side, so its folds show.
  3. z 245, tilted 30° toward the door down and the tapestry's end.
  4. z 320, tilted 35° toward the mirror and bench (+x): you see yourself lit, no glare in the mirror (not aimed straight at it).
  5. z 390, tilted 25° toward the front door (+z): the door, both racks and the mat.
- Spacing about 70, so the pools of light meet on the floor; nothing aimed at eye height down the corridor.

**C, the light bar (its default set-up):**
- On the ceiling point, its long side along the hall (z), so its light runs toward the living room and the front door.
- "Rotatable as it would be too" (Emma): two turns, as the real one: the **whole bar turns** about the ceiling point (0–360°, default 0°
  along the hall), and **each strip pivots** about its own length (−90° to +90°, default: the two outer strips 30° out, washing the
  tapestry and the mirror wall, the middle ones straight down).
- Warm white, dimmed to about half (100 lm a metre is low already; the 4 m one is about 400 lm, so the hall's other light stays the
  doorways' spill: say so on its card).

## Editable in the app (later, its own steps)
- **B:** in the hall's light card, the run's two ends dragged along the ceiling (snapped 5 cm, kept inside the hall and clear of the
  doors' swings); tap a cup to slide it along the wire and aim it (a tilt and a turn, 5° steps); add or take away a cup (1–8); its lamp's
  step 1–3.
- **C:** a dial for the bar's turn (15° steps, or drag round the ceiling point in 3D), a slider for each strip's pivot, its step.
- Both kept as the hall's finish (`S.fin`, slot 8 the fitting, a new slot for its set-up as short text, e.g. `c:0,30,0,0,30`), so
  Share, Send and the plan carry them; each change one undo step (N263's undo); the light follows (its point light moved to the
  lit middle, its glow cards with the cups and strips). The model's set-ups in `survey_data.HALL_LIGHTS` are the defaults "The plan's".

## Where the ceiling point is, and whether to move it (Emma, 2 Dec: "only move it if it would really benefit the room")

The hall's one ceiling point is at (345, 355): over the walk line (the corridor's middle is x 342) and 65 in from the front wall, in the
wider part by the door (Emma's photo of 2 Dec shows the bare bulb there). **Keep it for A and B.** A's bar and B's cable both reach
the corridor's far end from it, so moving it buys nothing and costs an electrician and a patched ceiling.
**For C only, a move would help:** the bar is 43 long, so on this point the living room's end of the corridor (3 m away) stays dim.
Moved to (342, 235), the middle of the hall's length (z 45–420) on the same walk line, it lights both ends evenly. So: if Emma picks C,
draw it on the moved point and show the move as one line (an electrician, about an hour); A and B stay where the point is now.

## Lamps for the hall (options: one line each until Emma picks)

Where a lamp works in this hall, and a distinctive one for each place (rough cost; sizes from the makers):
1. **The bench's tall cube by the mirror** (30 × 30 top, 55 high): a soft glow at sitting height, lighting your face in the mirror
   from the side. [Vitra Akari 1A](https://www.finnishdesignshop.com/en-gb/product/akari-1a-table-lamp), Isamu Noguchi's paper and
   bamboo lantern (about 23 Ø × 34; about £250): its warm paper glow goes with the tree tapestry. The socket is right beside it.
2. **Or, cordless, the same cube:** [Flos Bellhop](https://flos.com/en/gb/bellhop/M-bellhop.html) by Barber Osgerby (about
   12.5 Ø × 21, rechargeable, dimmable; about £170), so no cable across the bench; brick red or matt black.
3. **A wall light by the stairs' end:** the hall's socket is on the party wall, to the right of the bench and the mirror by the stairs
   (Emma, 2 Dec), so the wall light goes there and nothing crosses the hall: on the party wall over the socket, 180 up, its arm out
   and its head turned back along the corridor onto the tapestry and toward the living room's door, its plug straight down.
   [Anglepoise Type 75 Mini wall light with plug](https://www.finnishdesignshop.com/en-gb/product/type-75-mini-wall-light-jet-black)
   (jet black; about £200). With lamp 1 or 2 on the cube, both share that socket (a double socket or a short extension).

Not suggested: a floor lamp (the corridor is 76 wide and the front part is the shoes' and the door's), anything on the racks.
Build: each one an Ideas piece for the hall (`house/places.py`), lit by evening as the house's other lamps (`survey_data.LAMPS`, a glow
card in 09 `bulbHalos`); no buy row until she picks.

## How to build the switch (for the next team)

1. **Data** (`house/survey_data.py`): `HALL_LIGHTS = dict(annuschka=..., corduo=..., rotabar=...)` with each one's sizes, source and
   default set-up (A's arm angles and step, B's cup count and tilts, C's strip turns); `HALL_LIGHT` stays A's (the plan's).
2. **Drawn** in the viewer, as the existing fitting swap does: `23_finish.js` `FIN_FITS` / `FIT_DROP` / `finFitApply` already swap a
   room's ceiling light (the plan's group `FIN_PEND[room]` hidden, the chosen one laid). Add the three for the hall only (A as "The
   plan's"), B and C drawn in `finFitApply` from `HALL_LIGHTS` (B: two thin wires and four cup lathes; C: a frame and four `bar_lit` strips).
3. **Lit**: one point light still (no new lights or shaders: `tools/perf_budget.json`). Per fitting a drop and a level: A 10 and its
   step (`L.dim`, 09 `lightAt`), B 12 and about 0.9 (four 445 lm cups), C 6 and about 0.5 (400 lm on 4 m). B's cups and C's strips get
   the soft glow cards (09 `bulbHalos`), A keeps its lit diffuser.
4. **Adjust**: in the hall's light card, A's step (1–3), B's tilt (all toward the walls, or all down), C's strips (flat, or turned to the
   walls). Kept as the room's finish (`S.fin`, slot 8 and a new slot for the set-up), so Share and Send carry it.
5. **Checks**: `tools/checks.py --quick` and the privacy check; one look in the hall. Each option one line in the plan's Options list
   (what, where, size, rough cost, source) until Emma picks; then the picked one gets its buy row.

Questions for Emma when it's built: which CorDuo cable set (B), and what "4 m" covers on the light bar (C).
