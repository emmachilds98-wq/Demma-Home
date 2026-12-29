/* ---------------------------------------------------------------- the controls */
let lookWall = "all";            // Look's paint row: all the walls, or one
let hidMode = [], RPLANES = [];   // GS.RMODE, how a room of the house is seen (in it, above, on its own) and what that put away
function press(attr, val) { qsa(`[data-${attr}]`).forEach(b => b.setAttribute("aria-pressed", String(b.dataset[attr] === String(val)))); }
const sameAsScene = () => LAYERS.every(k => (S.lv[k] ?? 0) === (SCENES[S.scene].levels[k] ?? 0));
/* Extras opens on a row per need (ideas.OPTION_GROUPS); picking shows it and flies there; the caption says where, its size, a rough cost */
const OPT = JSON.parse((document.getElementById("opt-data") || {}).textContent || '{"groups":[]}');
const optGroup = k => OPT.groups.find(g => g.k === k);
function optOn(it) {
  if (it.set.sugg) return !!S.sugg[it.set.sugg] && (it.set.sugg !== "bartrolley" || S.beside === "trolley");
  if (it.set.beside) return S.site === "C" && S.beside === it.set.beside;
  if ("lid" in it.set) return !!S.lid === it.set.lid;
  return false;
}
/* one thing per place: the window corner takes the seat, the bench or the cupboard (which fills the alcove shelves' corner), so the
   beside pieces take turns */
function extrasRule(kind, k, on) {
  if (!on) return;
  const off = (...ks) => { S.sugg = Object.assign({}, S.sugg); ks.forEach(x => { if (x !== k) S.sugg[x] = false; }); };
  if (kind === "sugg") {
    if (["windowseat", "seatdrawers", "hallbench", "wardrobe"].includes(k)) off("windowseat", "seatdrawers", "hallbench", "wardrobe");   // N241: the seat with drawers too
    if (k === "wardrobe") { off("alcoveshelves", "bartrolley"); if (S.beside !== "clear") { S.beside = "clear"; toast("The cupboard takes the wall beside the cabinet"); } }
    if (k === "alcoveshelves") off("wardrobe");
  }
  if (kind === "beside" && k !== "clear") { if (S.sugg.wardrobe) off("wardrobe"); if (k !== "trolley") off("bartrolley"); }
}
function optSet(it, on) {
  if (it.set.sugg) { S.sugg = Object.assign({}, S.sugg, { [it.set.sugg]: on }); if (on && S.layout["sg_" + it.set.sugg]) delete S.layout["sg_" + it.set.sugg].off; }
  if (it.set.beside) S.beside = on ? it.set.beside : (S.beside === it.set.beside ? "clear" : S.beside);
  if ("lid" in it.set && on) S.lid = it.set.lid;
  if (on && (it.set.beside || it.set.sugg === "bartrolley")) { S.site = "C"; S.cab = "compact"; }
  if (on && it.set.sugg === "bartrolley") S.beside = "trolley";                                    // the slim trolley, dressed as a bar
  if (on && it.set.beside && S.sugg.bartrolley) S.sugg = Object.assign({}, S.sugg, { bartrolley: false });   // the rail takes its place
  if (it.set.sugg === "barcase") S.plants = on ? "corner" : DEF.plants;                           // under the case on the breast; off, back to the plan
  if (it.set.sugg) extrasRule("sugg", it.set.sugg, on); else if (it.set.beside) extrasRule("beside", it.set.beside, on);
}
function optPick(gk, v) {
  const g = optGroup(gk); if (!g) return;
  const it = g.items.find(i => i.v === v);
  if (g.mode === "one") { for (const o of g.items) if (o !== it && optOn(o)) optSet(o, false); if (it) optSet(it, true); }
  else if (g.mode === "any" && it) optSet(it, !optOn(it));
  else if (it) optSet(it, true);
  applyState();
  if (it && optOn(it)) optSee(gk, it);
}
/* the room opens on your plan; Try options shows what else could go in each place (‹ › on its card), the plan bar what they add;
   Back to my plan puts everything back */
