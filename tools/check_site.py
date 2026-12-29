"""Demma's Home V1.2: the front door's check, on the built site (index.html, the old design back). At the iPhone 15 Pro's size (393 × 852,
touch) and a desktop's (1920 × 1080): no script errors, nothing off the right edge, it opens on the whole house and the brand says so, the
floors pill is one row on the phone, the photos arrive after the first picture (V1.9), a walk goes from the hall into the living room, up its stairs and back (V1.38), and the dock's Measure lists every open size, keeps a number typed in and counts it. Screenshots go
to _shots/ (the workflow keeps them with the run). V2.75 (N26): the speed budget (tools/perf_budget.json) on four paths, the bytes of a
first visit, the shaders built by the first picture and the draws for the house, the living room and the landing (V4.27); the numbers go to _shots/perf.json.

python3 tools/check_site.py [site dir]      exits non-zero on any failure; THREE_LOCAL serves three.js where the CDN is blocked"""
import json, pathlib, re, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "media-wall/src")); sys.path.insert(0, str(ROOT / "house"))
import pw, localcdn, storage_ideas  # noqa: E402
IDEAS_BED2 = sum(len(i["parts"]) for i in storage_ideas.for_3d() if i["room"] == "bed2")   # N233: bedroom 2's storage ideas' pieces (STORE)

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]; HITCH = next((a for a in sys.argv if a.startswith("--hitch")), "")   # N654: --hitch=speed only the budget, --hitch=walk only the walk (a machine each)
# N177: --hitch runs only the hitch walk (its own CI job: the site job is near its 40 min)
FEATURES = "--features" in sys.argv   # N257: --features runs only the customisation scenarios (features()), on the phone: its own CI job
SITE = pathlib.Path(ARGS[0] if ARGS else ROOT / "_site").resolve()
SHOTS = ROOT / "_shots"
# a walk from the hall into the living room, up its stairs to the landing (feet at the first floor), back down and out to the hall
WALK = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), seen = [];
  const at = () => { const c = D.camera.position; return [-c.x * 100, c.z * 100]; };
  const go = async (x, z, n, done) => { for (let i = 0; i < n && !done(); i++) { const c = D.camera.position, dx = -x / 100 - c.x, dz = z / 100 - c.z, l = Math.hypot(dx, dz) || 1;
    D.controls.target.set(c.x + dx / l, c.y - 0.05, c.z + dz / l); D.controls.update(); D.walkMove(0, 1, 0, 0.1); if (seen[seen.length - 1] !== D.S.view) seen.push(D.S.view); if (i % 4 == 3) await sl(220); } };
  const settle = async () => { await sl(300); for (let i = 0; i < 150 && D.flying; i++) await sl(200); await sl(300); };   // V1.48: until the fly in ends (a slow machine's frames outlast a fixed wait)
  if (window.DemmaTools && DemmaTools.isOpen()) DemmaTools.close();   // V1.48: no panel re-framing the view while walking
  R3D.set({ view: "hall" }); await settle(); document.querySelector('[data-rmode="stand"]').click(); await settle();
  const legs = [], leg = n => legs.push(n + " " + at().map(Math.round).join(",") + " " + Math.round(D.WALK.feet ?? -1) + " " + D.S.view);
  await go(339, -100, 60, () => at()[1] < -60); leg("in"); await go(400, -66, 20, () => at()[0] > 396); await go(437, -66, 15, () => at()[0] > 432); leg("foot");   // V1.57: to the stairs' foot, not into the cabinet by them (437, -100 was inside it); V2.94: through the narrower door's middle (339), clear of the wider flight's low wall (its corner at z -39)
  await go(437, 600, 40, () => D.WALK.feet > 255 && at()[1] > 215); const top = D.WALK.feet; leg("top");
  await go(437, 205, 10, () => at()[1] < 207); await go(300, 60, 15, () => false); await sl(400); const stay = Math.round(D.WALK.feet); leg("bed2way");   // V1.55: for bedroom 2 from the stairs' top: still on the landing
  await go(437, 230, 15, () => at()[1] > 226);
  await go(330, 230, 12, () => at()[0] < 340); await go(437, 230, 12, () => at()[0] > 432); await go(437, -300, 40, () => at()[1] < -70); leg("down");
  await go(339, -70, 20, () => at()[0] < 344); await go(339, 400, 40, () => at()[1] > 150);   // V2.94: along the room to the door's middle, then out (not across the wider flight's foot)
  leg("out");
  await go(445, 320, 30, () => false); await go(450, 250, 20, () => false); leg("under");   // V1.57: in the hall under the living room's stairs: still the hall
  await go(430, 320, 30, () => at()[1] > 315); await go(430, -90, 160, () => D.WALK.feet < -250); const low = Math.round(D.WALK.feet); leg("lower");   // down the lower stairs: the lower floor
  await go(430, 330, 160, () => D.WALK.feet > -5 && at()[1] > 300); leg("back");
  return { seen, top: Math.round(top), stay, low, end: D.S.view, legs }; }"""
# every visible control has a name; the 3D's label says where you are (the brand's second line)
ACCESS = """() => { const vis = el => { const r = el.getBoundingClientRect(), cs = getComputedStyle(el); return r.width > 0 && r.height > 0 && cs.visibility !== "hidden" && !el.closest("[hidden]"); };
  const noname = [...document.querySelectorAll("button, a[href], [role=button], input, select, textarea")].filter(el => vis(el) && !(el.getAttribute("aria-label") || el.getAttribute("title") || el.textContent || el.value || (el.labels && el.labels[0] && el.labels[0].textContent) || "").trim()).map(el => el.outerHTML.slice(0, 80));
  const c = document.querySelector(".r3d-stage canvas"), place = (document.getElementById("brand-place") || {}).textContent || "";
  return { noname: noname.slice(0, 4), label: c && c.getAttribute("aria-label").startsWith(place) ? "" : (c && c.getAttribute("aria-label")) }; }"""
# every control in the page, shut panels and a card's too: a name a screen reader can say (an icon's word isn't one); none
# with a positive tabindex; on a PC Tab reads the top row before the 3D, and Esc shuts the top card, then the panel, the focus back on its bubble
NAMES = r"""() => { const nm = el => { const l = el.getAttribute("aria-label"); if (l) return l;
    const lb = el.getAttribute("aria-labelledby"); if (lb) return lb.split(/\s+/).map(i => (document.getElementById(i) || {}).textContent || "").join(" ");
    if (el.labels && el.labels.length) return [...el.labels].map(x => x.textContent).join(" ");
    const c = el.cloneNode(true); c.querySelectorAll("[aria-hidden=true], .ms").forEach(x => x.remove()); c.querySelectorAll("img[alt]").forEach(i => i.replaceWith(i.alt));
    return [c.textContent, el.title, /^(button|submit|reset)$/.test(el.type) && el.value, el.placeholder].filter(Boolean).join(" "); };
  const vis = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && !el.closest("[hidden]"); };
  const all = [...document.querySelectorAll("button, [role=button], [role=tab], [role=switch], input:not([type=hidden]), select, textarea, summary, a[href]")];
  const bad = all.filter(el => (el.childNodes.length || vis(el)) && !/[\p{L}\p{N}]/u.test(nm(el)));   // an empty one hidden is filled as it opens
  return { n: all.length, bad: bad.slice(0, 5).map(el => el.outerHTML.slice(0, 120)), pos: [...document.querySelectorAll("[tabindex]")].filter(e => +e.getAttribute("tabindex") > 0).length }; }"""
# Back from a room brings you out to the house (one step, room to room taking its place), not off the site
BACK = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), out = [];
  const settle = async () => { await sl(300); for (let i = 0; i < 150 && D.flying; i++) await sl(200); await sl(300); };
  R3D.set({ view: "kitchen" }); await settle(); R3D.set({ view: "master" }); await settle(); out.push(D.S.view, (history.state || {}).r3d);   // not history.length: an earlier step forward (PERF's) is counted till replaced
  history.back(); await settle(); out.push(D.S.view, location.pathname.endsWith("index.html") || location.pathname.endsWith("/"));
  return out; }"""
# the first floor from overhead fits the screen (flyTo had held it to 6 m), and the figure dropped on bedroom 3 stands you there
FIN3 = """async () => { const sl = ms => new Promise(r => setTimeout(r, ms)), cv = document.querySelector('.r3d canvas'), out = {};   // V2.6 (FINISHES F3)
  const settle = async () => { await sl(300); for (let i = 0; i < 150 && R3D._dbg.flying; i++) await sl(200); await sl(600); };
  const tap = (x, y) => { const r = cv.getBoundingClientRect(), o = { clientX: r.left + x, clientY: r.top + y, bubbles: true, pointerId: 1, button: 0, isPrimary: true, pointerType: 'mouse' };
    cv.dispatchEvent(new PointerEvent('pointerdown', o)); cv.dispatchEvent(new PointerEvent('pointerup', o)); cv.dispatchEvent(new MouseEvent('click', o)); };
  const card = () => { const a = document.querySelector('#r3d-act'); return a && !a.hidden ? a.querySelector('#r3d-act-h').textContent : null; };
  for (const [view, name] of [['bed2', 'Bedroom 2'], ['master', 'Master bedroom'], ['kitchen', 'Kitchen']]) {
    R3D.set({ view }); await settle(); let got = null;
    for (const fy of [0.3, 0.2, 0.4, 0.15]) { for (const fx of [0.15, 0.85, 0.3, 0.7, 0.5]) { tap(cv.clientWidth * fx, cv.clientHeight * fy); await sl(700);   // V2.42: a mouse click's card waits out a double-click (380 ms)
      const h = card(); if (h && h.startsWith(name + ': the') && /wall/.test(h)) { got = h; break; }   /* a wall's card, not the kitchen's splashback (main's run 923) */ const c = document.querySelector('#r3d-act button'); if (h && c) c.click(); await sl(150); } if (got) break; }
    if (got) { const sw = document.querySelector('[data-finc="#899081"]'); if (sw) sw.click(); await sl(300);
      const kept = JSON.stringify((R3D._dbg.S.fin || {})); out[view] = [got, kept.includes('#899081')];
      const un = document.querySelector('#r3d-hist [data-hist=undo]'); if (un) un.click(); await sl(200); const c = document.querySelector('#r3d-act button'); if (c) c.click(); await sl(150); }
    else out[view] = [null, false]; }
  return out; }"""
DROP = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), cv = document.querySelector('.r3d canvas');
  const settle = async () => { await sl(300); for (let i = 0; i < 150 && D.flying; i++) await sl(200); await sl(300); };
  if (window.DemmaTools && DemmaTools.isOpen()) DemmaTools.close();
  R3D.set({ view: 'house' }); await settle(); document.querySelector('[data-hfloor=first]').click(); await sl(500); document.querySelector('[data-hfview=top]').click(); await settle();
  const scr = id => { const r = D.H3.rooms[id], v = new D.THREE.Vector3(-(r[0] + r[1]) / 2 / 100, r[4] / 100, (r[2] + r[3]) / 2 / 100).project(D.camera); return [(v.x + 1) / 2 * cv.clientWidth, (1 - v.y) / 2 * cv.clientHeight]; };
  const off = ['bed3', 'master', 'bed2', 'bathroom', 'landing'].filter(id => { const [x, y] = scr(id); return x < 0 || y < 0 || x > cv.clientWidth || y > cv.clientHeight; });
  const b = document.getElementById('r3d-peg'), r = b.getBoundingClientRect(), c = cv.getBoundingClientRect(), [x, y] = scr('bed3');
  const o = (X, Y) => ({ clientX: X, clientY: Y, bubbles: true, pointerId: 9, button: 0, isPrimary: true });
  b.dispatchEvent(new PointerEvent('pointerdown', o(r.left + 10, r.top + 10))); b.dispatchEvent(new PointerEvent('pointermove', o(r.left - 30, r.top - 30)));
  b.dispatchEvent(new PointerEvent('pointermove', o(c.left + x, c.top + y))); const gb = () => (document.querySelector('.r3d-pegghost b') || {}).textContent; for (let i = 0; i < 50 && !gb(); i++) await sl(100); const said = gb();   // V1.54: worked out on the next frame
  b.dispatchEvent(new PointerEvent('pointerup', o(c.left + x, c.top + y))); await settle();
  return { off, said, view: D.S.view, mode: D.RMODE, eye: Math.round(D.camera.position.y * 100) };
}"""
# a phone's double-tap, sent as real touches: on the master bedroom's bed from overhead (the first tap opens the bed's card at the
# foot of the screen, its click mustn't press it, and the second tap still counts), then where it stood you
TAPAT = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), cv = document.querySelector('.r3d canvas');
  const settle = async () => { await sl(300); for (let i = 0; i < 150 && D.flying; i++) await sl(200); await sl(300); };
  R3D.set({ view: 'house' }); await settle(); document.querySelector('[data-hfloor=first]').click(); await sl(500); document.querySelector('[data-hfview=top]').click(); await settle();
  const r = D.H3.rooms.master, v = new D.THREE.Vector3(-(r[0] + r[1]) / 2 / 100, r[4] / 100, (r[2] + r[3]) / 2 / 100).project(D.camera), c = cv.getBoundingClientRect();
  return [c.left + (v.x + 1) / 2 * cv.clientWidth, c.top + (1 - v.y) / 2 * cv.clientHeight + 15]; }"""
