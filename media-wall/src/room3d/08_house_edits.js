const HEDITS = {};     // the client's edits, {item id: {from: box, to: box, op?: the opening's old and new edges}}
const mapAx = (v, f0, f1, t0, t1) => (f1 - f0 < 0.01 ? v + (t0 - f0) : t0 + (v - f0) * (t1 - t0) / (f1 - f0));
/* a quarter turn (E.turn, 1-3) about the new box's centre; a profile's extrusion changes axis (turnPrism) */
const turnBox = (b, cx, cz) => [cx - (b[5] - cz), b[1], cz + (b[0] - cx), cx - (b[2] - cz), b[4], cz + (b[3] - cx)].map(v => Math.round(v * 10) / 10);
function editXf(E) {
  const f = editScale(E), q = (E.turn || 0) % 4; if (!q || E.removed) return f;
  const cx = (E.to[0] + E.to[3]) / 2, cz = (E.to[2] + E.to[5]) / 2;
  const g = b => { let o = f(b); for (let i = 0; i < q; i++) o = turnBox(o, cx, cz); return o; };
  return Object.assign(g, { scale: f, turn: q, cx, cz });
}
function editScale(E) {   // one edited piece's boxes: a door or window keeps its frames' widths (piecewise along its wall), the rest scale
  const op = E.op;
  if (E.removed) return () => null;                                         // taken out (Remove): its boxes aren't drawn
  return b => {
    const out = b.slice();
    for (let k = 0; k < 3; k++) {
      let f0 = E.from[k], f1 = E.from[k + 3], t0 = E.to[k], t1 = E.to[k + 3];
      if (op && ((k === 0 && op.axis === "x") || (k === 2 && op.axis === "z"))) { f0 = op.a; f1 = op.b; t0 = op.a2; t1 = op.b2; }
      else if (op && k === 1) { f0 = op.y0; f1 = op.y1; t0 = op.y02; t1 = op.y12; }
      const m = v => (op && v <= f0 + 0.01) ? v + (t0 - f0) : (op && v >= f1 - 0.01) ? v + (t1 - f1) : mapAx(v, f0, f1, t0, t1);
      out[k] = m(b[k]); out[k + 3] = m(b[k + 3]);
    }
    return out.map(v => Math.round(v * 10) / 10);
  };
}
function followOps(b, ops) {   // a wall's pieces round an opening: their edges at the opening's old edges go to its new ones
  let out = null;
  for (const op of ops) {
    const k = op.axis === "x" ? 0 : 2, c = op.axis === "x" ? 2 : 0;
    if (b[c + 3] < op.line - 16 || b[c] > op.line + 16) continue;
    if (b[4] < op.y0 - 30 || b[1] > op.y1 + 400) continue;
    const o = out || (out = b.slice());
    if (Math.abs(o[k + 3] - op.a) < 0.25) o[k + 3] = op.a2;
    if (Math.abs(o[k] - op.a) < 0.25) o[k] = op.a2;
    if (Math.abs(o[k] - op.b) < 0.25) o[k] = op.b2;
    if (Math.abs(o[k + 3] - op.b) < 0.25) o[k + 3] = op.b2;
    if (o[k] > op.a - 0.25 && o[k + 3] < op.b + 0.25 || (o[k] >= op.a2 - 0.25 && o[k + 3] <= op.b2 + 0.25)) {   // over or under the opening
      if (Math.abs(o[1] - op.y1) < 0.25) o[1] = op.y12;
      if (Math.abs(o[4] - op.y0) < 0.25) o[4] = op.y02;
    }
  }
  return out || b;
}
function editedFloor(fk, F) {
  F = withCatalogue(fk, F);   // N7: the pieces swapped and added (08_house_catalogue.js)
  const HE = koptEdits(Object.assign({}, HEDITS, kitHidden(F))), tags = F.tags || [], ids = Object.keys(HE).filter(id => tags.includes(id));   // N395, N396: the designs not picked
  if (!ids.length) return F;
  const xf = {}; ids.forEach(id => { xf[tags.indexOf(id)] = editXf(HE[id]); });
  const ops = ids.map(id => HE[id].op).filter(Boolean);
  const mapList = (list, bt) => { const ob = [], ot = [];                    // the boxes and their tags, kept side by side
    list.forEach((b, i) => { const t = bt ? bt[i] : -1, nb = xf[t] ? xf[t](b) : ops.length ? followOps(b, ops) : b; if (nb) { ob.push(nb); ot.push(t); } });
    return [ob, ot]; };
  const boxes = {}, bt = {};
  for (const [m, list] of Object.entries(F.boxes)) [boxes[m], bt[m]] = mapList(list, (F.bt || {})[m]);
  const lathes = (F.lathes || []).filter(L => !(xf[L.t] && HE[tags[L.t]].removed)).map(L => { const f = xf[L.t]; if (!f) return L; const E = HE[tags[L.t]];
    const sx = (E.to[3] - E.to[0]) / Math.max(0.1, E.from[3] - E.from[0]), sz = (E.to[5] - E.to[2]) / Math.max(0.1, E.from[5] - E.from[2]);
    const c = f([L.c[0], L.c[1], L.c[2], L.c[0], L.c[1], L.c[2]]), s = [L.s[0] * sx, L.s[1] * sz];
    return Object.assign({}, L, { c: [c[0], c[1], c[2]], s: f.turn % 2 ? [s[1], s[0]] : s }, L.g && f.turn ? { q: ((L.q || 0) + f.turn) % 4 } : {}); });
  const prisms = (F.prisms || []).filter(P => !(xf[P.t] && HE[tags[P.t]].removed)).map(P => mapPrism(P, xf[P.t]));
  const mapPart = P => { const pb = {}, pt = {}; for (const [m, list] of Object.entries(P.boxes)) [pb[m], pt[m]] = mapList(list, (P.bt || {})[m]);
    const t = Object.values(P.bt || {}).flat().find(q => xf[q]), f = t != null ? xf[t] : null;   // a resized door swings from its hinge, its handle with it
    const pv = f ? f([P.pivot[0], P.pivot[1], P.pivot[2], P.pivot[0], P.pivot[1], P.pivot[2]]) : null;
    const moved = pv ? { pivot: pv.slice(0, 3), prisms: (P.prisms || []).map(Q => mapPrism(Q, f)) } : f ? { prisms: [] } : {};   // taken out (a design not picked): empty
    const kids = {}; for (const [q, Q] of Object.entries(P.parts || {})) kids[q] = mapPart(Q);   // N535: its own parts moved with it (the screen's bar)
    return Object.assign({}, P, { boxes: pb, bt: pt, parts: kids }, moved); };
  const parts = {}; for (const [k, P] of Object.entries(F.parts || {})) parts[k] = mapPart(P);
  const shade = (F.shade || []).map(q => { const f = xf[q[0]]; if (!f) return q; const b = f([q[1], q[5], q[2], q[3], q[5] + q[6], q[4]]);   // a piece's shade goes with it
    return b && [q[0], b[0], b[2], b[3], b[5], q[5], b[4] - b[1]]; }).filter(Boolean);
  return Object.assign({}, F, { boxes, bt, lathes, prisms, parts, shade });
}
function turnPrism(P, cx, cz) {   // a profile turned a quarter about (cx, cz)
  const rx = (x, z) => [cx - (z - cz), cz + (x - cx)];
  if (P.axis === "y") return Object.assign({}, P, { pts: P.pts.map(([u, w]) => rx(u, w)) });
  if (P.axis === "x") { const [za, zb] = [cz + (P.a - cx), cz + (P.b - cx)]; return Object.assign({}, P, { axis: "z", a: Math.min(za, zb), b: Math.max(za, zb), pts: P.pts.map(([u, w]) => [cx - (u - cz), w]) }); }
  const [xa, xb] = [cx - (P.a - cz), cx - (P.b - cz)];
  return Object.assign({}, P, { axis: "x", a: Math.min(xa, xb), b: Math.max(xa, xb), pts: P.pts.map(([u, w]) => [cz + (u - cx), w]) });
}
function mapPrism(P, f) {
  if (!f) return P;
  if (f.turn) { let Q = mapPrism(P, f.scale); for (let i = 0; i < f.turn; i++) Q = turnPrism(Q, f.cx, f.cz); return Q; }
  if (P.axis === "y") { const pts = P.pts.map(([u, w]) => { const q = f([u, 0, w, u, 0, w]); return [q[0], q[2]]; }), ab = f([0, P.a, 0, 0, P.b, 0]);
      return Object.assign({}, P, { pts, a: ab[1], b: ab[4] }); }
    const pts = P.pts.map(([u, w]) => { const q = P.axis === "x" ? f([0, w, u, 0, w, u]) : f([u, w, 0, u, w, 0]); return P.axis === "x" ? [q[2], q[1]] : [q[0], q[1]]; });
    const ab = P.axis === "x" ? f([P.a, 0, 0, P.b, 0, 0]) : f([0, 0, P.a, 0, 0, P.b]); return Object.assign({}, P, { pts, a: P.axis === "x" ? ab[0] : ab[2], b: P.axis === "x" ? ab[3] : ab[5] });
}
/* tap a piece in the house and change its size; the changes are Measure's "edits" rows ({item, field, value}), with
   tools/pull_edits.py's arithmetic */
