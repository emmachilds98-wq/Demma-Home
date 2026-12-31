/* N801 (Emma, 29 Dec 2026: "a consolidated menu that has top tabs for room or area ... it enables ability to access all places from one
   menu, switching tabs should drag you to the room"): the house menu. It is the cards' own box (#r3d-act) with a head on it: a tab a room,
   then the room's Designs, Walls, Floor, Lights and Changes. The dock's Rooms opens it on the room you're in; a tab takes you there; walking
   into another room moves it to that tab. Which card it shows is GS.actId as ever, so picks, undo, Send and links are untouched:
   dg:<room> a room's Designs by part, dg:<room>:<key> one of its groups (a KOPT slot, or cook, hob, fridge, rug, plant, ideas), and the
   surfaces' (fin:), lights' (hlit:), windows' (win:) and changes' (ups:, hout:) cards. Function declarations: brandPlace calls hmSync early */
const HM_FLOORS = [["Outside", ["outside"]], ["Ground floor", ["living", "hall", "garage"]],
  ["Lower floor", ["kitchen", "lower_store", "kitchen_cupboard", "wc", "lower_landing"]],
  ["First floor", ["landing", "master", "bed2", "bed3", "bathroom"]]];
const HM_NAME = { outside: "Outside", living: "Living room", lower_store: "Larder", kitchen_cupboard: "Cupboard", lower_landing: "Lower landing", bed3: "Office" };   // N900: her names
const HM_SECS = [["dg", "Designs"], ["walls", "Walls"], ["floor", "Floor"], ["lights", "Lights"], ["ups", "Changes"]];
const hmName = r => HM_NAME[r] || roomName(r);
function hmHas(r) { return r === "outside" || r === LIVR || !!((R.HOUSE3 || {}).rooms || {})[r]; }
function hmIs(id) { return !!R.HOUSE3 && /^(dg|fin|win|hlit|ups|hout):/.test(id || ""); }
function hmOn() { return !!act && !act.hidden && hmIs(GS.actId); }
function hmRoomOf(id) { return String(id || "").split(":")[1]; }
function hmId(id) {   // the old room and Designs cards' ids are the menu's
  const [k, r, n] = String(id || "").split(":"); if (k === "here" || (k === "fin" && n === "199")) return "dg:" + r;
  if (k !== "fin" || +n < 100) return id;
  return +n === 104 ? "dg:lower_store" : +n === 190 ? "dg:kitchen_cupboard" : "dg:" + r;
}
function hmSec(id) {   // which of the five a card belongs to
  const [k, , n] = String(id || "").split(":");
  if (k === "ups" || k === "hout") return "ups"; if (k === "hlit") return "lights"; if (k !== "fin") return "dg";
  return n === "5" ? "floor" : ["20", "90", "92", "95"].includes(n) || hmRoomOf(id) === "outside" ? "dg" : "walls";
}
function hmSecs(r) { return HM_SECS.filter(([k]) => r === "outside" ? k === "dg" || k === "ups" : true); }
function hmCard(r, sec) {
  if (!hmSecs(r).some(([k]) => k === sec)) sec = "dg";
  return { dg: "dg:" + r, walls: `fin:${r}:0`, floor: `fin:${r}:5`, lights: "hlit:" + r, ups: "ups:" + r }[sec];
}
function hmWhere() {   // the tab for where you are (the stairs down are the lower landing's), or null: a floor from above, a cupboard with no tab
  const r = document.body.classList.contains("hv") ? dockRoom() || (S.view === "house" ? "outside" : null) : LIVR;
  return r === "lower_stairs" ? "lower_landing" : HM_FLOORS.some(([, L]) => L.includes(r)) ? r : null;
}
function hmSync() {   // where you are changed: the menu to its tab, the section kept; a tab's own journey is left to finish
  const r = hmWhere(); if (GS.hmTo) { if (r !== GS.hmTo && performance.now() - GS.hmToT < 9000) return; GS.hmTo = null; GS.hmAt = r; return; }
  if (r === GS.hmAt) return; GS.hmAt = r; if (!r || !hmOn()) return;
  clearTimeout(GS.hmT); GS.hmT = setTimeout(() => {   // in it a quarter of a second first: a doorway doesn't flicker it
    if (hmOn() && GS.hmAt === r && !GS.hmTo && hmRoomOf(GS.actId) !== r) { GS.actId = hmCard(r, hmSec(GS.actId)); renderAct(); } }, 250);
}
function hmOpen() { if (hmOn()) { closeAct(); return; } if (window.DemmaTools && DemmaTools.isOpen()) DemmaTools.close();
  const r = hmWhere(); if (!r || r === "outside") GS.hmAll = true; if (r && r !== LIVR && r !== "outside") dockAt(r); openAct("dg:" + (r || "outside"), dockMid()); }
