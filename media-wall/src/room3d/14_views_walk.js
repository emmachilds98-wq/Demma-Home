/* ---------------------------------------------------------------- views */
const VIEWS = {
  // from above the window side, the window wall cut away (updateCut): the whole room in one picture
  room:    { label: "The whole room", eye: [250, 440, -540], at: [238, 60, -118], fov: 50, above: true },
  livstand: { label: "Standing in the living room", eye: [372, 160, -6], at: [110, 150, -210], fov: STAND_FOV, stand: true },   // Be there, from the door
  livalone: { label: "The living room on its own", eye: [-170, 520, 230], at: [240, 40, -140], fov: 46, above: true },   // v78b: from the hall's corner, the ceiling off
  landing: { label: "Landing", eye: [298, 428, 254], at: [352, 352, -40], fov: 68, box: [288, 402, 275, 485, -72, 256] },     // from the top of the stairs
  hall:    { label: "Entrance hall", eye: [345, 165, 402], at: [372, 25, 110], fov: 68, box: [310, 398, 15, 225, 50, 416] },   // N170: down the hall from the front door's corner, the stairs down in view, the mirror at the edge
  garage:  { label: "Garage", eye: [272, 150, 488], at: [90, 70, 110], fov: 68, box: [8, 284, -10, 215, 52, 493] },          // from inside its door
  wc:      { label: "WC", eye: [390, -92, -141], at: [432, -168, -305], fov: 68, box: [380, 462, -255, -30, -304, -140] },      // from its door
  bath:    { label: "Bathroom", eye: [300, 425, -50], at: [432, 335, -245], fov: 70, box: [288, 462, 275, 485, -282, -44] },   // from its door, as the client's photos
  master:  { label: "Master bedroom", eye: [262, 428, 200], at: [20, 330, 300], fov: 82, box: [10, 266, 275, 485, 126, 494] },   // past the 1 m cupboard   // from its door, the bed facing you
  bed2:    { label: "Music room", eye: [44, 428, 30], at: [222, 318, -205], fov: 82, box: [12, 262, 275, 485, -280, 48] },   // bigger behind the master   // the music room from over the day bed: the keyboard, the desk under the window, the guitars
  office:  { label: "The office", eye: [298, 440, 282], at: [445, 340, 440], fov: 82, box: [290, 460, 275, 485, 282, 492] },   // 225 deep   // bedroom 3 from its door, the new desk ahead
  kitchen: { label: "The kitchen", eye: [222, -92, -298], at: [160, -135, 20], fov: 68, box: [8, 356, -245, -35, -300, 28] },   // where the client's wide photo was taken: the L, the fridge, the cubby, the door
  house:   { label: "The whole house", eye: [-400, 1200, 1300], at: [230, 40, 40], fov: 50, above: true },   // from the front, the alley side   // every floor and both gardens, a draft
  // the window view moved to the window's middle, over the sofa's back (it stood behind your red lamp)
  window:  { label: "From the window", eye: [190, 192, -298], at: [214, 82, -10], fov: 68 },
  wall:    { label: "The media wall", eye: [140, 128, -285], at: [93, 108, 20], fov: 52 },
  sofa:    { label: "From the sofa", eye: [85, 108, -250], at: [72, 112, 20], fov: 58 },
  door:    { label: "From the door", eye: [372, 165, -6], at: [110, 85, -210], fov: 64 },
  stairs:  { label: "From the stairs", eye: [438, 205, 4], at: [190, 70, -205], fov: 62 },
  dining:  { label: "The dining table", A: { eye: [250, 140, -262], at: [246, 88, 0] }, B: { eye: [250, 150, -150], at: [467, 112, -185] }, C: { eye: [196, 175, -232], at: [430, 78, -130] }, fov: 60 },   // back from the lamp
  unfold:  { label: "The table unfolding", C: { eye: [168, 200, -262], at: [392, 84, -138] }, eye: [168, 200, -262], at: [392, 84, -138], fov: 60 },   // "Watch it open", the whole table in view
  chairs:  { label: "The chair cupboard", eye: [255, 200, -190], at: [460, 95, -262], C: { eye: [262, 170, -120], at: [462, 92, -200] }, fov: 54 },   // clear of the lamp; the compact's chair bay
  windowwall: { label: "Out of the window", eye: [236, 150, -70], at: [236, 120, -309], fov: 66 },   // for the ideas' stills
  breast:  { label: "The chimney breast", eye: [246, 140, -250], at: [246, 120, 0], fov: 54 },   // for the ideas' stills
  corner:  { label: "Left of the window", eye: [330, 140, -70], at: [392, 120, -309], fov: 56 },   // the vinyl stand, the ledge, the glass case
  pc:      { label: "The PC side wall", eye: [345, 135, -168], at: [0, 112, -168], fov: 56 },
  // sitting at the open table's far end, looking at the cabinet; the wall beside the cabinet, by the pipe boxing
  sit:     { label: "Sitting at the table", eye: [258, 115, -128], at: [455, 98, -150], fov: 62 },
  beside:  { label: "Beside the cabinet", eye: [236, 152, -112], at: [462, 84, -262], fov: 60 },
  plan:    { label: "Bird’s eye", eye: [233.5, 1050, -135], at: [233.5, 0, -134.9], fov: 30, above: true },   // closer, the room fills it
  doll:    { label: "Dolls’ house", eye: [610, 450, -560], at: [228, 55, -125], fov: 44, above: true },      // closer, cut away
};
/* the camera stays in the room: x, y and z inside its walls, in front of the chimney breast, the alcove only within it */
let walked = false;
const freeAbove = () => (GS.RMODE !== "in" && GS.RMODE !== "stand") || ((VIEWS[S.view] || {}).above && !walked);   // Above and On its own orbit freely (Be there keeps to the room too)
function clampRoom(p, target = false) {   // the target (what you orbit round) may sit on a wall's face or a little past it
  const KB = ROOMV();                                                          // in the kitchen (any room of the house), its own walls
  if (KB) { const [x0, x1, y0, y1, z0, z1] = KB, g = target ? 15 : 0, q = v3(Math.min(Math.max(-p.x / M, x0 - g), x1 + g), Math.min(Math.max(p.y / M, y0 - g), y1 + g), Math.min(Math.max(p.z / M, z0 - g), z1 + g));
    const moved = q.distanceToSquared(p) > 1e-10; p.copy(q); return moved; }
  const lo = target ? -10 : 15, x = Math.min(Math.max(-p.x / M, lo), R.W - lo), y = Math.min(Math.max(p.y / M, target ? 0 : 20), R.CEIL - (target ? 0 : 15));   // 15 off the walls (was 4)
  const zmax = target ? R.RECESS_Z + 10 : x <= R.ALC_W ? R.ALC_D - 15 : x <= R.BREAST_X[1] + 15 ? -15 : R.RECESS_Z - 15;
  const z = Math.min(Math.max(p.z / M, R.WINDOW_Z + (target ? -30 : 15)), zmax);
  const q = v3(x, y, z), moved = q.distanceToSquared(p) > 1e-10;
  p.copy(q); return moved;
}
/* the furniture's boxes (what stands in the room, worked out again when something moves); the eye is pushed out of any it's in,
   unless above it (look over the sofa) or under it (a shelf overhead) */
let SOLID = null;
const solidDirty = () => { SOLID = null; };
function solidBoxes() {
  if (SOLID) return SOLID;
  // not the drawers in the stairs' bottom steps (you walk on them: they're the treads), their box stood across the stairs' foot
  const objs = [G.sofa, S.drawers ? G.unit_out : G.unit_in, cab, ...Object.values(MOV).map(m => m && m.pivot), ...Object.values(BES || {}), ...Object.entries(SUGG_G).filter(([k]) => k !== "stairdrawers" && k !== "stairscurtain").map(([, g]) => g)];
  SOLID = [];
  for (const o of objs) {
    if (!o || !o.isObject3D || !shown(o)) continue;
    const b = new THREE.Box3(), t = new THREE.Box3(); o.updateWorldMatrix(true, true);
    o.traverseVisible(c => { if (!c.isMesh || !c.geometry) return; if (!c.geometry.boundingBox) c.geometry.computeBoundingBox(); b.union(t.copy(c.geometry.boundingBox).applyMatrix4(c.matrixWorld)); });   // only what's showing (not the folded table's hidden parts)
    if (b.isEmpty()) continue;
    const sz = b.getSize(new THREE.Vector3()); if (sz.x > 4 || sz.z > 4) continue;   // never a whole-room group
    SOLID.push(b.expandByVector(new THREE.Vector3(0.12, 0, 0.12)));                  // 12 cm round each: the eye stays off the surface
  }
  return SOLID;
}
/* U1: in the house's rooms every piece (boxes, prisms, turned pieces) is solid to a 20 cm ball round the eye; a move slides along
   what it meets (each axis on its own), a view starting inside something is pushed to the nearest free spot. Doors stay passable */
