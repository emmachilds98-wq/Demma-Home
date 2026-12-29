/* ---------------------------------------------------------------- the furniture, by state */
const G = {};
let tvScreen;
function buildFurniture() {
  for (const [k, v] of Object.entries(SC.groups)) { G[k] = buildGroup(v, k); G[k].visible = false; scene.add(G[k]); }
  G.fixed.visible = G.frames.visible = true;
  const [tx0, tx1] = R.TV_X, [ty0, ty1] = R.TV_Y;
  tvScreen = new THREE.Mesh(new THREE.PlaneGeometry((tx1 - tx0 - 1.2) * M, (ty1 - ty0 - 1.2) * M), new THREE.MeshStandardMaterial({ color: "#050506", roughness: 0.12, metalness: 0.2 }));
  tvScreen.position.copy(v3((tx0 + tx1) / 2, (ty0 + ty1) / 2, R.TV_Z - 0.1)); tvScreen.rotation.y = Math.PI; scene.add(tvScreen);
  if (G.sofa) {      // the sofa moves too: its group recentred on its footprint and handed to edit mode
    const so = R.SOFA, cx = (so.x[0] + so.x[1]) / 2, cz = (so.back + so.end) / 2, g = G.sofa;
    buildCushions(g);                                                                // cushions to try (Decor), off by default
    scene.remove(g); g.position.set(cx * M, 0, -cz * M); g.visible = true; delete G.sofa;
    movable("sofa", "Your sofa", g, () => ({ x: cx, z: cz, rot: 0 }), so.x[1] - so.x[0], so.end - so.back, [], false, { when: sofaMine });
  }
  buildSofaBed(); buildSofaBed2(); buildWinBench();
}
/* the room's sofa (S.sofa): yours, or the green corner sofa bed and its storage chaise in place of your sofa and the navy ottoman,
   its corner in your sofa's, its back on the same line; each part moves, turns and takes a colour in Edit. Sizes: geometry.SOFABED ("amelia") */
/* upholstery: cushions swell and pinch at the seams (cushGeo), a chenille sheen, piping, button tufts, the headrests, pull loops,
   the bed's black frame, the chaise's struts. A group one draw a material (mergeStatic) */
/* how much further the shown sofa's open end is than yours (the chaise 62): what stands there moves with it */
const sofaMine = () => S.sofa === "mine" || !S.sofa;   // N440: your own sofa shown (not the green or the grey)
function openEndShift() { const B = S.sofa === "bed" ? R.SOFABED : S.sofa === "grey" ? R.SOFABED2 : null; return B ? B.end_z - R.SOFA.end : 0; }
/* N136: the cloth in the cushion's own shape (o): o.welt the piping round its top (o.bottom its foot) as a ridge, its seams a
   shade down; o.dim buttons' dimples [x, z] (cm from its middle) pressed in; each dimple's depth back in g.userData.dimY for its button */