const PICK = {}, PARTED = new Set();   // pieces with a part that swings or lifts (they don't turn)
const wbox = b => new THREE.Box3(new THREE.Vector3(-b[3] * M, b[1] * M, b[2] * M), new THREE.Vector3(-b[0] * M, b[4] * M, b[5] * M));
function pickable(fk, F) {
  const tags = F.tags || [], list = [];
  for (const [m, boxes] of Object.entries(F.boxes)) { if (m === "contact") continue; const bt = (F.bt || {})[m] || [];
    boxes.forEach((b, i) => { if (bt[i] >= 0) list.push({ id: tags[bt[i]], b: wbox(b) }); }); }
  for (const L of F.lathes || []) if (L.t >= 0) { const r = Math.max(...L.p.map(q => q[0])), h = Math.max(...L.p.map(q => q[1]));
    list.push({ id: tags[L.t], b: wbox([L.c[0] - r * L.s[0], L.c[1], L.c[2] - r * L.s[1], L.c[0] + r * L.s[0], L.c[1] + h, L.c[2] + r * L.s[1]]) }); }
  for (const P of F.prisms || []) if (P.t >= 0) {   // N348: a profile's piece (the tapestry, a light's arms) taps too
    const us = P.pts.map(q => q[0]), ws = P.pts.map(q => q[1]), u0 = Math.min(...us), u1 = Math.max(...us), w0 = Math.min(...ws), w1 = Math.max(...ws);
    list.push({ id: tags[P.t], b: wbox(P.axis === "x" ? [P.a, w0, u0, P.b, w1, u1] : P.axis === "y" ? [u0, P.a, w0, u1, P.b, w1] : [u0, w0, P.a, u1, w1, P.b]) }); }
  for (const P of Object.values(F.parts || {})) for (const [m, boxes] of Object.entries(P.boxes)) { const bt = (P.bt || {})[m] || [];
    boxes.forEach((b, i) => { if (bt[i] >= 0) { list.push({ id: tags[bt[i]], b: wbox(b) }); PARTED.add(tags[bt[i]]); } }); }
  PICK[fk] = list;
}
function housePiece(hits, cut) {   // the piece whose box the ray meets first, at or just behind the first surface it hits
  const d0 = hits.length ? hits[0].distance : Infinity; let best = null; const q = new THREE.Vector3();
  for (const [fk, list] of Object.entries(PICK)) { const g = HFLOOR[fk]; if (!g || !shown(g)) continue;
    for (const it of list) { if (!ray.ray.intersectBox(it.b, q) || cut(q, g)) continue; const d = ray.ray.origin.distanceTo(q);
      if (d <= d0 + 0.05 && (!best || d < best.d)) best = { id: it.id, d }; } }
  return best ? best.id : null;
}
const SEL = { g: null };   // the picked piece: a dashed outline round its box and its size on a tag (the design's Edit mode)
function clearSel() { if (!SEL.g) return; scene.remove(SEL.g); SEL.g.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) { o.material.map && o.material.map.dispose(); o.material.dispose(); } }); SEL.g = null; dirty(); }
function selPiece(o) {
  clearSel(); if (!o || !o.box) return;
  const b = o.box, g = new THREE.Group(), bx = wbox(b), size = bx.getSize(new THREE.Vector3()), c = bx.getCenter(new THREE.Vector3());
  const geo = new THREE.EdgesGeometry(new THREE.BoxGeometry(size.x + 0.02, size.y + 0.02, size.z + 0.02));
  const line = new THREE.LineSegments(geo, new THREE.LineDashedMaterial({ color: "#fff1bf", dashSize: 0.04, gapSize: 0.025, depthTest: false, transparent: true, toneMapped: false }));
  line.computeLineDistances(); line.position.copy(c); line.renderOrder = 997; g.add(line);
  if (o.label) {
    const cv = document.createElement("canvas"), x = cv.getContext("2d"); cv.width = 320; cv.height = 112;
    x.fillStyle = "#fff1bf"; x.beginPath(); x.roundRect ? x.roundRect(4, 4, 312, 104, 52) : x.rect(4, 4, 312, 104); x.fill();
    x.fillStyle = "#1d2a22"; x.font = "600 54px Figtree, system-ui, sans-serif"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(o.label, 160, 60);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx, depthTest: false, toneMapped: false })); sp.renderOrder = 999;
    const d = camera.position.distanceTo(c), s = Math.max(0.12, Math.min(0.9, d * 0.09)); sp.scale.set(s, s * 112 / 320, 1);
    sp.position.set(c.x, bx.min.y - s * 0.28, c.z); g.add(sp);
  }
  g.traverse(q => { q.raycast = () => {}; }); SEL.g = g; scene.add(g); dirty(); if (!o.keep) sizeLoop();
}
/* N508 (Emma, 18 Dec: "make resizing vs moving easier so i dont have to fiddle with the item box"): with a piece's Edit open, two round
   handles sit on it: ↔ at its end resizes its width, ↕ on its top its height, the way you drag. Dragging the piece itself moves it */
