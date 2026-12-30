const BAKE = { p: !HI || /[?&]nobake\b/.test(location.search) || !window.bakeGet ? null : window.bakeGet().then(j => (BAKE.j = j)) };   // N195 (20_go bakeApply): the bounced light baked, HD devices only (?nobake leaves it off)
const studioRoom = () => { const r = new RoomEnvironment(); r.traverse(o => { if (o.isPointLight) o.intensity = 5; if (o.material && o.material.isMeshLambertMaterial) o.material = new THREE.MeshBasicMaterial({ color: o.material.emissive.clone().multiplyScalar(o.material.emissiveIntensity) }); }); return r; };   // N192: three 0.160's room (its light 5, not 900; its lamps plain, no extra shader)
const HOUSEV = n => n === "house" || (!!R.HOUSE3 && !!(VIEWS[n] || {}).box);   // the views that show the built house (a room's own, from inside it)
const ROOMV = () => R.HOUSE3 && (VIEWS[S.view] || {}).box;                       // in one of the house's rooms: its walls keep the eye in
/* v78b: the living room is drawn on its own, so its In it, Above and On its own are its own views */
const LIV_RMODE = { in: "window", stand: "livstand", above: "room", alone: "livalone" };
/* Be there, in every room: from its door at eye height, a wide lens, level; a drag looks round from there */
const STAND_FOV = 80, STAND_EYE = 160, GO_MS = 550;   // a double-click's glide there (0.9 s before)
let standCam = null;   // GS.standSpot, where a double-click or the figure puts you down ([x, z, dx, dz], room cm)
function standLook(on) {
  if (on) { if (standCam === null) standCam = S.cam; S.cam = "look"; }
  else if (standCam !== null) { S.cam = standCam; standCam = null; } else return;
  applyCam(false); syncButtons();
}
function standIn() {
  const v = VIEWS[S.view], rr = ((R.HOUSE3 && R.HOUSE3.rooms) || {})[VIEW_ROOM[S.view]], fy = rr ? rr[4] : 0;
  standLook(true);
  if (GS.standSpot) { const [x, z, dx, dz, ms] = GS.standSpot; GS.standSpot = null;   // as quick as asked (it was always 0.9 s: the client, "no slow change of view")
    flyTo([x, fy + STAND_EYE, z], [x + dx * 100, fy + STAND_EYE - 10, z + dz * 100], STAND_FOV, false, false, ms || GO_MS); return; }
  const [x, z] = R.HOUSE3 ? freeSpot(v.eye[0], fy, v.eye[2]) : [v.eye[0], v.eye[2]];   // not inside a worktop or a desk
  const was = GS.hereRoom;
  GS.hereRoom = ((R.HOUSE3 && standRoomAt(x, fy + 1, z)) || [VIEW_ROOM[S.view]])[0]; brandPlace();
  if (was !== GS.hereRoom && started) placeRoomLights();   // N685: jumped to, the lights of the rooms seen from here, not from where you were
  flyTo([x, fy + STAND_EYE, z], [v.at[0] + x - v.eye[0], fy + STAND_EYE - 10, v.at[2] + z - v.eye[2]], STAND_FOV, false, false, 600);
}
const LIVV = () => !HOUSEV(S.view) && !!VIEWS[S.view];
/* a room you pick stands you in it at your eyes (Be there); In it, Above and On its own a tap away. R3D.set, the tour and links
   keep each view as it is */
function goRoom(v, now, after) {
  if (v === "room") v = "livstand";
  if (!now) return readyThen(v, () => { goRoom(v, true); if (after) after(); });   // its shaders built first where they aren't (no freeze on a PC)
  const far = S.view === "house" || !HOUSEV(S.view) !== !HOUSEV(v);
  setView(v); if (VIEWS[v] && VIEWS[v].box) setRmode("stand");
  if (GS.tween && far) GS.tween.dur = Math.max(GS.tween.dur, 1100);   // from the whole house, a glide in, not a dive
}
/* N39: a room is a step in the history, so Back brings you out to the house, not off the site (setView calls roomHist) */
const HIST = Math.random().toString(36).slice(2);
let histPop = false, histBack = false;
function roomHist() {
  if (!started || histPop || histBack || !R.HOUSE) return;   // a step back on its way: its popstate syncs
  const st = history.state || {};
  try {
    if (S.view !== "house") { if (st.r3d) history.replaceState({ ...st, r3d: S.view }, ""); else history.pushState({ r3d: S.view, k: HIST }, ""); }
    else if (st.r3d && st.k === HIST) { histBack = true; history.back(); }
    else if (st.r3d) history.replaceState(null, "");
  } catch (e) { caught(e, "history"); }
}
addEventListener("popstate", e => {
  if (!started || !R.HOUSE) return;
  if (histBack) { histBack = false; roomHist(); return; }   // our own step back: if a room was picked meanwhile, its step again
  const v = (e.state && e.state.r3d) || "house";
  if (v === S.view || (v !== "house" && !VIEWS[v])) return;
  histPop = true; try { if (v === "house") wholeRoom(); else goRoom(v, true); } finally { histPop = false; }
});
function syncRmode() {
  if (typeof syncStick === "function") try { syncStick(); } catch (e) { caught(e, "syncStick"); }   // the walk's stick
  try { ixPill(); } catch (e) { caught(e, "ixPill"); }   // N244: the Ideas pill, in a room of the house
  const rm = qs("#r3d-rmode"); if (!rm) return;
  const liv = LIVV(), cur = liv ? (S.view === "room" ? "above" : S.view === "livalone" ? "alone" : S.view === "livstand" ? "stand" : "in") : GS.RMODE;
  rm.hidden = !(ROOMV() || liv); const rm2 = qs("#r3d-rmode2"); if (rm2) rm2.hidden = rm.hidden;   // N298: Wide view and On its own under ⋯
  qsa("[data-rmode]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.rmode === cur)));
}
const HFLOOR = {};     // its floors (lower, ground, first) and the outside (gardens, the alley), for the floor picker
const OUTLAZY = {};   // N181: what's built the first time it shows (20_go buildHouse: the gardens, next door's things)
function outNeed(k) { const f = OUTLAZY[k]; if (!f) return; delete OUTLAZY[k]; f(); reshadow(); }
let hidReal = [], hidLay = [];   // GS.hfview, a floor seen from an angle or from straight above
const ROOMLIGHTS = [], WINLIGHTS = [];   // B3: warm ceiling lights round the room you're in (a fixed set: no shader rebuilds); and windows'. six and three (Fast four and none)
/* N108: every room's lights on, each at its own room's level, whichever room you're in: the set holds the room's own and its
   nearest neighbours' (its floor first), so nothing dims or brightens through a door; each light reaches about its own room */
const LK = 0.65, WK = 40;   // the ceiling lights and the windows with the neighbours on: about as bright as before, one room lit alone
function roomArea(id) { const r = R.HOUSE3.rooms && R.HOUSE3.rooms[id]; return r ? (r[1] - r[0]) * (r[3] - r[2]) / 1e4 : 10; }
function roomReach(id) { const r = R.HOUSE3.rooms && R.HOUSE3.rooms[id]; return r ? Math.min(7, Math.max(3.6, Math.hypot(r[1] - r[0], r[3] - r[2]) * M * 1.1 + 1.2)) : 7; }
const FLUSH = 40;   // cm
function lightAt(l, L, day, hd) {   // one light, as its own room has it
  const fb = typeof finBulb === "function" && L.room ? finBulb(L.room) : { k: null, lux: 1 };   // the room's bulbs (23_finish.js)
  if (L.reach) { l.distance = L.reach * M; l.position.copy(v3(L.x, L.y, L.z)); l.intensity = day ? 0 : L.k * fb.lux; l.color.set(L.col); return; }   // a lamp, by evening
  const ks = Math.min(1.3, Math.max(0.75, Math.sqrt(roomArea(L.room) / 10)));   // B2: a big room's light reaches its corners, a small one doesn't glare
  const drop = L.drop != null && !(typeof finGet === "function" && finGet(L.room, 8)) ? FLUSH : typeof finFitDrop === "function" ? finFitDrop(L.room) : 40;
  l.distance = roomReach(L.room);
  l.position.copy(v3(L.x, L.y - drop, L.z)); l.intensity = (day ? 3 : hd ? 8.6 : 5.4) * LK * ks * fb.lux * (L.drop != null ? 0.6 : 1);   // two battens share the room's light; LK: the neighbours on too, each a little less (as bright as one room lit alone)
  const fo = L.opt && typeof finGet === "function" && L.opt[finGet(L.room, 8)];   // N349: the hall's cable spots or light bar, lit from their middle
  if (fo) { l.position.copy(v3(fo.at[0], L.y + 2 - fo.drop, fo.at[1])); l.intensity *= fo.lux / 0.6; }
  else if (L.dim && !(typeof finGet === "function" && finGet(L.room, 8))) l.intensity *= L.dim / 0.6;   // N348: the hall's bar at its dimmed step
  if (fb.k) l.color.set(kelvinHex(+fb.k)); else l.color.copy(warmColour());   // the living room's bulbs' colour (one Warmth for the house) unless the room's own
}
/* N116: a lit bulb's faint warm glow on the ceiling round it: one shared additive disc a pendant, in the room's pendant group;
   shown in a room only (no shader in the first picture) */
let HALO = null;
/* N346 (Emma, 27 Nov: "bulbs emitting light ... soft and natural but not too bright"): a lit bulb's soft glow round it, a card that
   turns to face you, a little toward you so the bulb sits in it; walls hide it as anything else (the halos' one program) */
const GLOWQ = new THREE.Quaternion(), GLOWV = new THREE.Vector3();
function glowCard(mat, cm, at) {
  const me = new THREE.Mesh(new THREE.PlaneGeometry(cm * M, cm * M), mat);
  me.position.copy(at); me.renderOrder = 5; me.userData.at = at.clone();
  me.raycast = () => {};   // a glow is only seen, never tapped: it sat 15 cm from the camera and took every tap in a room (PR 679's lit ledges)
  me.onBeforeRender = (r, sc, cam) => { const p = me.parent; if (!p) return;
    p.getWorldQuaternion(GLOWQ).invert().multiply(cam.quaternion); me.quaternion.copy(GLOWQ);
    GLOWV.setFromMatrixPosition(cam.matrixWorld); p.worldToLocal(GLOWV); GLOWV.sub(me.userData.at);
    me.position.copy(me.userData.at).addScaledVector(GLOWV.normalize(), cm * M * 0.3); me.updateMatrixWorld(); };
  return me;
}
function bulbHalos() {
  if (HALO || !R.HOUSE3 || !Object.keys(FIN_PEND).length) return HALO;
  const tex = canvasTex(64, 64, (g, w, h) => { const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.3, "rgba(255,255,255,0.42)"); r.addColorStop(0.65, "rgba(255,255,255,0.1)"); r.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = r; g.fillRect(0, 0, w, h); });
  const mat = new THREE.MeshBasicMaterial({ map: tex, color: "#ffcf98", transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false });
  HALO = { mat, ms: [], glow: mat.clone(), gs: [] };   // the meshes hidden, not the material: a hidden material's shader was still built for the first picture (21 to 22); hidden meshes wait for the idle warm-up (precompile)
  const geo = new THREE.CircleGeometry(48 * M, 28); geo.rotateX(Math.PI / 2);   // facing down
  for (const F of Object.values(R.HOUSE3.floors)) for (const L of F.lights || []) { const g = FIN_PEND[L.room]; if (!g || L.drop != null) continue;
    const me = new THREE.Mesh(geo, mat); me.position.copy(v3(L.x, L.y + 1.6, L.z)); me.renderOrder = 4;
    me.userData.halo = true; me.raycast = () => {}; me.visible = false; g.add(me); HALO.ms.push(me); }
  for (const g of Object.values(FIN_PEND)) for (const c of [...g.children]) {   // N346: each fitting's lit bulb or dome (its own mesh in the light's group)
    const k = c.isMesh && c.material && c.material.userData.hk; if (k !== "bulb" && k !== "dome_lit") continue;
    c.geometry.computeBoundingSphere(); const me = glowCard(HALO.glow, k === "bulb" ? 24 : 44, c.geometry.boundingSphere.center);
    me.userData.halo = true; me.visible = false; g.add(me); HALO.gs.push(me); }
  /* N348 (Emma, 2 Dec: "make the lamps and LEDs appear from another room while looking in"): each lamp a soft glow in its own colour (by
     evening, as it's lit) and each LED piece (the kitchen's battens, the bathroom's mirror light) a soft white one, on its floor, so a lit
     lamp or strip reads as lit through a doorway; the walls hide them as anything else, and no light or shader is added */
  HALO.ls = [];
  for (const [fk, F] of Object.entries(R.HOUSE3.floors)) { const g = HFLOOR[fk]; if (!g) continue;
    for (const L of F.lamps || []) { const m = HALO.glow.clone(); m.userData.col = L.col; const me = glowCard(m, 46, v3(L.x, L.y, L.z));
      me.userData.halo = true; me.userData.lamp = true; me.visible = false; g.add(me); HALO.ls.push(me); }
    for (const [x0, y0, z0, x1, y1, z1] of (F.boxes || {}).led || []) {
      const cm = Math.min(90, Math.max(30, Math.max(x1 - x0, z1 - z0) * 0.9)), me = glowCard(HALO.glow, cm, v3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2));
      me.userData.halo = true; me.visible = false; g.add(me); HALO.ls.push(me); } }
  return HALO;
}
function haloShow() {
  const h = bulbHalos(); if (!h) return;
  const on = (!!ROOMV() && (GS.RMODE === "in" || GS.RMODE === "stand") || S.view === "livstand") && !(HMATS && HMATS.ceiling && !HMATS.ceiling.visible), day = S.tod === "day";
  for (const me of [...h.ms, ...h.gs, ...h.ls]) me.visible = on; if (!on) return;
  h.mat.color.copy(warmColour()); h.mat.opacity = day ? 0.1 : 0.26; h.glow.color.copy(h.mat.color); h.glow.opacity = day ? 0.12 : 0.42;   // N346: soft, never a glare
  for (const me of h.ls) if (me.userData.lamp) { me.visible = !day; me.material.color.set(me.material.userData.col); me.material.opacity = 0.5; }   // N348: by evening
}
/* N239 (the client, 23 Nov: "all lights should appear as they do in the room even from a distance ... im not changing lights"): the set
   holds the lights of the rooms seen first (the room's own, then those seen from it), then their neighbours'; walking into a room whose
   lights are already on changes nothing, and a room seen and not yet lit swaps a light in while the rest keep theirs, slot by slot */