function cushGeo(w, h, d, crown = 1.2, bulge = 0.8, r = 3, lie = 0.25, o = {}) {   // cm: the top's crown, the sides' swell, the edges' radius, the cloth's lie
  const H = [w / 2 * M, h / 2 * M, d / 2 * M], rr = Math.min(r * M, ...H.map(v => v * 0.45)), m = 3;
  const spans = k => o.dim ? Math.max(4, Math.ceil((2 * H[k] - 2 * rr) / M / 1.8)) : 4, N = [spans(0) + 2 * m, 4 + 2 * m, spans(2) + 2 * m];
  const g = new THREE.BoxGeometry(1, 1, 1, N[0], N[1], N[2]), p = g.attributes.position;
  const I = H.map(v => v - rr), cl = v => Math.max(-1, Math.min(1, v)), ring = new Float32Array(p.count).fill(1);
  const remap = (t, hh, n) => { const u = (t + 0.5) * n;            // a grid dense in the rounded edges, even spans across the flat
    return u <= m ? -hh + rr * u / m : u >= n - m ? hh - rr + rr * (u - n + m) / m : -hh + rr + (2 * hh - 2 * rr) * (u - m) / (n - 2 * m); };
  for (let i = 0; i < p.count; i++) {
    let x = remap(p.getX(i), H[0], N[0]), y = remap(p.getY(i), H[1], N[1]), z = remap(p.getZ(i), H[2], N[2]);
    const qx = cl(x / I[0]) * I[0], qy = cl(y / I[1]) * I[1], qz = cl(z / I[2]) * I[2], dx = x - qx, dy = y - qy, dz = z - qz, l = Math.hypot(dx, dy, dz);
    if (l > 1e-9) { let e = rr; const hz = Math.hypot(dx, dz) / l;   // onto the rounded edge
      if (o.welt && (dy > 0 || o.bottom) && hz > 0.05 && hz < 0.999) {   // the piping: the faces meet at 45° round the edge; a vertex each 15° either side
        const sw = Math.abs(Math.atan2(Math.abs(dy) / l, hz) - Math.PI / 4) / (Math.PI / 12);
        if (sw < 0.5) { e += o.welt * M; ring[i] = 0.93; } else if (sw < 1.5) ring[i] = 0.74; }
      x = qx + dx / l * e; y = qy + dy / l * e; z = qz + dz / l * e; }
    const u = cl(x / I[0]), v = cl(y / I[1]), s = cl(z / I[2]);
    if (y > 0) y += crown * M * (1 - u * u) * (1 - s * s) * (y / H[1]);                   // the top crowns; the bottom stays flat
    x += (x / H[0]) * bulge * M * (1 - v * v) * (1 - s * s); z += (z / H[2]) * bulge * M * (1 - u * u) * (1 - v * v);   // the sides swell
    if (lie && y > 0) y += lie * M * Math.sin(x * 41 + w) * Math.sin(z * 37 + d) * (1 - u * u) * (1 - s * s) * (y / H[1]);   // the cloth's slight lie
    if (lie && z > 0) z += lie * M * 0.6 * Math.sin(x * 33 + h) * Math.sin(y * 29 + w) * (1 - u * u) * (1 - v * v) * (z / H[2]);
    p.setXYZ(i, x, y, z);
  }
  const dimK = new Float32Array(p.count).fill(1);
  if (o.dim) { const dd = (o.dimD || 1.8) * M, s1 = 2.1 * M, s2 = 6.5 * M, low = o.dim.map(() => [1e9, 0]);
    for (let i = 0; i < p.count; i++) { if (p.getY(i) < H[1] * 0.5) continue; let y = p.getY(i), k = 1;
      o.dim.forEach(([cx, cz], j) => { const r2 = (p.getX(i) - cx * M) ** 2 + (p.getZ(i) - cz * M) ** 2, a = Math.exp(-r2 / (s1 * s1)), b = Math.exp(-r2 / (s2 * s2));
        y -= dd * (a + 0.35 * b); k *= 1 - 0.32 * a - 0.08 * b;               // the button's hollow, and the cloth drawn in round it
        if (r2 < low[j][0]) low[j] = [r2, i]; });
      p.setY(i, y); dimK[i] = k; }
    g.userData.dimY = low.map(([, i]) => p.getY(i)); }
  g.computeVertexNormals();
  /* each face mapped in real cm (a tile 20 cm) by the way it faces, so the weave is one size everywhere */
  const nr = g.attributes.normal, uv = g.attributes.uv, T = 0.2;
  for (let i = 0; i < p.count; i++) {
    const ax = Math.abs(nr.getX(i)), ay = Math.abs(nr.getY(i)), az = Math.abs(nr.getZ(i)), X = p.getX(i) / T, Y = p.getY(i) / T, Z = p.getZ(i) / T;
    if (ay >= ax && ay >= az) uv.setXY(i, X, Z); else if (ax >= az) uv.setXY(i, Z, Y); else uv.setXY(i, X, Y);
  }
  /* N137: the shade where a cushion meets what it rests on, in its vertices: its underside 0.55, its sides dark at the foot and
     clear by 60% up; on every path, no draw */
  const col = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const t = Math.min(1, Math.max(0, (p.getY(i) + H[1]) / (2 * H[1]) / 0.6)), k = nr.getY(i) < -0.6 ? 0.55 : 0.68 + 0.32 * t * t * (3 - 2 * t);
    col[i * 3] = col[i * 3 + 1] = col[i * 3 + 2] = k * ring[i] * dimK[i]; }
  g.setAttribute("color", new THREE.BufferAttribute(col, 3));
  return g;
}
function cush(g, x, y, z, w, h, d, mat, crown, bulge, r, o) {   // a cushion in a movable's own coordinates: x, z its centre, y its bottom
  const q = cushGeo(w, h, d, crown, bulge, r, undefined, o); if (!mat.vertexColors) q.deleteAttribute("color");   // N137: the shade only where the cloth takes it (the feet's steel merges with plain boxes)
  const m = new THREE.Mesh(q, mat); m.position.copy(v3(x, y + h / 2, z)); g.add(shadow(m));
  if (o && o.dim && o.tf) o.dim.forEach(([dx, dz], j) => o.tf.push([x + dx, y + h / 2 + q.userData.dimY[j] / M - 0.05, z + dz]));   // N136: each button in its dimple
  return m;
}
function tufts(g, pts, mat) {                                       // [x, y, z] in a movable's coordinates: one mesh of sunk buttons
  const geos = pts.map(([x, y, z]) => { const b = new THREE.SphereGeometry(0.0075, 8, 5); b.scale(1, 0.4, 1);   // N136: a smaller button, down in its dimple
    const p = v3(x, y, z); b.translate(p.x, p.y, p.z); return b; });
  if (!geos.length) return null; const m = new THREE.Mesh(vcol(mergeGeometries(geos), mat), mat); g.add(m); return m;
}
function buildSofaBed() {
  /* the Amelia as its photos: the run (the arm with two stools under it, two seats over the pull-out bed), the corner section (its
     back 165 down the side), the loose chaise; rounded upholstery, the backs piped, square black feet */
  const B = R.SOFABED, so = R.SOFA; if (!B || !so) return;
  // the chenille's own weave and heather (02 CHENILLE), a soft sheen at the edges as the pile catches the light. N633: a third of the
  // sheen, in its own green: a pale one washed the whole sofa to lime, purple in the folds
  const chen = (c, k) => reg(new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.92, sheen: k, sheenRoughness: 0.45, sheenColor: new THREE.Color("#7c8f4a"), map: CHENILLE, bumpMap: CHENILLE_B, bumpScale: 1.6, vertexColors: true }));   // N137: the cushions' own shade
  const fab = chen(B.col, 0.3), seam = chen(new THREE.Color(B.col).multiplyScalar(0.62), 0.17);   // the chenille; its seams, a shade down
  const dimp = chen(new THREE.Color(B.col).multiplyScalar(0.8), 0.13);   // the tufts are dimples in the cloth, as the photos (dark buttons read as dots)
  const steel = reg(new THREE.MeshStandardMaterial({ color: "#1e1e20", roughness: 0.4, metalness: 0.6 }));   // the feet and the bed's frame
  const lining = reg(new THREE.MeshStandardMaterial({ color: "#16181c", roughness: 0.95 }));
  const W = B.w, D = B.run_d, hw = W / 2, hd = D / 2, F = B.foot, t = B.back_t, sh = B.seat_h, cu = 14, base = sh - cu, L = -hd + B.sec_d;
  const xc = -hw + B.corner, xa = hw - B.arm, mid = (xc + xa) / 2, xi = -hw + t;   // the corner's edge, the arm's inside, between the seats, the side back's face
  const g = new THREE.Group(), tf = [], foot = (x, z) => cush(g, x, 0, z, 7, F + 1, 7, steel, 0, 0, 1);
  // N153: at rest (headrests down, stools in, bed in) the whole sofa bed is one draw a material (restMerge); its moving groups only while one moves
  const RS = { hr: [0, 0, 0, 0, 0], st: 0, bed: 0 }; let setRest = null; const sync = () => setRest && setRest(!RS.st && !RS.bed && RS.hr.every(v => !v));
  for (const x of [-hw + 5, xc, mid, xa + 2, hw - 5]) foot(x, -hd + 5);              // square black feet: the back, the run's front, the return's end
  for (const x of [xc + 4, mid, xa - 3]) foot(x, hd - 5);
  for (const x of [-hw + 5, xc - 5]) foot(x, L - 5);
  // the frame, upholstered: the run's back, the side back down the corner section, the corner section's base, the bed bay's deck and back
  const WT = { welt: 0.5 };                                                          // N136: the piping in each part's own edge
  cush(g, 0, F, -hd + t / 2, W, B.back_h - F, t, fab, 1, 0.8, 4, WT);
  cush(g, -hw + t / 2, F, (-hd + t + L) / 2, t, B.back_h - F, L + hd - t, fab, 1, 0.8, 4, WT);
  cush(g, (xi + xc) / 2, F, (-hd + t + L) / 2, xc - xi, base - F, L + hd - t, fab, 0, 0.6, 2);
  lb(g, mid, base - 1, t / 2, xa - xc, 1, D - t, fab);                               // the deck the seats sit on, over the bed's bay
  lb(g, mid, F, -hd + t + 1, xa - xc, base - 1 - F, 2, lining, false);               // the bay's back, dark, seen with the bed out
  // the arm: a deep bridge, the two stools tucked under it from the side (they stand a little proud of it, as in the photos)
  const ax = (xa + hw) / 2;
  cush(g, ax, B.arm_h - 20, 0, B.arm, 20, D, fab, 1.4, 0.8, 6, WT);
  for (const z of [-hd + 3, hd - 3]) cush(g, ax, F, z, B.arm, B.arm_h - 20 - F + 2, 6, fab, 0, 0.5, 2);
  cush(g, xa + 2, F, 0, 4, B.arm_h - 20 - F + 2, D - 10, fab, 0, 0.3, 1);
  // the two stools slide out of the arm's side together; one group
  const T_ = B.stool, tx = hw - T_.w / 2 + T_.proud, stG = new THREE.Group(), stTf = []; g.add(stG);
  for (const z of [T_.z - T_.d / 2 - 1, T_.z + T_.d / 2 + 1]) {   // N400: in the arm's bay, clear of the back frame
    cush(stG, tx, 4, z, T_.w, T_.h - 4, T_.d, fab, 1.5, 0.7, 4, { welt: 0.45, bottom: true, dim: [[-0.22 * T_.w, 0], [0.22 * T_.w, 0]], tf: stTf });
    for (const dx of [-1, 1]) for (const dz of [-1, 1]) lb(stG, tx + dx * (T_.w / 2 - 4), 0, z + dz * (T_.d / 2 - 4), 4, 4, 4, steel); }
  tufts(stG, stTf, dimp); mergeStatic(stG);
  WORK.stools = anim(v => { stG.position.x = -B.stool_out * v * M; RS.st = v; sync(); });
  // the seats: two over the bed, the corner seat, the return's seat facing in; piped fronts, two buttons each
  const sz0 = hd - B.seat_d - 1, bz = (-hd + t + sz0) / 2, bd = sz0 + hd - t, crown = 1.6, sx = xi + bd;
  const seat = (x0, x1, z0, z1) => { const w_ = x1 - x0 - 1, d_ = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;   // four buttons a seat, as the photos; N136: pressed in
    cush(g, cx, base, cz, w_, cu, d_, fab, crown, 0.9, 3.5, { welt: 0.5, bottom: true, dim: [-0.25, 0.25].flatMap(f => [-0.22, 0.22].map(k => [f * w_, k * d_])), tf }); };
  seat(xc, mid, sz0, hd - 1); seat(mid, xa, sz0, hd - 1); seat(sx, xc, sz0, hd - 0.5); seat(sx, xc, hd + 0.5, L - 1);
  // the backs: three along the run (the corner's in its corner), two down the side, leaning back, up to the headrests (81, the frame's top)
  for (const [x0, x1] of [[xc, mid], [mid, xa], [xi, xc]]) { const c = cush(g, (x0 + x1) / 2, sh, bz, x1 - x0 - 1, B.back_h - sh - 3, bd, fab, 2.2, 1.4, 6, WT); c.rotation.x = -0.1; }
  for (const [z0, z1] of [[bz + bd / 2, hd - 0.5], [hd + 0.5, L - 1]]) { const c = cush(g, xi + bd / 2, sh, (z0 + z1) / 2, bd, B.back_h - sh - 3, z1 - z0, fab, 2.2, 1.4, 6, WT); c.rotation.z = -0.1; }
  /* the Clic-Clac headrests: each a pad on the back frame (B.head: 30 deep, 14 thick, 8 over the front), hinged at its front top
     edge; Raise flips it 74°, its foot behind the back cushion. Five (three along the back, two down the side), a group each */
  const HD = B.head, hup = HD.up * Math.PI / 180; WORK.hr = [];
  const headrest = (x, z, span, side) => { const hg = new THREE.Group(), w_ = Math.min(HD.w, span - 2); hg.position.copy(v3(x, B.back_h, z)); g.add(hg);
    if (side) cush(hg, HD.over - HD.d / 2, 0, 0, HD.d, HD.t, w_, fab, 1.3, 1.1, 5.5, WT); else cush(hg, 0, 0, HD.over - HD.d / 2, w_, HD.t, HD.d, fab, 1.3, 1.1, 5.5, WT);
    mergeStatic(hg);
    const i = WORK.hr.length; WORK.hr.push(anim(v => { if (side) hg.rotation.z = hup * v; else hg.rotation.x = hup * v; RS.hr[i] = v; sync(); })); };
  for (const [x0, x1] of [[mid, xa + 12], [xc, mid], [xi, xc]]) headrest((x0 + x1) / 2, -hd + t, x1 - x0, false);   // the arm seat's over the arm's back too
  for (const [z0, z1] of [[bz + bd / 2, hd - 0.5], [hd + 0.5, L - 1]]) headrest(xi, (z0 + z1) / 2, z1 - z0, true);
  for (const [x, z, ry] of [[xi + 32, bz + 26, -0.7], [xa - 26, bz + 22, 0.15]]) {   // the two scatter cushions, plump, sat back against the backs
    const m = new THREE.Mesh(cushGeo(44, 44, 15, 0, 4.5, 9, 0.4), fab); m.position.copy(v3(x, sh + 20, z)); m.rotation.order = "YXZ"; m.rotation.y = ry; m.rotation.x = -0.26; g.add(shadow(m)); }
  tufts(g, tf, dimp);
  /* the pull-out bed: its fabric front under the seats; it pulls out on its castors past its rest (bed_over), its top lifts on the black
     frame to the seats' height, clips back level and settles. Backwards to put it away */
  const bed = new THREE.Group(), top = new THREE.Group(); g.add(bed); bed.add(top);
  const bw = xa - xc - 2, ud = B.bed_out, uz0 = hd - ud, top0 = base - 1.5, rise = sh - top0, over = B.bed_over;
  cush(bed, mid, 4, hd - 2, bw, top0 - 4.5, 4, fab, 0, 0.3, 1.2);
  pipe(bed, mid, top0 - 1, hd + 0.1, bw - 6, seam, true);
  for (const dx of [-0.25, 0.25]) { const lp = new THREE.Mesh(vcol(new THREE.TorusGeometry(0.035, 0.007, 6, 14, Math.PI), fab), fab);
    lp.position.copy(v3(mid + dx * bw, top0 - 3, hd + 0.6)); lp.rotation.z = Math.PI; lp.scale.y = 2.6; bed.add(shadow(lp)); }
  for (const dx of [-1, 1]) { lb(bed, mid + dx * (bw / 2 - 6), 0, hd - 6, 3.2, 4, 3.2, steel); lb(bed, mid + dx * (bw / 2 - 3), 6, (uz0 + hd - 4) / 2, 2, 2, ud - 6, steel, false); }
  { const tt = []; cush(top, mid, 14, (uz0 + hd - 4) / 2, bw - 2, top0 - 14, ud - 4, fab, 1.2, 0.6, 3, { welt: 0.4, dim: [-0.3, 0, 0.3].flatMap(f => [-0.25, 0.25].map(k => [f * bw, k * (ud - 4)])), tf: tt });
    tufts(top, tt, dimp); }
  for (const z of [uz0 + 6, hd - 12]) lb(top, mid, 12, z, bw - 14, 2, 2, steel, false);
  for (const dx of [-1, 1]) lb(top, mid + dx * (bw / 2 - 8), 12, (uz0 + hd - 4) / 2, 2, 2, ud - 10, steel, false);   // the platform's black frame
  mergeStatic(bed); mergeStatic(top);
  /* the lift a scissor each side between the floor rail and the platform's frame; hidden while stowed */
  const lk = new THREE.Group(), za = uz0 + 8, zb = hd - 14, links = []; bed.add(lk);
  for (const dx of [-1, 1]) for (const k of [0, 1]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 1, 8), steel);
    m.position.x = v3(mid + dx * (bw / 2 - 5), 0, 0).x; lk.add(shadow(m)); links.push([m, k]); }
  const linkAt = b => { const yT = 12 + rise * b;
    for (const [m, k] of links) { const z0 = k ? zb : za, z1 = k ? za : zb, dy = yT - 7, dz = z1 - z0;
      m.position.y = (7 + dy / 2) * M; m.position.z = (z0 + dz / 2) * M; m.rotation.x = Math.atan2(dz, dy); m.scale.y = Math.hypot(dy, dz) * M; } };
  /* N138: made up: a duvet over the seats and the platform, two pillows; shown once the bed is out (S.made), one draw */
  const cotton = reg(new THREE.MeshStandardMaterial({ color: "#f1eee7", roughness: 0.95, bumpMap: HESSIAN, bumpScale: 0.25 }));
  const madeG = new THREE.Group(), dz0 = sz0 + 4, dz1 = hd + ud - 2; g.add(madeG);
  cush(madeG, mid, sh - 0.5, (dz0 + dz1) / 2, bw + 4, 5, dz1 - dz0, cotton, 1.2, 1.2, 2.5);                  // the duvet, over the edges a little
  for (const dx of [-0.25, 0.25]) { const pl = cush(madeG, mid + dx * bw, sh + 3, dz0 + 18, bw / 2 - 6, 11, 30, cotton, 2.5, 2.2, 5); pl.rotation.x = -0.25; }
  mergeStatic(madeG); madeG.visible = false;
  const madeSync = () => { madeG.visible = !!S.made && (WORK.sbed ? WORK.sbed.p >= 0.999 : false); };
  WORK.made = { sync: madeSync };
  const sm = k => k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k);
  WORK.sbed = anim(v => { const a = sm(v / 0.5), b = sm((v - 0.5) / 0.3), c = sm((v - 0.8) / 0.2);
    bed.position.z = ((ud + over) * a - over * c) * M; bed.position.y = 3 * (a - c) * M; top.position.y = rise * b * M; lk.visible = a > 0.3; linkAt(b); RS.bed = v; sync(); if (WORK.made) WORK.made.sync(); });
  const cx = so.x[0] + hw, cz = so.back + hd, live = new THREE.Group();
  while (g.children.length) live.add(g.children[0]); g.add(live); mergeStatic(live); setRest = restMerge(g, live, [lk, madeG]); sync();
  movable("sofa2", B.name, g, () => ({ x: cx, z: cz, rot: 0 }), W, D, [fab], false, { when: () => S.sofa === "bed", tints: [[seam, 0.62], [dimp, 0.8]] });   // N135: Edit's colour reaches its seams and dimples
  // the storage chaise: a buttoned lid on two gas struts (Lift the lid), a loop to lift it by, black lining, square black feet
  const C = B.chaise, c = new THREE.Group(), lidH = C.lid, bodyH = C.h - lidH;
  // N135: its own cloth (it shared the sofa's, so recolouring the sofa in Edit was undone as the chaise was placed), following the sofa's colour unless it has its own
  const fabC = chen(B.col, 0.9), seamC = chen(new THREE.Color(B.col).multiplyScalar(0.62), 0.5), dimpC = chen(new THREE.Color(B.col).multiplyScalar(0.8), 0.4);
  for (const dx of [-1, 1]) for (const dz of [-1, 1]) cush(c, dx * (C.w / 2 - 6), 0, dz * (C.d / 2 - 6), 7, F + 1, 7, steel, 0, 0, 1);
  /* N138: the body a real box, 22 deep inside: its base and four upholstered walls 3.2 thick round the lining */
  const bw_ = 3.2, dep = 22;
  cush(c, 0, F, 0, C.w, bodyH - dep - F + 1, C.d, fabC, 0, 0.6, 2.5);
  for (const dz of [-1, 1]) cush(c, 0, bodyH - dep - 1, dz * (C.d / 2 - bw_ / 2), C.w, dep + 1, bw_, fabC, 0.5, 0.5, 1.5);
  for (const dx of [-1, 1]) cush(c, dx * (C.w / 2 - bw_ / 2), bodyH - dep - 1, 0, bw_, dep + 1, C.d - 2 * bw_ + 0.6, fabC, 0.5, 0.5, 1.5);
  for (const [x, z, w_, d_] of [[0, -(C.d - 6.5) / 2, C.w - 6.4, 0.3], [0, (C.d - 6.5) / 2, C.w - 6.4, 0.3], [-(C.w - 6.5) / 2, 0, 0.3, C.d - 6.4], [(C.w - 6.5) / 2, 0, 0.3, C.d - 6.4]])
    lb(c, x, bodyH - 22, z, w_, 22, d_, lining, false);
  lb(c, 0, bodyH - 22, 0, C.w - 6.2, 0.3, C.d - 6.2, lining, false);
  { const lp = new THREE.Mesh(vcol(new THREE.TorusGeometry(0.03, 0.006, 6, 14, Math.PI), fabC), fabC); lp.position.copy(v3(-C.w / 2 + 22, bodyH - 4, C.d / 2 + 0.7)); lp.rotation.z = Math.PI; lp.scale.y = 1.8; c.add(shadow(lp)); }
  const hinge = new THREE.Group(); hinge.position.copy(v3(0, bodyH, -C.d / 2)); c.add(hinge);
  const ltf = []; cush(hinge, 0, 0, C.d / 2, C.w, lidH, C.d, fabC, 1.4, 0.8, 3.5, { welt: 0.5, bottom: true, dim: [-0.3, 0, 0.3].flatMap(f => [-0.22, 0.22].map(k => [f * C.w, k * C.d])), tf: ltf });
  lb(hinge, 0, -0.2, C.d / 2, C.w - 6, 0.3, C.d - 6, lining, false);
  tufts(hinge, ltf, dimpC);
  const struts = new THREE.Group(); c.add(struts);
  for (const x of [-(C.w / 2 - 8), C.w / 2 - 8]) { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.3, 8), steel);
    st.position.copy(v3(x, bodyH + 2, -C.d / 2 + 14)); st.rotation.x = -0.7; struts.add(st); }
  mergeStatic(hinge); mergeStatic(struts);
  // N138: the bed's bedding kept in the chaise, folded (the listing: "extra room for bedding"), seen only with its lid up
  const fold = new THREE.Group(); c.add(fold); const cotC = reg(new THREE.MeshStandardMaterial({ color: "#efebe2", roughness: 0.95, bumpMap: HESSIAN, bumpScale: 0.25 }));
  cush(fold, -C.w / 4 + 2, bodyH - 21.6, 0, C.w / 2 - 10, 8, C.d - 14, cotC, 0.8, 0.8, 2.5); cush(fold, -C.w / 4 + 2, bodyH - 13.6, 0, C.w / 2 - 14, 6, C.d - 18, cotC, 0.8, 0.8, 2.5);   // the duvet, folded twice
  cush(fold, C.w / 4 - 2, bodyH - 21.6, 0, C.w / 2 - 12, 12, C.d - 20, cotC, 2, 1.6, 4);   // the two pillows
  mergeStatic(fold); fold.visible = false;
  const live2 = new THREE.Group(); while (c.children.length) live2.add(c.children[0]); c.add(live2); mergeStatic(live2);
  const setRest2 = restMerge(c, live2, [struts, fold]);   // N153: the chaise one draw a material with its lid shut
  WORK.lid2 = anim(v => { hinge.rotation.x = -1.5 * v; struts.visible = v > 0.85; fold.visible = v > 0.05; setRest2(!v); });
  movable("chaise2", "Its storage chaise", c, () => ({ x: so.x[0] + C.w / 2, z: so.back + B.sec_d + C.d / 2, rot: 0 }), C.w, C.d, [fabC], false, { when: () => S.sofa === "bed", follow: "sofa2", tints: [[seamC, 0.62], [dimpC, 0.8]] });
}
/* N440: the BTM grey corner sofa bed (R.SOFABED2, fit "btm"), a third sofa to try: the long run (lamp arm, three seats), the corner,
   the side run (two seats, its arm) with the pull-out under it, the loose storage ottoman; the drawing's sizes, dark grey chenille */