const SZW = qs("#r3d-sizew"), SZH = qs("#r3d-sizeht"); let szRaf = 0, szDrag = null;
const szId = () => { const m = /^hsize:(.+)$/.exec(String(GS.actId || "")), id = m && m[1], it = id && HIT(id);
  return it && !it.idea && DS() && !S.edit && !MEAS.on && !pieceNow(id).removed ? id : null; };
function szAxis(id) { const k = HIT(id).ax === "z" ? 2 : 0; return pieceNow(id).turn % 2 ? 2 - k : k; }   // the way its width runs, turned or not
function szPts(id, b) {   // where each handle sits, and a cm its way further, on screen
  const r = canvas.getBoundingClientRect(), bx = wbox(b), c = bx.getCenter(new THREE.Vector3()), a = szAxis(id);
  const scr = v => { const q = v.clone().project(camera); return q.z > 1 ? null : [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; };
  const we = c.clone(); if (a === 0) we.x = bx.min.x; else we.z = bx.max.z;   // the end that grows (house x is mirrored)
  const wd = we.clone(); if (a === 0) wd.x -= M; else wd.z += M;
  const te = c.clone(); te.y = bx.max.y; const td = te.clone(); td.y += M;
  return { w: scr(we), w1: scr(wd), h: scr(te), h1: scr(td), r };
}
function sizeLoop() { if (!szRaf && SZW && SZH) szRaf = requestAnimationFrame(sizePlace); }
function sizePlace() {
  szRaf = 0; const id = szDrag ? szDrag.id : szId();
  if (!id || hdrag) { SZW.hidden = SZH.hidden = true; if (id) szRaf = requestAnimationFrame(sizePlace); return; }   // back once it's put down
  const P = szPts(id, szDrag ? szDrag.b : pieceBox(id)), cl = (v, a, c) => Math.min(Math.max(v, a), c);
  const away = (p, q) => { if (!p || !q) return [0, 0]; const L = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [(q[0] - p[0]) / L * 30, (q[1] - p[1]) / L * 30]; };
  const put = (el, p, q) => { el.hidden = !p; if (!p) return; const [dx, dy] = away(p, q);
    el.style.left = cl(p[0] + dx, P.r.left + 24, P.r.right - 24) + "px"; el.style.top = cl(p[1] + dy, P.r.top + 24, P.r.bottom - 24) + "px"; };
  put(SZW, P.w, P.w1); if (HIT(id).k === "door") SZH.hidden = true; else put(SZH, P.h, P.h1);   // a door's height stays its frame's
  szRaf = requestAnimationFrame(sizePlace);
}
for (const [el, f] of [[SZW, "w"], [SZH, "h"]]) if (el) {
  el.addEventListener("pointerdown", e => {
    const id = szId(); if (!id || e.button > 0) return; e.preventDefault(); e.stopPropagation();
    const b = pieceBox(id), P = szPts(id, b), p0 = P[f], p1 = P[f + "1"]; if (!p0 || !p1) return;
    const L = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]); if (L < 0.05) return;   // seen end on: no way to drag
    const v0 = pieceNow(id)[f]; szDrag = { id, f, v0, v: v0, x: e.clientX, y: e.clientY, u: [(p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L], L, b, b0: b };
    el.setPointerCapture(e.pointerId); el.style.cursor = "grabbing";
  });
  el.addEventListener("pointermove", e => {
    const D = szDrag; if (!D || D.f !== f) return;
    const v = clampF(f, Math.round(D.v0 + ((e.clientX - D.x) * D.u[0] + (e.clientY - D.y) * D.u[1]) / D.L)); if (v === D.v) return;
    D.v = v; const b = D.b0.slice(); if (f === "h") b[4] += v - D.v0; else b[szAxis(D.id) + 3] += v - D.v0;
    D.b = b; const c = pieceNow(D.id); selPiece({ box: b, label: `${Math.round(f === "w" ? v : c.w)} × ${Math.round(f === "h" ? v : c.h)}`, keep: true });
  });
  const end = async () => { const D = szDrag; if (!D || D.f !== f) return; szDrag = null; el.style.cursor = "";
    if (D.v !== D.v0) await setPiece(D.id, f, D.v); else selOf(D.id);
    if (GS.actId === "hsize:" + D.id) renderAct(); sizeLoop(); };
  el.addEventListener("pointerup", end); el.addEventListener("pointercancel", end);
}
let pend = null;   // edits: rebuild only the floors whose pieces changed
function applyHEdits(map) {
  const before = new Set(Object.keys(HEDITS));
  for (const k of Object.keys(HEDITS)) if (!map[k]) delete HEDITS[k];
  Object.assign(HEDITS, map);
  const touched = new Set([...before, ...Object.keys(map)]);
  if (!houseG || !HBUILD) return;
  for (const [fk, F] of Object.entries(R.HOUSE3.floors)) if ((F.tags || []).some(id => touched.has(id)) || [...touched].some(id => ADDFK[id] === fk)) (pend = pend || new Set()).add(fk);
  if (pend) requestAnimationFrame(() => { const fs = pend; pend = null; if (!fs) return;
    for (const fk of fs) HBUILD(fk, editedFloor(fk, R.HOUSE3.floors[fk])); solidDirty(); reshadow(); dirty(); });
}
const HIT = id => (((R.HOUSE3 || {}).items) || {})[id];
const DS = () => window.DemmaStore || null;
const FIELDS = [["w", "Width"], ["h", "Height"], ["up", "Up from the floor"], ["along", "Along the wall"], ["out", "Out from the wall"]];   // a piece moves out from its wall too; doors and windows stay in their walls
function pieceNow(id) {
  const e = {}, ds = DS();
  if (ds) for (const v of Object.values(ds.rows("edits") || {})) if (v && v.item === id && (typeof v.value === "number" || v.field === "removed" || v.field === "swap")) e[v.field] = v.value;
  const swap = HCAT[e.swap] && swapKind(id) === HCAT[e.swap].k ? e.swap : null, it = pieceBase(id, swap);   // swapped for another of its kind (N217: at its own size)
  return { w: e.w ?? it.s[0], h: e.h ?? it.s[1], up: e.up ?? it.s[2], along: e.along ?? it.al, out: it.op ? 0 : e.out ?? 0, turn: canTurn(id) ? (e.turn ?? 0) % 4 : 0, removed: e.removed === true, swap };
}
const canTurn = id => { const it = HIT(id); return !!it && !it.op && !PARTED.has(id); };
function pieceDelta(id) { const c = pieceNow(id), it = pieceBase(id, c.swap); return [c.along - it.al, c.w - it.s[0], c.h - it.s[1], c.up - it.s[2], c.out, c.turn, c.removed, c.swap]; }
function pieceBox(id) {
  const it = pieceBase(id, pieceNow(id).swap), [dA, dW, dH, dU, dO] = pieceDelta(id), k = it.ax === "z" ? 2 : 0, o = 2 - k, b = it.b.slice();
  b[k] += dA; b[k + 3] += dA + dW; b[1] += dU; b[4] += dU + dH; b[o] += dO; b[o + 3] += dO;
  const q = pieceNow(id).turn; if (!(q % 2)) return b;
  const t = turnBox(b, (b[0] + b[3]) / 2, (b[2] + b[5]) / 2), [sx, sz] = turnFit(id, b, t);   // its outline turned too
  t[0] += sx; t[3] += sx; t[2] += sz; t[5] += sz; return t;
}
/* a piece turned into a wall slides back into its room by as little as it takes */
function turnFit(id, b, t) {
  const r = HIT(id) && R.HOUSE3 && H3R(HIT(id).r); if (!r) return [0, 0];
  const inside = b[0] >= r[0] - 1 && b[3] <= r[1] + 1 && b[2] >= r[2] - 1 && b[5] <= r[3] + 1; if (!inside) return [0, 0];
  const sh = (a0, a1, r0, r1) => a1 - a0 > r1 - r0 ? 0 : a0 < r0 ? r0 - a0 : a1 > r1 ? r1 - a1 : 0;
  return [sh(t[0], t[3], r[0], r[1]), sh(t[2], t[5], r[2], r[3])];
}
/* N217: a rider (a piece on, or hung from, its host: the house file's "on") goes where its host goes: the same way along the host's wall
   from its back-left corner, the same way out from its back, the same height over its top; kept inside it along its wall if it fits there.
   Hidden when its host is taken out, or when the host's top is no longer under 90% of it (or, hung, it no longer meets it). N230: a turned
   host turns its riders with it, round its own middle (the box returned carries the quarter turns, as an edit's). undefined: as planned
   (its host unchanged, or the rider changed itself) */