const POOL = { pts: [], wins: [], key: "", sh: null };
/* N780 (Emma, 28 Dec: "lamps and shadows shouldn't just ping to different shades"): a phone (and a PC in Fast) holds a few house lights,
   the nearest rooms'. A slot handed to another light went dark and lit elsewhere on the same frame. Now it fades out where it was, moves,
   and fades in (FADE.s each way); the shadow light moves while dark. placeRoomLights sets the targets, fadeTick draws the way there */
const FADE = { s: 0.45, ks: ["intensity", "distance", "width", "height"], hold: false };
const fadeGrab = l => { const o = { L: l.userData.fl, pos: l.position.clone(), q: l.quaternion.clone(), col: l.color.clone() };
  o.si = l.shadow ? l.shadow.intensity : 1; for (const k of FADE.ks) if (k in l) o[k] = l[k]; return o; };
function fadePut(l, o, w) {   // o as drawn, its brightness at w (eased)
  l.position.copy(o.pos); l.quaternion.copy(o.q); l.color.copy(o.col); if (l.shadow) l.shadow.intensity = o.si;
  for (const k of FADE.ks) if (k in o) l[k] = k === "intensity" ? o[k] * w * w * (3 - 2 * w) : o[k];
  l.visible = !!o.L;
}
function fadeSet(list, picks) {   // after lightAt / winLightAt set each slot to its pick: hold what's shown, aim at the pick
  if (FADE.hold) return;   // a warm-up's visit off screen (14 enterRoom): the room's own lights at once, and the fades left as they were
  list.forEach((l, k) => {
    const L = picks[k] || null; l.userData.fl = L; const tgt = fadeGrab(l), f = l.userData.fd;
    if (!f || f.cur.L === L || !f.cur.L && !L) {   // the same light (or none): its new level at once, a fade in carried on
      const w = f && f.cur.L === L ? f.w : 1; l.userData.fd = { cur: tgt, tgt, w }; if (w < 1) fadePut(l, tgt, w); return; }
    if (!f.cur.L) { f.cur = tgt; f.w = 0; }   // an empty slot: fades in where it lands
    f.tgt = tgt; fadePut(l, f.cur, f.w); });
}
function fadeTick(dt) {   // from the frame loop: true while a slot is on its way
  let busy = false, sh = false;
  for (const list of [ROOMLIGHTS, WINLIGHTS]) list.forEach((l, k) => { const f = l.userData.fd; if (!f) return;
    if (f.cur.L !== f.tgt.L) { f.w = Math.max(0, f.w - dt / FADE.s); if (!f.w) { f.cur = f.tgt; if (list === ROOMLIGHTS && !k) sh = true; } }
    else if (f.w < 1) f.w = Math.min(1, f.w + dt / FADE.s); else return;
    busy = true; fadePut(l, f.cur, f.w); });
  if (sh) viewShadow();   // the shadow light moved while dark: its shadows drawn again there
  return busy;
}
/* a warm-up's visit off screen picks the next room's lights into POOL: put back after, and the slots drawn as they were (they jumped) */
const poolKeep = () => ({ pts: POOL.pts.slice(), wins: POOL.wins.slice(), key: POOL.key, sh: POOL.sh });
function poolBack(k) {
  Object.assign(POOL, k);
  for (const list of [ROOMLIGHTS, WINLIGHTS]) list.forEach(l => { const f = l.userData.fd; if (f) { l.userData.fl = f.tgt.L; fadePut(l, f.cur, f.w); } });
}
function fadeNow() {   // a saved picture: the lights where they're going
  for (const list of [ROOMLIGHTS, WINLIGHTS]) list.forEach(l => { const f = l.userData.fd; if (f) { f.cur = f.tgt; f.w = 1; fadePut(l, f.cur, 1); } });
}
function poolPick(cur, want, need, n) {   // cur: the lights held, a slot each; want: every light, best first; need: the rooms' seen
  const top = need.slice(0, n);
  const at = new Map(want.map((L, i) => [L, i]));
  if (cur.length === n && top.every(L => cur.includes(L)) && cur.every(L => !L || at.get(L) < n + 3)) return cur;   // (a jump across the house picks afresh)
  const rank = new Map(want.map((L, i) => [L, i - (cur.includes(L) ? 3 : 0)])), pick = new Set(top);   // one held stays ahead of one a little nearer
  for (const L of want.filter(L => !pick.has(L)).sort((p, q) => rank.get(p) - rank.get(q))) { if (pick.size >= n) break; pick.add(L); }
  // N780: a light kept stays in its slot (a move between slots is a fade)
  const out = Array.from({ length: n }, (_, k) => (cur[k] && pick.has(cur[k]) ? cur[k] : null)), left = [...pick].filter(L => !out.includes(L));
  return out.map(L => L || left.shift() || null);
}
/* N239: one sun over every room of the house, the living room's (low, from the back garden), its shadow box round the whole house, so it
   never moves as you go from room to room (V3.33's front sun for a front room is gone: seen from the landing the room had the back's) */
let SUNBOX = null;
function sunHouse() {
  if (SUNBOX) return SUNBOX;
  const H = R.HOUSE3, rs = Object.values(H.rooms), dir = sun.userData.p0.clone().sub(sun.userData.t0).normalize();
  const x0 = Math.min(...rs.map(r => r[0])), x1 = Math.max(...rs.map(r => r[1])), z0 = Math.min(...rs.map(r => r[2])), z1 = Math.max(...rs.map(r => r[3]));
  const y0 = Math.min(...rs.map(r => r[4])), y1 = Math.max(...rs.map(r => r[4])) + (H.ceil || 240) + 300;   // the top floor's ceiling and the roof over it
  const t = v3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), pos = t.clone().addScaledVector(dir, 20), cam = new THREE.OrthographicCamera();
  cam.position.copy(pos); cam.lookAt(t); cam.updateMatrixWorld(); const e = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9];
  for (const x of [x0, x1]) for (const y of [y0, y1]) for (const z of [z0, z1]) { const q = v3(x, y, z).applyMatrix4(cam.matrixWorldInverse);
    e[0] = Math.min(e[0], q.x); e[1] = Math.max(e[1], q.x); e[2] = Math.min(e[2], q.y); e[3] = Math.max(e[3], q.y); e[4] = Math.min(e[4], -q.z); e[5] = Math.max(e[5], -q.z); }
  return (SUNBOX = { pos, t, e: [e[0] - 0.1, e[1] + 0.1, e[2] - 0.1, e[3] + 0.1, Math.max(0.5, e[4] - 1), e[5] + 1] });   // left, right, bottom, top, near, far (m)
}
function sunAt(house) {   // house: the one sun over every room (N887: the living room too); else the old room page's own box round the room
  const c = sun.shadow.camera;
  if (house) { const B = sunHouse(); sun.position.copy(B.pos); sun.target.position.copy(B.t); [c.left, c.right, c.bottom, c.top, c.near, c.far] = B.e; }
  else { sun.position.copy(sun.userData.p0); sun.target.position.copy(sun.userData.t0); c.left = c.bottom = -5.5; c.right = c.top = 5.5; c.near = 0.5; c.far = 16; }
  c.updateProjectionMatrix(); sun.target.updateMatrixWorld();
}
/* N239: the windows' lights: windows in one wall on one floor, side by side (under 60 apart, their heights overlapping), share one light
   over both, as bright in all as the two (k: their area over the light's); a light without shadows lit the room next door through the
   wall anyway. Upstairs the back's two bedrooms' and bathroom's */
let WPANELS = null;
/* N582: a window's light flat on the wall's inner face, square to the room. It was tipped 22° at the floor, so its foot sat out in the
   window's recess: the recess's sides burnt white in wedges, and its plane cut a dark slant across the walls and ceiling beside it */