let tryOpts = false;
const FIRMS = new Set((R.FIRM && R.FIRM.sugg) || []);
const PLACE_GROUPS = { wall: ["storage"], dining: ["bar"], sofa: ["coffee", "blankets", "corner"] };
const placeOpts = pl => (PLACE_GROUPS[pl] || []).flatMap(gk => { const g = optGroup(gk); return g ? g.items.map(it => [g, it]) : []; });
const isFirm = it => (it.set.sugg && FIRMS.has(it.set.sugg)) || (it.set.beside && R.FIRM && it.set.beside === R.FIRM.beside);
function placeOf(id) {                    // the place whose options include the piece you tapped
  const k = id.startsWith("sg:") ? id.slice(3) : null;
  for (const pl of Object.keys(PLACE_GROUPS)) for (const [, it] of placeOpts(pl)) {
    if (k && it.set.sugg === k) return pl;
    if ((id === "beside" || id.startsWith("bes")) && it.set.beside) return pl;
  }
  if (id === "cab") return "dining";
  return null;
}
function placeIx(pl, id) {                // which option the card opens on: the one you tapped, else the one that's on, else the first
  const L = placeOpts(pl), k = id && id.startsWith("sg:") ? id.slice(3) : null;
  let i = k ? L.findIndex(([, it]) => it.set.sugg === k) : -1;
  if (i < 0) i = L.findIndex(([, it]) => optOn(it));
  return Math.max(0, i);
}
const besideCost = k => { for (const g of OPT.groups) for (const it of g.items) if (it.set.beside === k && it.cost) return it.cost; return [0, 0]; };
function optDelta() {
  let n = 0, lo = 0, hi = 0;
  for (const [k, on] of Object.entries(S.sugg)) if (on && !FIRMS.has(k) && PD.sugg[k]) { n++; lo += PD.sugg[k][1]; hi += PD.sugg[k][2]; }
  let off = 0; for (const k of FIRMS) if (!S.sugg[k] && PD.sugg[k]) { off++; lo -= PD.sugg[k][1]; hi -= PD.sugg[k][2]; }   // a pick taken away: a swap counts once
  const FI = new Set((R.FIRM && R.FIRM.ideas) || []);                                           // the C-table is in the plan
  for (const [k, on] of Object.entries(S.ideas)) if (on && !FI.has(k) && PD.ideas[k]) { n++; lo += PD.ideas[k][1]; hi += PD.ideas[k][2]; }
  for (const k of FI) if (!S.ideas[k] && PD.ideas[k]) { off++; lo -= PD.ideas[k][1]; hi -= PD.ideas[k][2]; }
  const fb = R.FIRM ? R.FIRM.beside : "clear";
  if (S.beside !== fb) { n++; const c = besideCost(S.beside), f = besideCost(fb); lo += c[0] - f[0]; hi += c[1] - f[1]; }
  return { n: Math.max(n, off), lo, hi };
}
const gbp = v => "£" + Math.round(Math.abs(v)).toLocaleString("en-GB");
function updatePlanBar() {
  const el = qs("#r3d-plansum"); if (!el) return;
  const P = PD.plan || [0, 0];
  if (!tryOpts) { el.textContent = `Your plan · ${gbp(P[0])}–${gbp(P[1]).slice(1)}`; return; }
  const d = optDelta();
  if (!d.n) { el.textContent = "Tap a place to try something"; return; }
  const sign = (d.lo + d.hi) / 2 >= 0 ? "+" : "−", a = Math.min(Math.abs(d.lo), Math.abs(d.hi)), b = Math.max(Math.abs(d.lo), Math.abs(d.hi));
  el.textContent = `${d.n} option${d.n > 1 ? "s" : ""} on · ${sign}${gbp(a)}–${gbp(b).slice(1)}`;
}
/* v40.2, back to a good view whenever you're lost: the whole house, every floor */
function wholeRoom() {
  if (SH) showStop(true);
  if (GS.actId) actLeave();
  if (S.cam === "look") { S.cam = "orbit"; applyCam(false); syncButtons(); }
  if (R.HOUSE) GS.hfloor = "all";
  setView(R.HOUSE ? "house" : "room"); qs("#r3d-home")?.classList.remove("lost");
}
/* v68, the client: the lift-up bed: Lift the bed raises the ottoman's lid from the foot on its struts (the four boxes inside), again lowers it */
function liftBed(on, k = "bed_lift") {   // N450: bedroom 2's leather bed too (bed2_lift_door, bed2_lift_wall)
  const P = HPARTS[k]; if (!P) return;
  P.tw = { a: P.t, to: on ? 1 : 0, t0: performance.now() }; dirty();
  if (GS.actId === "hbed") renderAct();                             // the card follows (where the lid is going)
}
/* N685: open, the living room's door is the room's own leaf from both sides, lit as the room is. From the hall you saw the house's leaf over
   it, dark, till you were in the room. Shut, the hall keeps the house's. Its lever takes a metal of its own, so the room's view doesn't cut it */
