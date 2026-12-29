/* N396, N397 (REAL_PLAN section 43): the kitchen's designs to pick from, as finish slots (S.fin.kitchen[n], 23_finish.js SLOTS), so Share,
   Send, undo and Changes carry them. A group: its slot, name, the plan's choice, and its choices [key, name, one line (what, size,
   source), colour for its swatch, £ [lo, hi], the pieces it shows]. Every choice's pieces are in the house file (house/model.py
   `kitchen_options`, `kopt.<group>.<choice>`); what isn't picked is taken out as the floor is built (08_house_edits.js editedFloor), so
   the bake, which reads the page as built, never sees them. In the house menu's Designs (27_house_menu.js). Function declarations only: the first build runs before the parts' consts are set */
function KOPT() { return KOPT.v || (KOPT.v = {
  102: { name: "Breakfast bar", part: "furniture", plan: "now", c: [
    ["now", "As it is", "The bar on chrome legs, two stools", "#26282a", [0, 0], ["kitchen.bar", "kitchen.stool", "kitchen.stool2"]],
    ["slim", "Slim oak counter", "Solid oak, 30 deep at 92, on brackets over the radiator; the stools tuck under (B&Q GoodHome Kava oak, cut)",
      "#b8844f", [120, 220], ["kopt.bar.slim", "kopt.bar.slim.stool", "kopt.bar.slim.stool2"]],
    ["round", "Round table for two", "70 Ø pedestal table, two chairs, 90 clear toward the units",
      "#c9a06a", [90, 220], ["kopt.bar.round", "kopt.bar.round.chair", "kopt.bar.round.chair2"]],
    ["tall", "Tall larder unit", "Gloss 35 × 60 × 212 larder unit at the door end, clear of the radiator; two oak shelves over it (E, made to fit)", "#ebeae6", [260, 420], ["kopt.bar.tall"]],
    // N792: in the bar's own space, the back door and its swing clear, the radiator kept clear
    ["short", "Shorter bar, tall unit", "The bar ends over the radiator, your stools at it; a gloss 35 × 60 × 212 larder unit by the door (E)", "#7f8d72",
      [300, 500], ["kopt.bar.short", "kopt.bar.short.stool", "kopt.bar.short.stool2", "kopt.bar.tall"]],
    // N796: no bar, the radiator and both doors clear; her two stools kept in each
    ["bistro", "High bistro table", "60 Ø oak at 92 on a black pedestal, by the radiator, not over it; your two stools (E)", "#b8844f",
      [90, 180], ["kopt.bar.bistro", "kopt.bar.bistro.stool", "kopt.bar.bistro.stool2"]],
    ["island", "Trolley island", "Oak-topped trolley 80 × 50 at 90 on castors, a drawer and a shelf; wheel it where you need it; your stools (E)", "#c9a06a",
      [150, 300], ["kopt.bar.island", "kopt.bar.island.stool", "kopt.bar.island.stool2"]],
    ["wall", "Counter on the cupboard", "Oak 90 × 40 at 92 that folds flat on the cupboard's kitchen wall, the cats' way in kept under it; your stools (E)", "#a87a48",
      [110, 220], ["kopt.bar.wall", "kopt.bar.wall.stool", "kopt.bar.wall.stool2"]]] },
  103: { name: "Boiler cover", part: "storage", plan: "now", tap: ["kitchen.boiler"], c: [
    ["now", "As it is", "The boiler on show", "#f2f2f0", [0, 0], []],
    ["oak", "Oak slats", "Oak box to the ceiling round the 40 × 70 × 30 boiler, slatted lift-off front; 15 clear below (Alpha E-Tec manual)", "#b8844f", [120, 220], ["kopt.boiler.oak"]],
    ["gloss", "Gloss white", "Units' gloss round the 40 × 70 × 30 boiler, lift-off front, 15 clear below (its manual: no vents needed)", "#ebeae6", [90, 160], ["kopt.boiler.gloss"]],
    ["chalk", "Chalkboard", "Chalkboard-paint MDF like the cubby's doors, round the 40 × 70 × 30 boiler, lift-off front (E, made to fit)", "#2f3133", [70, 130], ["kopt.boiler.chalk"]],
    // N791: the manual's gaps kept (5 each side, 15 below, 45 clear in front with it open); its gauge and valves reached by opening it
    ["units", "Wall-unit doors", "Gloss box to the ceiling, two doors and handles as the wall cupboards'; they open for a service (E)", "#d9d9d4", [150, 280], ["kopt.boiler.units"]],
    ["rattan", "Oak and cane", "Oak frame with a cane front, lift-off; air through it, though its manual needs none (E)", "#c8a874", [150, 260], ["kopt.boiler.rattan"]],
    // N924: two more on the same shell, the manual's gaps kept
    ["shaker", "Sage Shaker doors", "Two sage doors, each a frame round a sunk panel, brass knobs; they open for a service (E)", "#7d8c74", [180, 320], ["kopt.boiler.shaker"]],
    ["spice", "Oak with spice rails", "A plain oak front, three oak rails of spice jars across it; it lifts off with them (E)", "#b8844f", [160, 280], ["kopt.boiler.spice"]]] },
  104: { name: "The larder, under the stairs", part: "storage", plan: "now", c: [   // N480: the larder's stair wall
    ["now", "Shelves", "Birch shelves on the stair wall, as now", "#d9c3a0", [0, 0], ["larder.shelves"]],
    ["pull", "Pull-outs under the stairs", "The void under the flight opened: five pull-outs 80 deep, flush birch fronts, stepped to the slope (E, made to fit)",
      "#c9a06a", [700, 1300], ["kopt.larder.pull"]],
    ["bins", "Bag pull-outs and a store", "Two pull-outs by the door for the white and blue canvas bags, three cupboards behind to the stair's slope; birch fronts flush (E, made to fit)",
      "#8a8f94", [600, 1100], ["kopt.larder.bins"]],
    ["custom", "Made-to-fit cupboards", "Base cupboards 28 deep and a birch worktop for the shopping, oak shelves over, a tall slim cupboard at the back; 60 left to walk (E, made to fit)",
      "#b8844f", [800, 1500], ["kopt.larder.custom"]],
    ["bags", "Recycling bag bays", "The white and blue 50 L bags in two bays beside the fridge-freezer, a cupboard in front, a worktop and oak shelves over (sizes made to fit, E)",
      "#4a6a8a", [450, 900], ["kopt.larder.bagpair"]],
    ["store", "Bags and a tall cupboard", "Two bag bays beside the fridge-freezer, a tall cupboard in front, a worktop and shelves; 60 left to walk (E, made to fit)",
      "#c9a06a", [900, 1700], ["kopt.larder.store"]],
    ["slim", "One-jar-deep shelves", "Oak shelves 15 deep, 22 apart, floor to 200: every jar in one row; the white and blue bags on pegboard hooks by the door (E, made to fit)",
      "#d9b98a", [350, 700], ["kopt.larder.slim"]],
    ["crates", "Oak crates on a frame", "An oak frame 30 deep with three tiers of slide-out crates for veg, tins and spares, a bread bin on top (E, made to fit)",
      "#c9a06a", [300, 600], ["kopt.larder.crates"]],
    ["coffee", "Pantry with a coffee station", "Drawers and cupboards, an oak worktop with the coffee machine and kettle, glass cupboards over, a bottle rack (E, made to fit)",
      "#6b4a32", [1100, 2000], ["kopt.larder.coffee"]]] },
  // N810: a built-in litter drawer for the cats; the choice hides the larder's own shelves and every other larder design (7th item)
  196: { name: "A litter drawer under the stairs", part: "storage", plan: "now", c: [
    ["now", "Nothing", "No litter tray in the larder, as now", "#d6cdbf", [0, 0], []],
    ["litter", "Litter drawer", "A birch drawer on runners in the void under the stairs, the cats' way in at its back end, a vent over, shelves past it (E, made to fit)",
      "#c9a06a", [300, 700], ["kopt.larder.litter"],
      ["larder.shelves", "kopt.larder.pull", "kopt.larder.bins", "kopt.larder.custom", "kopt.larder.bagpair", "kopt.larder.store", "kopt.larder.slim", "kopt.larder.crates", "kopt.larder.coffee"]]] },
  190: { name: "The cupboard: cleaning or cat home", part: "storage", plan: "tree", c: [   // N794: her cat tree layout is the plan (29 Dec 2026)
      // N663: the second cupboard, beside the larder
    ["now", "Cleaning cupboard", "Shelves on the far wall, the vacuum, mop and ironing board, as now", "#d9c3a0", [0, 0], ["cupboard.shelves"]],
    ["cat", "Cat home", "For two cats: a stair of shelves 38 apart, a sisal tree, scratchers, a hideaway, a lookout, a tunnel; your bowls on a raised oak feeder, water under the shelves (E)",
      "#a98a5c", [300, 650], ["kopt.cat.home", "kopt.cat.flap"]],
    ["tree", "Cat tree and ledges", "A sisal tree to the ceiling, ledges to a lookout, a warm shelf with a Pet Remedy 15 W heat pad, 2 wet-food bowls, a dry-food plate, water apart (E)",
      "#8c7a5a", [400, 800], ["kopt.cat.tree", "kopt.cat.flap"]],
    ["dens", "Cosy dens", "A carpeted bench with two den cubes, soft shelves to a lookout, a sisal post; your bowls on an oak tray by the door, a water fountain on the bench (E)",
      "#b79a78", [350, 800], ["kopt.cat.dens", "kopt.cat.flap"]],
    ["share", "Cats and cleaning", "An oak slatted screen and gate: vacuum, mop and a locked spray cabinet by the door; shelves, beds and your bowls on a mat on the cats' side (E)",
      "#9a8466", [300, 600], ["kopt.cat.share", "kopt.cat.flap"]]] },
  105: { name: "Extractor", part: "appliance", plan: "none", c: [   // N395 (18 Dec 2026: "put the extractor fan options in too"): over the cooker's gap, on its tiles
    ["none", "None", "As now, no hood", "#d8d6d0", [0, 0], []],
    ["chimney", "Chimney hood", "60 stainless, between the cupboards, 65 over the hob, ducted out the wall behind (Hotpoint HSFX1.1)", "#c8cacc", [180, 320], ["kopt.hood.chimney"]],
    ["glass", "Angled glass", "60 black glass, angled, quieter to work under (Bosch DWK67EM60B, B&Q)", "#26282a", [300, 480], ["kopt.hood.glass"]]] },
  180: { name: "Kitchen door", part: "door", plan: "now", c: [
    // N780 (slot 180: 106 is the units' handles) (28 Dec 2026: "an acceptable door given the small amount of space"): none swings into the room
    ["now", "As it is", "Her 80 opening, no door", "#d6cdbf", [0, 0], []],
    ["slide", "Sliding door", "84 × 205 white leaf on a soft-close track, parks on the bare wall toward the store; no swing (E)", "#f2f2f0", [180, 380], ["kopt.kdoor.slide"]],
    ["pocket", "Pocket door", "A 762 leaf slides into the stair wall (Eclisse kit, 100 wall): building work, a stud wall only", "#ebeae6", [700, 1400], ["kopt.kdoor.pocket"]],
    ["bifold", "Bifold door", "Two 39 panels fold back against the bar's end, 40 out (Homebase 762 bi-fold)", "#b8b2a6", [150, 350], ["kopt.kdoor.bifold"]],
    ["fold", "Concertina door", "White PVC, stacks to 13 at the bar's end, the cheapest (B&Q Eurostar)", "#e4e2dc", [40, 120], ["kopt.kdoor.fold"]]] },
  107: { name: "Mini fridge", part: "appliance", room: "bed3", card: 107, plan: "none", c: [   // N405: between the two seats (survey_data.OFFICE fridges)
    ["none", "None", "Nothing between the seats", "#b8844f", [0, 0], []],
    ["pro15", "Subcold Pro 15", "15 L, 26.6 × 33.5 × 41, under the desk, 35 dB (subcold.com)", "#f2f2f0", [75, 90], ["kopt.ofridge.pro15"]],
    ["dh57", "Baridi 25 L", "25 L, 38 × 38 × 47.5, under the desk, 23 dB, the quietest (Baridi DH57)", "#26282a", [115, 135], ["kopt.ofridge.dh57"]],
    ["eco50", "Subcold Eco50", "45 L, 45 × 45 × 51, under the desk, 39 dB (subcold.com)", "#f2f2f0", [130, 160], ["kopt.ofridge.eco50"]],
    ["eco75", "Subcold Eco75", "74 L, 48 × 49 × 62.7, the largest that goes under the desk, 41 dB (subcold.com)", "#f2f2f0", [170, 210], ["kopt.ofridge.eco75"]],
    ["pro4", "Subcold Pro 4", "4 L, 19.5 × 24.3 × 27, on the desk between the screens, 28 dB (B&Q)", "#26282a", [35, 40], ["kopt.ofridge.pro4"]]] },
  // N485: the office's storage for its small spaces, on its card (107): the walk behind the chairs, the bifold and the radiator kept clear
  108: { name: "Under the cubes", part: "storage", room: "bed3", card: 107, plan: "now", c: [
    ["now", "Nothing", "The wall under the cube shelves bare, as now", "#d6cdbf", [0, 0], []],
    ["cup", "Low oak cupboards", "Two 60 high, 20 deep, push to open, either side of the folding table; 60 left to walk behind the chairs (E, made to fit)",
      "#b8844f", [180, 300], ["kopt.office.low.cup"]],
    ["open", "Low open shelves", "The same two, open, with boxes and a basket: games, cables, post (E, made to fit)", "#c9a06a", [90, 160], ["kopt.office.low.open"]],
    // N954: made to fit, push-to-open drawers in the same spot
    ["drawers", "Low oak drawers", "Two oak chests of three push-to-open drawers, 60 high, 20 deep: stationery, cables, chargers (E, made to fit)",
      "#a87a48", [220, 360], ["kopt.office.low.drawers"]]] },
  109: { name: "Over the door", part: "door", room: "bed3", card: 107, plan: "now", c: [
    ["now", "Nothing", "The wall over the bifold bare, as now", "#d6cdbf", [0, 0], []],
    ["shelf", "Oak shelf", "76 × 20 at 211, three boxes on it, over the door's frame (E)", "#b8844f", [30, 60], ["kopt.office.door.shelf"]],
    ["cup", "White cupboard", "76 × 22, two doors, 208 to 232 up (E)", "#ebeae6", [80, 150], ["kopt.office.door.cup"]],
    // N957
    ["lit", "Lit display box", "76 × 24 oak, three bays with a warm strip each: small things on show over the door (E, made to fit)", "#b8844f", [90, 160], ["kopt.office.door.lit"]]] },
  // N410: bedroom 1 (the master), its card fin:master:110; the bed and the two frames stay where they are
  110: { room: "master", name: "Wardrobe doors", part: "storage", plan: "now", c: [
    ["now", "Open frames", "As now, no doors", "#f2f2f0", [0, 0], []],
    ["hinged", "White doors", "Two hinged 49.5 × 201 a frame, long bar handles (ikea.com PAX)", "#ebeae6", [120, 200], ["kopt.bed1.doors.hinged"]],
    ["mirror", "Mirror sliders", "A pair of 100 × 199 mirror sliders on a top track, no swing (E, made to fit)", "#c9d3d6", [250, 450], ["kopt.bed1.doors.mirror"]]] },
  111: { room: "master", name: "Inside the wardrobes", part: "storage", plan: "now", c: [
    ["now", "As now", "Each: a rail, a top shelf, three drawers", "#d8d2c4", [0, 0], ["master.wardrobe1.fit", "master.wardrobe2.fit"]],
    ["double", "Double rail", "Wardrobe 1 two rails: twice the shirts and trousers", "#3d4a5c", [20, 45], ["kopt.bed1.inside.double", "master.wardrobe2.fit"]],
    ["tower", "Double rail + drawers", "Wardrobe 1 two rails; wardrobe 2 six drawers, three shelves (ikea.com)", "#7a2f2f",
       [90, 170], ["kopt.bed1.inside.double", "kopt.bed1.inside.tower"]]] },
  112: { room: "master", name: "Bedsides", part: "furniture", plan: "now", c: [
    ["now", "As now", "Pine, three drawers, 60 high", "#c8a06a", [0, 0], ["master.bedside203", "master.bedside409"]],
    ["tall", "Taller pine", "Five drawers, 74 high, just under the sockets (E)", "#b98d55", [180, 320], ["kopt.bed1.sides.tall"]],
    ["float", "Wall-hung oak", "40 × 30 with a drawer, a basket under each (E)", "#b8844f", [90, 170], ["kopt.bed1.sides.float"]]] },
  113: { room: "master", name: "Under the window", part: "window", plan: "now", c: [
    ["now", "Slim chest", "54 × 30 × 110 pine, left of the radiator; 60 to walk past the bed (E)", "#c8a06a", [0, 0], ["master.chest"]],
    ["seat", "Radiator cover", "135 × 30 slatted oak over the radiator, a deep top at 82, heat out through the slats; slim chest kept (E)",
      "#b8844f", [150, 280], ["master.chest", "kopt.bed1.window.seat"]],
    ["low", "Deep oak sill", "135 × 25 oak at 82 on brackets, 12 over the radiator: plants and a lamp; slim chest kept (E)",
      "#c9a06a", [40, 80], ["master.chest", "kopt.bed1.window.low"]]] },
  114: { room: "master", name: "Over the bed", part: "wall", plan: "now", c: [
    ["now", "As now", "The print", "#9b8b6e", [0, 0], ["master.print"]],
    ["shelf", "Oak shelf", "129 × 20 at 136 on black brackets, books and a box (E)", "#b8844f", [30, 70], ["kopt.bed1.over.shelf"]],
    ["cab", "Wall cupboards", "Three white cupboards, 155 × 33, 165 to 205 up (E)", "#ebeae6", [150, 280], ["kopt.bed1.over.cab"]],
    // N957, N956: a feature wall and lit cupboards over the bed
    ["slats", "Oak slat wall, lit shelf", "Oak slats on black felt over the headboard, 153 wide to 200 up, a cap shelf with a warm strip washing down (E, made to fit)",
      "#8a6a48", [220, 380], ["kopt.bed1.over.slats"]],
    ["niche", "Cupboards round a lit niche", "Two white cupboards 165 to 205 up, an open oak niche lit from its top between them: books, a plant (E, made to fit)",
      "#d8d2c4", [220, 380], ["kopt.bed1.over.niche"]]] },
  // N464: wall storage, nothing the plan (survey_data.WALL_OPTS)
  115: { room: "master", name: "Facing the bed", part: "wall", plan: "now", c: [
    ["now", "Nothing", "The wall bare, as now", "#d6cdbf", [0, 0], []],
    ["shelf", "Two oak shelves", "180 × 20 at 140 and 175, books and boxes; high and shallow past the bed's foot (E)", "#b8844f", [60, 120], ["kopt.bed1.facing.shelf"]],
    ["peg", "Peg rail", "190 long at 160, nine pegs, a shelf on top: robes, bags (E, Shaker style)", "#c9a06a", [40, 90], ["kopt.bed1.facing.peg"]]] },
  116: { room: "master", name: "Over the door", part: "door", plan: "now", c: [
    ["now", "Nothing", "The wall bare, as now", "#d6cdbf", [0, 0], []],
    ["shelf", "Oak shelf", "118 × 25 at 211, three boxes on it (E)", "#b8844f", [40, 80], ["kopt.bed1.door.shelf"]],
    ["cup", "White cupboard", "118 × 30, two doors, 210 to 234 (E)", "#ebeae6", [100, 180], ["kopt.bed1.door.cup"]]] },
  // N482: bedroom 1's pull-down projector screen and where the projector goes (survey_data.PROJ_OPTS)
  117: { room: "master", name: "Projector screen", part: "wall", plan: "now", c: [
    ["now", "None", "The wall bare, as now", "#d6cdbf", [0, 0], []],
    ["pull", "Pull-down screen", "150 wide, 16:9 (a 68\"), on the wall facing the bed, its case flush with the ceiling; pull it down to watch (E)", "#e9e6dc", [30, 80], ["kopt.bed1.screen.pull"]]] },
  119: { room: "master", name: "Small-space storage", part: "storage", plan: "now", c: [
    ["now", "Nothing", "The head wall bare, as now", "#d6cdbf", [0, 0], []],
    ["sides", "Shelf over each bedside", "Two 40 × 18 oak shelves at 128 over the bedsides: books and a lamp, nothing on the floor (E)", "#b8844f", [30, 70], ["kopt.bed1.small.sides"]],
    ["high", "High shelf by the wardrobes", "48 × 18 at 175 in the gap by the wardrobes: bags and boxes above head height (E)", "#c9a06a", [15, 35], ["kopt.bed1.small.high"]],
    // N953
    ["jewel", "Jewellery cabinet", "42 × 10 × 60 oak in the gap by the wardrobes, a mirror door: necklaces on hooks, rings and watches on shelves (E, made to fit)",
      "#b8844f", [90, 160], ["kopt.bed1.small.jewel"]]] },
  118: { room: "master", name: "Projector", part: "wall", plan: "now", c: [
    ["now", "None", "No projector, as now", "#d6cdbf", [0, 0], []],
    ["shelf", "On a shelf", "On a 55 × 30 oak shelf on the head wall, 214 up, over any cupboards, 2 m from the screen (projector £80-250 extra, E)", "#b8844f", [25, 45], ["kopt.bed1.proj.shelf"]],
    ["hang", "Hung from the ceiling", "Flush on the ceiling, 40 off the head wall, 1.8 m from the screen (projector £80-250 extra, E)", "#26282a", [20, 40], ["kopt.bed1.proj.hang"]]] },
  // N450: bedroom 2 (the music room), its card fin:bed2:120; the desk, chair, keyboard and Kallax stay
  120: { room: "bed2", card: 120, name: "Layout", part: "furniture", plan: "now", c: [
    ["now", "Music room", "As now: the chair-bed, the amp and guitars in the corner", "#2e4a48", [0, 0], ["music.chairbed", "music.amp", "music.guitars"]],
    ["door", "Your bed by the door", "Your black leather double, head to the side wall, clear of your radiator; the door opens to its foot. Amp by the Kallax, guitars on wall hooks (£15–30)",
      "#1f1d1d", [15, 30], ["kopt.bed2.door.bed", "kopt.bed2.door.amp", "kopt.bed2.door.guitars"]],
    ["wall", "Your bed, head to the front", "Your bed, head to the front wall over the radiator, the guitars beside it; the door side clear, 28 behind the desk chair",
      "#5a4a3c", [0, 0], ["kopt.bed2.wall.bed", "kopt.bed2.wall.guitars", "music.amp"]]] },
  121: { room: "bed2", card: 120, name: "The Kallax", part: "storage", plan: "now", c: [
    ["now", "As now", "Four drawer inserts, boxes and records on top", "#f2f2f0", [0, 0], ["music.kallax"]],
    ["drawers", "All drawers", "Eight 2-drawer inserts, 33 × 33 (ikea.com KALLAX)", "#ebeae6", [100, 140], ["kopt.bed2.kallax.drawers"]],
    ["doors", "Doors on top", "Four door inserts on the top rows, the drawers kept (ikea.com KALLAX)", "#d8d2c4", [50, 80], ["kopt.bed2.kallax.doors"]],
    ["eaves", "Eaves cupboard doors", "Two painted doors 98 wide into the closed-off eaves (848 litres); the Kallax goes (made to fit, N743)", "#ebeae6", [280, 380], ["kopt.bed2.eaves"]]] },
  122: { room: "bed2", card: 120, name: "Over the door", part: "door", plan: "now", c: [
    ["now", "Nothing", "The wall bare, as now", "#d6cdbf", [0, 0], []],
    ["shelf", "Oak shelf", "88 × 25 at 211, three boxes on it (E)", "#b8844f", [40, 80], ["kopt.bed2.over.shelf"]],
    ["cup", "White cupboard", "88 × 30, two doors, 210 to 234 (E)", "#ebeae6", [90, 160], ["kopt.bed2.over.cup"]]] },
  123: { room: "bed2", card: 120, name: "Side wall", part: "wall", plan: "now", c: [   // N464
    ["now", "Nothing", "The wall bare, as now", "#d6cdbf", [0, 0], []],
    ["shelf", "High oak shelf", "214 × 22 at 198, records, books and boxes; clear of the slope (E)", "#b8844f", [60, 110], ["kopt.bed2.side.shelf"]],
    ["cup", "Wall cupboards", "Two white 60 × 37 × 60, 170 to 230 up, past the guitars (ikea.com METOD)", "#ebeae6", [150, 250], ["kopt.bed2.side.cup"]],
    // N952
    ["records", "Face-out record ledges", "Two lipped oak ledges 100 × 9 at 118 and 156, six records face-out to swap as you play them (E, made to fit)",
      "#a87a48", [40, 80], ["kopt.bed2.side.records"]],
    // N956
    ["oak", "Oak cupboards, lit ledge", "Two oak-fronted cupboards 118 × 32, 170 to 230 up, a warm strip under them lighting a record ledge at 140 (E, made to fit)",
      "#8a6a48", [220, 380], ["kopt.bed2.side.oak"]]] },
  124: { room: "bed2", card: 120, name: "Over the radiator", part: "wall", plan: "now", c: [
    ["now", "Nothing", "The wall bare, as now", "#d6cdbf", [0, 0], []],
    ["peg", "Pegboard", "64 × 56 white over your radiator, hooks, a shelf, a box: cables, picks, pedals (ikea.com SKÅDIS)", "#f2f2f0", [30, 50], ["kopt.bed2.rad.peg"]],
    ["ledge", "Two oak shelves", "56 × 20 at 140 and 175, over your radiator (E)", "#b8844f", [30, 60], ["kopt.bed2.rad.ledge"]]] },
  125: { room: "bed2", card: 120, name: "Under the window", part: "window", plan: "now", c: [
    ["now", "The music desk", "As now: the L desk, its chair, keyboard and monitors", "#5a4a3c", [0, 0], ["music.desk", "music.chair", "music.keyboard", "music.monitors", "music.interface"]],
    ["seat", "Window seat with record bays", "150 × 38 × 45 oak, four bays of about 50 LPs, a cushion; the desk goes (made to fit, N742)", "#b8844f", [680, 880], ["kopt.bed2.seat"]]] },
  // N510: the bathroom's storage and display, its card fin:bathroom:150; the mirror as it is the plan
  150: { room: "bathroom", card: 150, name: "Over the radiator", part: "wall", plan: "now", c: [
    ["now", "Nothing", "The wall over the radiator bare, as now", "#d6cdbf", [0, 0], []],
    ["shelf", "Towel rail and shelf", "46 × 20 oak shelf at 170, a chrome rail at 145, 15 over the radiator: towels warm (E)", "#b8844f", [40, 80], ["kopt.bath.rad.shelf"]],
    ["cab", "Slim cabinet", "46 × 20 × 50 white, 150 to 200 up: spare rolls and lotions (E)", "#ebeae6", [60, 110], ["kopt.bath.rad.cab"]]] },
  151: { room: "bathroom", card: 150, name: "The mirror", part: "wall", plan: "now", c: [
    ["now", "Mirror", "The mirror over the basin, as now", "#c9d3d6", [0, 0], ["bath.mirror"]],
    ["cab", "Mirror cabinet", "58 × 54 × 14, two mirror doors, under the light bar, over the tap (E)", "#ebeae6", [70, 140], ["kopt.bath.mirror.cab"]],
    ["oak", "Round mirror", "52 across in a thin black ring, centred on the cabinet's spot, matching the black tap and radiator (E)", "#26282a", [35, 70], ["kopt.bath.mirror.oak"]],
    // N955
    ["oakcab", "Oak cabinet and cubby", "58 × 54 × 14 oak, a mirror door over an open cubby for toothbrushes and a plant (E, made to fit)", "#b8844f", [110, 190], ["kopt.bath.mirror.oakcab"]]] },
  152: { room: "bathroom", card: 150, name: "Over the bath", part: "wall", plan: "now", c: [
    ["now", "Nothing", "The tiles bare, as now", "#d6cdbf", [0, 0], []],
    ["glass", "Glass shelves", "Two 60 × 12 at 130 and 155 on the side wall: bottles, a plant, a candle (E)", "#dfe9ee", [30, 60], ["kopt.bath.bath.glass"]],
    ["caddy", "Bath caddy", "Bamboo across the bath, a book and a candle; lifts off (E)", "#c9a06a", [20, 40], ["kopt.bath.bath.caddy"]],
    ["hooks", "Ledge and hooks", "A 60 × 8 oak ledge at 130, a basket on it, three hooks under: towel and robe within reach (E)", "#b8844f", [25, 50], ["kopt.bath.bath.hooks"]]] },
  // N510: the WC's, its card fin:wc:160
  160: { room: "wc", card: 160, name: "Beside the toilet", part: "wall", plan: "now", c: [
    ["now", "Nothing", "The wall past the pipe box bare, as now", "#d6cdbf", [0, 0], []],
    ["cab", "Slim cabinet", "74 × 15 × 50 white, 150 to 200 up, over a seated head, clear of the open door (E)", "#ebeae6", [60, 110], ["kopt.wc.side.cab"]],
    ["shelves", "Two oak shelves", "74 × 12 at 150 and 180: rolls, a basket, a plant and a print (E)", "#b8844f", [30, 60], ["kopt.wc.side.shelves"]],
    // N926
    ["cubby", "Oak roll cubby", "74 × 15 × 50 oak at 150, open: four spare rolls in one bay, a shelf, a plant and a candle in the other (E, made to fit)",
      "#a87a48", [60, 110], ["kopt.wc.side.cubby"]]] },
  161: { room: "wc", card: 160, name: "By the basin", part: "wall", plan: "now", c: [
    ["now", "Nothing", "The wall by the basin bare, as now", "#d6cdbf", [0, 0], []],
    ["shelf", "Oak shelf", "55 × 12 at 110, rolls and a hand towel (E)", "#b8844f", [20, 40], ["kopt.wc.rad.shelf"]],
    ["basket", "Wall basket", "40 × 20 rattan at 90 to 108, three rolls in it (E)", "#c9a06a", [15, 30], ["kopt.wc.rad.basket"]]] },
  // N771: more of the WC's designs, the toilet and basin as they are
  162: { room: "wc", card: 160, name: "The mirror", part: "wall", plan: "now", c: [
    ["now", "Slim mirror", "The chrome-framed one over the tiles, as now", "#c9d3d6", [0, 0], ["wc.mirror"]],
    ["round", "Round mirror", "45 across in a thin black ring (E)", "#26282a", [30, 60], ["kopt.wc.mirror.round"]],
    ["arch", "Arched mirror", "36 × 60 in an oak frame (E)", "#b8844f", [40, 90], ["kopt.wc.mirror.arch"]],
    ["cab", "Mirror cabinet", "38 × 50 × 12 white, a mirror door: spare rolls, soap (E)", "#ebeae6", [50, 110], ["kopt.wc.mirror.cab"]],
    // N926
    ["ledge", "Oak mirror and ledge", "38 × 42 oak-framed mirror over a 9 deep oak ledge: soap, a little plant (E)", "#b8844f", [45, 90], ["kopt.wc.mirror.ledge"]]] },
  163: { room: "wc", card: 160, name: "Over the door", part: "door", plan: "now", c: [
    ["now", "Nothing", "The wall over the door bare, as now", "#d6cdbf", [0, 0], []],
    ["shelf", "Oak shelf", "75 × 18 at 213, three baskets: rolls, cleaning things (E)", "#b8844f", [30, 60], ["kopt.wc.door.shelf"]],
    ["cup", "White cupboard", "75 × 25, two doors, 209 to 233 (E)", "#ebeae6", [80, 150], ["kopt.wc.door.cup"]]] },
  164: { room: "wc", card: 160, name: "Half panelling", part: "wall", plan: "now", c: [
    ["now", "None", "The side wall painted, as now", "#d6cdbf", [0, 0], []],
    ["white", "White panelling", "Tongue and groove to 110 on the side wall, a capping rail (E)", "#f5f5f2", [90, 180], ["kopt.wc.panel.white"]],
    ["sage", "Sage panelling", "The same in sage green (E)", "#7d8c74", [100, 190], ["kopt.wc.panel.sage"]],
    // N926
    ["oak", "Oak slats", "Oak slats 4 wide, 2 apart, on a dark backer to 110, an oak ledge on top (E)", "#b8844f", [140, 260], ["kopt.wc.panel.oak"]]] },
  165: { room: "wc", card: 160, name: "Prints", part: "wall", plan: "now", c: [
    ["now", "None", "The wall by the basin bare, as now", "#d6cdbf", [0, 0], []],
    ["two", "Two prints", "30 × 40 black frames over the shelf's height (E)", "#3f5a48", [25, 60], ["kopt.wc.prints.two"]]] },
  // N772: the lower landing's side wall, its card fin:lower_landing:170
  170: { room: "lower_landing", card: 170, name: "The side wall", part: "wall", plan: "now", c: [
    ["now", "Nothing", "The wall bare, as now", "#d6cdbf", [0, 0], []],
    ["mirror", "Tall mirror", "40 × 120 in a thin black frame, a last look on the way out (E)", "#26282a", [40, 80], ["kopt.lowland.wall.mirror"]],
    ["ledges", "Picture ledges", "Two 62 × 10 oak ledges at 120 and 160, frames on them (E)", "#b8844f", [35, 70], ["kopt.lowland.wall.ledges"]],
    ["pegs", "Peg rail and shelf", "Oak Shaker rail at 160, five pegs, a 15 deep shelf over it: bags, a basket (E)", "#c9a06a", [35, 70], ["kopt.lowland.wall.pegs"]],
    // N927: by the back door
    ["shoes", "Slim shoe cabinet", "56 × 17 × 104 oak, two tilt-out flaps for garden shoes, keys on top; 75 left to walk (E, made to fit)", "#a87a48", [180, 300], ["kopt.lowland.wall.shoes"]]] },
  // N464: the entrance hall's wall storage, its card fin:hall:140
  140: { room: "hall", card: 140, name: "Over the bench", part: "wall", plan: "now", c: [
    ["now", "Nothing", "The wall bare, as now", "#d6cdbf", [0, 0], []],
    ["hooks", "Shelf and hooks", "65 × 25 oak shelf at 175, two baskets, five coat hooks under it, clear of the lamp (E)", "#b8844f", [40, 80], ["kopt.hall.bench.hooks"]],
    ["cab", "Wall cabinet", "65 × 30 white, 170 to 210 up, key hooks under it (E)", "#ebeae6", [80, 140], ["kopt.hall.bench.cab"]]] },
  // N810: the shoe bench with a built-in litter tray; hides the plain bench
  148: { room: "hall", card: 140, name: "Litter in the bench", part: "storage", plan: "now", c: [
    ["now", "Nothing", "The shoe bench as now", "#d6cdbf", [0, 0], []],
    ["lid", "Litter end under a lid", "The bench 48 deep, a lift-up lid over a tray at one end, the cats' way in through its side (E, made to fit)",
      "#b8844f", [250, 500], ["kopt.hall.litter.lid"], ["hall.bench"]],
    ["drawer", "Litter drawer", "The bench 48 deep with a pull-out litter drawer in its front (E, made to fit)",
      "#c9a06a", [300, 600], ["kopt.hall.litter.drawer"], ["hall.bench"]]] },
  141: { room: "hall", card: 140, name: "Over the living room door", part: "door", plan: "now", c: [
    ["now", "Nothing", "The wall bare, as now", "#d6cdbf", [0, 0], []],
    ["shelf", "Oak shelf", "70 × 20 at 211, three baskets on it (E)", "#b8844f", [35, 70], ["kopt.hall.door.shelf"]],
    ["cup", "White cupboard", "70 × 22, two doors, 208 to 232 (E)", "#ebeae6", [80, 150], ["kopt.hall.door.cup"]]] },
  142: { room: "hall", card: 140, name: "Corridor wall", part: "wall", plan: "now", c: [
    ["now", "Nothing", "The wall bare, as now", "#d6cdbf", [0, 0], []],
    ["ledges", "Picture ledges", "Two oak ledges 150 × 10 at 125 and 165, frames on them (E)", "#b8844f", [40, 80], ["kopt.hall.wall.ledges"]],
    ["slim", "Slim cabinet", "150 × 15 white, three doors, 120 to 180 up: keys, post, leads (E)", "#ebeae6", [90, 160], ["kopt.hall.wall.slim"]],
    // N950
    ["drop", "Oak drop-zone ledge", "110 × 12 at 100, a shallow drawer, key hooks under, a post rack and a phone tray; 61 left to walk (E, made to fit)",
      "#a87a48", [90, 170], ["kopt.hall.wall.drop"]]] },
  // N470: the top floor's landing and stair walls, its card fin:landing:130; the bare walls stay the plan
  130: { room: "landing", card: 130, name: "The mirror", part: "wall", plan: "now", c: [
    ["now", "None", "The wall at the top bare, as now", "#d6cdbf", [0, 0], []],
    ["white", "Long mirror, white", "On the right at the top: 65 × 150, the wall's width, its foot 40 up (IKEA NISSEDAL)", "#f2f2f0", [35, 45], ["kopt.landing.mirror.white"]],
    ["black", "Long mirror, black", "The same 65 × 150 in black (IKEA NISSEDAL)", "#1f1d1d", [35, 45], ["kopt.landing.mirror.black"]],
    ["tall", "Floor to ceiling", "78 × 196 black, 25 up to near the ceiling, past the top step (IKEA HOVET)", "#2a2a2c", [129, 129], ["kopt.landing.mirror.tall"]]] },
  131: { room: "landing", card: 130, name: "The wall ahead", part: "wall", plan: "now", c: [
    ["now", "Nothing", "Bare, as now", "#d6cdbf", [0, 0], []],
    ["pegs", "Peg rail and shelf", "Oak Shaker rail, five pegs at 160, a shelf over it: tomorrow's outfit and a bag by the mirror (E)", "#b8844f", [30, 60], ["kopt.landing.ahead.pegs"]],
    ["print", "Big print", "50 × 70 black frame at eye level (IKEA RÖDALM)", "#2f3a4a", [25, 60], ["kopt.landing.ahead.print"]],
    ["boxes", "Display boxes", "Three oak box shelves, 30 × 30 × 15, staggered, for plants, a candle, photos (E)", "#c9a06a", [45, 90], ["kopt.landing.ahead.boxes"]],
    // N951
    ["niche", "Lit oak niche", "60 × 12 × 90 oak cabinet, a glass door, two glass shelves, a warm strip: plants, photos, keepsakes (E, made to fit)",
      "#b8844f", [130, 220], ["kopt.landing.ahead.niche"]]] },
  132: { room: "landing", card: 130, name: "Up the stairs", part: "wall", plan: "now", c: [
    ["now", "Nothing", "The stair wall bare, as now", "#d6cdbf", [0, 0], []],
    ["gallery", "Gallery", "Four 30 × 40 black frames stepped with the stairs (IKEA RÖDALM)", "#26282a", [40, 100], ["kopt.landing.stairs.gallery"]],
    ["ledges", "Picture ledges", "Three 55 cm oak ledges stepped up, frames leaning, easy to swap (IKEA MOSSLANDA)", "#b8844f", [40, 90], ["kopt.landing.stairs.ledges"]]] },
  134: { room: "landing", card: 130, name: "Over the three doors", part: "door", plan: "now", c: [
    ["now", "Nothing", "The wall over the doors bare, as now", "#d6cdbf", [0, 0], []],
    ["beer", "Beer shelf", "293 × 14 floating oak, the whole wall over the doors, 35 UK beers and pale ales (Hobgoblin, Doom Bar, Punk IPA...) (E)",
      "#b8844f", [80, 160], ["kopt.landing.beer.shelf"]],
    ["boxes", "Lidded boxes", "The same shelf, 293 × 14, with seven lidded boxes 26 high: spare bedding, towels, bags (E)", "#c9a06a", [90, 170], ["kopt.landing.beer.boxes"]]] },
  133: { room: "landing", card: 130, name: "Over the stairwell", part: "wall", plan: "now", c: [
    ["now", "Nothing", "The wall by the bathroom bare, as now", "#d6cdbf", [0, 0], []],
    ["big", "Big print", "One 50 × 70 black frame, at eye level from the landing (IKEA RÖDALM)", "#3f5a48", [25, 60], ["kopt.landing.well.big"]],
    ["three", "Three prints", "Three 21 × 30 black frames in a row (IKEA RÖDALM)", "#9b8b6e", [30, 70], ["kopt.landing.well.three"]]] } }); }
