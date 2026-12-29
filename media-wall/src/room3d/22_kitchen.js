/* N224 (REAL_PLAN section 29): the kitchen's units hers: their fronts' colour (S.fin.kitchen[92]), the handles' finish ([93]) and the
   worktop ([94]), from a tap on a unit, a handle or the worktop. The units and their handles are their own materials (house/model.py
   `kunit`, `khandle`: the bathroom's vanity and the fridge keep `gloss`), so a colour or finish is the material's own colour, metal and
   shine (no new shader); an oak front and the worktops swap the material's own maps, as the tiles do. Costed by the fronts counted and
   the worktop's run (fit.SOURCES n224units) */
/* N398: the fronts' colours are vinyl wrap on her gloss doors (the cabinets stay): matt film, a door a time; handles in four shapes */
const KIT_FRONTS = [["white", "White gloss", "#ebeae6"], ["cream", "Cream", "#e6dcc4"], ["mint", "Pale mint", "#cfe0d3"], ["sage", "Reed green", "#7f8d72"], ["navy", "Midnight navy", "#2e3a4e"],
  ["slate", "Slate grey", "#5c6166"], ["matblack", "Matt black", "#2b2b2d"], ["oakwood", "Oak effect", "#b8844f"]];   // key, name, colour
const KIT_WRAP = [6, 45], KIT_WRAP_R = 0.5;   // £ a door: the film yourself (a 67.5 cm × 2 m roll does two) to a fitter's; the film's matt shine (fit.SOURCES n398wrap)
const KIT_SHAPES = [["bar", "Bar", null], ["knob", "Knob", [3, 8]], ["cup", "Cup", [4, 10]], ["none", "None", [8, 14]]];   // £ each, new (none: a push-to-open latch a door)
const KIT_HANDLES = [["black", "Matt black", "#151517", 0.0, 0.4], ["brass", "Brushed brass", "#b08d57", 0.85, 0.35], ["nickel", "Brushed nickel", "#a9a9a4", 0.85, 0.3], ["steel", "Stainless", "#c8cacc", 0.9, 0.22]];
const KIT_TOPS = [["black", "Black granite-effect", 95], ["oakwood", "Solid oak", 190], ["quartz", "White quartz-effect", 160], ["cement", "Cement-effect", 190]];   // £ a 3 m length
const KIT_HANDLE_P = [4, 10], KIT0 = new WeakMap(), KIT_TEX = {};
/* N395: the kitchen's designs, options to pick (key, name, one line: what, size, rough cost, source fit.SOURCES n395cook; £ lo, hi) */
const KIT_COOK = [["now", "As now", "Your electric cooker, 50 wide", [0, 0]],
  ["elec50", "50 cm electric", "Freestanding, twin cavity, ceramic top, black, 50 × 60 × 90; on the cooker's own circuit, no gas (Beko KDVC563AK, Currys)", [330, 430]],
  ["gas50", "50 cm gas", "Twin cavity, 50 × 60 × 90 (Hotpoint HDG5GCB). Gas (new, yellow): from the boiler's supply, over the back door, "
    + "low behind the units, to a tap behind it; a Gas Safe engineer sizes and fits it", [700, 1150]],
  ["raised", "Your oven raised", "Your single oven at eye height in a 60 tall housing where the fridge is; pan drawers in the cooker's gap, the hob as picked", [500, 900]]];
/* the hob with her raised oven (slot 108): no gas there now, so induction (a 13 A plug-in) is the plan's */
const KIT_HOB = [["ind", "Induction in the gap", "60 induction over the pan drawers, plugs in, no gas (Beko HIIP64430QT, Currys)", [200, 320]],
  ["gas", "Gas in the gap", "58 gas hob over pan drawers (Beko HIAW64225SX). Gas (new, yellow): from the boiler's supply, over the back door, "
    + "low behind the units, to a valve under it; Gas Safe fitted", [550, 950]],
  ["u70", "Induction by the gap", "Over the 70 unit beside it (a shallow top drawer), a telescopic hood in the cupboard over (Bosch DFM063W57B); pan drawers in the gap", [420, 640]]];
const KIT_FRIDGE = [["now", "Where it is", "In its gap by the cupboard", [0, 0]],
  ["larder", "In the larder", "At the larder's back, facing the door, a new socket; a 50 unit and worktop in its gap", [230, 420]],
  ["housing", "Built in, in the larder",
    "The same, in a gloss housing: side panels, a cupboard over it (E, made to fit); a 50 unit and worktop in its gap", [560, 950]]];   // N661
