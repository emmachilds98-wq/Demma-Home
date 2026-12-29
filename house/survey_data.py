"""v58: the house's sizes until the client measures (phase 0 stand-in). Every number is deduced from what we have, and says how.

Coordinates are the 3D room's: centimetres; x from the living room's east wall going west, z from its chimney breast's face (the window
wall's inside face is z -309, the front of the house +z), y up from the living room's floor.

Sources: M = measured by the client (inputs/room_sketch_accurate_mm.png); P = read off the client's corrected plans (inputs/
plan_*_corrected_25oct.jpg) at the living room's scale; F = the agent's front photo (inputs/photo_house_front_25oct.png), the garage
door (a standard 7 ft × 6 ft 6 in up-and-over, 213 × 198) for scale; B = the agent's back photo (inputs/photo_house_rear_24oct.jpg),
the living room's measured window (235 wide, 73 from the east wall) for scale; E = our estimate (usual UK construction).
When the client measures, the measured number replaces ours here (and the source becomes M)."""

# The living room, measured (M). It runs the house's full width inside, so it is the ruler for every plan.
LIVING = dict(w=467.0, d=347.0, ceil=235.0, window_x=(73.0, 308.0), window_y=(88.0, 212.0), src="M (window height E)")

# Each corrected plan's inside faces in its own pixels (P): east, west, back (north), front (south). Its scale: the inside width in
# pixels over the living room's measured 467; the depth then reads about 780 on all three floors (ground 779, first 781).
PLAN_PX = {
    "lower": dict(E=985, W=262, N=285, S=1515),
    "ground": dict(E=965, W=225, N=270, S=1505),
    "first": dict(E=975, W=240, N=295, S=1525),
}
# the client: "the office / bedroom 3 is 2.25m wide on the desk side": the landing can't give way (its photo), so the front wall is
# 28.4 further out than the plans read (front inside face 499.4; the master bedroom 4.5 m, the agent's 4.45). The plans keep their scale
# (plan_d); past FRONT_OUT[floor] (cm on the plans' scale) everything moves out with the wall. On the ground floor the porch and the two
# cupboards keep the plans' depth and the hall runs on (measure them).
INSIDE = dict(w=467.0, d=808.4, plan_d=780.0, back=-309.0)   # P + client: the front inside face at -309 + 808.4 = 499.4
FRONT_OUT = {"lower": 440.0, "ground": 380.0, "first": 440.0}

# Levels (E unless said): the living room's measured 235 ceiling with 25 of floor between storeys; the garage and the drive a step down.
LEVELS = dict(lower=-260.0, ground=0.0, first=260.0, ceil=235.0, slab=25.0, garage=-15.0, drive=-15.0, lawn=-260.0)

# the plants in the gardens (B, E until measured; trees aren't for the tape, so no Measure rows). The cordyline: the back photo
# (photo_house_rear_24oct.jpg) shows it by the path near the right-hand (west) fence about 4.5 m out from the house. It is ours (the
# client, 29 Oct 2026: "the palm tree is in my garden and not next door"; V1.4 had read the view from upstairs as next door's): about
# 5.6 m tall, forking at about 2 m into six heads of long narrow leaves (each about 110 long), the crown about 3.8 m across.
# the far end (the view photos, on v48's fitted camera (garden_window.py, in git history): the lawn runs to the trees at about 17 m, the far fence at
# 25): a conifer just right of our garden's middle, about 19 m out, about 11 m tall; behind it to the left a clump of four tall pale
# stems in leaf by summer (photo_garden_summer_24oct.jpg), about 15 m; next door's (west) dark evergreen at its end, about 7.5 m
PLANTS = [dict(id="cordyline", kind="cordyline", x=435.0, y=-260.0, z=-787.0, h=560.0, fork=200.0, heads=6, spread=380.0, r=13.0, leaf=110.0,
               src="B: the back photo (photo_house_rear_24oct.jpg) sized against the house; in our garden: the client (E)"),
          dict(id="conifer", kind="conifer", x=190.0, y=-260.0, z=-1890.0, h=1100.0, spread=360.0, r=18.0, leaf=55.0,
               src="B: the view photos (photo_view_full_24oct.jpg), on the fitted camera (E)"),
          dict(id="end_trees", kind="broadleaf", x=250.0, y=-260.0, z=-1960.0, h=1500.0, spread=640.0, stems=4, r=14.0, leaf=70.0, cards=1800,
               src="B: the view photos, in leaf as the summer photo (photo_garden_summer_24oct.jpg) (E)"),
          dict(id="shrub_w", kind="broadleaf", x=445.0, y=-260.0, z=-950.0, h=200.0, spread=120.0, stems=3, r=2.5, leaf=22.0, cards=260, tone="red",
               src="B: the back photo: a red-tipped shrub in the west border behind the cordyline (E)"),
          dict(id="shrub_e", kind="broadleaf", x=8.0, y=-260.0, z=-420.0, h=190.0, spread=100.0, stems=3, r=2.5, leaf=22.0, cards=220, tone="red",
               src="B: the back photo: a red-tipped shrub in the east bed by the house (E)"),



          dict(id="next_evergreen", kind="broadleaf", x=640.0, y=-260.0, z=-2380.0, h=750.0, spread=620.0, stems=2, r=12.0, leaf=60.0, cards=1300, dark=True,
               src="B: the view photo, next door's end (E)")]

# THE BACK GARDEN'S DEPTH, the one value to change when the client measures: the back wall to the far fence (cm). The client,
# 16 Dec 2026: "width is great but it seems too long right now the back of the garden is probably infront of where the trees are
# now by 30cm": the far fence 30 in front of the nearest tree's trunk (the conifer, 1900 out), so the trees stood just past it (28 Dec 2026, Emma: "put trees in the garden now where they should be infront of the new fence": the conifer and the end trees now stand 2 m in front of it) (was
# 25 m, the client's 24 Oct guess). Everything else follows it: the fences, the ground, the walk, Measure's row.
# 18 Dec 2026, the client: "just shorten the garden a bit for now or give me ability to adjust and eyeball it": 120 shorter (was 1870);
# Measure's row "The garden's length to the far fence" sets it (E until she measures).
GARDEN_DEPTH = 1750.0

# the back garden's ground, from the back photo, the summer photo from the dormer and the view photos (E, sized against the
# house's openings and the garden's width; x as the house's: the east fence at -12, the west at 479). Looking out, from the west fence:
# a planted border (the cordyline, two red-tipped shrubs, muscari and primroses), the concrete path from the back door to the trees, a
# strip of muscari along its lawn side, the lawn to the trees at about 17 m, leaf litter under them to the far fence; a narrow bed along
# the east fence. A wider concrete pad joins the back door to the path. The west fence is low by the house (the view photos), close-board
# beyond; the east one lower all along (the client's photos, HOUSE.md)
# N867 (Emma, 29 Dec: "a garden storage box to the left of the back door when looking out that goes across the wall to the fence but it
# stores mainly soil and bbq things"): a lidded box against the back wall from the door's left edge (304, a few cm clear) to the west
# fence; its depth 45 and height 70 are usual sizes for such a box (E, her real ones to follow in Measure)
BACK_GARDEN = dict(x=(-12.0, 479.0), length=GARDEN_DEPTH, lawn_end=1450.0, border=80.0, path=70.0, edge=20.0, border_e=30.0,
                   pad=dict(x0=218.0, d=90.0), store_x0=310.0, store_d=45.0, store_h=70.0, fence_w=dict(low=110.0, low_to=450.0, h=180.0), fence_e=120.0,
                   src="B: the back photo (photo_house_rear_24oct.jpg), the summer photo and the view photos, sized against the house (E)")

# (N30's rest; the client, 8 Nov 2026: "make decisions for me"): ideas for the back garden, only to look at (one line each: what,
# where, size, rough cost £, source); no build, no buy rows (CLAUDE.md's core plan vs options)
GARDEN_IDEAS = [
    ("A sandstone patio by the back door", "In place of the concrete pad, out to the path", "about 4 × 3 m (12 m²)", (1000, 1600),
     "Indian sandstone £80–130 a m² laid (less.co.uk patio cost guide, 2026)"),
    ("Trellis on the low fence by the house", "On top of the west fence's low first 4.5 m", "4.5 m × 30–60 cm", (180, 340),
     "fence-top trellis £40–75 a metre fitted (nearmetrades.uk trellis guide, 2026)"),
    ("Festoon lights over the patio", "From the back wall to the fence posts", "10 m, 20 warm-white bulbs", (40, 90),
     "a 10 m IP65 festoon (simplyled.co.uk, nxt gen 8913); the price E"),
    ("A hardwood bench under the trees", "Where the lawn ends at 17 m, facing the house", "120 × 60 × 90", (95, 250),
     "2-seat hardwood benches (gardenoasis.co.uk Kingfisher £95; leisurebench.co.uk Boston £208)"),
]

# the things in the gardens (the view photos, photo_view_full_24oct.jpg; E): ours, by the house on the path's side, the round black
# table and three folding chairs (two cream recliners, a navy one); east of our fence, past the alley's house, a 3 m trampoline (green
# pad, black net) about 13 m out and a brown shed with a grey shingle roof at the end; west, next door's orange-brown shed at its end
GARDEN_THINGS = [dict(id="dryer", kind="dryer", own="ours", x=170.0, z=-1250.0),
                 dict(id="table", kind="table", own="ours", x=360.0, z=-575.0, d=90.0, h=72.0),
                 dict(id="recliner_1", kind="chair", own="ours", x=318.0, z=-500.0, turn=200.0, colour="#e6e1d6", recline=True),
                 dict(id="recliner_2", kind="chair", own="ours", x=300.0, z=-585.0, turn=270.0, colour="#e6e1d6", recline=True),
                                  dict(id="chair", kind="chair", own="ours", x=425.0, z=-520.0, turn=130.0, colour="#27324a"),
                 dict(id="trampoline", kind="trampoline", own="next", x=-370.0, z=-1650.0, d=305.0),
                 dict(id="shed_east", kind="shed", own="next", x=(-560.0, -230.0), z=(-2560.0, -2830.0), eave=-30.0, ridge=30.0, wall="#7a5a3e", roof="#5d5f62"),
                 dict(id="shed_west", kind="shed", own="next", x=(770.0, 960.0), z=(-2580.0, -2830.0), eave=-50.0, ridge=-10.0, wall="#a0603a", roof="#3a3b3d")]

# beyond the far fence (the view photos; E): a long low building with grey sheet roofs just past the fences, standing a little
# lower than the lawn, its roofs about 3 m over it (they show at the sheds' height from upstairs); then the valley, and the hill
# opposite with its terraced houses, its top a little above the living room's eye in the middle and right, higher to the left
BEYOND = dict(building=dict(x=(-2600.0, 1400.0), z=(-3150.0, -5550.0), y0=-480.0, eave=-70.0, ridge=110.0, bays=3,
                            src="B: the view photos (E)"),
              hill=dict(cx=233.0, cz=-339.0, r0=9000.0, r1=22000.0, r2=36000.0, a=(-75.0, 75.0), base=-262.0,
                        top=[(-75.0, 900.0), (-40.0, 1500.0), (-15.0, 2000.0), (0.0, 2600.0), (20.0, 4200.0), (45.0, 6000.0), (75.0, 4500.0)],
                        src="B: the view photos: the hill opposite, its houses' rows (E)"),
              trees=dict(r=(5500.0, 11000.0), a=(-80.0, 80.0), n=160, h=(500.0, 1100.0), src="B: the view photos: the valley's trees between (E)"))

WALLS = dict(outer=28.0, inner=10.0, party=15.0)        # E: cavity brick 28; stud and block partitions 10; half the party wall

# The roof (F, B, E). Front: the gutter sits just over the first-floor windows, about 480 over the drive (F) → the wall plate at the
# first floor's ceiling, 495. Back: the gutter just over the living room's window (B) → the wall plate at 270, a little over the first
# floor: the back bedrooms are in the roof (the client: "built in a loft conversion"), so the flat-roofed dormer (the client) gives them
# their height. Pitch 35° (E, typical concrete-tile roof). The dormer: from the photo, 21% of the width in from the east end and 14% from
# the west (B), matching the black marks on the first-floor plan (bedroom 2's slope 98 wide, the bathroom's corner 57) (P); its flat
# roof at 530 (E) meets the back slope 34 in front of the breast face: it covers bedroom 2 almost exactly (P: bedroom 2 ends at 37).
# three of the client's photos agree the back slope is steeper: in the bathroom the slope meets the ceiling by the sink (it "doesnt
# incline across the whole wall. it goes up to around the sink area then changes angles to be more straight"); in bedroom 2 the Kallax
# (147 high) stands in front of the low wall; outside, the dormer's windows sit right on the tiles. The back slope 50° (B + client), the
# front stays 35° (F, E); the ridge rises.
ROOF = dict(pitch=35.0, pitch_back=50.0, eaves_front=495.0, eaves_back=270.0, overhang=25.0, verge=12.0, t=22.0,
            dormer=dict(x=(90.0, 412.0), face=-300.0, top=530.0, t=12.0, roof_t=15.0))

# Openings in the outside walls: floor, side (n back, s front, e east), x span, sill and head over that floor.
OPENINGS = [
    dict(id="kitchen_window", floor="lower", side="n", x=(40.0, 220.0), sill=90.0, head=210.0, kind="window", design="bars", src="B (width), client v73 (centred on the sink, the door moved), E (height)"),
    dict(id="back_door", floor="lower", side="n", x=(228.0, 304.0), sill=0.0, head=205.0, kind="door", design="glazed", src="client v73: \"next to where that side board ends\" (the worktop, 225)"),
    # (N49, photo_wc_25oct on its back wall's corners): the reveal 63 wide, 5 off the party wall (the photo reads 3 ± 4; was 50, 410–460: E)
    dict(id="wc_window", floor="lower", side="n", x=(377.0, 440.0), sill=120.0, head=205.0, kind="window", design="bars", src="B; V3.06: the WC photo's back wall (E ±4); N478: 5 off the pipe box"),   # obscure glass (the photo of 30 Oct)
    dict(id="living_window", floor="ground", side="n", x=LIVING["window_x"], sill=LIVING["window_y"][0], head=LIVING["window_y"][1],
         kind="window", design="living", src="M", skip=True),          # the living room draws its own
    dict(id="front_door", floor="ground", side="s", x=(344.0, 426.0), sill=0.0, head=205.0, kind="door", design="porch", src="F + P (the porch's width)"),
    dict(id="garage_door", floor="ground", side="s", x=(44.0, 257.0), sill=-15.0, head=168.0, kind="door", design="garage", src="F: V2.75, a 7' × 6' up-and-over (2134 × 1829): the front photo's door against its window rows"),
    dict(id="bed2_window", floor="first", side="n", x=(112.0, 262.0), sill=90.0, head=210.0, kind="window", design="casement", src="B + P", dormer=True),
    # the client, 16 Dec (N402): "bathroom window goes all the way to the right hand wall also": facing it, the bath's side wall (x 282.7)
    dict(id="bath_window", floor="first", side="n", x=(282.7, 394.0), sill=90.0, head=210.0, kind="window", design="casement", src="B + P; client, 16 Dec: to the right-hand wall", dormer=True),   # frosted (the photos)
    # the client's photos (17 Dec, of the window wall): the window's reveal about 40 from the left wall and 47 from the stick-out
    # wall's side, its sill about 18 over the radiator's top, its head about 20 under the ceiling (was 56-239, sill 75, head 200: F)
    dict(id="master_window", floor="first", side="s", x=(41.0, 204.0), sill=90.0, head=215.0, kind="window", design="casement", src="F + the client's photos, 17 Dec"),
    # the client, 16 Dec: "wider and comes up to around the 40cm gap either side of the side walls and leaves maybe 25cm above. it is just
    # above my desk height currently": 40 in from each side wall (x 263.7, 467), its head 25 under the 235 ceiling, its sill just over the desk (74)
    dict(id="bed3_window", floor="first", side="s", x=(303.7, 427.0), sill=80.0, head=210.0, kind="window", design="casement", src="client, 16 Dec: 40 from each side wall, 25 under the ceiling, the sill just over the desk"),
]

# Doors between rooms, read off the plans (P, pixels on that floor's plan): "h" a wall running east-west at plan y, "v" one running
# north-south at plan x; span in the other direction. The living room's door is the measured model's (geometry.DOOR_X).
DOORS_PX = {
    "lower": [("wc_door", "h", 562, (290, 380)), ("kitchen_door", "v", 412, (600, 700)), ("store_door", "h", 836, (420, 530)),
              ("cupboard_door", "v", 535, (712, 818))],
    "ground": [("hall_porch", "h", 1385, (300, 410)), ("store_w", "v", 290, (1400, 1488)), ("store_e", "v", 420, (1400, 1488))],
    "first": [("bath_door", "h", 652, (395, 480)), ("bed2_door", "v", 545, (700, 815)), ("airing_door", "v", 545, (885, 990)),
              ("master_door", "v", 545, (1040, 1150)), ("bed3_door", "h", 1205, (400, 520))],
}
DOOR_H = 198.0                                          # the living room's door (export3d DOOR_H), E for the rest