function riderBox(id) {
  const it = HIT(id), H = it && HIT(it.on); if (!H || pieceDelta(id).some(Boolean) || !pieceDelta(it.on).some(Boolean)) return undefined;
  const c = pieceNow(it.on); if (c.removed) return null;
  const q = c.turn % 4, pb = pieceBox(it.on), cx = (pb[0] + pb[3]) / 2, cz = (pb[2] + pb[5]) / 2, nb = q % 2 ? turnBox(pb, cx, cz) : pb;   // the host before its turn, where it stands
  const hb = H.b, rb = it.b, { a, o, flip } = hcFrame(H), b = rb.slice(), W = rb[a + 3] - rb[a], D = rb[o + 3] - rb[o];
  b[a] = nb[a] + rb[a] - hb[a]; if (W <= nb[a + 3] - nb[a]) b[a] = Math.max(nb[a], Math.min(nb[a + 3] - W, b[a])); b[a + 3] = b[a] + W;
  if (flip) { b[o + 3] = nb[o + 3] - (hb[o + 3] - rb[o + 3]); b[o] = b[o + 3] - D; } else { b[o] = nb[o] + rb[o] - hb[o]; b[o + 3] = b[o] + D; }
  b[1] = nb[4] + rb[1] - hb[4]; b[4] = b[1] + rb[4] - rb[1];
  const g = rb[1] >= hb[4] - 2 ? 0 : 2, ov = q => Math.max(0, Math.min(b[q + 3], nb[q + 3] + g) - Math.max(b[q], nb[q] - g));   // on its top: 90% of it over the top
  if (!(g ? ov(0) && ov(2) : ov(0) * ov(2) >= 0.9 * (b[3] - b[0]) * (b[5] - b[2]))) return null;
  if (!q) return b;
  let t = b; for (let i = 0; i < q; i++) t = turnBox(t, cx, cz);   // where it ends up turned with its host; drawn turned round its own middle there
  const dx = (t[0] + t[3] - b[0] - b[3]) / 2, dz = (t[2] + t[5] - b[2] - b[5]) / 2;
  return Object.assign([b[0] + dx, b[1], b[2] + dz, b[3] + dx, b[4], b[5] + dz].map(v => Math.round(v * 10) / 10), { turn: q });
}
function storeEdits() {   // Measure's rows, as the engine's edits (HEDITS)
  if (!DS() || !R.HOUSE3 || NOWV) return;
  syncAdds();
  const out = {};
  for (const [id, it] of Object.entries(R.HOUSE3.items || {})) {
    const rd = it.on && riderBox(id); if (rd !== undefined) { out[id] = { from: it.b, to: rd || it.b, removed: !rd, turn: (rd && rd.turn) || 0 }; continue; }   // N217, N230: turned with its host
    if (!it.add && !pieceDelta(id).some(Boolean)) continue; const [dA, dW, dH, dU] = pieceDelta(id);
    if (pieceNow(id).removed) { out[id] = { from: it.b, to: it.b, removed: true }; continue; }   // taken out (Measure's As planned puts it back)
    const q = pieceNow(id).turn, to = pieceBox(id), E = { from: pieceBase(id, pieceNow(id).swap).b, to: q % 2 ? turnBox(to, (to[0] + to[3]) / 2, (to[2] + to[5]) / 2) : to, turn: q, swap: pieceNow(id).swap, add: it.add }, o = it.op;   // to: before the turn (editXf turns it)
    if (o) E.op = { axis: o.axis, line: o.line, a: o.a, b: o.b, y0: o.y0, y1: o.y1, a2: o.a + dA, b2: o.b + dA + dW, y02: o.y0 + dU, y12: o.y1 + dU + dH };
    out[id] = E;
  }
  const was = JSON.stringify(HEDITS), now = JSON.stringify(out);
  if (was !== now) applyHEdits(out);
}
function paintEdits() {   // Measure's list of the sizes changed in the 3D: a piece's name flies to it, As planned puts it back
  const box = document.getElementById("ms-elist"), grp = document.getElementById("ms-edits"); if (!box || !grp || !DS()) return;
  const ids = [...new Set(Object.values(DS().rows("edits") || {}).map(v => v && v.item))].filter(id => HIT(id) && ((HIT(id).add && !HIT(id).look) || pieceDelta(id).some(Boolean)));
  grp.hidden = !ids.length;
  const W = { w: "wide", h: "high", up: "up", along: "along", out: "out", turn: "quarter turns" };
  box.innerHTML = ids.map(id => { const it = HIT(id), c = pieceNow(id), P = pieceBase(id, c.swap), was = { w: P.s[0], h: P.s[1], up: P.s[2], along: P.al, out: 0, turn: 0 };
    const ch = c.removed ? "taken out" : [it.add && !it.look ? "added" : "", c.swap ? "now " + HCAT[c.swap].n : ""].concat(Object.keys(W).filter(k => Math.abs(c[k] - was[k]) > 0.05).map(k => `${cmR(c[k])} ${W[k]}, was ${cmR(was[k])}`)).filter(Boolean).join(" · ");
    return `<div class="ms-row ms-erow"><button type="button" class="t ms-ego" data-epiece="${id}">${it.n}<small>${ch}</small></button><button type="button" class="btn" data-ereset="${id}">${it.add && !it.look ? "Take it out" : "The plan's"}</button></div>`; }).join("");
}
document.addEventListener("click", e => {
  const g = e.target.closest("[data-epiece]"), x = e.target.closest("[data-ereset]"); if (!g && !x) return;
  const id = (g || x).dataset[g ? "epiece" : "ereset"], ds = DS(); if (!HIT(id) || !ds) return;
  if (x) { Object.entries(ds.rows("edits")).filter(([, v]) => v && v.item === id).forEach(([rid]) => ds.del("edits", rid)); return; }
  const v = ROOM_VIEW[HIT(id).r]; if (window.DemmaTools) window.DemmaTools.close();
  if (v && v !== S.view) setView(v);
  let n = 0; const mark = () => (GS.tween && n++ < 60) ? setTimeout(mark, 150) : selOf(id); setTimeout(mark, 300);   // outlined once the fly ends
});
/* 27 Dec (the client: "make this version the base"): her own Measure rows (house/base_edits.json) go into a device's store, each once, where it
   has no row of its own; a device's own rows always win, and putting a piece back afterwards isn't undone (the flag) */