STOOD = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)); for (let i = 0; i < 100 && D.S.view === 'house'; i++) await sl(200);   // the taps wait behind a slow frame: on CI it was read as the flight began (27 Dec)
  await sl(300); for (let i = 0; i < 150 && D.flying; i++) await sl(200); await sl(300);
  return { view: D.S.view, mode: D.RMODE, card: D.actId, eye: Math.round(D.camera.position.y * 100) }; }"""
# through every door between two rooms you stand in, both ways: you end in the far room's view at its floor (bedroom 3's chair
# and three doorways' hairline floor gaps stopped a walk dead); the cupboards' doors aren't walked
DOORS = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), M = 0.01;
  const settle = async () => { await sl(300); for (let i = 0; i < 150 && D.flying; i++) await sl(150); await sl(200); };
  if (window.DemmaTools && DemmaTools.isOpen()) DemmaTools.close();
  const RV = { living: "livstand", kitchen: "kitchen", bed3: "office", bed2: "bed2", master: "master", bathroom: "bath", landing: "landing", hall: "hall", wc: "wc", lower_landing: "kitchen" };
  const roomOf = (x, y, z) => { const L = D.H3.living.box; if (x > L[0] && x < L[1] && z > L[2] && z < L[3] && y > -30 && y < 240) return "living";
    for (const [id, r] of Object.entries(D.H3.rooms)) if (RV[id] && x >= r[0] && x <= r[1] && z >= r[2] && z <= r[3] && y >= r[4] - 30 && y <= r[4] + 240) return id; return null; };
  const bad = []; let n = 0;
  for (const [id, it] of Object.entries(D.H3.items)) {
    if (it.k !== "door" || !it.op || /cupboard|airing/.test(id)) continue;
    const o = it.op, mid = (o.a + o.b) / 2, fy = o.y0, P = s => o.axis === "x" ? [mid, o.line + s] : [o.line + s, mid], A = P(-60), B = P(60);
    const ra = roomOf(A[0], fy + 1, A[1]), rb = roomOf(B[0], fy + 1, B[1]); if (!ra || !rb || ra === rb) continue;
    for (const [S0, S1, r1, r0] of [[A, B, rb, ra], [B, A, ra, rb]]) {
      R3D.set({ view: RV[r0] }); await settle(); if (RV[r0] !== "livstand") { document.querySelector('[data-rmode=stand]').click(); await settle(); }
      D.camera.position.set(-S0[0] * M, (fy + 160) * M, S0[1] * M); D.WALK.feet = fy; D.controls.target.set(-S1[0] * M, (fy + 150) * M, S1[1] * M); D.controls.update();
      for (let i = 0; i < 60; i++) { const c = D.camera.position, dx = -S1[0] * M - c.x, dz = S1[1] * M - c.z, l = Math.hypot(dx, dz); if (l < 0.06) break;
        D.controls.target.set(c.x + dx / l, c.y - 0.05, c.z + dz / l); D.controls.update(); D.walkMove(0, 1, 0, 0.1); if (i % 5 == 4) await sl(40); }
      await sl(300); n++;
      if (D.S.view !== RV[r1] || Math.abs(D.WALK.feet - fy) > 10) bad.push(`${id} ${r0}->${r1}: ended in ${D.S.view} at ${Math.round(D.WALK.feet)}`);
    }
  }
  return { n, bad };
}"""
LAMPS = """async () => { const D = R3D._dbg, ds = window.DemmaStore, sl = ms => new Promise(r => setTimeout(r, ms)), ids = ['add.figlamp', 'add.rpglamp'];   // N380
  for (let i = 0; i < 100 && !ids.every(k => D.HEDITS[k]); i++) await sl(150); const put = ids.map(k => (D.HEDITS[k] || {}).add || null);
  for (const k of ids) await ds.del('edits', k + '~add');   // taken out, as Take it out does: the scenarios after start from the plan
  for (let i = 0; i < 100 && ids.some(k => D.HEDITS[k]); i++) await sl(150);
  return { put, gone: !ids.some(k => D.HEDITS[k]) };
}"""
SIZE = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), cv = document.querySelector('.r3d canvas');
  if (window.DemmaTools) window.DemmaTools.close();
  R3D.set({ view: 'office' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  const it = Object.values(D.PICK).flat().find(q => q.id === 'office.desk'); if (!it) return { err: 'no desk in PICK' };
  const c = it.b.getCenter(new D.THREE.Vector3()).project(D.camera), r = cv.getBoundingClientRect();
  const o = { clientX: r.left + (c.x + 1) / 2 * cv.clientWidth, clientY: r.top + (1 - c.y) / 2 * cv.clientHeight, bubbles: true, pointerId: 1, button: 0, isPrimary: true };
  cv.dispatchEvent(new PointerEvent('pointerdown', o)); cv.dispatchEvent(new PointerEvent('pointerup', o)); await sl(600);   // V1.54: past the card's first 350 ms (a tap's own click)
  const base = Object.keys(D.HEDITS).length;   // N385: the plan's own storage ideas (the hall's peg rail and shelf) are edits too
  const card = D.actId, b = document.querySelector('#r3d-act [data-actopen^="hsize:"]'); if (!b) return { card };
  b.click(); await sl(200); document.querySelector('#r3d-act [data-hstep="w"][data-by="1"]').click(); await sl(600);
  const row = JSON.parse(localStorage.getItem('demma-v1:edits') || '{}')['office.desk~w'], ed = !!D.HEDITS['office.desk'];
  const listed = !document.getElementById('ms-edits').hidden && document.getElementById('ms-elist').textContent.includes('The oak desk');   // V1.51: Measure lists it
  document.querySelector('#r3d-act [data-hreset]').click(); await sl(600);
  return { card, row: row ? row.value : null, ed, listed, after: Object.keys(D.HEDITS).length - base, gone: document.getElementById('ms-edits').hidden };
}"""
SWAP = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), cv = document.querySelector('.r3d canvas'), q = s => document.querySelector(s), ds = window.DemmaStore;
  const wait = async f => { for (let i = 0; i < 200 && !f(); i++) await sl(150); return !!f(); };
  R3D.set({ view: 'master' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  const it = Object.values(D.PICK).flat().find(p => p.id === 'master.chest'); if (!it) return { err: 'no chest in PICK' };
  const r = cv.getBoundingClientRect(), C = it.b.getCenter(new D.THREE.Vector3()), S = it.b.getSize(new D.THREE.Vector3());   // N257: the centre, then points across its box (from the plan's view on a first visit the bed hides the chest's middle)
  for (const [fx, fy, fz] of [[0, 0, 0], [0, 0.3, 0], [0.3, 0.3, 0.3], [-0.3, 0.3, 0.3], [0.3, 0.3, -0.3], [-0.3, 0.3, -0.3], [0, 0.4, 0.3], [0, 0.4, -0.3]]) {
    const c = new D.THREE.Vector3(C.x + fx * S.x, C.y + fy * S.y, C.z + fz * S.z).project(D.camera);
    const o = { clientX: r.left + (c.x + 1) / 2 * cv.clientWidth, clientY: r.top + (1 - c.y) / 2 * cv.clientHeight, bubbles: true, pointerId: 1, button: 0, isPrimary: true };
    cv.dispatchEvent(new PointerEvent('pointerdown', o)); cv.dispatchEvent(new PointerEvent('pointerup', o)); await sl(600);
    if (D.actId === 'hitem:master.chest') break; if (D.actId) { const x = q('#r3d-act .x'); x && x.click(); await sl(300); } }
  const b = q('#r3d-act [data-actopen^="hswap:"]'); if (!b) return { card: D.actId }; b.click(); await sl(200); q('#r3d-act [data-hswapgo$=":1"]').click();
  const swapped = await wait(() => D.HEDITS['master.chest'] && D.HEDITS['master.chest'].swap === 'chest3' && D.PICK.first.some(p => p.id === 'master.chest'));
  await ds.put('edits', 'add.check~add', { item: 'add.check', field: 'add', value: 'plant', room: 'master', x: 240, z: 220, y: 260 });
  const added = await wait(() => D.PICK.first.some(p => p.id === 'add.check'));
  await Promise.all(Object.entries(ds.rows('edits')).filter(([, v]) => v && /^(master[.]chest|add[.]check)$/.test(v.item)).map(([k]) => ds.del('edits', k)));
  const gone = await wait(() => !D.PICK.first.some(p => p.id === 'add.check') && !D.HEDITS['master.chest']);
  if (D.actId) { q('#r3d-act .x').click(); await sl(300); }
  const pl = s => q('#r3d-act [data-finplant="' + s + '"]');   // N5: the room's plant, from its Designs (N551)
  for (let i = 0; i < 3 && !pl('snake'); i++) { D.openAct('dg:bed2:plant'); await sl(600); await wait(() => pl('snake')); }
  if (!pl('snake')) return { swapped, added, gone, err: 'no plant in Designs', card: D.actId, h: (q('#r3d-act-h') || {}).textContent };
  await sl(600); pl('snake').click();   // a fresh button: the card draws again just after it opens
  const planted = await wait(() => D.PICK.first.some(p => p.id === 'plant.bed2')) && JSON.stringify(R3D.finishes().bed2 || {}).includes('snake');
  q('#r3d-act [data-finplant=""]').click(); const unplanted = await wait(() => !D.PICK.first.some(p => p.id === 'plant.bed2'));
  D.openAct('fin:bed2:5'); await wait(() => q('#r3d-act [data-finf="oak"]'));   // the floor's own card (Designs no longer holds floors, N552)
  const fl = () => [q('#r3d-act-h').textContent, ((JSON.parse(localStorage.getItem('mw18-3d') || '{}').fin || {}).bed2 || {})[5]];   // N209: the floor's card, and what's kept
  const f0 = fl(); q('#r3d-act [data-finf="oak"]').click(); await sl(300); const f1 = fl(); q('#r3d-act [data-finf="plan"]').click(); await sl(300); const f2 = fl();
  const floor = [f0[0], f0[1], f1[0], f1[1], f2[1]].join('|'); if (D.actId) q('#r3d-act .x').click();
  return { swapped, added, gone, planted, unplanted, floor };
}"""
WOOD = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s);   // N213, N216: a code typed on a wall's card, then the room's woodwork
  const kept = s => ((JSON.parse(localStorage.getItem('mw18-3d') || '{}').fin || {}).bed2 || {})[s] || null, was = [kept(0), kept(17)];
  D.openAct('fin:bed2:0'); await sl(600); const h = q('#r3d-act [data-finhex]'); if (!h) return { err: 'no code field' };
  q('#r3d-act [data-finsc="wall"]') && q('#r3d-act [data-finsc="wall"]').click(); await sl(200);
  const f = q('#r3d-act [data-finhex]'); f.value = '3a6b5a'; f.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })); await sl(500);
  const wall = kept(0), title = q('#r3d-act-h').textContent;
  const wb = q('#r3d-act [data-hmpart="17"]'); if (!wb) return { wall, err: 'no Woodwork button' };
  wb.click(); await sl(500); const wt = q('#r3d-act-h').textContent, yours = !!q('#r3d-act [aria-label="Your colours"] [data-finc="#3a6b5a"]');
  q('#r3d-act [aria-label="Your colours"] [data-finc="#3a6b5a"]').click(); await sl(400); const wood = kept(17);
  const ab = [...document.querySelectorAll('#r3d-act button')].find(b => ['As planned', "The plan's"].includes(b.textContent.trim())); ab && ab.click(); await sl(300);
  const back = kept(17); for (let i = 0; i < 3; i++) { const u = q('#r3d-hist [data-hist=undo]'); if (u) u.click(); await sl(300); }   // the three changes undone
  const restored = kept(0) === was[0] && kept(17) === was[1]; if (D.actId) q('#r3d-act .x').click();
  return { wall, wt, yours, wood, back, restored };
}"""
EACH = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s);   // N214: the master's cupboard face and the alcove beside it, each its own; This room; bedroom 2's slopes
  const kept = r => ((JSON.parse(localStorage.getItem('mw18-3d') || '{}').fin || {})[r] || {}), was = JSON.stringify([kept('master'), kept('bed2')]);
  const put = async (id, sc, hex) => { D.openAct(id); await sl(600); const b = q(`#r3d-act [data-finsc="${sc}"]`); if (b) { b.click(); await sl(300); }
    const f = q('#r3d-act [data-finhex]'); f.value = hex; f.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })); await sl(600); return q('#r3d-act-h').textContent; };
  const t1 = await put('fin:master:31', 'wall', '3a6b5a'), t2 = await put('fin:master:30', 'wall', 'c98a5e'), both = [kept('master')[31], kept('master')[30]];
  await put('fin:master:30', 'room', 'dbffc8'); const room = [kept('master')[31] || null, kept('master')[0]];
  D.openAct('fin:bed2:29'); await sl(600); const st = q('#r3d-act-h').textContent; q('#r3d-act [data-finslope="walls"]').click(); await sl(500); const slope = kept('bed2')[29];
  for (let i = 0; i < 4; i++) { const u = q('#r3d-hist [data-hist=undo]'); if (u) u.click(); await sl(400); }   // the four changes undone
  const restored = JSON.stringify([kept('master'), kept('bed2')]) === was; if (D.actId) q('#r3d-act .x').click();
  return { t1, t2, both, room, st, slope, restored };
}"""
# N217: in bedroom 2, the chair-bed swapped for an armchair (its card says it fits), the Kallax for a bookcase (it says the slope), the
# L desk for the long desk (its riders: the monitors on its top, the interface and the headphones hidden), then all back as planned
FITS = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), ds = window.DemmaStore;
  { const F = R3D.finishes(); if (F.bed2 && F.bed2[120]) { delete F.bed2[120]; R3D.setFinishes(F); await new Promise(r => setTimeout(r, 1200)); } }   // 29 Dec: her base lays bedroom 2 out with her own bed; these checks start from the chair-bed (As now)
  const wait = async f => { for (let i = 0; i < 200 && !f(); i++) await sl(150); return !!f(); };
  R3D.set({ view: 'bed2' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  const swap = async (id, key) => { D.openAct('hitem:' + id); await sl(600); const b = q('#r3d-act [data-actopen^="hswap:"]'); if (!b) return 'no Swap it';
    b.click(); await sl(200); q('#r3d-act [data-hswapgo$=":1"]').click();
    return await wait(() => D.HEDITS[id] && D.HEDITS[id].swap === key && D.PICK.first.some(p => p.id === id)) ? (await sl(300), q('#r3d-act-st').textContent) : 'not swapped'; };
  const fits = await swap('music.chairbed', 'armchair'), big = await swap('music.kallax', 'bookcase'), E = D.HEDITS;
  D.openAct('hitem:music.desk'); await sl(600); q('#r3d-act [data-actopen^="hswap:"]').click(); await sl(200);
  for (let i = 0; i < 20 && (E['music.desk'] || {}).swap !== 'desklong'; i++) { const was = (E['music.desk'] || {}).swap;   // N219: › to the long desk (the shops' desks come after it)
    q('#r3d-act [aria-label="The next one"]').click(); await wait(() => (E['music.desk'] || {}).swap !== was); await sl(200); }
  const rid = await wait(() => E['music.desk'] && E['music.desk'].swap === 'desklong' && E['music.monitors'])
    && !E['music.monitors'].removed && Math.abs(E['music.monitors'].to[1] - E['music.desk'].to[4]) < 1 && E['music.interface'].removed && E['music.headphones'].removed;
  for (const k of ['music.chairbed', 'music.kallax', 'music.desk']) { D.openAct('hitem:' + k); await sl(400); q('#r3d-act [data-hreset]').click(); await sl(300); }
  const back = await wait(() => !Object.keys(E).some(k => /^music[.]/.test(k))) && !Object.values(ds.rows('edits')).some(v => v && /^music[.]/.test(v.item));
  if (D.actId) q('#r3d-act .x').click();
  return { fits, big, rid, back };
}"""
# N233 (N219): bedroom 2's chair-bed swapped for Habitat's first seat from its Shops chip: its line, its page; then as planned
SHOP = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), ds = window.DemmaStore, E = D.HEDITS, id = 'music.chairbed';
  { const F = R3D.finishes(); if (F.bed2 && F.bed2[120]) { delete F.bed2[120]; R3D.setFinishes(F); await new Promise(r => setTimeout(r, 1200)); } }   // 29 Dec: her base lays bedroom 2 out with her own bed; these checks start from the chair-bed (As now)
  const wait = async f => { for (let i = 0; i < 200 && !f(); i++) await sl(150); return !!f(); };
  R3D.set({ view: 'bed2' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  D.openAct('hitem:' + id); await sl(600); q('#r3d-act [data-actopen^="hswap:"]').click(); await sl(300);
  const chip = [...document.querySelectorAll('#r3d-act [aria-label="Shops"] button')].find(b => b.textContent === 'Habitat'); if (!chip) return { err: 'no Habitat chip' };
  chip.click(); const swapped = await wait(() => E[id] && E[id].swap && D.PICK.first.some(p => p.id === id)); await sl(300);
  const a = q('#r3d-act a[target="_blank"]'), line = q('#r3d-act-st').textContent, link = a && [new URL(a.href).host, a.rel, a.textContent];
  D.openAct('hitem:' + id); await sl(400); q('#r3d-act [data-hreset]').click();
  const back = await wait(() => !E[id]) && !Object.values(ds.rows('edits')).some(v => v && v.item === id); if (D.actId) q('#r3d-act .x').click();
  return { swapped, line, link, back };
}"""
# N233 (N220): the living room's rug swapped as the house's pieces are (Swap it, ›): drawn, kept; their sofa's card has no Swap it; then as planned
LIVSWAP = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), it = D.MOV.rug, sw = () => (D.S.layout.rug || {}).sw;
  const wait = async f => { for (let i = 0; i < 200 && !f(); i++) await sl(150); return !!f(); };
  R3D.set({ view: 'room' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  D.openAct('mov:sofa'); await sl(500); const sofa = !!q('#r3d-act [data-actopen^="lswap:"]');
  D.openAct('mov:rug'); await sl(500); const b = q('#r3d-act [data-actopen="lswap:rug"]'); if (!b) return { sofa, err: 'no Swap it on the rug' };
  b.click(); await sl(300); q('#r3d-act [data-lswapgo="rug:1"]').click();
  const swapped = await wait(() => sw() && it.swk === sw() && it.swg && it.swg.parent === it.pivot && it.g0.parent !== it.pivot); await sl(300);
  const line = q('#r3d-act-st').textContent, kept = ((JSON.parse(localStorage.getItem('mw18-3d') || '{}').layout || {}).rug || {}).sw === sw();
  q('#r3d-act [data-lswapgo="rug:0"]').click();
  const back = await wait(() => !sw() && !it.swk && it.g0.parent === it.pivot && !it.swg); if (D.actId) q('#r3d-act .x').click();
  return { sofa, swapped, line, kept, back };
}"""
# N233 (N223): bedroom 2's floor card, More, Storage ideas, All: each piece drawn, none in a walk or a space kept clear; then None
STORE = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), H = D.H3;
  const wait = async f => { for (let i = 0; i < 200 && !f(); i++) await sl(150); return !!f(); };
  R3D.set({ view: 'bed2' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  const ids = () => [...new Set(D.PICK.first.map(p => p.id))].filter(k => /^idea[.]/.test(k) && H.items[k] && H.items[k].look === 'bed2'), all = H.storage.filter(i => i.room === 'bed2').reduce((n, i) => n + i.parts.length, 0);
  D.openAct('dg:bed2:ideas'); await sl(600);   // N551: a room's storage ideas are in its Designs
  const b = q('#r3d-act [aria-label="Storage ideas"] [data-finidea="*"]'); if (!b) return { err: 'no Storage ideas in Designs' }; b.click();
  await wait(() => ids().length >= all); await sl(300); const n = ids().length;
  const over = (p, k) => [0, 1, 2].every(j => p[j] < k[j + 3] - 1 && p[j + 3] > k[j] + 1), inway = ids().flatMap(k => (H.fit.keep || []).filter(([, c]) => over(H.items[k].b, c)).map(([w]) => k + ': ' + w));
  q('#r3d-act [aria-label="Storage ideas"] [data-finidea=""]').click();
  const hidden = await wait(() => !ids().length) && !(D.finAll().bed2 || {})[28]; if (D.actId) q('#r3d-act .x').click();
  return { n, inway, hidden };
}"""
IDEAS = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), H = D.H3;   // N244
  const wait = async f => { for (let i = 0; i < 200 && !f(); i++) await sl(150); return !!f(); };
  try { localStorage.removeItem('dh-fin-schemes'); } catch (e) {}
  R3D.set({ view: 'bed2' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  const room = q('#r3d-dt-room'); if (!room) return { err: 'no Room in the dock' };   // N366: Ideas from the dock's Room, the room card's Ideas
  const mine = () => Object.keys(H.items).filter(k => H.items[k].r === 'bed2' && (/^add[.]ix/.test(k) || /^idea[.]/.test(k)));
  room.click(); await wait(() => q('#r3d-act [data-hereix]')); await sl(400);   // N801: the house menu opens on the room's Designs, its set-ups in there
  const ix = q('#r3d-act [data-hereix]'); if (!ix) return { err: 'no Shop set-ups on the room card or its Designs' };
  ix.click(); await wait(() => mine().length); await sl(600);   // past the card's 350 ms tap guard
  const card = String(D.actId).startsWith('ix:bed2'), line = q('#r3d-act-st').textContent, n0 = mine().length;
  const over = (p, k) => [0, 1, 2].every(j => p[j] < k[j + 3] - 1 && p[j + 3] > k[j] + 1), inway = mine().flatMap(k => (H.fit.keep || []).filter(([, c]) => over(H.items[k].b, c)).map(([w]) => k + ': ' + w));
  q('#r3d-act [aria-label="The next one"]').click(); await sl(600); const next = q('#r3d-act-st').textContent !== line;
  const n1 = mine().length, ad = q('#r3d-act [data-ixadd]'); if (ad) ad.click(); await wait(() => !ad || mine().length > n1); const more = !ad || mine().length > n1;   // no + Add button once the room has no free spot (bedroom 2's Designs took them)
  q('#r3d-act [data-ixkeep]').click(); await sl(200); let kept = 0; try { kept = JSON.parse(localStorage.getItem('dh-fin-schemes') || '[]').length; } catch (e) {}
  q('#r3d-theirs [data-lookmine]').click(); const back = await wait(() => !mine().length) && !D.actId;
  try { localStorage.removeItem('dh-fin-schemes'); } catch (e) {}
  return { card, line: /^[^·]+ · \\d+ pieces? · £\\d/.test(line), drawn: n0 > 0, inway, next, more, kept, back };
}"""
IDEAS2 = """async () => { const D = R3D._dbg, H = D.H3, bad = [], n = {};   // N292: every room's set-ups, each piece in a place that takes it
  await D.ixData(); if (!D.HPL) return { err: 'no places in data/ideas.json' };
  const over = (p, k) => [0, 1, 2].every(j => p[j] < k[j + 3] - 1 && p[j + 3] > k[j] + 1);
  for (const room of ['kitchen', 'bed3', 'bed2', 'master', 'bathroom', 'landing', 'hall', 'garage', 'wc', 'garden']) {
    const r = (H.rooms || {})[room] || (H.yard || {})[room]; if (!r) { bad.push(room + ': no room'); continue; }
    for (const s of D.ixSetups(room).slice(1)) { const boxes = [];
      for (const [q, x, z] of s.adds) { const C = D.HCAT[q] || {}, tag = `${room} ${s.n}: ${C.n}`; n[room] = (n[room] || 0) + 1;
        if (!D.placeAt(room, x, z, C.k)) { bad.push(tag + ' in no place that takes it'); continue; }
        if (C.made) continue;   // made to fit: drawn to its own place's size (house/bespoke.py checks it)
        const sp = D.placeSpot(room, q, x, z, r[4], null, [], k => /^add[.]/.test(k), 1); if (!sp) { bad.push(tag + ': no room there'); continue; }
        const hit = C.k === 'rug' ? [] : boxes.filter(b => over(sp[3], b)); if (hit.length) bad.push(tag + ' on another piece');
        if (C.k !== 'rug') boxes.push(sp[3]); } } }
  return { n, bad };
}"""
# N225: the WC's tiles from their card: zellige, then charcoal grout (the material's own map swapped, costed), held: the plan's, The
# plan's, Undo, The plan's; then its toilet swapped for Wickes's first (a close coupled one from the floor) and its basin for the corner
# one (hung at the old one's rim, in the nearer corner: by the door, so its card says the swing), then as planned
TILE = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), E = D.HEDITS, ds = window.DemmaStore;
  const wait = async f => { for (let i = 0; i < 200 && !f(); i++) await sl(150); return !!f(); }, kept = () => D.finAll().wc || {};
  R3D.set({ view: 'wc' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  let m = null; D.scene.traverse(o => { if (!m && o.isMesh && o.material && (o.material.userData || {}).hk === 'tile_w') m = o.material; }); if (!m) return { err: 'no WC tiles' };
  const map0 = m.map; D.openAct('fin:wc:90'); await sl(600); const title = q('#r3d-act-h').textContent, plan = q('#r3d-act-st').textContent;
  q('#r3d-act [data-tile="zellige"]').click(); await sl(400); q('#r3d-act [data-grout="charcoal"]').click(); await sl(400);
  const st = q('#r3d-act-st').textContent, kp = [kept()[90], kept()[91]], drawn = m.map !== map0 && m.map.image.width >= 512;
  q('#r3d-act [data-finhold]').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); await sl(200); const held = m.map === map0;
  q('#r3d-act').dispatchEvent(new PointerEvent('pointerup', { bubbles: true })); await sl(200); const again = m.map !== map0;
  q('#r3d-act [data-tileplan]').click(); await sl(300); const gone = !kept()[90] && m.map === map0;
  q('#r3d-hist [data-hist=undo]').click(); await sl(300); const undone = kept()[90]; q('#r3d-act [data-tileplan]').click(); await sl(300);
  const swap = async (id, n) => { D.openAct('hitem:' + id); await sl(600); const b = q('#r3d-act [data-actopen^="hswap:"]'); if (!b) return 'no Swap it';
    b.click(); await sl(300);
    for (let i = 1; i <= n; i++) { const was = (E[id] || {}).swap, nx = q(`#r3d-act [data-hswapgo="${id}:${i}"]`); if (!nx) return 'no › to ' + i;   // › one at a time (only the next is on the card)
      nx.click(); if (!await wait(() => E[id] && E[id].swap && E[id].swap !== was)) return 'not swapped'; await sl(200); }
    return await wait(() => Object.values(D.PICK).some(L => L.some(p => p.id === id))) ? (await sl(300), [q('#r3d-act-h').textContent, q('#r3d-act-st').textContent]) : 'not drawn'; };
  const toilet = await swap('wc.toilet', 1), basin = await swap('wc.basin', 3);
  for (const k of ['wc.toilet', 'wc.basin']) { D.openAct('hitem:' + k); await sl(400); q('#r3d-act [data-hreset]').click(); await sl(300); }
  const back = await wait(() => !E['wc.toilet'] && !E['wc.basin']) && !Object.values(ds.rows('edits')).some(v => v && /^wc[.]/.test(v.item)); if (D.actId) q('#r3d-act .x').click();
  return { title, plan, st, kp, drawn, held, again, gone, undone, toilet, basin, back };
}"""
# N227: bedroom 2's window dressed its own way from its card (a Roman blind, then deep blue): drawn, kept, in the look link; The plan's,
# Undo, The plan's
WIN = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), id = 'win:bed2:0';
  const wait = async f => { for (let i = 0; i < 200 && !f(); i++) await sl(150); return !!f(); };
  const kept = () => ((JSON.parse(localStorage.getItem('mw18-3d') || '{}').fin || {}).bed2 || {})[70] || null;
  const n = () => { let c = 0; D.scene.traverse(o => { if (o.isMesh && o.userData.win === id && o.visible) c++; }); return c; };
  R3D.set({ view: 'bed2' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  D.openAct(id); await sl(600); const title = q('#r3d-act-h').textContent, plan = q('#r3d-act-st').textContent;
  q('#r3d-act [data-winkind="roman"]').click(); await sl(400); q('#r3d-act [data-winfab="blue"]').click(); await sl(600);
  const st = q('#r3d-act-st').textContent, k1 = kept(), drawn = n(); if (D.actId) q('#r3d-act .x').click(); await sl(200);
  navigator.clipboard.writeText = u => { window.__link = u; return Promise.resolve(); }; window.__link = null; document.getElementById('r3d-link').click(); await wait(() => window.__link);
  D.openAct(id); await sl(600); q('#r3d-act [data-winplan]').click(); await sl(500); const back = [kept(), n(), q('#r3d-act-st').textContent];
  q('#r3d-hist [data-hist=undo]').click(); await sl(500); const undone = [kept(), n()];
  q('#r3d-act [data-winplan]').click(); await sl(500); const left = kept(); if (D.actId) q('#r3d-act .x').click();
  return { title, plan, st, k1, drawn, back, undone, left, link: window.__link };
}"""
# N230: a kitchen bar stool swapped for IKEA's STIG from its Shops chip (its line says it fits), then as planned
STOOL = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), ds = window.DemmaStore, E = D.HEDITS, id = 'kitchen.stool';
  const wait = async f => { for (let i = 0; i < 200 && !f(); i++) await sl(150); return !!f(); };
  R3D.set({ view: 'kitchen' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  D.openAct('hitem:' + id); await sl(600); const b = q('#r3d-act [data-actopen^="hswap:"]'); if (!b) return { err: 'no Swap it on the stool' }; b.click(); await sl(300);
  const chip = [...document.querySelectorAll('#r3d-act [aria-label="Shops"] button')].find(x => x.textContent === 'IKEA'); if (!chip) return { err: 'no IKEA chip' };
  chip.click(); const swapped = await wait(() => E[id] && E[id].swap && Object.values(D.PICK).some(L => L.some(p => p.id === id))); await sl(300);   // whichever floor it's on
  const name = q('#r3d-act-h').textContent, line = q('#r3d-act-st').textContent;
  D.openAct('hitem:' + id); await sl(400); q('#r3d-act [data-hreset]').click();
  const back = await wait(() => !E[id]) && !Object.values(ds.rows('edits')).some(v => v && v.item === id); if (D.actId) q('#r3d-act .x').click();
  return { swapped, name, line, back };
}"""
# N226: bedroom 2's door as a shaker with black knobs (This door), then All doors four panel; drawn in its part; The plan's, Undo, The plan's
DOOR = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), pk = 'door.bed2_door';
  const st = () => q('#r3d-act-st').textContent.split(' · ').slice(1).join(' · '), kept = () => JSON.stringify(D.finAll().doors || null), n = () => D.HPARTS[pk].g.children.filter(c => c.userData.door226).length;
  R3D.set({ view: 'landing' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  D.openAct('hdoor:' + pk); await sl(600); const plan = st();
  q('#r3d-act [data-doorsc="door"]').click(); await sl(200); q('#r3d-act [data-doorst="shaker"]').click(); await sl(500); q('#r3d-act [data-doorh="knob"]').click(); await sl(500);
  const one = [st(), kept(), n()];
  q('#r3d-act [data-doorsc="all"]').click(); await sl(200); q('#r3d-act [data-doorst="four"]').click(); await sl(500); const all = [st(), kept()];
  q('#r3d-act [data-doorplan]').click(); await sl(500); const back = [kept(), n()];
  q('#r3d-hist [data-hist=undo]').click(); await sl(500); const undone = kept(); q('#r3d-act [data-doorplan]').click(); await sl(500);
  q('#r3d-act [data-doorsc="door"]').click(); const left = kept(); if (D.actId) q('#r3d-act .x').click();
  return { plan, one, all, back, undone, left };
}"""
# N224: the kitchen's units from a unit's card (Fronts and worktop): navy fronts, brass handles, a white quartz-effect worktop; The plan's,
# Undo, The plan's
KIT = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s);
  const kept = () => { const o = D.finAll().kitchen || {}; return [o[92] || null, o[93] || null, o[94] || null]; };
  R3D.set({ view: 'kitchen' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  D.openAct('hitem:kitchen.units'); await sl(600); const b = q('#r3d-act [data-actopen="fin:kitchen:92"]'); if (!b) return { err: 'no Fronts and worktop' }; b.click(); await sl(600);
  const plan = [q('#r3d-act-h').textContent, q('#r3d-act-st').textContent];
  for (const s of ['[data-kitf="navy"]', '[data-kith="brass"]', '[data-kitt="quartz"]']) { q('#r3d-act ' + s).click(); await sl(500); }
  const mine = [q('#r3d-act-st').textContent, kept()];
  q('#r3d-act [data-kitplan]').click(); await sl(500); const back = kept(); q('#r3d-hist [data-hist=undo]').click(); await sl(500); const undone = kept();
  q('#r3d-act [data-kitplan]').click(); await sl(500); const left = kept(); if (D.actId) q('#r3d-act .x').click();
  return { plan, mine, back, undone, left };
}"""
# N218: tap bedroom 2's floor, Add a piece here, Shelves: a bookcase stands back to a wall and fits; the look link (Link) carries it
ADD = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), cv = document.querySelector('.r3d canvas'), q = s => document.querySelector(s), ds = window.DemmaStore;
  { const F = R3D.finishes(); if (F.bed2 && F.bed2[120]) { delete F.bed2[120]; R3D.setFinishes(F); await new Promise(r => setTimeout(r, 1200)); } }   // 29 Dec: her base lays bedroom 2 out with her own bed; these checks start from the chair-bed (As now)
  const wait = async f => { for (let i = 0; i < 200 && !f(); i++) await sl(150); return !!f(); };
  R3D.set({ view: 'bed2' }); await sl(800); for (let i = 0; i < 300 && D.flying; i++) await sl(100); await sl(300);
  let card = null; const tried = [D.flying, D.S.view, [D.camera.position.x, D.camera.position.y, D.camera.position.z].map(v => Math.round(v * 100)).join(',')];   // what each spot met, said when it fails
  for (const [x, z] of [[90, -100], [100, -60], [60, -140], [200, -80], [150, 20], [40, -250], [200, -250], [130, -200], [40, -40], [220, -160], [120, -10]]) {   // a bare bit of its floor on the screen (more spots since V5.66 moved bedroom 2's pieces)
    if (D.actId) q('#r3d-act .x').click(); await sl(200);
    const c = new D.THREE.Vector3(-x / 100, 2.6, z / 100).project(D.camera), r = cv.getBoundingClientRect(); if (Math.abs(c.x) > 0.9 || Math.abs(c.y) > 0.8 || c.z > 1) continue;
    const o = { clientX: r.left + (c.x + 1) / 2 * cv.clientWidth, clientY: r.top + (1 - c.y) / 2 * cv.clientHeight, bubbles: true, pointerId: 1, button: 0, isPrimary: true };
    cv.dispatchEvent(new PointerEvent('pointerdown', o)); cv.dispatchEvent(new PointerEvent('pointerup', o)); await sl(600); card = D.actId; tried.push([x, z, Math.round(o.clientX), Math.round(o.clientY), card]); if (card === 'fin:bed2:5') break; }
  const g = q('#r3d-act [data-hmsec="dg"]'); if (g) { g.click(); await sl(400); }   // N553: the floor's Designs, then Add a piece (the tap's spot kept)
  const o2 = q('#r3d-act [data-actopen="dg:bed2:pcs_store"]'); if (!o2) return { card, tried }; o2.click(); await wait(() => q('#r3d-act [data-hnew]'));   // N932: the piece is in the room's menu, under its part (the first that has a place)
  const b = q('#r3d-act [data-hnew]'), key = b && b.dataset.hnew.split(':')[1]; if (!b) return { card, tried, nob: 1 }; b.click(); await sl(300);
  const id = (D.actId || '').split(':')[1];
  const E = D.HEDITS, ok = await wait(() => E[id] && E[id].add === key && D.PICK.first.some(p => p.id === id)); await sl(300);
  const t = ok && E[id].to, wall = ok && [Math.abs(t[0] - 0.5), Math.abs(t[3] - 269.5), Math.abs(t[2] + 308.5), Math.abs(t[5] - 79)].some(d => d < 1);   // bedroom 2's outline, 0.5 in
  const line = q('#r3d-act-st').textContent; if (D.actId) q('#r3d-act .x').click();
  navigator.clipboard.writeText = u => { window.__link = u; return Promise.resolve(); }; document.getElementById('r3d-link').click(); await wait(() => window.__link);
  await Promise.all(Object.entries(ds.rows('edits')).filter(([, v]) => v && v.item === id).map(([k]) => ds.del('edits', k)));
  return { card, key, line, wall, link: window.__link || null, gone: await wait(() => !E[id]) };
}"""
LOOKS = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), ds = window.DemmaStore, was = R3D.finishes();   // N221
  const id = Object.keys(D.H3.items).find(k => D.H3.items[k].r === 'bed2' && !D.H3.items[k].op && !D.H3.items[k].add && !D.H3.items[k].on), rid = id + '~removed', bed = () => (D.finAll().bed2 || {});
  try { localStorage.removeItem('dh-fin-schemes'); } catch (e) {}
  R3D.setFinishes({ bed2: { 0: '#3a6b5a', 5: 'oak' } }); await ds.put('edits', rid, { item: id, field: 'removed', value: true }); await sl(300);
  q('#r3d-finschname').value = 'Ours'; q('#r3d-finschsave').click(); await sl(200);
  R3D.setFinishes({ bed2: { 0: '#c98a5e' } }); await ds.del('edits', rid); await sl(300);
  q('[data-lookas="now"]').click(); await sl(500); const now = q('#r3d-now').getAttribute('aria-pressed'); q('[data-lookas="now"]').click(); await sl(500);
  const other = [bed()[0], !!ds.rows('edits')[rid]];
  q('[data-finsch="0"]').click(); await sl(500);
  const worn = [bed()[0], bed()[5], !!ds.rows('edits')[rid], q('[data-finsch="0"]').getAttribute('aria-pressed')];
  navigator.clipboard.writeText = u => { window.__link = u; return Promise.resolve(); }; window.__link = null; document.getElementById('r3d-link').click();
  for (let i = 0; i < 40 && !window.__link; i++) await sl(100);
  const link = window.__link; await ds.del('edits', rid); try { localStorage.removeItem('dh-fin-schemes'); } catch (e) {} R3D.setFinishes(was);
  return { now, other, worn, link, looks: !!R3D.looks };
}"""
# N222: a fresh page with its own colour opens the look's link: shown as Emma's look, its own kept aside (localStorage untouched), Back to mine; again: no Keep it (Dave only looks)
LOOKS2 = """async link => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), bed = () => (D.finAll().bed2 || {});
  R3D.setFinishes({ bed2: { 0: '#e8c0c8' } }); await sl(300); const ls = () => [JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('mw18-3d') || '{}'), { view: 0 })), localStorage.getItem('demma-v1:edits') || '{}'], before = JSON.stringify(ls());   // the view it's left on is where you are, not a thing of yours
  const hid = Object.values(D.HEDITS).filter(e => e.removed).length;
  location.hash = link.split('#')[1]; for (let i = 0; i < 60 && q('#r3d-theirs').hidden; i++) await sl(100); await sl(600);
  const shown = [q('#r3d-theirs').hidden ? null : q('#r3d-theirs b').textContent, bed()[0], bed()[5], Object.values(D.HEDITS).filter(e => e.removed).length - hid, JSON.stringify(ls()) === before, (R3D.finishes().bed2 || {})[0]];
  q('#r3d-theirs [data-lookmine]').click(); await sl(600);
  const mine = [q('#r3d-theirs').hidden, bed()[0], Object.values(D.HEDITS).filter(e => e.removed).length - hid, JSON.stringify(ls()) === before];
  location.hash = link.split('#')[1]; for (let i = 0; i < 60 && q('#r3d-theirs').hidden; i++) await sl(100); await sl(600);
  const nokeep = !q('#r3d-theirs [data-lookkeep]'); q('#r3d-theirs [data-lookmine]').click(); await sl(600);
  const kept = [nokeep, q('#r3d-theirs').hidden, bed()[0], JSON.stringify(ls()) === before];
  return { shown, mine, kept };
}"""
# N285 (Emma, 24 Nov: "the buttons on mobile are now really crowded"): at 375 × 812, on the house, in bedroom 2, with a wall's card and with
# Settings: every control on the screen 44 × 44 at least, none over another (what a sliding row hides is cut off), the view's pills one
# line, and Share in Settings
PHONEUI = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), out = [], W = innerWidth, H = innerHeight;
  const settle = async () => { await sl(300); for (let i = 0; i < 150 && D.flying; i++) await sl(200); await sl(500); };
  const sel = "button, a[href], [role=button], [role=tab], [role=switch], summary, input:not([type=hidden]), select, textarea";
  const vis = el => { if (el.closest("[hidden], .sr-only")) return false; const d = el.closest("details:not([open])"); if (d && !d.querySelector(":scope > summary").contains(el)) return false; for (let p = el; p; p = p.parentElement) { const cs = getComputedStyle(p); if (cs.display === "none" || cs.visibility === "hidden" || +cs.opacity === 0) return false; }
    const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const clip = el => { const r = el.getBoundingClientRect(); let b = [r.left, r.top, r.right, r.bottom];
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) { const cs = getComputedStyle(p); if (cs.overflowX !== "visible" || cs.overflowY !== "visible") { const c = p.getBoundingClientRect(); b = [Math.max(b[0], c.left), Math.max(b[1], c.top), Math.min(b[2], c.right), Math.min(b[3], c.bottom)]; } }
    return [Math.max(b[0], 0), Math.max(b[1], 0), Math.min(b[2], W), Math.min(b[3], H)]; };
  const nm = el => (el.id ? "#" + el.id : el.tagName.toLowerCase() + "." + String(el.className).split(" ")[0]) + " " + (el.getAttribute("aria-label") || el.textContent || "").trim().slice(0, 18);
  const look = when => { const L = [...document.querySelectorAll(sel)].filter(vis).map(el => ({ el, r: el.getBoundingClientRect(), c: clip(el) })).filter(o => o.c[2] - o.c[0] > 4 && o.c[3] - o.c[1] > 4);
    for (const o of L) if (o.r.width < 43.5 || o.r.height < 43.5) out.push(`${when}: ${nm(o.el)} ${Math.round(o.r.width)}x${Math.round(o.r.height)}`);
    const M = L.filter(o => !o.el.matches(".stk"));   // the labels on the 3D move with it
    for (let i = 0; i < M.length; i++) for (let j = i + 1; j < M.length; j++) { const a = M[i], b = M[j]; if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
      const w = Math.min(a.c[2], b.c[2]) - Math.max(a.c[0], b.c[0]), h = Math.min(a.c[3], b.c[3]) - Math.max(a.c[1], b.c[1]); if (w > 1 && h > 1) out.push(`${when}: ${nm(a.el)} over ${nm(b.el)}`); }
    const row = [...q(".r3d-mini").children].filter(e => vis(e) && !e.matches("#r3d-hrooms, .r3d-break") && getComputedStyle(e).position !== "absolute").map(e => e.getBoundingClientRect());
    if (row.length && (Math.max(...row.map(r => r.top)) - Math.min(...row.map(r => r.top)) > 2 || Math.max(...row.map(r => r.right)) > W)) out.push(`${when}: the view's pills take more than one line`); };
  if (window.DemmaTools && DemmaTools.isOpen()) DemmaTools.close(); if (D.actId) q('#r3d-act .x').click();
  R3D.set({ view: 'house' }); await settle(); look("the house");
  R3D.set({ view: 'bed2' }); await settle(); look("bedroom 2");
  D.openAct('fin:bed2:0', [180, 400]); await sl(900); look("a wall's card"); q('#r3d-act .x').click(); await sl(300);
  q('#r3d-gear').click(); await sl(800); look("Settings");
  const s = q('#r3d-link'), share = !!s && vis(s) && (c => c[3] - c[1] > 40)(clip(s)); q('#r3d-gear').click(); await sl(300);
  R3D.set({ view: 'house' }); await settle();
  return { bad: [...new Set(out)].slice(0, 8), share }; }"""
OFF = """() => { const W = document.documentElement.clientWidth, out = [];
  for (const el of document.querySelectorAll("body *")) { const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    if (!r.width || cs.display === "none" || cs.visibility === "hidden" || cs.position === "fixed" || el.closest("[hidden], .sheet, .r3d-panel, .r3d-floors, .lightbox, .r3d-stage")) continue;
    if (r.right > W + 1) out.push(el.tagName + "." + el.className + " " + Math.round(r.right)); }
  return out.slice(0, 5); }"""


# "nothing guards the gains": every resource kept, the first picture's shaders noted, and a graphics chip named (an iPhone's,
# an RTX's) so software graphics take the client's own devices' paths (HD from the start)
PERF_INIT = """performance.setResourceTimingBufferSize(4000);
(() => { const gpu = %s; if (gpu) for (const C of [WebGLRenderingContext, WebGL2RenderingContext]) { const g = C.prototype.getParameter;
  C.prototype.getParameter = function (p) { return p === 0x9245 || p === 0x9246 ? gpu : g.call(this, p); }; } })();