# The lower flight: from the lower landing up to the hall, rising towards the front, under the living room's flight (P: the lower
# plan's stairs and "UP"; the store is under it, HOUSE.md). 13 risers of 20 (260 floor to floor). V4.55 (N238): the goings fitted (E),
# from the plan's foot to the top step at the hall's door down (the photos: its carpeted nosing top_in inside the frame), about 24.6
LOWER_STAIR = dict(x_px=(262, 405), z0_px=715, n=13, rise=20.0, top_in=2.0, src="P + C + E",
                   x=(382.0, 467.0))   # under the living room's flight, now 85 (the stairwell measured upstairs); v66, the client: "make the door align with the given gap from the hallway to the living room, the
                                       # living room has accurate measurements so adjust the other rooms": under the living room's flight
                                       # (geometry.STAIR_X, 59 wide); the plan's 92 put its side wall across the doorway

# the kitchen as it is (the client's photos, inputs/photo_kitchen_*_25oct.jpg): an L of white gloss units with black T-handles on
# legs along the east wall (x 0) and the front wall, the sink and washing machine under the window, a slimline dishwasher, a black
# freestanding cooker with the metro tiles to the ceiling behind it, the fridge-freezer by the boxed-in cupboard, a black speckled
# worktop, wall units, a breakfast bar on chrome legs, a grey wood-effect floor. Standard sizes (E): base units 60 deep, worktop at 90
# (3.8 thick), wall units 30 deep from 145 to 215; appliances 60 wide (the dishwasher 45, the cooker 50, the fridge-freezer 55 × 180).
# Runs in kitchen cm (x from the east wall, z as the house); each piece: (kind, from, to) along its wall.
# the client: "dishwasher on left with sink above slightly to the left": along the window the dishwasher next to the corner, the
# sink just left of it under the window, then the washer and a unit; a unit where the dishwasher was on the tiled wall.
KITCHEN = dict(
    north=[("corner", 0, 60), ("dishwasher", 60, 105), ("unit_dd", 105, 165), ("washer", 165, 225)],   # fronts face the room (south); v73, the client: "no unit on left of washing machine"
    east=[("corner", -309, -249), ("unit_dd", -249, -204), ("cooker", -204, -154),                          # the client: "only one cabinet there"
          ("unit_dd", -154, -84), ("unit_dd", -84, -14), ("corner", -14, 36)],                               # fronts face west
    south=[("unit_dd", 60, 97.5), ("unit_dd", 97.5, 135), ("fridge", 135, 190)],                              # fronts face north
    # the client (16 Dec 2026): "add my real double sink ... with the drainer": an inset sink with a drainer, all under the window;
    # 17 Dec 2026, the client: "make left hand side sink half size"; 18 Dec: "larger sink is right side and smaller on the left": a
    # 1.5-bowl sink (E: 101 × 48, the main bowl 34 by the dishwasher, the half bowl 17 by the drainer, both 40 front to back and 18
    # deep, a 4 bridge), both over the sink unit, the drainer over the washer; its x (x is mirrored in the viewer: higher x is on the
    # left as you face the window), and z from the back wall
    sink=dict(x=(104.0, 205.0), bowls=((107.0, 141.0), (145.0, 162.0)), bowl_z=(9.0, 49.0), deep=18.0), tiles_to_ceiling=(-214, -154),
    # the client: "two wall cupboards to the left of the oven ... pretty much flush with the wall bar around 5cm for where pipes run
    # up the corner", "3 cabinets on the wall to the right of the oven then 3 small cabinets on the right wall towards the fridge":
    # (from, to, doors)
    wall_units=dict(east=[(-304, -214, 2), (-154, 36, 3)], south=[(30, 135, 3)], over_fridge=(135, 190)), pipes=dict(x=(1.0, 4.0), z=(-307.5, -304.5)),
    # the client: "the kitchen bar on the left as you come in is in line across the wall. then the boiler is in the corner next to
    # the door above this table. it should not overlap the door": the bar fixed flush on the door's wall (legs on its room side only),
    # the boiler on that wall over the bar's door end (E: a combi 40 wide, 70 high, 30 deep, its underside at 150)
    # "it should be a table along that whole wall, boiler goes on the corner of the room on the right end of the table if you're
    # looking from the oven": from the back wall to the kitchen door's frame; the boiler in the back corner over its far end
    # N710 (28 Dec): ends 15 shorter at the wider door's frame (was -123.0)
    bar=dict(x=(304.8, 364.8), z=(-309.0, -138.0), h=92.0), chairs=[(276, -250), (276, -170)],
    # (N44, photo_kitchen_bar_boiler_30oct, scaled by the bar's 92 top and its 186 run): its underside at about 140; a white panel
    # radiator under the bar (E: 900 × 600, 15 up). 16 Dec 2026, the client: "kitchen boiler can move closer to the wall too and look
    # more like the real boiler": the photo's boiler is an Alpha E-Tec Plus (its badge), 712 × 440 × 268 (boilerguide.co.uk), hung
    # flat on the wall about 9 out of the back corner (its flue elbow runs across into that wall)
    boiler=dict(z=(-300.0, -256.0), y=(140.0, 211.2), d=26.8), radiator=dict(z=(-264.0, -174.0), y=(15.0, 75.0)),
    src="client's photos (positions) + standard sizes (E)")
# N396, N397 (the client, 16 Dec 2026: "the breakfast bar is removable but you need to suggest good replacements. boiler cover ideas
# would be great too"): options to pick (the page's Designs card), drawn off. The bar's wall (x 304.8 to 364.8, z -309 to -123):
# slim, an oak counter 30 deep at 92 on three black brackets, the stools tucked under; round, a 70 Ø pedestal table for two (DESIGN.md:
# 90 round it toward the units); tall, a 50 wide gloss larder unit at the door end (clear of the radiator, which ends at -174) and two
# oak shelves over the radiator, clear of the boiler's cover. The covers keep the Alpha E-Tec Plus's service gaps (its manual, 2.3:
# 5 mm each side, 150 below, 235 above with a horizontal flue, 450 in front: so the front lifts off), from the back wall to the
# ceiling, 2 in front of the case; no vents needed (its manual, 4.2: no air vents for cooling in a cupboard).
# N780 (the client, 28 Dec 2026: "Give the kitchen an acceptable door given the small amount of space, use various space saving options
# to avoid clunky doors everywhere"): options for her open frame (it stays the plan). Her switch sits on the bar's side (base_edits, along
# 155.9), so the wall past the frame's stairs end (z -44 to the nook's corner, 86 bare) takes a slider or a pocket. A hinged leaf either way
# doesn't fit: in, it stands across the bar's end or the way to the store; out, across the WC door or the stairs' foot (a 92 landing)
KDOOR_OPTS = dict(src="E (made to fit her 80.4 opening) + the listings in fit.SOURCES n780kdoor",
                  slide=dict(w=84.0, t=3.5, off=1.2, track=(4.0, 4.5), park=2.0),   # an 84 leaf over the opening's 80, on a soft-close wall track
                  pocket=dict(t=3.5, pull=6.0),                                     # an Eclisse kit for a 100 finished wall, a 762 leaf (its 80 frame)
                  bifold=dict(t=3.0, deg=75.0),                                     # two 39 panels, folding back against the bar's end
                  fold=dict(n=10, t=1.2, zig=1.0, keep=0.16))                       # a PVC concertina, ten slats, stacks to about 13 at the bar end
KITCHEN_OPTS = dict(slim=dict(d=30.0, h=92.0, t=3.8, brackets=(-298.0, -170.0, -128.0), stools=((322.0, -244.0), (322.0, -190.0))),
                    round=dict(c=(300.0, -216.0), r=35.0, h=74.0, chairs=((300.0, -268.0, "+z"), (300.0, -164.0, "-z"))),
                    tall=dict(z=(-173.5, -138.5), h=212.0, plinth=15.0,   # N793: 35 wide, clear of the radiator and her wider door (frame from -136.5)
                              shelves=dict(z=(-237.0, -180.0), d=25.0, levels=(118.0, 150.0))),
                    cover=dict(side=0.5, below=15.0, front=2.0, t=1.8, slat=(3.6, 1.4)),
                    # the client (28 Dec 2026: "you can remove the breakfast bar to try new designs ... the two chairs should remain if
                    # possible"): one more in the bar's own space (the back door, x 228 to 304, and its swing stay clear; nothing past
                    # z -138, her door's side; the radiator kept clear): short, the bar cut to end at -184 (over
                    # the radiator) and the 35 wide tall unit by the door
                    short=dict(z1=-184.0, stools=((276.0, -280.0), (276.0, -222.0))),
                    # N796 (coordinator for the client, 29 Dec: more without the bar): bistro, a 60 Ø table at 92 by the radiator (5 off
                    # it), her stools at its west and south sides, out of the back door's swing (z under -233 at x 228 to 304); island, an
                    # oak-topped trolley 80 × 50 at 90 on castors mid-floor, her stools on its east side (80 to the east units, 64 to the
                    # bar wall); wall, a 90 × 40 fold-down counter at 92 on the cupboard's kitchen wall (z -23.8, x 190.5 to 290.7), the cat
                    # vent under it kept, her stools in front, flat to 12 when not used. No other wall is free: the bar wall has the
                    # radiator and her door, the back wall the window and the back door, the east and front walls the units (E)
                    bistro=dict(c=(320.0, -215.0), r=30.0, h=92.0, stools=((268.0, -215.0, "+x"), (320.0, -163.0, "-z"))),
                    island=dict(x=(140.0, 220.0), z=(-180.0, -130.0), h=90.0, stools=((246.0, -170.0), (246.0, -140.0))),
                    wall=dict(x=(195.0, 285.0), z=-23.8, d=40.0, h=92.0, stools=((218.0, -86.0), (262.0, -86.0))),
                    # N791: two more covers, the same service gaps: gloss doors to match the wall cupboards; an oak frame, a cane front
                    # gas (N790): a gas pipe for a gas cooker or hob, teed off the boiler's gas pipe where it comes down from the ceiling
                    # beside it (her photo, 29 Dec: x 361.8, z -252, at 140), down to 118 under any boiler cover's base, 15 mm copper clipped to the back wall, out past the cover's front (x 330: never inside
                    # a closed cover), up to 214 over the back door (its head 205), across, down beside
                    # the window behind the washer's end (x 222), low (6 up) behind the units' plinths, round the corner and along the east
                    # wall to the cooker's gap, up to a bayonet tap at 30 (a cooker) or an isolation valve under the worktop (a hob).
                    # Not in the ceiling's pipe box: a gas pipe in a closed box needs it vented (GSIUR reg. 19(6)); about 8.5 m (E)
                    gas=dict(tee=(361.8, -252.0), tee_at=140.0, tee_y=118.0, up=330.0, high=214.0, drop=222.0, y=6.0, wall=2.5, back=-306.5, riser=-179.0, tap=30.0, valve=78.0, r=0.8),
                    src="client (16 Dec 2026: replacements and covers wanted; 28 Dec: more, a gas hob) + Alpha E-Tec Plus manual (2.3 clearances, 4.2 vents; her badge, 29 Dec: 28NX, whose Sep 2023 manual, 5.2, asks 5 each side, 150 below, "
                        "240 above with a horizontal flue, 450 in front, and 4.2 no vents) + DESIGN.md + "
                        "GSIUR 1998 reg. 19(6) (a gas pipe in a void, vented) + BS 6172 (a hob: rigid pipe, a valve under it) + E")
# N395 (the client, 16 Dec 2026: "oven should have an option of current setup and improved gas hob and oven combo. i have a mid oven for
# inbetween a tall cabinet so its raised in the air too"; "you can adjust fridge location maybe to the larder"): options, drawn off. The
# cooker's gap (east, 50) and the fridge's (south, 55: E, a 60 housing wants 60, so measure it). The fridge in the larder (N448): in the
# washer dryer's corner at the back, facing the door down the way in (a socket wanted there), the shelves over that corner off.
KITCHEN["options"] = dict(
    cooker_gap=(-204.0, -154.0), fridge_gap=(135.0, 190.0), larder_fridge_w=55.0,
    gas50=dict(h=90.0, src="Currys: Hotpoint HDG5GCB 50 cm gas cooker, twin cavity, black, 50 × 60 × 90 (currys.co.uk 10283615)"),
    housing=dict(h=220.0, oven_y=(88.0, 148.0), src="client (16 Dec 2026: her own built-in single oven) + E (a single oven 59.5 × 59.5 × 56.8; a tall single oven housing, 60 wide, as DIY Kitchens / B&Q sell)"),
    hob=dict(w=58.0, d=51.0, src="Currys: Beko HIAW64225SX 58 cm gas hob, four burners (cut-out 56 × 48: wider than the 50 unit's inside, measure) + E (a 50 pan-drawer base unit)"),
    src_gap="E (a 50 base unit and a 5 filler to match the run's, the worktop carried over)",
    # the client (18 Dec 2026): "i currently dont have gas where the oven is and maybe need other designs for where the hob could go
    # especially if we use the midi oven", "put the extractor fan options in too": electric choices, the hob's places, the hoods
    elec50=dict(h=90.0, src="Currys: Beko Pro KDVC563AK 50 cm electric ceramic cooker, black (50 × 60 × 90: E, the usual 50 cooker)"),
    ind=dict(w=59.0, d=52.0, src="Currys: Beko HIIP64430QT 60 cm plug-in induction hob, a 13 A plug (59 × 52: E)"),
    unit70=(-154.0, -84.0),
    hood=dict(z=(-214.0, -154.0), y=155.0, src="Hotpoint HSFX1.1 60 cm chimney hood (Appliances Direct); Bosch DWK67EM60B 60 cm angled glass hood, black (B&Q); "
              "Bosch Series 2 DFM063W57B 60 cm telescopic hood, built into a 60 wall cupboard (Currys); 65 over a gas hob (makers' manuals)"))
# the client (16 Dec 2026): "the larder and cupboard that sticks out in the kitchen should be accessible in first person roam and need
# design also" (model.kitchen_stores); N448 (17 Dec 2026): "larder storage sticks in the doorway, make custom furniture and storage in
# there". The larder's door (71) is nearly its width (89), so its west wall stays bare to head height: fitted birch ply shelves 28 deep
# on the stair wall (the hinge side) from past the door's swing (it reaches 111) to the back wall, five levels, vegetable crates under;
# on the back wall over the washer dryer's corner (60 × 60, 85 high under, HOUSE.md) three shelves 30 deep; one high shelf 25 deep at
# 200 over the way in (over your head). The way to the back 61 wide. The cupboard (100 deep from its door, 60 wide): shelves 30 deep on
# its far wall at 120, 150 and 180, the cleaning things in front. E: standard pantry sizes (shelves 25 to 30 deep, 36 apart)
# N920 (the client, 29 Dec 2026, her picture: "make the larder designs by default make more use of the under the stair space like this way"):
# the stair-wall designs stand 36 back into the open space under the flight (her own move of the made-to-fit cupboards: out 36), each
# piece stepped under the soffit, 1 clear; the way in to the back wider by as much
LARDER = dict(under_slope=dict(dx=36.0, clear=1.0), shelves=dict(z=(115.0, 261.0), d=28.0, levels=(28.0, 64.0, 100.0, 136.0, 172.0)),
              back=dict(d=30.0, levels=(100.0, 136.0, 172.0)), high=dict(z=(115.0, 228.0), d=25.0, h=200.0),
              cupboard=dict(d=30.0, levels=(120.0, 150.0, 180.0)), src="client (16 and 17 Dec 2026: designed, clear of the doorway) + E (standard pantry shelving)")
# N480 (the client, 18 Dec 2026: "is there anyway we can utilise the under stair space, happy to have another seperate design"): the
# void under the lower flight (x 382-467, its soffit 61 up at the larder's front to 207 at the back) opened from the larder as five
# pull-outs 80 deep on full-extension runners, birch ply fronts flush with the stair wall, each 3 under the soffit at its low end. E:
# made to fit, as under-stairs pull-out joinery is (runners 750 to 800 long, 70 to 100 kg)
LARDER["under"] = dict(z=((81.5, 114.5), (115.0, 151.0), (151.5, 187.5), (188.0, 224.0), (224.5, 260.5)), d=80.0, clear=3.0, shown=2, shown_out=40.0,
                       src="client (18 Dec 2026: the under-stairs space, a separate design) + E (made-to-fit pull-outs, full-extension runners)")
