/* ---------------------------------------------------------------- v30: a tap on the room (not a drag, not in Edit room) opens a card of
   what's under it; its buttons are the room's own controls (data-dining, data-chairs, data-drawers, data-tog...), so they stay in step */
let sizeT = 0, lastTap = null;   // the size card's typing timer; the last tap on the floor (floorHop)
const act = qs("#r3d-act");
let actXY = null, tapDown = null, TAPAT = null;
const clippedAt = h => [].concat(h.object.material).some(m => m && m.clippingPlanes === CLIP) && CLIP.every(pl => pl.distanceToPoint(h.point) < 0);   // the cutaway hides what's on the far side of both planes (only what it cuts: from out front, the front door was let through to the hall behind)
const under = (o, g) => { if (!g) return false; for (; o; o = o.parent) if (o === g) return true; return false; };
function pickItem(e) {
  ray.setFromCamera(ndc(e), camera);
  const cutAway = q => RPLANES.some(pl => pl.distanceToPoint(q) < 0);             // not what a room's view has cut away
  const hit = ray.intersectObjects(scene.children, true).find(h => h.object.isMesh && shown(h.object) && !clippedAt(h) && !(selBox && h.object === selBox) && !cutAway(h.point));
  if (!hit) return null;
  const o = joinSrc(hit), p = hit.point; TAPAT = [-p.x / M, p.y / M, p.z / M];   // where a floor was tapped (Add a piece here)
  const near = (obj, r) => !!obj && obj.getWorldPosition(new THREE.Vector3()).distanceTo(p) < r * M;
  const BL = HPARTS.bed_lift;                                                    // the master's ottoman bed: its card
  if (BL && houseG && houseG.visible) { const bx = new THREE.Box3().setFromObject(BL.g); bx.min.y -= 0.6; bx.expandByScalar(0.03); if (bx.containsPoint(p)) return "hbed"; }
  if (houseG && houseG.visible) for (const [k, P] of Object.entries(HPARTS)) if (k.startsWith("door.") && under(o, P.g)) return "hdoor:" + k;
  if (houseG && houseG.visible) for (const [k, P] of Object.entries(HPARTS))
    if (/^curtain[.]\w+[.]/.test(k) && under(o, P.g)) return "hcurt:" + k.split(".")[1];   // N833: a room's curtains (bedroom 1, the bathroom)
  if (houseG && houseG.visible && under(o, houseG)) { const w = winAt(o, p); if (w) return w; }   // N227: a window, dressed on its own
  if (houseG && houseG.visible && o.material && /^blind/.test(o.material.userData.hk || "")) return "hblinds";   // a blind (or its roller): its card
  if (houseG && houseG.visible && DS() && under(o, houseG)) { const k = housePiece([hit], q => cutAway(q)); if (k && HIT(k)) return "hitem:" + k; }   // a piece: its size
  if (houseG && houseG.visible && under(o, houseG)) { const fa = finAt(hit); if (fa) return fa.dg || "fin:" + fa.room + ":" + fa.slot; }   // a wall or a ceiling: its colour
  if (HPARTS["door.living_door"] && under(o, livLeaf)) return "hdoor:door.living_door";   // the living room's side of its door
  { const ud = (o.material && !Array.isArray(o.material) && o.material.userData) || {};   // N5 (REAL_PLAN R7): the living room's walls, ceiling and skirting: the house's colours card
    if (ud.hk === "stairpaint" || (ud.ratio !== undefined && (under(o, shell) || under(o, fixtures)))) { const ch = ud.hk ? "w:stairs" : ud.ch;
      return "fin:living:" + (ch === "ceil" ? 4 : ch === "trim" ? 17 : ch.startsWith("w:") ? 11 + Math.max(0, LIV_W.indexOf(ch.slice(2))) : 0); } }
  if (S.site === "C" && under(o, cab)) return "cab";
  if (under(o, lamp)) return "lamp";
  if (under(o, GS.bar1)) return "bar1";
  if (under(o, bar2)) return "bar2";
  if (under(o, curtOpen) || under(o, curtShut)) return "curtains";
  if (o === tvScreen) return "tv";
  if (o === lboxFace) return "lbox";
  if (under(o, pcGlow)) return "pc";
  for (const g of Object.values(BES)) if (under(o, g)) return "beside";       // more things work from a tap
  const obj = g => (g && g.isObject3D ? g : g && g.pivot);                  // a floor suggestion is a movable (its pivot)
  for (const [k, g] of Object.entries(IDEA_G)) if (under(o, obj(g))) return "id:" + k;
  for (const [k, g] of Object.entries(SUGG_G)) if (under(o, obj(g))) return "sg:" + k;
  if (MOV.records && under(o, MOV.records.pivot)) return "records";
  let m = o; while (m && !m.userData.movId) m = m.parent;
  if (m && MOV[m.userData.movId]) return "mov:" + m.userData.movId;
  for (const [k, g] of Object.entries(G)) if (under(o, g)) {
    if (k === "unit_in" || k === "unit_out") return "wall";
    if (k === "now_ledge") return "nowplay";                                   // the LP facing out on the ledge
    if (/^[AB]_/.test(k)) return "table";
    if (near(tvScreen, 70)) return "tv";                                       // the TV's own frame and stand are in the room's fixed parts
    if (near(lboxFace, 30)) return "lbox";
    if (near(pcLight, 40)) return "pc";
    return null;
  }
  return null;
}
const btn = (label, attrs, on, cls, aria) => ({ label, attrs, on, cls, aria });
/* N254 (C2): the card kit. One swatch (finSwatch), one labelled tray (finTray), a finish card's own buttons (finButtons: Undo, The
   plan's, Hold to compare, then its own), and one click router for the cards' trays (cardOn: a selector, which cards by their id, what
   it does with the button's data; false: nothing to draw again). Undo is one route for every finish card */
const finSwatch = (at, k, t, c, on, short) => `<button type="button" class="sw" data-${at}="${k}" style="--c:${c}" aria-pressed="${!!on}" title="${t}" aria-label="${t}"><i></i><span>${short == null ? t : short}</span></button>`;
const finTray = (label, inner, lab = true) => `${lab ? `<span class="r3d-finlab">${label}</span>` : ""}<div class="r3d-fintray" role="group" aria-label="${label}">${inner}</div>`;
const finButtons = (plan, hold, more = []) => [   // N492: Undo is the floating Undo · Redo pill's alone
  ...(plan ? [btn(plan[0], plan[1])] : []),
  ...(hold ? [btn("Hold to compare", { finhold: "1" }, undefined, "", `Hold to compare: ${hold} till you let go`)] : []), ...more];
const CARD_ON = [], cardOn = (sel, test, fn) => { CARD_ON.push([sel, test, fn]); };
if (act) act.addEventListener("click", e => { if (!GS.actId) return;
  for (const [sel, test, fn] of CARD_ON) { const b = e.target.closest(sel); if (!b || !test(GS.actId)) continue; e.stopPropagation(); if (fn(b.dataset, GS.actId, b, e) !== false) renderAct(); return; } }, true);
/* N7: a swap's card (‹ › its kind's pieces) and an added piece's (‹ › the catalogue, its kinds to jump to); shown at once */
const HCAT_ADD = ["plant", "snake", "monstera", "olive", "armchair", "sidetable", "floorlamp", "rug", "bookcase", "cubes", "ladder", "chest3", "chest6", "tallboy", "bsdrawer", "bswhite", "bslegs",
  "desklegs", "deskdrawers", "trestle", "bench", "pouffe", "wardrobe2", "sliding", "openrail", "divan", "oakbed", "metalbed", "markus", "langfjall", "stoense", "lohals", "desklong"];
HCAT_ADD.splice(HCAT_ADD.indexOf("floorlamp") + 1, 0, "figlamp", "rpglamp");   // her two lamps
HCAT_ADD.push(...Object.keys(HCAT).filter(q => HCAT[q].shop));   // N219: the shops' pieces too
const hcAddOf = kind => HCAT_ADD.filter(q => HCAT[q].k === kind);
const hcLine = (k, C, why = fitWhy(k)) => {   // N217: its size, whether it fits; N219: a shop's price and name, or hers (N220: the living room's why)
  return `${[C.w, C.d, C.h].map(v => Math.round(v * 10) / 10).join(" × ")} cm · ${why.length ? why.slice(0, 2).join(" · ") : "Fits"} · ${C.shop ? `£${C.p % 1 ? C.p.toFixed(2) : C.p} · ${C.shop}` : C.src.split(",")[0]}`; };
const hcShopTray = (k, L, C, at) => { const shops = [...new Set(L.map(q => q && HCAT[q].shop).filter(Boolean))];   // a chip a shop (its first piece of this kind), its page
  return (shops.length ? `<div class="r3d-finsc" role="group" aria-label="Shops">${shops.map(s => `<button type="button" data-${at}="${k}:${L.findIndex(q => q && HCAT[q].shop === s)}" aria-pressed="${!!C && C.shop === s}">${s}</button>`).join("")}</div>` : "")
    + (C && C.url ? `<a href="${C.url}" target="_blank" rel="noopener">See it at ${C.shop}</a>` : ""); };