const HSOLID = {}, EYE_R = 20;
const NOSOLID = new Set(["contact"]), WALK_OVER = new Set(["furniture", "decor", "appliance", "light", "radiator", "switch", "socket"]);
function hsolidSet(fk, F) {
  if (fk === "street") return;
  const b = [];
  for (const [m, list] of Object.entries(F.boxes || {})) if (!NOSOLID.has(m)) for (const q of list) b.push(q);
  for (const L of F.lathes || []) { const r = Math.max(...L.p.map(q => q[0])), hs = L.p.map(q => q[1]);
    b.push([L.c[0] - r * L.s[0], L.c[1] + Math.min(0, ...hs), L.c[2] - r * L.s[1], L.c[0] + r * L.s[0], L.c[1] + Math.max(...hs), L.c[2] + r * L.s[1]]); }
  const skin = new Set(["ceiling", "artex"]);   // a walk ignores the ceilings' skins (each has a slab or the roof over it; the lower store's runs over the flight)
  // and the chairs and stools (the office's stood in its doorway, a step in: you'd push past one), not the eye's view of them
  const tags = F.tags || [], soft = t => t != null && t >= 0 && /\.(chairs?|stools?)\d?$/.test(tags[t] || ""), nl = (F.lathes || []).length;
  /* N100: a walk passes over the furnishings (only the head meets them; a wardrobe or tall rack still stops you) and doesn't climb
     onto them; walls, doors, windows, stairs, banisters and fittings stop the whole body */
  const its = (R.HOUSE3 && R.HOUSE3.items) || {}, furn = t => t != null && t >= 0 && WALK_OVER.has((its[tags[t]] || {}).k);
  const bfu = [], wh = [], wb = [];          // in b's order: is it a furnishing
  for (const [m, list] of Object.entries(F.boxes || {})) if (!NOSOLID.has(m)) { const bt = (F.bt || {})[m] || [];
    list.forEach((q, i) => { const f = furn(bt[i]); bfu.push(f); if (!skin.has(m) && !soft(bt[i])) (f ? wh : wb).push(q); }); }
  (F.lathes || []).forEach((L, j) => { const f = furn(L.t); bfu.push(f); if (!soft(L.t)) (f ? wh : wb).push(b[b.length - nl + j]); });
  const fl = b.filter((q, i) => !bfu[i] || q[4] - q[1] < 3);   // underfoot: not the furnishings (a rug stays)
  const p = (F.prisms || []).filter(P => !NOSOLID.has(P.m)), pw = p.filter(P => !soft(P.t));
  // 27 Nov: nor a wall's handrail (the hand goes over it; at the hip it narrowed the kitchen's flight to 40 cm and stopped a walk on its steps)
  HSOLID[fk] = { b, w: wb.concat(wh), p, pw, wb, fl, pb: pw.filter(P => !furn(P.t) && P.m !== "rail_white") };
  hLast = null;
}
function polyNear(pts, u, w, r) {          // inside the outline, or within r of its edge
  let inside = false, d2 = Infinity;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [ax, ay] = pts[j], [bx, by] = pts[i];
    if ((by > w) !== (ay > w) && u < (ax - bx) * (w - by) / (ay - by) + bx) inside = !inside;
    const ex = bx - ax, ey = by - ay, L = ex * ex + ey * ey, t = L ? Math.max(0, Math.min(1, ((u - ax) * ex + (w - ay) * ey) / L)) : 0;
    const dx = ax + t * ex - u, dy = ay + t * ey - w; d2 = Math.min(d2, dx * dx + dy * dy);
  }
  return inside || d2 < r * r;
}
function hBlocked(x, y, z, r = EYE_R, all = false, head = true) {    // room cm; all: the floors not drawn too, and not the ceilings' skins (walking); head false: not the furnishings
  for (const S_ of Object.values(HSOLID)) {
    if (!S_.g || (!all && !shown(S_.g))) continue;
    const bx = !all ? S_.b : head ? S_.w : S_.wb, px = !all ? S_.p : head ? S_.pw : S_.pb;
    for (const q of bx) if (x > q[0] - r && x < q[3] + r && y > q[1] - r && y < q[4] + r && z > q[2] - r && z < q[5] + r) return true;
    for (const P of px) {
      const [a, uw] = P.axis === "x" ? [x, [z, y]] : P.axis === "z" ? [z, [x, y]] : [y, [x, z]];
      if (a > P.a - r && a < P.b + r && polyNear(P.pts, uw[0], uw[1], r)) return true;
    }
  }
  return false;
}
let hLast = null;                           // the eye's last free place (room cm)
function houseCollide() {                   // true if it moved the eye
  const c = camera.position, p = [-c.x / M, c.y / M, c.z / M];
  if (!hBlocked(...p)) { hLast = p; return false; }
  let q = null;
  if (hLast && !hBlocked(...hLast)) {       // slide: each axis on its own, from the last free place
    q = hLast.slice(); for (const k of [0, 2, 1]) { const t = q.slice(); t[k] = p[k]; if (!hBlocked(...t)) q = t; }
  } else {                                  // a view that starts inside something: the nearest free spot round it
    search: for (let d = 5; d <= 120; d += 5) for (let a = 0; a < 16; a++) for (const dy of [0, -d, d]) {
      const t = [p[0] + Math.cos(a * Math.PI / 8) * d, p[1] + dy, p[2] + Math.sin(a * Math.PI / 8) * d];
      if (!hBlocked(...t)) { q = t; break search; } }
    if (!q) return false;
  }
  hLast = q; c.set(-q[0] * M, q[1] * M, q[2] * M); return true;
}
/* U7: Be there in the house's rooms is walking: WASD or the arrows (Q E turn), the stick on a phone, a drag looks. A body stopped
   at the knee, hip and eye, stepping up a stair (a rise to 35), following the floor down, sliding along what it meets; the next room's name,
   lights and draws follow you; a door opens as you reach it. the living room too */
const WALK = { keys: new Set(), stick: [0, 0], v: new THREE.Vector2(), feet: null, doorT: 0, warmT: 0, hinted: false, held: 0, pace: 1, tv: 0 };
const walking = () => (GS.RMODE === "stand" && !!ROOMV() || S.view === "livstand") && !GS.tween;   // and the living room's Be there
/* the living room is drawn on its own (geometry.py), so a walk takes its walls, furniture and flight from that: in from the hall,
   round it, up its stairs to the landing and back */
