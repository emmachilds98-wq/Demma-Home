"""v14: exports the scene for the 3D room on the plan page (build_viewer.py).

The 3D room is built from the same drawing code as the HD renders: render.py records every box, polygon and face frame it
draws, in room coordinates, and this groups them by what they are and what state they're in (drawers in or out, the table
folded, down for four or out for six). The room's shell, the TV's picture, the lights and the floor lamp are built in the
browser from the numbers in "room" below. Site B (the table under the shelf by the stairs) is the same dining wall turned
90° onto the west wall.

python3 export3d.py   -> scene3d.json here
"""
import json, pathlib, re
import geometry as G
import render as R

HERE = pathlib.Path(__file__).parent
SKIP_FILL = {"#2b3530"}                     # the dark plug render.py draws over the stairwell's ceiling opening
URL_FILL = {"url(#glass)": "glass", "url(#art1)": "art", "url(#bayBack)": "#2a2219", "url(#bayLight)": "#e0c393",
            "url(#bayLightW)": "#e4e0d6", "url(#pot)": "#c46c45", "url(#screen)": "screen",
            "url(#brick)": "brick", "url(#leftwall)": "#2c5643", "url(#rightwall)": "#2c5643", "url(#backwall)": "#2c5643"}



def _house_draft():   # the whole house, drafted from the client's corrected plans (house/house.py)
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "house"))
    import house
    return house.draft(G.WINDOW_Z)

# a living-room photo scaled to its drawn texture's average (02_textures.js), so each part keeps its colour and only the
# grain, the weave and the pile are real. The oak's and the hessian's are their drawn textures' averages, measured; the carpets' are their fills
TINT = {"lr_oak": (213.6, 202.1, 188.5), "lr_hessian": (200.5, 189.1, 166.6), "carpet_grey": G.CARPET_COL, "carpet": "#cdbfa8"}


def _tinted(f, want):
    import base64, io
    from PIL import Image, ImageColor, ImageStat
    im = Image.open(f).convert("RGB")
    want = ImageColor.getrgb(want) if isinstance(want, str) else want
    out = Image.merge("RGB", [b.point(lambda v, k=w / h: min(255, round(v * k))) for b, w, h in zip(im.split(), want, ImageStat.Stat(im).mean)])
    buf = io.BytesIO(); out.save(buf, "JPEG", quality=78, optimize=True)   # its source's own (76-78): 85 over a 76 made the oak 680 KB for nothing (was 85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def _garden_depth():
    """The back garden's depth, from the one value (house/survey_data.GARDEN_DEPTH); geometry's 2500 only if the house can't be read."""
    import sys
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "house")); import survey_data
        return float(survey_data.BACK_GARDEN["length"])   # GARDEN_DEPTH, or the client's Measure value over it
    except Exception:
        return G.GARDEN["length"]