function winLightAt(l, o) {
  const r = R.HOUSE3.rooms[o.rooms[0]], cx = (o.a + o.b) / 2, cy = (o.y0 + o.y1) / 2, d = Math.sign((r[2] + r[3]) / 2 - o.line) || 1;
  l.width = (o.b - o.a) * M; l.height = (o.y1 - o.y0) * M; l.position.copy(v3(cx, cy, o.line + d * 3)); l.lookAt(v3(cx, cy, o.line + d * 100));
}
function winPanels() {
  if (WPANELS) return WPANELS;
  const ws = Object.values(R.HOUSE3.items || {}).filter(it => it.k === "window" && it.op && it.op.axis === "x" && R.HOUSE3.rooms[it.r])
    .map(it => ({ rooms: [it.r], line: it.op.line, fy: R.HOUSE3.rooms[it.r][4], a: it.op.a, b: it.op.b, y0: it.op.y0, y1: it.op.y1, area: (it.op.b - it.op.a) * (it.op.y1 - it.op.y0) }))
    .sort((p, q) => p.a - q.a), out = [];
  for (const w of ws) { const o = out.find(p => p.line === w.line && p.fy === w.fy && w.a - p.b < 60 && p.a - w.b < 60 && Math.min(p.y1, w.y1) - Math.max(p.y0, w.y0) > 0.6 * Math.min(p.y1 - p.y0, w.y1 - w.y0));
    if (!o) { out.push({ ...w }); continue; }
    o.rooms.push(...w.rooms); o.a = Math.min(o.a, w.a); o.b = Math.max(o.b, w.b); o.y0 = Math.min(o.y0, w.y0); o.y1 = Math.max(o.y1, w.y1); o.area += w.area; }
  for (const o of out) { o.sz = (o.b - o.a) * (o.y1 - o.y0); o.k = o.area / o.sz; }
  return (WPANELS = out);
}
/* in a room of the house, its ceiling lights on and the sun over the house */
function placeRoomLights() {
  if (!ROOMLIGHTS.length || !sun) return;
  haloShow();   // N116
  const v = VIEWS[S.view] || {}, day = S.tod === "day", hd = S.quality === "hd";
  /* N294 (Emma, 26 Nov: "I still can't see from room to another room accurately ie light and walls change as I walk in"): standing in
     the living room the hall and the landing seen from it lit as from inside them (they had no ceiling light till you walked in) */
  const LV = S.view === "livstand" && R.HOUSE3 && R.HOUSE3.living && R.HOUSE3.rooms && houseG && houseG.visible ? R.HOUSE3.living.box : null;
  const b = LV ? [LV[0], LV[1], 0, R.HOUSE3.ceil || 235, LV[2], LV[3]] : R.HOUSE3 && v.box;
  const rid = b && !LV && VIEW_ROOM[S.view], rr = LV ? [LV[0], LV[1], LV[2], LV[3], 0] : rid && R.HOUSE3.rooms && R.HOUSE3.rooms[rid];
  if (WHOLE && hd && R.HOUSE3) {   // N299: a real card in HD: every light and window at its own room's level, always, whatever you're in
    if (POOL.key !== "whole") { POOL.key = "whole"; POOL.pts = Object.values(R.HOUSE3.floors).flatMap(F => [...(F.lights || []), ...(F.lamps || [])]); POOL.wins = winPanels().slice(); }
    ROOMLIGHTS.forEach((l, k) => { const L = POOL.pts[k]; l.visible = !!L; if (L) lightAt(l, L, day, hd); });
    WINLIGHTS.forEach((l, k) => { const o = POOL.wins[k]; l.visible = !!o; if (!o) return; winLightAt(l, o);
      l.intensity = (day ? WK : 3 * DUSK.win) * o.k; l.color.set(day ? "#eef0f2" : DUSK.col); });
    if (GS.roomKey === "house" || OUT.sunOut) return; GS.roomKey = "house"; sunAt(true); viewShadow(); return; }
  const n = hd ? ROOMLIGHTS.length : Math.min(4, ROOMLIGHTS.length);   // Fast: four (20_go.js: the last two are HD's)
  const pk = [day, n, !!b].join(); if (pk !== POOL.key) POOL.key = pk;   // evening's lamps, Fast's four: picked again (N780: what's kept keeps its slot)
  /* the rooms seen from it (open doors, a flight's top or foot: the hall's lower flight and landing, the client's "Lit stairs and landing
     below"), as roomCull draws them, before the rest */
  const cost = LV ? roomCost(["landing", doorOpen(HPARTS["door.living_door"]) && "hall"]) : b ? roomCost([rid, GS.hereRoom, ...Object.keys(WALK_VIEW).filter(k => WALK_VIEW[k] === S.view)]) : new Map();
  const tier = rm => (cost.has(rm) ? cost.get(rm) * 2 : 9) * 1e5;   // its own room's, the rooms a door away, two doors ...; N685: a lamp with its room's (the office's, seen down the landing, waited behind the floor below)
  if (b) { const cx = (b[0] + b[1]) / 2, cy = (b[2] + b[3]) / 2, cz = (b[4] + b[5]) / 2, list = [];
    const near = L => Math.hypot(L.x - cx, L.z - cz) + Math.abs(L.y - cy) * 3;
    for (const F of Object.values(R.HOUSE3.floors)) { for (const L of F.lights || []) list.push([tier(L.room) + near(L), L]);
      if (!day) for (const L of F.lamps || []) list.push([tier(L.room) + near(L) + 400 - L.k * 100, L]); }   // a room's lamp after its ceiling light, the brighter first
    const want = list.sort((p, q) => p[0] - q[0]).map(p => p[1]);
    POOL.pts = poolPick(POOL.pts, want, want.filter(L => cost.has(L.room)), n);
    /* N685: the first light is the one casting shadows (20_5_go.js, HD): the kitchen's, always, as on a PC. It moved to the room you were in,
       so shadows came and went at each door; while the kitchen's isn't in the set, whatever holds its place casts none */
    const own = Object.values(R.HOUSE3.floors)[0].lights[0], i = POOL.pts.indexOf(own);
    if (i > 0) [POOL.pts[0], POOL.pts[i]] = [POOL.pts[i], POOL.pts[0]];
    ROOMLIGHTS[0].shadow.intensity = i < 0 ? 0 : 1; }
  else POOL.pts = [];
  ROOMLIGHTS.forEach((l, k) => { const L = k < n && POOL.pts[k]; l.visible = !!L; if (L) lightAt(l, L, day, hd); });
  fadeSet(ROOMLIGHTS, ROOMLIGHTS.map((l, k) => (k < n && POOL.pts[k]) || null));   // N780: there by a fade, not a switch
  if (POOL.pts[0] !== POOL.sh) { POOL.sh = POOL.pts[0]; viewShadow(); }   // its shadows drawn again where it's moved to (the sun's stay over the house)
  /* R1: a window lights the room as the sky does through it, an area light the opening's size facing in and a little down.
     the room's own, then the nearest rooms'; N239: the rooms seen first, held as the ceiling lights are; two windows side by side
     in one wall one light (winPanels: upstairs four windows, three lights, so every room's lit from the landing) */
  if (rr) { const cx = (b[0] + b[1]) / 2, cz = (b[4] + b[5]) / 2, rc = r => [(r[0] + r[1]) / 2, (r[2] + r[3]) / 2];
    const dist = w => Math.min(...w.rooms.map(id => { const r = R.HOUSE3.rooms[id], [x, z] = rc(r); return tier(id) + Math.hypot(x - cx, z - cz) + Math.abs(r[4] - rr[4]) * 3; })) - w.sz / 1e3;
    const want = winPanels().slice().sort((p, q) => dist(p) - dist(q));
    POOL.wins = poolPick(POOL.wins, want, want.filter(w => w.rooms.some(id => cost.has(id))), WINLIGHTS.length); }
  else POOL.wins = [];
  /* (living room quality): by day 60, the living room's window's 70 for its size (10 left the rooms flat, lit by the even fill) */
  WINLIGHTS.forEach((l, k) => {
    const o = POOL.wins[k]; l.visible = !!o; if (!o) return; winLightAt(l, o);
    l.intensity = (day ? WK : 3 * DUSK.win) * o.k; l.color.set(day ? "#eef0f2" : DUSK.col); });   // WK, the neighbours' windows on too; N239: a shared light as bright as its windows
  fadeSet(WINLIGHTS, POOL.wins.slice(0, WINLIGHTS.length));
  /* N887: the living room under the house's sun box too (it had its own 11 m one): the box changed at its door, so the sun's shadows
     jumped sharper or softer and the hall seen through it was lit through its walls, outside the small box */
  const key = b ? "house" : "";
  if (key === GS.roomKey || OUT.sunOut) return; GS.roomKey = key;   // N189: outside, the sun is the whole house's (outdoor())
  sunAt(!!b);
  viewShadow();
}
/* one neutral room reflection, made once, on the house's materials from the start (v69's per-room cube camera froze PCs) */
let HENV = null;   // (HMATS, the house's materials: 20_4_house_build.js)
/* U6: the house's materials one-sided (every piece a closed solid); ?double for the old way */
const HOUSE_SIDE = /[?&]double\b/.test(location.search) ? THREE.DoubleSide : THREE.FrontSide;
function houseEnv() {
  if (!HENV) { const pm = new THREE.PMREMGenerator(gl), rs = studioRoom(); HENV = pm.fromScene(rs, 0.04).texture; pm.dispose(); rs.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }); }
  return HENV;
}
/* N993: a graphics context that came back has lost the pictures the 3D drew for itself: the reflections are made again and put where the
   old ones were (photos and shapes three sends again), and every room's warm-up runs again */
function envsBack() {
  const to = new Map(), again = (old, make) => { if (!old) return old; const t = make(); to.set(old, t); return t; };
  const h = HENV, r = MIR.room, s = OUT.skyEnv; HENV = MIR.room = OUT.skyEnv = null;
  ENV.studio = again(ENV.studio, () => { const pm = new THREE.PMREMGenerator(gl), t = pm.fromScene(studioRoom(), 0.04).texture; pm.dispose(); return t; });
  again(h, houseEnv); again(r, mirrorRoom); if (s) to.set(s, skyEnv());
  if (ENV.tex) to.set(ENV.tex, ENV.studio); ENV.tex = ENV.rt = null;
  const put = m => { if (m && to.has(m.envMap)) m.envMap = to.get(m.envMap); };
  scene.traverse(o => { if (o.material) [].concat(o.material).forEach(put); }); [MATS, paintMats, Object.values(HMATS || {})].forEach(l => l.forEach(put));
  if (to.has(scene.environment)) scene.environment = to.get(scene.environment);
  WARMED.clear(); MIR.era++;
}
/* N107, N630, N690: every mirror shows its room, always. The room round its biggest glass is drawn once in HD (six faces, layers of one
   picture) and kept, so a mirror reflects from wherever it's seen; the glass looks it up (07 mirGlass). The rooms are drawn ahead,
   a pause each; one you reach first is drawn as you walk in; again after a change. The old one stays until the new is whole */