const LIV = () => R.HOUSE3.living;   // the living room's shell from the house file (house/model.py living_shell)
const FLIGHT = () => LIV().flight;
const livSolids = () => livWalls().concat(livFurn());
function livFurn() {                        // what stands in it (only the head meets it on a walk)
  return solidBoxes().map(q => [-q.max.x / M + 12, q.min.y / M, q.min.z / M + 12, -q.min.x / M - 12, q.max.y / M, q.max.z / M - 12]);   // three's x flipped; without the eye's 12 cm (the body has its own 18: the two closed the stairs' foot)
}
function livWalls() {                       // room cm [x0, y0, z0, x1, y1, z1]: its walls (the door's gap), the flight's open side, the ceiling, the pipe box
  const L = LIV(), b = L.solids.slice(), d = L.door;
  if (!doorOpen(HPARTS["door.living_door"])) b.push([d.a, -60, d.line, d.b, d.h, d.line + 6]);   // its door shut (it opens as you reach it)
  { const sc = R.STAIR_CURTAIN, s = sc && scShut(); if (s) { const t = sc.track_w, [s0, s1] = sc.side || [0, 0];   // the stair curtain drawn across stops you (one box round both would close the foot even drawn back)
    b.push([sc.x[0], -60, sc.z - t, sc.x[1], 240, sc.z]); if (sc.side) b.push([sc.x[0], -60, s0, sc.x[0] + t, 240, s1]); } }
  return b;
}
const livFloors = () => LIV().floors;      // its floor, each tread and the top landing (to walk on, not solid: a body rises onto them)
const nearLiving = (x, y, z) => x > -60 && x < R.W + 60 && z > R.WINDOW_Z - 60 && z < FLIGHT().zl1 + 30 && y < 560;
function livBlocked(x, y, z, r, head = true) {
  if (!nearLiving(x, y, z)) return false;
  for (const q of head ? livSolids() : livWalls()) if (x > q[0] - r && x < q[3] + r && y > q[1] - r && y < q[4] + r && z > q[2] - r && z < q[5] + r) return true;
  return false;
}
const BODY = [[55, 18], [105, 18], [STAND_EYE, 12]];
function bodyBlocked(x, feet, z, hs = BODY) {
  for (const [h, r] of hs) { const hd = h === STAND_EYE; if (hBlocked(x, feet + h, z, r, true, hd) || livBlocked(x, feet + h, z, r, hd)) return true; }   // the head 12 (a doorway's head clears it from the last stair)
  return false;
}
function floorAtCm(x, z, feet) {            // a foot, not a point: a hairline gap in a doorway's floor (bedrooms 2 and 3, the master) stopped a walk dead
  const f = floorAt1(x, z, feet); if (f > feet - 30) return f;
  let b = f; for (const [dx, dz] of [[8, 0], [-8, 0], [0, 8], [0, -8]]) b = Math.max(b, floorAt1(x + dx, z + dz, feet));
  return b > feet - 30 ? b : f;
}
function floorAt1(x, z, feet) {             // the top of what's underfoot: the highest at or under a step up (24: the stairs' 20, not a bed's base)
  let best = -Infinity;
  const under = q => { if (x > q[0] && x < q[3] && z > q[2] && z < q[5] && q[4] <= feet + 24 && q[4] > best) best = q[4]; };
  for (const S_ of Object.values(HSOLID)) if (S_.g) (S_.fl || S_.b).forEach(under);   // not onto the furnishings
  if (nearLiving(x, feet, z)) livFloors().forEach(under);
  return best;
}
function walkMove(side, fwd, turn, dt) {    // -1..1 each; true if the eye moved
  if (GS.tween) GS.tween = null;                  // a walk takes over from a fly still under way (keys wait for it; a direct step doesn't)
  const cam = camera.position, x0 = -cam.x / M, z0 = cam.z / M;
  if (WALK.feet === null) WALK.feet = cam.y / M - STAND_EYE;
  const d = controls.target.clone().sub(cam); d.y = 0; if (d.lengthSq() < 1e-8) d.set(0, 0, 1); d.normalize();
  if (turn) { const a = -turn * 1.8 * dt; d.applyAxisAngle(new THREE.Vector3(0, 1, 0), a); const t = controls.target.clone().sub(cam).applyAxisAngle(new THREE.Vector3(0, 1, 0), a); controls.target.copy(cam).add(t); }
  const sp = 140 * dt * (WALK.fast ? 2.2 : WALK.pace), sd = new THREE.Vector3(-d.z, 0, d.x);   // Shift hurries
  const mv = d.clone().multiplyScalar(fwd * sp).add(sd.multiplyScalar(side * sp));    // cm in three's axes
  let x = x0 - mv.x, z = z0 + mv.z;                                                    // room cm (x flipped)
  const blk = (x_, z_) => { const f_ = floorAtCm(x_, z_, WALK.feet);   // tested where it will stand, a step up taken
    if (!(f_ < WALK.feet - 6 && f_ > WALK.feet - 45)) return bodyBlocked(x_, Math.max(WALK.feet, f_), z_);
    // a step down: the chest and head tested where they'll be, the knee where it is
    return bodyBlocked(x_, f_, z_, BODY.slice(1)) || bodyBlocked(x_, WALK.feet, z_, BODY.slice(0, 1)); };
  /* a step down only on purpose: never by a slide along a wall, the living room's flight only facing down it, never off an edge
     (more than two treads, or no floor) */
  const L = FLIGHT(), here = floorAtCm(x0, z0, WALK.feet), ref = here > -Infinity ? here : WALK.feet;
  // the living room's flight, not the kitchen's under it on the same plan (its foot's rule stopped a walk up from the kitchen, 27 Nov)
  const onFlight = (x_, z_) => WALK.feet > -40 && x_ > L.x0 - 4 && x_ < L.x1 && z_ > L.z0 - 12 && z_ < L.zl1;
  const badDown = (x_, z_, slid) => {
    const f = floorAtCm(x_, z_, WALK.feet); if (!(f < ref - 6)) return false;    // level, or up a step: fine
    if (f < ref - 45 || slid) return true;
    /* from its top landing onto the treads only facing squarely down them (within about 30°); otherwise round the stairwell */
    const onto = z0 >= L.zl - 1.5 && z_ < L.zl - 1.5;
    return onFlight(x_, z_) && (z_ - z0) > -(onto ? 0.86 : 0.6) * Math.hypot(x_ - x0, z_ - z0);   // the flight runs down toward -z
  };
  let slid = false;
  if (!blk(x0, z0) && blk(x, z)) {   // free to step out of something you start in (Be there by the guitars)
    slid = true; if (!blk(x, z0)) z = z0; else if (!blk(x0, z)) x = x0; else { x = x0; z = z0; } }
  if ((x !== x0 || z !== z0) && badDown(x, z, slid)) { x = x0; z = z0; }
  /* stopped dead with an opening a little to one side: ease toward it and through, if 25 cm on is clear; never down a step */
  if (x === x0 && z === z0 && (fwd || side)) {
    const dx_ = -mv.x, dz_ = mv.z, l_ = Math.hypot(dx_, dz_) || 1, ux = dx_ / l_, uz = dz_ / l_, px = -uz, pz = ux;
    for (const o of [8, -8, 16, -16, 24, -24, 32, -32]) {
      const ax = x0 + px * o + ux * 25, az = z0 + pz * o + uz * 25;
      if (blk(ax, az) || badDown(ax, az, true) || blk(x0 + px * o, z0 + pz * o)) continue;
      const st = Math.sign(o) * Math.min(Math.abs(o), sp * 0.8), nx = x0 + px * st, nz = z0 + pz * st;
      if (!blk(nx, nz) && !badDown(nx, nz, true)) { x = nx; z = nz; }
      break;
    }
  }
  const fl = floorAtCm(x, z, WALK.feet);
  /* 27 Nov: up a step the feet follow quicker, never more than 10 behind: running up (more so at 120 frames a second) they trailed the
     treads by 20 to 30, past the 24 a step can reach, so the body met the next tread as a wall or lost the floor and fell to the hall */
  if (fl > -Infinity && fl > WALK.feet - 400) { WALK.feet += (fl - WALK.feet) * Math.min(1, dt * (fl > WALK.feet ? 30 : 12)); WALK.feet = Math.max(WALK.feet, fl - 10); }
  const ny = (WALK.feet + STAND_EYE) * M, moved = Math.abs(x - x0) + Math.abs(z - z0) > 1e-4 || Math.abs(ny - cam.y) > 1e-5 || !!turn;
  if (!moved) { walkDoors(x0, WALK.feet, z0); return false; }   // a shut door you're stopped against opens too (it opened only once a step had gone)
  const delta = v3(x, 0, z).sub(v3(x0, 0, z0)); delta.y = ny - cam.y;
  cam.add(delta); controls.target.add(delta); hLast = [x, ny / M, z];
  walkRoom(x, WALK.feet, z); warmNear(x, WALK.feet, z); walkDoors(x, WALK.feet, z);
  return true;
}
const WALK_VIEW = { lower_landing: "kitchen", lower_stairs: "kitchen", lower_store: "kitchen", kitchen_cupboard: "kitchen" };
// walked down the lower stairs, the lower floor's view (it stayed the hall's)
function walkRoom(x, feet, z) {             // walked into another room with its own view: be in it, where you stand
  const L = FLIGHT();
  // and only with your feet at its tread there: the flight climbs over the hall, and walking in the hall under it took you into the living room
  if (x > L.x0 - 4 && x < L.x1 && z > L.z0 - 12 && z < L.zl1 && feet < 200 && feet > -60 && feet > L.r * Math.max(0, (z - L.z0) / L.g) - 45) {   // not from the kitchen under it   // on the living room's flight: its room low down, the landing's view higher
    const want = feet < 60 ? "livstand" : "landing"; if (want !== S.view) enterRoom(want); return; }
  const LB = LIV().box;
  if (x > LB[0] && x < LB[1] && z > LB[2] && z < LB[3] + 2 && feet < 120 && feet > -60) {   // in the living room (not the kitchen under it)
    if (S.view !== "livstand" && z < LB[3] - 12) enterRoom("livstand"); return; }   // well past the door's line (to the hall's box, 45: no flicker in the doorway)
  const id = roomIn(x, z, r => Math.abs(feet - r[4]) <= 130);
  if (!id) { if (S.view !== OUTSIDE_V && outHere(x, feet, z)) { GS.hereRoom = null; enterRoom(OUTSIDE_V); } return; }   // N310: out of the front or back door
  if (id !== GS.hereRoom) { GS.hereRoom = id; brandPlace(); }
  const v = ROOM_VIEW[id] || WALK_VIEW[id]; if (v && v !== S.view && VIEWS[v] && VIEWS[v].box) enterRoom(v);
}
function roomIn(x, z, ok) {   // N908: the smallest room round a point: the cat cupboard is in the kitchen's box, and turning in it said "kitchen"
  let best = null, ba = Infinity;
  for (const [id, r] of Object.entries(R.HOUSE3.rooms || {})) {
    if (x < r[0] || x > r[1] || z < r[2] || z > r[3] || !ok(r, id)) continue;
    const a = (r[1] - r[0]) * (r[3] - r[2]); if (a < ba) { best = id; ba = a; } }
  return best;
}
function enterRoom(name, warm) {   // warm, the warm-up's visit there and back: no card shut, nothing resized, saved or shown
  if (!warm && GS.actId && typeof closeAct === "function") actLeave();
  const was = HOUSEV(S.view), chg = CHG.n; S.view = name;
  if (VIEWS[name] && VIEWS[name].box) GS.RMODE = "stand";   // walked out of the living room into the house's rooms: still walking
  if (houseG && was !== HOUSEV(name)) {                   // between the living room (drawn on its own) and the house's rooms
    houseG.visible = HOUSEV(name); setAbove(true); if (garden3d) garden3d.visible = HOUSEV(name);
    if (started) { FADE.hold = !!warm; applyLight(); FADE.hold = false; if (!warm) sizeRenderer(); } }
  FADE.hold = !!warm; applyFloors(); placeRoomLights(); FADE.hold = false; outdoor(); viewShadow(); CHG.n = chg; if (warm) return;   // N690: the same room from another: the mirrors stand
  syncRmode(); store.set(KEY, S); updateCaption(); brandPlace();
  qsa("[data-view]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.view === name)));
}
/* standing still while walking, each room is visited once off screen (there and back, nothing culled, a room a pause), so its
   shaders are ready before you get there */
const WARMED = new Set();
function warmSwitch() {
  if (S.view === "house") { if (warmHouse()) return true; if (!PARALLEL() || !houseG || !R.HOUSE3 || LOWD) return false;   // then each room, one at a time, beside the page
    const to = Object.keys(VIEWS).find(k => VIEWS[k].box && !WARMED.has(k + S.quality)); return !!to && !!warmTo(to); }
  if (!(GS.RMODE === "stand" || S.view === "livstand")) return false;
  const to = ["livstand", ...Object.keys(VIEWS).filter(k => VIEWS[k].box)].find(k => k !== S.view && !WARMED.has(k + S.quality));
  return !!to && warmRoom(to);
}
function warmAt(key, go, back) {   // a visit off screen: go there, ask for the shaders of what shows, come back
  if (!houseG || !R.HOUSE3 || LOWD || WARMED.has(key + S.quality)) return false; WARMED.add(key + S.quality);
  /* the room's shaders are only asked for (compileClipped, in its lights; one per set of cutting planes) and build in parallel
     where the browser can, into the frame's kind of target. N35: nothing drawn into the shadows, so they're kept */
  const was = gl.getRenderTarget(), su = gl.shadowMap.needsUpdate;
  if (!PRE.rt) { PRE.rt = new THREE.WebGLRenderTarget(1, 1); PRE.rt.isXRRenderTarget = true; PRE.rt.texture.colorSpace = gl.outputColorSpace; }
  if (!PRE.rtAO) PRE.rtAO = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: Q.T.msaa });
  let job = Promise.resolve(); const vis = [], pk = poolKeep();
  try { go(); scene.traverseVisible(o => { if (o.isMesh) vis.push(o); }); gl.setRenderTarget(postLive() ? PRE.rtAO : PRE.rt);
    /* N755: the garage's slab, hidden in the living room's view till you walk in from the hall, asked for there too (it built mid-walk) */
    const slab = []; if (S.view === "livstand") houseG.traverse(o => { if (o.isMesh && o.material && o.material.userData && o.material.userData.livPlain) slab.push(o); });
    job = capWait(Promise.all([compileClipped(camera, true), ...(slab.length ? [compileClipped(camera, false, slab)] : [])])); }
  finally { gl.setRenderTarget(was); back(); poolBack(pk); gl.shadowMap.needsUpdate = su; }
  WARMP.set(key + S.quality, job); WARMB = job; job.then(() => { if (WARMB === job) WARMB = null; geoWarm(vis); });   // N103: then its shapes   // the build's promise, so a room can wait for it
  dirty(); return true;
}
/* where the browser builds shaders in parallel, a room picked before its shaders are ready is built first ("Opening ..." on a
   toast) and shown when they are; one already built opens at once */