function buildSofaBed2() {
  const B = R.SOFABED2, so = R.SOFA; if (!B || !so) return;
  const chen = c => reg(new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.94, sheen: 0.35, sheenRoughness: 0.5, sheenColor: new THREE.Color("#949190"),
    map: SLUB, bumpMap: SLUB, bumpScale: 1.5, vertexColors: true }));   // its slubbed chenille (build_textures --slub)
  const fab = chen(B.col), seam = chen(new THREE.Color(B.col).multiplyScalar(0.62)), fabO = chen(B.col);
  const black = reg(new THREE.MeshStandardMaterial({ color: "#151517", roughness: 0.55, metalness: 0.3 }));
  const walnut = reg(new THREE.MeshStandardMaterial({ color: "#5a3a22", roughness: 0.6 }));
  const lamp = reg(new THREE.MeshStandardMaterial({ color: "#fff4dc", emissive: "#ffe2a8", emissiveIntensity: 0.6, roughness: 0.4 }));
  const W = B.w, D = B.run_d, hw = W / 2, hd = D / 2, F = B.foot, t = B.back_t, A = B.arm, sh = B.seat_h, cu = 15, base = sh - cu;
  const L = -hd + B.d, xc = -hw + D, xa = hw - A, xi = -hw + t, zf = hd, zs = L - A;   // the corner's edge, the lamp arm's inside, the side back's face, the run's front, the side arm's inside
  const leg = (grp, x, z, h) => { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.018, h * M, 12), black); l.position.copy(v3(x, h / 2, z)); grp.add(shadow(l)); };
  const g = new THREE.Group(), WT = { welt: 0.5 }, foot = (x, z) => leg(g, x, z, F);
  for (const x of [-hw + 5, xc, (xc + xa) / 2, hw - 5]) { foot(x, -hd + 5); foot(x, zf - 5); }
  for (const z of [(zf + L) / 2, L - 5]) { foot(-hw + 5, z); foot(xc - 5, z); }
  // the frame: the backs along the window and down the side, the bases, the two arms (12.5 wide, 60 high, tufted outsides as the photos)
  const bh = B.h - 12;
  cush(g, 0, F, -hd + t / 2, W, bh - F, t, fab, 0.6, 0.5, 3, WT);
  cush(g, -hw + t / 2, F, (-hd + t + L) / 2, t, bh - F, L + hd - t, fab, 0.6, 0.5, 3, WT);
  cush(g, (xc + xa) / 2, F, (-hd + t + zf) / 2, xa - xc, base - F, zf + hd - t, fab, 0, 0.5, 2);
  cush(g, (xi + xc) / 2, F, (-hd + t + zs) / 2, xc - xi, base - F, zs + hd - t, fab, 0, 0.5, 2);
  const tuft = { welt: 0.5, dim: [-0.3, 0, 0.3].flatMap(f => [[0, f * D]]) };
  const lin = reg(new THREE.MeshStandardMaterial({ color: "#1c1c1e", roughness: 0.95 }));   // the storage's dark lining
  /* a hollow, lined box (cx, cz its middle; y0 its floor's top, dep deep inside, wl its walls), upholstered outside: the storage you see open */
  const hollow = (grp, cx, cz, w, d, y0, dep, wl, mat) => {
    for (const s of [-1, 1]) { cush(grp, cx + s * (w / 2 - wl / 2), y0, cz, wl, dep, d, mat, 0.3, 0.4, 1.2);
      cush(grp, cx, y0, cz + s * (d / 2 - wl / 2), w - 2 * wl + 0.4, dep, wl, mat, 0.3, 0.4, 1.2); }
    lb(grp, cx, y0, cz, w - 2 * wl, 0.4, d - 2 * wl, lin, false);
    for (const s of [-1, 1]) { lb(grp, cx + s * (w / 2 - wl - 0.15), y0, cz, 0.3, dep - 0.5, d - 2 * wl, lin, false);
      lb(grp, cx, y0, cz + s * (d / 2 - wl - 0.15), w - 2 * wl, dep - 0.5, 0.3, lin, false); } };
  const armZ0 = -hd + 16, armDep = 22;
  cush(g, hw - A / 2, F, (-hd + armZ0) / 2, A, B.arm_h - 6 - F, armZ0 + hd, fab, 0.4, 0.6, 3);   // the light's end, solid
  cush(g, hw - A / 2, F, (armZ0 + hd) / 2, A, B.arm_h - 6 - armDep - F, hd - armZ0, fab, 0, 0.6, 3, tuft);
  hollow(g, hw - A / 2, (armZ0 + hd) / 2, A, hd - armZ0, B.arm_h - 6 - armDep, armDep, 2, fab);   // the arm's box, 8.5 × 54, 22 deep
  // the lamp arm's lid lifts on its outer edge onto a storage box (the listing's "lift-up storage compartment"); the light's end stays put
  const armG = new THREE.Group(); armG.position.copy(v3(hw, B.arm_h - 6, 0)); g.add(armG);
  cush(g, hw - A / 2, B.arm_h - 6, (-hd + armZ0) / 2, A, 6, armZ0 + hd, fab, 1, 0.6, 3, WT);
  cush(armG, -A / 2, 0, (armZ0 + hd) / 2, A, 6, hd - armZ0, fab, 1, 0.6, 3, WT);
  mergeStatic(armG);
  cush(g, -hw + D / 2, F, L - A / 2, D, B.arm_h - F, A, fab, 1.2, 0.6, 4, WT);
  // the seats: three along the run, the corner, two down the side; the back cushions on them, 45 high, leaning back to the 88
  const seat = (x0, x1, z0, z1) => cush(g, (x0 + x1) / 2, base, (z0 + z1) / 2, x1 - x0 - 1, cu, z1 - z0, fab, 1.8, 0.9, 3.5, { welt: 0.5, bottom: true });
  const sw = (xa - xc) / B.seats, zc = hd;   // each seat along the run; the side run starts at the run's front
  for (let i = 0; i < B.seats; i++) seat(xc + i * sw, xc + (i + 1) * sw, -hd + t, zf);
  seat(xi, xc, -hd + t, zc);
  const sideW = (zs - zc) / B.side_seats;
  for (let i = 0; i < B.side_seats; i++) seat(xi, xc, zc + i * sideW, zc + (i + 1) * sideW);
  const bk = B.back_cush, bkH = B.h - sh;
  for (let i = 0; i < B.seats; i++) { const c = cush(g, xc + (i + 0.5) * sw, sh - 1, -hd + t + bk / 2, sw - 1.5, bkH, bk, fab, 2.4, 1.6, 6, WT); c.rotation.x = -0.12; }
  { const c = cush(g, (xi + xc) / 2, sh - 1, -hd + t + bk / 2, xc - xi - 1.5, bkH, bk, fab, 2.4, 1.6, 6, WT); c.rotation.x = -0.12; }   // the corner's two,
  { const c = cush(g, xi + bk / 2, sh - 1, (-hd + t + bk + zc) / 2, bk, bkH, zc + hd - t - bk - 1.5, fab, 2.4, 1.6, 6, WT); c.rotation.z = 0.12; }   // one on each wall, 45 high, 11 thick
  for (let i = 0; i < B.side_seats; i++) { const c = cush(g, xi + bk / 2, sh - 1, zc + (i + 0.5) * sideW, bk, bkH, sideW - 1.5, fab, 2.4, 1.6, 6, WT); c.rotation.z = 0.12; }
  // three 40 cushions, as the photos: the corner, the middle seat, the side's end
  const P = B.pillow;
  for (const [x, z, ry] of [[xi + 30, -hd + t + 26, -0.75], [xc + 1.5 * sw, -hd + t + 22, 0.1], [xi + 22, zs - 26, -1.4]]) {
    const m = new THREE.Mesh(cushGeo(P, P, 13, 0, 4, 8, 0.4), fab); m.position.copy(v3(x, sh + P / 2 - 3, z)); m.rotation.order = "YXZ"; m.rotation.y = ry; m.rotation.x = -0.25; g.add(shadow(m)); }
  // the lamp arm's fold-down walnut tray (a cup hole) and its reading light, a black gooseneck at the arm's back
  const T = B.tray;
  // the tray stands hidden in the arm; it swings up and out on a hinge in the arm's inside, under the storage lid, so both open together
  const trG = new THREE.Group(); trG.position.copy(v3(xa - 0.5, B.arm_h + 0.2, zf - 1)); g.add(trG);   // N440: it swings out sideways, flat, on a pin at the arm's front
  { const bd_ = new THREE.Mesh(new THREE.BoxGeometry(T.w * M, T.t * M, T.d * M), walnut); bd_.position.set(T.w / 2 * M, T.t / 2 * M, -T.d / 2 * M); trG.add(shadow(bd_));
    const r = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.004, 20), black); r.position.set((T.w - 9) * M, (T.t + 0.05) * M, -T.d / 2 * M); trG.add(r); }
  { const pts = [[hw - A / 2, B.arm_h, -hd + 8], [hw - A / 2, B.arm_h + 18, -hd + 8], [hw - A / 2 - 4, B.arm_h + 26, -hd + 12], [hw - A / 2 - 10, B.arm_h + 27, -hd + 18]].map(q => v3(...q));
    const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.005, 6), black); g.add(tube);
    const head = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.018, 0.05, 12), black); head.position.copy(pts[3]); head.rotation.z = 1.2; g.add(head);
    const bulb = new THREE.Mesh(new THREE.CircleGeometry(0.013, 12), lamp); bulb.position.copy(pts[3]).add(new THREE.Vector3(0, -0.012, 0)); bulb.rotation.x = Math.PI / 2; g.add(bulb); }
  // the pull-out: a platform 55 × 114.5 under the side run's seats; it slides out beside them and lifts level with them (44)
  const PU = B.pull, pu = new THREE.Group(), top = new THREE.Group(); g.add(pu); pu.add(top);
  const pz = (zc + zs) / 2, px = xc - PU.w / 2 - 2, top0 = base - 2;
  cush(pu, xc + 0.5, 3, pz, 1.5, top0 - 3, PU.d - 2, fab, 0, 0.3, 0.6);            // its front panel, flush with the base
  for (const dz of [-1, 1]) lb(pu, px, 0, pz + dz * (PU.d / 2 - 4), PU.w - 6, 3, 3, black);   // the runner bars on castors
  cush(top, px, 4, pz, PU.w, top0 - 4, PU.d, fab, 1.2, 0.6, 3, { welt: 0.4 });
  for (const dz of [-1, 1]) lb(top, px, 0, pz + dz * (PU.d / 2 - 8), PU.w - 10, 4, 2, black, false);   // the lifting frame's legs
  mergeStatic(top); mergeStatic(pu);
  const sm = k => k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k);
  /* made up (S.made, as the green's): a duvet over the side seats and the pull-out, two pillows at the corner; once it's out */
  const cot = reg(new THREE.MeshStandardMaterial({ color: "#f1eee7", roughness: 0.95, bumpMap: HESSIAN, bumpScale: 0.25 })), mdG = new THREE.Group(); g.add(mdG);
  const mx0 = xi + bk, mx1 = xc + PU.w + 2;
  cush(mdG, (mx0 + mx1) / 2, sh - 0.5, (zc + zs) / 2, mx1 - mx0 + 3, 5, zs - zc - 1, cot, 1.2, 1.2, 2.5);
  for (const f of [0.27, 0.73]) { const pl = cush(mdG, mx0 + f * (mx1 - mx0), sh + 3, zc + 16, (mx1 - mx0) / 2 - 6, 11, 28, cot, 2.5, 2.2, 5); pl.rotation.x = 0.25; }
  mergeStatic(mdG); mdG.visible = false;
  const md2 = () => { mdG.visible = !!S.made && S.sofa === "grey" && WORK.sbed2.p >= 0.999; }, md1 = WORK.made;
  WORK.made = { sync: () => { if (md1) md1.sync(); md2(); } };
  WORK.sbed2 = anim(v => { const a = sm(v / 0.6), b = sm((v - 0.6) / 0.4); pu.position.x = -(PU.w + 2) * a * M; top.position.y = (sh - top0) * b * M; if (WORK.made) md2(); });
  WORK.tray2 = anim(v => { trG.rotation.y = -Math.PI / 2 * (1 - sm(v)); trG.visible = v > 0.02; });   // from the arm's front it swings round, level, over the seat
  WORK.arm2 = anim(v => { armG.rotation.z = 1.25 * sm(v); });
  const live = new THREE.Group(); while (g.children.length) live.add(g.children[0]); g.add(live); mergeStatic(live);
  movable("sofa3", B.name, g, () => ({ x: so.x[0] + hw, z: so.back + hd, rot: 0 }), W, D, [fab], false, { when: () => S.sofa === "grey", tints: [[seam, 0.62]] });
  // the loose storage ottoman, 61.5 square, 44 high on black legs, in front of the lamp arm's seat
  const O = B.ott, c = new THREE.Group();
  for (const dx of [-1, 1]) for (const dz of [-1, 1]) leg(c, dx * (O.w / 2 - 6), dz * (O.d / 2 - 6), O.foot);
  const oDep = 24, oy = O.h - 10 - oDep;                                              // a box 55 × 55 inside, 24 deep: blankets in it
  cush(c, 0, O.foot, 0, O.w, oy - O.foot, O.d, fabO, 0, 0.6, 2.5);
  hollow(c, 0, 0, O.w, O.d, oy, oDep, 3, fabO);
  const oh = new THREE.Group(); oh.position.copy(v3(0, O.h - 10, -O.d / 2)); c.add(oh);   // the lid, hinged at the back
  cush(oh, 0, 0, O.d / 2, O.w, 10, O.d, fabO, 1.4, 0.8, 3.5, { welt: 0.5, bottom: true });
  mergeStatic(oh); mergeStatic(c);
  WORK.lid3 = anim(v => { oh.rotation.x = -1.5 * sm(v); });
  const ox = so.x[0] + W - A - O.w / 2 - 0.5, oz = so.back + D + O.d / 2 + 0.5;
  movable("ott3", "Its storage ottoman", c, () => ({ x: ox, z: oz, rot: 0 }), O.w, O.d, [fabO], false, { when: () => S.sofa === "grey", follow: "sofa3" });
}
/* N745: the window bench over the radiator (house/places.py living_winseat: 100 × 40 × 78, x 152 to 252, clear of rear speaker 2). An option
   in the sofa's row: while it is chosen none of the three sofas shows (each shows only for its own S.sofa), off by default. */