const KIT_LISTS = { 92: KIT_FRONTS, 93: KIT_HANDLES, 94: KIT_TOPS, 106: KIT_SHAPES, 100: KIT_COOK, 101: KIT_FRIDGE, 108: KIT_HOB };
const kitOk = (room, k, v) => room === "bathroom" ? bathOk(room, k, v) : room === "kitchen" && !!KIT_LISTS[k] && KIT_LISTS[k].some(([q]) => q === v);
const kitGet = k => finGet("kitchen", k) || slotPlan(k);   // the plan's: 23_finish.js SLOTS
const kitNow = () => ({ f: kitGet(92), h: kitGet(93), t: kitGet(94), s: kitGet(106) });
function kitAt(hit) { const m = hit && hit.object && hit.object.material, hk = m && !Array.isArray(m) && (m.userData || {}).hk; return hk === "kunit" || hk === "khandle" || hk === "worktop" ? { room: "kitchen", slot: 92 } : null; }
function kitCount() {   // [fronts, handles, the worktop's run in m] from the house file's kitchen boxes
  const H = R.HOUSE3 || {}, r = (H.rooms || {}).kitchen, F = r && (H.floors || {})[HCFK[String(r[4])]], off = F ? Object.assign(kitHidden(F), koptOff()) : {}, B = {},
    dims = b => [b[3] - b[0], b[4] - b[1], b[5] - b[2]].sort((p, q) => p - q);
  if (F) for (const m of ["kunit", "khandle", "worktop"]) { B[m] = (F.boxes[m] || []).filter((b, i) => !off[(F.tags || [])[((F.bt || {})[m] || [])[i]]]);   // N395: not the designs not shown
    for (const [pk, P] of Object.entries(F.parts || {}))   // N656: the cupboard doors are parts now, counted as before
      if (pk.startsWith("door.cab_") && !pk.startsWith("door.cab_w")) B[m].push(...(P.boxes[m] || []));
  }
  return [(B.kunit || []).filter(b => { const d = dims(b); return d[0] <= 2.2 && d[1] > 20; }).length, (B.khandle || []).length, (B.worktop || []).reduce((t, b) => t + dims(b)[2] / 100, 0)];
}
function kitUps(add) {   // Changes: new fronts a door each, the handles, the worktop by its 3 m lengths
  const q = kitNow(), [nf, nh, run] = kitCount(), f = KIT_FRONTS.find(([k]) => k === q.f), t = KIT_TOPS.find(([k]) => k === q.t), lens = Math.ceil(run / 3);
  if (q.f !== "white") add(`92=${q.f}`, `Unit fronts: ${f[1].toLowerCase()} vinyl wrap, ${nf} doors`, KIT_WRAP.map(p => p * nf));
  const sh = KIT_SHAPES.find(([k]) => k === q.s) || KIT_SHAPES[0];
  if (q.s === "none") add("106=none", `Handles: none, ${nh} push-to-open latches`, sh[2].map(p => p * nh));
  else if (q.s !== "bar") add(`106=${q.s}${q.h}`, `Handles: ${upNm(KIT_HANDLES, q.h).toLowerCase()} ${q.s}s, ${nh}`, sh[2].map(p => p * nh));
  else if (q.h !== "black") add(`93=${q.h}`, `Handles: ${upNm(KIT_HANDLES, q.h).toLowerCase()}, ${nh}`, KIT_HANDLE_P.map(p => p * nh));
  if (q.t !== "black") add(`94=${q.t}`, `Worktop: ${t[1].toLowerCase()}, ${run.toFixed(1)} m`, [lens * t[2], lens * t[2] * 1.5]);   // up to half again for joints, cut-outs and a fitter's day
}
function kitTex(k, hk) {   // the maps for an oak front or a worktop: the house's own photos (cloned, scaled to this material's metres) or a quartz drawn here
  const key = k + "." + hk; if (KIT_TEX[key]) return KIT_TEX[key];
  const own = houseTex(hk) || {}, size = (own.size || [1, 1])[0];
  if (k === "quartz") { const px = SMALL ? 256 : 512; let s = 77; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
    const map = canvasTex(px, px, (g, w, h) => { g.fillStyle = "#eeece6"; g.fillRect(0, 0, w, h); for (let i = 0; i < w * h / 40; i++) { const c = 170 + rn() * 70 | 0; g.fillStyle = `rgba(${c},${c},${c - 6},${0.25 + rn() * 0.5})`; g.fillRect(rn() * w, rn() * h, 1 + rn() * 1.6, 1 + rn() * 1.6); } });
    map.repeat.set(size / 0.5, size / 0.5); return (KIT_TEX[key] = { map, rough: 0.25 }); }
  const T = houseTex(k === "cement" ? "concrete" : "oak"); if (!T || !T.map) return null; const rep = size / T.size[0];
  const cl = t => { if (!t) return null; const c = texClone(t); c.repeat.set(rep, rep); c.needsUpdate = true; return c; };
  return (KIT_TEX[key] = { map: cl(T.map), normalMap: cl(T.normal), roughnessMap: cl(T.rough), rough: k === "cement" ? 0.6 : 0.45 });
}
function kitSwap(m, T) {   // a material's maps swapped (only those it has: no new program), or its own back
  if (!m) return; if (!KIT0.has(m)) KIT0.set(m, { map: m.map, normalMap: m.normalMap, roughnessMap: m.roughnessMap, roughness: m.roughness, color: m.color.clone(), metalness: m.metalness });
  const o = KIT0.get(m); for (const f of ["map", "normalMap", "roughnessMap"]) if (o[f]) m[f] = T && T[f] ? T[f] : o[f];
  m.roughness = T && T.rough != null ? (o.roughnessMap && T.roughnessMap ? 1 : T.rough) : o.roughness;
}
function kitApply() {   // the units' colour (an oak front its photo), the handles' finish, the worktop
  if (!HMATS || !FIN.mat3) return; kitOptSync(); const q = finHeld ? { f: "white", h: "black", t: "black", s: "bar" } : kitNow(), U = HMATS.kunit || FIN.mat3("kunit"),
    Hd = HMATS.khandle || FIN.mat3("khandle"), W = HMATS.worktop || FIN.mat3("worktop");
  if (U) { kitSwap(U, q.f === "oakwood" ? kitTex("oakwood", "kunit") : null); const o = KIT0.get(U);
    if (q.f === "white" || q.f === "oakwood") U.color.copy(q.f === "oakwood" ? new THREE.Color("#ffffff") : o.color); else capWhite(U.color.set((KIT_FRONTS.find(([k]) => k === q.f) || [])[2]));
    if (q.f !== "white" && q.f !== "oakwood") U.roughness = KIT_WRAP_R; }
  if (Hd) { kitSwap(Hd, null); const o = KIT0.get(Hd), h = KIT_HANDLES.find(([k]) => k === q.h); if (q.h === "black") { Hd.color.copy(o.color); Hd.metalness = o.metalness; Hd.roughness = o.roughness; } else { Hd.color.set(h[2]); Hd.metalness = h[3]; Hd.roughness = h[4]; } }
  if (W) kitSwap(W, q.t === "black" ? null : kitTex(q.t, "worktop"));
  kitShape(Hd, q.s); dirty();
}
/* N398: a knob, a cup or none in the bars' places. The bars stay in the house as built (their material hidden); the new shapes are one
   mesh in houseG, shown with the kitchen's floor, its material the bars' finish (kept in step), the house's section planes its own */