# N571/N572 (the client, 27 Dec 2026: "improve larder designs to be more functional for the space, maybe bin storage or more custom sized
# cupboards and storage"): two more choices for the stair wall (slot 104). Bins: by the door, two pull-out bin units (two 35 L bins each
# side by side is 2 x 35 wide; one 35 L bin each here: rubbish, recycling, 30 x 38 x 50 EN 840-type kitchen bins, E) fronts 56 high where
# the soffit is low, three made-to-fit cupboards behind to the soffit. Custom: base cupboards 28 deep (the way in stays 60 wide) with a
# 30 deep birch worktop at 86 for the shopping, three oak shelves 22 deep over it, a slim tall cupboard 28 deep at the back for the vacuum,
# mop and ironing board. Sizes E: made to fit, standard carcass 18 mm ply
LARDER["bins"] = dict(z=((81.5, 114.5), (115.0, 151.0)), h=56.0, bin=(30.0, 38.0, 50.0), shown_out=36.0, cup=((151.5, 187.5), (188.0, 224.0), (224.5, 260.5)),
                      src="client (27 Dec 2026: bin storage in the larder) + E (35 L kitchen bins, made-to-fit pull-outs and cupboards)")
LARDER["custom"] = dict(z=(115.0, 261.0), base_d=28.0, base_h=84.0, top_d=30.0, shelf_d=22.0, shelf_z=(115.0, 228.0), shelves=(122.0, 152.0, 182.0),
                        tall_z=(229.0, 261.0), tall_h=205.0,
                        src="client (27 Dec 2026: more custom sized cupboards and storage) + E (made-to-fit joinery)")
# N662 (the client, 28 Dec 2026: "more storage, possibly for my canvas recycling bags white and blue"): two more choices for the stair
# wall. The council's reusable bags are published as 50 litre white (mixed containers) and 50 litre blue (paper and card); their folded
# size is not (E: stood open, 36 wide, 25 deep, 55 tall, about 50 L). Everything 28 deep so the way in stays 60 wide. bags: three bays
# under a worktop (white bag, blue bag, a bin), oak shelves over; store: two bag bays, a pull-out bin cupboard, a tall cupboard at the
# back, a worktop and shelves over. Sizes E: made to fit
LARDER["bags"] = dict(z=(175.0, 261.0), front=(115.0, 174.0), d=28.0, bay_h=84.0, bag=(36.0, 25.0, 55.0), top_d=30.0, shelf_d=22.0, shelves=(110.0, 140.0, 170.0),
                      src="client (28 Dec 2026: recycling bags, more storage) + the council's 50 L white and 50 L blue reusable bags (waste requirements 2.5) + E (folded size)")
# N720 (the client, 28 Dec 2026: "the recycling bag store only needs the white and blue canvas bag and normal bin will be in the kitchen somewhere.
# make it fit beside the fridge freezer"): the two bags only, in two bays (43 wide each, the bag 36) at the back of the stair wall, beside the
# fridge (its door swings in the way in, clear of them: they are 28 deep, x 351 to 380, the fridge ends at 347); the front 60 is cupboard. No bin.
LARDER["store"] = dict(bays=((175.0, 218.0), (219.0, 261.0)), tall=(115.0, 174.0), tall_h=205.0, d=28.0, bay_h=84.0, shelves=(110.0, 140.0, 170.0),
                       src=LARDER["bags"]["src"] + " + a tall cupboard (E)")
# N790 (the client, 28 Dec 2026: "I want more designs for larder"): one-jar-deep shelves. Shallow pantry shelves 15 deep, 22 apart, floor
# to 200 on the stair wall, so every jar and tin stands in one row with nothing hidden behind; the white and blue canvas bags hang on hooks
# from a pegboard on the opposite wall by the door (the door opens against the stair wall; the fridge door, if it is in here, swings at z 140+),
# each hung 36 wide, 45 tall, 12 out (E).
# The way in stays 60 wide (379.5 - 15 to 290.7 + 14). E: made to fit
LARDER["slim"] = dict(z=(115.0, 261.0), d=15.0, levels=(22.0, 44.0, 66.0, 88.0, 110.0, 132.0, 154.0, 176.0, 198.0), hook_y=112.0,
                      peg=dict(z=(55.0, 135.0), y=(60.0, 190.0)), bag=(36.0, 45.0, 12.0),
                      src="client (28 Dec 2026: more larder designs) + E (one-deep pantry shelves, pegboard, bag hooks: made to fit)")
# N922 (her "could be expanded", 29 Dec 2026): oak crates on a frame on the stair wall, 30 deep, 3 tiers 57 apart, floor to 170 (E, made to fit)
LARDER["crates"] = dict(z=(115.0, 261.0), d=30.0, levels=(0.0, 57.0, 114.0, 171.0),
                        src="client (29 Dec 2026: the larder designs could be expanded) + E (oak crates on a frame: made to fit)")
# N791 (same message): a pantry with a coffee station. On the stair wall: base cupboards 28 deep with a drawer row, a birch worktop at 90
# with a compact capsule machine side-on (Nespresso Essenza Mini, 8.4 x 33 x 20.4, nespresso.com) and a kettle on it, a new socket, a mug
# rail under glass-fronted wall cupboards 28 deep (140 to 205, a warm strip under), and a bottle rack 32 wide at the back. 60 to walk.
LARDER["coffee"] = dict(z=(115.0, 228.0), d=28.0, base_h=86.0, top=2.4, wall=(140.0, 205.0), rack=(229.0, 261.0), rack_h=205.0,
                        machine=(8.4, 33.0, 20.4),
                        src="client (28 Dec 2026: more larder designs) + Nespresso Essenza Mini size (nespresso.com) + E (made-to-fit pantry)")
# N664 (the client, 28 Dec 2026: "an air vent on the side that looks towards the back door, its big enough for them to climb through and it no
# longer has a cover"): the cleaning cupboard's wall to the kitchen has an open vent hole, its cover gone. (axis, line): the wall's own;
# a, b along it; y up from the floor. E: 26 wide, 28 tall, from 3 up, as in the client's photo (low in the wall, a little way along from the door)
WALL_HOLES = [dict(id="cupboard_vent", floor="lower", axis="x", line=-23.8, a=227.6, b=253.6, y=(0.0, 31.0),
                   src="client (28 Dec 2026: an open vent, big enough to climb through; later that day: more central on the wall, on the floor) + E (26 wide, 31 tall, middle of the wall)")]
# N663 (the client, 28 Dec 2026: "making the other cupboard that isnt the larder into a cat home for my 2 cats ... a good sensory chill out
# area, climbing shelves, tree, scratchers, beds etc"): an option for the cleaning cupboard (100 along x from its far wall, 60 across, 235
# high, its door on the kitchen side with a grille high up, the open vent hole in its north wall, N664). Sources (read 28 Dec 2026):
#  - CatsPlay, "Cat Wall Shelves: How to Plan, Choose & Install a Full System" (catsplay.com, 13 Apr 2026): 12 to 18 in (30 to 45 cm) between
#    surfaces; no dead ends, two ways on and off every route in a multi-cat home; 18 in (45 cm) deep lounging perches with 10 in (25 cm)
#    transit shelves; mixed textures (solid wood, sisal, carpet); brackets into studs; solid wood at least 3/4 in (19 mm); systems rated
#    50 lb (23 kg) or more because a landing cat's lever load is far more than its weight
#  - Toronto Humane Society, "Vertical Space for Cats" (3 Jul 2026): heights comfort cats; a lookout to watch from, a retreat to step away to
#  - Toronto Humane Society, "Sensory Enrichment Tips for Feline Friends" (16 Feb 2024): sight (prey-like toys, rotated), sound (bells,
#    water), touch (sisal, carpet, soft beds), smell (cat grass, catnip), play (feather wands)
#  - Catster, "Best Tall Cat Scratching Posts" (2026): the popular posts are 32 to 34 in (about 80 to 85 cm) so a cat can stretch right out,
#    on a larger base for stability
# E (ours): 38 between steps; transit 25 deep, lounges 40 deep (the cupboard is 60 across); the post 85 on a 30 base; the room kept for
# climbing, scratching and rest (the client's cupboard is about 1.0 x 0.6 m, so no litter and no food in it, they are kept elsewhere)
CAT_HOME = dict(transit_d=25.0, lounge_d=40.0, post_h=85.0,
                steps=((38.0, 196.0, 232.0, 25.0), (76.0, 232.0, 268.0, 25.0), (114.0, 196.0, 240.0, 40.0), (152.0, 240.0, 276.0, 25.0), (190.0, 232.0, 288.0, 40.0)),
                src="client (28 Dec 2026: a cat home for 2 cats, sensory) + CatsPlay and Toronto Humane Society cat-shelf and enrichment guidance, Catster scratching-post sizes (read 28 Dec 2026) + E (made to fit)")
# N792 (the client, 28 Dec 2026: "improvements on the cat cupboard"): a real cat flap in the open vent, so the cats can be kept in or out.
# The flap's size is ours (her cat hole's size is still to come): a PetSafe Staywell 4-way locking classic flap (petsafe.com: frame 22.3 x
# 22.3, flap opening 14.0 x 16.2, cut-out 16.9 x 16.9), set in a painted board that fills the 26 x 31 hole, its cut-out 9.3 up (E: about
# belly height). Change these numbers when she measures. Only the cupboard has a way in: nothing of the cats' goes in the boiler cupboard.
CAT_FLAP = dict(frame=(22.3, 22.3), opening=(14.0, 16.2), cutout=(16.9, 16.9), y=9.3,
                src="PetSafe Staywell 4-way locking classic cat flap (petsafe.com sizing chart, read 28 Dec 2026) + E (its height; her hole's size still to come)")
# N794 (the client, 29 Dec 2026: "make sure we can fit food and water if needed so 2 wet food metal bowls, 1 shallow china dry food plate/bowl
# and one water bowl metal ... make these the default for the plan"): the cat tree layout (hers, in her link) is now the plan's cupboard. The
# food on a grey silicone mat under the warm shelf, the water bowl apart in the far corner (cats drink more with water away from food). E sizes:
# steel bowls 13 across, 4 deep; the china plate 16 across, 2.5 deep; the water bowl 18 across, 6 deep.
CAT_FOOD = dict(mat=(226.0, 261.0, 8.0, 32.0), wet=13.0, dry=16.0, water=18.0, src="client (29 Dec 2026: food and water bowls) + E (bowl sizes)")
# N795 (the client, 29 Dec 2026: "There's a plug in the cat cupboard about 3/4 of the way up the wall on the back wall from the door, it
# currently plugs in the fridge ... could plug in their heater ... more of a real product"): the socket on the far wall (from the door), 175 up,
# 30 in from the vent wall (E: placed from her words); the fridge behind that wall plugs in through it. The heat: a Pet Remedy low voltage
# heated pet pad (viovet.co.uk, feedem.co.uk, read 29 Dec 2026: 42 x 38, 15 W through a 12 V AC adaptor, two thermostats, 30 to 35 C,
# a 2.7 m chew-resistant sheathed cable; about 42 pounds), under a fleece on a 42 x 38 oak warm shelf at 60 in the tree layout (in place of the
# hammock), its cable in white trunking down the wall to the socket (about 1.9 m). The fridge (about 100 to 150 W) and the pad (15 W) share a
# double socket easily; if it is a single, fit a double rather than an adaptor.
CAT_HEAT = dict(socket=dict(y=175.0, z=30.0), pad=(42.0, 38.0), shelf_y=60.0, shelf_x=(244.0, 286.0), w=15,
                src="client (29 Dec 2026: the socket, a real heater) + Pet Remedy low voltage heated pet pad (viovet.co.uk, feedem.co.uk, read 29 Dec 2026)")
# N793 (same message): the cupboard shared, cats and cleaning. A slatted oak screen with a gate 33 in from the door keeps the cleaning side
# (the stick vacuum on its dock, mop and broom clips, the ironing board, a lockable cabinet for the sprays at 150) from the cats' side (the
# vent's lobby kept clear, shelves 38 apart up the far wall to a lookout, a bed, a sisal board on the screen). E: made to fit
CAT_SHARE = dict(screen_x=259.0, shelves=((40.0, 194.0, 226.0, 25.0), (78.0, 226.0, 257.0, 25.0), (116.0, 194.0, 226.0, 35.0), (154.0, 222.0, 257.0, 35.0)),
                 src="client (28 Dec 2026: improve the cat cupboard) + CatsPlay shelf spacing (CAT_HOME) + E (made to fit)")
# N810 (the client, 29 Dec 2026: "Litter trays can be built anywhere in the house ... larder or in my downstairs bathroom one and one in the
# hallway entrance"; two cats). Guidance read 29 Dec 2026: International Cat Care "Choosing a litter tray" and Battersea "Cat litter trays"
# (a tray 1.5 times the cat's length, quiet, away from food, water and busy spots, one a cat plus one), Cats Protection "To pee or not to
# pee" (jumbo 49 x 38 the least; not by external doors or thoroughfares), the Catit Jumbo listing (zooplus: 54 x 49 x 46.5, a way in
# 21 to 24 wide and 26 high, a carbon filter). The tray here 60 x 42 (E, a jumbo open tray). The WC is left out: 34 beside the toilet,
# the door's swing and the basin take the rest. Larder: a drawer in the void under the stairs, its front flush with the stair wall (the
# way in keeps its 60), shelves past it. Hall: the bench 48 deep (was 35), its height kept (45, 42 inside); the way in at the end away
# from the front door. Sizes E: made to fit
LITTER = dict(tray=(60.0, 42.0, 14.0), hole=(23.0, 26.0),
              larder=dict(z=(115.0, 187.0), d=78.0, shelves=(190.0, 261.0)),
              hall=dict(x=(419.0, 467.0), z=(268.0, 368.0), h=45.0, split=332.0),
              src="client (29 Dec 2026: litter trays built in) + International Cat Care, Battersea, Cats Protection guidance and the Catit Jumbo listing (read 29 Dec 2026) + E (made to fit)")
CHALK_DOORS = []   # the kitchen's two (the store's, the cupboard's) swing now: model.DOOR_LEAF; N651: the boiler cupboard's too
# the client: "remember to include the bin cupboards in my entrance doorway too. there's a step before the front door and 2
# cupboards, one left and right, then front door ahead": the porch is open to the street (the front photo: white inside, the door set
# back); the stores either side are the bin cupboards (white doors into the porch). Bins (E): a 240 L wheelie bin 58 × 74 × 107 (EN 840),
# kerbside recycling boxes 60 × 40 × 35. Left and right as you face the house: left the west cupboard, right the east.
PORCH = dict(bin_240=dict(w=58.0, d=74.0, h=107.0), box=dict(w=60.0, d=40.0, h=35.0), src="client (layout) + EN 840 / standard boxes (E)")     # the client: chalkboard doors, the two in the cubby and upstairs
# its surround off the front photo, scaled by the windows and the garage door: pilasters 26 wide (outer 138), the frieze
# from the door's height to 222 (the opening's head at the door's top), the pediment to 274 (F, E ±10)
PORCH["surround"] = dict(pil=26.0, head=DOOR_H, top=222.0, apex=274.0, src="F: the front photo (V2.75), E ±10")