/* N219: her own piece's card: its name, its size, its look and its colour (twelve of the house's materials), kept in its row's value */
const ownOf = v => { const q = String(v).split("|"); return { look: q[1], m: q[2], w: +q[3], d: +q[4], h: +q[5], n: q[6] || "" }; };
function ownCard(k, C) {
  const o = ownOf(HIT(k).add), f = (x, t, v, a) => `<div class="fld"><span>${t}</span><span class="stp"><input ${a} value="${v}" data-hown="${x}" aria-label="${t}"></span></div>`;
  return [C.n, hcLine(k, C), [btn("Done", { actopen: "hitem:" + k }, true), btn("Take it out", { hremove: k })], null,
    `<div class="r3d-fin"><div class="r3d-actfields">${f("n", "Its name", o.n, 'type="text" maxlength="24" placeholder="Your own piece" style="width:150px"')}`
    + [["w", "Width"], ["d", "Depth"], ["h", "Height"]].map(([x, t]) => f(x, t + " (cm)", o[x], 'type="number" inputmode="decimal" step="1" min="1" max="400"')).join("") + `</div>`
    + `<span class="r3d-finlab">Its look</span><div class="r3d-finsc" role="group" aria-label="Its look">${OWN_LOOKS.map(q => `<button type="button" data-hownl="${q}" aria-pressed="${o.look === q}">${HCAT_KINDS[q]}</button>`).join("")}</div>`
    + `<span class="r3d-finlab">Its colour</span><div class="r3d-fintray" role="group" aria-label="Its colour">${OWN_MATS.map(([q, t, h]) => `<button type="button" class="sw" data-hownm="${q}" style="--c:${h}" aria-pressed="${o.m === q}" title="${t}" aria-label="${t}"><i></i><span>${t}</span></button>`).join("")}</div></div>`];
}
/* N217's swap card: ‹ › through its kind (the first: as planned), its line, a chip a shop; N220: the living room's too (at: its buttons' data-) */
const hcNav = (k, i, at) => [btn("‹", { [at]: `${k}:${i - 1}` }, false, "q", "The one before"), btn("›", { [at]: `${k}:${i + 1}` }, false, "q", "The next one")];
function swapCard(k, kind, cur, name, why, at, back) {
  const L = [null, ...hcOf(kind)], i = Math.max(0, L.indexOf(cur)), C = HCAT[L[i]];
  return [C ? C.n : name, C ? hcLine(k, C, why()) : `${HCAT_KINDS[kind]} · as planned`, [...hcNav(k, i, at), btn("Done", { actopen: back }, true)], null, `<div class="r3d-fin">${hcShopTray(k, L, C, at)}</div>`];
}
const livCardOf = k => k.startsWith("sg_") ? "sg:" + k.slice(3) : "mov:" + k;
function hcatCard(id) {
  const k = id.split(":")[1], it = HIT(k); if (!it) return null;
  const nav = (i, at) => hcNav(k, i, at);
  if (id.startsWith("hswap:")) { const kind = swapKind(k); return kind ? swapCard(k, kind, pieceNow(k).swap, it.n + " (yours)", () => fitWhy(k), "hswapgo", "hitem:" + k) : null; }
  if (it.look) { const L = plantKeys(), i = Math.max(0, L.indexOf(it.add)), C = HCAT[it.add];   // N5: a room's plant, from Look
    return [C.n, `${roomName(it.look)}'s plant · ${i + 1} of ${L.length} · ${C.src}`, [...nav(i, "haddgo"), btn("Done", { actopen: "hitem:" + k }, true), btn("Take it out", { hremove: k })]]; }
  const C = HCAT[it.add]; if (C.own) return ownCard(k, C);
  const L = hcAddOf(C.k), i = Math.max(0, L.indexOf(it.add));   // N218: its kind first (the chips), then ‹ › through that kind
  return [C.n, hcLine(k, C), [...nav(i, "haddgo"), btn("Move or resize", { actopen: "hsize:" + k }), btn("Take it out", { hremove: k }), btn("Done", { actopen: "hitem:" + k }, true)], null,
    `<div class="r3d-fin"><details class="r3d-other"><summary>Another kind or shop</summary>`
    + `<div class="r3d-finsc" role="group" aria-label="Kinds">`
    + `${Object.entries(HCAT_KINDS).map(([q, t]) => `<button type="button" data-hcatk="${k}:${q}" aria-pressed="${C.k === q}">${t}</button>`).join("")}</div>${hcShopTray(k, L, C, "haddgo")}</details></div>`];
}
/* N23: a room's card of its changes (Look's and Edit's), a tap each to tick done, with a rough cost; Plan has the house's total. Ticks in
   dh-done (N118); a tick's key carries the choice. Costs E: UK retail and trade, Nov 2026, a floor by its area */
const UPC = { walls: [40, 80], wall: [15, 35], ceil: [20, 40], skirt: [15, 35], bulbs: [10, 30], rug: [40, 160], curt: [30, 100], bed: [25, 70], pic: [15, 60],
  frames: [150, 600], door_out: [30, 150], door: [150, 500], window: [400, 1500],
  roller: [25, 90], roman: [45, 130], shut: [180, 300],   // N227: a window's (fit.SOURCES windress; shutters a m² of window, fitted)
  floor: { carpet_grey: [20, 45], carpet_loop: [20, 45],
    carpet: [20, 45], laminate: [20, 40], oak: [50, 90], pine: [30, 60], tile_f: [35, 70], marble: [80, 150], quarry: [45, 85], herring: [70, 115], lvt_grey: [45, 75], porcelain: [60, 110],
    pine_old: [15, 35] },   // a m², laid (N56: fit.SOURCES upfloors)
  fit: { bare: [5, 15], drum: [20, 60], globe: [25, 70], dome: [15, 45], spots: [40, 120], corduo: [190, 270], rotabar: [134, 230], bar: [25, 70], ring: [30, 90], twin: [20, 60], wolston: [32, 32] },
  hlamp: { akari: [230, 270], bellhop: [150, 190], type75: [180, 220] },   // N349: the hall's lamps   // N349: the CorDuo set and five lamps; the light bar (4 m) and an electrician's hour
  kind: { bed: [200, 550], wardrobe: [150, 450], chest: [60, 220], bedside: [30, 100], desk: [60, 220], shelves: [40, 160], seat: [100, 350], chair: [60, 200], rug: [40, 160], plant: [10, 45],
    table: [40, 300], unit: [60, 300], lamp: [25, 120], more: [25, 120] },
  piece: { sofa3: [449, 590], dresser: [155, 200], tvbench: [120, 185], desklong: [140, 155], markus: [159, 159], langfjall: [115, 115], stoense: [49, 49], lohals: [129, 129] },   // N58: each its own (fit.SOURCES hcmore2, hcswap), delivery in the top
  plant: { plant: [35, 90], snake: [15, 40], monstera: [30, 90], olive: [60, 160] },   // N40: each plant in its pot, as big as the catalogue's
  paper: [10, 200], panel: [40, 300] };   // N57: on top of the packs: glue, caulk, paint, up to a carpenter's day   // N40: on top of the rolls (the tray's count and price): paste and a brush, up to a decorator's day
const UPK = "dh-done";
const upDone = () => store.get(UPK, {}) || {};
const upNm = (L, k) => (L.find(r => r[0] === k) || [0, k])[1];
const upCat = (key, C) => C.own ? [0, 0] : C.pr ? C.pr : C.shop ? [C.p, C.p] : UPC.piece[key] || C.k === "plant" && UPC.plant[key] || UPC.kind[C.k];   // N219: a shop's own price; hers, none
function roomUps(room, noEd) {   // [{k, t, lo, hi}]: what's changed in a room (N231 noEd: not the device's pieces)
  const H = R.HOUSE3 || {}, L = [], add = (k, t, c = [0, 0], n = 1) => L.push({ k, t, lo: Math.round(c[0] * n), hi: Math.round(c[1] * n) });
  if (room === "outside") { const o = (S.fin || {}).outside || {}; for (const n of [9, 10]) slotOf(n).ups(room, o, add); return L; }   // N253: each slot's line from its row (23_finish.js SLOTS)
  const liv = room === LIVR, o = liv ? Object.assign({}, (S.fin || {})[LIVR], livRow()) : (S.fin || {})[room] || {}, r = (H.rooms || {})[room], m2 = r ? (r[1] - r[0]) * (r[3] - r[2]) / 1e4 : 12;
  if (liv) {   // the living room's own Look, and its ideas and suggestions not in the plan
    const ws = Object.entries(S.walls).filter(([, v]) => LIV_HEX.test(v || ""));
    if (S.paint !== DEF.paint) add("p=" + paintHex(), "Walls: " + finName(paintHex()), UPC.walls);
    ws.forEach(([w, v]) => add(`w${w}=${v}`, `${(WALLS.find(q => q[0] === w) || [0, w])[1]}: ${finName(v)}`, UPC.wall));
    if (o[4]) add("4=" + o[4], "Ceiling: " + finName(o[4]), UPC.ceil); if (o[17]) add("17=" + o[17], "Skirting and door: " + finName(o[17]), UPC.skirt);
    for (const k of Object.keys(DEF.decor)) if (S.decor[k] !== DEF.decor[k] && PD.decor[k]) { const c = k === "rug" ? UPC.rug : k === "curtains" ? UPC.curt : k === "cushions" && PD.ideas.cushions ? PD.ideas.cushions.slice(1) : [0, 0];
      add(`d${k}=${S.decor[k]}`, `${PD.decor[k][0]}: ${PD.decor[k][1][S.decor[k]] || S.decor[k]}`, c); }
    picks().filter(i => !i.plan && i.kind !== "Decor").forEach(i => add("i=" + i.name, i.name, [i.lo, i.hi]));
    for (const it of Object.values(MOV)) if (it.swk && !(S.layout[it.id] || {}).off) add(it.id + "~s=" + it.swk, `${it.label.replace(/ \(suggested\)$/, "")}: ${HCAT[it.swk].n}`, upCat(it.swk, HCAT[it.swk]));   // N220: a swap
    for (const n of [6, 8]) slotOf(n).ups(room, o, add);   // its bulbs and light fitting
  } else {
    for (const d of SLOTS) if (d.ups) d.ups(room, o, add, m2);   // N253: each row's line, in the slots' order
    doorUps(room, add);   // N226: its doors her way
  }
  if (DS() && !noEd) for (const [id, it] of Object.entries(H.items || {})) {   // Edit: the house's pieces in this room, moved, swapped, added or taken out
    if (it.r !== room || it.look || !(it.add || pieceDelta(id).some(Boolean))) continue; const c = pieceNow(id), C = HCAT[it.add || c.swap];
    if (c.removed) add(id + "~x", "Out: " + it.n);
    else if (it.add && C) add(id + "~a=" + it.add, "Added: " + C.n, upCat(it.add, C));
    else if (c.swap && C) add(id + "~s=" + c.swap, `${it.n}: ${C.n}`, upCat(c.swap, C));
    else { const [, dW, dH] = pieceDelta(id), op = it.op && (dW || dH);
      add(`${id}~m=${[c.w, c.h, c.up, c.along, c.out, c.turn].map(cmR).join()}`, (op ? "Resized: " : "Moved: ") + it.n, op ? UPC[it.k] || UPC.door : [0, 0]); }
  }
  const D = upDone(); L.forEach(u => { const v = D[room + "|" + u.k]; u.bought = v === "b"; u.done = !!v && !u.bought; }); return L;   // N340: "b" bought, 1 done
}
const upSlots = k => /^w=/.test(k) ? [0, 1, 2, 3] : (m => m ? [+m[1], ...({ 6: [7], 24: [25], 26: [27] }[m[1]] || [])] : [])(/^(\d+)=/.exec(k));   // N342: a line's Look slots
const upRange = (lo, hi) => hi ? `£${lo.toLocaleString("en-GB")}${hi > lo ? "–" + hi.toLocaleString("en-GB") : ""}` : "";
function upSum(L) { const P = L.filter(u => u.done || u.bought);   // N340: spent, the bought and the done
  return { n: L.length, d: L.filter(u => u.done).length, b: L.filter(u => u.bought).length, lo: L.reduce((a, u) => a + u.lo, 0), hi: L.reduce((a, u) => a + u.hi, 0),
    slo: P.reduce((a, u) => a + u.lo, 0), shi: P.reduce((a, u) => a + u.hi, 0) }; }