let seeded = false;
function seedBase() {
  const ds = DS(), rows = (R.HOUSE3 || {}).base_edits, auto = navigator.webdriver && !/[?&]seedbase\b/.test(location.search);
  if (seeded || !ds || !rows || auto) return; seeded = true;   // not in the automated checks, which start from the plan (?seedbase: the one covering her base)
  let gone = false; try { gone = localStorage.getItem("demma_base_dropped_v2") === "1"; localStorage.setItem("demma_base_dropped_v2", "1"); } catch (e) { gone = true; }
  if (!gone) { const have0 = ds.rows("edits") || {};   // N770: a row the base dropped goes, if she hasn't changed it since
    for (const [rid, v] of Object.entries(R.HOUSE3.base_dropped || {})) if (have0[rid] && have0[rid].value === v) ds.del("edits", rid); }
  /* 29 Dec (her V6.100 link the base): each base row once, so rows added to the base later reach a device seeded before */
  let had = []; try { had = JSON.parse(localStorage.getItem("demma_base_seeded_v2") || "[]"); } catch (e) { had = []; }
  const have = ds.rows("edits") || {}, fresh = Object.keys(rows).filter(rid => !had.includes(rid)); if (!fresh.length) return;
  try { localStorage.setItem("demma_base_seeded_v2", JSON.stringify([...had, ...fresh])); } catch (e) { return; }
  for (const rid of fresh) if (!have[rid]) ds.put("edits", rid, Object.assign({}, rows[rid]));
}
window.addEventListener("demma-rows", e => { if (e.detail !== "edits") return; seedBase(); storeEdits(); paintEdits();
  if (GS.actId && /^hsize:|^hitem:|^hswap:|^hadd:/.test(GS.actId)) { const id = GS.actId.split(":")[1]; selOf(id); const st = qs("#r3d-act-st"), ai = actItems(GS.actId); if (!ai) closeAct(); else if (st) st.textContent = ai[1]; } });