def _house3():   # the whole house built (house/model.py: walls, openings, floors, stairs, the roof), sizes deduced until measured
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "house"))
    import model
    e = model.export()
    import base64, json as _j                               # the CC0 photo-textures (house/textures, made by build_textures.py), inline
    td = pathlib.Path(model.__file__).resolve().parent / "textures"
    meta = _j.loads((td / "textures.json").read_text()) if (td / "textures.json").exists() else {}
    b64 = lambda f: "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode() if f.exists() else None
    pic = lambda k, f: td / f"{k}_{f}.jpg" if (td / f"{k}_{f}.jpg").exists() or "like" not in meta[k] else td / f"{meta[k]['like']}_{f}.jpg"   # a shared one
    e["photo_tex"] = {k: dict(map=b64(pic(k, "map")), nor=b64(pic(k, "nor")), size=m["size"]) for k, m in meta.items()}
    for k, t in e["photo_tex"].items():                     # a roughness map where the shine varies (build_textures.ROUGH)
        if pic(k, "rough").exists(): t["rough"] = b64(pic(k, "rough"))
    for k, want in TINT.items():                            # the living room's colour match, made here once (it was every pixel on the page's thread)
        if k in e["photo_tex"] and pic(k, "map").exists():
            e["photo_tex"][k]["map" if k.startswith("lr_") else "tmap"] = _tinted(pic(k, "map"), want)   # lr_: the living room's own
    seen = {}                                               # a picture two keys share (the carpets' pile) goes once; the other says "@key.map"
    for k, t in e["photo_tex"].items():
        for f in ("map", "tmap", "nor", "rough"):
            if not t.get(f): continue
            if t[f] in seen: t[f] = "@" + seen[t[f]]
            else: seen[t[f]] = f"{k}.{f}"
    from PIL import Image                                   # what the 3D shows until the photos arrive: each one's size and mean colour
    avg = lambda f: "#%02x%02x%02x" % Image.open(f).convert("RGB").resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))
    e["photo_meta"] = {k: dict(size=m["size"], map=pic(k, "map").exists(), nor=pic(k, "nor").exists(), tmap=bool(e["photo_tex"][k].get("tmap")),
                               avg=avg(pic(k, "map")) if pic(k, "map").exists() else None,
                               rough=round(Image.open(pic(k, "rough")).convert("L").resize((1, 1), Image.Resampling.BOX).getpixel((0, 0)) / 255, 3)
                               if pic(k, "rough").exists() else 0) for k, m in meta.items()}
    # each room's outline and floor level (the viewer's From above and On its own views cut the house to it)
    e["rooms"] = {rid: [r["x0"], r["x1"], r["z0"], r["z1"], model.FLOOR_Y[r["floor"]]] for rid, r in model.room_sizes().items()}
    e["ceil"] = model.CEIL
    # each room's pieces by floor, for the palette's plan of the rooms (house/surfaces.py: the stairwell is the landing's)
    import surfaces as _surf
    e["finish_rooms"] = sorted({rid for f in model.FLOOR_Y for rid, *_ in _surf.MAP_PIECES[f]})
    e["finish_pieces"] = {f: [[e["finish_rooms"].index(rid), x0, x1, z0, z1] for rid, x0, x1, z0, z1 in _surf.MAP_PIECES[f]] for f in model.FLOOR_Y}
    e["finish_open"] = {f: list(range(len(_surf.PIECES[f]), len(_surf.MAP_PIECES[f]))) for f in model.FLOOR_Y}   # the stairwell's piece: a ceiling and walls go on it, never a floor
    def _floor_top(f, x0, x1, z0, z1):   # the top of the floor a piece stands on (the garage's at the street's level), for a new floor laid on it
        cx, cz, best = (x0 + x1) / 2, (z0 + z1) / 2, None
        for G in e["floors"].values():
            for m, L in G["boxes"].items():
                if m not in _surf.FLOORS: continue
                for b in L:
                    if b[0] <= cx <= b[3] and b[2] <= cz <= b[5] and abs(b[4] - model.FLOOR_Y[f]) <= 20: best = b[4] if best is None else max(best, b[4])
        return round(best if best is not None else model.FLOOR_Y[f], 1)
    # each room's surfaces' areas (m²), for what a choice takes: {room: {walls: {side: [m², finish]}, ceiling: m², floor: m²}}
    _br = _surf.by_room()
    e["finish_areas"] = {rid: dict(walls={w["side"]: [w["area"], w["finish"]] for w in s["walls"]}, ceiling=(s["ceiling"] or {}).get("area"), floor=(s["floor"] or {}).get("area"), fk=(s["floor"] or {}).get("finish"),   # N209: fk, the floor laid now
                              slope=(s["slope"] or {}).get("area")) for rid, s in _br.items() if rid != "living"}   # N214: its slopes
    e["finish_walls"] = {rid: s["faces"] for rid, s in _br.items() if s["faces"]}   # N214: each room's walls as built: [side, line from, to, along from, to, m²]
    _lw, _lc, _lf, _ln = _surf._living()   # N5 (REAL_PLAN R7): the living room's walls by name, for what its colours take
    e["finish_areas"]["living"] = dict(walls={k: [round(a / 1e4, 2), "living"] for k, a in _ln.items()}, ceiling=round(_lc / 1e4, 2), floor=round(_lf / 1e4, 2))
    _cf = pathlib.Path(model.__file__).resolve().parent / "client_finishes.json"   # the client's scheme, kept by pull_edits.py
    e["client_finishes"] = _j.loads(_cf.read_text()).get("rooms", {}) if _cf.exists() else {}
    _pf = _cf.parent / "plan_finishes.json"                                         # N199: the plan's scheme, under the client's own
    _be = _cf.parent / "base_edits.json"                                           # 27 Dec: her Measure rows, seeded once on a device (08_house_edits.js seedBase)
    _bj = _j.loads(_be.read_text()) if _be.exists() else {}
    e["base_edits"], e["base_dropped"] = _bj.get("rows", {}), _bj.get("dropped", {})   # N770: rows the base no longer has, taken off a device once
    e["plan_finishes"] = {k: v for k, v in _j.loads(_pf.read_text()).items() if k in ("v", "rooms", "old")} if _pf.exists() else {}
    e["finish_floor_y"] = {f: [_floor_top(f, x0, x1, z0, z1) for rid, x0, x1, z0, z1 in _surf.MAP_PIECES[f]] for f in model.FLOOR_Y}
    # N5c (REAL_PLAN R7): the house's windows from inside, for curtains a room can try: [floor, side, x0, x1, sill, head] (cm, the floor's own)
    e["windows_in"] = [[op["floor"], op["side"], *op["x"], op["sill"], op["head"]] for op in model.D.OPENINGS if op["kind"] == "window" and not op.get("skip")]
    import storage_ideas                                         # N212: the storage ideas, options to look at (built in the 3D only once shown)
    e["storage"] = storage_ideas.for_3d()
    import fit as fitsrc                                         # N242: each idea's real buys from the shops (house/data/N242_options.json)
    for i in e["storage"]:
        i["o"] = [opt_row(q) for q in fitsrc.opt_pieces() if i["id"] in q["spots"]]
    e["plants"] = getattr(model.D, "PLANTS", [])                # the gardens' plants (survey_data.PLANTS: where, how big, the source)
    e["beyond"] = getattr(model.D, "BEYOND", None)               # past the far fence (survey_data.BEYOND): the low building, the hill
    e["garden"] = getattr(model.D, "BACK_GARDEN", None)          # the back garden's lawn, path, borders and fences
    e["things"] = getattr(model.D, "GARDEN_THINGS", [])          # the table and chairs, next door's trampoline and sheds
    st = e["floors"].get("street", {}).get("boxes", {})          # next door's back lawns and fences, for the living room's window
    lawn = model.D.LEVELS["lawn"]
    e["next_gardens"] = {k: [b for b in st.get(k, []) if b[1] <= lawn + 1 and b[4] <= lawn + 200] for k in ("lawn", "fence")}
    import export_house as XH                                    # the pieces a tap can resize, as the house file has them
    rbox = {r["id"]: r["box"] for r in XH.rooms()}
    e["items"] = {}
    for it in XH.items(e):
        if it["kind"] not in XH.EDITABLE or it["room"] == "living":
            continue
        k = 2 if it["axis"] == "z" else 0
        a0 = it["opening"]["a"] if it.get("opening") else it["box"][k]
        s = it["size"]
        e["items"][it["id"]] = dict(n=it["name"], k=it["kind"], r=it["room"], ax=it["axis"], b=it["box"], s=[s["w"], s["h"], s["up"]], g=it["measure"],
                                    al=round(a0 - rbox[it["room"]][k], 1) if it["room"] in rbox else round(a0, 1),
                                    op=dict((q, it["opening"][q]) for q in ("axis", "line", "a", "b", "y0", "y1", "swing") if q in it["opening"]) if it.get("opening") else None,
                                    **({"on": it["on"]} if it.get("on") else {}))
    e["fit"] = _fit(e)
    e.update(front=model.RO["s"], back=model.RO["n"], garage=[0.0, next(r["x1"] for r in model.rooms("ground") if r["id"] == "garage")], hall=[model.D.WALL_HALL, model.RO["w"]], drive=model.D.LEVELS["drive"], lawn=model.D.LEVELS["lawn"])
    # N280: the back garden as a place for Ideas (E: the lawn behind the house, clear of the back wall's path and the cordyline by the west fence)
    e["yard"] = {"garden": [model.RO["e"] + 20, model.RO["w"] - 90, model.RO["n"] - 700, model.RO["n"] - 100, model.D.LEVELS["lawn"]]}   # the ground beyond, at the street's and the garden's levels
    return e