const MIR = { sites: {}, job: null, rt: null, free: [], cc: null, tick: 0, era: 0 };
const NOMIR = /[?&]nomirror\b/.test(location.search);   // ?nomirror: the painted sheen, as before
function mirrorFind(here) {   // the room's box and a point just in front of its biggest glass, or null
  const H = R.HOUSE3, r = here === "living" ? H.living.box : H.rooms[here]; if (!r) return null;
  const y0 = here === "living" ? 0 : r[4], box = new THREE.Box3(new THREE.Vector3(-r[1] * M, y0 * M, r[2] * M), new THREE.Vector3(-r[0] * M, (y0 + (H.ceil || 235)) * M, r[3] * M));
  const near = box.clone().expandByScalar(0.1), sides = new Map(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3();
  scene.traverseVisible(o => { if (!o.isMesh || !MIRS.has(o.material)) return; const P = o.geometry.attributes.position, I = o.geometry.index, N = I ? I.count : P.count, at = i => I ? I.getX(i) : i;
    for (let i = 0; i < N; i += 3) { a.fromBufferAttribute(P, at(i)).applyMatrix4(o.matrixWorld); b.fromBufferAttribute(P, at(i + 1)).applyMatrix4(o.matrixWorld); c.fromBufferAttribute(P, at(i + 2)).applyMatrix4(o.matrixWorld);
      if (!near.containsPoint(a) || !near.containsPoint(b) || !near.containsPoint(c)) continue;
      n.crossVectors(b.clone().sub(a), c.clone().sub(a)); const area = n.length(); if (area < 1e-5) continue; n.divideScalar(area);
      const mid = a.clone().add(b).add(c).divideScalar(3); if (!box.containsPoint(mid.clone().addScaledVector(n, 0.25))) continue;   // its back, against the wall
      const k = o.id + n.toArray().map(v => v.toFixed(1)).join(), S_ = sides.get(k) || { area: 0, p: new THREE.Vector3(), n: n.clone() };
      S_.area += area; S_.p.addScaledVector(mid, area); sides.set(k, S_); } });
  const best = [...sides.values()].sort((p, q) => q.area - p.area)[0]; if (!best) return null;
  return { p: best.p.divideScalar(best.area).addScaledVector(best.n, 0.04), box };
}
const mirMust = () => S.tod + MIR.era, mirKey = () => mirMust() + "|" + CHG.n;
const mirHere = () => S.view === "livstand" ? "living" : !ROOMV() ? null : GS.RMODE === "stand" ? GS.hereRoom : GS.RMODE === "in" ? VIEW_ROOM[S.view] : null;
const mirNew = id => (MIR.sites[id] || {}).must !== mirMust(), mirOld = id => (MIR.sites[id] || {}).key !== mirKey();   // never drawn in this light; or changed since
function mirSlots(n) {   // room for n rooms and the one being drawn
  if (MIR.rt) MIR.rt.dispose();
  const z = BIG_GPU ? 1024 : 512; MIR.rt = new THREE.WebGLArrayRenderTarget(z, z, (n + 1) * 6, { type: THREE.UnsignedInt101111Type, format: THREE.RGBFormat,
    minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: true });
  MIR.free = Array.from({ length: n + 1 }, (_, i) => i); MIR.n = n; MIR.sites = {}; MIR.job = null; MIRU.mirLay.value.fill(-1); MIRU.mirMap.value = MIR.rt.texture;
}
function mirDraw(id, faces) {   // the room you're in (or visiting) drawn round its mirror, so many faces now
  const key = mirKey(), old = MIR.sites[id];
  if (!MIR.job || MIR.job.id !== id || MIR.job.key !== key) {
    const at = mirrorFind(id); if (MIR.job) { MIR.free.push(MIR.job.lay); MIR.job = null; }
    const at0 = old ? old.i : -1; if (!at) { if (at0 >= 0) { MIR.free.push(old.lay); MIRU.mirLay.value[at0] = -1; } MIR.sites[id] = { key, must: mirMust(), i: -1 }; return; }
    const want = Math.min(MIRN, Math.max(1, mirRooms().length)); if (!MIR.rt || at0 < 0 && MIR.free.length < 2 && want > MIR.n) mirSlots(want);   // a mirror picked for a room more: all drawn again
    if (!MIR.free.length) return;
    MIR.job = { id, key, must: mirMust(), at, face: 0, lay: MIR.free.pop() }; }
  const J = MIR.job, cc = MIR.cc || (MIR.cc = new THREE.CubeCamera(0.03, 40, MIR.rt));
  if (cc.coordinateSystem !== gl.coordinateSystem) { cc.coordinateSystem = gl.coordinateSystem; cc.updateCoordinateSystem(); }
  cc.position.copy(J.at.p); cc.updateMatrixWorld(true);
  const prev = gl.getRenderTarget(), ms = [...MIRS], vis = ms.map(m => m.visible); ms.forEach(m => { m.visible = false; });   // never a mirror in a mirror
  try { for (; faces > 0 && J.face < 6; faces--, J.face++) { gl.setRenderTarget(MIR.rt, J.lay * 6 + J.face); gl.render(scene, cc.children[J.face]); } }
  finally { gl.setRenderTarget(prev); ms.forEach((m, i) => { m.visible = vis[i]; }); }
  if (J.face < 6) return;
  const was = MIR.sites[id], U = MIRU, i = was && was.i >= 0 ? was.i : U.mirLay.value.indexOf(-1); MIR.job = null; if (i < 0) { MIR.free.push(J.lay); return; }
  if (was && was.i >= 0) MIR.free.push(was.lay);
  U.mirLay.value[i] = J.lay * 6; U.mirPos.value[i].copy(J.at.p); U.mirMin.value[i].copy(J.at.box.min); U.mirMax.value[i].copy(J.at.box.max);
  MIR.sites[id] = { key: J.key, must: J.must, i, lay: J.lay }; dirty();
}
const mirOff = () => NOMIR || !R.HOUSE3 || !houseG || S.quality !== "hd" || !postLive() || glLost;
function mirrorStep() {   // a pause: the room you're in a face at a time, then the others, each a visit off screen
  if (mirOff()) return false;
  const here = mirHere(); if (here && mirOld(here)) { mirDraw(here, 1); return true; }
  if (WARMB || PRE.busy || PRE.queue.length || !(S.view === "house" || here)) return false;   // the other rooms' after the warm-up: it never finished
  if (!LOWD && Object.keys(VIEWS).some(k => VIEWS[k].box && !WARMED.has(k + S.quality))) return false;
  const to = mirRooms().find(id => id !== here && (mirNew(id) || BIG_GPU && mirOld(id) && performance.now() - Math.max(LOOP.busyT - 1500, PRE.idleT) > 1500)); if (!to) return false;
  const v = to === "living" ? "livstand" : ROOM_VIEW[to];
  if (!WARMED.has(v + S.quality)) { if (LOWD || !PARALLEL() && performance.now() - PRE.idleT < 1500) return false;
    warmTo(v); return true; }   // its shaders built first, beside the page where the browser can
  roomVisit(to, () => mirDraw(to, BIG_GPU ? 6 : 2)); return true;
}
function mirRooms() {   // the rooms with a mirror in them, shown or not (a choice), looked for again after a change
  if (MIR.at === CHG.n) return MIR.rooms; MIR.at = CHG.n; const H = R.HOUSE3, out = new Set(), p = new THREE.Vector3();
  const box = Object.keys(ROOM_VIEW).map(id => [id, id === "living" ? [...H.living.box, 0] : H.rooms[id]]).filter(r => r[1]);
  scene.traverse(o => { if (!o.isMesh || !MIRS.has(o.material)) return; const P = o.geometry.attributes.position; o.updateWorldMatrix(true, false);
    for (let i = 0; i < P.count; i += 3) { p.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld).divideScalar(M);
      for (const [id, r] of box) if (!out.has(id) && -p.x > r[0] - 10 && -p.x < r[1] + 10 && p.z > r[2] - 10 && p.z < r[3] + 10 && p.y > r[4] - 5 && p.y < r[4] + 240) out.add(id); } });
  return MIR.rooms = [...out];
}
function mirrorWalk(gap) {   // while you move: a room not drawn yet, a face every few frames, on a machine that keeps up
  if (gap > 0.03 || WARMB || GS.tween || mirOff() || performance.now() - CHG.t < 300 || ++MIR.tick % (BIG_GPU ? 2 : 4)) return;   // N871: a door swinging is a change a frame: once it's still
  const here = mirHere(); if (here && (mirNew(here) || BIG_GPU && mirOld(here)) && WARMED.has(S.view + S.quality)) mirDraw(here, 1);
}
const mirWhite = () => MIR.white || (MIR.white = canvasTex(4, 4, (g, w, h) => { g.fillStyle = "#ffffff"; g.fillRect(0, 0, w, h); }, true));
/* N185: until the room lands (and on Fast) the glass shows a plain room at once (the stock neutral one reflects as flat grey): cream walls,
   a pale ceiling and its light, a darker floor, a window and a door, made as the neutral room is (its plain kind of material: no shader
   added). A slight green-grey tint. A phone drawn lighter has no reflection: the painted sheen stays */
function mirrorRoom() {
  if (MIR.room) return MIR.room;
  const sc = new THREE.Scene(), box = new THREE.BoxGeometry(1, 1, 1), lin = (c, k) => new THREE.Color(c).multiplyScalar(k);
  const put = (col, x, y, z, sx, sy, sz) => { const o = new THREE.Mesh(box, new THREE.MeshBasicMaterial({ color: col })); o.position.set(x, y, z); o.scale.set(sx, sy, sz); sc.add(o); };
  const wall = lin("#efe6d6", 1), band = lin("#a89a88", 1);   // the room round the camera (the glass looks along -x into its room)
  for (const [x, z, sx, sz] of [[-2.1, 0, 0.2, 4.4], [2.1, 0, 0.2, 4.4], [0, -2.1, 4.4, 0.2], [0, 2.1, 4.4, 0.2]]) {
    put(wall, x, 0, z, sx, 4, sz); put(band, x * 0.97, -1, z * 0.97, sx, 1.2, sz); }                     // walls, a tiled band below
  put(lin("#f6f3ec", 1.1), 0, 1.6, 0, 4.4, 0.2, 4.4); put(lin("#5e554b", 1), 0, -1.6, 0, 4.4, 0.2, 4.4);   // ceiling, floor
  put(lin("#ffffff", 6), 0, 1.48, 0, 0.5, 0.04, 0.5);                                                       // its light
  for (const [x, z, a] of [[-1.98, 1, 0], [0.4, 1.98, 1]]) { const w = a ? [1.4, 1.1, 0.04] : [0.04, 1.1, 1.2];
    put(lin("#fbfbf8", 1), x, 0.45, z, w[0] + 0.12 * a, 1.22, w[2] + 0.12 * (1 - a)); put(lin("#eaf0f4", 3.2), x * 0.995, 0.45, z * 0.995, ...w);   // two windows in white frames,
    put(lin("#fbfbf8", 1), x * 0.99, 0.45, z * 0.99, a ? 0.05 : 0.04, 1.1, a ? 0.04 : 0.05); }                                              // a bar up the middle
  put(lin("#7d6a55", 1), -1.9, -0.35, -0.9, 0.04, 2.3, 0.85); put(lin("#f4f1ea", 1.2), 1.98, 0.2, -0.6, 0.04, 0.9, 1.4);   // a wood door, a pale cabinet
  const pm = new THREE.PMREMGenerator(gl); MIR.room = pm.fromScene(sc, 0).texture; pm.dispose();
  box.dispose(); sc.traverse(o => { if (o.material) o.material.dispose(); });
  return MIR.room;
}
function mirrorFirst(m) {
  if (!m.envMap || NOMIR) return;
  m.envMap = mirrorRoom(); m.userData.real = true; m.userData.envK = 6.25;   // real: the stock room never swapped back in (11_lights); envLevels: 0.16 × 6.25
  m.metalness = 1; m.roughness = 0.04; m.color.set("#e2eae8"); m.map = mirWhite(); m.envMapIntensity = 1;
}
const finishEnv = m => m.userData.hk === "plain" ? 1 : m.userData.hk === "glass" ? (S.tod === "day" ? 0.3 : 0.75) : m.userData.hk === "screen" ? 0.18 : m.roughness <= 0.3 ? 0.9 : m.roughness <= 0.6 ? 0.6 : 0.45;   // B3: gloss, satin, matt; N82: a screen that's off dark glass, as the living room's TV (the bright stock room in it read as a whiteboard)
let HENVK = 1;
/* N104: the glass by the time of day: frosted glows by day, dark with the room's light by evening; clear catches more of the room
   by evening. Colours and strengths only */
function glassTod(m) {
  const k = m.userData.hk, day = S.tod === "day";
  if (k === "glass_frost") { m.opacity = 0.97; m.depthWrite = true;   // all but opaque: it hides the dusk veil behind it (the veil drew over it as flat navy)
    m.color.set(day ? "#e8edef" : "#69717f"); m.emissive.set(day ? "#eef0e6" : "#1f2738"); m.emissiveIntensity = day ? (S.view === "house" ? 0.35 : 1.9) : 0.6; }   // from outside by day a pale pane, not a lamp
  if (k === "glass") m.opacity = day ? 0.14 : 0.3;
  if (m.envMap && (k === "glass" || k === "glass_frost")) m.envMapIntensity = finishEnv(m) * HENVK;
}
/* the street's evening (buildStreet): its lamps and a third of the windows opposite lit warm; an emissive each, no shader built */
const STREET_LIT = [];
const streetTod = () => { const eve = S.tod !== "day"; for (const m of STREET_LIT) { m.emissive.set(m.userData.glowCol); m.emissiveIntensity = eve ? m.userData.glow : 0; } };
const glassAll = () => { if (HMATS) for (const k of ["glass", "glass_frost"]) if (HMATS[k]) glassTod(HMATS[k]); streetTod(); };
/* N587: a window's own frame stands behind its daylight, so white plastic read mid grey beside white walls: from inside a room the
   frames and sills send back nearly twice as much, the same in every room (from outside, in the sun, as they were) */
function frameLift(inside) {
  const lift = { upvc: 1.9, sill_board: 1.9, door_leaf: 1.5, door_white: 1.5, woodwork: 1.5, skirting: 1.5, newel: 1.5, rail_white: 1.5 };   // N588: the painted wood too, a little less
  for (const k in lift) { const m = HMATS && HMATS[k]; if (!m) continue;
    if (!m.userData.c0) m.userData.c0 = m.color.clone();
    m.color.copy(m.userData.c0).multiplyScalar(inside ? lift[k] : 1); }
}
function houseEnvK(k) {   // the house's reflections scaled (an evening in a room: its own light leads)
  if (!HMATS || k === HENVK) return; HENVK = k;
  for (const m of Object.values(HMATS)) if (m && m.envMap && "envMapIntensity" in m) m.envMapIntensity = m.userData.real ? 1 : finishEnv(m) * k;   // a mirror shows its room as it is
  for (const m of paintMats.values()) if (m && m.envMap && m.userData.hk) m.envMapIntensity = finishEnv(m) * k;
}
const FIN_PEND = {};   // each room's own ceiling light, its own group (20_go.js), for a fitting to stand in for it
const HPARTS = {};     // the house's moving pieces (the master bedroom's ottoman lid), each its own group on its hinge
/* the floor picker. All lifts the floors apart; First, Ground and Lower show the house up to that floor (Lower takes the living
   room off too); only the top floor's labels show, or every floor's in All */
