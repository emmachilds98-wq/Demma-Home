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
  const on = hmIs(GS.actId); act.classList.toggle("hm", on); let h = qs("#r3d-hm"); if (h) h.hidden = !on; hmLiv(on ? GS.actId : "");
  if (!on) return; const tt = qs("#r3d-toast.tips"); if (tt) tt.hidden = true;   // N904: the first-room tips never over the menu
  if (GS.hmSeen !== GS.actId) { GS.hmSeen = GS.actId; requestAnimationFrame(hmPicked); }
  const r = hmRoomOf(GS.actId), sec = hmSec(GS.actId), parts = sec === "walls" ? hmParts(r) : [],
    sub = GS.actId !== hmCard(r, sec) && !parts.some(([k]) => GS.actId === `fin:${r}:${k}`);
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
  const pt = qs(".hm-parts", h); pt.hidden = !parts.length;
  pt.innerHTML = parts.map(([k, t]) => `<button type="button" data-hmpart="${k}" aria-pressed="${GS.actId === `fin:${r}:${k}`}">${t}</button>`).join("");
  let b = qs(".hm-back", act); if (b) b.remove();   // one of a section's own cards: back to it, by its name
  act.classList.toggle("sub", sub);
  if (sub) { b = document.createElement("button"); b.type = "button"; b.className = "hm-back"; b.dataset.actopen = hmCard(r, sec);
    b.innerHTML = `<span class="ms" aria-hidden="true">chevron_left</span>${HM_SECS.find(([k]) => k === sec)[1]}`; qs("#r3d-act-h").before(b); }
  if (was !== r || GS.hmAll) { h.dataset.r = r; const t = qs(`[data-hmroom="${r}"]`, h), w = qs(".hm-row", h);
    if (t && !GS.hmAll) w.scrollLeft = t.offsetLeft - w.offsetLeft - (w.clientWidth - t.offsetWidth) / 2; }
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
if (act) { act.addEventListener("scroll", () => { GS.hmTop = act.scrollTop; }, { passive: true });
  act.addEventListener("click", e => { const b = e.target.closest("[data-hmroom],[data-hmsec],[data-hmall],[data-hmpart],[data-dgplan]"); if (performance.now() - actAt < 350) return;
    const ad = e.target.closest("[data-hadd],[data-hownadd]"); if (ad) dockAt(ad.dataset.hadd || ad.dataset.hownadd); if (!b) return;   // by you, or the floor's tap
    e.stopPropagation(); const d = b.dataset;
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
  if (id.length) { own("ideas", "Storage ideas", "storage", ideaTray(r), io, `${io} of ${id.length} showing`, 0); L[L.length - 1].hide = true; }   // N909: all at once (Measure, the checks)
  const pf = String(((planFin()[r] || {})[28]) || "").split(",").map(q => q.split(":")[0]), on28 = ideaOn(r);
  for (const I of id) {   // N909: each idea a row of its own, in the part of the room it goes on, beside the design for that spot
    const n = ideaHome(I), at = n ? L.findIndex(q => q.slot === n) : -1, on = on28.includes(I.id);
    const q = { key: "idea." + I.id, idea: I, part: n ? koptPart(n) : "storage", name: I.n, home: n, go: `dg:${r}:idea.${I.id}`,
      now: on ? "Showing (an idea)" : "An idea, not shown", ch: on !== pf.includes(I.id) };
    let i = at + 1; while (at >= 0 && L[i] && L[i].idea && L[i].home === n) i++; if (at >= 0) L.splice(i, 0, q); else L.push(q); }
  own("rug", "Rug", "soft", finRugTray(r), rug, (FIN_RUGS.find(([k]) => k === rug) || [0, "None"])[1]);
  own("plant", "A plant", "soft", plantTray(r), pl, pl && HCAT[pl] ? HCAT[pl].n.split(",")[0] : "None");
  return L;
}
function ideaHome(I) {   // N909: the design whose pieces sit where an idea goes (the most overlap, 15 round each), or none
  const M = ideaHome.m || (ideaHome.m = new Map()); if (M.has(I.id)) return M.get(I.id); const its = (R.HOUSE3 || {}).items || {}, g = b => [0, 1, 2, 3, 4, 5].map(i => b[i] + (i < 3 ? -15 : 15));
  const ov = (a, b) => [0, 1, 2].reduce((v, q) => v * Math.max(0, Math.min(a[q + 3], b[q + 3]) - Math.max(a[q], b[q])), 1);
  let best = null, bv = 0; const ib = I.parts.map(p => g(p.b));
  for (const [n, G] of Object.entries(KOPT())) { if (dgHome(+n) !== I.room) continue;
    for (const id of [...(G.tap || []), ...G.c.flatMap(c => c[5])]) { const b = (its[id] || {}).b; if (!b) continue;
      const v = Math.max(...ib.map(q => ov(q, g(b)))) * (koptPart(+n) === "furniture" ? 0.3 : 1); if (v > bv) { bv = v; best = +n; } } }   // a wall's own first
  M.set(I.id, best); return best;
}
function dgHome(n) { return n === 104 || n === 196 ? "lower_store" : n === 190 ? "kitchen_cupboard" : koptRoom(n); }   // the tab a group is on
function dgPlan(r) {   // the room's designs back to the plan's (not its links: each has its own)
  const o = {}; for (const g of dgGroups(r)) if (g.slot) { const q = g.at === "kopt" ? koptRoom(g.slot) : "kitchen"; (o[q] || (o[q] = {}))[g.slot] = g.plan; if (g.slot === 151) o[q][97] = null; }
  for (const [q, v] of Object.entries(o)) finWrite(q, v); toast(`${hmName(r)}: the plan's`); renderAct();
}
function dgAlso(r, g) {   // N909: the ideas for this spot, under its choices
  const I = ideasIn(r).filter(i => ideaHome(i) === g.slot && g.at === "kopt"), on = ideaOn(r); if (!I.length) return "";
  return `<span class="r3d-finlab">Ideas for this spot</span><div class="r3d-finsc" role="group" aria-label="Ideas for this spot">`
    + I.map(i => `<button type="button" data-finidea="${i.id}" aria-pressed="${on.includes(i.id)}">${i.n}</button>`).join("") + `</div>`;
}
function dgTag(g, k) { return k === g.plan ? "<small>Plan</small>" : /^(now|none)$/.test(k) ? "<small>Today</small>" : ""; }   // N900: her plan's, and today's
function dgIcon(c, t, ic) {   // a swatch in its colour, with what it is on it
  const m = (KOPT_IC.find(([re]) => re.test(t.toLowerCase())) || [])[1] || ic; return `<i style="--c:${c}">${m ? `<span class="ms" aria-hidden="true">${m}</span>` : ""}</i>`; }
function dgCard(id) {   // [title, now, buttons, -, the tray]
  const [, r, key] = id.split(":"); if (!hmHas(r)) return null;
  if (r === LIVR) return [hmName(r), "", []];
  const L = dgGroups(r), g = key && L.find(q => q.key === key); if (key && !g) return null;
  if (g && g.tray) return [g.name, g.now, [], null, `<div class="r3d-fin dg-own">${g.tray}</div>`];
  if (g && g.idea) { const I = g.idea, c = ideaCost(I, ideaPick(r, I.id)), on = ideaOn(r).includes(I.id), hm = g.home && KOPT()[g.home];   // N909
    return [I.n, [I.line || I.what, c[1] ? upRange(...c) : ""].filter(Boolean).join(" · "), [], null, `<div class="r3d-fin"><div class="r3d-finsc" role="group" aria-label="${I.n}">`
      + `<button type="button" data-finidea="${I.id}" aria-pressed="${on}">${on ? "Showing" : "Show it"}</button>`
      + (hm ? `<button type="button" data-actopen="dg:${r}:${g.home}">${hm.name}</button>` : "") + `</div></div>`]; }
  if (g) { const p = g.c.find(([k]) => k === g.on) || g.c[0], lock = g.key === "fridge" && kitPicks().cook === "raised";
    return [g.name, p[2] + (p[4][1] ? ` · ${upRange(...p[4])}` : ""),
      finButtons(g.on !== g.plan && ["The plan's", { [g.at]: (g.pre || "") + g.plan }], g.on !== g.plan ? "the room as planned" : ""), null,
      `<div class="r3d-fin"><div class="r3d-fintray dg-c" role="group" aria-label="${g.name}">${g.c.map(([k, t, , c]) => `<button type="button" class="sw" data-${g.at}="${(g.pre || "") + k}" `
        + `aria-pressed="${k === g.on}"${lock && k !== g.on ? " disabled" : ""}>${dgIcon(c, t)}<span>${t}</span>${dgTag(g, k)}</button>`).join("")}</div>${dgAlso(r, g)}</div>`]; }
  const row = q => { const p = q.c && (q.c.find(([k]) => k === q.on) || q.c[0]), now = p ? p[1] : q.now || "", ch = q.go ? q.ch : q.on !== q.plan;
    return `<button type="button" class="dg-row" data-actopen="${q.go || `dg:${r}:${q.key}`}">`
      + `${dgIcon(p ? p[3] : "#e8e1d3", p ? p[1] : "", (DPARTS.find(([k]) => k === q.part) || [])[2])}<span class="t">${q.name}<small>${now}</small></span>`
      + `${ch ? '<b class="dg-ch">Changed</b>' : ""}<span class="ms go" aria-hidden="true">chevron_right</span></button>`; };
  const s = upSum(roomUps(r)), shops = r === "outside" ? '<button type="button" data-hereix="garden">Garden set-ups</button>' : DS() ? dgShops(r) : "";
  const tray = DPARTS.map(([k, t, ic]) => { const Q = L.filter(q => q.part === k && !q.hide); if (!Q.length) return "";
    return `<section class="dg-p"><h4><span class="ms" aria-hidden="true">${ic}</span>`
      + `${k !== "appliance" || r === "kitchen" ? t : r === "bathroom" ? "Taps and fittings" : "Appliances"}</h4>${Q.map(row).join("")}</section>`; }).join("")
    + (shops ? `<section class="dg-p"><h4><span class="ms" aria-hidden="true">shopping_bag</span>`
      + `${r === "outside" ? "The garden" : "Add something"}</h4><div class="r3d-finsc r3d-shops">${shops}</div></section>` : "");
  const ch = L.some(g_ => g_.slot && g_.on !== g_.plan);
  const sum = [ch ? "Changed from the plan" : "The plan's", s.n ? `${s.n} ${s.n === 1 ? "change" : "changes"} from today` : "tap a part to try another"];   // N900
  return [hmName(r), [...sum, s.hi ? upRange(s.lo, s.hi) : ""].filter(Boolean).join(" · "),
    r === "outside" ? [] : [...(ch ? [btn("The plan's", { dgplan: r })] : []), btn("Move a piece", { hmovehint: r }),
      GS.RMODE === "above" ? btn("Be there", { rmode: "stand" }) : btn("From above", { rmode: "above" })],
    null, `<div class="r3d-fin dg-l">${tray}</div>`];
}
function dgShops(r) {   // the shops' set-ups, a piece, her own
  const ix = typeof ixRoom === "function" && ixRoom() === r;
  return [ix ? ["data-hereix", "Shop set-ups"] : null, ["data-hadd", "A piece"], ["data-hownadd", "Your own piece"]].filter(Boolean)
    .map(([a, t]) => `<button type="button" ${a}="${r}">${t}</button>`).join("");
}
function dgSel(id) {   // a group just opened: a dashed box where it goes, and you turned to face it; a pick clears the box, to see the design itself
  const [k, r, key] = String(id || "").split(":"); if (k !== "dg" || !key) { GS.dgAt = null; return false; }
  if (GS.dgAt === id) return false; GS.dgAt = id; const g = dgGroups(r).find(q => q.key === key), its = (R.HOUSE3 || {}).items || {};
  if (g && g.idea) { const B = g.idea.parts.map(p => p.b), b = [0, 1, 2, 3, 4, 5].map(i => Math[i < 3 ? "min" : "max"](...B.map(q => q[i])));   // N909: where the idea goes
    selPiece({ box: b, keep: true }); if (hmWhere() === r && !GS.hmTo) dgFace(b); return true; }
  if (!g || !g.c) return false;
  const on = g.c.find(([c]) => c === g.on) || g.c[0], bx = L => L.map(i => (its[i] || {}).b).filter(Boolean); let B = bx(on[5] || []);
  if (!B.length) B = bx((g.c.find(c => bx(c[5] || []).length) || [0, 0, 0, 0, 0, []])[5]); if (!B.length) return false;
  const b = [0, 1, 2, 3, 4, 5].map(i => Math[i < 3 ? "min" : "max"](...B.map(q => q[i]))); selPiece({ box: b, keep: true }); if (hmWhere() === r && !GS.hmTo) dgFace(b); return true;
}
function dgFace(b) {   // turned where you stand, only when it's out of sight
  if (!ROOMV() || GS.RMODE === "above" || GS.tween) return; const c = [0, 1, 2].map(i => (b[i] + b[i + 3]) / 2), v = v3(...c).project(camera);
  if (v.z < 1 && Math.abs(v.x) < 0.6 && Math.abs(v.y) < 0.7) return; const e = [-camera.position.x / M, camera.position.y / M, camera.position.z / M];
  const d = c.map((q, i) => q - e[i]), l = Math.hypot(d[0], d[2]) || 1, up = Math.max(-0.45, Math.min(0.45, d[1] / l));
  flyTo(e, [e[0] + d[0] / l * 100, e[1] + up * 100, e[2] + d[2] / l * 100], camera.fov, false, false, 700);
}