function hmGo(r) {   // a tab: its card at once, and you taken there (its shaders built first: goRoom)
  GS.hmAll = false; GS.actId = hmCard(r, hmSec(GS.actId)); const there = r === hmWhere();
  if (!there) { GS.hmTo = r; GS.hmToT = performance.now(); }
  act.classList.remove("low"); renderAct(); if (there) return;
  if (r === "outside") { wholeRoom(); return; }
  if (ROOM_VIEW[r]) { goRoom(ROOM_VIEW[r]); return; }
  const b = R.HOUSE3.rooms[r]; readyThen(WALK_VIEW[r], () => { if (GS.hmTo === r) goStand((b[0] + b[1]) / 2, b[4], (b[2] + b[3]) / 2, null, 1100); });
}
function hmParts(r) {   // N805: the surfaces Walls holds, a chip each
  const sl = (((R.HOUSE3 || {}).finish_areas || {})[r] || {}).slope; return [["0", "Walls"], ["4", "Ceiling"], ["17", "Woodwork"], ...(sl ? [["29", "Slopes"]] : [])];
}
function hmHead() {   // the head on the cards' box, or none for a piece's own card
  const on = hmIs(GS.actId); act.classList.toggle("hm", on); hmBackTo(on); let h = qs("#r3d-hm"); if (h) h.hidden = !on; hmLiv(on ? GS.actId : "");
  if (!on) return; const tt = qs("#r3d-toast.tips"); if (tt) tt.hidden = true;   // N904: the first-room tips never over the menu
  if (GS.hmSeen !== GS.actId) { GS.hmSeen = GS.actId; requestAnimationFrame(hmPicked); }
  const r = hmRoomOf(GS.actId), sec = hmSec(GS.actId), parts = sec === "walls" ? hmParts(r) : [],
    sub = GS.actId !== hmCard(r, sec) && !parts.some(([k]) => GS.actId === `fin:${r}:${k}`), flt = sec === "dg" && !sub && dgFilters(r);
  GS.hmFrom = GS.actId;
  if (!h) { h = document.createElement("div"); h.id = "r3d-hm"; h.className = "hm-head"; act.querySelector(".grab").after(h);
    h.innerHTML = `<div class="hm-tabs"><button type="button" class="hm-all" data-hmall="1" aria-label="All rooms" title="All rooms"><span class="ms" aria-hidden="true">grid_view</span></button>`
      + `<div class="hm-row" role="group" aria-label="Rooms">${HM_FLOORS.map(([f, L]) => `<span class="hm-fl">${f}</span>`
        + L.filter(hmHas).map(q => `<button type="button" data-hmroom="${q}">${hmName(q)}</button>`).join("")).join("")}</div>`
      + `<button type="button" class="x" aria-label="Close"><span class="ms" aria-hidden="true">close</span></button></div><div class="hm-secs" role="group"></div><div class="hm-parts r3d-finsc" role="group" aria-label="Which part"></div>`;
    qs(".hm-row", h).addEventListener("wheel", e => { if (e.deltaY && !GS.hmAll) { e.currentTarget.scrollLeft += e.deltaY; e.preventDefault(); } }, { passive: false }); }
  h.classList.toggle("all", !!GS.hmAll); qs(".hm-all", h).setAttribute("aria-expanded", String(!!GS.hmAll));
  const n = roomUps(r).length, was = h.dataset.r;
  qsa("[data-hmroom]", h).forEach(b => b.setAttribute("aria-pressed", String(b.dataset.hmroom === r)));
  const s = qs(".hm-secs", h); s.setAttribute("aria-label", hmName(r));
  const html = hmSecs(r).map(([k, t]) => `<button type="button" data-hmsec="${k}" aria-pressed="${k === sec}">${t}${k === "ups" && n ? `<b>${n}</b>` : ""}</button>`).join("");
  if (s.dataset.h !== html) { const f = s.contains(document.activeElement) && document.activeElement.dataset.hmsec;
    s.innerHTML = html; s.dataset.h = html; if (f) qs(`[data-hmsec="${f}"]`, s)?.focus(); }
  const pt = qs(".hm-parts", h); pt.hidden = !parts.length && !flt; pt.setAttribute("aria-label", flt ? "Which designs" : "Which part");
  const fl = flt && flt.map(([k, t]) => `<button type="button" data-hmf="${k}" aria-pressed="${dgF() === k}">${t}</button>`).join("");
  pt.innerHTML = fl || parts.map(([k, t]) => `<button type="button" data-hmpart="${k}" aria-pressed="${GS.actId === `fin:${r}:${k}`}">${t}</button>`).join("");
  let b = null;   // one of a section's own cards: back to it, by its name
  act.classList.toggle("sub", sub);
  if (sub) { b = document.createElement("button"); b.type = "button"; b.className = "hm-back"; b.dataset.actopen = hmCard(r, sec);
    b.innerHTML = `<span class="ms" aria-hidden="true">chevron_left</span>${HM_SECS.find(([k]) => k === sec)[1]}`; qs("#r3d-act-h").before(b); }
  if (was !== r || GS.hmAll) { h.dataset.r = r; const t = qs(`[data-hmroom="${r}"]`, h), w = qs(".hm-row", h);
    if (t && !GS.hmAll) w.scrollLeft = t.offsetLeft - w.offsetLeft - (w.clientWidth - t.offsetWidth) / 2; }
}
function hmBackTo(on) {   // N1002: a piece's own card opened from the menu goes back to where it was opened
  const b = qs(".hm-back", act), from = GS.hmFrom; if (b) b.remove(); if (on) return; act.classList.remove("sub");
  if (!from || !/^(hitem|hsize|hadd|hswap|ix|ixp|ixpl):/.test(GS.actId || "")) return; act.classList.add("sub");
  const e = document.createElement("button"), list = /^dg:[^:]+$/.test(from); e.type = "button"; e.className = "hm-back"; e.dataset.actopen = from;
  e.innerHTML = `<span class="ms" aria-hidden="true">chevron_left</span>${list && dgF() === "mine" ? "In the room" : "Designs"}`; qs("#r3d-act-h").before(e);
}
function hmPicked() {   // N905: a card just opened: each row of choices scrolled so what's picked is in sight (it was off the edge on a phone)
  for (const row of qsa(".r3d-fintray, .r3d-finsc", act)) { const p = row.querySelector('[aria-pressed="true"]'); if (!p || row.scrollWidth <= row.clientWidth + 2) continue;
    const a = row.getBoundingClientRect(), b = p.getBoundingClientRect(); if (b.left >= a.left && b.right <= a.right) continue;
    row.scrollLeft += b.left - a.left - (a.width - b.width) / 2; }
}
function hmLiv(id) {   // N806: the living room's own panel, or its lights from View, shown in its tab while that's open; each back in its place after
  const want = id === "dg:" + LIVR ? "#r3d-dp-room" : id === "hlit:" + LIVR ? ".r3d-livlights" : ""; if ((GS.hmLivAt || "") === want) return;
  let h = qs("#r3d-hm-liv"); if (!h) { h = document.createElement("div"); h.id = "r3d-hm-liv"; h.className = "r3d-ui"; act.append(h); }
  for (const [n, at, hid] of GS.hmOut || []) { at.replaceWith(n); n.hidden = hid; }
  GS.hmOut = want ? qsa(want).map(n => { const at = document.createComment("hm"), hid = n.hidden; n.replaceWith(at); h.append(n); n.hidden = false; return [n, at, hid]; }) : [];
  GS.hmLivAt = want; h.hidden = !want;
}
function hmScroll(id) {   // a new card from its top, a section where you left it
  if (GS.hmLast === id) return; const L = GS.hmTops || (GS.hmTops = {}); if (GS.hmLast) L[GS.hmLast] = GS.hmTop || 0;
  GS.hmLast = id; const n = String(id).split(":").length; act.scrollTop = n < 3 ? L[id] || 0 : 0; GS.hmTop = act.scrollTop;
}
const HM_BTNS = ["hmroom", "hmsec", "hmall", "hmpart", "dgplan", "hmf", "dgout", "dgback", "dgsee"].map(k => `[data-${k}]`).join();
if (act) { act.addEventListener("scroll", () => { GS.hmTop = act.scrollTop; }, { passive: true });
  act.addEventListener("click", e => { const b = e.target.closest(HM_BTNS); if (performance.now() - actAt < 350) return;
    const nw = e.target.closest("[data-hnew]"); if (nw) { e.stopPropagation(); hmNew(nw.dataset.hnew); return; }   // N932
    const ad = e.target.closest("[data-hadd],[data-hownadd]"); if (ad) dockAt(ad.dataset.hadd || ad.dataset.hownadd); if (!b) return;   // by you, or the floor's tap
    e.stopPropagation(); const d = b.dataset;
    if (d.hmf) { GS.dgF = d.hmf; act.classList.remove("low"); act.scrollTop = 0; renderAct(); return; }
    if (d.dgout) { dgOut(d.dgout); return; }
    if (d.dgback) { setPiece(d.dgback, "removed", null).then(() => { toast(`${HIT(d.dgback).n} is back`); if (GS.actId) renderAct(); }); return; }
    if (d.dgsee) { GS.actId = "hitem:" + d.dgsee; renderAct(); dgFace(pieceBox(d.dgsee)); return; }
    if (d.hmall) { GS.hmAll = !GS.hmAll; act.classList.remove("low"); renderAct(); } else if (d.hmroom) hmGo(d.hmroom); else if (d.dgplan) dgPlan(d.dgplan);
    else if (d.hmpart) { GS.actId = `fin:${hmRoomOf(GS.actId)}:${d.hmpart}`; renderAct(); }
    else { GS.actId = hmCard(hmRoomOf(GS.actId), d.hmsec); act.classList.remove("low"); renderAct(); } }, true); }