/* N303 (Emma, 27 Nov: "you have a mixture of wall colours here that have come through staircase. the staircase has its own walls with
   own colours"): the living room's stair walls run on past its back wall over the lower stairs (V1.59: behind the house's walls); with
   the house drawn they're the house's own (its paint), so these are left out */
let PASTB = null;
function pastBack() {
  if (PASTB) return PASTB; const fixed = scene.getObjectByName("fixed"); if (!R.HOUSE3 || !fixed) return [];   // N305: the walls are in "fixed" (03 buildGroup), a group of the scene's own, not the shell's
  PASTB = []; const bb = new THREE.Box3(), RZ = R.RECESS_Z; scene.updateMatrixWorld(true);
  for (const g of [shell, fixed]) g.traverse(m => { if (!m.isMesh) return; for (let p = m; p; p = p.parent) if (p.name === "stairs" || p.name === "above") return;
    bb.setFromObject(m); if (bb.min.z / M >= RZ - 1 && bb.max.z / M > RZ + 100) PASTB.push(m); });
  return PASTB;
}
function applyFloors() {
  if (!houseG) return;
  const on = S.view === "house", sel = on ? GS.hfloor : "all", ex = sel === "all" && !R.HOUSE3 ? 330 : 0;   // Outside, the house closed (no lifting)
  if (houseG.visible) { if (!on || S.hgarden) outNeed("out"); if (!on || S.hstreet) outNeed("nextThings"); }   // N181: built the first time they show
  /* the first floor on its own keeps its roof's group (gable, dormer cheeks, slopes), only the coverings and ceilings off */
  const roofWalls = sel === "first";
  if (HFLOOR.roof) HFLOOR.roof.visible = sel === "all" || roofWalls;
  if (HMATS) for (const k of ["tile", "ridge", "felt", "lead", "ceiling", "artex", "shade_ceil"]) { const m = HMATS[k]; if (!m) continue;
    if (roofWalls && m.visible) { m.visible = false; m.userData.offForFloor = true; } else if (!roofWalls && m.userData.offForFloor) { m.visible = true; m.userData.offForFloor = false; } }
  if (HMATS && !livClipOn) {   // and cut at its ceiling's height (the party wall's plaster runs on up the gable to the ridge)
    if (!FLCLIP) FLCLIP = [new THREE.Plane(new THREE.Vector3(0, -1, 0), ((R.HOUSE3 && R.HOUSE3.rooms.landing) ? R.HOUSE3.rooms.landing[4] + (R.HOUSE3.ceil || 235) + 3 : 498) * M)];
    floorCut(true);   // every floor on its own is cut (at its ceiling, lower as the eye comes down)
    for (const m of Object.values(HMATS)) { const was = CLIPSRC.get(m) || [], want = sel !== "all" ? FLCLIP : (was === FLCLIP ? RPLANES : was);
      if (want !== was) houseClip(m, want, false); } }
  if (HFLOOR.first) { HFLOOR.first.position.y = ex * M; HFLOOR.first.visible = sel === "all" || sel === "first"; }
  if (HFLOOR.lower) HFLOOR.lower.position.y = -ex * M;
  if (HFLOOR.ground) HFLOOR.ground.visible = sel !== "lower";
  const top = sel === "all" ? null : sel;
  for (const k of ["lower", "ground", "first", "out"]) if (HFLOOR[k]) HFLOOR[k].traverse(o => { if (o.userData.hlabel) o.visible = labelsOn && (k === "out" ? on : (top ? top === k : !R.HOUSE3)); });   // Hide labels hides these too
  if (rmodeG) rmodeG.traverse(o => { if (o.userData.rlabel) o.visible = labelsOn; });   // B5: the room's name in Above
  hidReal.forEach(o => o.visible = true); hidReal = []; hidLay.forEach(o => o.layers.enable(0)); hidLay = [];
  wellOff(); WELL.list = []; WELL.outL = [];   // N188
  roomUncull();   // N16
  if (HMATS && HMATS.earth) HMATS.earth.visible = !(on && sel === "lower");   // the earth over the secret room (under the garage) off, so the lower floor shows
  if (on && sel === "lower") scene.children.forEach(o => { if (o !== houseG && o !== garden3d && o !== lightRig && !o.isLight && o !== (sun && sun.target) && o.visible) { o.visible = false; hidReal.push(o); } });
  qsa("[data-hfloor]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.hfloor === GS.hfloor)));
  const fl = qs("#r3d-floors"); if (fl) fl.hidden = !on;
  // in The whole house the gardens and next door only when switched on; inside a room they show through its windows
  const showG = !!S.hgarden;   // N310: our drive, paths, fences and gardens with Gardens (on unless she turns it off), inside too
  if (HFLOOR.out) HFLOOR.out.visible = showG;
  if (garden3d && houseG.visible) garden3d.visible = showG;
  if (HFLOOR.street) HFLOOR.street.visible = !!S.hstreet;
  if (HFLOOR.nextThings) HFLOOR.nextThings.visible = !!S.hstreet;
  qsa("[data-htog]").forEach(b => b.setAttribute("aria-pressed", String(!!S[b.dataset.htog])));
  const ht = qs("#r3d-htogs"); if (ht) ht.hidden = !(on && GS.hfloor === "all") && !INSIDE();   // N310: and standing in a room or outside   // N298: Gardens and Next door under ⋯, on Outside
  const fv = qs("#r3d-fview"); if (fv) { fv.hidden = !on; qsa("[data-hfview]", fv).forEach(b => b.setAttribute("aria-pressed", String(b.dataset.hfview === GS.hfview))); }
  syncRmode();
  /* standing in a room, only what can be seen from it is drawn: its floor, the group with its ceiling, the floor its stairs lead to,
     the outside through its windows; the living room only from the landing (v81: down the stairwell) */
  if (INSIDE() && R.HOUSE3.rooms && !WHOLE) {   // Be there too (it drew the whole house); N299: a real card draws it all
    const rid = VIEW_ROOM[S.view], rr = R.HOUSE3.rooms[rid];
    if (rr) {
      const fk = { "-260": "lower", "0": "ground", "260": "first" }[String(rr[4])];
      const see = new Set([fk, { lower: "ground", ground: "first", first: "roof" }[fk], "out", "street", "nextThings"]);   // the outside by evening too, in the evening's light (once hidden: it stayed in daylight)
      for (const k of ["street", "nextThings"]) if (HFLOOR[k]) HFLOOR[k].visible = !!S.hstreet;   // N310, the client: "remove neighbours by default": through the windows too only with Next door
      /* N101: a first-floor room with its door open onto the landing sees down the stairwell too, so it draws what the landing does */
      const well = rid === "landing" || (fk === "first" && roomSees([rid]).has("landing"));
      if (well) see.add("ground");
      if (rid === "hall") see.add("lower");
      for (const [k, g] of Object.entries(HFLOOR)) if (!see.has(k) && g.visible) { g.visible = false; hidReal.push(g); }
      // the hall and the garage don't see it either (its door is shut; the hall has the door's own face): 600 draws there, now 160
      const lr = o => o !== houseG && o !== garden3d && o !== lightRig && !o.isLight && o !== (sun && sun.target) && o !== view && o.visible;
      const peek = rid === "hall" && doorOpen(HPARTS["door.living_door"]);   // its door open, the living room through it
      if (!well && !peek) scene.children.forEach(o => { if (lr(o)) { o.visible = false; hidReal.push(o); } });
      else if (well) {   // from the landing (its eye at x 402 or less) the living room shows only down the stairwell (from 408): each piece clear of
        // the flight's side is left out of the camera's layer (not hidden, so a switch on or off meanwhile still holds): 556 draws, now about 250
        const lim = -(R.STAIR_X[0] - 3) * M, bb = new THREE.Box3(); scene.updateMatrixWorld();
        scene.children.forEach(o => { if (lr(o)) o.traverse(m => { if ((m.isMesh || m.isPoints || m.isLine) && !m.isInstancedMesh && m.layers.isEnabled(0)) {
          const g = m.geometry; if (!g.boundingBox) g.computeBoundingBox();
          if (bb.copy(g.boundingBox).applyMatrix4(m.matrixWorld).min.x > lim) { m.layers.disable(0); hidLay.push(m); } else if (inLiving(bb)) WELL.list.push(m); } }); });
        WELL.eye = null; }
    }
  }
  if (INSIDE() && R.HOUSE3.rooms && WHOLE) {   // N376: a real card draws it all, the living room from upstairs only where seen down the stairwell
    const rid = VIEW_ROOM[S.view], rr = R.HOUSE3.rooms[rid], bb = new THREE.Box3();   // (each draw from the eye; the shadows and lights keep it)
    if (rr && String(rr[4]) === "260" && (rid === "landing" || roomSees([rid]).has("landing"))) { scene.updateMatrixWorld();
      scene.children.forEach(o => { if (o !== houseG && o !== garden3d && o !== lightRig && !o.isLight && o !== view) o.traverse(m => {
        if ((m.isMesh || m.isPoints || m.isLine) && !m.isInstancedMesh) { const g = m.geometry; if (!g.boundingBox) g.computeBoundingBox();
          if (inLiving(bb.copy(g.boundingBox).applyMatrix4(m.matrixWorld))) WELL.list.push(m); } }); });
      WELL.eye = null; }
  }
  if (houseG && R.HOUSE3 && S.view === "livstand") {   // standing in the living room with its door open: the ground floor through it
    /* looking up the stairs, the landing and its ceiling; the floors cut away below the landing over the room */
    const open = doorOpen(HPARTS["door.living_door"]); houseG.visible = true;
    for (const [k, g] of Object.entries(HFLOOR)) if (!(k === "first" || k === "roof" || (open && k === "ground")) && g.visible) { g.visible = false; hidReal.push(g); }
  }
  livClip(!!(houseG && houseG.visible && R.HOUSE3 && S.view === "livstand"));
  { const on = !!(houseG && houseG.visible && R.HOUSE3); for (const m of pastBack()) m.visible = !on; }   // N303
  if (houseG) houseG.traverse(m => { if (!m.isMesh) return; m.onBeforeShadow = livSunCut; (Array.isArray(m.material) ? m.material : [m.material]).forEach(ownLights); });   // N303 (01 ownLights)
  if (houseG && !WHOLE) { const st = paintMats.get("w:stairs"); for (const c of scene.children) if (c !== houseG && !c.isLight)
    c.traverse(m => { if (m.isMesh) [].concat(m.material).forEach(q => { if (q !== st && !(q && q.userData.hk)) ownLights(q, true); }); }); }
  roomCull(false);
  drawRooms(); brandPlace(); outdoor();
  requestAnimationFrame(() => { measureShift(!!(window.DemmaTools && window.DemmaTools.isOpen())); fadeRows(true); });   // the rows above may have changed
  dirty();
}
/* N188: standing in a room, a piece is drawn only where the eye can see it: a living-room piece left by v81's cut (from the landing,
   or a first-floor room that sees down the stairwell) through the stairwell, the first floor's opening over the flight (eye above it) then
   the living room's ceiling opening or its wall's openings onto the flight and the hall; a piece out of doors through a window or a door
   out of a room seen. Tested from the eye (when it moves) before each draw from the camera, and left out of that draw only: the shadows'
   redraw puts it back first, so it still casts them. The landing 380 draws to about 230 */
const WELL = { list: [], outL: [], ports: null, off: [], eye: null, P: null };
const inLiving = bb => { const L = R.HOUSE3.living.box, x0 = -bb.max.x / M, x1 = -bb.min.x / M;   // (x mirrored)
  return x0 > L[0] - 5 && x1 < L[1] + 5 && bb.min.z / M > L[2] - 5 && bb.max.z / M < L[3] + 5 && bb.min.y / M > -5 && bb.max.y / M < (R.HOUSE3.ceil || 235) + 5; };
const cmBox = bb => [-bb.max.x / M, bb.min.y / M, bb.min.z / M, -bb.min.x / M, bb.max.y / M, bb.max.z / M];
function wellOff() { for (const m of WELL.off) m.layers.enable(0); WELL.off = []; }
function seenThrough(E, b, ax, c, r) {   // can the eye E see any of box b ([x0, y0, z0, x1, y1, z1], cm) through rectangle r ([u0, u1, v0, v1]) on the plane axis ax = c?
  const u = ax ? 0 : 1, v = ax === 2 ? 1 : 2, d = E[ax] - c;
  if (d > 0 ? b[ax + 3] >= c : b[ax] <= c) return true;   // not wholly beyond the plane: drawn
  let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity;
  for (let i = 0; i < 8; i++) { const P = [b[i & 1 ? 3 : 0], b[i & 2 ? 4 : 1], b[i & 4 ? 5 : 2]], t = d / (E[ax] - P[ax]);
    const qu = E[u] + t * (P[u] - E[u]), qv = E[v] + t * (P[v] - E[v]); u0 = Math.min(u0, qu); u1 = Math.max(u1, qu); v0 = Math.min(v0, qv); v1 = Math.max(v1, qv); }
  return u1 > r[0] - 2 && u0 < r[1] + 2 && v1 > r[2] - 2 && v0 < r[3] + 2;
}
function outPorts(see, liv) {   // the openings out of the rooms seen: [axis, plane, rect]; null where a room seen opens out where none is listed (the porch)
  const H = R.HOUSE3, ports = [], has = new Set(), op = o => [o.axis === "x" ? 2 : 0, o.line, [o.a, o.b, o.y0, o.y1]];
  for (const it of Object.values(H.items || {})) if (it.op && (it.k === "window" && see.has(it.r))) { ports.push(op(it.op)); has.add(it.r); }
  for (const [pk, a, b] of roomDoors().list) if ((a === "out") !== (b === "out") && (see.has(a) || see.has(b))) { const it = H.items[pk.slice(5)]; if (!it || !it.op) return null; ports.push(op(it.op)); has.add(a === "out" ? b : a); }
  if (liv) { const L = H.living, W = L.window; if (!W) return null; ports.push([2, L.box[2], [W.x[0], W.x[1], W.y[0], W.y[1]]]); }
  const { out } = roomDoors(); for (const r of see) if (out.has(r) && !has.has(r)) return null;
  return ports;
}
function outCull(see) {   // the pieces out of doors (clear of the house) to test from the eye, and the openings they show through
  const H = R.HOUSE3; WELL.outL = []; WELL.ports = null; WELL.eye = null;
  let p = shell; while (p && p.visible) p = p.parent;   // the living room drawn (down the stairwell, or through its door from the hall): its window too
  const ports = outPorts(see, !p); if (!ports) return;
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (const r of [...Object.values(H.rooms), H.living.box]) { x0 = Math.min(x0, r[0]); x1 = Math.max(x1, r[1]); z0 = Math.min(z0, r[2]); z1 = Math.max(z1, r[3]); }
  const bb = new THREE.Box3(); scene.updateMatrixWorld(); WELL.ports = ports;
  scene.traverseVisible(m => { if (!m.isMesh || m.isInstancedMesh || !m.layers.isEnabled(0) || !m.geometry) return;
    const g = m.geometry; if (!g.boundingBox) g.computeBoundingBox(); const b = cmBox(bb.copy(g.boundingBox).applyMatrix4(m.matrixWorld));
    if (b[3] < x0 - 40 || b[0] > x1 + 40 || b[5] < z0 - 40 || b[2] > z1 + 40) WELL.outL.push([m, b]); });
}
function wellCull(cam) {
  if (cam !== camera || !(WELL.list.length || WELL.outL.length)) return;
  const E = [-cam.position.x / M, cam.position.y / M, cam.position.z / M];
  if (WELL.eye && Math.abs(E[0] - WELL.eye[0]) + Math.abs(E[1] - WELL.eye[1]) + Math.abs(E[2] - WELL.eye[2]) < 0.5) { for (const m of WELL.off) m.layers.disable(0); return; }
  wellOff(); WELL.eye = E;
  const off = m => { if (m.layers.isEnabled(0)) { m.layers.disable(0); WELL.off.push(m); } };
  for (const [m, b] of WELL.outL) if (!WELL.ports.some(([ax, c, r]) => seenThrough(E, b, ax, c, r))) off(m);
  const H = R.HOUSE3, L = H.living, F = L.flight, C = H.ceil || 235, FY = H.rooms.landing[4], LZ = L.box[3];
  if (!WELL.list.length || E[1] <= C + 1) return;   // the eye at or under the living room's ceiling (low on the flight): all of it
  if (!WELL.P) WELL.P = { S: [F.x0 - 2, L.box[1] + 2, F.z0 - 8, F.zl1 + 2], C: [F.x0 - 10, L.box[1] + 2, F.z0 - 8, LZ + 2],
    W: (L.walls.find(w => w.axis === "z" && Math.abs(w.c - LZ) < 2) || { holes: [] }).holes };
  const bb = new THREE.Box3();
  for (const m of WELL.list) { if (!m.layers.isEnabled(0)) continue;
    const g = m.geometry; if (!g.boundingBox) g.computeBoundingBox(); const b = cmBox(bb.copy(g.boundingBox).applyMatrix4(m.matrixWorld));
    if (!((E[1] <= FY + 1 || seenThrough(E, b, 1, FY, WELL.P.S)) && (seenThrough(E, b, 1, C, WELL.P.C) || E[2] > LZ && WELL.P.W.some(h => seenThrough(E, b, 2, LZ, h))))) off(m); }
}
scene.onBeforeRender = (r, sc, cam) => { wellCull(cam); plainSync(); };
{ const sm = gl.shadowMap, o = sm.render.bind(sm); sm.render = (...a) => { for (const m of WELL.off) m.layers.enable(0); return o(...a); }; }   // after the camera's list is made: the shadows cast as before
/* N16: standing in a room, of the floors shown only that room is drawn, the rooms seen from it (through open or glazed doors, at a
   flight's ends) and the walls, slabs, stairs and roof; the outside only where one has a window or a door out. A room left out is cut from
   its meshes by draw range (at most three twins sharing a buffer); a door that swings asks again (swingDoor) */
const RLINK = [["lower_landing", "lower_stairs", 0], ["lower_stairs", "hall", 1], ["hall", "landing", 2]];   // open to each other, and what it costs: one space (the lower flight), the short flight down, the long flight up
let RDOORS = null, CULLM = [], CULLG = [], cullKey = "";
function roomDoors() {   // each door's part and the rooms either side ("out": outside); and which rooms see out (a window, a door out, the porch's front door)
  if (RDOORS) return RDOORS;
  const rooms = R.HOUSE3.rooms, out = new Set(["porch"]), list = [], glazed = {};
  for (const F of Object.values(R.HOUSE3.floors)) for (const [pk, P] of Object.entries(F.parts || {})) if ((P.boxes || {}).glass) glazed[pk] = true;
  const at = (x, y, z) => { let best = null, ba = Infinity;
    for (const [id, r] of Object.entries(rooms)) if (x >= r[0] && x <= r[1] && z >= r[2] && z <= r[3] && y >= r[4] - 5 && y <= r[4] + 230) { const a = (r[1] - r[0]) * (r[3] - r[2]); if (a < ba) { ba = a; best = id; } }
    return best; };
  for (const [id, it] of Object.entries(R.HOUSE3.items || {})) { const o = it.op; if (!o) continue;
    if (it.k === "window") { out.add(it.r); continue; }
    if (it.k !== "door" || id === "living_door") continue;   // the living room's: its own rule (applyFloors)
    const m = (o.a + o.b) / 2, y = o.y0 + 20, side = d => o.axis === "x" ? at(m, y, o.line + d) : at(o.line + d, y, m);
    const a = side(-15), b = side(15), pk = "door." + id;
    if (!a && !b) { out.add(it.r); continue; }
    if (!a || !b) out.add(a || b);
    list.push([pk, a || "out", b || "out", !!glazed[pk]]); }
  return (RDOORS = { list, out });
}
function roomSees(seeds) { return new Set(roomCost(seeds).keys()); }
function roomCost(seeds) {   // the rooms seen from these: through two open (or glazed) doors at most, or a flight's top or foot (N239: each with its doors' count)
  const { list } = roomDoors(), cost = new Map(seeds.filter(Boolean).map(r => [r, 0])), todo = [...cost.keys()];
  const open = (pk, gz) => gz || !HPARTS[pk] || doorOpen(HPARTS[pk]);   // a door with no leaf of its own (the cupboards', the back door): as open
  while (todo.length) { const r = todo.shift(), c = cost.get(r), add = (q, k) => { if (q && c + k <= 2 && !(cost.get(q) <= c + k)) { cost.set(q, c + k); if (q !== "out") todo.push(q); } };
    for (const [a, b, k] of RLINK) if (a === r) add(b, k); else if (b === r) add(a, k);
    for (const [pk, a, b, gz] of list) if ((a === r || b === r) && open(pk, gz)) add(a === r ? b : a, 1); }
  return cost;
}
function roomUncull() {
  for (const me of CULLM) { me.geometry.setDrawRange(0, Infinity); me.layers.enable(0); for (const t of me.userData.twins || []) t.visible = false; }
  CULLG.forEach(g => g.visible = true); CULLM = []; CULLG = [];
}
function houseJoin(on) {   // N37: not culling by room (the house from outside), the floors shown drawn a material at a time (20_go joinBuild)
  const ks = on && houseG && houseG.visible && R.HOUSE3 ? JOIN_FL.filter(k => HFLOOR[k] && HFLOOR[k].visible) : [];
  const run = ks.length > 1 && JOIN_FL.indexOf(ks[ks.length - 1]) - JOIN_FL.indexOf(ks[0]) === ks.length - 1 ? new Set(ks) : null;
  if (!run && !HJOIN) return;
  if (!HJOIN) joinBuild();
  for (const me of HJOIN.list) { let a = Infinity, b = 0;
    for (const [fk, s, n] of me.userData.span) if (run && run.has(fk)) { a = Math.min(a, s); b = Math.max(b, s + n); }
    me.visible = b > a; me.geometry.setDrawRange(me.visible ? a : 0, me.visible ? b - a : Infinity);
    for (const [fk, , , src] of me.userData.span) if (me.visible && run.has(fk)) src.layers.disable(0); else src.layers.enable(0); }
  HJOIN.G.visible = !!run;
}
function roomCull(again) {   // again: a door swung (only this part of applyFloors)
  if (again) { if (!houseG) return; roomUncull(); }
  const liv = S.view === "livstand" && houseG && houseG.visible && R.HOUSE3 && R.HOUSE3.rooms;
  const ov = S.view === OUTSIDE_V;   // N310: outside, the whole house round you
  houseJoin(!liv && (WHOLE || ov || !(INSIDE() && houseG && R.HOUSE3 && R.HOUSE3.rooms)));   // N300: the whole house lit inside too: a material one draw (moving parts leave it, joinOut)
  if (WHOLE || ov || !liv && !(INSIDE() && houseG && R.HOUSE3 && R.HOUSE3.rooms)) { if (again) dirty(); if (cullKey) { cullKey = ""; viewShadow(); } return; }
  const seeds = liv ? ["landing", doorOpen(HPARTS["door.living_door"]) && "hall"]   // from the living room: up its stairs, and the hall through its door
    : [VIEW_ROOM[S.view], GS.hereRoom, ...Object.keys(WALK_VIEW).filter(k => WALK_VIEW[k] === S.view)];
  const see = roomSees(seeds), { out } = roomDoors();
  if (![...see].some(r => r === "out" || out.has(r))) for (const k of ["out", "street", "nextThings"]) { const g = HFLOOR[k]; if (g && g.visible) { g.visible = false; CULLG.push(g); } }
  const twin = me => { const g = new THREE.BufferGeometry(), src = me.geometry;
    if (!src.boundingSphere) src.computeBoundingSphere();
    if (src.index) g.setIndex(src.index); for (const [k, a] of Object.entries(src.attributes)) g.setAttribute(k, a); g.boundingSphere = src.boundingSphere;
    const t = new THREE.Mesh(g, me.material); t.castShadow = me.castShadow; t.receiveShadow = me.receiveShadow; t.renderOrder = me.renderOrder; t.visible = false;
    me.parent.add(t); return t; };
  houseG.traverse(me => {
    const rr = me.userData.rooms; if (!rr || !me.visible) return;
    const runs = [];
    for (const [id, a, n] of rr) if (!id || see.has(id)) { const L = runs[runs.length - 1]; if (L && L[1] === a) L[1] = a + n; else runs.push([a, a + n]); }
    if (runs.length === 1 && runs[0][0] === 0 && runs[0][1] === rr[rr.length - 1][1] + rr[rr.length - 1][2]) return;   // all of it
    CULLM.push(me);
    if (!runs.length) { me.layers.disable(0); return; }
    for (let i = runs.length - 2; i >= 0; i--) if (runs[i + 1][0] - runs[i][1] < 30000) runs.splice(i, 2, [runs[i][0], runs[i + 1][1]]);   // a small gap drawn through (a draw costs more than 10,000 triangles)
    while (runs.length > 3) { let k = 0; for (let i = 1; i < runs.length - 1; i++) if (runs[i + 1][0] - runs[i][1] < runs[k + 1][0] - runs[k][1]) k = i;   // the closest two as one
      runs.splice(k, 2, [runs[k][0], runs[k + 1][1]]); }
    me.geometry.setDrawRange(runs[0][0], runs[0][1] - runs[0][0]);
    const tw = me.userData.twins || (me.userData.twins = []);
    for (let i = 1; i < runs.length; i++) { const t = tw[i - 1] || (tw[i - 1] = twin(me)); t.geometry.setDrawRange(runs[i][0], runs[i][1] - runs[i][0]); t.visible = true; } });
  /* N37: and what moves or swaps (a room's light, a bed, a wardrobe's doors) where its room is left out, and a door seen from neither side */
  const off = g => g.traverse(me => { if (me.isMesh && me.layers.isEnabled(0)) { me.layers.disable(0); CULLM.push(me); } });
  for (const [r, g] of Object.entries(FIN_PEND)) if (!see.has(r)) off(g);
  const dside = {}; for (const [pk, a, b] of roomDoors().list) dside[pk] = [a, b];
  for (const [pk, P] of Object.entries(HPARTS)) { const d = dside[pk], r = P.g.userData.room; if (d ? !see.has(d[0]) && !see.has(d[1]) : r && !see.has(r)) off(P.g); }
  wellOff(); if (liv) { WELL.outL = []; WELL.eye = null; } else outCull(see);   // N188
  const key = [...see].sort().join() + CULLG.length;
  if (again) dirty();
  if (key !== cullKey) { cullKey = key; viewShadow(); }
}
/* N125: a floor on its own is cut at its ceiling, and below that a metre under the eye in 20 cm steps, so you look in over its
   walls. One plane moved: no shader built */
function floorCut(now) {
  const fy = { first: 260, ground: 0, lower: -260 }[GS.hfloor]; if (!FLCLIP || fy == null || S.view !== "house") return false;
  const top = fy + (R.HOUSE3.ceil || 235) + 3, c = Math.min(top, Math.max(fy + 90, Math.round((camera.position.y / M - 100) / 20) * 20)) * M;
  if (Math.abs(FLCLIP[0].constant - c) < 1e-4) return false;
  FLCLIP[0].constant = c; if (!now) viewShadow(); return true;
}
let LIVCLIP = null, LIVCLIP_X = null, livClipOn = false, FLCLIP = null;   // in the living room's own view the house only above the landing's floor over the room
/* three builds a shader for each number of cutting planes, so the house's materials always carry 6 (the unused far off) and a cut
   changes numbers, not shaders; the living room's own view (2 planes, cutting where both do) is its own set, built by the warm-up.
   CLIPSRC: the planes as asked for */
const CLIPSRC = new WeakMap(), NOCUT = new THREE.Plane(new THREE.Vector3(0, -1, 0), 1e4), PADDED = new WeakMap();
function houseClip(m, P, inter) {
  CLIPSRC.set(m, P);
  let use = P; if (!inter) { use = PADDED.get(P); if (!use) PADDED.set(P, use = [...P, ...Array(Math.max(0, 6 - P.length)).fill(NOCUT)]); }
  const n = use.length, k = !!inter;
  m.clippingPlanes = use; m.clipShadows = true;
  if (m.userData.clipN !== n || m.clipIntersection !== k) { m.clipIntersection = k; m.userData.clipN = n; m.needsUpdate = true; }
}
function livClip(on) {
  if (!HMATS || (!on && !livClipOn)) return; livClipOn = on;   // (setRmode may have put its own planes back meanwhile)
  if (on && !LIVCLIP) { const flr = new THREE.Plane(new THREE.Vector3(0, 1, 0), -R.HOUSE3.rooms.landing[4] * M + 0.01), rec = new THREE.Plane(new THREE.Vector3(0, 0, 1), -(R.RECESS_Z + 2) * M);
    LIVCLIP = [flr, rec];
    LIVCLIP_X = [flr, rec, new THREE.Plane(new THREE.Vector3(-1, 0, 0), -(R.W - 15) * M)]; }   // _X: the stair wall's last 15 cm is not cut: its ledges show whole
  for (const m of Object.values(HMATS)) {   // the stair wall goes down to the room's ceiling (not over it); the wall paint stays cut as it was
    const k = m.userData.hk, P = !on || k === "stairpaint" ? RPLANES : k === "paint" ? LIVCLIP : LIVCLIP_X;
    if (CLIPSRC.get(m) !== P || m.clipIntersection !== (P !== RPLANES)) houseClip(m, P, P !== RPLANES); }
}
/* N685: the living room is its own room built inside the house's, whose back wall shaded its window from every view but the room's own: the
   sun's patches came as you walked in. From inside, no house piece in the living room's own space casts a shadow, whichever room you're in */
let LIVSUN = null;
function livSunPlanes(m) {   // the planes a house piece's shadow is cut with, or null: its own (01 depthMat warms the same)
  if (!R.HOUSE3 || !(INSIDE() || S.view === "livstand") || !m.clippingPlanes || !m.clippingPlanes.length) return null;
  const at = (y, n) => new THREE.Plane(new THREE.Vector3(0, n, 0), -n * y * M);
  return LIVSUN || (LIVSUN = [at(R.HOUSE3.rooms.landing[4] - 1, 1), at(0, -1), new THREE.Plane(new THREE.Vector3(0, 0, 1), -(R.RECESS_Z + 2) * M)]);
}
function livSunCut(r, o, cam, scam, g, dm) { const P = livSunPlanes(dm); if (P) { dm.clippingPlanes = P; dm.clipIntersection = true; } }
/* U3: a row with more to slide to fades at its right edge */
function fadeRows(show) {   // N144: a fade at either end with more; show: the chosen floor or room slid into view (never on a scroll: you're sliding)
  qsa(".r3d-floors:not(.r3d-rmode)").forEach(el => {
    if (show && el.scrollWidth > el.clientWidth) { const b = el.querySelector('button[aria-pressed="true"]:not(.tog)'); if (b) { const l = b.getBoundingClientRect().left - el.getBoundingClientRect().left + el.scrollLeft, r = l + b.offsetWidth;
      if (l < el.scrollLeft + 8) el.scrollLeft = Math.max(0, l - 32); else if (r > el.scrollLeft + el.clientWidth - 8) el.scrollLeft = r - el.clientWidth + 40; } }
    el.classList.toggle("more", el.scrollWidth - el.clientWidth - el.scrollLeft > 4); el.classList.toggle("less", el.scrollLeft > 4); });
}
document.addEventListener("scroll", e => { if (e.target.classList && e.target.classList.contains("r3d-floors")) fadeRows(); }, true);
/* the brand's second line says where you are: the whole house, a floor, a room */
const HERE_NAME = { lower_landing: "Lower landing", lower_stairs: "Lower stairs", lower_store: "Larder", kitchen_cupboard: "Cupboard" };
function brandPlace() {
  /* U3: only the tools that work where you are: in the house's views Room and Edit step aside and Look keeps the house's colours;
     in the house's rooms Plan · Build · Buy too */
  const hv = HOUSEV(S.view), hr = !!ROOMV(); document.body.classList.toggle("hv", hv); document.body.classList.toggle("hroom", hr);
  if (hv && window.DemmaTools && DemmaTools.isOpen() && ["room"].some(k => { const d = qs("#r3d-dp-" + k); return d && !d.hidden; })) DemmaTools.close();
  const el = document.getElementById("brand-place"); if (!el) return;
  let t = "The living room";
  if (S.view === "house") t = { first: "The first floor", ground: "The ground floor", lower: "The lower floor" }[GS.hfloor] || "The whole house";
  else if (ROOMV() && GS.RMODE === "stand" && GS.hereRoom && GS.hereRoom !== "living" && (ROOM_VIEW[GS.hereRoom] || WALK_VIEW[GS.hereRoom]) === S.view)
    t = HERE_NAME[GS.hereRoom] || roomName(GS.hereRoom) || t;   // standing, the room you're in (the lower landing has the kitchen's view)
  else if (ROOMV()) { const id = VIEW_ROOM[S.view], L = id && id !== "living" && Object.values(R.HOUSE3.floors).flatMap(F => F.labels || []).find(l => l.id === id); t = (L && L.name) || (VIEWS[S.view] || {}).label || t; }
  el.textContent = t;
  if (hr) firstRoom(VIEW_ROOM[S.view] || S.view);
  dockSync();   // N304: the dock follows the room (25_dock.js)   // N266: three tips the first time in each room
  canvas.setAttribute("aria-label", `${t} in 3D: drag to look round; in a room, scroll or W and S walk, the left and right arrows or Q and E turn, A and D step aside, Ctrl + scroll the lens`);   // says where you are (it always said the living room)
}
/* on a floor, its rooms as buttons; a room with its own view goes into it, the others are seen from above */
const ROOM_VIEW = { living: "room", kitchen: "kitchen", bed3: "office", bed2: "bed2", master: "master", bathroom: "bath",
  landing: "landing", hall: "hall", garage: "garage", wc: "wc" };   // every room a person stands in has its own view
/* a floor (or the whole house) picked, Angled looks from the house view's direction, Overhead straight down, far enough for all its rooms */
/* on a phone a view from above is framed between the top buttons and the dock: [its share of the height, its middle's drop (px)] */
function freeFrame(any) {   // N186: any, a PC's screen too
  if ((camera.aspect >= 1 && !any) || typeof stage === "undefined" || !stage) return [1, 0];
  const st = stage.getBoundingClientRect(), H = st.height; let top = 0, bot = 0;
  for (const el of document.querySelectorAll(".brand, .r3d-gear, .r3d-mini, #r3d-floors, #r3d-hrooms, #r3d-rmode, .hnav")) { const r = el.getBoundingClientRect();
    if (r.width && r.height && r.bottom - st.top < H * 0.5) top = Math.max(top, r.bottom - st.top); }
  const dk = document.querySelector(".r3d-dock"); if (dk) { const r = dk.getBoundingClientRect(); if (r.height && r.top - st.top > H * 0.5) bot = st.bottom - r.top; }
  return [Math.max(0.4, (H - top - bot) / H), (top - bot) / 2];
}
function fromAbove(cx, y, cz, dist, fov) {  // straight down on (cx, y, cz) from dist (cm) over it, into the free part of a phone's screen
  const house = S.view === "house";       // over the house, measureShift's view offset already centres it between them: kept up to date, the size only here
  if (house && typeof measureShift === "function") measureShift(!!(window.DemmaTools && window.DemmaTools.isOpen()));
  const [k, sh] = freeFrame(), D = dist / k, oz = house ? 0 : -sh * 2 * D * Math.tan(fitFov(fov) * Math.PI / 360) / Math.max(1, stage ? stage.clientHeight : 1);   // the screen's up is -z
  flyTo([cx, y + D, cz + 1 + oz], [cx, y, cz + oz], fov, true, REDUCE);
}
/* N186: an eye and an aim that look at pts (room cm) from e0→a0's side through the lens fov will have, as close as lets their picture's
   width within wf of the screen's and its height within hf of the space between the top rows and the dock, then centred in that space */
function frameFit(e0, a0, pts, fov, wf, hf, ty) {   // ty: where the picture's middle goes (NDC y), else the space's middle
  const cam = camera.clone(); cam.clearViewOffset(); cam.fov = fitFov(fov);
  const [k, sh] = freeFrame(true), P = pts.map(p => v3(...p)), c = [0, 1, 2].map(i => pts.reduce((s, p) => s + p[i], 0) / pts.length), cw = v3(...c);
  const dir = new THREE.Vector3(e0[0] - a0[0], e0[1] - a0[1], e0[2] - a0[2]).normalize();
  const span = D => { cam.position.copy(v3(c[0] + dir.x * D, c[1] + dir.y * D, c[2] + dir.z * D)); cam.lookAt(cw); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
    let a = 9, b = -9, e = 9, f = -9; for (const q of P) { const n = q.clone().project(cam); a = Math.min(a, n.x); b = Math.max(b, n.x); e = Math.min(e, n.y); f = Math.max(f, n.y); } return [a, b, e, f]; };
  let lo = 50, hi = 20000; for (let i = 0; i < 24; i++) { const m = (lo + hi) / 2, [a, b, e, f] = span(m); if (b - a < 2 * wf && f - e < 2 * hf * k) hi = m; else lo = m; }
  const [a, b, e, f] = span(hi), hh = hi * M * Math.tan(cam.fov * Math.PI / 360), H = stage ? stage.clientHeight : 1;
  const right = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion), up = new THREE.Vector3(0, 1, 0).applyQuaternion(cam.quaternion);
  const s = right.multiplyScalar((a + b) / 2 * hh * cam.aspect).add(up.multiplyScalar(((e + f) / 2 - (ty ?? -2 * sh / Math.max(1, H))) * hh));   // the picture's middle to the space's
  const room = w => [-w.x / M, w.y / M, w.z / M];
  return { eye: room(cam.position.clone().add(s)), at: room(cw.clone().add(s)) };
}
/* N186: the living room's Above (VIEWS.room) fills a phone between its rows and the dock, as N171 framed the house; a PC's the same way.
   A phone stood up looks along the room's length, from over the PC wall and through a longer lens: from the window side the room is
   wider than deep, so it could fill only the width (about a third of the height); a PC keeps the window side */