def _fit(e):
    """N217: what a swapped piece is checked against in the page (16_cards' swap card): each room's notches (its outline's box less its
    rectangles), the knee walls (the eaves' profiles), the space kept clear (storage_ideas.reserves) and the roof's slopes (model.headroom)."""
    import model, storage_ideas
    notch = {}
    for rid in model.room_sizes():
        rs = [p for f in model.FLOOR_Y for p in model.rooms(f) if p["room"] == rid]
        xs, zs = sorted({v for p in rs for v in (p["x0"], p["x1"])}), sorted({v for p in rs for v in (p["z0"], p["z1"])})
        cells = [[x0, x1, z0, z1] for x0, x1 in zip(xs, xs[1:]) for z0, z1 in zip(zs, zs[1:])
                 if not any(p["x0"] <= x0 and x1 <= p["x1"] and p["z0"] <= z0 and z1 <= p["z1"] for p in rs)]
        if cells:
            notch[rid] = cells
    eaves = [[P["a"], min(q[1] for q in P["pts"]), min(q[0] for q in P["pts"]), P["b"], max(q[1] for q in P["pts"]), max(q[0] for q in P["pts"])]
             for F in e["floors"].values() for P in F.get("prisms", []) if P.get("m") == "eaves" and P["axis"] == "x"]
    return dict(notch=notch, eaves=eaves, keep=[list(q) for q in storage_ideas.reserves()],
                roof=[model.FLOOR_Y["first"] + model.CEIL, model.RO["n"], model.ROOF_B, model.KB, model.RO["s"], model.ROOF_E, model.K, *model.DM["x"], model.DORMER_BACK])