/* a room's Designs, by the part of the room. A group: {key, part, name, c: [[key, name, line, colour, [lo, hi], its pieces]], on, plan,
   at (the button's data-), tray (its own, in place of c)}; a link: {go, part, name, now} opens a card of its own */
function dgGroups(r) {
  const L = [], p = kitPicks(), at = Object.keys(KOPT()).filter(n => dgHome(+n) === r);
  const PK = (((R.HOUSE3 || {}).plan_finishes || {}).rooms || {}).kitchen || {}, pk = (list, n) => list.some(([k]) => k === PK[n]) ? PK[n] : list[0][0];   // N900: her plan's
  const kit = (key, name, slot, a, list, on, ids) => L.push({ key, slot, part: "appliance", name, at: a, on, plan: pk(list, slot),
    c: list.map(([k, t, l, c]) => [k, t, l, "#dcd6ca", c, ids[k] || ids.now || []]) });
  if (r === "kitchen") { kit("cook", "Cooking", 100, "kitc", KIT_COOK, p.cook, { now: ["kitchen.cooker"], raised: ["kopt.cook.housing"] });
    if (p.cook === "raised") kit("hob", "The hob", 108, "kith2", KIT_HOB, p.hob, { now: ["kitchen.cooker"] }); }
  if (r === "kitchen" || r === "lower_store") kit("fridge", "The fridge", 101, "kitr", KIT_FRIDGE, p.fk, r === "kitchen" ? { now: ["kitchen.fridge"] } : { now: ["kopt.fridge.larder"] });
  for (const n of at) { const G = KOPT()[n]; L.push({ key: n, slot: +n, part: koptPart(+n), name: G.name, at: "kopt", pre: n + ".", on: koptNow(+n), plan: koptPlan(+n), c: G.c }); }
  const mg = r === "bathroom" && L.find(g => g.slot === 151), mn = mg && bathNow().m;   // the arched mirrors of slot 97 with the group's own: one row, one pick
  if (mg) { mg.c = [...mg.c, ...BATH_MIRS.filter(([k]) => k === "arch" || k === "brass" || k === mn).map(m => ["m-" + m[0], m[1], `${m[2]} × ${m[3]}, ${m[1].toLowerCase()}`, m[6], m[7], []])];
    if (mn !== "oak") mg.on = "m-" + mn; }
  const go = (part, name, id, now, ch) => L.push({ go: id, part, name, now, ch });
  if (r === "outside") { const o = (S.fin || {}).outside || {}, c = n => o[n] ? finCap(finName(o[n])) : "White";
    go("window", "Window frames", "fin:outside:9", c(9), !!o[9]); go("door", "Front door", "fin:outside:10", c(10), !!o[10]); return L; }
  winsOf(r).forEach((w, j, W) => { const q = winNow(r, j); go("window", W.length > 1 ? `Window ${j + 1}` : "Curtains and blinds", `win:${r}:${j}`, finCap(winSay(q.k, q.c)), !!finGet(r, 70 + j)); });
  if (r === "kitchen") { const q = kitNow(), nm = (K, k) => (K.find(([x]) => x === k) || [0, ""])[1];
    go("storage", "The units", "fin:kitchen:92", `${nm(KIT_FRONTS, q.f)}, ${nm(KIT_TOPS, q.t).toLowerCase()} top`, [92, 93, 94, 106].some(n => finGet(r, n))); }
  if (r === "bathroom") go("appliance", "Taps and bath panel", "fin:bathroom:95", upNm(BATH_FITS, bathNow().f), [95, 96].some(n => finGet(r, n)));
  if (r === "master") go("furniture", "The bedding", "fin:master:20", finGet(r, 20) ? (FIN_BED.find(([h]) => h === finGet(r, 20)) || [0, ""])[1] : "The plan's", !!finGet(r, 20));
  if (["kitchen", "bathroom", "wc"].includes(r)) { const q = tileOf(r); go("also", r === "bathroom" ? "The tiles" : "The splashback", `fin:${r}:90`, q ? q.st[1] : "The plan's", !!q); }
  const own = (key, name, part, tray, on, now, plan = "") => { if (tray) L.push({ key, name, part, tray, on, plan, now }); };
  const rug = finGet(r, 18) || "", pl = finGet(r, 23) || "", id = ideasIn(r), io = ideaOn(r).length;
  if (id.length) own("ideas", "Storage ideas", "none", ideaTray(r), io, `${io} of ${id.length} showing`, 0);   // N931: all of them (kept for links)
  if (r !== LIVR) L.push(...dgIdeas(r), ...dgMade(r));   // N1001: each idea and each made-to-fit place, a row that steps
  own("rug", "Rug", "soft", finRugTray(r), rug, (FIN_RUGS.find(([k]) => k === rug) || [0, "None"])[1]);
  own("plant", "A plant", "soft", plantTray(r), pl, pl && HCAT[pl] ? HCAT[pl].n.split(",")[0] : "None");
  if (r !== LIVR) for (const [k, name, part, kinds] of HM_PCS) {   // N932: the shops' pieces, by part
    const T = hmPieces(r, kinds); if (T.all) own("pcs_" + k, name, part, T.html, 0, T.n ? `${T.n} to add` : `${T.all} that fit`, 0); }
  return L;
}
const HM_PCS = [["store", "Shop shelves, drawers and units", "storage", ["shelves", "chest", "unit", "shoes", "wardrobe", "more"]],
  ["furn", "Shop beds, desks, seats and tables", "furniture",
    ["bed", "bedside", "desk", "chair", "seat", "table", "stool", "dchair", "trolley"]],
  ["soft", "Shop lamps, rugs and plants", "soft", ["lamp", "rug", "plant"]]];