function buildWinBench() {
  const W = 100, D = 40, H = 78, T = 1.8, top = H - 6;
  const wood = reg(new THREE.MeshStandardMaterial({ color: "#c48c57", map: OAK_TEX, roughness: 0.55 }));
  const fab = reg(new THREE.MeshPhysicalMaterial({ color: "#9a9f98", roughness: 0.94, sheen: 0.35, sheenRoughness: 0.5,
    sheenColor: new THREE.Color("#949190"), map: SLUB, bumpMap: SLUB, bumpScale: 1.5, vertexColors: true }));
  const g = new THREE.Group(), x0 = -W / 2, z0 = -D / 2;   // z0 the window wall's side (z runs negative towards it), the room side at z0 + D
  for (const u of [x0, x0 + W - T]) ibox(g, u, 0, z0 + 1, T, top, D - 1, wood);                 // the two ends
  ibox(g, x0, top - 2.5, z0, W, 2.5, D, wood);                                              // the top under the cushion
  for (let u = x0 + T + 2; u + 2.5 < x0 + W - T - 1; u += 6) ibox(g, u, 6, z0 + D - 2, 2.5, top - 8.5, 2, wood);   // the slats the radiator's heat comes through
  ibox(g, x0 + T, 6, z0 + D - 2, W - 2 * T, 3, 2, wood);                                            // the rail under them
  cush(g, 0, top, 0, W - 2, 6, D - 2, fab, 1.2, 0.8, 3);
  movable("winbench", "Window bench over the radiator", g, () => ({ x: 202, z: -288, rot: 0 }), W, D, [fab], false, { when: () => S.sofa === "bench" });
}
let bar2;

