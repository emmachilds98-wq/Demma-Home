/* N396, N397 (REAL_PLAN section 43): the kitchen's designs to pick from, as finish slots (S.fin.kitchen[n], 23_finish.js SLOTS), so Share,
   Send, undo and Changes carry them. A group: its slot, name, the plan's choice, and its choices [key, name, one line (what, size,
   source), colour for its swatch, £ [lo, hi], the pieces it shows]. Every choice's pieces are in the house file (house/model.py
   `kitchen_options`, `kopt.<group>.<choice>`); what isn't picked is taken out as the floor is built (08_house_edits.js editedFloor), so
   the bake, which reads the page as built, never sees them. More groups (cooking 100, fridge 101) join KOPT the same way */
const KOPT = {
  102: { name: "Breakfast bar", plan: "now", c: [
    ["now", "As it is", "The bar on chrome legs, two stools", "#26282a", [0, 0], ["kitchen.bar", "kitchen.stool", "kitchen.stool2"]],
    ["slim", "Slim oak counter", "Solid oak, 30 deep at 92, on brackets over the radiator; the stools tuck under (B&Q GoodHome Kava oak, cut)",
      "#b8844f", [120, 220], ["kopt.bar.slim", "kopt.bar.slim.stool", "kopt.bar.slim.stool2"]],
    ["round", "Round table for two", "70 Ø pedestal table, two chairs, 90 clear toward the units (DESIGN.md)",
      "#c9a06a", [90, 220], ["kopt.bar.round", "kopt.bar.round.chair", "kopt.bar.round.chair2"]],
    ["tall", "Tall larder unit", "Gloss 50 × 60 × 212 larder unit at the door end, two oak shelves over the radiator (B&Q GoodHome)", "#ebeae6", [260, 420], ["kopt.bar.tall"]]] },
  103: { name: "Boiler cover", plan: "now", tap: ["kitchen.boiler"], c: [
    ["now", "As it is", "The boiler on show", "#f2f2f0", [0, 0], []],
    ["oak", "Oak slats", "Oak box to the ceiling, slatted front that lifts off; the maker's service gaps kept (Alpha E-Tec Plus manual)", "#b8844f", [120, 220], ["kopt.boiler.oak"]],
    ["gloss", "Gloss white", "A housing in the units' gloss, a lift-off front (its manual: no vents needed)", "#ebeae6", [90, 160], ["kopt.boiler.gloss"]],
    ["chalk", "Chalkboard", "MDF in chalkboard paint like the cubby's doors, a lift-off front", "#2f3133", [70, 130], ["kopt.boiler.chalk"]]] } };
const koptNow = n => finHeld ? KOPT[n].plan : finGet("kitchen", n) || KOPT[n].plan;
const koptOk = (r, k, v) => r === "kitchen" && !!KOPT[k] && KOPT[k].c.some(([q]) => q === v);
const koptPick = n => KOPT[n].c.find(([q]) => q === koptNow(n)) || KOPT[n].c[0];
let KOPT_KEY = null;   // the picks the kitchen's floor was last built with
function koptHidden() {   // every choice's pieces but the picked one's
  const H = new Set(); for (const n of Object.keys(KOPT)) { const p = koptPick(+n); for (const c of KOPT[n].c) if (c !== p) c[5].forEach(id => H.add(id)); for (const id of p[5]) H.delete(id); }
  return H;
}
function koptEdits() {   // the client's edits with the unpicked pieces taken out (over any edit of theirs)
  const H = koptHidden(); KOPT_KEY = Object.keys(KOPT).map(koptNow).join(); if (!H.size) return HEDITS;
  const o = Object.assign({}, HEDITS); for (const id of H) o[id] = { from: [0, 0, 0, 0, 0, 0], to: [0, 0, 0, 0, 0, 0], removed: true }; return o;
}
function koptApply() {   // a pick: the kitchen's floor built again (only when the picks changed)
  if (!houseG || !HBUILD || !R.HOUSE3 || KOPT_KEY === Object.keys(KOPT).map(koptNow).join()) return;
  const r = (R.HOUSE3.rooms || {}).kitchen, fk = r && HCFK[String(r[4])]; if (!fk || !R.HOUSE3.floors[fk]) return;
  HBUILD(fk, editedFloor(fk, R.HOUSE3.floors[fk])); solidDirty(); reshadow(); dirty();
}
function koptAt(hit) {   // a tap on the bar, the boiler or a shown choice: the Designs card
  const p = hit && hit.point, its = (R.HOUSE3 || {}).items || {}; if (!p) return null; const x = -p.x / M, y = p.y / M, z = p.z / M;
  for (const [n, G] of Object.entries(KOPT)) for (const id of [...(G.tap || []), ...koptPick(+n)[5]]) { const b = (its[id] || {}).b;
    if (b && x > b[0] - 2 && x < b[3] + 2 && y > b[1] - 2 && y < b[4] + 2 && z > b[2] - 2 && z < b[5] + 2) return { room: "kitchen", slot: +n }; }
  return null;
}
function koptUps(add) {   // Changes: each pick's line and its rough price
  for (const n of Object.keys(KOPT)) { const p = koptPick(+n); if (p[0] !== KOPT[n].plan) add(`${n}=${p[0]}`, `${KOPT[n].name}: ${p[1].toLowerCase()}`, p[4]); }
}
function koptCard() {   // [title, now, buttons, -, the trays]: a tray a group, the picked one's line under it
  const L = Object.keys(KOPT), plan = L.every(n => koptNow(+n) === KOPT[n].plan);
  const U = roomUps("kitchen").filter(u => L.some(n => u.k.startsWith(n + "="))), lo = U.reduce((a, u) => a + u.lo, 0), hi = U.reduce((a, u) => a + u.hi, 0);
  const st = plan ? "As it is" : [L.map(n => koptNow(+n) === KOPT[n].plan ? "" : koptPick(+n)[1]).filter(Boolean).join(", "), hi ? upRange(lo, hi) : ""].filter(Boolean).join(" · ");
  const bs = finButtons(!plan && ["As it is", { koptplan: "1" }], "the kitchen as it is", [btn("Units", { actopen: "fin:kitchen:92" })]);
  return ["Kitchen: designs", st, bs, null, `<div class="r3d-fin">${L.map(n => { const G = KOPT[n], p = koptPick(+n);
    return finTray(G.name, G.c.map(([k, t, , c]) => finSwatch("kopt", `${n}.${k}`, t, c, p[0] === k)).join(""))
      + `<span class="r3d-finlab">${p[2]}${p[4][1] ? ` · ${upRange(...p[4])}` : ""}</span>`; }).join("")}</div>`];
}
cardOn("[data-kopt],[data-koptplan]", id => /^fin:kitchen:10[0-9]$/.test(id), d => {   // through the cards' router
  if (d.koptplan) { finWrite("kitchen", Object.fromEntries(Object.keys(KOPT).map(n => [n, null]))); toast("Kitchen: as it is"); return; }
  const [n, k] = d.kopt.split("."); if (!koptOk("kitchen", +n, k)) return; finWrite("kitchen", { [n]: k }); toast(`${KOPT[n].name}: ${koptPick(+n)[1].toLowerCase()}`);
});