let livLever = null;
function livDoorPose(P, r) {
  livLeaf.rotation.y = P.g.rotation.y; const hex = finGet("hall", 6);
  livLeaf.traverse(m => { if (!m.isMesh || m.material.metalness) return; const c0 = m.material.userData.c0 || (m.material.userData.c0 = m.material.color.clone());
    if (/^#/.test(hex || "")) m.material.color.set(hex); else m.material.color.copy(c0); });
  P.g.traverse(m => { if (!m.isMesh) return;
    if (m.material.userData.hk === "door_leaf") m.visible = Math.abs(r) < 0.01;
    else if (m.material.userData.hk === "chrome") m.material = livLever || (livLever = reg(new THREE.MeshStandardMaterial({ color: m.material.color, metalness: 0.8, roughness: m.material.roughness }))); });
}
function partPose(P, t) {   // three's x is flipped: the foot rises (about z), a door turns into its room (about y); its own parts with it
  t = t ?? P.t; joinOut(P);   // N193: out of the house's join first
  const r = t * P.angle * Math.PI / 180;   // N450: a lid hinged along x too (three's x flipped: that one not turned back)
  if (P.axis === "roll") P.g.scale.y = 1 - t * 0.99;                     // N535: a roller screen rolls up into its case from its top
  else if (P.axis === "keep") P.g.scale.y = 1 / (1 - t * 0.99);           // its bar rides up with it, its own size
  else if (P.axis === "sz") P.g.position.z = (P.z0 ?? (P.z0 = P.g.position.z)) + t * P.angle * M;   // N780: a slider or a pocket door runs along z
  else if (P.axis === "cz") P.g.scale.z = 1 - t * P.angle / 100;          // a concertina squashes to its stack
  else if (P.axis === "cx") P.g.scale.x = 1 - t * P.angle / 100;          // N833: a curtain panel gathers to its stack along x
  else if (P.axis === "y") P.g.rotation.y = -r; else if (P.axis === "x") P.g.rotation.x = r; else P.g.rotation.z = -r;
  if (livLeaf && P === HPARTS["door.living_door"]) livDoorPose(P, r);
  for (const K of P.kids || []) partPose(K, t);
}
function liftTick(now) {   // each frame while a part moves (the frame loop, like the cabinet's doors)
  let on = false;
  for (const P of Object.values(HPARTS)) { if (!P.tw) continue;
    const k = Math.max(0, Math.min(1, (now - P.tw.t0) / 900)), e = k * k * (3 - 2 * k); P.t = P.tw.a + (P.tw.to - P.tw.a) * e;
    partPose(P); on = true; if (k >= 1) P.tw = null; }
  return on;
}
function rollScreen(k, up) { const P = HPARTS[k]; if (!P) return; P.tw = { a: P.t, to: up ? 1 : 0, t0: performance.now() }; dirty(); }   // N535: the pull-down screen
/* tap a door, it opens or shuts on its hinge; its card opens or shuts every door; the bathroom's stops on the bath (DOOR_HANG) */
const doorOpen = P => !!(P && (P.tw ? P.tw.to === 1 : P.t > 0.5));
function swingDoor(k, on) {
  const P = HPARTS[k]; if (!P) return;
  P.tw = { a: P.t, to: on ? 1 : 0, t0: performance.now() }; dirty();
  if (shutDoor(k)) { if (on && BINS.includes(k)) BINS.forEach(b => b !== k && doorOpen(HPARTS[b]) && swingDoor(b, false)); }   // not kept (the bins one at a time)
  else { S.doors = Object.assign({}, S.doors, { [k]: on ? 1 : 0 }); store.set(KEY, S); }   // remembered
  const onLanding = R.HOUSE3 && R.HOUSE3.rooms && roomDoors().list.some(([pk, a, b]) => pk === k && (a === "landing" || b === "landing"));   // N101: the stairwell seen through it
  if (k === "door.living_door" || onLanding) setTimeout(() => { applyFloors(); reshadow(); }, on ? 0 : 950);   // what's seen through it (once it's shut)
  else setTimeout(() => roomCull(true), on ? 0 : 950);   // N16: the room behind it drawn (left out once it's shut)
  if (typeof placeRoomLights === "function") setTimeout(() => { placeRoomLights(); dirty(); }, on ? 0 : 950);   // N108: the room behind it lit (its lights already on at their level)
}
function swingAll(on) { for (const k of Object.keys(HPARTS)) if (k.startsWith("door.") && !(on && shutDoor(k))) swingDoor(k, on); if (GS.actId) renderAct(); }
/* three ways to view a room: in it, from above (cut away over it), on its own (the house cut to its walls) */
const VIEW_ROOM = Object.fromEntries(Object.entries(ROOM_VIEW).map(([r, v]) => [v, r]));
/* B5: Above writes the room's name faint on its floor; On its own a soft shadow under it. One small group, rebuilt on each change */
let rmodeG = null;
function rmodeDress(rr, rid) {
  if (rmodeG) { rmodeG.traverse(o => { if (o.material) { o.material.map && o.material.map.dispose(); o.material.dispose(); o.geometry.dispose(); } }); rmodeG.parent && rmodeG.parent.remove(rmodeG); rmodeG = null; }
  if (!rr || !houseG || GS.RMODE === "in") return;
  const [x0, x1, z0, z1, fy] = rr, w = x1 - x0, d = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
  rmodeG = new THREE.Group(); houseG.add(rmodeG);
  const flat = (tex, sw, sd, y, op) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(sw * M, sd * M), new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: op, depthWrite: false, toneMapped: false }));
    m.rotation.x = -Math.PI / 2; m.position.copy(v3(cx, y, cz)); m.raycast = () => {}; rmodeG.add(m); return m; };   // never in a tap's way
  if (GS.RMODE === "alone") {
    const tex = canvasTex(256, 256, (g, W, H) => { g.clearRect(0, 0, W, H);   // a pale floor fading out, the room's shadow darker in its middle
      let gr = g.createRadialGradient(W / 2, H / 2, 4, W / 2, H / 2, W / 2); gr.addColorStop(0, "rgba(226,221,211,0.9)"); gr.addColorStop(0.55, "rgba(226,221,211,0.55)"); gr.addColorStop(1, "rgba(226,221,211,0)");
      g.fillStyle = gr; g.fillRect(0, 0, W, H);
      gr = g.createRadialGradient(W / 2, H / 2, 4, W / 2, H / 2, W * 0.36); gr.addColorStop(0, "rgba(40,36,30,0.55)"); gr.addColorStop(0.7, "rgba(40,36,30,0.3)"); gr.addColorStop(1, "rgba(40,36,30,0)");
      g.fillStyle = gr; g.fillRect(0, 0, W, H); });
    flat(tex, w * 2.2 + 80, d * 2.2 + 80, fy - 31, 1).renderOrder = -1;
  } else if (GS.RMODE === "above") {
    const fk = { "-260": "lower", "0": "ground", "260": "first" }[String(fy)], Ls = ((R.HOUSE3.floors[fk] || {}).labels || []);
    const L = Ls.filter(l => l.x >= x0 - 5 && l.x <= x1 + 5 && l.z >= z0 - 5 && l.z <= z1 + 5).sort((a, b) => Math.hypot(a.x - cx, a.z - cz) - Math.hypot(b.x - cx, b.z - cz))[0];
    const name = (L && L.name) || rid; if (!name) return;
    const tex = canvasTex(1024, 256, (g, W, H) => { g.clearRect(0, 0, W, H); g.font = "600 120px Figtree, system-ui, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
      g.lineWidth = 14; g.strokeStyle = "rgba(20,24,22,0.55)"; g.strokeText(name, W / 2, H / 2); g.fillStyle = "rgba(255,252,245,0.95)"; g.fillText(name, W / 2, H / 2); });
    const tw = Math.min(w * 0.8, d * 0.8 * 4, 260), lab = flat(tex, tw, tw / 4, fy + 100, 0.75);   // over the furniture, under the camera
    lab.material.depthTest = false; lab.renderOrder = 998; lab.userData.rlabel = true; lab.visible = labelsOn;
  }
}
function setRmode(m, quiet) {
  GS.RMODE = ROOMV() && m !== "in" ? m : "in";
  if (GS.RMODE !== "stand") standLook(false);
  if (typeof brandPlace === "function") brandPlace();   // standing names the room you're in
  const rid = VIEW_ROOM[S.view], rr = (GS.RMODE === "above" || GS.RMODE === "alone") && R.HOUSE3 && (R.HOUSE3.rooms || {})[rid];
  const planes = [];
  if (rr) { const [x0, x1, z0, z1, fy] = rr, top = fy + (R.HOUSE3.ceil || 235) - 3, g = 15, P = (x, y, z, c) => new THREE.Plane(new THREE.Vector3(x, y, z), c * M);
    planes.push(P(0, -1, 0, top));                                                    // the ceiling and everything over it off
    if (GS.RMODE === "alone") planes.push(P(1, 0, 0, x1 + g), P(-1, 0, 0, -(x0 - g)), P(0, 1, 0, -(fy - 30)), P(0, 0, 1, -(z0 - g)), P(0, 0, -1, z1 + g)); }
  RPLANES = planes;
  for (const m_ of Object.values(HMATS || {})) houseClip(m_, planes, false);   // union: outside any plane goes (padded to 6, the same shaders)
  for (const k of ["tile", "ceiling", "shade_ceil"]) if (HMATS && HMATS[k]) HMATS[k].visible = !rr;   // and the ceilings' shade   // the roof's tiles off too (its low eaves lay over the bathroom's corner from above); the ceilings and slopes below the cut (the bathroom's dormer ceiling)
  hidMode.forEach(o => o.visible = true); hidMode = []; applyFloors();
  if (rr && (GS.RMODE === "alone" || rr[4] < 0)) scene.children.forEach(o => { if (o !== houseG && o !== lightRig && !o.isLight && o !== (sun && sun.target) && o.visible) { o.visible = false; hidMode.push(o); } });
  if (rr && GS.RMODE === "alone") { const fk = { "-260": "lower", "0": "ground", "260": "first" }[String(rr[4])];   // only the room's own floor
    for (const [k, g] of Object.entries(HFLOOR)) if (k !== fk && !(fk === "first" && k === "roof") && g.visible) { g.visible = false; hidMode.push(g); } }   // the client: "walls are clipping out when not necessary": a first-floor room's walls under the roof (its gable, dormer cheeks, slopes) are in the roof's group: kept, the planes trim it
  rmodeDress(rr, rid); if (typeof haloShow === "function") haloShow();   // N116: the bulbs' glow only seen from in the room
  if (rr) { const [x0, x1, z0, z1, fy] = rr, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, w = x1 - x0, d = z1 - z0;
    // far enough that the room fills the screen, whatever its shape (a phone stands it up the screen's long side)
    const fit = (fov, sx, sy) => { const v = fitFov(fov) * Math.PI / 360, h = Math.atan(Math.tan(v) * camera.aspect); return 1.35 * Math.max(sx / 2 / Math.tan(h), sy / 2 / Math.tan(v)); };   // a margin, the room clear of the buttons
    if (GS.RMODE === "above") fromAbove(cx, fy, cz + d * 0.04, 40 + fit(32, w, d), 32);   // between a phone's buttons   // U2: flown, not cut; a longer lens, from above (it was held to 6 m)
    else { const r = 0.5 * Math.hypot(w, d, 235), v = 22.5 * Math.PI / 180, h = Math.atan(Math.tan(v) * camera.aspect), D = (camera.aspect < 1 ? 0.62 : 0.85) * r / Math.sin(Math.min(v, h));   // the room's sphere in the narrower side (a phone stands closer)
      const sx = Math.sign(233 - cx) || 1, sz = Math.sign(95 - cz) || 1;   // from the house's middle: over its inside walls, the outside wall behind
      flyTo([cx + sx * D * 0.4, fy + 60 + D * 0.78, cz + sz * D * 0.48], [cx, fy + 50, cz], 45, true, REDUCE); } }
  else if (GS.RMODE === "stand") standIn();
  else if (!quiet) setView(S.view);
  reshadow(); dirty();
}
qs("#r3d-home")?.addEventListener("click", wholeRoom);
qs("#r3d-wallsel")?.addEventListener("change", e => { lookWall = e.target.value; syncButtons(); });   // which wall the paints go on
document.addEventListener("keydown", e => { if ((e.key === "h" || e.key === "H") && !e.ctrlKey && !e.metaKey && !e.altKey && !/input|textarea|select/i.test(e.target.tagName)) wholeRoom(); });
let lostT = 0;
function lostCheck() {   // inside the room and nearly facing a wall, or looking at the floor or ceiling close up: the button glows, once a while
  const now = performance.now(); if (now - lostT < 1500 || S.edit) return; lostT = now;
  const d = new THREE.Vector3(); camera.getWorldDirection(d);
  const dist = camera.position.distanceTo(controls.target), tooSteep = Math.abs(d.y) > 0.93 && camera.position.y < R.CEIL * M;
  const b = qs("#r3d-home"); if (!b) return;
  if ((dist < 0.12 || tooSteep) && !b.classList.contains("lost")) { b.classList.add("lost"); setTimeout(() => b.classList.remove("lost"), 5000); }
}
function backToPlan() {                   // the plan: your picks, the bar beside the cabinet, no ideas
  S.sugg = Object.assign({}, DEF.sugg); S.svar = Object.assign({}, DEF.svar); S.ideas = Object.assign({}, DEF.ideas); S.beside = DEF.beside; S.plants = DEF.plants;
  S.barflap = S.lid = S.ctop = S.sdraw = false; S.scopen = DEF.scopen; S.trolley = "park"; applySvar(); applyState();   // N99: the stair curtain drawn back
}
function setTry(on) {
  tryOpts = !!on; root.classList.toggle("trying", tryOpts);
  const t = qs("#r3d-try"); if (t) t.setAttribute("aria-checked", String(tryOpts));
  const bk = qs("#r3d-back"); if (bk) bk.hidden = !tryOpts;
  if (!tryOpts) { closeAct(); backToPlan(); } else { window.DemmaTools?.close(); toast("Tap a place to see what else could go there"); }
  updatePlanBar();
}
qs("#r3d-try")?.addEventListener("click", () => setTry(!tryOpts));
qs("#r3d-back")?.addEventListener("click", () => setTry(false));
function optSee(gk, it) {
  const g = optGroup(gk); it = it || (g && g.items.find(optOn));
  if (!it) { toast("Pick one first: the room shows it"); return; }
  if (it.aim && it.aim.view) setView(it.aim.view); else if (it.aim) flyTo(it.aim.eye, it.aim.at, it.aim.fov || 55);
}
function syncOpts() {
  for (const g of OPT.groups) {
    const on = g.items.filter(optOn);
    qsa(`[data-opt^="${g.k}:"]`).forEach(b => { const v = b.dataset.opt.split(":")[1], it = g.items.find(i => i.v === v);
      b.setAttribute("aria-pressed", String(v === "none" ? !on.length : !!(it && optOn(it)))); });
    const cap = qs(`[data-optcap="${g.k}"]`); if (!cap) continue;
    const say = it => `${it.title} (${it.size}${it.cost ? `; about £${it.cost[0]}–${it.cost[1]}` : ""}). ${it.where}`;
    cap.textContent = on.length ? on.map(say).join(" ") + (g.mode === "any" ? "" : " " + g.note.split(".").slice(1).join(".").trim()) : g.note;
  }
}
function syncButtons() {
  press("site", S.site); press("dining", S.dining); press("scene", S.scene); press("tod", S.tod);
  qsa("[data-scene]").forEach(b => b.classList.toggle("adjusted", b.dataset.scene === S.scene && !(sameAsScene() && S.master === 100)));   // "Bright · adjusted"
  const ln = qs("#r3d-litst"); if (ln) ln.textContent = SCENES[S.scene].name + (sameAsScene() && S.master === 100 ? "" : " · adjusted") + (S.tod === "day" ? " · daytime" : "");
  const bn = qs("#r3d-boost"); if (bn) bn.hidden = !tableOpen(); press("lamp", S.lamp);
  const wh = (lookWall === "all" ? paintHex() : chHex("w:" + lookWall)).toLowerCase();                 // the paint row shows the chosen wall's paint
  qsa("[data-paint]").forEach(b => b.setAttribute("aria-pressed", String(lookWall === "all" ? S.paint === b.dataset.paint : R.PAINTS[b.dataset.paint].hex.toLowerCase() === wh)));
  const ws = qs("#r3d-wallsel"); if (ws && ws.value !== lookWall) ws.value = lookWall;   // the wall picker is a list now
  qsa("[data-lookwall]").forEach(b => { const k = b.dataset.lookwall; b.setAttribute("aria-pressed", String(k === lookWall)); const i = b.querySelector("i"); if (i) i.style.setProperty("--c", k === "all" ? paintHex() : chHex("w:" + k)); });
  const wm = qs("[data-wallmatch]"); if (wm) { wm.hidden = lookWall === "all"; wm.disabled = !S.walls[lookWall]; }
  press("drawers", S.drawers ? "out" : "in"); press("quality", S.quality); press("view", S.view);
  press("ceil", S.ceil); press("skirt", S.skirt); press("hceil", S.hceil && S.hceil !== "white" ? "" : "white"); press("plants", S.plants); press("chairs", S.chairs); press("seat", S.seat);
  press("cabw", S.cabw); press("tdoor", S.tdoor ? "open" : "shut"); press("sofa", S.sofa); press("sbed", S.sbed ? "out" : "in");   //
  press("cam", S.cam); press("pad", S.pad ? "on" : "off"); press("foot", S.foot ? "on" : "off"); press("beside", S.beside); syncEye();
  qsa("[data-tog]").forEach(b => b.setAttribute("aria-pressed", String(!!S[b.dataset.tog])));
  qsa("[data-flip]").forEach(b => b.setAttribute("aria-pressed", String(!!S[b.dataset.flip])));
  qsa("[data-idea]").forEach(b => b.setAttribute("aria-pressed", String(!!S.ideas[b.dataset.idea])));
  qsa("[data-sugg]").forEach(b => b.setAttribute("aria-pressed", String(!!S.sugg[b.dataset.sugg])));
  qsa("[data-svar]").forEach(b => { const [k, v] = b.dataset.svar.split(":"); b.setAttribute("aria-pressed", String(svarOf(k) === v)); });
  let anyOn = false; qsa("[data-svrow]").forEach(r => { const on = !!S.sugg[r.dataset.svrow]; r.hidden = !on; anyOn = anyOn || on; });
  const svn = qs("#r3d-svnone"); if (svn) svn.hidden = anyOn;
  qsa("[data-decor]").forEach(b => { const [k, v] = b.dataset.decor.split(":"); b.setAttribute("aria-pressed", String(S.decor[k] === v)); });
  qs("#r3d-custom").value = lookWall === "all" ? S.custom : chHex("w:" + lookWall);
  qsa("[data-paintcustom]").forEach(b => b.setAttribute("aria-pressed", String(lookWall === "all" ? S.paint === "custom" && S.custom.toLowerCase() === b.dataset.paintcustom.toLowerCase() : wh === b.dataset.paintcustom.toLowerCase())));
  if (/^#[0-9a-f]{6}$/i.test(S.ceil) && qs("#r3d-ceil")) qs("#r3d-ceil").value = S.ceil;
  if (/^#[0-9a-f]{6}$/i.test(S.hceil || "") && qs("#r3d-hceil")) qs("#r3d-hceil").value = S.hceil;
  if (S.skirt !== "match" && qs("#r3d-skirt")) qs("#r3d-skirt").value = S.skirt;
  const warmWord = w => w < 25 ? "candle" : w < 45 ? "warm" : w <= 55 ? "warm white" : w < 80 ? "soft white" : "neutral";
  qsa("[data-lv]").forEach(i => { const k = i.dataset.lv, v = k === "master" ? S.master : k === "warm" ? (S.warm ?? 50) : (S.lv[k] ?? 0); i.value = v;
    qs(`[data-lvout="${k}"]`).textContent = k === "warm" ? warmWord(v) : `${Math.round(v)}%`; });
  qsa("[data-col]").forEach(i => { i.value = S.col[i.dataset.col] || WARM; });
  syncOpts();
  outRow();                                                                                         // Room → Taken out
  if (GS.actId) renderAct();                                                                           // the item's card follows
}
root.addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b || !root.contains(b)) return;
  const d = b.dataset;
  if (d.show) { showCtl(d.show); return; }
  if (SH) { if (d.view || d.walk || d.eye || d.level || b.id === "r3d-reset" || b.id === "r3d-full") SH.own = true; else if (!d.showopen) showStop(true); }   // the camera's buttons leave the show running
  if (d.view) { setView(d.view); return; }
  if (d.takeout) { takeOut(d.takeout); return; }                             // a piece out of the room (Room → Taken out puts it back)
  if (d.outback) { putBack(d.outback); return; }
  if (d.hputback) { const k = d.hputback; setPiece(k, "removed", null).then(() => { toast(`${HIT(k).n} is back`); if (GS.actId) renderAct(); }); return; }   // a house piece back, from the toast (or its room's floor card)
  if (d.hputall) { const rm = d.hputall, ks = roomOuts(rm); Promise.all(ks.map(k => setPiece(k, "removed", null))).then(() => { toast(`Everything's back in ${roomName(rm)}`); if (GS.actId) renderAct(); }); return; }   // N149
  if (d.turnit) { const id = d.turnit; if (!MOV[id]) return; pushUndo(); turnItem(id, 90); placeAll(); store.set(KEY, S); dirty(); if (GS.actId) renderAct(); return; }   // a quarter turn from its card
  if (d.rmode) { if (LIVV()) setView(LIV_RMODE[d.rmode]); else setRmode(d.rmode);
    if (GS.actId) { actLeave(); if (hmOn()) renderAct(); } return; }   // in it, from above, on its own (v78b: the living room's views)
  if (d.hbed) { liftBed(d.hbed === "up"); return; }
  if (d.hroll) { const [k, w] = d.hroll.split(":"), ks = /^curtain[.]\w+$/.test(k) ? [k + ".l", k + ".r"].filter(q => HPARTS[q]) : [k];   // N833: a room's two panels together
    for (const q of ks) { rollScreen(q, w === "up"); if (/^curtain[.]/.test(q)) S.doors = Object.assign({}, S.doors, { [q]: w === "up" ? 1 : 0 }); }
    if (/^curtain[.]/.test(k)) store.set(KEY, S); renderAct(); return; }   // N535: bedroom 1's screen, from its card
  if (d.hlift) { const [k, w] = d.hlift.split(":"); liftBed(w === "up", k); renderAct(); return; }   // N450: bedroom 2's leather bed, from its card                          // the bed's card
  if (d.hdoor) { swingDoor(d.hdoor, !doorOpen(HPARTS[d.hdoor])); if (GS.actId) renderAct(); return; }   // a door's card
  if (d.hdoors) { swingAll(d.hdoors === "open"); return; }
  if (d.walk) { if (e.detail === 0) walk(d.walk); return; }   // a pointer moves on pointerdown (held, it repeats); Enter or Space here
  if (d.eye) { lift(+d.eye); return; }
  if (d.level) { levelView(); return; }
  if (d.site) { S.site = d.site; applyState(); if (S.view === "dining") setView("dining"); }
  else if (d.dining) { S.dining = d.dining; S.tdoor = false; applyState(); if (S.view === "dining") setView("dining"); }   // folding it shuts the door too
  else if (d.sofa) { S.sofa = d.sofa; if (S.sofa === "mine") S.sbed = false; applyState();          // N440: a sofa's card follows to the one shown
    const SOFAS = { mine: "sofa", bed: "sofa2", grey: "sofa3", bench: "winbench" };
    if (/^mov:(sofa\d?|chaise2|ott3|winbench)$/.test(GS.actId || "")) { GS.actId = "mov:" + SOFAS[S.sofa]; renderAct(); } }       // your sofa or the green sofa bed
  else if (d.stools) { S.stools = d.stools === "out"; if (S.stools) S.sofa = "bed"; applyState(); }   // the sofa bed's stools out or in
  else if (d.hr) { S.hr = Object.assign({}, S.hr, { [d.hr]: !(S.hr || {})[d.hr] }); applyState(); }   // a headrest up or down
  else if (d.hrall) { S.hr = d.hrall === "up" ? { 0: true, 1: true, 2: true, 3: true, 4: true } : {}; applyState(); }
  else if (d.sbed) { S.sbed = d.sbed === "out"; if (S.sbed && S.sofa !== "grey") S.sofa = "bed"; else if (!S.sbed) S.made = false; applyState(); }
  else if (d.made) { S.made = d.made === "on"; if (S.made) { if (S.sofa !== "grey") S.sofa = "bed"; S.sbed = true; } applyState(); }   // N138: made up once it's out          // its bed pulled out
  else if (d.cabw) { S.cabw = d.cabw; applyState(); if (S.view === "dining" || S.view === "chairs") setView(S.view); }              // the table 90 or 80 wide
  else if (d.tdoor) { S.tdoor = d.tdoor === "open"; if (S.tdoor && S.chairs === "open") S.chairs = "cupboard"; applyState(); }
  else if (d.scene) S.scene = d.scene, S.lv = Object.assign({}, SCENES[d.scene].levels), S.master = 100, applyLight(), updateCaption(), store.set(KEY, S);   // tapping the tile again resets it
  else if (d.tod) S.tod = d.tod, applyLight(), updateCaption(), store.set(KEY, S);
  else if (d.ceil) S.ceil = d.ceil, repaint(), store.set(KEY, S), dirty();
  else if (d.hceil) S.hceil = d.hceil, hceilApply(), syncButtons(), store.set(KEY, S), dirty();   // the house's ceilings white again
  else if (d.skirt) S.skirt = d.skirt, repaint(), store.set(KEY, S), dirty();
  else if (d.colreset) S.col[d.colreset] = WARM, applyLight(), store.set(KEY, S);
  else if (d.flip === "drawers" || d.flip === "ctop") { S[d.flip] = !S[d.flip]; applyState(); }   // N148: Room's row of switches
  else if (d.tog) S[d.tog] = !S[d.tog], applyLight(), store.set(KEY, S);
  else if (d.layer) { const [k, v] = d.layer.split(":"); S.lv = Object.assign({}, S.lv, { [k]: v === "on" ? (SCENES[S.scene].levels[k] || 60) : 0 }); applyLight(); updateCaption(); store.set(KEY, S); }   // a light on or off from a card
  else if (d.opt) { const [gk, v] = d.opt.split(":"); optPick(gk, v); }                            // the option rows
  else if (d.optsee) { optSee(d.optsee); return; }
  else if (d.ctop) { S.ctop = d.ctop === "up"; applyState(); }                                       // the lift-top coffee table
  else if (d.sugg || d.suggall) {     // a suggestion on or off (a piece you'd removed in Edit room comes back), or all of them
    const keys = d.sugg ? [d.sugg] : qsa("[data-sugg]").map(x => x.dataset.sugg), on = d.sugg ? !S.sugg[d.sugg] : d.suggall === "on";
    S.sugg = Object.assign({}, S.sugg); keys.forEach(k => { S.sugg[k] = on; if (S.layout["sg_" + k]) delete S.layout["sg_" + k].off; });
    if (on && keys.includes("bartrolley")) { S.beside = "trolley"; S.site = "C"; S.cab = "compact"; }   // it's the slim trolley, dressed
    if (keys.includes("barcase")) S.plants = on ? "corner" : DEF.plants;                               // under the case, on a free breast
    if (d.sugg) extrasRule("sugg", d.sugg, on);                                                        // one thing per place
    else if (on) { S.sugg.hallbench = S.sugg.wardrobe = S.sugg.seatdrawers = false; S.sugg.windowseat = true; S.sugg.alcoveshelves = true; }   // all on: the corner takes the seat
    applyState(); }
  else if (d.optclear) {                                                                               // every extra off, back to the plan
    backToPlan(); closeAct(); toast("Back to your plan"); }                                            // your picks stay (they're the plan)
  else if (d.svar) { const [k, v] = d.svar.split(":"); S.svar = Object.assign({}, S.svar, { [k]: v }); applySvar(); placeAll(); updateCaption(); store.set(KEY, S); dirty(); }
  else if (d.tour) { tourCtl(d.tour); return; }
  else if (b.id === "r3d-tourbtn") { tourStart(); return; }
  else if (b.id === "r3d-link") { copyLook(); return; }
  else if (d.decor) {           // decor; picking what's in the case (or its frame) shows the case, which hangs with the table by the stairs
    const [k, v] = d.decor.split(":"), was = caseOn(); S.decor = Object.assign({}, S.decor, { [k]: v });
    if ((k === "fill" || k === "frame") && S.site === "A") S.site = "C";                              // the case needs the breast free (it's the plan)
    applyState(); if ((k === "fill" || k === "frame") && !was) setView(caseBreast() ? "breast" : "corner"); }
  else if (d.idea) histPush(), S.ideas = Object.assign({}, S.ideas, { [d.idea]: !S.ideas[d.idea] }), applyLight(), placeAll(), updateCaption(), store.set(KEY, S);
  else if (d.plants) {           // the layout puts the stand and the shelf back on their spots for it
    S.plants = d.plants; for (const k of ["plants", "records"]) if (S.layout[k]) { delete S.layout[k].x; delete S.layout[k].z; delete S.layout[k].rot; }
    applyState(); }
  else if (d.feature) {                                                                                // item 13: feature-wall presets
    S.walls = {}; if (d.feature !== "none") S.walls[d.feature] = "#5e6a5b"; repaint(); updateCaption(); store.set(KEY, S); dirty(); }
  else if (d.lookwall) lookWall = d.lookwall;                                                        // which wall the paints go on
  else if (d.wallmatch) setWall(lookWall, "match"), repaint(), updateCaption(), store.set(KEY, S), dirty();
  else if (d.paint) (lookWall === "all" ? (S.paint = d.paint) : setWall(lookWall, d.paint)), repaint(), updateCaption(), store.set(KEY, S), dirty();
  else if (d.lamp) S.lamp = d.lamp, applyState();
  else if (d.drawers) S.drawers = d.drawers === "out", applyState();
  else if (d.chairs) { S.chairs = d.chairs; if (d.chairs === "open") S.tdoor = false; applyState(); }   // one door open at a time
  else if (d.seat) S.seat = d.seat, applyState();
  else if (d.cam) S.cam = d.cam, applyCam(), store.set(KEY, S);
  else if (d.moment) { playMoment(d.moment); return; }
  else if (d.showopen) { showOpen(d.showopen); return; }                                           // "bed", the sofa bed's
  else if (d.blind) { S.blind = d.blind; applyState(); }
  else if (d.barflap) { S.barflap = d.barflap === "open"; applyState(); }                          // the drinks cabinet's front
  else if (d.gtray) { S.gtray = d.gtray === "out"; applyState(); }                                // N440: the grey sofa's tray
  else if (d.lid) { S.lid = d.lid === "off"; applyState(); }                                       // the storage ottoman's lid
  else if (d.lp) { S.lp = d.lp === "out"; applyState(); }
  else if (d.trolley) { S.trolley = d.trolley; if (d.trolley === "out") { S.beside = "trolley"; S.site = "C"; S.cab = "compact"; } applyState(); }
  else if (d.beside) { S.beside = d.beside; if (d.beside !== "clear") { S.site = "C"; S.cab = "compact"; } extrasRule("beside", d.beside, true); applyState(); }   // one thing per place
  else if (d.sdraw) { S.sdraw = d.sdraw === "out"; applyState(); }
  else if (d.scopen) { S.scopen = d.scopen === "open"; applyState(); }                             // the stair curtain                                // the drawers in the bottom steps
  else if (d.foot) { S.foot = d.foot === "on"; if (S.foot) { S.site = "C"; S.dining = "folded"; } applyState(); }
  else if (d.pad) S.pad = d.pad === "on", applyPad(), store.set(KEY, S);
  else if (d.labels) { setLabels(d.labels === "on"); return; }   // N361: Settings' Labels Show · Hide (they did nothing)
  else if (d.quality) S.quality = d.quality, S.picked = true, applyLight(), store.set(KEY, S);
  else if (b.id === "r3d-full") { const st = document.documentElement; (document.fullscreenElement ? document.exitFullscreen() : st.requestFullscreen?.())?.catch?.(() => {}); return; }
  else if (d.paintcustom) (lookWall === "all" ? (S.custom = d.paintcustom, S.paint = "custom") : setWall(lookWall, d.paintcustom)), repaint(), updateCaption(), store.set(KEY, S), dirty();   // Deep green, a ready-made custom colour
  else if (b.id === "r3d-reset") { setView(S.view); return; }
  else return;
  syncButtons();
});
qs("#r3d-custom").addEventListener("input", e => { if (lookWall === "all") { S.custom = e.target.value; S.paint = "custom"; } else setWall(lookWall, e.target.value); repaint(); syncButtons(); updateCaption(); store.set(KEY, S); dirty(); });
// the sliders, the colour bulbs, and the ceiling and skirting paints
root.addEventListener("input", e => {
  const t = e.target, d = t.dataset;
  if (d.lv) { const v = +t.value; if (d.lv === "master") S.master = v; else if (d.lv === "warm") S.warm = v; else S.lv[d.lv] = v; syncButtons(); applyLight(); updateCaption(); store.set(KEY, S); }
  else if (d.col) { S.col[d.col] = t.value; applyLight(); }
  else if (t.id === "r3d-ceil") { S.ceil = t.value; press("ceil", ""); repaint(); dirty(); }
  else if (t.id === "r3d-hceil") { S.hceil = t.value; press("hceil", ""); hceilApply(); dirty(); }
  else if (t.id === "r3d-skirt") { S.skirt = t.value; press("skirt", ""); repaint(); dirty(); }
  else if (t.id === "r3d-eye") { lift(+t.value); const o = qs("#r3d-eyeout"); if (o) o.textContent = `${t.value} cm`; return; }
  else return;
  store.set(KEY, S);
});