/* N800: the parts of a room, in the order the menu's Designs shows them (27_house_menu.js). A group says its part; one that doesn't is
   guessed from its name, so a new group always shows */
const DPARTS = [["furniture", "Furniture and layout", "chair"], ["storage", "Cupboards and storage", "shelves"], ["wall", "On the walls", "wall_art"],
  ["window", "By the window", "window"], ["door", "Doors and over them", "door_front"], ["appliance", "Cooking and appliances", "kitchen"],
  ["soft", "Rug and plant", "potted_plant"], ["also", "Also in this room", "texture"]];
function koptPart(n) {
  const G = KOPT()[n], t = G.name.toLowerCase(); if (G.part) return G.part;
  return /window|sill/.test(t) ? "window" : /wardrobe|kallax|cupboard|storage|larder|drawers|under the/.test(t) ? "storage" : /door/.test(t) ? "door"
    : /fridge|cook|hob|oven|extractor/.test(t) ? "appliance" : /layout|bed|bar|table|seat|sofa|desk/.test(t) ? "furniture" : "wall";
}
const koptRoom = n => (KOPT()[n] || {}).room || "kitchen";   // N410: a group's room (the kitchen's have none)
const koptOf = r => Object.keys(KOPT()).filter(n => koptRoom(+n) === r);
function koptNow(n) {   // the pick, the plan's while it's held
  const r = koptRoom(n); let o = {}; try { o = finHeld ? {} : ((S.fin || {})[r]) || {}; } catch (e) { o = ((S.fin || {})[r]) || {}; }
  return koptOk(r, n, o[n]) ? o[n] : KOPT()[n].plan;
}
function koptPlan(n) {   // N900: the plan's choice for its Plan mark and The plan's: her plan's (house/plan_finishes.json), else the group's own
  const r = koptRoom(n), v = ((((R.HOUSE3 || {}).plan_finishes || {}).rooms || {})[r] || {})[n];
  return koptOk(r, n, v) ? v : KOPT()[n].plan;
}
function koptOk(r, k, v) { return !!KOPT()[k] && koptRoom(k) === r && KOPT()[k].c.some(([q]) => q === v); }
function koptPick(n) { return KOPT()[n].c.find(([q]) => q === koptNow(n)) || KOPT()[n].c[0]; }
function koptKey() { return Object.keys(KOPT()).map(n => koptNow(+n)).join(); }
function koptHidden() {   // every choice's pieces but the picked one's
  const H = new Set(); for (const n of Object.keys(KOPT())) { const p = koptPick(+n); for (const c of KOPT()[n].c) if (c !== p) c[5].forEach(id => H.add(id)); for (const id of p[5]) H.delete(id); }
  for (const n of Object.keys(KOPT())) (koptPick(+n)[6] || []).forEach(id => H.add(id));   // N810: what the picked choice takes the place of
  return H;
}
function koptOff() { const o = {}; for (const id of koptHidden()) o[id] = { from: [0, 0, 0, 0, 0, 0], to: [0, 0, 0, 0, 0, 0], removed: true }; return o; }
function koptEdits(E) { koptApply.at = koptKey(); return Object.assign(E, koptOff()); }   // the edits with the unpicked pieces taken out (over any edit of theirs)
function koptSpots() { return { door: ["kopt.bed2.door.bed", 66, -82], wall: ["kopt.bed2.wall.bed", 18, -105] }; }   // N450: where an added piece under her bed goes
function koptMoved(v) {   // an added piece (the lava lamp) standing where bedroom 2's picked bed now is: beside it instead
  if (!v || v.room !== "bed2" || !KOPT()[120]) return v; const s = koptSpots()[koptNow(120)], b = s && ((R.HOUSE3 || {}).items || {})[s[0]];
  const x = +v.x, z = +v.z, bb = b && b.b; if (!bb || !(x > bb[0] - 18 && x < bb[3] + 18 && z > bb[2] - 18 && z < bb[5] + 18)) return v;
  return Object.assign({}, v, { x: s[1], z: s[2] });
}
function catDoor() {   // N664: the cat home picked, its chalkboard door opens so it's seen (a tap can still shut it)
  if (!String(koptNow(190)).match(/^(cat|tree|dens|share)$/) || catDoor.on) return; catDoor.on = true;
  setTimeout(() => { catDoor.on = false; const P = typeof HPARTS !== "undefined" && HPARTS["door.cupboard_door"]; if (P && !doorOpen(P)) swingDoor("door.cupboard_door", true); }, 1500);
}
function koptApply() {   // a pick: the floors of the rooms whose picks changed built again (only those)
  catDoor();
  if (!houseG || !HBUILD || !R.HOUSE3 || koptApply.at === koptKey()) return;
  if (typeof storeEdits === "function") storeEdits();   // N450: the lava lamp out from under her bed first (its spot, koptMoved)
  const was = (koptApply.at || "").split(","), ns = Object.keys(KOPT()), fks = new Set();
  ns.forEach((n, i) => { if (was[i] !== koptNow(+n)) { const r = (R.HOUSE3.rooms || {})[koptRoom(+n)], fk = r && HCFK[String(r[4])]; if (fk && R.HOUSE3.floors[fk]) fks.add(fk); } });
  for (const fk of fks) HBUILD(fk, editedFloor(fk, R.HOUSE3.floors[fk])); koptApply.at = koptKey(); solidDirty(); reshadow(); dirty();
}
function koptAt(hit) {   // a tap on the bar, the boiler or a shown choice: the Designs card
  const p = hit && hit.point, its = (R.HOUSE3 || {}).items || {}; if (!p) return null; const x = -p.x / M, y = p.y / M, z = p.z / M;
  for (const [n, G] of Object.entries(KOPT())) for (const id of [...(G.tap || []), ...koptPick(+n)[5]]) { const b = (its[id] || {}).b;
    if (G.room && !id.startsWith("kopt.")) continue;   // N410: bedroom 1's own pieces keep their cards (Designs is on them)
    if (b && x > b[0] - 2 && x < b[3] + 2 && y > b[1] - 2 && y < b[4] + 2 && z > b[2] - 2 && z < b[5] + 2)
      return { room: koptRoom(+n), slot: G.card || (G.room ? 110 : 100), dg: `dg:${dgHome(+n)}:${n}` }; }
  return null;
}
function koptUps(add, r = "kitchen") {   // Changes: each pick's line and its rough price
  for (const n of koptOf(r)) { const p = koptPick(+n); if (p[0] !== KOPT()[n].plan) add(`${n}=${p[0]}`, `${KOPT()[n].name}: ${p[1].toLowerCase()}`, p[4]); }
}
const KOPT_IC = [[/litter/, "pets"], [/^(nothing|none|as (it is|now))/, "remove"], 
  [/^cat |dens/, "pets"], [/bag bays|bags/, "recycling"], [/built in/, "kitchen"], [/beer|bottle/, "sports_bar"], [/screen|projector/, "tv"], [/hook|peg|rail/, "checkroom"],
  [/drawer|pull-out|box|basket/, "inventory_2"], [/shel|ledge/, "shelves"], [/cupboard|cabinet|wardrobe|door/, "door_sliding"], [/light|lamp/, "light"],
  [/table|desk|bar\b/, "table_restaurant"], [/bed|sofa/, "bed"], [/fridge|oven|cooker|hob|hood|sink/, "kitchen"]];