# bedroom 3, the office, as the client plans it (inputs/photo_office_*_25oct.jpg: "the desk will be replaced with a straight oak
# desk. One of the PCs will go to the living room but the one next to another setup will stay. As well as the overhead shelf"). The
# room: x 283–467, z 274–499 (v68; the front wall, its window x 327–423); the side wall the shelf is on is the party wall (x 467).
# Sizes E: a desk 74 high, 70 deep, 180 long; 27-inch monitors (62 × 37, stacked on a pole); a mid-tower PC 23 × 46 × 45; the shelf
# 160 × 25 at 205 (from the photo, just under the ivy); a 76 × 56 pegboard (IKEA SKÅDIS size) under it by the corner.
# the client: "remember its two setups in the bedroom 3 also side by side. it can be seen in the image i gave you": along the
# party wall from the back, the stacked pair (pink keyboard, the white PC under the desk), then by the window the side-by-side pair
# (two 27-inch, 61.5 × 37 each: E; black keyboard, the mic on its boom arm, the glass PC under the desk). The oak desk runs wall to wall.
# the room 225 deep (z 274.4–499.4), the window in the middle of the front wall (x 326.9–422.9), the desk wall to wall.
OFFICE = dict(desk=dict(x=(397.0, 467.0), z=(275.5, 498.4), h=74.0, t=3.0),
              dual=dict(z=(374.0, 497.0), y0=96.0, h=37.0), pc2=dict(x=(413.0, 458.3), z=(469.4, 492.4), h=46.6), chair2=(370.0, 443.0),
              shelf=dict(z=(300.0, 488.0), d=25.0, y=205.0, t=4.0), pegboard=dict(z=(406.0, 482.0), y=(118.0, 174.0)),
              monitors=dict(z=(290.0, 352.0), y0=96.0, h=37.0, gap=3.0), pc=dict(x=(413.0, 458.3), z=(288.0, 311.0), h=46.6),
              # 17 Dec 2026, the client: "it should be on a boom arm attached to the shelf above the desk" (it stood through the
              # screen by the window): clamped to the shelf's front edge, hanging, the mic just over the screens' top (E)
              mic=dict(dz=16.0, x=12.0, y=148.0, elbow=(26.0, 172.0)),
              chair=(370.0, 321.0), radiator=dict(x=(323.0, 408.0), y=(15.0, 65.0)),   # 17 Dec, the client: under the window (centred on it)
                # the tall cupboard out (the client: "we will not be keeping it")
              # the client (12 Nov 2026): "add 2 of these shelves in bedroom 3 on the wall behind the seats in artisan oak": the
              # vidaXL wall cube shelf, 12 compartments, artisan oak (its listing: 100 × 18 × 100, compartments 24.5 / 31 / 38.5 × 18 × 23, so
              # four rows of three, boards 1.5), side by side on the wall behind the chairs (its face x 264), 9 apart and 8 in from each end,
              # hung 112 to 212 (clear of a seated head, 23 under the ceiling); "a fold up 80cm oak shelf ... folded down beneath the shelf on
              # 2 large lift up arms": 80 long (the client), a cut of the desk's oak, hinged at the desk's height under the gap, 40 deep and its
              # two folding arms (E)
              cubes=dict(x=264.0, z=((282.0, 382.0), (391.0, 491.0)), y=112.0, w=100.0, h=100.0, d=18.0, t=1.5, cols=(24.5, 31.0, 38.5),
                         src="client's listing: vidaXL wall cube shelf, 12 compartments, artisan oak, 100 × 18 × 100 (Amazon B0DKF3DMN7)"),
              flip=dict(z=(346.5, 426.5), y=74.0, d=60.0, t=3.0, arm=(40.0, 4.0), src="client, 16 Dec: about 80 × 60, on industrial folding brackets (the arms 40 × 4: E)"),
              # N405 (the client, 16 Dec 2026): "2 standard size gaming PCs under the desk": a standard mid-tower each (Corsair 4000D
              # Airflow, 453 deep × 230 wide × 466 high, its spec: techpowerup.com review), one at each end, the legroom between kept;
              # "a skinny mini fridge between us at the desks": the choices, between the seats (z 346–418 clear), on the Designs card
              # (slot 107, 22_kitopts.js); none in the plan. Sizes from the listings (W × D × H): the 15 cm Baridi DH76 (15 × 52 × 87)
              # is 16 too tall for under the desk (71 clear), so it isn't one
              fridges=dict(c=380.0, gap=5.0, pro15=dict(w=26.6, d=33.5, h=41.0, src="subcold.com: Subcold Pro 15, 266 × 335 × 410 mm"),
                           dh57=dict(w=38.0, d=38.0, h=47.5, src="sealey.co.uk: Baridi DH57, 38 × 38 × 47.5 cm"),
                           # 29 Dec 2026, the client: "some larger mini fridge options": the next two sizes up that still go under the desk
                           # (71 clear): Subcold Eco50 (450 × 450 × 510 mm, 45 L net) and Eco75 (480 × 490 × 627 mm, 74 L net); the 100 L Eco100
                           # (835 high) is 12 too tall
                           eco50=dict(w=45.0, d=45.0, h=51.0, src="subcold.com: Subcold Eco50, 450 × 450 × 510 mm, 45 L net"),
                           eco75=dict(w=48.0, d=49.0, h=62.7, src="subcold.com: Subcold Eco75, 480 × 490 × 627 mm, 74 L net"),
                           pro4=dict(w=19.5, d=24.3, h=27.0, c=362.0, gap=12.0, src="diy.com: Subcold Pro 4, 195 × 243 × 270 mm")),
              src="client's photos (what goes where) + standard sizes (E)")

# bedroom 2 as it is (inputs/photo_bedroom2_25oct.jpg, from its door looking towards the alley side): the block (the closed-off
# eaves outside the dormer, x 0–98, from the back wall to z -166: the plan's black mark), the slope open past it over the side wall;
# the black desk under the dormer window, the red gloss shelving (2 × 4 cubes, 77 × 147 × 39) against the block, a cat tree, the black
# chest of drawers and the airer under the slope, the double bed (135 × 190) with its black headboard against the side wall, grey carpet.
# Standard sizes (E), placed off the photo.
# the client: "music room has enough space to have a double bed infront of the door and still open the door the full way ... as well as
# having the kallax drawers across the alcove and able to pull those drawers out": the block's low wall stands where the 50° slope is 150
# high over the floor (the Kallax, 147, in front of it in the old photo), so the alcove in front of it is the Kallax's.
LOW_WALL = 150.0
_block_z = round(INSIDE["back"] - WALLS["outer"] + (LEVELS["first"] + LOW_WALL - ROOF["eaves_back"]) / __import__("math").tan(__import__("math").radians(ROOF["pitch_back"])), 1)
BED2 = dict(block_z=_block_z, block_x=98.0, low_wall=LOW_WALL,   # from the slope (v64 had fitted -180, the plan read -166)
            desk=dict(x=(140.0, 268.0), z=(-288.0, -230.0), h=74.0), chair=(205.0, -195.0),
            shelving=dict(x=(98.0, 137.0), z=(-292.0, -215.0), h=147.0), cat_tree=(160.0, -180.0),
            chest=dict(x=(0.0, 55.0), z=(-180.0, -138.0), h=95.0), airer=dict(x=(50.0, 92.0), z=(-160.0, -112.0), h=125.0),
            bed=dict(x=(0.0, 205.0), z=(-107.0, 35.0), head_h=105.0), side_table=dict(x=(225.0, 268.0), z=(-112.0, -64.0), h=50.0),
            src="client's photo (what goes where) + standard sizes (E)")

# the master bedroom (the client's photo, not stored: a person is in it): the pine ottoman bed (lift-up base, slatted headboard)
# "in the middle facing the door", its headboard on the end wall (x 0); pine bedside drawers each side; a pine chest of drawers; grey
# carpet. One bedside on the left of the bed, the chest on its right (the photo). The client's "two 1m kallax wardrobes" go "Left wall behind airing cupboard": side by side along the back wall of the alcove
# (x 0 to the airing cupboard at 181, by the plan). Sizes E: a king bed 150 × 200 (frame 162 × 212); wardrobes 100 × 58 × 201 each;
# bedsides 40 × 35 × 60; chest 80 × 45 × 80.
# the client: storage for two. The bed in the middle of the open wall (z 107–499); the same pine bedside each side; the chest under
# the window, lower than its sill (75); the ottoman lifts from the foot on gas struts, four 60 × 40 × 25 boxes inside (E). In each 1 m
# frame, one each: a top shelf, a hanging rail, three KOMPLEMENT drawers (100 × 58, 16 high: ikea.com), boxes on top to the ceiling. A
# BILLY (40 × 28 × 202: ikea.com) between the wardrobes and the bed.
# the client's photo from the door (17 Dec): about 50 to walk past the bed's foot to the stick-out wall: the frame 199 long (was 212)
MASTER = dict(bed=dict(x=(0.0, 199.0), z=(245.5, 407.5), head_h=118.0, lift=50.0, boxes=dict(w=60.0, d=40.0, h=25.0)),
              bedsides=[(203.5, 243.5), (409.5, 449.5)],   # the photo's look about 50 wide, but 40 keeps the wardrobes 60 clear (the client; Measure); v72: centred on the wall past the alcove; V1.20 17.5 along with the wardrobes (60 clear of them); the king 150 × 200 in its pine frame
              chest=dict(x=(2.0, 54.0), z=(469.4, 499.4), h=110.0),   # N511 (client: "pine chest was a suggestion"): slim, left of the radiator
              wardrobes=dict(x0=0.0, w=100.0, n=2, d=58.0, h=201.0,
              drawer_h=16.0, drawers=3, top_boxes=30.0),   # no BILLY (it blocked a wardrobe): only floor-free storage
              alcove=(0.0, 202.0), src="client (layout, the wardrobes' gap) + standard sizes (E) + ikea.com (KOMPLEMENT, BILLY)")
# N410 (the client, 16 Dec 2026: "improve storage solutions in the bedroom and layout without removing wardrobe or bed ... keep current as
# default and add options to look at other layouts, same goes for the other furniture"): bedroom 1's designs, drawn off till picked
# (model.bed1_options, 22_kitopts.js slots 110-114). Doors on the two frames (PAX-style 49.5 × 201 hinged, ikea.com; or a made-to-fit
# pair of mirror sliders on a top track, E); the frames' insides (a double rail, a drawer tower of six KOMPLEMENT 16s, ikea.com); taller
# bedsides kept under the sockets (75 up) or wall-hung ones with a basket under; under the window (left of the radiator) a lift-lid
# window seat or a long low chest below the sill (75); over the bed an oak shelf under the print or a run of wall cupboards, 165 up
# (sitting-up headroom over the 60 mattress, E). Every size E but the IKEA ones; the bed and wardrobes stay where they are.
BED1_OPTS = dict(hinged=dict(t=1.8, gap=0.3), slide=dict(t=1.8, track=6.0, frame=3.0),
                 double=dict(rails=(166.0, 81.0)), tower=dict(drawers=6, shelves=(130.0, 152.0)),
                 tall=dict(h=74.0, drawers=5), float=dict(y=(42.0, 62.0), d=30.0, basket=dict(h=26.0, d=30.0)),
                 under=dict(x=(55.0, 190.0), d=30.0), seat=dict(h=82.0, slat=2.0, gap=2.5), low=dict(y=82.0, d=25.0, t=3.0),   # N510, N511: clear of the radiator
                 shelf=dict(y=136.0, d=20.0, t=3.0, z=(262.0, 391.0)), cab=dict(y=(165.0, 205.0), d=33.0, n=3),
                 src="client (16 Dec 2026: storage and layouts as options) + ikea.com (PAX doors 49.5 × 201, KOMPLEMENT 16) + E")

# the bathroom as it is (inputs/photo_bathroom_sink_25oct.jpg from the door, photo_bathroom_bath_25oct.jpg towards the window): on
# the left the white gloss vanity (85, basin, black tap) against the side wall under the slope, a slim white cabinet beyond it, then the
# tiled box in the low corner (the plan's black mark), its side the dormer's cheek; ahead the close-coupled toilet under the frosted
# window; the bath (170 × 70) along the right from the window wall to by the door, a ceiling-hung rail, a white curtain, a black shower
# head; stone-effect grey wall tiles 60 × 30, black marble-effect floor tiles 60 × 60. Sizes E (standard), placed off the photos.
# the mirror 58 wide (was 45), the photo from the door fitted to the window, toilet, vanity and hinge (E)
BATH = dict(strip_x=400.0, box_z=-191.0, box_h=125.0, slope_y0=133.0, beam_y=219.0, mirror=dict(z=(-157.5, -99.5), y=(115.0, 163.0)), vanity=dict(z=(-171.0, -86.0), d=33.0, top=86.0, basin_d=45.0),
            slim=dict(z=(-191.0, -171.0), d=30.0, h=80.0), toilet=dict(x=(359.0, 395.0), d=65.0, cistern_h=80.0),
            bath=dict(x=(283.3, 353.0), l=184.0, h=55.0), rail_y=205.0, tiles=dict(sill=90.0, bath=235.0, sink=125.0, cheek=125.0),   # 18 Dec, the client: tiled "all the way to the ceiling on the other side" (the bath wall; was 200)
            src="client's photos (what goes where) + standard sizes (E)")
# the bath 184 (was 170, E): the client's bathroom door stops on it 15 short of the wall behind it, so its end meets the door's
# free edge there (DOOR_HANG; the photo from the door shows its end just inside the door). Still in Measure.
# the client: "it currently shows a large incline wall that covers most the sink area. you have images that show it actually cuts
# off and becomes straight again": the photo (inputs/photo_bathroom_sink_25oct.jpg): the tiles level all round at the box's top, a short
# straight rise (slope_y0), then a steep slope that meets the ceiling over the vanity's far end; over the sink the wall is straight.
# the client's photo from the door (inputs/photo_bathroom_from_door_27oct.jpg): the slope runs at the roof's pitch from there to a
# beam across the whole room at the dormer's front edge, straight up from its underside to the ceiling by the door; over the toilet and
# the bath the dormer's ceiling is that low, just over the window's frame (beam_y: the roof's pitch from slope_y0 meets the dormer's front
# at 219, 9 over the window's head, as the photo). The mirror over the basin with its light bar on top (E, the photo).

# the client (17 Dec 2026, two photos looking up): "the air vent ceiling boxes in bathroom are shaped slightly different coming across
# the room close the door leaving full height ceiling either side ... It links the same in bedroom 2": not a low dormer ceiling over
# the bath and toilet but a boxed run across both rooms at the dormer's front edge (its underside beam_y, as the photo from the door),
# its sides splayed up to the ceiling, the ceiling full height either side. Width E (Measure: bath_vent). 18 Dec: "rectangular and link smoothly to the other side": straight sides, one run through both rooms.
# 29 Dec, the client: the box "is also still too far back and isn't large enough, it drops slightly more but width is fine", and "make it
# more editable so if its wrong again I can fix": shift moves it toward the door (z, cm, from the dormer's front edge), drop is how far its
# underside hangs below the beam's height (BATH beam_y). Both E until she measures; all three are rows in Measure (bath_vent_*).
# 29 Dec 16:40, her screenshot ("box on the ceiling still needs moving"): its window side now where the slope tops out, the box all on
# the door's side of it, as the photo from the door (shift = half its width, was 10).
VENT = dict(w=40.0, shift=20.0, drop=5.0, src="client's photos (17 Dec 2026) + E (40 wide); 29 Dec her words: forward, 5 lower; her screenshot: off the slope's top (E)")

# the client's photos (inputs/photo_wc_25oct.jpg, photo_hall_*_25oct.jpg, photo_stairs_*_25oct.jpg, photo_landing_*_25oct.jpg):
# the WC: the yellow suite, a low-level cistern under the window with its flush pipe; the small wall-hung basin on the right as you go in
# (the plan's maroon mark), four white tiles over it, the roll holder; white pipes; laminate. Sizes E (standard).
# 18 Dec 2026, the client (N478): "the bathroom has the same stick out wall covering pipes as the living room, so downstairs bathroom
# on the back left": the living room's pipe box (22 × 23, geometry.PIPE_BOX) under it, full height, the riser inside; the window
# 5 off its side (the photo's "party wall" was the box), the toilet and cistern centred under it
WC = dict(pipe_box=dict(x=(445.0, 467.0), z=(-309.0, -286.0)), toilet=dict(x=(390.5, 426.5), d=62.0), cistern=dict(x=(385.5, 431.5), y=(84.0, 112.0), d=14.0),   # its top just under the sill, 28 tall (the photo, the window its ruler: tools/camfit.py)
          # (N49, photo_wc_25oct on a camera from its back wall, the phone's own lens): the basin 59 further in, its tiles 44 (both
          # were by the door; the basin runs past the tiles toward the window), the roll holder in the back corner over the pipe, the riser up the right of the window (was the left corner)
          # 16 Dec 2026, the client: "the more rectangular sink near the door" (photo_wc_sink_stairs_30oct: right by the frame): a
          # rectangular basin 46 × 30 a hand from the door wall, its four tiles over it reaching back past it; a slim mirror over them (E)
          # 18 Dec 2026, the client (N477): "make the lower bathroom sink smaller so the doorframe can be larger to match real life":
          # a slim 40 × 20 cloakroom basin (E), 10 off the door wall, clear of the 71 door's swing
          basin=dict(z=(-179.0, -139.0), d=20.0, rim=80.0), tiles=dict(y=(82.0, 126.0)), roll=(-301.0, -283.0), riser_x=456.0,
          mirror=dict(w=38.0, y=(134.0, 184.0)),
          # 29 Dec, the client: "tiles ... in line with the sink exactly not shifted to the left and the sink is closer to the entrance" (photo: the tiles
          # end where the basin ends): the basin 6 nearer the door (5.7 off its line, clear of the frame and the swing), the tiles and the mirror follow it
          src="client's photo (what goes where) + standard sizes (E)")