if (%s) try { localStorage.setItem("mw18-3d", JSON.stringify({ quality: "hd", picked: true })); } catch (e) {}   // HD held (no step down mid-count)
addEventListener("r3d-first", () => { window.__first = R3D._dbg.gl.info.programs.length; });
(() => { let fr = 0; const L = new WeakMap(), raf = requestAnimationFrame, P = WebGL2RenderingContext.prototype, lk = P.linkProgram, up = P.useProgram; window.__spot = 0;
  window.requestAnimationFrame = cb => raf(t => { fr++; window.__fr = fr; cb(t); });   // N54: a shader built on the frame that first draws with it (a freeze on a real device)
  P.linkProgram = function (q) { L.set(q, fr); return lk.call(this, q); };
  P.useProgram = function (q) { if (L.has(q)) { if (L.get(q) === fr) window.__spot++; L.delete(q); } return up.call(this, q); };
  for (const n of ["texSubImage2D", "compressedTexSubImage2D"]) { const o = P[n]; P[n] = function (...a) { const s = a[a.length - 1];   // N872: when the first photo and the last reach the graphics card
      if (n[0] === "c" ? a[1] === 0 : s instanceof ImageBitmap && s.width >= 256) { const t = performance.now(); (window.__ph = window.__ph || [t, t])[1] = t; } return o.apply(this, a); }; } })();"""
# N54: from the whole house into the living room once the house's warm-up has visited it: no shader built on the spot. N665: this browser
# builds shaders one at a time (no KHR_parallel_shader_compile), so the 120-odd hidden parts come first, a second or more each: past 300 s on
# a slow runner, and the step was taken before the warm-up had reached the living room (24 to 36 built on the spot). It waits by the page's
# own word, 15 minutes at most, and says so (null) if the warm-up never gets there
SPOT = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms));
  const t0 = Date.now(), ready = () => D.WARMED.has("livstand" + D.S.quality) && !D.PRE.queue.length && !D.warming.busy;
  while (!ready() && Date.now() - t0 < 9e5) await sl(1000);
  window.__waited = Math.round((Date.now() - t0) / 1000); if (!ready()) return null;
  await sl(2000); const n = window.__spot; R3D.set({ view: "livstand" }); await sl(300); for (let i = 0; i < 150 && D.flying; i++) await sl(200); await sl(3000);
  return window.__spot - n; }"""
