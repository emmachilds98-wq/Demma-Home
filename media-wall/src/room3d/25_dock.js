/* N304, the client (27 Nov 2026): "do a review of the bottom ui buttons to be better equipped for every room and not just for the living
   room ... make it fluid with other capabilities and functions". The dock follows where you are (dockSync, from brandPlace):
   the living room keeps its own panels; in any other room Room opens that room's card (its ideas, + a piece, taken out, changes, colours,
   lights), View its lights, Look its walls, ceiling and floor, Measure its sizes first; from outside Room is the garden's ideas; over a
   floor (no room yet) it steps aside. The same five buttons in every room, so nothing is learnt twice */
function dockRoom() {   // the house's room you're in (the living room too), or null: the whole house, a floor
  if (!R.HOUSE3 || !ROOMV()) return null; const r = (GS.RMODE === "stand" && GS.hereRoom) || VIEW_ROOM[S.view];
  return r && (r === LIVR || (R.HOUSE3.rooms || {})[r]) ? r : null;
}
const dockYard = () => typeof ixRoom === "function" && ixRoom() === "garden";
function dockSync() { try { dockSync1(); } catch (e) { /* called while the page's parts still load: the last line here runs it */ } }
function dockSync1() {
  const wp = document.getElementById("brand-place"), wl = document.getElementById("r3d-where");   // N332: a polite line for a screen reader when the place changes (not at the start)
  if (wp && wl && wl.dataset.t !== wp.textContent) { if (wl.dataset.t) wl.textContent = wp.textContent; wl.dataset.t = wp.textContent; }
  const hv = document.body.classList.contains("hv"), room = hv ? dockRoom() : LIVR, house = !!room && room !== LIVR, yard = hv && !room && dockYard();
  document.body.classList.toggle("dock-room", house); document.body.classList.toggle("dock-none", hv && !room && !yard);
  const b = qs("#r3d-dt-room"); if (b) { const i = b.querySelector(".ms"), t = [...b.childNodes].find(n => n.nodeType === 3);
    if (i) i.textContent = yard ? "yard" : "chair"; if (t) t.textContent = yard ? "Garden" : "Room";
    b.title = yard ? "The garden's ideas" : house ? `${roomName(room)}: ideas, add a piece, changes` : "The living room: set-ups, the table, options"; }
  if (!house) return; const nm = roomName(room);
  const lh = qs("#r3d-lookhereh"); if (lh) lh.textContent = nm;
  const vh = qs("#r3d-viewhereh"); if (vh) vh.textContent = `The lights in the ${nm.toLowerCase().replace(/^the /, "")}`;
  dockMeasure(room);
}
function dockMeasure(room) {   // the room's sizes first in Measure, under the tape measure
  const p = qs("#r3d-dp-measure"); if (!p) return; const g = p.querySelector(`[data-mroom="${room}"]`);
  p.querySelectorAll(".ms-here").forEach(e => e.classList.remove("ms-here")); if (!g) return; g.classList.add("ms-here");
  const tape = p.querySelector("#r3d-measure"), first = tape && tape.closest(".grp"); if (first && first.nextElementSibling !== g) first.after(g);
}
function dockAt(room) {   // where + a piece goes: by you, in the room (Add a piece here takes the last tap's spot)
  const r = H3R(room); if (!r) return; const x = -camera.position.x / M, z = camera.position.z / M, inR = p => p && p[0] >= r[0] && p[0] <= r[1] && p[2] >= r[2] && p[2] <= r[3];
  if (!inR(TAPAT)) TAPAT = [Math.min(r[1] - 30, Math.max(r[0] + 30, x)), r[4], Math.min(r[3] - 30, Math.max(r[2] + 30, z))];
}
const dockMid = () => Object.assign([stage.clientWidth / 2, stage.clientHeight * 0.3], { dock: true });   // N496: a card from the dock stands by it, as the panels do
function dockOpen(id) { if (window.DemmaTools && DemmaTools.isOpen()) DemmaTools.close(); if (GS.actId === id) { closeAct(); return; } openAct(id, dockMid()); }
const HERE_DESIGNS = { kitchen: "fin:kitchen:100", master: "fin:master:110", bed2: "fin:bed2:120", landing: "fin:landing:130", hall: "fin:hall:140",
  bed3: "fin:bed3:107", bathroom: "fin:bathroom:150", wc: "fin:wc:160", lower_landing: "fin:lower_landing:170" };   // N510, N772
function hereCard(room) {   // [title, how it is now, buttons]: a room's card from the dock
  if (!R.HOUSE3 || !H3R(room)) return null; const s = upSum(roomUps(room)), outs = roomOuts(room);
  return [roomName(room), s.n ? `${s.n} ${s.n === 1 ? "change" : "changes"}${s.hi ? " · " + upRange(s.lo, s.hi) : ""}` : "The plan's", [
    btn("Designs", { actopen: designsOf(room) }),   // N450, N552: everything to add or swap, first, in every room (its ideas and pieces in there)
    btn("Lights", { actopen: "hlit:" + room }),   // N362: its lights (the hall's options) in sight, not under More
    ...(outs.length ? [btn(`Taken out (${outs.length})`, { actopen: "hout:" + room })] : []), ...upsBtn(room),
    btn("Walls", { actopen: `fin:${room}:0` }), btn("Floor", { actopen: `fin:${room}:5` }), btn("Move a piece", { hmovehint: room }),
    GS.RMODE === "above" ? btn("Be there", { rmode: "stand" }) : btn("From above", { rmode: "above" })], null,
    '<div class="r3d-fin"><span class="r3d-finlab">Designs: everything to add or swap here.</span></div>'];   // N500, N506
}
function designsOf(room) { return HERE_DESIGNS[room] || `fin:${room}:199`; }   // N551: a room without made-to-fit designs still has a Designs card
function designsAll(room) {   // N551: the rest of a room's things under its designs: its rug, a plant, its storage ideas, then the shops
  return (typeof roomDesigns === "function" ? roomDesigns(room) : "") + finRugTray(room) + plantTray(room) + ideaTray(room) + (DS() ? designShops(room) : ""); }