const upSay = s => `${s.d} done${s.b ? `, ${s.b} bought` : ""} of ${s.n}`;
const upRooms = () => R.HOUSE3 ? [...new Set(["outside", LIVR, ...Object.keys(R.HOUSE3.rooms || {})])].filter(r => r === "outside" || roomName(r)) : [];
function upsCard(room) {
  const L = roomUps(room), s = upSum(L);
  return [`${room === "outside" ? "Outside" : roomName(room)}: changes`, L.length ? upSay(s) + (s.hi ? " · " + upRange(s.lo, s.hi) : "") + (s.shi ? ", spent " + upRange(s.slo, s.shi) : "") : "Nothing changed yet",
    [...(roomOuts(room).length ? [btn(`Taken out (${roomOuts(room).length})`, { actopen: "hout:" + room })] : []), btn("The whole list", { upsall: "1" })], null,
    `<div class="r3d-fin dg-l"><div class="dg-p">${L.map(u => { const go = upCardOf(room, u.k), st = u.done ? "Done" : u.bought ? "Bought" : "Planned", i = u.t.indexOf(": ");
      return `<div class="dg-row up"><button type="button" class="t"${go ? ` data-actopen="${go}"` : " disabled"}>${i > 0 ? u.t.slice(0, i) : u.t}<small>`
        + `${[i > 0 ? finCap(u.t.slice(i + 2)) : "", u.hi ? upRange(u.lo, u.hi) : ""].filter(Boolean).join(" · ")}</small></button><button type="button" class="dg-ch ${st.toLowerCase()}" `
        + `data-updone="${encodeURIComponent(u.k)}" aria-label="${u.t}: ${st.toLowerCase()}. Tap for the next step">${st}</button>${upBack(room, u.k) ? `<button type="button" class="dg-x" `
        + `data-upback="${encodeURIComponent(u.k)}" aria-label="Undo: ${u.t}"><span class="ms" aria-hidden="true">undo</span></button>` : ""}</div>`; }).join("")}</div></div>`];
}
function upCardOf(room, k) {   // N807: the card a change was made on
  const p = /~x$/.test(k) ? "hout:" + room : /^door=/.test(k) ? "hdoor:" + k.split("=")[1] : /^[^=~]+~/.test(k) && room !== LIVR ? "hitem:" + k.split("~")[0] : ""; if (p) return p;
  const n = parseInt(k, 10); if (room === LIVR) return k === "p" || /^(p|w\w+)=/.test(k) ? "fin:living:0" : n === 4 || n === 17 ? `fin:living:${n}` : "dg:living";
  if (/^w=/.test(k)) return `fin:${room}:0`; if (!(n >= 0)) return "";
  if (n >= 70 && n < 90) return `win:${room}:${n - 70}`; if (n === 6 || n === 8 || n === 98 || n === 99) return "hlit:" + room;
  const key = room === "kitchen" && { 100: "cook", 101: "fridge", 108: "hob" }[n] || { 18: "rug", 23: "plant", 28: "ideas", 97: "151" }[n]; if (key) return `dg:${room}:${key}`;
  if (n >= 100 && KOPT()[n]) return `dg:${dgHome(n)}:${n}`;
  return `fin:${room}:${[93, 94, 106].includes(n) ? 92 : n === 96 ? 95 : [19, 21, 22, 24, 26].includes(n) ? 0 : n}`;
}
function upsAll() {   // [rows a room, the house's total]: Plan's and Measure's (N40) the same
  const rows = upRooms().map(r => [r, upSum(roomUps(r))]).filter(([, s]) => s.n);
  return [rows, rows.reduce((a, [, s]) => { for (const k in a) a[k] += s[k]; return a; }, { n: 0, d: 0, b: 0, lo: 0, hi: 0, slo: 0, shi: 0 })]; }
function upsPlan() {   // Plan: the house's total, a row a room (tap: stand in it, its card open)
  const box = document.getElementById("ups-l"), tot = document.getElementById("ups-tot"); if (!box || !tot || !R.HOUSE3) return;   // the Plan sheet: outside the 3D's root
  const [rows, T] = upsAll();
  tot.textContent = T.n ? `${upRange(T.lo, T.hi) || "£0"} · ${upSay(T)} · spent ${upRange(T.slo, T.shi) || "£0"}` : "none yet";
  let sw = document.getElementById("ups-now");   // N342: one switch, today or planned
  if (!sw) { sw = Object.assign(document.createElement("p"), { id: "ups-now", className: "row" }); sw.setAttribute("role", "group"); box.after(sw); }
  sw.innerHTML = `<button type="button" class="btn" data-upsnow="1" aria-pressed="${NOWV}">Today</button><button type="button" class="btn" data-upsnow="" aria-pressed="${!NOWV}">Planned</button>`;
  box.innerHTML = rows.length ? rows.map(([r, s]) => `<li data-upsroom="${r}" role="button" tabindex="0"><span class="mn">${r === "outside" ? "Outside" : roomName(r)} · ${s.d}/${s.n}</span><span class="mb"><i style="width:${(s.d / s.n * 100).toFixed(0)}%"></i></span><span class="mv">${upRange(s.lo, s.hi) || "£0"}</span></li>`).join("")
    : '<li><span class="mn">Tap a wall, a floor or a piece in a room to change it</span></li>';
  window.dispatchEvent(new CustomEvent("demma-ups"));   // N119: Plan's hello, rings and next three follow
}
window.DemmaUps = () => { if (!R.HOUSE3) return null;   // N119: the house's changes for Plan's home (page.js), and the next room with some not done
  const [rows, T] = upsAll(), nx = rows.find(([, s]) => s.d < s.n);
  return { T, range: upRange(T.lo, T.hi), next: nx && { room: nx[0], name: nx[0] === "outside" ? "Outside" : roomName(nx[0]), d: nx[1].d, n: nx[1].n, range: upRange(nx[1].lo, nx[1].hi) } }; };
{ const sh = document.getElementById("sh-plan"); if (sh) new MutationObserver(() => { if (sh.classList.contains("open")) upsPlan(); }).observe(sh, { attributes: true, attributeFilter: ["class"] }); }
{ const mp = document.getElementById("r3d-dp-measure"); if (mp) new MutationObserver(() => { if (!mp.hidden) finTakes(); }).observe(mp, { attributes: true, attributeFilter: ["hidden"] }); }   // N40: Measure's total, fresh
document.addEventListener("click", e => { const li = e.target.closest("[data-upsroom]"); if (li) upsGo(li.dataset.upsroom);
  const n = e.target.closest("[data-upsnow]"); if (!n) return;   // N342: Today shows what's done
  nowMode(!!n.dataset.upsnow); window.dispatchEvent(new CustomEvent("demma-open", { detail: { sheet: "room" } })); });