LOOPWHY = "async () => { const a = R3D._dbg.loop; await new Promise(r => setTimeout(r, 3000)); return [a, R3D._dbg.loop]; }"   # why a warm-up waits, 3 s apart
PERF = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms));
  const settle = async () => { await sl(300); for (let i = 0; i < 150 && D.flying; i++) await sl(200); await sl(1200); };
  await R3D.photos(); let n = -1, k = 0;                       // the first visit: until nothing more is fetched for 3 s
  for (let i = 0; i < 90 && k < 3; i++) { await sl(1000); const m = performance.getEntriesByType("resource").length; k = m === n ? k + 1 : 0; n = m; }
  const nav = performance.getEntriesByType("navigation")[0]; let bytes = nav ? nav.encodedBodySize : 0;
  for (const e of performance.getEntriesByType("resource")) if (e.name.startsWith(location.origin)) bytes += e.encodedBodySize;
  const still = async () => { const g = D.gl.shadowMap; let c = 1e9;   // a frame's draws while you move: the shadows' redraw (a room change) left out
    const fresh = async () => { const f = window.__fr || 0; for (let i = 0; i < 100 && (window.__fr || 0) < f + 2; i++) await sl(200); };   // V3.26: a frame drawn since (CI's frames take seconds: 600 ms read the fly's last, house and room both, 770-945)
    for (let i = 0; i < 6; i++) { g.needsUpdate = false; D.controls.dispatchEvent({ type: "change" }); await sl(600); await fresh(); c = Math.min(c, R3D.perf().calls); }   // V4.4 (N165): six frames, the least kept (three once all carried the staggered shadows' redraw after a room change: 680 on #260)
    g.needsUpdate = true; D.controls.dispatchEvent({ type: "change" }); return c; };
  const h = await still();                                     // the house as it opens (R3D.set shows the living room from outside: 91 more draws)
  R3D.set({ view: "livstand" }); await settle(); const l = await still();
  R3D.set({ view: "landing" }); await settle(); document.querySelector('[data-rmode=stand]').click(); await settle(); const ld = await still();   // V4.27 (N188): standing on the landing, the stairwell in view
  R3D.set({ view: "house" }); await settle();
  return { first_visit_mb: +(bytes / 1e6).toFixed(2), shaders_first: window.__first ?? -1, draws_house: h, draws_living: l, draws_landing: ld, quality: R3D.perf().quality, bake: R3D.timing().bake || "none", photos_s: window.__ph ? Math.round((window.__ph[1] - window.__ph[0]) / 100) / 10 : null }; }"""
BUDGET = json.loads((ROOT / "tools/perf_budget.json").read_text())
# the client's iPhones and PCs (tools/perf_budget.json "paths"): Apple graphics and an RTX start in HD
HD_PATHS = (("iphone", 393, 852, True, "Apple GPU"), ("rtx", 1280, 800, False, "ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 Direct3D11 vs_5_0 ps_5_0)"))


# N177: a walk on the RTX path counting hitches, the frames a real PC would stall on: a shader built and used on the same frame by the
# draw itself (the warm-up's compile and compileAsync aside: a PC's browser builds those beside the page), or a photo sent to the graphics
# card mid-walk. The clock is a 144 Hz screen's (each frame 1/144 s on, time inside a frame as it passes), so what eases by time eases as on
# her PC; the walk is WALK's (hall, the living room, up its stairs to the landing, back, down to the lower floor and back), after the warm-up.
HITCH_INIT = """(() => { const H = window.__H = { on: false, f: {}, what: [] }, P = WebGL2RenderingContext.prototype, raf = window.requestAnimationFrame,
    pn = performance.now.bind(performance); let F = 0, R0 = 0, last = -1, out = 0, hf = 0;
  performance.now = () => { const v = F ? Math.max(out, F + pn() - R0) : pn(); out = v; return v; };
  window.requestAnimationFrame = cb => raf(t => { if (t !== last) { last = t; hf++; R0 = pn(); F = F ? Math.max(F + 1000 / 144, out) : R0; } cb(F); });
  const hit = (k, w) => { if (!H.on) return; (H.f[hf] = H.f[hf] || {})[k] = 1; H.what.push(w); };
  const LK = new WeakMap(), lk = P.linkProgram, up = P.useProgram;
  P.linkProgram = function (q) { if (!window.__pre) LK.set(q, hf); return lk.call(this, q); };
  P.useProgram = function (q) { if (LK.has(q)) { if (LK.get(q) === hf) { const m = window.__mat; hit("shader", "a shader built mid-walk (" + (m ? m.type + " " + (m.name || (m.userData && m.userData.hk) || "") + (m.lightMap ? ", baked" : "") : "?") + ")"); } LK.delete(q); } return up.call(this, q); };
  for (const n of ["texImage2D", "texSubImage2D"]) { const o = P[n]; P[n] = function (...a) { const s = a.find(x => x && typeof x === "object" && (x.naturalWidth || x.width) && !ArrayBuffer.isView(x));
      if (s && (s.naturalWidth || s.width) * (s.naturalHeight || s.height) >= 65536) hit("photo", "a photo sent mid-walk (" + String(s.currentSrc || s.src || s.constructor.name).split("/").pop() + ")");
      return o.apply(this, a); }; }
})();"""
# N756: the walk waits for the photos too (they take turns with the warm-up now, so it can finish first)
HITCH_WARM = """async () => { const D = R3D._dbg, G = D.gl, sl = ms => new Promise(r => setTimeout(r, ms));
  for (const k of ["compile", "compileAsync"]) { const o = G[k].bind(G); G[k] = (...a) => { window.__pre = true; try { return o(...a); } finally { window.__pre = false; } }; }
  const rbd = G.renderBufferDirect.bind(G); G.renderBufferDirect = (c, s, g, m, o, gr) => { window.__mat = m; return rbd(c, s, g, m, o, gr); };
  for (let i = 0; i < 600; i++) { const w = D.warming; if (!w.busy && !w.parts && !D.PRE.queue.length && D.WARMED.size && !D.loop.photos) return true; await sl(1000); } return false; }"""
HITCH_WALK = WALK.replace("const legs = [],", "window.__H.on = true; const legs = [],").replace("return { seen,", "window.__H.on = false; return { hitches: Object.keys(window.__H.f).length, what: [...new Set(window.__H.what)], seen,")


def wait_for(pg, cond, ms=1500):
    """N257: wait for the page to say it's done (polled 4 times a second: CI's software frames take seconds, so not once a frame), up to a
    minute; if it never says so, the old fixed wait, so a slow page still gets its time and the step's own check says what's wrong"""
    try: pg.wait_for_function(cond, polling=250, timeout=60000)
    except Exception: pg.wait_for_timeout(ms)


def over_budget(path, got):
    want = BUDGET["paths"][path]
    return [f"{path}: {k} {got.get(k)} over {v}" for k, v in want.items() if not k.startswith("_") and not 0 <= (got.get(k) or 0) <= v]


# Edit room on a phone, "Look round from here" on: a finger dragging the ottoman moves it, not the view (it turned the view too).
# the green sofa bed swapped in (the grey is the room's sofa since N890), so the piece dragged is its storage chaise (the navy ottoman goes with your own sofa); the
# finger lands on the chaise's open end, clear of the C-table that reaches over its other end
EDITPT = """async () => { const D = R3D._dbg, sl = ms => new Promise(r => setTimeout(r, ms)); if (window.DemmaTools && DemmaTools.isOpen()) DemmaTools.close();
  const fr = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));   // V3.55: frames, not fixed waits (CI's take seconds)
  R3D.set({ view: 'room', sofa: 'bed' }); await fr(); for (let i = 0; i < 150 && (D.flying || D.S.view !== 'room'); i++) await sl(200);   // N890: the grey sofa is the default; the green one's chaise is dragged
  D.S.edit || document.getElementById('r3d-editbtn').click(); document.querySelector('[data-cam=look]').click(); await fr();
  D.camera.updateMatrixWorld();   // Look round turns the eye; until a frame draws, project() used the old turn (25 px off: the touch missed the ottoman)
  const b = new D.THREE.Box3().setFromObject(D.MOV.chaise2.pivot), v = new D.THREE.Vector3(b.min.x + (b.max.x - b.min.x) * 0.1, b.max.y * 0.6, b.min.z + (b.max.z - b.min.z) * 0.25).project(D.camera), r = document.querySelector('.r3d canvas').getBoundingClientRect();
  return [r.left + (v.x + 1) / 2 * r.width, r.top + (1 - v.y) / 2 * r.height]; }"""
EDITAT = "() => { const D = R3D._dbg, c = D.camera.position, t = D.controls.target; return [c.x, c.y, c.z, t.x, t.y, t.z, D.MOV.chaise2.pivot.position.x, D.MOV.chaise2.pivot.position.z]; }"


def edit_drag(pg, w):   # each step waits for the page to take it (the press, then the drop saved), three tries
    cdp, got = pg.context.new_cdp_session(pg), None
    T = lambda t, X=0, Y=0: cdp.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if t == "touchEnd" else [{"x": X, "y": Y, "id": 1}]})
    sel = "() => document.getElementById('r3d-selname').textContent"
    for _ in range(3):
        x, y = pg.evaluate(EDITPT); a = pg.evaluate(EDITAT)
        T("touchStart", x, y)
        try: pg.wait_for_function(sel + " === 'Its storage chaise'", timeout=30000)
        except Exception: T("touchEnd"); got = f"the touch at {x:.0f}, {y:.0f} picked {pg.evaluate(sel)!r}"; pg.wait_for_timeout(1000); continue
        for i in range(1, 7): T("touchMove", x + 8 * i, y - 4 * i); pg.wait_for_timeout(100)
        T("touchEnd")
        try: pg.wait_for_function("() => !!(R3D._dbg.S.layout.chaise2 || {}).x", timeout=60000)
        except Exception: pass
        z = pg.evaluate(EDITAT)
        cam, moved = max(abs(p - q) for p, q in zip(a[:6], z[:6])), max(abs(a[6] - z[6]), abs(a[7] - z[7]))
        got = None if cam < 1e-4 and moved > 0.05 else f"the view moved {cam:.3f} m, the chaise {moved:.3f} m"
        break
    pg.evaluate("() => { document.getElementById('r3d-undo').click(); document.querySelector('[data-cam=orbit]').click(); document.getElementById('r3d-editbtn').click(); R3D.set({ view: 'house' }); }"); pg.wait_for_timeout(1500)
    return [f"{w}: dragging the sofa bed's chaise in Edit (Look round on): {got} (want the view still, the chaise moved)"] if got else []


def stick_all(pg, w):
    """V3.15: the phone's stick in a room: in its Above it moves the map, in its In it it stands you there. N365: none over the whole house (a drag moves the map there)"""
    out, at = [], "() => { const t = R3D._dbg.controls.target, s = document.querySelector('.r3d-stick'); return [t.x, t.z, getComputedStyle(s).display, R3D._dbg.RMODE]; }"
    pg.evaluate("() => R3D.set({ view: 'house' })"); pg.wait_for_timeout(4000)
    if pg.evaluate(at)[2] != "none": out.append(f"{w}: the stick shows over the whole house (want none: a drag moves the map there)")
    for how, go in (("the hall's Above", "R3D.set({ view: 'hall' }); setTimeout(() => document.querySelector('[data-rmode=above]').click(), 1500)"),
                    ("the hall's In it", "document.querySelector('[data-rmode=in]').click()")):
        pg.evaluate(f"() => {{ {go}; }}"); pg.wait_for_timeout(4000); a = pg.evaluate(at)
        x, y = pg.evaluate("() => { const r = document.querySelector('.r3d-stick').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
        pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x, y - 40, steps=3); pg.wait_for_timeout(2500); pg.mouse.up(); pg.wait_for_timeout(800); z = pg.evaluate(at)
        moved = max(abs(a[0] - z[0]), abs(a[1] - z[1]))
        if a[2] == "none" or (z[3] != "stand" if "In it" in how else moved < 0.05):   # In it: the flight down to your eyes takes CI's slow frames, standing is the proof
            out.append(f"{w}: the stick in {how}: shown {a[2]!r}, moved {moved:.2f} m, then {z[3]!r} (want shown, moving, In it standing you there)")
    pg.evaluate("() => R3D.set({ view: 'house' })"); wait_for(pg, "() => R3D._dbg.S.view === 'house' && !R3D._dbg.flying")
    return out