const WARMP = new Map(); let WARMB = null;
const capWait = (p, ms = 8000) => Promise.race([p.catch(() => {}), new Promise(r => setTimeout(r, ms))]);   // a build never holds the queue past 8 s   // a build's promise by view; WARMB: the one still building (one at a time)
const PARALLEL = () => !!(gl.extensions && gl.extensions.has("KHR_parallel_shader_compile"));
function warmTo(to) {   // the off-screen visit to a room from wherever you are (the house or a room), its build's promise
  const k = to + S.quality; if (WARMP.has(k)) return WARMP.get(k);
  if (S.view === "house") { const f = GS.hfloor; livShow();
    warmAt(to, () => enterRoom(to, true), () => { enterRoom("house", true); setAbove(false); GS.hfloor = f; applyFloors(); livingFromOutside(); }); }
  else warmRoom(to);
  return WARMP.get(k) || Promise.resolve();
}
let goWait = null;
function readyThen(to, go) {   // go now if the room's shaders are built (or can't be built ahead here), else build them first
  if (!PARALLEL() || !houseG || !R.HOUSE3 || LOWD || to === S.view || !VIEWS[to] || to === "house") return go();
  const k = to + S.quality, p = WARMP.get(k);
  if (WARMED.has(k) && !p) return go();
  const mine = goWait = { to }, t0 = performance.now();
  const job = p || warmTo(to), slow = setTimeout(() => { if (goWait === mine) toast("Opening " + (VIEWS[to].label || "the room").replace(/^The /, "the ") + " ..."); }, 250);
  Promise.race([job, new Promise(r => setTimeout(r, 20000))]).then(() => {
    clearTimeout(slow); if (goWait !== mine) return; goWait = null;   // another pick since: that one wins
    if (performance.now() - t0 > 250) { const t = qs("#r3d-toast"); if (t) t.hidden = true; }
    go(); });
}
function roomVisit(id, fn) {   // N690: a room as it is when you stand in it, off screen, and back (its shadows as they were)
  const v = S.view, rm = GS.RMODE, hr = GS.hereRoom, f = GS.hfloor, su = gl.shadowMap.needsUpdate, chg = CHG.n; const pk = poolKeep();
  try { if (v === "house") livShow(); GS.hereRoom = id === "living" ? null : id; enterRoom(id === "living" ? "livstand" : ROOM_VIEW[id], true); gl.shadowMap.needsUpdate = false; fn(); }
  finally { GS.hereRoom = hr; enterRoom(v, true); GS.RMODE = rm; if (v === "house") { setAbove(false); GS.hfloor = f; applyFloors(); livingFromOutside(); } else if (rm !== "stand") applyFloors();
    gl.shadowMap.needsUpdate = su; CHG.n = chg; poolBack(pk); }
}
function warmRoom(to) { const v = S.view, rm = GS.RMODE; return warmAt(to, () => enterRoom(to, true), () => { enterRoom(v, true); GS.RMODE = rm; }); }
/* N54: a pause at a time, the house warms the living room and each floor off screen too */
function warmHouse() {
  const f = GS.hfloor, to = ["livstand", "fl:ground", "fl:first", "fl:lower"].find(k => k !== "fl:" + f && !WARMED.has(k + S.quality));
  if (!to || !houseG || !R.HOUSE3 || LOWD) return false;
  livShow();   // put away from outside: shown for the visit, put away again after (warmAt keeps the shadows as they were)
  return to === "livstand" ? warmAt(to, () => enterRoom(to, true), () => { enterRoom("house", true); setAbove(false); livingFromOutside(); })
    : warmAt(to, () => { GS.hfloor = to.slice(3); applyFloors(); }, () => { GS.hfloor = f; applyFloors(); livingFromOutside(); });
}
/* N35: a room 1.5 m or less away (through a door, up or down its stairs) is visited as you walk up to it, one a step at most */
function warmNear(x, feet, z) {
  const now = performance.now(); if (now - WALK.warmT < 250) return; WALK.warmT = now;
  const N = 150, near = (x0, x1, z0, z1) => x > x0 - N && x < x1 + N && z > z0 - N && z < z1 + N, L = LIV().box, want = [];
  if (near(L[0], L[1], L[2], L[3]) && feet > -200 && feet < 320) want.push("livstand", "landing");   // and its stairs up to the landing
  for (const [id, r] of Object.entries(R.HOUSE3.rooms || {})) { const v = ROOM_VIEW[id] || WALK_VIEW[id]; if (v && VIEWS[v] && VIEWS[v].box && near(r[0], r[1], r[2], r[3]) && Math.abs(feet - r[4]) < 230) want.push(v); }
  want.find(v => v !== S.view && warmRoom(v));
}
/* the bin cupboards' doors always start shut, aren't remembered, open one at a time; "Open every door" leaves them. N413: the larder's
   and the cupboard's too (Emma: "leave the doors shut until i open"), a tap only, not one at a time */