const cmR = v => Math.round(v * 10) / 10;
const clampF = (f, v) => Math.max(f === "along" || f === "up" || f === "out" ? -500 : 1, Math.min(1000, v));
function selOf(id) { const it = HIT(id); if (!it) { clearSel(); return; } const c = pieceNow(id); selPiece({ box: pieceBox(id), label: `${Math.round(c.w)} × ${Math.round(c.h)}` }); }
/* N150: with its Move card open, a press on a piece drags it over the floor (doors and windows along their wall only); within
   15 cm of a wall it goes against it; Measure's rows take it on release */
let hdrag = null;
function hdragOn(e, id) {
  const bx = wbox(pieceBox(id)), r = canvas.getBoundingClientRect(), pad = e.pointerType === "touch" ? 28 : 10; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (let i = 0; i < 8; i++) { const v = new THREE.Vector3(i & 1 ? bx.max.x : bx.min.x, i & 2 ? bx.max.y : bx.min.y, i & 4 ? bx.max.z : bx.min.z).project(camera); if (v.z > 1) return false;
    const x = r.left + (v.x + 1) / 2 * r.width, y = r.top + (1 - v.y) / 2 * r.height; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  return e.clientX > x0 - pad && e.clientX < x1 + pad && e.clientY > y0 - pad && e.clientY < y1 + pad;
}
function hfloorAt(e, y) { ray.setFromCamera(ndc(e), camera); const p = new THREE.Vector3(); return ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), -y), p) ? { x: -p.x / M, z: p.z / M } : null; }
function hdragStart(e, id, pid) {   // N403: lift a piece where the press landed
  const it = HIT(id); if (!it || !DS()) return false;
  const b0 = pieceBox(id), f = hfloorAt(e, b0[1] * M); if (!f) return false;
  const c = pieceNow(id); hdrag = { id, f, b0, along: c.along, out: c.out, k: it.ax === "z" ? 2 : 0, x: e.clientX, y: e.clientY, moved: false, dA: 0, dO: 0, pid };
  return true;
}
root.addEventListener("pointerdown", e => {   // N508: only with its card's Edit open does a press on the piece drag it
  if (S.edit || e.target !== canvas || e.button > 0 || !e.isPrimary || !GS.actId || !/^hsize:/.test(String(GS.actId))) return;
  const id = String(GS.actId).split(":")[1]; if (!HIT(id) || HIT(id).idea || !hdragOn(e, id) || !hdragStart(e, id, e.pointerId)) return;
  e.stopPropagation(); canvas.setPointerCapture(e.pointerId);
}, true);
/* N508 (Emma, 18 Dec: "dont move items unless i click and choose edit ... or resize"): N403's press-and-hold and N507's mouse drag
   are gone; a piece moves or resizes only from its card's Edit */