const HM_LEAD = { garage: ["shelves", "shoes", "more"], lower_store: ["shelves", "shoes", "more"], hall: ["shoes", "shelves", "chest", "more"],
  bathroom: ["shelves", "unit", "more"] };   // N982: the kinds that suit a room lead its shop pieces; the rest sit apart, under Other pieces that fit
function hmPieces(r, kinds) {   // N932: the catalogue's pieces that fit a place in this room, by kind: a button each (name, size); the shop is on its own card
  if (!HPL) { ixData().then(() => { if (GS.actId && hmIs(GS.actId)) renderAct(); }); return { n: 0, html: "" }; }
  const by = {}; for (const q of HCAT_ADD) { const C = HCAT[q]; if (C && !C.own && kinds.includes(C.k) && placesFor(r, q).length) (by[C.k] || (by[C.k] = [])).push(q); }
  const ks = kinds.filter(k => by[k]), nm = q => HCAT[q].n.split(",")[0], ld = HM_LEAD[r], lead = ld ? ks.filter(k => ld.includes(k)) : ks, rest = ks.filter(k => !lead.includes(k));
  const price = q => { const c = upCat(q, HCAT[q]) || [0, 0]; return c[1] ? ` · ${upRange(Math.round(c[0]), Math.round(c[1]))}` : ""; };
  const cnt = L => L.reduce((a, k) => a + by[k].length, 0), few = cnt(lead) <= 8;   // N1003: a row a piece, a kind folded once there are many
  const tray = L => L.map((k, i) => `<details class="dg-k"${few || (L === lead && !i) ? " open" : ""}><summary>${HCAT_KINDS[k] || k}<small>${by[k].length}</small></summary>`
    + by[k].map(q => `<button type="button" class="dg-row" data-hnew="${r}:${q}">${dgIcon("#dcd6ca", nm(q))}<span class="t">${nm(q)}`
    + `<small>${dgSize(HCAT[q])}${price(q)}</small></span><span class="ms go" aria-hidden="true">add</span></button>`).join("") + "</details>").join("");
  return { n: cnt(lead), all: cnt(ks), html: tray(lead) + (rest.length ? `<details class="r3d-other"><summary>Other pieces that fit (${cnt(rest)})</summary>${tray(rest)}</details>` : "") };
}
function hmNew(v) {   // N932: a piece added at its spot in the room, then its own card (kinds, shops, where to buy)
  const [rm, key] = v.split(":"), r = (R.HOUSE3.rooms || {})[rm], ds = DS(); if (!r || !ds || !HCAT[key]) return; dockAt(rm);
  const y = cmR(Math.max(r[4], Math.min(r[4] + 5, TAPAT[1]))), s = spotFor(rm, key, TAPAT[0], TAPAT[2], y); if (!s) { toast("There's no free place for it here"); return; }
  const [x, z] = addSpot(rm, key, TAPAT[0], TAPAT[2], y), id = "add." + Math.random().toString(36).slice(2, 10);
  ds.put("edits", id + "~add", { item: id, field: "add", value: key, room: rm, x: cmR(x), z: cmR(z), y }).catch(() => toast("That didn't save: try again"));
  GS.actId = "hadd:" + id; act.classList.remove("low", "full"); renderAct(); dgSoon(id);
}
function dgSoon(id, n = 20) {   // N1003: a piece just added, faced once it's in the house
  if (!HIT(id)) { if (n) setTimeout(() => dgSoon(id, n - 1), 120); return; } if (String(GS.actId).endsWith(id)) { renderAct(); dgFace(pieceBox(id)); }
}
const SHT = { els: {}, L: [], t: 0 };   // N932: with labels on, a shop's piece in this room says where it's from (its shop and price)
function shopTags() {
  const r = labelsOn && R.HOUSE3 && ROOMV() ? hmWhere() : null, now = performance.now();
  if (now - SHT.t > 500) { SHT.t = now;
    SHT.L = !r ? [] : Object.keys(R.HOUSE3.items).filter(k => { const it = R.HOUSE3.items[k]; if (it.r !== r || !it.add) return false;
      const C = HCAT[pieceNow(k).swap || it.add]; return C && C.shop && !pieceNow(k).removed; }); }
  const w = stage.clientWidth, h = stage.clientHeight, on = {};
  if (SHT.L.length) { camera.updateMatrixWorld(); camera.matrixWorldInverse.copy(camera.matrixWorld).invert(); }   // this frame's view
  for (const k of SHT.L) { let C, b; try { C = HCAT[pieceNow(k).swap || R.HOUSE3.items[k].add]; b = pieceBox(k); } catch (e) { continue; }   // one just taken out
    if (!C || !b) continue;
    _p.copy(v3((b[0] + b[3]) / 2, b[4], (b[2] + b[5]) / 2)).project(camera);
    let el = SHT.els[k];
    if (!el) { el = SHT.els[k] = document.createElement("div");
      el.style.cssText = "position:absolute;pointer-events:none;transform:translate(-50%,-100%);font:600 11px sans-serif;background:rgba(250,246,238,.92);"
        + "color:#2b2740;padding:2px 7px;border-radius:9px;white-space:nowrap;z-index:3"; stage.append(el); }
    const t = `${C.shop} · £${C.p % 1 ? C.p.toFixed(2) : C.p}`; if (el.textContent !== t) el.textContent = t;
    const ok = _p.z > -1 && _p.z < 1 && Math.abs(_p.x) < 1 && Math.abs(_p.y) < 1; el.hidden = !ok;
    if (ok) { el.style.left = (_p.x + 1) / 2 * w + "px"; el.style.top = (1 - _p.y) / 2 * h + "px"; } on[k] = 1; }
  for (const k in SHT.els) if (!on[k]) { SHT.els[k].remove(); delete SHT.els[k]; }
}
function dgHome(n) { return n === 104 || n === 196 ? "lower_store" : n === 190 ? "kitchen_cupboard" : koptRoom(n); }   // the tab a group is on
function dgPlan(r) {   // the room's designs back to the plan's (not its links: each has its own)
  const o = {}; for (const g of dgGroups(r)) if (g.slot) { const q = g.at === "kopt" ? koptRoom(g.slot) : "kitchen"; (o[q] || (o[q] = {}))[g.slot] = g.plan; if (g.slot === 151) o[q][97] = null; }
  for (const [q, v] of Object.entries(o)) finWrite(q, v); toast(`${hmName(r)}: the plan's`); renderAct();
}
function dgTag(g, k) { return k === g.plan ? "<small>Plan</small>" : /^(now|none)$/.test(k) ? "<small>Today</small>" : ""; }   // N900: her plan's, and today's
function dgIcon(c, t, ic) {   // a swatch in its colour, with what it is on it
  const m = (KOPT_IC.find(([re]) => re.test(t.toLowerCase())) || [])[1] || ic; return `<i style="--c:${c}">${m ? `<span class="ms" aria-hidden="true">${m}</span>` : ""}</i>`; }