# the hall: the living room's flight boxed in (the tapestry on that wall) to where its landing ends; in that end, the white door down to
# the lower stairs with a grille over it; by the front door the mirror over the bench on the party wall, a shoe rack each side of the
# door, the radiator opposite, a pendant; grey carpet. The lower flight between walls, grey carpet, a handrail on the left going down.
# by the front door, 28.4 further out with the front wall. v69, the client: the tapestry "renders like a sticking out plain orange
# sheet, please align and improve": on the stairs' box from the corner by the door down (photo_hall_to_living), hung from a wire under the
# ceiling to near the floor, 150 wide (a large tree-of-life tapestry: E), orange with a darker border and the black tree.
# the client: "the tapestry ... covers the entirety of that wall, i will get confirmed sizing later": the box's whole side, the
# hall's back corner to the door down, floor to ceiling (tapestry z None: the wall's own length). "the rad shifted roughly half a meter
# to the left" (facing it: towards the living room; it stood behind the tall rack) and "the light switch appears above the rad slightly
# to the right between rad and shoe rack": its plate 117 up (as the others), just past the radiator's end.
# the ceilings with artex (stipple), as the client's photos of 30 Oct show them: the kitchen
# (photo_kitchen_*_30oct) and the lower landing by the WC and the stairs (photo_wc_sink_stairs_30oct); the WC's and the hall's are smooth.
ARTEX = ["kitchen", "kitchen_1", "kitchen_2", "lower_landing"]
# the client: "i want the door from ground living room to upstairs door to be removed, there is no door on the stair well like
# that"; their photos of 30 Oct (photo_hall_door_down_frame_30oct, photo_hall_racks_frame_30oct) show it: the frame in the stair box's end,
# the grille over it, no door, only the old hinges' marks. door_leaf False: the frame and the grille stay, the door and its handle go.
# the door down across the wider flight (x 386, was 410). V3.03 (N44, both hall photos on their fitted cameras): the door down
# 66 inside its frame (was 79, the box's whole end), by the box's corner; the mirror and the bench along the party wall from near the
# box's end to the rack (were by the front door), the mirror on the bench's back (E: 36 × 135; the bench a storage bench and a cube, 90)
# 27 Nov 2026, the client, looking at the front door from the living room: "the tall wooden shoe case on the left side, a plastic larger
# shoe rack going sideways on the wall to the right ... and the sittable shoe rack next to that on the right with a mirror"
# (photo_hall_racks_frame_30oct): on the left of the door a tall wooden shoe cabinet (E: 42 × 26 × 170, tip-out doors); on the party
# wall from the front corner the black plastic rack, its long side along the wall (E: 63 × 31 × 130, seven tiers); then the shoe bench
# (E: a 27 cube, a 34 padded seat with a back cushion, a taller 30 cube under the mirror: 91, from the stair box's end), the mirror over its far cube.
# N348, the client's photos of 2 Dec ("You have a photo of my real shoe racks"): left of the door a tall narrow black metal rack (ten
# shelves, a pair on each; was drawn as a wooden cabinet), on the party wall a wider black metal rack (eight shelves of tubes, two pairs a
# shelf, boots on top, a canvas tote hanging from it). Sizes E from the photos (the door's leaf for scale).
# N385 (Emma, 13 Dec: "I want you to help pick the paint and design for the rest of the room. You don't have to keep any furniture that
# currently exists including the tapestry"): the plan's hall. The tapestry, the two shoe racks, the old bench and its mirror go. On the
# party wall a made-to-fit shoe bench (an oak top, two baskets under, a cushion; its first 30 bare for a lamp or keys), the slim IKEA BISSA
# by the front door; over the radiator a round black mirror (IKEA LINDBYN 60 Ø) over the radiator shelf (storage idea radshelf, plan);
# three black frames down the stair box's side where the tapestry hung. The peg rail over the bench is the hooks idea (plan_finishes).
HALL = dict(door=(386.0, 452.0), door_leaf=False, bench=dict(x=(432.0, 467.0), z=(268.0, 368.0), h=45.0, perch=30.0),
            shoes=dict(x=(439.0, 467.0), z=(371.0, 420.0), h=93.0),
            mirror=dict(z=(290.0, 350.0), y=(135.0, 195.0)), prints=dict(z=(78.0, 238.0), y=(128.0, 178.0), n=3, w=40.0),
            radiator=dict(z=(276.4, 364.4), y=(15.0, 72.0)), switch_z=368.0,
            src="client's photos (the door, radiator, switch) + N385's pieces (IKEA BISSA 49 × 28 × 93, LINDBYN 60 Ø, RIBBA 40 × 50; the bench made to fit, E)")
# the landing: a white post-and-rail balustrade along the stairwell, the loft hatch, a pendant and a smoke alarm, the bathroom door's fanlight.
# the client measured (M): "stairwell from ground to floor one, west wall to the outside edge of the bannister post is 93cm and the
# stairwell itself is 85cm wide not including the bannister": the stairwell x 382-467 (85), the posts 8 square (x 374-382, their outside
# face 93 from the party wall); "85cm from top stair to the wall of the bedroom 3": the top tread's front (z 176.75) to the office's wall
# (261.7) is 85 already. "square bannister posts not circle tops" (the landing photos): plain square posts, flat tops (V2.20's caps gone).
LANDING = dict(rail_x=(376.0, 381.0), rail_h=92.0, hatch=dict(x=(305.0, 360.0), z=(140.0, 210.0)), fanlight=(202.0, 233.0),   # the hatch overhead near the office end (both landing photos); V3.10 (N49, the photo from the office): 25 nearer it, 5 to the stairs
               src="client's photos + standard sizes (E: balustrade 900 high, Approved Document K)")
# (N49, each photo on a camera solved from its corners): the landing's bulb over the banister, level with the hatch's far side
# (was 345, 120); the office's over the window's end of the room, the bulb in front of the window's head in the wide photo (was 375, 372);
# the WC's 30 further in, about over the pan's front (was -215)
PENDANTS = {"hall": (345.0, 355.0), "landing": (378.0, 138.0), "bed3": (372.0, 435.0), "wc": (420.0, -245.0)}
# N269 (the review: the master, bedroom 2 and the lower landing had no light fitting): E, the room's middle clear of the furniture; a linen
# drum shade in the bedrooms, a flush glass dome on the lower landing (PENDANT_STYLE); the master dressed (MASTER_DRESS: E, options later)
PENDANTS.update({"master": (110.0, 300.0), "bed2": (175.0, -150.0), "lower_landing": (421.0, -84.0)})
PENDANT_STYLE = {"master": "drum", "bed2": "drum", "lower_landing": "flush", "hall": "bar"}
PENDANT_STYLE["landing"] = "phuket"   # the client, 17 Dec 2026: "Green Phuket dunelm shade in top floor hallway too" (her photo)
# N348, the client, 2 Dec: the black Annuschka ceiling light (QAZQA, 150.8 long, LED, three-step dimmable, adjustable) "in the entrance
# hallway and configure its adjustment in how you think would be best": on the hall's ceiling point (no new wiring), its middle step.
# N349 (Emma, 2 Dec: "one end attached to the ceiling and it's one long extendable and adjustable bar that has a wire attaching it"): as
# the listing, one bar, not two arms: the 13 × 13 × 3.5 plate on the ceiling point at one end, the bar out of it in three telescoping
# sections (the listing's "3 lights") to 150.8 at full stretch, 10.5 under the ceiling, its far end held by a thin wire to the ceiling.
# Turned down the hall toward the living room (angle 180°: the walk lit end to end, clear of both walls). E: the sections' widths.
HALL_LIGHT = dict(length=287.0, angle=180.0, bars=3, bar=(2.4, 2.4), joint=3.6, drop=10.2, lit=75.4, step=2, steps=3,
                  src="client's link (2 Dec, Lampandlight: Annuschka, 150.8 × 13 × 10.5, plate 13 × 13 × 3.5: three slim LED bars hinged end "
                      "to end, a short leg to the ceiling at the far end) in its 300 cm length (ManoMano, checked 3 Dec: 300 × 13 × 10.2, plate 13 × 13 × 3.5, "
                      "black steel, built-in LED, warm white, 2100 lm, three lights, IP20, 1.2 kg) so it runs the whole hall + E (the bars' 2.4 section)")
# N370 (the client, 2 Dec: "the bar light is not the same as the source long pole light that would go across the whole hall"): drawn as its
# listing's picture, three slim black bars, lit underneath, hinged end to end, laid straight down the corridor from the plate to the living
# room's door (z 355 to 68: 287, E, so it stops clear of the shelf's place over that door; the 300 one's last hinge takes up the rest); its one light where it was (lit: 75.4 along, the 150.8 one's middle), so the hall stays lit as before.
# N349 (the client, 2 Dec: the hall's light swapped between three, docs/archive/HALL_LIGHT_OPTIONS_PLAN.md): the two others' set-ups, options only.
# corduo: Paulmann's CorDuo cable (two wires 16 apart, 10 under the ceiling, Cup spots 58 Ø × 124: 94468) down the corridor's middle,
# each cup (z, tilt°, toward +x or +z) aimed at what it lights; at about 0.9 of a pendant (five 445 lm, 2700 K lamps, 28758). rotabar:
# Purry Home's 360° light bar, one long pole (N373); 100 lm a metre: 0.5.
HALL_LIGHTS = dict(
    corduo=dict(x=345.0, gap=16.0, under=10.0, z=(80.0, 395.0), cups=((105.0, 0.0, "x"), (175.0, 30.0, "x"), (245.0, 30.0, "x"),
                (320.0, 35.0, "x"), (390.0, 25.0, "z")), cup=(2.9, 12.4), at=(345.0, 237.0), drop=14.0, lux=0.9,
                set="Cup Basic Set GU5.3, 5 cups, chrome matt (94465; the black 94469 £213)", src="Paulmann 94465 (checked 3 Dec: cups 58 Ø, 124 × 100 × 58; "
                    "wires 160 apart on 10 m of cable, 5 m the longest span; 60 VA transformer 240 × 115 × 47; 12 V, no wall dimmer), Emma's pick (2 Dec) + E (the run and the aims)"),
    rotabar=dict(x=342.0, z=(68.0, 414.0), dia=3.0, under=6.0, turn=150.0, at=(342.0, 241.0), drop=6.0, lux=0.5,
                 src="Purry Home, 360 Rotatable light bar (checked 3 Dec: aluminium and acrylic, built-in LED, 12 W and 100 lm a metre, 4 to 12 m, hardwired; "
                     "its photos: one slim black pole along a corridor's ceiling, its strip turning about it; "
                     "sold by length, 4 m the shortest, made to size on request) + E (cut to the hall: the front wall to the shelf over the living room's door)"))
# N373 (the client, 2 Dec: "The rotatable light bar is also still wrong it should be one long pole from front door end to the living room"):
# one 3 Ø black pole hung 6 under the ceiling on two wires down the corridor's walk line, fed from the ceiling point; its LED strip turned
# about it, 150° (up, washing the ceiling and the stair box's wall, as the listing's photo) by default.
# N349: the hall's lamps (options): on the bench's bare end (N385), the Akari 1A (Vitra, about 23 Ø × 34) or the cordless Bellhop
# (Flos, 12.5 Ø × 21); on the party wall just past the mirror over the socket (E: z 302, 180 up), the Anglepoise Type 75 Mini wall
# light, its head turned back along the corridor. at (x, z, y up from the floor); lit only by a glow (no new light: the speed budget).
HALL_LAMPS = dict(akari=dict(at=(449.5, 283.0, 45.0), size=(23.0, 34.0), src="finnishdesignshop.com, Vitra Akari 1A"),
                  bellhop=dict(at=(449.5, 283.0, 45.0), size=(12.5, 21.0), src="flos.com, Bellhop"),
                  type75=dict(at=(467.0, 395.0, 180.0), size=(27.0, 9.0), src="finnishdesignshop.com, Anglepoise Type 75 Mini wall light (E: over the shoe cabinet, N385)"))
MASTER_DRESS = dict(curtains=dict(x=((14.0, 40.0), (205.0, 231.0)), pole=(13.0, 232.0), y=(88.0, 227.0)),   # sill-length, clear of the radiator
                    rug=dict(x=(45.0, 185.0), z=(158.0, 238.0)), print=dict(z=(296.0, 356.0), y=(154.0, 210.0)),
                    src="E (a 140 × 80 rug, a 60 × 56 framed print, a pole and lined curtains)")
# each room lit by the lights it has. The kitchen's are its two LED battens on the ceiling (the photo; it has no
# pendant), x along the window run, z each batten's middle. The lamps the client has, on by evening: the office's purple lamp at the desk's
# window end (the photos of 25 Oct: its glow left of the screens; E: a 12 cm globe on a 9 cm foot) and the bathroom's light bar over the
# mirror (27 Oct). x, z where it sits, y its light's height up from the floor, col its colour, k how bright, reach (cm) how far it lights.
BATTENS = dict(x=(100.0, 250.0), z=(-200.0, -90.0))
# 29 Dec: the upstairs bathroom's ceiling light moved off the room's middle (374.9, -175), over the bath's end rail, to the clear floor beyond the
# bath (E: 412, 59 from the rail); its other choices are flush or hang clear of the rail and curtain (23_finish.js FIT_BATH)
# 29 Dec 16:40, her screenshot's circle ("where current light is roughly"): over the bath's middle, inside the rail (E: 318, -170)
LIGHT_AT = {"bathroom": (318.0, -170.0)}
LAMPS = {"bed3": dict(name="The purple lamp", x=430.0, z=487.0, y=82.0, col="#9a5cff", k=4.0, reach=280.0, src="client's photo (25 Oct) + E"),
         "bathroom": dict(name="The mirror's light bar", x=458.0, z=-128.5, y=162.0, col="#f3f5ff", k=1.6, reach=300.0, src="client's photo (27 Oct)")}