addEventListener("pointermove", e => {   // first in line: while a piece is lifted, the look, the orbit and the map don't move
  if (!hdrag || e.pointerId !== hdrag.pid) return;
  e.stopImmediatePropagation(); hdragMove(e);
}, true);
function hdragMove(e) {
  const D = hdrag; if (!D) return;
  if (!D.moved && Math.hypot(e.clientX - D.x, e.clientY - D.y) < 4) return;
  const f = hfloorAt(e, D.b0[1] * M); if (!f) return; D.moved = true;
  const it = HIT(D.id), ko = 2 - D.k, d = [0, 0, 0]; d[D.k] = (D.k === 2 ? f.z - D.f.z : f.x - D.f.x); if (!it.op) d[ko] = (ko === 2 ? f.z - D.f.z : f.x - D.f.x);
  const r = H3R(it.r), b = D.b0.slice(); b[0] += d[0]; b[3] += d[0]; b[2] += d[2]; b[5] += d[2];
  if (r && !it.op) { const snap = (lo, hi, r0, r1) => Math.abs(lo - r0) < 15 ? r0 - lo : Math.abs(r1 - hi) < 15 ? r1 - hi : 0;   // against its room's wall within 15 cm
    const sx = snap(b[0], b[3], r[0], r[1]), sz = snap(b[2], b[5], r[2], r[3]); d[0] += sx; d[2] += sz; }
  D.dA = Math.round(d[D.k]); D.dO = it.op ? 0 : Math.round(d[ko]);
  if (SEL.g) { const q = [0, 0, 0]; q[D.k] = D.dA; q[ko] = D.dO; SEL.g.position.set(-q[0] * M, 0, q[2] * M); }   // the outline where it'll go
  dirty();
}
async function hdragEnd(e) {
  const D = hdrag; if (!D || (e && D.pid != null && e.pointerId !== D.pid)) return; hdrag = null;
  const drop = () => { if (D.held && !/^h(size|item):/.test(String(GS.actId || ""))) clearSel(); };   // a lifted piece's outline goes with it
  if (!D.moved || (!D.dA && !D.dO)) { if (SEL.g) SEL.g.position.set(0, 0, 0); drop(); dirty(); return; }
  const it = HIT(D.id), ds = DS(), row = it && it.add && ds && ds.rows("edits")[D.id + "~add"];
  if (row && HPL && HCAT[it.add]) {   // N287: an added piece snaps to a place in its room that takes it, or stays (and says why)
    const q = [0, 0, 0]; q[D.k] = D.dA; q[2 - D.k] = D.dO; const b = D.b0.map((v, j) => v + (q[j % 3] || 0)), cx = (b[0] + b[3]) / 2, cz = (b[2] + b[5]) / 2;
    const sp = placeSpot(it.r, it.add, cx, cz, D.b0[1], D.id, [], null, 90);
    if (SEL.g) SEL.g.position.set(0, 0, 0); dirty();
    if (!sp) { drop(); const w = roomWhy(b, it.r, D.id)[0]; toast(`That doesn't belong there${w ? ": " + w.replace(/^\d+ cm into /, "") : ""}`); return; }
    await ds.put("edits", D.id + "~add", Object.assign({}, row, { x: cmR(sp[0]), z: cmR(sp[1]) }));
    for (const f of ["along", "out"]) if (ds.rows("edits")[`${D.id}~${f}`]) await ds.del("edits", `${D.id}~${f}`);
    drop(); toast(sp[5].n); if (GS.actId === "hsize:" + D.id) renderAct(); return;
  }
  if (D.dA) await setPiece(D.id, "along", clampF("along", cmR(D.along + D.dA)));
  if (D.dO) await setPiece(D.id, "out", clampF("out", cmR(D.out + D.dO)));
  drop(); if (GS.actId === "hsize:" + D.id) renderAct();
}
canvas.addEventListener("pointerup", hdragEnd);
canvas.addEventListener("pointercancel", () => {
  if (hdrag) { const h = hdrag.held; hdrag = null; if (SEL.g) SEL.g.position.set(0, 0, 0); if (h) clearSel(); dirty(); } });