document.addEventListener("keydown", e => { const li = e.key === "Enter" && e.target.closest && e.target.closest("[data-upsroom]"); if (li) upsGo(li.dataset.upsroom); });
function upsGo(room) {
  window.dispatchEvent(new CustomEvent("demma-open", { detail: { sheet: "room" } }));
  const card = () => setTimeout(() => openAct("ups:" + room, Object.assign([stage.clientWidth / 2, stage.clientHeight * 0.3], { dock: true })), 120);   // N501: by the dock (N496)
  if (ROOM_VIEW[room]) return goRoom(ROOM_VIEW[room], false, card);   // once there (it may build first)
  if (room === "outside" && S.view !== "house") setView("house");
  card();
}
const MAKE_CARD = { recordtable: "mk-recordtable", ctable: "mk-ctable", wallcabs: "mk-wallcabs", alcoveshelves: "mk-alcove", doorshelf: "mk-doorshelf", shelfboxes: "mk-doorshelf" };
/* N149: a room's floor card says what's out of it and puts each back */
const roomOuts = rm => DS() && R.HOUSE3 ? Object.keys(R.HOUSE3.items || {}).filter(k => { const it = HIT(k); return it && it.r === rm && !it.add && pieceNow(k).removed; }) : [];
function actItems(id) {     // [title, how it is now, buttons]
  const folded = S.dining === "folded", lv = k => (S.lv[k] ?? 0) > 0;
  if (id === "hbed") { const P_ = HPARTS.bed_lift, up = !!(P_ && (P_.tw ? P_.tw.to === 1 : P_.t > 0.5));   // the client: the bed as a card, like the living room's
    return ["Ottoman bed", up ? "Lifted: four storage boxes inside" : "Pine; the base lifts from the foot", [
      btn(up ? "Lower the bed" : "Lift the bed", { hbed: up ? "down" : "up" }), ...(ROOMV() && GS.RMODE !== "above" ? [btn("View from above", { rmode: "above" })] : [])], null, finBedTray("master")]; }   // N5d: its bedding
  if (id.startsWith("fin:")) return finCard(id);   // a wall's or a ceiling's colours (23_finish.js)
  if (id.startsWith("hout:")) { const rm = id.slice(5), outs = roomOuts(rm); if (!outs.length) return null;   // N149: a room's taken-out pieces, a tap each to put back
    return [`${roomName(rm)}: taken out`, outs.length === 1 ? "1 piece" : `${outs.length} pieces`, [...outs.map(k => btn("↩ " + HIT(k).n, { hputback: k })), ...(outs.length > 1 ? [btn("Put all back", { hputall: rm })] : [])]]; }
  if (id.startsWith("ups:")) return upsCard(id.slice(4));   // N23
  if (id.startsWith("dg:")) return dgCard(id);   // N801: a room's Designs, a group of them (27_house_menu.js)
  if (id.startsWith("hlit:")) return litCard(id.slice(5));   // N304: its lights
  if (id.startsWith("ix:")) return ixCard(id.slice(3));   // N244: a room's ideas, a set-up at a time (24_ideas.js)
  if (id.startsWith("ixpl:")) return ixPlaceCard(id.slice(5));   // N291: a place, what fits it
  if (id.startsWith("ixp:")) return ixPieceCard(id.slice(4));   // N244: a set-up's piece, swapped for one that fits its spot
  if (id.startsWith("win:")) return winCard(id);   // N227
  if (id.startsWith("lswap:")) { const k = id.slice(6), kind = livSwapKind(k);   // N220: a living-room piece, swapped as the house's are
    return kind ? swapCard(k, kind, MOV[k].swk, MOV[k].label.replace(/ \(suggested\)$/, ""), () => livWhy(k), "lswapgo", livCardOf(k)) : null; }
  if (id.startsWith("hswap:") || id.startsWith("hadd:")) { if (!IXD) ixData().then(j => j && GS.actId === id && renderAct()); return hcatCard(id); }   // N245: the shops' pieces, fetched on the first swap or add   // N7: swap a piece, or which piece you've added
  if (id.startsWith("hitem:")) { const k = id.slice(6), it = HIT(k); if (!it) return null;   // a piece in the house, its size
    if (it.idea) return ideaCard(k);   // N212: a storage idea, to look at
    if (ixMine(k)) return ixPieceCard(k);   // N244: an idea set-up's piece: ‹ › what fits its spot
    const sw = pieceNow(k).swap, SC = HCAT[sw || it.add], shop = SC && SC.url ? `<div class="r3d-fin"><a href="${SC.url}" target="_blank" rel="noopener" aria-label="See it at ${SC.shop} (a new tab)">${SC.shop} ↗</a></div>` : null;   // N232: a shop's piece, its page
    return [sw ? HCAT[sw].n : it.n, pieceLine(k), [btn("Move or resize", { actopen: "hsize:" + k }),
      ...(it.add ? [btn(it.look ? "Change plant" : "Change piece", { actopen: "hadd:" + k })] : swapKind(k) ? [btn("Swap it", { actopen: "hswap:" + k })] : []),
      ...(pieceDelta(k).some(Boolean) && !it.add ? [btn("The plan's", { hreset: k })] : []), ...(it.op ? [] : [btn("Take it out", { hremove: k })]),
      ...(kitDesignOf(k) ? [btn("Designs", { actopen: "fin:kitchen:100" })] : []), ...(bedDesignOf(k) ? [btn("Designs", { actopen: "fin:master:110" })] : []),
      ...(bed2DesignOf(k) ? [btn("Designs", { actopen: "fin:bed2:120" })] : []),   // N450
      ...(hallDesignOf(k) ? [btn("Designs", { actopen: "fin:hall:140" })] : []),   // N464
      ...(bathDesignOf(k) ? [btn("Designs", { actopen: bathDesignOf(k) })] : []),   // N510
      ...bed2Lift(k),
      ...screenRoll(k), ...(k === "master.curtains" ? [btn(curtOpenNow("master") ? "Draw them" : "Open them", { hroll: `curtain.master:${curtOpenNow("master") ? "down" : "up"}` })] : []),
      ...(/^(office[.](desk|pc2?|cubes[12])|kopt[.](ofridge|office)[.].+)$/.test(k) ? [btn("Designs", { actopen: "fin:bed3:107" })] : []),   // N405, N485
      ...(it.k === "window" || /^(back|garage)_door$/.test(k) ? [btn("Colour outside", { actopen: "fin:outside:9" })] : []), ...(it.k === "window" && winOf(k) ? [btn("Dress it", { actopen: winOf(k) })] : []), ...(/^kitchen[.](units|wall_units|worktop)$/.test(k) ? [btn("Fronts and worktop", { actopen: "fin:kitchen:92" })] : [])], null,   // N224   // F12: its frame's outside
      it.k === "light" && it.r ? `<div class="r3d-fin"><span class="r3d-finlab">The bulbs</span>${finBulbTray(it.r)}${finFitTray(it.r)}</div>` : /\.bed$/.test(k) && it.r ? finBedTray(it.r) + (shop || "") : shop]; }   // N5d: a bed's bedding   // a light's bulbs; its fitting
  if (id.startsWith("hsize:")) { const k = id.slice(6), it = HIT(k); if (!it) return null; const c = pieceNow(k), door = it.k === "door";
    return [it.n, pieceLine(k), [btn("Done", { actopen: "hitem:" + k }), ...(canTurn(k) ? [btn("Turn", { hturn: k })] : []), ...(it.add ? [] : [btn("The plan's", { hreset: k })])],
      FIELDS.filter(([f]) => !(door && (f === "h" || f === "up")) && !(f === "out" && it.op)).map(([f, t]) => [f, t, cmR(c[f])])]; }
  if (id.startsWith("hcurt:")) { const r = id.slice(6), open = curtOpenNow(r);   // N833
    return [r === "bath" ? "The shower curtain" : "Bedroom 1's curtains", open ? "Open" : "Drawn", [btn(open ? "Draw them" : "Open them", { hroll: `curtain.${r}:${open ? "down" : "up"}` })]]; }
  if (id === "hblinds") return ["The blinds", S.blinds ? "Down" : "Rolled up", [btn(S.blinds ? "Roll them up" : "Pull them down", { tog: "blinds" })]];
  if (id.startsWith("hdoor:")) { const k = id.slice(6), P = HPARTS[k]; if (!P) return null; const op = doorOpen(P);   // a door's card
    const any = Object.entries(HPARTS).some(([q, Q]) => q.startsWith("door.") && doorOpen(Q));
    return [P.label || "The door", [op ? (Math.abs(P.angle) < 89 ? "Open as far as it goes" : "Open") : "Shut", doorIds().includes(k) ? doorLine(k) : ""].filter(Boolean).join(" · "), [
      btn(op ? "Shut it" : "Open it", { hdoor: k }), ...(k === "door.hall_porch" ? [btn("Colour outside", { actopen: "fin:outside:10" })] : []),   // F12
      btn(any ? "Shut all doors" : "Open all doors", { hdoors: any ? "shut" : "open" }), ...(DS() && HIT(k.slice(5)) ? [btn("Edit", { actopen: "hsize:" + k.slice(5) })] : []),
      ...(doorIds().includes(k) ? finButtons(!doorNow(k).plan && ["The plan's", { doorplan: "1" }]) : [])],
      null, doorIds().includes(k) ? doorTray(k) : null]; }   // N226: its leaf and handle
  if (id === "nowplay") return ["Now playing", `${NOWP[S.nowp % NOWP.length].name}`, [   // which LP faces out
      btn("‹", { nowp: "-1" }, false, "q", "The one before"), btn("›", { nowp: "1" }, false, "q", "The next one"),
      btn("Your photo", { nowpic: "1" }), btn("Look at it", { view: S.plants === "breast" ? "corner" : "breast" })]];
  if (id === "measure") { const d = MEAS.d;                               // measure in 3D
    return ["Measure", d ? `${d.toFixed(1)} cm between them (${MEAS.dh.toFixed(1)} across, ${MEAS.dv.toFixed(1)} up)` : MEAS.a ? "Tap the second point" : "Tap the first point", [
      btn("Measure again", { measure: "again" }), btn("Done", { measure: "done" })]]; }
  if (id.startsWith("opt:")) {                                            // Try options' card: this place's options, ‹ › through them
    const [, pl, ix] = id.split(":"), L = placeOpts(pl); if (!L.length) return null;
    const i = ((+ix % L.length) + L.length) % L.length, [g, it] = L[i], on = optOn(it), firm = isFirm(it);
    return [it.title + (firm ? " (your plan)" : ""), `${g.title} · ${i + 1} of ${L.length} · ${it.size}${it.cost ? ` · £${it.cost[0]}–${it.cost[1]}` : ""}`, [
      btn("‹", { optcyc: `${pl}:${i - 1}` }, false, "q", "The one before"), btn("›", { optcyc: `${pl}:${i + 1}` }, false, "q", "The next one"),
      on ? btn("Keep it", { optkeep: "1" }, true) : btn("Try it", { optcyc: `${pl}:${i}` }),
      ...(it.aim ? [btn("See it", { optsee: g.k })] : []), btn("My plan", { optclear: "1" })]];
  }
  if (id === "cab" && S.site !== "C") id = "table";
  if (id === "table" && S.site === "C") id = "cab";
  if (id === "cab") {
    const d = cabDoors();
    const st = !folded ? `Open for ${S.dining}: the table is out` : d.table ? "Packed away, the table door open" : d.chairs ? "Packed away, the chair door open" : (S.cabw === "80" ? "Packed away: table and four chairs inside" : "Packed away: table and six chairs inside");
    return [S.cabw === "80" ? "The dining cabinet, 80-wide table" : "The dining cabinet", st, [
      btn("Open for six", { dining: "six" }, S.dining === "six"), btn("Open for four", { dining: "four" }, S.dining === "four"),
      btn(folded ? "Folded away" : "Fold it away", { dining: "folded" }, folded),
      ...(folded ? [btn(d.table ? "Shut the table door" : "Open the table door", { tdoor: d.table ? "shut" : "open" }),
                    btn(d.chairs ? "Shut the chair door" : "Open the chair door", { chairs: d.chairs ? "cupboard" : "open" })] : []),
      btn("Watch it open", { showopen: "1" }),
      btn(S.cabw === "80" ? "Show the 90-wide (plan)" : "Show the 80-wide", { cabw: S.cabw === "80" ? "90" : "80" }),
      btn("Look at it", { view: "dining" }), btn("How to make it", { actmk: "mk-cabinet" }), btn("Read about it", { actgo: "dining" })]];
  }
  if (id === "table") return [S.site === "A" ? "The flip-top on the breast (the alternative)" : "The flip-top by the stairs (the alternative)", folded ? "Folded" : `Open for ${S.dining}`, [
      btn("Open for six", { dining: "six" }, S.dining === "six"), btn("Open for four", { dining: "four" }, S.dining === "four"),
      btn(folded ? "Folded" : "Fold it", { dining: "folded" }, folded), btn("Show the dining cabinet", { site: "C" }), btn("Look at it", { view: "dining" })]];
  if (id === "wall") return ["The media wall", S.drawers ? "Every drawer pulled out" : "Drawers shut", [
      btn(S.drawers ? "Push the drawers in" : "Pull the drawers out", { drawers: S.drawers ? "in" : "out" }),
      btn(lv("bias") ? "TV off" : "TV on", { layer: "bias:" + (lv("bias") ? "off" : "on") }), btn("Film lights", { scene: "film" }, S.scene === "film"),
      btn("The LP on the ledge", { actopen: "nowplay" }),               // "a now playing swap: tap the turntable"
      btn("Look at it", { view: "wall" }), btn("How to make it", { actmk: "mk-base" }), btn("Read about it", { actgo: "wall" })]];
  if (id === "tv") return ["The TV", lv("bias") ? "On, its bias light behind it" : "Off", [
      btn(lv("bias") ? "Turn it off" : "Turn it on", { layer: "bias:" + (lv("bias") ? "off" : "on") }), btn("Film lights", { scene: "film" }, S.scene === "film"), btn("Look at it", { view: "sofa" })]];
  if (id === "lamp" || id === "bar1" || id === "bar2") return fixCard(id, lv(id));
  if (id === "curtains") return ["The curtains", S.curtains ? "Drawn" : "Open", [btn(S.curtains ? "Open them" : "Draw them", { tog: "curtains" })]];
  if (id === "lbox") return ["OBEGRÄNSAD light box", S.lbox ? "On" : "Off", [btn(S.lbox ? "Turn it off" : "Turn it on", { tog: "lbox" })]];
  if (id === "pc") return ["Your PC", S.pc ? "Lit" : "Dark", [btn(S.pc ? "Lights off" : "Lights on", { tog: "pc" }), btn("Look at it", { view: "pc" }), btn("How to make it", { actmk: "mk-sidewall" }), btn("Read about it", { actgo: "side" })]];
  if (id === "beside") { const B = R.BESIDE, cur = S.beside;
    return ["Beside the cabinet", (B.opts[cur] || {}).name || cur, [
      ...Object.entries(B.opts).map(([k, o]) => btn(o.name, { beside: k }, cur === k)),
      ...(cur === "bar" ? [btn(S.barflap ? "Close the bar" : "Open the bar", { barflap: S.barflap ? "shut" : "open" })] : []),
      ...(cur === "trolley" ? [btn(S.trolley === "out" ? (cabDoors().table ? "Park it (fold the table first)" : "Park it by the wall") : (cabDoors().table ? "Pull it out (fold the table first)" : "Pull it out"), { trolley: S.trolley === "out" ? "park" : "out" })] : []),
      ...(cur === "bar" ? [btn("How to make it", { actmk: "mk-bar" })] : []), btn("Look at it", { view: "beside" }), btn("Read about it", { actgo: "dining" })]]; }
  if (id === "records") return ["Vinyl stand", S.lp ? "Front records lifted out" : "Two face-out bays, LPs filed below", [
      btn(S.lp ? "Put the records back" : "Lift out the front records", { lp: S.lp ? "in" : "out" }),
      btn(S.ideas.clean ? "Remove the record caddy" : "Add a record caddy", { idea: "clean" }, !!S.ideas.clean),
      btn("Move", { actedit: "records" }), btn("Take it out", { takeout: "mov:records" })]];
  if (id.startsWith("sg:") || id.startsWith("id:")) {
    const sg = id.startsWith("sg:"), k = id.slice(3), nm = ((sg ? PD.sugg : PD.ideas)[k] || [k])[0], it = sg && MOV["sg_" + k];
    if (!(sg ? S.sugg : S.ideas)[k]) return null;                        // taken away: the card closes
    const firm = R.FIRM && (sg ? R.FIRM.sugg : R.FIRM.ideas || []).includes(k);   // the client's picks are the plan (the C-table too)
    const C = it && HCAT[it.swk];   // N220: swapped
    return [C ? C.n : nm, C ? hcLine(it.id, C, livWhy(it.id)) : firm ? "In your plan" : sg ? "An option, not costed" : "An idea, not costed", [
      ...(firm && MAKE_CARD[k] ? [btn("How to make it", { actmk: MAKE_CARD[k] })] : []),   // its card in Build
      ...(k === "blind" ? [btn(S.blind === "up" ? "Pull it down" : "Roll it up", { blind: S.blind === "up" ? "down" : "up" })] : []),
      ...(k === "barcase" || k === "barside" ? [btn(S.barflap ? "Close the bar" : "Open the bar", { barflap: S.barflap ? "shut" : "open" })] : []),
      ...(k === "liftcoffee" ? [btn(S.ctop ? "Put the top down" : "Lift the top", { ctop: S.ctop ? "down" : "up" })] : []),
      ...(k === "recordtable" ? [btn(S.ctop ? "Close the lid" : "Lift the lid", { ctop: S.ctop ? "down" : "up" })] : []),
      ...(k === "stairscurtain" ? [btn(S.scopen ? "Draw it across" : "Open it", { scopen: S.scopen ? "shut" : "open" })] : []),
      ...(k === "stairdrawers" ? [btn(S.sdraw ? "Push the drawers in" : "Pull the drawers out", { sdraw: S.sdraw ? "in" : "out" })] : []),
      ...(sg && !C ? (SVAR[k] || []).map(([v, n]) => btn(n, { svar: `${k}:${v}` }, svarOf(k) === v)) : []),
      ...(it && !it.fixed ? [btn("Move", { actedit: it.id }), btn("Turn", { turnit: it.id })] : []), ...(it && livSwapKind(it.id) ? [btn("Swap it", { actopen: "lswap:" + it.id })] : []),
      ...(k === "liftcoffee" || k === "recordtable" ? [btn("Move", { actedit: "coffee" })] : []),
      btn("Take it out", { takeout: k === "liftcoffee" || k === "recordtable" ? "mov:coffee" : (sg ? "sugg:" : "idea:") + k }),   // the table goes, not just its top (Room → Taken out)
      btn("Read about it", { actideas: (sg ? "sugg-" : "idea-") + k })]]; }
  if (id === "mov:pouf") return ["Storage ottoman", S.lid ? "Lid off: games in three layers, cards along one side" : "Navy velvet: games and cards inside", [
      btn(S.lid ? "Put the lid back" : "Lift the lid", { lid: S.lid ? "on" : "off" }), btn("Move", { actedit: "pouf" }), btn("Take it out", { takeout: "mov:pouf" }), btn("Read about it", { actgo: "c-room" })]];
/* N440: the three sofas, one row on each one's card (the Room panel's switch too) */
function curtOpenNow(r) { return doorOpen(HPARTS[`curtain.${r}.l`]); }   // N833: a room's curtain panels (up is open, the stack)
function screenRoll(k) {   // N535: bedroom 1's pull-down screen, from its card
  if (k !== "kopt.bed1.screen.pull" || !HPARTS.bed1_screen) return []; const up = doorOpen(HPARTS.bed1_screen);
  return [btn(up ? "Pull it down" : "Roll it up", { hroll: `bed1_screen:${up ? "down" : "up"}` })];
}
function bed2Lift(k) {   // N450: her leather bed's lid, from its card
  if (!/^kopt[.]bed2[.](door|wall)[.]bed$/.test(k)) return []; const q = `bed2_lift_${k.split(".")[2]}`, up = doorOpen(HPARTS[q]);
  return [btn(up ? "Lower the bed" : "Lift the bed", { hlift: `${q}:${up ? "down" : "up"}` })];
}
const sofaRow = () => `<div class="r3d-fin"><span class="r3d-finlab">The sofa</span><div class="r3d-finsc" role="group" aria-label="The sofa">${
  [["mine", "Yours"], ["bed", "Green sofa bed"], ["grey", "Grey corner"], ["bench", "Window bench, no sofa"]]
    .map(([v, t]) => `<button type="button" data-sofa="${v}" aria-pressed="${(S.sofa || "mine") === v}">${t}</button>`).join("")}</div></div>`;
  if (id === "mov:winbench") return ["Window bench", "100 × 40, 78 high · oak, over the radiator · in place of the sofa", [
      btn("Move", { actedit: "winbench" }), btn("From above", { view: "plan" })], null, sofaRow()];   // N745
  if (id === "mov:sofa") return ["Your sofa", "Blue corduroy, as now", [   // the swap is on its card
      btn("Move", { actedit: "sofa" }), btn("Take it out", { takeout: "mov:sofa" }), btn("From above", { view: "plan" })], null, sofaRow()];
  if (id === "mov:sofa3" || id === "mov:ott3") { const B = R.SOFABED2;   // N440: the BTM grey corner sofa bed, to try
    if (id === "mov:ott3") return ["Its storage ottoman", `${B.ott.w} × ${B.ott.d}, ${B.ott.h} high · dark grey chenille`,
      [btn(S.lid ? "Shut the lid" : "Lift the lid", { lid: S.lid ? "on" : "off" }), btn("Move", { actedit: "ott3" }), btn("Take it out", { takeout: id }),
       btn("The sofa", { actopen: "mov:sofa3" })]];
    return [B.name, S.sbed ? `Pulled out: ${B.pull.w} × ${B.pull.d} beside the side seats, at seat height` : `${B.w} × ${B.d}, ${B.h} high · seat ${B.seat_h} high, ${B.seat_d} deep · dark grey`, [
      btn(S.sbed ? "Push the bed in" : "Pull the bed out", { sbed: S.sbed ? "in" : "out" }),
      ...(S.sbed ? [btn(S.made ? "Strip the bed" : "Make up the bed", { made: S.made ? "off" : "on" })] : []),
      btn(S.gtray ? "Fold the tray away" : "Fold the tray out", { gtray: S.gtray ? "in" : "out" }),
      btn(S.lid ? "Shut the storage" : "Open the storage", { lid: S.lid ? "on" : "off" }), btn("Watch the bed open", { showopen: "grey" }),
      btn("Move", { actedit: "sofa3" }), btn("Take it out", { takeout: id }),
      btn("The listing", { actlink: B.link }), btn("From above", { view: "plan" })], null, sofaRow()]; }
  if (id === "mov:sofa2" || id === "mov:chaise2") { const B = R.SOFABED, ch = id === "mov:chaise2", up = Object.values(S.hr || {}).some(Boolean);
    /* what it does first (the bed, the headrests a row of their own, the stools), then the chaise, the show, moving it, taking it out, the listing */
    const heads = `<div class="r3d-fin">${sofaRow().slice(21, -6)}<span class="r3d-finlab">Headrests: tap one to flip it up or down</span><div class="r3d-finsc" role="group" aria-label="Headrests">${
      ["Arm seat", "Middle", "Corner", "Corner side", "Side end"].map((nm, i) => `<button type="button" data-hr="${i}" aria-pressed="${!!(S.hr && S.hr[i])}">${nm}</button>`).join("")}</div>${
      R.SOFABED_IN ? `<span class="r3d-finlab">Will it go in? ${R.SOFABED_IN}</span>` : ""}</div>`;   // its boxes through the doors (Measure's widths)
    if (ch) return ["Its storage chaise", S.lid ? "Open: the bed's bedding folded inside" : `${B.chaise.w} × ${B.chaise.d}, ${B.chaise.h} high · the lid lifts on gas struts`, [
      btn(S.lid ? "Shut the chaise" : "Open the chaise", { lid: S.lid ? "on" : "off" }), btn("Move the chaise", { actedit: "chaise2" }), btn("Take the chaise out", { takeout: id }),
      btn("The sofa bed", { actopen: "mov:sofa2" })]];
    return [B.name, S.sbed ? (S.made ? "Made up for a guest" : "Bed pulled out, level with the seats") : `${B.w} × ${B.d}, ${B.h} high · seat ${B.seat_h} high, ${B.seat_d} deep · Blade Green`, [
      btn(S.sbed ? "Push the bed in" : "Pull the bed out", { sbed: S.sbed ? "in" : "out" }),
      ...(S.sbed ? [btn(S.made ? "Strip the bed" : "Make up the bed", { made: S.made ? "off" : "on" })] : []),   // N138
      btn(up ? "Headrests down" : "Headrests up", { hrall: up ? "down" : "up" }),
      btn(S.stools ? "Push the stools in" : "Pull the stools out", { stools: S.stools ? "in" : "out" }),
      btn(S.lid ? "Shut the chaise" : "Open the chaise", { lid: S.lid ? "on" : "off" }), btn("Watch the bed open", { showopen: "bed" }),
      btn("Move", { actedit: "sofa2" }), btn("Take it out", { takeout: id }),
      btn("The listing", { actlink: "https://www.amazon.co.uk/dp/B0HDC8WYBT" }), btn("From above", { view: "plan" })], null, heads]; }
  if (id.startsWith("mov:")) { const it = MOV[id.slice(4)]; if (!it) return null; const C = HCAT[it.swk];   // N220: Move, Turn, Swap it, Take it out, as the house's
    return [C ? C.n : it.label.replace(/ \(suggested\)$/, ""), it.fixed ? "Built in: it comes off, but doesn't move" : C ? hcLine(it.id, C, livWhy(it.id)) : `${Math.round(it.w)} × ${Math.round(it.d)} cm`, [   // its size; turn or take it out from here
      btn(it.fixed ? "Take off or put back" : "Move", { actedit: it.id }), ...(it.fixed || it.lamp ? [] : [btn("Turn", { turnit: it.id })]), ...(livSwapKind(it.id) ? [btn("Swap it", { actopen: "lswap:" + it.id })] : []), btn("Take it out", { takeout: "mov:" + it.id })]]; }
  return null;
}
/* a fixture's card: on or off, turn it as a whole (15° a tap, 5° with Shift held), then one head at a time */
const actHead = { bar1: 0, bar2: 0, lamp: 0 };
function headNames(id) {
  if (id === "lamp") return ["Top (green)", "Middle (pink)", "Bottom (purple)"];
  const spec = id === "bar1" ? R.BAR1 : (bar2 && bar2.userData.spec) || R.BAR1, names = { "#a9c7ab": "Sage", "#a7d0d8": "Blue", "#e8b53f": "Mustard", "#e79c95": "Pink" };
  return spec.heads.map((h, i) => names[(h.col || "").toLowerCase()] || `Head ${i + 1}`);
}
/* (item 6's floor line): while a fixture's card is open, a line from its chosen head to where its beam lands, and a ring there */
const AIMG = { g: null, k: "" };
function clearAim() { if (AIMG.g) { scene.remove(AIMG.g); AIMG.g.traverse(o => o.geometry && o.geometry.dispose()); AIMG.g = null; AIMG.k = ""; dirty(); } }
function showAim(k) {
  clearAim(); const id = k.split(":")[0], l = (lights[id] || []).find(x => x.userData.hk === k); if (!l || !l.isSpotLight) return;
  scene.updateMatrixWorld(); const p = l.getWorldPosition(new THREE.Vector3()), dir = l.target.getWorldPosition(new THREE.Vector3()).sub(p).normalize();
  const near0 = ray.near; ray.set(p, dir); ray.near = 0.2; ray.camera = camera;   // the house's labels are sprites: a raycast needs the camera (no tap may have set it yet)
  const hit = ray.intersectObjects(scene.children, true).find(h => h.object.isMesh && shown(h.object) && h.object.material !== measMat && !clippedAt(h)); ray.near = near0;
  const end = hit ? hit.point : p.clone().addScaledVector(dir, p.y / Math.max(0.05, -dir.y)), len = end.distanceTo(p);
  const g = AIMG.g = new THREE.Group(); g.renderOrder = 998;
  const line = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, len, 6), measMat); line.position.copy(p).add(end).multiplyScalar(0.5);
  line.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir); line.renderOrder = 998; g.add(line);
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.06, 0.075, 32), measMat), nrm = hit && hit.face ? hit.face.normal.clone().transformDirection(hit.object.matrixWorld) : new THREE.Vector3(0, 1, 0);
  ring.position.copy(end).addScaledVector(nrm, 0.005); ring.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), nrm); ring.renderOrder = 998; g.add(ring);
  scene.add(g); AIMG.k = k; dirty();
}
function fixCard(id, on) {
  const d = fixDeg(id), names = headNames(id), i = Math.min(actHead[id] || 0, names.length - 1), k = `${id}:${i}`, h = headOf(k);
  requestAnimationFrame(() => { if (GS.actId) showAim(k); });                 // where this head lands
  const ci = HEAD_COLS.findIndex(c => c[0] === (h.col || null)), aim = [h.yaw ? `${h.yaw > 0 ? "right" : "left"} ${Math.abs(h.yaw)}°` : "", h.tilt ? `${h.tilt > 0 ? "up" : "down"} ${Math.abs(h.tilt)}°` : ""].filter(Boolean).join(", ");
  const st = `${on ? "On" : "Off"} · ${d ? `turned ${d}°` : "at the plan's angle"} · ${names[i]}: ${h.on === false ? "off" : `${h.lv ?? 100}%`}${aim ? `, aimed ${aim}` : ""}`;
  return [FIX_NAME[id], st, [
    btn(on ? "Turn it off" : "Turn it on", { layer: id + ":" + (on ? "off" : "on") }),
    { sep: "Turn the whole fixture" },
    btn("⟲ 15°", { fixturn: `${id}:-15` }, undefined, "sm", "Turn it 15° anticlockwise (Shift: 5°)"), btn("⟳ 15°", { fixturn: `${id}:15` }, undefined, "sm", "Turn it 15° clockwise (Shift: 5°)"),
    ...(d || Object.keys(S.head).some(x => x.startsWith(id + ":")) ? [btn("The plan's", { fixreset: id }, undefined, "sm", "Back to the plan's angle and aims")] : []),
    { sep: "Each head" },
    ...names.map((n, j) => btn(n, { headsel: `${id}:${j}` }, j === i)),
    { sep: names[i] },
    btn(h.on === false ? "On" : "Off", { headtog: k }, undefined, "sm", h.on === false ? "Switch this head on" : "Switch this head off"),
    btn("−", { headlv: `${k}:-20` }, undefined, "sm", "Dim this head"), btn("+", { headlv: `${k}:20` }, undefined, "sm", "Brighten this head"),
    btn("←", { headaim: `${k}:yaw:-10` }, undefined, "q", "Aim it left"), btn("→", { headaim: `${k}:yaw:10` }, undefined, "q", "Aim it right"),
    btn("↑", { headaim: `${k}:tilt:10` }, undefined, "q", "Aim it up"), btn("↓", { headaim: `${k}:tilt:-10` }, undefined, "q", "Aim it down"),
    btn(`Colour: ${HEAD_COLS[Math.max(0, ci)][1]}`, { headcol: k }),
    ...(id === "lamp" ? [btn("Move", { actedit: "lamp" }), btn("Take it out", { takeout: "mov:lamp" })] : [])]];
}
function fixAct(d, fine) {             // the card's fixture and head buttons; true if one was handled
  const keyOf = v => v.split(":").slice(0, 2).join(":"), edit = (k, f) => { const h = Object.assign({}, headOf(k)); f(h); if (Object.keys(h).length) S.head[k] = h; else delete S.head[k]; };
  if (d.fixturn) { const [id, st] = d.fixturn.split(":"); const step = fine ? Math.sign(+st) * 5 : +st; S.fix[id] = (((fixDeg(id) + step) % 360) + 540) % 360 - 180; if (!S.fix[id]) delete S.fix[id]; }
  else if (d.fixreset) { delete S.fix[d.fixreset]; for (const k of Object.keys(S.head)) if (k.startsWith(d.fixreset + ":")) delete S.head[k]; }
  else if (d.headsel) { const [id, i] = d.headsel.split(":"); actHead[id] = +i; renderAct(); return true; }
  else if (d.headtog) edit(d.headtog, h => { if (h.on === false) delete h.on; else h.on = false; });
  else if (d.headlv) { const k = keyOf(d.headlv), st = +d.headlv.split(":")[2]; edit(k, h => { const v = Math.max(0, Math.min(100, (h.lv ?? 100) + st)); if (v === 100) delete h.lv; else h.lv = v; if (v > 0) delete h.on; }); }
  else if (d.headaim) { const [id, i, ax, st] = d.headaim.split(":"), k = `${id}:${i}`, lim = ax === "tilt" ? 60 : 90;
    edit(k, h => { const v = Math.max(-lim, Math.min(lim, (h[ax] || 0) + (fine ? Math.sign(+st) * 5 : +st))); if (v) h[ax] = v; else delete h[ax]; }); }
  else if (d.headcol) edit(d.headcol, h => { const ci = HEAD_COLS.findIndex(c => c[0] === (h.col || null)), nx = HEAD_COLS[(Math.max(0, ci) + 1) % HEAD_COLS.length][0]; if (nx) h.col = nx; else delete h.col; });
  else return false;
  applyState(); syncButtons(); return true;
}
/* N68: every card one shape: its name, how it is now, its main tray, three buttons, then More; never past the top pills or the
   dock: it scrolls inside */