# the client: "Take out everything in bedroom 2 other than the drawers, desk and bed, plus red shelving. Black drawers go along the
# wall sticking out and drawers pull towards the bed": BED2_KEEP; the chest's side on the side wall, standing out into the room against
# the block, its drawers facing the bed (the gap to the bed is tight on these sizes: to measure).
BED2_KEEP = set()      # the client: "you can remove everything from the bedroom 2 in order to make the best possible music room"
# the client: "Just fit everything now to best scaling and I'll add better measures later": where a plan size and a thing the
# client has don't fit, the room gives way, marked "fitted" here. The master bedroom's alcove takes the two 1 m wardrobes (2 m): the
# airing cupboard's side moves 21 cm (the plan read the alcove 181).
# the client: "the master bedroom alcove is as deep as the kallax wardrobe and aligns with boiler cupboard, it is also only the
# frames with no doors right now": the alcove's front (and the boiler cupboard's) at the wardrobes' depth, 58 from its back wall (the plan
# read 89); the boiler cupboard's door narrows to suit.
# the client: "the kitchen cupboard that comes out into the room is in line with the fridge not sticking out so much": its front
# at the fridge-freezer's (60 from the front wall; the plan read 82), the kitchen's pieces with it, its door narrower.
# the client: "door for the bedroom 2 sits right in the corner next to the bathroom, then imeddiately the boiler cupboard with a
# frame, then about 15cm gap then main bedroom door and then another roughly 45cm gap": from the bathroom corner (z -77.5) bedroom 2's
# door (76 with 7 architraves: E, a standard 2'6" door), the boiler cupboard's (48 with 5 frames: the cupboard 58, as the alcove), a 15
# gap, the master's (76): bedroom 2's front wall comes back to z 13, the cupboard and the master's alcove to z 18.5-76.5 (58 deep).
# the client: "move the wall more into the house entirely so the wall running from the front door to living room door on garage
# door side shifts slightly across so the bin cupboard on that side is half the size and garage wall aligns with where the alcove is in
# the living room ... The whole wall": the hall's side wall in line with the living room's recess by the door (the chimney breast's west
# face, geometry.BREAST_X[1] = 303.5; the door 12 in from it, as in the living room): the garage 2.91 wide, the hall 1.02, the meter
# cupboard (the electric box and the gas meter) 40 wide (the plans read 60).
# N830 (the client, 29 Dec: the garage-side cupboard "is slimmer ... only fits the gas meter just so, probably 40cm deep max"; the other
# "fits a full size metal bin ... at least 60cm deep"; "looking from inside at the front door it will move to the left since the bin
# cupboard is now smaller"; "make sure i can adjust both cupboards and door"): the two cupboards and the front door from these numbers
# (cm; E: the electric box 28 and the gas meter 26 just fit 31, a metal bin and more 60 inside; the porch between 70, its leaf 66 where it was 69.5), all in Measure (porch_*). `across`: how far it comes out across
# the porch, `len`: its front-to-back size (72.6 at most: the hall's wall), `door`: its door's width; the front door's `door_w` and `door_off`
# (from the porch's middle, + towards the party wall). Everything round them follows in _porch_fit(), run after her edits.
PORCH_SET = dict(meter_across=31.0, bin_across=62.0, meter_len=72.6, bin_len=72.6, meter_door=55.6, bin_door=55.6, door_w=66.0, door_off=0.0)
WALL_HALL = 303.5     # the hall's face of the wall to the garage (M: the living room's breast)
# the client: "make sure the cupboard in the middle is a meter wide and the door for my master bedroom is only around 40cm from right
# end of the corridor ... the light switch, should be centre of this gap ... bedroom two has a double so I suspect that it's bigger on
# the right side" (right as seen from the stairwell: towards the office): the landing wall from the bathroom corner (-77.5) to its end
# (261.7) is bedroom 2's door (94 with its architraves), the cupboard 100 (18.5-118.5), 15, the master's door (94), 34 to the end; the
# wall between the bedrooms comes forward behind the master's wardrobes (BED2_1, bedroom 2 an L), the alcove 58 in front of it, its
# front in line with the cupboard's (the client, v65).
# the client: "bathroom door aligns with a wall sticking out that connects the bannister then it goes back in the stairwell to make
# the headspace as you walk up" (their picture: a line across the floor piece between the bathroom and the stairwell, a quarter of the way
# in) and "the boiler cupboard likely needs to be smaller, doors shifted along and bathroom door brought forward": the bathroom's front
# wall 25 forward (its landing face z -52.6), the stairwell open to it (the banister meets that wall); bedroom 2's door shifted along, the
# boiler cupboard 75 (was 100); the master's door, the 15 and the 34 stay.
# And: "the wall in the bedroom comes out 190mm to make more depth in the office space, so when entering the bedroom to the right the wall
# comes out that 190mm after 420mm from the doorframe making a small alcove space": past the corridor's end (z 268.1, 41.6 from the
# door's frame) the master's side wall 19 in (MASTER_1 to x 251), the office 19 wider (x0 263.7: 2.03 m, the plan's 2.04).
# the client: "the door to the bathroom should align with the alcove that sticks out further than the stair well to make room to
# walk up ... adjust the doors in the hallway as needed", and their pick of three sketches: "Box out, door in line": the bathroom (with
# the box over the bottom of the flight) comes out to where the stairwell's opening starts, its wall and door in one line with it, the
# banister ending there. Where: the client's door rules kept (bedroom 2's door 2 from the corner, the 15 gap, the master's door and its
# 34 to the corridor's end), the boiler cupboard down to a usable 42 (a 30 door): the landing's end z -14.3 (63 forward of v72's),
# the bathroom about 1.8 x 2.9 (to measure: the bathroom door's frame to the office's along the wall). Bedroom 2 to z 54.5 across, its
# door's nook to 71.2 (BED2_1).
# the client: "The boiler cupboard is smaller than average but not too small, probably 60 wide if I'm guessing, adjust walls as
# needed. It also actually just houses towels and boxes for stuff no boiler": the cupboard 60 (58.5-118.5, a 48 door), so the bathroom
# end (its wall, door and the box over the stairs, in one line) 18.2 back: the landing's end z -32.5, the bathroom about 1.8 x 2.7;
# bedroom 2's door with it, still in the corner; the master's door and its gaps as they were. Bedroom 2's door's nook gone (BED2_1 None).
FIT = {"first": {"bathroom": dict(x1=382.0, z1=-41.0), "bed2": dict(z1=79.5), "airing": dict(x0=202.0, z0=58.5, z1=143.5), "master": dict(x1=202.0, z0=85.5),
                 "master_b": dict(x0=202.0, z0=149.5, z1=268.1), "bed3": dict(x0=263.7),
                 "landing": dict(x1=382.0, z0=-34.7), "first_stairs": dict(x0=382.0, z0=-41.0, z1=196.0), "landing_top": dict(x0=382.0, z0=196.0)},
                 # the client: "bannister could be moved over slightly too. the stairwell is wider. another 10cm maybe": 10 wider (was 408)
                 # the client measured it: 85 wide (x 382), the banister's posts outside it (LANDING)
                 # the stairwell over the flight; v67 (the landing photos): open to the flight's top step (the plans read 170)
       "ground": {"hall": dict(x0=WALL_HALL), "front_store_e": dict(x0=WALL_HALL), "garage": dict(x1=round(WALL_HALL - 12.6, 1))},
       "lower": {"lower_store": dict(z1=263.0),   # its back wall in line with the one past the flight's top step (V4.55: the door down's wall)
                 "kitchen": dict(z1=-23.8), "kitchen_1": dict(z0=-23.8), "kitchen_2": dict(z0=-23.8), "kitchen_cupboard": dict(z0=-23.8),
                 "secret": dict(z1=327.0)}}   # the client: "secret room seems to be square not rectangle" (its 277.7 width deep, was 450)
FIT_DOORS = {"kitchen_door": (-130.5, -50.1),   # N710 (the client's link, 28 Dec 17:14: w 80.4, along 178.5 = z -309 + 178.5 to -50.1): her wider door, the base
             # was (-115.5, -52.1), 63.4 wide:   # the client: "kitchen door more centre with the area space between stairs and bathroom, this means shift up the table end": in the middle of the landing (the bar 15 shorter)
             # the client: "shift the door": to the landing's stairs end, clear of the bar and the boiler
             # v78b, the client: "adjusting the boiler room door to be wider towards the bedroom 1, you can move the bedroom 1 door
             # slightly closer to the lightswitch to the right if needed": the cupboard 10 wider that way (70), its door 58 (E, a 584
             # leaf), the 15 kept, the master's door 10 nearer the switch (the switch stays: 6 off the frame now)
             # the client: "further adjust the boiler cupboard door to fit between the two bedrooms without moving bedroom doors":
             # its frames meet theirs (the 15 gone), the leaf 73 (E: a 711 leaf in its lining), the cupboard 85 behind it
             "airing_door": (69.3, 129.3),                  # a standard door (686 leaf, 71 in its lining: E), bedroom 2's frame to the master's                  # the cupboard 60 (client), its door 48 (E), centred; v78b 70 and 58; V1.8 48 (the cupboard back to the wardrobes' line)
             # the client: "adjust my bedroom door/master bedroom and boiler cupboard door to fit better within their gaps": the
             # frames as their v69 words, edge to edge: bedroom 2's 3 off the corner, the cupboard's straight after (no sliver between),
             # 15, the master's (76, as bedroom 2's: a 762 door, E), 40 to the corridor's end
             "cupboard_door": (-19.0, 31.0), "bed2_door": (-30.5, 49.5), "master_door": (149.5, 229.5),
             # photo_landing_from_office_26oct reads the opening about 61 (a 610 leaf), but the client's "stops on the bath,
             # 15 behind it" ties the leaf to the bath (184): 61 would need a 192 bath. Kept 68 until the tape (Measure: bath_door, bath_bath)
             "bath_door": (290.2, 358.2),
             # the client (17 Dec 2026, N447): the WC's "door frame also needs to start at the wall rather than leaving the left hand
             # 10cm gap, this is what causes the issue with the door hitting the sink": the frame (58 as the plan) against the outside
             # wall it hinges on, so its leaf's edge swings clear of the basin
             "wc_door": (396.0, 467.0)}   # N477 (18 Dec): 71, a standard 686 leaf in its lining (E), the basin smaller to fit its swing   # the two photos: in the corner by bedroom 2's door, 68 wide (E: against its 198 height)   # v69/v72/v73: the landing's doors in the client's order
# 17 Dec 2026: the bathroom's front wall 2.2 back leaves bedroom 2's frame 5 off its corner (the cupboard and the master's kept)
# the client (18 Dec 2026, picked "B: by bedroom 2's door"): "adjust the right hand bathroom wall so it aligns or shares with the bedroom 2
# wall and there is no overlap. same goes for the floating light switch": bedroom 2's frame starts at the bathroom's front corner (no
# wall stub between them), the boiler cupboard's door 5.2 along with it (frames still edge to edge) and its cupboard 5.2 further into
# bedroom 2 to hold it; bedroom 2's switch on its own wall beyond the frame
# the client: "the bedroom 2 door opens from the bathroom side of the door frame outwards into the bedroom ... allowing better room
# to pass in": drawn open, hinged at the frame's bathroom end (a), swung 90° into the room (-1: towards smaller x)
# the client (an overhead picture, an arrow from the bathroom end to the boiler cupboard): "fix this door to come out the right way
# as shown by the arrow": hinged at the cupboard end (b), it opens back flat against the cupboard's side; the switch on its latch side
# the client: "i'd like to be able to open and close doors now at will": every door on its hinge, tap it to open or shut it. How
# each hangs: its hinge's end (a: the smaller x or z, as the levers were drawn, unless a photo says), the side it opens to (its own room
# unless given), how far it opens (deg) and whether it starts open. The client: "the bathroom door doesnt open all the way, most of the way
# but hits the bath just before it gets to fully open leaving roughly 15cm gap behind the door" (the photo from its door: hinged on the
# bath's side): it stops on the bath's end (model.bath_door_deg; was 15 off the wall behind it, until her red line of 17 Dec) (BATH).
# The bin cupboards (the client): "open from the outside side, so doorhandle on left on left door and right on the right door": hinged at
# the house end, the handle at the street end, opening into the porch. The front door into the hall, its lever at the a end (V1.47: the
# client, and photo_hall_to_front_door_30oct: on the left from inside; it was drawn at the b end, mirrored).
# the client (our plan of the lower floor, wall D): "wall d moved back in line with the wall on its upper left" (the store's back wall
# in line with the one past the flight's top step), "i am able to fit a washer dryer in this corner and still open the store door"
STORE_TO_STAIRS = True
# the client (a picture from inside the WC): "door opens into the bathroom towards the outside wall": hinged at its outside-wall end (b)
DOOR_HANG = {"bed2_door": dict(hinge="b", open=1), "bath_door": dict(hinge="a", deg=None), "wc_door": dict(hinge="b"),
             "store_w": dict(hinge="a", side=-1),
             "airing_door": dict(hinge="a", side=1),   # N651 (28 Dec): the boiler cupboard's door swings out onto the landing, down to the floor
             # the client (16 Dec 2026): "the larder and cupboard that sticks out in the kitchen should be accessible in first person roam":
             # their chalkboard doors on hinges (photo_kitchen_cubby_doors_25oct: the store's lever on its left, so hinged on the right and
             # in; the cupboard's knob by the corner, hinged at its far end and out into the nook, clear of the store's)
             "store_door": dict(hinge="b", side=1), "cupboard_door": dict(hinge="a", side=1), "store_e": dict(hinge="a", side=1), "hall_porch": dict(hinge="b", side=-1),
             # the client (16 Dec 2026): "doorknob on bifold door flickers when i look at it when open": folded flat, the inside knob sat
             # in the other panel; it stops at 75° so the panels meet in a 30° V, clear of the knob (now 7–10 off the fold)
             "bed3_door": dict(deg=75.0)}   # the client: "front door's handle is on the right hand side and opens inwards" (from outside; the hall photo: on the left from inside)
# the client's photo of the landing doors (27 Oct): bedroom 2's frame has a moulded cap over its head, wider than its legs (E: 35 deep,
# 25 past each leg), on the landing's side
HEAD_CAP = {}   # N607 (27 Dec, the client: "remove the random bar above bedroom 2's door frame, should match height of all other doors"): the cap is gone, its head is the others'
# the client (17 Dec 2026, a picture from above, a red line where her door stops on the bath): "bathroom sticks out causing wall issues,
# my actual bathroom door doesnt open all the way because of my bath, which might be the issue": the bathroom's front wall 2.2 back, its
# room side on the stairwell's edge (-41), so the door stops on the bath's end about 74° open, as her line (was 84°, 15 behind it)
FIT_DOOR_LINE = {"bath_door": -37.85}                # in the bathroom's front wall (between -41.0 and -34.7)
# the client (two photos: the bathroom end from the stairs, and up the flight): "the bathroom is still wrong. It comes out slightly
# above the stairs and is joined to the wall with the bannister and you can see the bedroom 2 door right there"; earlier "it goes back in
# the stairwell to make the headspace as you walk up". The photo from the stairs shows the short wall by the bathroom door (the
# whiteboard; the banister ends at it) in line with the door, its side showing, and the bathroom's wall over the stairs a little behind it,
# over the bottom step (the LED strip along its foot): the stairwell opens from the living room's stair front (z -41, its ceiling opening),
# the bathroom's corner over the stairs (this piece) ends 3.15 short of it for that wall. Bedroom 2's door round the corner as before.
# the client: "make the wall that comes into the bathroom next to the sink come further into the room leaving more space in the
# alcove above the stairs, by roughly 5-10 more cm": its wall over the stairs 7.5 further into the bathroom (was -44.15)
# the client (an overhead picture, a red line along the bathroom's corner over the stairs): the step from the bathroom's front wall
# back to its wall over the stairs at the stairwell's edge (398, V2.2's 10 wider), not 10 out over the stairwell (it was 408: a notch)
# with the stairwell measured 85 wide (x 382), the step at its new edge, still in line with the banister
BATH_1 = dict(x=(382.0, 467.0), z=(-309.0, -51.65))
BED2_1 = None                                         # bedroom 2's door fits its front wall again (v75's nook gone)
# the client: "the boiler cupboard on first floor also sticks out into both bedrooms, it is inline with the wardrobe front in the
# master bedroom and stick out in the bedroom 2 although unsure of size" ("adjust as needed"): its side in the master flush with the
# wardrobes' front, into bedroom 2 by into_bed2 (E, in Measure); its walls 4 (bedroom 2) and 6 (the master) as before; its door narrower
# the client: "readjust the first floor boiler cupboard to normal sizing, making it stick out further into the bedroom 2 by
# shifting the whole wall of the master bedroom and cupboard as needed ... adequate space for the boiler cupboard to have the normal sized
# door as well as have the stick out alcove wall into both rooms" (their picture: the cupboard's master side and the wardrobes moving into
# the master): the wall between the bedrooms (and the wardrobes on it) 7.5 into the master (bedroom 2 to z 62; the bedside keeps its 60
# clear of the wardrobes); the cupboard's bedroom 2 side where it was, so 17.5 out into bedroom 2; its master side 17.5 past the wardrobes'
# front too (its wall's face: into_master);
# inside 89 × 71, a standard door (a 686 leaf, 71 in its lining, E) between bedroom 2's frame and the master's
# the client: "wall should line up with wardrobes so move the whole master bedroom wall ... shift the boiler room wall slightly too to
# stop the doorframe overlap" (their picture: the wardrobes' front in line with the cupboard's master side, the cupboard's bedroom 2 wall
# off bedroom 2's door frame): the wall between the bedrooms (and the wardrobes) 17.5 further into the master (bedroom 2 to z 79.5), the
# wardrobes' front in line with the cupboard (into_master 0); the cupboard's bedroom 2 side at z 58.5, past bedroom 2's door and its frame
# (it stood 8 into the doorway), 21 out into bedroom 2; inside 75 × 71, its standard door as before
AIRING = dict(into_bed2=29.2,   # N558 (18 Dec, the client: "the wall ... stick out ... on the left of the room's door frame, it should align"): its face on the frame's edge (z 50.3), was 2 off it
                   into_master=0.0, wall_bed2=4.0, wall_master=6.0)
MASTER_1 = dict(x=(202.0, 251.0), z=(268.1, 499.4))   # the master past its alcove by the door (the wall 19 in for the office)
SWITCHES_AT = {("master_door", "landing"): 239.4}   # 27 Dec: 2 along, the door 80 wide (her saved edit)    # the client: the master's switch in the middle of the gap to the corridor's end
# the client: "the light switch for the bathroom is in the bathroom and is a string on the ceiling on the right as you walk in": no
# switch on the wall by its door, a pull cord from the ceiling just inside on the right (walking in toward the back: the low-x side)
NO_DOOR_SWITCH = {"bath_door", "wc_door"}
# the client (18 Dec 2026): "the bathroom upstairs, the pull light switch is actually on the left of the door": just inside on the
# stairs' side (the high-x end; the 3D mirrors x), clear of the door's swing
PULL_CORDS = [dict(id="bathroom", floor="first", room="bathroom", x=346.0, z=-64.2, drop=125.0, src="client (where: their words; the cord's length E)"),
              # the client: "light switch is a rope pull on the right as you walk in like this in lower bathroom" (their picture: just inside, by the kitchen wall)
              dict(id="wc", floor="lower", room="wc", x=384.0, z=-150.0, drop=125.0, src="client (where: their words and picture; the cord's length E)")]
# the client: "the stairway switch is at the bottom of the stairs on the side wall on the left" (looking down the lower stairs to
# the WC, their picture): on the party wall at the stairs' foot, 117 up as the others
# N484: bedroom 2's switch on the landing: its frame meets the airing cupboard's (trim to 65.3), so the 8.5 plate sat 3.8 under the trim; on the
# trim instead (z start, width), proud of it (the plate 0.9 off a 1.2 trim)
SWITCH_ON_TRIM = {}   # N558: bedroom 2's switch only inside, right of its frame (the client, 18 Dec: it stuck out on the landing side)
NO_LANDING_SWITCH = {("bed2_door", "landing")}
SWITCHES_EXTRA = [dict(id="lower_stairs", floor="lower", room="lower_landing", axis="z", face=467.0, out=-1, pos=-52.0, src="client (where: their words; 117 up E)")]
METERS = dict(electric=dict(w=28.0, h=50.0, d=18.0, y=115.0), gas=dict(w=26.0, h=36.0, d=16.0, y=25.0),   # to fit the 38-wide cupboard
              src="client (the electric box and the gas meter in it) + standard meter boxes (E)")