def _fill(f):
    if f.startswith("url("):
        return URL_FILL.get(f)
    return f.lower()


def _flags(extra):
    fl = "g" if "grain" in extra else ""
    m = re.search(r'(?<![-\w])opacity="([\d.]+)"', extra)
    if m and float(m.group(1)) < 0.99:
        fl += f"o{float(m.group(1)):g}"
    return fl


def _keep_poly(fill, extra):
    """Glows, soft shadows and light pools are the 2D renders' stand-ins for light: the 3D room has real light."""
    if fill is None or fill in SKIP_FILL:
        return False
    if "url(#soft" in extra or "fill-opacity" in extra:
        return False
    return True


def encode(recs, keep_polys=True):
    out = []
    for r in recs:
        if r[0] == "poly":
            _, pts, fill, extra = r
            f = _fill(fill)
            if not keep_polys or not _keep_poly(f, extra) or len(pts) < 3:
                continue
            out.append(["p", [c for q in pts for c in q], f, _flags(extra)])
        elif r[0] == "frame":
            _, x1, x2, top, z, holes, fill = r
            out.append(["f", x1, x2, top, z, holes, _fill(fill)])
        else:
            x, y, z, w, h, d, front, top, side, extra = r
            f = _fill(front)
            if f is None or "fill-opacity" in extra or "url(#soft" in extra:
                continue
            t, s = _fill(top or front), _fill(side or front)
            out.append(["b", x, y, z, w, h, d, f, t if t != f else 0, s if s != f else 0, _flags(extra)])
    return out


def rec(fn, *a, **kw):
    R.REC = []
    try:
        fn(*a, **kw)
        return R.REC
    finally:
        R.REC = None


def state(dining="folded", game=0.0, rec_up=0.0, rec_lo=0.0, plinth=0.0, slim=0.0):
    R.VIEW, R.STYLE, R.DINING = "front", "joinery", dining
    R.GAME_OPEN, R.REC_OPEN_UP, R.REC_OPEN, R.PLINTH_OPEN, R.SLIM_OPEN = game, rec_up, rec_lo, plinth, slim
    R.SITE_NOW = "breast"            # the dining wall is recorded on the breast; site B turns it onto the stairs wall
    R.SOFA_GHOST = False




def strip(items, drop):
    ds = {json.dumps(d) for d in drop}
    return [i for i in items if json.dumps(i) not in ds]