/* ---------------------------------------------------------------- apply the options */
function drop(group, list) {   // take a fixture and its lights out of the scene, freeing their GPU memory
  fixtures.remove(group);
  const mats = new Set(); group.traverse(o => { if (o.geometry) o.geometry.dispose(); [].concat(o.material || []).forEach(m => mats.add(m)); }); retire(mats);
  list.forEach(l => { scene.remove(l, l.target); if (l.shadow && l.shadow.map) l.shadow.map.dispose(); });
  list.length = 0;
}
let built = {};
function applyState() { const out = livShow(); try { setState(); } finally { if (out) livingFromOutside(); } }   // N37: from outside, a setting changed kept the living room shown (+91 draws)
function setState() {
  solidDirty();
  S.site = "C"; S.cab = "compact"; if (S.cabw !== "80") S.cabw = "90";   // client: "the compact cabinet is our only choice for the table now"
  if (cab && cab.userData.w !== cabC().top[0]) rebuildCab();
  G.unit_in.visible = !S.drawers; G.unit_out.visible = S.drawers;
  const b2k = fixKey("bar2"), b1k = fixKey("bar1");   // N120: bar 2's heads are the same whatever the table does
  if (built.bar2 !== b2k) { if (bar2) drop(bar2, lights.bar2); bar2 = buildBar(R.BAR2, lights.bar2, "bar2"); built.bar2 = b2k; }
  if (GS.bar1 && built.bar1 !== b1k) { drop(GS.bar1, lights.bar1); GS.bar1 = buildBar(R.BAR1, lights.bar1, "bar1"); }   // turned or aimed
  built.bar1 = b1k;
  const lk = S.lamp + JSON.stringify(S.layout.lamp || {}) + fixKey("lamp");
  if (built.lamp !== lk) { buildLamp(); built.lamp = lk; }
  if (G.now_ledge) G.now_ledge.visible = !(S.plants === "breast" && S.sugg.alcoveshelves) && !(S.sugg.barcase && caseBreast());   // it moves with the records; the drinks cabinet takes its place
  placeChairs();                                                                   // the chair cupboard, its doors, the chairs in it
  placeWork();                                                                     // the blind, the records, the trolley
  if (WORK.made) WORK.made.sync();                                                 // N138: the sofa bed made up, once it's out
  applyDecor();                                                                    // the rug, cushions, curtains, the case's fill and frame
  applySvar();                                                                     // the suggestions' versions
  placeAll();
  repaint();
  applyLight();
  adoptLights(scene);                                                              // new lights (a rebuilt bar or lamp) join the fixed set
  updateCaption();
  store.set(KEY, S);
  try { applyNow(); } catch (e) { caught(e, "applyNow"); }                                       // the ledge's LP
  dirty();
}
/* Warmth, one setting for every warm-white light (candle to neutral; the middle the bulbs' own), unless a light has its own colour */
const WARMTH = [new THREE.Color("#ffbf86"), new THREE.Color(WARM), new THREE.Color("#fff3e4")];   // candle-warm, the bulbs' warm white, neutral
function warmColour() { const w = Math.max(0, Math.min(100, S.warm ?? 50)) / 50; return w <= 1 ? WARMTH[0].clone().lerp(WARMTH[1], w) : WARMTH[1].clone().lerp(WARMTH[2], w - 1); }
/* reflections by surface (glass, the TV and gloss more, matte and fabric less). the window by night a faint mirror of the room,
   by day a light sky sheen */