def mouse_look(pg, w):
    """N207, the client: the mouse "feels inverted": on a PC a mouse held down in a room looks the way it moves (right looks right, up looks up)"""
    dirn = "() => { const D = R3D._dbg, d = D.controls.target.clone().sub(D.camera.position).normalize(); return [d.x, d.y, d.z]; }"
    pg.evaluate("() => R3D.set({ view: 'hall' })"); wait_for(pg, "() => R3D._dbg.S.view === 'hall' && !R3D._dbg.flying", 3000)
    pg.evaluate("() => document.querySelector('[data-rmode=in]').click()"); wait_for(pg, "() => R3D._dbg.RMODE === 'in' && !R3D._dbg.flying", 4000)
    x, y = pg.evaluate("() => { const r = document.querySelector('.r3d canvas').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    a = pg.evaluate(dirn); pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x + 120, y - 60, steps=4)
    wait_for(pg, "() => { const D = R3D._dbg, d = D.controls.target.clone().sub(D.camera.position).normalize(); return Math.abs(d.y - (%r)) > 0.02; }" % a[1], 1500)   # the look eases in frame by frame, seconds each on CI
    pg.mouse.up(); pg.wait_for_timeout(800); z = pg.evaluate(dirn)
    turn = a[2] * z[0] - a[0] * z[2]                                  # the turn round the upright: below 0 is to the right
    pg.evaluate("() => R3D.set({ view: 'house' })"); wait_for(pg, "() => R3D._dbg.S.view === 'house' && !R3D._dbg.flying")
    return [] if turn < -0.01 and z[1] > a[1] + 0.01 else [f"{w}: a mouse drag right and up in the hall's In it turned {turn:+.3f} and tilted {z[1] - a[1]:+.3f} (want right, below 0, and up)"]
def names_keys(pg, w):
    """V2.97 (N42): names everywhere (the page as it opens, a door's card in the kitchen, Edit's list), Esc one at a time; on a PC Tab"""
    out, D = [], "R3D._dbg"
    def check(when):
        r = pg.evaluate(NAMES)
        if r["bad"]: out.append(f"{w}: {when}, controls with no name: {r['bad']}")
        if r["pos"]: out.append(f"{w}: {r['pos']} with a positive tabindex (Tab jumps out of reading order)")
    check("as it opens")
    pg.evaluate(f"() => {{ {D}.openAct('hdoor:door.living_door', [400, 300]); R3D.set({{ view: 'kitchen' }}); }}"); pg.wait_for_timeout(1500); check("a door's card, the kitchen")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    if pg.evaluate(f"() => {D}.actId"): out.append(f"{w}: Esc didn't shut the door's card")
    pg.evaluate(f"() => {{ {D}.S.edit || document.getElementById('r3d-editbtn').click(); document.getElementById('r3d-add').click(); }}"); pg.wait_for_timeout(800); check("Edit's list")
    pg.keyboard.press("Escape"); pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
    if pg.evaluate(f"() => {D}.S.edit"): out.append(f"{w}: two Esc didn't shut Edit's list and then Edit")
    pg.evaluate("() => R3D.set({ view: 'house' })"); wait_for(pg, "() => R3D._dbg.S.view === 'house' && !R3D._dbg.flying")
    if w < 600: return out
    seen = []
    pg.evaluate("() => document.querySelector('.brand').focus()")   # from the brand, top left
    for _ in range(40):
        pg.keyboard.press("Tab")
        k = pg.evaluate("() => { const a = document.activeElement; return a.tagName === 'CANVAS' ? '3D' : a.closest('.r3d-mini') ? 'top' : a.closest('.r3d-dock') ? 'dock' : '' }")
        if k and (not seen or seen[-1] != k): seen.append(k)
        if k == "dock": break
    if seen[:3] != ["top", "3D", "dock"]: out.append(f"{w}: Tab goes {seen} (want the top row, the 3D, the dock)")
    pg.click("#r3d-dt-look"); pg.wait_for_timeout(500)
    pg.evaluate(f"() => {D}.openAct('hdoor:door.living_door', [400, 300])"); pg.wait_for_timeout(500)
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    one = pg.evaluate(f"() => [!!{D}.actId, DemmaTools.isOpen()]")
    pg.evaluate("() => document.querySelector('#r3d-panel .r3d-px').focus()"); pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
    two = pg.evaluate("() => [DemmaTools.isOpen(), document.activeElement.id]")
    if one != [False, True] or two != [False, "r3d-dt-look"]:
        out.append(f"{w}: Esc with a card over the Look panel: card {one[0]}, panel {one[1]}, then panel {two[0]}, focus on {two[1]!r} (want the card shut, then the panel, the focus back on Look)")
    return out


def features(pg, b, w, h, base):
    """N257: the customisation scenarios (sections 27-31: sizes, swaps, colours, adds, looks, shops, storage, Ideas, windows, doors, the
    kitchen, the WC), on the phone, in their own CI job beside the site's (python3 tools/check_site.py site --features)"""
    fails = []
    lm = pg.evaluate(LAMPS)                         # N380: her two lamps put in on a first visit, then taken out
    if lm != {"put": ["figlamp", "rpglamp"], "gone": True}:
        fails.append(f"{w}: her two lamps on a first visit, then taken out: {lm}")
    sz = pg.evaluate(SIZE)
    if sz.get("card") != "hitem:office.desk" or not sz.get("row") or not sz.get("ed") or not sz.get("listed") or sz.get("after") or not sz.get("gone"):
        fails.append(f"{w}: tapping the office desk and widening it: {sz} (want its card, a row of 223.9, the 3D changed, Measure listing it, then back as planned)")
    pw.shot(pg, str(SHOTS / f"site-{w}-size.png"))
    sw = pg.evaluate(SWAP)                          # swap the master's chest for another, add a plant from the catalogue, both back
    want = "Bedroom 2 · Grey carpet|carpet_grey|Bedroom 2 · Oak boards|oak|carpet_grey"   # N209: oak from the floor's card, then the plan's
    if sw != {"swapped": True, "added": True, "gone": True, "planted": True, "unplanted": True, "floor": want}:
        fails.append(f"{w}: swapping the master bedroom's chest, adding a plant, bedroom 2's plant and floor from Look: {sw} (want each drawn, then gone; floor {want})")
    wd = pg.evaluate(WOOD)                          # N213, N216: a code typed on bedroom 2's wall, then its woodwork from "Yours", then back
    if wd != {"wall": "#3a6b5a", "wt": "Bedroom 2: the woodwork", "yours": True, "wood": "#3a6b5a", "back": None, "restored": True}:
        fails.append(f"{w}: bedroom 2's wall by its code, then its woodwork from Yours and back: {wd}")
    ea = pg.evaluate(EACH)                          # N214: each wall its own, This room over them, the slopes with the walls, then back
    if ea != {"t1": "Master bedroom: the back wall (2 of 2)", "t2": "Master bedroom: the back wall (1 of 2)", "both": ["#3a6b5a", "#c98a5e"], "room": [None, "#dbffc8"],
              "st": "Bedroom 2: the slopes", "slope": "walls", "restored": True}:
        fails.append(f"{w}: the master's cupboard face and its alcove each a colour, This room over both, bedroom 2's slopes with the walls, then back: {ea}")
    ad = pg.evaluate(ADD)                           # N218: a piece added where it fits, in the look link
    seen = None
    if ad.get("link"):
        c2 = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=True, has_touch=True, service_workers="block")
        p2 = c2.new_page(); p2.set_default_timeout(300000); localcdn.route(p2); p2.goto(ad["link"])
        p2.wait_for_function("window.R3D && R3D.ready", timeout=240000)
        seen = p2.evaluate("async () => { for (let i = 0; i < 200; i++) { if (Object.values(R3D._dbg.HEDITS).some(e => e.add === '" + ad.get('key') + "')) return true; await new Promise(r => setTimeout(r, 150)); } return false; }")
        c2.close()
    if not (ad.get("card") == "fin:bed2:5" and re.match(r"[\d.]+ × [\d.]+ × [\d.]+ cm", ad.get("line", "")) and ad.get("gone") and seen):   # bedroom 2 is full now (N450's L desk, her leather bed): the line may say "in the way of", not "Fits", and the case needn't sit on a wall
        fails.append(f"{w}: adding a bookcase in bedroom 2 from its floor's card: {ad}, in a fresh page from its look link: {seen} "
                     "(want it back to a wall, \"Fits\", shown from the link, then gone)")
    lk = pg.evaluate(LOOKS)                         # N221: a look saved (a wall, a floor, a piece taken out), others set, As it is, the look back
    l2 = None
    if lk.get("link"):                              # N222: its link on another device with its own colour: shown, set aside, Back to mine, no Keep it
        c2 = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=True, has_touch=True, service_workers="block")
        p2 = c2.new_page(); p2.set_default_timeout(300000); localcdn.route(p2); p2.goto(base + "index.html")
        p2.wait_for_function("window.R3D && R3D.ready", timeout=240000); p2.wait_for_timeout(1500)
        l2 = p2.evaluate(LOOKS2, lk["link"]); c2.close()
    if not (lk.get("now") == "true" and lk.get("other") == ["#c98a5e", False] and lk.get("worn") == ["#3a6b5a", "oak", True, "true"] and lk.get("looks")
            and l2 and l2["shown"] == ["Emma's look", "#3a6b5a", "oak", 1, True, "#e8c0c8"] and l2["mine"] == [True, "#e8c0c8", 0, True]
            and l2["kept"] == [True, True, "#e8c0c8", True]):
        fails.append(f"{w}: a look saved, others set, As it is, the look worn: {lk}; its link on a device with its own colour: {l2} "
                     "(want Emma's look shown, nothing of its own saved over, Back to mine its own, no Keep it)")
    ft = pg.evaluate(FITS)                          # N217: a swap's size and fit on its card, then as planned
    if not (ft.get("fits", "").startswith("89 × 89 × 78 cm · Fits") and "cm into the slope" in ft.get("big", "") and ft.get("rid") and ft.get("back")):
        fails.append(f"{w}: bedroom 2's chair-bed for an armchair, its Kallax for a bookcase, its desk for the long one, then as planned: {ft} "
                     "(want the armchair \"Fits\", the bookcase into the slope, the monitors on the new top and the interface and headphones hidden, no rows left)")
    sh = pg.evaluate(SHOP)                          # N233 (N219): a shop's piece from its chip, its line and its page, then as planned
    want = {"swapped": True, "line": "102 × 103 × 74 cm · Fits · £275 · Habitat", "link": ["www.habitat.co.uk", "noopener", "See it at Habitat"], "back": True}
    if sh != want: fails.append(f"{w}: bedroom 2's chair-bed for Habitat's first seat, then as planned: {sh} (want {want})")
    st = pg.evaluate(STORE)                         # N233 (N223): a room's storage ideas, all shown, each clear, then hidden
    want = {"n": IDEAS_BED2, "inway": [], "hidden": True}
    if st != want: fails.append(f"{w}: bedroom 2's storage ideas from its floor card's More, All, then None: {st} (want {want}: each piece drawn, none in a walk)")
    i2 = pg.evaluate(IDEAS2)                        # N292: every room's set-ups: each piece in a place that takes it, clear of the rest
    if i2.get("err") or i2.get("bad") or not i2.get("n"): fails.append(f"{w}: Ideas in every room (IDEAS2): {i2} (want each piece in a place that takes it)")
    ix = pg.evaluate(IDEAS)                         # N244: Ideas in bedroom 2: a set-up drawn at once, its line, ›, + Add storage, Keep this, Back to mine
    want = {"card": True, "line": True, "drawn": True, "inway": [], "next": True, "more": True, "kept": 1, "back": True}
    if ix != want: fails.append(f"{w}: bedroom 2's Ideas pill, a set-up, the next, + Add storage, Keep this, Back to mine: {ix} (want {want})")
    ls = pg.evaluate(LIVSWAP)                       # N233 (N220): the living room's rug swapped as the house's pieces are, then as planned
    want = {"sofa": False, "swapped": True, "line": "160 × 230 × 1 cm · Fits · Argos's usual size", "kept": True, "back": True}
    if ls != want: fails.append(f"{w}: the living room's rug swapped (Swap it, ›), then as planned; their sofa no Swap it: {ls} (want {want})")
    wn = pg.evaluate(WIN)                           # N227: a window dressed its own way, drawn, kept, in the link; The plan's, Undo, The plan's
    sent = None
    if wn.get("link"):
        c2 = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=True, has_touch=True, service_workers="block")
        p2 = c2.new_page(); p2.set_default_timeout(300000); localcdn.route(p2); p2.goto(wn["link"])
        p2.wait_for_function("window.R3D && R3D.ready", timeout=240000)
        sent = p2.evaluate("async () => { for (let i = 0; i < 200; i++) { const v = (R3D._dbg.finAll().bed2 || {})[70]; if (v) return v; await new Promise(r => setTimeout(r, 150)); } return null; }")
        c2.close()
    want = {"title": "Bedroom 2's window", "plan": "The plan's: a roller blind, rolled up", "st": "Roman blind, deep blue · £45–130", "k1": "roman.blue", "drawn": 1,
            "back": [None, 0, "The plan's: a roller blind, rolled up"], "undone": ["roman.blue", 1], "left": None}
    if {k: wn.get(k) for k in want} != want or sent != "roman.blue":
        fails.append(f"{w}: bedroom 2's window as a deep blue Roman blind, The plan's, Undo, The plan's: {wn}, in a fresh page from its link: {sent} (want {want}, the link roman.blue)")
    so = pg.evaluate(STOOL)                         # N230: a kitchen stool swapped for IKEA's STIG, then as planned
    if not (so.get("swapped") and "STIG" in so.get("name", "") and so.get("line", "").startswith("40 × 42 × 90 cm · Fits") and so.get("back")):
        fails.append(f"{w}: the kitchen's bar stool swapped for IKEA's STIG from its Shops chip, then as planned: {so} (want STIG, \"40 × 42 × 90 cm · Fits\", no rows left)")
    dr = pg.evaluate(DOOR)                          # N226: a door's leaf and handle, then all doors', The plan's, Undo, The plan's
    want = {"plan": "The plan's: cottage boards, chrome lever", "one": ["Shaker, black knob · £246–496", '{"72":"shaker.knob"}', 2],
            "all": ["Four panel, black knob · all doors · £211–461", '{"70":"four.knob"}'], "back": ["null", 0], "undone": '{"70":"four.knob"}', "left": "null"}
    if dr != want: fails.append(f"{w}: bedroom 2's door a shaker with black knobs, then all doors four panel, The plan's, Undo: {dr} (want {want})")
    kt = pg.evaluate(KIT)                           # N224: the kitchen's fronts, handles and worktop, The plan's, Undo, The plan's
    want = {"plan": ["Kitchen: the units", "The plan's: white gloss, black handles, black worktop"],
            "mine": ["Midnight navy wrap, brushed brass handles, white quartz-effect worktop · £912–2,420", ["navy", "brass", "quartz"]],
            "back": [None, None, None], "undone": ["navy", "brass", "quartz"], "left": [None, None, None]}
    if kt != want: fails.append(f"{w}: the kitchen's units navy with brass handles and a quartz worktop, The plan's, Undo: {kt} (want {want})")
    tl = pg.evaluate(TILE)                          # N225: the WC's tiles and grout, held, The plan's, Undo; its toilet and basin swapped, then as planned
    want = {"title": "WC: the tiles", "plan": "The plan's: white 15 × 15", "st": "Zellige, charcoal grout · £21–27", "kp": ["zellige", "charcoal"], "drawn": True, "held": True,
            "again": True, "gone": True, "undone": "zellige", "back": True}
    if {k: tl.get(k) for k in want} != want or not str(tl.get("toilet", [""])[1]).startswith("35 × 66 × 79 cm") or "Wickes" not in str(tl.get("basin")):
        fails.append(f"{w}: the WC's tiles from their card, held, The plan's, Undo; its toilet and basin swapped, then as planned: {tl} (want {want}, Wickes's toilet and corner basin)")
    fn = pg.evaluate("() => [R3D.finish('bed2', 'walls', '#3a6b5a'), R3D.finish('bed2', 'ceiling', '#e8c0c8'), R3D.finish('nowhere', 'walls', '#000000'), R3D.finish(null, 'walls', null), R3D.finish(null, 'ceiling', null)]")
    if fn != [True, True, False, True, True]:
        fails.append(f"{w}: R3D.finish on bedroom 2's walls and ceiling, a room that isn't, then all back: {fn} (want [true, true, false, true, true])")
    sc = pg.evaluate("""async () => { const sl = ms => new Promise(r => setTimeout(r, ms)), q = s => document.querySelector(s), was = R3D.finishes();
      try { localStorage.removeItem('dh-fin-schemes'); } catch (e) {}
      R3D.setFinishes({ bed2: { 0: '#899081', 5: 'oak', 8: 'dome' } }); await sl(200); q('#r3d-finschname').value = 'A'; q('#r3d-finschsave').click();
      R3D.setFinishes({ landing: { 4: '#e8c0c8' } }); await sl(200); q('[data-finsch="0"]').click(); await sl(300);
      const got = JSON.stringify(R3D.finishes()); try { localStorage.removeItem('dh-fin-schemes'); } catch (e) {} R3D.setFinishes(was); return got; }""")
    if sc != '{"bed2":{"0":"#899081","5":"oak","8":"dome"}}':   # N890: her living room's Card Room Green is the room's own default now, not a finish of its own
        fails.append(f"{w}: the house's colours saved as a scheme, others set, the scheme back: {sc} (want bedroom 2's back wall, oak floor and flush dome)")
    c3 = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=True, has_touch=True, service_workers="block")   # 28 Dec: her base (house/base_edits.json) seeded into a fresh device
    p3 = c3.new_page(); p3.set_default_timeout(300000); localcdn.route(p3); e3 = []; p3.on("pageerror", lambda e: e3.append("pageerror: " + str(e)[:300])); p3.goto(base + "index.html?seedbase")
    p3.wait_for_function("window.R3D && R3D.ready", timeout=240000)
    e3 += p3.evaluate("async () => { const sl = ms => new Promise(r => setTimeout(r, ms)); for (let i = 0; i < 200 && !(R3D._dbg.HEDITS['master.chest'] || {}).removed; i++) await sl(150); R3D.set({ view: 'kitchen' }); await sl(300); for (let i = 0; i < 150 && R3D._dbg.flying; i++) await sl(200); await sl(2000); return R3D.errors().map(e => e.kind + ': ' + R3D.errBrief(e)); }")   # N711: her base in the kitchen (her PC's view), no page error
    if e3: fails.append(f"{w}: page errors in her base (?seedbase, the kitchen): {e3[:4]}")
    bs = p3.evaluate("async () => { for (let i = 0; i < 200; i++) { const E = R3D._dbg.HEDITS; if (E['master.chest'] && E['master.chest'].removed && Object.keys(E).filter(k => k.startsWith('add.') && k.includes('lamp')).length >= 2 && E['bed2.radiator']) break; await new Promise(r => setTimeout(r, 150)); } const E = R3D._dbg.HEDITS; return { rows: Object.keys(window.DemmaStore.rows('edits')).length, chest: !!(E['master.chest'] && E['master.chest'].removed), lamps: Object.keys(E).filter(k => k.startsWith('add.') && k.includes('lamp')).length, radiator: !!E['bed2.radiator'] }; }")
    c3.close()
    nb = len(json.loads((ROOT / "house/base_edits.json").read_text())["rows"])   # N770: as many rows as her base has
    if bs != {"rows": nb, "chest": True, "lamps": 2, "radiator": True}:
        fails.append(f"{w}: her base seeded into a fresh device (?seedbase): {bs} (want {nb} rows, the master's chest taken out, her two lava lamps added, bedroom 2's radiator moved)")
    return fails