def scene():
    state()
    fixed = []
    sk = ("#346650", "#3d7259", "#2b5643", "#2d5a46", "#3b6e56")
    R.STAIRS_3D = True                                                                       # the flight itself is built solid in 3D
    stairs = [i for i in encode(rec(R.west_end, sk)) if i[0] == "b" or i[2] != "#2c5643"]   # the stairs; the shell is built in 3D
    R.STAIRS_3D = False
    for i in stairs:                                                                          # flagged "s", so Look's oak finish leaves them be
        i[-1] = (i[-1] or "") + "s"
    fixed += stairs
    for fn in (R.high_shelf, R.tv, R.uprights, R.rz_shelf, R.worktop_items, R.wrap, R.wall_socket):   # the sockets
        fixed += encode(rec(fn))
    groups = {"fixed": fixed, "sofa": encode(rec(R.sofa_solid))}   # the sofa is its own group, so edit mode can move it
    groups["unit_in"] = encode(rec(R.unit))
    state(game=30, rec_up=30, plinth=25, slim=30)
    groups["unit_out"] = encode(rec(R.unit))
    state()
    frames = encode(rec(R.breast_frames))
    groups["frames"] = frames
    groups["now_ledge"] = encode(rec(R.now_playing))   # with the table by the stairs, the breast's "now playing" ledge (v18: its own group)

    def bar(cx, cz, heads):
        return {"x": cx, "z": cz, "axis": G.BAR_AXIS, "heads": [{"dx": dx, "col": col, "stem": stem, "tgt": list(tgt)} for dx, col, stem, tgt in heads]}
    room_spec = {
        "W": G.ROOM_W, "CEIL": G.CEIL, "ALC_W": G.ALC_W, "ALC_D": G.ALC_D, "BREAST_X": G.BREAST_X, "RECESS_Z": G.BREAST_D_WEST,
        "DOOR_X": G.DOOR_X, "DOOR_H": 198.0, "STAIR_X": G.STAIR_X, "STAIR_FRONT": G.ALC_D - G.STAIR_D, "STAIR_RISE": G.STAIR_RISE, "STAIR_GOING": G.STAIR_GOING, "STAIR_N": G.STAIR_N, "BANISTER": G.BANISTER, "SUN": G.SUN, "GARDEN": dict(G.GARDEN, length=_garden_depth()), "HOUSE": _house_draft(), "HOUSE3": _house3(), "LANDING_D": G.LANDING_D, "STAIR_STRING": G.STAIR_STRING,
        "WELL_X0": G.DOOR_X[1] + 1.5, "WINDOW_Z": G.WINDOW_Z, "WINDOW_X": G.WINDOW_X, "WINDOW_Y": G.WINDOW_Y, "PC_CASE": G.PC_CASE, "PC_Z": G.PC_Z, "PC_SHELF_TOP": G.PC_SHELF_TOP, "WINDOW_REVEAL": G.WINDOW_REVEAL, "WINDOW_DESIGN": G.WINDOW_DESIGN, "GARDEN_VIEW": G.GARDEN_VIEW, "SILL": G.SILL,
        "RADIATOR_X": G.RADIATOR_X, "RADIATOR_Y": G.RADIATOR_Y, "SKIRT_H": G.SKIRT_H,
        "TV_X": G.TV_X, "UP_L": G.UP_L, "UP_R": G.UP_R, "TV_Y": (G.TV_BOTTOM, G.TV_TOP), "TV_Z": G.TV_PANEL_Z[0],
        "SHELF_B": G.SHELF_B, "FRAMES_Y": G.FRAMES_Y, "TABLE_A": {"x": G.TABLE_X, "z": G.TABLE_Z, "cx": G.TABLE_CX},
        "TABLE_B": {"x": G.TABLE_B_X, "z": G.TABLE_B_Z, "cz": G.TABLE_B_CZ}, "SIX": {"x": G.SIX_X, "z": G.FREE_Z}, "OPEN_Z": G.OPEN_Z, "TABLE_B_OPEN_X": G.TABLE_B_OPEN_X,
        "IDEAS": __import__("ideas").SPOTS, "PLANT_STAND": G.PLANT_STAND, "RECORD_SHELF": G.RECORD_SHELF, "PLANT_LAYOUTS": G.PLANT_LAYOUTS, "PLANT_LAYOUT": G.PLANT_LAYOUT, "LAMP_DEFAULT": G.LAMP_DEFAULT, "LP": G.LP, "CHAIR_STORE": G.CHAIR_STORE, "WALL_SEAT": G.WALL_SEAT, "SOFA_POUF": G.SOFA_POUF, "CHAIR_FOLDED": G.CHAIR_FOLDED, "HOOK": G.HOOK, "SOFA": {"x": G.SOFA_X, "back": G.SOFA_BACK_Z, "front": G.SOFA_FRONT_Z, "end": G.CHAISE_END_Z, "chaise_x": G.CHAISE_X},
        "COFFEE": G.COFFEE, "LAMP": G.FLOOR_LAMP,
        "LAMP_SPOTS": {k: {"label": v[0], "x": v[1][0], "z": v[1][1]} for k, v in G.FLOOR_LAMP_SPOTS.items()},
        "SITES": G.DINING_SITES, "PAINT_OLD": R.PAINT_OLD, "PAINT_BASE": "#2d5a46",
        "PAINTS": {k: {"hex": v[0], "name": v[1]} for k, v in R.PAINTS.items()},
        "BAR1": bar(G.PEND_X, G.PEND_Z, R.SPOT_HEADS), "BAR2": bar(G.BAR2_X, G.BAR2_Z, R.spot_heads2()),
        "LED_Y": G.CEIL - 0.6, "RZ": G.RZ, "HIGH_UNDER": G.HIGH_UNDER, "WORKTOP": G.WORKTOP,
        # the side run's front edge (for its LED strip), the soft furnishings and the stairs wall's things
        "SIDE_RUN": {"under": G.LEDGE_TOP - G.SIDE_RUN_T,
                     "edge": [[round(G.side_run_depth(z), 2), z] for z in range(int(G.SIDE_RUN_Z[0]), int(G.SIDE_RUN_Z[1]) - 1, -4)]},
        "SOFA_CORD": G.SOFA_CORD, "CARPET": G.CARPET_COL, "RUG": {**G.RUG, "cols": G.RUG_COLS}, "CURTAIN": G.CURTAIN,
        "LIGHTBOX": G.LIGHTBOX, "LASER": G.LASER, "PIPE_BOX": G.PIPE_BOX, "PLANT_B": G.PLANT_B, "HAT_PEG": G.HAT_PEG, "HATS": G.HATS,
        "LAMP_BODY": G.LAMP_BODY, "LAMP_RGB": G.LAMP_HEADS_RGB,
    }
    room_spec["OPTC"] = G.OPTC                 # option C, the dining cabinet (v27: the plan) (built in the browser)
    room_spec["CAB"] = G.CAB                   # the compact dining cabinet, the plan (OPTC: the sliding one, the alternative)
    room_spec["CAB80"] = G.CAB80   # the more compact version, an 80-wide table
    room_spec["CHAIR_PADDED"] = G.CHAIR_PADDED   # the grey padded chairs, drawn at the table
    room_spec["BESIDE"] = G.BESIDE             # what could stand beside it
    from build_doc import LABEL
    room_spec["VERSION"] = LABEL             # the plan's version, for the name of a picture saved from the 3D room
    room_spec.update(REAR_SPK=G.REAR_SPK, REAR_STAND=G.REAR_STAND, REAR_SPOTS=G.REAR_SPOTS)   # your rear speakers on their stands
    room_spec["CHAIR"] = G.CHAIR; room_spec["SOFA_POUF"] = G.SOFA_POUF
    room_spec["OTTOMAN"] = G.OTTOMAN; room_spec["DRINKS"] = G.DRINKS   # the storage ottoman; the drinks cabinet under the case
    import fit as _fit
    room_spec["SHOP"] = [shop_row(q) for q in _fit.shop_pieces()]   # N219: the real pieces to swap or add (08_house_catalogue.js hcShop)
    room_spec["SOFABED_IN"] = _fit.sofabed_fit_line()   # will it go in (the doors' Measure rows)
    room_spec["SOFABED"] = G.SOFABED; room_spec["LAMP_READ"] = G.LAMP_READ   # the lamp's reading spot           # the green corner sofa bed, to swap in for the sofa and ottoman
    room_spec["SOFABED2"] = G.SOFABED2   # N440: the grey corner sofa bed, a third sofa to try
    # a third bar, the ottoman's games and cards, the blankets' basket, more storage, the plant shelf
    for k in ("BAR_SIDE", "OTTO_GAMES", "GAME_BOX", "CARD_DECK", "THROW_FOLDED", "BLANKET_BASKET", "LIFT_COFFEE", "KUGGIS", "DOOR_SHELF", "SHELF_BOXES", "ARCHITRAVE",
              "THROW_LONG", "BLANKET_COTSWOLD", "RECORD_TABLE", "KALLAX", "CEIL_DESIGNS"):   # the better basket, the record table, the ceiling designs
        room_spec[k] = getattr(G, k)
    # the built-in bar beside the cabinet, its glass rail, the shoe cabinets, the window corner's three, the alcove shelves, the
    # wall cabinets, the step drawers, the over-door rail
    for k in ("BAR_BUILT", "BAR_RAIL", "BAR_GLASS_H", "TRONES", "CORNER", "WINDOW_SEAT", "HALL_BENCH", "WARDROBE", "ALCOVE_SHELVES", "EKET", "WALL_CABS",
              "STAIR_DRAWERS", "OVERDOOR", "STAIR_CURTAIN", "FIRM", "ENHET", "PLANT_THROUGH_GAP", "RAD_SHELF", "SEAT_DRAWERS"):   # N241: the radiator shelf, the seat's drawers   # FIRM, the client's plan
        room_spec[k] = getattr(G, k)
    return {"room": room_spec, "groups": groups}