const pieceLine = id => { const it = HIT(id), c = pieceNow(id), ed = pieceDelta(id).some(Boolean);
  const why = fitWhy(id);   // the fit check, on the card (N217: the walls, the slope, the swings and the walks too)
  return `${cmR(c.w)} wide, ${cmR(c.h)} high` + (it.look && !c.up ? "" : `, ${cmR(c.up)} up`) + (why.length ? " · " + why.slice(0, 2).join(" · ") : it.look ? ` · ${roomName(it.look)}'s plant` : it.add ? " · added by you" : ed ? " · changed by you" : it.g ? " · a guess: measure it" : ""); };
async function setPiece(id, field, v) {
  const it = HIT(id) && pieceBase(id, pieceNow(id).swap), ds = DS(); if (!it || !ds) return;
  const base = field === "along" ? it.al : field === "out" || field === "turn" ? 0 : field === "removed" ? false : field === "swap" ? null : it.s[["w", "h", "up"].indexOf(field)], rid = `${id}~${field}`;
  try { if (v == null || (typeof v === "number" && Math.abs(v - base) < 0.05)) { if (ds.rows("edits")[rid]) await ds.del("edits", rid); }
        else await ds.put("edits", rid, { item: id, field, value: v }); }
  catch (e) { toast("That didn't save: try again"); }
}