const KIT_SG = {};
function kitShapeGeo(s) {   // one geometry for every handle: each bar's box gives its door face, its centre and which way it looks
  const H = R.HOUSE3 || {}, r = (H.rooms || {}).kitchen, fk = r && HCFK[String(r[4])], F = fk && (H.floors || {})[fk], B = ((F && F.boxes) || {}).khandle || [];
  if (!B.length) return null; const cx = (r[0] + r[1]) / 2, cz = (r[2] + r[3]) / 2, geos = [], up = new THREE.Vector3(0, 1, 0), m4 = new THREE.Matrix4();
  const seg = LOWD ? 12 : 20, part = () => {
    if (s === "knob") { const g = new THREE.LatheGeometry([[0, 0], [0.9, 0], [0.6, 0.5], [0.55, 1.5], [1.4, 2], [1.6, 2.6], [1.2, 3.1], [0, 3.2]].map(([a, b]) => new THREE.Vector2(a * M, b * M)),
      seg); g.rotateX(Math.PI / 2); return [g]; }
    const w = 9.6 * M, c = new THREE.CylinderGeometry(1.7 * M, 1.7 * M, w, seg, 1, false, 0, Math.PI); c.rotateZ(Math.PI / 2);
    const p = new THREE.BoxGeometry(w + 0.8 * M, 3.6 * M, 0.3 * M); p.translate(0, -0.3 * M, 0.15 * M); return [c.toNonIndexed(), p.toNonIndexed()]; };
  for (const [x0, y0, z0, x1, y1, z1] of B) {
    const alongX = x1 - x0 > z1 - z0, bx = (x0 + x1) / 2, bz = (z0 + z1) / 2, sg = alongX ? Math.sign(cx - bx) || 1 : Math.sign(cz - bz) || 1;
    const fx = alongX ? bx - sg * (x1 - x0) / 2 : bx, fz = alongX ? bz : bz - sg * (z1 - z0) / 2, n = alongX ? new THREE.Vector3(-sg, 0, 0) : new THREE.Vector3(0, 0, sg);
    m4.makeBasis(new THREE.Vector3().crossVectors(up, n), up, n).setPosition(v3(fx, (y0 + y1) / 2, fz));
    for (const g of part()) { g.deleteAttribute("uv"); geos.push(g.index ? g.toNonIndexed() : g); geos[geos.length - 1].applyMatrix4(m4); } }
  const g = mergeGeometries(geos); geos.forEach(q => q.dispose()); return [g, fk];
}
function kitShape(Hd, s) {
  if (!Hd || !houseG) return; Hd.visible = s === "bar";
  for (const [k, me] of Object.entries(KIT_SG)) me.userData.on = k === s;
  if (s === "bar" || s === "none" || KIT_SG[s]) return;
  const gf = kitShapeGeo(s); if (!gf) return; const K = Hd.clone(); K.visible = true; K.userData = { hk: "khandle_" + s };
  const me = new THREE.Mesh(gf[0], K); me.castShadow = true; me.receiveShadow = true; me.raycast = () => {}; me.userData.on = true;
    // a tap goes through to the door behind (its card has the handles)
  Object.defineProperty(me, "visible", { get: () => me.userData.on && !!HFLOOR[gf[1]] && HFLOOR[gf[1]].visible && houseG.visible, set: () => {} });
  me.onBeforeRender = () => { const P = Hd.clippingPlanes; if (K.clippingPlanes !== P || K.clipIntersection !== Hd.clipIntersection) { K.clippingPlanes = P;
    K.clipIntersection = Hd.clipIntersection; K.clipShadows = true; K.needsUpdate = true; }
    K.color.copy(Hd.color); K.metalness = Hd.metalness; K.roughness = Hd.roughness; };
  KIT_SG[s] = me; houseG.add(me);
}
function kitSet(slot, v) {   // her choice (the plan's: none kept)
  finWrite("kitchen", { [slot]: v }); const q = kitNow();
  const said = slot === 106 ? (v === "none" ? "no handles, push to open" : upNm(KIT_SHAPES, q.s).toLowerCase() + " handles")
    : slot === 92 ? upNm(KIT_FRONTS, q.f).toLowerCase() + (q.f === "white" ? " fronts" : " wrap")
    : slot === 93 ? upNm(KIT_HANDLES, q.h).toLowerCase() + " handles" : upNm(KIT_TOPS, q.t).toLowerCase() + " worktop";
  toast(`Kitchen: ${said}`);
}
function kitCard() {   // [title, now, buttons, -, the tray]: the fronts, the handles, the worktop; the splashback a tap away
  const q = kitNow(), plan = q.f === "white" && q.h === "black" && q.t === "black" && q.s === "bar", L = roomUps("kitchen").filter(u => /^(9[234]|106)=/.test(u.k)), lo = L.reduce((a,
    u) => a + u.lo, 0), hi = L.reduce((a, u) => a + u.hi, 0);
  const hs = q.s === "none" ? "no handles" : upNm(KIT_HANDLES, q.h).toLowerCase() + (q.s === "bar" ? " handles" : " " + q.s + "s");
  const st = plan ? "The plan's: white gloss, black handles, black worktop"
    : [`${upNm(KIT_FRONTS, q.f)}${q.f === "white" ? "" : " wrap"}, ${hs}, ${upNm(KIT_TOPS, q.t).toLowerCase()} worktop`, hi ? upRange(lo, hi) : ""].filter(Boolean).join(" · ");
  const bs = finButtons(!plan && ["The plan's", { kitplan: "1" }], "the units as planned", [btn("Splashback", { actopen: "fin:kitchen:90" }), btn("Designs", { actopen: "fin:kitchen:100" })]);
  const topCol = { black: "#26282a", oakwood: "#b8844f", quartz: "#eeece6", cement: "#9c9a95" };
  return ["Kitchen: the units", st, bs, null, `<div class="r3d-fin">${finTray("Fronts: vinyl wrap", KIT_FRONTS.map(([k, t, c]) => finSwatch("kitf", k, t, c, q.f === k)).join(""))}`
    + finTray("Handle shape", KIT_SHAPES.map(([k, t]) => finSwatch("kits", k, t, k === "none" ? "#ebeae6" : (KIT_HANDLES.find(([h]) => h === q.h) || KIT_HANDLES[0])[2], q.s === k)).join(""))
    + finTray("Handles", KIT_HANDLES.map(([k, t, c]) => finSwatch("kith", k, t, c, q.h === k)).join(""))
    + finTray("Worktop", KIT_TOPS.map(([k, t]) => finSwatch("kitt", k, t, topCol[k], q.t === k)).join("")) + `</div>`];
}
cardOn("[data-kitf],[data-kith],[data-kitt],[data-kits],[data-kitplan]", id => id === "fin:kitchen:92", d => {   // N254: through the cards' router
  if (d.kitplan) { finWrite("kitchen", { 92: null, 93: null, 94: null, 106: null }); toast("Kitchen: the plan's units"); }
  else if (d.kitf) kitSet(92, d.kitf); else if (d.kith) kitSet(93, d.kith); else if (d.kits) kitSet(106, d.kits); else kitSet(94, d.kitt); });