# N219: a shop's piece for the page: [key, kind, look, name, shop, w, d, h, £, page, its material, its legs' or frame's, a count (drawers or doors)]
SHOP_KIND = {"deskchair": "chair", "records": "shelves", "display": "shelves", "dining": "table", "coffee": "table", "tv": "unit", "sideboard": "unit",
             "side": "table", "console": "table"}   # N230: shoes and stools their own; N243: side and console tables
SHOP_MAT = [(r"jute|rattan|cane|bamboo", "rattan"), (r"white stain", "door_white"), (r"green|sage|olive|yellow", "cloth3"), (r"blue", "cloth0"), (r"grey", "cloth5"),
            (r"black-brown", "black"), (r"walnut", "pine_dark"), (r"mink|beige|latte|natural fabric", "cloth1"), (r"cherry|whisky|\btan\b|golden|honey|brown|leather", "door_wood"),
            (r"orange|rosehip|\bred\b", "cloth2"), (r"off-white|cream|linen|white fabric|wool|cotton", "cloth4"), (r"brass", "brass"), (r"white", "door_white"),
            (r"pine", "pine"), (r"ash|rubberwood|natural fabric|light", "birch"), (r"black", "black"), (r"chrome", "chrome"), (r"metal", "steel"), (r"oak|natural", "oak")]