function envLevels(day) {
  const own = ENV.tex && scene.environment === ENV.tex, g = own ? ENV.gain : 1;
  if (winGlass) { winGlass.userData.envK = day ? 0.4 : 1.2; winGlass.opacity = day ? 0.06 : 0.1; }
  glassAll();   // N104: the house's windows by the time of day
  MATS.forEach(m => { if (!("envMapIntensity" in m)) return;
    if (m.userData.envK === undefined) m.userData.envK = m.roughness < 0.25 ? 2.4 : m.roughness < 0.5 ? 1.5 : m.roughness > 0.85 ? 0.7 : 1;
    m.envMapIntensity = (day ? 0.16 : 0.12) * m.userData.envK * g; });   // day 0.25 → 0.16, less washed
}
/* the room's own reflections: a cube camera in its middle once it has settled (1.2 s), in HD on a real graphics card (no new
   shaders) and in saved pictures; phones and Fast keep the studio */
const ENV = { rt: null, cam: null, pm: null, tex: null, studio: null, t: 0, gain: 0.8 };
function roomEnv() {
  if (!started) return;
  if (S.tod === "day") { if (ENV.studio && scene.environment !== ENV.studio) { scene.environment = ENV.studio; envLevels(true); } return; }   // by day the bright garden in the window swamped it: the studio stays
  if (!ENV.rt) { ENV.rt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType }); ENV.cam = new THREE.CubeCamera(0.05, 40, ENV.rt); ENV.pm = new THREE.PMREMGenerator(gl); }
  ENV.cam.position.copy(v3(R.W / 2, 125, (R.WINDOW_Z + R.RECESS_Z) / 2));
  /* the whole room, not the cutaway. N54: its cut put out of the way, not switched off (off drew through about 20 shaders of its own) */
  const A = CLIP[0], an = A.normal.clone(), ak = A.constant; A.normal.set(0, 0, 1); A.constant = 1e3;
  const sunI = sun ? sun.intensity : 0; if (sun) sun.intensity = 0;            // the sun's patch stays out of the reflections (it lit the room twice)
  try { ENV.cam.update(gl, scene); } finally { A.normal.copy(an); A.constant = ak; if (sun) sun.intensity = sunI; }
  const t = ENV.pm.fromCubemap(ENV.rt.texture).texture;
  if (ENV.tex) ENV.tex.dispose();
  ENV.tex = t; scene.environment = t; envLevels(S.tod === "day"); dirty();
}
/* N301 (Emma, 27 Nov: "the shading of the way the lights hit in the living room still changes as i walk in there"): with the whole house
   lit (WHOLE) the evening's reflections are the living room's own capture in every room and while moving, made again only when the
   lights change (they swapped to the studio's outside the living room and on each move, then back a second after you stopped) */