# double sockets (E: 30 up, over a worktop 105, over a desk 90, over a bedside 75): (floor, the wall runs along x|z, its line, the
# room's side, where along it, height)
SOCKETS = [("first", "z", 0.0, 1, 223.5, 75.0), ("first", "z", 0.0, 1, 429.5, 75.0),        # the master: over each bedside
           ("first", "z", 467.0, -1, 300.0, 90.0), ("first", "z", 467.0, -1, 440.0, 90.0),   # the office: over the desk
           ("first", "z", 270.0, -1, -150.0, 95.0), ("first", "x", 79.5, -1, 90.0, 30.0),    # the music room: the return, by the chair-bed (V2.24: on the wall, z 79.5)
           ("lower", "z", 0.0, 1, -60.0, 105.0), ("lower", "z", 0.0, 1, -230.0, 105.0),      # the kitchen: over the worktop
           ("ground", "z", 467.0, -1, 300.0, 30.0), ("ground", "z", 0.0, 1, 250.0, 100.0)]   # the hall; the garage
BIFOLD = {"bed3_door"}   # the client: "we have a bifold white door on the bedroom 3 office too"

# the client: "bedroom 2 music room confirmed"; v66: "you can remove everything from the bedroom 2 in order to make the best possible
# music room in this space. 2 guitars, amp, large keyboard with more to come, you can choose other items for now". The layout:
#   the large keyboard (88 keys, about 134 × 35, keys at 76 on a stand: E, the class of a Roland FP or Yamaha P) on the landing-side
#   wall, its bench; the light from the window falls across the keys;
#   the studio desk under the window (140 × 70, a monitor riser 12 high: E) with two 5-inch monitors (17 × 22 × 25: E), the audio
#   interface, a chair; you face the window with the room behind you;
#   the two guitars on a double stand and the amp (a 1 × 12 combo, about 47 × 24 × 43: E) under the slope, where the ceiling is too low
#   to stand anyway;
#   acoustic panels (60 × 60 × 5: E) at the side reflection points of the desk (the cheek wall, the keyboard wall); a rug (120 × 170: E);
#   the day bed against the front wall (IKEA HEMNES day-bed with 3 drawers: height 83, ikea.com; the UK 80 × 200 version about 88 × 211,
#   168 open: E, to confirm in store): seating, the guest bed, the drawers for cables and gear.
# the client: "a double bed infront of the door and still open the door the full way ... the kallax drawers across the alcove and
# able to pull those drawers out"; a custom L desk and a compact seat that is also a bed. The layout now:
#   a custom L desk in birch ply (E: £250–450): 168 × 70 under the window (monitors on a riser, the screen), the 88-key (132 × 30 × 15,
#   the class of a Yamaha P-45: E) on a pull-out tray under it, keys at 72 (a piano's 72–76; 76 would need an 84 desk); the return
#   98 × 65 along the landing wall for the interface and the gear to come;
#   the chair-bed against the front wall (IKEA LYCKSELE: 80 wide, 100 deep, 87 high; a bed 80 × 188, ikea.com); opens clear of the desk;
#   the Kallax 2 × 4 across the alcove in front of the low wall (77 × 147 × 39, ikea.com), four 2-drawer inserts in the bottom row and
#   the next (33 × 37 × 33, ikea.com), the drawers pull out 33 clear;
#   the guitars on a double stand and the amp in the front corner; acoustic panels (60 × 60 × 5: E); a rug (105 × 130: E).
MUSIC = dict(desk=dict(x=(102.0, 270.0), z=(-288.0, -218.0), h=80.0, t=3.0, riser=12.0, ret=dict(x=(205.0, 270.0), z=(-218.0, -120.0)),
                       tray=dict(y=58.0, d=40.0)),
             keyboard=dict(x=(118.0, 250.0), d=30.0, h=15.0, key_y=72.0), chair=(186.0, -180.0),
             # client: "review the bedroom 2 also for the music room and make the design better": the monitors and the chair make
             # an equilateral triangle (the usual mixing rule: 110 apart, the chair 110 from each, its back to the room's length), centred
             # on the desk; each monitor on a foam wedge that tilts it up to the ear (pads, 4 high)
             monitors=[(122.5, -266.0), (232.5, -266.0)], pads=4.0, pull=20.0,   # N411: 20 forward, off the window
             chairbed=dict(x=(100.0, 180.0), z1=77.0, d=100.0, h=87.0, bed_l=188.0),   # 2.5 off the wall: the slats behind it
             kallax=dict(x=(6.0, 83.0), z0=-219.5, d=39.0, h=147.0, cols=2, rows=4, drawers=4, drawer_d=33.0),
             amp=dict(x=(2.0, 26.0), z=(31.5, 78.5), h=43.0), guitars=[(60.0, -5.0), (60.0, 23.0)],
             # the panels where the sound first bounces: the side wall's first reflection point for the far monitor (z -251, over the
             # desk's return), one further back beside the chair, the alcove end's; one fabric, the window wall's deep teal (N390)
             panels=[("x", 269.0, -281.0, 125.0), ("x", 269.0, -150.0, 125.0)],   # N411: the alcove end's gone (behind the desk's end and half off the corner, no 60 × 60 fits there)
             # N390: the back wall's echo taken by oak slat acoustic panels on the front wall behind the chair-bed, clear of the socket
             # (x 90) to the wall's step (202); the B&Q oak slat panel (fit.SOURCES panels: 240 × 60.8, slats 2.7 at 4.0 on 0.9 of felt),
             # two cut to width, on the skirting to the ceiling
             slats=dict(x=(104.0, 200.0), z=79.5),
             # a bigger, warmer rug (140 × 200, rust with a cream border) under the chair and out to the chair-bed: it softens the floor's
             # bounce and warms the white room
             rug=dict(x=(116.0, 256.0), z=(-215.0, -15.0), border=6.0), double_bed=dict(w=135.0, l=190.0),
             headphones=dict(x=237.0, z=-120.0, y=66.0), mic=dict(x=262.0, z=-224.0, reach=26.0, y=125.0),   # on a hook at the return's end; a boom arm at the corner
             src="client (the music room, the guitars, the amp, the keyboard) + ikea.com (LYCKSELE, KALLAX) + standard sizes (E)")
# the client: "bedroom 2 has a floating plugsocket and things should be moved back towards the real wall between it and the master
# bedroom": that wall stands at z 79.5 since V1.20 (FIT bed2), but the chair-bed, the amp, the guitars and the socket by the chair-bed were
# still on its old line (54.5): all 25 back, against it (check_model: every socket on a wall)
# N450 (the client, 17 Dec 2026: "add option to put the original black leather double storage bed back into bedroom 2, make sure design
# and placement fit while still keeping what we can in the room other than the chair. make it easy to switch between designs ... recommend
# other layouts and add more storage"): options on bedroom 2's Designs card, the music room as it is the plan. Her bed (the 25 Oct photo:
# a black faux-leather double, a tall padded headboard, a lift-up ottoman base): a 135 × 190 mattress, the frame 144 × 195 with its 7
# headboard, 105 high (E: to measure, Measure rows; 195 is the most that lets the door open fully, check_model). The chair-bed goes; the desk, chair, Kallax, keyboard, amp and guitars stay.
#   door: head on the side wall, its long side on the front wall, the foot at the door's swing (her own "double bed in front of
#   the door"); the amp to the side wall beside the Kallax, the guitars on wall hooks over it (a stand there would block the drawers).
#   wall: head on the front wall, its long side 51 off the side wall, its side at the door's swing; the amp stays in its corner, the guitars' stand beside the bed; the
#   foot 30 behind the desk chair (tight: the chair tucks in).
# More storage: the Kallax with eight 2-drawer inserts, or the KALLAX door inserts on the top rows; over the door an oak shelf with three
# boxes, or a white cupboard 30 deep.
BED2_OPTS = dict(bed=dict(w=144.0, l=195.0, head=7.0, head_h=105.0, base_h=32.0, mat=20.0, lift=50.0),
                 door=dict(x0=0.0, z1=71.0, amp=dict(x=(2.0, 26.0), z=(-128.0, -81.0)), hooks=dict(z=(-122.0, -84.0), y=78.0)),
                 wall=dict(x0=51.0, z1=76.5, guitars=[(36.0, -60.0), (36.0, -32.0)]),
                 shelf=dict(y=211.0, d=25.0, t=2.5, z=(-30.0, 58.0)), cup=dict(y=(210.0, 234.0), d=30.0, z=(-30.0, 58.0)),
                 # N510: z1 76.5, off the oak slat panels on the back wall (79.5, 3 deep); N900: by the door, z1 71, clear of her radiator (z 72 on)
                 src="client (17 Dec 2026: her bed back as an option, layouts and storage) + ikea.com (KALLAX inserts 33 × 33) + E")
# N464 (the client, 17 Dec 2026: "id also like more wall storage ideas in bedroom 2, bedroom 1, and the entrance hall. keep original plans
# for now but make it an option"): wall storage on each room's Designs card, nothing as the plan. Placed on walls the plan leaves bare:
# bedroom 2's side wall past the slope (the roof is 220 up at z -160) and the landing wall over the radiator (clear of the panel, the
# switch); bedroom 1's wall facing the bed's foot (39 to the foot: shallow and high only) and over its door; the hall over the bench (coats
# clear of the lamp), over the living room's door (clear of the light bar) and on the corridor's wall past the living room door's swing.
WALL_OPTS = dict(bed2=dict(shelf=dict(z=(-140.0, 74.0), y=198.0, d=22.0, t=3.0), cup=dict(z=(-80.0, 40.0), y=(170.0, 230.0), d=37.0, n=2),
                           # N900 (29 Dec 2026): over the radiator where she put it (her base: bed2.radiator along 35, out 32, x 35-103 on the
                           # front wall), so along x there; clear of the oak slats (x 104 on) and the side shelf (to x 22)
                           peg=dict(x=(37.0, 101.0), y=(130.0, 186.0)), ledge=dict(x=(41.0, 97.0), ys=(140.0, 175.0), d=20.0, t=2.5)),
                 master=dict(x=251.0, door_x=270.0, shelf=dict(z=(290.0, 470.0), ys=(140.0, 175.0), d=20.0, t=2.5),
                             peg=dict(z=(285.0, 475.0), y=160.0, n=9, shelf=14.0),
                             over=dict(z=(147.0, 265.0), y=211.0, d=25.0, t=2.5), cup=dict(z=(147.0, 265.0), y=(210.0, 234.0), d=30.0)),
                 hall=dict(hooks=dict(z=(300.0, 365.0), y=175.0, d=25.0, t=2.5, hook_y=160.0, n=5), cab=dict(z=(300.0, 365.0), y=(170.0, 210.0), d=30.0),
                           over=dict(x=(306.0, 376.0), y=211.0, d=20.0, t=2.5), cup=dict(x=(306.0, 376.0), y=(208.0, 232.0), d=22.0),
                           ledges=dict(z=(115.0, 265.0), ys=(125.0, 165.0), d=10.0), slim=dict(z=(115.0, 265.0), y=(120.0, 180.0), d=15.0, n=3)),
                 src="client (17 Dec 2026: more wall storage ideas, as options) + ikea.com (METOD wall cabinet 60 × 37 × 60, SKÅDIS 76 × 56) + E")
# N485 (the client, 18 Dec 2026: "make more custom furniture and storage solutions or find more that fit with my room shapes and small
# spaces making sure we take account for space to walk and radiators etc"): the office (bedroom 3), options only. Under the cube shelves
# on the side wall (x 264): two low units either side of the folding table, 20 deep (flush with the cubes over them), clear of the
# bifold's fold (to z 312), the table's drop-down (z 346.5-426.5) and the radiator (x 319 on), 60 left to walk behind a seated chair
# (its back about 25 behind its middle, E). Over the bifold: a shelf or a cupboard
# between its head (204) and the ceiling (235). Made to fit (E).
OFFICE_OPTS = dict(low=dict(x=264.0, d=20.0, h=60.0, z=((314.0, 343.0), (429.0, 485.0))), over=dict(x=(289.0, 365.0), y=211.0, d=20.0, t=2.5),
                   cup=dict(x=(289.0, 365.0), y=(208.0, 232.0), d=22.0), walk=60.0, chair_back=25.0,
                   src="client (18 Dec 2026: storage for small spaces, the walk and the radiators kept clear) + E (made to fit)")
# N510 (the client, 18 Dec 2026: "more ideas for storage and display, make them more fit to go in the rooms exactly wherever you can ...
# this goes for all rooms design"): the bathroom's and the WC's, options only, each on a wall the plan leaves bare. The bathroom: over the
# radiator on the stairs' wall (z -51.65), a towel rail and shelf 15 over its top, or a slim cabinet; the mirror over the vanity swapped
# for a mirror cabinet, under the light bar and over the tap; over the bath on its side wall, two glass shelves, or a caddy across it.
# The WC: beside the toilet on the east wall, past the pipe box and the door's open leaf (to z -202), a slim cabinet or two shelves above
# a seated head; over the radiator on the west wall, a shelf or a basket for the rolls. Made to fit or standard sizes (E).
BATH_OPTS = dict(rad=dict(x=(384.0, 430.0), rail=160.0, shelf=185.0, d=20.0, t=2.5, cab=dict(y=(160.0, 210.0), d=20.0)),
                 mcab=dict(z=(-157.5, -99.5), y=(108.0, 162.0), d=14.0),
                 bath=dict(z=(-230.0, -170.0), ys=(130.0, 155.0), d=12.0, caddy=dict(z=(-202.0, -180.0), t=1.6)),
                 # N771 (28 Dec, the client: "without changing the bathroom toilet and sink improve options of design in there too"): the mirror
               # over the tiles three ways (the cabinet a hand toward the window, clear of the light's cord at x 384, z -150); over the door
               # (its caps to about 207, the cord kept clear: from x 390); half panelling on the side wall (the pipe box to the door's corner,
               # under the slim cabinet's 150); two prints by the basin over the shelf's 126
               mirror=dict(z=(-182.0, -144.0), y=(134.0, 184.0), round=45.0, cab=dict(z=(-192.0, -154.0), y=(132.0, 182.0), d=12.0), arch=dict(w=36.0, y=(128.0, 188.0))),
               door=dict(x=(390.0, 465.0), y=213.0, t=3.0, d=18.0, cup=dict(y=(209.0, 233.0), d=25.0)),
               panel=dict(z=(-286.0, -136.0), h=110.0, t=1.2, board=9.5, cap=3.0),
               prints=dict(z=((-262.0, -232.0), (-226.0, -196.0)), y=(132.0, 172.0)),
               src="client (18 Dec 2026: storage and display fitted to every room; 28 Dec: more designs, the toilet and basin kept) + E (made to fit, standard sizes)")
WC_OPTS = dict(side=dict(z=(-282.0, -208.0), y=(150.0, 200.0), d=15.0, ys=(150.0, 180.0), sd=12.0),
               rad=dict(z=(-255.0, -200.0), y=110.0, d=12.0, t=2.0, basket=dict(y=(90.0, 108.0), d=20.0, z=(-245.5, -205.5))),
               # N771 (28 Dec, the client: "without changing the bathroom toilet and sink improve options of design in there too"): the mirror
               # over the tiles three ways (the cabinet a hand toward the window, clear of the light's cord at x 384, z -150); over the door
               # (its caps to about 207, the cord kept clear: from x 390); half panelling on the side wall (the pipe box to the door's corner,
               # under the slim cabinet's 150); two prints by the basin over the shelf's 126
               mirror=dict(z=(-182.0, -144.0), y=(134.0, 184.0), round=45.0, cab=dict(z=(-192.0, -154.0), y=(132.0, 182.0), d=12.0), arch=dict(w=36.0, y=(128.0, 188.0))),
               door=dict(x=(390.0, 465.0), y=213.0, t=3.0, d=18.0, cup=dict(y=(209.0, 233.0), d=25.0)),
               panel=dict(z=(-286.0, -136.0), h=110.0, t=1.2, board=9.5, cap=3.0),
               prints=dict(z=((-262.0, -232.0), (-226.0, -196.0)), y=(132.0, 172.0)),
               src="client (18 Dec 2026: storage and display fitted to every room; 28 Dec: more designs, the toilet and basin kept) + E (made to fit, standard sizes)")