function fitRoomView() {
  const V = VIEWS.room; if (!fitRoomView.e0) { fitRoomView.e0 = V.eye.slice(); fitRoomView.a0 = V.at.slice(); fitRoomView.f0 = V.fov; }
  const pts = [0, R.W].flatMap(x => [R.WINDOW_Z, R.RECESS_Z].flatMap(z => [0, 235].map(y => [x, y, z]))), tall = camera.aspect < 1, F = fitRoomView;
  V.fov = tall ? 30 : F.f0;
  Object.assign(V, frameFit(tall ? [-220, 850, -140] : F.e0, tall ? [238, 60, -140] : F.a0, pts, V.fov, tall ? 0.96 : 0.92, tall ? 0.9 : 1));
}
/* N159: the whole house framed to the screen, on a phone's tall screen as on a PC's wide one, from VIEWS.house's side.
   N171: its walls up to the ridge; N187: by frameFit, so the lens is the house's (from a room it was the room's: a PC came in far too
   close by Whole house, or further off by R3D.set) and every way in frames it the same; measureShift centres it between the rows */
function fitHouseView() {
  if (!R.HOUSE3 || GS.hfloor !== "all") return false;
  const H = VIEWS.house, F = fitHouseView; if (!F.e0) { F.e0 = H.eye.slice(); F.a0 = H.at.slice(); }
  const rs = [...Object.values(R.HOUSE3.rooms || {}), [0, R.W, R.WINDOW_Z, R.RECESS_Z, 0]], tall = camera.aspect < 1;
  const walls = rs.flatMap(r => [r[0], r[1]].flatMap(x => [r[2], r[3]].flatMap(z => [0, 780].map(y => [x, y, z]))));
  const ty = 0.03 + (innerWidth >= 900 ? 0.24 * freeFrame(true)[0] : 0);   // measureShift draws a computer's house lower by 12% of the space: lifted back
  const f = frameFit(F.e0, F.a0, walls, H.fov, tall ? 0.75 : 0.7, tall ? 0.9 : 0.82, ty), m = S.hstreet ? 2 : S.hgarden ? 1.5 : 1;   // N171: Gardens and Next door stand back
  H.at = f.at; H.eye = f.at.map((a, i) => a + (f.eye[i] - a) * m); return true;
}
function floorCam() {
  if (S.view !== "house" || !R.HOUSE3) return;
  if (GS.hfloor === "all" && GS.hfview === "angle") { setView("house"); return; }
  const fy = { first: 260, ground: 0, lower: -260 }[GS.hfloor] ?? 0;
  // the living room too (it's drawn on its own, not in the house's rooms): the ground floor's Overhead left it out of the picture
  const rs = [...Object.values(R.HOUSE3.rooms || {}), [0, R.W, R.WINDOW_Z, R.RECESS_Z, 0]].filter(r => GS.hfloor === "all" || r[4] === fy);
  if (!rs.length) return;
  const x0 = Math.min(...rs.map(r => r[0])), x1 = Math.max(...rs.map(r => r[1])), z0 = Math.min(...rs.map(r => r[2])), z1 = Math.max(...rs.map(r => r[3]));
  const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, w = x1 - x0, d = z1 - z0, y = GS.hfloor === "all" ? 540 : fy;
  const fit = (fov, sx, sy) => { const v = fitFov(fov) * Math.PI / 360, h = Math.atan(Math.tan(v) * camera.aspect); return (camera.aspect < 1 ? 1.12 : 1.25) * Math.max(sx / 2 / Math.tan(h), sy / 2 / Math.tan(v)); };
  // overhead a long lens from high up (the walls straight); flyTo's fourth is "above" (REDUCE held the eye to 6 m)
  if (GS.hfview === "top") { fromAbove(cx, y, cz, 60 + fit(26, w, d), 26); return; }   // U2: flown, not cut
  const H = VIEWS.house, dir = new THREE.Vector3(H.eye[0] - H.at[0], H.eye[1] - H.at[1], H.eye[2] - H.at[2]).normalize();
  const r = 0.5 * Math.hypot(w, d, 235), v = 25 * Math.PI / 180, hh = Math.atan(Math.tan(v) * camera.aspect), D = (camera.aspect < 1 ? 0.5 : 0.9) * r / Math.sin(Math.min(v, hh));   // the floors below show under it too (a phone closer, now it's not held to 6 m)
  flyTo([cx + dir.x * D, y + dir.y * D, cz + dir.z * D], [cx, y + 40, cz], 50, true, REDUCE);
}
function drawRooms() {
  const box = qs("#r3d-hrooms"); if (!box) return;
  const on = S.view === "house" && GS.hfloor !== "all" && !!R.HOUSE3;
  box.hidden = !on; if (!on) return;
  const list = ((R.HOUSE3.floors[GS.hfloor] || {}).labels || []).slice();
  if (GS.hfloor === "ground") list.unshift({ id: "living", name: "Living room" });
  const key = GS.hfloor + list.length;
  if (box.dataset.k === key) return;
  box.dataset.k = key;
  box.innerHTML = list.map(L => `<button type="button" data-hroom="${L.id}">${L.name}</button>`).join("");
}
document.addEventListener("click", e => {
  const b = e.target.closest("[data-hfloor]"); if (b) { GS.hfloor = b.dataset.hfloor; applyFloors(); floorCam(); return; }
  const fvb = e.target.closest("[data-hfview]"); if (fvb) { GS.hfview = fvb.dataset.hfview; applyFloors(); floorCam(); return; }
  if (e.target.closest("#r3d-pick")) { setBare(!document.body.classList.contains("bare")); return; }
  const tg = e.target.closest("[data-htog]"); if (tg) { S[tg.dataset.htog] = !S[tg.dataset.htog]; store.set(KEY, S); applyFloors(); if (S.view === "house" && GS.hfloor === "all") setView("house"); return; }   // N171: and stand back for them
  const r = e.target.closest("[data-hroom]"); if (!r || !R.HOUSE3) return;
  const id = r.dataset.hroom, v = ROOM_VIEW[id];
  if (v) { goRoom(v); return; }
  const L = ((R.HOUSE3.floors[GS.hfloor] || {}).labels || []).find(l => l.id === id); if (!L) return;
  flyTo([L.x + 30, L.y + 520, L.z + 280], [L.x, L.y - 150, L.z], 50, true);
});
let pcGlow, pcLight;
// the PC lit up behind its clear side window: glowing fan rings (three front, one rear), an RGB strip along the top, a light inside
function pcLit() {
  const [cw, ch, cd] = R.PC_CASE, [cz1, cz0] = R.PC_Z, st = R.PC_SHELF_TOP, x = 2.5 + cw - 4.2;
  pcGlow = new THREE.Group();
  const ringM = new THREE.MeshBasicMaterial({ color: "#3fe3b0", toneMapped: false }), rgbM = new THREE.MeshBasicMaterial({ color: "#b46cff", toneMapped: false });
  const ring = (y, z, r) => { const m = new THREE.Mesh(new THREE.TorusGeometry(r * M, 0.0035, 8, 32), ringM); m.position.copy(v3(x, y, z)); m.rotation.y = Math.PI / 2; pcGlow.add(m); };
  for (const y of [st + 11, st + 23.5, st + 36]) ring(y, cz1 - 2.6, 5.2);
  ring(st + 36, cz0 + 2.2, 4.8);
  const strip = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.006, (cd - 6) * M), rgbM); strip.position.copy(v3(2.5 + cw - 1.5, st + ch - 2, (cz0 + cz1) / 2)); pcGlow.add(strip);
  const ramM = new THREE.MeshBasicMaterial({ color: "#ff5ad1", toneMapped: false });
  for (let k = 0; k < 4; k++) { const r = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.004, 0.007), ramM); r.position.copy(v3(4.5, st + 37.2, cz0 + 21.85 + k * 1.3)); pcGlow.add(r); }
  shell.add(pcGlow);
  pcLight = new THREE.PointLight("#9d7bff", 3, 0.6, 2); pcLight.userData.accent = 3; pcLight.position.copy(v3(2.5 + cw / 2, st + ch / 2, (cz0 + cz1) / 2)); shell.add(pcLight);
}
// "i also have deep window sills that allow for lots of plants there": a row of pots along the sill, upright and trailing