/* N395 (REAL_PLAN section 43): the kitchen's designs. Each group a slot (100 cooking, 101 the fridge; 102-105 free for the bar, the boiler
   cover, the larder and the cupboard), its options drawn in the house file as their own pieces (house/model.py kopt.*), off till picked:
   editedFloor hides what isn't (kitHidden), a pick rebuilds the floors they're on. Raising her oven takes the fridge's gap, so the fridge
   goes to the larder with it. The bake reads the page as planned, so the options stay out of it. Function declarations only: the first
   build runs before this part's consts are set */
function kitPicks() {   // what's shown: the plan's while it's held
  let o = {}; try { o = finHeld ? {} : ((S.fin || {}).kitchen) || {}; } catch (e) { o = ((S.fin || {}).kitchen) || {}; }
  const cook = ["elec50", "gas50", "raised"].includes(o[100]) ? o[100] : "now", fridge = cook === "raised" || o[101] === "larder" || o[101] === "housing" ? "larder" : "now";
  return { cook, fridge, fk: cook === "raised" ? "larder" : o[101] === "housing" ? "housing" : fridge, hob: ["gas", "u70"].includes(o[108]) ? o[108] : "ind" };
}
function kitHidden(F) {   // {item id: removed} for what the picks don't show, on this floor
  const p = kitPicks(), cooks = p.cook === "gas50" || p.cook === "elec50" ? ["kopt.cook." + p.cook] : p.cook === "raised" ? ["kopt.cook.housing", "kopt.cook.pans", "kopt.cook.hob." + p.hob] : [];
  if (p.cook === "gas50") cooks.push("kopt.cook.gas.run", "kopt.cook.gas.cooker");   // N790: the gas pipe from the boiler with a gas pick
  if (p.cook === "raised" && p.hob === "gas") cooks.push("kopt.cook.gas.run", "kopt.cook.gas.hob");
  const show = new Set([...cooks,
    ...(p.fridge === "larder" ? ["kopt.fridge.larder", ...(p.fk === "housing" ? ["kopt.fridge.housing"] : []), ...(p.cook === "raised" ? [] : ["kopt.fridge.gap"])] : [])]);
  const off = [...(p.cook !== "now" ? ["kitchen.cooker"] : []), ...(p.cook === "raised" ? ["kitchen.over_fridge"] : []), ...(p.fridge === "larder" ? ["kitchen.fridge", "larder.back"] : [])];
  const out = {}, tags = (F && F.tags) || [];
  for (const id of tags) if ((/^kopt\.(cook|fridge)\./.test(id) && !show.has(id)) || off.includes(id)) out[id] = { from: [0, 0, 0, 0, 0, 0], to: [0, 0, 0, 0, 0, 0], removed: true };
  return out;
}
let KIT_OPT_AT = null;   // the picks the floors were last built with
function kitOptSync() {   // a pick (or Undo, a shared look) rebuilds the floors with designs on them, once
  const k = JSON.stringify(kitPicks()); if (KIT_OPT_AT === null) { KIT_OPT_AT = k; return; } if (k === KIT_OPT_AT || !houseG || !HBUILD || !R.HOUSE3) return; KIT_OPT_AT = k;
  for (const [fk, F] of Object.entries(R.HOUSE3.floors)) if ((F.tags || []).some(t => /^kopt\.(cook|fridge)\./.test(t))) HBUILD(fk, editedFloor(fk, F));
  solidDirty(); reshadow();
}
function kitOptUps(add) {   // Changes: the cooking, the fridge's move
  const p = kitPicks(), c = KIT_COOK.find(([k]) => k === p.cook);
  if (p.cook !== "now") add(`100=${p.cook}`, `Cooking: ${c[1].toLowerCase()}`, c[3]);
  if (p.cook === "raised") { const h = KIT_HOB.find(([k]) => k === p.hob); add(`108=${p.hob}`, `Hob: ${h[1].toLowerCase()}`, h[3]); }
  if (p.fridge === "larder") {
    const f = KIT_FRIDGE.find(([k]) => k === p.fk);
    add(`101=${p.fk}`, p.fk === "housing" ? "Fridge: built in, in the larder" : "Fridge: into the larder", p.cook === "raised" ? [100, 180] : f[3]);
  }   // with the oven in its gap: only the socket
}
function kitRow(lab, at, list, on, locked) { return `<span class="r3d-finlab">${lab}</span><div class="r3d-finsc" role="group" aria-label="${lab}">`
    + list.map(([k, t]) => `<button type="button" data-${at}="${k}" aria-pressed="${on === k}"${locked && k !== on ? " disabled" : ""}>${t}</button>`).join("") + `</div>`
    + `<span class="r3d-finlab">${(list.find(([k]) => k === on) || list[0])[2]}</span>`; }
