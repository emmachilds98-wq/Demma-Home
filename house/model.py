"""v58: the whole house as one model (phase 1), built from house/survey_data.py (the sizes, each with its source) and the client's
corrected plans as traced in house/house.py (PLANS: pixels per plan). build() gives the rooms, walls with their openings cut out, windows
and doors, floors, the stairs, the fittings and the roof; export() is what the 3D room draws (R.HOUSE3 in scene3d.json).

Coordinates as survey_data.py says (cm; x from the living room's east wall going west, z from the breast face to the front, y up). The
living room itself is the measured model's (media-wall/src): here it is only a neighbour, so nothing is drawn over it."""
import math
import house as H
import survey_data as D

K = math.tan(math.radians(D.ROOF["pitch"]))                 # the front slope
KB = math.tan(math.radians(D.ROOF.get("pitch_back", D.ROOF["pitch"])))   # the back slope, steeper (the client's photos)
T_OUT, T_IN = D.WALLS["outer"], D.WALLS["inner"]
BACK, FRONT, WIDTH = D.INSIDE["back"], D.INSIDE["back"] + D.INSIDE["d"], D.INSIDE["w"]      # -309, 499.4, 467
RO = dict(n=BACK - T_OUT, s=FRONT + T_OUT, e=-T_OUT, w=WIDTH + D.WALLS["party"])           # the outside faces
FLOOR_Y = {"lower": D.LEVELS["lower"], "ground": D.LEVELS["ground"], "first": D.LEVELS["first"]}
CEIL = D.LEVELS["ceil"]
SLAB = D.LEVELS["slab"]
GROUP = {"lower_store_2": "lower_store", "master_b": "master", "master_1": "master", "bed2_1": "bed2", "bathroom_1": "bathroom", "landing_top": "landing", "kitchen_1": "kitchen", "kitchen_2": "kitchen", "lower_store_1": "lower_store"}   # traced pieces of one room
SPLIT = {"kitchen": [(420, 285, 985, 700), (420, 700, 535, 830), (690, 700, 985, 830)]}   # the kitchen round its cupboard (the plan)
VOID = {"first_stairs"}                                                     # the stairwell: no floor
NO_WALLS = {"living", "first_stairs"}
# rooms open to each other, no wall where they meet: the lower flight runs on to the lower landing (a full wall stood across the
# foot of the stairs, found walking down them; to confirm with the client's photo from the foot of the lower stairs)
OPEN_PAIRS = {frozenset(("lower_stairs", "lower_landing"))}
ROOF_E, ROOF_B = D.ROOF["eaves_front"], D.ROOF["eaves_back"]
DM = D.ROOF["dormer"]


def cal(floor):
    """The plan's pixels to cm, at the living room's scale (survey_data.PLAN_PX)."""
    P = D.PLAN_PX[floor]
    sx, sz = D.INSIDE["w"] / (P["E"] - P["W"]), D.INSIDE["plan_d"] / (P["S"] - P["N"])
    out = FRONT - (BACK + D.INSIDE["plan_d"])                    # the front wall further out than the plans read
    def cz(py):
        z = BACK + (py - P["N"]) * sz
        return z + out if z > D.FRONT_OUT[floor] else z
    return (lambda px: (P["E"] - px) * sx), cz, sx, sz


def footprint(floor):
    """The inside outline, (x, z) points: a rectangle above ground; at the lower ground floor an L (the store and the stairs end under
    the hall, the secret room runs on under the garage to the front: the corrected plan)."""
    if floor != "lower":
        return [(0.0, BACK), (WIDTH, BACK), (WIDTH, FRONT), (0.0, FRONT)]
    cx, cz, *_ = cal("lower")
    xs, zs = round(cx(555), 1), round(cz(1110), 1)
    st = stair(); ze = round(st["z1"] + 2, 1)            # round the flight's top two steps (they ran on through the store's end wall
    if ze > zs and D.STORE_TO_STAIRS:                    # the client: the store's back wall in line with the one past the top step
        return [(0.0, BACK), (WIDTH, BACK), (WIDTH, ze), (xs, ze), (xs, FRONT), (0.0, FRONT)]
    if ze > zs:                                          # to the hall's door down): the store under them, the wall in front of the top step
        return [(0.0, BACK), (WIDTH, BACK), (WIDTH, ze), (st["x0"], ze), (st["x0"], zs), (xs, zs), (xs, FRONT), (0.0, FRONT)]
    return [(0.0, BACK), (WIDTH, BACK), (WIDTH, zs), (xs, zs), (xs, FRONT), (0.0, FRONT)]


# ------------------------------------------------------------------------------------------------ the roof's heights
def under_back(z):            # the back slope's underside: through the back wall plate at its outside face
    return ROOF_B + (z - RO["n"]) * KB


def under_front(z):
    return ROOF_E + (RO["s"] - z) * K


RIDGE_Z = (ROOF_E - ROOF_B + RO["s"] * K + RO["n"] * KB) / (K + KB)
RIDGE_Y = under_back(RIDGE_Z)
DORMER_BACK = RO["n"] + (DM["top"] - ROOF_B) / KB                         # where its flat roof meets the back slope
ZC_BACK = RO["n"] + (FLOOR_Y["first"] + CEIL - ROOF_B) / KB                # where the back slope reaches the first floor's ceiling


def headroom(x0, x1, z):
    """The underside of the roof over a point on the first floor (the dormer's ceiling where it covers, else the slopes), capped at the
    first floor's ceiling."""
    top = FLOOR_Y["first"] + CEIL
    if DM["x"][0] <= x0 and x1 <= DM["x"][1] and z <= DORMER_BACK:
        return top
    return min(top, under_back(z), under_front(z))


# ------------------------------------------------------------------------------------------------ rooms
def rooms(floor):
    cx, cz, *_ = cal(floor)
    P = H.PLANS[floor]
    fp = footprint(floor)
    xs = sorted({p[0] for p in fp}); zs = sorted({p[1] for p in fp})
    snap = lambda v, ref: min(ref, key=lambda r: abs(r - v)) if min(abs(r - v) for r in ref) < 9 else v
    out = []
    pieces = []
    for rid, rect in P["rooms"] + [r for r in P["solids"] if r[0] == "kitchen_cupboard"]:
        if rid in SPLIT:                                         # an L-shaped room traced as one rectangle: its pieces
            pieces += [(rid if i == 0 else f"{rid}_{i}", r) for i, r in enumerate(SPLIT[rid])]
        else:
            pieces.append((rid, rect))
    for rid, (a, b, c, d) in pieces:
        x0, x1 = sorted((cx(c), cx(a))); z0, z1 = sorted((cz(b), cz(d)))
        r = dict(id=rid, room=GROUP.get(rid, rid), x0=round(snap(x0, xs), 1), x1=round(snap(x1, xs), 1), z0=round(snap(z0, zs), 1), z1=round(snap(z1, zs), 1))
        nm = H.NAMES.get(rid, ("", "")) if rid == GROUP.get(rid, rid) or rid in H.NAMES else ("", "")
        r.update(name=nm[0], use=nm[1])
        out.append(r)
    for r in out:                                                # fitted to what the client has (survey_data.FIT)
        r.update(D.FIT.get(floor, {}).get(r["id"], {}))
    if floor == "first":                                         # bedroom 2 on behind the master's wardrobes (survey_data.BED2_1)
        b1 = D.BED2_1
        if b1:                                                   # the door's nook; v76 none
            out.append(dict(id="bed2_1", room="bed2", x0=b1["x"][0], x1=b1["x"][1], z0=b1["z"][0], z1=b1["z"][1], name="", use=""))
        b_ = D.BATH_1                                            # the bathroom's corner over the bottom of the flight
        out.append(dict(id="bathroom_1", room="bathroom", x0=b_["x"][0], x1=b_["x"][1], z0=b_["z"][0], z1=b_["z"][1], name="", use=""))
        A, by = D.AIRING, {r["id"]: r for r in out}             # the boiler cupboard out into both bedrooms (survey_data.AIRING)
        wf = by["master"]["z0"] + D.MASTER["wardrobes"]["d"]     # in the master, in line with the wardrobes' front
        bz = by["bed2"]["z1"] - A["into_bed2"]                   # into bedroom 2
        a, b2 = by["airing"], by["bed2"]
        out.append(dict(id="bed2_1", room="bed2", x0=b2["x0"], x1=a["x0"], z0=bz, z1=b2["z1"], name="", use=""))   # beside it, to the old wall
        b2["z1"] = bz
        a["z0"], a["z1"] = bz + A["wall_bed2"], wf + A.get("into_master", A["wall_master"]) - A["wall_master"]   # its wall's face past the wardrobes' front
        by["master_b"]["z0"] = a["z1"] + A["wall_master"]
        m1 = D.MASTER_1                                          # the master past the little alcove by its door
        out.append(dict(id="master_1", room="master", x0=m1["x"][0], x1=m1["x"][1], z0=m1["z"][0], z1=m1["z"][1], name="", use=""))
    if floor == "lower":                                         # the store on under the flight's top steps, to the hall's door down
        fp = footprint("lower"); st = stair()
        if len(fp) > 6:                                          # (V2.2: not with the store's wall moved back: the store reaches it)
            out.append(dict(id="lower_store_2", room="lower_store", x0=st["x0"], x1=WIDTH, z0=fp[4][1], z1=fp[2][1], name="", use=""))
    if floor == "ground":                                        # the measured living room, a neighbour only
        out.append(dict(id="living", room="living", x0=0.0, x1=WIDTH, z0=BACK, z1=38.0, name="", use=""))
    return out


def solids(floor):
    cx, cz, *_ = cal(floor)
    out = []
    for rid, (a, b, c, d) in H.PLANS[floor]["solids"]:
        if rid in ("kitchen_cupboard", "hall_wall", "bath_corner"):  # a room now; the stair enclosure; the roof's slope (below)
            continue
        x0, x1 = sorted((cx(c), cx(a))); z0, z1 = sorted((cz(b), cz(d)))
        out.append(dict(id=rid, x0=round(x0, 1), x1=round(x1, 1), z0=round(z0, 1), z1=round(z1, 1)))
    return out


def room_sizes():
    """Each room's size (m), its pieces together: what the labels and the checks use."""
    out = {}
    for f in FLOOR_Y:
        for r in rooms(f):
            if r["room"] in ("living",) or r["room"] in VOID:
                continue
            o = out.setdefault(r["room"], dict(floor=f, x0=r["x0"], x1=r["x1"], z0=r["z0"], z1=r["z1"], name=r["name"], use=r["use"]))
            o.update(x0=min(o["x0"], r["x0"]), x1=max(o["x1"], r["x1"]), z0=min(o["z0"], r["z0"]), z1=max(o["z1"], r["z1"]))
            if r["name"] and not o["name"]:
                o.update(name=r["name"], use=r["use"])
    return out


# ------------------------------------------------------------------------------------------------ doors and openings
def doors(floor):
    cx, cz, *_ = cal(floor)
    out = []
    for did, kind, at, (a, b) in D.DOORS_PX[floor]:
        if kind == "h":
            x0, x1 = sorted((cx(a), cx(b))); out.append(dict(id=did, axis="x", line=round(cz(at), 1), a=round(x0, 1), b=round(x1, 1)))
        else:
            z0, z1 = sorted((cz(a), cz(b))); out.append(dict(id=did, axis="z", line=round(cx(at), 1), a=round(z0, 1), b=round(z1, 1)))
    if floor == "ground":
        import importlib.util, pathlib
        sp = importlib.util.spec_from_file_location("geometry", pathlib.Path(__file__).resolve().parents[1] / "media-wall/src/geometry.py")
        G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
        out.append(dict(id="living_door", axis="x", line=41.0, a=G.DOOR_X[0], b=G.DOOR_X[1]))
    for d in out:                                                # fitted (survey_data.FIT_DOORS)
        if d["id"] in D.FIT_DOORS:
            d["a"], d["b"] = D.FIT_DOORS[d["id"]]
        if d["id"] in D.FIT_DOOR_LINE:                           # a door whose wall moved (the bathroom's)
            d["line"] = D.FIT_DOOR_LINE[d["id"]]
    return out


# the names the app shows for the doors and windows, and the room each belongs to
DOOR_NAMES = {"wc_door": ("The WC door", "wc"), "kitchen_door": ("The kitchen door", "kitchen"), "store_door": ("The store's chalkboard door", "lower_store"),
              "cupboard_door": ("The cupboard's chalkboard door", "kitchen_cupboard"), "hall_porch": ("The front door", "hall"),
              "store_w": ("The left bin cupboard's door", "front_store_w"), "store_e": ("The right bin cupboard's door", "front_store_e"),
              "bath_door": ("The bathroom door", "bathroom"), "bed2_door": ("Bedroom 2's door", "bed2"), "airing_door": ("The boiler cupboard door", "airing"),
              "master_door": ("The master bedroom door", "master"), "bed3_door": ("The office's bifold door", "bed3"), "living_door": ("The living room door", "hall")}
WINDOW_NAMES = {"kitchen_window": ("The kitchen window", "kitchen"), "back_door": ("The back door", "kitchen"), "wc_window": ("The WC window", "wc"),
                "living_window": ("The living room window", "living"), "front_door": ("The porch", "porch"), "garage_door": ("The garage door", "garage"),
                "bed2_window": ("Bedroom 2's window", "bed2"), "bath_window": ("The bathroom window", "bathroom"),
                "master_window": ("The master bedroom window", "master"), "bed3_window": ("The office window", "bed3")}


def door_src(did):
    if did == "living_door":
        return "M"
    return "fitted" if did in D.FIT_DOORS else "P (the plans)"


def door_data(did):
    return ("FIT_DOORS", did) if did in D.FIT_DOORS else ("DOORS_PX", did)


def room_at(floor, x, z):
    """The room a point is in (or next to, within 15), for the pieces that don't say."""
    best = None
    for r in rooms(floor):
        d = max(r["x0"] - x, x - r["x1"], r["z0"] - z, z - r["z1"], 0)
        if d <= 15 and (best is None or d < best[0]) and r["room"] not in VOID:
            best = (d, r["room"])
    return best[1] if best else ""


# ------------------------------------------------------------------------------------------------ geometry helpers
ITEMS = {}   # every named piece: {id: {name, room, kind, src, data, axis, floor}}; its boxes carry its tag


class Out:
    def __init__(self, floor=None):
        self.boxes, self.prisms, self.labels, self.parts, self.lathes = {}, [], [], {}, []
        self.floor, self.tag, self.tags, self.bt, self.shade, self.edge = floor, None, [], {}, [], []   # the item each box belongs to (bt: per material, an index into tags)

    def item(self, iid, name, room, kind="furniture", src="E", data=None, axis=None, measure=None, on=None):
        """V1 (Phase 1): every box drawn from here on (until the next item, or end()) belongs to this piece, so the app can tap it, name it,
        measure it and edit it. src: where its size comes from (M measured, P the plans, F/B the photos, client, E our estimate); data: the
        survey_data entry it's drawn from (a path), which tools/pull_edits.py writes the client's edits back to; axis: the way its wall runs
        (x or z), so "along the wall" means something; on: the piece it stands on or hangs from (N217's riders: they go where it goes)."""
        if iid not in ITEMS:                                 # the first call names it; later ones (a loop's next piece) only tag
            ITEMS[iid] = dict(name=name, room=room, kind=kind, src=src, data=data, axis=axis, floor=self.floor, on=on,
                              measure=(src.strip().startswith("E") or src == "fitted") if measure is None else measure)
        if iid not in self.tags:
            self.tags.append(iid)
        self.tag = iid
        return self

    def end(self):
        self.tag = None

    def _t(self):
        return self.tags.index(self.tag) if self.tag else -1

    def box(self, m, x0, y0, z0, x1, y1, z1):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        if min(x1 - x0, y1 - y0, z1 - z0) < 0.1999:   # an exact 0.2 kept (rounding lost the print over bedroom 1's bed)
            return
        self.boxes.setdefault(m, []).append([round(v, 1) for v in (x0, y0, z0, x1, y1, z1)])
        self.bt.setdefault(m, []).append(self._t())

    def prism(self, m, axis, a, b, pts, sm=False):
        """sm (N378): shaded smooth in the viewer (a round tube, a rounded bar), not faceted."""
        P = dict(m=m, axis=axis, a=round(a, 1), b=round(b, 1), pts=[[round(u, 2 if sm else 1), round(v, 2 if sm else 1)] for u, v in pts], t=self._t())
        if sm:
            P["sm"] = 1
        self.prisms.append(P)

    def tube(self, m, axis, a, b, cu, cv, r, n=10):
        """N378: a round tube (a rack's rail, a pole) along axis from a to b, its middle at (cu, cv) in the prism's own section."""
        self.prism(m, axis, a, b, [(cu + r * math.cos(2 * math.pi * k / n), cv + r * math.sin(2 * math.pi * k / n)) for k in range(n)], sm=True)

    def rbar(self, m, axis, a, b, u0, v0, u1, v1, r, n=3):
        """N378: a bar with rounded long edges (radius r, n steps a corner) along axis, its section u0..u1 × v0..v1."""
        r = min(r, (u1 - u0) / 2 - 0.01, (v1 - v0) / 2 - 0.01); pts = []
        for cu, cv, a0 in ((u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90), (u0 + r, v0 + r, 180), (u1 - r, v0 + r, 270)):
            pts += [(cu + r * math.cos(math.radians(a0 + 90 * k / n)), cv + r * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
        self.prism(m, axis, a, b, pts, sm=True)

    def lathe(self, m, cx, y0, cz, prof, sx=1.0, sz=1.0):
        """v70: a turned shape (a pan, a bowl, a seat): the profile [(radius, height)] from y0, turned about the upright through (cx, cz),
        stretched sx along x and sz along z (oval)."""
        self.lathes.append(dict(m=m, c=[round(cx, 1), round(y0, 1), round(cz, 1)], p=[[round(r, 2), round(h, 2)] for r, h in prof], s=[round(sx, 3), round(sz, 3)], t=self._t()))

    def loft(self, m, rings, square=False, fine=1):
        """N694: a moulded shape (a bath, a basin, a pan): rings of as many points each [(x, y, z)], skinned one to the next and shaded
        smooth. The rings run as a turned shape's profile does (up the outside, over the rim, down the inside), each ring anticlockwise
        in x, z. Kept among the turned shapes: its box as their radius 1 and stretch, its rings from its middle (g).
        square: it stands on the floor as a box does (sq: its shade there). fine: decimals kept (a cloth's folds want 2)."""
        P = [p for r in rings for p in r]; lo, hi = [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]
        cx, y0, cz = round((lo[0] + hi[0]) / 2, 1), round(lo[1], 1), round((lo[2] + hi[2]) / 2, 1)
        self.lathes.append(dict(m=m, c=[cx, y0, cz], p=[[1, 0], [1, round(hi[1] - y0, 2)]], s=[round((hi[0] - lo[0]) / 2, 3), round((hi[2] - lo[2]) / 2, 3)],
                                g=[[round(v, fine) for x, y, z in r for v in (x - cx, y - y0, z - cz)] for r in rings], t=self._t(), **(dict(sq=1) if square else {})))

    def part(self, name, pivot, axis, angle, t0=0, label=None):
        """v68: a piece that moves in the viewer (the ottoman's lid): its own boxes, turning `angle` degrees about `axis` through `pivot`.
        V1.26: the doors too (axis "y", upright through the hinge): t0 how far it starts (0 shut, 1 open), label its name on its card."""
        p = Out(self.floor); p.tags, p.tag = self.tags, self.tag   # the lid belongs to the bed
        self.parts[name] = dict(pivot=[round(v, 1) for v in pivot], axis=axis, angle=round(angle, 1), t0=t0, label=label, out=p); return p

    def json(self):
        return dict(boxes=self.boxes, prisms=self.prisms, labels=self.labels, lathes=self.lathes, tags=self.tags, bt=self.bt, parts=self._parts(), shade=self.shade, edge=self.edge)

    def _parts(self):   # V1.26b: a part can carry its own parts (a bifold's second panel), turning with it as it goes
        return {k: dict(pivot=v["pivot"], axis=v["axis"], angle=v["angle"], t0=v["t0"], label=v["label"], boxes=v["out"].boxes,
                        bt=v["out"].bt, prisms=v["out"].prisms, lathes=v["out"].lathes, parts=v["out"]._parts()) for k, v in self.parts.items()}


def wall(o, m, axis, line0, line1, a0, a1, y0, y1, holes=()):
    """A straight wall as boxes round its openings. axis "x": runs along x from a0 to a1, between z line0 and line1; "z": along z.
    holes: (a, b, sill, head) in the wall's own along-coordinate and absolute heights."""
    hs = sorted((max(a0, h[0]), min(a1, h[1]), max(y0, h[2]), min(y1, h[3])) for h in holes if h[1] > a0 and h[0] < a1)
    put = (lambda a, b, ya, yb: o.box(m, a, ya, line0, b, yb, line1)) if axis == "x" else (lambda a, b, ya, yb: o.box(m, line0, ya, a, line1, yb, b))
    # a grid through every opening's sides, sill and head, so each piece meets the next edge to edge. Pieces that only shared
    # part of an edge (a full-height pier beside the piece over a door) left a hairline crack on the face, up from each door's frame
    xs = sorted({a0, a1} | {v for h in hs for v in h[:2]}); ys = sorted({y0, y1} | {v for h in hs for v in h[2:] if y0 < v < y1})
    for a, b in zip(xs, xs[1:]):
        for ya, yb in zip(ys, ys[1:]):
            ca, cy = (a + b) / 2, (ya + yb) / 2
            if b - a > 0.05 and not any(h[0] < ca < h[1] and h[2] < cy < h[3] for h in hs):
                put(a, b, ya, yb)


def window(o, side, x0, x1, y0, y1, design, face, ours=False, glass="glass", leaf=None):
    """A white uPVC window or door in an outside wall: frame, glass, glazing bars; set 4 in from the outside face `face` (z). ours: our
    own house's, the frame's outer centimetre its own (frame_out: V2.38, FINISHES F12, their colour outside; white inside as foiled frames).
    N310: leaf, a door's own part: its glass, rails and bars swing on it (the frame stays), so a walk goes through."""
    if design == "porch":                    # the open porch: no frame in the outside wall
        return
    s = 1 if side == "s" else -1
    zo = face - s * 4                        # the frame's outer plane
    zi = zo - s * 7
    W, fr = "upvc", 6.0
    if leaf is not None:                     # N310: the frame here, the rest on the leaf
        fr0 = 6.0
        for xa, ya, xb, yb in ((x0, y0, x0 + fr0, y1), (x1 - fr0, y0, x1, y1), (x0, y1 - fr0, x1, y1)):
            o.box(W, xa, ya, min(zo, zi), xb, yb, max(zo, zi))
        o = leaf; x0 += fr0; x1 -= fr0; y1 -= fr0; fr = 4.0

    def fb(xa, ya, xb, yb):                  # a piece of the frame, through its depth
        a = zo
        if ours:
            o.box("frame_out", xa, ya, a, xb, yb, a - s); a -= s
        o.box(W, xa, ya, a, xb, yb, zi)
    fb(x0, y0, x0 + fr, y1); fb(x1 - fr, y0, x1, y1); fb(x0, y1 - fr, x1, y1); fb(x0, y0, x1, y0 + fr)
    zg = (zo + zi) / 2
    if design == "garage":
        return
    if leaf is not None:                     # N650 (28 Dec: "backdoor needs a handle"): a lever each face at the latch edge, pointing back to the hinge
        lever(o, "x", zo, s, x1 - 7, y0 + 100, -1)
        lever(o, "x", zi, -s, x1 - 7, y0 + 100, -1)
    o.box(glass, x0 + fr, y0 + fr, zg - 0.5, x1 - fr, y1 - fr, zg + 0.5)   # the bathroom's and the WC's frosted (glass_frost)
    w, h = x1 - x0, y1 - y0
    if design == "casement":                 # two or three sections, a transom with top lights (the photos)
        n = 3 if w > 140 else 2
        for i in range(1, n):
            xm = x0 + w * i / n; fb(xm - 3, y0, xm + 3, y1)
        yt = y0 + h * 0.78; fb(x0, yt - 2.5, x1, yt + 2.5)
        if side == "s":                      # N677: the front windows' white Georgian bars (her street picture): a bar down each section's middle, two across its main light, one down each top light; slim, on the glass plane
            for i in range(n):
                xa, xb = x0 + w * i / n, x0 + w * (i + 1) / n; xc = (xa + xb) / 2
                o.box(W, xc - 1.1, yt + 2.5, zg - 1.0, xc + 1.1, y1 - fr, zg + 1.0)
                o.box(W, xc - 1.1, y0 + fr, zg - 1.0, xc + 1.1, yt - 2.5, zg + 1.0)
                for k in (1, 2):
                    yb = y0 + fr + (yt - 2.5 - y0 - fr) * k / 3
                    o.box(W, xa + 3, yb - 1.1, zg - 1.0, xb - 3, yb + 1.1, zg + 1.0)
        # a handle on each opening sash, inside, at its latch edge by the mullion, pointing down (shut): the side sashes open,
        # the middle of three is fixed (the photos' windows; E: a standard uPVC espagnolette handle, 3 × 12 plate, 11 lever)
        hy_ = (y0 + fr + yt - 2.5) / 2; zf = zi; out = -s
        for i in ((0, 2) if n == 3 else (0,)):
            xe = x0 + w * (i + 1) / n - 3 - 3.5 if i == 0 else x0 + w * i / n + 3 + 3.5   # just inside the sash's mullion edge
            p0, p1 = sorted((zf, zf + out * 1.2)); q0, q1 = sorted((zf + out * 1.2, zf + out * 3.6)); r0, r1 = sorted((zf + out * 3.6, zf + out * 5.0))
            o.box(W, xe - 1.5, hy_ - 6, p0, xe + 1.5, hy_ + 6, p1)                       # the plate
            o.box(W, xe - 0.9, hy_ + 2.5, q0, xe + 0.9, hy_ + 4.3, q1)                   # its spindle boss
            o.box(W, xe - 1.0, hy_ - 8, r0, xe + 1.0, hy_ + 4.3, r1)                     # the lever, down
    elif design in ("bars", "glazed", "living"):   # Georgian bars
        cols = max(2, round(w / 30)); rows = max(2, round(h / 32))
        if design == "glazed":
            fb(x0, y0 + 95, x1, y0 + 104); fb(x0 + fr, y0 + fr, x1 - fr, y0 + 40)   # the mid rail, a kick panel
        for i in range(1, cols):
            xm = x0 + w * i / cols; o.box(W, xm - 0.8, y0, zg - 1.4, xm + 0.8, y1, zg + 1.4)
        for j in range(1, rows):
            ym = y0 + h * j / rows; o.box(W, x0, ym - 0.8, zg - 1.4, x1, ym + 0.8, zg + 1.4)


# ------------------------------------------------------------------------------------------------ the floors
FLOOR_FINISH = {"bed3": "carpet_grey", "bed2": "carpet_grey", "master": "carpet_grey", "master_b": "carpet_grey", "master_1": "carpet_grey", "kitchen": "laminate", "kitchen_1": "laminate", "kitchen_2": "laminate", "lower_store_1": "board", "wc": "laminate", "bathroom": "marble", "garage": "concrete", "secret": "earth", "porch": "quarry",
                "lower_store": "board", "kitchen_cupboard": "board", "front_store_w": "board", "front_store_e": "board", "airing": "board",
                "lower_landing": "laminate", "lower_stairs": "board", "hall": "carpet_grey", "landing": "carpet_loop", "landing_top": "carpet_loop", "bathroom_1": "marble", "lower_store_2": "board"}   # the photos


def walls_for(o, floor, rs, ds, y0, y1):
    """Inner walls: on every room edge that isn't the outside wall, out to the next room (half the gap, or all of it next to the measured
    living room, which draws its own wall face), with the doors cut through."""
    if floor == "first":
        return first_walls(o, rs, ds, y0, y1)
    fp = footprint(floor)
    outer_x = {p[0] for p in fp}; outer_z = {p[1] for p in fp}

    def near(v, ref):
        return any(abs(v - r) < 3 for r in ref)

    for r in rs:
        if r["id"] in NO_WALLS:
            continue
        for axis, line, out_dir, a0, a1 in (("x", r["z0"], -1, r["x0"], r["x1"]), ("x", r["z1"], 1, r["x0"], r["x1"]),
                                             ("z", r["x0"], -1, r["z0"], r["z1"]), ("z", r["x1"], 1, r["z0"], r["z1"])):
            if near(line, outer_z if axis == "x" else outer_x) and _on_outline(fp, axis, line, a0, a1):
                continue
            # the facing rooms, their gap and whether they're the same room (then no wall where they touch)
            gaps, skip, open_ = [], [], []
            for q in rs:
                if q is r:
                    continue
                qa0, qa1 = (q["x0"], q["x1"]) if axis == "x" else (q["z0"], q["z1"])
                if qa1 <= a0 + 1 or qa0 >= a1 - 1:
                    continue
                qline = (q["z0"] if out_dir > 0 else q["z1"]) if axis == "x" else (q["x0"] if out_dir > 0 else q["x1"])
                gap = (qline - line) * out_dir
                if -1 <= gap <= 30:
                    if (q["room"] == r["room"] or frozenset((q["room"], r["room"])) in OPEN_PAIRS) and gap < 3:
                        skip.append((max(a0, qa0), min(a1, qa1)))
                    elif q["room"] in VOID and r["room"] == "landing" and gap < 3:
                        # the client: "There is no door on the stairwell to the upstairs": the landing is open to the stairwell (the
                        # banister guards it); since v66 a thin wall stood there full height, along the banister and across the top step
                        skip.append((max(a0, qa0), min(a1, qa1))); open_.append(skip[-1])
                    else:
                        gaps.append((gap, q))
            if not gaps and open_ and _covers(skip, a0, a1):
                continue                          # open all along (the landing over the stairwell): no stub at its ends either
            if gaps:
                g, q = min(gaps, key=lambda t: t[0])
                t = g if q["id"] == "living" or q["room"] in VOID else max(g / 2, 2.0)   # the stairwell draws no wall, so this side takes the whole gap
            else:
                t = T_IN / 2
            if q_is_living(gaps) and t < 1:
                continue
            l0, l1 = sorted((line, line + out_dir * t))
            holes = [(d["a"], d["b"], y0 - SLAB, y0 + D.DOOR_H) for d in ds if d["axis"] == axis and l0 - 16 <= d["line"] <= l1 + 16]
            # 16 Dec, Emma: "the window above bathroom door and [bedroom 3] are missing": their fanlights' glass lay on the wall's face, so
            # the wall is open there too (landing() glazes it)
            holes += [(d["a"], d["b"], y0 + D.LANDING["fanlight"][0], y0 + D.LANDING["fanlight"][1]) for d in ds
                      if d["id"] in FANLIGHT_DOORS and d["axis"] == axis and l0 - 16 <= d["line"] <= l1 + 16]
            holes += [(w["a"], w["b"], y0 + w["y"][0], y0 + w["y"][1]) for w in D.WALL_HOLES   # N664: open vents
                      if w["floor"] == floor and w["axis"] == axis and l0 - 1 <= w["line"] <= l1 + 1]
            ext = 0 if axis == "z" else t        # close the corners
            # the client: "take the extra piece overlap on the wall of the bathroom out": not on into the room's own other piece
            # (the bathroom's wall over the stairs stood 10.6 into the bathroom by the sink)
            e0_, e1_ = ext, ext
            for q in rs:
                # N306: or flush on the same line (the landing's two pieces each drew the office's wall past 382, two faces in one place)
                if q is not r and q["room"] == r["room"] and axis == "x" and (q["z0"] < l1 and q["z1"] > l0 or abs((q["z1"] if out_dir > 0 else q["z0"]) - line) < 0.5):
                    if abs(q["x1"] - a0) < 1: e0_ = 0
                    if abs(q["x0"] - a1) < 1: e1_ = 0
            # an opening that reaches the edge's end runs on past it, so no stub of wall stands loose in the room beyond (a
            # post stood over the master's bed where its three pieces meet)
            holes += [(s0 - (ext + 1 if s0 <= a0 + 1 else 0), s1 + (ext + 1 if s1 >= a1 - 1 else 0), y0 - SLAB - 1, y1 + 1) for s0, s1 in skip]
            if floor == "lower" and axis == "x":
                st = stair()
                if st["z0"] < line < st["z1"] and a0 < st["x1"] and a1 > st["x0"]:
                    # the client: "remove the wall in the stairwell again": the store's wall under the flight stops at the steps'
                    # underside (it ran full height through them)
                    soffit = y0 + int((l0 - st["z0"]) // st["going"]) * st["rise"] - 14
                    holes.append((st["x0"], (a1 + ext + 1) if st["x1"] >= a1 - 1 else st["x1"], soffit, y1 + 1))
            if floor == "ground" and r["id"] == "hall" and axis == "x" and line == r["z0"]:
                # the client: "take this wall out of the stairwell": the living room's flight runs on into the hall's box through
                # it, so it stops at the box's side
                holes.append((stair_box_x(), a1 + ext + 1, y0 - SLAB - 1, y1 + 1))
            if floor == "first" and axis == "z" and DM["x"][0] < l0 and l1 < DM["x"][1]:
                a0 = max(a0, DM["face"] + DM["t"])   # inside the dormer's face, not through it
            for seg in _split_dormer(floor, axis, a0 - e0_, a1 + e1_):
                top = y1 if floor != "first" else min(y1, _wall_top(axis, seg, l0, l1))
                o.end()
                wall(o, "paint", axis, l0, l1, seg[0], seg[1], y0 - SLAB, top, holes)
            for d in ds:                          # the doors' frames (architraves), on both faces
                if d["axis"] == axis and l0 - 16 <= d["line"] <= l1 + 16 and a0 - 1 <= d["a"] and d["b"] <= a1 + 1:
                    # on this room's own face only (the next room's wall carries the other), lapping 0.8 into the opening
                    o.item(d["id"], *DOOR_NAMES.get(d["id"], (d["id"], r["room"])), kind="door", src=door_src(d["id"]), data=door_data(d["id"]), axis=axis)
                    _door_face(o, d, axis, l0, l1, out_dir > 0, y0, D.HEAD_CAP.get(d["id"]) == r["id"])
                    _door_lining(o, d, axis, l0, l1, y0)


def _door_face(o, d, axis, l0, l1, low, y0, cap):
    """A door's frame (architrave) on one face of its wall: low, the face at l0 (its room on the low side), else at l1; lapping 0.8 into
    the opening; cap: the moulded cap over the head (survey_data.HEAD_CAP)."""
    zf = l0 - 1.2 if low else l1
    put = (lambda xa, ya, xb, yb: o.box("woodwork", xa, ya, zf, xb, yb, zf + 1.2)) if axis == "x" else \
        (lambda xa, ya, xb, yb: o.box("woodwork", zf, ya, xa, zf + 1.2, yb, xb))
    put(d["a"] - 6, y0, d["a"] + 0.8, y0 + D.DOOR_H - 0.8); put(d["b"] - 0.8, y0, d["b"] + 6, y0 + D.DOOR_H - 0.8)   # N484: the legs stop where the head starts (no two faces in a plane)
    put(d["a"] - 6, y0 + D.DOOR_H - 0.8, d["b"] + 6, y0 + D.DOOR_H + 6)
    # a torus profile: a raised round by the opening, 3 wide, 0.8 proud (E: a 69 × 18 torus architrave)
    r0, r1 = (zf - 0.75, zf) if low else (zf + 1.2, zf + 1.95)   # (its face 0.05 off any wall's end)
    rid = (lambda xa, ya, xb, yb: o.box("woodwork", xa, ya, r0, xb, yb, r1)) if axis == "x" else \
        (lambda xa, ya, xb, yb: o.box("woodwork", r0, ya, xa, r1, yb, xb))
    rid(d["a"] - 3.2, y0, d["a"] - 0.2, y0 + D.DOOR_H + 2.8); rid(d["b"] + 0.2, y0, d["b"] + 3.2, y0 + D.DOOR_H + 2.8)
    rid(d["a"] - 0.2, y0 + D.DOOR_H - 0.2, d["b"] + 0.2, y0 + D.DOOR_H + 2.8)
    if cap:                                          # a moulded cap over the head, past the legs
        c0, c1 = (zf - 2.2, zf + 1.2) if low else (zf, zf + 3.4)
        cp = (lambda xa, ya, xb, yb: o.box("woodwork", xa, ya, c0, xb, yb, c1)) if axis == "x" else \
            (lambda xa, ya, xb, yb: o.box("woodwork", c0, ya, xa, c1, yb, xb))
        cp(d["a"] - 8.5, y0 + D.DOOR_H + 6, d["b"] + 8.5, y0 + D.DOOR_H + 9.5)


def _door_lining(o, d, axis, l0, l1, y0):
    """V4.46: the lining through the wall's thickness, the jambs and the head (woodwork, as the frame: the opening drew in wall paint)."""
    lin = (lambda xa, ya, xb, yb: o.box("woodwork", xa, ya, l0, xb, yb, l1)) if axis == "x" else \
        (lambda xa, ya, xb, yb: o.box("woodwork", l0, ya, xa, l1, yb, xb))
    lin(d["a"], y0, d["a"] + 0.6, y0 + D.DOOR_H); lin(d["b"] - 0.6, y0, d["b"], y0 + D.DOOR_H)
    lin(d["a"] + 0.6, y0 + D.DOOR_H - 0.6, d["b"] - 0.6, y0 + D.DOOR_H)


def first_walls(o, rs, ds, y0, y1):
    """The client (27 Nov): "top floor walls, doorframes and ceiling still has various clipping ... make it look as it should, smooth
    walls and boundaries between doors with the proper doorframes". Each room drew half of each gap as its own wall, sized by its nearest
    neighbour, so where an edge faced two rooms the halves missed (a slot by the boiler cupboard, by bedroom 3's door), ran past each
    other or into the next room. Now the walls are what lies between the rooms: every bit of the floor inside the outline that is in no
    room is wall, in as few boxes as it takes, so each face sits on its own room's edge (its paint the room's, as Look and Room set it),
    with one wall a door, its frame on both faces. Rooms that touch with no gap (the boiler cupboard's side) get 4 cm from the smaller."""
    fl = "first"
    fp = footprint(fl)
    X0, X1 = min(p[0] for p in fp), max(p[0] for p in fp); Z0, Z1 = min(p[1] for p in fp), max(p[1] for p in fp)
    dz = DM["face"] + DM["t"]                                    # inside the dormer's face, not through it
    area = lambda q: sum((p["x1"] - p["x0"]) * (p["z1"] - p["z0"]) for p in rs if p["room"] == q["room"])   # the whole room's
    carve = []                                                   # (x0, x1, z0, z1): touching rooms' shared wall
    for i, r in enumerate(rs):
        for q in rs[i + 1:]:
            if r["room"] == q["room"] or r["room"] in VOID or q["room"] in VOID or frozenset((r["room"], q["room"])) in OPEN_PAIRS:
                continue
            s = min(r, q, key=area)
            for ax in ("x", "z"):
                o_ = "z" if ax == "x" else "x"
                a0, a1 = max(r[o_ + "0"], q[o_ + "0"]), min(r[o_ + "1"], q[o_ + "1"])
                if a1 - a0 < 1:
                    continue
                for la, lb in ((r[ax + "1"], q[ax + "0"]), (q[ax + "1"], r[ax + "0"])):
                    if abs(la - lb) < 1:
                        c0, c1 = (lb, lb + 4) if s[ax + "0"] == lb or abs(s[ax + "0"] - lb) < 1 else (la - 4, la)
                        a0, a1 = s[o_ + "0"], s[o_ + "1"]   # along its whole side (no step where the far room changes)
                        carve.append((c0, c1, a0, a1) if ax == "x" else (a0, a1, c0, c1))
    xs = {X0, X1, *DM["x"]}; zs = {Z0, Z1, dz}
    for r in rs:
        xs |= {r["x0"], r["x1"]}; zs |= {r["z0"], r["z1"]}
    for c in carve:
        xs |= {c[0], c[1]}; zs |= {c[2], c[3]}
    for d in ds:
        (xs if d["axis"] == "x" else zs).update((d["a"], d["b"]))
    xs = sorted(v for v in xs if X0 <= v <= X1); zs = sorted(v for v in zs if Z0 <= v <= Z1)
    xs = [v for k, v in enumerate(xs) if k == 0 or v - xs[k - 1] > 0.05]; zs = [v for k, v in enumerate(zs) if k == 0 or v - zs[k - 1] > 0.05]

    def kind(i, j):                                              # 0 a room or the dormer, 1 wall, 2 wall over a door
        cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
        if DM["x"][0] < cx < DM["x"][1] and cz < dz:
            return 0
        if not any(c[0] < cx < c[1] and c[2] < cz < c[3] for c in carve) and \
                any(r["x0"] < cx < r["x1"] and r["z0"] < cz < r["z1"] for r in rs):
            return 0
        for d in ds:
            ln, al = (cz, cx) if d["axis"] == "x" else (cx, cz)
            if d["a"] < al < d["b"] and abs(ln - d["line"]) < 16:
                return 2
        return 1
    nx, nz = len(xs) - 1, len(zs) - 1
    K = [[kind(i, j) for j in range(nz)] for i in range(nx)]
    used = [[False] * nz for _ in range(nx)]
    rects = []
    for i in range(nx):
        for j in range(nz):
            k = K[i][j]
            if not k or used[i][j]:
                continue
            best = None
            for first in ("x", "z"):                             # grow along one axis, then the other; the larger wins
                i1, j1 = i, j
                if first == "x":
                    while i1 + 1 < nx and K[i1 + 1][j] == k and not used[i1 + 1][j]: i1 += 1
                    while j1 + 1 < nz and all(K[a][j1 + 1] == k and not used[a][j1 + 1] for a in range(i, i1 + 1)): j1 += 1
                else:
                    while j1 + 1 < nz and K[i][j1 + 1] == k and not used[i][j1 + 1]: j1 += 1
                    while i1 + 1 < nx and all(K[i1 + 1][b] == k and not used[i1 + 1][b] for b in range(j, j1 + 1)): i1 += 1
                ar = (xs[i1 + 1] - xs[i]) * (zs[j1 + 1] - zs[j])
                if not best or ar > best[0]:
                    best = (ar, i1, j1)
            _, i1, j1 = best
            for a in range(i, i1 + 1):
                for b in range(j, j1 + 1):
                    used[a][b] = True
            rects.append((k, xs[i], xs[i1 + 1], zs[j], zs[j1 + 1]))
    head = y0 + D.DOOR_H
    o.end()
    for k, x0, x1, z0, z1 in rects:
        axis = "x" if x1 - x0 >= z1 - z0 else "z"
        l0, l1, a0, a1 = (z0, z1, x0, x1) if axis == "x" else (x0, x1, z0, z1)
        for seg in _split_dormer(fl, axis, a0, a1):
            top = min(y1, _wall_top(axis, seg, l0, l1))
            # 17 Dec, Emma: the bathroom's and the office's doors have an internal window "above the door frame to the ceiling with
            # a door frame edge": no wall over those two (the 16 Dec hole was in the old walls, which the first floor doesn't use)
            if k == 2 and any(d["id"] in FANLIGHT_DOORS and d["axis"] == axis and seg[0] - 1 <= d["a"] and d["b"] <= seg[1] + 1
                              and l0 - 0.1 <= d["line"] <= l1 + 0.1 for d in ds):
                continue
            for ya, yb in ((y0 - SLAB, head), (head, top)) if k == 1 else ((head, top),):
                if yb - ya > 0.2:
                    wall(o, "paint", axis, l0, l1, seg[0], seg[1], ya, yb)
    for d in ds:                                                 # the doors' frames on both faces, the lining through
        mid = (d["a"] + d["b"]) / 2
        hit = [(x0, x1, z0, z1) for k, x0, x1, z0, z1 in rects if k == 2 and
               ((x0 <= mid <= x1 and z0 - 0.1 <= d["line"] <= z1 + 0.1) if d["axis"] == "x" else (z0 <= mid <= z1 and x0 - 0.1 <= d["line"] <= x1 + 0.1))]
        if not hit:
            continue
        l0 = min(h[2] if d["axis"] == "x" else h[0] for h in hit); l1 = max(h[3] if d["axis"] == "x" else h[1] for h in hit)
        def rid(u, d=d, mid=mid):
            px, pz = (mid, u) if d["axis"] == "x" else (u, mid)
            return next((r["id"] for r in rs if r["x0"] < px < r["x1"] and r["z0"] < pz < r["z1"]), None)
        o.item(d["id"], *DOOR_NAMES.get(d["id"], (d["id"], rid(l0 - 5))), kind="door", src=door_src(d["id"]), data=door_data(d["id"]), axis=d["axis"])
        for low, u in ((True, l0 - 5), (False, l1 + 5)):
            _door_face(o, d, d["axis"], l0, l1, low, y0, D.HEAD_CAP.get(d["id"]) == rid(u))
        _door_lining(o, d, d["axis"], l0, l1, y0)
        if d["id"] in FANLIGHT_DOORS:
            _fanlight(o, d, d["axis"], l0, l1, y0, y1)
    o.end()


def _fanlight(o, d, axis, l0, l1, y0, y1):
    """The internal window over a door (the bathroom's, the office's): glazed from the door's head to the ceiling, the lining and the
    architrave's legs running on up to the ceiling, a transom on the door's head, a lining under the ceiling (the landing photos)."""
    o.end()
    o.item("landing.fanlights", "The internal windows over the doors", "landing", kind="fitting", src="client v78, 17 Dec + E", data=("LANDING", "fanlight"), measure=False)
    fa, fb = D.LANDING["fanlight"]
    put = (lambda m, xa, ya, xb, yb, za, zb: o.box(m, xa, ya, za, xb, yb, zb)) if axis == "x" else \
        (lambda m, xa, ya, xb, yb, za, zb: o.box(m, za, ya, xa, zb, yb, xb))
    h, g0, g1, c = y0 + D.DOOR_H, y0 + fa, y0 + fb, y1
    mid = (l0 + l1) / 2
    put("glass", d["a"], g0, d["b"], g1, mid - 0.3, mid + 0.3)                       # the pane, in the middle of the wall
    put("woodwork", d["a"], h, d["a"] + 0.6, c, l0, l1); put("woodwork", d["b"] - 0.6, h, d["b"], c, l0, l1)   # the lining, on up
    put("woodwork", d["a"] + 0.6, h, d["b"] - 0.6, g0, l0, l1)                      # the transom over the door
    put("woodwork", d["a"] + 0.6, g1, d["b"] - 0.6, c, l0, l1)                      # the head lining under the ceiling
    for zf in (l0 - 1.2, l1):                                                       # the architrave's legs on both faces, to the ceiling
        put("woodwork", d["a"] - 6, h + 6, d["a"] + 0.8, c, zf, zf + 1.2); put("woodwork", d["b"] - 0.8, h + 6, d["b"] + 6, c, zf, zf + 1.2)
        put("woodwork", d["a"] + 0.8, g1 - 0.8, d["b"] - 0.8, c, zf, zf + 1.2)       # a thin top under the ceiling
    for zz in (mid - 1.6, mid + 0.6):                                               # the glazing beads round the pane
        put("woodwork", d["a"] + 0.6, g0, d["a"] + 1.6, g1, zz, zz + 1); put("woodwork", d["b"] - 1.6, g0, d["b"] - 0.6, g1, zz, zz + 1)
        put("woodwork", d["a"] + 0.6, g0, d["b"] - 0.6, g0 + 1, zz, zz + 1); put("woodwork", d["a"] + 0.6, g1 - 1, d["b"] - 0.6, g1, zz, zz + 1)


def _covers(spans, a0, a1):
    """Whether the spans cover a0..a1 (to 1 cm)."""
    at = a0
    for s0, s1 in sorted(spans):
        if s0 > at + 1:
            return False
        at = max(at, s1)
    return at >= a1 - 1


def q_is_living(gaps):
    return any(q["id"] == "living" for _, q in gaps)


def _on_outline(fp, axis, line, a0, a1):
    """Does this edge lie along the outline (an outside wall)?"""
    for (xa, za), (xb, zb) in zip(fp, fp[1:] + fp[:1]):
        if axis == "x" and abs(za - zb) < 0.1 and abs(za - line) < 3 and min(xa, xb) - 3 <= a0 and a1 <= max(xa, xb) + 3:
            return True
        if axis == "z" and abs(xa - xb) < 0.1 and abs(xa - line) < 3 and min(za, zb) - 3 <= a0 and a1 <= max(za, zb) + 3:
            return True
    return False


def _split_dormer(floor, axis, a0, a1):
    if floor != "first" or axis != "x":
        return [(a0, a1)]
    cuts = sorted({a0, a1, *[c for c in DM["x"] if a0 < c < a1]})
    return list(zip(cuts, cuts[1:]))


def _wall_top(axis, seg, l0, l1):
    if axis == "x":
        return headroom(seg[0], seg[1], min(l0, l1))
    return min(headroom(l0, l1, seg[0]), headroom(l0, l1, seg[1]))


def outer_walls(o, floor):
    """The outside walls: brick outside (18), plaster inside (10); the windows and doors cut through and filled."""
    y0 = FLOOR_Y[floor] - (15 if floor == "lower" else SLAB)
    fp = footprint(floor)
    area = sum(xa * zb - xb * za for (xa, za), (xb, zb) in zip(fp, fp[1:] + fp[:1]))
    ops = [op for op in D.OPENINGS if op["floor"] == floor and not op.get("dormer")]
    n = len(fp)

    def layers(i):                                               # an edge's (outer thickness, plaster's gap + thickness)
        (xa, za), (xb, zb) = fp[i % n], fp[(i + 1) % n]
        if abs(za - zb) < 0.1:
            return T_OUT, (1.0 if floor == "ground" and abs(za - BACK) < 1 else 0.0) + 10
        party = abs(xa - WIDTH) < 1
        return (D.WALLS["party"] if party else T_OUT), (1.0 if floor == "ground" else 0.0) + (2 if party else 10)
    for i in range(n):
        (xa, za), (xb, zb) = fp[i], fp[(i + 1) % n]
        prev, nxt = fp[i - 1], fp[(i + 2) % n]
        conv = lambda p, q, r: ((q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0])) * area > 0
        c0, c1 = conv(prev, fp[i], fp[(i + 1) % n]), conv(fp[i], fp[(i + 1) % n], nxt)
        # the corners without two faces in one plane (the client saw white strips flicker in the brick): the walls along x take the
        # outside corner whole (to the end wall's own thickness), the end walls only reach past their plaster; plaster only to plaster
        x_run = abs(za - zb) < 0.1
        nb0, nb1 = layers(i - 1), layers(i + 1)
        e0 = (nb0[0] if x_run else layers(i - 1)[1]) if c0 else 0
        e1 = (nb1[0] if x_run else layers(i + 1)[1]) if c1 else 0
        p0 = nb0[1] if (x_run and c0) else 0
        p1 = nb1[1] if (x_run and c1) else 0
        if abs(za - zb) < 0.1:                                   # runs along x
            axis, line = "x", za
            side = "n" if abs(line - BACK) < 1 else "s"
            out = -1 if side == "n" else 1
            if abs(line - BACK) > 1 and abs(line - FRONT) > 1:   # the lower floor's step (under the hall): earth on its far side
                out = 1
            lo, hi = (xa, xb) if xa < xb else (xb, xa)
            ea, eb = (e0, e1) if xa < xb else (e1, e0)
            pa, pb = (p0, p1) if xa < xb else (p1, p0)
            a0, a1 = lo - ea, hi + eb
        else:
            axis, line = "z", xa
            side = "e" if abs(line) < 1 else "w"
            out = (1 if zb > za else -1) * (1 if area > 0 else -1)   # from the outline's winding (the lower store's step at x 408 had its brick inside the store)
            lo, hi = (za, zb) if za < zb else (zb, za)
            ea, eb = (e0, e1) if za < zb else (e1, e0)
            pa, pb = 0, 0
            a0, a1 = lo - ea, hi + eb
        t_out = D.WALLS["party"] if side == "w" and abs(line - WIDTH) < 1 else T_OUT
        top = _outer_top(floor, axis, side)
        holes = []
        for op in ops:
            if op["side"] == side and axis == "x" and abs(line - (BACK if side == "n" else FRONT)) < 1:
                holes.append((op["x"][0], op["x"][1], FLOOR_Y[floor] + op["sill"], FLOOR_Y[floor] + op["head"]))
        living = floor == "ground" and (side == "n" or (axis == "z" and lo < 38))
        gap = 1.0 if living else 0.0                        # clear of the measured room's own wall faces
        inner = (line + out * gap, line + out * (gap + 10))
        brick = (line + out * (gap + 10), line + out * t_out)
        if side == "w" and t_out < T_OUT:                    # the party wall: plaster 2 on our side, the rest shared
            inner, brick = (line + out * gap, line + out * (gap + 2)), (line + out * (gap + 2), line + out * t_out)
        if not living:
            wall(o, "paint", axis, min(inner), max(inner), lo - pa, hi + pb, y0, top, holes)
        elif axis == "z":                                    # past the living room (it draws its own), the hall's and the garage's walls plastered
            wall(o, "paint", axis, min(inner), max(inner), 38.0, hi + pb, y0, top, holes)
            if side == "w":                                  # the client: "i can also see west brick wall ... within the stairwell": looking down the
                wall(o, "stairpaint", axis, min(inner), max(inner), lo - pa, 38.0, y0, top, holes)   # stairwell from the first floor (the living room's own walls not drawn there) its stair wall's paint, 1 behind the room's own wall
        party_cap = side == "w" and t_out < T_OUT and floor == "ground"
        wall(o, "party" if side == "w" else "brick", axis, min(brick), max(brick), a0, a1, y0, top - (2 if party_cap else 0), holes)
        if party_cap:                                        # its cut top plastered (the slab stops at our side), the last 2 next door's brick
            bi, bo = (min(brick), max(brick) - 2) if out > 0 else (min(brick) + 2, max(brick))
            wall(o, "paint", axis, bi, bo, a0, a1, top - 2, top, [])
            wall(o, "party", axis, *((bo, max(brick)) if out > 0 else (min(brick), bi)), a0, a1, top - 2, top, [])
        o.end()
        for op in ops:
            if op.get("skip") and op["side"] == side and axis == "x" and abs(line - BACK) < 1:
                o.item(op["id"], *WINDOW_NAMES.get(op["id"], (op["id"], "")), kind="window" if op["kind"] == "window" else "door", src=op["src"], data=("OPENINGS", op["id"]), axis="x")
                living_window(o, op, line + out * t_out, FLOOR_Y[floor])
            if op["side"] == side and axis == "x" and not op.get("skip") and abs(line - (BACK if side == "n" else FRONT)) < 1:
                face = line + out * t_out
                yb = FLOOR_Y[floor] + op["sill"]; yt = FLOOR_Y[floor] + op["head"]
                o.item(op["id"], *WINDOW_NAMES.get(op["id"], (op["id"], "")), kind="window" if op["kind"] == "window" else "door", src=op["src"], data=("OPENINGS", op["id"]), axis="x")
                leaf = None
                if op["id"] == "back_door":                  # N310: the back door opens (into the garden) as a walk comes up to it
                    sgn = 1 if side == "s" else -1; zo_ = face - sgn * 4
                    leaf = o.part("door.back_door", (op["x"][0] + 6, yb, zo_), "y", -sgn * 90.0, label="The back door")
                window(o, side, op["x"][0], op["x"][1], yb, yt, op["design"], face, True, "glass_frost" if op.get("frosted") else "glass", leaf)
                if op["design"] not in ("porch", "garage"):   # the reveal plastered inside (it showed brick), a window board
                    zfr = face - out * 11                                # the frame's inner plane
                    za_, zb_ = sorted((line, zfr))
                    x0_, x1_ = op["x"]
                    o.box("paint", x0_, yb, za_, x0_ + 1.5, yt, zb_); o.box("paint", x1_ - 1.5, yb, za_, x1_, yt, zb_)
                    o.box("paint", x0_ + 1.5, yt - 1.5, za_, x1_ - 1.5, yt, zb_)
                    if op["kind"] == "window":
                        zb0, zb1 = sorted((line - out * 3, zfr))
                        o.box("sill_board", x0_ - 3, yb, zb0, x1_ + 3, yb + 2, zb1)
                if op["kind"] == "window":                       # the sill, proud of the wall
                    o.box("frame_out", op["x"][0] - 4, yb - 4, face - out * 6, op["x"][1] + 4, yb + 0.6, face + out * 4)
                _door_leaf(o, op, side, face, yb, yt)
            if op["side"] == side and axis == "x" and abs(line - (BACK if side == "n" else FRONT)) < 1 and op["design"] not in ("porch", "garage"):
                o.end(); soldier(o, op["x"][0], op["x"][1], FLOOR_Y[floor] + op["head"], line + out * t_out, out)   # N271


def soldier(o, x0, x1, head, face, s):
    """N271 (the review: no soldier course over the windows): a course of bricks on end over an opening's head, a hair proud of the face."""
    o.box("soldier", x0 - 10, head + 0.4, face - s * 0.5, x1 + 10, head + 22, face + s * 1.2)


def living_window(o, op, face, y):
    """The living room's window as seen from the garden (the room draws its own inside, which the cutaway takes away from out here):
    its measured opening, the design read off the back photo (geometry.WINDOW_DESIGN: three sections, top lights, Georgian bars), on
    the outside face, clear of the room's own frame behind it."""
    import importlib.util, pathlib
    sp = importlib.util.spec_from_file_location("geometry", pathlib.Path(__file__).resolve().parents[1] / "media-wall/src/geometry.py")
    G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
    WD = G.WINDOW_DESIGN
    x0, x1 = op["x"]; y0, y1 = y + op["sill"], y + op["head"]
    za, zb = face + 0.5, face + 2.0
    W = "frame_out"; fr = WD["frame"]; ww, wh = x1 - x0, y1 - y0; ty = y0 + WD["top"] * wh   # all outside
    o.box("glass", x0, y0, za + 0.6, x1, y1, za + 0.9)
    for xa, ya, xb, yb in ((x0, y0, x0 + fr, y1), (x1 - fr, y0, x1, y1), (x0, y0, x1, y0 + fr), (x0, y1 - fr, x1, y1), (x0, ty - WD["transom"] / 2, x1, ty + WD["transom"] / 2)):
        o.box(W, xa, ya, za, xb, yb, zb)
    sx, secs = x0, []
    for f in WD["sections"]:
        secs.append((sx, sx + f * ww)); sx += f * ww
    for _, b in secs[:-1]:
        o.box(W, b - WD["mullion"] / 2, y0, za, b + WD["mullion"] / 2, y1, zb)
    for i, (a, b) in enumerate(secs):
        n = WD["cols"][i]
        for k in range(1, n):
            xm = a + (b - a) * k / n; o.box(W, xm - WD["bar"] / 2, y0 + fr, za, xm + WD["bar"] / 2, ty, za + 1.2)
        for r in range(1, WD["rows"]):
            ym = y0 + fr + (ty - y0 - fr) * r / WD["rows"]; o.box(W, a, ym - WD["bar"] / 2, za, b, ym + WD["bar"] / 2, za + 1.2)
    o.box(W, x0 - 4, y0 - 4, face - 4, x1 + 4, y0 + 0.6, face + 4)


def _outer_top(floor, axis, side):
    if floor == "lower":
        return FLOOR_Y["ground"] - SLAB
    if floor == "ground":
        return FLOOR_Y["first"] - SLAB
    return {"n": ROOF_B, "s": ROOF_E}.get(side, FLOOR_Y["first"])   # the gables are prisms (roof())


def _door_leaf(o, op, side, face, yb, yt):
    s = 1 if side == "s" else -1
    z = face - s * (4 if op["design"] == "garage" else 9)   # N667: the garage door nearer the front
    x0, x1 = op["x"]
    if op["design"] == "garage":                                    # the up-and-over door, its ribs
        # N652 (28 Dec: "any other unopening doors"): the panel is a part hinged at its head: a tap swings it up under the garage's ceiling (SHUT: a tap only)
        pg = o.part("door.garage_door", ((x0 + x1) / 2, yt - 4, z - s * 1.5), "x", 88.0, label="The garage door")
        pg.box("upvc", x0 + 4, yb, z, x1 - 4, yt - 4, z - s * 3)
        for k in range(1, 15):                                      # N677: its pressed ribs as her street picture's: 14, each a raised white band and the shade line under it
            yy = yb + (yt - yb) * k / 15; pg.box("upvc", x0 + 4, yy - 1.4, z, x1 - 4, yy + 1.4, z + s * 1.6)
            pg.box("rib", x0 + 4, yy - 2.2, z, x1 - 4, yy - 1.4, z + s * 0.8)
        pg.box("black", (x0 + x1) / 2 - 8, yb + 95, z + s * 1.2, (x0 + x1) / 2 + 8, yb + 98, z + s * 2.6)   # its pull handle


def _minus(r, h):
    """A rectangle (x0, x1, z0, z1) less a hole: up to four pieces."""
    if not h or h[0] >= r[1] or h[1] <= r[0] or h[2] >= r[3] or h[3] <= r[2]:
        return [r]
    x0, x1, z0, z1 = r; hx0, hx1, hz0, hz1 = max(h[0], x0), min(h[1], x1), max(h[2], z0), min(h[3], z1)
    out = [(x0, x1, z0, hz0), (x0, x1, hz1, z1), (x0, hx0, hz0, hz1), (hx1, x1, hz0, hz1)]
    return [p for p in out if p[1] - p[0] > 0.2 and p[3] - p[2] > 0.2]


def _geometry():
    import importlib.util, pathlib
    sp = importlib.util.spec_from_file_location("geometry", pathlib.Path(__file__).resolve().parents[1] / "media-wall/src/geometry.py")
    G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
    return G


Gm = _geometry()                                                   # the measured living room's numbers (its door, its flight)


def stair_box_x():
    """The hall's face of the box round the living room's flight (its side wall's room face)."""
    return Gm.STAIR_X[0] - 2.2


def stair_well(floor, rs=None):
    """A floor's open stairwell (x0, x1, z0, z1), or None: the slabs, the floor finishes and the floors laid in Look stop at it (N210)."""
    if floor == "ground":                                              # open over the lower flight (its top tread showed through the hall's carpet)
        st = stair(); return (st["x0"], st["x1"], 38.0, st["z1"])
    if floor == "first":                                               # the slabs stop at the stairwell (the landing's stood 5 into it, its grey edge seen up the stairs)
        fs = next(q for q in rs or rooms(floor) if q["room"] in VOID); return (fs["x0"], fs["x1"], fs["z0"], fs["z1"])
    return None


def floors_and_fittings(o, floor, rs):
    y = FLOOR_Y[floor]
    for r in rs:
        if r["id"] in ("living",) or r["room"] in VOID:
            continue
        yy = D.LEVELS["garage"] if r["id"] == "garage" else y
        bot = yy - SLAB if floor != "first" else y - SLAB + 1          # clear of the living room's ceiling
        well = stair_well(floor, rs)
        for x0, x1, z0, z1 in _minus((r["x0"] - 5, r["x1"] + 5, r["z0"] - 5, r["z1"] + 5), well):
            o.box("slab", x0, bot, z0, x1, yy - 1.5, z1)
        for x0, x1, z0, z1 in _minus((r["x0"], r["x1"], r["z0"], r["z1"]), well):
            o.box(FLOOR_FINISH.get(r["id"], "carpet"), x0, yy - 1.5, z0, x1, yy, z1)
    if floor == "first":                                               # the stairwell's edges plastered, the slab's ends (living room ceiling to landing floor)
        fs = next(q for q in rs if q["room"] in VOID)
        # N306, the client: "do the same for the stairs to the top floor too": under the landing's balustrade one face up to the landing's
        # floor (its carpet's edge showed, and over the hall's box the box's top stood 1 behind), from the flight's underside
        zb = 38.0; fl = living_shell()["flight"]; ys = lambda z: FLOOR_Y["ground"] + fl["r"] * ((z - fl["z0"]) / fl["g"]) - 26   # just over the hall's soffit (stair_soffit)
        o.box("paint", fs["x0"], y - SLAB + 1, fs["z0"], fs["x0"] + 0.6, y, zb)
        o.prism("paint", "x", Gm.STAIR_X[0] - 0.4, fs["x0"] + 0.6, [(zb, ys(zb)), (fs["z1"], ys(fs["z1"])), (fs["z1"], y), (zb, y)])
        o.box("paint", fs["x0"], y - SLAB + 1, fs["z0"], fs["x1"], y - 1.5, fs["z0"] + 0.6)          # over the flight's foot
        o.box("paint", fs["x0"], y - SLAB + 1, fs["z1"] - 0.6, fs["x1"], y - 1.5, fs["z1"])          # under the top step's nosing
        # over the living room, from its ceiling's opening (the door's side + 1.5) to the flight, the stair wall on up to the landing's floor
        # (the landing's carpet showed from under it, up the stairs): its paint, which the living room's view doesn't cut away
        o.box("stairpaint", Gm.DOOR_X[1] + 1.5, Gm.CEIL, fs["z0"], fs["x0"], y - 1.5, Gm.ALC_D + 3)
    if floor == "ground":                                              # the hall over the lower flight: a void, a low wall round it
        st = stair()
        # the living room's flight runs on into the hall (its stand-in landing to z 319): boxed in from the hall, full height (the hall
        # saw its mint side), clear of the living room's door (to x 372.5 since V2.93); v67 (the photos): in the box's end, the door down to the lower
        # stairs, a grille over it
        zl1 = hall_door_z()
        xs = stair_box_x()
        o.box("paint", xs, y - SLAB, 38.0, Gm.STAIR_X[0] - 0.4, y + CEIL, zl1)
        dx0, dx1 = D.HALL["door"]
        wall(o, "paint", "x", zl1, zl1 + 1.8, xs, WIDTH, y - SLAB, y + CEIL, [(dx0, dx1, y - SLAB, y + D.DOOR_H)])
        if D.HALL.get("door_leaf", True):   # the client's photos: the frame stands empty (its hinges' marks only)
            o.box("door_leaf", dx0 + 0.8, y + 0.5, zl1 + 0.2, dx1 - 0.8, y + D.DOOR_H - 0.8, zl1 + 1.6)
            o.box("chrome", dx0 + 4, y + 100, zl1 + 1.6, dx0 + 13, y + 102, zl1 + 5)
        for xa, xb, ya, yb in ((dx0 - 6, dx0 + 0.8, y, y + D.DOOR_H + 6), (dx1 - 0.8, dx1 + 6, y, y + D.DOOR_H + 6), (dx0 - 6, dx1 + 6, y + D.DOOR_H - 0.8, y + D.DOOR_H + 6)):
            o.box("woodwork", xa, ya, zl1 + 1.8, xb, yb, zl1 + 3.0)
        o.box("grille", dx0 + 8, y + D.DOOR_H + 9, zl1 + 1.8, dx1 - 8, y + D.DOOR_H + 27, zl1 + 2.4)
        stair_soffit(o, st, zl1)
    cx, cz, *_ = cal(floor)
    for fid, (a, b, c, d), h in H.PLANS[floor].get("fixtures", []):
        x0, x1 = sorted((cx(c), cx(a))); z0, z1 = sorted((cz(b), cz(d)))
        o.box("fitting", x0 + 2, y, z0 + 2, x1 - 2, y + h, z1 - 2)
    for s in solids(floor):
        o.box("paint", s["x0"], y, s["z0"], s["x1"], min(y + CEIL, headroom(s["x0"], s["x1"], s["z0"])) if floor == "first" else y + CEIL, s["z1"])


def stair_soffit(o, st, zl1):
    """V2.93, the client: "The stairwells sometimes drop out the painted wall and show bricks, also seem to not mesh properly between
    floors. There's no view down the ground floor stairs from the entrance either": over the lower flight nothing closed the space up to
    the living room's flight (the room draws that flight itself and is hidden from the hall), so the hall looked down the stairs into an
    empty living room and its bare brick, and from below the flight opened up to the hall's ceiling. Now the flight's plastered underside
    (its waist, 15 under the treads' back corners), from the lower landing's ceiling up to the landing's floor, and the walls each side
    painted up to it, under the living room where neither room draws them."""
    y, top = FLOOR_Y["ground"], FLOOR_Y["first"] - SLAB + 1               # the lower landing's ceiling (CEIL over the lower floor) .. the landing's slab
    lo = FLOOR_Y["lower"] + CEIL
    zf, R, G = Gm.ALC_D - Gm.STAIR_D, Gm.STAIR_RISE, Gm.STAIR_GOING
    z_at = lambda yy: zf + (yy + R + 15.0) / R * G                         # where the underside is that high
    zs, ze = z_at(lo), min(z_at(top), zl1)
    xa = Gm.STAIR_X[0] - 0.4                                                # the hall's box wall's inside face
    o.prism("ceiling", "x", xa, WIDTH, [(st["z0"], lo), (zs, lo), (ze, top), (ze, top + 2), (zs, lo + 2), (st["z0"], lo + 2)])
    lst = next(r for r in rooms("lower") if r["id"] == "lower_stairs")
    o.box("ceiling", lst["x0"], lo, st["z0"], xa, lo + 2, 38.0)            # beside the flight under the living room's floor
    # N306, the client: "fix the wall on the stairs going down to the kitchen where the floor meets the walls of each floor, it should be
    # smooth wall with no box on top or showing the floor line": each side one painted face from the lower flight's boxed underside up to
    # this flight's underside, the foot to the hall's door (the hall's slab showed its end between the floors' walls, 1 apart)
    y0, rise, going = FLOOR_Y["lower"], st["rise"], st["going"]
    sof = lambda z: y0 + (z - st["z0"]) / going * rise - rise - 14 - 3   # the lower flight's boxed underside (stairs())
    zf = st["z0"] + (rise + 17) / rise * going
    side = [(st["z0"], y0), (zf, y0), (zl1, sof(zl1)), (zl1, top + 1), (ze, top + 1), (zs, lo + 1), (st["z0"], lo + 1)]
    o.prism("paint", "y", y0, lo, [(lst["x0"], st["z0"] - 9.0), (xa + 0.4, st["z0"]), (lst["x0"], st["z0"])])   # N433: the landing's wall eases out to the flight's (7 further in): no square return, no second wall
    o.prism("paint", "x", WIDTH - 0.6, WIDTH, side)                          # the party wall's face
    o.prism("paint", "x", xa, xa + 0.6, side)                                # and the store's side


def stair():
    cx, cz, *_ = cal("lower")
    S = D.LOWER_STAIR
    x0, x1 = S.get("x") or sorted((cx(S["x_px"][1]), cx(S["x_px"][0])))   # fitted to the living room's flight
    z0 = cz(S["z0_px"])
    # the client: "I still can't see down the stairs when stood in the front door": 13 goings of 22 put the top riser 33 inside
    # the hall's door down, so from the front door the eye stood on the nosings' line and saw past them all to the landing below. The
    # photos (the hall's, and up the flight from its foot) put the top step at the frame: the foot from the plan, the top nosing 2 inside
    # the doorway, 12 goings between (24.6, about 39 degrees)
    z1 = hall_door_z(); going = round((z1 - S["top_in"] - z0) / (S["n"] - 1), 2)
    return dict(x0=round(x0, 1), x1=round(x1, 1), z0=round(z0, 1), z1=round(z1, 1), n=S["n"], rise=S["rise"], going=going)


def hall_door_z():
    """The hall's door down (the box's end round the living room's flight): its wall's face on the lower flight's side."""
    return Gm.ALC_D - Gm.STAIR_D + 6 + (Gm.STAIR_N - 1) * Gm.STAIR_GOING + Gm.LANDING_D


def stairs(o):
    st = stair(); y0 = FLOOR_Y["lower"]
    for i in range(st["n"]):
        za = st["z0"] + i * st["going"]; top = y0 + (i + 1) * st["rise"]
        o.box("stair_dn", st["x0"] + 1, top - st["rise"] - 14, za, st["x1"] - 1, top, min(za + st["going"] + 2, st["z1"]))   # grey carpet (the photo)
        if i:                                                     # N272: each tread's rounded nosing over its riser, a shadow line under it
            o.box("stair_dn", st["x0"] + 1, top - 3.2, za - 1.6, st["x1"] - 1, top - 0.6, za)
            o.box("gap", st["x0"] + 1.5, top - 4.0, za - 0.4, st["x1"] - 1.5, top - 3.2, za)
            o.box("gap", st["x0"] + 1.5, top - st["rise"], za - 0.4, st["x1"] - 1.5, top - st["rise"] + 0.5, za)   # the riser's foot
    yl = lambda z: y0 + (z - st["z0"]) / st["going"] * st["rise"]                        # the handrail on the left going down
    za, zb = st["z0"] + st["going"], st["z1"] - st["going"]
    # N272: a rounded mopstick rail (4.4 across, three layers for its round) on brackets 4.5 off the wall, was a square bar
    xr = WIDTH - 0.5 - 4.5 - 2.2                                                          # the rail's centre line
    for dx, dy in ((2.2, 1.3), (1.6, 2.2), (0.9, 2.6)):
        o.prism("rail_white", "x", xr - dx, xr + dx, [(za, yl(za) + 90 - dy), (zb, yl(zb) + 90 - dy), (zb, yl(zb) + 90 + dy), (za, yl(za) + 90 + dy)])
    nb = max(2, round((zb - za) / 90))
    for k in range(nb + 1):                                                               # the brackets: a rose on the wall, an arm under the rail
        zk = za + 6 + (zb - za - 12) * k / nb; yk = yl(zk) + 90
        o.box("steel", WIDTH - 0.9, yk - 9, zk - 2.5, WIDTH - 0.5, yk - 4, zk + 2.5)
        o.box("steel", xr - 0.6, yk - 8, zk - 0.6, WIDTH - 0.9, yk - 6.8, zk + 0.6)
        o.box("steel", xr - 0.6, yk - 8, zk - 0.6, xr + 0.6, yk - 2.6, zk + 0.6)
    # the client: "lower cupboard needs to have a box on the side and underneath of the stairs": from the store under it the flight
    # showed each tread's block, stepped, underneath and up its open side; it's boxed in as an understairs cupboard is, a painted soffit
    # just under the treads' lowest corners and a panel up the open side to their fronts (the store keeps its room under them)
    o.item("lower.stair_box", "The box under the stairs", "lower_store", kind="fixed", src="client (its line under the treads: E)", axis="z")
    rise, going, z0, z1 = st["rise"], st["going"], st["z0"], st["z1"]
    sof = lambda z: yl(z) - rise - 14                                    # the line through the treads' back-bottom corners
    zf = z0 + (rise + 17) / rise * going                                 # where the soffit's underside meets the floor
    o.prism("paint", "x", st["x0"] - 0.5, st["x1"] - 1, [(zf, y0), (z1, sof(z1) - 3), (z1, sof(z1)), (zf - 3 * going / rise, y0)])
    # and on up to the floor above (the hall's slab), so the flight runs between walls (its photos): the wider flight left the store
    # open beside its top steps, dark from the hall
    o.prism("paint", "x", st["x0"] - 2.5, st["x0"] - 0.5, [(z0, y0), (z0, y0 + CEIL), (z1, y0 + CEIL), (z1, sof(z1) - 3), (zf, y0)])
    o.end()


def first_floor_slopes(o):
    """Under the back slope, outside the dormer: the closed-off eaves (the client's black marks: bedroom 2's "dormer roof", the
    bathroom's corner) as wedges, the slope's underside above them on to the ceiling."""
    y = FLOOR_Y["first"]
    zc = ZC_BACK                                                   # where the slope reaches the ceiling
    # the client's photo of bedroom 2: the block is the closed-off corner by the window (to z -166, 98 out from the side wall);
    # past it the slope is open, a sloping ceiling over the chest, the airer and the bed's head; the dormer's side drops to it
    bz, bx = D.BED2["block_z"], D.BED2["block_x"]
    o.prism("paint", "x", 0.0, bx, [(BACK, y), (BACK, under_back(BACK) - 2), (bz, under_back(bz) - 2), (bz, y)])   # just under the roof (no flicker); N411: the room's paint (it was the eaves' white, a clash with the walls)
    o.prism("ceiling", "x", 0.0, DM["x"][0] + DM["t"], [(bz, under_back(bz) - 3), (zc, under_back(zc) - 3), (zc, under_back(zc) + 1), (bz, under_back(bz) + 1)])   # on under the cheek (its underside showed as a dark line)   # up into the roof (no dark line at the cheek)
    # no plaster at the dormer's side here (it lay in the cheek's outside face and showed white from the garden; the cheek's own
    # plaster faces the room)
    # the client's photos of the bathroom: the low corner is a tiled box (to the slim cabinet), the slope open over the vanity.
    # the client: "the wall above the sink doesnt incline across the whole wall. it goes up to around the sink area then changes angles
    # to be more straight": the box flat-topped at its photo's height, the slope from its top edge at the roof's pitch to the ceiling (by
    # the sink), then the wall straight up to the door end (the room is full height there)
    # the client: "a large incline wall that covers most the sink area ... it actually cuts off and becomes straight again"; v82, their
    # photo from the door: a short straight rise over the tiles, the slope at the roof's pitch to the beam at the dormer's front, then
    # straight up (the beam's face, upper_ceilings) to the ceiling by the door
    B = D.BATH; xa, xb, zb_, hb = B["strip_x"], WIDTH, B["box_z"], B["slope_y0"]
    zr = RO["n"] + (y + hb + 2 - ROOF_B) / KB                      # where the roof's underside is the box's height
    box_ = [(BACK, y), (BACK, min(y + hb, under_back(BACK) - 2))] + ([(zr, y + hb)] if zr > BACK else []) + [(zb_, y + hb), (zb_, y)]
    o.prism("eaves", "x", xa, xb, box_)                            # under the roof (the steeper slope showed it outside)
    yb_ = y + B["beam_y"]
    o.prism("ceiling", "x", xa, xb, [(zb_, y + hb), (DORMER_BACK, yb_), (DORMER_BACK, yb_ + 2), (zb_, y + hb + 2)])   # to the beam's underside


def roof(o):
    """The tiled roof: the long back slope (over the living room's window), the front slope, the gable at the east end, the party wall's
    top at the west, the flat-roofed dormer over the bathroom and bedroom 2 (the client), fascias and gutters."""
    t = D.ROOF["t"] / math.cos(math.radians(D.ROOF["pitch"]))      # the tiles' depth, upright, on the front slope
    tb = D.ROOF["t"] / math.cos(math.atan(KB))                     # and on the steeper back slope
    ov = D.ROOF["overhang"]
    xe, xw = RO["e"] - D.ROOF["verge"], RO["w"]
    zb, zf = RO["n"] - ov, RO["s"] + ov
    back = lambda z0, z1: [(z0, under_back(z0)), (z1, under_back(z1)), (z1, under_back(z1) + tb), (z0, under_back(z0) + tb)]
    o.prism("tile", "x", xe, DM["x"][0], back(zb, RIDGE_Z))
    o.prism("tile", "x", DM["x"][1], xw, back(zb, RIDGE_Z))
    o.prism("tile", "x", DM["x"][0], DM["x"][1], back(zb, DM["face"]))
    o.prism("tile", "x", DM["x"][0], DM["x"][1], back(DORMER_BACK, RIDGE_Z))
    o.prism("tile", "x", xe, xw, [(RIDGE_Z, RIDGE_Y), (zf, under_front(zf)), (zf, under_front(zf) + t), (RIDGE_Z, RIDGE_Y + t)])
    o.box("ridge", xe, RIDGE_Y + t - 4, RIDGE_Z - 9, xw, RIDGE_Y + t + 6, RIDGE_Z + 9)
    y1 = FLOOR_Y["first"]                                          # over the end walls, inside the back and front walls (no shared faces)
    gable = [(BACK - 10, y1), (BACK - 10, ROOF_B), (RO["n"], ROOF_B), (RIDGE_Z, RIDGE_Y), (RO["s"], ROOF_E), (FRONT + 10, ROOF_E), (FRONT + 10, y1)]
    o.prism("brick", "x", RO["e"], RO["e"] + T_OUT - 10, gable)
    o.prism("paint", "x", RO["e"] + T_OUT - 10, 0.0, gable)
    o.prism("paint", "x", WIDTH, WIDTH + 2, gable)                 # plaster on our side (the office's wall showed brick)
    o.prism("party", "x", WIDTH + 2, RO["w"], gable)
    for z, y, s in ((zb, under_back(zb), -1), (zf, under_front(zf), 1)):         # fascias and gutters
        o.box("upvc", xe, y - 18, z, xw, y + 2, z + s * 2.5)
        o.box("upvc", xe, y - 16, z + s * 2.5, xw, y - 6, z + s * 12)
    # the dormer: its face with the two windows (tile-hung round them), its cheeks, the flat roof and its white fascia
    yf, x0, x1 = FLOOR_Y["first"], DM["x"][0], DM["x"][1]
    zo, zi = DM["face"], DM["face"] + DM["t"]
    base = under_back(zo)
    ops = [op for op in D.OPENINGS if op.get("dormer")]
    holes = [(op["x"][0], op["x"][1], yf + op["sill"], yf + op["head"]) for op in ops]
    wall(o, "hung", "x", zo, zi - 3, x0, x1, base, DM["top"], holes)
    wall(o, "paint", "x", zi - 3, zi, x0 + DM["t"], x1 - DM["t"], base, DM["top"], holes)   # plaster inside (the room showed the hung tiles); V1.47: between the cheeks (its ends showed as a white strip on the cladding outside)
    o.box("paint", x0, yf - SLAB, BACK, x1, base + 2, zi)            # under the dormer's face, down to the floor (no gap to the roof)
    for op in ops:
        o.item(op["id"], *WINDOW_NAMES.get(op["id"], (op["id"], "")), kind="window", src=op["src"], data=("OPENINGS", op["id"]), axis="x")
        window(o, "n", op["x"][0], op["x"][1], yf + op["sill"], yf + op["head"], op["design"], zo, True, "glass_frost" if op.get("frosted") else "glass")
        o.box("frame_out", op["x"][0] - 3, yf + op["sill"] - 4, zo - 5, op["x"][1] + 3, yf + op["sill"] + 0.6, zo + 4)
    o.end()
    for xa, xb in ((x0, x0 + DM["t"]), (x1 - DM["t"], x1)):
        o.prism("hung", "x", xa, xb, [(zo, base), (zo, DM["top"]), (DORMER_BACK, DM["top"])])
        xi = xb if xa == x0 else xa - 1                              # plaster on the side the room sees
        if xa == x0:
            # N411 (Emma: "fix the odd colour overlaps here in bed 2"): the cheek's plaster down to the slope's underside (3 below its
            # line: the slope's white end showed as a strip along it) and, by the alcove, on down to the floor (the slot to the closed-off
            # corner's face showed the tiles' underside as a dark line by the desk's end)
            bz = D.BED2["block_z"]
            o.prism("paint", "x", D.BED2["block_x"], xi + 1, [(zi, yf), (zi, DM["top"] - 0.5), (DORMER_BACK, DM["top"] - 0.5), (DORMER_BACK, DM["top"] - 3),
                                               (ZC_BACK, under_back(ZC_BACK) - 1.5), (bz, under_back(bz) - 1.5), (bz, yf)])   # inside only; N450: from the closed-off corner's face, the slot to it filled (Emma's picture)
        else:                                                      # the client: by the toilet the wall goes up from the tiled box
            B = D.BATH; hb = yf + B["box_h"]                         # straight; over the box's front it slopes first (v82: to the beam)
            vz0 = vent_z()[0]; yb_ = yf + vent_y()                 # N690: and on under the box to the slope's top (the roof's timbers showed there)
            o.prism("paint", "x", xi, xi + 1, [(zi, hb), (zi, yf + CEIL), (vz0, yf + CEIL), (vz0, yb_), (DORMER_BACK, yb_), (B["box_z"], yf + B["slope_y0"]), (B["box_z"], hb)])   # 17 Dec: up to the full-height ceiling, to the vent's box
    # the client: "improve the roof top there": the flat roof falls 4 to the front (GRP on a deck), a slim white fascia with a grey
    # drip trim along its top, the white soffit under it, a gutter along the front into a downpipe onto the main roof, lead where the
    # flat roof meets the slope
    tp, rt = DM["top"], DM["roof_t"]
    o.prism("felt", "x", x0 - 4.5, x1 + 4.5, [(zo - 8, tp), (DORMER_BACK - 1, tp), (DORMER_BACK - 1, tp + rt), (zo - 8, tp + rt - 4)])
    o.box("upvc", x0 - 6, tp - 4, zo - 10, x1 + 6, tp + rt - 4, zo - 8)                 # the fascia, 15 high
    o.box("upvc", x0 - 6, tp - 4, zo - 8, x1 + 6, tp - 3, zo)                            # the soffit back to the face
    o.box("trim", x0 - 7, tp + rt - 4, zo - 11, x1 + 7, tp + rt - 1, zo - 6)            # the drip trim
    for xa in (x0 - 6, x1 + 3):
        o.box("upvc", xa, tp - 4, zo - 8, xa + 3, tp + rt - 4 + 4 * (zo - 8 - min(zo - 8, DORMER_BACK - 0.5)) / (DORMER_BACK - zo), DORMER_BACK - 0.5)
        o.prism("trim", "x", xa - 1, xa + 4, [(zo - 8, tp + rt - 4), (DORMER_BACK - 0.5, tp + rt), (DORMER_BACK - 0.5, tp + rt + 3), (zo - 8, tp + rt - 1)])
    o.box("gutter", x0 - 6, tp - 4, zo - 20, x1 + 6, tp + 4, zo - 10.5)                  # the gutter, its downpipe at the bathroom's end
    zp = zo - 16
    o.box("gutter", x1 - 2, under_back(zp) + D.ROOF["t"] / math.cos(math.atan(KB)) - 2, zp - 3, x1 + 4, tp - 4, zp + 3)
    o.prism("lead", "x", x0 - 4.5, x1 + 4.5, [(DORMER_BACK - 1, tp + rt), (DORMER_BACK - 1, tp + rt + 1.2),
            (DORMER_BACK + 20, under_back(DORMER_BACK + 20) + D.ROOF["t"] / math.cos(math.atan(KB)) + 1.2), (DORMER_BACK + 20, under_back(DORMER_BACK + 20) + D.ROOF["t"] / math.cos(math.atan(KB)))])
    # the downpipes: the back's at the west corner (the photo), the front's on the party line
    o.box("upvc", WIDTH - 12, FLOOR_Y["lower"], RO["n"] - 9, WIDTH - 5, under_back(zb) - 6, RO["n"] - 2)
    o.box("upvc", WIDTH + 2, D.LEVELS["drive"], RO["s"] + 2, WIDTH + 9, ROOF_E - 6, RO["s"] + 9)


def surround(o, x0, x1, zf, s, foot):
    """The porch's white surround on the front face zf (s: its outward way): two pilasters, the frieze over the opening and the
    pediment (V2.75, N21: the front photo's proportions, survey_data.PORCH["surround"])."""
    P = D.PORCH["surround"]; w, hd, tp, ap = P["pil"], P["head"], P["top"], P["apex"]
    za, zb = sorted((zf, zf + s * 16)); zc, zd = sorted((zf, zf + s * 22))
    for xa in (x0 - 2 - w, x1 + 2):
        o.box("upvc", xa, foot, za, xa + w, hd, zb)
    o.box("upvc", x0 - w - 8, hd, zc, x1 + w + 8, tp, zd)
    o.prism("upvc", "z", zc, zd, [(x0 - w - 12, tp), (x1 + w + 12, tp), ((x0 + x1) / 2, ap)])


def front_garden(o):
    """N634 (Emma, 28 Dec 2026: "add more of my gardens details, including the front garden"; the front photo, HOUSE.md): the low red-brick
    wall, with a pier at each end, along the front lawn's far side (the neighbour's paved front beyond).
    The young tree and the shrubs along the pavement are PLANTS."""
    dr, zs, x0, x1 = D.LEVELS["drive"], RO["s"], RO["e"], RO["w"]
    o.box("brick", x1 - 22, dr - 1, zs, x1 - 4, dr + 52, zs + 548)
    for z in (zs + 2, zs + 514):                                                       # a brick pier at each end (the street view)
        o.box("brick", x1 - 28, dr - 1, z, x1 + 2, dr + 72, z + 32)
    # no fence between the drive and the right-hand neighbour (the client, 28 Dec 2026: there is none)


def porch(o):
    """The front door's surround (the front photo): two pilasters, a white pediment, the red step. v65, the client: "there's a step
    before the front door and 2 cupboards, one left and right, then front door ahead": the open porch, a bin cupboard each side with a
    white door into the porch, the white front door ahead (two small panes high up, as the photo's), the bins inside."""
    op = next(p for p in D.OPENINGS if p["id"] == "front_door")
    x0, x1 = op["x"]; zf = RO["s"]
    surround(o, x0, x1, zf, 1, 0.0)
    o.box("quarry", x0 - 22, D.LEVELS["drive"] - 1.5, zf, x1 + 22, 0, zf + 34)           # the step (v66: its foot in the lawn, no gap)
    o.box("quarry", x0 + 0.3, -1.5, FRONT - 0.5, x1 - 0.3, 0.4, zf + 0.5)                             # the threshold through the wall
    gar = next(p for p in D.OPENINGS if p["id"] == "garage_door")
    o.box("soldier", gar["x"][0] - 14, gar["head"] + 0.4, zf - 0.5, gar["x"][1] + 14, gar["head"] + 22, zf + 1.2)
    ds = {d["id"]: d for d in doors("ground")}
    for did, side in (("store_w", -1), ("store_e", 1)):                                  # the cupboards' doors, white
        # the client: "bin cupboards outside open from the outside side, so doorhandle on left on left door and right on the right
        # door": hinged at the house end, the handle at the street end, each opening into the porch (tap it)
        d = ds[did]; x = d["line"]; H = hang("ground", d, 1.5)
        p = o.part("door." + did, H["pivot"], "y", H["angle"], label=DOOR_NAMES[did][0])
        p.box("bin_door", x - 1.5, 0.5, d["a"] + 1, x + 1.5, D.DOOR_H - 1, d["b"] - 1)   # N419: plain wood (the client, 18 Dec: "just wood with a metal handle for now"), the handle chrome
        p.box("chrome", x + side * 1.5, 98, d["b"] - 14, x + side * 4, 101, d["b"] - 6)
        hinges(p, "z", d["a"] + 1.2, x - 1.5, x + 1.5, 0)
    d = ds["hall_porch"]; z = d["line"]                                                  # the front door, ahead
    H = hang("ground", d, 2.9)                                                           # on its hinge, opening into the hall (tap it)
    O_, o = o, o.part("door.hall_porch", H["pivot"], "y", H["angle"], label=DOOR_NAMES["hall_porch"][0])
    # V1.14b (QUALITY_PLAN Q6, the client's photo_hall_to_front_door_30oct): white to the porch, cream to the hall, two small lights high
    # up through it (they were on its porch face only), below them four raised panels on the hall side, a brass letterbox both sides, a
    # lever handle each side
    a0, a1, H_, w = d["a"] + 1, d["b"] - 1, D.DOOR_H - 1, d["b"] - d["a"]
    gl = [(d["a"] + 12, d["a"] + w / 2 - 4), (d["a"] + w / 2 + 4, d["b"] - 12)]; g0, g1 = D.DOOR_H - 50, D.DOOR_H - 22
    o.box("door_out", a0, 0.5, z - 2.0, a1, g0, z + 2.2)                                  # the leaf round its two lights (V2.38: its
    o.box("door_out", a0, g1, z - 2.0, a1, H_, z + 2.2)                                   # colour the porch side's, F12)
    for xa, xb in ((a0, gl[0][0]), (gl[0][1], gl[1][0]), (gl[1][1], a1)):
        o.box("door_out", xa, g0, z - 2.0, xb, g1, z + 2.2)
    for xa, xb in gl:
        o.box("glass", xa, g0, z - 0.3, xb, g1, z + 0.3)
    o.box("door_cream", a0, 0.5, z - 2.2, a1, g0, z - 2.0)                                # its hall face, cream
    o.box("door_cream", a0, g1, z - 2.2, a1, H_, z - 2.0)
    for xa, xb in ((a0, gl[0][0]), (gl[0][1], gl[1][0]), (gl[1][1], a1)):
        o.box("door_cream", xa, g0, z - 2.2, xb, g1, z - 2.0)
    for xa, xb in gl:                                                                     # the panels: two tall, two short
        for ya, yb in ((g0 - 72, g0 - 8), (12, g0 - 84)):
            o.box("door_cream", xa + 3, ya, z - 2.9, xb - 3, yb, z - 2.2)   # clear of the handle's plate
    for xa, xb in gl:                                                                     # N392b: the same four panels raised on its porch face
        for ya, yb in ((g0 - 72, g0 - 8), (12, g0 - 84)):
            o.box("door_out", xa + 3, ya, z + 2.2, xb - 3, yb, z + 2.9)
    for zz, k in ((z + 2.2, 1), (z - 2.2, -1)):                                           # the letterbox and the lever, each side
        o.box("brass", (d["a"] + d["b"]) / 2 - 14, 66, min(zz, zz + k * 1.0), (d["a"] + d["b"]) / 2 + 14, 71, max(zz, zz + k * 1.0))   # in the rail between the panels
        o.box("brass", d["a"] + 10, 98, min(zz, zz + k * 2.0), d["a"] + 14, 112, max(zz, zz + k * 2.0))   # the lever at the a end (on the right from outside)
        o.box("brass", d["a"] + 10, 106, min(zz + k * 2.0, zz + k * 5.0), d["a"] + 24, 108, max(zz + k * 2.0, zz + k * 5.0))
    hinges(o, "x", a1 + 0.6, z - 2.2, z + 2.2, 0)                                       # hinged at the b end
    o = O_
    P_, rs = D.PORCH, {r["id"]: r for r in rooms("ground")}
    e, wst = rs["front_store_e"], rs["front_store_w"]
    # the client: the garage side's cupboard "houses my electric box and my gas meter": both on its back wall
    Mt = D.METERS; ez = e["z0"] + 0.5
    el, ga = Mt["electric"], Mt["gas"]
    ex0 = e["x0"] + 1.8
    o.box("fitting", ex0, el["y"], ez, ex0 + el["w"], el["y"] + el["h"], ez + el["d"])                 # the electric meter box
    o.box("glass_dark", ex0 + 8, el["y"] + 30, ez + el["d"], ex0 + 22, el["y"] + 40, ez + el["d"] + 0.3)   # its meter's display
    o.box("steel", ex0 + el["w"] / 2 - 2, 0, ez + 2, ex0 + el["w"] / 2 + 2, el["y"], ez + 6)           # the cable down
    gx0 = e["x0"] + 3
    o.box("fitting", gx0, ga["y"], ez, gx0 + ga["w"], ga["y"] + ga["h"], ez + ga["d"])                 # the gas meter
    o.box("primrose", gx0 + ga["w"] / 2 - 1.2, ga["y"] + ga["h"], ez + 4, gx0 + ga["w"] / 2 + 1.2, el["y"] - 5, ez + 7)   # its pipe
    # the bins: the client's other cupboard is the bin cupboard
    # N830 (the client, 29 Dec: the left cupboard "fits a full size metal bin for black bins and some things beside it"): a galvanised
    # dustbin (E: 38 across, 62 high, a rolled rim, a lid) at the back, the two recycling boxes stacked in front, turned on end (E: 38 x 30)
    bx, bz = (wst["x0"] + wst["x1"]) / 2, wst["z0"] + 21.5
    o.lathe("steel", bx, 0.5, bz, [(0.0, 0.0), (18.5, 0.0), (19.0, 2.0), (19.0, 56.0), (19.6, 57.0), (19.6, 59.0), (18.0, 60.0), (17.0, 61.5), (2.0, 62.5), (2.0, 64.5), (0.0, 64.5)])
    for k in range(2):
        bb = P_["box"]; y0_ = 0.5 + k * bb["h"]
        o.box("recycle", wst["x0"] + 1.5, y0_, FRONT - 0.5 - 30, wst["x1"] - 1.5, y0_ + bb["h"] - 0.5, FRONT - 0.5)


def _house_shell(o, span, gcol, var=None):
    """One house of the terrace in our own coordinates (its inside end wall at x 0, as ours), as a simple solid building: the brick
    cross-section, the roof, the dormer, the porch, every window and door from survey_data.OPENINGS, its front and back gardens.
    span: its outside x range (an end house from its gable, -28; a middle one from the party wall's middle, -15; to the next, 482).
    var (N271: next door no longer our clones): its front door's colour, nets in its windows, its porch open or glazed in."""
    x0, x1 = span
    var = var or {}
    t = D.ROOF["t"] / math.cos(math.radians(D.ROOF["pitch"]))
    tb = D.ROOF["t"] / math.cos(math.atan(KB))                    # the steeper back slope
    prof = [(RO["n"], D.LEVELS["lawn"] - 15), (RO["n"], ROOF_B), (RIDGE_Z, RIDGE_Y), (RO["s"], ROOF_E), (RO["s"], D.LEVELS["drive"] - 6)]   # into the ground
    zb, zf = RO["n"] - D.ROOF["overhang"], RO["s"] + D.ROOF["overhang"]
    o.prism("brick", "x", x0, x1, prof)
    o.prism("tile", "x", x0, x1, [(zb, under_back(zb)), (RIDGE_Z, RIDGE_Y), (RIDGE_Z, RIDGE_Y + tb), (zb, under_back(zb) + tb)])
    o.prism("tile", "x", x0, x1, [(RIDGE_Z, RIDGE_Y), (zf, under_front(zf)), (zf, under_front(zf) + t), (RIDGE_Z, RIDGE_Y + t)])
    o.box("ridge", x0, RIDGE_Y + t - 4, RIDGE_Z - 9, x1, RIDGE_Y + t + 6, RIDGE_Z + 9)
    for z, y, s in ((zb, under_back(zb), -1), (zf, under_front(zf), 1)):
        o.box("upvc", x0, y - 18, z, x1, y + 2, z + s * 2.5)
    d0, d1 = DM["x"]                                              # the dormer at the back, as ours
    o.box("hung", d0, under_back(DM["face"]), DM["face"], d1, DM["top"], DORMER_BACK - 40)
    o.box("felt", d0 - 6, DM["top"], DM["face"] - 8, d1 + 6, DM["top"] + DM["roof_t"], DORMER_BACK)
    for op in D.OPENINGS:                   # on the face of a solid building: frames just proud, dark panes behind them
        fy = FLOOR_Y[op["floor"]]
        xa, xb, ya, yb = op["x"][0], op["x"][1], fy + op["sill"], fy + op["head"]
        if op.get("dormer"):
            o.box("pane", xa + 1, ya + 1, DM["face"] - 0.6, xb - 1, yb - 1, DM["face"] - 0.2)
            window(o, "n", xa, xb, ya, yb, "casement", DM["face"] - 6)
            continue
        s = -1 if op["side"] == "n" else 1
        face = (RO["n"] if s < 0 else RO["s"]) + s * 6
        pz = face - s * 6
        if op["design"] == "garage":
            o.box(gcol, xa, ya, pz, xb, yb, pz + s * 2)
            for k_ in range(1, 8):
                yy = ya + (yb - ya) * k_ / 8; o.box("rib", xa, yy - 1.0, pz + s * 2, xb, yy + 1.0, pz + s * 3.2)   # N677: ribs you can see
        elif op["design"] == "porch":                     # the open porch as ours: dark inside, the door set back, a step
            dr = D.LEVELS["drive"]
            o.box("porch_in", xa, ya, pz, xb, min(yb, D.PORCH["surround"]["head"]), pz + s * 0.6)   # to the frieze
            o.box(var.get("door", "upvc"), xa + 14, ya, pz + s * 0.6, xb - 14, yb - 8, pz + s * 1.2)
            surround(o, xa, xb, pz, s, dr)
            if var.get("porch") == "glazed":              # N271: its porch glazed in, a white frame and a door across the front
                o.box("pane", xa + 2, ya + 2, pz + s * 1.8, xb - 2, min(yb, D.PORCH["surround"]["head"]) - 2, pz + s * 2.2)
                for xx in (xa, (xa + xb) / 2 - 2, xb - 4):
                    o.box("frame_out", xx, ya, pz + s * 1.6, xx + 4, min(yb, D.PORCH["surround"]["head"]), pz + s * 2.6)
                o.box("frame_out", xa, ya, pz + s * 1.6, xb, ya + 30, pz + s * 2.6)
            o.box("quarry", xa - 22, dr - 5.5, pz + s * 0.3, xb + 22, ya, pz + s * 34)
        else:
            nets = var.get("nets") and op["kind"] == "window"   # N271: nets over the lower part of its windows
            o.box("pane", xa + 1, (ya + yb) / 2 if nets else ya + 1, pz + s * 0.2, xb - 1, yb - 1, pz + s * 0.6)
            if nets:
                o.box("curtain", xa + 1, ya + 1, pz + s * 0.2, xb - 1, (ya + yb) / 2, pz + s * 0.6)
            window(o, op["side"], xa, xb, ya, yb, "bars" if op["design"] in ("living", "glazed") else op["design"], face)
            soldier(o, xa, xb, yb, pz, s)
    gx = (30.0, 270.0)                                            # its drive, front lawn, the pavement and road, its back lawn and fence
    dr = D.LEVELS["drive"]                                         # every layer from one base, side by side (no shared planes)
    o.box("concrete", gx[0], dr - 6, RO["s"], gx[1], dr, RO["s"] + 550)
    o.box("lawn", x0, dr - 6, RO["s"], gx[0], dr - 1, RO["s"] + 550)
    o.box("lawn", gx[1], dr - 6, RO["s"], x1, dr - 1, RO["s"] + 550)
    o.box("earth", x0, -275, RO["s"], x1, dr - 6, RO["s"] + 1250)
    o.box("paving", x0, dr - 6, RO["s"] + 550, x1, dr + 1, RO["s"] + 750)
    o.box("road", x0, dr - 6, RO["s"] + 750, x1, dr - 2, RO["s"] + 1250)
    o.box("lawn", x0, D.LEVELS["lawn"] - 3, RO["n"] - 2500, x1, D.LEVELS["lawn"] - 1, RO["n"])
    o.box("fence", x1 - 2, D.LEVELS["lawn"], RO["n"] - 2500, x1 + 2, D.LEVELS["lawn"] + 180, RO["n"])
    o.box("fence", x0, D.LEVELS["lawn"], RO["n"] - 2504, x1, D.LEVELS["lawn"] + 180, RO["n"] - 2500)   # and its far one, 25 m out


def _copy(src, dst, M):
    """src's pieces into dst with x mapped by M (a shift, or a mirror)."""
    for m, lst in src.boxes.items():
        for b in lst:
            xa, xb = sorted((M(b[0]), M(b[3])))
            dst.box(m, xa, b[1], b[2], xb, b[4], b[5])
    for P in src.prisms:
        if P["axis"] == "x":
            a, b = sorted((M(P["a"]), M(P["b"])))
            dst.prism(P["m"], "x", a, b, P["pts"])
        else:
            dst.prism(P["m"], "z", P["a"], P["b"], [(M(u), v) for u, v in P["pts"]])


def street(o):
    """The houses round ours (the photos and the client), simple solid buildings so it sits in its street: the terrace running on to the
    west, as ours (next door's garage blue, then black); v64, the client: "Houses on the right of the alley are just mirrors of the
    design of my house ie garage left door right, living room leads to the left": two mirrored houses past the alley, the first with
    its end wall to the alley. Each with its gardens. Shown only when the client switches Next door on."""
    W = WIDTH + 2 * D.WALLS["party"]
    P = D.WALLS["party"]
    VAR = (dict(door="door_navy", nets=True), dict(door="door_red", porch="glazed"), dict(door="door_sage", nets=True, porch="glazed"), dict())   # N271
    for k, gcol in ((1, "garage_blue"), (2, "garage_black")):           # west: shifted copies
        h = Out(); _house_shell(h, (-P, RO["w"]), gcol, VAR[k - 1])
        dx = RO["w"] + (k - 1) * W + P
        _copy(h, o, lambda x, dx=dx: dx + x)
    ax = -125.0                                                           # the alley's far side (its fence at -121)
    for k, (span, gcol) in enumerate((((-T_OUT, RO["w"]), "garage_white"), ((-P, RO["w"]), "garage_blue"))):
        h = Out(); _house_shell(h, span, gcol, VAR[2 + k])
        base = ax - T_OUT if k == 0 else ax - (RO["w"] + T_OUT) - P - (k - 1) * W   # the first's gable at the alley; the next shares its party wall
        _copy(h, o, lambda x, base=base: base - x)                       # mirrored: its x runs east


def _seat_frame(face, cx, cz):
    """a seat's own frame: f forward (the way its sitter faces), s to its side; to the house's (x, z)"""
    fx, fz = {"+x": (1, 0), "-x": (-1, 0), "+z": (0, 1), "-z": (0, -1)}[face]
    return lambda f, s: (cx + f * fx - s * fz, cz + f * fz + s * fx)


def _back(o, m, face, cx, cz, prof, w, sm=False):
    """a seat's back: its side outline [(f, y)] (f along its facing), w wide across; sm (N583): shaded smooth, its outline as it is"""
    to = _seat_frame(face, cx, cz)
    if face in ("+x", "-x"):
        o.prism(m, "z", cz - w / 2, cz + w / 2, [(to(f, 0)[0], yy) for f, yy in prof], sm=sm)
    else:
        o.prism(m, "x", cx - w / 2, cx + w / 2, [(to(f, 0)[1], yy) for f, yy in prof], sm=sm)


def desk_chair(o, cx, cz, y, face):
    """V1.14 (QUALITY_PLAN Q6): a swivel desk chair (E: a standard office chair, seat 46 high, 50 wide): a five-star base on castors, the
    gas lift, a padded seat, a curved back on its spine, arms. face: the way its sitter faces."""
    to = _seat_frame(face, cx, cz)
    star, dw = [], math.atan(2.5 / 32)
    for i in range(5):                                             # the base: five arms 5 wide, 32 out from a hub 6 round
        t = math.radians(90 + i * 72)
        for r, a in ((6, t - math.radians(30)), (32, t - dw), (32, t + dw), (6, t + math.radians(30))):
            star.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    o.prism("black", "y", y + 5, y + 8.5, star)
    for i in range(5):                                             # the castors
        t = math.radians(90 + i * 72)
        o.lathe("black", cx + 29 * math.cos(t), y, cz + 29 * math.sin(t), [(0, 0), (2.6, 0.4), (2.8, 2.6), (2.2, 5), (0, 5)])
    sy = y + 46
    o.lathe("black", cx, y + 8, cz, [(0, 0), (5.5, 0), (4.5, 4), (3.6, 14), (0, 14)])                   # the hub and shroud
    o.lathe("chrome", cx, y + 22, cz, [(0, 0), (2.4, 0), (2.4, sy - y - 28), (0, sy - y - 28)])           # the gas lift
    o.lathe("black", cx, sy - 6, cz, [(0, 0), (9, 0), (9, 1.5), (0, 1.5)])                                # the plate
    o.lathe("chair_cloth", cx, sy - 4.5, cz, [(0, 0), (22, 0), (25, 1.5), (26, 4.5), (25, 7.5), (22, 9), (0, 9)], 1.0, 0.96)   # the seat
    _back(o, "black", face, cx, cz, [(-24, sy + 2), (-19, sy + 2), (-16, sy + 14), (-21, sy + 14)], 8)  # the spine
    _back(o, "chair_cloth", face, cx, cz, [(-21, sy + 12), (-15, sy + 12), (-13, sy + 40), (-15, sy + 62), (-19, sy + 66), (-23, sy + 66), (-24, sy + 50), (-23, sy + 24)], 46, sm=True)   # the back, in woven cloth
    for sd in (-24, 24):                                           # the arms: a post and a pad
        (ax, az), (bx, bz) = to(-10, sd - 2), to(6, sd + 2)
        o.box("black", min(ax, bx), sy + 8, min(az, bz), max(ax, bx), sy + 11, max(az, bz))
        (px, pz), (qx, qz) = to(-8, sd - 1.2), to(-4, sd + 1.2)
        o.box("black", min(px, qx), sy, min(pz, qz), max(px, qx), sy + 8, max(pz, qz))


def bar_stool(o, cx, cz, y, face, seat=65.0):
    """V1.14 (Q6): the kitchen's bar stools as the client's photos (photo_kitchen_bar_boiler_30oct): a black bucket seat with a high curved
    back on a chrome pole, a foot ring, a round chrome base (E: a standard 65 high seat for a 90 counter)"""
    sy = y + seat
    o.lathe("chrome", cx, y, cz, [(0, 0), (21, 0), (21, 0.8), (16, 2.2), (4, 3), (0, 3)])               # the base
    o.lathe("chrome", cx, y + 3, cz, [(0, 0), (2.8, 0), (2.8, seat - 9), (0, seat - 9)])                  # the pole
    o.lathe("chrome", cx, y + 26, cz, [(15.5, 0), (17, 0), (17, 1.5), (15.5, 1.5), (15.5, 0)])            # the foot ring
    o.lathe("chrome", cx, sy - 6, cz, [(0, 0), (8, 0), (8, 2), (0, 2)])
    o.lathe("black", cx, sy - 4, cz, [(0, 0), (19, 0), (21, 2.5), (21.5, 5.5), (20.5, 6.5), (17, 5), (0, 4.5)], 1.0, 0.95)   # the bucket
    _back(o, "black", face, cx, cz, [(-21, sy + 1), (-17, sy + 1), (-15, sy + 18), (-16, sy + 34), (-19, sy + 37), (-22, sy + 36), (-23, sy + 20)], 40, sm=True)   # its back


def fridge_freezer(o, x0, x1, z0, z1, face, Y, mk=None):
    """The fridge-freezer, from the photos of 30 Oct: the freezer door below (to about 80), the cream grip strip between the doors (their
    handle), the fridge door above with the cream water dispenser left of its middle at about 98 to 126; the doors proud of the cabinet,
    a dark kick at the floor. In the kitchen's gap, or (N395) in the larder. at(): along the front (from x0 / z0), d out of the front (- in)"""
    def at(m, a0, a1, ya, yb, d0, d1):
        if face == "-z":
            o.box(m, x0 + a0, ya, z0 - d1, x0 + a1, yb, z0 - d0)
        elif face == "+z":
            o.box(m, x0 + a0, ya, z1 + d0, x0 + a1, yb, z1 + d1)
        else:
            o.box(m, x1 + d0, ya, z0 + a0, x1 + d1, yb, z0 + a1)
    W_ = (x1 - x0) if face != "+x" else (z1 - z0); dc = 0.42 * W_     # the dispenser's middle
    def dpart(ya, yb, name):    # N666: a door a part on its hinge (mk(face, name) gives it, the pivot at its low end), else fixed boxes
        t = mk(name, x0 + 1.2 if face != "+x" else z0 + 1.2, (ya + yb) / 2) if mk else None
        def put(m, a0, a1, y0_, y1_, d0, d1):
            if t is None:
                return at(m, a0, a1, y0_, y1_, d0, d1)
            if face == "-z":
                t.box(m, x0 + a0, y0_, z0 - d1, x0 + a1, y1_, z0 - d0)
            elif face == "+z":
                t.box(m, x0 + a0, y0_, z1 + d0, x0 + a1, y1_, z1 + d1)
            else:
                t.box(m, x1 + d0, y0_, z0 + a0, x1 + d1, y1_, z0 + a1)
        return put
    lin = 3.4 if mk else 2.4                                          # the cabinet stops short of the doors so their lining shows
    at("gloss", 1, W_ - 1, Y(2), Y(180), -59, -lin)                   # the cabinet
    at("black", 3, W_ - 3, Y(0), Y(2), -55, -4)                       # the kick and feet
    if mk:                                                            # the inside: a white lining and glass shelves, behind the doors' depth
        at("door_white", 1, W_ - 1, Y(2), Y(180), -lin, -2.4)
        for h in (22, 50, 105, 130, 155):
            at("glass", 3, W_ - 3, Y(h), Y(h + 0.8), -lin, -1.2)
    fz, fr = dpart(Y(2), Y(80), "The freezer door"), dpart(Y(85), Y(179.6), "The fridge door")
    fz("gloss", 1.2, W_ - 1.2, Y(2), Y(80), -2.4, 0)                  # the freezer door
    at("door_cream", 1.2, W_ - 1.2, Y(80.4), Y(84.6), -2.4, -1.2)     # the grip strip, set in
    fr("gloss", 1.2, W_ - 1.2, Y(85), Y(179.6), -2.4, 0)              # the fridge door
    fr("door_cream", dc - 7, dc + 7, Y(98), Y(126), 0, 0.4)           # the dispenser: its panel, the dark recess,
    fr("black", dc - 5, dc + 5, Y(102), Y(118), 0.4, 0.55)            # the paddle and the drip tray
    fr("door_cream", dc - 2, dc + 2, Y(108), Y(116), 0.55, 2.0)
    fr("door_cream", dc - 5, dc + 5, Y(98.6), Y(100), 0.4, 2.6)


DWASH_DEG = 90.0     # N666: the dishwasher door's drop (its sign checked on the page)


def kitchen(o):
    """v60: the kitchen as it is, from the client's photos (survey_data.KITCHEN): the L of units, the appliances, the worktop, the metro
    tiles, the wall units, the sink and tap, the breakfast bar and its chairs, the LED battens."""
    K, y0 = D.KITCHEN, FLOOR_Y["lower"]
    TOP, WT, DEEP, LEG = 90.0, 3.8, 60.0, 12.0
    Y = lambda h: y0 + h
    def piece(kind, run, a, b):
        # the box in house cm for a run: north (along x, at the back wall), east (along z, at x 0), south (along x, at the front wall)
        if run == "north":
            return (a, b, BACK, BACK + DEEP, "+z")
        if run == "east":
            return (0.0, DEEP, a, b, "+x")
        return (a, b, 36.2 - DEEP, 36.2, "-z")
    def front(face, x0, x1, z0, z1, ya, yb, m, inset=0.0, t=None):
        # a panel on a unit's front: face says which way it looks (t: the part it is on, else the house)
        t = t or o
        if face == "+z":
            t.box(m, x0 + inset, ya, z1, x1 - inset, yb, z1 + 1.8)
        elif face == "-z":
            t.box(m, x0 + inset, ya, z0 - 1.8, x1 - inset, yb, z0)
        else:
            t.box(m, x1, ya, z0 + inset, x1 + 1.8, yb, z1 - inset)
    def handle(face, x0, x1, z0, z1, y, along=None, t=None):
        t = t or o
        c = along if along is not None else ((x0 + x1) / 2 if face != "+x" else (z0 + z1) / 2)
        if face == "+z":                                           # the photos' black bar handles, rounded
            t.box("khandle", c - 0.8, y - 5, z1 + 1.8, c + 0.8, y + 5, z1 + 4.5)
        elif face == "-z":
            t.box("khandle", c - 0.8, y - 5, z0 - 4.5, c + 0.8, y + 5, z0 - 1.8)
        else:
            t.box("khandle", x1 + 1.8, y - 5, c - 0.8, x1 + 4.5, y + 5, c + 0.8)
    cab = [0]
    def cab_door(face, x0, x1, z0, z1, ya, yb, hy, m, inset, name, deg=95.0):
        """N656 (28 Dec: "any other unopening doors"): a cupboard door on its hinge at the low end of its front, a part like the room doors (tap it:
        the card's Open it, tap only, SHUT); the front and its handle on it. Its inside is the unit's hollow carcass (cab_hollow)."""
        cab[0] += 1
        if face == "+z":
            piv, ang = (x0 + inset, Y(0), z1 + 0.9), -deg
        elif face == "-z":
            piv, ang = (x0 + inset, Y(0), z0 - 0.9), deg
        else:
            piv, ang = (x1 + 0.9, Y(0), z0 + inset), deg
        pt = o.part(f"door.cab_{cab[0]}", piv, "y", ang, label=name)
        front(face, x0, x1, z0, z1, ya, yb, m, inset=inset, t=pt)
        far = (x1 - inset - 4) if face != "+x" else (z1 - inset - 4)
        handle(face, x0, x1, z0, z1, hy, along=far, t=pt)
    def cab_hollow(face, bx0, bx1, bz0, bz1, ya, yb, m, shelf=True):
        """a carcass with its inside: the sides, back, floor and top 1.8, a shelf; open to the front (face), so an open door shows a plain cupboard"""
        T = 1.8
        if face == "+x":     # front at x1, back at x0
            o.box(m, bx0, ya, bz0, bx0 + 1.5, yb, bz1)
            for za, zb in ((bz0, bz0 + T), (bz1 - T, bz1)):
                o.box(m, bx0 + 1.5, ya, za, bx1, yb, zb)
            ix0, ix1, iz0, iz1 = bx0 + 1.5, bx1, bz0 + T, bz1 - T
        elif face == "+z":   # front at z1, back at z0
            o.box(m, bx0, ya, bz0, bx1, yb, bz0 + 1.5)
            for xa, xb in ((bx0, bx0 + T), (bx1 - T, bx1)):
                o.box(m, xa, ya, bz0 + 1.5, xb, yb, bz1)
            ix0, ix1, iz0, iz1 = bx0 + T, bx1 - T, bz0 + 1.5, bz1
        else:                # "-z": front at z0, back at z1
            o.box(m, bx0, ya, bz1 - 1.5, bx1, yb, bz1)
            for xa, xb in ((bx0, bx0 + T), (bx1 - T, bx1)):
                o.box(m, xa, ya, bz0, xb, yb, bz1 - 1.5)
            ix0, ix1, iz0, iz1 = bx0 + T, bx1 - T, bz0, bz1 - 1.5
        o.box(m, ix0, ya, iz0, ix1, ya + T, iz1)
        o.box(m, ix0, yb - T, iz0, ix1, yb, iz1)
        if shelf:
            ys = (ya + yb) / 2; o.box(m, ix0, ys, iz0, ix1, ys + T, iz1)
    def unit(x0, x1, z0, z1, face, corner=False, pans=False, top=None, opens=False):
        # a unit: carcass on legs, a drawer over a door (or two doors), black T-handles; pans: three pan drawers (N395); top: where
        # the carcass stops (the sink unit's under the bowls, 17 Dec 2026: its top read as the bowls' floor 4 down)
        ctop = Y(top if top is not None else TOP - WT)
        if opens and not pans:      # N656: hollow under the drawer, solid over it (the drawer's box); its door opens
            cab_hollow(face, x0 + 0.5, x1 - 0.5, z0 + 1, z1 - 1, Y(LEG), Y(72) - 0.3, "gloss", shelf=top is None)
            o.box("gloss", x0 + 0.5, Y(72) - 0.3, z0 + 1, x1 - 0.5, ctop, z1 - 1)
        else:
            o.box("gloss", x0 + 0.5, Y(LEG), z0 + 1, x1 - 0.5, ctop, z1 - 1)
        for lx, lz in ((x0 + 5, z0 + 5), (x1 - 5, z0 + 5), (x0 + 5, z1 - 5), (x1 - 5, z1 - 5)):
            o.box("black", lx - 1.5, Y(0), lz - 1.5, lx + 1.5, Y(LEG), lz + 1.5)
        # N198/N559: a kickboard over the legs, its face flush with the doors' (the client, 27 Dec 2026: the plinth at the front of the unit)
        if face == "+z":
            o.box("kunit", x0 + 0.5, Y(0), z0 + 1, x1 - 0.5, Y(LEG), z1 + 1.8)
        elif face == "-z":
            o.box("kunit", x0 + 0.5, Y(0), z0 - 1.8, x1 - 0.5, Y(LEG), z1 - 1)
        else:
            o.box("kunit", x0 + 1, Y(0), z0 + 0.5, x1 + 1.8, Y(LEG), z1 - 0.5)
        if corner:
            return
        # N198: the door and the drawer as their own fronts, 1.8 proud with a 3 mm gap round each (a line drawn on one box before)
        cuts = (LEG, 42.0, 64.0, TOP - WT) if pans else (LEG, 72.0, TOP - WT)
        for ya, yb in zip(cuts, cuts[1:]):
            if opens and not pans and ya == LEG:
                cab_door(face, x0, x1, z0, z1, Y(ya + 0.3), Y(yb - 0.3), Y(62), "kunit", 0.8, "The kitchen cupboard door")
                continue
            front(face, x0, x1, z0, z1, Y(ya + 0.3), Y(yb - 0.3), "kunit", inset=0.8)
            handle(face, x0, x1, z0, z1, Y(yb - 7 if pans else 79 if yb > 80 else 62))
    o.item("kitchen.units", "The kitchen units and appliances", "kitchen", src="client's photos + standard sizes (E)", data=("KITCHEN",), measure=False)
    for run in ("north", "east", "south"):
        for kind, a, b in K[run]:
            x0, x1, z0, z1, face = piece(kind, run, a, b)
            if kind in ("fridge", "washer", "dishwasher", "cooker"):
                o.item("kitchen." + kind, {"fridge": "The fridge-freezer", "washer": "The washing machine", "dishwasher": "The dishwasher", "cooker": "The cooker"}[kind], "kitchen", kind="appliance", src="client's photos + E (standard size)", data=("KITCHEN", run), axis="x" if run != "east" else "z")
            else:
                o.item("kitchen.units", "The kitchen units and appliances", "kitchen")
            if kind == "fridge":
                def mkfr(name, along, ym, z0=z0):            # N666: a fridge door on its hinge at its low-x edge (the face looks north)
                    cab[0] += 1
                    return o.part(f"door.cab_{cab[0]}", (along, Y(0), z0 + 1.2), "y", 95.0, label=name)
                fridge_freezer(o, x0, x1, z0, z1, face, Y, mk=mkfr)
                continue
            if kind in ("washer", "dishwasher", "cooker"):
                col = {"washer": "black_app", "dishwasher": "gloss", "cooker": "black_app"}[kind]
                circ = lambda cx_, cy_, r_, n=28: [(cx_ + r_ * math.cos(i * 2 * math.pi / n), cy_ + r_ * math.sin(i * 2 * math.pi / n)) for i in range(n)]
                if kind == "dishwasher":    # N666: a drop-down door hinged at the foot, a white tub with two racks behind it
                    o.box("black", x0 + 0.5, Y(0), z0 + 1, x1 - 0.5, Y(6), z1 - 1)
                    o.box(col, x0 + 0.5, Y(6), z0 + 1, x1 - 0.5, Y(85), z1 - 3.6)
                    o.box("door_white", x0 + 3, Y(8), z1 - 3.6, x1 - 3, Y(83), z1 - 3.0)
                    for h in (28, 52):
                        o.box("chrome", x0 + 5, Y(h), z1 - 3.6, x1 - 5, Y(h + 0.6), z1 - 1.2)
                    cab[0] += 1
                    pd = o.part(f"door.cab_{cab[0]}", ((x0 + x1) / 2, Y(6), z1 - 2.3), "x", DWASH_DEG, label="The dishwasher door")
                    pd.box(col, x0 + 0.5, Y(6), z1 - 3.6, x1 - 0.5, Y(85), z1 - 1)
                    front(face, x0, x1, z0, z1, Y(78), Y(84), "gap", inset=3, t=pd)
                    continue
                o.box(col, x0 + 0.5, Y(0), z0 + 1, x1 - 0.5, Y(85 if kind != "cooker" else 90.5), z1 - 1)   # the hob just proud of the worktop
                if kind == "washer":                                   # N666: its round door (a chrome rim, the glass) on a hinge at its left, the drum behind
                    o.prism("chrome", "z", z1 - 1, z1 - 0.4, circ(x0 + 30, Y(42), 18.5))
                    o.prism("black", "z", z1 - 1, z1 - 0.2, circ(x0 + 30, Y(42), 15.5))
                    cab[0] += 1
                    pw = o.part(f"door.cab_{cab[0]}", (x0 + 10.5, Y(0), z1), "y", -95.0, label="The washing machine door")
                    pw.prism("chrome", "z", z1 - 1, z1 + 1.0, circ(x0 + 30, Y(42), 19.5))
                    pw.prism("glass_dark", "z", z1 + 1.0, z1 + 1.6, circ(x0 + 30, Y(42), 15.5))
                    o.prism("chrome", "z", z1 - 1, z1 + 2.2, circ(x0 + 47, Y(77), 3.2, 20))
                    o.box("gloss", x0 + 4, Y(73), z1 - 1, x0 + 24, Y(81), z1 + 0.6)
                if kind == "cooker":
                    front(face, x0, x1, z0, z1, Y(18), Y(62), "glass_dark", inset=6)
                    for i, (u, v) in enumerate(((0.3, 0.3), (0.7, 0.3), (0.3, 0.7), (0.7, 0.7))):   # the photos' four raised round hotplates
                        cx_, cz_ = x0 + (x1 - x0) * u, z0 + (z1 - z0) * v; rp = 7.2 if i % 3 else 9.0
                        o.lathe("chrome", cx_, Y(90.5), cz_, [(0, 0), (rp + 1.0, 0), (rp + 1.0, 0.5), (0, 0.5)])
                        o.lathe("ring", cx_, Y(90.5), cz_, [(0, 0), (rp, 0), (rp, 1.1), (rp - 0.6, 1.5), (0, 1.5)])
                    front(face, x0, x1, z0, z1, Y(72), Y(84), "glass_dark", inset=3)
                    if face == "+x":                                   # its knobs along the panel, the oven door's bar handle
                        for i in range(6):
                            kz = z0 + 7 + i * (z1 - z0 - 14) / 5
                            o.prism("black_app", "x", x1 + 1.8, x1 + 4.2, [(kz + 1.9 * math.cos(t * math.pi / 8), Y(78) + 1.9 * math.sin(t * math.pi / 8)) for t in range(16)])
                        o.box("chrome", x1 + 4, Y(63), z0 + 6, x1 + 5.4, Y(64.6), z1 - 6)
                        for hz in (z0 + 7, z1 - 8):
                            o.box("chrome", x1 + 1.8, Y(63.2), hz, x1 + 4, Y(64.4), hz + 1)
                continue
            sk = K["sink"]
            unit(x0, x1, z0, z1, face, corner=kind == "corner", opens=kind == "unit_dd",
                 top=TOP - sk["deep"] - 1.5 if run == "north" and x0 < sk["bowls"][-1][1] and sk["bowls"][0][0] < x1 else None)
    # the worktops (black speckled) and the sink
    o.item("kitchen.worktop", "The worktops and sink", "kitchen", src="client's photos + E", data=("KITCHEN", "sink"), axis="x")
    SK = K["sink"]; (fx0, fx1), (bz0, bz1), bd = SK["x"], SK["bowl_z"], SK["deep"]
    (b1a, b1b), (b2a, b2b) = SK["bowls"]
    nx1 = max(b for _, _, b in K["north"])
    o.box("worktop", 0, Y(TOP - WT), BACK, b1a, Y(TOP), BACK + DEEP + 2)            # the run's worktop round the bowls' cut-out
    o.box("worktop", b2b, Y(TOP - WT), BACK, nx1, Y(TOP), BACK + DEEP + 2)
    o.box("worktop", b1a, Y(TOP - WT), BACK, b2b, Y(TOP), BACK + bz0)
    o.box("worktop", b1a, Y(TOP - WT), BACK + bz1, b2b, Y(TOP), BACK + DEEP + 2)
    o.box("worktop", 0, Y(TOP - WT), BACK, DEEP + 2, Y(TOP), 36.2)
    o.box("worktop", 0, Y(TOP - WT), 36.2 - DEEP - 2, 135, Y(TOP), 36.2)
    # the client (16 Dec 2026): "add my real double sink to the kitchen with the drainer and spray nozzle adjustable tap": an inset
    # stainless sink, its ribbed drainer over the washer (the photo's dish rack), the flange round them on the worktop; 17 Dec 2026:
    # "make left hand side sink half size. make sure both sinks visibly have a water bowl i can see": a 1.5-bowl sink, each bowl 18
    # deep in satin steel, rounded inside corners, its floor falling to the waste, a darker floor so the depth reads
    o.box("sink", fx0, Y(TOP), BACK + bz0 - 4, b1a, Y(TOP + 0.4), BACK + bz1 + 4)                   # the flange: the end, the back, the front
    o.box("sink", b1a, Y(TOP), BACK + bz0 - 4, b2b, Y(TOP + 0.4), BACK + bz0)
    o.box("sink", b1a, Y(TOP), BACK + bz1, b2b, Y(TOP + 0.4), BACK + bz1 + 4)
    o.box("sink", b1b, Y(TOP - bd), BACK + bz0, b2a, Y(TOP + 0.4), BACK + bz1)                       # the bridge between the bowls
    for xa, xb in SK["bowls"]:                                     # each bowl: its rim, its sides, rounded corners, its floor, the waste
        za, zb, R = BACK + bz0, BACK + bz1, 3.0
        for (x0_, x1_, z0_, z1_) in ((xa - 0.5, xb + 0.5, za - 0.5, za), (xa - 0.5, xb + 0.5, zb, zb + 0.5),
                                     (xa - 0.5, xa, za, zb), (xb, xb + 0.5, za, zb)):
            o.box("chrome", x0_, Y(TOP + 0.4), z0_, x1_, Y(TOP + 0.7), z1_)                      # the rolled rim, catching the light
        o.box("sink_bowl", xa, Y(TOP - bd), za, xa + 0.6, Y(TOP), zb)
        o.box("sink_bowl", xb - 0.6, Y(TOP - bd), za, xb, Y(TOP), zb)
        o.box("sink_bowl", xa, Y(TOP - bd), za, xb, Y(TOP), za + 0.6)
        o.box("sink_bowl", xa, Y(TOP - bd), zb - 0.6, xb, Y(TOP), zb)
        for cx_, cz_, sx_, sz_ in ((xa, za, 1, 1), (xb, za, -1, 1), (xa, zb, 1, -1), (xb, zb, -1, -1)):   # the corners' radius
            o.prism("sink_bowl", "y", Y(TOP - bd), Y(TOP), [(cx_ + sx_ * 0.6, cz_ + sz_ * 0.6), (cx_ + sx_ * R, cz_ + sz_ * 0.6),
                    (cx_ + sx_ * (0.6 + (R - 0.6) * 0.3), cz_ + sz_ * (0.6 + (R - 0.6) * 0.3)), (cx_ + sx_ * 0.6, cz_ + sz_ * R)])
        o.box("sink_floor", xa + 0.6, Y(TOP - bd), za + 0.6, xb - 0.6, Y(TOP - bd + 0.4), zb - 0.6)
        wx, wz = (xa + xb) / 2, (za + zb) / 2
        o.lathe("sink_floor", wx, Y(TOP - bd + 0.4), wz, [(0, 0), (1, 0), (1, 0.6), (0, 0.15)], (xb - xa) / 2 - 1.2, (zb - za) / 2 - 1.2)   # the fall to the waste
        o.lathe("chrome", wx, Y(TOP - bd + 0.4), wz, [(0, 0), (4.2, 0), (4.2, 0.25), (0, 0.35)])
        o.lathe("steel_dark", wx, Y(TOP - bd + 0.55), wz, [(0, 0), (2.4, 0), (2.4, 0.15), (0, 0.15)])
        o.box("steel_dark", wx - 2.5, Y(TOP - 4.5), za + 0.6, wx + 2.5, Y(TOP - 3.5), za + 0.7)   # the overflow slot on the back wall
    o.box("sink", b2b, Y(TOP), BACK + bz0 - 4, fx1, Y(TOP + 0.6), BACK + bz1 + 4)                   # the drainer, its ribs running to the bowl
    for k in range(7):
        zr = BACK + bz0 + 3 + k * (bz1 - bz0 - 6) / 6
        o.box("steel_dark", b2b + 3, Y(TOP + 0.6), zr - 0.4, fx1 - 4, Y(TOP + 0.75), zr + 0.4)
    # the tap: a spring pull-down mixer between the bowls, its spray head docked on the arm (pulls out, turns, spray or stream)
    o.item("kitchen.tap", "The pull-out spray tap", "kitchen", kind="fitting", src="client (16 Dec 2026) + E (a spring pull-down mixer, 45 tall, 22 reach)", measure=False)
    tx, tz = (b1b + b2a) / 2, BACK + bz0 - 2.2
    o.lathe("chrome", tx, Y(TOP + 0.4), tz, [(0, 0), (3.0, 0), (3.0, 1.2), (2.4, 2.0), (2.2, 14), (1.6, 15), (1.5, 18), (0, 18)])   # the body
    o.box("chrome", tx - 0.6, Y(TOP + 10), tz - 1.0, tx + 9.0, Y(TOP + 11.4), tz + 1.0)                                       # the mixer's lever
    for k in range(16):                                              # the spring up to the arm
        o.lathe("chrome", tx, Y(TOP + 17 + k * 1.45), tz, [(1.0, 0), (2.4, 0), (2.4, 0.7), (1.0, 0.7)])
    o.tube("chrome", "y", Y(TOP + 17), Y(TOP + 42), tx, tz, 0.8, 10)                                         # the hose inside it
    o.tube("chrome", "z", tz - 1.5, tz + 21.0, tx, Y(TOP + 42.5), 1.0, 10)                                    # the arm over to the bowl
    o.lathe("chrome", tx, Y(TOP + 39.5), tz + 21.0, [(0, 0), (2.4, 0), (2.4, 3.2), (1.6, 4.2), (0, 4.2)])     # the dock and the head
    o.lathe("chrome", tx, Y(TOP + 31.5), tz + 21.0, [(0, 0), (2.6, 0), (2.6, 8.0), (2.0, 8.4), (0, 8.4)])
    o.lathe("steel_dark", tx, Y(TOP + 31.3), tz + 21.0, [(0, 0), (2.2, 0), (2.2, 0.3), (0, 0.3)])             # its spray face
    o.box("steel_dark", tx - 0.5, Y(TOP + 36), tz + 23.5, tx + 0.5, Y(TOP + 38), tz + 23.7)                 # the spray / stream button
    o.item("kitchen.worktop", "The worktops and sink", "kitchen")
    # the metro tiles: worktop to the wall units on the east and front walls, to the ceiling behind the cooker
    o.item("kitchen.tiles", "The metro tiles", "kitchen", kind="finish", src="client's photos", measure=False)
    p_t = K["pipes"]["z"]
    o.box("metro", 0, Y(TOP), p_t[1] + 0.2, 0.8, Y(145), 36.2)   # 27 Dec (N602): on past the corner unit to the window wall, up to the pipes' boxing (was from the unit's front: a bare patch under the left cupboards)
    t0, t1 = K["tiles_to_ceiling"]
    o.box("metro", 0, Y(145), t0, 0.8, Y(CEIL), t1)
    o.box("metro", 0, Y(TOP), 35.4, 135, Y(145), 36.2)
    # the wall units, 30 deep, gloss doors with handles near the bottom
    o.item("kitchen.wall_units", "The wall cupboards", "kitchen", src="client (counted) + E", data=("KITCHEN", "wall_units"), measure=False)
    for a, b, n in K["wall_units"]["east"]:                         # each run's doors as the client counts them
        cab_hollow("+x", 0, 28.2, a, b, Y(145), Y(215), "gloss"); o.box("kunit", 0, Y(215), a, 32, Y(220), b)
        for i in range(n):                                          # N198: each door its own, 1.8 thick, a 3 mm gap round it; N656: on its hinge (tap it)
            cab_door("+x", 0, 28.2, a + (b - a) * i / n + 0.15, a + (b - a) * (i + 1) / n - 0.15, Y(145.3), Y(214.7), Y(152), "kunit", 0.0, "The wall cupboard door")
    for a, b, n in K["wall_units"]["south"]:
        cab_hollow("-z", a, b, 36.2 - 28.2, 36.2, Y(145), Y(215), "gloss"); o.box("kunit", a, Y(215), 36.2 - 32, b, Y(220), 36.2)
        for i in range(n):
            cab_door("-z", a + (b - a) * i / n + 0.15, a + (b - a) * (i + 1) / n - 0.15, 36.2 - 28.2, 36.2, Y(145.3), Y(214.7), Y(152), "kunit", 0.0, "The wall cupboard door")
    p_ = K["pipes"]                                                  # the pipes up the back corner, in the cupboards' 5 cm
    for i, dx in enumerate((0.0, 2.2)):
        o.box("pc_white", p_["x"][0] + dx, Y(TOP), p_["z"][0] + i * 1.2, p_["x"][0] + dx + 1.6, Y(CEIL), p_["z"][0] + i * 1.2 + 1.6)
    # N660 (the client, 28 Dec 2026): the clad box across the ceiling on the window wall, over the window, covering the pipes that go
    # across to the taps; it meets the pipes up the corner (E: 8 deep, 12 tall; N795: on over the back door to x 334, short of the boiler covers and the flue)
    o.item("kitchen.pipebox", "The clad pipe box over the window", "kitchen", kind="finish", src="client (28 Dec 2026) + E (8 × 12)", measure=False)
    o.box("ceiling", 0.0, Y(CEIL - 12.0), BACK, 334.0, Y(CEIL + 2.0), BACK + 8.0)   # N795 (her photo, 29 Dec): over the back door too, to the boiler covers' front
    o.item("kitchen.over_fridge", "The cupboard over the fridge", "kitchen", src="client (counted) + E", data=("KITCHEN", "wall_units"), measure=False)
    a, b = K["wall_units"]["over_fridge"]
    o.box("kunit", a, Y(185), 36.2 - 32, b, Y(220), 36.2)
    # the breakfast bar on chrome legs, two black chairs
    o.item("kitchen.bar", "The breakfast bar", "kitchen", src="client v73 + E", data=("KITCHEN", "bar"), axis="z")
    B = K["bar"]
    o.box("worktop", B["x"][0], Y(B["h"] - 3.8), B["z"][0], B["x"][1], Y(B["h"]), B["z"][1])
    for lx, lz in ((B["x"][0] + 8, B["z"][0] + 8), (B["x"][0] + 8, B["z"][1] - 8)):        # fixed to the wall, legs on the room side
        o.box("chrome", lx - 1.5, Y(0), lz - 1.5, lx + 1.5, Y(B["h"] - 3.8), lz + 1.5)
    o.box("chrome", B["x"][1] - 3, Y(B["h"] - 8), B["z"][0] + 10, B["x"][1], Y(B["h"] - 3.8), B["z"][1] - 10)   # the batten on the wall
    o.item("kitchen.bin", "The pedal bin", "kitchen", kind="decor", src="client's photo (25 Oct) + E (a 30 L pedal bin)", measure=False)
    o.lathe("bin_white", 215, Y(0), -42, [(0, 0), (12.5, 0), (13.2, 2), (14, 58), (14.2, 60), (0, 60)])           # by the fridge, its bag over the rim
    o.lathe("black", 215, Y(58.5), -42, [(13.6, 0), (14.7, 0), (14.7, 2.2), (13.6, 2.2)])
    o.lathe("bin_white", 215, Y(60.5), -42, [(0, 0), (14.4, 0), (14.4, 1.5), (13, 3.5), (0, 4.2)])
    o.box("chrome", 209, Y(1), -57.5, 221, Y(3), -55)                                                             # the pedal
    o.item("kitchen.roll", "The kitchen roll", "kitchen", kind="decor", src="client's photo (25 Oct) + E", measure=False)
    o.lathe("chrome", 118, Y(TOP), 21, [(0, 0), (7, 0), (7, 1), (0.6, 1.2), (0.6, 30), (1.2, 30.5), (0, 31)])     # on the worktop by the corner
    o.lathe("paper", 118, Y(TOP + 1.5), 21, [(2, 0), (5.8, 0), (6, 0.4), (6, 23.6), (5.8, 24), (2, 24)])
    # the white kettle on the side run by the corner, the black air fryer round the corner
    o.item("kitchen.kettle", "The kettle", "kitchen", kind="decor", src="client's photo (30 Oct) + E (a 1.7 L dome kettle, 23 tall)", measure=False)
    kx, kz = 28.0, -62.0
    o.lathe("black", kx, Y(TOP), kz, [(0, 0), (9.6, 0), (9.6, 1.6), (0, 1.6)])                                    # its base
    o.lathe("bin_white", kx, Y(TOP + 1.6), kz, [(0, 0), (9.2, 0), (9.6, 2), (9.4, 13), (7.6, 18.5), (4.2, 21), (0, 21.4)])   # the jug
    o.lathe("chrome", kx, Y(TOP + 22.6), kz, [(0, 0), (1.6, 0), (1.6, 0.9), (0, 1.4)])                             # the lid's knob
    o.box("bin_white", kx - 1.4, Y(TOP + 6), kz + 11.5, kx + 1.4, Y(TOP + 19.5), kz + 13.5)                       # the handle, a loop
    o.box("bin_white", kx - 1.4, Y(TOP + 17), kz + 7.5, kx + 1.4, Y(TOP + 19.5), kz + 11.5)
    o.box("bin_white", kx - 1.4, Y(TOP + 6), kz + 8.8, kx + 1.4, Y(TOP + 8), kz + 11.5)
    o.prism("bin_white", "x", kx - 1.8, kx + 1.8, [(kz - 8.6, TOP + y0 + 9), (kz - 13.5, TOP + y0 + 17.5), (kz - 12, TOP + y0 + 18), (kz - 7.5, TOP + y0 + 14)])   # the spout
    o.item("kitchen.airfryer", "The air fryer", "kitchen", kind="decor", src="client's photo (30 Oct) + E (a 4 L basket air fryer, 28 × 33 × 31)", measure=False)
    fx0, fz1 = 70.0, 33.0                                                                                          # against the tiles, its basket to the room
    o.box("black", fx0, Y(TOP + 1), fz1 - 33, fx0 + 28, Y(TOP + 31), fz1)
    o.box("glass_dark", fx0 + 3, Y(TOP + 23), fz1 - 33.2, fx0 + 25, Y(TOP + 29), fz1 - 32.9)                     # the control panel
    o.box("handle_black", fx0 + 9, Y(TOP + 9), fz1 - 37, fx0 + 19, Y(TOP + 13), fz1 - 33)                         # the basket's handle
    for xf in (fx0 + 3, fx0 + 25):                                                                                 # its feet
        o.box("black", xf - 1.5, Y(TOP), fz1 - 30, xf + 1.5, Y(TOP + 1), fz1 - 3)
    o.item("kitchen.boiler", "The boiler", "kitchen", kind="fitting", src="client's photo (30 Oct) + Alpha E-Tec Plus 712 × 440 × 268 (boilerguide.co.uk)", data=("KITCHEN", "boiler"), axis="z")
    bo = K["boiler"]; xw = B["x"][1]                                    # 16 Dec: hung flat on the wall over the bar, by the back corner
    (za, zb), (ya, yb), d = bo["z"], bo["y"], bo["d"]; zm, xf = (za + zb) / 2, xw - d
    fy = ya + 0.22 * (yb - ya)                                          # the line between the case and the fascia (the photo: a fifth up)
    o.rbar("fitting", "y", Y(fy + 0.6), Y(yb), xf, za, xw, zb, 1.6)     # the white case, its edges rounded
    o.box("gap", xf + 0.4, Y(fy), za + 0.4, xw - 0.4, Y(fy + 0.6), zb - 0.4)   # the shadow line under the case
    o.rbar("pc_white", "y", Y(ya + 1.5), Y(fy), xf + 1.2, za + 0.6, xw, zb - 0.6, 1.2)   # the fascia, a touch back and matt
    o.box("glass_dark", xf + 1.0, Y(fy - 4.5), zm - 7, xf + 1.2, Y(fy - 2.5), zm + 7)   # its display window
    o.box("gap", xf + 1.0, Y(fy - 9.5), zm - 3.5, xf + 1.2, Y(fy - 8.5), zm + 3.5)       # the badge
    o.box("pc_white", xf + 4, Y(ya), za + 3, xw, Y(ya + 1.5), zb - 3)  # the underside
    # the flue: up out of the top, an elbow, then across into the back wall (the photo), its collar on the wall
    fz, fyc, fr = za + 15, yb + 9.0, 5.0
    o.tube("fitting", "y", Y(yb), Y(fyc), xf + 13.4, fz, fr, 16)
    o.tube("fitting", "z", B["z"][0], fz + fr, xf + 13.4, Y(fyc), fr, 16)
    o.tube("fitting", "z", B["z"][0], B["z"][0] + 1.2, xf + 13.4, Y(fyc), fr + 2.2, 16)
    # the copper pipe up the wall on its left to the ceiling, the fused spur by the ceiling
    o.tube("copper", "y", Y(ya - 5), Y(CEIL), xw - 3, zb + 4, 1.1, 8)   # the gas, from the ceiling (her photo, 29 Dec), turning in under it
    o.tube("copper", "z", zb - 8, zb + 4, xw - 3, Y(ya - 5), 1.1, 8)
    o.tube("brass", "z", zb - 14, zb - 8, xw - 3, Y(ya - 5), 1.5, 8)                                  # its gas valve, the yellow lever
    o.box("primrose", xw - 9, Y(ya - 6), zb - 12, xw - 4.5, Y(ya - 4), zb - 10)
    o.box("bin_white", xw - 4, Y(CEIL - 22), zb + 6, xw, Y(CEIL - 13), zb + 14)
    # under it, the valves and pipes down to the bar (the photo: copper and brass)
    for k_, dz in enumerate((-15, -7, 1, 9, 15)):
        zc = zm + dz
        o.tube("copper", "y", Y(B["h"]), Y(ya), xw - 6, zc, 1.1, 8)     # down the wall to the bar's top, no further (the client, 29 Dec)
        o.tube("brass", "y", Y(ya - 14 - 4 * (k_ % 2)), Y(ya - 9 - 4 * (k_ % 2)), xw - 6, zc, 1.8, 8)
        o.box("handle_black", xw - 9.5, Y(ya - 12.5 - 4 * (k_ % 2)), zc - 0.6, xw - 7.5, Y(ya - 10.5 - 4 * (k_ % 2)), zc + 0.6)
    o.item("kitchen.radiator", "The kitchen radiator", "kitchen", kind="radiator", src="client's photo (30 Oct) + E", data=("KITCHEN", "radiator"), axis="z")
    r_ = K["radiator"]; radiator(o, "z", xw, -1, r_["z"][0], r_["z"][1], Y(r_["y"][0]), Y(r_["y"][1]))   # under the bar
    for n_, (cx_, cz_) in enumerate(K["chairs"]):                   # bar stools, as the photos (they were low chairs); N230: each its own piece
        o.item("kitchen.stool" + ("" if not n_ else str(n_ + 1)), "Bar stool %d" % (n_ + 1), "kitchen", src="client's photos (30 Oct) + E", measure=False, axis="z")
        bar_stool(o, cx_, cz_, Y(0), "+x")
    # the LED battens on the ceiling (the photo)
    o.item("kitchen.lights", "The LED battens", "kitchen", kind="light", src="client's photo", measure=False)
    for zc in D.BATTENS["z"]:
        o.box("led", D.BATTENS["x"][0], Y(CEIL - 5), zc - 3, D.BATTENS["x"][1], Y(CEIL - 1), zc + 3)
    kitchen_cooking(o, K, Y, TOP, DEEP, unit, front)


def kitchen_cooking(o, K, Y, TOP, DEEP, unit, front):
    """N395 (the client, 16 Dec 2026: "oven should have an option of current setup and improved gas hob and oven combo. i have a mid oven
    for inbetween a tall cabinet so its raised in the air too"): the cooking options, each its own piece (kopt.*), drawn off; the page
    shows the one picked (22_kitchen.js KIT_COOK). The units' layout stays: the tall housing in the fridge's gap is the one change."""
    O = K["options"]; (ca, cb), (fa, fb) = O["cooker_gap"], O["fridge_gap"]
    def knob(x, y, z, r=1.9):                                        # a round knob on a +x face
        o.prism("black_app", "x", x, x + 2.4, [(z + r * math.cos(t * math.pi / 8), y + r * math.sin(t * math.pi / 8)) for t in range(16)])
    def burners(cx, cz, rs, y):                                      # gas burners: the cap on its crown, cast-iron supports over each
        for (u, v), r in rs:
            bx, bz = cx + u, cz + v
            o.lathe("steel_dark", bx, y, bz, [(0, 0), (r + 1.2, 0), (r + 1.2, 0.8), (r, 1.4), (0, 1.4)])
            o.lathe("black", bx, y + 1.4, bz, [(0, 0), (r * 0.7, 0), (r * 0.7, 0.8), (0, 1.0)])
            for d in (-1, 1):                                        # its support: two bars each way, on four feet
                o.box("black", bx - r - 3, y + 2.4, bz + d * (r * 0.55) - 0.5, bx + r + 3, y + 3.4, bz + d * (r * 0.55) + 0.5)
                o.box("black", bx + d * (r * 0.55) - 0.5, y + 2.4, bz - r - 3, bx + d * (r * 0.55) + 0.5, y + 3.4, bz + r + 3)
    def zones(cx, cz, rs, y):                                        # an induction or ceramic top's zones: thin rings on the glass
        for (u, v), r in rs:
            o.lathe("steel_dark", cx + u, y, cz + v, [(r - 0.4, 0), (r, 0), (r, 0.25), (r - 0.4, 0.25)])
    def cooker50(iid, name, src, gas):
        # (b) a 50 cm freestanding cooker, twin cavity, black, in the cooker's gap: gas (Hotpoint HDG5GCB) or electric (Beko KDVC563AK)
        z0, z1, x1 = ca + 0.5, cb - 0.5, DEEP
        o.item(iid, name, "kitchen", kind="appliance", src=src, measure=False)
        o.box("black_app", 0.5, Y(0), z0, x1, Y(89), z1)
        o.box("black", x1 - 4, Y(0), z0 + 1, x1, Y(8), z1 - 1)                                    # the plinth, set in
        front("+x", 0, x1, z0, z1, Y(9), Y(52), "glass_dark", inset=3.5)                         # the main oven's door
        front("+x", 0, x1, z0, z1, Y(55), Y(77), "glass_dark", inset=3.5)                        # the grill's
        for hy in (49.5, 74.5):                                          # their bar handles on stand-offs
            o.box("chrome", x1 + 4, Y(hy), z0 + 6, x1 + 5.4, Y(hy + 1.4), z1 - 6)
            for hz in (z0 + 7, z1 - 8):
                o.box("chrome", x1 + 1.8, Y(hy + 0.2), hz, x1 + 4, Y(hy + 1.2), hz + 1)
        front("+x", 0, x1, z0, z1, Y(79), Y(89), "black", inset=1.5)                             # the panel, its knobs
        for i in range(5):
            knob(x1 + 1.8, Y(84), z0 + 7 + i * (z1 - z0 - 14) / 4)
        zm = (z0 + z1) / 2
        if gas:
            o.box("black", 0.5, Y(89), z0, x1, Y(90), z1)                                         # the hob's top, its burners
            burners(30, zm, [((-11, -11), 3.6), ((-11, 11), 4.6), ((11, -11), 4.6), ((11, 11), 3.0)], Y(90))
        else:
            o.box("glass_dark", 0.5, Y(89), z0, x1, Y(90), z1)                                    # the ceramic top, four zones
            zones(30, zm, [((-11, -11), 7.5), ((-11, 11), 9.0), ((11, -11), 9.0), ((11, 11), 6.5)], Y(90))
    cooker50("kopt.cook.gas50", "A 50 cm gas cooker", O["gas50"]["src"], True)
    cooker50("kopt.cook.elec50", "A 50 cm electric cooker", O["elec50"]["src"], False)
    # (c) her own built-in single oven raised in a tall housing in the fridge's gap, the fridge to the larder
    H = O["housing"]; zf0, zf1 = 36.2 - DEEP, 36.2
    o.item("kopt.cook.housing", "Your oven in a tall housing", "kitchen", kind="appliance", src=H["src"], measure=False)
    o.box("gloss", fa + 0.5, Y(12), zf0 + 1, fb - 0.5, Y(H["h"]), zf1)                        # the carcass, floor to the wall units' tops
    o.box("kunit", fa + 0.5, Y(0), zf0 - 1.8, fb - 0.5, Y(12), zf1 - 1)                     # its plinth, flush with the doors
    (oy0, oy1) = H["oven_y"]
    front("-z", fa, fb, zf0, zf1, Y(12.3), Y(oy0 - 0.3), "kunit", inset=0.8)                 # the cupboard under it
    o.box("khandle", (fa + fb) / 2 - 5, Y(oy0 - 8.8), zf0 - 4.5, (fa + fb) / 2 + 5, Y(oy0 - 7.2), zf0 - 1.8)
    front("-z", fa, fb, zf0, zf1, Y(oy1 + 0.3), Y(H["h"] - 0.3), "kunit", inset=0.8)         # the cupboard over it
    o.box("khandle", (fa + fb) / 2 - 5, Y(oy1 + 6.2), zf0 - 4.5, (fa + fb) / 2 + 5, Y(oy1 + 7.8), zf0 - 1.8)
    front("-z", fa, fb, zf0, zf1, Y(oy0), Y(oy1), "black_app", inset=0.6)                    # the oven: its fascia,
    o.box("glass_dark", fa + 4, Y(oy0 + 3), zf0 - 2.2, fb - 4, Y(oy1 - 10), zf0 - 1.8)       # the door's glass,
    o.box("glass_dark", (fa + fb) / 2 - 5, Y(oy1 - 6.5), zf0 - 2.2, (fa + fb) / 2 + 5, Y(oy1 - 3), zf0 - 1.8)   # the clock
    for kx in (fa + 8, fb - 8):                                      # two knobs
        o.prism("black", "z", zf0 - 4.0, zf0 - 1.8, [(kx + 1.8 * math.cos(t * math.pi / 8), Y(oy1 - 4.8) + 1.8 * math.sin(t * math.pi / 8)) for t in range(16)])
    o.box("chrome", fa + 6, Y(oy1 - 9), zf0 - 5.4, fb - 6, Y(oy1 - 7.6), zf0 - 4)            # the door's bar handle on stand-offs
    for hx in (fa + 7, fb - 8):
        o.box("chrome", hx, Y(oy1 - 8.8), zf0 - 4, hx + 1, Y(oy1 - 7.8), zf0 - 1.8)
    # and in the cooker's gap pan drawers, the hob over them (gas or induction), or the hob over the 70 unit beside it (N395, 18 Dec)
    o.item("kopt.cook.pans", "Pan drawers in the cooker's gap", "kitchen", src="E (a 50 pan-drawer base unit)", measure=False)
    unit(0.0, DEEP, ca, cb, "+x", pans=True)
    B = O["hob"]
    o.item("kopt.cook.hob.gas", "A gas hob", "kitchen", kind="appliance", src=B["src"], measure=False)
    hw, hd = B["w"], B["d"]; hz0, hx0 = (ca + cb - hw) / 2, 4.0
    o.box("black_app", hx0, Y(TOP), hz0, hx0 + hd, Y(TOP + 0.6), hz0 + hw)                   # the glass top
    burners(hx0 + hd / 2 - 3, (ca + cb) / 2, [((-9, -13), 3.6), ((-9, 13), 4.6), ((9, -13), 4.6), ((9, 13), 3.0)], Y(TOP + 0.6))
    for i in range(4):                                               # its knobs along the front
        kz = hz0 + 9 + i * (hw - 18) / 3
        o.lathe("black", hx0 + hd - 3.5, Y(TOP + 0.6), kz, [(0, 0), (1.9, 0), (1.9, 2.2), (0, 2.4)])
    # N790: the gas to it, new, drawn yellow so it reads apart from the boiler's pipes: from its supply over the back door, behind the units, to the gap
    G = D.KITCHEN_OPTS["gas"]; (tx, tz), gy, gw, gb, gr = G["tee"], Y(G["y"]), G["wall"], G["back"], G["r"]
    o.item("kopt.cook.gas.run", "The gas pipe from the boiler", "kitchen", kind="fitting", src=D.KITCHEN_OPTS["src"], measure=False)
    ty, hy, dx = Y(G["tee_y"]), Y(G["high"]), G["drop"]
    o.tube("brass", "y", ty - 1.5, ty + 1.5, tx, tz, 1.4, 8)                                     # the tee on the boiler's pipe,
    ux = G["up"]
    o.tube("primrose", "z", gb, tz, tx, ty, gr, 8)                                                 # back to the wall under any cover,
    o.tube("primrose", "x", ux, tx, gb, ty, gr, 8)                                                 # out past the cover's front,
    o.tube("primrose", "y", ty, hy, ux, gb, gr, 8)                                                 # up over the back door's head,
    o.tube("primrose", "x", dx, ux, gb, hy, gr, 8)                                                 # across,
    o.tube("primrose", "y", gy, hy, dx, gb, gr, 8)                                                 # down beside the window,
    o.tube("primrose", "x", gw, dx, gb, gy, gr, 8)                                                 # low behind the units,
    o.tube("primrose", "z", gb, G["riser"], gw, gy, gr, 8)                                         # along the east wall to the gap
    for top, iid, name in ((G["tap"], "kopt.cook.gas.cooker", "The cooker's bayonet tap"), (G["valve"], "kopt.cook.gas.hob", "The hob's valve under the worktop")):
        o.item(iid, name, "kitchen", kind="fitting", src=D.KITCHEN_OPTS["src"], measure=False)
        o.tube("primrose", "y", gy, Y(top), gw, G["riser"], gr, 8)
        o.box("brass", 0.6, Y(top - 2), G["riser"] - 2, gw + 2.5, Y(top + 2), G["riser"] + 2)   # the tap or valve, its yellow lever
        o.box("primrose", gw + 2.5, Y(top - 0.6), G["riser"] - 1, gw + 7, Y(top + 0.6), G["riser"] + 1)
    I = O["ind"]
    def induction(iid, name, z0_, z1_):                              # a plug-in induction hob, flush black glass, its touch strip
        o.item(iid, name, "kitchen", kind="appliance", src=I["src"], measure=False)
        zc, x0_ = (z0_ + z1_) / 2, 4.0
        o.box("glass_dark", x0_, Y(TOP), zc - I["w"] / 2, x0_ + I["d"], Y(TOP + 0.5), zc + I["w"] / 2)
        zones(x0_ + I["d"] / 2 - 3, zc, [((-9, -14), 7.0), ((-9, 14), 9.0), ((9, -14), 9.0), ((9, 14), 6.0)], Y(TOP + 0.5))
        o.box("steel_dark", x0_ + I["d"] - 6, Y(TOP + 0.5), zc - 18, x0_ + I["d"] - 3, Y(TOP + 0.75), zc + 18)
    induction("kopt.cook.hob.ind", "An induction hob", ca, cb)
    (ua, ub) = O["unit70"]
    induction("kopt.cook.hob.u70", "An induction hob over the 70 unit", ua, ub)
    o.box("steel", 22.0, Y(142), ua + 3, 31.0, Y(145), ua + 60)                              # the telescopic hood's visor under the cupboard
    o.box("black", 2.0, Y(144.4), ua + 3, 22.0, Y(145), ua + 60)                             # and its filter
    # the extractor over the cooker's gap: 60 wide on the tiles between the wall cupboards, ducted out through the outside wall behind
    V = O["hood"]; (va, vb), vy = V["z"], V["y"]; vm = (va + vb) / 2
    o.item("kopt.hood.chimney", "A chimney hood", "kitchen", kind="appliance", src=V["src"], measure=False)
    o.box("steel", 0.8, Y(vy), va + 0.5, 50.0, Y(vy + 5), vb - 0.5)                          # the canopy's lip, then its slope in steps
    for k, xd in enumerate((44.0, 36.0, 28.0)):
        o.box("steel", 0.8, Y(vy + 5 + k * 3), va + 0.5 + (50 - xd) / 4, xd, Y(vy + 8 + k * 3), vb - 0.5 - (50 - xd) / 4)
    o.box("steel", 0.8, Y(vy + 14), vm - 13, 26.0, Y(CEIL), vm + 13)                          # the chimney to the ceiling
    o.box("steel_dark", 6.0, Y(vy - 0.2), va + 4, 46.0, Y(vy), vb - 4)                       # its filters
    o.item("kopt.hood.glass", "An angled glass hood", "kitchen", kind="appliance", src=V["src"], measure=False)
    o.box("black", 0.8, Y(vy + 30), vm - 13, 24.0, Y(CEIL), vm + 13)                          # the chimney
    o.box("black", 0.8, Y(vy), va + 0.5, 22.0, Y(vy + 44), vb - 0.5)                          # the motor's box on the wall
    o.prism("glass_dark", "z", va + 0.5, vb - 0.5, [(22.0, Y(vy + 44)), (24.0, Y(vy + 44)), (50.0, Y(vy + 6)), (48.0, Y(vy + 4))])   # the glass, angled out
    o.box("steel_dark", 22.0, Y(vy), va + 3, 48.0, Y(vy + 0.4), vb - 3)                       # the filter under it
    # the fridge to the larder leaves its gap: a unit to match the run's and the worktop over it (when the oven doesn't take it)
    o.item("kopt.fridge.gap", "A unit where the fridge was", "kitchen", src=O["src_gap"], measure=False)
    unit(fa, fb, zf0, zf1, "-z")
    o.box("worktop", fa, Y(TOP - 3.8), zf0 - 2, fb, Y(TOP), zf1)


def kitchen_options(o):
    """N396, N397 (the client, 16 Dec 2026): the breakfast bar's replacements and the boiler's covers (survey_data.KITCHEN_OPTS), each its
    own piece `kopt.<group>.<choice>`, drawn here and hidden by the page till picked (22_kitopts.js), so the bake never sees them."""
    K, Q, y0 = D.KITCHEN, D.KITCHEN_OPTS, FLOOR_Y["lower"]
    Y = lambda h: y0 + h
    B, bo, src = K["bar"], K["boiler"], Q["src"]
    xw, (za, zb) = B["x"][1], B["z"]                                   # the bar's wall (x), its run (z)
    # slim: an oak counter 30 deep on black L brackets, over the radiator; the stools tucked under
    s = Q["slim"]
    o.item("kopt.bar.slim", "A slim oak counter", "kitchen", src=src, data=("KITCHEN_OPTS", "slim"), axis="z", measure=False)
    o.box("oak", xw - s["d"], Y(s["h"] - s["t"]), za, xw, Y(s["h"]), zb)
    for bz in s["brackets"]:
        o.box("black", xw - 1.5, Y(s["h"] - 22), bz - 1.2, xw, Y(s["h"] - s["t"]), bz + 1.2)
        o.box("black", xw - s["d"] + 4, Y(s["h"] - s["t"] - 1.5), bz - 1.2, xw, Y(s["h"] - s["t"]), bz + 1.2)
    for n_, (cx_, cz_) in enumerate(s["stools"]):
        o.item("kopt.bar.slim.stool" + ("" if not n_ else str(n_ + 1)), "Stool %d, tucked under" % (n_ + 1), "kitchen", src=src, measure=False, axis="z")
        bar_stool(o, cx_, cz_, Y(0), "+x")
    # round: a 70 Ø oak table on a black pedestal, two chairs at its sides
    r = Q["round"]; (cx, cz), R_, h = r["c"], r["r"], r["h"]
    o.item("kopt.bar.round", "A round table for two", "kitchen", src=src, data=("KITCHEN_OPTS", "round"), axis="z", measure=False)
    o.lathe("oak", cx, Y(h - 2.5), cz, [(0, 0), (R_ - 0.5, 0), (R_, 0.6), (R_, 2.0), (R_ - 0.5, 2.5), (0, 2.5)])
    o.lathe("black", cx, Y(0), cz, [(0, 0), (24, 0), (24, 1.2), (20, 3), (4, 4), (3.5, 4), (3.5, h - 5), (8, h - 3.5), (8, h - 2.5), (0, h - 2.5)])
    for n_, (ccx, ccz, face) in enumerate(r["chairs"]):
        o.item("kopt.bar.round.chair" + ("" if not n_ else str(n_ + 1)), "Chair %d at the table" % (n_ + 1), "kitchen", src=src, measure=False, axis="z")
        bar_stool(o, ccx, ccz, Y(0), face, seat=46.0)
    # tall: a gloss larder unit at the door end (two doors, a plinth), oak shelves over the radiator
    t = Q["tall"]; (ta, tb), th, pl = t["z"], t["h"], t["plinth"]; xd = B["x"][0]
    o.item("kopt.bar.tall", "A tall larder unit and shelves", "kitchen", src=src, data=("KITCHEN_OPTS", "tall"), axis="z", measure=False)
    o.box("kunit", xd + 6, Y(0), ta + 0.5, xw, Y(pl), tb - 0.5)                     # the plinth, set back
    o.box("kunit", xd + 1.8, Y(pl), ta, xw, Y(th), tb)                              # the carcass
    for d0, d1 in ((pl + 0.2, 149.8), (150.2, th - 0.2)):                          # its two doors, the handles at the free edge
        o.box("kunit", xd, Y(d0), ta + 0.2, xd + 1.8, Y(d1), tb - 0.2)
        hy = 140.0 if d1 < 150 else 160.0
        o.rbar("khandle", "y", Y(hy - 10 if d1 < 150 else hy), Y(hy if d1 < 150 else hy + 10), xd - 2.2, tb - 4.4, xd, tb - 3.2, 0.5)
    sh = t["shelves"]
    for lv in sh["levels"]:
        o.box("oak", xw - sh["d"], Y(lv - 2.5), sh["z"][0], xw, Y(lv), sh["z"][1])
    # the covers: round the boiler (its service gaps), from the back wall to the ceiling, the front lifts off
    c = Q["cover"]; T = c["t"]; xf = xw - bo["d"] - c["front"]                     # the front's back face
    z1, yb0 = bo["z"][1] + c["side"], Y(bo["y"][0] - c["below"])
    def shell(m):
        o.box(m, xf - T, yb0, z1, xw, Y(CEIL), z1 + T)                             # the side by the pipe
        o.box(m, xf, yb0 - T, za, xw, yb0, z1)                                     # the bottom (the pipes through it)
    for key, name, m in (("oak", "A slatted oak boiler cover", "oak"), ("gloss", "A gloss white boiler housing", "kunit"), ("chalk", "A chalkboard boiler cover", "chalk")):
        o.item("kopt.boiler." + key, name, "kitchen", kind="fitting", src=src, data=("KITCHEN_OPTS", "cover"), axis="z", measure=False)
        shell(m)
        if key == "oak":                                                           # slats on a rail top and bottom, the boiler seen through
            o.box("oak", xf - T, yb0 - T, za + 0.3, xf, Y(bo["y"][0] - c["below"] + 6), z1 - 0.3)
            o.box("oak", xf - T, Y(CEIL - 6), za + 0.3, xf, Y(CEIL - 0.3), z1 - 0.3)
            w_, g_ = c["slat"]; n = int((z1 - za - 0.6 + g_) // (w_ + g_)); z0 = za + 0.3 + ((z1 - za - 0.6) - (n * w_ + (n - 1) * g_)) / 2
            for k in range(n):
                o.box("oak", xf - T - 1.2, yb0 + 6 - T, z0 + k * (w_ + g_), xf - T, Y(CEIL - 6), z0 + k * (w_ + g_) + w_)
        else:                                                                      # one lift-off front, a finger pull at its top
            o.box(m, xf - T, yb0 - T, za + 0.3, xf, Y(CEIL - 0.3), z1 - 0.3)
            o.box("gap", xf - T - 0.1, Y(CEIL - 9), (za + z1) / 2 - 6, xf - T, Y(CEIL - 7.5), (za + z1) / 2 + 6)
    # N791: two more covers on the same shell: gloss doors as the wall cupboards' (they open for a service), an oak frame round a cane front
    zh = (za + z1) / 2
    o.item("kopt.boiler.units", "A boiler cupboard to match the wall units", "kitchen", kind="fitting", src=src, data=("KITCHEN_OPTS", "cover"), axis="z", measure=False)
    shell("gloss")
    for d0, d1 in ((za + 0.3, zh - 0.15), (zh + 0.15, z1 - 0.3)):
        o.box("kunit", xf - T, yb0 - T, d0, xf, Y(CEIL - 0.3), d1)
    for hz in (zh - 4, zh + 4):                                                   # the wall units' bar handles, low by the middle
        o.box("khandle", xf - T - 2.7, yb0 + 2, hz - 0.8, xf - T, yb0 + 12, hz + 0.8)
    o.item("kopt.boiler.rattan", "An oak and cane boiler cover", "kitchen", kind="fitting", src=src, data=("KITCHEN_OPTS", "cover"), axis="z", measure=False)
    shell("oak")
    o.box("rattan", xf - T + 0.6, yb0 - T, za + 0.3, xf - 0.4, Y(CEIL - 0.3), z1 - 0.3)             # the cane, set in the frame
    for a_, b_ in ((za + 0.3, za + 5.3), (z1 - 5.3, z1 - 0.3)):                                  # the frame's stiles, rails
        o.box("oak", xf - T, yb0 - T, a_, xf, Y(CEIL - 0.3), b_)
    for y_a, y_b in ((yb0 - T, yb0 + 5), (Y(CEIL - 6), Y(CEIL - 0.3))):
        o.box("oak", xf - T, y_a, za + 0.3, xf, y_b, z1 - 0.3)
    # N924 (the client, 29 Dec 2026: "improve designs for covering the boiler"): two more on the same shell. Shaker: two sage doors, each
    # a frame round a sunk panel, brass knobs; a spice front: the slatted oak cover with three oak rails of spice jars across it
    yt = Y(CEIL - 0.3); yh = (yb0 - T + yt) / 2
    o.item("kopt.boiler.shaker", "A sage Shaker boiler cupboard", "kitchen", kind="fitting", src=src, data=("KITCHEN_OPTS", "cover"), axis="z", measure=False)
    shell("door_sage")
    for d0, d1 in ((za + 0.3, zh - 0.15), (zh + 0.15, z1 - 0.3)):
        o.box("door_sage", xf - T + 0.6, yb0 - T, d0 + 5, xf, yt, d1 - 5)                            # the sunk panel
        for a_, b_ in ((d0, d0 + 5), (d1 - 5, d1)):
            o.box("door_sage", xf - T, yb0 - T, a_, xf, yt, b_)                                       # the stiles
        for y_a, y_b in ((yb0 - T, yb0 + 5), (yt - 6, yt)):
            o.box("door_sage", xf - T, y_a, d0, xf, y_b, d1)                                          # the rails
    for hz in (zh - 3.5, zh + 3.5):
        o.box("brass", xf - T - 2.2, yb0 + 7, hz - 1.1, xf - T, yb0 + 9.2, hz + 1.1)
    o.item("kopt.boiler.spice", "An oak boiler cover with spice rails", "kitchen", kind="fitting", src=src, data=("KITCHEN_OPTS", "cover"), axis="z", measure=False)
    shell("oak")
    o.box("oak", xf - T, yb0 - T, za + 0.3, xf, yt, z1 - 0.3)                                        # a plain oak front, lift-off
    for k in range(3):                                                                                # three rails, jars on each
        yr = yb0 + 10 + k * 16
        o.box("oak", xf - T - 6, yr - 1.5, za + 3, xf - T, yr, z1 - 3)                                 # the little shelf
        o.box("oak", xf - T - 6, yr + 4, za + 3, xf - T - 5, yr + 5, z1 - 3)                           # its rail
        zj = za + 6
        while zj + 4 < z1 - 4:
            o.lathe("jar", xf - T - 3, yr, zj + 2, [(0, 0), (2.2, 0), (2.2, 8), (0, 8)])
            o.lathe(("pine", "black", "oak")[k], xf - T - 3, yr + 8, zj + 2, [(0, 0), (2.2, 0), (2.2, 1.6), (0, 1.6)])
            zj += 5.5
    # N792: the bar's wall left clear (the radiator on show): a counter on the back wall with her stools, a bench nook, a drop-leaf table
    bi = Q["bistro"]; (bcx, bcz), br, bh_ = bi["c"], bi["r"], bi["h"]
    o.item("kopt.bar.bistro", "A high bistro table", "kitchen", src=src, data=("KITCHEN_OPTS", "bistro"), axis="z", measure=False)
    o.lathe("oak", bcx, Y(bh_ - 2.5), bcz, [(0, 0), (br - 0.5, 0), (br, 0.6), (br, 2.0), (br - 0.5, 2.5), (0, 2.5)])
    o.lathe("black", bcx, Y(0), bcz, [(0, 0), (22, 0), (22, 1.2), (18, 3), (3.5, 4), (3.5, bh_ - 5), (8, bh_ - 3.5), (8, bh_ - 2.5), (0, bh_ - 2.5)])
    o.lathe("black", bcx, Y(26), bcz, [(13.5, 0), (15, 0), (15, 1.5), (13.5, 1.5), (13.5, 0)])          # its foot ring
    for n_, (cx_, cz_, f_) in enumerate(bi["stools"]):
        o.item("kopt.bar.bistro.stool" + ("" if not n_ else str(n_ + 1)), "Stool %d at the table" % (n_ + 1), "kitchen", src=src, measure=False, axis="z")
        bar_stool(o, cx_, cz_, Y(0), f_)
    il = Q["island"]; (ix0, ix1), (iz0, iz1), ih = il["x"], il["z"], il["h"]
    o.item("kopt.bar.island", "An oak-topped kitchen trolley", "kitchen", src=src, data=("KITCHEN_OPTS", "island"), axis="x", measure=False)
    o.box("oak", ix0, Y(ih - 3.5), iz0, ix1, Y(ih), iz1)                                          # the top, overhanging the frame
    for lx in (ix0 + 3, ix1 - 6):
        for lz in (iz0 + 3, iz1 - 6):
            o.box("kunit", lx, Y(9), lz, lx + 3, Y(ih - 3.5), lz + 3)                            # its legs on castors
            o.lathe("black", lx + 1.5, Y(0), lz + 1.5, [(0, 0), (3.5, 0), (3.5, 9), (0, 9)])
    o.box("kunit", ix0 + 3, Y(ih - 20), iz0 + 3, ix1 - 3, Y(ih - 3.5), iz1 - 3)                  # a drawer box under the top,
    o.box("khandle", ix1 - 3, Y(ih - 13), (iz0 + iz1) / 2 - 6, ix1 - 1, Y(ih - 11), (iz0 + iz1) / 2 + 6)
    o.box("oak", ix0 + 3, Y(22), iz0 + 3, ix1 - 3, Y(24), iz1 - 3)                               # and a slatted shelf low down
    for n_, (cx_, cz_) in enumerate(il["stools"]):
        o.item("kopt.bar.island.stool" + ("" if not n_ else str(n_ + 1)), "Stool %d at the trolley" % (n_ + 1), "kitchen", src=src, measure=False, axis="x")
        bar_stool(o, cx_, cz_, Y(0), "-x")
    wl = Q["wall"]; (wx0, wx1), wz, wd, wh = wl["x"], wl["z"], wl["d"], wl["h"]
    o.item("kopt.bar.wall", "A fold-down counter on the cupboard's wall", "kitchen", src=src, data=("KITCHEN_OPTS", "wall"), axis="x", measure=False)
    o.box("oak", wx0, Y(wh - 7), wz - 3, wx1, Y(wh - 3), wz)                                     # the batten it hinges on
    o.box("oak", wx0, Y(wh - 3), wz - wd, wx1, Y(wh), wz)                                        # the leaf, up
    for bx in (wx0 + 10, wx1 - 10):                                                              # its folding brackets
        o.prism("black", "x", bx - 1, bx + 1, [(wz, Y(wh - 30)), (wz, Y(wh - 3)), (wz - wd + 5, Y(wh - 3)), (wz - 1.5, Y(wh - 30))])
    for n_, (cx_, cz_) in enumerate(wl["stools"]):
        o.item("kopt.bar.wall.stool" + ("" if not n_ else str(n_ + 1)), "Stool %d at the counter" % (n_ + 1), "kitchen", src=src, measure=False, axis="x")
        bar_stool(o, cx_, cz_, Y(0), "+z")
    sh_ = Q["short"]
    o.item("kopt.bar.short", "The bar, shorter", "kitchen", src=src, data=("KITCHEN_OPTS", "short"), axis="z", measure=False)
    o.box("worktop", B["x"][0], Y(B["h"] - 3.8), za, xw, Y(B["h"]), sh_["z1"])
    o.lathe("chrome", B["x"][0] + 8, Y(0), sh_["z1"] - 8, [(0, 0), (2.4, 0), (2.4, B["h"] - 3.8), (0, B["h"] - 3.8)])   # its leg at the free end
    for n_, (cx_, cz_) in enumerate(sh_["stools"]):
        o.item("kopt.bar.short.stool" + ("" if not n_ else str(n_ + 1)), "Stool %d at the bar" % (n_ + 1), "kitchen", src=src, measure=False, axis="z")
        bar_stool(o, cx_, cz_, Y(0), "+x")


def kitchen_door_options(o):
    """N780 (the client, 28 Dec 2026: "an acceptable door given the small amount of space ... avoid clunky doors"): her open frame stays
    the plan; four doors that take no swing room (survey_data.KDOOR_OPTS), each `kopt.kdoor.<choice>`, hidden by the page till picked
    (22_kitopts.js). Each is a part named door.kdoor_* (not the doorway's own name, so the rooms behind it are still seen through the open
    frame): a slider and a pocket door move along z ("sz"), the concertina squashes to its stack ("cz"), the bifold folds as the office's."""
    Q, y, src = D.KDOOR_OPTS, FLOOR_Y["lower"], D.KDOOR_OPTS["src"]
    d = next(q for q in doors("lower") if q["id"] == "kitchen_door")
    L, a, b = d["line"], d["a"], d["b"]
    xk = next(r["x1"] for r in rooms("lower") if r["id"] == "kitchen")   # the kitchen's face of the wall
    top = y + D.DOOR_H
    # a slider on the kitchen face: an 84 leaf over the opening, parked over the bare wall toward the store (her switch is on the bar's side)
    q = Q["slide"]; z0, x1 = a - q["park"], xk - 2.5; x0 = x1 - q["t"]
    o.item("kopt.kdoor.slide", "A sliding door on the wall", "kitchen", kind="fitting", src=src, data=("KDOOR_OPTS", "slide"), axis="z", measure=False)
    o.box("steel", xk - 7.0, top + 7.5, z0, xk, top + 12.0, z0 + q["w"] + (b - a) - 1)       # the track, the opening and its parking
    o.box("steel_dark", x0 - 0.6, y, b + 3, x0, y + 2.5, b + 6)                             # the floor guide past the frame
    p = o.part("door.kdoor_slide", (x1, y, (a + b) / 2), "sz", (b - a) - 2.0, label="The kitchen's sliding door")
    p.box("door_white", x0, y + 1.0, z0, x1, top + 7.0, z0 + q["w"])
    for zz in (z0 + 10, z0 + q["w"] - 10):                                                  # its two hangers
        p.box("steel_dark", x0 + 0.8, top + 7.0, zz - 2, x1 - 0.8, top + 9.0, zz + 2)
    p.rbar("chrome", "y", y + 85, y + 125, x0 - 3.2, z0 + 4.5, x0, z0 + 6.0, 0.6)            # a bar pull on the kitchen face
    p.box("black", x1, y + 95, z0 + 4, x1 + 0.1, y + 115, z0 + 6.5)                         # a flush pull on the landing's
    # a pocket door: the leaf runs into the stair wall, 6 left out with its pulls
    q = Q["pocket"]; f0, f1 = L - q["t"] / 2, L + q["t"] / 2
    o.item("kopt.kdoor.pocket", "A pocket door into the wall", "kitchen", kind="fitting", src=src, data=("KDOOR_OPTS", "pocket"), axis="z", measure=False)
    p = o.part("door.kdoor_pocket", (L, y, (a + b) / 2), "sz", (b - a) - q["pull"], label="The kitchen's pocket door")
    p.box("door_white", f0, y + 0.5, a + 0.8, f1, top - 0.8, b + 1.0)
    for f, s_ in ((f0, -1), (f1, 1)):                                                       # a flush pull each face, by its edge
        fa, fb = sorted((f, f + s_ * 0.1)); p.box("black", fa, y + 95, a + 3, fb, y + 112, a + 5)
    p.box("black", f0 + 0.6, y + 98, a + 0.7, f1 - 0.6, y + 108, a + 0.8)                     # the edge pull
    # a bifold into the kitchen, hinged at the bar's end: two panels fold back against it
    q = Q["bifold"]; a1, b1 = a + 0.8, b - 0.8; mid = (a1 + b1) / 2; th = q["t"] / 2
    H = hang("lower", d, th); sg = H["side"]; ang = (H["angle"] / H["deg"]) * q["deg"]
    o.item("kopt.kdoor.bifold", "A bifold door", "kitchen", kind="fitting", src=src, data=("KDOOR_OPTS", "bifold"), axis="z", measure=False)
    o.box("steel", L - 2, top - 3, a1 - 0.8, L + 2, top - 0.5, b1 + 0.8)                     # the track
    p1 = o.part("door.kdoor_bifold", H["pivot"], "y", ang, label="The kitchen's bifold door")
    p2 = p1.part("fold", (L - sg * th, y, mid), "y", -2 * ang)
    for pp, pa, pb in ((p1, a1, mid - 0.3), (p2, mid + 0.3, b1)):
        pp.box("door_leaf", L - th, y + 1.5, pa, L + th, top - 3, pb)
        for ya, yb in ((y + 12, y + 92), (y + 108, top - 14)):                              # each panel's two recessed fields
            for s_ in (-1, 1):
                fa, fb = sorted((L + s_ * th, L + s_ * (th + 0.3)))
                pp.box("gap", fa, ya, pa + 6, fb, ya + 0.6, pb - 6); pp.box("gap", fa, yb - 0.6, pa + 6, fb, yb, pb - 6)
                pp.box("gap", fa, ya, pa + 6, fb, yb, pa + 6.6); pp.box("gap", fa, ya, pb - 6.6, fb, yb, pb - 6)
    for s_ in (-1, 1):                                                                       # a knob each face, clear of the other panel
        fa, fb = sorted((L + s_ * th, L + s_ * (th + 3)))
        p1.box("chrome", fa, y + 98, mid - 10, fb, y + 102, mid - 7)
    # a concertina: white PVC slats on a top track, squashed to its stack at the bar's end
    q = Q["fold"]; n, w = q["n"], (b1 - a1) / q["n"]
    o.item("kopt.kdoor.fold", "A concertina door", "kitchen", kind="fitting", src=src, data=("KDOOR_OPTS", "fold"), axis="z", measure=False)
    o.box("steel", L - 2, top - 2.5, a1 - 0.8, L + 2, top - 0.5, b1 + 0.8)
    p = o.part("door.kdoor_fold", (L, y, a1), "cz", round((1 - q["keep"]) * 100, 1), label="The kitchen's concertina door")
    for k in range(n):
        c = L + (q["zig"] if k % 2 else -q["zig"])
        p.box("door_white", c - q["t"] / 2, y + 1.5, a1 + k * w - 0.2, c + q["t"] / 2, top - 2.5, a1 + (k + 1) * w + 0.2)
    for s_ in (-1, 1):                                                                       # its latch handle on the last slat
        fa, fb = sorted((L + s_ * 1.6, L + s_ * 3.6))
        p.box("chrome", fa, y + 92, b1 - 4, fb, y + 110, b1 - 2.5)


def kitchen_stores(o):
    """The client (16 Dec 2026): "the larder and cupboard that sticks out in the kitchen should be accessible in first person roam and
    need design also": both doors swing (DOOR_LEAF), and inside, survey_data.LARDER: the larder (the store off the kitchen's nook) a
    walk-in pantry, birch ply shelves on its kitchen-side wall past the door's swing, the washer dryer's corner kept; the cupboard a
    cleaning cupboard, shelves on its far wall, the stick vacuum, mop and broom, the ironing board on its side."""
    L, y0 = D.LARDER, FLOOR_Y["lower"]
    Y = lambda h: y0 + h
    rs = {r["id"]: r for r in rooms("lower")}
    st, cu = rs["lower_store"], rs["kitchen_cupboard"]
    # ---- the larder (N448, the client 17 Dec 2026: "larder storage sticks in the doorway, make custom furniture and storage in there"):
    # the door is nearly the room's width, so nothing stands on the floor on its latch side. Fitted birch ply shelves on the stair
    # wall (the hinge side, 13 past the jamb's line), clear of the door's swing; shelves over the washer dryer's corner on the back wall
    # (its 85 under kept); one high shelf over the way in for spare boxes, over your head. The way to the back stays 60 wide.
    x0, xe = st["x0"], stair()["x0"] - 2.5                           # the west wall, the stair wall's face (lower_stairs' wall up the flight)
    S = L["shelves"]; dp, lv = S["d"], S["levels"]
    xf = xe - dp                                                     # the shelves' front
    o.item("larder.shelves", "The larder shelves", "lower_store", src=L["src"], data=("LARDER", "shelves"), axis="z")
    def pantry(za, zb, crates=True):                                 # the shelves from za to zb along the stair wall, what's on them
        for zu in (za, (za + zb) / 2 - 0.9, zb - 1.8):                   # three uprights
            o.box("birch", xf, Y(0), zu, xe, Y(lv[-1] + 1.8), zu + 1.8)
        for k, h in enumerate(lv):
            o.box("birch", xf, Y(h), za, xe, Y(h + 1.8), zb)
            o.box("oak", xf, Y(h + 1.8), za + 1.8, xf + 1.2, Y(h + 3.4), zb - 1.8)      # a lip on each, so jars don't walk off (N413: oak)
            o.box("oak", xf - 0.8, Y(h), za, xf, Y(h + 1.8), zb)                          # N413: an oak nosing on each shelf's edge
            if k == len(lv) - 1:                                                         # N413: a warm strip under the top shelf
                o.box("led", xf + 2.5, Y(h - 0.6), za + 3, xf + 4.0, Y(h), zb - 3)
            top = Y(h + 1.8)
            z = za + 4.0
            xc = xe - dp / 2
            while z < zb - 8:                                            # what's on it: jars, tins, packets, bottles, by the shelf
                kind = (k * 3 + int(z)) % 5
                if k == len(lv) - 1:                                     # the top shelf: spare boxes
                    w = min(26.0, zb - 4 - z)
                    if w > 10:
                        o.box("storebox", xf + 4, top, z, xe - 3, top + 22, z + w); o.box("birch", xf + 3.6, top + 22, z - 0.4, xe - 2.6, top + 23, z + w + 0.4)
                    z += w + 4; continue
                if kind == 0:                                            # three jars, their lids
                    for j in range(3):
                        if z + 9 > zb - 4: break
                        o.lathe("jar", xc, top, z + 4.5, [(0, 0), (4.2, 0), (4.4, 15), (3.6, 16.5), (0, 16.5)])
                        o.lathe("pine", xc, top + 16.5, z + 4.5, [(0, 0), (3.8, 0), (3.8, 2.4), (0, 2.4)])
                        z += 10
                elif kind == 1:                                          # a stack of tins
                    for j in range(2):
                        if z + 8 > zb - 4: break
                        for t in range(2):
                            o.lathe("steel", xc, top + t * 11, z + 4, [(0, 0), (3.7, 0), (3.7, 10.8), (0, 10.8)])
                            o.lathe("book%d" % ((j + t + k) % 6), xc, top + t * 11 + 1.5, z + 4, [(3.72, 0), (3.78, 0), (3.78, 7.5), (3.72, 7.5)])
                        z += 9
                elif kind == 2:                                          # cereal and pasta packets, face out
                    for j in range(2):
                        if z + 8 > zb - 4: break
                        o.box("book%d" % ((j + k) % 6), xf + 3, top, z, xe - 6, top + 26 - j * 4, z + 7); z += 8
                elif kind == 3:                                          # bottles: oil, vinegar
                    for j in range(3):
                        if z + 7 > zb - 4: break
                        o.lathe("glass_dark" if j % 2 else "glass", xc, top, z + 3.5, [(0, 0), (3.2, 0), (3.2, 18), (1.2, 22), (1.1, 26), (0, 26)])
                        z += 7.5
                else:                                                    # a rattan basket
                    w = min(30.0, zb - 4 - z)
                    if w > 12:
                        o.box("rattan", xf + 2, top, z, xe - 3, top + 14, z + w)
                    z += w + 3
                z += 3
        for k, zc in enumerate((za + 18, za + 54, za + 90) if crates else ()):            # under the shelves: the vegetable crates
            o.box("pine", xf + 3, Y(0), zc - 15, xe - 3, Y(24), zc + 15)
            o.box("book%d" % (k + 1), xf + 5, Y(18), zc - 13, xe - 5, Y(23), zc + 13)
    pantry(*S["z"])
    # over the washer dryer's corner: shelves on the back wall, the corner's floor kept for it
    B = L["back"]; bz1 = st["z1"]; bz0 = bz1 - B["d"]; bx1 = xf - 0.8
    o.item("larder.back", "The shelves over the washer dryer's corner", "lower_store", src=L["src"], data=("LARDER", "back"), axis="x")
    for h in B["levels"]:
        o.box("birch", x0, Y(h), bz0, bx1, Y(h + 1.8), bz1)
        o.box("pine", x0 + 1.8, Y(h + 1.8), bz0, bx1 - 1.8, Y(h + 3.4), bz0 + 1.2)
    for xb in (x0, bx1 - 1.8):                                         # its two battens
        o.box("pine", xb, Y(B["levels"][0] - 4), bz0 + 2, xb + 1.8, Y(B["levels"][0]), bz1)
    for k, (h, kind) in enumerate(zip(B["levels"], ("laundry", "boxes", "boxes"))):
        top = Y(h + 1.8)
        if kind == "laundry":                                        # the laundry basket and the detergent
            o.box("rattan", x0 + 4, top, bz0 + 4, x0 + 44, top + 26, bz1 - 3)
            o.box("pc_white", bx1 - 14, top, bz0 + 8, bx1 - 4, top + 24, bz0 + 22)
        else:
            for j in range(2):
                o.box("storebox", x0 + 3 + j * 29, top, bz0 + 3, x0 + 29 + j * 29, top + 24, bz1 - 3)
    # one high shelf over the way in, its two brackets, spare boxes on it
    Hs = L["high"]
    o.item("larder.high", "The high shelf over the way in", "lower_store", src=L["src"], data=("LARDER", "high"), axis="z")
    hz0, hz1 = Hs["z"]
    o.box("birch", x0, Y(Hs["h"]), hz0, x0 + Hs["d"], Y(Hs["h"] + 1.8), hz1)
    for zb_ in (hz0 + 8, hz1 - 10):
        o.box("black", x0, Y(Hs["h"] - 16), zb_, x0 + Hs["d"] - 4, Y(Hs["h"]), zb_ + 2)
    z = hz0 + 4
    while z + 30 < hz1:
        o.box("storebox", x0 + 2, Y(Hs["h"] + 1.8), z, x0 + Hs["d"] - 2, Y(Hs["h"] + 26), z + 30); z += 34
    # N480 (the client, 18 Dec 2026: "is there anyway we can utilise the under stair space, happy to have another seperate design"): an
    # option (22_kitopts.js slot 104) in place of the stair wall's shelves: the void under the flight (85 wide) opened from the larder,
    # pull-out units on full-extension runners, each as tall as the soffit lets it be at its low end, birch ply fronts flush with the
    # wall, a black finger pull on each; the second shown pulled out. The low one by the door for bottles and bulk packs.
    U = L["under"]
    sb = stair(); rise, going = sb["rise"], sb["going"]
    soff = lambda z: (z - sb["z0"]) / going * rise - rise - 14          # the soffit's height over the larder's floor at z
    o.item("kopt.larder.pull", "Pull-outs under the stairs", "lower_store", src=U["src"], measure=False)
    ux1 = xe + U["d"]                                                # the units' backs, in the void
    for k, (za, zb) in enumerate(U["z"]):
        h = soff(za) - U["clear"]                                    # under the slope at its low end
        dx = -U["shown_out"] if k == U["shown"] else 0.0
        fx0, fx1 = xe - 1.4 + dx, xe + dx                            # its front, flush with the wall's face when shut
        o.box("birch", fx0, Y(1.0), za + 0.2, fx1, Y(h), zb - 0.2)
        o.box("black", fx0 - 1.2, Y(h - 9), (za + zb) / 2 - 7, fx0, Y(h - 6), (za + zb) / 2 + 7)   # the finger pull
        if dx:                                                       # pulled out: its sides, its shelves, what's on them
            for zs in (za + 0.6, zb - 2.4):
                o.box("birch", fx1, Y(1.0), zs, ux1 + dx, Y(h - 2), zs + 1.8)
            lv_ = [6.0] + [t for t in (38.0, 70.0, 102.0) if t < h - 20]
            for t in lv_:
                o.box("birch", fx1, Y(t), za + 2.4, ux1 + dx, Y(t + 1.8), zb - 2.4)
                o.box("steel", fx1, Y(t + 1.8), za + 2.4, ux1 + dx, Y(t + 9), za + 2.8)     # its rail, so nothing slides off
                top, xc = Y(t + 1.8), fx1 + 6
                while xc < xe - 4:                                   # the part out in the larder shows its jars and tins
                    o.lathe("jar" if int(xc + t) % 2 else "steel", xc, top, (za + zb) / 2, [(0, 0), (4.0, 0), (4.0, 14), (0, 14)])
                    xc += 10
    o.box("gap", xe - 0.3, Y(0), U["z"][0][0] - 0.4, xe, Y(1.0), U["z"][-1][1] + 0.4)         # the shadow line under them
    # N571: bins and a store (the client, 27 Dec 2026): two pull-out bin units by the door, cupboards behind them to the soffit, all
    # fronts flush with the stair wall like the pull-outs; the recycling one shown pulled out with its bin
    Bn = L["bins"]
    o.item("kopt.larder.bins", "Bin pull-outs and cupboards under the stairs", "lower_store", src=Bn["src"], measure=False)
    for k, (za, zb) in enumerate(Bn["z"]):
        dx = -Bn["shown_out"] if k == 1 else 0.0
        fx0, fx1 = xe - 1.4 + dx, xe + dx
        o.box("birch", fx0, Y(1.0), za + 0.2, fx1, Y(Bn["h"]), zb - 0.2)
        o.box("black", fx0 - 1.2, Y(Bn["h"] - 8), (za + zb) / 2 - 7, fx0, Y(Bn["h"] - 5), (za + zb) / 2 + 7)
        if dx:
            bw, bd, bh = L["bags"]["bag"]; zc = (za + zb) / 2; bw = min(bw, zb - za - 6)   # N721: the blue canvas bag, no bin
            for zs in (za + 0.6, zb - 2.4):
                o.box("birch", fx1, Y(1.0), zs, xe + 40 + dx, Y(Bn["h"] - 2), zs + 1.8)
            o.box("birch", fx1, Y(6), za + 2.4, xe + 40 + dx, Y(7.8), zb - 2.4)               # the carriage floor
            o.box("cloth0", fx1 + 3, Y(7.8), zc - bw / 2, fx1 + 3 + bd, Y(7.8 + bh), zc + bw / 2)
            o.box("cloth0", fx1 + 3, Y(7.8 + bh), zc - bw / 2 + 4, fx1 + 5, Y(7.8 + bh + 8), zc + bw / 2 - 4)   # its handles
    for za, zb in Bn["cup"]:
        h = soff(za) - U["clear"]
        o.box("kunit", xe - 1.4, Y(1.0), za + 0.2, xe, Y(h), zb - 0.2)
        o.box("khandle", xe - 3.4, Y(h - 12), (za + zb) / 2 - 0.8, xe - 1.4, Y(h - 2), (za + zb) / 2 + 0.8)
    o.box("gap", xe - 0.3, Y(0), Bn["z"][0][0] - 0.4, xe, Y(1.0), Bn["cup"][-1][1] + 0.4)
    # N920: the stair-wall designs from here on stand back under the flight (survey_data.LARDER["under_slope"]), stepped to its soffit
    o_ = o; sl_ = L["under_slope"]
    o = _UnderSlope(o_, sl_["dx"], sb["x0"], lambda z: Y(soff(z)) - sl_["clear"])
    # N572: made-to-fit cupboards (the client, 27 Dec 2026): base cupboards on the stair wall, a worktop, oak shelves over, a tall slim one
    Cm = L["custom"]; zc0, zc1 = Cm["z"]; bd, bh = Cm["base_d"], Cm["base_h"]
    o.item("kopt.larder.custom", "Made-to-fit larder cupboards", "lower_store", src=Cm["src"], measure=False)
    o.box("black", xe - bd + 3, Y(0), zc0, xe, Y(8), zc1)                                           # the plinth, set back, in the dark
    nb = 3; wb = (zc1 - zc0) / nb
    for i in range(nb):
        za, zb = zc0 + i * wb, zc0 + (i + 1) * wb
        o.box("kunit", xe - bd, Y(8), za + 0.3, xe - bd + 1.8, Y(bh - 0.3), zb - 0.3)             # a door, a 3 mm gap each side
        o.box("khandle", xe - bd - 1.8, Y(bh - 12), (za + zb) / 2 - 0.8, xe - bd, Y(bh - 2), (za + zb) / 2 + 0.8)
    o.box("kunit", xe - bd + 1.8, Y(8), zc0, xe, Y(bh), zc1)                                         # the carcass behind the doors
    o.box("birch", xe - Cm["top_d"], Y(bh), zc0, xe, Y(bh + 2.4), Cm["shelf_z"][1] + 0.0)             # the worktop for the shopping
    o.box("birch", xe - bd, Y(bh), Cm["shelf_z"][1], xe, Y(bh + 2.4), zc1)
    sz0, sz1 = Cm["shelf_z"]
    for h in Cm["shelves"]:
        o.box("oak", xe - Cm["shelf_d"], Y(h), sz0, xe, Y(h + 2.4), sz1)
        o.box("oak", xe - Cm["shelf_d"], Y(h + 2.4), sz0, xe - Cm["shelf_d"] + 1.0, Y(h + 4.4), sz1)   # a lip
        for z in range(int(sz0) + 4, int(sz1) - 20, 26):
            o.box("storebox", xe - Cm["shelf_d"] + 3, Y(h + 2.4), z, xe - 3, Y(h + 20), z + 22)
    o.box("rattan", xe - 26, Y(bh + 2.4), sz0 + 6, xe - 3, Y(bh + 16), sz0 + 34)                  # a basket and a crate on the worktop
    o.box("storebox", xe - 24, Y(bh + 2.4), sz0 + 50, xe - 4, Y(bh + 18), sz0 + 76)
    tz0, tz1 = Cm["tall_z"]
    o.box("kunit", xe - bd, Y(8), tz0, xe - bd + 1.8, Y(Cm["tall_h"]), tz1)
    o.box("khandle", xe - bd - 1.8, Y(100), tz0 + 3, xe - bd, Y(130), tz0 + 4.6)
    o.box("kunit", xe - bd + 1.8, Y(8), tz0, xe, Y(Cm["tall_h"]), tz1)
    o.box("led", xe - Cm["shelf_d"] + 2, Y(Cm["shelves"][-1] - 0.6), sz0 + 3, xe - Cm["shelf_d"] + 3.5, Y(Cm["shelves"][-1]), sz1 - 3)
    o = o_
    # N395/N448: the fridge in the larder (22_kitchen.js KIT_FRIDGE): in the washer dryer's corner, facing the door down the way in, the
    # shelves over the corner off; a new socket over it
    O = D.KITCHEN["options"]
    o.item("kopt.fridge.larder", "The fridge-freezer in the larder", "lower_store", kind="appliance", src="client (16 Dec 2026: \"maybe to the larder\") + the fridge as drawn", measure=False)
    fw = O["larder_fridge_w"]
    fridge_freezer(o, x0 + 1.0, x0 + 1.0 + fw, bz1 - 61.4, bz1, "-z", Y)
    o.box("bin_white", x0 + 1.0 + fw / 2 - 7, Y(190), bz1 - 1.2, x0 + 1.0 + fw / 2 + 7, Y(198.6), bz1)   # its socket over it (a new one)
    o = _UnderSlope(o_, sl_["dx"], sb["x0"], lambda z: Y(soff(z)) - sl_["clear"])
    # N662 (the client, 28 Dec 2026): recycling bags. A bay: black wire-frame posts, the bag stood open in it (its handles over the rim)
    def bag_bay(za, zb, white, d):
        bw, bdp, bh = L["bags"]["bag"]; zc = (za + zb) / 2
        for zp in (za + 1.0, zb - 2.6):
            for xp in (xe - d + 1.0, xe - 3.6):
                o.box("black", xp, Y(1.0), zp, xp + 1.6, Y(bh + 6), zp + 1.6)                      # the frame's four posts
        o.box("black", xe - d + 1.0, Y(1.0), za + 1.0, xe - 2.0, Y(2.6), zb - 1.0)                   # its base
        o.box("pc_white" if white else "cloth0", xe - d + 3, Y(2.6), zc - bw / 2, xe - d + 3 + bdp, Y(2.6 + bh), zc + bw / 2)   # the bag
        o.box("pc_white" if white else "cloth0", xe - d + 3, Y(2.6 + bh), zc - bw / 2 + 4, xe - d + 5, Y(2.6 + bh + 8), zc + bw / 2 - 4)   # its handles
    def run_over(zc0, zc1, bd, bh, shelf_d, shelves, top_d):  # a worktop and oak shelves over a run of bays
        o.box("birch", xe - top_d, Y(bh), zc0, xe, Y(bh + 2.4), zc1)
        for h in shelves:
            o.box("oak", xe - shelf_d, Y(h + bh - 84.0 + 0), zc0, xe, Y(h + bh - 84.0 + 2.4), zc1)
            o.box("oak", xe - shelf_d, Y(h + 2.4), zc0, xe - shelf_d + 1.0, Y(h + 4.4), zc1)
    Bg = L["bags"]; bz0, bz1_ = Bg["z"]; fz0, fz1 = Bg["front"]
    o.item("kopt.larder.bagpair", "Two recycling bags beside the fridge", "lower_store", src=Bg["src"], measure=False)
    wbay = (bz1_ - bz0) / 2
    for i in range(2):                                                                              # N720: the white bag, the blue bag, beside the fridge
        bag_bay(bz0 + i * wbay, bz0 + (i + 1) * wbay, i == 0, Bg["d"])
    o.box("kunit", xe - Bg["d"], Y(8), fz0 + 0.3, xe - Bg["d"] + 1.8, Y(Bg["bay_h"] - 0.3), fz1 - 0.3)   # the plain cupboard in front: a door
    o.box("khandle", xe - Bg["d"] - 1.8, Y(Bg["bay_h"] - 12), (fz0 + fz1) / 2 - 7, xe - Bg["d"], Y(Bg["bay_h"] - 10), (fz0 + fz1) / 2 + 7)
    o.box("kunit", xe - Bg["d"] + 1.8, Y(8), fz0, xe, Y(Bg["bay_h"]), fz1)
    o.box("black", xe - Bg["d"] + 3, Y(0), fz0, xe, Y(8), fz1)
    o.box("kunit", xe - 2.0, Y(0), bz0, xe, Y(1.0), bz1_)
    run_over(fz0, bz1_, Bg["d"], Bg["bay_h"], Bg["shelf_d"], Bg["shelves"], Bg["top_d"])
    o.box("storebox", xe - 20, Y(86.4), fz0 + 6, xe - 4, Y(100), fz0 + 40)
    St = L["store"]
    o.item("kopt.larder.store", "Two bag bays and a tall cupboard", "lower_store", src=St["src"], measure=False)
    for (za, zb), white in zip(St["bays"], (True, False)):
        bag_bay(za, zb, white, St["d"])
    tz0, tz1 = St["tall"]                                                                           # the tall cupboard at the front, the bays beside the fridge
    o.box("kunit", xe - St["d"], Y(8), tz0, xe - St["d"] + 1.8, Y(St["tall_h"]), tz1)
    o.box("khandle", xe - St["d"] - 1.8, Y(100), tz1 - 4.6, xe - St["d"], Y(130), tz1 - 3)
    o.box("kunit", xe - St["d"] + 1.8, Y(8), tz0, xe, Y(St["tall_h"]), tz1)
    o.box("kunit", xe - 2.0, Y(0), St["bays"][0][0], xe, Y(1.0), St["bays"][-1][1])
    run_over(St["bays"][0][0], St["bays"][-1][1], St["d"], St["bay_h"], 22.0, St["shelves"], 30.0)
    o.box("black", xe - St["d"] + 3, Y(0), tz0, xe, Y(8), tz1)
    # N790: one-jar-deep shelves on the stair wall (15 deep, 22 apart, a thin rail on each), the two canvas bags on pegboard hooks by the door
    Sl = L["slim"]; sz0, sz1 = Sl["z"]; sx = xe - Sl["d"]; lv = Sl["levels"]
    o.item("kopt.larder.slim", "One-jar-deep shelves and bag hooks", "lower_store", src=Sl["src"], measure=False)
    for zu in (sz0, (sz0 + sz1) / 2 - 0.9, sz1 - 1.8):
        o.box("oak", sx, Y(0), zu, xe, Y(lv[-1] + 1.8), zu + 1.8)
    for k, h in enumerate(lv):
        o.box("oak", sx, Y(h), sz0, xe, Y(h + 1.8), sz1)
        o.box("steel", sx, Y(h + 4.0), sz0 + 1.8, sx + 0.4, Y(h + 4.6), sz1 - 1.8)             # a thin rail, so a jar can't walk off
        top, xc, z = Y(h + 1.8), xe - Sl["d"] / 2, sz0 + 6.0
        if k == len(lv) - 1:                                                                 # the top: slim boxes for spares
            while z + 24 < sz1:
                o.box("storebox", sx + 1.5, top, z, xe - 1.5, top + 20, z + 24); z += 27
            continue
        while z < sz1 - 7:                                                                   # one row: jars, tins, bottles, nothing hidden
            kind = (k + int(z / 11)) % 3
            if kind == 0:
                o.lathe("jar", xc, top, z + 3, [(0, 0), (4.2, 0), (4.4, 14.5), (3.6, 16), (0, 16)])
                o.lathe("pine", xc, top + 16, z + 3, [(0, 0), (3.8, 0), (3.8, 2.2), (0, 2.2)])
            elif kind == 1:
                o.lathe("steel", xc, top, z + 3, [(0, 0), (3.7, 0), (3.7, 10.8), (0, 10.8)])
                o.lathe("book%d" % ((k + int(z)) % 6), xc, top + 1.5, z + 3, [(3.72, 0), (3.78, 0), (3.78, 7.5), (3.72, 7.5)])
            else:
                o.lathe("glass_dark" if int(z) % 2 else "glass", xc, top, z + 3, [(0, 0), (3.0, 0), (3.0, 12), (1.1, 15.5), (1.0, 18), (0, 18)])
            z += 11.0
    o = o_                                                                                           # the pegboard stays on the door's wall
    Pg = Sl["peg"]; pz0, pz1 = Pg["z"]; bw, bh, bo = Sl["bag"]; hy = Sl["hook_y"]
    o.box("pegboard", x0, Y(Pg["y"][0]), pz0, x0 + 1.2, Y(Pg["y"][1]), pz1)                        # a white pegboard on the wall by the door
    for i, (zc, m) in enumerate(((pz0 + 3 + bw / 2, "pc_white"), (pz1 - 3 - bw / 2, "recycle"))):  # the white bag, the blue bag, each on two hooks
        for dz in (-9, 9):
            o.box("black", x0 + 1.2, Y(hy - 0.6), zc + dz - 0.4, x0 + 5.0, Y(hy + 0.6), zc + dz + 0.4)
        o.box(m, x0 + 1.4, Y(hy - 6 - bh), zc - bw / 2, x0 + 1.4 + bo, Y(hy - 6), zc + bw / 2)          # the bag, part full
        for dz in (-9, 9):
            o.box(m, x0 + 3.4, Y(hy - 6), zc + dz - 1.2, x0 + 4.4, Y(hy + 0.6), zc + dz + 1.2)          # its handles up to the hooks
    o.box("oak", x0 + 1.2, Y(150), pz0 + 2, x0 + 13, Y(151.8), pz1 - 2)                               # a pegboard shelf over them: tea towels, foil, bags
    for j in range(3):
        o.box("storebox", x0 + 2.0, Y(151.8), pz0 + 5 + j * 25, x0 + 12, Y(166), pz0 + 27 + j * 25)
    o = _UnderSlope(o_, sl_["dx"], sb["x0"], lambda z: Y(soff(z)) - sl_["clear"])
    # N922: oak crates on a frame (30 deep, floor to 170): three tiers of slide-out crates for veg, tins and spares, a bread bin on the top
    Cr = L["crates"]; cz0, cz1 = Cr["z"]; cx = xe - Cr["d"]
    o.item("kopt.larder.crates", "Oak crates on a frame", "lower_store", src=Cr["src"], measure=False)
    for zu in (cz0, (cz0 + cz1) / 2 - 0.9, cz1 - 1.8):
        o.box("oak", cx, Y(0), zu, xe, Y(Cr["levels"][-1] + 1.8), zu + 1.8)
    for h in (0.0,) + tuple(Cr["levels"]):
        o.box("oak", cx, Y(h), cz0, xe, Y(h + 1.8), cz1)
    for t, h in enumerate(Cr["levels"][:-1]):
        for bz in (cz0 + 2.4, (cz0 + cz1) / 2 + 0.6):
            o.box("storebox", cx + 1.5 + 6 * (t % 2), Y(h + 1.8), bz, xe - 1.5, Y(h + 1.8 + 26), bz + (cz1 - cz0) / 2 - 3.6)
    o.box("pine", cx + 4, Y(Cr["levels"][-1] + 1.8), cz0 + 8, xe - 4, Y(Cr["levels"][-1] + 1.8 + 18), cz0 + 46)   # a bread bin
    # N791: a pantry with a coffee station: drawer-and-door base, oak worktop, the machine side-on and a kettle, glass wall cupboards, a bottle rack
    Co = L["coffee"]; cz_0, cz_1 = Co["z"]; fx = xe - Co["d"]; bh_ = Co["base_h"]
    o.item("kopt.larder.coffee", "A pantry with a coffee station", "lower_store", src=Co["src"], measure=False)
    o.box("black", fx + 3, Y(0), cz_0, xe, Y(8), cz_1)                                               # the plinth
    o.box("kunit", fx + 1.8, Y(8), cz_0, xe, Y(bh_), cz_1)                                           # the carcass
    nb = 3; wb = (cz_1 - cz_0) / nb
    for i in range(nb):
        za, zb = cz_0 + i * wb + 0.3, cz_0 + (i + 1) * wb - 0.3; zm = (za + zb) / 2
        o.box("kunit", fx, Y(8.3), za, fx + 1.8, Y(bh_ - 17), zb)                                    # a door
        o.box("kunit", fx, Y(bh_ - 16.4), za, fx + 1.8, Y(bh_ - 0.3), zb)                            # a drawer over it
        o.box("khandle", fx - 1.8, Y(bh_ - 9), zm - 7, fx, Y(bh_ - 7.4), zm + 7)
        o.box("khandle", fx - 1.8, Y(bh_ - 30), zm - 7, fx, Y(bh_ - 28.4), zm + 7)
    wt = bh_ + Co["top"]
    o.box("oak", xe - 30, Y(bh_), cz_0, xe, Y(wt), cz_1)                                              # the oak worktop
    mw, md, mh = Co["machine"]                                                                     # the capsule machine side-on, its cup tray to the front
    o.box("black_app", xe - 4 - mw, Y(wt), cz_0 + 8, xe - 4, Y(wt + mh), cz_0 + 8 + md)
    o.box("chrome", xe - 4 - mw - 0.4, Y(wt + 3), cz_0 + 8 + md - 9, xe - 4 + 0.4, Y(wt + 3.8), cz_0 + 8 + md - 1)
    o.lathe("pot", xe - 4 - mw / 2, Y(wt + 3.8), cz_0 + 8 + md - 5, [(0, 0), (2.8, 0), (3.4, 7), (0, 7)])   # a cup on its tray
    o.lathe("steel", xe - 15, Y(wt), cz_0 + 64, [(0, 0), (8, 0), (8.5, 4), (7.5, 20), (4, 23), (0, 23)])  # the kettle
    o.box("black", xe - 15 - 1, Y(wt + 6), cz_0 + 72, xe - 15 + 1, Y(wt + 20), cz_0 + 75)                 # its handle
    o.box("bin_white", xe - 1.2, Y(wt + 14), cz_0 + 50, xe, Y(wt + 22.6), cz_0 + 64)                     # a new double socket over the worktop
    for z in (cz_0 + 88, cz_0 + 98):                                                                  # a jar of coffee, one of tea
        o.lathe("jar", xe - 14, Y(wt), z, [(0, 0), (4.2, 0), (4.4, 14), (0, 14)])
        o.lathe("oak", xe - 14, Y(wt + 14), z, [(0, 0), (4.4, 0), (4.4, 2), (0, 2)])
    w0, w1 = Co["wall"]
    o.box("steel", fx + 3, Y(w0 - 8.6), cz_0 + 40, fx + 3.6, Y(w0 - 8), cz_1 - 6)                     # the mug rail, mugs hung on it
    for k in range(6):
        zm = cz_0 + 46 + k * 11
        o.box("steel", fx + 3, Y(w0 - 12), zm - 0.2, fx + 3.6, Y(w0 - 8.6), zm + 0.2)
        o.lathe("book%d" % (k % 6) if k % 2 else "pot", fx + 3.3, Y(w0 - 22), zm, [(0, 0), (3.6, 0), (4.0, 9.5), (0, 9.5)])
    o.box("kunit", fx + 1.8, Y(w0), cz_0, xe, Y(w1), cz_1)                                            # glass-fronted wall cupboards over it
    o.box("led", fx + 3, Y(w0 - 0.6), cz_0 + 3, fx + 4.5, Y(w0), cz_1 - 3)                             # a warm strip under them
    for i in range(nb):
        za, zb = cz_0 + i * wb + 0.3, cz_0 + (i + 1) * wb - 0.3
        o.box("kunit", fx, Y(w0 + 0.3), za, fx + 1.8, Y(w0 + 5), zb); o.box("kunit", fx, Y(w1 - 5), za, fx + 1.8, Y(w1 - 0.3), zb)
        o.box("kunit", fx, Y(w0 + 5), za, fx + 1.8, Y(w1 - 5), za + 4.7); o.box("kunit", fx, Y(w0 + 5), zb - 4.7, fx + 1.8, Y(w1 - 5), zb)
        o.box("glass", fx + 0.6, Y(w0 + 5), za + 4.7, fx + 1.2, Y(w1 - 5), zb - 4.7)                     # its glass, the jars seen through it
        o.box("khandle", fx - 1.8, Y(w0 + 3), (zb if i < nb - 1 else za) - (5.5 if i < nb - 1 else -4.0), fx, Y(w0 + 16), (zb if i < nb - 1 else za) - (4.0 if i < nb - 1 else -5.5))
        for z in range(int(za) + 7, int(zb) - 7, 9):
            o.lathe("jar", xe - 12, Y(w0 + 1), z + 3, [(0, 0), (3.8, 0), (4.0, 15), (0, 15)])
            o.lathe("glass", xe - 12, Y(w0 + 33), z + 3, [(0, 0), (3.8, 0), (4.0, 12), (0, 12)])
        o.box("birch", fx + 1.8, Y(w0 + 31), za, xe, Y(w0 + 32.6), zb)                                 # a shelf inside
    rz0, rz1 = Co["rack"]; rh = Co["rack_h"]                                                         # the bottle rack, bottles below, boxes above
    o.box("oak", fx, Y(0), rz0, xe, Y(rh), rz0 + 1.8); o.box("oak", fx, Y(0), rz1 - 1.8, xe, Y(rh), rz1)
    o.box("oak", fx, Y(rh - 1.8), rz0, xe, Y(rh), rz1)
    for k in range(12):
        h = 4.0 + k * 10.0
        o.box("oak", fx, Y(h), rz0 + 1.8, xe, Y(h + 1.2), rz1 - 1.8)
        if k < 11:
            for j in range(3):
                o.tube(("btl_green", "glass_dark", "btl_brown")[(k + j) % 3], "x", fx + 1, xe - 3, Y(h + 5.4), rz0 + 7 + j * 9, 3.6, 8)
    for h in (130.0, 168.0):
        o.box("oak", fx, Y(h), rz0 + 1.8, xe, Y(h + 1.8), rz1 - 1.8)
        o.box("storebox", fx + 3, Y(h + 1.8), rz0 + 3, xe - 3, Y(h + 26), rz1 - 3)
    o = o_
    # N810: a litter drawer in the void under the stairs (22_kitopts.js slot 196), in place of the stair wall's designs (it hides them): a
    # birch front flush with the wall, the cat's way in at its back end (away from the door), a vent grille over it, the tray on
    # full-extension runners (pull it out to scoop); the larder's shelves past it. survey_data.LITTER
    Lt = D.LITTER; Ll = Lt["larder"]; tw, td, th = Lt["tray"]; hw_, hh_ = Lt["hole"]; lz0, lz1 = Ll["z"]
    o.item("kopt.larder.litter", "A litter drawer under the stairs", "lower_store", src=Lt["src"], measure=False)
    lh = soff(lz0) - U["clear"]                                      # under the slope at its low end
    hz1 = lz1 - 6; hz0 = hz1 - hw_                                   # the way in
    fa, fb = xe - 1.4, xe
    o.box("birch", fa, Y(1.0), lz0 + 0.2, fb, Y(lh), hz0)            # the front, round the way in
    o.box("birch", fa, Y(1.0), hz1, fb, Y(lh), lz1 - 0.2)
    o.box("birch", fa, Y(4.0 + hh_), hz0, fb, Y(lh), hz1)
    o.box("birch", fa, Y(1.0), hz0, fb, Y(4.0), hz1)
    o.tube("birch", "x", fa, fb, (hz0 + hz1) / 2, Y(4.0 + hh_), hw_ / 2 - 0.1, 14)   # its round top
    for zz in (hz0 - 1.2, hz1):                                      # an oak lining round the way in
        o.box("oak", fa - 0.4, Y(4.0), zz, fb + 2.0, Y(4.0 + hh_), zz + 1.2)
    o.box("black", fb + 2.0, Y(1.0), hz0, fb + 2.4, Y(4.0 + hh_ + hw_ / 2), hz1)        # the dark inside, seen through it
    o.box("pnt_grey", fb + 4, Y(2.0), lz0 + 4, fb + 4 + tw, Y(2.0 + th), lz0 + 4 + td)   # the tray and its litter
    o.box("pnt_beige", fb + 6, Y(2.0 + th - 6), lz0 + 6, fb + 2 + tw, Y(2.0 + th - 5), lz0 + 2 + td)
    for k in range(5):                                               # the vent grille, a carbon filter behind it
        o.box("steel", fa - 0.3, Y(lh - 14 + k * 2.2), lz0 + 8, fa, Y(lh - 13 + k * 2.2), lz0 + 40)
    o.box("black", fa - 1.2, Y(lh - 20), lz0 + 46, fa, Y(lh - 17), lz0 + 60)            # the finger pull
    o.box("gap", xe - 0.3, Y(0), lz0 - 0.4, xe, Y(1.0), lz1 + 0.4)
    pantry(*Ll["shelves"], crates=False)
    # N663: the cat home, in place of the cleaning cupboard's contents (a choice, Designs card, slot 190), laid out as survey_data.CAT_HOME:
    # x from the far wall (X), z from the north wall (Zn). The north wall has the vent (x 258 to 284, a framed arch in this design)
    Ch = D.CAT_HOME; cxa, cz0, cz1 = cu["x0"] + 2.0, cu["z0"] + 2.0, cu["z1"]
    X = lambda x: cxa + (x - 190.5)
    Zn = lambda z: cz0 + z
    def bed_round(x, y, z, r, cush, rim):                                                              # N681: a round bed, a plump rim round a soft dip
        o.lathe(rim, x, Y(y), z, [(0, 0), (r, 0), (r, 7), (r - 4, 9), (r - 8, 6), (r - 8, 2.5), (0, 2.5)])
        o.lathe(cush, x, Y(y), z, [(0, 2.5), (r - 8, 2.5), (r - 8, 4.0), (0, 4.5)])
    def bed_box(xa, y, za, xb, zb, cush, rim):                                                          # a square bed: a base, a bolstered rim on four sides
        o.box(cush, xa, Y(y), za, xb, Y(y + 4.5), zb)
        for bx0, bz0, bx1, bz1 in ((xa, za, xb, za + 3.0), (xa, zb - 3.0, xb, zb), (xa, za, xa + 3.0, zb), (xb - 3.0, za, xb, zb)):
            o.box(rim, bx0, Y(y + 4.5), bz0, bx1, Y(y + 10.0), bz1)
    def cat_pad(xa, xb, y, za, zb):                                                                     # N823: the Pet Remedy heated pad (survey_data.CAT_HEAT) under a fleece on a shelf top, cut down to fit it; its cable down to the trunking
        o.box("cloth5", X(xa), Y(y), za, X(xb), Y(y + 1.0), zb)
        o.box("cloth4", X(xa) + 1.0, Y(y + 1.0), za + 1.0, X(xb) - 1.0, Y(y + 3.6), zb - 1.0)
        o.box("cloth5", X(xa) - 1.2, Y(y - 30), zb - 1.0, X(xa) - 0.2, Y(y + 1.0), zb)
    def cat_light(x, z):                                                                                  # a soft warm pendant (a piece to look at; the room's lights stay as they are)
        o.lathe("pc_white", x, Y(CEIL - 1.5), z, [(0, 0), (5, 0), (5, 1.5), (0, 1.5)])
        o.tube("black", "y", Y(CEIL - 22), Y(CEIL - 1.5), x, z, 0.3, 4)
        o.lathe("cloth6", x, Y(CEIL - 34), z, [(0, 0), (4, 0), (10, 12), (9.4, 12), (3.4, 0.6), (0, 0.6)])
        o.lathe("bulb", x, Y(CEIL - 35), z, [(0, 0), (2.6, 0), (3.2, 3), (2, 6), (0, 6.4)])
    def cat_feed(style, xa, xb, za, zb, water):                                                    # N923: her bowls (survey_data.CAT_FOOD: 2 wet steel, a china
        Fd_ = D.CAT_FOOD; w2, dr, wa = Fd_["wet"] / 2, Fd_["dry"] / 2, Fd_["water"] / 2               # dry plate, a steel water bowl) in every cat layout, a way each
        def wet(x, y, z):
            o.lathe("steel", x, Y(y), z, [(0, 0), (w2 - 1.5, 0), (w2, 4), (w2 - 0.8, 4), (w2 - 2.2, 0.8), (0, 0.8)])
            o.lathe("cloth6", x, Y(y + 0.8), z, [(0, 0), (w2 - 2.4, 0), (w2 - 2.6, 1.4), (0, 2.2)])
        def dry(x, y, z):
            o.lathe("sanitary", x, Y(y), z, [(0, 0), (dr - 2.5, 0), (dr, 2.5), (dr - 0.6, 2.5), (dr - 3.0, 0.7), (0, 0.7)])
            for dx_, dz_ in ((-2, 0), (1, 1.5), (0, -2), (2.5, -0.5)):
                o.box("pine_dark", x + dx_ - 0.6, Y(y + 0.7), z + dz_ - 0.6, x + dx_ + 0.6, Y(y + 1.7), z + dz_ + 0.6)
        xm, zm = (xa + xb) / 2, (za + zb) / 2
        if style == "raised":                                                                          # an oak stand 12 high, the three set into its top
            o.box("oak", xa, Y(10), za, xb, Y(12), zb)
            for lx in (xa + 1, xb - 3):
                o.box("oak", lx, Y(0), za + 1, lx + 2, Y(10), zb - 1)
            for x in (xa + w2 + 1, xa + 3 * w2 + 2):
                wet(x, 12, zm)
            dry(xb - dr - 2, 12, zm)
        elif style == "tray":                                                                          # a lipped oak tray on the floor, wipe-clean
            o.box("oak", xa, Y(0), za, xb, Y(1.0), zb)
            for bx0, bz0, bx1, bz1 in ((xa, za, xb, za + 1.2), (xa, zb - 1.2, xb, zb), (xa, za, xa + 1.2, zb), (xb - 1.2, za, xb, zb)):
                o.box("oak", bx0, Y(1.0), bz0, bx1, Y(2.5), bz1)
            wet(xa + w2 + 2, 1.0, za + w2 + 2); wet(xb - w2 - 2, 1.0, za + w2 + 2); dry(xm, 1.0, zb - dr - 1.5)
        else:                                                                                          # on a mat, as the cat tree's
            o.box("cloth5", xa, Y(0), za, xb, Y(0.4), zb)
            wet(xa + w2 + 0.5, 0.4, za + w2 + 0.5); wet(xb - w2 - 0.5, 0.4, za + w2 + 0.5); dry(xm, 0.4, zb - dr - 0.5)
        wx, wy, wz, fountain = water                                                                   # the water apart from the food
        if fountain:                                                                                   # a ceramic fountain (white, a steel top)
            o.lathe("pc_white", wx, Y(wy), wz, [(0, 0), (9, 0), (9.5, 8), (8.5, 9), (0, 9)])
            o.lathe("steel", wx, Y(wy + 9), wz, [(0, 0), (4, 0), (3.6, 2.4), (0, 3)])
        else:
            o.lathe("steel", wx, Y(wy), wz, [(0, 0), (wa - 2, 0), (wa, 6), (wa - 0.8, 6), (wa - 2.6, 0.8), (0, 0.8)])
            o.lathe("glass", wx, Y(wy + 0.8), wz, [(0, 0), (wa - 2.8, 0), (wa - 1.2, 4.6), (0, 4.6)])
    o.item("kopt.cat.home", "A cat home in the cupboard", "kitchen_cupboard", src=Ch["src"], measure=False)
    for i, (h, xa, xb, dp) in enumerate(Ch["steps"]):               # a stair of shelves on the south wall: 38 apart, transit 25 deep, lounges 40
        o.box("birch", X(xa), Y(h), cz1 - dp, X(xb), Y(h + 2.4), cz1)
        o.box(("cloth4", "cloth0", "cloth6", "cloth4", "cloth6")[i], X(xa) + 1, Y(h + 2.4), cz1 - dp + 1, X(xb) - 1, Y(h + 4.4), cz1 - 1)   # a carpet pad, a faux-fur one
        o.box("pine", X(xa), Y(h - 4), cz1 - dp + 3, X(xa) + 1.8, Y(h), cz1 - 2)                                      # a bracket under each end
        o.box("pine", X(xb) - 1.8, Y(h - 4), cz1 - dp + 3, X(xb), Y(h), cz1 - 2)
    h3, xa3, xb3, dp3 = Ch["steps"][2]                                # the hideaway on the third lounge, a round way in facing the room
    o.box("cloth0", X(xa3) + 2, Y(h3 + 4.4), cz1 - dp3 + 2, X(xb3) - 2, Y(h3 + 30), cz1 - 1)
    o.prism("black", "z", cz1 - dp3 + 1.2, cz1 - dp3 + 2.0, [(X(xa3) + 20 + 8.5 * math.cos(t * math.pi / 8), Y(h3 + 15) + 8.5 * math.sin(t * math.pi / 8)) for t in range(16)])
    h5, xa5, xb5, dp5 = Ch["steps"][4]                                # the lookout: the top lounge by the door, its high grille to look out of
    o.box("cloth2", X(xa5) + 2, Y(h5 + 4.4), cz1 - dp5 + 2, X(xb5) - 2, Y(h5 + 9), cz1 - 2)                          # a thick bolster bed on it
    o.box("led", X(xa5) + 2, Y(h5 - 0.6), cz1 - dp5 + 3, X(xb5) - 2, Y(h5), cz1 - dp5 + 4.5)                          # a warm strip under it (a finish, not a light)
    px, pz = X(206.0), Zn(15.0)                                                                          # the tree: a sisal post to a landing level with step 2 (clear of the shelves above)
    o.box("pine", px - 13, Y(0), pz - 13, px + 13, Y(2.4), pz + 13)                                    # on a 30 base,
    o.tube("rattan", "y", Y(2.4), Y(76), px, pz, 4.5, 10)                                            # the post, up to a landing
    o.box("pine", px - 14, Y(76), pz - 14, px + 14, Y(78), pz + 13); o.box("cloth0", px - 13, Y(78), pz - 13, px + 13, Y(81), pz + 12)   # a perch round it, level with step 2
    o.box("rattan", cxa, Y(15), Zn(10), cxa + 1.6, Y(Ch["post_h"] + 15), Zn(40))                       # an 85 scratcher board on the far wall, 15 up
    o.box("rattan", X(268.0), Y(15), cz0, X(286.0), Y(Ch["post_h"] + 15), cz0 + 1.4)                  # and one on the north wall, east of the way in
    o.box("cloth6", X(260.0), Y(0), cz0, X(265.0), Y(60), cz0 + 1.2)                                   # a carpet strip up the wall beside the way in, to climb
    o.lathe("cloth2", X(273.0), Y(0), Zn(14.0), [(0, 0), (13, 0), (13, 8), (9, 17), (4, 20), (0, 20)])   # a dome bed in the corner, soft and enclosed
    o.tube("cloth1", "x", X(200.0), X(272.0), Y(11), Zn(45.0), 11.0, 12)                                # a tunnel under the shelves
    o.lathe("pot", X(204.0), Y(40.4), cz1 - 13.0, [(0, 0), (6, 0), (7, 9), (0, 9)])                    # cat grass on the first shelf, smell
    for dx_, dz_ in ((-3, -2), (0, 2), (3, -1), (-1, 3), (2, 3)):
        o.box("cloth3", X(204.0) + dx_, Y(49.4), cz1 - 13.0 + dz_, X(204.0) + dx_ + 0.6, Y(64), cz1 - 13.0 + dz_ + 0.6)
    for xs_, yb_, ym_ in ((254.0, 152.0, 128.0), (270.0, 190.0, 166.0)):                              # toys on cords under the shelves: a ball, a bell
        o.tube("steel", "y", Y(ym_), Y(yb_), X(xs_), cz1 - 10.0, 0.12, 4)
        o.lathe("cloth6" if xs_ < 260 else "brass", X(xs_), Y(ym_ - 5), cz1 - 10.0, [(0, 0), (2.5, 0), (3, 3), (2.5, 6), (0, 6)])
    o.tube("cloth2", "y", Y(CEIL - 30), Y(CEIL - 3), X(262.0), Zn(14.0), 0.2, 4)                       # a feather wand's cord hung from the ceiling,
    o.box("cloth1", X(262.0) - 1.5, Y(CEIL - 40), Zn(14.0) - 0.5, X(262.0) + 1.5, Y(CEIL - 30), Zn(14.0) + 0.5)   # its feathers
    cat_pad(196.0, 232.0, 38.0 + 4.4, cz1 - 25.0, cz1); cat_light(X(246.0), Zn(18.0))                       # N823: the heated pad on the first step, a soft pendant over the lobby
    bed_round(X(250.0), 80.4, cz1 - 14.0, 11.0, "cloth4", "cloth6")                                       # a second bed: a round one on step 2
    o.tube("rattan", "y", Y(100), Y(CEIL - 3), X(250.0), Zn(3.0), 1.3, 8); o.lathe("rattan", X(250.0), Y(96), Zn(3.0), [(0, 0), (3, 0), (4, 4), (3, 8), (0, 8)])   # a hanging sisal rope with a knot to bat and climb
    o.box("rattan", X(232.0), Y(0), cz0 + 4.0, X(252.0), Y(1.0), cz0 + 24.0)                              # a sisal mat just inside the way in (the lobby)
    cat_feed("raised", 238.0, 284.0, 12.0, 30.0, (216.0, 0.0, 25.0, False))                               # N923: a raised oak feeder, the water under the shelves
    # N671: two more cat layouts, clearly different from the stair. The way in (centre of the north wall, x 227.6 to 253.6, from the floor)
    # keeps a lobby clear: x 224 to 257, z 0 to 26 from the north wall, floor to 40, in every design.
    o.item("kopt.cat.tree", "A cat tree and ledges in the cupboard", "kitchen_cupboard", src=Ch["src"], measure=False)
    tx_, tz_ = X(209.0), cz1 - 15.0                                                                       # the tree in the south-west corner: a sisal post to the ceiling,
    o.tube("rattan", "y", Y(0), Y(CEIL - 3), tx_, tz_, 5.0, 10)
    for k_, (h_, dx_) in enumerate(((42, 0.0), (84, 11.0), (126, 0.0), (168, 11.0))):                       # four round-cornered platforms, staggered, 42 apart
        o.box("birch", tx_ - 15 + dx_, Y(h_), tz_ - 14, tx_ + 15 + dx_, Y(h_ + 2.4), min(tz_ + 14, cz1))
        o.box(("cloth4", "cloth0", "cloth6", "cloth2")[k_], tx_ - 14 + dx_, Y(h_ + 2.4), tz_ - 13, tx_ + 14 + dx_, Y(h_ + 5), min(tz_ + 13, cz1 - 0.5))
    o.box("cloth6", tx_ - 14, Y(0), tz_ - 14, tx_ + 14, Y(1.2), min(tz_ + 14, cz1))                           # a carpet base
    for h_, xa_, xb_ in ((110, 226.0, 288.0), (150, 244.0, 288.0), (190, 262.0, 288.0)):                    # ledges along the south wall, 25 deep, 40 apart, rising to the door
        o.box("birch", X(xa_), Y(h_), cz1 - 25.0, X(xb_), Y(h_ + 2.4), cz1)
        o.box("cloth4" if h_ == 150 else "cloth6", X(xa_) + 1, Y(h_ + 2.4), cz1 - 24.0, X(xb_) - 1, Y(h_ + 4.4), cz1 - 1)
        o.box("pine", X(xa_), Y(h_ - 4), cz1 - 22.0, X(xa_) + 1.8, Y(h_), cz1 - 2); o.box("pine", X(xb_) - 1.8, Y(h_ - 4), cz1 - 22.0, X(xb_), Y(h_), cz1 - 2)
    o.box("cloth2", X(266.0), Y(194.4), cz1 - 22.0, X(286.0), Y(200.0), cz1 - 3.0)                           # a lookout bolster on the top ledge by the door
    o.box("led", X(228.0), Y(109.4), cz1 - 21.0, X(286.0), Y(110.0), cz1 - 20.0)                              # a warm strip under the low ledge (a finish, not a light)
    o.box("birch", X(194.0), Y(120), cz0 + 4.0, X(219.0), Y(122.4), cz0 + 26.0); o.box("cloth6", X(195.0), Y(122.4), cz0 + 5.0, X(218.0), Y(124.4), cz0 + 25.0)   # a west-wall ledge, clear of the way in
    Ht, Fd = D.CAT_HEAT, D.CAT_FOOD                                                                            # N795: the warm shelf at 60 (was the hammock), the heat pad on it under a fleece
    hx0_, hx1_ = X(Ht["shelf_x"][0]), X(Ht["shelf_x"][1]); hy_ = Ht["shelf_y"]; pw_, pd_ = Ht["pad"]
    o.box("oak", hx0_, Y(hy_), cz1 - pd_ - 1, hx1_, Y(hy_ + 2.4), cz1)
    o.box("pine", hx0_, Y(hy_ - 5), cz1 - pd_ + 2, hx0_ + 1.8, Y(hy_), cz1 - 2); o.box("pine", hx1_ - 1.8, Y(hy_ - 5), cz1 - pd_ + 2, hx1_, Y(hy_), cz1 - 2)
    o.box("cloth5", hx0_ + 0.2, Y(hy_ + 2.4), cz1 - pd_ - 0.5, hx0_ + pw_ - 0.2, Y(hy_ + 3.4), cz1 - 0.5)          # the Pet Remedy pad, 42 x 38, grey
    o.box("cloth4", hx0_ + 1.0, Y(hy_ + 3.4), cz1 - pd_ + 0.5, hx0_ + pw_ - 1.0, Y(hy_ + 6.0), cz1 - 1.5)           # a fleece over it (its maker's advice)
    o.box("cloth5", hx0_ - 2.0, Y(hy_ - 2.0), cz1 - 1.6, hx0_ + 3.0, Y(hy_ + 3.4), cz1)                             # its cable down off the shelf to the trunking
    mx0, mx1, mz0, mz1 = Fd["mat"]                                                                              # N794: the food on a mat, under the warm shelf
    o.box("cloth5", X(mx0), Y(0), mz0, X(mx1), Y(0.4), mz1)
    for k_, xb_ in enumerate((mx0 + 8, mx0 + 21)):                                                             # two steel bowls for wet food
        o.lathe("steel", X(xb_), Y(0.4), mz0 + 7.5, [(0, 0), (Fd["wet"] / 2 - 1.5, 0), (Fd["wet"] / 2, 4), (Fd["wet"] / 2 - 0.8, 4), (Fd["wet"] / 2 - 2.2, 0.8), (0, 0.8)])
        o.lathe("cloth6", X(xb_), Y(1.2), mz0 + 7.5, [(0, 0), (Fd["wet"] / 2 - 2.4, 0), (Fd["wet"] / 2 - 2.6, 1.4), (0, 2.2)])
    o.lathe("sanitary", X(mx0 + 15), Y(0.4), mz1 - 8.5, [(0, 0), (Fd["dry"] / 2 - 2.5, 0), (Fd["dry"] / 2, 2.5), (Fd["dry"] / 2 - 0.6, 2.5), (Fd["dry"] / 2 - 3.0, 0.7), (0, 0.7)])   # the shallow china plate for dry food
    for dx_, dz_ in ((-2, 0), (1, 1.5), (0, -2), (2.5, -0.5), (-1, 2.5)):
        o.box("pine_dark", X(mx0 + 15) + dx_ - 0.6, Y(1.1), mz1 - 8.5 + dz_ - 0.6, X(mx0 + 15) + dx_ + 0.6, Y(2.1), mz1 - 8.5 + dz_ + 0.6)
    o.lathe("steel", X(206.0), Y(0), cz0 + 12.0, [(0, 0), (Fd["water"] / 2 - 2, 0), (Fd["water"] / 2, 6), (Fd["water"] / 2 - 0.8, 6), (Fd["water"] / 2 - 2.6, 0.8), (0, 0.8)])   # the water bowl, apart from the food
    o.lathe("glass", X(206.0), Y(0.8), cz0 + 12.0, [(0, 0), (Fd["water"] / 2 - 2.8, 0), (Fd["water"] / 2 - 1.2, 4.6), (0, 4.6)])
    tz_c = cz0 + Ht["socket"]["z"]                                                                              # the cable's trunking: down the far wall from the socket, round the corner, along to the shelf
    wx_ = cu["x0"]; sy_ = Ht["socket"]["y"]
    o.box("pc_white", wx_, Y(hy_ + 3), tz_c + 2.4, wx_ + 1.6, Y(sy_ - 4.5), tz_c + 4.0)
    o.box("pc_white", wx_, Y(hy_ + 3), tz_c + 2.4, wx_ + 1.6, Y(hy_ + 4.6), cz1)
    o.box("pc_white", wx_, Y(hy_ + 3), cz1 - 1.6, hx0_, Y(hy_ + 4.6), cz1)
    o.box("pc_white", wx_ + 1.4, Y(sy_ - 4), tz_c + 0.6, wx_ + 6.4, Y(sy_ + 3.5), tz_c + 6.6)                    # the pad's 12 V adaptor in the socket's right half
    o.box("rattan", X(266.0), Y(15), cz0, X(286.0), Y(100), cz0 + 1.4)                                       # a sisal board east of the way in
    o.box("rattan", X(232.0), Y(0), cz0 + 4.0, X(252.0), Y(1.0), cz0 + 24.0)                                  # a sisal mat just inside the way in (the lobby)
    o.lathe("pot", X(272.0), Y(114.4), cz1 - 12.0, [(0, 0), (6, 0), (7, 9), (0, 9)])                          # cat grass on the low ledge
    o.tube("steel", "y", Y(172), Y(189.6), X(275.0), cz1 - 12.0, 0.12, 4); o.lathe("cloth6", X(275.0), Y(166), cz1 - 12.0, [(0, 0), (2.5, 0), (3, 3), (2.5, 6), (0, 6)])   # a ball on a cord under the top ledge
    cat_light(X(236.0), Zn(12.0))                                                                          # N681: a soft pendant over the lobby (N795: the heat is the pad)
    bed_round(X(206.0), 124.4, cz0 + 15.0, 10.0, "cloth4", "cloth2")                                      # a second bed: a round one on the west ledge
    o.tube("cloth5", "x", X(260.0), X(286.0), Y(11), cz0 + 13.0, 10.0, 12)                                 # a play tunnel on the floor by the door
    o.box("rattan", X(262.0), Y(0), cz0 + 28.0, X(280.0), Y(16.0), cz0 + 44.0)                            # a sisal cube to scratch and sit on

    o.item("kopt.cat.dens", "Cosy cat dens in the cupboard", "kitchen_cupboard", src=Ch["src"], measure=False)
    o.box("birch", X(194.0), Y(0), cz1 - 30.0, X(252.0), Y(38.0), cz1)                                       # a bench along the south wall, 38 high, 30 deep: two dens
    o.box("cloth6", X(193.5), Y(38.0), cz1 - 31.0, X(252.5), Y(41.0), cz1)                                    # a carpet top
    for dxc in (208.0, 238.0):                                                                              # a round way into each den
        o.prism("black", "z", cz1 - 30.4, cz1 - 29.9, [(X(dxc) + 8.5 * math.cos(t * math.pi / 8), Y(18.0) + 8.5 * math.sin(t * math.pi / 8)) for t in range(16)])
    o.box("cloth0", X(222.0), Y(0.4), cz1 - 29.0, X(224.0), Y(36.0), cz1 - 1.0)                                # a soft divider between the dens
    for h_, xa_, xb_, mat_ in ((84, 194.0, 252.0, "cloth2"), (126, 194.0, 252.0, "cloth0"), (168, 220.0, 288.0, "cloth6")):   # three shelves, 42 apart, the top one a lookout
        o.box("birch", X(xa_), Y(h_), cz1 - 25.0, X(xb_), Y(h_ + 2.4), cz1)
        bed_box(X(xa_) + 2, h_ + 2.4, cz1 - 23.0, X(xb_) - 2, cz1 - 2.0, mat_, "cloth4" if mat_ != "cloth4" else "cloth6")   # a rimmed bed on each
        o.box("pine", X(xa_), Y(h_ - 4), cz1 - 22.0, X(xa_) + 1.8, Y(h_), cz1 - 2); o.box("pine", X(xb_) - 1.8, Y(h_ - 4), cz1 - 22.0, X(xb_), Y(h_), cz1 - 2)
    o.box("led", X(196.0), Y(83.4), cz1 - 21.0, X(250.0), Y(84.0), cz1 - 20.0)                                 # a warm strip under the first shelf
    px2, pz2 = X(272.0), cz1 - 24.0                                                                        # a sisal post east of the bench with two round perches
    o.tube("rattan", "y", Y(0), Y(166), px2, pz2, 4.5, 10)
    o.lathe("cloth4", px2, Y(56), pz2, [(0, 0), (14, 0), (14, 3), (0, 3)]); o.lathe("cloth6", px2, Y(110), pz2, [(0, 0), (14, 0), (14, 3), (0, 3)])
    o.lathe("pot", X(200.0), Y(86.4), cz1 - 12.0, [(0, 0), (6, 0), (7, 9), (0, 9)])                           # cat grass on the first shelf
    o.box("rattan", X(266.0), Y(15), cz0, X(286.0), Y(100), cz0 + 1.4)                                       # a sisal board east of the way in
    o.box("rattan", X(194.0), Y(15), cz0, X(218.0), Y(100), cz0 + 1.4)                                       # and one west of it
    o.tube("steel", "y", Y(166), Y(150), X(236.0), cz1 - 27.0, 0.12, 4); o.lathe("cloth5", X(236.0), Y(145), cz1 - 27.0, [(0, 0), (2.5, 0), (3, 3), (2.5, 6), (0, 6)])   # a ball on a cord
    cat_pad(196.0, 220.0, 41.0, cz1 - 30.0, cz1); cat_light(X(236.0), cz0 + 20.0)                         # N823: the heated pad on the bench, a soft pendant over the lobby
    bed_round(X(238.0), 41.0, cz1 - 14.0, 11.0, "cloth2", "cloth6")                                       # a round bed on the bench's carpet top
    o.tube("cloth5", "x", X(260.0), X(286.0), Y(11), cz0 + 13.0, 10.0, 12)                                 # a play tunnel on the floor by the door
    cat_feed("tray", 258.0, 288.0, 6.0, 34.0, (240.0, 41.0, 22.0, True))                                   # N923: an oak tray of bowls by the door, a fountain on the bench
    # N792: the way in (the N664 hole, central on the wall from the floor, N670) gets a real cat flap in every cat layout: a painted board fills
    # the hole round the flap's cut-out (survey_data.CAT_FLAP, a PetSafe Staywell 4-way locking flap: an assumed size), the flap's white frame
    # on each face, its tunnel through the wall, its clear flap and the lock dial; the trim round the hole on the kitchen's face as before
    F = D.CAT_FLAP
    o.item("kopt.cat.flap", "A 4-way locking cat flap in the vent", "kitchen_cupboard", src=F["src"], measure=False)
    hx0, hx1, hy0, hy1 = D.WALL_HOLES[0]["a"], D.WALL_HOLES[0]["b"], D.WALL_HOLES[0]["y"][0], D.WALL_HOLES[0]["y"][1]
    zw0, zw1 = cu["z0"] - T_IN / 2 - 0.5, cu["z0"] + T_IN / 2 + 0.5
    fxc = (hx0 + hx1) / 2; cw, chh = F["cutout"]; cy0 = F["y"]; cy1 = cy0 + chh; cyc = (cy0 + cy1) / 2
    for xa_, xb_, ya_, yb_ in ((hx0, fxc - cw / 2, hy0, hy1), (fxc + cw / 2, hx1, hy0, hy1), (fxc - cw / 2, fxc + cw / 2, hy0, cy0), (fxc - cw / 2, fxc + cw / 2, cy1, hy1)):
        o.box("woodwork", xa_, Y(ya_), zw0 + 0.5, xb_, Y(yb_), zw1 - 0.5)                                    # the board round the cut-out
    fw_, fh_ = F["frame"]; ow, oh = F["opening"]
    for za_, zb_ in ((zw0 - 1.2, zw0 + 0.5), (zw1 - 0.5, zw1 + 1.2)):                                       # its frame, each face: a square round the opening
        for xa_, xb_, ya_, yb_ in ((fxc - fw_ / 2, fxc - ow / 2, cyc - fh_ / 2, cyc + fh_ / 2), (fxc + ow / 2, fxc + fw_ / 2, cyc - fh_ / 2, cyc + fh_ / 2),
                                   (fxc - ow / 2, fxc + ow / 2, cyc - fh_ / 2, cyc - oh / 2), (fxc - ow / 2, fxc + ow / 2, cyc + oh / 2, cyc + fh_ / 2)):
            o.box("pc_white", xa_, Y(ya_), za_, xb_, Y(yb_), zb_)
    for xa_, xb_, ya_, yb_ in ((fxc - cw / 2, fxc - ow / 2, cy0, cy1), (fxc + ow / 2, fxc + cw / 2, cy0, cy1), (fxc - ow / 2, fxc + ow / 2, cy0, cyc - oh / 2), (fxc - ow / 2, fxc + ow / 2, cyc + oh / 2, cy1)):
        o.box("pc_white", xa_, Y(ya_), zw0 + 0.5, xb_, Y(yb_), zw1 - 0.5)                                    # its tunnel through the wall
    o.box("glass", fxc - ow / 2 + 0.3, Y(cyc - oh / 2 + 0.3), (zw0 + zw1) / 2 - 0.2, fxc + ow / 2 - 0.3, Y(cyc + oh / 2), (zw0 + zw1) / 2 + 0.2)   # the clear flap
    o.box("black", fxc - 2.5, Y(cyc + oh / 2 + 0.6), zw0 - 1.8, fxc + 2.5, Y(cyc + fh_ / 2 - 0.6), zw0 - 1.2)  # the 4-way lock's dial, on the kitchen face
    for xa_, xb_, ya_, yb_ in ((hx0 - 3, hx0, max(hy0 - 2, 0.0), hy1 + 3), (hx1, hx1 + 3, max(hy0 - 2, 0.0), hy1 + 3), (hx0 - 3, hx1 + 3, hy1, hy1 + 3)) + (((hx0 - 3, hx1 + 3, hy0 - 2, hy0),) if hy0 > 2 else ()):
        o.box("woodwork", xa_, Y(ya_), zw0 - 0.8, xb_, Y(yb_), zw0)                                         # the trim round the hole, 3 wide, 0.8 proud
    # N793: the cupboard shared: a slatted oak screen with a gate (survey_data.CAT_SHARE) keeps the cleaning side by the door from the cats'
    Cs = D.CAT_SHARE; scx = X(Cs["screen_x"])
    o.item("kopt.cat.share", "Cats and cleaning, a screen between", "kitchen_cupboard", src=Cs["src"], measure=False)
    zz = cz0
    while zz < cz1 - 0.5:                                                                                   # the screen: oak slats 4 wide, 2 apart, floor to ceiling
        o.box("oak", scx, Y(0), zz, scx + 1.8, Y(CEIL - 1), min(zz + 4.0, cz1)); zz += 6.0
    o.box("oak", scx - 0.4, Y(0), cz0, scx + 2.2, Y(4), cz1); o.box("oak", scx - 0.4, Y(CEIL - 5), cz0, scx + 2.2, Y(CEIL - 1), cz1)   # its rails
    o.box("oak", scx - 0.4, Y(96), cz0, scx + 2.2, Y(100), cz1)
    for yh in (20.0, 160.0):                                                                                # the gate's hinges and its latch, on the cleaning side
        o.box("black", scx + 1.8, Y(yh), cz1 - 8, scx + 2.4, Y(yh + 7), cz1 - 6)
    o.box("brass", scx + 1.8, Y(110), cz0 + 6, scx + 3.2, Y(113), cz0 + 12)
    ex = cu["x1"]                                                                                           # the cleaning side, by the door
    o.box("pc_white", scx + 4, Y(0), cz0 + 3, scx + 20, Y(6), cz0 + 12); o.tube("steel", "y", Y(6), Y(108), scx + 12, cz0 + 9, 1.3, 8)   # the stick vacuum on its dock
    o.box("black", scx + 8, Y(70), cz0 + 4, scx + 16, Y(92), cz0 + 13); o.box("pc_white", scx + 9, Y(100), cz0 + 0.5, scx + 15, Y(112), cz0 + 3)
    for zc, head in ((cz0 + 22, "cloth4"), (cz0 + 30, "black")):                                            # the mop and the broom in their clips
        o.tube("pine", "y", Y(6), Y(130), ex - 6, zc, 1.1, 8)
        o.box(head, ex - 15, Y(0), zc - 3, ex - 1, Y(6), zc + 3)
    o.box("black", ex - 8, Y(118), cz0 + 18, ex - 0.5, Y(120), cz0 + 34)
    o.box("cloth1", scx + 2.4, Y(0), cz1 - 39, scx + 5.4, Y(122), cz1 - 1)                                  # the ironing board on end, against the screen
    o.box("pc_white", scx + 6, Y(150), cz1 - 15, ex - 1, Y(190), cz1)                                       # a cabinet for the sprays, locked, out of the cats' way
    o.box("kunit", scx + 6, Y(150.3), cz1 - 16.8, ex - 1, Y(189.7), cz1 - 15)
    o.box("brass", ex - 6, Y(166), cz1 - 18, ex - 4.5, Y(172), cz1 - 16.8)
    for i, (h, xa, xb, dp) in enumerate(Cs["shelves"]):                                                     # the cats' side: shelves 38 apart up the far wall to a lookout
        o.box("birch", X(xa), Y(h), cz1 - dp, X(xb), Y(h + 2.4), cz1)
        o.box(("cloth4", "cloth6", "cloth0", "cloth6")[i], X(xa) + 1, Y(h + 2.4), cz1 - dp + 1, X(xb) - 1, Y(h + 4.4), cz1 - 1)
        o.box("pine", X(xa), Y(h - 4), cz1 - dp + 3, X(xa) + 1.8, Y(h), cz1 - 2); o.box("pine", X(xb) - 1.8, Y(h - 4), cz1 - dp + 3, X(xb), Y(h), cz1 - 2)
    bed_round(X(210.0), 118.4, cz1 - 17.0, 12.0, "cloth4", "cloth6")                                       # a round bed on the third shelf
    o.box("cloth2", X(226.0), Y(158.4), cz1 - 31.0, X(253.0), Y(163.0), cz1 - 3.0)                          # a bolster on the lookout
    o.box("rattan", scx - 1.4, Y(15), cz0 + 30, scx, Y(100), cz0 + 54)                                      # a sisal board on the screen's cats' face
    o.lathe("cloth2", X(208.0), Y(0), Zn(14.0), [(0, 0), (13, 0), (13, 8), (9, 17), (4, 20), (0, 20)])       # a dome bed in the far corner
    o.lathe("pot", X(206.0), Y(42.4), cz1 - 12.0, [(0, 0), (6, 0), (7, 9), (0, 9)])                          # cat grass on the first shelf
    o.box("rattan", X(232.0), Y(0), cz0 + 4.0, X(252.0), Y(1.0), cz0 + 24.0)                                  # a sisal mat inside the way in
    cat_feed("mat", 230.0, 258.0, 7.0, 35.0, (214.0, 0.0, 28.0, False))                                    # N923: the bowls on a mat on the cats' side, water under the ledge
    cat_light(X(230.0), Zn(30.0))
    # N661 (the client, 28 Dec 2026: "better ways to incorporate the fridge freezer"): a gloss housing round the larder's fridge: a side
    # panel on its stair-wall side, a filler by the wall, a cupboard over it to 232, the doors in line with the fridge's (E, made to fit)
    o.item("kopt.fridge.housing", "A built-in housing round the larder fridge", "lower_store", src="client (28 Dec 2026) + E (made-to-fit panels, 18 mm)", measure=False)
    hx0, hx1, hz0 = x0 + 1.0, x0 + 1.0 + fw, bz1 - 61.4
    o.box("kunit", hx1, Y(0), hz0 - 1.8, hx1 + 2.3, Y(232), bz1)                                   # its side panel, floor to the cupboard's top
    o.box("kunit", x0, Y(0), hz0 - 1.8, hx0, Y(232), bz1)                                          # the filler by the wall
    o.box("kunit", hx0, Y(182), hz0 - 1.8, hx1, Y(232), bz1)                                       # the cupboard over it
    o.box("kunit", hx0, Y(181.8), hz0 - 3.6, hx1, Y(231.8), hz0 - 1.8)                             # its door, flush with the panels' fronts
    o.box("khandle", (hx0 + hx1) / 2 - 5, Y(184), hz0 - 6.4, (hx0 + hx1) / 2 + 5, Y(185.6), hz0 - 3.6)
    # N795: the cupboard's double socket on its far wall (from the door), 175 up; the fridge behind the wall plugs in through it
    Sk = D.CAT_HEAT["socket"]; skz = cu["z0"] + Sk["z"]
    o.item("cupboard.socket", "The cupboard's socket (the fridge's)", "kitchen_cupboard", src=D.CAT_HEAT["src"], measure=False)
    o.box("pc_white", cu["x0"], Y(Sk["y"] - 4.3), skz - 7.3, cu["x0"] + 1.2, Y(Sk["y"] + 4.3), skz + 7.3)
    for dz in (-3.6, 3.6):
        o.box("black", cu["x0"] + 1.2, Y(Sk["y"] - 1.0), skz + dz - 1.6, cu["x0"] + 1.4, Y(Sk["y"] + 1.6), skz + dz + 1.6)
    o.box("pc_white", cu["x0"] + 1.4, Y(Sk["y"] - 2.5), skz - 6.0, cu["x0"] + 4.4, Y(Sk["y"] + 2.0), skz - 1.4)   # the fridge's plug, its lead through the wall
    # ---- the cupboard: a cleaning cupboard
    o.item("cupboard.shelves", "The cleaning cupboard's shelves", "kitchen_cupboard", src=L["src"], data=("LARDER", "cupboard"), axis="z")
    C = L["cupboard"]; cx0, cz0, cz1 = cu["x0"], cu["z0"], cu["z1"]; cx1 = cx0 + C["d"]
    for h in C["levels"]:
        o.box("birch", cx0, Y(h), cz0, cx1, Y(h + 1.8), cz1)
        o.box("oak", cx1, Y(h), cz0, cx1 + 0.8, Y(h + 1.8), cz1)                                # N413: an oak nosing
        for bx in (cz0 + 3, cz0 + 21, cz0 + 40):                     # boxes, a roll pack, bottles
            o.box("storebox", cx0 + 3, Y(h + 1.8), bx, cx1 - 4, Y(h + 17), bx + 16)
    for zb_ in (cz0 + 1, cz1 - 2.6):                                  # its battens
        o.box("pine", cx0, Y(C["levels"][0] - 3), zb_, cx1, Y(C["levels"][0]), zb_ + 1.6)
    # the stick vacuum on its dock on the north side, the mop and broom by it, the bucket under
    vz, vx = cz0 + 9, cx1 + 14
    o.box("black", vx - 3, Y(95), cz0, vx + 3, Y(112), cz0 + 2.5)                        # the dock on the wall
    o.tube("steel", "y", Y(8), Y(98), vx, vz, 1.6, 10)                                   # the wand
    o.box("pc_white", vx - 4, Y(98), vz - 6, vx + 4, Y(122), vz + 6); o.box("glass_dark", vx - 3, Y(100), vz + 6, vx + 3, Y(112), vz + 6.4)
    o.box("black", vx - 13, Y(0), vz - 4, vx + 13, Y(6), vz + 5)                          # its floor head
    for k, mx in enumerate((cx1 + 34, cx1 + 42)):                                         # the mop and the broom on clips
        o.tube("pine", "y", Y(8 if k else 14), Y(128), mx, cz0 + 3, 1.2, 8)
        o.box("black", mx - 2, Y(110), cz0, mx + 2, Y(113), cz0 + 4.5)
        if k: o.box("black", mx - 13, Y(0), cz0 + 1, mx + 13, Y(8), cz0 + 6)
        else: o.lathe("cloth4", mx, Y(0), cz0 + 5, [(0, 0), (6, 0), (4.5, 14), (0, 14)])
    o.lathe("pnt_grey", cx0 + 16, Y(0), (cz0 + cz1) / 2, [(0, 0), (12.5, 0), (14, 26), (13.4, 27), (0, 27)])   # the mop bucket
    # the ironing board on its end against the south side
    o.box("cloth1", cx1 + 8, Y(4), cz1 - 4.2, cx1 + 46, Y(126), cz1 - 2.4)
    o.box("steel", cx1 + 12, Y(8), cz1 - 5.4, cx1 + 14, Y(116), cz1 - 4.2); o.box("steel", cx1 + 40, Y(8), cz1 - 5.4, cx1 + 42, Y(116), cz1 - 4.2)


def chalk_doors(o, floor):
    """The client's chalkboard doors: the store's and the cupboard's in the kitchen's cubby (at right angles, on your right as you walk
    in), and the airing cupboard's upstairs. Shut, on the room side of their openings; the cupboard's has its two vents."""
    y = FLOOR_Y[floor]
    for d in doors(floor):
        if d["id"] not in D.CHALK_DOORS:
            continue
        o.item(d["id"], *DOOR_NAMES.get(d["id"], (d["id"], "")), kind="door", src=door_src(d["id"]), data=door_data(d["id"]), axis=d["axis"])
        if d["axis"] == "x":
            z = d["line"] - 4
            o.box("chalk", d["a"] + 1, y, z, d["b"] - 1, y + D.DOOR_H - 1, z + 3.5)
            o.box("black", d["b"] - 12, y + 98, z - 3, d["b"] - 4, y + 101, z)
        else:
            x = d["line"] + 1
            o.box("chalk", x, y, d["a"] + 1, x + 3.5, y + D.DOOR_H - 1, d["b"] - 1)
            o.box("steel", x + 3.5, y + 98, d["b"] - 12, x + 6, y + 104, d["b"] - 6)
            if d["id"] == "cupboard_door":
                for ya, yb in ((22, 58), (160, 180)):
                    o.box("grille", x + 3.5, y + ya, d["a"] + 14, x + 4.5, y + yb, d["b"] - 14)


def office(o):
    """v61: bedroom 3, the office, as the client plans it: the straight oak desk along the shelf wall, the stacked monitors on a pole,
    the white PC under the desk, the keyboard, a desk chair; the overhead shelf (it stays; its plastic ivy out, 21 Nov), the white pegboard; the radiator
    under the window and the dark roller blind (the photos)."""
    O, y0 = D.OFFICE, FLOOR_Y["first"]
    W = WIDTH                                                      # the party wall's face
    d = O["desk"]
    o.item("office.desk", "The oak desk", "bed3", src="E (size), client (wall to wall)", data=("OFFICE", "desk"), axis="z")
    o.box("oak", d["x"][0], y0 + d["h"] - d["t"], d["z"][0], d["x"][1], y0 + d["h"], d["z"][1])
    for z in (d["z"][0] + 4, d["z"][1] - 16):                      # black steel legs, a frame each end (v68: clear of the radiator)
        o.box("black", d["x"][0] + 4, y0, z, d["x"][0] + 8, y0 + d["h"] - d["t"], z + 4)
        o.box("black", d["x"][1] - 8, y0, z, d["x"][1] - 4, y0 + d["h"] - d["t"], z + 4)
        o.box("black", d["x"][0] + 4, y0 + d["h"] - d["t"] - 5, z, d["x"][1] - 4, y0 + d["h"] - d["t"], z + 4)
    o.item("office.shelf", "The shelf over the desk", "bed3", src="F (the photo)", data=("OFFICE", "shelf"), axis="z")
    s = O["shelf"]
    o.box("black", W - s["d"], y0 + s["y"], s["z"][0], W, y0 + s["y"] + s["t"], s["z"][1])
    ys = y0 + s["y"] + s["t"]                                      # a row of books (their spines), a jar and a pot
    zb = s["z"][0] + 16
    for i, (wb, hb) in enumerate(((3.2, 22), (2.4, 20), (4.1, 24), (2.8, 19), (3.6, 23), (2.2, 21), (3.0, 18), (4.4, 24), (2.6, 22))):
        o.box("book%d" % (i * 5 % 6), W - 17, ys, zb, W - 3, ys + hb, zb + wb - 0.2); zb += wb
    o.box("book2", W - 17, ys, zb + 1, W - 3, ys + 4, zb + 25); o.box("book0", W - 16, ys + 4, zb + 2, W - 4, ys + 7, zb + 24)   # two lying flat
    o.lathe("jar", W - 10, ys, s["z"][0] + 72, [(0, 0), (4.5, 0), (5, 1), (5, 11), (3.5, 12.5), (3.5, 14), (0, 14)])
    o.lathe("pot", W - 10, ys, s["z"][1] - 32, [(0, 0), (4, 0), (5.5, 9), (6, 11), (0, 11)])
    o.item("office.pegboard", "The pegboard", "bed3", src="E (IKEA SKÅDIS size)", data=("OFFICE", "pegboard"), axis="z")
    pb = O["pegboard"]
    o.box("pegboard", W - 1.5, y0 + pb["y"][0], pb["z"][0], W, y0 + pb["y"][1], pb["z"][1])
    for i, z in enumerate((pb["z"][0] + 12, pb["z"][0] + 36, pb["z"][0] + 58)):
        o.box("upvc", W - 9, y0 + pb["y"][0] + 10 + i * 12, z, W - 1.5, y0 + pb["y"][0] + 20 + i * 12, z + 9)
    o.item("office.monitors", "The stacked monitors", "bed3", src="E (27-inch)", data=("OFFICE", "monitors"), axis="z", on="office.desk")
    m = O["monitors"]; zc = (m["z"][0] + m["z"][1]) / 2
    o.box("black", W - 12, y0 + d["h"], zc - 2, W - 8, y0 + m["y0"] + 2 * m["h"] + m["gap"] + 2, zc + 2)   # the pole
    for k in range(2):
        yb = y0 + m["y0"] + k * (m["h"] + m["gap"])
        o.box("black", W - 18, yb, m["z"][0], W - 17, yb + m["h"], m["z"][1])                 # a slim bezel, the back's housing rounded
        o.box("monitor_back", W - 17, yb + 3, m["z"][0] + 4, W - 13.5, yb + m["h"] - 3, m["z"][1] - 4)
        o.box("screen", W - 18.3, yb + 0.8, m["z"][0] + 0.8, W - 18, yb + m["h"] - 0.8, m["z"][1] - 0.8)
    o.item("office.keyboard", "Keyboard 1 (pink)", "bed3", src="E (full-size keyboard)", measure=False, axis="z", on="office.desk")   # its own piece, apart from the mouse (the client, 29 Dec)
    keyboard(o, "pink", "key_pink", d["x"][0] + 6, d["x"][0] + 19, zc - 18, zc + 18, y0 + d["h"])
    o.item("office.mouse", "Mouse 1", "bed3", src="E (a standard mouse)", measure=False, axis="z", on="office.desk")
    mouse(o, d["x"][0] + 11, zc + 27, y0 + d["h"])
    o.item("office.dual", "The side-by-side setup", "bed3", src="E (two 27-inch)", data=("OFFICE", "dual"), axis="z", on="office.desk")
    du = O["dual"]; zm = (du["z"][0] + du["z"][1]) / 2                # the second setup, side by side, by the window
    o.box("black", W - 22, y0 + d["h"], zm - 12, W - 6, y0 + d["h"] + 1.5, zm + 12)                          # the stand's foot
    o.box("black", W - 15, y0 + d["h"], zm - 2, W - 11, y0 + du["y0"] + du["h"] / 2, zm + 2)
    for za, zb in ((du["z"][0], zm - 0.5), (zm + 0.5, du["z"][1])):
        o.box("black", W - 21, y0 + du["y0"], za, W - 20, y0 + du["y0"] + du["h"], zb)
        o.box("monitor_back", W - 20, y0 + du["y0"] + 3, za + 3, W - 17, y0 + du["y0"] + du["h"] - 3, zb - 3)
        o.box("screen", W - 21.3, y0 + du["y0"] + 0.8, za + 0.8, W - 21, y0 + du["y0"] + du["h"] - 0.8, zb - 0.8)
    o.item("office.keyboard2", "Keyboard 2 (black)", "bed3", src="E (full-size keyboard)", measure=False, axis="z", on="office.desk")
    keyboard(o, "black", "key_dark", d["x"][0] + 6, d["x"][0] + 20, zm - 22, zm + 22, y0 + d["h"])
    o.item("office.mouse2", "Mouse 2", "bed3", src="E (a standard mouse)", measure=False, axis="z", on="office.desk")
    mouse(o, d["x"][0] + 11, zm + 31, y0 + d["h"])
    o.item("office.mic", "The mic on a boom arm off the shelf", "bed3", kind="decor", src="client (on the shelf over the desk); E (a shelf-clamp boom arm)", measure=False, on="office.shelf")
    mc = O["mic"]; mz = zm + mc["dz"]; xs, ys = W - s["d"], y0 + s["y"]                                    # 17 Dec, the client: the mic on a boom arm
    o.box("black", xs - 3, ys - 4, mz - 3, xs + 4, ys + s["t"] + 2, mz + 3)                               # clamped to the shelf's front edge, hanging
    def arm(a, b, r=1.0):                                                                                     # a slanted arm in x, y
        ux, uy = b[0] - a[0], b[1] - a[1]; n = math.hypot(ux, uy); nx, ny = -uy / n * r, ux / n * r
        o.prism("steel", "z", mz - r, mz + r, [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], sm=True)
    p0, p1, p2 = (xs, ys - 4), (xs - mc["elbow"][0], y0 + mc["elbow"][1]), (xs - mc["x"], y0 + mc["y"] + 4)
    arm(p0, p1); arm(p1, p2)
    o.box("black", p1[0] - 2, p1[1] - 2, mz - 2, p1[0] + 2, p1[1] + 2, mz + 2)                               # its elbow
    o.box("black", p2[0] - 3, y0 + mc["y"] - 16, mz - 3, p2[0] + 3, y0 + mc["y"] + 4, mz + 3)               # the mic in its shock mount, above the screens
    # the client: two of the artisan oak wall cube shelves on the wall behind the seats, and under them the 80 oak flip-up table on
    # its two lift-up arms, folded down (survey_data.OFFICE cubes, flip)
    C = O["cubes"]; xa, xb, t = C["x"], C["x"] + C["d"], C["t"]
    rows = (C["cols"], (C["cols"][2], C["cols"][0], C["cols"][1]), (C["cols"][1], C["cols"][2], C["cols"][0]), (C["cols"][0], C["cols"][2], C["cols"][1]))
    rh = (C["h"] - 5 * t) / 4
    for n, (za, zb) in enumerate(C["z"]):
        o.item("office.cubes%d" % (n + 1), "Wall cube shelf %d (artisan oak)" % (n + 1), "bed3", src=C["src"], axis="z")
        yb, yt = y0 + C["y"], y0 + C["y"] + C["h"]
        o.box("artisan", xa, yb, za, xb, yb + t, zb); o.box("artisan", xa, yt - t, za, xb, yt, zb)            # top and bottom
        o.box("artisan", xa, yb + t, za, xb, yt - t, za + t); o.box("artisan", xa, yb + t, zb - t, xb, yt - t, zb)   # the sides
        for r in range(4):
            y = yb + t + r * (rh + t)
            if r: o.box("artisan", xa, y - t, za + t, xb, y, zb - t)                                     # the shelf under this row
            ws = rows[r] if n == 0 else tuple(reversed(rows[r]))                                       # the second mirrors the first
            z = za + t
            for k, w in enumerate(ws):
                if k: o.box("artisan", xa, y, z - t, xb, y + rh, z)                                     # a divider
                if (r + k + n) % 3 == 0:                                                               # books in every third
                    zz = z + 2
                    for i, (wb, hb) in enumerate(((2.6, 19), (3.4, 21), (2.2, 18), (3.0, 20))[: int(w // 9)]):
                        o.box("book%d" % ((i + r + n) % 6), xb - 16, y, zz, xb - 2, y + hb, zz + wb - 0.2); zz += wb
                z += w + t
    F = O["flip"]; za, zb = F["z"]
    o.item("office.flip", "The fold-down oak table, 80 × 60 (folded down)", "bed3", src=F["src"], axis="z")
    o.box("oak", xa, y0 + F["y"] - 1, za + 4, xa + 2.5, y0 + F["y"] + 4, zb - 4)                          # the oak batten it hinges from
    o.box("oak", xa + 2.5, y0 + F["y"] - F["d"], za, xa + 2.5 + F["t"], y0 + F["y"], zb)                  # the table, folded down, its top to the room
    al, aw = F["arm"]                                                                                     # its two industrial folding brackets, folded flat
    for z in (za + 8, zb - 8 - aw):
        o.box("black", xa, y0 + F["y"] - al, z, xa + 2.5, y0 + F["y"] - 1, z + aw)                      # the wall plate
        o.box("black", xa + 0.5, y0 + F["y"] - al - 1, z + 0.5, xa + 2.5, y0 + F["y"] - al + 3, z + aw - 0.5)   # its knuckle
    L = D.LAMPS["bed3"]                                                                                        # the purple lamp
    o.item("office.lamp", L["name"], "bed3", kind="light", src=L["src"], measure=False)
    o.lathe("black", L["x"], y0 + d["h"], L["z"], [(0, 0), (4.5, 0), (4.5, 1.2), (2, 2.4), (0, 2.4)])                 # its foot
    o.lathe("lamp_purple", L["x"], y0 + d["h"] + 2, L["z"], [(0, 0), (2.5, 0.4), (4.6, 1.8), (5.9, 4), (6, 6), (5.6, 8.2), (4.2, 10.3), (2.2, 11.6), (0, 12)])   # the glowing globe
    o.item("office.pc2", "Gaming PC 2 (a standard mid-tower)", "bed3", src="Corsair 4000D Airflow (453 × 230 × 466)", data=("OFFICE", "pc2"), axis="z")
    p2 = O["pc2"]                                                                                             # its glass PC under the desk
    o.box("pc_white", p2["x"][0], y0, p2["z"][0], p2["x"][1], y0 + p2["h"], p2["z"][1])
    o.box("pc_glow", p2["x"][0] - 0.3, y0 + 3, p2["z"][0] + 2, p2["x"][0], y0 + p2["h"] - 3, p2["z"][1] - 2)
    o.item("office.pc", "Gaming PC 1 (a standard mid-tower)", "bed3", src="Corsair 4000D Airflow (453 × 230 × 466)", data=("OFFICE", "pc"), axis="z")
    pc = O["pc"]
    o.box("pc_white", pc["x"][0], y0, pc["z"][0], pc["x"][1], y0 + pc["h"], pc["z"][1])
    o.box("pc_glow", pc["x"][0] - 0.3, y0 + 3, pc["z"][0] + 2, pc["x"][0], y0 + pc["h"] - 3, pc["z"][1] - 2)   # its glass side, lit
    for n_, (cx, cz) in enumerate((O["chair"], O["chair2"])):     # a desk chair at each setup, facing the desk (V1.14: a real swivel chair); N230: each its own
        o.item("office.chair" + ("" if not n_ else "2"), "Desk chair %d" % (n_ + 1), "bed3", src="E", measure=False, axis="z")
        desk_chair(o, cx, cz, y0, "+x")
    office_fridges(o, O, y0, W, d)
    o.item("office.radiator", "The office radiator", "bed3", kind="radiator", src="F + E", data=("OFFICE", "radiator"), axis="x")
    r = O["radiator"]                                              # under the window, and the blind down
    radiator(o, "x", FRONT - 3, -1, r["x"][0], r["x"][1], y0 + r["y"][0], y0 + r["y"][1])
    o.item("office.blind", "The roller blind", "bed3", kind="decor", src="client's photo", measure=False)
    op = next(p for p in D.OPENINGS if p["id"] == "bed3_window")
    roller_in_recess(o, "office_blind", op, y0, FRONT, 502.0, 511.0, "bed3's blackout blind")


def roller_in_recess(o, name, op, y0, z_in, z_cass, z_cloth, label):
    """N832 (the client, 29 Dec: "black out blinds ... in the window sill area not outside so it tight to the sides"): a roller blind in the
    window's reveal, between the room face and the frame: the cassette at the head and the cloth from it to the sill, 0.2 clear of each side
    (a blackout roller's fit), its bar at the foot. A part (the screen's way, N535): the cloth rolls up into the cassette from its top, the bar
    riding up with it; it starts rolled up (the house's Pull blinds toggle, S.blinds, lowers it)."""
    xa, xb, yh, ys = op["x"][0] + 0.2, op["x"][1] - 0.2, y0 + op["head"], y0 + op["sill"]
    zc = z_cloth; xm = (xa + xb) / 2
    o.box("blind", xa, yh - 8.5, z_cass, xb, yh - 0.2, zc + 1.5)                                  # the cassette, over the cloth's top
    cloth = o.part(name, (xm, yh - 8.5, zc), "roll", 0, t0=1, label=label)
    cloth.box("blind_cloth", xa, ys + 2.0, zc, xb, yh - 8.5, zc + 0.5)                              # the cloth, down to the sill's bar
    bar = cloth.part(name + "_bar", (xm, ys + 2.0, zc), "keep", 0)
    bar.box("blind", xa, ys, zc - 0.8, xb, ys + 2.0, zc + 1.3)                                    # the bar at its foot
    bar.box("black", xm - 1.0, ys - 7.0, zc - 0.2, xm + 1.0, ys, zc + 0.3)                        # its pull tab


def office_fridges(o, O, y0, W, d):
    """N405 (the client, 16 Dec 2026): the mini fridge choices between the two seats, each its own piece `kopt.ofridge.<choice>`, hidden
    by the page till picked on the office's Designs card (22_kitopts.js slot 107), so the bake never sees them. Two under the desk, their
    backs a vent gap off the wall; the small one on the desk between the screens."""
    Fr = O["fridges"]; zc, g = Fr["c"], Fr["gap"]
    for key, name, body, under in (("pro15", "Mini fridge: Subcold Pro 15", "pc_white", True), ("dh57", "Mini fridge: Baridi 25 L", "black", True),
                                   ("eco50", "Mini fridge: Subcold Eco50 (45 L)", "pc_white", True), ("eco75", "Mini fridge: Subcold Eco75 (74 L)", "pc_white", True),
                                   ("pro4", "Mini fridge: Subcold Pro 4, on the desk", "black", False)):
        f = Fr[key]; yb = y0 if under else y0 + d["h"]
        o.item("kopt.ofridge." + key, name, "bed3", kind="appliance", src=f["src"], data=("OFFICE", "fridges"), axis="z", measure=False)
        x1 = W - f.get("gap", g); x0 = x1 - f["d"]; c = f.get("c", zc); za, zb = c - f["w"] / 2, c + f["w"] / 2
        o.box(body, x0 + 1.5, yb + 1, za, x1, yb + f["h"], zb)                                       # the body on its feet
        o.box("black", x0 + 3, yb, za + 2, x0 + 6, yb + 1, zb - 2)
        o.box(body, x0, yb + 1, za + 0.3, x0 + 1.5, yb + f["h"] - 0.3, zb - 0.3)                    # its door
        o.box("steel", x0 - 1.2, yb + f["h"] * 0.35, zb - 3.5, x0, yb + f["h"] * 0.75, zb - 2.3)       # the handle at the free edge
        o.box("gap", x0 - 0.1, yb + 1, za + 0.2, x0, yb + f["h"] - 0.3, za + 0.5)                      # the door's seal line, all round
        o.box("gap", x0 - 0.1, yb + 1, zb - 0.5, x0, yb + f["h"] - 0.3, zb - 0.2)
        o.box("gap", x0 - 0.1, yb + f["h"] - 0.6, za + 0.2, x0, yb + f["h"] - 0.3, zb - 0.2)
        o.box("black", x0 - 0.2, yb + f["h"] * 0.35 - 0.6, zb - 3.7, x0, yb + f["h"] * 0.35, zb - 2.1)   # the handle's two mounts
        o.box("black", x0 - 0.2, yb + f["h"] * 0.75, zb - 3.7, x0, yb + f["h"] * 0.75 + 0.6, zb - 2.1)
        o.box("steel_dark", x1 - 3, yb + 1, za + 2, x1, yb + 4, zb - 2)                               # the vent grille at the back


def office_options(o):
    """N485 (the client, 18 Dec 2026: storage that fits the small spaces, the walk and the radiators kept clear): the office's options
    (survey_data.OFFICE_OPTS), each its own piece `kopt.office.<group>.<choice>`, hidden by the page till picked (22_kitopts.js slots
    108-109). Under the cubes: two low push-to-open oak cupboards, or two low open shelves with boxes, either side of the folding table; over the
    bifold: an oak shelf with boxes, or a white cupboard. Nothing is the plan."""
    P, y, src = D.OFFICE_OPTS, FLOOR_Y["first"], D.OFFICE_OPTS["src"]
    L = P["low"]; xw, d, h = L["x"], L["d"], L["h"]
    o.item("kopt.office.low.cup", "Low oak cupboards under the cubes", "bed3", src=src, axis="z", measure=False)
    for za, zb in L["z"]:
        o.box("oak", xw, y + 6, za, xw + d - 1.8, y + h, zb)                                     # the carcass on a plinth
        o.box("black", xw, y, za + 1, xw + d - 4, y + 6, zb - 1)
        o.box("oak", xw, y + h, za - 0.5, xw + d + 0.5, y + h + 2, zb + 0.5)                     # the top, a ledge for a plant or a lamp
        n = 1 if zb - za < 40 else 2; dw = (zb - za) / n
        for i in range(n):
            a, b = za + i * dw + 0.2, za + (i + 1) * dw - 0.2
            o.box("oak", xw + d - 1.8, y + 6.3, a, xw + d, y + h - 0.3, b)                       # a door, push to open (no handle in the walk)
    o.item("kopt.office.low.open", "Low open shelves with boxes under the cubes", "bed3", src=src, axis="z", measure=False)
    for za, zb in L["z"]:
        o.box("oak", xw, y, za, xw + d, y + 2, zb)                                               # bottom, middle and top boards
        o.box("oak", xw, y + h / 2 - 1, za, xw + d, y + h / 2 + 1, zb)
        o.box("oak", xw, y + h, za, xw + d, y + h + 2, zb)
        for zz in (za, zb - 2):
            o.box("oak", xw, y, zz, xw + d, y + h, zz + 2)                                       # the sides
        mats = ("storebox",) if zb - za < 40 else ("rattan", "storebox")
        _boxes_on_x(o, xw, 1, y + 2, za + 1, zb - 1, d, mats)
        _boxes_on_x(o, xw, 1, y + h / 2 + 1, za + 1, zb - 1, d, tuple(reversed(mats)))
    V = P["over"]; xa, xb = V["x"]
    zw = next(r["z0"] for r in rooms("first") if r["id"] == "bed3")
    o.item("kopt.office.door.shelf", "An oak shelf over the office door", "bed3", src=src, axis="x", measure=False)
    o.box("oak", xa, y + V["y"], zw, xb, y + V["y"] + V["t"], zw + V["d"])
    bw = (xb - xa - 12) / 3
    for i, m in enumerate(("storebox", "rattan", "storebox")):
        o.box(m, xa + 3 + i * (bw + 3), y + V["y"] + V["t"], zw + 2, xa + 3 + i * (bw + 3) + bw, y + V["y"] + V["t"] + (16 if m == "rattan" else 19), zw + V["d"] - 2)
    C = P["cup"]; xa, xb = C["x"]; ya, yb = y + C["y"][0], y + C["y"][1]
    o.item("kopt.office.door.cup", "A cupboard over the office door", "bed3", src=src, axis="x", measure=False)
    o.box("wardrobe", xa, ya, zw, xb, yb, zw + C["d"] - 1.8)
    xm = (xa + xb) / 2
    for a, b in ((xa, xm - 0.15), (xm + 0.15, xb)):
        o.box("wardrobe", a + 0.15, ya + 0.2, zw + C["d"] - 1.8, b - 0.15, yb - 0.2, zw + C["d"])
        o.box("chrome", (a + b) / 2 - 6, ya + 2.5, zw + C["d"], (a + b) / 2 + 6, ya + 3.5, zw + C["d"] + 2.4)


def bath_options(o):
    """N510: the bathroom's options (survey_data.BATH_OPTS), each its own piece `kopt.bath.<group>.<choice>`, hidden by the page till
    picked (22_kitopts.js slots 150-152): over the radiator, the mirror, over the bath. Nothing is the plan (the mirror as it is)."""
    B, y, src = D.BATH_OPTS, FLOOR_Y["first"], D.BATH_OPTS["src"]
    zw = next(r["z1"] for r in rooms("first") if r["id"] == "bathroom_1")                    # the stairs' wall, the radiator on it
    R_ = B["rad"]; xa, xb = R_["x"]; d = R_["d"]
    o.item("kopt.bath.rad.shelf", "A towel rail and shelf over the radiator", "bathroom", src=src, axis="x", measure=False)
    o.box("oak", xa, y + R_["shelf"] - R_["t"], zw - d, xb, y + R_["shelf"], zw)
    for bx in (xa + 4, xb - 6):                                                               # its brackets, the rail between them
        o.box("chrome", bx, y + R_["rail"] - 3, zw - d + 3, bx + 2, y + R_["shelf"] - R_["t"], zw)
    o.tube("chrome", "x", xa + 4, xb - 4, zw - d + 4, y + R_["rail"], 0.9, 8)
    o.box("cloth1", xa + 8, y + R_["rail"] - 25, zw - d + 2.5, xa + 30, y + R_["rail"] + 1, zw - d + 5.5)   # a towel over it
    for i, m in enumerate(("cloth3", "cloth5", "cloth1")):                                    # folded towels on the shelf
        o.box(m, xa + 4, y + R_["shelf"] + i * 6, zw - d + 2, xa + 28, y + R_["shelf"] + i * 6 + 5.8, zw - 2)
    o.box("rattan", xb - 20, y + R_["shelf"], zw - d + 3, xb - 4, y + R_["shelf"] + 12, zw - 3)
    C = R_["cab"]; ya, yb = y + C["y"][0], y + C["y"][1]
    o.item("kopt.bath.rad.cab", "A slim cabinet over the radiator", "bathroom", src=src, axis="x", measure=False)
    o.box("wardrobe", xa, ya, zw - C["d"] + 1.8, xb, yb, zw)
    o.box("wardrobe", xa + 0.2, ya + 0.2, zw - C["d"], xb - 0.2, yb - 0.2, zw - C["d"] + 1.8)
    o.box("chrome", xa + 3, ya + 3, zw - C["d"] - 2.4, xa + 4, ya + 15, zw - C["d"])
    mc = B["mcab"]; za, zb = mc["z"]; xw = WIDTH
    o.item("kopt.bath.mirror.cab", "A mirror cabinet over the basin", "bathroom", src=src, axis="z", measure=False)
    o.box("wardrobe", xw - mc["d"] + 1.8, y + mc["y"][0], za, xw, y + mc["y"][1], zb)
    zm = (za + zb) / 2
    for a, b in ((za, zm - 0.15), (zm + 0.15, zb)):                                          # two mirror doors
        o.box("wardrobe", xw - mc["d"], y + mc["y"][0] + 0.2, a + 0.15, xw - mc["d"] + 1.8, y + mc["y"][1] - 0.2, b - 0.15)
        o.box("mirror", xw - mc["d"] - 0.3, y + mc["y"][0] + 1.5, a + 1.5, xw - mc["d"], y + mc["y"][1] - 1.5, b - 1.5)
    bq = B["bath"]; za, zb = bq["z"]; xw0 = next(r["x0"] for r in rooms("first") if r["id"] == "bathroom")
    o.item("kopt.bath.bath.glass", "Two glass shelves over the bath", "bathroom", src=src, axis="z", measure=False)
    for k, yy in enumerate(bq["ys"]):
        o.box("glass", xw0, y + yy - 0.8, za, xw0 + bq["d"], y + yy, zb)
        for bz in (za + 4, zb - 6):
            o.box("chrome", xw0, y + yy - 3, bz, xw0 + 2, y + yy - 0.8, bz + 2)
        for j, (m, w_, h_) in enumerate((("pc_white", 6, 18), ("cloth5", 7, 14), ("pc_white", 5, 20)) if k == 0 else (("rattan", 10, 10), ("cloth3", 8, 12))):
            zz = za + 6 + j * 18
            o.box(m, xw0 + 2, y + yy, zz, xw0 + 2 + w_, y + yy + h_, zz + w_)
    cq = bq["caddy"]; (bx0, bx1), bh = D.BATH["bath"]["x"], D.BATH["bath"]["h"]
    o.item("kopt.bath.bath.caddy", "A bamboo caddy across the bath", "bathroom", src=src, axis="x", measure=False)
    o.box("oak", bx0 + 1, y + bh, cq["z"][0], bx1 - 1, y + bh + cq["t"], cq["z"][1])
    o.box("book2", (bx0 + bx1) / 2 - 8, y + bh + cq["t"], cq["z"][0] + 3, (bx0 + bx1) / 2 + 8, y + bh + cq["t"] + 2.5, cq["z"][1] - 3)
    o.box("pc_white", bx0 + 8, y + bh + cq["t"], cq["z"][0] + 6, bx0 + 14, y + bh + cq["t"] + 8, cq["z"][0] + 12)
    # N594: a round mirror in the cabinet's footprint, and N595: a ledge and towel hooks over the bath
    o.item("kopt.bath.mirror.oak", "A round mirror over the basin", "bathroom", src=src, axis="z", measure=False)
    zc, yc = (mc["z"][0] + mc["z"][1]) / 2, y + (mc["y"][0] + mc["y"][1]) / 2
    o.tube("black", "x", xw - 1.4, xw, zc, yc, 26, 48)                                          # a 52 across ring
    o.tube("mirror", "x", xw - 1.8, xw - 1.4, zc, yc, 24.6, 48)                                    # the glass in it
    o.item("kopt.bath.bath.hooks", "An oak ledge and towel hooks over the bath", "bathroom", src=src, axis="z", measure=False)
    yl = y + bq["ys"][0]
    o.box("oak", xw0, yl - 2.5, za, xw0 + 8, yl, zb)                                              # the ledge, 8 deep
    o.box("rattan", xw0 + 1.5, yl, zb - 18, xw0 + 6.5, yl + 7, zb - 4)                            # a small basket on it
    for k, hz in enumerate((za + 10, (za + zb) / 2, zb - 10)):                                     # three hooks under it, a towel on one
        o.tube("chrome", "x", xw0, xw0 + 4, hz, yl - 12, 0.5, 6)
    o.box("cloth3", xw0 + 3.8, yl - 52, (za + zb) / 2 - 7, xw0 + 5.4, yl - 10, (za + zb) / 2 + 7)   # a towel hung from the middle hook


def wc_options(o):
    """N510: the WC's options (survey_data.WC_OPTS), each its own piece `kopt.wc.<group>.<choice>`, hidden by the page till picked
    (22_kitopts.js slots 160-165): beside the toilet, by the basin (N653 took the radiator), N771: the mirror, over the door, panelling,
    prints. Nothing is the plan (the mirror: the slim one)."""
    W, y, src = D.WC_OPTS, FLOOR_Y["lower"], D.WC_OPTS["src"]
    r = next(q for q in rooms("lower") if q["id"] == "wc"); xe, xw = r["x1"], r["x0"]
    s_ = W["side"]; za, zb = s_["z"]
    o.item("kopt.wc.side.cab", "A slim cabinet beside the toilet", "wc", src=src, axis="z", measure=False)
    _cupboards_x(o, xe, -1, y + s_["y"][0], y + s_["y"][1], za, zb, s_["d"], 2)
    o.item("kopt.wc.side.shelves", "Two oak shelves beside the toilet", "wc", src=src, axis="z", measure=False)
    for k, yy in enumerate(s_["ys"]):
        _shelf_x(o, xe, -1, y + yy, za, zb, s_["sd"], 2.0)
        if k == 0:
            for i in range(3):                                                                 # the rolls
                o.box("pc_white", xe - 11, y + yy, za + 6 + i * 12, xe - 1, y + yy + 10, za + 16 + i * 12)
            o.box("rattan", xe - 11, y + yy, zb - 26, xe - 1, y + yy + 10, zb - 6)
        else:
            o.box("cloth5", xe - 11, y + yy, za + 6, xe - 1, y + yy + 14, za + 20)                # a plant and a print leaning
            o.box("black", xe - 3, y + yy, zb - 32, xe - 1.5, y + yy + 26, zb - 8)
    q = W["rad"]; za, zb = q["z"]
    o.item("kopt.wc.rad.shelf", "An oak shelf by the basin", "wc", src=src, axis="z", measure=False)
    _shelf_x(o, xw, 1, y + q["y"], za, zb, q["d"], q["t"])
    for i in range(3):
        o.box("pc_white", xw + 1, y + q["y"], za + 5 + i * 12, xw + 11, y + q["y"] + 10, za + 15 + i * 12)
    o.box("cloth3", xw + 1, y + q["y"], zb - 16, xw + 11, y + q["y"] + 16, zb - 4)
    b_ = q["basket"]; za, zb = b_["z"]
    o.item("kopt.wc.rad.basket", "A wall basket of rolls by the basin", "wc", src=src, axis="z", measure=False)
    o.box("rattan", xw, y + b_["y"][0], za, xw + b_["d"], y + b_["y"][1], zb)
    for i in range(3):
        o.box("pc_white", xw + 4, y + b_["y"][1] - 4, za + 3 + i * 12, xw + 14, y + b_["y"][1] + 4, za + 13 + i * 12)
    # N771: the mirror three ways (the plan's slim one, wc.mirror, goes when one is picked)
    mr, xe = W["mirror"], xw + 0.3; zc, yc = sum(D.WC["basin"]["z"]) / 2, y + sum(mr["y"]) / 2
    o.item("kopt.wc.mirror.round", "A round mirror over the basin", "wc", src=src, axis="z", measure=False)
    o.tube("black", "x", xe, xe + 1.4, zc, yc, mr["round"] / 2, 48)                            # a thin black ring
    o.tube("mirror", "x", xe + 1.4, xe + 1.8, zc, yc, mr["round"] / 2 - 1.4, 48)
    c_ = mr["cab"]; za, zb = c_["z"]; ya, yb = y + c_["y"][0], y + c_["y"][1]
    o.item("kopt.wc.mirror.cab", "A mirror cabinet over the basin", "wc", src=src, axis="z", measure=False)
    o.box("wardrobe", xe, ya, za, xe + c_["d"] - 1.8, yb, zb)
    o.box("wardrobe", xe + c_["d"] - 1.8, ya + 0.2, za + 0.2, xe + c_["d"], yb - 0.2, zb - 0.2)   # its door, a mirror on it
    o.box("mirror", xe + c_["d"], ya + 1.5, za + 1.5, xe + c_["d"] + 0.3, yb - 1.5, zb - 1.5)
    a_ = mr["arch"]; hw, ya, yb = a_["w"] / 2, y + a_["y"][0], y + a_["y"][1]
    arch = lambda i: [(zc - hw + i, ya + i), (zc + hw - i, ya + i)] + [(zc + (hw - i) * math.cos(math.radians(7.5 * k)), yb - hw + (hw - i) * math.sin(math.radians(7.5 * k))) for k in range(25)]
    o.item("kopt.wc.mirror.arch", "An arched oak mirror over the basin", "wc", src=src, axis="z", measure=False)
    o.prism("oak", "x", xe, xe + 2.2, arch(0))
    o.prism("mirror", "x", xe + 2.2, xe + 2.5, arch(2.5))
    # over the door: an oak shelf and its baskets, or a white cupboard (the front wall's face at the room's z1)
    v_ = W["door"]; xa, xb = v_["x"]; zw = r["z1"]
    o.item("kopt.wc.door.shelf", "An oak shelf over the WC door", "wc", src=src, axis="x", measure=False)
    o.box("oak", xa, y + v_["y"], zw - v_["d"], xb, y + v_["y"] + v_["t"], zw)
    bw = (xb - xa - 12) / 3
    for i, m in enumerate(("rattan", "storebox", "rattan")):
        o.box(m, xa + 3 + i * (bw + 3), y + v_["y"] + v_["t"], zw - v_["d"] + 2, xa + 3 + i * (bw + 3) + bw, y + v_["y"] + v_["t"] + 15, zw - 2)
    c_ = v_["cup"]; ya, yb = y + c_["y"][0], y + c_["y"][1]
    o.item("kopt.wc.door.cup", "A cupboard over the WC door", "wc", src=src, axis="x", measure=False)
    o.box("wardrobe", xa, ya, zw - c_["d"] + 1.8, xb, yb, zw)
    xm = (xa + xb) / 2
    for a, b in ((xa, xm - 0.15), (xm + 0.15, xb)):
        o.box("wardrobe", a + 0.15, ya + 0.2, zw - c_["d"], b - 0.15, yb - 0.2, zw - c_["d"] + 1.8)
        o.box("chrome", (a + b) / 2 - 6, ya + 2.5, zw - c_["d"] - 2.4, (a + b) / 2 + 6, ya + 3.5, zw - c_["d"])
    # half panelling on the side wall: tongue and groove boards, a capping rail on top, white or sage
    pn = W["panel"]; za, zb = pn["z"]; n = int((zb - za) // pn["board"])
    for k, m in (("white", "woodwork"), ("sage", "door_sage")):
        o.item(f"kopt.wc.panel.{k}", f"Half panelling on the side wall, {k}", "wc", src=src, axis="z", measure=False)
        xp = r["x1"] - pn["t"]
        o.box(m, xp, y, za, r["x1"], y + pn["h"], zb)
        for i in range(1, n + 1):                                                              # the boards' V grooves
            zz = za + i * (zb - za) / (n + 1)
            o.box("gap", xp - 0.25, y + 12, zz - 0.4, xp, y + pn["h"] - 1, zz + 0.4)
        o.box(m, r["x1"] - pn["cap"], y + pn["h"], za, r["x1"], y + pn["h"] + 2.5, zb)          # the capping rail
    # N926 (the client, 29 Dec 2026: "the larder designs could be expanded too as well as downstairs bathroom"): three more, the toilet and
    # basin kept. Oak slats as the half panelling; an oak cubby of rolls beside the toilet; an oak-framed mirror with a ledge under it
    xp = r["x1"] - pn["t"]
    o.item("kopt.wc.panel.oak", "Oak slat half panelling on the side wall", "wc", src=src, axis="z", measure=False)
    o.box("wardrobe_back", xp, y, za, r["x1"], y + pn["h"], zb)                                   # a dark backer the slats stand on
    zz = za + 1.0
    while zz + 4 <= zb:
        o.box("oak", xp - 1.8, y, zz, xp, y + pn["h"], zz + 4.0); zz += 6.0                       # 4 cm slats, 2 apart
    o.box("oak", r["x1"] - pn["cap"] - 1.8, y + pn["h"], za, r["x1"], y + pn["h"] + 2.5, zb)      # an oak ledge on top
    s_ = W["side"]; za_, zb_ = s_["z"]; ya, yb = y + s_["y"][0], y + s_["y"][1]; d_ = s_["d"]
    o.item("kopt.wc.side.cubby", "An oak cubby of rolls beside the toilet", "wc", src=src, axis="z", measure=False)
    for a_, b_ in ((ya, ya + 1.8), (yb - 1.8, yb)):
        o.box("oak", r["x1"] - d_, a_, za_, r["x1"], b_, zb_)                                      # its top and bottom
    zd = za_ + 26.0
    for a_ in (za_, zd, zb_ - 1.8):
        o.box("oak", r["x1"] - d_, ya, a_, r["x1"], yb, a_ + 1.8)                                  # its sides and a divider
    for i in range(2):                                                                             # four rolls, two stacked, two side by side
        for j in range(2):
            o.box("pc_white", r["x1"] - d_ + 2, ya + 1.8 + i * 11, za_ + 2.5 + j * 11.5, r["x1"] - 2, ya + 12.3 + i * 11, za_ + 13.5 + j * 11.5)
    o.box("oak", r["x1"] - d_, (ya + yb) / 2 - 0.9, zd + 1.8, r["x1"], (ya + yb) / 2 + 0.9, zb_ - 1.8)   # a shelf in the wide bay
    o.box("pnt_green", r["x1"] - 11, ya + 1.8, zd + 8, r["x1"] - 3, ya + 13, zd + 18)             # a plant under, a candle over
    o.lathe("pc_white", r["x1"] - 7, (ya + yb) / 2 + 0.9, zb_ - 14, [(0, 0), (3, 0), (3, 7), (0, 7)])
    c_ = mr["cab"]; za_, zb_ = c_["z"]; ya, yb = y + c_["y"][0], y + c_["y"][1]
    o.item("kopt.wc.mirror.ledge", "An oak-framed mirror with a ledge", "wc", src=src, axis="z", measure=False)
    o.box("oak", xe, ya + 8, za_, xe + 2.2, yb, zb_)                                                # the frame
    o.box("mirror", xe + 2.2, ya + 11, za_ + 3, xe + 2.5, yb - 3, zb_ - 3)
    o.box("oak", xe, ya, za_ - 1, xe + 9, ya + 2.2, zb_ + 1)                                        # the ledge under it: soap, a little plant
    o.lathe("pc_white", xe + 4.5, ya + 2.2, za_ + 8, [(0, 0), (2.6, 0), (2.6, 9), (1, 10), (1, 12), (0, 12)])
    o.box("pnt_green", xe + 1.5, ya + 2.2, zb_ - 10, xe + 7.5, ya + 9, zb_ - 4)
    # two prints by the basin, over the shelf
    pr = W["prints"]
    o.item("kopt.wc.prints.two", "Two prints by the basin", "wc", src=src, axis="z", measure=False)
    for (a, b), art in zip(pr["z"], ("pnt_green", "pnt_tan")):
        o.box("black", xe, y + pr["y"][0], a, xe + 2.4, y + pr["y"][1], b)
        o.box("paper", xe + 2.4, y + pr["y"][0] + 2, a + 2, xe + 2.7, y + pr["y"][1] - 2, b - 2)
        o.box(art, xe + 2.7, y + pr["y"][0] + 7, a + 6, xe + 3.0, y + pr["y"][1] - 7, b - 6)


def lowland_options(o):
    """N772: the lower landing's designs on its side wall (survey_data.LOWLAND_OPTS), `kopt.lowland.wall.<choice>`, hidden till picked
    (22_kitopts.js slot 170). Nothing is the plan."""
    L, y, src = D.LOWLAND_OPTS, FLOOR_Y["lower"], D.LOWLAND_OPTS["src"]
    xw = next(q for q in rooms("lower") if q["id"] == "lower_landing")["x1"]; za, zb = L["z"]
    m_ = L["mirror"]; a, b = m_["z"]; y0, y1 = y + m_["y"][0], y + m_["y"][1]
    o.item("kopt.lowland.wall.mirror", "A tall mirror on the landing", "lower_landing", src=src, axis="z", measure=False)
    o.box("black", xw - 2.4, y0, a, xw, y1, b)
    o.box("mirror", xw - 2.7, y0 + 1.5, a + 1.5, xw - 2.4, y1 - 1.5, b - 1.5)
    l_ = L["ledges"]
    o.item("kopt.lowland.wall.ledges", "Two picture ledges on the landing", "lower_landing", src=src, axis="z", measure=False)
    for k, yy in enumerate(l_["y"]):
        o.box("oak", xw - l_["d"], y + yy - 2, za + 4, xw, y + yy, zb - 4)
        o.box("oak", xw - l_["d"], y + yy, za + 4, xw - l_["d"] + 1.5, y + yy + 2.5, zb - 4)   # its lip
        for (c, d_, h), art in zip(((za + 8, za + 34, 30), (za + 38, za + 58, 22)) if k == 0 else (((za + 10, za + 50, 34),)), ("pnt_green", "pnt_tan", "pnt_navy")[k * 2:]):
            _frame_x(o, c, d_, y + yy, y + yy + h, xw - 1.5, art)
    g_ = L["pegs"]; sh = g_["shelf"]
    o.item("kopt.lowland.wall.pegs", "A peg rail and shelf on the landing", "lower_landing", src=src, axis="z", measure=False)
    o.box("oak", xw - 2, y + g_["y"] - 4.5, za + 4, xw, y + g_["y"] + 4.5, zb - 4)              # the rail
    for i in range(g_["n"]):
        o.tube("oak", "x", xw - 9, xw - 2, za + 4 + (i + 0.5) * (zb - za - 8) / g_["n"], y + g_["y"], 1.1, 10)
    _shelf_x(o, xw, -1, y + sh["y"], za + 4, zb - 4, sh["d"], sh["t"])
    o.box("cloth6", xw - 12, y + g_["y"] - 40, za + 10, xw - 4, y + g_["y"] - 1, za + 30)           # a tote bag on a peg
    o.box("rattan", xw - 13, y + sh["y"], zb - 30, xw - 1, y + sh["y"] + 14, zb - 8)            # a basket on the shelf


def bespoke_more(o, floor):
    """N950-N955 (the client, 29 Dec 2026: "more bespoke furniture and storage ideas in all rooms for the designs"): one made-to-fit oak
    piece a room, each a new choice in a group whose spot the room's Designs already keep clear, so it swaps with what is there. Pieces
    `kopt.<room>.<group>.<choice>`, hidden till picked (22_kitopts.js). survey_data.BESPOKE_OPTS."""
    Q, y, src = D.BESPOKE_OPTS, FLOOR_Y[floor], D.BESPOKE_OPTS["src"]
    rs = {r["id"]: r for r in rooms(floor)}
    if floor == "ground":
        # the hall's corridor wall (x0): a drop-zone ledge, a shallow drawer, key hooks under, a post rack and a phone tray on it
        h = Q["hall"]; xw, (za, zb), yl, d = rs["hall"]["x0"], h["z"], y + h["y"], h["d"]
        o.item("kopt.hall.wall.drop", "An oak drop-zone ledge in the corridor", "hall", src=src, axis="z", measure=False)
        o.box("oak", xw, yl - h["drawer"], za, xw + d - 1.6, yl, zb)                            # the carcass
        o.box("oak", xw + d - 1.6, yl - h["drawer"] + 0.6, za + 1, xw + d, yl - 0.6, zb - 1)   # the drawer's front, push to open
        o.box("oak", xw, yl, za - 1, xw + d + 0.5, yl + 2, zb + 1)                              # the top
        o.box("oak", xw + d - 1, yl + 2, za - 1, xw + d + 0.5, yl + 3.5, zb + 1)               # its lip
        for k in range(4):                                                                       # key hooks under, two sets of keys
            hz = za + 12 + k * 9
            o.box("black", xw + d - 3, yl - h["drawer"] - 3, hz, xw + d - 2, yl - h["drawer"], hz + 1)
            if k in (0, 2):
                o.box("chrome", xw + d - 3.5, yl - h["drawer"] - 9, hz - 1, xw + d - 1.5, yl - h["drawer"] - 3, hz + 2)
        o.box("oak", xw, yl + 2, zb - 34, xw + 7, yl + 20, zb - 33)                             # the post rack's two slips
        o.box("oak", xw, yl + 2, zb - 12, xw + 7, yl + 20, zb - 11)
        o.box("paper", xw + 2, yl + 2, zb - 31, xw + 2.4, yl + 17, zb - 14)                     # a letter in it
        o.box("leather", xw + 2, yl + 2, za + 50, xw + 10, yl + 3.2, za + 72)                   # the phone tray
    if floor == "first":
        # the landing's wall ahead (z1): a lit oak niche cabinet, a glass door, two glass shelves, a warm strip under its top
        L = Q["landing"]; ze, (xa, xb), (ya, yb), d = rs["landing_top"]["z1"], L["x"], L["y"], L["d"]
        o.item("kopt.landing.ahead.niche", "A lit oak niche cabinet ahead", "landing", kind="decor", src=src, axis="x", measure=False)
        for a, b, c, e in ((xa, xb, ya, ya + 1.8), (xa, xb, yb - 1.8, yb), (xa, xa + 1.8, ya, yb), (xb - 1.8, xb, ya, yb)):
            o.box("oak", a, y + c, ze - d, b, y + e, ze)
        o.box("led", xa + 3, y + yb - 2.4, ze - d + 2, xb - 3, y + yb - 1.8, ze - 3)            # the warm strip
        for k, yy in enumerate(L["shelves"]):
            o.box("glass", xa + 1.8, y + yy - 0.6, ze - d + 1.5, xb - 1.8, y + yy, ze)
        o.box("glass", xa + 1.8, y + ya + 1.8, ze - d, xb - 1.8, y + yb - 1.8, ze - d + 0.4)    # the glass door
        o.box("brass", xb - 5, y + ya + 40, ze - d - 1.2, xb - 4, y + ya + 50, ze - d)          # its knob
        o.box("pnt_green", xa + 8, y + ya + 1.8, ze - 9, xa + 18, y + ya + 14, ze - 3)          # a plant, a candle, photos, a jug
        o.box("pc_white", xb - 16, y + ya + 1.8, ze - 8, xb - 10, y + ya + 10, ze - 3)
        o.box("black", xa + 10, y + L["shelves"][0], ze - 2.5, xa + 26, y + L["shelves"][0] + 20, ze - 1.5)
        o.box("pnt_tan", xb - 22, y + L["shelves"][0], ze - 8, xb - 12, y + L["shelves"][0] + 16, ze - 3)
        o.box("pnt_navy", xa + 22, y + L["shelves"][1], ze - 8, xa + 32, y + L["shelves"][1] + 12, ze - 3)
        # bedroom 2's side wall (x 0): two lipped oak ledges, three records face-out on each
        B = Q["bed2"]; (za, zb), d, sl = B["z"], B["d"], B["sleeve"]
        o.item("kopt.bed2.side.records", "Face-out record ledges on the side wall", "bed2", src=src, axis="z", measure=False)
        arts = (("pnt_navy", "pnt_red", "pnt_tan"), ("black", "pnt_green", "pnt_beige"))
        for k, yy in enumerate(B["ys"]):
            o.box("oak", 0, y + yy - 2.5, za, d, y + yy, zb)
            o.box("oak", d - 1.5, y + yy, za, d, y + yy + 2.5, zb)                               # its lip
            gap = (zb - za - 3 * sl) / 4
            for i, m in enumerate(arts[k]):
                z0 = za + gap + i * (sl + gap)
                o.box(m, 2.5, y + yy, z0, 3.2, y + yy + sl, z0 + sl)                             # a sleeve leaning on the wall
        # bedroom 1's head wall (x 0), the gap by the wardrobes: a shallow oak jewellery cabinet, a mirror door
        J = Q["master"]; (za, zb), (ya, yb), d = J["z"], J["y"], J["d"]
        o.item("kopt.bed1.small.jewel", "A jewellery cabinet with a mirror door", "master", src=src, axis="x", measure=False)
        o.box("oak", 0, y + ya, za, d - 1.8, y + yb, zb)
        o.box("oak", d - 1.8, y + ya + 0.2, za + 0.2, d, y + yb - 0.2, zb - 0.2)                 # the door's frame
        o.box("mirror", d, y + ya + 3, za + 3, d + 0.2, y + yb - 3, zb - 3)
        o.box("brass", d, y + (ya + yb) / 2 - 3, zb - 4, d + 1.2, y + (ya + yb) / 2 + 3, zb - 3)
        # the office's low spot under the cubes: two oak chests of three push-to-open drawers
        P = D.OFFICE_OPTS["low"]; xw, d, h, n = P["x"], P["d"], P["h"], Q["office"]["n"]
        o.item("kopt.office.low.drawers", "Low oak drawers under the cubes", "bed3", src=src, axis="z", measure=False)
        for za, zb in P["z"]:
            o.box("black", xw, y, za + 1, xw + d - 4, y + 6, zb - 1)                              # the plinth
            o.box("oak", xw, y + 6, za, xw + d - 1.8, y + h, zb)
            o.box("oak", xw, y + h, za - 0.5, xw + d + 0.5, y + h + 2, zb + 0.5)                 # the top
            dh = (h - 6) / n
            for i in range(n):
                o.box("oak", xw + d - 1.8, y + 6 + i * dh + 0.3, za + 0.3, xw + d, y + 6 + (i + 1) * dh - 0.3, zb - 0.3)
        # the bathroom's mirror spot (over the basin, x 467): an oak cabinet, a mirror door, an open cubby under it
        M_ = D.BATH_OPTS["mcab"]; (za, zb), d, xw = M_["z"], M_["d"], WIDTH
        ya, yb, yc = y + M_["y"][0], y + M_["y"][1], y + M_["y"][0] + Q["bath"]["cubby"]
        o.item("kopt.bath.mirror.oakcab", "An oak mirror cabinet with a cubby", "bathroom", src=src, axis="z", measure=False)
        for a, b in ((ya, ya + 1.8), (yc - 0.9, yc + 0.9)):
            o.box("oak", xw - d, a, za, xw, b, zb)                                                # the cubby's floor, the cabinet's bottom
        for a, b in ((za, za + 1.8), (zb - 1.8, zb)):
            o.box("oak", xw - d, ya, a, xw, yb, b)                                                # the sides
        o.box("oak", xw - d, yb - 1.8, za, xw, yb, zb)                                            # the top
        o.box("oak", xw - d, yc + 0.9, za + 1.8, xw - d + 1.8, yb - 1.8, zb - 1.8)                # the door
        o.box("mirror", xw - d - 0.2, yc + 3, za + 4, xw - d, yb - 4, zb - 4)
        o.box("pc_white", xw - 10, ya + 1.8, za + 8, xw - 4, ya + 11, za + 14)                    # a toothbrush cup, a plant
        o.box("pnt_green", xw - 11, ya + 1.8, zb - 16, xw - 4, ya + 10, zb - 8)


def bedroom_walls(o):
    """N956, N957 (the client, 29 Dec 2026: "improve wall cupboard options for bedroom too and other wall features"): bedroom wall cupboards
    and wall features, each a new choice in the group that keeps that spot (22_kitopts.js 114, 123, 109), so they swap with what is there
    and stay clear of the other groups' choices (check_model N510). survey_data.BEDWALL_OPTS; pieces hidden till picked."""
    Q, y, src = D.BEDWALL_OPTS, FLOOR_Y["first"], D.BEDWALL_OPTS["src"]
    # bedroom 1, over the bed (head wall x 0): oak slats on black felt from the headboard up, a cap shelf with a warm strip under it
    S = Q["slats"]; (za, zb), (ya, yb) = S["z"], S["y"]
    o.item("kopt.bed1.over.slats", "An oak slat wall over the bed, a lit shelf", "master", src=src, axis="z", measure=False)
    o.box("felt", 0, y + ya, za, 0.9, y + yb, zb)
    u = za + 0.6
    while u + S["slat"] <= zb - 0.6:
        o.box("artisan", 0.9, y + ya, u, 2.1, y + yb, u + S["slat"]); u += S["slat"] + S["gap"]
    o.box("oak", 0, y + yb, za - 2, S["cap"], y + yb + 2.5, zb + 2)                       # the cap shelf
    o.box("led", 2.5, y + yb - 0.5, za + 3, 4.0, y + yb, zb - 3)                           # its warm strip, washing down the slats
    for m, zz, h in (("pnt_green", za + 14, 14), ("book2", za + 32, 20), ("pc_white", zb - 30, 10)):   # clear of the projector shelf (z 299-354)
        o.box(m, 3, y + yb + 2.5, zz, 11, y + yb + 2.5 + h, zz + (9 if m != "book2" else 3))
    # bedroom 1, over the bed: white cupboards each side of an open oak niche lit from its top, books and a plant in it
    N = Q["niche"]; (za, zb), (ya, yb), d, nw = N["z"], N["y"], N["d"], N["w"]
    zm0, zm1 = (za + zb - nw) / 2, (za + zb + nw) / 2
    o.item("kopt.bed1.over.niche", "Wall cupboards round a lit niche over the bed", "master", src=src, axis="z", measure=False)
    for a, b in ((za, zm0), (zm1, zb)):
        o.box("wardrobe", 0, y + ya, a, d - 1.8, y + yb, b)
        o.box("wardrobe", d - 1.8, y + ya, a + 0.15, d, y + yb, b - 0.15)
        cz = (a + b) / 2
        o.box("chrome", d, y + ya + 2.5, cz - 8, d + 2.4, y + ya + 3.5, cz + 8)
    o.box("oak", 0, y + ya, zm0, d, y + ya + 1.8, zm1); o.box("oak", 0, y + yb - 1.8, zm0, d, y + yb, zm1)
    o.box("oak", 0, y + ya + 1.8, zm0, 0.9, y + yb - 1.8, zm1)                               # its oak back
    o.box("led", 4, y + yb - 2.4, zm0 + 3, d - 4, y + yb - 1.8, zm1 - 3)
    zz = zm0 + 4
    for m, t, h in (("book0", 3, 22), ("book5", 3.5, 24), ("book2", 2.5, 20), ("book0", 3, 21)):
        o.box(m, 3, y + ya + 1.8, zz, 22, y + ya + 1.8 + h, zz + t); zz += t + 0.2
    o.box("pnt_green", 8, y + ya + 1.8, zm1 - 18, 20, y + ya + 16, zm1 - 6)
    # bedroom 2, the side wall (x 0): two oak-fronted wall cupboards, a warm strip under them lighting a lipped record ledge
    B = Q["bed2"]; (za, zb), (ya, yb), d, L = B["z"], B["y"], B["d"], B["ledge"]
    o.item("kopt.bed2.side.oak", "Oak wall cupboards, a lit record ledge under", "bed2", src=src, axis="z", measure=False)
    o.box("wardrobe", 0, y + ya, za, d - 1.8, y + yb, zb)
    zm = (za + zb) / 2
    for a, b in ((za, zm), (zm, zb)):
        o.box("artisan", d - 1.8, y + ya + 0.2, a + 0.15, d, y + yb - 0.2, b - 0.15)
        cz = b - 4 if a == za else a + 3
        o.box("black", d, y + ya + 3, cz, d + 2, y + ya + 18, cz + 1)
    o.box("led", d - 6, y + ya - 0.6, za + 3, d - 4.5, y + ya, zb - 3)
    ly = y + L["y"]
    o.box("oak", 0, ly - 2.5, za, L["d"], ly, zb); o.box("oak", L["d"] - 1.5, ly, za, L["d"], ly + 2.5, zb)
    for i, m in enumerate(("pnt_red", "black", "pnt_navy")):
        z0 = za + 8 + i * 38
        o.box(m, 2.5, ly, z0, 3.2, ly + 31.4, z0 + 31.4)
    # the office, over the bifold (z 274.4, its wall): a long oak display box, three bays, a warm strip in each, small things on show
    F = Q["office"]; (xa, xb), (ya, yb), d = F["x"], F["y"], F["d"]
    zw = next(r["z0"] for r in rooms("first") if r["id"] == "bed3")
    o.item("kopt.office.door.lit", "A lit oak display box over the door", "bed3", src=src, axis="x", measure=False)
    o.box("oak", xa, y + ya, zw, xb, y + ya + 1.8, zw + d); o.box("oak", xa, y + yb - 1.8, zw, xb, y + yb, zw + d)
    bw = (xb - xa) / 3
    for k in range(4):
        u = xa + k * bw - (1.8 if k == 3 else 0)
        o.box("oak", u, y + ya + 1.8, zw, u + 1.8, y + yb - 1.8, zw + d)
    for k, m in enumerate(("pnt_green", "pc_white", "pnt_tan")):
        u = xa + k * bw
        o.box("led", u + 3, y + yb - 2.4, zw + 3, u + bw - 3, y + yb - 1.8, zw + 4.5)
        o.box(m, u + bw / 2 - 5, y + ya + 1.8, zw + 6, u + bw / 2 + 5, y + ya + 13, zw + 16)


def lowland_shoes(o):
    """N927 (the client, 29 Dec 2026: "more bespoke furniture and storage ideas"): the lower landing's side wall (x1), a slim oak shoe
    cabinet with two tilt-out flaps and a top for keys, `kopt.lowland.wall.shoes`, hidden till picked (22_kitopts.js slot 170)."""
    S, y = D.BESPOKE_LOW, FLOOR_Y["lower"]
    xw = next(q for q in rooms("lower") if q["id"] == "lower_landing")["x1"]; (za, zb), h, d = S["z"], S["h"], S["d"]
    o.item("kopt.lowland.wall.shoes", "A slim tilt-out shoe cabinet", "lower_landing", src=S["src"], axis="z", measure=False)
    o.box("black", xw - d + 3, y, za + 1, xw, y + 5, zb - 1)                                       # the plinth
    o.box("oak", xw - d + 1.8, y + 5, za, xw, y + h - 2, zb)
    o.box("oak", xw - d - 0.5, y + h - 2, za - 0.5, xw, y + h, zb + 0.5)                         # the top
    fh = (h - 7) / 2
    for i in range(2):                                                                             # the flaps, a finger pull at the top of each
        a = y + 5 + i * fh
        o.box("oak", xw - d, a + 0.3, za + 0.3, xw - d + 1.8, a + fh - 0.3, zb - 0.3)
        o.box("black", xw - d - 0.3, a + fh - 4, (za + zb) / 2 - 7, xw - d, a + fh - 3, (za + zb) / 2 + 7)
    o.box("chrome", xw - 10, y + h, za + 10, xw - 4, y + h + 1.5, za + 16)                       # keys and a plant on top
    o.box("pnt_green", xw - 13, y + h, zb - 18, xw - 3, y + h + 14, zb - 6)


def litter_hall(o):
    """N810: the hall's shoe bench as a litter bench (22_kitopts.js slot 148, it hides hall.bench), 48 deep, its height kept: the
    tray's end away from the front door, the shoes' end by it. lid: white sides and an oak lid that lifts; drawer: an oak drawer front
    that pulls out to scoop, the way in on the end. Both: a vent grille, a carbon filter, a wipe-clean lining (survey_data.LITTER)."""
    Lt, y = D.LITTER, FLOOR_Y["ground"]; H = Lt["hall"]
    bx0, bx1 = H["x"]; bz0, bz1 = H["z"]; h, zs = H["h"], H["split"]
    tw, td, th = Lt["tray"]; hw_, hh_ = Lt["hole"]
    def body(front):
        o.box(front, bx0 + 1, y, bz0, bx1, y + 4, bz1)                                     # the plinth
        for z_ in (bz0, zs - 1, bz1 - 2):                                                  # the sides and the middle
            o.box(front, bx0 + 1, y + 4, z_, bx1, y + h - 3, z_ + 2)
        o.box(front, bx0 + 1, y + 4, bz0 + 2, bx1, y + 6, zs - 1)                          # the tray end's floor
        o.box("pnt_grey", bx0 + 5, y + 6, bz0 + 3, bx0 + 5 + td, y + 6 + th, bz0 + 3 + tw)  # the tray and its litter
        o.box("pnt_beige", bx0 + 7, y + th, bz0 + 5, bx0 + 3 + td, y + th + 1, bz0 + 1 + tw)
        o.box("skirting", bx0 + 1, y + 20, zs + 1, bx1, y + 22, bz1 - 2)                   # the shoes' end: a shelf, a basket
        o.box("rattan", bx0 + 3, y + 22, zs + 3, bx1 - 3, y + 40, bz1 - 4)
        for k, sm in enumerate(("shoe_white", "shoe_black")):
            o.lathe(sm, (bx0 + bx1) / 2, y + 4, zs + 10 + k * 16, [(0, 0), (4.4, 0), (4.6, 1.2), (4.4, 3.4), (3.4, 5.6), (1.8, 6.6), (0, 6.8)], 2.3, 1.0)
        o.rbar("check", "z", zs + 2, bz1 - 1, bx0 + 1, y + h, bx1 - 1, y + h + 5, 2.0)      # the cushion on the shoes' end
        for k in range(4):                                                                 # the vent grille high on the back of the tray end
            o.box("steel", bx0 + 0.7, y + h - 12 + k * 2.2, zs - 26, bx0 + 1.0, y + h - 11 + k * 2.2, zs - 6)
    def hole_x(za):                                                                        # the way in on the front (x = bx0), from za along z
        o.box("black", bx0 + 1.2, y + 4, za, bx0 + 1.6, y + 4 + hh_ + hw_ / 2, za + hw_)
        for zz in (za - 1.2, za + hw_):
            o.box("oak", bx0 + 0.4, y + 4, zz, bx0 + 2.4, y + 4 + hh_, zz + 1.2)
    # lid: white, the front panel round the way in at the far end, an oak lid over the tray (its hinge strip at the wall), oak top on
    o.item("kopt.hall.litter.lid", "A shoe bench with a litter end", "hall", src=Lt["src"], measure=False)
    body("skirting")
    za = bz0 + 6
    o.box("skirting", bx0, y + 4, bz0 + 2, bx0 + 1.2, y + h - 3, za)
    o.box("skirting", bx0, y + 4, za + hw_, bx0 + 1.2, y + h - 3, zs - 1)
    o.box("skirting", bx0, y + 4 + hh_ + hw_ / 2, za, bx0 + 1.2, y + h - 3, za + hw_)
    o.tube("skirting", "x", bx0, bx0 + 1.2, za + hw_ / 2, y + 4 + hh_, hw_ / 2 - 0.1, 14)
    hole_x(za)
    o.rbar("oak", "z", bz0, zs - 0.3, bx0, y + h - 3, bx1, y + h, 0.8)                     # the lid
    o.rbar("oak", "z", zs + 0.3, bz1, bx0, y + h - 3, bx1, y + h, 0.8)                     # the fixed top over the shoes
    o.box("black", bx1 - 4, y + h, bz0 + 6, bx1 - 1, y + h + 0.4, zs - 6)                  # its hinge
    o.box("black", bx0 - 0.6, y + h - 6, bz0 + 30, bx0, y + h - 4, bz0 + 44)               # a finger lift
    # drawer: an oak drawer front over the tray end, a long handle; the way in on the end facing the hall's corridor
    o.item("kopt.hall.litter.drawer", "A shoe bench with a litter drawer", "hall", src=Lt["src"], measure=False)
    body("skirting")
    o.box("oak", bx0, y + 5, bz0 + 2.3, bx0 + 1.8, y + h - 3.3, zs - 1.3)                  # the drawer's front
    o.box("black", bx0 - 2.4, y + h - 10, bz0 + 12, bx0, y + h - 8.6, zs - 12)             # its bar handle
    xa = bx0 + 8; za_ = bz0
    o.box("skirting", xa - 6, y + 4, za_ - 0.4, xa, y + h - 3, za_)                        # the end's skin round the way in
    o.box("skirting", xa + hw_, y + 4, za_ - 0.4, bx1, y + h - 3, za_)
    o.box("skirting", xa, y + 4 + hh_ + hw_ / 2, za_ - 0.4, xa + hw_, y + h - 3, za_)
    o.tube("skirting", "z", za_ - 0.4, za_, xa + hw_ / 2, y + 4 + hh_, hw_ / 2 - 0.1, 14)
    o.box("black", xa, y + 4, za_ + 1.2, xa + hw_, y + 4 + hh_ + hw_ / 2, za_ + 1.6)
    for xx in (xa - 1.2, xa + hw_):
        o.box("oak", xx, y + 4, za_ - 1.6, xx + 1.2, y + 4 + hh_, za_ + 2)
    o.rbar("oak", "z", bz0, bz1, bx0, y + h - 3, bx1, y + h, 0.8)                         # one oak top


def mouse(o, cx, cz, y):
    """N830: a mouse as itself (E: 11.5 × 6.5 × 3.8, its long way along x): a tapered body, two buttons with a split between them, a scroll
    wheel and a cable stub, not the one block it was."""
    o.box("mouse", cx - 5.7, y, cz - 3.0, cx + 5.7, y + 1.4, cz + 3.0)                              # the base, wider at the heel
    o.box("mouse", cx - 5.4, y + 1.4, cz - 3.2, cx + 1.0, y + 3.4, cz + 3.2)                        # the palm hump
    o.box("mouse", cx + 1.0, y + 1.4, cz - 2.9, cx + 5.4, y + 2.6, cz + 2.9)                        # the buttons, sloping off
    o.box("gap", cx + 1.2, y + 2.6, cz - 0.1, cx + 5.4, y + 2.7, cz + 0.1)                          # the split between them
    o.box("gap", cx + 1.0, y + 2.0, cz - 2.9, cx + 1.1, y + 2.6, cz + 2.9)                          # where the buttons end
    o.box("black", cx + 1.8, y + 2.6, cz - 0.4, cx + 3.2, y + 3.1, cz + 0.4)                        # the scroll wheel
    o.box("black", cx + 5.4, y + 0.6, cz - 0.4, cx + 7.4, y + 1.0, cz + 0.4)                        # the cable stub


def keyboard(o, base, key, x0, x1, z0, z1, y):
    """V2.17 (REAL_PLAN R4): a keyboard as itself: a low case and its rows of keys (E: 19 mm keys, 5 rows, a wider space bar)."""
    o.box(base, x0, y, z0, x1, y + 1.0, z1)
    o.box(base, x0 + 0.4, y + 1.0, z0 + 0.4, x1 - 0.4, y + 1.6, z1 - 0.4)                              # the case steps up to the keys' deck
    o.box("black", x1 - 1.2, y - 0.0, z0 + 1, x1 - 0.2, y + 0.4, z0 + 4)                              # a back foot at each end
    rows, pitch = 5, (x1 - x0 - 1.6) / 5
    for r in range(rows):
        xa = x0 + 0.8 + r * pitch
        if r == 0:                                                 # the front row: the space bar between the corner keys
            o.box(key, xa + 0.2, y + 1.6, (z0 + z1) / 2 - 6, xa + pitch - 0.2, y + 2.5, (z0 + z1) / 2 + 6)
            continue
        n = max(4, int((z1 - z0 - 1.2) // 1.9)); kw = (z1 - z0 - 1.2) / n
        for i in range(n):
            za = z0 + 0.6 + i * kw
            o.box(key, xa + 0.2, y + 1.6, za + 0.15, xa + pitch - 0.2, y + 2.5, za + kw - 0.15)


def bed2(o):
    """v62: bedroom 2 as it is (the client's photo): the desk under the dormer window with its monitor, laptop and chair, the blind; the
    red gloss shelving against the block with a box and a screen on it, the cat tree; the chest and the airer under the slope; the double
    bed with its black headboard against the side wall; a low table by the door."""
    B, y = D.BED2, FLOOR_Y["first"]
    zi = DM["face"] + DM["t"]                                      # the dormer face's inside
    d = B["desk"]
    o.item("bed2.desk", "The black desk", "bed2", src="E", data=("BED2", "desk"), axis="x")
    if "desk" in D.BED2_KEEP:                                      # the music room clears the room (music())
        o.box("black", d["x"][0], y + d["h"] - 3, d["z"][0], d["x"][1], y + d["h"], d["z"][1])
        for lx in (d["x"][0] + 3, d["x"][1] - 6):
            o.box("black", lx, y, d["z"][0] + 3, lx + 3, y + d["h"] - 3, d["z"][1] - 3)
    # the desk only (the client keeps the desk, the bed, the drawers and the red shelving)
    o.item("bed2.blind", "The blind", "bed2", kind="decor", src="client's photo", measure=False)
    op = next(p for p in D.OPENINGS if p["id"] == "bed2_window")   # the blind: a part now (N832), rolled up to start; its case on the dormer face
    roller_in_recess(o, "bed2_blind", op, y, zi, zi + 0.3, zi + 2.5, "Bedroom 2's blind")   # N941: in the opening under its head, as bedroom 3's (the dormer's frame sits 1 behind its face: no deeper reveal)
    o.item("bed2.shelving", "The red shelving", "bed2", src="E (77 × 147 × 39)", data=("BED2", "shelving"), axis="z")
    if "shelving" in D.BED2_KEEP:
        s = B["shelving"]; x0, x1, z0, z1, h, T = s["x"][0], s["x"][1], s["z"][0], s["z"][1], s["h"], 3.8   # 2 × 4 cubes, open to the room
        for za, zb in ((z0, z0 + T), (z1 - T, z1), ((z0 + z1) / 2 - 1, (z0 + z1) / 2 + 1)):
            o.box("red_gloss", x0, y, za, x1, y + h, zb)
        for k in range(5):
            yy = y + (h - T) * k / 4
            o.box("red_gloss", x0, yy, z0, x1, yy + T, z1)
        o.box("red_back", x0 + 0.3, y + 0.3, z0 + 0.3, x0 + 1.3, y + h - 0.3, z1 - 0.3)
    o.item("bed2.chest", "The black chest of drawers", "bed2", src="E", data=("BED2", "chest"), axis="z")
    if "chest" in D.BED2_KEEP:
        c = B["chest"]                                             # its side on the side wall, standing out, drawers to the bed
        o.box("black", c["x"][0], y, c["z"][0], c["x"][1], y + c["h"], c["z"][1])
        for k in range(1, 4):
            o.box("gap", c["x"][0] + 1, y + c["h"] * k / 4 - 0.4, c["z"][1], c["x"][1] - 1, y + c["h"] * k / 4 + 0.4, c["z"][1] + 0.3)
        for k in range(4):
            cx_ = (c["x"][0] + c["x"][1]) / 2
            o.box("chrome", cx_ - 6, y + c["h"] * (k + 0.55) / 4, c["z"][1] + 0.3, cx_ + 6, y + c["h"] * (k + 0.55) / 4 + 1.5, c["z"][1] + 2.5)
    if "bed" not in D.BED2_KEEP:                                   # the music room's day bed instead (music())
        return
    o.item("bed2.bed", "The double bed", "bed2", src="E (135 × 190)", data=("BED2", "bed"), axis="z")
    b_ = B["bed"]; bx0, bx1, bz0, bz1 = b_["x"][0], b_["x"][1], b_["z"][0], b_["z"][1]
    o.box("leather", bx0, y, bz0, bx0 + 8, y + b_["head_h"], bz1)
    o.box("leather", bx0 + 8, y + 8, bz0, bx1, y + 32, bz1)
    o.box("mattress", bx0 + 10, y + 32, bz0 + 4, bx1 - 3, y + 52, bz1 - 4)   # the mattress in cloth (it was shiny uPVC)
    o.box("check", bx0 + 40, y + 52, bz0 + 2, bx1 - 1, y + 58, bz1 - 2)
    for pz in (bz0 + 8, (bz0 + bz1) / 2 + 3):
        o.box("pillow", bx0 + 10, y + 52, pz, bx0 + 42, y + 64, pz + 62)   # soft, puffed pillows (they were pot-coloured slabs)


def boiler(o):
    """The boiler cupboard (the client's word for it). v76, the client: "It also actually just houses towels and boxes for stuff no
    boiler" (the boiler is in the kitchen: kitchen()): two shelves of folded towels, storage boxes on the floor (E: 60 deep shelves)."""
    r = next(q for q in rooms("first") if q["id"] == "airing"); y = FLOOR_Y["first"]
    o.item("airing.shelves", "The towel shelves", "airing", src="client (towels and boxes) + E", measure=False)
    for sy, cols in ((95, ("duvet", "cloth4", "cloth1")), (150, ("cloth4", "duvet", "cloth6"))):
        o.box("wardrobe", r["x0"] + 1, y + sy, r["z0"] + 1, r["x1"] - 1, y + sy + 2, r["z1"] - 1)   # a shelf
        for xa in (r["x0"] + 1, r["x1"] - 3.5):                                                  # N198: on a batten each end
            o.box("wardrobe", xa, y + sy - 3.5, r["z0"] + 1, xa + 2.5, y + sy, r["z1"] - 1)
        n = 3; zw = (r["z1"] - r["z0"] - 8) / n
        for i, c in enumerate(cols):                                                              # folded towels on it
            za = r["z0"] + 4 + i * zw
            o.box(c, r["x0"] + 6, y + sy + 2, za, r["x0"] + 44, y + sy + 16 + (i % 2) * 4, za + zw - 2)
    o.item("airing.boxes", "The storage boxes", "airing", src="E", measure=False)
    for i in range(2):                                                                            # boxes for stuff on the floor
        za = r["z0"] + 3 + i * ((r["z1"] - r["z0"] - 6) / 2)
        o.box("storebox", r["x0"] + 16, y, za, r["x0"] + 58, y + 32, za + (r["z1"] - r["z0"] - 6) / 2 - 2)   # 27 Nov: clear of the radiator
    o.box("storebox", r["x0"] + 18, y + 32, r["z0"] + 8, r["x0"] + 52, y + 56, r["z0"] + 30)
    # N651 (her photo, 28 Dec): the floor is clear to the door; the boiler water's pipes come up at the back and the pump sits low, an inch up
    o.item("airing.pump", "The boiler pump and pipes", "airing", src="client (28 Dec 2026)", measure=False)
    o.box("steel_dark", r["x0"] + 3, y + 2.5, r["z0"] + 3, r["x0"] + 15, y + 15, r["z0"] + 16)             # the pump's body
    o.box("black", r["x0"] + 5, y + 15, r["z0"] + 5.5, r["x0"] + 13, y + 18, r["z0"] + 13.5)              # its head
    for xx in (r["x0"] + 5, r["x0"] + 10):
        o.tube("copper", "y", y + 2.5, y + 30, xx, r["z0"] + 1.6, 1.1, 8)                                    # the two pipes up from the floor, by the side wall


def master_dress(o):
    """N269 (the review: the master's window bare, no decor): a pole and sill-length lined curtains drawn back each side of the window, a
    rug by the bed, a throw over the duvet's foot (on the lid, so it lifts with it: master()), a framed print over the headboard."""
    Dd, y = D.MASTER_DRESS, FLOOR_Y["first"]
    c = Dd["curtains"]; zc = FRONT - 6
    o.item("master.curtains", "The curtains", "master", kind="decor", src=Dd["src"], data=("MASTER_DRESS", "curtains"), axis="x")
    o.lathe("chrome", c["pole"][0], y + c["y"][1] - 1.6, zc, [(0, 0), (1.6, 0), (1.6, 3.2), (0, 3.2)])   # the finials
    o.lathe("chrome", c["pole"][1], y + c["y"][1] - 1.6, zc, [(0, 0), (1.6, 0), (1.6, 3.2), (0, 3.2)])
    o.prism("steel_dark", "x", c["pole"][0], c["pole"][1], [(zc + 1.2 * math.cos(i * math.pi / 5), y + c["y"][1] + 1.2 * math.sin(i * math.pi / 5)) for i in range(10)])
    for xb in (c["pole"][0] + 8, c["pole"][1] - 8):
        o.box("steel_dark", xb - 0.8, y + c["y"][1] - 0.8, zc, xb + 0.8, y + c["y"][1] + 0.8, FRONT)
    # N833 (the client, 29 Dec: bedroom 1's curtains close): each panel a part that spreads from its outer edge across to the middle and
    # squashes back to its stack (the concertina's way, along x); drawn shut, it starts open (the stacks as they were)
    (la, lb), (ra, rb) = c["x"]; mid = (c["pole"][0] + c["pole"][1]) / 2
    for nm, outer, far in (("curtain.master.l", la, mid + 1.5), ("curtain.master.r", rb, mid - 1.5)):
        pn = o.part(nm, (outer, y + c["y"][0], zc), "cx", round((1 - abs(lb - la) / abs(far - outer)) * 100, 1), t0=1, label="The curtains")
        # N940 (29 Dec: "gaps in when drawn"): one cloth, its section a soft wave along the width (a fold every 12), 1.2 thick; strips
        # at different depths let the window show between them from the side
        n = max(8, int(abs(far - outer) / 1.5)); wv = [(outer + (far - outer) * k / n, zc - 2.3 + 1.6 * math.sin(2 * math.pi * abs(far - outer) * k / n / 12)) for k in range(n + 1)]
        pn.prism("cloth3", "y", y + c["y"][0], y + c["y"][1] - 2, [(x_, z_ - 0.6) for x_, z_ in wv] + [(x_, z_ + 0.6) for x_, z_ in wv[::-1]], sm=True)
    r = Dd["rug"]
    o.item("master.rug", "The rug", "master", kind="decor", src=Dd["src"], data=("MASTER_DRESS", "rug"), axis="z")
    o.box("sisal", r["x"][0], y, r["z"][0], r["x"][1], y + 1, r["z"][1])
    o.box("book2", r["x"][0] + 5, y + 1, r["z"][0] + 5, r["x"][1] - 5, y + 1.3, r["z"][0] + 8)   # its border bands
    o.box("book2", r["x"][0] + 5, y + 1, r["z"][1] - 8, r["x"][1] - 5, y + 1.3, r["z"][1] - 5)
    p = Dd["print"]
    o.item("master.print", "The print", "master", kind="decor", src=Dd["src"], data=("MASTER_DRESS", "print"), axis="z")
    (z0, z1), (y0, y1) = p["z"], p["y"]
    o.box("oak", 0, y + y0, z0, 2.4, y + y1, z1)                    # the frame, a mount, the picture: a calm abstract in the room's colours
    o.box("paper", 2.4, y + y0 + 2, z0 + 2, 2.7, y + y1 - 2, z1 - 2)
    o.box("cloth3", 2.7, y + y0 + 8, z0 + 8, 2.9, y + (y0 + y1) / 2, z1 - 8)
    o.box("book5", 2.7, y + (y0 + y1) / 2, z0 + 8, 2.9, y + y1 - 8, (z0 + z1) / 2 + 6)
    o.box("check", 2.7, y + (y0 + y1) / 2, (z0 + z1) / 2 + 6, 2.9, y + y1 - 8, z1 - 8)
    o.end()


def master(o):
    """v63: the master bedroom: the pine ottoman bed in the middle facing the door (slatted headboard, panelled base, mattress, duvet);
    v68 storage for two: a pine bedside each side, the chest under the window, the ottoman's lid lifting on its struts over four boxes
    (the viewer's Lift the bed), the two wardrobe frames fitted out alike, a BILLY between them and the bed."""
    M_, y = D.MASTER, FLOOR_Y["first"]
    b = M_["bed"]; x0, x1, z0, z1 = b["x"][0], b["x"][1], b["z"][0], b["z"][1]
    o.item("master.bed", "The pine ottoman bed", "master", src="E (king, 150 × 200)", data=("MASTER", "bed"), axis="z")
    o.box("pine", x0, y, z0, x0 + 6, y + b["head_h"], z0 + 6); o.box("pine", x0, y, z1 - 6, x0 + 6, y + b["head_h"], z1)      # headboard posts
    o.box("pine", x0, y + b["head_h"] - 8, z0, x0 + 5, y + b["head_h"], z1); o.box("pine", x0, y + 62, z0, x0 + 5, y + 70, z1)
    # N273 ("still upgrade the furniture we have"): a moulded cap along the headboard's top rail, a bead under it, turned caps on the
    # posts, and the slats round (oval spindles, were square boxes)
    yh = y + b["head_h"]
    o.box("pine", x0 - 0.8, yh, z0 + 6, x0 + 6.6, yh + 2.2, z1 - 6)
    o.box("pine_dark", x0 - 0.3, yh - 9.2, z0 + 6, x0 + 5.6, yh - 8.4, z1 - 6)
    for zc in (z0 + 3, z1 - 3):
        o.lathe("pine", x0 + 3, yh, zc, [(0, 0), (3.6, 0), (3.6, 1.2), (2.2, 2.2), (2.8, 4.2), (1.8, 6), (0, 6.4)])
    n = 13
    for k in range(n):                                             # the slats
        zz = z0 + 10 + (z1 - z0 - 20) * (k + 0.5) / n
        o.lathe("pine", x0 + 2.5, y + 70, zz, [(0, 0), (1, 0), (1, b["head_h"] - 78), (0, b["head_h"] - 78)], 1.5, 2.5)
    T = 2.0                                                        # the ottoman: a panelled pine box, open at the top
    o.box("pine", x0 + 6, y, z0, x1, y + 4, z1)
    o.box("pine", x0 + 6, y + 4, z0, x1, y + 36, z0 + T); o.box("pine", x0 + 6, y + 4, z1 - T, x1, y + 36, z1)
    o.box("pine", x1 - T, y + 4, z0 + T, x1, y + 36, z1 - T); o.box("pine", x0 + 6, y + 4, z0 + T, x0 + 6 + T, y + 36, z1 - T)
    o.box("pine_dark", x1, y + 6, z0 + 8, x1 + 0.4, y + 32, z1 - 8)
    bx = b["boxes"]                                                # four storage boxes inside, two by two
    for i in range(2):
        for j in range(2):
            xa = x0 + 6 + T + 8 + i * (bx["w"] + 6); za = (z0 + z1) / 2 + (j - 1) * (bx["d"] + 4) + 2
            o.box("storebox", xa, y + 4, za, xa + bx["w"], y + 4 + bx["h"], za + bx["d"])
    hx, hy = x0 + 6 + T, y + 36                                    # the lid hinges at the head end; the struts lift the foot
    lid = o.part("bed_lift", (hx, hy, (z0 + z1) / 2), "z", b["lift"])
    lid.box("pine", hx, hy, z0, x1, hy + 2, z1)                    # the slatted lid (the mattress's base)
    lid.box("mattress", x0 + 8, y + 38, z0 + 4, x1 - 3, y + 60, z1 - 4)  # mattress
    for yy in (y + 38.6, y + 59.4):                                 # N273: its piping round the top and bottom edges, and its tick's border
        lid.box("gap", x0 + 7.6, yy - 0.6, z0 + 3.6, x1 - 2.6, yy + 0.6, z0 + 4.4); lid.box("gap", x0 + 7.6, yy - 0.6, z1 - 4.4, x1 - 2.6, yy + 0.6, z1 - 3.6)
        lid.box("gap", x1 - 3.4, yy - 0.6, z0 + 4.4, x1 - 2.6, yy + 0.6, z1 - 4.4); lid.box("gap", x0 + 7.6, yy - 0.6, z0 + 4.4, x0 + 8.4, yy + 0.6, z1 - 4.4)
    for k in range(1, 4):                                           # the side's vents, as a pocket-sprung mattress's
        for zz in (z0 + 3.9, z1 - 4.1):
            xv = x0 + 8 + (x1 - x0 - 11) * k / 4
            lid.box("gap", xv - 1, y + 48, zz - 0.2, xv + 1, y + 50, zz + 0.2)
    # (N36, the client: the beds "read as flat grey slabs"): the duvet lofty (10 thick, drawn soft in 20_go.js clothBox), its edges
    # rolled over the mattress's, turned down at the pillows, its sides and foot hanging in soft ripples under the roll; two plump pillows
    lid.box("duvet", x0 + 56, y + 59, z0 + 0.5, x1 + 0.5, y + 69, z1 - 0.5)
    lid.box("duvet", x0 + 54, y + 63, z0 + 1, x0 + 74, y + 74, z1 - 1)   # turned down at the pillows,
    for za, zb in ((z0 + 0.5, z0 + 2.5), (z1 - 2.5, z1 - 0.5)):      # draped down the sides and over the foot
        lid.box("duvet", x0 + 58, y + 41, za, x1 - 1, y + 63, zb)
    lid.box("duvet", x1 - 2.5, y + 41, z0 + 3, x1 - 0.5, y + 63, z1 - 3)
    for pz in (z0 + 8, (z0 + z1) / 2 + 2):
        lid.box("pillow", x0 + 7, y + 60, pz, x0 + 52, y + 76, pz + 70)   # 48 × 74 (a standard pillow, E), 16 plump
    lid.box("cloth6", x1 - 48, y + 69, z0 - 0.5, x1 - 2, y + 71, z1 + 0.5)   # N269: a throw across the foot, hanging a little each side
    for za, zb in ((z0 - 0.5, z0 + 0.5), (z1 - 0.5, z1 + 0.5)):
        lid.box("cloth6", x1 - 48, y + 52, za, x1 - 2, y + 69, zb)
    for za, zb in M_["bedsides"]:                                  # pine bedside drawers, round knobs
        o.item(f"master.bedside{int(za)}", "A pine bedside", "master", src="E", data=("MASTER", "bedsides"), axis="z")
        # the client: "blocky ... furniture looks more real": built as a real one is: the carcass, its sides framing the front, a top
        # over it, three drawer fronts each its own (a gap round each, just proud), not a block with lines on it
        o.box("pine", 0, y + 6, za, 33.4, y + 57.6, zb)                                   # the carcass
        o.box("pine", 0, y + 57.6, za - 0.6, 35.6, y + 60, zb + 0.6)                       # the top, over the front and sides
        for z_a, z_b in ((za, za + 1.6), (zb - 1.6, zb)):                                  # the sides to the front
            o.box("pine", 33.4, y + 6, z_a, 35, y + 57.6, z_b)
        o.box("pine", 33.4, y + 6, za + 1.6, 35, y + 7.6, zb - 1.6)                        # the bottom rail
        for k in range(3):
            yy = y + 7.6 + k * 16.67
            o.box("pine", 33.4, yy + 0.25, za + 1.85, 35.3, yy + 16.42, zb - 1.85)        # a drawer's front
            o.box("knob", 35.3, yy + 6.8, (za + zb) / 2 - 1.5, 38.1, yy + 9.8, (za + zb) / 2 + 1.5)    # a round wooden knob (the photo)
        for fx, fz in ((4, za + 4), (31, za + 4), (4, zb - 4), (31, zb - 4)):                 # turned bun feet (the photo), not blocks
            o.lathe("pine_dark", fx, y, fz, [(0, 0), (2.2, 0), (3.1, 1.2), (3.3, 2.8), (2.9, 4.6), (2.2, 5.6), (2.4, 6), (0, 6)])
    o.item("master.chest", "The pine chest of drawers", "master", src="E", data=("MASTER", "chest"), axis="x")
    c = M_["chest"]                                                # N511: slim, left of the radiator under the window, its drawers to the room
    (cx0, cx1), (cz0, cz1), ct = c["x"], c["z"], y + c["h"] - 2.4                       # as the bedsides: carcass, sides, top, four fronts
    o.box("pine", cx0, y + 6, cz0 + 1.6, cx1, ct, cz1)
    o.box("pine", cx0 - 0.6, ct, cz0 - 0.6, cx1 + 0.6, y + c["h"], cz1)
    for x_a, x_b in ((cx0, cx0 + 1.6), (cx1 - 1.6, cx1)):
        o.box("pine", x_a, y + 6, cz0, x_b, ct, cz0 + 1.6)
    o.box("pine", cx0 + 1.6, y + 6, cz0, cx1 - 1.6, y + 7.6, cz0 + 1.6)
    hd = (ct - y - 7.6) / 4
    for k in range(4):
        y0_ = y + 7.6 + k * hd
        o.box("pine", cx0 + 1.85, y0_ + 0.25, cz0 - 0.3, cx1 - 1.85, y0_ + hd - 0.25, cz0 + 1.6)
        for fx in (cx0 + 20, cx1 - 20):
            o.box("knob", fx - 1.5, y0_ + hd / 2 - 1.5, cz0 - 3.1, fx + 1.5, y0_ + hd / 2 + 1.5, cz0 - 0.3)    # round knobs
    w = M_["wardrobes"]; zb_ = next(r["z0"] for r in rooms("first") if r["id"] == "master") + 0.5   # the alcove's back wall (v69: fitted)
    # the client: "only the frames with no doors right now"; v68 one each, fitted out alike. V2.46 (REAL_PLAN N6): built as a PAX
    # frame is (ikea.com: sides and top 1.8, the base panel over a plinth set back as a kick). N410: each frame's inside its own piece
    # (`master.wardrobeN.fit`), so bedroom 1's designs can fit it out another way (bed1_options)
    T_, zf_ = 1.8, zb_ + w["d"] - 0.3
    for k in range(w["n"]):
        o.item(f"master.wardrobe{k + 1}", "Wardrobe " + str(k + 1), "master", src="client (two 1 m) + E", data=("MASTER", "wardrobes"), axis="x")
        xa, xb = w["x0"] + k * w["w"] + 0.5, w["x0"] + (k + 1) * w["w"] - 0.5
        o.box("wardrobe", xa, y, zb_, xa + T_, y + w["h"], zf_); o.box("wardrobe", xb - T_, y, zb_, xb, y + w["h"], zf_)   # the sides
        o.box("wardrobe", xa + T_, y + w["h"] - T_, zb_, xb - T_, y + w["h"], zf_)                                       # the top
        o.box("wardrobe", xa + T_, y + 6.2, zb_ + 0.6, xb - T_, y + 8, zf_)                                              # the base panel
        o.box("wardrobe", xa + T_, y, zb_ + 2, xb - T_, y + 6.2, zf_ - 2.5)                                              # the plinth, set back
        o.box("wardrobe_back", xa + T_, y + 8, zb_, xb - T_, y + w["h"] - T_, zb_ + 0.6)
        for i in range(2):                                         # boxes on top of the frame to the ceiling
            o.box("storebox", xa + 3 + i * 47, y + w["h"], zb_ + 4, xa + 47 + i * 47, y + w["h"] + w["top_boxes"], zb_ + w["d"] - 6)
        o.item(f"master.wardrobe{k + 1}.fit", f"Wardrobe {k + 1}'s inside", "master", src="ikea.com (KOMPLEMENT) + E", measure=False, axis="x")
        wardrobe_fit(o, xa, xb, y, zb_, zf_, w, k, "now")


COLS = ["#3d4a5c", "#b9b2a6", "#7a2f2f", "#2f3b2f", "#d8d2c4", "#555555", "#9b8b6e"]


def wardrobe_fit(o, xa, xb, y, zb_, zf_, w, k, how):
    """A wardrobe frame's inside (between its sides): "now" a top shelf, a hanging rail, three KOMPLEMENT drawers (each its pull);
    N410 "double" two rails, the top shelf over them (shirts and tees up, trousers and tees under); "tower" six drawers and two shelves
    with folded piles, no rail. The clothes as garments on their hangers, folded piles on the shelves."""
    T_, cols, Q = 1.8, COLS, D.BED1_OPTS
    hz = zb_ + w["d"] / 2
    # a garment's outline (along the rail's depth, down from its hanger's bar), its thickness on the rail
    tee = [(-6, 5.4), (-20, 0.8), (-24.5, -3), (-24, -16), (-18.5, -18.5), (-17.2, -14), (-17.5, -68), (17.5, -68), (17.2, -14), (18.5, -18.5), (24, -16), (24.5, -3), (20, 0.8), (6, 5.4), (0, 3)]
    shirt = [(-6, 5.4), (-19.5, 0.8), (-21.5, -2), (-22.5, -60), (-18.2, -60.5), (-17, -20), (-17.5, -78), (17.5, -78), (17, -20), (18.2, -60.5), (22.5, -60), (21.5, -2), (19.5, 0.8), (6, 5.4), (0, 2.6)]
    coat = [(-6.5, 5.4), (-20, 0.8), (-22, -2), (-23.5, -62), (-19.4, -62.5), (-17.5, -22), (-20, -100), (20, -100), (17.5, -22), (19.4, -62.5), (23.5, -62), (22, -2), (20, 0.8), (6.5, 5.4), (0, 1.5)]
    dress = [(-5, 5.4), (-13, 2), (-15, -10), (-14, -30), (-15, -50), (-21, -95), (21, -95), (15, -50), (14, -30), (15, -10), (13, 2), (5, 5.4), (0, 1)]
    trousers = [(-6, 5.4), (-17, 1.5), (-16, -58), (16, -58), (17, 1.5), (6, 5.4), (0, 3)]
    hanger = [(-21, -0.6), (0, 6.6), (21, -0.6), (21, 0.6), (0, 7.8), (-21, 0.6)]

    def drawers(n):                                                # KOMPLEMENT drawers at the bottom, white fronts, a pull each
        for d_ in range(n):
            ya = y + 8 + d_ * w["drawer_h"]
            o.box("wardrobe", xa + T_ + 0.3, ya + 0.3, zf_ - 2, xb - T_ - 0.3, ya + w["drawer_h"] - 0.3, zf_)
            o.box("chrome", (xa + xb) / 2 - 8, ya + w["drawer_h"] / 2 - 0.6, zf_, (xa + xb) / 2 + 8, ya + w["drawer_h"] / 2 + 0.6, zf_ + 1.5)
        yd = y + 8 + n * w["drawer_h"]
        o.box("wardrobe", xa + T_, yd, zb_ + 0.6, xb - T_, yd + 1.8, zf_)

    def shelf(h, piles=True, j0=0):                                # a shelf at h, folded piles on it
        o.box("wardrobe", xa + T_, y + h, zb_ + 0.6, xb - T_, y + h + 1.8, zf_)
        for i in range(2 if piles else 0):
            for j in range(3):
                fx, fz = xa + 10 + i * 42 + (j % 2) * 1.2, zb_ + 8 + (j % 2) * 1.5
                o.box("cloth%d" % ((i + j + k + j0) % len(cols)), fx, y + h + 1.8 + j * 4.4, fz, fx + 33, y + h + 6 + j * 4.4, fz + 33)

    def rail(h, rack):                                             # an oval rail in its two end sockets, the garments hung on it
        yb = y + h - 4.5
        pts = [(hz + 1.0 * math.cos(t * math.pi / 6), y + h + 1.5 * math.sin(t * math.pi / 6)) for t in range(12)]
        o.prism("chrome", "x", xa + T_ + 1.2, xb - T_ - 1.2, pts)
        for ex in (xa + T_, xb - T_ - 1.2):
            o.box("chrome", ex, y + h - 2.2, hz - 2, ex + 1.2, y + h + 2.2, hz + 2)
        for i, (g, t) in enumerate(rack):
            xc = xa + 10.75 + i * (w["w"] - 16) / len(rack)                                  # each on its hanger, the hook over the rail
            o.prism("cloth%d" % ((i + 3 * k) % len(cols)), "x", xc - t / 2, xc + t / 2, [(hz + u, yb + v) for u, v in g])
            o.prism("chrome", "x", xc - 0.35, xc + 0.35, [(hz + u, yb + v) for u, v in hanger])
            o.box("chrome", xc - 0.35, yb + 7.8, hz - 0.35, xc + 0.35, y + h + 1.8, hz + 0.35)

    rack = [(shirt, 3.0), (tee, 2.5), (shirt, 3.0), (coat, 6.0), (tee, 2.5), (trousers, 3.0), (shirt, 3.0), (dress, 3.5), (tee, 2.5), (shirt, 3.0)]
    if how == "now":
        drawers(w["drawers"]); shelf(175); rail(166, rack[k:] + rack[:k])
    elif how == "double":
        dq = Q["double"]; shelf(175); rail(dq["rails"][0], [(shirt, 3.0), (tee, 2.5)] * 6)
        rail(dq["rails"][1], [(trousers, 3.0), (tee, 2.5)] * 6)
    else:                                                          # the drawer tower
        tq = Q["tower"]; drawers(tq["drawers"])
        for j, h in enumerate(tq["shelves"]):
            shelf(h, j0=j + 1)
        shelf(175, j0=3)


def pine_drawers(o, x0, x1, za, zb, y, h, rows, cols=1, depth=None):
    """A pine chest against the wall at x0 (its front at x1) or the wall behind z (depth None: along x, its front at za): carcass,
    sides to the front, a top over it, rows × cols drawer fronts each its own, a round knob each, turned bun feet. N410's options."""
    if depth is None:                                              # a bedside: along z, facing +x
        o.box("pine", x0, y + 6, za, x1 - 1.6, y + h - 2.4, zb)
        o.box("pine", x0, y + h - 2.4, za - 0.6, x1 + 0.6, y + h, zb + 0.6)
        for z_a, z_b in ((za, za + 1.6), (zb - 1.6, zb)):
            o.box("pine", x1 - 1.6, y + 6, z_a, x1, y + h - 2.4, z_b)
        o.box("pine", x1 - 1.6, y + 6, za + 1.6, x1, y + 7.6, zb - 1.6)
        hd = (h - 10) / rows
        for r in range(rows):
            yy = y + 7.6 + r * hd
            o.box("pine", x1 - 1.6, yy + 0.25, za + 1.85, x1 + 0.3, yy + hd - 0.25, zb - 1.85)
            o.box("knob", x1 + 0.3, yy + hd / 2 - 1.5, (za + zb) / 2 - 1.5, x1 + 3.1, yy + hd / 2 + 1.5, (za + zb) / 2 + 1.5)
        feet = ((x0 + 4, za + 4), (x1 - 4, za + 4), (x0 + 4, zb - 4), (x1 - 4, zb - 4))
    else:                                                          # a chest along x, its back to the wall at zb, facing -z
        z0 = zb - depth
        o.box("pine", x0, y + 6, z0 + 1.6, x1, y + h - 2.4, zb)
        o.box("pine", x0 - 0.6, y + h - 2.4, z0 - 0.6, x1 + 0.6, y + h, zb)
        for x_a, x_b in ((x0, x0 + 1.6), (x1 - 1.6, x1)):
            o.box("pine", x_a, y + 6, z0, x_b, y + h - 2.4, z0 + 1.6)
        o.box("pine", x0 + 1.6, y + 6, z0, x1 - 1.6, y + 7.6, z0 + 1.6)
        hd, wd = (h - 10) / rows, (x1 - x0 - 3.2) / cols
        for r in range(rows):
            yy = y + 7.6 + r * hd
            for c in range(cols):
                xa = x0 + 1.6 + c * wd
                o.box("pine", xa + 0.25, yy + 0.25, z0 - 0.3, xa + wd - 0.25, yy + hd - 0.25, z0 + 1.6)
                o.box("knob", xa + wd / 2 - 1.5, yy + hd / 2 - 1.5, z0 - 3.1, xa + wd / 2 + 1.5, yy + hd / 2 + 1.5, z0 - 0.3)
        feet = ((x0 + 4, z0 + 4), (x1 - 4, z0 + 4), (x0 + 4, zb - 4), (x1 - 4, zb - 4))
    for fx, fz in feet:
        o.lathe("pine_dark", fx, y, fz, [(0, 0), (2.2, 0), (3.1, 1.2), (3.3, 2.8), (2.9, 4.6), (2.2, 5.6), (2.4, 6), (0, 6)])


def bed1_options(o):
    """N410 (the client, 16 Dec 2026: "improve storage solutions in the bedroom and layout without removing wardrobe or bed ... keep
    current as default and add options"): bedroom 1's designs (survey_data.BED1_OPTS), each its own piece `kopt.bed1.<group>.<choice>`,
    drawn here and hidden by the page till picked (22_kitopts.js), so the bake never sees them. The bed and the two frames stay put."""
    M_, Q, y = D.MASTER, D.BED1_OPTS, FLOOR_Y["first"]
    w = M_["wardrobes"]; zb_ = next(r["z0"] for r in rooms("first") if r["id"] == "master") + 0.5
    zf_, src = zb_ + w["d"] - 0.3, Q["src"]
    zd_ = zf_ + 1.6                                                           # N510: the doors in front of the insides' pulls
    frames = [(w["x0"] + k * w["w"] + 0.5, w["x0"] + (k + 1) * w["w"] - 0.5) for k in range(w["n"])]
    # doors: two hinged a frame (49.5 × 201), a long bar each by the middle
    hq = Q["hinged"]; nd = 0
    o.item("kopt.bed1.doors.hinged", "White doors on the wardrobes", "master", src=src, data=("BED1_OPTS", "hinged"), axis="x", measure=False)
    for xa, xb in frames:
        xm = (xa + xb) / 2
        for d0, d1 in ((xa, xm - hq["gap"] / 2), (xm + hq["gap"] / 2, xb)):
            # N657: each door on its hinge at the frame's outer edge (a part, tap only: door.cab_*), swinging out into the room
            left = d0 < xm; nd += 1
            pd = o.part(f"door.cab_w{nd}", (d0 if left else d1, y, zd_ + hq["t"] / 2), "y", -95.0 if left else 95.0, label="The wardrobe door")
            pd.box("wardrobe", d0, y + 0.4, zd_, d1, y + w["h"], zd_ + hq["t"])
            hx = d1 - 4 if left else d0 + 3
            pd.box("chrome", hx, y + 95, zd_ + hq["t"], hx + 1, y + 125, zd_ + hq["t"] + 2.4)
    # doors: a pair of mirror sliders on a top track across both frames
    sq = Q["slide"]; x0, x1 = frames[0][0], frames[-1][1]; xm = (x0 + x1) / 2
    o.item("kopt.bed1.doors.mirror", "Mirror sliding doors", "master", src=src, data=("BED1_OPTS", "slide"), axis="x", measure=False)
    o.box("chrome", x0, y + w["h"] - 2, zd_, x1, y + w["h"], zd_ + sq["track"])
    o.box("chrome", x0, y, zd_, x1, y + 1, zd_ + sq["track"])
    for (a, b), zz in (((x0, xm + 1.5), zd_ + 0.6), ((xm - 1.5, x1), zd_ + 3.4)):
        o.box("wardrobe", a, y + 1, zz, b, y + w["h"] - 2, zz + sq["t"])
        o.box("mirror", a + sq["frame"], y + 1 + sq["frame"], zz + sq["t"], b - sq["frame"], y + w["h"] - 2 - sq["frame"], zz + sq["t"] + 0.3)
    # the insides: wardrobe 1 a double rail; wardrobe 2 a drawer tower
    o.item("kopt.bed1.inside.double", "A double rail in wardrobe 1", "master", src=src, data=("BED1_OPTS", "double"), axis="x", measure=False)
    wardrobe_fit(o, *frames[0], y, zb_, zf_, w, 0, "double")
    o.item("kopt.bed1.inside.tower", "A drawer tower in wardrobe 2", "master", src=src, data=("BED1_OPTS", "tower"), axis="x", measure=False)
    wardrobe_fit(o, *frames[1], y, zb_, zf_, w, 1, "tower")
    # bedsides: taller pine, five drawers, under the sockets; or wall-hung oak with a drawer, a basket under
    tq, fq = Q["tall"], Q["float"]
    o.item("kopt.bed1.sides.tall", "Taller bedsides, five drawers", "master", src=src, data=("BED1_OPTS", "tall"), axis="z", measure=False)
    for za, zb in M_["bedsides"]:
        pine_drawers(o, 0, 35, za, zb, y, tq["h"], tq["drawers"])
    o.item("kopt.bed1.sides.float", "Wall-hung bedsides, a basket under", "master", src=src, data=("BED1_OPTS", "float"), axis="z", measure=False)
    for za, zb in M_["bedsides"]:
        (ya, yb), d = fq["y"], fq["d"]
        o.box("oak", 0, y + ya, za, d - 1.6, y + yb, zb)
        o.box("oak", d - 1.6, y + ya + 1, za + 1, d, y + yb - 1, zb - 1)                         # its drawer's front
        o.box("knob", d, y + (ya + yb) / 2 - 1.5, (za + zb) / 2 - 1.5, d + 2.8, y + (ya + yb) / 2 + 1.5, (za + zb) / 2 + 1.5)
        bq = fq["basket"]
        o.box("rattan", 3, y, za + 2, 3 + bq["d"], y + bq["h"], zb - 2)
    # under the window (N510: the radiator fills it): a slatted oak radiator cover, its top a deep sill under the window's, the heat out
    # through the slats; or a slim pine chest in the corner left of the radiator, 30 deep, so 60 stays to walk past the bed's foot
    uq = Q["under"]; (ux0, ux1), ud, zw = uq["x"], uq["d"], M_["chest"]["z"][1]
    o.item("kopt.bed1.window.seat", "A slatted radiator cover under the window", "master", src=src, data=("BED1_OPTS", "seat"), axis="x", measure=False)
    sq = Q["seat"]; sh = sq["h"]; zs = zw - ud
    for xx in (ux0, ux1 - 2):
        o.box("oak", xx, y, zs, xx + 2, y + sh - 3, zw)                                          # its ends
    xx = ux0 + 2 + sq["gap"]
    while xx + sq["slat"] <= ux1 - 2 - sq["gap"] + 0.01:                                       # the slats, the heat out between them
        o.box("oak", xx, y + 8, zs, xx + sq["slat"], y + sh - 3, zs + 2); xx += sq["slat"] + sq["gap"]
    o.box("oak", ux0, y + 6, zs, ux1, y + 8, zs + 2)                                           # the bottom rail
    for k in range(9):                                                                          # the top, slatted too
        o.box("oak", ux0 - 1, y + sh - 3, zs - 1 + k * (ud + 1) / 9, ux1 + 1, y + sh, zs - 1 + k * (ud + 1) / 9 + (ud + 1) / 9 - 0.6)
    zz = ux0 + 10
    for m, t, h in (("book0", 3, 22), ("book2", 2.5, 20), ("book5", 3.5, 23)):
        o.box(m, zz, y + sh, zs + 6, zz + t, y + sh + h, zs + 22); zz += t + 0.2
    o.box("rattan", ux1 - 40, y + sh, zs + 4, ux1 - 12, y + sh + 6, zw - 4)                    # a tray
    lq = Q["low"]                                                                             # N511: a deep oak sill over the radiator, 12 above it
    o.item("kopt.bed1.window.low", "A deep oak sill over the radiator", "master", src=src, data=("BED1_OPTS", "low"), axis="x", measure=False)
    o.box("oak", ux0, y + lq["y"] - lq["t"], zw - lq["d"], ux1, y + lq["y"], zw)
    for bx in (ux0 + 4, ux1 - 6):
        o.box("black", bx, y + lq["y"] - lq["t"] - 12, zw - 1.5, bx + 2, y + lq["y"] - lq["t"], zw)
        o.box("black", bx, y + lq["y"] - lq["t"] - 1.5, zw - lq["d"] + 4, bx + 2, y + lq["y"] - lq["t"], zw)
    for i, cx in enumerate((ux0 + 14, (ux0 + ux1) / 2, ux1 - 24)):                            # plants and a lamp along it
        o.box("cloth5" if i != 1 else "rattan", cx, y + lq["y"], zw - lq["d"] + 6, cx + 12, y + lq["y"] + (18 if i != 1 else 10), zw - 7)
    # over the bed: an oak shelf (the print off), or a run of wall cupboards
    s_ = Q["shelf"]; za, zb = s_["z"]
    o.item("kopt.bed1.over.shelf", "An oak shelf over the bed", "master", src=src, data=("BED1_OPTS", "shelf"), axis="z", measure=False)
    o.box("oak", 0, y + s_["y"] - s_["t"], za, s_["d"], y + s_["y"], zb)
    for bz in (za + 12, zb - 14):
        o.box("black", 0, y + s_["y"] - 14, bz, 1.5, y + s_["y"] - s_["t"], bz + 2)
        o.box("black", 0, y + s_["y"] - s_["t"] - 1.5, bz, s_["d"] - 4, y + s_["y"] - s_["t"], bz + 2)
    zz = za + 6
    for i, (m, t, h) in enumerate([("book0", 3, 22), ("book2", 2.5, 20), ("book5", 3.5, 23), ("book0", 2.5, 19), ("book2", 3, 21)] * 2):
        o.box(m, 2, y + s_["y"], zz, 16, y + s_["y"] + h, zz + t); zz += t + 0.2
        if i == 4:
            zz += 45
    o.box("storebox", 2, y + s_["y"], zb - 34, 18, y + s_["y"] + 16, zb - 6)
    c = Q["cab"]; (ya, yb), d = c["y"], c["d"]; z0, z1 = M_["bed"]["z"][0] + 4, M_["bed"]["z"][1] - 4
    o.item("kopt.bed1.over.cab", "Wall cupboards over the bed", "master", src=src, data=("BED1_OPTS", "cab"), axis="z", measure=False)
    o.box("wardrobe", 0, y + ya, z0, d - 1.8, y + yb, z1)
    dw = (z1 - z0) / c["n"]
    for i in range(c["n"]):
        a, b = z0 + i * dw + 0.15, z0 + (i + 1) * dw - 0.15
        o.box("wardrobe", d - 1.8, y + ya, a, d, y + yb, b)
        o.box("chrome", d, y + ya + 2.5, (a + b) / 2 - 8, d + 2.4, y + ya + 3.5, (a + b) / 2 + 8)   # a pull along the bottom


def kallax(o, kx, y, drawers, doors=0):
    """The Kallax, white, open to the room (music(); N450 its options): `drawers` 2-drawer inserts from the bottom, `doors` door inserts
    from the top, the rest DRÖNA boxes and records. As KALLAX is (ikea.com): the outer frame 3.8 thick, the shelves and the divider 1.6,
    cells about 33.5 square; the inserts set just in."""
    ka, kb_ = kx["x"]; kz0, kz1 = kx["z0"], kx["z0"] + kx["d"]; T, t_ = 3.8, 1.6
    o.box("wardrobe", ka, y, kz0, ka + T, y + kx["h"], kz1); o.box("wardrobe", kb_ - T, y, kz0, kb_, y + kx["h"], kz1)
    o.box("wardrobe", ka + T, y, kz0, kb_ - T, y + T, kz1); o.box("wardrobe", ka + T, y + kx["h"] - T, kz0, kb_ - T, y + kx["h"], kz1)
    o.box("wardrobe", (ka + kb_ - t_) / 2, y + T, kz0, (ka + kb_ + t_) / 2, y + kx["h"] - T, kz1)
    cell = (kx["h"] - 2 * T - (kx["rows"] - 1) * t_) / kx["rows"]
    for k in range(1, kx["rows"]):
        yy = y + T + k * (cell + t_) - t_
        o.box("wardrobe", ka + T, yy, kz0, kb_ - T, yy + t_, kz1)
    o.box("wardrobe_back", ka + T, y + T, kz0, kb_ - T, y + kx["h"] - T, kz0 + 0.6)
    cw = (kb_ - ka - 2 * T - t_) / 2
    n, cells = 0, kx["rows"] * kx["cols"]
    for k in range(kx["rows"]):                                    # the drawer inserts in the bottom rows, two drawers each
        for c in range(kx["cols"]):
            xa = ka + T + c * (cw + t_); ya = y + T + k * (cell + t_)
            if n < drawers:
                for dd in range(2):
                    yy = ya + dd * cell / 2
                    o.box("wardrobe", xa + 0.3, yy + 0.3, kz1 - 1.9, xa + cw - 0.3, yy + cell / 2 - 0.3, kz1 - 0.3)
                    o.box("chrome", xa + cw / 2 - 5, yy + cell / 4 - 0.6, kz1 - 0.3, xa + cw / 2 + 5, yy + cell / 4 + 0.6, kz1 + 0.9)
            elif n >= cells - doors:                               # N450: a door insert, its knob by the divider
                o.box("wardrobe", xa + 0.3, ya + 0.3, kz1 - 1.9, xa + cw - 0.3, ya + cell - 0.3, kz1 - 0.3)
                kx_ = xa + cw - 4 if c == 0 else xa + 3
                o.box("chrome", kx_, ya + cell / 2 - 1, kz1 - 0.3, kx_ + 1.2, ya + cell / 2 + 1, kz1 + 1.5)
            elif (k + c) % 2:                                      # a DRÖNA box (33 × 38 × 33), its hand hole
                o.box("cloth%d" % (0 if c else 6), xa + 0.4, ya, kz0 + 1.5, xa + cw - 0.4, ya + cell - 0.6, kz1 - 1.2)
                o.box("black", xa + cw / 2 - 5, ya + cell - 9, kz1 - 1.2, xa + cw / 2 + 5, ya + cell - 6, kz1 - 1.0)
            else:                                                  # records on end, their spines to the room
                xx = xa + 0.6
                for j, th in enumerate((2.4, 1.2, 3.0, 1.6, 2.2, 1.0, 2.8, 1.8, 2.0, 1.4)):
                    o.box("book%d" % (j % 6), xx, ya, kz1 - 32.5, xx + th, ya + 31.5, kz1 - 1.5)
                    xx += th + 0.1
            n += 1


def music_amp(o, a, y):
    """The amp, a 1 × 12 combo, its face to the room (+x), a pedalboard in front of it (music(); N450 moved by a layout)."""
    ax0, ax1 = a["x"]; az0, az1 = a["z"]
    o.box("black", ax0, y, az0, ax1, y + a["h"], az1)
    o.box("grille", ax1, y + 4, az0 + 3, ax1 + 0.4, y + a["h"] - 12, az1 - 3)
    o.box("amp_grille", ax1 + 0.1, y + 5, az0 + 4, ax1 + 0.5, y + a["h"] - 13, az1 - 4)
    o.box("steel", ax0 + 4, y + a["h"], az0 + 6, ax1 - 4, y + a["h"] + 0.6, az1 - 6)     # the control panel, the handle
    o.box("black", (ax0 + ax1) / 2 - 2, y + a["h"] + 0.6, (az0 + az1) / 2 - 9, (ax0 + ax1) / 2 + 2, y + a["h"] + 3, (az0 + az1) / 2 + 9)
    o.box("black", ax1 + 4, y, (az0 + az1) / 2 - 20, ax1 + 18, y + 4, (az0 + az1) / 2 + 20)  # a pedalboard in front of it


def music_guitars(o, G, y, hung=None):
    """Two guitars, face to the room (+x): an electric and an acoustic (E: standard sizes), on a double stand, or (N450) `hung` that high
    off the floor on wall hooks, each by its head."""
    if hung is None:
        gx_ = G[0][0]
        o.box("black", gx_ - 14, y + 0.5, G[0][1] - 22, gx_ + 14, y + 3, G[1][1] + 22)   # the double stand's foot
    def outline(gz, y0, r1, r2, c2, n=18):                         # a guitar's body, its two bouts as circles, the waist between
        def w(h): return max(r1 * math.sqrt(max(0.0, 1 - ((h - r1) / r1) ** 2)), r2 * math.sqrt(max(0.0, 1 - ((h - c2) / r2) ** 2)))
        L = c2 + r2; hs = [L * i / n for i in range(n + 1)]
        return [(gz + w(h), y0 + h) for h in hs] + [(gz - w(h), y0 + h) for h in reversed(hs)]
    b0 = y + (8 if hung is None else hung)                         # the body's bottom
    for k, (gx, gz) in enumerate(G):
        body = "guitar_red" if k == 0 else "pine"
        r1, r2, c2, t = (16.0, 12.0, 32.0, 2.4) if k == 0 else (19.0, 14.5, 40.0, 5.0)   # the electric's solid body, the acoustic's deep one
        top = b0 + c2 + r2
        o.prism(body, "x", gx - t, gx + t, outline(gz, b0, r1, r2, c2))
        o.box("pine_dark", gx - 1.5, top - 2, gz - 2.3, gx + 2, b0 + 96, gz + 2.3)    # the neck
        o.box("black", gx - 1.6, b0 + 96, gz - 3.4, gx + 2.2, b0 + 110, gz + 3.4)      # the head
        if k == 0:                                                 # the pickguard
            o.prism("black", "x", gx + t, gx + t + 0.3, outline(gz + 4, b0 + 7, 6.0, 4.0, 14.0, 12))
        else:                                                      # the sound hole and its ring
            hole = [(gz + 5 * math.cos(i * math.pi / 10), b0 + 33 + 5 * math.sin(i * math.pi / 10)) for i in range(20)]
            o.prism("black", "x", gx + t, gx + t + 0.3, hole)
        if hung is None:
            o.box("black", gx - 6, y + 4, gz - 1, gx - 2, y + 60, gz + 1)             # the stand's upright
        else:                                                      # the hook: a wall plate, an arm out to the neck, two prongs
            o.box("black", 0, b0 + 92, gz - 3, 1.2, b0 + 100, gz + 3)
            o.box("black", 1.2, b0 + 94, gz - 1, gx - 2.5, b0 + 96, gz + 1)
            for sz in (-3.2, 2.2):
                o.box("black", gx - 2.5, b0 + 94, gz + sz, gx + 3, b0 + 97, gz + sz + 1)


def leather_bed(o, x0, x1, z0, z1, y, head, part):
    """N450: her black faux-leather ottoman double (survey_data.BED2_OPTS bed): a tall padded headboard stitched in three bands, the base on
    low feet, hollow, four boxes and a folded spare duvet inside; the lid (its upholstered rim, the mattress and the bedding) lifts from
    the foot on its struts, a part `part` (the viewer's Lift the bed). The bedding as the master's: a lofty duvet turned down at the
    pillows, draped down the sides and over the foot, a throw across it, two plump pillows. `head`: "x0" (the side wall) or "z1" (the front)."""
    B = D.BED2_OPTS["bed"]
    if head == "x0":
        def mk(t):
            return lambda m, u0, y0_, v0, u1, y1_, v1: t.box(m, x0 + min(u0, u1), y + y0_, z0 + min(v0, v1), x0 + max(u0, u1), y + y1_, z0 + max(v0, v1))
        L, W = x1 - x0, z1 - z0
    else:
        def mk(t):
            return lambda m, u0, y0_, v0, u1, y1_, v1: t.box(m, x0 + min(v0, v1), y + y0_, z1 - max(u0, u1), x0 + max(v0, v1), y + y1_, z1 - min(u0, u1))
        L, W = z1 - z0, x1 - x0
    bx = mk(o)
    h, hh, bh, mt, T = B["head"], B["head_h"], B["base_h"], B["mat"], 2.0
    bx("leather", 0, 0, 0, h - 2, hh, W)                                          # the headboard
    bx("leather", h - 2, bh + 4, 3, h, hh - 3, W - 3)                             # its padded face
    for k in (1, 2):
        yy = bh + 4 + (hh - 3 - bh - 4) * k / 3
        bx("gap", h, yy - 0.3, 4, h + 0.3, yy + 0.3, W - 4)                       # the stitched bands
    for u, v in ((h + 3, 3), (h + 3, W - 7), (L - 7, 3), (L - 7, W - 7)):
        bx("black", u, 0, v, u + 4, 3, v + 4)                                     # its feet
    yl = bh - 6                                                                   # where the lid sits on the base
    bx("leather", h, 3, 0, L, 5, W)                                               # the ottoman: its floor, its four sides
    bx("leather", h, 5, 0, L, yl, T); bx("leather", h, 5, W - T, L, yl, W)
    bx("leather", L - T, 5, T, L, yl, W - T); bx("leather", h, 5, T, h + T, yl, W - T)
    bw = (W - 2 * T - 12) / 2; bl = (L - h - 2 * T - 18) / 3
    for i in range(2):                                                            # inside: four boxes, the spare duvet folded at the foot
        for j in range(2):
            u = h + T + 4 + i * (bl + 4); v = T + 4 + j * (bw + 4)
            bx("storebox", u, 5, v, u + bl, 5 + min(20, yl - 7), v + bw)
    bx("cloth6", h + T + 12 + 2 * (bl + 4), 5, T + 4, L - T - 3, 19, W - T - 4)
    pv_u, pv_y = h, yl
    if head == "x0":
        lid_t = o.part(part, (x0 + pv_u, y + pv_y, (z0 + z1) / 2), "z", B["lift"])
    else:
        lid_t = o.part(part, ((x0 + x1) / 2, y + pv_y, z1 - pv_u), "x", B["lift"])
    lb = mk(lid_t)
    lb("leather", h, yl, 0, L, bh, W)                                             # the lid: its upholstered rim and board
    lb("gap", h + 0.5, yl, -0.3, L + 0.3, yl + 0.5, W + 0.3)                      # the lid's line, round the base
    lb("mattress", h + 2, bh, 3, L - 3, bh + mt, W - 3)
    for yy in (bh + 0.6, bh + mt - 0.6):                                          # its piping
        lb("gap", h + 1.6, yy - 0.6, 2.6, L - 2.6, yy + 0.6, 3.4); lb("gap", h + 1.6, yy - 0.6, W - 3.4, L - 2.6, yy + 0.6, W - 2.6)
    top = bh + mt
    lb("duvet", h + 42, top - 1, 0.5, L + 0.5, top + 9, W - 0.5)                  # the duvet, lofty
    lb("duvet", h + 40, top + 3, 1, h + 58, top + 13, W - 1)                      # turned down at the pillows
    for va, vb in ((0.5, 2.5), (W - 2.5, W - 0.5)):
        lb("duvet", h + 44, bh - 6, va, L - 1, top + 3, vb)                       # draped down the sides
    lb("duvet", L - 2.5, bh - 6, 3, L - 0.5, top + 3, W - 3)                      # and over the foot
    lb("cloth3", L - 46, top + 8, -0.5, L - 2, top + 10, W + 0.5)                 # a throw across the foot
    for va, vb in ((-0.5, 0.5), (W - 0.5, W + 0.5)):
        lb("cloth3", L - 46, bh - 4, va, L - 2, top + 8, vb)
    for v in (5, W / 2 + 1.5):
        lb("pillow", h + 3, top, v, h + 40, top + 15, v + (W / 2 - 6.5))          # two plump pillows


def bed2_options(o):
    """N450 (the client, 17 Dec 2026: her black leather double storage bed back in bedroom 2 as an option, other layouts, more storage):
    bedroom 2's designs (survey_data.BED2_OPTS), each its own piece `kopt.bed2.<group>.<choice>`, hidden by the page till picked
    (22_kitopts.js), so the bake never sees them. The music room as it is stays the plan."""
    Q, Mu, y, src = D.BED2_OPTS, D.MUSIC, FLOOR_Y["first"], D.BED2_OPTS["src"]
    B = Q["bed"]
    # by the door: head on the side wall, along the front wall; the amp beside the Kallax, the guitars on hooks over it
    d_ = Q["door"]; x0, z1 = d_["x0"], d_["z1"]
    o.item("kopt.bed2.door.bed", "Your black leather bed (by the door)", "bed2", src=src, data=("BED2_OPTS", "bed"), axis="x", measure=False)
    leather_bed(o, x0, x0 + B["l"], z1 - B["w"], z1, y, "x0", "bed2_lift_door")
    o.item("kopt.bed2.door.amp", "The amp, by the Kallax", "bed2", src=src, data=("BED2_OPTS", "door"), axis="z", measure=False)
    music_amp(o, dict(Mu["amp"], x=d_["amp"]["x"], z=d_["amp"]["z"]), y)
    o.item("kopt.bed2.door.guitars", "The guitars on wall hooks", "bed2", src=src + " (wall hooks, about £20 the pair: E)", measure=False)
    music_guitars(o, [(9.0, d_["hooks"]["z"][0]), (9.0, d_["hooks"]["z"][1])], y, hung=d_["hooks"]["y"])
    # along the side: head on the front wall, 51 off the side wall; the guitars' stand beside it (the amp stays in its corner)
    w_ = Q["wall"]; x0, z1 = w_["x0"], w_["z1"]
    o.item("kopt.bed2.wall.bed", "Your black leather bed (head to the front wall)", "bed2", src=src, data=("BED2_OPTS", "bed"), axis="z", measure=False)
    leather_bed(o, x0, x0 + B["w"], z1 - B["l"], z1, y, "z1", "bed2_lift_wall")
    o.item("kopt.bed2.wall.guitars", "The guitars beside the bed", "bed2", src=src, measure=False)
    music_guitars(o, w_["guitars"], y)
    # the Kallax: eight drawer inserts, or the four as now and door inserts on the top two rows
    o.item("kopt.bed2.kallax.drawers", "The Kallax, all drawers", "bed2", src=src, data=("MUSIC", "kallax"), axis="x", measure=False)
    kallax(o, Mu["kallax"], y, 8)
    o.item("kopt.bed2.kallax.doors", "The Kallax, doors on top", "bed2", src=src, data=("MUSIC", "kallax"), axis="x", measure=False)
    kallax(o, Mu["kallax"], y, Mu["kallax"]["drawers"], doors=4)
    # over the door (on the landing wall): an oak shelf with three boxes, or a white cupboard to the ceiling
    xw = next(r["x1"] for r in rooms("first") if r["id"] == "bed2")
    s_ = Q["shelf"]; za, zb = s_["z"]
    o.item("kopt.bed2.over.shelf", "An oak shelf over the door", "bed2", src=src, data=("BED2_OPTS", "shelf"), axis="z", measure=False)
    o.box("oak", xw - s_["d"], y + s_["y"], za, xw, y + s_["y"] + s_["t"], zb)
    bw = (zb - za - 8) / 3
    for i in range(3):
        o.box("storebox", xw - s_["d"] + 2, y + s_["y"] + s_["t"], za + 2 + i * (bw + 2), xw - 2, y + s_["y"] + s_["t"] + 18, za + 2 + i * (bw + 2) + bw)
    c_ = Q["cup"]; (ya, yb), za, zb = c_["y"], *c_["z"]
    o.item("kopt.bed2.over.cup", "A cupboard over the door", "bed2", src=src, data=("BED2_OPTS", "cup"), axis="z", measure=False)
    o.box("wardrobe", xw - c_["d"] + 1.8, y + ya, za, xw, y + yb, zb)
    zm = (za + zb) / 2
    for a, b in ((za, zm - 0.15), (zm + 0.15, zb)):
        o.box("wardrobe", xw - c_["d"], y + ya + 0.2, a + 0.15, xw - c_["d"] + 1.8, y + yb - 0.2, b - 0.15)
        kz = b - 5 if a == za else a + 4
        o.box("chrome", xw - c_["d"] - 2.4, y + ya + 2, kz, xw - c_["d"], y + ya + 3, kz + 1)   # a pull along the bottom



def bed2_made(o):
    """N742, N743 (made to fit, house/places.py bed2_winseat, bed2_eaves): a window seat with record bays in place of the music desk, and
    two doors into the closed-off eaves; each its own piece `kopt.bed2.<name>`, hidden by the page till picked (22_kitopts.js)."""
    y = FLOOR_Y["first"]; src = "made to fit (fit.SOURCES madefit), E"
    x0, x1, z0, z1, T, top = 112.0, 262.0, -307.5, -269.5, 1.8, 45.0 - 6
    o.item("kopt.bed2.seat", "Window seat with record bays", "bed2", src=src, measure=False, axis="x")
    o.box("oak", x0, y + top - 2.5, z0, x1, y + top, z1); o.box("oak", x0, y, z0, x1, y + 3, z1)
    bw = (x1 - x0 - T * 5) / 4
    for i in range(5):
        u = x0 + i * (bw + T); o.box("oak", u, y + 3, z0, u + T, y + top - 2.5, z1)
    for i in range(4):
        u = x0 + T + i * (bw + T); o.box("birch", u, y + 3, z0, u + bw, y + top - 2.5, z0 + 0.8)
        for k in range(8):
            o.box(("cloth%d" % ((i + k) % 7)) if (i + k) % 7 < 6 else "cloth0", u + 0.5 + k * (bw - 1) / 8, y + 3, z0 + 3, u + 0.5 + (k + 0.8) * (bw - 1) / 8, y + 33, z1 - 3)
    o.box("cloth3", x0 + 1, y + top, z0 + 1, x1 - 1, y + 45, z1 - 1)
    ex0, ex1, ey0, ey1, ez0, ez1, f = 0.0, 98.0, 303.0, 410.0, -166.0, -158.0, 4.0
    o.item("kopt.bed2.eaves", "Eaves cupboard doors", "bed2", src=src, measure=False, axis="x")
    o.box("oak", ex0, ey0, ez0, ex1, ey0 + f, ez1); o.box("oak", ex0, ey1 - f, ez0, ex1, ey1, ez1)
    o.box("oak", ex0, ey0, ez0, ex0 + f, ey1, ez1); o.box("oak", ex1 - f, ey0, ez0, ex1, ey1, ez1)
    o.box("oak", ex0 + 48.2, ey0, ez0, ex0 + 49.8, ey1, ez1)
    for a, b in ((f + 0.3, 47.9), (50.1, 98 - f - 0.3)):
        o.box("door_white", ex0 + a, ey0 + f + 0.3, ez1 - 3, ex0 + b, ey1 - f - 0.3, ez1 - 0.4)
    for u in (44.0, 52.4):
        o.box("brass", ex0 + u, ey0 + 51, ez1 - 0.4, ex0 + u + 1.6, ey0 + 54, ez1)

class _UnderSlope:
    """N920 (the client, 29 Dec 2026, her picture of the larder: "make the larder designs by default make more use of the under the stair
    space like this way"): a stair-wall design drawn `dx` back into the open space under the flight, each piece under the soffit (its
    top at `sof(z)`, absolute): a shelf there starts where the slope clears it, a taller piece steps down to the slope at its low end,
    and one with no room is left out."""
    def __init__(self, o, dx, x_under, sof):
        self.o, self.dx, self.xu, self.sof = o, dx, x_under, sof

    def __getattr__(self, k):
        return getattr(self.o, k)

    def _clip(self, x0, y0, z0, x1, y1, z1):
        x0, x1 = sorted((x0 + self.dx, x1 + self.dx)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        if x1 <= self.xu:
            return x0, y0, z0, x1, y1, z1
        if self.sof(z0) - 1 >= y1:
            return x0, y0, z0, x1, y1, z1
        if y1 - y0 <= 6:                                                       # a shelf: on from where the slope clears it
            zc = z0 + (y1 + 1 - self.sof(z0)) / max(1e-6, self.sof(z1) - self.sof(z0)) * (z1 - z0) if self.sof(z1) > self.sof(z0) else z1
            return (x0, y0, zc, x1, y1, z1) if z1 - zc > 8 else None
        y1 = self.sof(z0) - 1                                                  # a taller piece: stepped down to the slope
        return (x0, y0, z0, x1, y1, z1) if y1 - y0 > 2 else None

    def box(self, m, x0, y0, z0, x1, y1, z1):
        b = self._clip(x0, y0, z0, x1, y1, z1)
        return self.o.box(m, *b) if b else None

    def lathe(self, m, cx, y0, cz, prof, sx=1.0, sz=1.0):
        if cx + self.dx > self.xu and y0 + max(p[1] for p in prof) > self.sof(cz) - 1:
            return None
        return self.o.lathe(m, cx + self.dx, y0, cz, prof, sx, sz)

    def tube(self, m, axis, a, b, cu, cv, r, n=10):
        if axis == "x":
            if b + self.dx > self.xu and cu + r > self.sof(cv) - 1:
                return None
            return self.o.tube(m, axis, a + self.dx, b + self.dx, cu, cv, r, n)
        return self.o.tube(m, axis, a, b, cu + self.dx if axis == "y" else cu, cv, r, n)


class _XZ:
    """N900: a wall's pieces drawn as on a wall along z, put on a wall along x: each box's x and z swapped."""
    def __init__(self, o):
        self.o = o

    def box(self, m, x0, y0, z0, x1, y1, z1, *a, **k):
        return self.o.box(m, min(z0, z1), y0, min(x0, x1), max(z0, z1), y1, max(x0, x1), *a, **k)


def _shelf_x(o, xw, sgn, y, za, zb, d, t, brackets=True):
    """An oak shelf on a wall along z at x = xw, out into the room by `sgn` (1: towards +x), black brackets under it."""
    o.box("oak", xw, y - t, za, xw + sgn * d, y, zb)
    if brackets:
        for bz in (za + 10, zb - 12):
            o.box("black", xw, y - t - 14, bz, xw + sgn * 1.5, y - t, bz + 2)
            o.box("black", xw, y - t - 1.5, bz, xw + sgn * (d - 4), y - t, bz + 2)


def _cupboards_x(o, xw, sgn, ya, yb, za, zb, d, n):
    """White wall cupboards on a wall along z at x = xw, `n` doors, a pull along each door's bottom."""
    o.box("wardrobe", xw, ya, za, xw + sgn * (d - 1.8), yb, zb)
    xf = xw + sgn * (d - 1.8); dw = (zb - za) / n
    for i in range(n):
        a, b = za + i * dw + 0.15, za + (i + 1) * dw - 0.15
        o.box("wardrobe", xf, ya + 0.2, a, xf + sgn * 1.8, yb - 0.2, b)
        o.box("chrome", xf + sgn * 1.8, ya + 2.5, (a + b) / 2 - 6, xf + sgn * 4.2, ya + 3.5, (a + b) / 2 + 6)


def _boxes_on_x(o, xw, sgn, y, za, zb, d, mats=("storebox", "rattan", "storebox")):
    """Boxes and baskets along a shelf top (at y) on a wall along z."""
    n = len(mats); bw = (zb - za - 4 * (n + 1)) / n
    for i, m in enumerate(mats):
        z0 = za + 4 + i * (bw + 4)
        o.box(m, xw + sgn * 2, y, z0, xw + sgn * (d - 2), y + (16 if m == "rattan" else 20), z0 + bw)


def _books_on_x(o, xw, sgn, y, z0, n, d=16):
    """A row of books standing on a shelf top (at y), from z0."""
    z = z0
    for i, (m, t, h) in enumerate([("book0", 3, 22), ("book2", 2.5, 20), ("book5", 3.5, 23), ("book0", 2.5, 19), ("book2", 3, 21)] * 4):
        if i >= n:
            break
        o.box(m, xw + sgn * 2, y, z, xw + sgn * d, y + h, z + t); z += t + 0.2
    return z


def wall_store_first(o):
    """N464 (the client, 17 Dec 2026: "more wall storage ideas in bedroom 2, bedroom 1 ... keep original plans for now but make it an
    option"): wall storage for bedroom 2 and bedroom 1 (survey_data.WALL_OPTS), each its own piece `kopt.bed2.side.*`, `kopt.bed2.rad.*`,
    `kopt.bed1.facing.*`, `kopt.bed1.door.*`, hidden by the page till picked (22_kitopts.js). Nothing is the plan."""
    W, y, src = D.WALL_OPTS, FLOOR_Y["first"], D.WALL_OPTS["src"]
    B = W["bed2"]
    # bedroom 2, the side wall (x 0) past the slope: a long high oak shelf, or three white wall cupboards
    s_ = B["shelf"]; za, zb = s_["z"]
    o.item("kopt.bed2.side.shelf", "A high oak shelf on the side wall", "bed2", src=src, axis="z", measure=False)
    _shelf_x(o, 0.0, 1, y + s_["y"], za, zb, s_["d"], s_["t"])
    for bz in (za + 70, zb - 70):
        o.box("black", 0, y + s_["y"] - s_["t"] - 14, bz, 1.5, y + s_["y"] - s_["t"], bz + 2)
        o.box("black", 0, y + s_["y"] - s_["t"] - 1.5, bz, s_["d"] - 4, y + s_["y"] - s_["t"], bz + 2)
    z = _books_on_x(o, 0.0, 1, y + s_["y"], za + 6, 12)
    _boxes_on_x(o, 0.0, 1, y + s_["y"], z + 10, zb - 4, s_["d"])
    c_ = B["cup"]; za, zb = c_["z"]
    o.item("kopt.bed2.side.cup", "White wall cupboards on the side wall", "bed2", src=src, axis="z", measure=False)
    _cupboards_x(o, 0.0, 1, y + c_["y"][0], y + c_["y"][1], za, zb, c_["d"], c_["n"])
    # bedroom 2, over the radiator on the front wall (z = the room's z1, N900: where she put it): a SKÅDIS pegboard, or two oak ledges.
    # Drawn as on a wall along z (x the way out, z along it) and turned onto the front wall: each box's x and z swapped
    xw = next(r["z1"] for r in rooms("first") if r["id"] == "bed2")
    w_ = _XZ(o)
    p_ = B["peg"]; za, zb = p_["x"]; ya, yb = y + p_["y"][0], y + p_["y"][1]
    o.item("kopt.bed2.rad.peg", "A pegboard over the radiator", "bed2", src=src, axis="x", measure=False)
    w_.box("wardrobe", xw - 2.5, ya, za, xw, yb, zb)
    for i in range(4):
        hz = za + 10 + i * 18
        w_.box("black", xw - 8, ya + 30, hz, xw - 2.5, ya + 31, hz + 1)                     # hooks: cables, a lead, the pedals' bag
        w_.box("black", xw - 8, ya + 31, hz, xw - 7, ya + 34, hz + 1)
    w_.box("wardrobe", xw - 14, ya + 44, za + 8, xw - 2.5, ya + 45.5, za + 40)                 # a little shelf
    w_.box("storebox", xw - 12, ya + 45.5, za + 10, xw - 3.5, ya + 53, za + 24)
    w_.box("wardrobe", xw - 12, ya + 6, zb - 30, xw - 2.5, ya + 20, zb - 8)                    # a container for picks and cables
    w_.box("black", xw - 6, ya + 12, za + 6, xw - 2.5, ya + 26, za + 8)                       # a coiled cable on a hook
    l_ = B["ledge"]; za, zb = l_["x"]
    o.item("kopt.bed2.rad.ledge", "Two oak shelves over the radiator", "bed2", src=src, axis="x", measure=False)
    for k, yy in enumerate(l_["ys"]):
        _shelf_x(w_, xw, -1, y + yy, za, zb, l_["d"], l_["t"])
        if k == 0:
            _boxes_on_x(w_, xw, -1, y + yy, za, zb, l_["d"], ("storebox", "storebox"))
        else:
            _books_on_x(w_, xw, -1, y + yy, za + 6, 9)
    # bedroom 1, the wall facing the bed's foot (x 251): two oak shelves, or a Shaker peg rail with a shelf on it
    M = W["master"]; xw = M["x"]; my = y
    s_ = M["shelf"]; za, zb = s_["z"]
    o.item("kopt.bed1.facing.shelf", "Two oak shelves facing the bed", "master", src=src, axis="z", measure=False)
    for k, yy in enumerate(s_["ys"]):
        _shelf_x(o, xw, -1, my + yy, za, zb, s_["d"], s_["t"])
        if k == 0:
            z = _books_on_x(o, xw, -1, my + yy, za + 8, 14)
            _boxes_on_x(o, xw, -1, my + yy, z + 30, zb - 4, s_["d"], ("rattan", "storebox"))
        else:
            _boxes_on_x(o, xw, -1, my + yy, za + 4, za + 90, s_["d"], ("storebox", "storebox"))
            _books_on_x(o, xw, -1, my + yy, zb - 40, 8)
    p_ = M["peg"]; za, zb = p_["z"]; py = my + p_["y"]
    o.item("kopt.bed1.facing.peg", "A peg rail with a shelf, facing the bed", "master", src=src, axis="z", measure=False)
    o.box("oak", xw - 2, py - 5, za, xw, py + 5, zb)                                          # the rail
    o.box("oak", xw - p_["shelf"], py + 9, za, xw, py + 11, zb)                               # the shelf on it
    for bz in (za + 4, zb - 6):
        o.box("oak", xw - p_["shelf"] + 2, py + 5, bz, xw - 2, py + 9, bz + 2)
    gap = (zb - za) / (p_["n"] + 1)
    for i in range(p_["n"]):
        pz = za + (i + 1) * gap
        o.box("oak", xw - 9, py - 1, pz - 1, xw - 2, py + 1, pz + 1)
    for i, m in ((1, "cloth3"), (4, "cloth1"), (7, "rattan")):                                 # a robe, a bag, a basket on the pegs
        pz = za + (i + 1) * gap
        o.box(m, xw - 9, py - (70 if m == "cloth3" else 34 if m == "cloth1" else 24), pz - 12, xw - 3, py - 2, pz + 12)
    _boxes_on_x(o, xw, -1, py + 11, za + 20, za + 80, p_["shelf"], ("storebox", "storebox"))
    # bedroom 1, over its door (x 270): an oak shelf with three boxes, or a white cupboard
    xw = M["door_x"]                                                                          # the landing wall the door is in
    v_ = M["over"]; za, zb = v_["z"]
    o.item("kopt.bed1.door.shelf", "An oak shelf over the door", "master", src=src, axis="z", measure=False)
    _shelf_x(o, xw, -1, my + v_["y"] + v_["t"], za, zb, v_["d"], v_["t"], brackets=False)
    _boxes_on_x(o, xw, -1, my + v_["y"] + v_["t"], za, zb, v_["d"])
    c_ = M["cup"]; za, zb = c_["z"]
    o.item("kopt.bed1.door.cup", "A cupboard over the door", "master", src=src, axis="z", measure=False)
    _cupboards_x(o, xw, -1, my + c_["y"][0], my + c_["y"][1], za, zb, c_["d"], 2)


def wall_store_hall(o):
    """N464: the entrance hall's wall storage (survey_data.WALL_OPTS hall), pieces `kopt.hall.*`, hidden till picked. Nothing is the plan."""
    H, y, src = D.WALL_OPTS["hall"], FLOOR_Y["ground"], D.WALL_OPTS["src"]
    hr = next(r for r in rooms("ground") if r["id"] == "hall")
    xe, xw_ = hr["x1"], hr["x0"]
    # over the bench (the east wall): an oak shelf with hooks under it, or a white wall cabinet with hooks under it
    k_ = H["hooks"]; za, zb = k_["z"]
    o.item("kopt.hall.bench.hooks", "A shelf and coat hooks over the bench", "hall", src=src, axis="z", measure=False)
    _shelf_x(o, xe, -1, y + k_["y"], za, zb, k_["d"], k_["t"])
    _boxes_on_x(o, xe, -1, y + k_["y"], za, zb, k_["d"], ("rattan", "rattan"))
    o.box("oak", xe - 2, y + k_["hook_y"] - 4, za + 2, xe, y + k_["hook_y"] + 4, zb - 2)        # the hooks' board
    gap = (zb - za) / (k_["n"] + 1)
    for i in range(k_["n"]):
        hz = za + (i + 1) * gap
        o.box("black", xe - 7, y + k_["hook_y"] - 1, hz - 0.8, xe - 2, y + k_["hook_y"] + 0.6, hz + 0.8)
        o.box("black", xe - 7, y + k_["hook_y"] + 0.6, hz - 0.8, xe - 5.8, y + k_["hook_y"] + 3.5, hz + 0.8)
        if i in (1, 3):                                                                       # two coats hanging
            o.box("cloth1" if i == 1 else "cloth5", xe - 16, y + k_["hook_y"] - 82, hz - 22, xe - 3, y + k_["hook_y"] - 1, hz + 22)
    c_ = H["cab"]; za, zb = c_["z"]
    o.item("kopt.hall.bench.cab", "A wall cabinet over the bench, hooks under", "hall", src=src, axis="z", measure=False)
    _cupboards_x(o, xe, -1, y + c_["y"][0], y + c_["y"][1], za, zb, c_["d"], 2)
    for i in range(4):
        hz = za + 8 + i * (zb - za - 16) / 3
        o.box("black", xe - 20, y + c_["y"][0] - 6, hz - 0.8, xe - 18.5, y + c_["y"][0], hz + 0.8)   # hooks under it, for keys and bags
    # over the living room door (the hall side of its wall): an oak shelf with baskets, or a white cupboard
    zw = hr["z0"]; v_ = H["over"]; xa, xb = v_["x"]
    o.item("kopt.hall.door.shelf", "An oak shelf over the living room door", "hall", src=src, axis="x", measure=False)
    o.box("oak", xa, y + v_["y"], zw, xb, y + v_["y"] + v_["t"], zw + v_["d"])
    bw = (xb - xa - 12) / 3
    for i, m in enumerate(("rattan", "storebox", "rattan")):
        o.box(m, xa + 3 + i * (bw + 3), y + v_["y"] + v_["t"], zw + 2, xa + 3 + i * (bw + 3) + bw, y + v_["y"] + v_["t"] + 16, zw + v_["d"] - 2)
    c_ = H["cup"]; xa, xb = c_["x"]; ya, yb = y + c_["y"][0], y + c_["y"][1]
    o.item("kopt.hall.door.cup", "A cupboard over the living room door", "hall", src=src, axis="x", measure=False)
    o.box("wardrobe", xa, ya, zw, xb, yb, zw + c_["d"] - 1.8)
    xm = (xa + xb) / 2
    for a, b in ((xa, xm - 0.15), (xm + 0.15, xb)):
        o.box("wardrobe", a + 0.15, ya + 0.2, zw + c_["d"] - 1.8, b - 0.15, yb - 0.2, zw + c_["d"])
        o.box("chrome", (a + b) / 2 - 6, ya + 2.5, zw + c_["d"], (a + b) / 2 + 6, ya + 3.5, zw + c_["d"] + 2.4)
    # the corridor's wall (the west wall, past the living room door's swing): two picture ledges, or a slim white cabinet
    l_ = H["ledges"]; za, zb = l_["z"]
    o.item("kopt.hall.wall.ledges", "Two picture ledges in the corridor", "hall", src=src, axis="z", measure=False)
    for k, yy in enumerate(l_["ys"]):
        o.box("oak", xw_, y + yy - 2, za, xw_ + l_["d"], y + yy, zb)
        o.box("oak", xw_ + l_["d"] - 1.2, y + yy, za, xw_ + l_["d"], y + yy + 3, zb)            # its lip
        for j, (zz, w_, h_) in enumerate(((za + 12, 30, 40), (za + 55, 24, 30), (za + 95, 40, 30)) if k else ((za + 20, 36, 28), (za + 70, 22, 30), (za + 108, 26, 20))):
            o.box("black", xw_ + 2, y + yy, zz, xw_ + 4, y + yy + h_, zz + w_)                     # a frame leaning
            o.box("book5" if j % 2 else "book2", xw_ + 4, y + yy + 3, zz + 3, xw_ + 4.3, y + yy + h_ - 3, zz + w_ - 3)
    s_ = H["slim"]; za, zb = s_["z"]
    o.item("kopt.hall.wall.slim", "A slim cabinet in the corridor", "hall", src=src, axis="z", measure=False)
    _cupboards_x(o, xw_, 1, y + s_["y"][0], y + s_["y"][1], za, zb, s_["d"], s_["n"])


def music(o):
    """v66: bedroom 2 as the best music room for the space (the client: "remove everything ... 2 guitars, amp, large keyboard with more to
    come, you can choose other items"); v68 (survey_data.MUSIC): the custom L desk under the window and along the landing wall, the 88-key
    on a pull-out tray under it, the chair-bed against the front wall, the Kallax with its drawers across the alcove, the guitars and the
    amp in the front corner, acoustic panels, a rug."""
    Mu, y = D.MUSIC, FLOOR_Y["first"]
    o.item("music.rug", "The rug", "bed2", kind="decor", src="E", data=("MUSIC", "rug"), axis="x")
    r = Mu["rug"]
    o.box("rug", r["x"][0], y, r["z"][0], r["x"][1], y + 1, r["z"][1])
    bw = r.get("border", 0)                                            # its cream border, inset a little (the records' cream)
    if bw:
        x0_, x1_, z0_, z1_ = r["x"][0] + 4, r["x"][1] - 4, r["z"][0] + 4, r["z"][1] - 4
        for (a, b_, c_, d_) in ((x0_, x1_, z0_, z0_ + bw), (x0_, x1_, z1_ - bw, z1_), (x0_, x0_ + bw, z0_ + bw, z1_ - bw), (x1_ - bw, x1_, z0_ + bw, z1_ - bw)):
            o.box("book2", a, y + 1, c_, b_, y + 1.4, d_)
    o.item("music.chairbed", "The LYCKSELE chair-bed", "bed2", src="IKEA LYCKSELE (E placed)", data=("MUSIC", "chairbed"), axis="x")
    cb = Mu["chairbed"]; x0, x1 = cb["x"]; z1 = cb["z1"]; z0 = z1 - cb["d"]; h = cb["h"]
    # LYCKSELE as it is (ikea.com, 80 × 100 × 87): a black steel tube frame, each side a front leg, a back leg, the
    # seat rail and the back's stay leaning to the wall, rails across; the folded mattress as a rounded seat and a leaning back, a cushion
    for xs in (x0, x1 - 2.5):
        o.box("black", xs, y, z0 + 6, xs + 2.5, y + 21, z0 + 8.5)                       # the front leg
        o.box("black", xs, y, z1 - 24, xs + 2.5, y + 21, z1 - 21.5)                     # the back leg
        o.box("black", xs, y + 18.5, z0 + 8.5, xs + 2.5, y + 21, z1 - 24)               # the seat rail
        o.prism("black", "x", xs, xs + 2.5, [(z1 - 24, y + 21), (z1 - 21.5, y + 21), (z1 - 5.5, y + h - 6), (z1 - 8, y + h - 6)])   # the back's stay
    for za in (z0 + 6, z1 - 24):
        o.box("black", x0 + 2.5, y + 18.5, za, x1 - 2.5, y + 21, za + 2.5)               # the rails across
    q = [i * math.pi / 8 for i in range(5)]
    o.prism("cloth5", "x", x0 + 2.5, x1 - 2.5, [(z0 + 8 - 6 * math.sin(a_), y + 27 - 6 * math.cos(a_)) for a_ in q]
            + [(z0 + 8 - 6 * math.cos(a_), y + 36 + 6 * math.sin(a_)) for a_ in q]
            + [(z1 - 25, y + 42), (z1 - 22, y + 39), (z1 - 22, y + 21)])               # the seat, its front rolled
    o.prism("cloth5", "x", x0 + 2.5, x1 - 2.5, [(z1 - 23, y + 41), (z1 - 7.5, y + 41), (z1 - 1.5, y + h - 6), (z1 - 2, y + h - 2),
                                                  (z1 - 4.5, y + h), (z1 - 8.5, y + h - 0.5), (z1 - 10.5, y + h - 3)])   # the back, leaning on the wall
    o.prism("pillow", "x", x0 + 9, x1 - 9, [(z1 - 35, y + 42), (z1 - 23.5, y + 42), (z1 - 19.5, y + 52), (z1 - 17.5, y + 61),
                                            (z1 - 20.5, y + 64.5), (z1 - 29, y + 63), (z1 - 34, y + 56), (z1 - 36, y + 47)])   # a cushion
    o.item("music.desk", "The L desk", "bed2", src="E (custom)", data=("MUSIC", "desk"), axis="x")
    dk = Mu["desk"]; dx0, dx1 = dk["x"]; dz0, dz1 = dk["z"]; dy = y + dk["h"]        # the L desk in oak, as the slats
    rt = dk["ret"]
    o.box("artisan", dx0, dy - dk["t"], dz0, dx1, dy, dz1)
    o.box("artisan", rt["x"][0], dy - dk["t"], rt["z"][0], rt["x"][1], dy, rt["z"][1])
    o.box("artisan", dx0, y, dz0, dx0 + 2, dy - dk["t"], dz1 - 2)                    # the end panel by the alcove
    o.box("artisan", rt["x"][0], y, rt["z"][1] - 2, rt["x"][1], dy - dk["t"], rt["z"][1])  # the return's end panel
    o.box("artisan", rt["x"][0], y, dz0, rt["x"][0] + 2, dy - dk["t"], dz0 + 8)      # a leg in the corner's front
    o.box("artisan", dx0 + 2, dy - dk["t"] - 8, dz0, dx1, dy - dk["t"], dz0 + 2)      # the modesty rail at the back
    o.item("music.keyboard", "The 88-key on its tray", "bed2", src="E (88-key)", data=("MUSIC", "keyboard"), axis="x", on="music.desk")
    tr = dk["tray"]; kb = Mu["keyboard"]                                        # the pull-out tray, the 88-key on it, half out
    tz1 = dz1 + 18
    o.box("artisan", kb["x"][0] - 4, y + tr["y"], tz1 - tr["d"], kb["x"][1] + 4, y + tr["y"] + 2, tz1)
    for rx in (kb["x"][0] - 6, kb["x"][1] + 4):
        o.box("steel", rx, y + tr["y"], dz0 + 10, rx + 2, y + tr["y"] + 3, dz1)      # the runners
    ky0 = y + tr["y"] + 2
    o.box("black", kb["x"][0], ky0, tz1 - kb["d"] - 2, kb["x"][1], ky0 + kb["h"], tz1 - 2)
    o.box("sanitary", kb["x"][0] + 3, ky0 + kb["h"] - 6, tz1 - 2 - 15, kb["x"][1] - 3, ky0 + kb["h"] - 4, tz1 - 1.7)   # the keys
    for k in range(52):
        xx = kb["x"][0] + 3 + (kb["x"][1] - kb["x"][0] - 6) * k / 52
        o.box("black", xx - 0.3, ky0 + kb["h"] - 4, tz1 - 2 - 15, xx + 0.3, ky0 + kb["h"] - 3, tz1 - 8) if k % 7 not in (2, 6) else None
    o.item("music.monitors", "The riser and monitors", "bed2", src="E", data=("MUSIC", "monitors"), axis="x", on="music.desk")
    SH = Mu.get("pull", 0)                                         # N411: the riser, monitors and screen pulled forward off the window
    o.box("black", dx0 + 2, dy + dk["riser"] - 2, dz0 + 1 + SH, dx1 - 2, dy + dk["riser"], dz0 + 26 + SH)   # the riser, the monitors, the screen
    for lx in (dx0 + 4, (dx0 + dx1) / 2 - 2, dx1 - 8):
        o.box("black", lx, dy, dz0 + 3 + SH, lx + 4, dy + dk["riser"] - 2, dz0 + 24 + SH)
    my = dy + dk["riser"]
    pd = Mu.get("pads", 0)                                         # each monitor on a foam pad, tweeter up towards the ear
    for mx, mz in Mu["monitors"]:
        if pd: o.box("amp_grille", mx, my, mz, mx + 17, my + pd, mz + 22)
    my += pd
    for mx, mz in Mu["monitors"]:
        o.box("black", mx, my, mz, mx + 17, my + 25, mz + 22)
        o.box("ring", mx + 3, my + 4, mz + 22, mx + 14, my + 15, mz + 22.4)
        o.box("ring", mx + 6, my + 17, mz + 22, mx + 11, my + 22, mz + 22.4)
    cx_ = (dx0 + dx1) / 2
    o.box("screen", cx_ - 29.9, my + 6, dz0 + 4 + SH, cx_ + 29.9, my + 39.6, dz0 + 6 + SH)   # 27-inch, 59.8 × 33.6
    ry = dy + dk["riser"]                                          # N450 (the client: "put the monitor ... on a stand"): its stand, a foot and a neck
    o.box("black", cx_ - 11, ry, dz0 + 2 + SH, cx_ + 11, ry + 1, dz0 + 18 + SH)
    o.box("steel_dark", cx_ - 2.5, ry + 1, dz0 + 1.5 + SH, cx_ + 2.5, my + 26, dz0 + 4 + SH)
    o.box("black", cx_ - 22, dy, dz1 - 20, cx_ + 22, dy + 2.5, dz1 - 6)              # a computer keyboard
    o.item("music.interface", "The audio interface", "bed2", kind="decor", src="E", measure=False, on="music.desk")   # N217: its own, on the return
    o.box("red_gloss", rt["x"][0] + 20, dy, rt["z"][0] + 30, rt["x"][0] + 42, dy + 4.5, rt["z"][0] + 50)
    if "headphones" in Mu:                                         # headphones on a hook at the return's end
        o.item("music.headphones", "Headphones on a hook", "bed2", kind="decor", src="E (closed-back studio headphones)", measure=False, on="music.desk")
        hp = Mu["headphones"]; hx_, hz_, hy_ = hp["x"], hp["z"], y + hp["y"]
        o.box("steel", hx_ - 1, hy_ + 6, hz_, hx_ + 1, hy_ + 8, hz_ + 4)                 # the hook
        o.box("black", hx_ - 9, hy_ + 5, hz_ + 2, hx_ + 9, hy_ + 7.5, hz_ + 5)           # the band over it
        for sx in (-1, 1):
            o.box("black", hx_ + sx * 9 - 1.5, hy_ - 4, hz_ + 1.5, hx_ + sx * 9 + 1.5, hy_ + 6, hz_ + 5.5)   # the band's sides
            o.box("amp_grille", hx_ + sx * 9 - 4.5 * (sx > 0) - 0.5 * (sx < 0), hy_ - 11, hz_ + 1, hx_ + sx * 9 + 0.5 * (sx > 0) + 4.5 * (sx < 0), hy_ - 1, hz_ + 9)   # the ear cups
    if "mic" in Mu:                                                # a vocal mic on a boom arm clamped at the desk's corner, swung aside
        o.item("music.mic", "A mic on a boom arm", "bed2", kind="decor", src="E (a desk boom arm, about 80 reach)", measure=False, on="music.desk")
        mc = Mu["mic"]; mx_, mz_, my_ = mc["x"], mc["z"], y + mc["y"]
        o.box("black", mx_ - 3, dy - 6, mz_ - 3, mx_ + 3, dy + 3, mz_ + 3)              # the clamp
        o.box("steel", mx_ - 1, dy + 3, mz_ - 1, mx_ + 1, my_, mz_ + 1)                 # the post
        o.box("steel", mx_ - mc["reach"], my_ - 1, mz_ - 1, mx_, my_ + 1, mz_ + 1)      # the arm, swung out along the desk
        o.box("black", mx_ - mc["reach"] - 3, my_ - 18, mz_ - 3, mx_ - mc["reach"] + 3, my_ - 1, mz_ + 3)   # the mic in its shock mount
    o.item("music.chair", "The desk chair", "bed2", src="E", measure=False)
    hx, hz = Mu["chair"]                                           # the chair, facing the desk
    desk_chair(o, hx, hz, y, "-z")                                 # a real swivel chair
    o.item("music.kallax", "The Kallax with drawers", "bed2", src="IKEA KALLAX (E placed)", data=("MUSIC", "kallax"), axis="x")
    kallax(o, Mu["kallax"], y, Mu["kallax"]["drawers"])
    o.item("music.amp", "The amp", "bed2", src="E (1 × 12 combo)", data=("MUSIC", "amp"), axis="z")
    music_amp(o, Mu["amp"], y)
    o.item("music.guitars", "The two guitars", "bed2", src="client + E", data=("MUSIC", "guitars"), axis="z")
    music_guitars(o, Mu["guitars"], y)
    o.item("music.panels", "The acoustic panels", "bed2", kind="decor", src="E", data=("MUSIC", "panels"), measure=False)
    for kind, a1, a2, py, *mk in Mu["panels"]:                     # acoustic panels at the desk's side reflection points
        m_ = mk[0] if mk else "panel"
        if kind == "x":
            o.box(m_, a1 - 4, y + py, a2, a1 + 1, y + py + 60, a2 + 60)   # 5 deep on the wall (was 1.5: a panel that thin does nothing)
        elif kind == "z":                                          # on the back wall, behind the chair
            o.box(m_, a1, y + py, a2 - 5, a1 + 60, y + py + 60, a2)
        else:                                                      # N411: on the closed-off corner's face (x 98), under its slope
            o.box(m_, a1 - 4, y + py, a2, a1, y + py + 60, a2 + 60)
    if "slats" in Mu:                                              # oak slat acoustic panels on the front wall, behind the chair-bed
        o.item("music.slats", "Oak slat acoustic panels", "bed2", kind="decor", src="B&Q oak slat panel (fit.SOURCES panels), cut to width",
               data=("MUSIC", "slats"), measure=False)
        sl = Mu["slats"]; zw = sl["z"]; ya, yb = y + SKIRT_H, y + CEIL - 0.5
        o.box("black", sl["x"][0], ya, zw - 0.9, sl["x"][1], yb, zw)          # the felt
        u = sl["x"][0] + 0.65
        while u + 2.7 <= sl["x"][1]:
            o.box("artisan", u, ya, zw - 2.1, u + 2.7, yb, zw - 0.9); u += 4.0


def bathroom(o):
    """v65: the bathroom as it is (the client's two photos, survey_data.BATH): the white gloss vanity and the slim cabinet on the side wall
    under the slope, the tiled box in the low corner, the toilet under the window, the bath along the right with its rail, curtain and
    black shower head, stone-effect wall tiles (the floor's black marble is its finish)."""
    B, y = D.BATH, FLOOR_Y["first"]
    zi = DM["face"] + DM["t"]                                      # the window wall's inside
    xw = WIDTH - 0.5                                               # the side wall (the party wall's plaster)
    o.item("bath.vanity", "The vanity unit", "bathroom", src="client's photo + E (85?)", data=("BATH", "vanity"), axis="z")
    v = B["vanity"]; za, zb = v["z"]; xc = xw - v["d"]
    top = v["top"]; zm = (za + zb) / 2; hz = (zb - za) / 2 + 0.6
    o.box("gloss", xc + 0.6, y, za, xw, y + 10, zb)                 # the plinth, near flush (the photo)
    o.box("gloss", xc + 1.8, y + 10, za, xw, y + top - 16, zb)     # the carcass, the fronts over it; its sides and fascia up to the basin
    for z_ in (za, zb - 1.8):
        o.box("gloss", xc + 1.8, y + top - 16, z_, xw, y + top - 3, z_ + 1.8)
    # N694: the basin moulded as the photo: its front in a wave, shallow at the ends and full in the middle, a belly under it over the
    # fascia, a wide oval bowl, a ledge at the wall for the tap
    end = v["d"] + 2.0; wave = lambda z: (0.5 + 0.5 * math.cos(math.pi * max(-1, min(1, (z - zm) / hz)))) ** 0.8
    reach = lambda z: end + (v["basin_d"] - end) * wave(z)
    crest = [(z, y + top - 3.4 - 11 * wave(z)) for z in (za + (zb - za) * k / 20 for k in range(21))]
    o.prism("gloss", "x", xc, xc + 1.8, [(za, y + top - 20)] + [(zb, y + top - 20)] + crest[::-1])                        # the fascia, up to the belly
    def outer(f):                                                   # f 0 at the belly's foot (the fascia's face) to 1 at the rim
        R = rring(0, 1, 0, zm - hz, zm + hz, [(0.02, 0.5), (0.06, 2.5), (0.06, 2.5), (0.02, 0.5)], 4, 12); out = []
        for q, _, z in R:                                          # q: 0 the front, 1 the wall
            w, fr = wave(z), min(1, (1 - q) * 1.25) ** 3; dep = (v["d"] - 0.6) + (reach(z) - v["d"] + 0.6) * math.sin(f * math.pi / 2)
            out.append((xw - (1 - q) * dep, y + top - 2.2 - (1.6 + 11 * w) * (1 - math.sin(f * math.pi / 2) ** 1.6 if f < 1 else 0) * fr - 1.4 * (1 - fr) * (1 - f), z))
        return out
    def rim_(dy, i):                                                # the rim's outer edge, rolled over
        R = rring(0, 1, 0, zm - hz + i, zm + hz - i, [(0.02, 0.5), (0.06, 2.5), (0.06, 2.5), (0.02, 0.5)], 4, 12)
        return [(xw - (1 - q) * (reach(z) - i), y + top + dy, z) for q, _, z in R]
    def bowl(dy, iz, ib, ff, r):                                    # the bowl: iz in from each end, ib from the wall, ff from the front's wave
        R = rring(0, 1, 0, zm - hz + iz, zm + hz - iz, [(0.3 * r, 12 * r), (0.5 * r, 22 * r), (0.5 * r, 22 * r), (0.3 * r, 12 * r)], 4, 12)
        return [(xw - ib - (1 - q) * (reach(z) - ff - ib), y + top + dy, z) for q, _, z in R]
    o.loft("sanitary", [outer(f) for f in (0, 0.12, 0.25, 0.4, 0.55, 0.7, 0.85)] + [rim_(-1.4, 0), rim_(-0.6, 0.1), rim_(-0.1, 0.6), rim_(0, 1.4),
                       bowl(0, 4, 10.5, 2.6, 0.8), bowl(-0.4, 4.8, 11.2, 3.3, 0.85), bowl(-2, 6.5, 12, 4.4, 0.9), bowl(-6, 11, 13.2, 6.5, 1),
                       bowl(-9.5, 17, 14.6, 10, 1), bowl(-11.6, 25, 17, 14, 1), bowl(-12.4, 32, 20, 18, 1), bowl(-12.8, 39, 23.5, 20, 1)])
    zt = zm
    o.lathe("steel", xw - 24, y + top - 12.7, zt, [(2.4, 0), (2.3, 0.4), (1.6, 0.5), (1.3, 0.2), (0, 0.2)])                       # the waste
    o.tube("steel", "x", xw - 13.2, xw - 11.6, zt - 7, y + top - 3.6, 1.3, 14); o.tube("steel_dark", "x", xw - 13.4, xw - 13.1, zt - 7, y + top - 3.6, 0.8, 12)   # the overflow
    s3 = (zb - za) / 3                                              # a drawer over a door at each end, one tall door between (the photo)
    for i in range(3):                                              # each its own front, 1.8, a 3 mm gap round it
        s_a, s_b = za + s3 * i + 0.15, za + s3 * (i + 1) - 0.15
        o.box("gloss", xc, y + 10.3, s_a, xc + 1.8, y + (top - 20.3 if i == 1 else 49.8), s_b)
        if i != 1:
            o.box("gloss", xc, y + 50.1, s_a, xc + 1.8, y + top - 20.3, s_b)
    def pull(yy0, yy1, z0_, z1_):                                   # a bow handle: two chrome feet, a dark bar between them
        up = yy1 - yy0 > z1_ - z0_
        for f0, f1 in (((yy0, yy0 + 1.5), (z0_, z1_)), ((yy1 - 1.5, yy1), (z0_, z1_))) if up else (((yy0, yy1), (z0_, z0_ + 1.5)), ((yy0, yy1), (z1_ - 1.5, z1_))):
            o.box("chrome", xc - 2.6, y + f0[0], f1[0], xc, y + f0[1], f1[1])
        o.box("steel_dark", xc - 2.7, y + yy0 + (1.5 if up else 0), z0_ + (0 if up else 1.5), xc - 1.7, y + yy1 - (1.5 if up else 0), z1_ - (0 if up else 1.5))
    for i in (0, 2):
        zc_ = za + s3 * (i + 0.5); pull(57.2, 58.6, zc_ - 7, zc_ + 7)
    for zc_ in (za + s3 - 4, za + s3 * 2 - 4, za + s3 * 2 + 4):
        pull(32, 46, zc_ - 0.7, zc_ + 0.7)
    yk = y + top                                                    # the black waterfall tap: a short square body, a lip curving out, a flat lever
    o.lathe("steel", xw - 6, yk - 0.1, zt, [(3.2, 0), (3.2, 0.5), (2.5, 0.9), (2.4, 9.6), (0, 9.8)])
    o.prism("steel", "z", zt - 2.4, zt + 2.4, [(xw - 4, yk + 9.6), (xw - 8, yk + 10.2), (xw - 12, yk + 9.8), (xw - 15.4, yk + 8.4), (xw - 17.4, yk + 6.4), (xw - 16.8, yk + 6.1),
                                              (xw - 14.6, yk + 7.6), (xw - 11.6, yk + 8.6), (xw - 8.2, yk + 7.6), (xw - 4, yk + 6.4)], sm=True)
    o.lathe("steel", xw - 6, yk + 9.7, zt, [(2.2, 0), (2.2, 1.6), (1.8, 2), (0, 2)])
    o.prism("steel", "z", zt - 1.5, zt + 1.5, [(xw - 3.6, yk + 11.4), (xw - 3.6, yk + 12.2), (xw - 12.6, yk + 14.6), (xw - 12.8, yk + 14)], sm=True)
    o.item("bath.slim", "The slim cabinet", "bathroom", src="client's photo + E", data=("BATH", "slim"), axis="z")
    sl = B["slim"]; s0, s1 = sl["z"]                                # the slim cabinet, its round vents
    o.box("gloss", xw - sl["d"] + 1.8, y + 0.3, s0, xw, y + sl["h"], s1)   # N198: the carcass, its door over it with a 3 mm gap
    o.box("gloss", xw - sl["d"], y + 0.6, s0 + 0.15, xw - sl["d"] + 1.8, y + sl["h"] - 0.3, s1 - 0.15)
    zc = (s0 + s1) / 2
    for yy in (16, 40, 66):                                         # three round vents cut in slanting slots (the photo)
        o.tube("gap", "x", xw - sl["d"] - 0.1, xw - sl["d"] + 0.2, zc, y + yy, 5.2, 28)
        for k in range(-3, 4):                                      # the strips left between the slots
            u = k * 1.5; h_ = math.sqrt(max(0, 5.25 ** 2 - u * u)); q = math.sqrt(0.5); w_ = 0.36
            o.prism("gloss", "x", xw - sl["d"] - 0.25, xw - sl["d"], [(y + yy + (a * h_ - b * w_ - u) * q, zc + (a * h_ + b * w_ + u) * q)[::-1] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    # on the slim cabinet the grey toothbrush cup and the white hand wash; the black mat by the bath
    o.item("bath.things", "Toothbrush cup and hand wash", "bathroom", kind="decor", src="client's photo (25 Oct) + E (a 7.5 cm tumbler, a 30 cl pump bottle)", measure=False)
    yt0, cz = y + sl["h"], (s0 + s1) / 2
    o.lathe("steel_dark", xw - 10, yt0, cz - 4.5, [(0, 0), (3.5, 0), (3.9, 10.5), (3.6, 10.5), (3.3, 1), (0, 1)])   # the cup, open
    for dx, dz, k in ((-1.2, -0.8, "pink"), (1.0, 0.9, "fitting")):                                                  # two brushes in it
        o.box(k, xw - 10 + dx - 0.6, yt0 + 1, cz - 4.5 + dz - 0.6, xw - 10 + dx + 0.6, yt0 + 19, cz - 4.5 + dz + 0.6)
    o.lathe("fitting", xw - 21, yt0, cz + 4, [(0, 0), (3.2, 0), (3.3, 0.5), (3.3, 13), (2.4, 15), (1.2, 15.5), (1.2, 17.5), (0, 17.5)])
    o.box("black", xw - 21 - 0.8, yt0 + 17.5, cz + 4 - 0.8, xw - 21 + 0.8, yt0 + 20, cz + 4 + 0.8)                # its pump
    o.box("black", xw - 21 - 4.5, yt0 + 19, cz + 4 - 0.7, xw - 21 + 0.8, yt0 + 20.5, cz + 4 + 0.7)                # and spout
    o.item("bath.mat", "The bath mat", "bathroom", kind="decor", src="client's photo (25 Oct) + E (50 × 80)", measure=False)
    bm = B["bath"]["x"][1] + 4
    o.box("bathmat", bm, y + 0.1, -212.0, bm + 50, y + 1.3, -132.0)                                                 # by the bath, in front of the toilet
    o.item("bath.toilet", "The toilet", "bathroom", src="client's photo + E", data=("BATH", "toilet"), axis="x")
    t = B["toilet"]; tx0, tx1 = t["x"]                              # the close-coupled toilet under the window
    tc, th = (tx0 + tx1) / 2, (tx1 - tx0) / 2                       # N694: china moulded as the photo: the pan full over its foot, the seat's lid shut, the cistern's lid and button
    tank(o, "sanitary", tx0, tx1, zi + 0.5, zi + 18.5, y + 40.4, y + t["cistern_h"], 1.2, 4)
    pan(o, "sanitary", tc, zi, y, [(0, 11, 12, 45), (2, 10.8, 12, 45), (8, 9.8, 12, 43.5), (15, 9.8, 11, 44), (21, 11.4, 8, 48), (26, 14, 5, 53), (31, 16.4, 3, 58), (35, 17.4, 2, 61), (39.4, 17.6, 2, 62)],
        (th, 19.5, t["d"]), 40.3)
    o.lathe("chrome", tc + 3, y + t["cistern_h"] - 0.1, zi + 9, [(2.6, 0), (2.6, 0.5), (2.2, 0.8), (0, 0.8)])   # the flush button
    o.lathe("paper", tx0 + 9.5, y + t["cistern_h"], zi + 8.5, [(2, 0), (5.3, 0), (5.5, 0.4), (5.5, 9.6), (5.3, 10), (2, 10)])   # the roll on the cistern (V2.17: a roll)
    o.item("bath.bath", "The bath, rail and curtain", "bathroom", src="client's photo + E (170?)", data=("BATH", "bath"), axis="z")
    b = B["bath"]; bx0, bx1 = b["x"]; bz0, bz1 = zi + 0.3, zi + b["l"]   # the bath, its panel and rim
    h_ = b["h"]                                                     # N694: one moulded shell as the photo: a flat rim, a long hollow round at its ends, its back sloping at the window's end
    def br(yy, e=0.0, r=1.0):
        return rring(bx0, bx1 + e, y + yy, bz0, bz1 + e, [r, 0.3, 0.3, r], 7)
    def hollow(yy, i, a, b_, r):                                    # i in from its sides, a from the window's end, b_ from the door's
        return rring(bx0 + 7.5 + i, bx1 - 7 - i, y + yy, bz0 + a, bz1 - b_, [(r, r * 1.25)] * 2 + [(r * 0.8, r * 0.8)] * 2, 7)
    # N696, the photos close up: the rim a deep rolled lip (5.5) standing over the panels, its hollow turning in on a soft round
    LIP = 5.5
    o.loft("sanitary", [br(h_ - LIP - 6, -3), br(h_ - LIP + 0.4, -3), br(h_ - LIP + 0.4, 0.2, 1), br(h_ - LIP, 0.5, 1.2), br(h_ - LIP + 0.5, 0.9, 1.6), br(h_ - 1.8, 0.9, 1.8), br(h_ - 0.7, 0.55, 2), br(h_ - 0.15, -0.2, 2.4), br(h_, -1.2, 3),
                        hollow(h_, -0.8, 8.2, 8.2, 25.6), hollow(h_ - 0.25, 0.1, 9.1, 9.1, 25), hollow(h_ - 0.9, 0.8, 9.9, 9.8, 25), hollow(h_ - 2.2, 1.3, 10.8, 10.4, 25), hollow(h_ - 10, 2.3, 13.8, 11.5, 24.5), hollow(h_ - 18, 3.4, 17, 12.6, 24),
                        hollow(h_ - 26, 4.2, 20.6, 13.6, 23.5), hollow(h_ - 32, 5, 24, 14.6, 23), hollow(h_ - 36, 6, 26.6, 16, 22.5), hollow(h_ - 39, 7.6, 29.6, 18.4, 21.5), hollow(h_ - 41, 9.8, 33.4, 21.4, 19), hollow(h_ - 42.1, 13.4, 39, 27, 14.5), hollow(h_ - 42.6, 22, 54, 44, 5)])
    # its panels under the lip (their own colour, hers to change): a long one and an end one, a corner joint, each over a plinth set back
    pt, ph, px = y + h_ - LIP + 0.6, y + 9.0, bx1 - 0.9
    o.box("sanitary", bx0, y, bz0, px - 2.4, ph - 0.4, bz1 - 3.3)     # behind them, down to the floor
    pq = px - 0.3                                                    # the plinth's face
    o.box("bpanel", pq - 1.2, y, bz0 + 0.3, pq, ph - 0.6, bz1 - 1.2); o.box("bpanel", bx0 + 0.2, y, bz1 - 2.5, pq - 1.2, ph - 0.6, bz1 - 1.2)
    o.box("bpanel", px - 1.6, ph, bz0 + 0.3, px, pt, bz1 - 6.7); o.box("bpanel", px - 1.6, ph, bz1 - 6.1, px, pt, bz1 - 0.9)
    o.box("bpanel", bx0 + 0.2, ph, bz1 - 2.5, px - 1.6, pt, bz1 - 0.9)
    o.box("gap", bx0 + 0.3, ph - 0.6, bz0 + 0.4, px - 0.9, ph, bz1 - 1.8); o.box("gap", px - 1.4, ph, bz1 - 6.7, px - 0.7, pt, bz1 - 6.1)   # their joints
    # the white silicone where the rim meets the tiles
    o.prism("sanitary", "z", bz0, bz1, [(bx0 - 0.3, y + h_ - 0.2), (bx0 + 0.9, y + h_ - 0.2), (bx0 + 0.35, y + h_ + 0.2), (bx0 - 0.1, y + h_ + 0.8), (bx0 - 0.3, y + h_ + 0.8)])
    o.prism("sanitary", "x", bx0, bx1 - 1, [(bz0 - 0.1, y + h_ - 0.2), (bz0 + 0.9, y + h_ - 0.2), (bz0 + 0.35, y + h_ + 0.2), (bz0, y + h_ + 0.8), (bz0 - 0.1, y + h_ + 0.8)])
    zmid = (bz0 + bz1) / 2                                          # 29 Dec, Emma: the taps centre back (the long wall's middle), the plug in the middle, stainless steel look
    o.tube("steel", "z", bz1 - 13.2, bz1 - 11.0, (bx0 + bx1) / 2, y + h_ - 11, 3.3, 24)   # the overflow over the plug's end (E: the curtain hides it in the photo)
    o.tube("steel_dark", "z", bz1 - 13.3, bz1 - 13.1, (bx0 + bx1) / 2, y + h_ - 11, 1.6, 12)   # its slot
    zp = (bz0 + 54 + bz1 - 44) / 2                                   # the tub's flat floor's middle (the shell's ring: 54 from the window's end, 44 from the door's)
    o.lathe("steel", (bx0 + bx1) / 2, y + h_ - 42.6, zp, [(3.4, 0), (3.4, 1.4), (3, 1.9), (0, 2)])   # the plug, in the middle
    ry = y + B["rail_y"]; rx = bx1 - 1                              # the rail: one flexible PVC-covered metal rod from the wall, round the bath's open side and back to the wall, hung from the ceiling
    arc = lambda cx, cz, r, a0: [(cx + r * math.cos(math.radians(a0 + 90 * k / 6)), cz + r * math.sin(math.radians(a0 + 90 * k / 6))) for k in range(7)]
    za_, zb_ = bz0 + 5, bz1 - 1.5; side = lambda d: [(bx0 + 0.3, za_ + d)] + arc(rx - 13, za_ + 13, 13 - d, 270) + arc(rx - 13, zb_ - 13, 13 - d, 0) + [(bx0 + 0.3, zb_ - d)]
    o.prism("rail_white", "y", ry, ry + 1.7, side(0) + side(1.7)[::-1])
    vz0_, vz1_ = vent_z()
    for hx_, hz_ in ((rx - 13, za_ + 13), (rx, zmid), (rx - 13, zb_ - 13), (bx0 + 12, za_ + 1), (bx0 + 12, zb_ - 1)):   # its hangers up to the ceiling (to the boxing where it passes under it)
        top = y + (vent_y() if vz0_ <= hz_ <= vz1_ else CEIL)
        o.tube("rail_white", "y", ry + 1.7, top, hx_, hz_, 0.4, 8); o.lathe("rail_white", hx_, top - 0.6, hz_, [(0, 0), (1.6, 0), (1.6, 0.6), (0, 0.6)])
        o.lathe("rail_white", hx_, ry - 0.3, hz_, [(0, 0), (1.1, 0), (1.1, 2.3), (0, 2.3)])
    # N883: the white curtain a part (curtain.bath.l: its card draws it back or across, like bedroom 1's curtains): one soft cloth the open side's
    # length, gathered at its hooks, its folds no two alike, hanging inside the tub; drawn back it squashes to a stack at the door's end
    z0c, z1c = za_ + 14, zb_ - 14
    CZ, NF, HK = (z0c + z1c) / 2, 15, 18                            # its middle, its folds, its hooks
    keep = 0.16
    cur = o.part("curtain.bath.l", (rx, ry, z1c), "cz", round((1 - keep) * 100, 1), t0=1, label="The shower curtain")
    def inside(z, d):                                               # how far in from the bath's open side the hollow's face is there, d under the rim
        t_ = min(1, max(0, d) / 32); r_ = 20 - 1.6 * t_; end = bz1 - 9 - 5.6 * t_; k_ = max(0, z - (end - r_))
        lo = bz0 + 9 + 14 * t_; k2 = max(0, lo + r_ - z)
        return 7 + 5 * t_ + r_ - math.sqrt(max(0, r_ * r_ - min(max(k_, k2), r_) ** 2))
    def fold(t, n=170):                                             # t: 0 at the hooks, 1 at the hem
        yy = ry - 2.2 + (y + 22 - ry + 2.2) * t; amp = 0.9 + 1.9 * min(1, t * 5) ** 0.7 + 0.5 * t; hw = (z1c - z0c) / 2 + 2 + 3.0 * t; w = []
        for k in range(n + 1):
            u = k / n; q = 2 * math.pi * (NF * u + 0.16 * math.sin(2 * math.pi * u * 1.7 + 0.6) + 0.1 * math.sin(3.1 * t + 9 * u) * t)
            a_ = amp * (0.78 + 0.3 * math.sin(2.3 + 11 * u) * min(1, t * 3)); z = CZ - hw + 2 * hw * u + 0.7 * min(1, t * 4) * math.sin(2 * q)
            x = rx - 0.5 - 8 * t + a_ * math.sin(q) + 0.5 * math.sin(4 * t + 5 * u) * t
            if yy < y + h_ + 24:                                    # against the tub, its folds pressed flatter; N889: where it hangs drawn back (its stack) as well as
                d_ = y + h_ - yy; zs_ = z1c + (z - z1c) * keep          # drawn across, and leaning in over the 24 cm above the rim (it bent in at once, a crease at the rim)
                xin = bx1 - max(inside(z, d_), inside(zs_, d_)) - 0.8 - 0.25 * (a_ - a_ * math.sin(q)); e_ = min(1, (d_ + 24) / 24); e_ = e_ * e_ * (3 - 2 * e_)
                if xin < x: x += (xin - x) * e_
            w.append((x, yy - (1.3 * abs(math.sin(math.pi * HK * u)) * (1 - t) ** 24) + (0.5 * math.sin(q + 1) if t == 1 else 0), z))
        # N889: the cloth's two faces apart square to it as it hangs in its stack (z squashed to keep), not only across x: squashed, faces
        # 2.4 mm apart in x lay a hair apart and the back one showed through the front in streaks
        out = []
        for i, (x, y_, z) in enumerate(w):
            (xa, _, za), (xb, _, zb) = w[max(0, i - 1)], w[min(n, i + 1)]
            nx, nz = (zb - za) * keep, xa - xb; l_ = math.hypot(nx, nz) or 1; out.append((x, y_, z, 0.12 * nx / l_, 0.12 * nz / l_ / keep))
        return [(x + dx, y_, z + dz) for x, y_, z, dx, dz in out] + [(x - dx, y_, z - dz) for x, y_, z, dx, dz in out[::-1]]
    cur.loft("curtain", [fold(t) for t in (0, 0.02, 0.05, 0.1, 0.2, 0.34, 0.5, 0.64, 0.72, 0.77, 0.81, 0.845, 0.875, 0.905, 0.935, 0.965, 1)][::-1], fine=2)
    for k in range(HK + 1):                                         # its hooks
        zk = CZ - (z1c - z0c) / 2 + (z1c - z0c) * k / HK; cur.box("steel", rx - 1.0, ry - 3, zk - 0.2, rx - 0.6, ry + 0.4, zk + 0.2)
    # the shower and the taps on the long wall's middle (centre back): a bar mixer over the rim with a spout under it, the riser, a round head on its arm
    zs, ym = zmid, y + h_ + 16
    o.tube("steel", "z", zs - 13, zs + 13, bx0 + 5, ym, 2.3, 18)
    for dz in (-13, 13):
        o.tube("steel", "z", min(zs + dz, zs + dz * 1.32), max(zs + dz, zs + dz * 1.32), bx0 + 5, ym, 2.7, 18)
        o.tube("steel", "x", bx0 + 0.2, bx0 + 5, zs + dz * 0.6, ym, 1.6, 12)
    o.tube("steel", "x", bx0 + 0.2, bx0 + 0.9, zs - 7.8, ym, 3.2, 18); o.tube("steel", "x", bx0 + 0.2, bx0 + 0.9, zs + 7.8, ym, 3.2, 18)
    o.tube("steel", "x", bx0 + 0.2, bx0 + 14, zs, y + h_ + 9, 1.7, 14); o.tube("steel", "y", y + h_ + 3.5, y + h_ + 9, bx0 + 13.2, zs, 1.7, 14)   # the bath's spout, down over the tub
    o.lathe("steel", bx0 + 5, ym + 2, zs, [(0.8, 0), (0.8, 46), (1.0, 46.4), (1.0, y + 193 - ym - 3), (0, y + 193 - ym - 2.6)])   # the riser off the mixer
    o.tube("steel", "x", bx0 + 0.2, bx0 + 5, zs, y + 186, 1.0, 12)     # held to the wall near its top
    def disc(h, r, n=24):                                           # the head's rings about its own leaning axis
        ax, ay = 0.42, -0.9075; cx, cy = bx0 + 13 + ax * h, y + 190 + ay * h
        return [(cx + r * -ay * math.cos(2 * math.pi * k / n), cy + r * ax * math.cos(2 * math.pi * k / n), zs + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    o.loft("steel", [disc(h, r) for h, r in ((4.2, 0.2), (4.2, 5.6), (3.9, 6.2), (3.2, 6.5), (2.4, 6.2), (1, 3.4), (0, 1.7), (-2.4, 1.3), (-2.6, 0.2))])
    o.prism("steel", "z", zs - 1, zs + 1, [(bx0 + 4, y + 190), (bx0 + 12, y + 191), (bx0 + 13, y + 192.6), (bx0 + 12, y + 193.2), (bx0 + 4, y + 192.4)], sm=True)   # its arm
    o.item("bath.tiles", "The wall tiles and the tiled box", "bathroom", kind="finish", src="client's photo + E", data=("BATH", "tiles"), measure=False)
    T, til = "stone", B["tiles"]                                   # the wall tiles, just proud of each wall
    op = next(p for p in D.OPENINGS if p["id"] == "bath_window")
    o.box(T, bx0 - 0.6, y, zi - 0.4, (xa_ := B["strip_x"]) - 0.4, y + til["sill"] - 0.4, zi + 0.4)   # N601: to the box side's tiles (the box's face is strip_x; they stood 1 off it)
    if op["x"][0] - 0.4 > bx0:                                     # N402: the window runs to the side wall, no tiles beside it
        o.box(T, bx0 - 0.6, y + til["sill"] - 0.4, zi - 0.4, op["x"][0] - 0.4, y + til["bath"], zi + 0.4)
    o.box(T, bx0 - 0.8, y, bz0, bx0 - 0.2, y + til["bath"], -41.4)    # behind the bath and on past its end to the door wall (27 Dec, N604: it stopped at the bath, 63 short of the door)
    # N601: the box's side and front wrap its corner (a 1 cm gap there) and stop level (the front stood 0.5 under the side)
    o.box(T, xa_ - 0.4, y, zi, xa_ + 0.4, y + til["cheek"], B["box_z"] - 0.4)   # the box's side (v81: level with its top, as the photo)
    o.box(T, xa_ - 0.4, y, B["box_z"] - 0.4, xw, y + B["box_h"], B["box_z"] + 0.4)   # the box's front (v68: flat-topped)
    vz0, vz1 = vent_z(); bzt = B["box_z"] + 0.4                    # 18 Dec, the client: the empty wall by the sink tiled too: up the roof's slope, under the vent, to the ceiling
    ys_ = min(vent_y(), B["slope_y0"] + (B["beam_y"] - B["slope_y0"]) * (vz0 - B["box_z"]) / (DORMER_BACK - B["box_z"]))
    o.prism(T, "x", xw - 0.4, xw + 0.4, [(bzt, y), (bzt, y + B["slope_y0"]), (vz0, y + ys_), (vz0, y + vent_y()), (vz1, y + vent_y()), (vz1, y + CEIL), (-41.4, y + CEIL), (-41.4, y)])   # N601: to the ceiling, no strip; behind the vanity, on to the door wall's corner (27 Dec, N604: it stopped 43 short, a bare strip of wall)
    o.item("bath.mirror", "Mirror", "bathroom", src="client's photo (27 Oct) + E", data=("BATH", "mirror"), axis="z")
    m = B["mirror"]; (m0, m1), (my0, my1) = m["z"], m["y"]              # the mirror over the basin, a thin wood frame, its light bar
    o.box("oak", xw - 2.6, y + my0, m0, xw - 0.4, y + my1, m1)
    o.box("mirror", xw - 3.0, y + my0 + 1.5, m0 + 1.5, xw - 2.6, y + my1 - 1.5, m1 - 1.5)  # the glass (V1.17: a mirror, it was grey steel)
    o.box("black", xw - 5, y + my1 + 1, (m0 + m1) / 2 - 20, xw - 0.4, y + my1 + 3.5, (m0 + m1) / 2 + 20)
    o.item("light.bathroom_bar", D.LAMPS["bathroom"]["name"], "bathroom", kind="light", src=D.LAMPS["bathroom"]["src"], measure=False)
    o.box("led", xw - 4.6, y + my1 + 0.6, (m0 + m1) / 2 - 19, xw - 1.4, y + my1 + 1, (m0 + m1) / 2 + 19)   # its lit strip underneath


SKIRT_ROOMS = {"hall", "landing", "landing_top", "bed3", "master", "master_b", "master_1", "bed2", "bed2_1", "bathroom", "bathroom_1", "kitchen", "kitchen_1", "kitchen_2", "wc", "lower_landing"}
SKIRT_H, SKIRT_T = 10.0, 1.5                                       # E: a 94 mm torus skirting
DOOR_LEAF = {"wc_door": "door_leaf", "bath_door": "door_leaf", "bed2_door": "door_leaf",
             "master_door": "door_leaf", "bed3_door": "door_leaf", "store_door": "chalk", "cupboard_door": "chalk", "airing_door": "door_white"}   # the client: the bathroom's is white too (the wood was an old photo)
# the kitchen's door frame stands empty (photo_kitchen_from_door_25oct, _wide_ and _bar_boiler_30oct: no leaf either way, a
# hinge's plate on its frame; one opening in would stand over the bar or across the switch, one opening out across the stairs' foot)


def skirting(o, floor, rs):
    """v66: skirting round the rooms people use (BUILD_SPEC phase 2), stopping at the doors' frames, the stairwells and the low corners."""
    y = FLOOR_Y[floor]; ds = doors(floor); byid = {r["id"]: r for r in rs}
    zi = DM["face"] + DM["t"]
    for r in rs:
        if r["id"] not in SKIRT_ROOMS:
            continue
        for axis, line, inward, a0, a1 in (("x", r["z0"], 1, r["x0"], r["x1"]), ("x", r["z1"], -1, r["x0"], r["x1"]),
                                            ("z", r["x0"], 1, r["z0"], r["z1"]), ("z", r["x1"], -1, r["z0"], r["z1"])):
            cuts, off = [], 0.0
            for q in rs:                                             # open to its own other pieces, and to a stairwell
                if q is r:
                    continue
                qa0, qa1 = (q["x0"], q["x1"]) if axis == "x" else (q["z0"], q["z1"])
                qline = (q["z1"] if inward > 0 else q["z0"]) if axis == "x" else (q["x1"] if inward > 0 else q["x0"])
                # the stairs' foot (OPEN_PAIRS) too: a skirting ran across it, a 10 cm step the walk climbed and couldn't step off (27 Nov)
                if abs(qline - line) < 1 and (q["room"] == r["room"] or q["room"] in VOID or frozenset((q["room"], r["room"])) in OPEN_PAIRS):
                    cuts.append((qa0, qa1)); continue
                g = (line - qline) * inward                              # the gap to the room across
                if -1 <= g <= 30 and qa1 > a0 + 1 and qa0 < a1 - 1 and q["id"] not in NO_WALLS:
                    off = max(off, max(g / 2, 2.0) - g)                  # its wall reaching into this room (they touch: 2)
            for d in ds:
                if d["axis"] == axis and abs(d["line"] - line) < 16:
                    cuts.append((d["a"] - 6, d["b"] + 6))
            if floor == "ground" and r["id"] == "hall" and axis == "z" and inward < 0:
                cuts.append((r["z0"], stair()["z1"]))               # over the lower flight
            if floor == "ground" and r["id"] == "hall" and axis == "x" and inward > 0:
                cuts.append((stair_box_x(), r["x1"]))               # not across the living room's flight
            if floor == "first" and axis == "x" and abs(line - BACK) < 1:     # the back: only the dormer's face, inside it
                line = zi; cuts += [(a0, DM["x"][0] + DM["t"]), (DM["x"][1] - DM["t"], a1)]
            if floor == "first" and r["id"] == "bed2":                        # not inside the block
                if axis == "z" and inward > 0:
                    cuts.append((r["z0"], D.BED2["block_z"]))
            segs = [(a0, a1)]
            for c0, c1 in cuts:
                nxt = []
                for s0, s1 in segs:
                    if c1 <= s0 or c0 >= s1:
                        nxt.append((s0, s1)); continue
                    if c0 > s0: nxt.append((s0, c0))
                    if c1 < s1: nxt.append((c1, s1))
                segs = nxt
            for s0, s1 in segs:
                if s1 - s0 < 3:
                    continue
                l0, l1 = sorted((line + inward * off, line + inward * (off + SKIRT_T)))
                t0, t1 = sorted((line + inward * off, line + inward * (off + SKIRT_T - 0.6)))   # the torus's top, stepped back
                if axis == "x":
                    o.box("skirting", s0, y, l0, s1, y + SKIRT_H - 2.5, l1); o.box("skirting", s0, y + SKIRT_H - 2.5, t0, s1, y + SKIRT_H, t1)
                else:
                    o.box("skirting", l0, y, s0, l1, y + SKIRT_H - 2.5, s1); o.box("skirting", t0, y + SKIRT_H - 2.5, s0, t1, y + SKIRT_H, s1)


def lever(o, axis, face, out, at, y, toward):
    """V1.22 (Q6): a lever handle on a door's face, as the photos' doors have: a round rose (an octagon, 5.2 across, 0.8 proud), its
    spindle, and the lever 12 long pointing back from the latch edge (`toward`: -1 or 1 along the door). axis: the way the door runs;
    face: its face's line; out: which way the face looks; at: the rose's middle along the door; y: its middle's height."""
    import math
    ring = [(at + 2.6 * math.cos(k * math.pi / 4 + math.pi / 8), y + 2.6 * math.sin(k * math.pi / 4 + math.pi / 8)) for k in range(8)]
    f0, f1 = sorted((face, face + out * 0.8))
    o.prism("chrome", "z" if axis == "x" else "x", f0, f1, ring)
    s0, s1 = sorted((face + out * 0.8, face + out * 4.2))
    l0, l1 = sorted((face + out * 4.2, face + out * 5.8))
    a0, a1 = sorted((at, at + toward * 12))
    if axis == "x":
        o.box("chrome", at - 0.7, y - 0.7, s0, at + 0.7, y + 0.7, s1)
        o.box("chrome", a0 - 0.8, y - 0.9, l0, a1 + 0.8, y + 0.9, l1)
    else:
        o.box("chrome", s0, y - 0.7, at - 0.7, s1, y + 0.7, at + 0.7)
        o.box("chrome", l0, y - 0.9, a0 - 0.8, l1, y + 0.9, a1 + 0.8)


HINGES = (18.0, 93.0, 168.0)                                       # E: three 76 mm butt hinges a door, their bottoms up its edge


def hinges(o, axis, edge, f0, f1, y):
    """V1.25: a door's three hinges, their knuckles on its hinge edge (across the leaf's thickness f0..f1, a little proud each face)."""
    for h in HINGES:
        if axis == "x":                                            # the edge runs up at x = edge, the leaf's faces along z
            o.box("chrome", edge - 0.6, y + h, f0 - 0.4, edge + 0.6, y + h + 7.6, f1 + 0.4)
        else:
            o.box("chrome", f0 - 0.4, y + h, edge - 0.6, f1 + 0.4, y + h + 7.6, edge + 0.6)


def door_room_side(floor, d):
    """V1.26: which way a door opens: into its own room (DOOR_NAMES), +1 or -1 across its wall (z for a door along x, x for one along z)."""
    rid = DOOR_NAMES.get(d["id"], ("", ""))[1]
    for r in rooms(floor):
        if r["room"] != rid and r["id"] != rid:
            continue
        lo, hi = (r["z0"], r["z1"]) if d["axis"] == "x" else (r["x0"], r["x1"])
        a0, a1 = (r["x0"], r["x1"]) if d["axis"] == "x" else (r["z0"], r["z1"])
        if a0 - 1 <= d["a"] and d["b"] <= a1 + 1 and (abs(lo - d["line"]) < 10 or abs(hi - d["line"]) < 10):
            return 1 if (lo + hi) / 2 > d["line"] else -1
    return 1


def hang(floor, d, th):
    """V1.26: a door on its hinge (survey_data.DOOR_HANG): the hinge's end (a or b), the side it opens to, the pivot (the hinge's line on
    the face it opens towards; th: half the leaf's thickness), the signed angle to open it (degrees about y), and how it starts."""
    h = D.DOOR_HANG.get(d["id"], {})
    end, s_ = h.get("hinge", "a"), h.get("side") or door_room_side(floor, d)
    hx = d["a"] + 0.8 if end == "a" else d["b"] - 0.8
    u = 1 if end == "a" else -1                                    # the leaf runs from its hinge towards +u
    y = FLOOR_Y[floor]
    if d["axis"] == "x":
        pivot, sign = (hx, y, d["line"] + s_ * th), -s_ * u
    else:
        pivot, sign = (d["line"] + s_ * th, y, hx), s_ * u
    deg = h.get("deg", 90.0)
    if deg is None:                                                # the bathroom's: it stops on the bath's end it
        deg = bath_door_deg(floor, d, end)
    return dict(end=end, side=s_, u=u, hinge=hx, pivot=pivot, angle=sign * deg, t0=h.get("open", 0), deg=deg, fold=d["id"] in D.BIFOLD)


def swing_reach(H, width, a):
    """N230: how far the door's leaf reaches from its hinge at angle a (degrees from shut, along its wall): a leaf the opening's width
    to the angle it opens (the bathroom's stops at bath_door_deg); a bifold's two half-leaves fold back along the track, so its outline
    is a quarter circle of half the width past 45° and the astroid its far half sweeps below that (its far end runs back along the track)."""
    import math
    if a < -0.01 or a > H["deg"] + 0.01:
        return 0.0
    if not H.get("fold"):
        return width
    t = math.radians(min(max(a, 0.0), 90.0))
    c, s = math.cos(t) ** (2 / 3), math.sin(t) ** (2 / 3)
    return max(width / 2, width / (c + s) ** 1.5) if a < 45 else width / 2


def swing_into(d, H, b, y0, every=2.0):
    """N230: how far box b reaches into the door's swing (cm, 0 if clear): along rays from the hinge, every few degrees and at the box's
    nearest point, the swing's reach less where the ray meets the box (205 high, as storage_ideas.checks)."""
    import math
    if b[1] > y0 + 205:
        return 0.0
    w, (al, ac) = d["b"] - d["a"], ((b[0], b[3]), (b[2], b[5])) if d["axis"] == "x" else ((b[2], b[5]), (b[0], b[3]))
    l0, l1 = sorted(((al[0] - H["hinge"]) * H["u"], (al[1] - H["hinge"]) * H["u"]))   # along the leaf's way, from the hinge
    c0, c1 = sorted(((ac[0] - d["line"]) * H["side"], (ac[1] - d["line"]) * H["side"]))   # out the way it opens
    if l1 <= 0.5 or c1 <= 0.5:
        return 0.0
    def enter(t):                                                  # where the ray at t (radians) meets the box, or None
        dl, dc, lo, hi = math.cos(t), math.sin(t), 0.0, 1e9
        for p0, p1, dv in ((l0, l1, dl), (c0, c1, dc)):
            if abs(dv) < 1e-9:
                if not p0 <= 0 <= p1:
                    return None
                continue
            q0, q1 = sorted((p0 / dv, p1 / dv))
            lo, hi = max(lo, q0), min(hi, q1)
        return lo if lo <= hi else None
    best = 0.0
    nl, nc = min(max(0.0, l0), l1), min(max(0.0, c0), c1)          # the box's nearest point to the hinge
    tests = [(math.degrees(math.atan2(nc, nl)), math.hypot(nl, nc))]
    a = 0.0
    while a <= H["deg"] + 1e-6:
        e = enter(math.radians(a))
        if e is not None:
            tests.append((a, e))
        a = min(H["deg"], a + every) if a < H["deg"] else H["deg"] + 1
    for a, r in tests:
        best = max(best, swing_reach(H, w, a) - r)
    return best


def bath_door_deg(floor, d, end):
    """V1.26, the client: the bathroom door "hits the bath just before it gets to fully open". 17 Dec 2026 (her red line from above): it
    stops where its free edge meets the bath's end (survey_data.BATH), however far from the wall behind that leaves it."""
    import math
    th, leaf = 1.75, d["b"] - d["a"] - 1.6
    pz = abs(d["line"] - (DM["face"] + DM["t"] + D.BATH["bath"]["l"])) - th      # from the hinge's line to the bath's end
    return round(math.degrees(math.asin(max(0.0, min(1.0, pz / leaf)))), 1)


def door_leaves(o, floor):
    """v66: the doors between the rooms, with a lever handle each side (the cupboards' are chalk_doors and porch). V1.26, the client: "i'd
    like to be able to open and close doors now at will": each leaf its own part on its hinge (tap it in the viewer)."""
    y = FLOOR_Y[floor]
    for d in doors(floor):
        o.item(d["id"], *DOOR_NAMES.get(d["id"], (d["id"], "")), kind="door", src=door_src(d["id"]), data=door_data(d["id"]), axis=d["axis"])
        m = DOOR_LEAF.get(d["id"])
        if not m:
            continue
        a, b, L = d["a"] + 0.8, d["b"] - 0.8, d["line"]
        hy = y + 100
        if d["id"] in D.BIFOLD and d["axis"] == "x":               # a white bifold: two panels on a top track, a knob
            # V1.26b: it folds: the first panel turns on the jamb, the second on the hinges between them, its far end running back
            # along the track (tap it)
            mid = (a + b) / 2
            H = hang(floor, d, 1.5)
            p1 = o.part("door." + d["id"], H["pivot"], "y", H["angle"], label=DOOR_NAMES[d["id"]][0])
            p2 = p1.part("fold", (mid, y, L - H["side"] * 1.5), "y", -2 * H["angle"])
            for pp, pa, pb in ((p1, a, mid - 0.3), (p2, mid + 0.3, b)):
                pp.box(m, pa, y + 1.5, L - 1.5, pb, y + D.DOOR_H - 3, L + 1.5)
                for ya, yb in ((y + 12, y + 92), (y + 108, y + D.DOOR_H - 14)):   # each panel's two recessed fields
                    for s_ in (-1, 1):
                        pp.box("gap", pa + 6, ya, L + s_ * 1.5, pb - 6, ya + 0.6, L + s_ * 1.8)
                        pp.box("gap", pa + 6, yb - 0.6, L + s_ * 1.5, pb - 6, yb, L + s_ * 1.8)
                        pp.box("gap", pa + 6, ya, L + s_ * 1.5, pa + 6.6, yb, L + s_ * 1.8)
                        pp.box("gap", pb - 6.6, ya, L + s_ * 1.5, pb - 6, yb, L + s_ * 1.8)
            o.box("steel", a - 0.8, y + D.DOOR_H - 3, L - 2, b + 0.8, y + D.DOOR_H - 0.5, L + 2)      # the track
            for s_ in (-1, 1):
                p1.box("chrome", mid - 10, hy - 2, L + s_ * 1.5, mid - 7, hy + 2, L + s_ * 4.5)   # clear of the other panel as it folds
            continue
        H = hang(floor, d, 1.75)
        sh = -door_room_side(floor, d) * 7.0 if d["id"] == "airing_door" else 0.0       # N667 (28 Dec): the boiler cupboard's door at the landing face, not set back in its frame
        piv = (H["pivot"][0] + sh, H["pivot"][1], H["pivot"][2]) if d["axis"] == "z" else H["pivot"]
        p = o.part("door." + d["id"], piv, "y", H["angle"], t0=H["t0"], label=DOOR_NAMES.get(d["id"], (d["id"],))[0])
        lat = b - 7 if H["end"] == "a" else a + 7                         # the lever by its free edge, pointing back to the hinge
        if d["axis"] == "x":
            p.box(m, a, y + 0.5, L - 1.75, b, y + D.DOOR_H - 0.8, L + 1.75)
            hinges(p, "x", H["hinge"] + H["u"] * 0.4, L - 1.75, L + 1.75, y)   # three hinges on its hinge edge
            for s_ in (-1, 1):
                lever(p, "x", L + s_ * 1.75, s_, lat, hy + 1, -H["u"])    # a lever on a rose, each face (was a chrome bar)
        elif d["id"] == "airing_door":                               # N651 (her photo): the door is the chalkboard from 52 up, edge to edge (N667); the white board under it is fixed (the opening's own), with the vent; no handle seen, hinges low on the bathroom side
            Lc = L + sh
            p.box(m, Lc - 1.75, y + 52, a, Lc + 1.75, y + D.DOOR_H - 0.8, b)
            o.box(m, Lc - 1.75, y + 0.5, a, Lc + 1.75, y + 51.5, b)
            for hz in (60, 110, 160):
                p.box("steel_dark", Lc - 2.1, y + hz, H["hinge"] + H["u"] * 0.4 - 1, Lc + 2.1, y + hz + 7, H["hinge"] + H["u"] * 0.4 + 1)
        else:
            p.box(m, L - 1.75, y + 0.5, a, L + 1.75, y + D.DOOR_H - 0.8, b)
            hinges(p, "z", H["hinge"] + H["u"] * 0.4, L - 1.75, L + 1.75, y)
            for s_ in (-1, 1):
                lever(p, "z", L + s_ * 1.75, s_, lat, hy + 1, -H["u"])
        if d["id"] == "airing_door":                                 # N651/N667 (her photo, 28 Dec): the whole upper door chalkboard, a short white wooden panel under it with a square dark vent
            for s_ in (-1, 1):
                p.box("chalk", Lc + s_ * 1.75, y + 52, a, Lc + s_ * 2.15, y + D.DOOR_H - 0.8, b)
                o.box("black", Lc + s_ * 1.75, y + 13, (a + b) / 2 - 6.5, Lc + s_ * 2.15, y + 26, (a + b) / 2 + 6.5)   # the fixed board's vent, a dark hole
        if d["id"] == "bath_door":                                   # N655 (her photo, 28 Dec: "just black outline metal, no middle"): the toilet signs, a woman over a man, on the landing face, each one thin black line round its shape, open in the middle
            import math as _m
            xc, s_ = (a + b) / 2, -door_room_side(floor, d)
            zf = L + s_ * 1.75
            z0_, z1_ = min(zf, zf + s_ * 0.6), max(zf, zf + s_ * 0.6)
            def stroke(pts, v0, w=0.4):                                    # a closed line of thin bars (each a flat prism through the leaf's thickness)
                for k in range(len(pts)):
                    (ax_, ay_), (bx_, by_) = pts[k], pts[(k + 1) % len(pts)]
                    dx, dy = bx_ - ax_, by_ - ay_; ln = _m.hypot(dx, dy) or 1.0; ux, uy = dx / ln, dy / ln; nx, ny = -uy * w / 2, ux * w / 2
                    ax_, ay_, bx_, by_ = ax_ - ux * w / 2, ay_ - uy * w / 2, bx_ + ux * w / 2, by_ + uy * w / 2
                    p.prism("black", "z", z0_, z1_, [(xc + ax_ + nx, y + v0 + ay_ + ny), (xc + bx_ + nx, y + v0 + by_ + ny), (xc + bx_ - nx, y + v0 + by_ - ny), (xc + ax_ - nx, y + v0 + ay_ - ny)])
            head = [(1.8 * _m.cos(t * _m.pi / 8), 18.2 + 1.8 * _m.sin(t * _m.pi / 8)) for t in range(16)]
            woman = [(-2.6, 15.0), (2.6, 15.0), (3.8, 6.2), (1.9, 6.2), (1.9, 0), (0.35, 0), (0.35, 4.5), (-0.35, 4.5), (-0.35, 0), (-1.9, 0), (-1.9, 6.2), (-3.8, 6.2)]
            man = [(-3.4, 15.4), (3.4, 15.4), (3.4, 8.5), (2.2, 8.5), (2.2, 0), (0.35, 0), (0.35, 7), (-0.35, 7), (-0.35, 0), (-2.2, 0), (-2.2, 8.5), (-3.4, 8.5)]
            for v0, body in ((148, woman), (126, man)):
                stroke(head, v0); stroke(body, v0)
        if d["id"] == "cupboard_door":                               # its two vents, both faces (the photo)
            for ya, yb in ((22, 58), (160, 180)):
                for s_ in (-1, 1):
                    p.box("grille", L + s_ * 1.75, y + ya, a + 14, L + s_ * 2.6, y + yb, b - 14)
        if m == "door_leaf":                                         # cottage doors (the landing photos): six boards, five V-joints a face
            for k in range(1, 6):
                c = a + (b - a) * k / 6
                for s_ in (-1, 1):
                    if d["axis"] == "x":
                        p.box("gap", c - 0.3, y + 1.5, L + s_ * 1.75, c + 0.3, y + D.DOOR_H - 1.8, L + s_ * 2.05)
                    else:
                        p.box("gap", L + s_ * 1.75, y + 1.5, c - 0.3, L + s_ * 2.05, y + D.DOOR_H - 1.8, c + 0.3)


def switches(o, floor):
    """v69 (B5): a white light switch beside each room door on both sides (123 up, above the shaker panelling's rail, the latch side: E), not on cupboards or the porch."""
    y = FLOOR_Y[floor] + 123
    rs = [r for r in rooms(floor) if r["id"] not in NO_WALLS and r["room"] not in VOID]
    for d in doors(floor):
        if any(k in d["id"] for k in ("store", "cupboard", "airing", "porch", "front")) or d["id"] in D.NO_DOOR_SWITCH:   # the bathroom's a pull cord
            continue
        L, a, b = d["line"], d["a"], d["b"]
        for r in rs:
            if d["axis"] == "z":
                lo, hi, face, out = r["z0"], r["z1"], None, 0
                if abs(r["x1"] - L) < 10: face, out = r["x1"], -1
                elif abs(r["x0"] - L) < 10: face, out = r["x0"], 1
            else:
                lo, hi, face, out = r["x0"], r["x1"], None, 0
                if abs(r["z1"] - L) < 10: face, out = r["z1"], -1
                elif abs(r["z0"] - L) < 10: face, out = r["z0"], 1
            if floor == "ground" and r["id"] == "hall":
                hi = min(hi, stair_box_x())                          # the stair box ends the hall's wall by the living room's door
            if face is None or hi <= a or lo >= b:
                continue
            p0 = b + 9 if b + 18 < hi else a - 17                    # beyond the frame, the latch side, inside the room's wall
            p0 = D.SWITCHES_AT.get((d["id"], r["id"]), p0)            # where the client says it is
            if p0 < lo + 1 or (d["id"], r["id"]) in D.NO_LANDING_SWITCH:
                continue
            o.item(f"switch.{d['id']}.{r['id']}", "A light switch", r["room"], kind="switch", src="client" if (d["id"], r["id"]) in D.SWITCHES_AT else "E (latch side, 120 up)", axis=d["axis"])
            if (d["id"], r["id"]) in D.SWITCH_ON_TRIM:                # N484: no wall between two frames: the plate on their trim, proud of it
                p0, w_ = D.SWITCH_ON_TRIM[(d["id"], r["id"])]
                o.box("fitting", face + out * 1.3, y, p0, face + out * 2.1, y + 8.5, p0 + w_) if d["axis"] == "z" else o.box("fitting", p0, y, face + out * 1.3, p0 + w_, y + 8.5, face + out * 2.1)
            elif d["axis"] == "z":
                o.box("fitting", face + out * 0.1, y, p0, face + out * 0.9, y + 8.5, p0 + 8.5)
            else:
                o.box("fitting", p0, y, face + out * 0.1, p0 + 8.5, y + 8.5, face + out * 0.9)
    for s_ in D.SWITCHES_EXTRA:                                        # switches the client placed away from a door (the stairs')
        if s_["floor"] != floor:
            continue
        o.item(f"switch.{s_['id']}", "A light switch", s_["room"], kind="switch", src=s_["src"], axis=s_["axis"])
        f_, out, p0 = s_["face"], s_["out"], s_["pos"]
        if s_["axis"] == "z":
            o.box("fitting", f_ + out * 0.1, y, p0, f_ + out * 0.9, y + 8.5, p0 + 8.5)
        else:
            o.box("fitting", p0, y, f_ + out * 0.1, p0 + 8.5, y + 8.5, f_ + out * 0.9)
    for c in D.PULL_CORDS:                                             # a pull cord: its ceiling switch, the cord, the bob at its end
        if c["floor"] != floor:
            continue
        top = FLOOR_Y[floor] + CEIL
        o.item(f"pull.{c['id']}", "The light's pull cord", c["room"], kind="switch", src=c["src"])
        o.box("fitting", c["x"] - 4, top - 2.5, c["z"] - 4, c["x"] + 4, top, c["z"] + 4)
        o.box("fitting", c["x"] - 0.25, top - 2.5 - c["drop"], c["z"] - 0.25, c["x"] + 0.25, top - 2.5, c["z"] + 0.25)
        o.box("fitting", c["x"] - 0.9, top - 7.5 - c["drop"], c["z"] - 0.9, c["x"] + 0.9, top - 2.5 - c["drop"], c["z"] + 0.9)


def sockets(o, floor):
    """v70 (B5): white double sockets where the rooms need them (survey_data.SOCKETS)."""
    for f, axis, line, out, pos, yy in D.SOCKETS:
        if f != floor:
            continue
        o.item(f"socket.{floor}.{D.SOCKETS.index((f, axis, line, out, pos, yy))}", "A double socket", room_at(floor, line if axis == "z" else pos, pos if axis == "z" else line), kind="socket", src="E (where you'd use one)", axis=axis)
        y = FLOOR_Y[floor] + yy
        if axis == "z":
            o.box("fitting", line + out * 0.1, y, pos - 7.25, line + out * 1.0, y + 8.5, pos + 7.25)
            for dz in (-3.5, 3.5):
                o.box("black", line + out * 1.0, y + 3, pos + dz - 1.1, line + out * 1.3, y + 5.5, pos + dz + 1.1)
        else:
            o.box("fitting", pos - 7.25, y, line + out * 0.1, pos + 7.25, y + 8.5, line + out * 1.0)
            for dx in (-3.5, 3.5):
                o.box("black", pos + dx - 1.1, y + 3, line + out * 1.0, pos + dx + 1.1, y + 5.5, line + out * 1.3)


def contacts(o, floor):
    """v72 (B2): a soft contact shadow under each standing piece (the viewer draws "contact" as a soft dark patch, darkest under the
    middle): they sit on the floor instead of floating, phones too (no ambient occlusion there)."""
    y = FLOOR_Y[floor] + 0.2
    fp = []
    if floor == "first":
        MA, Mu, O, B = D.MASTER, D.MUSIC, D.OFFICE, D.BATH
        mz0 = next(r["z0"] for r in rooms("first") if r["id"] == "master")
        fp += [(MA["bed"]["x"], MA["bed"]["z"]), (MA["chest"]["x"], MA["chest"]["z"]), ((0.0, 200.0), (mz0, mz0 + MA["wardrobes"]["d"]))]
        fp += [((0.0, 35.0), z) for z in MA["bedsides"]]
        dk, cb, kx = Mu["desk"], Mu["chairbed"], Mu["kallax"]
        fp += [(dk["x"], dk["z"]), (dk["ret"]["x"], dk["ret"]["z"]), (cb["x"], (cb["z1"] - cb["d"], cb["z1"])), (kx["x"], (kx["z0"], kx["z0"] + kx["d"])),
               (Mu["amp"]["x"], Mu["amp"]["z"])]
        fp += [(O["desk"]["x"], O["desk"]["z"])]
        v = B["vanity"]; fp += [((WIDTH - v["d"], WIDTH), v["z"]), (B["bath"]["x"], (DM["face"] + DM["t"], DM["face"] + DM["t"] + B["bath"]["l"])),
                                (B["toilet"]["x"], (DM["face"] + DM["t"] + 18, DM["face"] + DM["t"] + B["toilet"]["d"]))]
    elif floor == "ground":
        H_ = D.HALL; fp += [(H_["bench"]["x"], H_["bench"]["z"]), (H_["shoes"]["x"], H_["shoes"]["z"])]
    elif floor == "lower":
        t = D.WC["toilet"]; fp += [(t["x"], (BACK + 12, BACK + t["d"]))]
    rs = rooms(floor)
    for (x0, x1), (z0, z1) in fp:
        g = 6.0
        a0, a1, b0, b1 = x0 - g, x1 + g, z0 - g, z1 + g
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        r = next((r for r in rs if r["x0"] <= cx <= r["x1"] and r["z0"] <= cz <= r["z1"]), None)
        if r:                                                      # 29 Dec: not under the skirting or into the wall (a soft dark patch drawn forward over the skirting's foot, flickering as you move)
            m_ = SKIRT_T + 0.2
            a0, a1, b0, b1 = max(a0, r["x0"] + m_), min(a1, r["x1"] - m_), max(b0, r["z0"] + m_), min(b1, r["z1"] - m_)
        if a1 > a0 and b1 > b0:
            o.box("contact", a0, y, b0, a1, y + 0.3, b1)


SHADE_KINDS = {"furniture", "appliance"}


def merge_wall_planes(o):
    """27 Dec (N603): a wall drawn by two rooms' pieces, or split at a door's head, showed thin lines down and across its flat face (each
    piece's end shades as a corner). Plain paint pieces (no item) of one depth on one plane are made one: the union of their faces cut into
    the fewest slabs (a door's hole stays a hole; the same area is painted, only the joins between pieces go)."""
    bs, bt = o.boxes.get("paint"), o.bt.get("paint")
    if not bs:
        return
    groups, rest = {}, []
    for b, t in zip(bs, bt):
        if t != -1:
            rest.append((b, t)); continue
        if b[3] - b[0] <= 20 and b[3] - b[0] < b[5] - b[2]:        # a wall along z: its depth in x
            groups.setdefault((2, b[0], b[3]), []).append(b)
        elif b[5] - b[2] <= 20:                                      # a wall along x: its depth in z
            groups.setdefault((0, b[2], b[5]), []).append(b)
        else:
            rest.append((b, t))
    out = []
    for (ax, d0, d1), g in groups.items():
        if len(g) == 1:
            out.append(g[0]); continue
        us = sorted({v for b in g for v in (b[ax], b[ax + 3])}); ys = sorted({v for b in g for v in (b[1], b[4])})
        cov = [[any(b[ax] <= (us[i] + us[i + 1]) / 2 <= b[ax + 3] and b[1] <= (ys[j] + ys[j + 1]) / 2 <= b[4] for b in g) for j in range(len(ys) - 1)] for i in range(len(us) - 1)]
        runs = []                                                    # per column: its covered y runs (j0, j1)
        for i, col in enumerate(cov):
            r, j = [], 0
            while j < len(col):
                if col[j]:
                    k = j
                    while k + 1 < len(col) and col[k + 1]:
                        k += 1
                    r.append((j, k + 1)); j = k + 1
                else:
                    j += 1
            runs.append(r)
        open_ = {}                                                   # a run -> where it started, while the next column repeats it
        for i in range(len(us)):
            cur = set(runs[i]) if i < len(us) - 1 else set()
            for r in list(open_):
                if r not in cur:
                    i0 = open_.pop(r); out.append(_slab(ax, d0, d1, us[i0], us[i], ys[r[0]], ys[r[1]]))
            for r in cur:
                open_.setdefault(r, i)
    o.boxes["paint"] = [b for b, _ in rest] + [list(b) for b in out]
    o.bt["paint"] = [t for _, t in rest] + [-1] * len(out)


def _slab(ax, d0, d1, a0, a1, y0, y1):
    return [a0, y0, d0, a1, y1, d1] if ax == 0 else [d0, y0, a0, d1, y1, a1]


def piece_shade(o, floor):
    """V2.52 (REAL_PLAN R2, N8): where each standing piece meets the floor: its outline (each cluster of an item's shapes that touch, so
    two chairs are two) for the viewer's soft shade round its foot and up the wall beside it (20_go.js pieceShade), worked out once here
    so phones pay nothing. [tag, x0, z0, x1, z1, y0, h]: the tag so it moves with the piece when the client moves it."""
    fy, rects = FLOOR_Y[floor], {}
    def add(t, x0, y0, z0, x1, y1, z1, box=True):
        if t >= 0 and ITEMS.get(o.tags[t], {}).get("kind") in SHADE_KINDS:
            rects.setdefault(t, []).append([x0, y0, z0, x1, y1, z1, box])
    for m, boxes in o.boxes.items():
        if m != "contact" and m not in STRUCTURE:                    # not the secret room's earth or its pier
            for b, t in zip(boxes, o.bt.get(m, [])):
                add(t, *b)
    for L in o.lathes:
        (cx, y0, cz), r, h = L["c"], max(q[0] for q in L["p"]), max(q[1] for q in L["p"])
        add(L["t"], cx - r * L["s"][0], y0, cz - r * L["s"][1], cx + r * L["s"][0], y0 + h, cz + r * L["s"][1], bool(L.get("sq")))
    for P in o.prisms:
        us, vs = [q[0] for q in P["pts"]], [q[1] for q in P["pts"]]
        if P["axis"] == "y":
            add(P["t"], min(us), P["a"], min(vs), max(us), P["b"], max(vs), False)
        elif P["axis"] == "x":
            add(P["t"], P["a"], min(vs), min(us), P["b"], max(vs), max(us), False)
        else:
            add(P["t"], min(us), min(vs), P["a"], max(us), max(vs), P["b"], False)
    for part in o.parts.values():
        for m, boxes in part["out"].boxes.items():
            for b, t in zip(boxes, part["out"].bt.get(m, [])):
                add(t, *b)
    out = []
    for t, rs in rects.items():
        # the shade follows what stands on the floor, box by box: a box from the floor (a plinth, a carcass, a fridge) at least 10 cm
        # each way. A run of units round a corner was one rectangle (its bounding box out over the floor), a chair's star base a square
        # round its castors: pale squares with dark rims in every room. Round and star shapes (lathes, prisms) cast none of their own.
        foot = [r for r in rs if r[6] and r[1] - fy < 8 and min(r[3] - r[0], r[5] - r[2]) >= 10]
        groups = []                                                  # the boxes that touch (2 cm) are one piece
        for r in foot:
            r = [r[0], r[2], r[3], r[5], [r]]
            hit = [g for g in groups if r[0] <= g[2] + 2 and g[0] <= r[2] + 2 and r[1] <= g[3] + 2 and g[1] <= r[3] + 2]
            for g in hit:
                groups.remove(g); r = [min(r[0], g[0]), min(r[1], g[1]), max(r[2], g[2]), max(r[3], g[3]), r[4] + g[4]]
            groups.append(r)
        for x0, z0, x1, z1, bs in groups:
            xs, zs = sorted({v for b in bs for v in (b[0], b[3])}), sorted({v for b in bs for v in (b[2], b[5])})   # how much of its outline it fills
            cov = sum((xa - xb) * (za - zb) for xb, xa in zip(xs, xs[1:]) for zb, za in zip(zs, zs[1:])
                      if any(b[0] <= (xb + xa) / 2 <= b[3] and b[2] <= (zb + za) / 2 <= b[5] for b in bs))
            parts = [(x0, z0, x1, z1)] if cov >= 0.95 * (x1 - x0) * (z1 - z0) else [(b[0], b[2], b[3], b[5]) for b in bs]   # an L: each box its own
            for a0, c0, a1, c1 in parts:
                h = max(r[4] for r in rs if r[0] < a1 and a0 < r[3] and r[2] < c1 and c0 < r[5]) - fy
                if h >= 25:
                    out.append([t, round(a0, 1), round(c0, 1), round(a1, 1), round(c1, 1), round(fy, 1), round(h, 1)])
    o.shade = out


EDGE_M = {"paint", "brick", "party", "metro"}                       # the room's side of a wall
EDGE_W = dict(floor=22.0, ceil=20.0, corner=18.0)                   # how far each band fades (cm): up the wall, down it, out of a corner


def edge_shade(o, floor):
    """V3.63 (N112): the shade where a room's surfaces meet, on its walls: a band up each wall from the floor (on the skirting's face where
    there is one), down it from a flat ceiling, and up each corner where two walls meet, from the walls as built (so not across a door,
    a stairwell or a piece of the same room). The floor's and ceiling's own bands are houseShade's. [ax, ay, az, bx, by, bz, vx, vy, vz,
    w]: the dark line a to b, fading w cm along v (20_go.js edgeShade). The measured living room draws its own walls: none here."""
    fy, top, wl = FLOOR_Y[floor], FLOOR_Y[floor] + CEIL, stair_wells()
    kind = lambda t: ITEMS.get(o.tags[t], {}).get("kind") if t >= 0 else None
    walls = [b for m in EDGE_M for b, t in zip(o.boxes.get(m, []), o.bt.get(m, [])) if kind(t) in (None, "door", "window")]
    skirts = [b for b, t in zip(o.boxes.get("skirting", []), o.bt.get("skirting", [])) if b[4] - b[1] > 5]
    def union(iv):
        out = []
        for a, b, f in sorted(iv):
            if out and a <= out[-1][1] + 0.5: out[-1][1] = max(out[-1][1], b)
            else: out.append([a, b, f])
        return out
    def minus(iv, holes):
        for h0, h1 in holes:
            iv = [s for a, b, f in iv for s in ([a, min(b, h0), f], [max(a, h1), b, f]) if s[1] - s[0] > 2]
        return iv
    res = []
    for r in rooms(floor):
        if r["id"] in VOID or r["room"] == "living":
            continue
        x0, x1, z0, z1 = r["x0"], r["x1"], r["z0"], r["z1"]
        side = {}
        # (name, the face's index in a box, the room's edge, inward, the along indices, the room's span along it)
        for nm, fi, e, n, (ai, bi), (s0, s1) in (("x0", 3, x0, 1, (2, 5), (z0, z1)), ("x1", 0, x1, -1, (2, 5), (z0, z1)),
                                                  ("z0", 5, z0, 1, (0, 3), (x0, x1)), ("z1", 2, z1, -1, (0, 3), (x0, x1))):
            on = lambda b, lo=-1.6, hi=0.8: lo < (b[fi] - e) * n < hi and b[bi] > s0 + 0.5 and b[ai] < s1 - 0.5
            span = lambda b: [max(b[ai], s0), min(b[bi], s1), b[fi]]
            W = [b for b in walls if on(b)]
            low = union([span(b) for b in W if b[1] <= fy + 1 and b[4] >= fy + 20])
            hi_ = union([span(b) for b in W if b[4] >= top - 1 and b[1] <= top - 20])
            sk = union([span(b) for b in skirts if on(b, -1.6, 4) and b[1] <= fy + 1])
            wf = [h for h in wl["floor"] if abs(h[4] - fy) < 2]; wc = [h for h in wl["ceil"] if abs(h[4] - top) < 2]
            cut = lambda hs: [((h[2], h[3]) if fi in (0, 3) else (h[0], h[1])) for h in hs
                              if ((h[0] - 2 <= e <= h[1] + 2) if fi in (0, 3) else (h[2] - 2 <= e <= h[3] + 2))]
            low, hi_ = minus(low, cut(wf)), minus(hi_, cut(wc))
            side[nm] = dict(fi=fi, n=n, low=low, sk=sk, W=W, ai=ai, bi=bi)
            P = lambda u, y, f: [f + n * 0.3, y, u] if fi in (0, 3) else [u, y, f + n * 0.3]
            v = [n, 0, 0] if fi in (0, 3) else [0, 0, n]
            for a, b, f in minus(low, [(a, b) for a, b, _ in sk]):
                res.append(P(a, fy, f) + P(b, fy, f) + [0, 1, 0, EDGE_W["floor"]])
            for a, b, f in sk:                                        # on the skirting's face, over its height
                if any(a < q1 and q0 < b for q0, q1, _ in low):
                    res.append(P(a, fy, f) + P(b, fy, f) + [0, 1, 0, SKIRT_H - 2.5])
            for a, b, f in hi_:
                res.append(P(a, top, f) + P(b, top, f) + [0, -1, 0, EDGE_W["ceil"]])
        def reach(s, at):                                              # how high a side's wall stands unbroken at `at` along it
            y = fy
            for b in sorted((b for b in s["W"] if b[s["ai"]] <= at + 2 and b[s["bi"]] >= at - 2), key=lambda b: b[1]):
                if b[1] <= y + 1: y = max(y, b[4])
            return min(y, top)
        for xs, zs in (("x0", "z0"), ("x0", "z1"), ("x1", "z0"), ("x1", "z1")):
            A, B = side[xs], side[zs]                                  # A: the wall along z (x = const), B: along x
            cz, cx = (z0 if zs == "z0" else z1), (x0 if xs == "x0" else x1)
            ia, ib = [q for q in A["low"] if q[0] - 2 <= cz <= q[1] + 2], [q for q in B["low"] if q[0] - 2 <= cx <= q[1] + 2]
            if not ia or not ib:
                continue
            fa, fb = ia[0][2], ib[0][2]
            h = min(reach(A, cz), reach(B, cx))
            if h - fy < 60:
                continue
            res.append([fa + A["n"] * 0.3, fy, fb, fa + A["n"] * 0.3, h, fb, 0, 0, B["n"], EDGE_W["corner"]])   # on A, out from B
            res.append([fa, fy, fb + B["n"] * 0.3, fa, h, fb + B["n"] * 0.3, A["n"], 0, 0, EDGE_W["corner"]])   # on B, out from A
    o.edge = [[round(v, 1) for v in q] for q in res]


def radiator(o, axis, wall, out, a0, a1, y0, y1):
    """v69 (B5): a white steel panel radiator as the photos: a double panel with its fins on top, on two brackets, a valve each end.
    axis: the wall runs along x (a front or back wall at z=wall) or z (a side wall at x=wall); out: +1/-1, the room's side."""
    def put(m, p0, p1, d0, d1, ya, yb):                            # p along the wall, d out from it
        if axis == "x":
            o.box(m, p0, ya, wall + out * d0, p1, yb, wall + out * d1)
        else:
            o.box(m, wall + out * d0, ya, p0, wall + out * d1, yb, p1)
    put("woodwork", a0, a1, 3.0, 5.0, y0, y1)                          # the back panel, the convector fins, the front panel
    n = max(4, int((a1 - a0) / 3.0))
    for k in range(n):
        p = a0 + 1 + (a1 - a0 - 2) * k / n
        put("rib", p, p + 0.8, 5.0, 8.0, y0 + 3, y1 - 2)
    put("woodwork", a0, a1, 8.0, 10.0, y0, y1)
    for k in range(int((a1 - a0) / 4.5)):                          # the front panel's vertical pressings
        p = a0 + 2 + k * 4.5
        put("gap", p, p + 0.4, 10.0, 10.25, y0 + 2, y1 - 2)
    put("woodwork", a0 + 0.5, a1 - 0.5, 4.5, 9.5, y1, y1 + 0.6)       # the grille on top
    for p in (a0 - 4, a1 + 1):                                     # the valves
        put("chrome", p, p + 3, 5.0, 8.0, y0 - 6, y0 + 2)


def column_radiator(o, axis, wall, out, a0, a1, y0, y1):
    """N401, the client (16 Dec 2026): the bathroom's is a tall black radiator, 10 off the floor; 17 Dec: "mine have horizontal bars":
    two upright side columns, flat horizontal bars between them all the way up, on two brackets, a black valve under each column.
    axis, wall and out as radiator()."""
    def put(m, p0, p1, d0, d1, ya, yb):
        if axis == "x":
            o.box(m, p0, ya, wall + out * d0, p1, yb, wall + out * d1)
        else:
            o.box(m, wall + out * d0, ya, p0, wall + out * d1, yb, p1)
    for p in (a0, a1 - 4):                                         # the side columns
        put("black", p, p + 4, 3.0, 8.0, y0, y1)
    yy = y1 - 6                                                    # N490, her photos (24 Dec): the bars in groups of 4, 4 apart, a gap of 12 between groups, from the top down
    while yy > y0 + 2:
        for _ in range(4):
            if yy > y0 + 2:
                put("black", a0 + 4, a1 - 4, 4.0, 6.5, yy, yy + 2.0)
            yy -= 4.0
        yy -= 8.0
    for yy in (y0 + 20, y1 - 20):                                  # the brackets
        for p in (a0 + 1.5, a1 - 2.5):
            put("black", p, p + 1, 0.0, 3.0, yy, yy + 1.5)
    for p in (a0, a1 - 4):                                         # the valves
        put("black", p + 0.5, p + 3.5, 4.0, 7.0, y0 - 6, y0)


def thresholds(o, floor):
    """27 Nov 2026, the client: "also add boundaries to doorways to avoid the weird gaps in the floor": each room's floor stops at its
    own edge, so a doorway showed the slab between them. An oak bar across each inside doorway, one room's floor edge to the next."""
    y, rs = FLOOR_Y[floor], [r for r in rooms(floor) if r["room"] not in VOID]
    for d in doors(floor):
        if d["id"] in ("hall_porch", "store_w", "store_e"):             # the front door and the bin cupboards open outside
            continue
        a, b, L = d["a"], d["b"], d["line"]
        lo, hi = L - 6.0, L + 6.0                                    # E: half a wall each side where no room is near
        below = [] ; above = []
        for r in rs:
            p0, p1, q0, q1 = (r["z0"], r["z1"], r["x0"], r["x1"]) if d["axis"] == "x" else (r["x0"], r["x1"], r["z0"], r["z1"])
            if q1 <= a + 1 or q0 >= b - 1:
                continue
            if L - 20 <= p1 <= L + 1:
                below.append(p1)
            if L - 1 <= p0 <= L + 20:
                above.append(p0)
        if below:
            lo = min(lo, max(below))
        if above:
            hi = max(hi, min(above))
        name, room = DOOR_NAMES.get(d["id"], (d["id"], room_at(floor, (a + b) / 2, L) if d["axis"] == "x" else room_at(floor, L, (a + b) / 2)))
        o.item(f"{d['id']}.threshold", f"{name}'s threshold", room, kind="finish", src="E (a standard oak door bar)", measure=False)
        if d["axis"] == "x":
            o.box("oak", a, y - 1.5, lo - 0.5, b, y + 0.4, hi + 0.5)
        else:
            o.box("oak", lo - 0.5, y - 1.5, a, hi + 0.5, y + 0.4, b)
        o.end()


def radiators(o, floor):
    """N272 (the upgrade review: no radiators in the master, bedroom 2, the bathroom, the landing or the WC): estimated, each a Measure row
    (survey_data.RADIATORS)."""
    R, y = D.RADIATORS, FLOOR_Y[floor]
    rs = {r["id"]: r for r in rooms(floor)}
    if floor == "lower":
        return   # N653 (28 Dec: "take rad out of downstairs bathroom"): the WC's is out
    elif floor == "first":   # 27 Nov: none at the top of the stairs; one low at the back of the boiler cupboard
        want = (("master", "The master's radiator", "master", FRONT - 3, -1), ("bed2", "Bedroom 2's radiator", "bed2", rs["bed2"]["z1"], -1),
                ("airing", "The boiler cupboard radiator", "airing", rs["airing"]["x0"], 1),
                ("bathroom", "The bathroom radiator", "bathroom", rs["bathroom_1"]["z1"], -1))
    else:
        return
    for key, name, room, wall, out in want:
        r = R[key]; ax = r["axis"]; a0, a1 = r["x" if ax == "x" else "z"]
        o.item(f"{room}.radiator", name, room, kind="radiator", src=R["src"], data=("RADIATORS", key), axis=ax)
        (column_radiator if key == "bathroom" else radiator)(o, ax, wall, out, a0, a1, y + r["y"][0], y + r["y"][1])
        o.end()


def secret(o):
    """V1.26, the client's photos down the hatch: the secret room square, solid to the front, a brick pier off the middle of its back
    wall (behind the kitchen), a drain in its floor (survey_data.SECRET)."""
    S_, y = D.SECRET, FLOOR_Y["lower"]
    r = next(q for q in rooms("lower") if q["id"] == "secret")
    top = y + CEIL
    o.item("secret.walls", "Its bare brick", "secret", kind="decor", src="client's photos", measure=False)
    for xa, za, xb, zb in ((r["x0"] + 0.1, r["z0"] + 0.1, r["x0"] + 0.6, r["z1"] - 0.1), (r["x1"] - 0.6, r["z0"] + 0.1, r["x1"] - 0.1, r["z1"] - 0.1),
                           (r["x0"] + 0.6, r["z0"] + 0.1, r["x1"] - 0.6, r["z0"] + 0.6), (r["x0"] + 0.6, r["z1"] - 0.6, r["x1"] - 0.6, r["z1"] - 0.1)):
        o.box("brick_buff", xa, y + 0.1, za, xb, top - 0.1, zb)    # the photos' pale buff brick over the walls' plaster
    o.item("secret.pier", "The brick pier", "secret", src="client's photo + E", data=("SECRET", "pier"), axis="z")
    cx, w = (r["x0"] + r["x1"]) / 2, S_["pier"]["w"]
    o.box("brick_buff", cx - w / 2, y, r["z0"] + 0.6, cx + w / 2, top - 0.1, r["z0"] + S_["pier"]["d"])
    o.item("secret.drain", "The floor drain", "secret", src="client's photo + E", data=("SECRET", "drain"), measure=False)
    dx, dz, ds_ = S_["drain"]["x"], S_["drain"]["z"], S_["drain"]["s"]
    o.box("steel_dark", dx - ds_ / 2, y, dz - ds_ / 2, dx + ds_ / 2, y + 0.4, dz + ds_ / 2)
    for k in range(-2, 3):                                        # its grate's slots
        o.box("black", dx - ds_ / 2 + 2, y + 0.4, dz + k * 2.6 - 0.5, dx + ds_ / 2 - 2, y + 0.45, dz + k * 2.6 + 0.5)
    o.item("secret.fill", "Solid to the front", "secret", src="client (something blocks it)", measure=False)
    fr = max(q["z1"] for q in rooms("ground") if q["id"] == "garage")
    o.box("earth", r["x0"], y, r["z1"] + 5.1, r["x1"], top, fr)                  # behind its new front wall (5)
    o.end()


def garage_store(o):
    """N445: the office's old L desk in the garage's back corner on the alley side, and the garage's storage round it
    (survey_data.GARAGE): the boltless shelving down the hall wall, the pegboard over the desk, two ceiling racks. Every piece its own."""
    g = next(q for q in rooms("ground") if q["id"] == "garage")
    G, y0, top = D.GARAGE, D.LEVELS["garage"], FLOOR_Y["ground"] + CEIL
    k = G["desk"]; xw, zb, yt = g["x0"], max(g["z0"], k["z0"] - 1.3), y0 + k["h"]
    o.item("garage.ldesk", "The L desk (from the office)", "garage", src=k["src"], data=("GARAGE", "desk", "len"), axis="z")
    o.box("black", xw, yt - k["t"], zb, xw + k["d"], yt, zb + k["len"])                       # the long run, down the side wall
    o.box("black", xw + k["d"], yt - k["t"], zb, xw + k["ret"], yt, zb + k["d"])              # the return, along the back wall
    for lx, lz in ((xw + 3, zb + 3), (xw + k["d"] - 7, zb + k["len"] - 7), (xw + 3, zb + k["len"] - 7), (xw + k["ret"] - 7, zb + 3),
                   (xw + k["ret"] - 7, zb + k["d"] - 7)):
        o.box("steel_dark", lx, y0, lz, lx + 4, yt - k["t"], lz + 4)                           # its legs
    S, T = G["shelves"], G["tote"]
    x1 = g["x1"]
    for n in range(S["n"]):
        za = S["z0"] + n * S["w"]
        o.item(f"garage.shelf{n + 1}", f"Shelving unit {n + 1}", "garage", src=S["src"], data=("GARAGE", "shelves", "w"), axis="z")
        for px in (x1 - S["d"], x1 - 3.5):
            for pz in (za, za + S["w"] - 3.5):
                o.box("steel", px, y0, pz, px + 3.5, y0 + S["h"], pz + 3.5)                    # the uprights
        for t in range(S["tiers"]):
            yy = y0 + 4 + t * (S["h"] - 8) / (S["tiers"] - 1)
            o.box("chipboard", x1 - S["d"] + 1, yy, za + 1, x1 - 1, yy + 1.6, za + S["w"] - 1)
            if t < 3:
                for j in range(2):                                                            # two totes a tier
                    zc = za + 4 + j * (T["w"] + 2)
                    o.box("storebox", x1 - S["d"] + 2, yy + 1.6, zc, x1 - 2, yy + 1.6 + T["h"] - 3, zc + T["w"])
                    o.box("black", x1 - S["d"] + 1.5, yy + T["h"] - 1.4, zc - 0.5, x1 - 1.5, yy + T["h"], zc + T["w"] + 0.5)
    P = G["peg"]
    o.item("garage.peg", "The pegboard", "garage", src="E (120 × 60)", data=("GARAGE", "peg"), axis="z")
    o.box("pegboard", xw, y0 + P["y"][0], P["z"][0], xw + 1.5, y0 + P["y"][1], P["z"][1])
    R = G["racks"]
    for n, (za, zb2) in enumerate(R["z"]):
        o.item(f"garage.rack{n + 1}", f"Ceiling rack {n + 1}", "garage", src=R["src"], data=("GARAGE", "racks", "drop"), axis="x")
        yd = top - R["drop"]
        o.box("steel_dark", R["x"][0], yd, za, R["x"][1], yd + 2, zb2)                          # the deck
        for rx in (R["x"][0], R["x"][1] - 3):
            for rz in (za, zb2 - 3):
                o.box("steel_dark", rx, yd + 2, rz, rx + 3, top, rz + 3)                         # its hangers
        for j in range(2):                                                                    # two totes on it
            xa = R["x"][0] + 3 + j * 60
            o.box("storebox", xa, yd + 2, za + 1, xa + 56, yd + 2 + T["h"] - 3, zb2 - 1)
    o.end()


def garage_box(o):
    """V1.26, the client: the garage's back corner by the hall, "a bunch of chipboard covering the air vents" of the old warm-air heating: a
    hollow chipboard box floor to ceiling (survey_data.GARAGE_BOX); and the secret room's way in, a heavy steel access cover in the middle
    of the garage floor (survey_data.SECRET)."""
    g = next(q for q in rooms("ground") if q["id"] == "garage")
    B, y0, y1 = D.GARAGE_BOX, D.LEVELS["garage"], FLOOR_Y["ground"] + CEIL
    o.item("garage.box", "The chipboard box", "garage", src="client + E (39 deep)", data=("GARAGE_BOX", "d"), axis="x")
    zf, t = g["z0"] + B["d"], B["t"]
    # N198: built of sheets (lines drawn on two boxes before): the side's edge on the front's corner, three sheets across the front with a
    # 3 mm gap at each joint, each 244 tall (a sheet's length) and a strip cut to the ceiling over it
    xs = (B["x0"] + t, B["x0"] + 30, B["x0"] + 70, g["x1"])
    for ya, yb in ((y0, y0 + 243.85), (y0 + 244.15, y1)):
        o.box("chipboard", B["x0"], ya, g["z0"], B["x0"] + t, yb, zf)                          # its side
        for j in range(3):                                                                     # its front
            o.box("chipboard", xs[j] + 0.15 * (j > 0), ya, zf - t, xs[j + 1] - 0.15 * (j < 2), yb, zf)
    C = D.SECRET["cover"]
    o.item("garage.cover", "The access cover to the secret room", "garage", src="client + E (600 × 450)", measure=False)
    cx, cz = (g["x0"] + g["x1"]) / 2, (g["z0"] + g["z1"]) / 2
    o.box("steel_dark", cx - C["w"] / 2 - 3, y0, cz - C["d"] / 2 - 3, cx + C["w"] / 2 + 3, y0 + 0.6, cz + C["d"] / 2 + 3)   # its frame
    o.box("steel", cx - C["w"] / 2, y0 + 0.6, cz - C["d"] / 2, cx + C["w"] / 2, y0 + 0.9, cz + C["d"] / 2)                  # the plate
    for dx in (-C["w"] / 2 + 6, C["w"] / 2 - 10):                     # its two lifting keyholes
        o.box("black", cx + dx, y0 + 0.9, cz - 1, cx + dx + 4, y0 + 0.95, cz + 1)
    o.end()


def hall(o):
    """N385 (Emma, 13 Dec): the plan's hall. On the party wall the made-to-fit shoe bench and the BISSA shoe cabinet by the front door;
    a round black mirror over the radiator; three black frames down the stair box's side; the radiator and its switch as they are."""
    Hh, y = D.HALL, FLOOR_Y["ground"]
    xs = Gm.STAIR_X[0] - 2.2                                                   # the stair box's face, the hall's side
    o.item("hall.prints", "Three framed prints", "hall", kind="decor", src="IKEA RIBBA 40 × 50 (fit.SOURCES hallpieces)", data=("HALL", "prints"), axis="z")
    P = Hh["prints"]; n, w = P["n"], P["w"]; gap = (P["z"][1] - P["z"][0] - n * w) / (n - 1)
    for k in range(n):                                                         # a black frame, a white mount, a print in the hall's colours
        z0 = P["z"][0] + k * (w + gap); ya, yb = y + P["y"][0], y + P["y"][1]
        o.box("black", xs - 2.4, ya, z0, xs, yb, z0 + w)
        o.box("paper", xs - 2.7, ya + 2, z0 + 2, xs - 2.4, yb - 2, z0 + w - 2)
        o.box(("pnt_navy", "pnt_tan", "pnt_green")[k % 3], xs - 3.1, ya + 9, z0 + 8, xs - 2.7, yb - 9, z0 + w - 8)
    o.item("hall.mirror", "The round mirror", "hall", src="IKEA LINDBYN 60 Ø (fit.SOURCES hallpieces)", data=("HALL", "mirror"), axis="z")
    m = Hh["mirror"]; xw = D.WALL_HALL                                         # over the radiator, on the garage wall
    mz, my, r = (m["z"][0] + m["z"][1]) / 2, y + (m["y"][0] + m["y"][1]) / 2, (m["z"][1] - m["z"][0]) / 2
    o.tube("black", "x", xw, xw + 2.4, mz, my, r, 72)                          # the slim black frame
    o.tube("mirror", "x", xw + 2.4, xw + 2.6, mz, my, r - 1.6, 72)
    o.item("hall.bench", "The shoe bench", "hall", src="made to fit (E: 100 × 35 × 45; fit.SOURCES hallpieces)", data=("HALL", "bench"), axis="z")
    b = Hh["bench"]; bx0, bx1, bz0, bz1, h = b["x"][0], b["x"][1], b["z"][0], b["z"][1], b["h"]
    o.rbar("oak", "z", bz0, bz1, bx0, y + h - 3, bx1, y + h, 0.8)             # the oak top, its edges eased
    for z_ in (bz0, (bz0 + bz1) / 2 - 1, bz1 - 2):                             # three white sides
        o.box("skirting", bx0 + 1, y + 4, z_, bx1, y + h - 3, z_ + 2)
    o.box("skirting", bx0 + 1, y, bz0, bx1, y + 4, bz1)                        # its plinth
    o.box("skirting", bx0 + 1, y + 20, bz0 + 2, bx1, y + 22, bz1 - 2)          # the shelf
    for za, zb in ((bz0 + 2, (bz0 + bz1) / 2 - 1), ((bz0 + bz1) / 2 + 1, bz1 - 2)):
        o.box("rattan", bx0 + 3, y + 22, za + 2, bx1 - 3, y + 40, zb - 2)      # a basket each (shoes), trainers on the shelf under
        for k, sm in enumerate(("shoe_white", "shoe_black")):
            o.lathe(sm, (bx0 + bx1) / 2, y + 4, za + 11 + k * 18, [(0, 0), (4.4, 0), (4.6, 1.2), (4.4, 3.4), (3.4, 5.6), (1.8, 6.6), (0, 6.8)], 2.3, 1.0)
    o.rbar("check", "z", bz0 + b["perch"], bz1 - 1, bx0 + 1, y + h, bx1 - 1, y + h + 5, 2.0)   # the grey cushion; its first 30 bare oak
    o.item("hall.shoes", "The BISSA shoe cabinet", "hall", src="IKEA BISSA 49 × 28 × 93 (fit.SOURCES hallpieces)", data=("HALL", "shoes"), axis="z")
    c = Hh["shoes"]; cx0, cx1, cz0, cz1, ch = c["x"][0], c["x"][1], c["z"][0], c["z"][1], c["h"]
    o.box("skirting", cx0 + 2, y, cz0, cx1, y + ch, cz1)                       # white, on the floor by the front door, two tip-out doors
    for k in range(2):
        ya = y + 8 + k * (ch - 10) / 2
        o.box("skirting", cx0, ya + 1, cz0 + 0.5, cx0 + 2, ya + (ch - 10) / 2 - 1, cz1 - 0.5)
        o.box("black", cx0 - 0.8, ya + (ch - 10) / 2 - 8, (cz0 + cz1) / 2 - 6, cx0, ya + (ch - 10) / 2 - 6.5, (cz0 + cz1) / 2 + 6)   # its pull
    o.item("hall.radiator", "The hall radiator", "hall", kind="radiator", src="client's photo + E", data=("HALL", "radiator"), axis="z")
    r = Hh["radiator"]
    radiator(o, "z", D.WALL_HALL, 1, r["z"][0], r["z"][1], y + r["y"][0], y + r["y"][1])   # on the moved wall
    o.item("hall.switch", "The hall light switch", "hall", kind="switch", src="client v81", data=("HALL", "switch_z"), axis="z")
    sz = Hh["switch_z"]                                                        # its switch, between it and the tall rack
    o.box("fitting", D.WALL_HALL + 0.1, y + 123, sz, D.WALL_HALL + 0.9, y + 131.5, sz + 8.5)   # N643 (28 Dec, the client: "needs raising higher to not clip with the wall decor"): above the shaker panelling's top rail (it ends at 120), it sat across it at 117
    # the living room's door, its hall face (the viewer leaves the living room out of the hall's view: it's behind this door);
    # just proud of the living room's own leaf (z 40-44), so the two never share a face
    o.item("living_door", "The living room door", "hall", kind="door", src="M", axis="x", measure=False)
    ld = next(d for d in doors("ground") if d["id"] == "living_door"); hz = next(r["z0"] for r in rooms("ground") if r["id"] == "hall")
    # it opens, hinged at the breast's end (geometry.OVERDOOR's open_gap) into the living
    # room, about the room's own leaf's hinge (its room face, z RECESS_Z + 1), so the viewer turns that leaf with it
    p = o.part("door.living_door", (ld["a"], y, Gm.BREAST_D_WEST + 1.0), "y", 90.0, label=DOOR_NAMES["living_door"][0])
    p.box("door_leaf", ld["a"], y + 0.5, hz - 0.6, ld["b"], y + D.DOOR_H - 0.8, hz - 0.1)
    p.box("chrome", ld["b"] - 12, y + 100, hz - 0.1, ld["b"] - 3, y + 102, hz + 3.7)


def rring(x0, x1, y, z0, z1, r, k=5, m=0):
    """A loft's ring: a rectangle with round corners at height y. r: one radius, or the four corners' (x1z1, x0z1, x0z0, x1z0), each a
    radius or (along x, along z); k steps a corner, m more points along each side."""
    C = [c if isinstance(c, tuple) else (c, c) for c in (r if isinstance(r, list) else [r] * 4)]
    w, d = (x1 - x0) / 2 - 0.01, (z1 - z0) / 2 - 0.01; out = []
    for i, (cx, cz) in enumerate(((x1, z1), (x0, z1), (x0, z0), (x1, z0))):
        rx, rz = min(C[i][0], w), min(C[i][1], d); mx, mz = cx - rx * (1 if cx == x1 else -1), cz - rz * (1 if cz == z1 else -1)
        out += [(mx + rx * math.cos(math.pi / 2 * (i + j / k)), y, mz + rz * math.sin(math.pi / 2 * (i + j / k))) for j in range(k + 1)]
    if m:
        n, full = k + 1, []
        for i in range(4):
            a, b = out[i * n + k], out[(i + 1) * n % (4 * n)]; full += out[i * n:i * n + n]
            full += [tuple(a[q] + (b[q] - a[q]) * j / (m + 1) for q in range(3)) for j in range(1, m + 1)]
        out = full
    return out


def pan(o, m, cx, zb, y, prof, seat, h):
    """N694: a toilet's pan, seat and shut lid as moulded china: prof [(height, half width, back, front)] from the floor up, back and
    front from the wall zb; the seat's (half width, back, front), h its height."""
    def ring(yy, hw, a, b, back=4.0):                              # square-ish at the back, a long round at the front
        fr = (hw, min(hw * 1.25, (b - a) * 0.6)); return rring(cx - hw, cx + hw, y + yy, zb + a, zb + b, [fr, fr, min(back, hw * 0.6), min(back, hw * 0.6)], 8)
    t, w, a, b = prof[-1]
    o.loft(m, [ring(*q) for q in prof] + [ring(t + 0.6, w - 0.5, a + 0.5, b - 0.5), ring(t + 0.7, w - 2, a + 2, b - 2), ring(t + 0.7, w * 0.3, a + 14, b - 14)])
    w, a, b = seat; lid = lambda dy, i: ring(h + dy, w - i, a + i, b - i, 7.0)
    o.loft(m, [lid(0, 1.2), lid(0.2, 0.3), lid(0.9, 0), lid(1.6, 0.3), lid(1.8, 1.2)])                               # the seat
    o.loft(m, [lid(2.1, 1.0), lid(2.2, 0.2), lid(2.8, -0.2), lid(3.6, 0.2), lid(4.2, 1.2), lid(4.5, 3), lid(4.8, 7), lid(4.9, 13)])   # the lid, shut, a little crowned


def tank(o, m, x0, x1, z0, z1, y0, y1, taper, lid, r=3.5):
    """N694: a cistern: its sides leaning in to its foot by taper, the lid (its thickness) a little over it, its edges rounded."""
    f = lambda y, i, k=0: rring(x0 + i + k, x1 - i - k, y, z0 + max(0, i - 0.6) * 0.4, z1 - i - k * 0.6, [r, r, 0.6, 0.6], 4)
    o.loft(m, [f(y0, 4, taper), f(y0 + 0.5, 1.6, taper), f(y0 + 2, 0.8, taper), f(y1 - lid, 0.8)])
    o.loft(m, [f(y1 - lid, 0.6), f(y1 - lid + 0.3, 0), f(y1 - 1, 0), f(y1 - 0.3, 0.4), f(y1, 1.4), f(y1, 6)])


def wc(o):
    """v67: the WC as its photo: the yellow low-level cistern under the window and its flush pipe, the yellow pan, the small yellow basin on
    the wall to the right of the door with four white tiles over it, the roll holder, white pipes (survey_data.WC)."""
    W, y = D.WC, FLOOR_Y["lower"]
    zb = BACK + 0.3
    o.item("wc.pipebox", "The pipe box", "wc", kind="fixed", src="client (18 Dec: as the living room's)", measure=False)
    pb = W["pipe_box"]                                                                        # N478: the living room's box, below it
    o.box("paint", pb["x"][0], y, pb["z"][0], pb["x"][1], y + CEIL, pb["z"][1])
    o.end()
    o.item("wc.toilet", "The WC toilet", "wc", src="client's photo + E", data=("WC", "toilet"), axis="x")
    ring = lambda cx_, cy_, r_, n=20: [(cx_ + r_ * math.cos(i * 2 * math.pi / n), cy_ + r_ * math.sin(i * 2 * math.pi / n)) for i in range(n)]
    c = W["cistern"]; cx0, cx1, cy0, cy1, cz = c["x"][0], c["x"][1], y + c["y"][0], y + c["y"][1], zb + c["d"]
    tank(o, "primrose", cx0, cx1, zb, cz, cy0, cy1, 1.6, 3.4)                                  # N694: moulded, as the photo
    o.prism("chrome", "z", cz - 1.5, cz + 1.0, ring(cx1 - 5, cy1 - 7, 1.5, 12), sm=True)      # the lever's boss and its arm, out past the side
    o.rbar("chrome", "z", cz + 1.0, cz + 1.9, cx1 - 5.8, cy1 - 7.9, cx1 + 3, cy1 - 6.4, 0.7)
    o.prism("chrome", "z", cz - 1.5, cz - 0.4, ring(cx0 + 6, cy1 - 7, 1.5, 14), sm=True)      # the maker's badge on the other side
    t = W["toilet"]; tx = (t["x"][0] + t["x"][1]) / 2
    o.lathe("primrose", tx, y + 40, zb + 8, [(0, 0), (2, 0), (2, c["y"][0] - 40), (0, c["y"][0] - 40)])   # the flush pipe, round (N198)
    o.tube("primrose", "z", zb + 6, zb + 15, tx, y + 40, 2.6)                                  # and its rubber cone into the pan
    hw, d_ = (t["x"][1] - t["x"][0]) / 2, t["d"]                                               # 16 Dec: a real low-level pan (N694: moulded): a narrow pedestal, the bowl flaring over it
    pan(o, "primrose", tx, zb, y, [(0, 9.5, 15, 46), (1.5, 9.4, 15, 46), (4, 7.4, 17, 43.5), (12, 6.6, 18, 42), (18, 7, 17, 43), (23, 9, 14, 47), (28, 12.6, 12, 52.5),
                                   (33, 15.6, 11, 56.5), (37, 17, 10.5, 58.5), (39, 17.3, 10.5, 59)], (hw, 17, d_), 40)
    o.tube("primrose", "z", zb + 0.3, zb + 16, tx, y + 19, 5.2, 14)                           # the outlet into the wall
    for sx in (-1, 1):                                                                        # the lid's hinges on the deck
        o.rbar("primrose", "x", tx + sx * 7 - 2, tx + sx * 7 + 2, zb + 14.5, y + 39.4, zb + 18, y + 43.6, 1.2)
    xe = 374.6 + 0.3                                                                          # the east wall's face
    o.item("wc.basin", "The small basin", "wc", src="client's photo + E", data=("WC", "basin"), axis="z")
    bs = W["basin"]; z0, z1 = bs["z"]; d, rim = bs["d"], y + bs["rim"]
    # 16 Dec 2026, the client: "the more rectangular sink" (N694: moulded as the photo): square-cut, its front a little bowed, the
    # underside sloping back to the wall, a tap ledge along the wall, the bowl's floor falling to the waste
    bc = (z0 + z1) / 2
    def br(yy, e, dep, back=0.0, r=2.5):                                                     # a ring: e in from each end, dep out from the wall, bowed 1.5 at the middle
        R = rring(0, 1, yy, z0 + e, z1 - e, [(r / d, r), (0.05, 0.4) if not back else (r / d, r), (0.05, 0.4) if not back else (r / d, r), (r / d, r)], 5, 5)
        return [(xe + back + q * (dep - back - 1.5 * ((zz - bc) / (bc - z0)) ** 2 * q), yy, zz) for q, _, zz in R]
    o.loft("primrose", [br(rim - 17, 3, 7), br(rim - 16.6, 2, 8.5), br(rim - 11, 0.8, d - 2.2), br(rim - 9.6, 0.4, d - 0.8), br(rim - 7, 0, d), br(rim - 1, 0, d), br(rim - 0.3, 0.3, d - 0.3),
                        br(rim, 1, d - 1), br(rim, 2.2, d - 2, 6.4, 4), br(rim - 0.4, 2.8, d - 2.6, 6.9, 4), br(rim - 5, 4, d - 3.6, 7.6, 4), br(rim - 7.4, 5.5, d - 4.6, 8.4, 4),
                        br(rim - 8.4, 8.5, d - 6, 9.6, 3), br(rim - 8.8, 17, d - 8, 11, 1)])
    o.lathe("chrome", xe + 12.3, rim - 8.8, bc, [(0, 0.3), (1.2, 0.3), (1.5, 0.6), (2.1, 0.5), (2.2, 0)][::-1])   # the waste
    o.tube("chrome", "x", xe + 6.6, xe + 7.5, bc, rim - 3, 1.3, 12); o.tube("black", "x", xe + 7.3, xe + 7.6, bc, rim - 3, 0.8, 10)   # the overflow
    o.lathe("primrose", xe + 3.2, rim - 0.1, z0 + 8, [(2.1, 0), (2.1, 0.4), (1.6, 0.8), (0, 0.9)])   # the spare tap hole's cover
    o.lathe("chrome", xe + 3.2, rim, z1 - 8, [(1.8, 0), (1.8, 0.5), (1.2, 1), (1.1, 5), (1.5, 5.4), (1.5, 6.4), (0.7, 6.9), (0.6, 8), (0, 8)])   # a pillar tap at the door end
    o.rbar("chrome", "x", xe + 3.2, xe + 9.6, z1 - 8.8, rim + 3, z1 - 7.2, rim + 4.6, 0.7)      # its spout, turned down at the end
    o.lathe("chrome", xe + 9, rim + 1.6, z1 - 8, [(0, 0), (0.8, 0), (0.8, 2.4), (0, 2.4)])
    for ax in ("x", "z"):                                                                     # its cross head
        c_ = (xe + 3.2) if ax == "x" else (z1 - 8)
        o.tube("chrome", ax, c_ - 2.3, c_ + 2.3, *((z1 - 8, rim + 8) if ax == "x" else (xe + 3.2, rim + 8)), 0.45, 8)
    o.item("wc.tiles", "The tiles over the basin", "wc", kind="finish", src="client's photo", measure=False)
    tl = W["tiles"]                                                                           # N183: one panel, its 15 × 15 grid drawn from its corner (20_go.js worldUV)
    o.box("tile_w", xe - 0.2, y + tl["y"][0], z0, xe + 0.6, y + tl["y"][1], z1)                  # 29 Dec: exactly the basin's width, whatever it is
    o.item("wc.mirror", "The mirror over the basin", "wc", kind="decor", src="design (16 Dec: the client, free to redesign) + E", measure=False)
    mr = dict(W["mirror"], z=(bc - W["mirror"]["w"] / 2, bc + W["mirror"]["w"] / 2))          # a slim chrome-framed mirror over the tiles, centred on the basin
    o.box("chrome", xe, y + mr["y"][0], mr["z"][0], xe + 1.6, y + mr["y"][1], mr["z"][1])
    o.box("mirror", xe + 1.6, y + mr["y"][0] + 1.2, mr["z"][0] + 1.2, xe + 2.0, y + mr["y"][1] - 1.2, mr["z"][1] - 1.2)
    ra, rb = W["roll"]                                                                        # in the back corner, over the pipe
    o.box("chrome", xe, y + 92, ra, xe + 7, y + 94, rb)                                       # the roll holder
    o.prism("paper", "z", ra + 4, rb - 4, ring(xe + 5.8, y + 86.5, 5.5))                      # a roll, round, under its bar
    o.item("wc.pipes", "The pipes", "wc", kind="fitting", src="client's photo", measure=False)
    o.prism("upvc", "x", 374.6 + 1, WIDTH - 1, [(zb + 1.5 + 1.6 * math.cos(i * math.pi / 6), y + 61.5 + 1.6 * math.sin(i * math.pi / 6)) for i in range(12)])   # the white pipes (V2.22: round)
    o.lathe("upvc", W["riser_x"], y + 60, zb + 1.5, [(0, 0), (1.6, 0), (1.6, CEIL - 60), (0, CEIL - 60)])   # up inside the pipe box (N478)
    o.item("wc.basin", "The small basin", "wc")                                               # N225: its trap goes with it (a swap took the basin and left it)
    o.lathe("upvc", xe + 9, rim - 34, bc, [(0, 0), (2.6, 0), (2.8, 0.4), (2.8, 9), (2, 9.6), (1.6, 10), (1.6, 18), (0, 18)])   # N198: the basin's bottle trap to the wall (white plastic, the photo)
    o.tube("upvc", "x", xe, xe + 9, bc, rim - 27, 1.6, 12)
    # the black pedal bin and the toilet brush in the corner by the basin's wall, a black mat round the pan
    o.item("wc.bin", "The pedal bin and brush", "wc", kind="decor", src="client's photo (30 Oct) + E (a 3 L pedal bin)", measure=False)
    bx_, bz_ = W["pipe_box"]["x"][0] + 10, W["pipe_box"]["z"][1] + 12                         # N478: by the pipe box's face
    o.lathe("bin", bx_, y, bz_, [(0, 0), (8, 0), (8.5, 24), (8.5, 25.5), (0, 26)])
    o.box("black", bx_ - 2, y + 0.5, bz_ + 8.5, bx_ + 2, y + 2, bz_ + 11.5)                     # its pedal
    o.lathe("black", bx_ + 4, y, bz_ + 23, [(0, 0), (4.5, 0), (4.5, 12), (4.0, 12.5), (0, 12.5)])   # the brush's holder
    o.lathe("black", bx_ + 4, y + 12.5, bz_ + 23, [(0, 0), (0.7, 0), (0.7, 26), (0, 26)])          # and its handle
    o.item("wc.mat", "The pedestal mat", "wc", kind="decor", src="client's photo (30 Oct) + E (50 × 50, cut round the pan's foot, N770)", measure=False, on="wc.toilet")
    # N770 (28 Dec, the client: "make the downstairs bathroom mat fit round the toilet better"): 50 × 50, its cut-out the pan's own foot
    # (pan(): 9.5 each side, 15 to 46 off the wall, its front a half round 9.5 × 11.9) a finger (1) clear all round, from the back edge
    q = lambda cx_, cz_, a0, r_=4: [(cx_ + r_ * math.cos(math.radians(a0 + 15 * k)), cz_ + r_ * math.sin(math.radians(a0 + 15 * k))) for k in range(7)]
    hc, zs, zf = 10.5, zb + 34.1, zb + 47.0                                                    # the cut-out's half width, where its round starts, its front
    m0, m1 = zb + 15, zb + 65                                                                  # the mat's back (level with the pan's back) and front edges
    o.prism("bathmat", "y", y + 0.1, y + 1.3, q(tx + 21, m1 - 4, 0) + q(tx - 21, m1 - 4, 90) + q(tx - 21, m0 + 4, 180) + q(tx - hc - 1.5, m0 + 1.5, 270, 1.5)
            + [(tx - hc, zs)] + [(tx - hc * math.cos(math.radians(10 * k)), zs + (zf - zs) * math.sin(math.radians(10 * k))) for k in range(1, 18)] + [(tx + hc, zs)]
            + q(tx + hc + 1.5, m0 + 1.5, 180, 1.5) + q(tx + 21, m0 + 4, 270))   # one piece, its mouth's corners softened


def stair_wall(o):
    """V2.0, the client: "the transition from first floor wall and living room wall are the same, it looks like a clean cut off line. we
    will paint the wall up the stairs there the same colour so need smooth connection": the party wall beside the stairs, from the living
    room's ceiling up to the first floor's, from the bathroom's wall over the stairs to the landing's corner, in the living room's stair
    wall paint (the 3D gives it that wall's own material, so Look's colour follows up the stairs)."""
    fs = next(r for r in rooms("first") if r["id"] == "first_stairs")
    top = next(r for r in rooms("first") if r["id"] == "landing_top")
    fl, rz = living_shell()["flight"], Gm.BREAST_D_WEST                  # past the room's back wall only above the treads (the hall runs on under them)
    yl = lambda z: FLOOR_Y["ground"] + fl["r"] * ((z - fl["z0"]) / fl["g"] + 1) - 25
    y1, yc, yf = FLOOR_Y["first"] + CEIL, FLOOR_Y["ground"] + Gm.CEIL, FLOOR_Y["first"]
    o.item("landing.stair_wall", "The stair wall (the living room's paint)", "landing", kind="finish", src="client (5 Nov: one colour up the stairs)", axis="z")
    rz -= 4; yc -= 4                                                           # runs 4 into the room's own wall (same plane, the paint wins): no crack along their seam (N611: and down)
    o.prism("stairpaint", "x", WIDTH - 0.3, WIDTH, [(fs["z0"], yc), (rz, yc), (rz, yl(rz)), (fs["z1"], yl(fs["z1"])), (fs["z1"], yf),
                                                     (top["z1"], yf), (top["z1"], y1), (fs["z0"], y1)])


FANLIGHT_DOORS = ("bath_door", "bed3_door")                          # a glazed fanlight over each (the client's photos, v78)


def landing(o):
    """v67: the landing as its photos: the white post-and-rail balustrade along the stairwell, the loft hatch, a smoke alarm, the
    bathroom door's fanlight."""
    L, y = D.LANDING, FLOOR_Y["first"]
    fs = next(r for r in rooms("first") if r["id"] == "first_stairs")
    x0, x1 = L["rail_x"]; h = L["rail_h"]
    za = max(fs["z0"], next(r for r in rooms("first") if r["id"] == "landing")["z0"])        # from the short wall by the bathroom door
    o.item("landing.banister", "The banister", "landing", kind="fitting", src="client's photos + E", data=("LANDING", "rail_x"), axis="z")
    for zz in (za, (za + fs["z1"]) / 2 - 4, fs["z1"] - 8):                                     # the posts, 8 square, flat-topped (V2.24, the client:
        o.box("newel", x0 - 2, y, zz, x1 + 1, y + h + 8, zz + 8)                              # "square bannister posts not circle tops"; the photos)
    o.box("rail_white", x0 - 1, y + h - 7, za, x1 + 0.5, y + h, fs["z1"])                   # the top rail (rounded), two rails under it
    for yy in (35.0, 62.0):
        o.box("rail_white", x0, y + yy, za, x1 - 1, y + yy + 9, fs["z1"])
    o.box("rail_white", x0, y, za, x1 - 1, y + 9, fs["z1"])                                   # its foot
    # the side of the short wall by the bathroom door (in line with the door, the banister ends at it), back to the bathroom's wall
    # over the stairs (the stairwell opens a little further back than the landing, for the headroom)
    o.end()
    bt = next(r for r in rooms("first") if r["id"] == "bathroom")
    o.box("paint", bt["x1"], y - SLAB, fs["z0"], bt["x1"] + (za - bt["z1"]) / 2, y + CEIL, za)   # 27 Nov: its whole depth (one face)
    o.item("landing.hatch", "The loft hatch", "landing", kind="fitting", src="client's photos + E", data=("LANDING", "hatch"), axis="x")
    hx, hz = L["hatch"]["x"], L["hatch"]["z"]; yc = y + CEIL                                  # the loft hatch
    # 16 Dec, Emma: "top floor ceiling not appearing as one ceiling with the hatch, multiple colours": its trim and lid painted as the
    # ceiling (they were the woodwork's, warm under the bulb), a shadow line round the lid
    o.box("ceiling", hx[0] - 4, yc - 1.5, hz[0] - 4, hx[1] + 4, yc - 0.3, hz[1] + 4)
    o.box("ceiling", hx[0] + 0.4, yc - 2.2, hz[0] + 0.4, hx[1] - 0.4, yc - 1.5, hz[1] - 0.4)
    o.box("gap", hx[0], yc - 1.6, hz[0], hx[1], yc - 1.5, hz[1])
    o.item("landing.smoke", "The smoke alarm", "landing", kind="fitting", src="E", measure=False)
    o.box("upvc", 330, yc - 4, 60, 342, yc - 0.3, 72)                                          # the smoke alarm
    # the fanlights' glass and frames are drawn with the walls (first_walls → _fanlight)



# N481: UK beer and pale ale, a bottle each (glass, label): the shelf over the landing's three doors
BEERS = [   # glass, body label, neck label, cap, shape: UK beer and pale ale in 330 ml bottles, their labels' colours (E, from the brands' bottles)
    ("btl_brown", "black", "pnt_red", "brass", "long"),       # Hobgoblin
    ("btl_brown", "pnt_navy", "paper", "steel", "long"),      # Doom Bar
    ("btl_brown", "pnt_navy", "pnt_navy", "steel", "long"),   # Punk IPA
    ("btl_brown", "pnt_red", "pnt_red", "brass", "long"),     # London Pride
    ("btl_amber", "pnt_tan", "pnt_red", "brass", "stub"),     # Old Speckled Hen
    ("btl_brown", "paper", "pnt_tan", "brass", "long"),       # Landlord
    ("btl_green", "pnt_green", "brass", "brass", "long"),     # a green-glass pale ale
    ("btl_brown", "pnt_beige", "pnt_navy", "steel", "stub"),  # Jaipur
    ("btl_brown", "paper", "pnt_red", "steel", "long"),       # Ghost Ship
    ("btl_brown", "pnt_red", "pnt_navy", "brass", "long"),    # Spitfire
    ("btl_amber", "pnt_navy", "brass", "brass", "stub"),      # a brown ale
    ("btl_brown", "pnt_tan", "black", "steel", "long")]       # Bombardier
# their glass turned (r, h), 330 ml: a longneck 22 tall, 6.2 across; a stubby 19, 6.6 across (heel, body, shoulder, neck, lip)
BOTTLE = dict(long=dict(p=[(0, 0), (2.6, 0), (3.0, 0.2), (3.1, 0.8), (3.1, 13.2), (3.0, 14.2), (2.7, 15.3), (2.2, 16.6), (1.65, 17.9),
                           (1.38, 19.2), (1.32, 21.2), (1.52, 21.4), (1.52, 21.9), (0, 21.9)], lab=(3.0, 10.6), neck=(19.2, 21.0, 1.42)),
              stub=dict(p=[(0, 0), (2.9, 0), (3.25, 0.2), (3.3, 0.8), (3.3, 10.6), (3.15, 11.8), (2.7, 13.2), (2.0, 14.6), (1.5, 15.8),
                           (1.38, 16.6), (1.34, 18.3), (1.52, 18.5), (1.52, 19.0), (0, 19.0)], lab=(2.6, 9.2), neck=(16.4, 18.0, 1.44)))


def landing_beer(o):
    """N481 (the client, 18 Dec 2026): an oak shelf over bedroom 2's, the airing cupboard's and bedroom 1's doors with UK beer and pale ale
    on it, one piece `kopt.landing.beer.shelf`, hidden by the page till picked (22_kitopts.js). survey_data.LANDING_OPTS["beer"].
    18 Dec, the client: "make the beer shelf cover that whole wall and bottles look more realistic. make sure shelf brackets dont clip
    through door frames": the whole wall (the bathroom's glass frame to the office's), a floating shelf (hidden fixings, the frames fill
    the wall under it, so no bracket can clear them) just over the doors' caps; turned bottles with a heel, shoulder, lip, crown cap and labels."""
    B, y = D.LANDING_OPTS["beer"], FLOOR_Y["first"]
    xw, (za, zb), yt, d, t = B["x"], B["z"], y + B["y"], B["d"], B["t"]
    o.item("kopt.landing.beer.shelf", "A beer shelf along the landing wall", "landing", kind="decor", src=D.LANDING_OPTS["src"] + " (N481)", data=("LANDING_OPTS", "beer"), axis="z", measure=False)
    o.box("oak", xw, yt - t, za, xw + d, yt, zb)
    n = int((zb - za - 4) // B["pitch"]); gap = (zb - za - 4) / n
    for i in range(n):
        g, lab, nk, cap, sh = BEERS[(i * 5) % len(BEERS)]; S = BOTTLE[sh]
        z = za + 2 + gap * (i + 0.5); x = xw + d / 2 + (1.3 if i % 2 else -1.3)
        top = S["p"][-1][1]
        o.lathe(g, x, yt, z, S["p"])                                                            # the glass
        r = max(r_ for r_, h_ in S["p"]) + 0.04                                                 # on the body
        o.lathe(lab, x, yt + S["lab"][0], z, [(0, 0), (r, 0), (r, S["lab"][1] - S["lab"][0]), (0, S["lab"][1] - S["lab"][0])])   # its label
        a_, b_, rn = S["neck"]
        o.lathe(nk, x, yt + a_, z, [(0, 0), (rn, 0), (rn, b_ - a_), (0, b_ - a_)])               # the neck's label or foil
        o.lathe(cap, x, yt + top - 0.25, z, [(0, 0), (1.62, 0), (1.62, 0.55), (1.45, 0.75), (0, 0.75)])   # the crown cap


def landing_boxes(o):
    """N593: the same floating shelf over the three doors as the beer shelf, but for storage: lidded boxes for spare bedding, towels and
    bags, `kopt.landing.beer.boxes`, hidden till picked (22_kitopts.js slot 134). Same wall, shelf and height as survey_data.LANDING_OPTS["beer"]."""
    B, y = D.LANDING_OPTS["beer"], FLOOR_Y["first"]
    xw, (za, zb), yt, d, t = B["x"], B["z"], y + B["y"], B["d"], B["t"]
    o.item("kopt.landing.beer.boxes", "Lidded storage boxes over the doors", "landing", kind="decor", src=D.LANDING_OPTS["src"] + " (N593)", data=("LANDING_OPTS", "beer"), axis="z", measure=False)
    o.box("oak", xw, yt - t, za, xw + d, yt, zb)
    n = 7; gap = (zb - za - 6) / n
    for i in range(n):
        z0 = za + 3 + gap * i + 1.5; z1 = za + 3 + gap * (i + 1) - 1.5; m = ("storebox", "rattan")[i % 2]
        o.box(m, xw + 1, yt, z0, xw + d - 1, yt + 26, z1)                                       # the box
        o.box("pc_white" if i % 2 == 0 else "oak", xw + 0.6, yt + 26, z0 - 0.4, xw + d - 0.6, yt + 28, z1 + 0.4)   # its lid


def bed1_small(o):
    """N483 (the client, 18 Dec 2026): bedroom 1's small-space storage, wall-hung on the head wall (x 0), pieces `kopt.bed1.small.*`, hidden
    till picked (22_kitopts.js). survey_data.BED1_SMALL."""
    Q, y, src = D.BED1_SMALL, FLOOR_Y["first"], D.BED1_SMALL["src"]
    s_ = Q["over_sides"]
    o.item("kopt.bed1.small.sides", "A shelf over each bedside", "master", src=src, axis="x", measure=False)
    for za, zb in s_["z"]:
        _shelf_x(o, 0.0, 1, y + s_["y"], za, zb, s_["d"], s_["t"], brackets=False)
        _books_on_x(o, 0.0, 1, y + s_["y"], za + 3, 6)
    h_ = Q["high"]; za, zb = h_["z"]
    o.item("kopt.bed1.small.high", "A high shelf for bags and boxes", "master", src=src, axis="x", measure=False)
    _shelf_x(o, 0.0, 1, y + h_["y"], za, zb, h_["d"], h_["t"])
    _boxes_on_x(o, 0.0, 1, y + h_["y"], za, zb, h_["d"], ("storebox", "rattan"))


def bed1_screen(o):
    """N482 (the client, 18 Dec 2026): bedroom 1's pull-down projector screen on the wall facing the bed, in front of any shelves, and the
    projector over the bed's head (a shelf, or hung on a drop), each its own piece `kopt.bed1.screen.*`, `kopt.bed1.proj.*`.
    survey_data.PROJ_OPTS. N509: their walls run along z, so Edit's "along the wall" is left and right."""
    P, y = D.PROJ_OPTS, FLOOR_Y["first"]
    S = P["screen"]; xs, (za, zb), yt, r = S["x"], S["z"], y + S["top"], S["case_r"]
    o.item("kopt.bed1.screen.pull", "A pull-down projector screen", "master", src=P["src"], axis="z", measure=False)
    o.tube("rail_white", "z", za - 2, zb + 2, xs, yt, r, 12)                                   # the case
    # N535 (the client: "make it possible to pull down and put up"): the cloth rolls up into the case from its top, its bar riding up
    # with it to just under the case (a part, so Edit's move or resize carries it); a tap's card pulls it down or rolls it up
    yf = yt - S["drop"] - S["w"]
    cloth = o.part("bed1_screen", (xs, yt - r, (za + zb) / 2), "roll", 0, label="The projector screen")
    cloth.box("black", xs - 0.5, yt - S["drop"], za, xs + 0.1, yt - 1, zb)                      # the black drop
    cloth.box("paper", xs - 0.5, yf, za, xs + 0.1, yt - S["drop"], zb)                          # the fabric, pulled down
    bar = cloth.part("bed1_screen_bar", (xs, yf, (za + zb) / 2), "keep", 0)
    bar.box("black", xs - 0.8, yf - 1.5, za, xs + 0.4, yf, zb)                                  # the bar at its foot
    bar.box("black", xs - 0.3, yf - 14, zb - 6, xs + 0.1, yf - 1.5, zb - 5.5)                    # its pull cord
    zc = (za + zb) / 2
    Q = P["proj"]; zc0 = zc - Q["w"] / 2; zc1 = zc + Q["w"] / 2
    sh = P["shelf"]; (sa, sb) = sh["z"]; ys = y + sh["y"]
    o.item("kopt.bed1.proj.shelf", "A projector on a shelf over the bed", "master", src=P["src"], axis="z", measure=False)
    o.box("oak", sh["x"], ys - sh["t"] - 1.5, sa, sh["x"] + sh["d"], ys, sb)                    # N510: floating (hidden fixings), over any cupboards
    px = sh["x"] + 5
    o.box("pc_white", px, ys, zc0, px + Q["d"], ys + Q["h"], zc1)
    o.box("black", px + Q["d"], ys + 2.5, zc - 3.5, px + Q["d"] + 1.2, ys + 7.5, zc + 3.5)      # the lens, towards the screen
    H = P["hang"]; hx, hy = H["x"], y + H["y"]
    o.item("kopt.bed1.proj.hang", "A projector hung over the bed", "master", src=P["src"], axis="z", measure=False)
    o.tube("black", "y", hy + Q["h"], y + CEIL, hx + Q["d"] / 2, zc, 1.1, 8)                  # the drop pole to the ceiling
    o.box("black", hx + Q["d"] / 2 - 6, y + CEIL - 1.0, zc - 6, hx + Q["d"] / 2 + 6, y + CEIL, zc + 6)   # its ceiling plate
    o.box("black", hx + Q["d"] / 2 - 5, hy + Q["h"], zc - 5, hx + Q["d"] / 2 + 5, hy + Q["h"] + 1.2, zc + 5)
    o.box("pc_white", hx, hy, zc0, hx + Q["d"], hy + Q["h"], zc1)
    o.box("black", hx + Q["d"], hy + 2.5, zc - 3.5, hx + Q["d"] + 1.2, hy + 7.5, zc + 3.5)


def landing_options(o):
    """N470 (the client, 17 Dec 2026): the top floor's landing and stair walls designed, each choice its own piece `kopt.landing.*`,
    hidden by the page till picked (22_kitopts.js), the bare walls staying the plan. survey_data.LANDING_OPTS."""
    Q, y, src = D.LANDING_OPTS, FLOOR_Y["first"], D.LANDING_OPTS["src"]
    rs = {r["id"]: r for r in rooms("first")}
    top, fs = rs["landing_top"], rs["first_stairs"]
    xp, ze, zw = WIDTH - 0.3, top["z1"], fs["z0"]                     # the stair wall's paint face, the wall ahead, the wall over the stairwell
    xc = (top["x0"] + top["x1"]) / 2
    fl = living_shell()["flight"]                                       # the flight's nosing line
    nose = lambda z: FLOOR_Y["ground"] + fl["r"] * ((z - fl["z0"]) / fl["g"] + 1)
    # the mirror on the right at the top (18 Dec, "bigger upstairs mirror"): NISSEDAL 65 x 150 the wall's width, white or black, its foot
    # 40 up; or HOVET 78 x 196, nearly floor to ceiling, past the top step (the gallery and ledges stop short of it)
    for key, c, mat in (("mirror", "white", "rail_white"), ("mirror", "black", "black"), ("tall", "tall", "black")):
        m = Q[key]; (za, zb), ya, yb = m["z"], y + m["y"], y + m["y"] + m["h"]
        o.item(f"kopt.landing.mirror.{c}", "A tall mirror, floor to ceiling" if c == "tall" else f"A long mirror, {c} frame", "landing", kind="decor", src=src, data=("LANDING_OPTS", key), axis="z", measure=False)
        o.box(mat, xp - m["t"], ya, za, xp, yb, zb)                                         # the frame
        o.box("mirror", xp - m["t"] - 0.2, ya + 3, za + 3, xp - m["t"], yb - 3, zb - 3)    # the glass
    # the wall ahead at the top: a Shaker peg rail with a shelf over it (tomorrow's outfit, a bag), or a big print
    P = Q["pegs"]; (xa, xb) = P["x"]; sh = P["shelf"]
    o.item("kopt.landing.ahead.pegs", "A peg rail and shelf", "landing", kind="decor", src=src + " + E (a 70 cm Shaker rail, five pegs)", data=("LANDING_OPTS", "pegs"), axis="x", measure=False)
    o.box("oak", xa, y + P["y"] - 4.5, ze - 1.8, xb, y + P["y"] + 4.5, ze)
    for k in range(P["n"]):
        px = xa + (k + 0.5) * (xb - xa) / P["n"]
        o.tube("oak", "z", ze - 9, ze - 1.8, px, y + P["y"], 1.1, 10)
        o.tube("oak", "z", ze - 9.6, ze - 9, px, y + P["y"], 1.6, 10)
    o.box("oak", xa, y + sh["y"], ze - sh["d"], xb, y + sh["y"] + sh["t"], ze)
    for bx in (xa + 6, xb - 8):                                                              # its two black brackets
        o.box("black", bx, y + sh["y"] - 12, ze - sh["d"] + 3, bx + 2, y + sh["y"], ze)
    o.item("kopt.landing.ahead.boxes", "Three display boxes ahead", "landing", kind="decor", src=src + " + E (oak box shelves 30 x 30 x 15)", axis="x", measure=False)
    for bx, by in ((xc - 36, 115.0), (xc + 6, 150.0), (xc - 22, 188.0)):                       # 18 Dec: staggered oak boxes for plants, a candle, a photo
        y0, y1 = y + by, y + by + 30
        for a, b, c, d_ in ((bx, bx + 30, y0, y0 + 1.8), (bx, bx + 30, y1 - 1.8, y1), (bx, bx + 1.8, y0, y1), (bx + 28.2, bx + 30, y0, y1)):
            o.box("oak", a, c, ze - 15, b, d_, ze)
        o.box("pnt_green", bx + 9, y0 + 1.8, ze - 11, bx + 21, y0 + 13, ze - 3)               # something on each (E)
    a_ = Q["ahead_print"]
    o.item("kopt.landing.ahead.print", "A big print ahead", "landing", kind="decor", src=src, data=("LANDING_OPTS", "ahead_print"), axis="x", measure=False)
    _frame_z(o, xc - a_["w"] / 2, xc + a_["w"] / 2, y + a_["y"][0], y + a_["y"][1], ze, -1, "pnt_navy")
    # up the stairs, on the stair wall: four RÖDALM 30 x 40 stepped with the flight, or three MOSSLANDA ledges with frames leaning
    G = Q["gallery"]
    o.item("kopt.landing.stairs.gallery", "A gallery up the stairs", "landing", kind="decor", src=src, data=("LANDING_OPTS", "gallery"), axis="z", measure=False)
    for k, zc in enumerate(G["z"]):
        yc = nose(zc) + G["over"]
        _frame_x(o, zc - G["w"] / 2, zc + G["w"] / 2, yc - G["h"] / 2, yc + G["h"] / 2, xp, ("pnt_navy", "pnt_tan", "pnt_green")[k % 3])
    L = Q["ledges"]
    o.item("kopt.landing.stairs.ledges", "Picture ledges up the stairs", "landing", kind="decor", src=src, data=("LANDING_OPTS", "ledges"), axis="z", measure=False)
    for k, zc in enumerate(L["z"]):
        z0, z1, yl = zc - L["l"] / 2, zc + L["l"] / 2, nose(zc) + L["y"]
        o.box("oak", xp - L["d"], yl, z0, xp, yl + 2.5, z1)                                  # the ledge
        o.box("oak", xp - L["d"], yl + 2.5, z0, xp - L["d"] + 1.2, yl + 5, z1)               # its lip
        for j, (w, h, dz) in enumerate(((21.0, 30.0, 4.0), (30.0, 40.0, 28.0))):            # a small and a big frame leaning on it
            zz = z0 + dz
            _frame_x(o, zz, min(zz + w, z1 - 1), yl + 2.5, yl + 2.5 + h, xp - 3 - j * 3, ("pnt_tan", "pnt_green", "pnt_navy")[(k + j) % 3])
    # over the stairwell, on the bathroom's wall: one RÖDALM 50 x 70, or three 21 x 30 in a row
    xw = (fs["x0"] + fs["x1"]) / 2
    B = Q["well_big"]
    o.item("kopt.landing.well.big", "A big print over the stairwell", "landing", kind="decor", src=src, data=("LANDING_OPTS", "well_big"), axis="x", measure=False)
    _frame_z(o, xw - B["w"] / 2, xw + B["w"] / 2, y + B["y"][0], y + B["y"][1], zw, 1, "pnt_green")
    T = Q["well_three"]; x0 = xw - (3 * T["w"] + 2 * T["gap"]) / 2
    o.item("kopt.landing.well.three", "Three prints over the stairwell", "landing", kind="decor", src=src, data=("LANDING_OPTS", "well_three"), axis="x", measure=False)
    for k in range(3):
        a = x0 + k * (T["w"] + T["gap"])
        _frame_z(o, a, a + T["w"], y + T["y"][0], y + T["y"][1], zw, 1, ("pnt_navy", "pnt_tan", "pnt_green")[k])
    o.end()


def _frame_x(o, z0, z1, y0, y1, xw, art):
    """A black frame on a wall facing -x (its face at xw): the frame, a white mount, the picture."""
    o.box("black", xw - 2.4, y0, z0, xw, y1, z1)
    o.box("paper", xw - 2.7, y0 + 2, z0 + 2, xw - 2.4, y1 - 2, z1 - 2)
    m = min(z1 - z0, y1 - y0) * 0.18
    o.box(art, xw - 3.0, y0 + m, z0 + m, xw - 2.7, y1 - m, z1 - m)


def _frame_z(o, x0, x1, y0, y1, zw, s, art):
    """A black frame on a wall facing along z (its face at zw, s = +1 facing +z, -1 facing -z)."""
    a, b = sorted((zw, zw + 2.4 * s)); o.box("black", x0, y0, a, x1, y1, b)
    a, b = sorted((zw + 2.4 * s, zw + 2.7 * s)); o.box("paper", x0 + 2, y0 + 2, a, x1 - 2, y1 - 2, b)
    m = min(x1 - x0, y1 - y0) * 0.18
    a, b = sorted((zw + 2.7 * s, zw + 3.0 * s)); o.box(art, x0 + m, y0 + m, a, x1 - m, y1 - m, b)

def pendants(o, floor):
    """v67: a ceiling rose, flex and bulb where the photos show one (the WC's has its shade)."""
    y = FLOOR_Y[floor] + CEIL
    ids = {r["id"] for r in rooms(floor)}
    for rid, (px, pz) in D.PENDANTS.items():
        if rid not in ids:
            continue
        st = D.PENDANT_STYLE.get(rid)
        o.item("light." + rid, "The ceiling light", rid, kind="light", src="E" if st else "client's photos", data=("PENDANTS", rid), measure=False)
        # turned, not boxes: a round ceiling rose, the flex, a lampholder and a pear-shaped bulb (E: a standard GLS, 60 dia.)
        o.lathe("upvc", px, y - 2, pz, [(0, 0), (4, 0), (5, 0.6), (5, 1.7), (0, 1.7)])
        if st == "bar":                                            # N370: the hall's black Annuschka as its listing: three slim bars hinged end to end, a leg at the end
            HL = D.HALL_LIGHT; a = math.radians(HL["angle"]); dz, dx = math.cos(a), math.sin(a); nx_, nz_ = dz, -dx   # along, across (x, z)
            def run(w, l0, l1):
                return [(px + dx * l0 + nx_ * w, pz + dz * l0 + nz_ * w), (px + dx * l1 + nx_ * w, pz + dz * l1 + nz_ * w),
                        (px + dx * l1 - nx_ * w, pz + dz * l1 - nz_ * w), (px + dx * l0 - nx_ * w, pz + dz * l0 - nz_ * w)]
            (bw, bh), j, n, L_ = HL["bar"], HL["joint"], HL["bars"], HL["length"]
            yb = y - HL["drop"]
            o.box("black", px - 6.5, y - 3.5, pz - 6.5, px + 6.5, y, pz + 6.5)                         # the square plate (13 × 13 × 3.5, the listing)
            if abs(dx) < 1e-6:                                             # N378: down the hall (z): rounded steel bars, round hinge knuckles
                o.lathe("black", px, yb + bh, pz, [(0, 0), (0.8, 0), (0.8, y - 3.5 - yb - bh - 0.6), (1.6, y - 3.5 - yb - bh - 0.3), (1.6, y - 3.5 - yb - bh), (0, y - 3.5 - yb - bh)])   # its stem, a collar at the plate
                for i in range(n):                                         # each bar: black steel, its edges rounded, a lit diffuser set in underneath
                    l0, l1 = i * L_ / n + (j / 2 if i else 0), (i + 1) * L_ / n - (j / 2 if i < n - 1 else 0)
                    za, zb = sorted((pz + dz * l0, pz + dz * l1))
                    o.rbar("black", "z", za, zb, px - bw / 2, yb + 0.35, px + bw / 2, yb + bh, 0.7)
                    o.rbar("bar_lit", "z", za + 0.4, zb - 0.4, px - bw / 2 + 0.35, yb, px + bw / 2 - 0.35, yb + 0.5, 0.2, 2)
                for i in range(n + 1):                                     # the hinges: a turned knuckle, its pin's cap on top
                    l = min(max(i * L_ / n, j / 2), L_ - j / 2); cz_ = pz + dz * l
                    o.lathe("black", px, yb - 0.2, cz_, [(0, 0), (j / 2 - 0.3, 0), (j / 2, 0.3), (j / 2, bh + 0.5), (j / 2 - 0.3, bh + 0.8), (0, bh + 0.8)])
                    o.lathe("black", px, yb + bh + 0.8, cz_, [(0, 0), (0.6, 0), (0.6, 0.35), (0, 0.5)])
                ez = pz + dz * (L_ - j / 2)                                # the leg from the bar's end up to the ceiling, a small cap there
                o.lathe("black", px, yb + bh + 0.8, ez, [(0, 0), (0.45, 0), (0.45, y - 0.8 - yb - bh - 0.8), (0, y - 0.8 - yb - bh - 0.8)])
                o.lathe("black", px, y - 0.8, ez, [(0, 0), (1.8, 0), (1.8, 0.5), (1.5, 0.8), (0, 0.8)])
                continue
            o.box("black", px - 0.8, yb + bh, pz - 0.8, px + 0.8, y - 3.5, pz + 0.8)                    # its stem down to the first hinge
            for i in range(n):                                             # each bar, black over its lit strip, end to end
                l0, l1 = i * L_ / n + (j / 2 if i else 0), (i + 1) * L_ / n - (j / 2 if i < n - 1 else 0)
                o.prism("black", "y", yb + 0.5, yb + bh, run(bw / 2, l0, l1))
                o.prism("bar_lit", "y", yb, yb + 0.5, run(bw / 2 - 0.3, l0 + 0.5, l1 - 0.5))           # its lit diffuser underneath
            for i in range(n + 1):                                         # the hinges: at the plate, between the bars, at the end
                l = min(max(i * L_ / n, j / 2), L_ - j / 2); cx, cz = px + dx * l, pz + dz * l
                o.box("black", cx - j / 2, yb - 0.2, cz - j / 2, cx + j / 2, yb + bh + 0.6, cz + j / 2)
            ex, ez = px + dx * (L_ - j / 2), pz + dz * (L_ - j / 2)       # the leg from the bar's end up to the ceiling, a small cap there
            o.box("black", ex - 0.5, yb + bh + 0.6, ez - 0.5, ex + 0.5, y - 0.8, ez + 0.5)
            o.lathe("black", ex, y - 0.8, ez, [(0, 0), (1.8, 0), (1.8, 0.8), (0, 0.8)])
            continue
        if st == "flush":                                          # N269: a flush glass dome on its white base
            o.lathe("upvc", px, y - 3.5, pz, [(0, 0), (14, 0), (14, 1.5), (0, 1.5)])
            o.lathe("dome_lit", px, y - 12, pz, [(0, 0), (6, 0.4), (10.5, 2.2), (13, 5.5), (13.5, 8.5), (0, 8.5)])   # N345: the dome lit from inside
        elif st == "drum":                                         # N269: a linen drum shade (35 across, 22 deep) on its flex
            o.box("upvc", px - 0.35, y - 26, pz - 0.35, px + 0.35, y - 2, pz + 0.35)
            o.lathe("shade_lit", px, y - 48, pz, [(17, 0), (17.5, 0), (17.5, 22), (17, 22)])   # N345: the linen lit by its bulb
            o.lathe("chrome", px, y - 31, pz, [(0, 0), (16.8, 0), (16.8, 0.4), (0, 0.4)])
            o.lathe("bulb", px, y - 40, pz, [(0, 0), (1.6, 0.3), (2.7, 1.4), (3.1, 3), (2.7, 4.8), (1.6, 6.6), (1.3, 8.5), (0, 8.5)])
        elif st == "phuket":                                       # the client (17 Dec, a photo): Dunelm's Phuket easy-fit shade in olive velvet,
            # a velvet cone lined white over a cane cone, a cane band at its top (the large, a GLS bulb; sizes E from the photo: 45 across)
            o.box("upvc", px - 0.35, y - 30, pz - 0.35, px + 0.35, y - 2, pz + 0.35)
            o.lathe("rattan", px, y - 36, pz, [(8.6, 0), (9.2, 0), (9.2, 5), (8.6, 5)])                       # the cane band at the top
            o.lathe("cloth3", px, y - 52, pz, [(22.0, 0), (22.6, 0), (9.2, 16), (8.6, 16)])                   # the velvet cone
            o.lathe("shade_lit", px, y - 51.8, pz, [(21.4, 0), (21.9, 0), (8.5, 15.8), (8.0, 15.8)])          # its white lining, lit
            o.lathe("rattan", px, y - 59, pz, [(18.0, 0), (18.6, 0), (10.6, 15), (10.0, 15)])                 # the cane cone under it
            o.lathe("bulb", px, y - 50, pz, [(0, 0), (1.6, 0.3), (2.7, 1.4), (3.1, 3), (2.7, 4.8), (1.6, 6.6), (1.3, 8.5), (0, 8.5)])
        elif rid == "wc":                                            # its yellow drum shade with the white band (the photo)
            # 10 across and 22 down (the photo on its camera; was 15 and 28)
            o.lathe("primrose", px, y - 26, pz, [(0, 0), (5, 0), (5, 20), (1.5, 20), (1.5, 22), (0, 22)])
            o.lathe("upvc", px, y - 20, pz, [(0, 0), (5.2, 0), (5.2, 6), (0, 6)])
            o.lathe("bulb", px, y - 28, pz, [(0, 0), (1.6, 0.3), (2.7, 1.4), (3.1, 3), (2.7, 4.8), (1.6, 6.6), (1.3, 8.5), (0, 8.5)])   # N346: its lit bulb under the shade
        else:
            o.box("upvc", px - 0.35, y - 33, pz - 0.35, px + 0.35, y - 2, pz + 0.35)
            o.lathe("upvc", px, y - 37, pz, [(0, 0), (1.7, 0), (1.7, 4), (1.2, 4.6), (0, 4.6)])
            o.lathe("bulb", px, y - 45.5, pz, [(0, 0), (1.6, 0.3), (2.7, 1.4), (3.1, 3), (2.7, 4.8), (1.6, 6.6), (1.3, 8.5), (0, 8.5)])
    # N346 (Emma, 27 Nov: "... and anywhere else it does not emit properly"): a room lit with no fitting drawn (the bathroom, the garage,
    # the stores) gets a flush dome, lit, where its ceiling light already is (room_lights: the room's middle; E: 27 across, 8.5 deep)
    for L in room_lights(floor):
        if L["room"] in D.PENDANTS or L.get("drop") is not None:
            continue
        o.item("light." + L["room"], "The ceiling light", L["room"], kind="light", src="E", measure=False)
        o.lathe("upvc", L["x"], y - 3.5, L["z"], [(0, 0), (14, 0), (14, 1.5), (0, 1.5)])
        o.lathe("dome_lit", L["x"], y - 12, L["z"], [(0, 0), (6, 0.4), (10.5, 2.2), (13, 5.5), (13.5, 8.5), (0, 8.5)])


def upper_ceilings(o):
    """The first floor's ceilings (they were open to the roof): in the roof's group, so First still looks in from above."""
    y = FLOOR_Y["first"] + CEIL
    zc = ZC_BACK                                                     # where the back slope reaches the ceiling
    for r in rooms("first"):                                         # the stairwell too (VOID is its floor only: the roof showed over the stairs)
        # the client saw "a flat sheet through the top dormer roof": a flat ceiling only where the room is full height (under the
        # dormer, or past where the slope reaches it); elsewhere the slope is the ceiling (first_floor_slopes)
        cuts = sorted({r["x0"], r["x1"], *[c for c in DM["x"] if r["x0"] < c < r["x1"]]})
        for xa, xb in zip(cuts, cuts[1:]):
            inside = DM["x"][0] <= xa and xb <= DM["x"][1]
            za = max(r["z0"], DM["face"] + DM["t"]) if inside else max(r["z0"], zc)   # inside the dormer's face, not through it
            if za < r["z1"] - 1:
                o.box("ceiling", xa, y, za, xb, y + 2, r["z1"])
    vent_box(o)


def vent_box(o):
    """The client (17 Dec 2026, two photos): the vent's boxing across the bathroom near its door and on through bedroom 2, its underside
    at the beam's height (BATH beam_y), its sides straight up to the ceiling, a rectangle, one run through both rooms (survey_data.VENT)."""
    V, yf = D.VENT, FLOOR_Y["first"]
    z0, z1 = vent_z()
    yb_, yc = yf + vent_y(), yf + CEIL
    prof = [(z0, yc + 2), (z0, yb_), (z1, yb_), (z1, yc + 2)]   # 18 Dec, the client: rectangular, straight sides
    o.item("bath.vent", "The vent's boxing", "bathroom", kind="finish", src=V["src"], measure=False)
    bx0 = min(r["x0"] for r in rooms("first") if r["room"] == "bathroom")
    o.prism("ceiling", "x", bx0, WIDTH, prof)                      # the bathroom's, wall to wall
    o.item("bed2.vent", "The vent's boxing", "bed2", kind="finish", src=V["src"], measure=False)
    b2 = next(r for r in rooms("first") if r["id"] == "bed2")
    o.prism("ceiling", "x", DM["x"][0] + DM["t"], bx0 + 1, prof)    # and on through bedroom 2, over the landing wall into the bathroom's: one run (18 Dec)
    o.end()


def vent_z():
    """Where the vent's boxing runs (z0, z1): centred on the dormer's front edge, where the beam was."""
    c = DORMER_BACK + D.VENT["shift"]
    return c - D.VENT["w"] / 2, c + D.VENT["w"] / 2


def vent_y():
    """The boxing's underside, up from the floor (29 Dec: lower than the beam by VENT drop; Measure edits it)."""
    return D.BATH["beam_y"] - D.VENT["drop"]


def ground_ceilings(o):
    """V2.4 (FINISHES_PLAN F1), the client: "make sure ceilings are all white": the ground floor's rooms showed the first floor's slab as
    their ceiling (its grey, and no colour could reach it): their own ceilings now, in the first floor's group (as the lower floor's are in
    the ground's), open over the stairwell."""
    y = FLOOR_Y["ground"] + CEIL
    fs = next(r for r in rooms("first") if r["id"] == "first_stairs")
    for r in rooms("ground"):
        if r["room"] == "living":
            continue
        x0, x1, z0, z1 = r["x0"], r["x1"], r["z0"], r["z1"]
        parts = [(x0, x1, z0, z1)]
        if x1 > fs["x0"] and x0 < fs["x1"] and z1 > fs["z0"] and z0 < fs["z1"]:   # round the stairwell
            parts = [(x0, fs["x0"], z0, z1), (fs["x0"], x1, z0, fs["z0"]), (fs["x0"], x1, fs["z1"], z1)]
        for a, b, c, d in parts:
            if b - a > 1 and d - c > 1:
                o.box("ceiling", a, y - 2, c, b, y, d)


def lower_ceilings(o):
    """The lower floor's ceilings, under the floor above (they were open to it): white, in the ground floor's group so the Lower button
    still looks in from above."""
    y = FLOOR_Y["lower"] + CEIL
    for r in rooms("lower"):
        if r["id"] in ("lower_stairs", "lower_store_2"):   # nor under the flight's top steps
            continue
        # the store's ceiling stops at the flight (the hall floor's opening), as its wall does: it lay across the steps
        x1 = min(r["x1"], stair()["x0"]) if r["room"] == "lower_store" else r["x1"]
        o.box("artex" if r["id"] in D.ARTEX else "ceiling", r["x0"], y - 2, r["z0"], x1, y, r["z1"])   # artex where the photos show it


def build():
    res = {}
    ITEMS.clear()
    for floor in FLOOR_Y:
        o = Out(floor)
        rs, ds = rooms(floor), doors(floor)
        y = FLOOR_Y[floor]
        steps = [lambda: walls_for(o, floor, rs, ds, y, y + CEIL), lambda: outer_walls(o, floor), lambda: floors_and_fittings(o, floor, rs),
                 lambda: skirting(o, floor, rs), lambda: door_leaves(o, floor)]
        if floor == "lower":
            steps += [lambda: stairs(o), lambda: kitchen(o), lambda: kitchen_options(o), lambda: kitchen_door_options(o), lambda: kitchen_stores(o), lambda: wc(o), lambda: wc_options(o), lambda: lowland_options(o), lambda: lowland_shoes(o)]
        if floor == "ground":
            steps += [lambda: lower_ceilings(o), lambda: hall(o), lambda: wall_store_hall(o), lambda: litter_hall(o), lambda: garage_box(o), lambda: garage_store(o)]
        if floor == "lower":
            steps += [lambda: secret(o)]
        if floor == "first":
            steps += [lambda: office(o), lambda: office_options(o), lambda: bed2(o), lambda: master(o), lambda: master_dress(o), lambda: bed1_options(o), lambda: boiler(o), lambda: bathroom(o), lambda: bath_options(o), lambda: music(o), lambda: bed2_options(o), lambda: bed2_made(o), lambda: wall_store_first(o), lambda: landing(o), lambda: landing_options(o), lambda: landing_beer(o), lambda: landing_boxes(o), lambda: bed1_screen(o), lambda: bed1_small(o)]
        steps += [lambda: bespoke_more(o, floor)]
        if floor == "first":
            steps += [lambda: bedroom_walls(o)]
        steps += [lambda: thresholds(o, floor), lambda: radiators(o, floor), lambda: chalk_doors(o, floor), lambda: pendants(o, floor), lambda: switches(o, floor), lambda: sockets(o, floor), lambda: contacts(o, floor)]
        if floor == "first":
            steps += [lambda: first_floor_slopes(o), lambda: stair_wall(o), lambda: ground_ceilings(o)]
        if floor == "ground":
            steps += [lambda: porch(o), lambda: front_garden(o)]
        for step in steps:                                   # no piece's tag runs on into the next builder
            o.end(); step(); o.end()
        merge_wall_planes(o); piece_shade(o, floor); edge_shade(o, floor)
        sizes = room_sizes()
        for rid, r in sizes.items():
            if r["floor"] == floor and r["name"] and (r["x1"] - r["x0"]) * (r["z1"] - r["z0"]) >= 5000:   # say less: no labels on the tiny stores
                w, d = (r["x1"] - r["x0"]) / 100, (r["z1"] - r["z0"]) / 100
                o.labels.append(dict(id=rid, name=r["name"], use=r["use"] if len(r["use"]) <= 16 else "", w=round(w, 1), d=round(d, 1), x=round((r["x0"] + r["x1"]) / 2, 1),
                                     z=round((r["z0"] + r["z1"]) / 2, 1), y=y + 150))
        res[floor] = o
    o = Out("roof"); roof(o); o.end(); upper_ceilings(o); o.end(); res["roof"] = o
    o = Out("street"); street(o); o.end(); res["street"] = o
    return res


MATS = {   # colour, roughness (the 3D room's materials; phase 3 swaps in textures)
    "brick": ("#8e4838", 0.92), "party": ("#8e4838", 0.92), "soldier": ("#83402e", 0.9), "paint": ("#f1ede5", 0.85), "stairpaint": ("#2d5a46", 0.92),
    "upvc": ("#f5f5f2", 0.35), "woodwork": ("#f5f5f2", 0.45), "frame_out": ("#f5f5f2", 0.35), "door_out": ("#fbfbf8", 0.35), "bin_door": ("#c9a272", 0.6), "glass": ("#dfe9ee", 0.03), "glass_frost": ("#e8edef", 0.5), "dome_lit": ("#f8f1e6", 0.4), "shade_lit": ("#ece3d3", 0.95), "artex": ("#f3f2ee", 0.97), "door_cream": ("#e8ddc2", 0.4), "mirror": ("#eef2f3", 0.04), "brass": ("#c9b58a", 0.3), "rib": ("#c9c9c4", 0.4),
    "tile": ("#42352e", 0.9), "ridge": ("#40342d", 0.9), "hung": ("#6f4636", 0.85), "felt": ("#3d3b3a", 0.9),
    "slab": ("#cfc8bb", 0.95), "carpet": ("#cdbfa6", 1.0), "tile_f": ("#d9d4cb", 0.6), "vinyl": ("#cdd8da", 0.6), "concrete": ("#b1afaa", 0.85),
    "earth": ("#8a8173", 1.0), "brick_buff": ("#d6c7a3", 0.92), "chipboard": ("#c8ad80", 0.85), "porch_in": ("#a7a49c", 0.9), "bin": ("#2f3236", 0.6), "recycle": ("#2b5d9a", 0.6), "quarry": ("#b25a43", 0.7), "board": ("#c4b79f", 0.9), "fitting": ("#ecedea", 0.07),
    "eaves": ("#e7e1d6", 0.9), "garage_blue": ("#2c3b63", 0.45), "garage_white": ("#ecebe7", 0.4), "garage_black": ("#26282a", 0.45), "timber": ("#8a5a35", 0.8), "pane": ("#3a4550", 0.08),
    "gloss": ("#ebeae6", 0.16), "kunit": ("#ebeae6", 0.16), "khandle": ("#151517", 0.4), "bfit": ("#151517", 0.4), "bpanel": ("#e7e8e6", 0.05), "gap": ("#9b9a95", 0.6), "black": ("#1d1d1f", 0.5), "chair_cloth": ("#26262a", 0.95), "black_app": ("#1c1d20", 0.16), "glass_dark": ("#17191c", 0.05),
    "ring": ("#1b1c1d", 0.5), "steel": ("#c8cacc", 0.25), "copper": ("#b87333", 0.35), "steel_dark": ("#8e9195", 0.35), "sink": ("#d3d6d9", 0.28), "sink_bowl": ("#a7acb1", 0.32), "sink_floor": ("#6f747a", 0.38), "worktop": ("#26282a", 0.22), "metro": ("#111214", 0.1),
    "chrome": ("#e4e6e9", 0.06), "sanitary": ("#f1f2f1", 0.05), "primrose": ("#e6da86", 0.06), "tile_w": ("#f2f2ef", 0.12), "tapestry": ("#d9892a", 0.95), "ink": ("#22180f", 0.9), "skirting": ("#f3f1eb", 0.4), "sill_board": ("#f5f4f0", 0.35), "door_white": ("#efece5", 0.35), "door_leaf": ("#efece5", 0.5), "door_wood": ("#b0713f", 0.5), "door_navy": ("#2c3a52", 0.35), "door_red": ("#7a2427", 0.35), "door_sage": ("#7d8c74", 0.4), "rug": ("#8e4a32", 1.0), "guitar_red": ("#9b1c1c", 0.25), "amp_grille": ("#2a2a2c", 0.95), "panel": ("#2e4a48", 1.0), "wardrobe_back": ("#e8e6df", 0.6),
    "cloth0": ("#3d4a5c", 0.95), "cloth1": ("#b9b2a6", 0.95), "cloth2": ("#7a2f2f", 0.95), "cloth3": ("#2f3b2f", 0.95), "cloth4": ("#d8d2c4", 0.95), "cloth5": ("#555555", 0.95), "cloth6": ("#9b8b6e", 0.95), "curtain": ("#f4f3ef", 0.9), "stone": ("#cbc6bd", 0.35), "marble": ("#141416", 0.1), "led": ("#ffffff", 0.3), "bulb": ("#fff3e2", 0.25), "lamp_purple": ("#c9a6ff", 0.3), "chalk": ("#222423", 0.85), "storebox": ("#c9c1b2", 0.95), "contact": ("#000000", 1.0), "mattress": ("#f0eee8", 0.9), "pillow": ("#f1efea", 0.95), "trim": ("#5a5d60", 0.5), "gutter": ("#f2f2ef", 0.4), "lead": ("#6c7072", 0.55), "birch": ("#dcc8a2", 0.7), "lycksele": ("#5b6b78", 0.95), "grille": ("#e8dcc4", 0.6), "ceiling": ("#f3f2ee", 0.95),
    "laminate": ("#a9a39a", 0.5), "oak": ("#b8844f", 0.55), "artisan": ("#fff1df", 0.55),   # artisan oak (bedroom 3's cube shelves): the oak's grain, a hair warmer
    "herring": ("#b48a5c", 0.6), "lvt_grey": ("#8e8b87", 0.5), "porcelain": ("#d6d0c4", 0.5), "pine_old": ("#d8b88a", 0.5),   # the upgrade floors; N372 the house's own boards restored
    "screen": ("#0d0f12", 0.15), "pc_white": ("#eeeeec", 0.3), "pc_glow": ("#dfe6ff", 0.2),   # a note mid-line had left these three out of the list: grey and matt since
    "pegboard": ("#f4f4f2", 0.6), "ivy": ("#2f5a2b", 0.8), "blind": ("#cfcdc8", 0.55), "blind_cloth": ("#62666d", 0.92), "books": ("#8a3b2e", 0.8), "jar": ("#d9a441", 0.4), "pot": ("#e8e3d8", 0.5),
    "carpet_grey": ("#6f6f73", 1.0), "stair_dn": ("#7a766d", 1.0), "carpet_loop": ("#7a766d", 1.0),   # N620: the landing's looped carpet; N621: the flight down's treads (its look is a choice)
    "red_gloss": ("#c8201e", 0.15), "red_back": ("#9d1714", 0.4), "cat": ("#bdbcb8", 1.0), "sisal": ("#cdb88f", 0.9),
    # N276: the shops' woven and painted pieces in textured finishes (rattan: the hessian photo's weave; pnt_*: painted timber, joinery's grain tinted)
    "btl_brown": ("#4a2a12", 0.12), "btl_green": ("#2e5a30", 0.12), "btl_amber": ("#b8741f", 0.12),   # N481: the beer bottles' glass
    "rattan": ("#cdb88f", 0.85), "pnt_green": ("#3c5a3a", 0.45), "pnt_beige": ("#d9cfb8", 0.45), "pnt_grey": ("#6c7072", 0.45), "pnt_red": ("#b25a43", 0.45), "pnt_navy": ("#2c3b63", 0.45), "pnt_tan": ("#b8873d", 0.45),
    "pink": ("#e8607a", 0.8), "bathmat": ("#76767a", 0.97), "pine": ("#c99a55", 0.55), "pine_dark": ("#7a5a30", 0.6), "knob": ("#7a5a30", 0.45), "shoe_black": ("#1b1b1d", 0.45), "shoe_white": ("#ecebe6", 0.5), "shoe_tan": ("#8a5a34", 0.55), "shoe_grey": ("#6b6e73", 0.75), "canvas": ("#d6cdb9", 0.95), "bar_lit": ("#fff4e6", 0.3), "newel": ("#f4f3ef", 0.35), "rail_white": ("#f4f3ef", 0.35), "handle_black": ("#151517", 0.4), "bin_white": ("#f1f1ef", 0.3), "paper": ("#f7f6f2", 0.9), "monitor_back": ("#202124", 0.45), "mouse": ("#1a1a1c", 0.35), "key_dark": ("#2b2c30", 0.55), "key_pink": ("#f6cddb", 0.5),
    "book0": ("#7a2f2f", 0.8), "book1": ("#2f4a6b", 0.8), "book2": ("#d9cfb8", 0.85), "book3": ("#3c5a3a", 0.8), "book4": ("#1f1f22", 0.7), "book5": ("#b8873d", 0.8), "wardrobe": ("#f2f1ec", 0.35), "duvet": ("#efede8", 0.95), "leather": ("#1f1d1d", 0.45), "check": ("#7d7e86", 0.95),
    # N183: the sanitaryware glazed (sanitary, primrose, the porcelain `fitting`: vitreous china and enamel, a sharp highlight)
    # the whites a hair below white (gloss, sanitary, the porcelain `fitting`; the bedding's colour now tints its cotton photo) so a phone shows their folds and edges
    "lawn": ("#5f7043", 1.0), "paving": ("#77777a", 0.95), "road": ("#59595c", 0.95), "fence": ("#6b5644", 0.9),
}


def room_lights(floor):
    """v69 (B3): each room's ceiling light: the photos' pendant where there is one (PENDANTS), else the room's middle (E: every room has
    a ceiling point); the viewer lights the room you're in from here."""
    y = FLOOR_Y[floor] + CEIL
    out = []
    for rid, r in room_sizes().items():
        if r["floor"] != floor or any(k in rid for k in ("store_", "airing", "stairs", "cupboard", "porch")):
            continue
        if rid == "kitchen":                                       # its two LED battens (survey_data.BATTENS), not a pendant
            out += [dict(room=rid, x=round(sum(D.BATTENS["x"]) / 2, 1), y=round(y - 2, 1), z=zc, drop=12) for zc in D.BATTENS["z"]]   # flush: lit 12 under
            continue
        # the store's ceiling stops at the flight (lower_ceilings): its light in the middle of that, not on the stair wall, where its
        # dome stuck out into the stairwell (Emma, 16 Dec: "what is the circle sticking out here in the down stair well")
        x1 = min(r["x1"], stair()["x0"]) if rid == "lower_store" else r["x1"]
        px, pz = D.PENDANTS.get(rid, D.LIGHT_AT.get(rid, ((r["x0"] + x1) / 2, (r["z0"] + r["z1"]) / 2)))
        if D.PENDANT_STYLE.get(rid) == "bar":                      # N348: the bar's middle, just under it, at its dimmed step
            HL = D.HALL_LIGHT; a = math.radians(HL["angle"])                # the bar's middle
            mx_ = px + math.sin(a) * HL["lit"]; mz_ = pz + math.cos(a) * HL["lit"]   # N370: where it was, the hall lit as before
            out.append(dict(room=rid, x=round(mx_, 1), y=round(y - 2, 1), z=round(mz_, 1), drop=round(HL["drop"], 1), dim=round(0.5 + 0.5 * HL["step"] / HL["steps"], 2),
                            pt=[px, pz], opt=D.HALL_LIGHTS, lamps=D.HALL_LAMPS))     # N349: y the ceiling's as every other light (A's light 12.2 under it, as before)
            continue
        out.append(dict(room=rid, x=round(px, 1), y=round(y - (2 if floor != "first" else 2), 1), z=round(pz, 1)))
    return out


def room_lamps(floor):
    """V2.48 (REAL_PLAN R1): the lamps the client has (survey_data.LAMPS), each lit by evening: the viewer's second room light goes to it
    where the room has one ceiling light (so the lights the shaders are built for never change)."""
    ids = {r["id"] for r in rooms(floor)}
    return [dict(room=rid, x=L["x"], y=FLOOR_Y[floor] + L["y"], z=L["z"], col=L["col"], k=L["k"], reach=L["reach"]) for rid, L in D.LAMPS.items() if rid in ids]


def living_shell():
    """V1.44 (V1_PLAN phase 5): the measured living room (media-wall/src/geometry.py) as the house file's data, not worked out again in
    the viewer: its walls with the door's gap, the flight's open side, its ceiling (open over the stairs) and the pipe box (solids,
    [x0, y0, z0, x1, y1, z1], none over its ceiling: the first floor walks over it); its floor, the flight's treads and its top landing
    (floors: walked on, not solid); the foot of its walls ([ax, az, bx, bz, nx, nz], for the shade); its door and its flight. The viewer
    still draws the room itself (its look, the media wall project); the walk, the shade and the checks read this."""
    g = Gm
    W, WZ, AD, (B0, B1), RZ = g.ROOM_W, g.WINDOW_Z, g.ALC_D, g.BREAST_X, g.BREAST_D_WEST
    (dx0, dx1), (sx0, sx1), F, C, DH = g.DOOR_X, g.STAIR_X, g.ALC_D - g.STAIR_D, g.CEIL, D.DOOR_H
    n, r, gq = g.STAIR_N, g.STAIR_RISE, g.STAIR_GOING
    z0 = F + 6.0; zl = z0 + (n - 1) * gq; zl1 = zl + g.LANDING_D; top = C + 10; well = dx1 + 1.5
    solids = [[-40, -60, WZ - 40, W + 40, top, WZ], [-40, -60, WZ, 0, top, AD + 10], [W, -60, WZ, W + 40, 520, zl1],
              [0, -60, AD, B0, top, AD + 20], [B0, -60, 0, B1, top, RZ + 6], [B1, -60, RZ, dx0, top, RZ + 6], [dx1, -60, RZ, sx0, top, RZ + 6],
              [dx0, DH, RZ, dx1, top, RZ + 6], [sx0 - 7, -60, F + 2, sx0, C, RZ + 6], [0, C, WZ, well, top, RZ]]
    pb = g.PIPE_BOX
    solids.append([pb["x"][0], -60, pb["z"][0], pb["x"][1], top, pb["z"][1]])
    floors = [[0, -10, WZ, W, 0, RZ + 6]] + [[sx0, i * r - 3, z0 + (i - 1) * gq - 1.5, sx1, i * r, z0 + i * gq] for i in range(1, n)]
    floors.append([sx0, n * r - 3, zl - 1.5, sx1, n * r, zl1])
    edges = [[0, WZ, W, WZ, 0, 1], [0, AD, 0, WZ, 1, 0], [B0, AD, 0, AD, 0, -1], [B0, 0, B0, AD, -1, 0], [B1, 0, B0, 0, 0, -1], [B1, RZ, B1, 0, 1, 0],
             [dx0 - 6, RZ, B1, RZ, 0, -1], [sx0, RZ, dx1 + 6, RZ, 0, -1], [W, WZ, W, F, -1, 0], [sx0 - 2.2, F, sx0 - 2.2, RZ, -1, 0], [W, F, sx0, F, 0, -1]]
    # its walls as the viewer draws them (each a plane: along x or z at c, from u0 to u1, its inside facing n; the paint the
    # client's Look sets for that wall, w the main green, r the recesses' darker; holes [u0, u1, y0, y1] for the door, the stairs, the window)
    (wx0, wx1), (wy0, wy1), A = g.WINDOW_X, g.WINDOW_Y, g.ALC_W
    walls = [dict(axis="x", c=0, u=[WZ, 0], n=[1, 0, 0], paint="pc", tone="w"), dict(axis="x", c=0, u=[0, AD], n=[1, 0, 0], paint="media", tone="w"),
             dict(axis="z", c=AD, u=[0, A], n=[0, 0, -1], paint="media", tone="w"), dict(axis="x", c=B0, u=[0, AD], n=[-1, 0, 0], paint="media", tone="r"),
             dict(axis="z", c=0, u=[B0, B1], n=[0, 0, -1], paint="breast", tone="w"), dict(axis="x", c=B1, u=[0, RZ], n=[1, 0, 0], paint="breast", tone="r"),
             dict(axis="z", c=RZ, u=[B1, W], n=[0, 0, -1], paint="door", tone="r", holes=[[dx0, dx1, 0, DH], [sx0, W, 0, C]]),
             dict(axis="x", c=W, u=[WZ, RZ], n=[-1, 0, 0], paint="stairs", tone="w"),
             dict(axis="z", c=WZ, u=[0, W], n=[0, 0, 1], paint="window", tone="w", holes=[[wx0, wx1, wy0, wy1]])]
    for w_ in walls:
        w_["y"] = [0, C]; w_.setdefault("holes", [])
    sk, st = g.SKIRT_H, g.SKIRT_T                                     # the skirting (eggshell in the wall colour): boxes [x0, y0, z0, x1, y1, z1]
    skirting = [[0, 0, WZ, st, sk, AD], [B1, 0, 0, B1 + st, sk, RZ], [0, 0, AD - st, A, sk, AD], [B0, 0, -st, B1, sk, 0],
                [B1, 0, RZ - st, dx0 - 6, sk, RZ], [dx1 + 6, 0, RZ - st, sx0, sk, RZ], [0, 0, WZ, W, sk, WZ + st], [W - st, 0, WZ, W, sk, F]]
    rnd = lambda L: [[round(v, 1) for v in q] for q in L]
    return dict(solids=rnd(solids), floors=rnd(floors), edges=rnd(edges), box=[0.0, W, WZ, RZ], walls=walls, skirting=skirting, window=dict(x=[wx0, wx1], y=[wy0, wy1], z=WZ),
                pipe_box=dict(x=list(pb["x"]), z=list(pb["z"])), radiator=dict(x=list(g.RADIATOR_X), y=list(g.RADIATOR_Y)),   # its fixed pieces
                floor=[0.0, WZ, W, RZ], ceiling=[[0.0, well, WZ, RZ], [well, W, WZ, F]],   # [x0, z0, x1, z1]; the ceiling round its opening over the stairs
                door=dict(a=dx0, b=dx1, line=RZ, h=DH), flight=dict(x0=sx0, x1=sx1, z0=round(z0, 1), zl=round(zl, 1), zl1=round(zl1, 1), n=n, r=r, g=gq))


def ceiling_shade():
    """V1.39 (UPGRADE_REVIEW Next 5): where the first floor's ceiling is flat along a room's walls, the crease where the back slope meets
    the flat ceiling, and the dormer's sides: [ax, az, bx, bz, nx, nz] edges (the inward direction n) for the viewer's soft shade bands
    (room3d.js houseShade). The slopes themselves get none: they meet the walls low, at the eaves."""
    top, out = FLOOR_Y["first"] + CEIL, []
    flat = lambda x, z: headroom(x, x, z) >= top - 0.5
    for rid, r in room_sizes().items():
        if r["floor"] != "first" or not r["name"] or rid in VOID:
            continue
        x0, x1, z0, z1 = r["x0"], r["x1"], r["z0"], r["z1"]
        for a, b, n in (((x0, z0), (x1, z0), (0, 1)), ((x1, z1), (x0, z1), (0, -1)), ((x0, z1), (x0, z0), (1, 0)), ((x1, z0), (x1, z1), (-1, 0))):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); k = max(2, int(L // 5)); run = None
            for i in range(k + 1):
                t = i / k; x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                ok = flat(x + n[0] * 10, z + n[1] * 10)
                if ok and run is None: run = (x, z)
                if run is not None and (not ok or i == k):
                    if math.hypot(x - run[0], z - run[1]) > 10: out.append([round(run[0], 1), round(run[1], 1), round(x, 1), round(z, 1), n[0], n[1]])
                    run = None
        if z0 < ZC_BACK < z1:                                         # the back slope meets the flat ceiling, outside the dormer
            for xa, xb in ((x0, min(x1, DM["x"][0] + DM["t"])), (max(x0, DM["x"][1] - DM["t"]), x1)):
                if xb - xa > 10: out.append([round(xa, 1), round(ZC_BACK, 1), round(xb, 1), round(ZC_BACK, 1), 0, 1])
        for xc, nx in ((DM["x"][0] + DM["t"], 1), (DM["x"][1] - DM["t"], -1)):   # the dormer's sides, down to the slope's crease
            if x0 < xc < x1 and z0 < ZC_BACK:
                out.append([round(xc, 1), round(max(z0, BACK), 1), round(xc, 1), round(min(z1, ZC_BACK), 1), nx, 0])
    return out


def stair_wells():
    """V3.35, the client: "looking up the stairs from the living room it also has some obscure squares / lines" and "Stairs that go down to
    the kitchen still can't be seen down from the front door": the viewer's soft shade bands (houseShade) ran along every room's floor and
    ceiling, so round the stairwells they hung in mid-air, dark squares over the flights; and the lower flight's treads, inside the store's
    outline, were left out with the store when standing in the hall. The openings, [x0, x1, z0, z1, y]: floor (no floor there),
    ceil (no ceiling there), and flight (the lower flight's own space, its pieces the lower stairs')."""
    st, fs = stair(), next(r for r in rooms("first") if r["id"] == "first_stairs")
    lo = [r for r in rooms("lower") if r["id"] in ("lower_stairs", "lower_store_2")]
    wf = lambda x0, x1, z0, z1, y: [round(v, 1) for v in (x0, x1, z0, z1, y)]
    return dict(floor=[wf(st["x0"], st["x1"], 38.0, st["z1"], FLOOR_Y["ground"]), wf(fs["x0"], fs["x1"], fs["z0"], fs["z1"], FLOOR_Y["first"])],
                ceil=[wf(fs["x0"], fs["x1"], fs["z0"], fs["z1"], FLOOR_Y["ground"] + CEIL), wf(st["x0"], st["x1"], st["z0"], st["z1"], FLOOR_Y["lower"] + CEIL)]
                + [wf(r["x0"], r["x1"], r["z0"], r["z1"], FLOOR_Y["lower"] + CEIL) for r in lo],
                flight=[wf(st["x0"], st["x1"], st["z0"], st["z1"], FLOOR_Y["lower"])])


def no_options(F):
    """N396: a floor without the kitchen's designs to pick (`kopt.*`, hidden by the page till picked), for the checks of the house as it is."""
    tags = F.get("tags", []); off = lambda t: t is not None and 0 <= t < len(tags) and tags[t].startswith("kopt.")
    G = dict(F); bt = F.get("bt", {})
    G["boxes"] = {m: [b for i, b in enumerate(L) if not off((bt.get(m) or [None] * len(L))[i])] for m, L in F["boxes"].items()}
    G["bt"] = {m: [t for t in L if not off(t)] for m, L in bt.items()}
    G["lathes"] = [L for L in F.get("lathes", []) if not off(L.get("t"))]
    G["prisms"] = [P for P in F.get("prisms", []) if not off(P.get("t"))]
    return G


def export(opts=True):
    out = {k: v.json() for k, v in build().items()}
    if not opts:
        out = {k: no_options(F) for k, F in out.items()}
    for f in FLOOR_Y:                                            # the rooms' ceiling lights
        if f in out:
            out[f]["lights"] = room_lights(f); out[f]["lamps"] = room_lamps(f)
    return dict(mats=MATS, floors=out, ridge=[round(RIDGE_Z, 1), round(RIDGE_Y, 1)], est=True, depth_rank=depth_rank(), shade_ceil=ceiling_shade(), wells=stair_wells(), living=living_shell())


# where two materials' faces lie in one plane (a wall's paint on its blockwork, a frame flush with
# its reveal) they flickered as you moved. Each material has a rank: where faces tie, the higher is drawn (room3d.js turns it into a
# polygon offset, constant: no bleed at a slant). The structure under the finishes under everything fitted; a few pairs by name
STRUCTURE = {"brick", "brick_buff", "party", "slab", "eaves", "felt", "hung", "lead", "earth", "concrete", "timber", "chipboard", "soldier", "quarry"}
FINISH = {"paint", "ceiling", "artex", "porch_in"}
RANK_BY_NAME = {"party": -1, "stairpaint": 2, "newel": 1, "ceiling": 1.5, "artex": 1.5, "wardrobe_back": 2, "gap": 4, "skirting": 4, "metro": 4, "stone": 4,
                "contact": 6, "blind_cloth": 2}   # the roller over its cloth


def depth_rank():
    return {m: RANK_BY_NAME.get(m, 0 if m in STRUCTURE else 1 if m in FINISH else 3) for m in MATS}



if __name__ == "__main__":
    e = export()
    n = sum(len(v) for f in e["floors"].values() for v in f["boxes"].values())
    print("boxes", n, "prisms", sum(len(f["prisms"]) for f in e["floors"].values()), "ridge", e["ridge"], "dormer back", round(DORMER_BACK, 1))
    for rid, r in room_sizes().items():
        print(f"  {r['floor']:6} {rid:16} {(r['x1'] - r['x0']) / 100:.2f} × {(r['z1'] - r['z0']) / 100:.2f} m")