function envSoon() {
  clearTimeout(ENV.t);
  if (WHOLE && started) {   // N305: the neutral studio in every room (the living room's capture tinted the whole house its mint)
    if (ENV.studio && scene.environment !== ENV.studio) { scene.environment = ENV.studio; envLevels(S.tod === "day"); dirty(); } return; }
  if (started && aoLive()) ENV.t = setTimeout(roomEnv, 1200);
  else if (ENV.studio && scene.environment !== ENV.studio) { scene.environment = ENV.studio; envLevels(S.tod === "day"); }
}
/* N684 (28 Dec): by evening the windows' dusk was a strong blue light, a cold cast on the walls beside the lamplit ones. Less of it,
   and the evening's fill warm, as lamplight off the walls is; the ceilings stay white (Emma, 17 Dec: 20_1's finPatch) */
const DUSK = { win: 0.4, col: "#8d90ab", fill: "#ffd9b0", k: 0.42 };
let lastTod = null;   // the time of day applyLight last saw
const BLIND_PARTS = ["office_blind", "bed2_blind"];   // N832: the plan's roller blinds, parts (the screen's way): the house's Pull blinds toggle (S.blinds) lowers or raises them
function blindsApply() {
  for (const k of BLIND_PARTS) { const P = HPARTS[k]; if (!P) continue; const to = S.blinds ? 0 : 1;
    if (P.tw ? P.tw.to === to : P.t === to) continue; P.tw = { a: P.t, to, t0: performance.now() }; dirty(); }
}
function applyLight() {
  blindsApply(); bakeTod();
  placeRoomLights();                                          // a room of the house: its ceiling lights, day or evening
  const day = S.tod === "day" || S.view === "house", hd = S.quality === "hd";   // the whole house by day (inside, the rooms keep the time you set)
  const L = {}; LAYERS.forEach(k => L[k] = lvl(k));          // the sliders (a scene button fills them in), times the master
  const warmC = warmColour();                                 // Warmth
  const set = (list, lv) => list.forEach(l => {
    l.intensity = (l.userData.k || 1) * Math.pow(lv / 100, 1.6);
    l.visible = lv > 0;
    if (l.userData.colKey) { const c = S.col[l.userData.colKey]; if (c && c !== WARM) l.color.set(c); else l.color.copy(warmC); }   // the smart bulbs' colour, or Warmth
    else if (l.userData.warm) l.color.copy(warmC);
    if (l.isSpotLight) { l.castShadow = hd && lv > 0; if (l.userData.glow) l.userData.glow.material.color.set(lv > 0 ? (S.col[l.userData.colKey] || "#fff3dc") : "#3a3a3a"); }
  });
  const area = hd ? 1 : 0;      // Fast leaves out the area lights (the most expensive) and lifts the fill to make up
  set(lights.strip, L.strip * area); set(lights.uprights, L.uprights * area); set(lights.bias, L.bias * area); set(lights.bar1, L.bar1); set(lights.bar2, L.bar2);
  if (!hd) for (const bar of [lights.bar1, lights.bar2]) bar.forEach((l, i) => {   // Fast lights each bar with two of its four heads (1.6 times as bright, the fill does the rest)
    if (i % 2) l.visible = false; else l.intensity *= 1.6; });
  lights.fill.forEach(l => { const lv = hd ? 0 : L[l.userData.fill]; l.intensity = l.userData.k * Math.pow(lv / 100, 1.6); l.visible = lv > 0;
    if (l.userData.colKey) { const c = S.col[l.userData.colKey]; l.color.copy(c && c !== WARM ? new THREE.Color(c) : warmC); } else l.color.copy(warmC); });
  set(lights.lamp, (S.layout.lamp || {}).off ? 0 : L.lamp);  // the lamp's colour bulbs dim in their app (or it's been removed)
  scene.traverse(o => { if (o.isLight && o.userData.accent) o.intensity = o.userData.accent * 1.5 * Math.pow(L.accent / 100, 1.6); });   // Accents (70 is about the old fixed level)
  for (const l of [...lights.bar1, ...lights.bar2, ...lights.lamp]) {   // each head's own switch, level and colour
    const h = headOf(l.userData.hk); if (!l.userData.hk || !Object.keys(h).length) continue;
    const g = l.userData.glow;
    if (h.on === false) { l.intensity = 0; if (g) g.material.color.set("#3a3a3a"); continue; }
    if (h.lv !== undefined) l.intensity = l.intensity * Math.pow(Math.max(0, Math.min(100, h.lv)) / 100, 1.6);
    if (h.col) { l.color.set(h.col); if (g && l.intensity > 0) g.material.color.set(h.col); }
  }
  capShadows(hd ? SHADOW_CAP : 0);                            // never more shadowed spots than the graphics card can take
  set(lights.tv, L.bias > 0 && hd ? 100 : 0);
  ledMat.color.set(L.strip > 0 ? "#ffd9a8" : "#5a5248").multiplyScalar(L.strip > 0 ? 0.6 + L.strip / 100 * 1.4 : 1);
  runLed.color.set(L.uprights > 0 ? (S.col.strips || "#ffd9a8") : "#5a5248").multiplyScalar(L.uprights > 0 ? 0.6 + L.uprights / 100 * 1.4 : 1);   // smart colour strips
  ceilMat.emissiveIntensity = 0.55 * Math.pow(L.strip / 100, 1.2);
  tvScreen.material = S.ideas.sync ? screenFilm : L.bias > 0 ? screenOn : screenOff;   // the backlight idea plays a film
  lboxFace.material.color.set(S.lbox && !day ? "#ffffff" : "#5a5a5e");
  laserDots.visible = S.laser && !day;
  if (pcGlow) { pcGlow.visible = !!S.pc; pcLight.visible = !!S.pc; }
  for (const [k, g] of Object.entries(IDEA_G)) g.visible = k === "case" ? caseOn() : !!S.ideas[k];          // ideas, off by default
  if (G.frames) G.frames.visible = !caseBreast();                                                             // the case replaces the frames
  placeCorner();
  if (G.frames) G.frames.position.y = S.site !== "A" && S.plants === "breast" ? 0.3 : 0;                        // up 30 over the 158 plant stand
  if (ideaLed) ideaLed.color.set(day ? "#8a8578" : "#fff1d6");
  curtShut.visible = !!S.curtains; curtOpen.visible = !S.curtains;
  win.intensity = day ? 70 : 11 * DUSK.win; win.color.set(day ? "#eef0f2" : DUSK.col);   // dusk light, not black (a softer, less blue day)
  view.material.color.set(day ? "#dfe6ec" : "#1d2535");   // a plain sky (by day the 3D shows the modelled outside instead)
  // bounce light, standing in for the walls' relight, in proportion to what's on (more, so the room reads evenly lit)
  const on = (L.strip * 1.0 + L.uprights * 0.3 + L.bar1 * 0.5 + L.bar2 * 0.5 + L.lamp * 0.35 + L.accent * 0.06 + (L.bias > 0 ? 8 : 0) + (S.lbox ? 4 : 0)) / 100;
  hemi.intensity = day ? 0.3 + (hd ? 0 : 0.25) : 0.04 + on * 0.26 + (hd ? 0 : (L.strip * 0.0075 + L.uprights * 0.0015 + (L.bias > 0 ? 0.08 : 0)));   // less bounce, more shape
  win.visible = hd || day;
  envLevels(day);
  if (sun) sun.intensity = sunLux();                                                      // the sun, by day in HD
  envSoon();
  gl.toneMappingExposure = S.view === "house" && R.HOUSE3 ? 0.32 : day ? 0.4 : 0.58;   // the client: "all lighting the same across the house": every room one exposure (the house's rooms had 0.32 by day), the outside a little lower
  const outside = HOUSEV(S.view);                                                    // the built house in daylight
  /* N294 (Emma, 26 Nov: "light and walls change as I walk in"): the living room stood in with the house drawn round it takes the house
     rooms' fill, so a room looks the same through a doorway as from inside it */
  const inLiv = S.view === "livstand" && !!(R.HOUSE3 && houseG), inAny = !!ROOMV() || inLiv || !outside && !!R.HOUSE3;   // N781: the living room's views, one fill
  skyFill.intensity = outside || inAny ? (day ? (hd && inAny && WINLIGHTS.some(l => l.visible) ? 1.4 : 2.6) : 0.5) : hd ? 0 : day ? 3.5 : 1;   // a room with windows, by day in HD: less even fill, more from its windows and light (it read flat and grey)               // Fast's living room (no window light) as bright as the other rooms
  const inK = !!ROOMV();                                                                // in a room of the house, light off its pale floor and walls,
  const sky = outside && !inK; skyFill.color.set(sky ? "#dfe8f1" : hemi.color); skyFill.groundColor.set(sky ? "#5d5446" : "#d9d3c9");
  if (inAny && !day) { skyFill.color.set(DUSK.fill); skyFill.groundColor.set(DUSK.fill); }
  // the rooms' fill the living room's tint (it was the sky's blue); the living room's own lights stay upstairs
  if (inAny) { hemi.intensity = day ? (hd && WINLIGHTS.length ? 0.38 : 0.5) : 0.2; }   // by day in HD the window lights (less even fill); the sun, the room's light and its windows' kept (a second change of a light, Warmth, put them out)   // every light of the living room's, the spots too
  /* R1: by evening a house room is lit by its own ceiling light (placeRoomLights): the fill and studio down, a warm pool */
  if (inAny && !day && hd) { hemi.intensity = 0.08; skyFill.intensity = DUSK.k; }   // N86: an evening in HD lit by its own light (the 0.5 fill washed every wall alike)
  houseEnvK(inAny && !day ? (hd ? 0.25 : 0.35) : 1); frameLift(inAny);
  scene.background.set((outside || inLiv && WHOLE) && R.HOUSE3 ?   /* N301: the living room's night sky as the house's */ (day ? "#c6d6e3" : "#1b2233") : "#0d100e");             // and a sky behind it
  if (gl.shadowMap.enabled !== hd) { gl.shadowMap.enabled = hd; MATS.forEach(m => m.needsUpdate = true); sizeRenderer(); if (LIVE && started) precompile(); }
  if (started) { if (ROOMV() && S.tod !== lastTod) applyFloors(); else outdoor(); lastTod = S.tod; }   // day or evening changes the living room's window; and a room's (applyFloors ends in outdoor), only when it changes (not each slider move)
  reshadow();
  dirty();
}
const screenOff = new THREE.MeshStandardMaterial({ color: "#050506", roughness: 0.12, metalness: 0.2 });
const screenOn = new THREE.MeshBasicMaterial({ map: SCREEN_TEX, toneMapped: false, color: "#d8d8d8" });
const screenFilm = new THREE.MeshBasicMaterial({ map: FILM_TEX, toneMapped: false, color: "#d8d8d8" });