WOODS = {"oak", "pine", "birch", "pine_dark", "door_wood", "rattan"}
# N232: a painted or metal piece in a plain paint of its colour, not a cloth's weave (the house's own: no new material)
PAINTED = {"cloth0": "pnt_navy", "cloth1": "pnt_beige", "cloth2": "pnt_red", "cloth3": "pnt_green", "cloth4": "pnt_beige", "cloth5": "pnt_grey", "cloth6": "pnt_tan"}   # N276: painted timber's grain, not flat card
SOFT_WORDS = r"fabric|velvet|upholster|chenille|wool|cotton|mesh|leather|cushion|vissle|gunnared|talliden|kelinge|kilanda"
# N232: its form within its kind, from the listing's own words (its name, finish and note); the first that matches, else the kind's own
FORMS = {"bed": [(r"metal", "metal"), (r"upholster|vissle", "uph"), (r"rattan|cane", "rattan"), (r"\bhigh\b", "panel"), (r"mid century|scandi", "legged")],
         "chest": [(r"rattan|cane|bamboo", "rattan"), (r"groove", "groove"), (r"mid century|scandi", "legged")],
         "seat": [(r"sofa|seater", "sofa"), (r"rattan|cane", "rattan"), (r"wing", "wing"), (r"\blow\b", "low"), (r"^(oak|walnut|ash|birch)", "frame")],
         "table": [(r"rattan|cane", "rattan"), (r"\blegs\b", "legs"), (r"round", "round")],
         "unit": [(r"rattan|cane", "rattan"), (r"floating", "floating"), (r"sliding", "sliding"), (r"mid century|scandi", "legged")],
         "shoes": [(r"rattan|cane", "rattan"), (r"bench", "bench"), (r"compartment", "flip"), (r"mid century|scandi", "legged")],
         "desk": [(r"hairpin", "hairpin"), (r"height adjustable", "metal")], "lamp": [(r"tripod", "tripod"), (r"arm reach", "arc")],
         "wardrobe": [(r"drawer", "drawers")]}
FORMS["bedside"] = FORMS["chest"]


GARDEN = {"gtable": "dining", "gchair": "dchair", "gsofa": "seat"}   # N280: garden pieces drawn as their indoor kind, kept apart


