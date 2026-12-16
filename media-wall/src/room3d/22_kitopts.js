/* N396, N397 (REAL_PLAN section 43): the kitchen's designs to pick from, as finish slots (S.fin.kitchen[n], 23_finish.js SLOTS), so Share,
   Send, undo and Changes carry them. A group: its slot, name, the plan's choice, and its choices [key, name, one line (what, size,
   source), colour for its swatch, £ [lo, hi], the pieces it shows]. Every choice's pieces are in the house file (house/model.py
   `kitchen_options`, `kopt.<group>.<choice>`); what isn't picked is taken out as the floor is built (08_house_edits.js editedFloor), so
   the bake, which reads the page as built, never sees them. On the one Designs card with the cooking and the fridge (22_kitchen.js
   kitOptCard, card 100). Function declarations only: the first build runs before the parts' consts are set */
function KOPT() { return KOPT.v || (KOPT.v = {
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
    ["chalk", "Chalkboard", "MDF in chalkboard paint like the cubby's doors, a lift-off front", "#2f3133", [70, 130], ["kopt.boiler.chalk"]]] } }); }
function koptNow(n) {   // the pick, the plan's while it's held
  let o = {}; try { o = finHeld ? {} : ((S.fin || {}).kitchen) || {}; } catch (e) { o = ((S.fin || {}).kitchen) || {}; }
  return koptOk("kitchen", n, o[n]) ? o[n] : KOPT()[n].plan;
}
function koptOk(r, k, v) { return r === "kitchen" && !!KOPT()[k] && KOPT()[k].c.some(([q]) => q === v); }
function koptPick(n) { return KOPT()[n].c.find(([q]) => q === koptNow(n)) || KOPT()[n].c[0]; }
function koptKey() { return Object.keys(KOPT()).map(n => koptNow(+n)).join(); }
function koptHidden() {   // every choice's pieces but the picked one's
  const H = new Set(); for (const n of Object.keys(KOPT())) { const p = koptPick(+n); for (const c of KOPT()[n].c) if (c !== p) c[5].forEach(id => H.add(id)); for (const id of p[5]) H.delete(id); }
  return H;
}
function koptOff() { const o = {}; for (const id of koptHidden()) o[id] = { from: [0, 0, 0, 0, 0, 0], to: [0, 0, 0, 0, 0, 0], removed: true }; return o; }
function koptEdits(E) { koptApply.at = koptKey(); return Object.assign(E, koptOff()); }   // the edits with the unpicked pieces taken out (over any edit of theirs)
function koptApply() {   // a pick: the kitchen's floor built again (only when the picks changed)
  if (!houseG || !HBUILD || !R.HOUSE3 || koptApply.at === koptKey()) return;
  const r = (R.HOUSE3.rooms || {}).kitchen, fk = r && HCFK[String(r[4])]; if (!fk || !R.HOUSE3.floors[fk]) return;
  HBUILD(fk, editedFloor(fk, R.HOUSE3.floors[fk])); solidDirty(); reshadow(); dirty();
}
function koptAt(hit) {   // a tap on the bar, the boiler or a shown choice: the Designs card
  const p = hit && hit.point, its = (R.HOUSE3 || {}).items || {}; if (!p) return null; const x = -p.x / M, y = p.y / M, z = p.z / M;
  for (const [n, G] of Object.entries(KOPT())) for (const id of [...(G.tap || []), ...koptPick(+n)[5]]) { const b = (its[id] || {}).b;
    if (b && x > b[0] - 2 && x < b[3] + 2 && y > b[1] - 2 && y < b[4] + 2 && z > b[2] - 2 && z < b[5] + 2) return { room: "kitchen", slot: 100 }; }
  return null;
}
function koptUps(add) {   // Changes: each pick's line and its rough price
  for (const n of Object.keys(KOPT())) { const p = koptPick(+n); if (p[0] !== KOPT()[n].plan) add(`${n}=${p[0]}`, `${KOPT()[n].name}: ${p[1].toLowerCase()}`, p[4]); }
}
function koptPlan() { return Object.keys(KOPT()).every(n => koptNow(+n) === KOPT()[n].plan); }
function koptSay() { return Object.keys(KOPT()).map(n => koptNow(+n) === KOPT()[n].plan ? "" : koptPick(+n)[1].toLowerCase()).filter(Boolean).join(", "); }
function koptTrays() {   // a tray a group on the Designs card, the picked one's line under it
  return Object.keys(KOPT()).map(n => { const G = KOPT()[n], p = koptPick(+n);
    return finTray(G.name, G.c.map(([k, t, , c]) => finSwatch("kopt", `${n}.${k}`, t, c, p[0] === k)).join(""))
      + `<span class="r3d-finlab">${p[2]}${p[4][1] ? ` · ${upRange(...p[4])}` : ""}</span>`; }).join("");
}
cardOn("[data-kopt]", id => id === "fin:kitchen:100", d => {   // through the cards' router
  const [n, k] = d.kopt.split("."); if (!koptOk("kitchen", +n, k)) return; finWrite("kitchen", { [n]: k }); toast(`${KOPT()[n].name}: ${koptPick(+n)[1].toLowerCase()}`);
});