DBG_USERS = ["tools/check_site.py", "tools/compare.py", "tools/camfit.py", "tools/draws.py", "tools/gallery.py", "house/bake.py", "media-wall/src/taptest.py"]


def dbg_names():
    """N257: the names the checks reach for in R3D._dbg (20_5_go.js's test door), each one still there. A name renamed or dropped in the
    3D only showed as a red site job half an hour into CI; this reads the code instead (no browser, a second). Gives (used, missing):
    used {name: [files]}, missing the names no _dbg has. In a JS string, D.x counts where D is R3D._dbg's alias there."""
    import ast, re
    go = (ROOT / "media-wall/src/room3d/20_5_go.js").read_text()
    i = go.index("_dbg: {") + len("_dbg: "); depth, j = 0, i
    for j in range(i, len(go)):
        depth += {"{": 1, "}": -1}.get(go[j], 0)
        if depth == 0: break
    body, flat, depth = go[i + 1:j], "", 0
    for ch in body:                                             # the getters' own bodies out, the names left at the top level
        if ch in "{(": depth += 1
        elif ch in "})": depth -= 1
        elif depth == 0: flat += ch
    have = {m.group(1) for part in flat.split(",") for m in [re.match(r"\s*(?:get\s+)?([A-Za-z_$][\w$]*)", part)] if m}
    used = {}
    for rel in DBG_USERS:
        f = ROOT / rel
        if not f.exists(): continue
        for node in ast.walk(ast.parse(f.read_text())):
            if isinstance(node, ast.JoinedStr):                 # an f-string: {D} (D = "R3D._dbg" in Python) read as R3D._dbg
                s = "".join(v.value if isinstance(v, ast.Constant) else ("R3D._dbg" if isinstance(v, ast.FormattedValue) and isinstance(v.value, ast.Name) and v.value.id == "D" else "?") for v in node.values)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str): s = node.value
            else: continue
            names = re.findall(r"R3D\._dbg\.([A-Za-z_$][\w$]*)", s)
            for al in set(re.findall(r"(?<![\w$.])([A-Za-z_$][\w$]*)\s*=\s*R3D\._dbg\b(?![.\w])", s)):   # D = R3D._dbg, V = ..., then D.x
                names += re.findall(r"(?<![\w$.])" + re.escape(al) + r"\.([A-Za-z_$][\w$]*)", s)
            for n in names: used.setdefault(n, set()).add(rel)
    return {k: sorted(v) for k, v in sorted(used.items())}, sorted(n for n in used if n not in have)