function dgCard(id) {   // [title, now, buttons, -, the tray]
  const [, r, key] = id.split(":"); if (!hmHas(r)) return null;
  if (r === LIVR) return [hmName(r), "", []];
  const L = dgGroups(r), g = key && L.find(q => q.key === key); if (key && !g) return null;
  if (g && g.tray) return [g.name, g.now, [], null, `<div class="r3d-fin dg-own">${g.tray}</div>`];
  if (g) return dgStep(r, g, L);
  const row = q => { const p = q.c && (q.c.find(([k]) => k === q.on) || q.c[0]), now = q.now || (p ? p[1] : ""), ch = q.go ? q.ch : q.on !== q.plan;
    return `<button type="button" class="dg-row" data-actopen="${q.go || `dg:${r}:${q.key}`}">`
      + `${dgIcon(p ? p[3] : "#e8e1d3", p ? p[1] : "", (DPARTS.find(([k]) => k === q.part) || [])[2])}<span class="t">${q.name}<small>${now}</small></span>`
      + `${ch ? `<b class="dg-ch">${q.fit ? "In the room" : "Changed"}</b>` : ""}<span class="ms go" aria-hidden="true">chevron_right</span></button>`; };
  const s = upSum(roomUps(r)), shops = r === "outside" ? '<button type="button" data-hereix="garden">Garden set-ups</button>' : DS() ? dgShops(r) : "";
  const ixr = r !== "outside" && DS() && typeof ixRoom === "function" && ixRoom() === r;   // the room's whole set-ups first, named for it
  const sets = ixr ? `<section class="dg-p"><h4><span class="ms" aria-hidden="true">auto_awesome</span>${hmName(r)}: whole-room ideas</h4>`
    + `<button type="button" class="dg-row" data-hereix="${r}">${dgIcon("#e8e1d3", "Ideas", "auto_awesome")}`
    + `<span class="t">Made to fit, and from the shops<small>Step through ideas for the ${hmName(r).toLowerCase()}</small></span>`
    + `<span class="ms go" aria-hidden="true">chevron_right</span></button></section>` : "";
  const f = r === "outside" ? "all" : dgF(); if (f === "mine") return dgMine(r, L);
  const Q_ = f === "made" ? L.filter(dgFits) : L, shop = f === "shop" ? HM_PCS.map(([, , , kinds]) => hmPieces(r, kinds).html).join("") : "";
  const wait = `<p>${HPL ? "No shop piece fits in here" : "One moment: the shops' pieces are loading"}</p>`;
  const tray = (f === "shop" ? "" : sets) + (f === "shop" ? shop || wait : DPARTS.map(([k, t, ic]) => { const Q = Q_.filter(q => q.part === k); if (!Q.length) return "";
    return `<section class="dg-p"><h4><span class="ms" aria-hidden="true">${ic}</span>`
      + `${k !== "appliance" || r === "kitchen" ? t : r === "bathroom" ? "Taps and fittings" : "Appliances"}</h4>${Q.map(row).join("")}</section>`; }).join(""))
    + (shops && f !== "made" ? `<section class="dg-p"><h4><span class="ms" aria-hidden="true">shopping_bag</span>`
      + `${r === "outside" ? "The garden" : "Add something"}</h4><div class="r3d-finsc r3d-shops">${shops}</div></section>` : "");
  const ch = L.some(g_ => g_.slot && g_.on !== g_.plan);
  const sum = [ch ? "Changed from the plan" : "The plan's", s.n ? `${s.n} ${s.n === 1 ? "change" : "changes"} from today` : `${hmName(r)}: tap a part to try another`];   // N900
  return [hmName(r), [...sum, s.hi ? upRange(s.lo, s.hi) : ""].filter(Boolean).join(" · "),
    r === "outside" ? [] : [...(ch ? [btn("The plan's", { dgplan: r })] : []), GS.RMODE === "above" ? btn("Be there", { rmode: "stand" }) : btn("From above", { rmode: "above" })],
    null, `<div class="r3d-fin dg-l">${tray}</div>`];
}
function dgShops(r) {   // the shops' set-ups, a piece, her own
  const ix = typeof ixRoom === "function" && ixRoom() === r;
  return [["data-hownadd", "Your own piece"]]
    .map(([a, t]) => `<button type="button" ${a}="${r}">${t}</button>`).join("");
}
function dgSel(id) {   // a group just opened: a dashed box where it goes, and you turned to face it; a pick clears the box, to see the design itself
  const [k, r, key] = String(id || "").split(":"); if (k !== "dg" || !key) { GS.dgAt = null; return false; }
  if (GS.dgAt === id) return false; GS.dgAt = id; const g = dgGroups(r).find(q => q.key === key), its = (R.HOUSE3 || {}).items || {}; if (!g || !g.c) return false;
  const on = g.c.find(([c]) => c === g.on) || g.c[0], bx = L => L.map(i => (its[i] || {}).b).filter(Boolean); let B = g.box ? [g.box] : bx(on[5] || []);
  if (!B.length) B = bx((g.c.find(c => bx(c[5] || []).length) || [0, 0, 0, 0, 0, []])[5]); if (!B.length) return false;
  const b = [0, 1, 2, 3, 4, 5].map(i => Math[i < 3 ? "min" : "max"](...B.map(q => q[i]))); selPiece({ box: b, keep: true }); if (hmWhere() === r && !GS.hmTo) dgFace(b); return true;
}
function dgBack([id, fy], c) {   // an eye in room id that sees c from about 2 m, clear of the furniture and with the least in the way; null if none
  const b = (R.HOUSE3.rooms || {})[id], its = R.HOUSE3.items, hid = koptHidden(); if (!b) return null; let best = null;
  const B = Object.keys(its).filter(k => its[k].r === id && !its[k].op && !hid.has(k) && !pieceNow(k).removed && its[k].k !== "finish").map(pieceBox).filter(q => q[4] - fy > 40);
  const inB = (x, y, z, m) => B.some(q => x > q[0] - m && x < q[3] + m && z > q[2] - m && z < q[5] + m && y > q[1] && y < q[4]);
  for (let i = 0; i <= 5; i++) for (let j = 0; j <= 5; j++) { const x = b[0] + 30 + (b[1] - b[0] - 60) * i / 5, z = b[2] + 30 + (b[3] - b[2] - 60) * j / 5;
    const d = Math.hypot(x - c[0], z - c[2]); if (d < 110 || bodyBlocked(x, fy, z) || [50, 100, 155].some(y => inB(x, fy + y, z, 12))) continue;
    let s = Math.abs(d - 210); for (let n = 1; n < 8; n++) { const u = n / 10; if (inB(x + (c[0] - x) * u, fy + 160 + (c[1] - fy - 160) * u, z + (c[2] - z) * u, 4)) s += 60; }
    if (!best || s < best[3]) best = [x, fy + 160, z, s]; }
  return best && best.slice(0, 3);
}
function dgFace(b) {   // turned where you stand, only when it's out of sight (N1003: on a phone, over the sheet: the top half)
  if (!ROOMV() || GS.RMODE === "above" || GS.tween || !b) return; const c = [0, 1, 2].map(i => (b[i] + b[i + 3]) / 2), v = v3(...c).project(camera), ph = SHEET();
  if (v.z < 1 && Math.abs(v.x) < 0.6 && v.y < 0.7 && v.y > (ph ? 0 : -0.7)) return; const e = [-camera.position.x / M, camera.position.y / M, camera.position.z / M];
  const d = c.map((q, i) => q - e[i]), l = Math.hypot(d[0], d[2]) || 1, low = ph ? Math.tan(camera.fov * 0.2 * Math.PI / 180) : 0;
  const r = l < 150 && standRoomAt(...e), bk = r && dgBack(r, c);   // N1003: at your feet: from further off in the same room
  if (bk) { flyTo(bk, [c[0], Math.max(c[1], r[1] + 60) - low * 220, c[2]], camera.fov, false, false, 700); return; }
  const up = Math.max(-0.45 - low, Math.min(0.45, d[1] / l - low));
  flyTo(e, [e[0] + d[0] / l * 100, e[1] + up * 100, e[2] + d[2] / l * 100], camera.fov, false, false, 700);
}