const BINS = ["door.store_w", "door.store_e"], SHUT = [...BINS, "door.store_door", "door.cupboard_door", "door.airing_door", "door.garage_door"];
const shutDoor = k => SHUT.includes(k) || k.startsWith("door.cab_");   // N656: the kitchen cupboards' doors: a tap only, not kept
const scShut = () => { const g = SUGG_G.stairscurtain; return !!g && shown(g) && !S.scopen; };
function walkDoors(x, feet, z) {            // a shut door opens as you come up to it
  const now = performance.now(); if (now - WALK.doorT < 200) return; WALK.doorT = now;
  { const sc = R.STAIR_CURTAIN;              // and the stair curtain draws back as you come up to it
    if (sc && scShut() && feet < 60 && x > sc.x[0] - 80 && x < sc.x[1] + 20 && z > sc.z - 80 && z < (sc.side ? sc.side[1] : sc.z) + 20) { S.scopen = true; placeWork(); store.set(KEY, S); } }
  const w = new THREE.Vector3();
  for (const [pk, P] of Object.entries(HPARTS)) {
    /* the bin cupboards' doors open on a tap only */
    if (!pk.startsWith("door.") || shutDoor(pk) || doorOpen(P)) continue;
    P.g.getWorldPosition(w); const dx = -w.x / M - x, dz = w.z / M - z, dy = w.y / M - feet;
    if (Math.hypot(dx, dz) < 95 && dy > -40 && dy < 220) swingDoor(pk, true);
  }
}
function walkTick(dt) {
  if (!walking()) { WALK.feet = null; WALK.v.set(0, 0); return false; }
  if (!houseG && R.HOUSE && (WALK.keys.size || WALK.stick[0] || WALK.stick[1])) { buildHouse(); reshadow(); applyFloors(); }
  outWalkSet();   // N310: the drive, the alley and the back garden to walk on   // the living room opened on its own: the house to walk out into
  const k = WALK.keys, f = (k.has("f") ? 1 : 0) - (k.has("b") ? 1 : 0) + WALK.stick[1], sd = (k.has("r") ? 1 : 0) - (k.has("l") ? 1 : 0) + WALK.stick[0];
  const want = new THREE.Vector2(sd, f); if (want.lengthSq() > 1) want.normalize();
  WALK.v.lerp(want, Math.min(1, dt * 12));   // eases in and out (snappier, as a game's walk: was 8)
  /* a short press a careful step; held over half a second the walk eases up to half as quick again (1.4 to 2.1 m/s) */
  WALK.held = want.lengthSq() > 0.25 ? WALK.held + dt : 0;
  { const u = Math.min(1, Math.max(0, WALK.held - 0.5)); WALK.pace = 1 + 0.5 * u * u * (3 - 2 * u); }
  /* a turn eases in and out as the walk does */
  WALK.tv += ((k.has("tr") ? 1 : 0) - (k.has("tl") ? 1 : 0) - WALK.tv) * Math.min(1, dt * 9);
  const turn = Math.abs(WALK.tv) < 1e-3 ? 0 : WALK.tv;
  if (WALK.v.lengthSq() < 1e-5 && !turn) { WALK.tv = 0; if (WALK.feet === null) WALK.feet = camera.position.y / M - STAND_EYE; return false; }
  return walkMove(WALK.v.x, WALK.v.y, turn, dt);
}
/* the phone's stick (bottom left), in every view: walking it walks you; over the house, a floor and Above it moves the map
   (mapKeys); in a view from your eyes it stands you there and walks on */
const COARSE = !!(window.matchMedia && matchMedia("(pointer: coarse)").matches);
const STICK = document.createElement("div"); STICK.className = "r3d-stick"; STICK.hidden = true; STICK.setAttribute("aria-hidden", "true"); STICK.innerHTML = "<i></i>"; root.append(STICK);
let stickId = null, stickC = [0, 0];
function stickMove(e) { let dx = e.clientX - stickC[0], dy = e.clientY - stickC[1]; const RR = 44, l = Math.hypot(dx, dy); if (l > RR) { dx *= RR / l; dy *= RR / l; }
  STICK.style.setProperty("--x", dx + "px"); STICK.style.setProperty("--y", dy + "px"); WALK.stick = [dx / RR, -dy / RR];
  if (!walking() && Math.hypot(dx, dy) > RR * 0.35) startWalk(); dirty(); }
STICK.addEventListener("pointerdown", e => { stickId = e.pointerId; STICK.classList.add("held"); try { STICK.setPointerCapture(e.pointerId); } catch (err) { /* the pointer already gone */ } const r = STICK.getBoundingClientRect(); stickC = [r.left + r.width / 2, r.top + r.height / 2]; stickMove(e); e.preventDefault(); });
STICK.addEventListener("pointermove", e => { if (e.pointerId === stickId) stickMove(e); });
const stickEnd = e => { if (e.pointerId !== stickId) return; stickId = null; STICK.classList.remove("held"); WALK.stick = [0, 0]; STICK.style.setProperty("--x", "0px"); STICK.style.setProperty("--y", "0px"); };
STICK.addEventListener("pointerup", stickEnd); STICK.addEventListener("pointercancel", stickEnd);
/* N175: on a PC the stick steps aside once the keys walk, back when the mouse comes near it */
if (!COARSE) { addEventListener("keydown", e => { if (/^(Key[WASDQE]|Arrow)/.test(e.code) && !/input|textarea|select/i.test(e.target.tagName)) root.classList.add("keyed"); });
  addEventListener("mousemove", e => { if (!root.classList.contains("keyed")) return; const r = STICK.getBoundingClientRect();
    if (Math.hypot(e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2) < 170) root.classList.remove("keyed"); }); }
function syncStick() {
  const on = GS.RMODE === "stand" && !!ROOMV() || S.view === "livstand"; STICK.hidden = !(COARSE && S.view !== "house" || on); root.classList.toggle("walking", on && COARSE); root.classList.toggle("standing", on);   // N368: standing, the figure steps aside   // the stick on touch in a room or a view (N365: not over the whole house or a floor: a drag moves the map there); N331: on a computer only once you walk
  if (on && !WALK.hinted) { WALK.hinted = true;   // N117: once on a device again, and short (it once had it each visit)
    const seen = store.raw("demma-walkhint") === "1"; store.put("demma-walkhint", "1");
    if (!seen) setTimeout(() => toast(COARSE ? "Stick to walk, drag to look" : "W A S D to walk, drag to look"), 700); }
}
function collide(p = camera.position) {    // true if it moved the eye
  let moved = false;
  if (ROOMV()) return p === camera.position ? houseCollide() : false;   // the living room's furniture isn't in the other rooms; the house's own pieces are
  for (const b of solidBoxes()) {
    if (p.y > b.max.y + 0.05 || p.y < b.min.y - 0.2) continue;
    if (p.x <= b.min.x || p.x >= b.max.x || p.z <= b.min.z || p.z >= b.max.z) continue;
    const dx0 = p.x - b.min.x, dx1 = b.max.x - p.x, dz0 = p.z - b.min.z, dz1 = b.max.z - p.z, m = Math.min(dx0, dx1, dz0, dz1);
    if (m === dx0) p.x = b.min.x; else if (m === dx1) p.x = b.max.x; else if (m === dz0) p.z = b.min.z; else p.z = b.max.z;
    moved = true;
  }
  return moved;
}
/* a double-tap on the floor stands you there at eye height (155), facing the room's middle */
function floorHop(e) {
  if (R.HOUSE3) { const out = mapOut(e); if (out) return mapCentre(e, out);   // N168: a PC's double-click on the house's outside centres on that spot (19)
    const sp = spotAt(e); return sp ? goStand(sp.x, sp.fy, sp.z) : mapCentre(e); }   // from any view, stand where you double-click (over the house, no room there: centre on it)
  ray.setFromCamera(ndc(e), camera);
  const hit = ray.intersectObjects(scene.children, true).find(h => h.object.isMesh && shown(h.object) && !clippedAt(h));
  const KB = ROOMV();
  if (KB) {   // in the house's rooms too (it used the living room's floor, at 0: only the ground floor answered)
    if (!hit || !hit.face || GS.RMODE === "above" || GS.RMODE === "alone") return false;
    const n = hit.face.normal.clone().transformDirection(hit.object.matrixWorld), rr = (R.HOUSE3.rooms || {})[VIEW_ROOM[S.view]], fy = rr ? rr[4] : KB[2];
    if (n.y < 0.7 || hit.point.y / M > fy + 40) return false;                       // only the floor (or a rug on it)
    const x = -hit.point.x / M, z = hit.point.z / M, d = controls.target.clone().sub(camera.position); d.y = 0;
    if (d.lengthSq() < 1e-8) d.set(0, 0, 1); d.normalize();
    flyTo([x, fy + STAND_EYE, z], [x - d.x / M, fy + STAND_EYE - 10, z + d.z / M], GS.baseFov, false, false, 700); walked = true;
    return true;
  }
  const f = floorAt(e); if (!f || (hit && hit.point.y > 0.03)) return false;     // only the floor itself
  const p = v3(f.x, 155, f.z); clampRoom(p); collide(p); const x = -p.x / M, z = p.z / M;
  const cx = R.W / 2, cz = (R.WINDOW_Z + R.ALC_D) / 2, far = Math.hypot(x - cx, z - cz) < 60;
  const at = far ? [R.ALC_W / 2, 110, R.ALC_D] : [cx, 100, cz];
  if (S.cam === "look") { S.cam = "orbit"; applyCam(false); syncButtons(); }
  flyTo([x, 155, z], at, 60, false, false, 900); walked = true;
  return true;
}
/* a double-click (double-tap) on any floor you can see stands you there (Be there); the figure in the corner drops you where you
   let go, a ring showing where. The spot: the floor under the pointer (under a rug or bed, the nearest place a body fits), or through a
   roof or wall the first floor down with a room you can stand in */