function kitOptCard() {   // [title, now, buttons, -, the tray]: a row of choices a group, the picked one's line under it
  const p = kitPicks(), L = roomUps("kitchen").filter(u => /^10[0-58]=/.test(u.k)), lo = L.reduce((a, u) => a + u.lo, 0), hi = L.reduce((a, u) => a + u.hi, 0),
    plan = p.cook === "now" && p.fridge === "now" && koptPlan();
  const row = kitRow;
  const st = plan ? "The plan's: the kitchen as it is"
    : [`${upNm(KIT_COOK, p.cook)}, fridge ${{ housing: "built in, in the larder", larder: "in the larder" }[p.fk] || "where it is"}`
      + `${koptPlan() ? "" : ", " + koptSay()}`, hi ? upRange(lo, hi) : ""].filter(Boolean).join(" · ");
  return ["Kitchen: designs", st, finButtons(!plan && ["The plan's", { kitoplan: "1" }], "the kitchen as planned", [btn("The units", { actopen: "fin:kitchen:92" })]), null,
    `<div class="r3d-fin">${row("Cooking", "kitc", KIT_COOK, p.cook)}${p.cook === "raised" ? row("The hob", "kith2", KIT_HOB, p.hob) : ""}`
    + `${row("The fridge", "kitr", KIT_FRIDGE, p.fk, p.cook === "raised")}${koptTrays()}`
    + `<span class="r3d-finlab">Idea: the pedal bin in a 30 L pull-out in a base unit, out of the cats' way (E)</span></div>`];   // N722: a line only
}
const kitDesignOf = id => /^(kitchen[.](cooker|fridge|over_fridge)|larder[.]shelves|cupboard[.]shelves|kopt[.](cook|fridge|larder|hood|cat)[.].+)$/.test(id);   // a tap on these: Designs on its card
cardOn("[data-kitc],[data-kitr],[data-kith2],[data-kitoplan]", id => id === "fin:kitchen:100" || id === "fin:lower_store:199", d => {
  if (d.kitoplan) { finWrite("kitchen", { 100: null, 101: null, 102: null, 103: null, 104: null, 105: null, 108: null }); toast("Kitchen: as it is"); return; }
  if (d.kitc) { finWrite("kitchen", { 100: d.kitc }); toast(`Kitchen: ${upNm(KIT_COOK, d.kitc).toLowerCase()}${d.kitc === "raised" ? ", the fridge in the larder" : ""}`); }
  else if (d.kith2) { finWrite("kitchen", { 108: d.kith2 }); toast(`Kitchen: ${upNm(KIT_HOB, d.kith2).toLowerCase()}`); }
  else { finWrite("kitchen", { 101: d.kitr }); toast(`Kitchen: the fridge ${d.kitr === "housing" ? "built in, in the larder" : d.kitr === "larder" ? "in the larder" : "where it is"}`); } });