# N772 (28 Dec, the client: "plus any further options elsewhere"): the lower landing (outside the WC, the kitchen door opposite) had no
# designs. Its side wall (x 467) from the WC door's frame to the stairs' switch (z -126 to -56): a tall mirror, two picture ledges, or a
# Shaker peg rail with a shelf, all slim (the passage is 92 wide: 77 left past the rail's shelf)
LOWLAND_OPTS = dict(z=(-126.0, -56.0), mirror=dict(z=(-111.0, -71.0), y=(40.0, 160.0)), ledges=dict(y=(120.0, 160.0), d=10.0),
                    pegs=dict(y=160.0, n=5, shelf=dict(y=185.0, d=15.0, t=2.0)),
                    src="client (28 Dec 2026: further options) + E (made to fit, standard sizes)")
# N950-N955 (the client, 29 Dec 2026: "can you make more bespoke furniture and storage ideas in all rooms for the designs"): one made-to-fit
# piece a room in the media wall's oak, each a new choice in a spot the room's Designs already clear (the walk, the doors, the radiators),
# so it swaps with what is there. Options only, sizes E (made to fit). x/z: the wall's span, y: heights off the floor, d: out from the wall.
BESPOKE_OPTS = dict(hall=dict(z=(135.0, 245.0), y=100.0, d=12.0, drawer=11.0),           # the corridor wall: 73 wide, 61 left past it at the hip
                    landing=dict(x=(395.0, 455.0), y=(105.0, 195.0), d=12.0, shelves=(135.0, 165.0)),   # the wall ahead, clear of the mirror (x 463)
                    bed2=dict(z=(-80.0, 20.0), ys=(118.0, 156.0), d=9.0, sleeve=31.4),   # the side wall, over the bed by the door and the amp
                    master=dict(z=(154.0, 196.0), y=(110.0, 170.0), d=10.0),              # the head wall's gap between the sliders' track and the bedside
                    office=dict(n=3),                                                     # the low cupboards' spot (OFFICE_OPTS low), drawers
                    bath=dict(cubby=14.0),                                                # the mirror cabinet's spot (BATH_OPTS mcab), an open cubby under
                    src="client (29 Dec 2026: more bespoke furniture and storage in every room) + E (made to fit, 18 mm oak)")
# N956, N957 (the client, 29 Dec 2026: "improve wall cupboard options for bedroom too and other wall features"): bedroom 1's head wall over
# the headboard (118 high) between the bedsides, bedroom 2's side wall where its wall cupboards go, the office over its bifold. Each a new
# choice in the group that holds that spot, so it swaps with what is there. Options only, sizes E (made to fit). y: off the floor, d: out.
BEDWALL_OPTS = dict(slats=dict(z=(250.0, 403.0), y=(121.0, 200.0), slat=2.7, gap=1.3, cap=14.0),          # bedroom 1: oak slats over the bed, a lit cap shelf
                    niche=dict(z=(249.0, 403.0), y=(165.0, 205.0), d=32.0, w=54.0),                     # bedroom 1: cupboards each side of a lit open niche
                    bed2=dict(z=(-78.0, 40.0), y=(170.0, 230.0), d=32.0, ledge=dict(y=140.0, d=10.0)),   # bedroom 2: oak cupboards, a lit record ledge under
                    office=dict(x=(289.0, 365.0), y=(212.0, 236.0), d=24.0),                             # the office over the bifold: a lit oak display box
                    src="client (29 Dec 2026: better bedroom wall cupboards and wall features) + E (made to fit, 18 mm oak, a warm LED strip)")
# N927 (the client, 29 Dec 2026: "more bespoke furniture and storage ideas in all rooms for the designs"): the lower landing's side wall,
# by the back door's way out: a slim made-to-fit oak shoe cabinet, two tilt-out flaps (75 left to walk past). Options only, sizes E.
BESPOKE_LOW = dict(z=(-120.0, -64.0), h=104.0, d=17.0, src="client (29 Dec 2026: more bespoke furniture and storage) + E (made to fit, 18 mm oak)")
# N470 (the client, 17 Dec 2026: "at the top of the stairs on the top floor id like a long mirror on the right side that is affordable and
# large enough to view a whole outfit in, then design what else can go here and on the long wall up the stairs and above the stair well
# hole in the empty wall next to the bathroom"): options only. The mirror on the party wall at the top (the right coming up), between the
# flight's top and the wall ahead; the gallery stepped with the stairs (centres 150 over the nosings); the prints on the bathroom's wall
# over the stairwell, at eye level from the landing. Sizes from the listings (fit.SOURCES landingpieces).
LANDING_OPTS = dict(mirror=dict(w=65.0, h=150.0, t=3.0, y=40.0, z=(196.5, 261.5)),          # 18 Dec, "bigger upstairs mirror": NISSEDAL 65 x 150, the wall's width, its foot 40 up
                    tall=dict(w=78.0, h=196.0, t=3.0, y=25.0, z=(183.5, 261.5)),                    # HOVET 78 x 196, 25 up, past the top step (the treads under it at 0..6)
                    pegs=dict(y=160.0, n=5, shelf=dict(y=200.0, d=15.0, t=2.0), x=(390.0, 460.0)),   # a Shaker peg rail, a shelf over it
                    ahead_print=dict(w=50.0, h=70.0, y=(110.0, 180.0)),                           # RÖDALM 50 x 70 on the wall ahead
                    gallery=dict(w=30.0, h=40.0, z=(45.0, 85.0, 125.0, 165.0), over=150.0),       # RÖDALM 30 x 40, four, with the rake
                    ledges=dict(l=55.0, d=12.0, z=(38.0, 96.0, 154.0), y=125.0),                # MOSSLANDA 55, stepped, 125 over the nosing
                    well_big=dict(w=50.0, h=70.0, y=(115.0, 185.0)),                              # over the stairwell, from the landing's floor
                    well_three=dict(w=21.0, h=30.0, gap=6.0, y=(135.0, 165.0)),
                    # N481 (the client, 18 Dec 2026: "a shelf that can go above all the upstairs 3 doors together ... various beer and pale ale
                    # bottles from UK"): on the landing face (x 282.7) over bedroom 2's, the airing cupboard's and bedroom 1's doors, edge to edge
                    # (FIT_DOORS), its top 210 (the doors' frames end about 205; the ceiling is 235, a 330 ml bottle 22), 14 deep (the passage is 99)
                    beer=dict(x=282.7, z=(-33.0, 260.0), y=211.5, d=14.0, t=3.5, pitch=8.2),   # 18 Dec: the whole wall, bathroom frame to office frame, floating over the doors' caps (207.5)
                    src="client (17 Dec 2026: a long mirror at the top of the stairs, the landing and stair walls designed) + ikea.com (NISSEDAL, RÖDALM, MOSSLANDA)")
# N482 (the client, 18 Dec 2026: "a small projector pull down screen for the bedroom 1 that would go infront of any shelves etc opposite the
# bed and the projector would be somewhere above the bed"): options only. The screen on the wall facing the bed's foot (x 251, MASTER bed x 0-199,
# the shelves option 20 deep there), its case 24 off the wall so it hangs in front of them; 150 wide, 84 of fabric (16:9, a 68" diagonal) and an 8
# black drop (E: a manual wall or ceiling pull-down, the listings' 70-84" sizes). The projector over the bed's head, its lens facing the screen:
# on a 30 deep shelf on the head wall (throw ~2.0 m, 1.3:1) or hung 50 off the head wall on a drop (throw 1.8 m, 1.2:1), centred on the bed.
# N483 (the client, 18 Dec 2026: "more custom furniture and storage ... fit my room shapes and small spaces, space to walk and radiators"; for
# bedroom 1): wall-hung only, nothing on the floor, so the walking space stays. On the head wall (x 0): a shelf over each bedside (their z,
# BED1 bedsides 203-243 and 409-449), 18 deep at 128 (clear of the bedsides' 74 and the lamps), or a high shelf for bags and boxes in the
# gap by the wardrobes (z 146-200, 175 up, 18 deep: head height clear). No radiator is on that wall (E, as the plan).
BED1_SMALL = dict(over_sides=dict(z=((203.5, 243.5), (409.5, 449.5)), y=128.0, d=18.0, t=2.5), high=dict(z=(152.0, 200.0), y=175.0, d=18.0, t=2.5),
                  src="client (18 Dec 2026: small-space storage, room to walk) + E")
PROJ_OPTS = dict(screen=dict(x=227.0, z=(261.0, 411.0), top=231.8, w=84.0, drop=8.0, case_r=3.2),
                 proj=dict(w=24.0, d=20.0, h=10.0), shelf=dict(x=0.0, y=214.0, d=30.0, t=2.5, z=(299.0, 354.0)), hang=dict(x=40.0, y=222.8, drop=0.0),
                 src="client (18 Dec 2026: a pull-down screen and a projector over the bed) + E (a 68-inch 16:9 pull-down, a pocket projector's size)")
# N509 (the client, 18 Dec 2026: "i cant get it slightly to the left and flush with the ceiling"): the screen 10 to the left as you face it
# (house z up: the viewer mirrors x), its case's top at the ceiling (235 - its 3.2 radius); the hung projector up against its ceiling plate
# the client's own numbers from the app (house/client_edits.json, written by tools/pull_edits.py) replace the guesses above
__import__("client_edits").apply(globals())


def _porch_fit():
    """N830: the porch's cupboards, their doors and the front door from PORCH_SET, after the client's numbers: the cupboards' walls move, the
    porch's opening is what is left between them, the front door sits in it. Stopped (not drawn) where parts would collide: a cupboard
    no longer than the hall's wall allows, the porch at least 50 across, the leaf 7 narrower than the porch, a door inside its cupboard."""
    P, W = PORCH_SET, INSIDE["w"]; front = INSIDE["back"] + INSIDE["d"]; x0 = WALL_HALL
    P["meter_across"] = max(20.0, min(P["meter_across"], W - x0 - 50.0 - 40.0))
    P["bin_across"] = max(30.0, min(P["bin_across"], W - x0 - 50.0 - P["meter_across"]))
    e_x1, w_x0 = x0 + P["meter_across"], W - P["bin_across"]
    FIT["ground"]["front_store_e"] = dict(x0=x0, x1=round(e_x1, 1), z0=round(front - min(P["meter_len"], 72.6), 1))
    FIT["ground"]["front_store_w"] = dict(x0=round(w_x0, 1), z0=round(front - min(P["bin_len"], 72.6), 1))
    FIT["ground"]["porch"] = dict(x0=round(e_x1, 1), x1=round(w_x0, 1))
    FIT_DOOR_LINE["store_e"], FIT_DOOR_LINE["store_w"] = round(e_x1, 1), round(w_x0, 1)
    for did, ln, dw in (("store_e", P["meter_len"], P["meter_door"]), ("store_w", P["bin_len"], P["bin_door"])):
        z0 = front - min(ln, 72.6); b = front - 10.7; a = max(z0 + 3.0, b - dw)
        if a < b - 20 and (did == "store_w" and ln >= 72.6 and dw >= 55.6):
            continue                                 # the plans' own door (433.1 to 488.7): left as it was
        FIT_DOORS[did] = (round(a, 1), round(b, 1))
    porch = w_x0 - e_x1; leaf = min(P["door_w"], porch - 7.0); mid = (e_x1 + w_x0) / 2 + max(-(porch - 7.0 - leaf) / 2, min(P["door_off"], (porch - 7.0 - leaf) / 2))
    FIT_DOORS["hall_porch"] = (round(mid - leaf / 2, 1), round(mid + leaf / 2, 1))
    next(o for o in OPENINGS if o["id"] == "front_door")["x"] = (round(e_x1, 1), round(w_x0, 1))


_porch_fit()

# the client (two photos down the hatch and a picture over the model): "secret room seems to be square not rectangle and has something
# blocking towards the front. it roughly has this shape with a wall in the middle behind the kitchen and a drain shown by the yellow circle.
# it is accessible right now through a water mains cover (the large heavy rectangle metal covers used by uk water companies) and is around
# the middle of our garage": square (FIT), the rest to the front solid (earth: what it is, unknown); a buff brick pier off the middle of the
# back wall (one brick wide, out about 0.4 of the room as the picture: E); the floor drain's square grate near the hall side, towards the
# front (the picture: E); the cover in the garage floor's middle (a 600 × 450 access cover, E). Walls: the photos' pale buff brick.
SECRET = dict(pier=dict(w=21.5, d=115.0), drain=dict(x=219.0, z=268.0, s=15.0), cover=dict(w=60.0, d=45.0),
              src="client's photos and picture (31 Oct) + E (sizes)")
# the client (a picture of the garage's back corner by the hall): "the garage has a similar chimney gap at the back left but its a
# bunch of chipboard covering the air vents that built the old blow air heating from downstairs. it now is pretty vacant with possible pipe
# or two": a chipboard box in that corner, in line with the chimney breast's edge (geometry.BREAST_X: the stack runs on behind it), as deep
# as the breast is in the living room (E: 39), floor to ceiling, hollow
GARAGE_BOX = dict(x0=186.0, d=39.0, t=1.8, src="client + the chimney breast's line (E: depth)")
# N445 (the client, 17 Dec 2026): "i currently have an L desk in the office that covers the whole wall where pc is and has a 1m stick out
# against the window for the L side. when we fit the oak desk we're going to put this in the garage. assess best spot ... add appropriate
# garage storage ... make sure furniture is movable": the L desk the office's wall long (223, the oak desk's run) with its 100 return, 60
# deep (E), the dark top on black legs, in the back corner on the alley side: the long run down the side wall, the return along the back
# wall (the hall side's back corner has the chipboard box, the front the up-and-over door's swing, the middle the access cover, kept clear).
# Storage: four 5-tier boltless units (Screwfix 957RK, 90 × 45 × 180) down the hall wall from the box to the door, two totes on each of the
# lower three tiers; a 120 × 60 pegboard over the desk's long run; two ceiling racks (a 4 × 2 ft overhead rack, 122 × 61, dropped 60) over
# the back half, behind the door's track. Each a piece of its own, so it drags.
GARAGE = dict(desk=dict(len=223.0, ret=100.0, d=60.0, h=74.0, t=2.5, z0=46.0, src="client (the office's wall, 1 m return) + E (60 deep, 74 high)"),
              shelves=dict(w=90.0, d=45.0, h=180.0, tiers=5, z0=86.0, n=4, src="screwfix.com 957RK: 5-tier galvanised boltless, 900 × 450 × 1800"),
              tote=dict(w=40.0, d=60.0, h=30.0),
              peg=dict(z=(100.0, 220.0), y=(92.0, 152.0)),
              racks=dict(x=(80.0, 202.0), z=((120.0, 181.0), (192.0, 253.0)), drop=60.0, src="a 4 × 2 ft overhead garage rack (122 × 61, drop 56–102)"))


# N272 (the upgrade review, 24 Nov 2026): the rooms that had none. Estimates (E) until the client says where theirs are: a single panel
# under or near each window, standard sizes (60 high, 15 up). axis: the wall
# runs along x or z; each a Measure row (house/measure.py)
RADIATORS = dict(master=dict(axis="x", x=(62.5, 182.5), y=(10.0, 70.0)),     # 17 Dec, the client: "under the window"; their photos the same day:
                 # a 1200 × 600 panel (E, standard), centred under the window, about 17 short of the reveal each side
                 # 18 Dec 2026, the client: "that radiator goes next to the bed on the wall between bedroom 1 and 2": off the landing's wall (clear of
                 # bedroom 2's door), on the shared wall z 79.5 past the chair-bed (ends x 180) and the slat panels (end x 200), the plan's
                 # 51-off-the-wall bed option too (ends x 195); 60 wide (E)
                 bed2=dict(axis="x", x=(201.0, 261.0), y=(15.0, 65.0)),
                 # 27 Nov 2026, the client: "no top floor radiator at the top of the stairs either. there is one like this in the top floor
                 # boiler towel cupboard at the bottom back of the cupboard": the landing's out, a low panel on the cupboard's back wall
                 airing=dict(axis="z", z=(70.0, 130.0), y=(10.0, 60.0)),
                 # N653 (28 Dec 2026, the client: "take rad out of downstairs bathroom"): the WC's radiator (N447) is out
                 # 16 Dec 2026, the client (N401): "my bathroom radiator is a larger black radiator raised about 10cm off the ground and
                 # is roughly 1.2m tall maybe"; 17 Dec: "mine have horizontal bars": a tall black radiator, horizontal bars, 120 high (width E);
                 # N490 (asked 16 Dec; her photos 24 Dec): "raise the bathroom radiator ... and make it come to just below height as the mirror":
                 # her photos show it standing on the floor pipes (10 up), its top just under the mirror's top (BATH mirror y 163): 10 to 155
                 bathroom=dict(axis="x", x=(386.0, 428.0), y=(10.0, 155.0)),  # on the stairs' wall, past the vanity
                 src="E (standard panel sizes; where: the upgrade review's guess; the bathroom's: the client, 16 Dec)")