function renderAct() {
  if (GS.actId) GS.actId = hmId(GS.actId); const items = GS.actId && actItems(GS.actId);
  if (!items) { if (hmOn() && !/^dg:[^:]+$/.test(GS.actId)) { GS.actId = "dg:" + hmRoomOf(GS.actId); renderAct(); } else closeAct(); return; }
  const [title, st, bs, fields, tray, extra] = items;
  qs("#r3d-act-h").textContent = title; qs("#r3d-act-st").textContent = st;
  qsa(".r3d-actmore", act).forEach(m => m.remove()); hmHead();
  const box = qs("#r3d-acts"), foc = act.contains(document.activeElement) && document.activeElement.closest(".dg-arw") && document.activeElement.getAttribute("aria-label"); box.textContent = "";
  qsa(".r3d-actfields").forEach(m => m.remove()); qsa(".r3d-fin", act).forEach(m => m.remove());
  if (tray) { const w = document.createElement("div"); w.innerHTML = tray; box.before(w.firstElementChild); }   // a wall's colours
  if (fields) { const w = document.createElement("div"); w.className = "r3d-actfields";   // a piece's sizes, a stepper each
    const sz = /^hsize:/.test(GS.actId), lab = n => `<span class="r3d-finlab">${n}</span>`;   // N508: its size apart from its place
    const hd = f => !sz ? "" : f === "w" ? lab("Size") : f === "up" || (f === "along" && !fields.some(q => q[0] === "up")) ? lab("Place") : "";
    w.innerHTML = fields.map(([f, t, v]) => hd(f) + `<div class="fld"><span>${t}</span><span class="stp"><button type="button" data-hstep="${f}" data-by="-1" aria-label="${t}: 1 cm less">−</button>`
      + `<input type="number" inputmode="decimal" step="1" value="${v}" data-hfield="${f}" aria-label="${t} in cm"><button type="button" data-hstep="${f}" data-by="1" aria-label="${t}: 1 cm more">+</button></span></div>`).join("")
      + `<p class="note">${/^hsize:/.test(GS.actId) ? "Drag it to move, ↔ ↕ to resize. " : ""}${DS() && DS().mode === "shared" ? "Saved for you both" : "Saved on this device"}</p>`;   // N150
    box.before(w); }
  if (/^(hitem|hsize|hswap|hadd|ixp):/.test(GS.actId)) selOf(GS.actId.split(":")[1]); else if (/^ixpl:/.test(GS.actId)) ixPlaceSel(); else if (!dgSel(GS.actId)) clearSel();
  // (the approved redesign): a card shows its first three buttons; everything else sits under More (N265: ⋯)
  let shownN = 0, more = null;
  const fold = () => { if (!more) { more = document.createElement("details"); more.className = "r3d-actmore"; more.open = actMoreOpen;
    more.innerHTML = '<summary aria-label="More" title="More">⋯</summary><div class="acts"></div>'; more.addEventListener("toggle", () => { actMoreOpen = more.open; placeAct(); }); box.after(more); }
    return more.querySelector(".acts"); };
  /* N285: on a phone a card is a sheet: its first row of choices stays (up to its first swatch tray, else two chip rows); the rest of
     its tray goes under More, as do its buttons after three */
  const fin = SHEET() && !hmIs(GS.actId) && qs(".r3d-fin", act);   // N498: a Designs card keeps every spot in sight (it scrolls)
  if (fin) { const kids = [...fin.children], sw = kids.findIndex(k => k.classList.contains("r3d-fintray")), chips = kids.map((k, i) => k.classList.contains("r3d-finsc") ? i : -1).filter(i => i >= 0);
    const keep = sw >= 0 ? sw : chips.length > 1 ? chips[1] : kids.length, rest = kids.slice(keep + 1).filter(k => !k.classList.contains("r3d-finpic"));
    if (rest.length) { const w = document.createElement("div"); w.className = "r3d-fin"; w.append(...rest); fold().before(w); } }
  if (extra) { const w = document.createElement("div"); w.innerHTML = extra; fold().before(w.firstElementChild); }
  for (const b of bs) {   // ‹ › (class q) are small and never take one of the three: a card's own buttons stay in sight
    const into = shownN >= 3 ? fold() : box;
    if (b.sep) { const h = document.createElement("span"); h.className = "r3d-actsep"; h.textContent = b.sep; into.appendChild(h); continue; }
    if (b.cls !== "q") shownN++;
    const el = document.createElement("button"); el.type = "button"; el.textContent = b.label;
    for (const [k, v] of Object.entries(b.attrs)) el.dataset[k] = v;
    if (b.cls) el.className = b.cls; if (b.aria) { el.setAttribute("aria-label", b.aria); el.title = b.aria; }
    if (b.on !== undefined) el.setAttribute("aria-pressed", String(!!b.on));
    into.appendChild(el);
  }
  if (more && !fold().children.length) fold().remove();
  qsa(".acts", act).forEach(a => { a.style.maxHeight = "none"; a.style.overflowY = "visible"; });   // the card scrolls as one, not a box in it
  placeAct(); hmScroll(GS.actId); if (foc) qs(`.dg-arw[aria-label="${foc}"]`, act)?.focus({ preventScroll: true });
}
const SHEET = () => matchMedia("(max-width: 899px)").matches;   // a phone's card is a sheet over the dock (room3d_page.py)
function placeAct() {
  if (!actXY || act.hidden) return;
  act.style.maxHeight = ""; act.style.overflowY = "";
  const sr = stage.getBoundingClientRect(), sw = stage.clientWidth, sh = stage.clientHeight, sheet = SHEET();
  let top0 = 12;   // clear of the brand, Plan · Build · Buy and the view's pills
  for (const el of document.querySelectorAll(".brand, .r3d-gear, .hnav, .r3d-mini")) { const r = el.getBoundingClientRect(); if (r.height && r.top - sr.top < sh / 3) top0 = Math.max(top0, r.bottom - sr.top + 8); }
  const fit = room => { if (act.offsetHeight > room) { const cs = getComputedStyle(act); act.style.maxHeight = Math.max(160, room - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom)) + "px"; act.style.overflowY = "auto"; } };
  if (sheet) { const room = act.getBoundingClientRect().bottom - sr.top - top0;   // N285: peek (half the screen) till More or a drag up opens it full
    fit(actMoreOpen || act.classList.contains("full") ? room : Math.min(room,
      act.classList.contains("low") ? (hmOn() ? 196 : 150)   // N497: low, the title and what's chosen; N1001: a list is taller
        : Math.round(sh * (/^(dg|ups):[^:]+$/.test(GS.actId || "") ? 0.62 : 0.5)))); return; }
  fit(sh - 90 - top0);
  if (menuPut(act)) return;   // N485: put somewhere by a drag, it stays there
  const pw = act.offsetWidth || 300, ph = act.offsetHeight || 200;
  if (hmIs(GS.actId)) { act.classList.remove("beside", "onright", "above"); act.classList.add("docked");
    act.style.left = (sw - pw - 16) + "px"; act.style.top = top0 + "px"; return; }   // N801: always the same place
  act.classList.remove("beside", "onright");
  /* N146: beside its piece (its right, else its left), the arrow at it; under or over the tap only when the piece fills the width */
  const tg = actTarget();
  if (tg) { const b = new THREE.Box3().setFromObject(tg);
    if (!b.isEmpty()) { let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, behind = false;
      for (let i = 0; i < 8; i++) { const v = new THREE.Vector3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).project(camera);
        if (v.z > 1) behind = true; const x = (v.x + 1) / 2 * sw, y = (1 - v.y) / 2 * sh; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
      x0 = Math.max(0, x0); x1 = Math.min(sw, x1);
      const gap = 20, onR = x1 + gap + pw <= sw - 12, onL = x0 - gap - pw >= 12;
      if (!behind && (onR || onL)) {
        const lft = onR ? x1 + gap : x0 - gap - pw, cy = Math.max(Math.max(y0, top0), Math.min(Math.min(y1, sh - 90), actXY[1]));
        const tp = Math.max(top0, Math.min(sh - 90 - ph, cy - ph / 2));
        act.style.left = lft + "px"; act.style.top = tp + "px"; act.style.setProperty("--ay", Math.max(22, Math.min(ph - 22, cy - tp)) + "px");
        act.classList.add("beside"); act.classList.toggle("onright", onR); act.classList.remove("above"); return; } } }
  act.classList.toggle("docked", !!actXY.dock);
  if (actXY.dock) {   // N496: bottom right, the middle of the view clear
    act.style.left = (sw - pw - 16) + "px"; act.style.top = Math.max(top0, sh - 96 - ph) + "px"; act.classList.remove("above"); return; }
  const left = Math.max(12, Math.min(sw - pw - 12, actXY[0] - pw / 2));
  const below = actXY[1] + 22 + ph < sh - 90, top = Math.max(top0, Math.min(sh - 90 - ph, below ? actXY[1] + 22 : actXY[1] - ph - 22));
  act.style.left = left + "px"; act.style.top = top + "px"; act.style.setProperty("--ax", (actXY[0] - left) + "px");
  act.classList.toggle("above", !below);
}
addEventListener("resize", () => { if (GS.actId) placeAct(); });
function actTarget() {   // what the open card is for, as drawn (null: a wall, a room, the house)
  const [k, id] = String(GS.actId || "").split(":"), G_ = k === "sugg" ? SUGG_G[id] : k === "idea" ? IDEA_G[id] : null;
  if (k === "mov" && MOV[id]) return MOV[id].pivot;
  if (G_) return G_.pivot || (G_.isObject3D ? G_ : null);
  if (/^(hitem|hsize|hswap|hadd|ixp)$/.test(k) && SEL.g) return SEL.g;
  return null;
}
/* N146: on a phone the card is a sheet over the dock; a swipe down closes it */
{ let sw0 = null, sx0 = null;   // N1000: sx0, a swipe across: the next choice, or the one before
  act.addEventListener("touchstart", e => { if (!matchMedia("(max-width: 899px)").matches || e.touches.length !== 1) { sw0 = null; return; }
    sw0 = act.scrollTop <= 0 || e.touches[0].clientY - act.getBoundingClientRect().top < 48 ? { y: e.touches[0].clientY, dy: 0 } : null;
    sx0 = e.target.closest(".r3d-finsc, .r3d-fintray, .hm-row, input") ? null : [e.touches[0].clientX, e.touches[0].clientY]; }, { passive: true });
  act.addEventListener("touchmove", e => { if (!sw0) return; sw0.dy = e.touches[0].clientY - sw0.y;
    if (sw0.dy > 8) { act.style.transform = `translateY(${sw0.dy}px)`; act.style.transition = "none"; } }, { passive: true });
  act.addEventListener("touchend", e => { const t = e.changedTouches[0], s = sx0; sx0 = null; if (!s || !t) return; const dx = t.clientX - s[0];
    if (Math.abs(dx) < 50 || Math.abs(dx) < 2 * Math.abs(t.clientY - s[1])) return;
    const b = qs(`[aria-label="${dx < 0 ? "The next one" : "The one before"}"]`, act); if (b) { sw0 = null; act.style.transform = act.style.transition = ""; b.click(); } }, { passive: true });
  const end = () => { if (!sw0) return; const dy = sw0.dy; sw0 = null; act.style.transition = ""; act.style.transform = "";
    const c = act.classList;   // N497: three heights, low · half · full; up a step, down a step, down from low closes
    if (dy < -40 && c.contains("low")) { c.remove("low"); placeAct(); }
    else if (dy < -40 && !c.contains("full")) { c.add("full"); placeAct(); }   // N285: up, the whole card
    else if (dy > 70 && c.contains("full") && !actMoreOpen) { c.remove("full"); placeAct(); }   // down, back to its peek
    else if (dy > 70 && !c.contains("low") && !actMoreOpen) { c.add("low"); placeAct(); }
    else if (dy > 70) closeAct(); };
  document.addEventListener("click", e => {   // N497: a pick on a phone drops the sheet low; N502: in capture, before the cards' router stops it
    if (!matchMedia("(max-width: 899px)").matches || !act.contains(e.target) || !e.target.closest(".r3d-fintray button")) return;
    // N1005: a colour or a rug; a step, a list or a piece's card keeps its height
    setTimeout(() => { if (act.hidden || !hmOn()) return; act.classList.remove("full"); act.classList.add("low"); placeAct();
      const p = qs('.r3d-fintray [aria-pressed="true"]', act), h = qs("#r3d-hm");   // what was picked, in sight
      if (p) act.scrollTop += p.getBoundingClientRect().top - act.getBoundingClientRect().top - (h ? h.offsetHeight : 0) - 8; }); }, true);
  act.addEventListener("touchend", end); act.addEventListener("touchcancel", end); }