function standRoomAt(x, y, z) {             // [the room, its floor's level] at a point in the house (cm), if it's one you can stand in
  if (!R.HOUSE3) return null;
  const LB = LIV().box;
  if (x > LB[0] && x < LB[1] && z > LB[2] && z < LB[3] && y > -30 && y < 245) return ["living", 0];
  const id = roomIn(x, z, (r, k) => y >= r[4] - 30 && y <= r[4] + 245 && (ROOM_VIEW[k] || WALK_VIEW[k]));   // N908: the smallest
  return id ? [id, R.HOUSE3.rooms[id][4]] : null;
}
function spotAt(e) {                        // where a double-click or the figure would stand you: {x, z, fy, id}, or null
  if (!R.HOUSE3) return null;
  ray.setFromCamera(ndc(e), camera);
  const cut = q => RPLANES.some(pl => pl.distanceToPoint(q) < 0);
  const h = ray.intersectObjects(scene.children, true).find(q => q.object.isMesh && shown(q.object) && q.object.material && q.object.material.visible !== false
    && !["glass", "contact"].includes(q.object.material.userData && q.object.material.userData.hk) && !cut(q.point) && !clippedAt(q));
  if (h && h.distance < 60) {
    const p = h.point.clone().addScaledVector(ray.ray.direction, -0.05);   // 5 cm back toward the eye: this side of a wall
    const r = standRoomAt(-p.x / M, p.y / M - 1, p.z / M);
    if (r) return { x: -p.x / M, z: p.z / M, fy: r[1], id: r[0] };
  }
  for (const [fk, fy] of [["first", 260], ["ground", 0], ["lower", -260]]) {   // through the roof, or from a floor above: the first floor down
    if (HFLOOR[fk] && !shown(HFLOOR[fk]) && !(fk === "ground" && !(houseG && houseG.visible))) continue;
    const q = new THREE.Vector3(); if (!ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), -fy * M), q)) continue;
    const r = standRoomAt(-q.x / M, fy + 1, q.z / M); if (r) return { x: -q.x / M, z: q.z / M, fy, id: r[0] };
  }
  return null;
}
function freeSpot(x, fy, z) {               // the nearest place a body fits on the floor itself (not on the bed or in a wardrobe), within 1.5 m
  const fits = (X, Z) => !bodyBlocked(X, fy, Z) && floorAtCm(X, Z, fy) <= fy + 6 && !!standRoomAt(X, fy + 1, Z);
  if (fits(x, z)) return [x, z];
  for (let r = 15; r <= 150; r += 15) for (let a = 0; a < 16; a++) {
    const t = a / 16 * Math.PI * 2, X = x + Math.cos(t) * r, Z = z + Math.sin(t) * r;
    if (fits(X, Z)) return [X, Z];
  }
  return [x, z];
}
const roomName = id => id === "living" ? "Living room" : id === "garden" ? "Garden" : ((Object.values(R.HOUSE3.floors).flatMap(F => F.labels || []).find(l => l.id === id) || {}).name || "");
function goStand(x, fy, z, look, dur) {      // Be there at (x, z) on the floor at fy, facing look ([dx, dz]) or on the way the eye came
  const r = standRoomAt(x, fy + 1, z); if (!r) return false;
  [x, z] = freeSpot(x, fy, z);
  let [dx, dz] = look || (() => {                 // the way you were looking (from straight above: up the screen), as Street View does
    const f = new THREE.Vector3(); camera.getWorldDirection(f); if (Math.hypot(f.x, f.z) < 0.35) f.set(0, 1, 0).applyQuaternion(camera.quaternion);
    return [-f.x * 100, f.z * 100]; })();
  if (Math.hypot(dx, dz) < 20) { const rr = r[0] === "living" ? [0, R.W, R.WINDOW_Z, R.ALC_D] : R.HOUSE3.rooms[r[0]]; dx = (rr[0] + rr[1]) / 2 - x; dz = (rr[2] + rr[3]) / 2 - z; }
  if (Math.hypot(dx, dz) < 1) { dx = 0; dz = -1; }
  const l = Math.hypot(dx, dz); dx /= l; dz /= l;
  if (GS.actId && typeof closeAct === "function") actLeave();
  GS.hereRoom = r[0];
  const v = r[0] === "living" ? "livstand" : ROOM_VIEW[r[0]] || WALK_VIEW[r[0]];
  if (v === "livstand") { if (S.view !== v) setView(v); standLook(true);
    flyTo([x, STAND_EYE, z], [x + dx * 100, STAND_EYE - 10, z + dz * 100], STAND_FOV, false, false, dur || GO_MS); }
  else { GS.standSpot = [x, z, dx, dz, dur]; if (S.view !== v) setView(v); setRmode("stand"); }
  walked = true; dirty(); return true;
}
/* a view from your own eyes (a room's In it, the living room's From the sofa, the window ...): a walk key or the stick stands you there */
const eyeView = () => (!!ROOMV() && GS.RMODE === "in") || (!ROOMV() && !!VIEWS[S.view] && !VIEWS[S.view].above && S.view !== "house" && S.view !== "livstand");
function startWalk() {                      // a walk key in a room's In it: stand where you are, then walk on
  if (!R.HOUSE3 || GS.tween || !eyeView()) return false;
  const c = camera.position, d = controls.target.clone().sub(c), x = -c.x / M, z = c.z / M, r = standRoomAt(x, c.y / M - 120, z);
  return !!r && goStand(x, r[1], z, [-d.x, d.z], 300);   // down to your eyes in 0.3 s, then on
}
/* the figure: drag it over the house, a ring and the room's name show where it would put you down, let go to stand there */
const PEG = document.createElement("button"); PEG.type = "button"; PEG.className = "r3d-peg"; PEG.id = "r3d-peg";
PEG.innerHTML = '<span class="ms" aria-hidden="true">person</span><span class="t" aria-hidden="true">Be there</span>'; PEG.title = "Tap to stand in it, or drag me to where you want to stand";
PEG.setAttribute("aria-label", "Drop in: drag the figure onto the house to stand there"); root.append(PEG);
const PEGM = { id: null, moved: false, x0: 0, y0: 0, s: null, ghost: null, ring: null };
let pegRaf = 0, pegEv = null;
function pegShow(e, now) {                  // the ghost follows at once; where it would land is worked out once a frame (a phone's moves come faster)
  const r = stage.getBoundingClientRect(), cv = canvas.getBoundingClientRect(), g = PEGM.ghost;
  g.style.left = (e.clientX - r.left) + "px"; g.style.top = (e.clientY - r.top) + "px";
  if (!now) { pegEv = { clientX: e.clientX, clientY: e.clientY }; if (!pegRaf) pegRaf = requestAnimationFrame(() => { pegRaf = 0; if (PEGM.ghost && pegEv) pegShow(pegEv, true); }); return; }
  const over = e.clientX >= cv.left && e.clientX <= cv.right && e.clientY >= cv.top && e.clientY <= cv.bottom;
  const sp = PEGM.s = over ? spotAt(e) : null;
  g.classList.toggle("ok", !!sp); g.querySelector("b").textContent = sp ? roomName(sp.id) : over ? "Not a room to stand in" : "";
  if (!PEGM.ring) { PEGM.ring = new THREE.Mesh(new THREE.RingGeometry(0.17, 0.26, 40), new THREE.MeshBasicMaterial({ color: "#ffd54a", transparent: true, opacity: 0.95, depthTest: false, toneMapped: false, side: THREE.DoubleSide }));
    PEGM.ring.rotation.x = -Math.PI / 2; PEGM.ring.renderOrder = 999; PEGM.ring.raycast = () => {}; scene.add(PEGM.ring); }
  PEGM.ring.visible = !!sp; if (sp) PEGM.ring.position.copy(v3(sp.x, sp.fy + 2, sp.z));
  dirty();
}
function pegEnd() { if (PEGM.ghost) PEGM.ghost.remove(); PEGM.ghost = null; if (PEGM.ring) PEGM.ring.visible = false; root.classList.remove("pegging"); dirty(); }
PEG.addEventListener("pointerdown", e => { if (e.button > 0) return; PEGM.id = e.pointerId; PEGM.x0 = e.clientX; PEGM.y0 = e.clientY; PEGM.moved = false;
  try { PEG.setPointerCapture(e.pointerId); } catch (er) { /* the pointer already gone */ } e.preventDefault(); });