cardOn("[data-kopt]", id => id.startsWith("dg:"), d => {   // through the cards' router
  const [n, k] = d.kopt.split("."), r = koptRoom(+n);
  if (n === "151") {   // the bathroom's mirror: this group's or slot 97's (22_bath.js), one at a time
    finWrite(r, k.startsWith("m-") ? { 97: k.slice(2), 151: null } : { 97: null, 151: k }); toast("The mirror: changed"); return; }
  if (!koptOk(r, +n, k)) return; finWrite(r, { [n]: k }); toast(`${KOPT()[n].name}: ${koptPick(+n)[1].toLowerCase()}`);
});
const bedDesignOf = id => /^(master[.](wardrobe\d(\.fit)?|bedside\d+|chest|print)|kopt[.]bed1[.].+)$/.test(id);   // a tap on these: Designs on its card
const bed2DesignOf = id => /^(music[.](chairbed|amp|guitars|kallax)|kopt[.]bed2[.].+)$/.test(id);   // N450: bedroom 2's
const hallDesignOf = id => /^kopt[.]hall[.].+$/.test(id);   // N464: the hall's
const bathDesignOf = id => /^(bath[.](mirror|vanity)|bathroom[.]radiator|kopt[.]bath[.].+)$/.test(id) ? "fin:bathroom:150"
  : /^(wc[.](toilet|radiator|pipebox)|kopt[.]wc[.].+)$/.test(id) ? "fin:wc:160" : "";   // N510