let actMoreOpen = false;
function openAct(id, xy) {
  if (popId) closePop(); clearAim(); if (!/^ix:/.test(id)) GS.hmFrom = null;   // N1002: a tap in the room: no way back to the menu on its card
  if (String(id).split(":").slice(0, 2).join(":") !== String(GS.actId || "").split(":").slice(0, 2).join(":")) { actMoreOpen = false; act.classList.remove("full", "low"); }   // a new card opens folded (N285: at its peek)
  GS.actId = id; actXY = xy || (hmIs(hmId(id)) ? dockMid() : xy); act.hidden = false; actAt = performance.now(); root.classList.add("actopen"); renderAct();   // (the figure steps aside on a phone)
  if (!act.hidden) { const f = qs("#r3d-acts button"); if (f) f.focus({ preventScroll: true }); }
}
const DBL_MS = +(window.__r3dDblMs || 380);   // a double-tap's two taps within this (a test rig whose touches wait on slow frames can widen it)
let tapT = 0, actAt = 0;   // tapT, a click's card waiting out a double-click; when the card opened: a phone's click from the same tap lands on it (a sheet at the foot) and mustn't press its button
function actLeave() { if (!hmOn()) closeAct(); }   // N801: you went somewhere: a piece's card shuts, the house menu comes with you (hmSync)
function closeAct() { GS.actId = GS.hmFrom = null; GS.dgAt = null; GS.hmAll = false; hmLiv("");
  root.classList.remove("actopen"); if (act) { act.hidden = true; act.classList.remove("full", "low"); } clearAim(); clearSel(); }