def shop_row(q):
    if q["kind"] in GARDEN:
        r = shop_row(dict(q, kind=GARDEN[q["kind"]]))
        r[1] = q["kind"]
        return r
    """its finish's first part its own material, a second part (after "/", "with", "&") its legs', frame's or cushion's; a seat shows its cloth"""
    import fit as _fit
    n, k = q["name"], SHOP_KIND.get(q["kind"], q["kind"])
    f = re.sub(r"\(also [^)]*\)", "", q["finish"].lower()).replace("(", " ").replace(")", " ")
    mat = lambda s: next((v for pat, v in SHOP_MAT if re.search(pat, s)), None)
    parts = [s for s in re.split(r"/|\bwith\b|&|,", f) if s.strip()]
    m = mat(parts[0]) or mat(f) or "oak"
    m2 = (mat(parts[1]) if len(parts) > 1 else None) or ("black" if re.search(r"black|hairpin|metal", f) and m != "black" else "oak" if m.startswith("cloth") else m)
    if k == "seat" and m2.startswith("cloth") and m in WOODS:   # the cushion in front, the frame its legs
        m, m2 = m2, m
    if k == "rug":   # a rug in cloth, not paint or wood
        m = {"door_white": "cloth4", "black": "cloth5", "oak": "rattan", "birch": "rattan"}.get(m, m)
    if k == "table" and "glass" in f:   # a glass top, its legs or frame in the other part's material
        other = [x for x in parts if "glass" not in x]
        m, m2 = "glass", (mat(other[0]) if other else None) or m2
    nf = n + " " + f
    words = " ".join([n, f, q.get("note") or ""]).lower()
    if k in ("chair", "seat", "stool", "dchair") and m in ("door_wood", "black") and re.search(r"leather|\btan\b|whisky", words):   # N232: leather, not timber or paint
        m = "shoe_tan" if m == "door_wood" else "leather"
    if k in ("chair", "seat") and m == "door_wood":
        m = "shoe_tan"
    soft = k in ("seat", "chair", "rug") or (k == "bed" and re.search(r"upholster|vissle", words)) or re.search(SOFT_WORDS, parts[0])
    if not soft:
        m = PAINTED.get(m, m)
    shade = k == "lamp" and len(parts) > 1 and re.search(r"linen|fabric", parts[1])   # N278: a lamp's linen shade stays cloth
    if not (len(parts) > 1 and re.search(SOFT_WORDS, parts[1])) and k != "rug" and not shade:
        m2 = PAINTED.get(m2, m2)
    form = next((v for pat, v in FORMS.get(k, []) if re.search(pat, words if pat[0] != "^" else f.strip())), None)
    if k == "bed":
        look = form or "wood"
    elif k == "shelves":
        look = "ladder" if re.search(r"ladder", n, re.I) else "glass" if q["kind"] == "display" else "cubes" if q["kind"] == "records" else "books"
    elif k == "seat":
        look = form or "arm"
    elif k == "dchair":   # N279: a dining chair: padded, cane or timber spindles
        look = "uph" if re.search(r"fabric|upholster|velvet|boucle|faux leather|padded", nf, re.I) else "cane" if re.search(r"cane|rattan|wicker", nf, re.I) else "wood"
    elif k == "trolley":
        look = "wood"
    elif k == "stool":   # N230: a bar stool on a chrome pedestal, upholstered on legs, wooden, or a metal frame
        look = "swivel" if re.search(r"swivel|chrome", nf, re.I) else "uph" if re.search(r"fabric|upholster", nf, re.I) else "wood" if re.search(r"wood", nf, re.I) else "metal"
    elif k == "table":
        look = form if form in ("rattan", "legs") else "round" if form == "round" or q["w"] == q["d"] else "box"
    elif k == "rug":
        look = "round" if re.search(r"round", n, re.I) or q["w"] == q["d"] else "box"
    elif k == "toilet":   # N225: close coupled, back to wall (its cistern boxed in), or hung on a frame
        look = "btw" if re.search(r"back to wall", n, re.I) else "hung" if re.search(r"wall hung", n, re.I) else "cc"
    elif k == "basin":   # N225: on a full pedestal, on a semi pedestal, a corner one, or on its vanity unit
        look = "vanity" if re.search(r"vanity", n, re.I) else "corner" if re.search(r"corner", n, re.I) else "semi" if re.search(r"semi", n, re.I) else "ped"
    else:
        look = form or k
    if q.get("form"):   # N243: the listing's form named in its row (FORMS' words, or the kind's looks)
        look = q["form"]
    if k in ("toilet", "basin"):   # N225: glazed ware, chrome fittings (the bathroom's own materials)
        m, m2 = "sanitary", "chrome"
    pl = re.findall(r"(\d+)\s*\+\s*(\d+)", n)   # its drawers: "3 Drawer", "6 drawers", "(2+2)"
    c = sum(map(int, pl[0])) if pl else int((re.findall(r"(\d+)\s*drawer", n, re.I) or [0])[0])
    if k in ("unit", "wardrobe", "shoes"):
        c = int((re.findall(r"(\d+)\s*doors?", n, re.I) or [0])[0])
    return [_fit.shop_key(q), k, look, n.split(",")[0].replace(" (2 pack)", ""), q["retailer"], q["w"], q["d"], q.get("h") or 1, q["price"], q["url"], m, m2, c]


def opt_row(q):
    """N242: a storage idea's real buy for the page: shop_row's, its look one of the ideas' own builders (a shelf, a ledge, a peg rail,
    an airer, the store's shelves) where the listing is one of those, then where it stands: "floor", "ceil" or on the idea's wall"""
    r = shop_row(q)
    if q.get("look"):
        r[1], r[2] = "idea", q["look"]
    return r + [q.get("on", "")]


def cat_row(q):
    """N243: any catalogue piece (N219's, N242's, N243's) for the ideas data (storage_ideas.for_page): opt_row's, then its uses joined"""
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "house"))
    import storage_ideas
    return opt_row(q)[:13] + [storage_ideas.piece_on(q), ",".join(storage_ideas.piece_uses(q))]


def main():
    sc = scene()
    p = HERE / "scene3d.json"
    p.write_text(json.dumps(sc, separators=(",", ":")))
    n = {k: len(v) for k, v in sc["groups"].items()}
    print("scene3d.json", round(p.stat().st_size / 1024), "KB", n)


if __name__ == "__main__":
    main()