function designShops(room) {   // N506 (Emma: "ideas and designs are kind of the same"): the shops' set-ups and pieces under a room's made-to-fit designs
  const ix = typeof ixRoom === "function" && ixRoom() === room;
  const b = [ix ? ["data-hereix", "Shop set-ups"] : null, ["data-hadd", "Add a piece"], ["data-hownadd", "Your own piece"]].filter(Boolean);
  const bt = ([a, t]) => `<button type="button" ${a}="${room}">${t}</button>`;
  return `<span class="r3d-finlab">From the shops</span><div class="r3d-finsc r3d-shops" role="group" aria-label="From the shops">${b.map(bt).join("")}</div>`;
}
function litCard(room) {   // a room's lights: its fitting first (N362: the hall's options in sight on a phone), its bulbs (warm to daylight), how bright
  if (!R.HOUSE3 || !H3R(room)) return null; const fb = finBulb(room);
  return [`${roomName(room)}: the lights`, `${(FIN_BULBS.find(([v]) => v === (fb.k || "2700")) || [0, "Warm"])[1]} bulbs, ${((FIN_LUX.find(([v]) => +v === fb.lux) || [0, "normal"])[1]).toLowerCase()}`,
    [btn("Back to the room", { actopen: "here:" + room })], null, `<div class="r3d-fin">${finFitTray(room)}<span class="r3d-finlab">The bulbs</span>${finBulbTray(room)}</div>`];
}
document.addEventListener("click", e => {   // Room in a house room or the garden: its card, not the living room's panel (before DRAWER_JS's own)
  const b = e.target.closest("#r3d-dt-room"); if (!b || !document.body.classList.contains("hv")) return;
  const room = dockRoom(); if (room === LIVR) return; e.stopImmediatePropagation(); e.preventDefault();
  if (room) { dockAt(room); dockOpen("here:" + room); } else if (dockYard()) { if (window.DemmaTools && DemmaTools.isOpen()) DemmaTools.close(); ixOpen("garden"); }
}, true);
document.addEventListener("click", e => {   // N367: Edit (a computer's dock) or the room card's Move a piece in a house room: its pieces move from their own cards, so it says how (the living room keeps its edit mode)
  if (!(e.target.closest("#r3d-editbtn") || e.target.closest("[data-hmovehint]")) || !document.body.classList.contains("dock-room")) return; e.stopImmediatePropagation(); e.preventDefault();
  if (GS.actId) closeAct(); toast("Tap a piece to move, turn or swap it; a wall or the floor to paint it");
}, true);
root.addEventListener("click", e => {   // the panels' This room buttons: View's lights, Look's walls, ceiling and floor
  const b = e.target.closest("[data-herecard]"); if (!b) return; const room = dockRoom(); if (!room || room === LIVR) return;
  const k = b.dataset.herecard; dockOpen(k === "lit" ? "hlit:" + room : `fin:${room}:${k}`);
});
if (act) act.addEventListener("click", e => {   // the room card's Ideas: the room's set-ups (N366: the one way in, with the dock's Garden)
  const b = e.target.closest("[data-hereix]"); if (!b || performance.now() - actAt < 350) return; e.stopPropagation(); ixOpen(b.dataset.hereix);
}, true);
window.addEventListener("demma-tools", e => { if (e.detail && GS.actId) closeAct();   // N369: one at a time: a panel opening closes the card (it already did the other way)
  const r = dockRoom(); if (r && r !== LIVR) dockMeasure(r); });
if (act) new MutationObserver(() => {   // N491: Room stays lit while its card (or one it opened) is up, as View, Look and Measure do for their panels
  const b = qs("#r3d-dt-room"), on = !act.hidden && /^(here|fin|hlit|hout|ix):/.test(GS.actId || "");
  if (b) { b.classList.toggle("on", on); b.setAttribute("aria-expanded", String(on)); }
}).observe(act, { attributes: true, attributeFilter: ["hidden"], childList: true });
document.addEventListener("keydown", e => {   // N494: 1 to 5 press the dock's buttons in order (View, Room, Look, Measure, then Edit or Plan)
  if (!/^[1-5]$/.test(e.key) || e.altKey || e.ctrlKey || e.metaKey || e.target.closest?.("input, textarea, select, [contenteditable]")) return;
  const b = [...document.querySelectorAll(".r3d-bubbles > .r3d-bub")].filter(x => x.offsetParent)[+e.key - 1]; if (b) { e.preventDefault(); b.click(); }
});
dockSync();