PEG.addEventListener("pointermove", e => {
  if (e.pointerId !== PEGM.id || (!PEGM.moved && Math.hypot(e.clientX - PEGM.x0, e.clientY - PEGM.y0) < 6)) return;
  if (!PEGM.moved) { PEGM.moved = true; root.classList.add("pegging"); if (GS.actId) closeAct();
    PEGM.ghost = document.createElement("div"); PEGM.ghost.className = "r3d-pegghost"; PEGM.ghost.setAttribute("aria-hidden", "true");
    PEGM.ghost.innerHTML = '<span class="ms">person</span><b></b>'; stage.append(PEGM.ghost); }
  pegShow(e);
});
PEG.addEventListener("pointerup", e => {
  if (e.pointerId !== PEGM.id) return; PEGM.id = null;
  if (!PEGM.moved) { pegTap(); return; }
  if (PEGM.ghost) pegShow(e, true); const sp = PEGM.s; pegEnd();
  if (sp) goStand(sp.x, sp.fy, sp.z); else toast("Drop it on a room's floor");
});
PEG.addEventListener("pointercancel", e => { if (e.pointerId === PEGM.id) { PEGM.id = null; pegEnd(); } });
PEG.addEventListener("click", e => { if (e.detail === 0) pegTap(); });   // from the keyboard
function pegTap() {   // N368: a tap stands you in the room you're looking at, or walks in at the front door over the house; a drag still drops you anywhere
  const st = qs('#r3d-rmode:not([hidden]) [data-rmode="stand"]');
  if (st) st.click(); else if (S.view === "house") goRoom("hall"); else toast("Drag the figure onto the house to stand there");
}
function walk(kind, k = 1) {        // about 15 cm a press on the floor plane; turns 10°; up and down 10 cm; k < 1 while a button's held
  if (GS.tween) return;
  if (!houseG && R.HOUSE && walking()) { buildHouse(); reshadow(); applyFloors(); }   // as walkTick
  if (walking()) { const m = { f: [0, 1], b: [0, -1], l: [-1, 0], r: [1, 0] }[kind], t = { tl: -1, tr: 1 }[kind];   // as a walk, by its rules
    if (m || t) { walkMove(m ? m[0] : 0, m ? m[1] : 0, t || 0, (t ? 0.1 : 0.11) * k); controls.update(); dirty(); syncEye(); } return; }
  if (S.view === "house" || (ROOMV() && (GS.RMODE === "above" || GS.RMODE === "alone"))) { glide(kind, k); return; }   // over the house the keys glide over it
  walked = true; controls.maxDistance = 6;
  const fwd = controls.target.clone().sub(camera.position); fwd.y = 0;
  if (fwd.lengthSq() < 1e-8) fwd.set(0, 0, 1);
  fwd.normalize();
  const side = new THREE.Vector3(-fwd.z, 0, fwd.x), step = 0.15 * k;
  if (kind === "tl" || kind === "tr") {
    const off = controls.target.clone().sub(camera.position).applyAxisAngle(new THREE.Vector3(0, 1, 0), (kind === "tl" ? 1 : -1) * Math.PI / 18 * k);
    controls.target.copy(camera.position).add(off);
  } else if (kind === "u" || kind === "dn") {
    const dy = (kind === "u" ? 1 : -1) * 0.1 * k, y = camera.position.y + dy;
    if (y / M < 30 || y / M > R.CEIL - 10) return;
    camera.position.y = y; controls.target.y += dy;
  } else {
    const d = kind === "f" ? fwd.multiplyScalar(step) : kind === "b" ? fwd.multiplyScalar(-step) : kind === "r" ? side.multiplyScalar(step) : side.multiplyScalar(-step);
    camera.position.add(d); controls.target.add(d);
  }
  clampRoom(camera.position); clampRoom(controls.target, true); collide();
  controls.update(); dirty(); syncEye();
}
function glide(kind, k = 1) {   // over the whole house or a room from above, the keys move over it as a map does (they stepped the eye into the
  const cam = camera.position, t = controls.target, dist = cam.distanceTo(t);   // living room's box); Q and E turn round it, R and F come closer or go back
  if (kind === "tl" || kind === "tr") { const a = (kind === "tl" ? 1 : -1) * Math.PI / 24 * k, off = cam.clone().sub(t).applyAxisAngle(new THREE.Vector3(0, 1, 0), a); cam.copy(t).add(off); }
  else if (kind === "u" || kind === "dn") { const off = cam.clone().sub(t).multiplyScalar(kind === "u" ? 0.92 : 1.08); if (off.length() > 1.5) cam.copy(t).add(off); }
  else {
    const fwd = t.clone().sub(cam); fwd.y = 0;
    if (fwd.length() < 0.2 * dist) { fwd.set(0, 1, 0).applyQuaternion(camera.quaternion); fwd.y = 0; }   // looking straight down: the screen's up
    fwd.normalize(); const side = new THREE.Vector3(-fwd.z, 0, fwd.x), step = dist * 0.035 * k * (WALK.fast ? 2.5 : 1);
    const d = kind === "f" ? fwd.multiplyScalar(step) : kind === "b" ? fwd.multiplyScalar(-step) : kind === "r" ? side.multiplyScalar(step) : side.multiplyScalar(-step);
    cam.add(d); t.add(d);
  }
  controls.update(); dirty();
}
const WALK_KEYS = { w: "f", arrowup: "f", s: "b", arrowdown: "b", a: "l", arrowleft: "l", d: "r", arrowright: "r", q: "tl", e: "tr",
                    r: "u", f: "dn", pageup: "u", pagedown: "dn" };   // R and F (or Page Up and Down) go up and down
/* the camera's height, how a drag moves it, and the move buttons on the room */
function lift(cm) {          // the eye to a height in cm, still looking the same way
  GS.tween = null; walked = true; controls.maxDistance = 6;
  const y = Math.max(30, Math.min(R.CEIL - 10, cm)) * M, dy = y - camera.position.y;
  camera.position.y = y; controls.target.y += dy;
  clampRoom(camera.position); clampRoom(controls.target, true); controls.update(); dirty(); syncEye();
}
function levelView() {       // look straight ahead, no tilt
  const d = controls.target.clone().sub(camera.position); d.y = 0;
  if (d.lengthSq() < 1e-6) return;
  controls.target.y = camera.position.y; controls.update(); dirty();
}
function seatLook() {        // "look round from here": the point you turn round sits just in front of your eye; circling: 2.2 m on
  const d = controls.target.clone().sub(camera.position);
  if (d.lengthSq() < 1e-8) d.set(0, 0, 1);
  controls.target.copy(camera.position).addScaledVector(d.normalize(), S.cam === "look" ? 0.35 : 2.2);
  clampRoom(controls.target, true); controls.update(); dirty();
}
function applyCam(reseat = true) {
  const look = S.cam === "look";
  controls.enableZoom = !look; controls.rotateSpeed = look ? 0.4 : 0.55;
  controls.enableRotate = !inPlace();   // turning on the spot is ours (lookTurn), not the orbit's
  if (reseat) seatLook();
}
/* in the house's rooms a finger's drag turns the view where you stand as a photo sphere (you drag the world, a pixel of drag a
   pixel of view), the tilt short of straight up or down; two fingers pinch the lens; the whole house and the living room's views orbit.
   N207: a mouse held down looks the way it moves (right looks right, up looks up), MLOOK_DEG a pixel whatever the screen; let go and it's
   free. An orbit's mouse drag moves the eye the way you drag, as the whole house's swing (V4.1) */
const inPlace = () => S.cam === "look" || (!!ROOMV() && GS.RMODE === "in");
const LD_ = { ids: new Set(), id: null, x: 0, y: 0 };
const MLOOK_DEG = 0.1;   // a mouse: degrees a pixel at a 70° lens (a narrower lens finer)
function lookTurn(dx, dy, deg = camera.fov / Math.max(1, canvas.clientHeight)) {
  const k = deg * Math.PI / 180, cam = camera.position;
  const d = controls.target.clone().sub(cam), len = d.length() || 0.35; d.normalize();
  d.applyAxisAngle(new THREE.Vector3(0, 1, 0), dx * k);                                   // drag right: the room comes with it (you turn left)
  const r = new THREE.Vector3().crossVectors(d, new THREE.Vector3(0, 1, 0)).normalize(), el = Math.asin(Math.max(-1, Math.min(1, d.y)));
  const t_ = Math.max(-1.45, Math.min(1.45, el + dy * k)) - el; d.applyAxisAngle(r, t_);   // drag down: you look up
  controls.target.copy(cam).addScaledVector(d, len); controls.update(); dirty(); syncEye();
}
canvas.addEventListener("pointerdown", e => { LD_.ids.add(e.pointerId); controls.enableRotate = !inPlace();   // before the orbit sees it (capture)
  controls.rotateSpeed = Math.abs(controls.rotateSpeed) * (e.pointerType === "mouse" ? -1 : 1);
  if (!inPlace() || GS.tween || LD_.ids.size > 1 || (e.pointerType === "mouse" && e.button !== 0)) { LD_.id = null; return; }
  LD_.id = e.pointerId; LD_.x = e.clientX; LD_.y = e.clientY; }, true);
