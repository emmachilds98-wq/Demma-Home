"""V1 (Phase 1): every size the model still guesses that the client can measure, one row each, for the app's Measure screen.

Each row: the room, what to measure (the client's words: short), where to put the tape, what's drawn now (read live from the model, so
it is never stale) and how the answer goes back (set: the number replaces survey_data's at that path; length: a span keeps its start and
takes the new length; None: an agent folds it in by hand, then moves the row's sources on). tools/pull_edits.py reads the answers.
Add a row whenever a guess (E) goes into survey_data.py; take it out once the client's number is in (its source becomes the client's)."""
import survey_data as D
import model as M


def _door(did):
    a, b = D.FIT_DOORS[did]
    return round(b - a, 1)


def _landing_gap():
    return round(D.FIT_DOORS["master_door"][0] - 6 - (D.FIT_DOORS["bed2_door"][1] + 6), 1)


def _master_front():
    z0 = next(r["z0"] for r in M.rooms("first") if r["id"] == "master")
    return round(M.FRONT - (z0 + D.MASTER["wardrobes"]["d"]), 1)


ROWS = [
    # id, room, what, where, drawn, (how, path)
    ("bath_ceiling", "bathroom", "The ceiling over the toilet", "up from the floor", lambda: D.BATH["beam_y"], ("set", ("BATH", "beam_y"))),
    ("bath_vent_shift", "bathroom", "The ceiling box: how far forward", "toward the door from the dormer's front edge (also bedroom 2's)", lambda: D.VENT["shift"], ("set", ("VENT", "shift"))),
    ("bath_vent_drop", "bathroom", "The ceiling box: how far it hangs down", "below the ceiling over the toilet (also bedroom 2's)", lambda: D.VENT["drop"], ("set", ("VENT", "drop"))),
    ("bath_vent_w", "bathroom", "The ceiling box: its width", "across, front to back (also bedroom 2's)", lambda: D.VENT["w"], ("set", ("VENT", "w"))),
    ("bath_slope", "bathroom", "Where the slope starts over the tiled box", "up from the floor", lambda: D.BATH["slope_y0"], ("set", ("BATH", "slope_y0"))),
    ("bath_vanity", "bathroom", "The vanity's width", "along its front", lambda: round(D.BATH["vanity"]["z"][1] - D.BATH["vanity"]["z"][0], 1), ("length", ("BATH", "vanity", "z"))),
    ("bath_cord", "bathroom", "The light's pull cord", "ceiling to the bob", lambda: D.PULL_CORDS[0]["drop"], ("set", ("PULL_CORDS", 0, "drop"))),
    ("wc_cord", "wc", "The WC light's pull cord", "ceiling to the bob", lambda: D.PULL_CORDS[1]["drop"], ("set", ("PULL_CORDS", 1, "drop"))),
    ("bath_mirror", "bathroom", "The mirror's width", "outside the frame", lambda: round(D.BATH["mirror"]["z"][1] - D.BATH["mirror"]["z"][0], 1), ("length", ("BATH", "mirror", "z"))),
    ("bath_door_x", "landing", "The bathroom door's frame from the bath's wall", "inside the bathroom, wall to frame", lambda: round(D.FIT_DOORS["bath_door"][0] - next(r["x0"] for r in M.rooms("first") if r["id"] == "bathroom"), 1), None),   # the photo puts the bath to the right of the doorway, the 3D across it
    ("bath_bath", "bathroom", "The bath's length", "along its rim", lambda: D.BATH["bath"]["l"], ("set", ("BATH", "bath", "l"))),
    ("bath_door", "landing", "The bathroom door's width", "inside the frame", lambda: _door("bath_door"), ("length", ("FIT_DOORS", "bath_door"))),
    ("landing_gap", "landing", "Bedroom 2's frame to the master's", "along the wall", _landing_gap, None),
    ("bed2_door", "landing", "Bedroom 2's door width", "inside the frame", lambda: _door("bed2_door"), ("length", ("FIT_DOORS", "bed2_door"))),
    ("airing_door", "landing", "The boiler cupboard door's width", "inside the frame", lambda: _door("airing_door"), ("length", ("FIT_DOORS", "airing_door"))),
    ("master_door", "landing", "The master door's width", "inside the frame", lambda: _door("master_door"), ("length", ("FIT_DOORS", "master_door"))),
    ("kitchen_radiator", "kitchen", "The radiator under the bar's width", "end to end", lambda: round(D.KITCHEN["radiator"]["z"][1] - D.KITCHEN["radiator"]["z"][0], 1), ("length", ("KITCHEN", "radiator", "z"))),
    ("hall_door_down", "hall", "The door down's width", "inside the frame", lambda: round(D.HALL["door"][1] - D.HALL["door"][0], 1), ("length", ("HALL", "door"))),
    ("lower_tread", "hall", "One lower stair tread's depth", "nose to nose", lambda: M.stair()["going"], None),   # fitted to the door down
    ("hall_bench", "hall","The bench's length", "along the wall", lambda: round(D.HALL["bench"]["z"][1] - D.HALL["bench"]["z"][0], 1), ("length", ("HALL", "bench", "z"))),
    ("wc_window", "wc", "The WC window's width", "inside the reveal", lambda: (lambda x: round(x[1] - x[0], 1))(next(o for o in D.OPENINGS if o["id"] == "wc_window")["x"]), ("length", ("OPENINGS", 2, "x"))),
    ("wc_basin", "wc", "The basin's far side from the back wall", "along the wall", lambda: round(D.WC["basin"]["z"][0] - D.INSIDE["back"], 1), None),
    ("hall_radiator", "hall", "The hall radiator's width", "end to end", lambda: round(D.HALL["radiator"]["z"][1] - D.HALL["radiator"]["z"][0], 1), ("length", ("HALL", "radiator", "z"))),
    ("master_radiator", "master", "The master's radiator's width", "end to end, or none", lambda: round(D.RADIATORS["master"]["x"][1] - D.RADIATORS["master"]["x"][0], 1), ("length", ("RADIATORS", "master", "x"))),   # N272: E, where too
    ("bed2_radiator", "bed2", "Bedroom 2's radiator's width", "end to end, or none", lambda: round(D.RADIATORS["bed2"]["x"][1] - D.RADIATORS["bed2"]["x"][0], 1), ("length", ("RADIATORS", "bed2", "x"))),   # N272: E, where too
    ("airing_radiator", "airing", "The boiler cupboard radiator's width", "end to end, or none", lambda: round(D.RADIATORS["airing"]["z"][1] - D.RADIATORS["airing"]["z"][0], 1), ("length", ("RADIATORS", "airing", "z"))),   # N272: E, where too
    ("bathroom_radiator", "bathroom", "The radiator's width", "end to end, or none", lambda: round(D.RADIATORS["bathroom"]["x"][1] - D.RADIATORS["bathroom"]["x"][0], 1), ("length", ("RADIATORS", "bathroom", "x"))),   # N272: E, where too
    ("master_bedside", "master", "A bedside's width", "across its top", lambda: round(D.MASTER["bedsides"][0][1] - D.MASTER["bedsides"][0][0], 1), None),
    ("master_front", "master", "Wardrobes' front to the front wall", "along the carpet", _master_front, None),
    ("master_alcove", "master", "The wardrobes' alcove width", "wall to wall", lambda: round(D.MASTER["alcove"][1] - D.MASTER["alcove"][0], 1), None),
    ("airing_bed2", "bed2", "How far the boiler cupboard sticks into the room", "from the wall beside it", lambda: D.AIRING["into_bed2"], ("set", ("AIRING", "into_bed2"))),
    ("bed2_oldbed_l", "bed2", "Your black leather bed's length", "headboard to the foot, outside", lambda: D.BED2_OPTS["bed"]["l"], ("set", ("BED2_OPTS", "bed", "l"))),   # N450: E, the door must open past it
    ("bed2_oldbed_w", "bed2", "Your black leather bed's width", "side to side, outside", lambda: D.BED2_OPTS["bed"]["w"], ("set", ("BED2_OPTS", "bed", "w"))),
    ("bed2_long", "bed2", "Bathroom wall to the wall behind the wardrobes", "along the carpet, the longest way", lambda: 388.0, None),   # the wall 25 into the master
    ("stairs_tread", "living", "One stair tread's depth", "nose to nose", lambda: __import__("model").Gm.STAIR_GOING, None),
    ("stairs_width", "living", "The stairs' width in the living room", "wall to the banister, not counting it", lambda: (lambda g: g.STAIR_X[1] - g.STAIR_X[0])(__import__("model").Gm), None),   # the first floor's stairwell measured 85; V2.93: the flight drawn 85 too
    ("front_door", "hall", "The front door's width", "inside the frame", lambda: (lambda x: round(x[1] - x[0], 1))(next(o for o in D.OPENINGS if o["id"] == "front_door")["x"]), ("length", ("OPENINGS", next(i for i, o in enumerate(D.OPENINGS) if o["id"] == "front_door"), "x"))),   # the sofa bed's way in
    ("living_door", "living", "The living room door's width", "inside the frame", lambda: (lambda g: g.DOOR_X[1] - g.DOOR_X[0])(__import__("model").Gm), None),   # fitted between the breast and the wider stairs
    ("meters", "hall", "The meter cupboard's width", "inside", lambda: 38.0, None),
    ("bins", "porch", "The bin cupboard's width", "inside", lambda: 39.0, None),
    ("porch_meter_across", "porch", "The meter cupboard: how far it comes out across the porch", "porch wall to garage wall, outside", lambda: D.PORCH_SET["meter_across"], ("set", ("PORCH_SET", "meter_across"))),   # N830, E: her 'slimmer, 40cm max'
    ("porch_bin_across", "porch", "The bin cupboard: how far it comes out across the porch", "porch wall to party wall, outside", lambda: D.PORCH_SET["bin_across"], ("set", ("PORCH_SET", "bin_across"))),   # N830, E: her 'at least 60cm'
    ("porch_meter_len", "porch", "The meter cupboard: front to back of the house", "outside, 72.6 at most (the hall's wall)", lambda: D.PORCH_SET["meter_len"], ("set", ("PORCH_SET", "meter_len"))),   # N830, E
    ("porch_bin_len", "porch", "The bin cupboard: front to back of the house", "outside, 72.6 at most (the hall's wall)", lambda: D.PORCH_SET["bin_len"], ("set", ("PORCH_SET", "bin_len"))),   # N830, E
    ("porch_meter_door", "porch", "The meter cupboard's door width", "inside the frame", lambda: D.PORCH_SET["meter_door"], ("set", ("PORCH_SET", "meter_door"))),   # N830, E
    ("porch_bin_door", "porch", "The bin cupboard's door width", "inside the frame", lambda: D.PORCH_SET["bin_door"], ("set", ("PORCH_SET", "bin_door"))),   # N830, E
    ("porch_door_w", "porch", "The front door's leaf width", "inside the frame, a hand narrower than the porch", lambda: D.PORCH_SET["door_w"], ("set", ("PORCH_SET", "door_w"))),   # N830, E
    ("porch_door_off", "porch", "The front door from the porch's middle", "+ towards the bin cupboard, - towards the meters", lambda: D.PORCH_SET["door_off"], ("set", ("PORCH_SET", "door_off"))),   # N830, E: centred
    ("living_socket", "living", "The side-wall socket, from the corner", "along the wall", lambda: None, None),
    ("garage_ldesk", "garage", "The L desk's long run", "along the wall", lambda: D.GARAGE["desk"]["len"], ("set", ("GARAGE", "desk", "len"))),
    ("garage_ldesk_d", "garage", "The L desk's depth", "front to back", lambda: D.GARAGE["desk"]["d"], ("set", ("GARAGE", "desk", "d"))),
    ("garage_box", "garage", "The chipboard box's depth", "out from the back wall", lambda: D.GARAGE_BOX["d"], ("set", ("GARAGE_BOX", "d"))),
    ("garden_path", "garden", "The path's width", "across the concrete", lambda: D.BACK_GARDEN["path"], ("set", ("BACK_GARDEN", "path"))),
    ("garden_border", "garden", "The bed by the path, fence to path", "across the bed", lambda: D.BACK_GARDEN["border"], ("set", ("BACK_GARDEN", "border"))),
    ("garden_depth", "garden", "The garden's length to the far fence", "from the back wall", lambda: D.BACK_GARDEN["length"], ("set", ("BACK_GARDEN", "length"))),   # survey_data.GARDEN_DEPTH
    ("garden_store_x", "garden", "The storage box's start, from the east fence side", "along the back wall (it runs to the west fence)", lambda: D.BACK_GARDEN["store_x0"], ("set", ("BACK_GARDEN", "store_x0"))),
    ("garden_store_d", "garden", "The storage box's depth", "out from the back wall", lambda: D.BACK_GARDEN["store_d"], ("set", ("BACK_GARDEN", "store_d"))),
    ("garden_store_h", "garden", "The storage box's height", "floor to lid", lambda: D.BACK_GARDEN["store_h"], ("set", ("BACK_GARDEN", "store_h"))),
    ("garden_lawn", "garden", "The lawn's length to the trees", "from the back wall", lambda: D.BACK_GARDEN["lawn_end"], ("set", ("BACK_GARDEN", "lawn_end"))),
    ("secret_pier", "secret", "The brick pier's length", "out from the back wall", lambda: D.SECRET["pier"]["d"], ("set", ("SECRET", "pier", "d"))),
]


def rows():
    out = []
    for rid, room, what, where, drawn, how in ROWS:
        v = drawn()
        out.append(dict(id=rid, room=room, what=what, where=where, drawn=None if v is None else round(float(v), 1),
                        how=how[0] if how else "agent", path=list(how[1]) if how else None))
    return out


if __name__ == "__main__":
    for r in rows():
        print(f"{r['room']:9} {r['what']:48} drawn {r['drawn']}  ({r['how']})")