def main():
    from playwright.sync_api import sync_playwright
    SHOTS.mkdir(exist_ok=True)
    httpd = localcdn.serve(SITE)
    base = f"http://127.0.0.1:{httpd.server_address[1]}/"
    rows = len(json.loads((SITE / "data/house.json").read_text())["measure"])
    photos = len(json.loads((ROOT / "house/textures/textures.json").read_text()))
    fails, perf = [], {}
    with sync_playwright() as p:
        b = pw.launch(p, pw.GL)
        if not HITCH:
            for w, h in ((393, 852),) if FEATURES else ((393, 852), (1920, 1080)):
                phone = w < 600
                ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=phone, has_touch=phone, service_workers="block")
                ctx.add_init_script(PERF_INIT % ("null", "false"))
                if phone: ctx.add_init_script("window.__r3dDblMs = 20000;")   # this rig hands each touch on only after a slow frame (~0.5 s here, seconds on GitHub), so its double-tap and tap allow longer (only two taps are sent)
                pg = ctx.new_page(); pg.set_default_timeout(300000); localcdn.route(pg); errs = []   # CI's software graphics draw the whole house at 1920 in ~20 s a frame; a screenshot took over 120 s
                pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:300]))
                pg.on("console", lambda m: errs.append(m.text[:300]) if (m.type == "error" and "favicon" not in m.text and "fonts.g" not in m.text) or "INVALID_" in m.text else None)   # and any WebGL error (a photo sent into a texture too small for it, V1.9-V1.11)
                pg.goto(base + "index.html"); pg.wait_for_function("window.R3D && window.R3D.ready", timeout=240000)
                try: pg.wait_for_function(f"() => R3D.photos() >= {photos} && !R3D._dbg.flying", polling=250, timeout=60000)   # N257: the photos in, not a fixed 3 s
                except Exception: pass
                if FEATURES:                                        # N257: Measure opened and shut (SIZE reads its list), then the scenarios
                    pg.click("#r3d-dt-measure"); wait_for(pg, "() => document.querySelectorAll('#r3d-dp-measure [data-measure]').length > 0")
                    pg.click("#r3d-dt-measure"); pg.wait_for_timeout(300)
                    fails += features(pg, b, w, h, base)
                    if errs: fails.append(f"{w}: errors: {errs[:4]}")
                    ctx.close(); continue
                view, place = pg.evaluate("() => [R3D._dbg.S.view, (document.getElementById('brand-place') || {}).textContent]")
                if view != "house": fails.append(f"{w}: opens on {view!r}, not the whole house")
                if place != "The whole house": fails.append(f"{w}: the brand says {place!r}")
                got = pg.evaluate("() => R3D.photos()")   # the photos come after the first picture (their own file)
                if got != photos: fails.append(f"{w}: {got} of {photos} photo sets arrived")
                name = "phone" if phone else "computer"                # the budget, Fast's two paths (no graphics card)
                perf[name] = pg.evaluate(PERF); fails += over_budget(name, perf[name])
                off = pg.evaluate(OFF)
                if off: fails.append(f"{w}: off the right edge: {off}")
                pw.shot(pg, str(SHOTS / f"site-{w}-house.png"))
                acc = pg.evaluate(ACCESS)
                if acc["noname"]: fails.append(f"{w}: controls with no name: {acc['noname']}")
                if acc["label"]: fails.append(f"{w}: the 3D's label doesn't say where you are: {acc['label']!r}")
                fails += names_keys(pg, w)
                if not phone: fails += mouse_look(pg, w)
                if phone:
                    fails += edit_drag(pg, w) + stick_all(pg, w)
                    bk = pg.evaluate(BACK)
                    if bk != ["master", "master", "house", True]: fails.append(f"{w}: two rooms, then Back: {bk} (want ['master', 'master', 'house', True]: one step, out to the house)")
                pg.click("[data-hfloor=first]"); wait_for(pg, "() => document.getElementById('brand-place').textContent === 'The first floor' && !R3D._dbg.flying", 2500)
                if phone:
                    fh = pg.evaluate("() => document.getElementById('r3d-floors').getBoundingClientRect().height")
                    if fh > 48: fails.append(f"{w}: the floors pill wraps ({fh:.0f} px tall)")
                place = pg.evaluate("() => document.getElementById('brand-place').textContent")
                if place != "The first floor": fails.append(f"{w}: on the first floor the brand says {place!r}")
                pw.shot(pg, str(SHOTS / f"site-{w}-first.png"))
                pg.click("#r3d-dt-measure"); wait_for(pg, "() => document.querySelectorAll('#r3d-dp-measure [data-measure]').length > 0", 800)
                n = pg.evaluate("() => document.querySelectorAll('#r3d-dp-measure [data-measure]').length")
                if n != rows: fails.append(f"{w}: Measure lists {n} sizes, the house file {rows}")
                pg.fill("#r3d-dp-measure [data-measure]", "123")   # wait for the save (a 600 ms debounce behind a frame that takes seconds in CI), not a fixed 1.2 s: it failed main's V2.74 run and four PRs
                try: pg.wait_for_function("() => { const r = JSON.parse(localStorage.getItem('demma-v1:measurements') || '{}'), f = document.querySelector('#r3d-dp-measure [data-measure]').dataset.measure; return r[f] && r[f].cm === 123; }", timeout=60000)
                except Exception: pass
                kept = pg.evaluate("() => JSON.parse(localStorage.getItem('demma-v1:measurements') || '{}')")
                first = pg.evaluate("() => document.querySelector('#r3d-dp-measure [data-measure]').dataset.measure")
                if (kept.get(first) or {}).get("cm") != 123: fails.append(f"{w}: Measure didn't keep the number typed ({kept})")
                cnt = pg.evaluate("() => document.getElementById('ms-count').textContent")
                if not cnt.startswith("1 of"): fails.append(f"{w}: Measure counts {cnt!r}")
                pw.shot(pg, str(SHOTS / f"site-{w}-measure.png"))
                if phone:                                           # Measure shut again (the customisation scenarios: features(), --features)
                    pg.click("#r3d-dt-measure"); pg.wait_for_timeout(500)
                if not phone:                                       # tap a wall in three rooms, a colour, Undo
                    f3 = pg.evaluate(FIN3)
                    bad = {k: v for k, v in f3.items() if not v[0] or not v[1]}
                    if bad:
                        fails.append(f"{w}: tapping a wall and a colour in three rooms: {f3} (want each room's walls' card, the colour kept, then undone)")
                if phone:                                           # the floor from overhead, then the figure dropped in
                    dr = pg.evaluate(DROP)
                    if dr.get("off") or dr.get("said") != "Bedroom 3" or dr.get("view") != "office" or dr.get("mode") != "stand" or abs(dr.get("eye", 0) - 420) > 15:
                        fails.append(f"{w}: the first floor from overhead and the figure dropped on bedroom 3: {dr} (want every room on screen, 'Bedroom 3', standing in the office at 420)")
                    pw.shot(pg, str(SHOTS / f"site-{w}-drop.png"))
                if phone:                                           # a real double-tap stands you there, the bed's card notwithstanding
                    x, y = pg.evaluate(TAPAT); cdp = ctx.new_cdp_session(pg)
                    for _ in range(2):
                        cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]}); cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); time.sleep(0.12)
                    tp = pg.evaluate(STOOD)
                    if tp.get("view") != "master" or tp.get("mode") != "stand" or tp.get("card") or abs(tp.get("eye", 0) - 420) > 15:
                        fails.append(f"{w}: a double-tap (touches) on the master bedroom from overhead: {tp} (want standing in it at 420, no card)")
                if phone:                                           # N285: the phone's controls at 375 wide
                    pg.set_viewport_size({"width": 375, "height": 812}); pu = pg.evaluate(PHONEUI); pg.set_viewport_size({"width": w, "height": h})
                    if pu["bad"] or not pu["share"]: fails.append(f"375: the phone's controls: {pu['bad']}, Share in Settings {pu['share']} (want each 44 px, none over another, one row of pills)")
                if phone:                                           # walk into the living room, up to the landing and back out (the small screen: quicker frames)
                    wk = pg.evaluate(WALK)
                    want = ["hall", "livstand", "landing", "livstand", "hall", "kitchen", "hall"]
                    got = [v for i, v in enumerate(wk["seen"]) if i == 0 or v != wk["seen"][i - 1]]
                    if wk.get("low", 0) > -250: fails.append(f"{w}: down the lower stairs from the hall the feet got to {wk.get('low')} (want -260); legs {wk['legs']}")
                    if wk.get("stay", 0) < 255: fails.append(f"{w}: heading for bedroom 2 from the top of the living room's stairs took the walk down them (feet {wk.get('stay')}); legs {wk['legs']}")
                    if got != want or wk["top"] < 255: fails.append(f"{w}: the walk into the living room went {got}, its feet up to {wk['top']} (want {want}, 260); legs {wk['legs']}")
                    pw.shot(pg, str(SHOTS / f"site-{w}-walk.png"))
                if phone:                                           # every door, both ways (after the walk: it moves the walker by hand)
                    dr = pg.evaluate(DOORS)
                    if dr.get("bad") or dr.get("n", 0) < 10: fails.append(f"{w}: walking through the doors ({dr.get('n')} walks): {dr.get('bad')}")
                if errs: fails.append(f"{w}: errors: {errs[:4]}")
                ctx.close()
        else:
            for name, w, h, phone, gpu in HD_PATHS if HITCH != "--hitch=walk" else ():                    # the budget on the client's devices' paths, HD from the start; V4.27 (N188): in the hitch job (the site job was at its 40 min)
                ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=phone, has_touch=phone, service_workers="block")
                ctx.add_init_script(PERF_INIT % (json.dumps(gpu), "true")); pg = ctx.new_page(); pg.set_default_timeout(600000); localcdn.route(pg); errs = []
                pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:300]))
                pg.goto(base + "index.html?hd"); pg.wait_for_function("window.R3D && window.R3D.ready && window.__first", timeout=600000)   # N300: ?hd, software graphics is slow (N297 would drop to Fast)
                perf[name] = pg.evaluate(PERF); perf[name]["shaders_spot"] = pg.evaluate(SPOT); perf[name]["warm_s"] = pg.evaluate("window.__waited")
                if perf[name]["shaders_spot"] is None: fails.append(f"{name}: the living room's warm-up never finished ({perf[name]['warm_s']} s, {pg.evaluate('R3D._dbg.PRE.queue.length')} parts left; the loop: {pg.evaluate(LOOPWHY)})")
                fails += over_budget(name, perf[name])
                if perf[name]["quality"] != "hd": fails.append(f"{name}: drawn in {perf[name]['quality']}, not HD")
                if errs: fails.append(f"{name}: errors: {errs[:4]}")
                ctx.close()
            if HITCH != "--hitch=speed":
                ctx = b.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1, service_workers="block")   # N177: the hitch walk
                ctx.add_init_script(PERF_INIT % (json.dumps(HD_PATHS[1][4]), "true") + HITCH_INIT); pg = ctx.new_page(); pg.set_default_timeout(900000); localcdn.route(pg); errs = []
                pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:300]))
                pg.goto(base + "index.html?hd&pool"); pg.wait_for_function("window.R3D && window.R3D.ready && window.__first", timeout=600000)   # N300: ?hd, software graphics is slow (N297 would drop to Fast); N302: ?pool, every light on (WHOLE) walked in software graphics outran the job's 40 minutes
                warm = pg.evaluate(HITCH_WARM); hw = pg.evaluate(HITCH_WALK)
                perf.setdefault("rtx", {})["hitches"] = hw["hitches"]
                if not warm: fails.append(f"rtx hitch walk: the warm-up never finished before it (the loop: {pg.evaluate(LOOPWHY)})")
                fails += over_budget("rtx", perf["rtx"])
                if hw["seen"][-1:] != ["hall"] or "kitchen" not in hw["seen"] or "landing" not in hw["seen"]: fails.append(f"rtx: the hitch walk went {hw['seen']} (legs {hw['legs']})")
                if hw["hitches"]: print("hitches: " + "; ".join(hw["what"][:6]))
                if errs: fails.append(f"rtx hitch walk: errors: {errs[:4]}")
                ctx.close()
        b.close()
    if not FEATURES: (SHOTS / ("perf-hitch.json" if HITCH else "perf.json")).write_text(json.dumps(perf, indent=1))
    httpd.shutdown()
    for f in fails: print("FAIL ", f)
    speed = "speed: " + " · ".join(f"{k} {v['first_visit_mb']} MB, {v['shaders_first']} shaders first, draws {v['draws_house']} house {v['draws_living']} living room {v.get('draws_landing')} landing" + (f", {v['shaders_spot']} built on the spot into it (warm after {v['warm_s']} s)" if "shaders_spot" in v else "") + (f", {v['hitches']} hitches walking" if "hitches" in v else "") + (f", bake {v['bake']}" if v.get("bake", "none") != "none" else "") + (f", photos in over {v['photos_s']} s" if v.get("photos_s") is not None else "") for k, v in perf.items() if "first_visit_mb" in v)
    if HITCH: print(speed); print(f"hitch check: a walk on the PC path (hall, kitchen, living room, landing and back), {perf['rtx'].get('hitches', 'not walked,')} hitches, the speed budget on the iPhone's and the RTX's paths, {len(fails)} failed"); return 1 if fails else 0
    if FEATURES: print(f"features check: the customisation on the phone (a size from a tap, swaps, adds, wall and woodwork colours, looks and their links, shops, storage, Ideas, a window, a door, the kitchen, the WC, schemes), {len(fails)} failed"); return 1 if fails else 0
    print(speed)
    print(f"site check: the front door at 393 and 1920, opens on the house, its {photos} photo sets after, every control named (shut panels, a card, Edit's list too), Esc one layer a press, Tab the top row then the 3D, Measure keeps a number, a wall's colour in three rooms, the figure dropped in, a double-tap there, through every door both ways, a walk into the living room and up its stairs, Back from a room to the house, down to the lower floor and back, the speed budget on the phone's and the PC's Fast paths, {len(fails)} failed; screenshots in _shots/")
    return 1 if fails else 0


if __name__ == "__main__":
    if "--dbg-names" in sys.argv:                                   # N257: python3 tools/check_site.py --dbg-names (no site, no browser)
        used, missing = dbg_names()
        print(f"dbg names: the checks use {len(used)} of R3D._dbg's names" + (f"; gone from 20_5_go.js: {', '.join(f'{n} ({used[n][0]})' for n in missing)}" if missing else ", every one still there"))
        import ast, shutil, subprocess, tempfile                     # N258: and every scenario's JS parses (a // inside a one-line string ends it)
        bad = []
        if shutil.which("node"):
            for n in ast.walk(ast.parse(pathlib.Path(__file__).read_text())):
                if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str) and n.value.value.lstrip().startswith(("async", "() =>")):
                    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f: f.write("(" + n.value.value + ");")
                    r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True); pathlib.Path(f.name).unlink()
                    if r.returncode: bad.append(f"{n.targets[0].id}: {(r.stderr.strip().splitlines() or ['?'])[-1]}")
        print("scenarios' JS: " + ("; ".join(bad) if bad else "each one parses"))
        sys.exit(1 if missing or bad else 0)
    sys.exit(main())