/* N1000 to N1002: a room's designs a step at a time. The list's four views (dgF): All, Made to fit, Shops, In the room. A group's card (dgStep)
   shows one choice at a time, live in the room: arrows or a swipe, then Next to the room's next part. A storage idea (dgIdeas) and a
   made-to-fit place (dgMade) are groups like any other: "none" or a pick, put in and taken out by data-dgfit */
function dgF() { return GS.dgF || "all"; }
function dgFilters(r) { return r === LIVR || r === "outside" ? null : [["all", "All"], ["made", "Made to fit"], ["shop", "Shops"], ["mine", "In the room"]]; }
function dgFits(q) { return !!q.fit || !!q.c && q.c.some(c => /made to fit|made to measure|\(E\b|\bE\)/i.test(c[2] || "")); }
function dgSize(C) { return `${[C.w, C.d, C.h].map(v => Math.round(v)).join(" × ")} cm`; }
function dgBase(g) { return g.c.find(([k]) => k === "none") || g.c.find(([k]) => k === "now"); }   // the choice with nothing of ours in it
function dgIdeas(r) {
  return ideasIn(r).filter(I => I.parts.length).map(I => { const on = ideaOn(r).includes(I.id), key = ideaPick(r, I.id), c = ideaCost(I, key), b = I.parts[0].b;
    const shops = (I.o || []).map(o => [o[0], HCAT[ideaOptKey(I, o[0])]]).filter(([, C]) => C);
    return { key: "idea_" + I.id, part: ideaPart(I), name: I.n, fit: true, at: "dgfit", pre: `${r}|idea|${I.id}|`, plan: "none", on: on ? key || "plan" : "none", box: b,
      now: [on ? "" : "Not in the room", upRange(...c.map(Math.round))].filter(Boolean).join(" · "),
      c: [["none", "Nothing", "As it is now", "#e8e1d3", [0, 0], []], ["plan", I.n, I.line, "#c9a06a", [0, 0], []],
        ...shops.map(([k, C]) => [k, C.n.split(",")[0], `${dgSize(C)}, ${C.shop}`, "#dcd6ca", [C.p, C.p], []])] }; });
}
function madeRow(r, p, keys) {   // the piece she has in place p: its row, or undefined
  const b = p.b; return Object.values(DS() ? DS().rows("edits") || {} : {}).find(v => v && v.field === "add" && v.room === r && keys.includes(v.value)
    && +v.x > b[0] - 40 && +v.x < b[3] + 40 && +v.z > b[2] - 40 && +v.z < b[5] + 40);
}
function madeKeys(p) { const M_ = IXMADE.filter(m => m[1] === p.id).map(m => m[0]); return [M_, M_.length ? (p.best || []).map(q => q[0]).filter(k => HCAT[k]).slice(0, 3) : []]; }
function dgMade(r) {
  const ideas = ideasIn(r).map(i => i.id), out = [];
  for (const p of HPL || []) { if (p.room !== r || ideas.includes(p.id)) continue;   // the same place as an idea: the idea's row has it
    const [mk, shop] = madeKeys(p); if (!mk.length) continue; const row = madeRow(r, p, [...mk, ...shop]);
    const keys = [...mk, ...shop.filter(k => (row && row.value === k) || shopAt(r, p, k, row && row.item))], C0 = HCAT[mk[0]], t = `${C0.n} ${p.n}`.toLowerCase();
    const part = /over.?door|over the .*door/.test(t) ? "door" : /window|sill/.test(t) ? "window" : /lamp/.test(t) ? "soft" : /ledge|peg|wall cab|bed-head|tool wall/.test(t) ? "wall"
      : /table|seat|bench/.test(t) ? "furniture" : "storage", ln = C => String(C.src || "").replace(/^[^:]+:\s*/, "").split(";")[0];
    const pr = upCat(null, HCAT[row ? row.value : mk[0]]) || [0, 0];
    out.push({ key: "made_" + p.id, part, name: C0.n, fit: true, at: "dgfit", pre: `${r}|made|${p.id}|`, plan: "none", on: row ? row.value : "none", item: row && row.item, box: p.b,
      now: [finCap(p.n), upRange(...pr.map(Math.round))].filter(Boolean).join(" · "),
      c: [["none", "Nothing", "As it is now", "#e8e1d3", [0, 0], []], ...keys.map(k => { const C = HCAT[k], c = upCat(null, C) || [0, 0];
        return [k, C.n.split(",")[0], C.made ? `${dgSize(C)}. ${finCap(ln(C))}` : `${dgSize(C)}, ${C.shop}`, C.made ? "#c9a06a" : "#dcd6ca", c, row && row.value === k ? [row.item] : []]; })] }); }
  return out;
}
function shopAt(r, p, key, self) {   // where shop piece key stands in place p now, or null: only what fits is a step
  const y = H3R(r)[4], s = placeSpot(r, key, (p.b[0] + p.b[3]) / 2, (p.b[2] + p.b[5]) / 2, y, self, [], null, Math.max(p.w, p.d)); return s && s[5].id === p.id ? [s[0], s[1], y] : null;
}
async function madePut(r, pid, key) {   // a place's piece: put in, swapped for another in the same place, or taken out
  const ds = DS(), p = (HPL || []).find(q => q.id === pid), rm = H3R(r); if (!ds || !p || !rm) return; const row = madeRow(r, p, madeKeys(p).flat()), C = HCAT[key];
  const mine = row ? Object.entries(ds.rows("edits")).filter(([, v]) => v && v.item === row.item && (key === "none" || v.field !== "add")) : [];
  let at = null; if (C) { if (C.made) at = madeSpot([key, pid]);
    else at = shopAt(r, p, key, row && row.item);
    if (!at) { toast(`${C.n.split(",")[0]} doesn't fit there now`); return; } }
  const id = row ? row.item : "add." + Math.random().toString(36).slice(2, 10);
  try { for (const [rid] of mine) await ds.del("edits", rid);
    if (C) await ds.put("edits", id + "~add", { item: id, field: "add", value: key, room: r, x: cmR(at[0]), z: cmR(at[1]), y: at[2] }); } catch (e) { toast("That didn't save: try again"); return; }
  toast(C ? `${C.n.split(",")[0]}: in the room` : "Taken out"); if (GS.actId) renderAct();
}
cardOn("[data-dgfit]", id => id.startsWith("dg:"), d => { const [r, how, id, key] = d.dgfit.split("|"); if (how === "made") { madePut(r, id, key); return; }
  if (key === "none") { if (ideaOn(r).includes(id)) ideaSet(r, id); } else ideaChoose(r, id, key === "plan" ? "" : key); });