/* V2.43, N19: the welcome, once a device after the first picture: three icons of two words over the turning house; the name top
   left brings it back; a touch on the house, Esc or going in puts it away */
const WEL = qs("#r3d-welcome"), BRAND = document.querySelector(".brand");
const WEL_T = { in: ["Double-click in", "Double-tap in"], look: ["Drag round", "Drag round"], change: ["Click anything", "Tap anything"] };
function welcome(on) {
  if (!WEL || WEL.hidden === !on) return;
  WEL.hidden = !on; root.classList.toggle("welcoming", on); BRAND?.setAttribute("aria-expanded", String(on));
  controls.autoRotate = on && S.view === "house" && !REDUCE && !COARSE; controls.autoRotateSpeed = 0.45; SPIN.t0 = performance.now(); dirty();   // SPIN, the turn's minute (17_render_loop)   // a phone keeps still (its photos loading)
  if (on) { WEL.querySelectorAll("[data-wk]").forEach(el => { el.textContent = WEL_T[el.dataset.wk][COARSE ? 1 : 0]; }); WEL.querySelector(".primary")?.focus({ preventScroll: true }); }
}
WEL?.addEventListener("click", e => { const b = e.target.closest("[data-wgo]"); if (!b) return; welcome(false); if (b.dataset.wgo === "in") goRoom("hall"); });
BRAND?.addEventListener("click", () => welcome(!!WEL && WEL.hidden));
BRAND?.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); welcome(!!WEL && WEL.hidden); } });
canvas.addEventListener("pointerdown", () => welcome(false));
qs("#r3d-help")?.addEventListener("click", () => { window.DemmaTools?.close(); welcome(true); });   // N285: Settings → Help
/* N42: Esc shuts the top card or panel, one a press, the focus back to what opened it; the sheets and lightbox keep their own */
const escBack = (el, to) => { if (to && (!document.activeElement || document.activeElement === document.body || el?.contains(document.activeElement))) to.focus({ preventScroll: true }); };
const ESC = [
  [() => WEL && !WEL.hidden, () => { welcome(false); escBack(WEL, BRAND); }],
  [() => popId, () => { const was = popId; closePop(); stickEls[was]?.focus(); }],
  [() => GS.actId, () => { closeAct(); escBack(act, canvas); }],
  [() => MEAS.on, endMeasure],
  [() => S.edit && !qs("#r3d-addlist").hidden, () => { qs("#r3d-addlist").hidden = true; escBack(qs("#r3d-addlist"), qs("#r3d-add")); }],
  [() => S.edit && selId, () => select(null)],
  [() => window.DemmaTools?.isOpen(), () => { const b = qs("[data-drawer][aria-selected=true]") || (qs("#r3d-gear[aria-expanded=true]")) || qs("[data-tools-toggle]"); DemmaTools.close(); escBack(qs("#r3d-panel"), b); }],
  [() => tourSt, tourEnd], [() => SH, () => showStop(true)],
  [() => S.edit, () => { setEdit(false); escBack(qs("#r3d-editbar"), qs("#r3d-editbtn")); }],
  [() => document.body.classList.contains("bare"), () => setBare(false)]];