/* N266 (U11): three chips the first time in a room (what to tap), once a room on this device; and on a computer a "Keys" button for the keys */
function tipToast(tips, ms) {
  const el = document.getElementById("r3d-toast"); if (!el) return;
  el.textContent = ""; el.classList.remove("act"); el.classList.add("tips");
  for (const t of tips) { const c = document.createElement("span"); c.className = "tip"; c.textContent = t; el.append(c); }
  el.hidden = false; clearTimeout(toast.t); toast.t = setTimeout(() => { el.hidden = true; el.classList.remove("tips"); }, ms);
}
function firstRoom(id) {
  if (!id || document.body.classList.contains("sheet-open")) return;
  const seen = store.get("dh-firstroom", {}); if (seen[id]) return; seen[id] = 1; store.set("dh-firstroom", seen);
  const tips = ["Tap a wall to paint it", "Tap a piece to swap it", "Tap Rooms to change the rest"];   // N904: never over the menu or a panel
  setTimeout(() => { if (!hmOn() && !document.querySelector(".r3d-dpanel:not([hidden])")) tipToast(tips, 6000); }, 900);
}
document.getElementById("r3d-keys")?.addEventListener("click", () => tipToast(["W S or the wheel: walk", "A D: step aside", "Q E or ← →: turn", "R F: up and down", "Drag: look round", "H: the whole house", "1–5: the dock", "Ctrl+Z: undo", "Esc: close"], 9000));