function dgStep(r, g, L) {   // [title, now, buttons, -, the tray]: one choice at a time
  const n = g.c.length, i = Math.max(0, g.c.findIndex(([k]) => k === g.on)), p = g.c[i], base = dgBase(g), lock = g.key === "fridge" && kitPicks().cook === "raised";
  const S_ = dgOrder(r, L), nx = S_[(S_.findIndex(q => q.key === g.key) + 1) % S_.length], its = (R.HOUSE3 || {}).items || {};
  const big = (p[5] || []).filter(id => its[id] && !pieceNow(id).removed).sort((a, b) => dgVol(its[b].b) - dgVol(its[a].b))[0];   // its main piece
  const go = (j, t, ic) => `<button type="button" class="dg-arw" data-${g.at}="${(g.pre || "") + g.c[(j + n) % n][0]}" aria-label="${t}"${lock ? " disabled" : ""}>`
    + `<span class="ms" aria-hidden="true">${ic}</span></button>`;
  const none = dgEmpty(base), what = [`${i + 1} of ${n}`, g.fit ? "" : dgTag(g, p[0]).replace(/<[^>]+>/g, ""), p[4][1] ? upRange(...p[4].map(v => Math.round(v))) : ""].filter(Boolean).join(" · ");
  return [g.name, "", [
    ...(base && base[0] !== g.on && !lock ? [btn(none ? "Take it out" : "As it is", { [g.at]: (g.pre || "") + base[0] })] : []),
    ...(big ? [btn("Move or resize", { actopen: "hsize:" + big })] : []),
    ...(nx && nx.key !== g.key ? [btn(`Next: ${nx.name}`, { actopen: `dg:${r}:${nx.key}` }, undefined, "dg-next")] : []),
    ...(g.on !== g.plan && (!base || g.plan !== base[0]) ? [btn("The plan's", { [g.at]: (g.pre || "") + g.plan })] : [])], null,
    `<div class="r3d-fin dg-step"><div class="dg-nav">${go(i - 1, "The one before", "chevron_left")}<div class="dg-now" aria-live="polite"><b>${p[1]}</b>${what ? `<span>${what}</span>` : ""}</div>`
      + `${go(i + 1, "The next one", "chevron_right")}</div><p>${p[2]}</p>`
      + `<div class="r3d-finsc" role="group" aria-label="${g.name}">${g.c.map(([k, t]) => `<button type="button" data-${g.at}="${(g.pre || "") + k}" aria-pressed="${k === g.on}"`
        + `${lock && k !== g.on ? " disabled" : ""}>${t}</button>`).join("")}</div></div>`];
}
function dgEmpty(c) { return !!c && /^(nothing|none|no )/i.test(c[1]); }   // a choice that is nothing there: Take it out; else As it is
function dgVol(b) { return (b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2]); }
function dgOrder(r, L) {   // the groups that step, in the list's order (only the made-to-fit ones while that's the view)
  const Q = L.filter(q => q.c && (dgF() !== "made" || dgFits(q))); return DPARTS.flatMap(([k]) => Q.filter(q => q.part === k));
}
function dgMine(r, L) {   // In the room: its pieces, hers first, then the designs picked, then what's out
  const its = R.HOUSE3.items, hid = koptHidden(), all = Object.keys(its).filter(k => its[k].r === r && /^(furniture|appliance|decor)$/.test(its[k].k)
    && !its[k].look && !k.startsWith("kopt.") && !hid.has(k));
  const nm = k => { const C = HCAT[pieceNow(k).swap || its[k].add]; return C ? C.n.split(",")[0] : its[k].n; }, on = all.filter(k => !pieceNow(k).removed);
  const say = k => { const c = pieceNow(k), b = pieceBox(k), d = Math.round(Math.min(b[3] - b[0], b[5] - b[2]));
    return [`${Math.round(c.w)} × ${d} × ${Math.round(c.h)} cm`, its[k].add ? "Added" : pieceDelta(k).some(Boolean) ? "Changed" : ""].filter(Boolean).join(" · "); };
  const line = (open, t, s, out) => `<div class="dg-row up"><button type="button" class="t" ${open}>${t}<small>${s}</small></button>${out}</div>`;
  const outB = (a, t, w = "Take out") => `<button type="button" class="dg-ch" ${a} aria-label="${w}: ${t}">${w}</button>`;
  const P = [...on.filter(k => its[k].add), ...on.filter(k => !its[k].add)].map(k => line(`data-dgsee="${k}"`, nm(k), say(k), outB(`data-dgout="${k}"`, nm(k))));
  const D = L.filter(g => g.c && !(g.fit && g.item) && dgBase(g) && dgBase(g)[0] !== g.on).map(g => { const p = g.c.find(([k]) => k === g.on) || g.c[0], b = dgBase(g);
    return line(`data-actopen="dg:${r}:${g.key}"`, p[1], g.name, outB(`data-${g.at}="${(g.pre || "") + b[0]}"`, p[1], dgEmpty(b) ? "Take out" : "As it is")); });
  const O = roomOuts(r).filter(k => !hid.has(k)).map(k => `<div class="dg-row up"><span class="t">${its[k].n}</span>`
    + `<button type="button" class="dg-ch" data-dgback="${k}" aria-label="Put back: ${its[k].n}">Put back</button></div>`);
  const sec = (t, ic, A) => A.length ? `<section class="dg-p"><h4><span class="ms" aria-hidden="true">${ic}</span>${t}</h4>${A.join("")}</section>` : "";
  return [hmName(r), "Tap one to move, swap or resize it", [GS.RMODE === "above" ? btn("Be there", { rmode: "stand" }) : btn("From above", { rmode: "above" })], null,
    `<div class="r3d-fin dg-l">${O.length + D.length + P.length ? "" : "<p>Nothing in here yet: add from All or Shops</p>"}`
    + `${sec("Taken out", "undo", O)}${sec("Designs picked", "auto_awesome", D)}${sec("Pieces", "chair", P)}</div>`];
}
function dgOut(k) {   // a piece out, from the list, which stays
  const it = HIT(k), ds = DS(); if (!it || !ds) return; const n = it.n, then = () => { if (GS.actId) renderAct(); };
  if (it.add) { Promise.all(Object.entries(ds.rows("edits")).filter(([, v]) => v && v.item === k).map(([rid]) => ds.del("edits", rid))).then(() => { toast("Taken out"); then(); }); return; }
  setPiece(k, "removed", true).then(() => { toast(`${n} taken out`, { hputback: k }); then(); });
}
function upBack(room, k) {   // N1002: a line of Changes undone, or null: an added piece out, one out back, a swap or a colour the plan's
  const m = /^([^=~]+)~([axs])/.exec(k), ds = DS();
  if (m && ds) return () => m[2] === "a" ? dgOut(m[1]) : setPiece(m[1], m[2] === "x" ? "removed" : "swap", null).then(() => { if (GS.actId) renderAct(); });
  const own = (S.fin || {})[room] || {}, P = planFin()[room] || {}, sl = room === LIVR ? [] : upSlots(k).filter(s => own[s] != null && String(own[s]) !== String(P[s] ?? ""));
  return sl.length ? () => { finWrite(room, Object.fromEntries(sl.map(s => [s, P[s] ?? null]))); toast("The plan's"); renderAct(); } : null;
}
cardOn("[data-upback]", id => id.startsWith("ups:"), (d, id) => { const f = upBack(id.slice(4), decodeURIComponent(d.upback)); if (f) f(); });