addEventListener("keydown", e => {
  if (e.key !== "Escape" || document.body.matches(".sheet-open, .ov-open") || document.querySelector(".ov:not([hidden]), #lightbox:not([hidden])")) return;
  const top = ESC.find(([open]) => open()); if (!top) return;
  e.preventDefault(); e.stopImmediatePropagation(); top[1]();
}, true);
/* N298, the client: "land at the first person view coming through the front door": the page opens on the doorstep, the front door
   swings open, you walk into the hall at your eyes and it shuts behind you. ?house (and a #look- link, ?room) opens as before; automated
   browsers (the checks) stay on the house unless ?door. Help still brings the welcome */
function arrive() {
  const RM = R.HOUSE3 && R.HOUSE3.rooms, P = RM && RM.porch, H = RM && RM.hall, k = "door.hall_porch";
  if (!P || !H || S.view !== "house") return false;
  const x = (P[0] + P[1]) / 2, fy = H[4], y = fy + STAND_EYE, z0 = P[2] + 40, z1 = H[3] - 40;   // the porch's middle; a step inside the hall
  readyThen("hall", () => {
    if (S.view !== "house") return;   // they went somewhere meanwhile
    if (HPARTS[k]) swingDoor(k, true);
    flyTo([x, y, z0], [x, y - 10, z0 - 100], STAND_FOV, false, true);
    GS.standSpot = [x, z1, 0, -1, REDUCE ? 0 : 1800]; setView("hall"); setRmode("stand");
    setTimeout(() => { if (HPARTS[k] && doorOpen(HPARTS[k])) swingDoor(k, false); }, REDUCE ? 50 : 2300);
  });
  return true;
}
const welOnce = () => setTimeout(() => { try {
  if (S.view !== "house" || (navigator.webdriver && !/[?&](welcome|door)\b/.test(location.search))) return;
  if (!/[?&]house\b/.test(location.search) && arrive()) return;
  if (store.raw("demma-welcome")) return;   // ?house: the welcome, once a device, as before
  store.put("demma-welcome", "1"); welcome(true); } catch (e) { caught(e, "welcome"); } }, 300);
if (document.getElementById("landing")) addEventListener("demma-landed", welOnce, { once: true }); else welOnce();