addEventListener("pointermove", e => { if (e.pointerId !== LD_.id || !inPlace()) return; const dx = e.clientX - LD_.x, dy = e.clientY - LD_.y; LD_.x = e.clientX; LD_.y = e.clientY; if (dx || dy) (e.pointerType === "mouse" ? lookPend : lookTurn)(dx, dy); });
/* a mouse's bursty moves gather and are let out over the next frames (a 35 ms ease); N207: turned the way it moved */
const LOOKP = [0, 0];
function lookPend(dx, dy) { LOOKP[0] += dx; LOOKP[1] += dy; dirty(); }
function lookTick(dt) {
  if (!LOOKP[0] && !LOOKP[1]) return false;
  if (GS.tween || !inPlace()) { LOOKP[0] = LOOKP[1] = 0; return false; }
  const f = 1 - Math.exp(-Math.max(dt, 1 / 240) / 0.035);
  let dx = LOOKP[0] * f, dy = LOOKP[1] * f;
  if (Math.abs(LOOKP[0] - dx) < 0.05 && Math.abs(LOOKP[1] - dy) < 0.05) { dx = LOOKP[0]; dy = LOOKP[1]; }
  LOOKP[0] -= dx; LOOKP[1] -= dy; lookTurn(-dx, -dy, MLOOK_DEG * camera.fov / 70); return true;
}
for (const ev of ["pointerup", "pointercancel"]) addEventListener(ev, e => { LD_.ids.delete(e.pointerId); if (e.pointerId === LD_.id) LD_.id = null; });
let eyeT = 0;
function syncEye() {         // the height slider follows the camera
  const now = performance.now(); if (now - eyeT < 80) return; eyeT = now;
  const i = qs("#r3d-eye"), o = qs("#r3d-eyeout"); if (!i || document.activeElement === i) return;
  const cm = Math.round(camera.position.y / M); i.value = Math.min(220, Math.max(40, cm)); if (o) o.textContent = cm > 220 ? "above the room" : `${cm} cm`;
}
function applyPad() { const p = qs("#r3d-pad"); if (p) p.hidden = !S.pad; }
/* U2, the wheel walks as far as it turns; a pinch (Ctrl + wheel) changes the lens (25°–100°) */
const lens = f => { if (GS.tween) return; camera.fov = Math.max(25, Math.min(100, f)); camera.updateProjectionMatrix(); dirty(); };   // the lens as seen (a phone's portrait widening included)
canvas.addEventListener("wheel", e => {
  if (S.cam !== "look") return;
  e.preventDefault();
  if (e.ctrlKey && (GS.RMODE === "stand" || S.view === "livstand")) { lens(camera.fov * Math.exp(e.deltaY * 0.0012)); return; }
  const k = Math.min(1.5, Math.abs(e.deltaY) / 100); if (k > 0.002) walk(e.deltaY < 0 ? "f" : "b", k);   // 0.02 before; the eased wheel comes in small steps
}, { passive: false });
const PINCH = new Map(); let pinch0 = null;
canvas.addEventListener("pointerdown", e => { if (e.pointerType === "touch") PINCH.set(e.pointerId, [e.clientX, e.clientY]); if (PINCH.size === 2) { const [a, b] = [...PINCH.values()]; pinch0 = [Math.hypot(a[0] - b[0], a[1] - b[1]), camera.fov]; } });
canvas.addEventListener("pointermove", e => { if (!PINCH.has(e.pointerId)) return; PINCH.set(e.pointerId, [e.clientX, e.clientY]);
  if (pinch0 && PINCH.size === 2 && S.cam === "look" && (GS.RMODE === "stand" || S.view === "livstand")) { const [a, b] = [...PINCH.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (d > 10) lens(pinch0[1] * pinch0[0] / d); } });
["pointerup", "pointercancel", "pointerleave"].forEach(t => canvas.addEventListener(t, e => { PINCH.delete(e.pointerId); if (PINCH.size < 2) pinch0 = null; }));
["pointerdown", "pointermove", "keydown", "wheel"].forEach(t => root.addEventListener(t, e => { if (t !== "pointermove" || e.buttons) PRE.idleT = performance.now(); }, { passive: true, capture: true }));   // a mouse just moving over the room doesn't hold up the warm-up   // the shader warm-up waits while you use the room
let padT = null;             // a move button held down keeps moving, in smaller steps
const padStop = () => { if (padT) { if (padT.k) WALK.keys.delete(padT.k); clearTimeout(padT.t); clearInterval(padT.i); padT = null; } };
root.addEventListener("pointerdown", e => {
  const b = e.target.closest("[data-walk]"); if (!b) return;
  e.preventDefault(); padStop(); const k = b.dataset.walk;
  if ("fblr".includes(k) || k === "tl" || k === "tr") { if (walking() || startWalk()) { WALK.keys.add(k); padT = { k }; dirty(); return; } }   // held, a walk eased every frame (it stepped every 60 ms)
  walk(k);
  padT = { t: setTimeout(() => { if (padT) padT.i = setInterval(() => walk(k, 0.4), 60); }, 300) };
});
["pointerup", "pointercancel"].forEach(ev => document.addEventListener(ev, padStop)); window.addEventListener("blur", padStop);
document.addEventListener("keydown", e => {   // the page's too (not only once the 3D has the focus)
  WALK.fast = e.shiftKey;
  if (!(e.target === document.body || root.contains(e.target))) return;
  if (e.altKey || e.ctrlKey || e.metaKey || /^(input|select|textarea)$/i.test(e.target.tagName)) return;
  if (e.target.tagName === "BUTTON" && !e.target.dataset.walk && e.key.startsWith("Arrow")) return;   // arrows still move between buttons
  let k = WALK_KEYS[e.key.toLowerCase()]; if (!k) return;
  e.preventDefault();
  if ((k === "l" || k === "r") && e.key.startsWith("Arrow") && (walking() || (ROOMV() && GS.RMODE === "in"))) k = k === "l" ? "tl" : "tr";   // in a room ← → turn, as a game's (A and D step aside)
  if (walking()) { if (k !== "u" && k !== "dn") WALK.keys.add(k); dirty(); return; }   // held, not a step a press
  if (["f", "b", "l", "r", "tl", "tr"].includes(k) && startWalk()) { WALK.keys.add(k); return; }   // in a room, a walk key stands you there and walks on; a turn key too (it turned 10° a key repeat, half a second late)
  walk(k);
});
document.addEventListener("keyup", e => { WALK.fast = e.shiftKey; const k = WALK_KEYS[e.key.toLowerCase()]; if (k) { WALK.keys.delete(k); if (k === "l" || k === "r") WALK.keys.delete("t" + k); } });
window.addEventListener("blur", () => { WALK.keys.clear(); WALK.stick = [0, 0]; });
canvas.addEventListener("pointerdown", () => { canvas.focus({ preventScroll: true }); if (tourSt) tourEnd(); if (SH) SH.own = true; });   // touching the room ends the tour; "Watch it open" carries on, the camera yours
function setView(name, instant, dur) {
  const fitted = name === "house" && typeof fitHouseView === "function" && fitHouseView();   // N159: the house framed to the screen (N171: a phone's too)
  if (name === "room" && typeof fitRoomView === "function") fitRoomView();   // N186: the living room's Above too
  const v = VIEWS[name] || VIEWS.window, wasHouse = HOUSEV(S.view);
  if (name !== "house" && typeof welcome === "function") try { welcome(false); } catch (e) { caught(e, "welcome"); }   // going in puts the welcome away
  if (name !== S.view && GS.actId && typeof closeAct === "function") actLeave();   // a piece's card doesn't follow you to another room
  S.view = name;
  if (GS.RMODE !== "in") setRmode("in", true);                               // a new view starts in the room
  standLook(!!v.stand);                                                     // the living room's Be there looks round from where you stand
  let p = v[S.site] || v;
  if (name === "house" && camera.aspect < 1.2 && !fitted) { const f = Math.min(0.95, 0.42 / camera.aspect) * 0.72 / freeFrame()[0];   // a tenth closer   // and back by the share the buttons leave free (the roof was under the floors row)
      // a phone stands further back to take in every floor (less far: the buttons take less room)
    p = { eye: p.at.map((a, i) => a + (p.eye[i] - a) * f), at: p.at }; }
  else if (name === "house" && !fitted) p = { eye: p.at.map((a, i) => a + (p.eye[i] - a) * 1.25), at: p.at };   // a computer a little further back, the roof clear of the rows
  flyTo(p.eye, p.at, v.fov, !!v.above, instant, dur);   // N170: each room its own lens (a floor of 82 bowed the small rooms)
  if (!houseG && R.HOUSE && HOUSEV(name)) { buildHouse(); reshadow(); }   // B6: built the first time (the living room starts without it)
  if (houseG) { houseG.visible = HOUSEV(name); view.visible = !v.above; applyFloors(); setAbove(!v.above); }   // the sky only from inside
  if (wasHouse !== HOUSEV(name) && started) { applyLight(); sizeRenderer(); }   // in the app the house is by day, its rooms as they are   // the outside's daylight on or off; and the house's resolution
  placeRoomLights();                                                        // the room's own lights, the sun's shadows over it
  if (garden3d) garden3d.visible = HOUSEV(name) && !!S.hgarden;   // N310: in a room too, Gardens   // in The whole house only when Gardens is on                             // the garden ground only with the whole house (in the room's own views it read as a room clipped on) // the whole house, a draft (the garden photo steps aside: the lawn and fences show it)
  qsa("[data-view]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.view === name)));
  syncRmode();                                                              // v78b: the living room's three too
  store.set(KEY, S); updateCaption(); brandPlace();
  if (started) outdoor();                                                   // the living room's window, by day, out to the modelled outside
  roomHist();                                                               // N39: Back brings you out to the house
}
/* the camera to an eye and a point to look at (room cm); also a piece's own close look (R3D.set's "aim") */
function flyTo(e, a, fov, above, instant, dur) {
  walked = false; controls.maxDistance = above ? (S.view === "house" ? 90 : 16) : 6;   // the whole house from further off
  hLast = null;                                                                            // the new place is checked afresh
  WALK.feet = null;                                         // a walk after it starts from the new place's floor (an instant view kept the last room's: from the master to the hall, the feet stayed upstairs)
  const eye = v3(...e), at = v3(...a);
  const from = { eye: camera.position.clone(), at: controls.target.clone(), fov: camera.fov };
  setAbove(!above);
  GS.baseFov = fov;
  if (instant) { GS.tween = null; camera.position.copy(eye); controls.target.copy(at);   // an instant view stops any flight still under way
                camera.fov = fitFov(fov); camera.updateProjectionMatrix(); controls.update(); if (S.cam === "look") seatLook(); dirty(); syncEye(); }
  else GS.tween = { t0: performance.now(), from, to: { eye, at, fov: fitFov(fov) }, dur: dur || 900 };
}