if (act) {
  act.addEventListener("pointerdown", e => {   // the second tap of a double-tap that lands on the card the first one opened: still a double-tap
    // a mouse's too (a double-click's second click pressed the card's button under it: the bed's "See it from above", a floor's colour)
    if (!lastTap || e.timeStamp - lastTap.t > (e.pointerType === "mouse" ? 650 : DBL_MS) || Math.hypot(e.clientX - lastTap.x, e.clientY - lastTap.y) > 30) return;
    lastTap = null; e.preventDefault(); e.stopPropagation(); closeAct(); actAt = performance.now(); floorHop(e);
  }, true);
  act.addEventListener("click", e => {
    if (performance.now() - actAt < 350) { e.preventDefault(); e.stopPropagation(); return; }   // the tap that opened it, not a press
    const b = e.target.closest("button"); if (!b) return;
    if (b.classList.contains("x")) { closeAct(); return; }
    const d = b.dataset;
    if (d.actgo) { closeAct(); window.dispatchEvent(new CustomEvent("demma-open", { detail: { sheet: "plan", chapter: d.actgo } })); return; }
    if (d.actmk) { closeAct(); window.dispatchEvent(new CustomEvent("demma-open", { detail: { sheet: "build", mk: d.actmk } })); return; }
    if (d.actideas) { closeAct(); window.dispatchEvent(new CustomEvent("demma-open", { detail: { sheet: "ideas", item: d.actideas } })); return; }
    if (d.actedit) { const id = d.actedit; closeAct(); setEdit(true); select(id); return; }
    if (d.actlink) { window.open(d.actlink, "_blank", "noopener"); return; }                              // the listing
    if (fixAct(d, e.shiftKey)) return;                                   // a fixture's turn, its heads
    if (d.optcyc) { const [pl, ix] = d.optcyc.split(":"), L = placeOpts(pl), i = ((+ix % L.length) + L.length) % L.length, [g, it] = L[i];
      if (!optOn(it)) optPick(g.k, it.v); GS.actId = `opt:${pl}:${i}`; renderAct(); return; }
    if (d.optkeep) { closeAct(); return; }
    if (d.updone && GS.actId && GS.actId.startsWith("ups:")) { const D = upDone(), k = GS.actId.slice(4) + "|" + decodeURIComponent(d.updone);
      if (D[k] === "b") D[k] = 1; else if (D[k]) delete D[k]; else D[k] = "b";   // N340: planned, bought, done, planned
      store.set(UPK, D); renderAct(); return; }
    if (d.upsall) { closeAct(); window.dispatchEvent(new CustomEvent("demma-open", { detail: { sheet: "plan" } })); const u = document.getElementById("ups"); if (u) { u.open = true; setTimeout(() => u.scrollIntoView({ block: "start" }), 80); } return; }
    if (d.actopen) { GS.actId = d.actopen; renderAct(); if (d.actopen.startsWith("hsize:") && !SHEET()) { const f = qs(".r3d-actfields input"); if (f) f.focus({ preventScroll: true }); } return; }
    if (d.hstep && GS.actId) { const k = GS.actId.split(":")[1], f = d.hstep, v = clampF(f, cmR(pieceNow(k)[f] + +d.by)), inp = qs(`.r3d-actfields [data-hfield="${f}"]`);
      if (inp) inp.value = v; setPiece(k, f, v); return; }
    if (d.hadd && TAPAT) { const r = R.HOUSE3.rooms[d.hadd], id = "add." + Math.random().toString(36).slice(2, 10), ds = DS(); if (!r || !ds) return;   // N7
      const y = cmR(Math.max(r[4], Math.min(r[4] + 5, TAPAT[1]))), [x, z] = addSpot(d.hadd, HCAT_ADD[0], TAPAT[0], TAPAT[2], y);   // N218: back to a wall, where it fits
      ds.put("edits", id + "~add", { item: id, field: "add", value: HCAT_ADD[0], room: d.hadd, x: cmR(x), z: cmR(z), y }).catch(() => toast("That didn't save: try again"));
      GS.actId = "hadd:" + id; renderAct(); return; }
    if (d.hownadd && TAPAT) { const rm = d.hownadd, r = R.HOUSE3.rooms[rm], id = "add." + Math.random().toString(36).slice(2, 10), ds = DS(); if (!r || !ds) return;   // N219: her own, where it fits
      const v = hcOwn(ownVal("chest", "oak", 80, 45, 80, "")), y = cmR(Math.max(r[4], Math.min(r[4] + 5, TAPAT[1]))), [x, z] = addSpot(rm, v, TAPAT[0], TAPAT[2], y);
      ds.put("edits", id + "~add", { item: id, field: "add", value: v, room: rm, x: cmR(x), z: cmR(z), y }).catch(() => toast("That didn't save: try again"));
      GS.actId = "hadd:" + id; renderAct(); return; }
    if ((d.hownl || d.hownm) && GS.actId && GS.actId.startsWith("hadd:")) { ownPut(GS.actId.slice(5), d.hownl ? { look: d.hownl } : { m: d.hownm }).then(() => { if (GS.actId) renderAct(); }); return; }
    if (d.lswapgo) { const [k, x] = d.lswapgo.split(":"), kind = livSwapKind(k); if (!kind) return;   // N220: the living room's
      const L = [null, ...hcOf(kind)]; livSwap(k, L[((+x % L.length) + L.length) % L.length]); if (GS.actId) renderAct(); return; }
    if (d.hswapgo || d.haddgo || d.hcatk) { const [k, x] = (d.hswapgo || d.haddgo || d.hcatk).split(":"), it = HIT(k), ds = DS(); if (!it || !ds) return;
      if (d.hswapgo) { const L = [null, ...hcOf(swapKind(k))], v = L[((+x % L.length) + L.length) % L.length];   // N217: the new piece at its own size, where the old one stood
        Promise.all(["w", "h", "along"].filter(f => ds.rows("edits")[`${k}~${f}`]).map(f => ds.del("edits", `${k}~${f}`))).then(() => setPiece(k, "swap", v)).then(() => { if (GS.actId) renderAct(); }); return; }
      if (it.look) { const L = plantKeys(); plantSet(it.look, L[((+x % L.length) + L.length) % L.length]); renderAct(); return; }
      const row = ds.rows("edits")[k + "~add"], L = row && hcAddOf(HCAT[row.value].k), v = d.haddgo ? L && L[((+x % L.length) + L.length) % L.length] : hcAddOf(x)[0]; if (!row || !v) return;
      const [nx, nz] = addSpot(row.room, v, +row.x, +row.z, +row.y, k);   // N218: the new piece's own spot, nearest the last
      ds.put("edits", k + "~add", Object.assign({}, row, { value: v, x: cmR(nx), z: cmR(nz) })).then(() => { if (GS.actId) renderAct(); }); return; }
    if (d.finidea != null && onFin(GS.actId || "")) { ideaSet(GS.actId.split(":")[1], d.finidea); renderAct(); return; }   // N212
    if (d.hideago) { const [k, x] = d.hideago.split(":"), it = HIT(k), I = it && IDEAS().find(i => i.id === it.idea); if (!I) return;   // N242: the plan's idea or a shop's
      const L = [null, ...(I.o || []).map(r => r[0])]; ideaChoose(it.look, I.id, L[((+x % L.length) + L.length) % L.length]); GS.actId = `hitem:idea.${I.id}.0`; renderAct(); return; }
    if (d.hidea) { const [r, q] = d.hidea.split(":"); closeAct(); if (ideaOn(r).includes(q)) ideaSet(r, q); return; }
    if (d.finplant != null && onFin(GS.actId || "")) { plantSet(GS.actId.split(":")[1], d.finplant || null); renderAct(); return; }   // N5
    if (d.hremove && HIT(d.hremove) && HIT(d.hremove).look) { const r = HIT(d.hremove).look; closeAct(); plantSet(r, null); return; }
    if (d.hremove && HIT(d.hremove) && HIT(d.hremove).add) { const k = d.hremove, ds = DS(); closeAct();   // an added piece: its rows go
      Promise.all(Object.entries(ds.rows("edits")).filter(([, v]) => v && v.item === k).map(([rid]) => ds.del("edits", rid))).then(() => toast("Removed")); return; }
    if (d.hremove) { const k = d.hremove; closeAct(); setPiece(k, "removed", true).then(() => toast(`${HIT(k).n} taken out`, { hputback: k })); return; }   // Put back on the toast (Measure's Changed list too)
    if (d.hturn) { setPiece(d.hturn, "turn", (pieceNow(d.hturn).turn + 1) % 4); return; }   // a quarter turn each press
    if (d.hreset) { const k = d.hreset, ds = DS(); if (!ds) return;
      Promise.all(Object.entries(ds.rows("edits")).filter(([, v]) => v && v.item === k && v.field !== "add").map(([rid]) => ds.del("edits", rid))).then(() => { if (GS.actId) renderAct(); }); return; }
    if (d.nowp) { S.nowp = ((S.nowp || 0) + +d.nowp + NOWP.length) % NOWP.length; applyNow(); store.set(KEY, S); renderAct(); return; }
    if (d.nowpic) { pickNowPic(); return; }
    if (d.measure) { if (d.measure === "done") { endMeasure(); closeAct(); } else { clearMeasure(); renderAct(); } return; }
    if (d.view) setTimeout(closeAct, 0);                     // the room flies there; the card has done its job
  });
  const ownIn = (e, now) => { const el = e.target, f = el.dataset && el.dataset.hown; if (!f || !GS.actId || !GS.actId.startsWith("hadd:")) return;   // N219: her piece's name or size, kept once you pause
    const v = f === "n" ? ownName(el.value) : parseFloat(el.value); if (f !== "n" && !(v >= 1 && v <= 400)) return;
    clearTimeout(sizeT); sizeT = setTimeout(() => ownPut(GS.actId.slice(5), { [f]: f === "n" ? v : cmR(v) }).then(() => { if (now && GS.actId) renderAct(); }), now ? 0 : 450); };
  act.addEventListener("input", e => ownIn(e, false)); act.addEventListener("change", e => ownIn(e, true));
  act.addEventListener("input", e => { const el = e.target; if (!el.dataset || !el.dataset.hfield || !GS.actId) return;   // a typed size, kept once you pause
    const k = GS.actId.split(":")[1], f = el.dataset.hfield, v = parseFloat(el.value); if (!isFinite(v)) return;
    clearTimeout(sizeT); sizeT = setTimeout(() => setPiece(k, f, clampF(f, cmR(v))), 450); });
  let lastPtr = "mouse";
  canvas.addEventListener("pointerdown", e => { lastPtr = e.pointerType; }, true);
  canvas.addEventListener("dblclick", e => { if (S.edit || MEAS.on || lastPtr !== "mouse") return; clearTimeout(tapT); e.preventDefault(); floorHop(e); });   // on a PC, a double-click stands you there (a phone's double-tap is the pointerup's: iOS can send a dblclick too)
  canvas.addEventListener("pointerdown", e => { tapDown = (S.edit || e.button > 0) ? null : [e.clientX, e.clientY, e.timeStamp];
    if (GS.actId) { actLeave(); if (hmOn() && SHEET()) { act.classList.remove("full"); act.classList.add("low"); placeAct(); } } });   // the touch's own time, so a slow frame between down and up can't turn a tap into a long press
  canvas.addEventListener("pointerup", e => {
    const t = tapDown; tapDown = null;
    if (!t || S.edit || Math.hypot(e.clientX - t[0], e.clientY - t[1]) > 6 || e.timeStamp - t[2] > Math.max(600, DBL_MS)) return;
    if (MEAS.on) { measureTap(e); return; }                                   // measure in 3D
    const now = e.timeStamp, dbl = lastTap && now - lastTap.t < DBL_MS && Math.hypot(e.clientX - lastTap.x, e.clientY - lastTap.y) < 30;
    lastTap = dbl ? null : { t: now, x: e.clientX, y: e.clientY };
    const mouse = e.pointerType === "mouse"; clearTimeout(tapT);
    if (dbl && (mouse || floorHop(e))) return;                               // a double-tap on the floor flies you there (a mouse's double-click: dblclick)
    let id = pickItem(e); if (!id) return;
    const r = stage.getBoundingClientRect(), xy = [e.clientX - r.left, e.clientY - r.top];
    const go = () => {
      if (id.startsWith("hdoor:")) swingDoor(id.slice(6), !doorOpen(HPARTS[id.slice(6)]));   // a tap opens or shuts it, its card says which
      if (tryOpts) { const pl = placeOf(id); if (pl) id = `opt:${pl}:${placeIx(pl, id)}`; }           // Try options: what else could go here
      openAct(id, xy); if (mouse) actAt = 0; };   // only a finger's tap sends its click onto the card
    /* a click's card waits out a double-click, so a double-click walks you there and opens nothing */
    if (mouse) tapT = setTimeout(go, DBL_MS); else go();
  });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && GS.actId) closeAct(); });
}
/* N219: her own piece's row, changed (its look, colour, size or name), standing back where it fits nearest where it was */
async function ownPut(k, patch) {
  const ds = DS(), row = ds && ds.rows("edits")[k + "~add"]; if (!row || !hcOwn(row.value)) return;
  const o = Object.assign(ownOf(row.value), patch), v = hcOwn(ownVal(o.look, o.m, o.w, o.d, o.h, o.n)); if (!v || v === row.value) return;
  const [x, z] = addSpot(row.room, v, +row.x, +row.z, +row.y, k);
  try { await ds.put("edits", k + "~add", Object.assign({}, row, { value: v, x: cmR(x), z: cmR(z) })); } catch (e) { toast("That didn't save: try again"); }
}
function setAbove(show) {   // the floor above (the stairwell's upper walls) hides in the views from above
  const hs = houseG && (houseG.visible || !!R.HOUSE3 && S.view === "livstand");   // N301: in the living room the house is drawn round it (applyFloors), so its own stairwell, not the green box at the top of the flight                                         // in the house the house's own stairwell stands there (the
  scene.traverse(o => { if (o.name === "above") o.visible = show && !hs; });   // living room's green upper wall showed through the landing)
  if (view) view.visible = show && !roomOut();   // N685: and not over the real outside (jumping to a room put it back)
  // the plain sky only from inside (from above it read as a pale slab)
}
/* the garden picture in every view, from above too */

