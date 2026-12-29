let houseG = null, HMATS = null;   // the whole house, drafted (The whole house view); its materials
let HBUILD = null;     // builds (or rebuilds, with edits) one floor of the house
function buildHouse() {
  const HS = R.HOUSE; if (!HS) return;
  houseG = new THREE.Group(); houseG.name = "houseG"; houseG.visible = false; scene.add(houseG);
  let cur = houseG;                                                               // each floor its own group (the floor picker)
  const TK = R.HOUSE3 ? { "#5d6a44": "lawn", "#b4afa5": "concrete", "#c9c5bd": "paving", "#5b5b5e": "road", "#a7a299": "paving", "#9a5a43": "brick", "#6b5644": "fence" } : {};   // the fences' boards
  const mats = {}, mat = c => mats[c] || (mats[c] = (() => { const T = TK[c] && houseTex(TK[c]); const m = reg(new THREE.MeshStandardMaterial({ color: T && !T.tint ? "#ffffff" : c, map: T ? T.map : null, normalMap: T && T.normal || null, roughness: 0.9 })); return noCut(m); })());   // N377: the house's six far planes, its shaders   // and the photo-textures' normals
  const box = (xa, xb, ya, yb, za, zb, c) => { const p = v3((xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2), g = new THREE.BoxGeometry(Math.max(1, Math.abs(xb - xa)) * M, Math.max(1, Math.abs(yb - ya)) * M, Math.max(1, Math.abs(zb - za)) * M);
    if (TK[c]) worldUV(g, TK[c], p);
    const b = new THREE.Mesh(g, mat(c)); b.position.copy(p); b.receiveShadow = true; cur.add(b); return b; };
  const label = (lines, x, y, z) => {
    const cv = document.createElement("canvas"), g = cv.getContext("2d"); cv.width = 512; cv.height = 160;
    g.fillStyle = "rgba(255,252,245,0.92)"; g.beginPath(); g.roundRect ? g.roundRect(4, 4, 504, 152, 40) : g.rect(4, 4, 504, 152); g.fill();
    g.fillStyle = "#1d2a22"; g.textAlign = "center"; g.font = "600 52px Figtree, system-ui, sans-serif"; g.fillText(lines[0], 256, lines[1] ? 70 : 96, 470);
    if (lines[1]) { g.font = "400 36px Figtree, system-ui, sans-serif"; g.fillStyle = "#4b5650"; g.fillText(lines[1], 256, 122, 470); }   // squeezed to fit, not cut ("under the garage")
    if (SMALL) { cv.height = 112; g.clearRect(0, 0, 512, 160); g.fillStyle = "rgba(255,252,245,0.94)"; g.beginPath(); g.roundRect ? g.roundRect(4, 4, 504, 104, 52) : g.rect(4, 4, 504, 104); g.fill();
      g.fillStyle = "#1d2a22"; g.textAlign = "center"; g.font = "600 60px Figtree, system-ui, sans-serif"; g.fillText(lines[0], 256, 78, 470); }   // a phone shows the name only, larger
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
    /* U3: the same size on screen however far off (they were a few pixels tall on a phone, from a floor's view) */
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthTest: false, toneMapped: false, sizeAttenuation: false })); sp.renderOrder = 999;
    const px = SMALL ? 30 : 46, asp = cv.width / cv.height;   // its height in screen pixels, whatever the lens
    sp.onBeforeRender = (r, sc, cam) => { const k = 2 * px / Math.max(200, canvas.clientHeight) * Math.tan((cam.fov || 50) * Math.PI / 360); if (sp.scale.y !== k) { sp.scale.set(k * asp, k, 1); sp.updateMatrixWorld(); } };
    sp.scale.set(0.05 * asp, 0.05, 1); sp.position.copy(v3(x, y, z)); sp.userData.hlabel = true; sp.userData.px = [px * asp, px]; cur.add(sp); };
  const FLOOR = { kitchen: "#d6cfc2", bathroom: "#c3d6dc", wc: "#c3d6dc", garage: "#aaa69e", secret: "#8d8880", porch: "#b9a58e" }, WALL = "#f2eee6", WH = 110;
  const H3 = R.HOUSE3;
  if (H3) {
    /* the house built from house/model.py: walls with their openings cut, uPVC frames and glass, brick, floors, the lower flight,
       the fittings, the tiled roof and dormer. Merged per floor and material */
    /* B2: contact shadows: a soft patch darkest under the piece's middle (each box's own 0–1 UVs), never writing depth */
    const contactMat = () => { const tex = canvasTex(128, 128, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, 2, w / 2, h / 2, w / 2);
        gr.addColorStop(0, "rgba(0,0,0,0.55)"); gr.addColorStop(0.55, "rgba(0,0,0,0.35)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.clearRect(0, 0, w, h); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
      const m = reg(new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, toneMapped: false }));
      m.clippingPlanes = []; m.userData.hk = "contact"; return m; };
    // the stair wall up to the landing in the living room's own stair-wall paint (a copy, so Look's colour follows it up the stairs)
    const stairMat = () => { const m = paintMat(lum("#2d5a46") / BASE_L, false, false, "w:stairs").clone(); paintMats.set("house:stairs", reg(m));
      const rk = (H3.depth_rank || {}).stairpaint ?? 2; m.polygonOffset = true; m.polygonOffsetFactor = 0; m.polygonOffsetUnits = -2 * rk;
      m.clippingPlanes = []; m.userData.hk = "stairpaint"; m.onBeforeCompile = paintGrain; m.customProgramCacheKey = () => "paintwall"; return m; };   // N172: its emulsion as the walls   // the client: "first floor landing west wall should match the living room west wall and act as one wall": never the landing's palette
    /* the pieces that give light: their glow (V3.76 a bulb, N345 a shade and a glass dome round theirs, V2.48 the office's lamp, v60 the LEDs, v61 the PC, screens) */
    /* N696: white china and a thin white cloth pass the room's light on to their own shaded sides, which no light here reaches (they
       drew dark grey): a little of their own colour given back. Nothing else shares it, so no light or shader more */
    /* N697: the white doors facing into a room drew blue-grey the same way */
    const CHINA = "#fff3e6";
    const GLOWS = { sanitary: [CHINA, 0.14], bpanel: [CHINA, 0.2], curtain: [CHINA, 0.16], door_white: [CHINA, 0.12],
      led: ["#ffffff", 1.5], pc_glow: ["#cfe0ff", 0.9], screen: ["#1b2433", 0.12], lamp_purple: ["#8a45ff", 2.2], bulb: ["#ffc98a", 4],
      dome_lit: ["#ffdcb0", 1.1], shade_lit: ["#ffc98a", 0.45], bar_lit: ["#ffe6c8", 1.3] };   // N348: the hall's Annuschka
    const m3 = {}, mat3 = k => m3[k] || (m3[k] = k === "contact" ? contactMat() : k === "stairpaint" ? stairMat() : (() => { const [c, r] = H3.mats[k] || ["#cccccc", 0.9], gl3 = k === "glass" || k === "glass_frost", T = houseTex(k);
      const m = reg(new THREE.MeshStandardMaterial({ color: T && !T.tint && !BED_TINT.has(k) ? "#ffffff" : c, map: T ? T.map : null, bumpMap: T && T.bump ? T.map : null, bumpScale: T ? T.bump : 1, normalMap: T && T.normal || null, roughness: T && T.rough ? Math.min(1, r / T.roughMean) : r, roughnessMap: T && T.rough || null, metalness: k === "brass" || k === "chrome" || k === "steel" ? 0.8 : { sink: 0.7, sink_bowl: 0.5, sink_floor: 0.3, mirror: 0.25 }[k] || 0,   /* 17 Dec 2026: the sink's satin steel, darker to the bowls' floors */ transparent: gl3, opacity: gl3 ? (k === "glass" ? 0.14 : 0.86) : 1,   /* clear (0.3 tinted the outside blue-green); frosted, the light through */ depthWrite: !gl3, side: HOUSE_SIDE,
        emissive: GLOWS[k] ? GLOWS[k][0] : "#000000", emissiveIntensity: GLOWS[k] ? GLOWS[k][1] : 0 }));
      m.envMapIntensity = 0.15;   // the reflections are the living room's (its LEDs tinted the kitchen's white walls pink)
      // N697: the ceilings' stipple finer (it was coarse close up)
      const NS = { paint: 0.3, ceiling: 0.22, artex: 0.22, brick: 0.7, party: 0.7, soldier: 0.7 }[k];   // the client: "walls ... have a rugged non flat effect ... should be smooth or have less of that look": the relief turned down
      if (m.normalMap && NS) m.normalScale.set(NS, NS);
      if (m.normalMap && T && T.normal && HTEX_AS[k] === "joinery") m.normalScale.set(0.45, 0.45);   // N588: painted smooth, its grain a hint
      if ((k === "bpanel" || k === "curtain") && m.normalMap) m.normalScale.set(0.15, 0.15);   // N696: a smooth panel, a fine cloth
      if ((k === "gloss" || k === "kunit") && m.normalMap) m.normalScale.set(0.3, 0.3);   // N961: a lacquered door or a fridge's front smooth (its brush strokes drew as brushed steel's lines)
      if (/^book\d$/.test(k) && m.normalMap) m.normalScale.set(0.5, 0.5);   // N963: book cloth, fine
      if (/^(cloth\d|rug|sisal|bathmat)$/.test(k) && m.normalMap) m.normalScale.set(1.8, 1.8);   // N585: a weave you can see from the bed
      if (!LOWD) { m.userData.hk = k; m.envMap = houseEnv(); m.envMapIntensity = finishEnv(m); }   // one neutral room, made once (the iPhones too)
      if ((!m.map || T.tint) && !gl3 && !BLACK_KEEP.has(k)) liftBlack(m.color);   // N96: a black piece shows its shape (it drew as a hole)
      if ((!m.map || T.tint) && !WHITE_KEEP.has(k)) capWhite(m.color);   // N184: a white under the clip, the palette's too (finPatch); the bedding as N113 left it
      if (k === "mirror") { m.color.set("#ffffff"); m.map = MIRROR_SHEEN; mirrorFirst(m); }   // the hall's and the bathroom's mirrors as the living room's (grey before; as metal, black)
      if (gl3) glassTod(m);
      const rk = (H3.depth_rank || {})[k] ?? 3;   // U6: where faces lie in one plane the higher rank is drawn (house/model.py depth_rank); constant, so nothing shows through at a slant
      if (rk) { m.polygonOffset = true; m.polygonOffsetFactor = 0; m.polygonOffsetUnits = -2 * rk; }
      houseClip(m, [], false); m.userData.hk = k; return k === "concrete" ? garageFloor(m) : k === "mirror" ? mirGlass(m) : k === "glass" ? clearGlass(m) : finPatch(m, k); })());   // 6 planes from the start (09_house_views)
    if (S.fin === undefined && R.HOUSE3.client_finishes && Object.keys(R.HOUSE3.client_finishes).length) finRestore(R.HOUSE3.client_finishes);
    { const P = R.HOUSE3.plan_finishes || {}; if (P.rooms && S.planFin !== P.v) { const c = finClean(P.rooms); delete c[LIVR]; S.fin = S.fin || {};   // N199: the plan's scheme under each room's own choices (once a version)
      for (const [r, sl] of Object.entries(c)) { const was = (P.old || {})[r] || {}, mine = Object.entries(S.fin[r] || {}).filter(([k, v]) => was[k] !== v);   // still the old plan's: the new
        S.fin[r] = Object.assign({}, sl, Object.fromEntries(mine)); } S.planFin = P.v; store.set(KEY, S); } }   // the scheme kept in the repo, until this device picks its own
    HMATS = m3; FIN.mat3 = mat3; blindsApply(); hceilApply(); finApplyAll();
    if (window.__finPending) { const p = window.__finPending; window.__finPending = null; finImport(p); }   // from a Send link opened before the 3D was ready   // (mat3 for a floor laid by the tray)   // the colours kept for the house's rooms
    /* N16: each piece's room, the one that holds it whole (shared pieces: none, always drawn); a floor's mesh keeps each room's
       pieces together, its span noted (userData.rooms: [room, first, count]), so the rest can be left out (roomCull) */
    const RVOL = Object.entries(H3.rooms || {}).map(([id, r], i) => [id, r[0] - 1, r[1] + 1, r[4] - 2, r[4] + (r[4] >= 260 ? 420 : (H3.ceil || 235) + 2), r[2] - 1, r[3] + 1, i + 1]);
    const FLIGHT = ((H3.wells || {}).flight || []).map(f => Object.assign([...f], { V: RVOL.find(V => V[0] === "lower_stairs") })).filter(f => f.V);
    const roomOf = q => { if (!q.boundingBox) q.computeBoundingBox(); const b = q.boundingBox, x0 = -b.max.x / M, x1 = -b.min.x / M, y0 = b.min.y / M, y1 = b.max.y / M, z0 = b.min.z / M, z1 = b.max.z / M;
      for (const F of FLIGHT) if (x0 >= F[0] - 1 && x1 <= F[1] + 1 && z0 >= F[2] - 1 && z1 <= F[3] + 1 && y0 >= F[4] - 2 && y0 < F[4] + 260 && y1 <= F[4] + 360) return F.V;   // the lower flight's treads and rail are the lower stairs' (inside the store's outline, they went with it)
      let hit = null; for (const V of RVOL) if (x0 >= V[1] && x1 <= V[2] && y0 >= V[3] && y1 <= V[4] && z0 >= V[5] && z1 <= V[6]) { if (hit) return null; hit = V; } return hit; };
    /* N611: the stair wall's paint stands 0.3 proud of the living room's wall in the same colour; its rim, lit from the side, drew a
       dark hairline where the two meet. Its rim isn't drawn: it runs 4 past the room's wall's ends (model.stair_wall), so no gap shows */
    const thinEdges = q => { q.computeBoundingBox(); const b = q.boundingBox, N = q.attributes.normal; if (!N || b.max.x - b.min.x > 0.005) return;
      const n = q.index ? q.index.count : N.count, at = i => q.index ? q.index.getX(i) : i, keep = [];
      for (let i = 0; i < n; i += 3) if (Math.abs(N.getX(at(i))) > 0.5) keep.push(at(i), at(i + 1), at(i + 2));
      q.setIndex(keep); };
    const put = (g, geos, m, part) => { if (!geos.length) return;
      if (m.userData.hk === "stairpaint") geos.forEach(thinEdges);
      if (GRAIN_ALONG.has(m.userData.hk)) geos.forEach(q => { q.computeBoundingBox(); const b = q.boundingBox, z = [b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z];
        q.setAttribute("grain", new THREE.Float32BufferAttribute(new Float32Array(q.attributes.position.count * 3).map((_, i) => z[i % 3]), 3)); });   // N236, N652: each part's size, for worldUV
      if (geos.some(q => q.index) && geos.some(q => !q.index)) geos = geos.map(q => { if (!q.index) return q; const u = q.toNonIndexed(); q.dispose(); return u; });   // N37: boxes with profiles or turned shapes in one draw
      let rooms = null;
      if (!part && RVOL.length) { const V = geos.map(roomOf), ord = geos.map((q, i) => i).sort((a, b) => ((V[a] || [])[7] || 0) - ((V[b] || [])[7] || 0) || a - b);
        rooms = []; let at = 0;
        for (const i of ord) { const q = geos[i], n = q.index ? q.index.count : q.attributes.position.count, id = V[i] ? V[i][0] : "", L = rooms[rooms.length - 1];
          if (L && L[0] === id) L[2] += n; else rooms.push([id, at, n]); at += n; }
        geos = ord.map(i => geos[i]); if (rooms.length === 1 && !rooms[0][0]) rooms = null; }
      const mg = mergeGeometries(geos), me = new THREE.Mesh(worldUV(mg, m.userData.hk, m.userData.hk === "tile_w" ? gridFrom(mg) : null), m); me.receiveShadow = true;   // the stair wall takes shadows as the living room's stair wall below it does (without them: two shades along the flight)
      if (rooms) me.userData.rooms = rooms;
      me.castShadow = !m.transparent; g.add(me); geos.forEach(q => q.dispose()); return me; };   // the house's walls and pieces cast the sun's shadow (as the living room's)
    const mx = new THREE.Matrix4();
    /* B4: rounded edges by material (whites and woods a little, the suite and cushions a lot); walls, floors and frames sharp */
    const ROUND = { pine: 0.8, pine_dark: 0.3, knob: 1.4, handle_black: 0.7, khandle: 0.7, kunit: 0.8, bfit: 0.7, newel: 1.2, rail_white: 1.8, monitor_back: 1.5, mouse: 1.5, key_dark: 0.25, key_pink: 0.25, book0: 0.3, book1: 0.3, book2: 0.3, book3: 0.3, book4: 0.3, book5: 0.3, birch: 0.6, oak: 0.6, wardrobe: 0.5, gloss: 0.8, door_white: 0.4, door_leaf: 0.4, door_wood: 0.4, fitting: 6, porcelain: 1, sanitary: 1,
      primrose: 4, duvet: 3, pot: 4, lycksele: 5, storebox: 1.5, leather: 2, check: 1, curtain: 1, mattress: 4, pillow: 6,
      /* every piece's edges catch the light (a bevel to its size); the worktop a little */
      black: 0.6, black_app: 1.2, worktop: 0.4, steel: 0.5, steel_dark: 0.5, sink: 0.5, sink_bowl: 0.5, sink_floor: 0.5, chrome: 0.4, screen: 0.4, glass_dark: 0.3, pc_white: 0.8, panel: 0.5,
      rug: 0.8, bathmat: 0.8, stair_dn: 1.2, recycle: 1, bin: 1, bin_white: 1, tapestry: 0.6, chalk: 0.3, mirror: 0.3, blind_cloth: 0.1 };
    const SOFT = { pillow: 4, mattress: 3, duvet: 3 };
    const CLOTH = { lycksele: 1, leather: 1, pillow: 1, mattress: 1, duvet: 1, cloth0: 1, cloth1: 1, cloth2: 1, cloth3: 1, cloth4: 1, cloth5: 1, cloth6: 1 };   // drawn as cloth (clothBox)   // the soft things' edges round in steps (one step read as a chamfer: slabs)
    /* a face exactly meeting a neighbour's showed edge-on as a bright hairline; the faces two square pieces share, from opposite sides: */
    const fkey = (ax, p, a0, a1, b0, b1) => ax + "|" + p + "|" + a0 + "|" + a1 + "|" + b0 + "|" + b1;
    const sharedFaces = F => { const lo = new Set(), hi = new Set();
      for (const [mk, list] of Object.entries(F.boxes)) { if ((!(SMALL && !GOOD_PHONE) && (ROUND[mk] ?? (mk.startsWith("cloth") ? 1.5 : 0))) || mk === "glass" || mk === "contact") continue;
        for (const [x0, y0, z0, x1, y1, z1] of list) {
          lo.add(fkey("x", x0, y0, y1, z0, z1)); hi.add(fkey("x", x1, y0, y1, z0, z1)); lo.add(fkey("y", y0, x0, x1, z0, z1)); hi.add(fkey("y", y1, x0, x1, z0, z1));
          lo.add(fkey("z", z0, x0, x1, y0, y1)); hi.add(fkey("z", z1, x0, x1, y0, y1)); } }
      return new Set([...lo].filter(k => hi.has(k))); };
    let SHARED = new Set();
    /* N692: two pieces of one wall that meet left a pale dashed line. One piece's lit end touches the seam and shows through it by a
       hair, so an end that lies against its neighbour (one material, no piece of furniture: wall on wall, ceiling on ceiling) is cut
       away there; and an edge takes in every corner that lies on it, so both sides are drawn through the same points.
       seamsOf(floor): the corners by the line they're on (L), the faces by their plane (C); splitBox: a box drawn so */
    let SEAMS = null;
    const lineKey = (ax, p, q) => ax + Math.round(p * 1000) + "|" + Math.round(q * 1000), planeKey = (mk, a, p, up) => mk + a + up + "|" + Math.round(p * 1000);
    const seamsOf = F => { const L = new Map(), C = new Map(), at = (k, v) => { (L.get(k) || L.set(k, new Set()).get(k)).add(v); };
      for (const [mk, list] of Object.entries(F.boxes)) { if (ROUND[mk] || mk.startsWith("cloth") || mk === "glass" || mk === "contact") continue; const bt = (F.bt || {})[mk] || [];
        list.forEach((q, i) => { if (Math.max(q[3] - q[0], q[4] - q[1], q[5] - q[2]) < 10) return;
          for (const x of [q[0], q[3]]) for (const y of [q[1], q[4]]) for (const z of [q[2], q[5]]) { at(lineKey("x", y, z), x); at(lineKey("y", x, z), y); at(lineKey("z", x, y), z); }
          if (!(bt[i] >= 0)) for (const a of [0, 1, 2]) for (const up of [0, 1]) { const [m, n] = [0, 1, 2].filter(k => k !== a), k = planeKey(mk, a, q[a + 3 * up], up);
            (C.get(k) || C.set(k, []).get(k)).push([q[m], q[n], q[m + 3], q[n + 3]]); } }); }
      return { L, C }; };
    const lessRect = (R, c) => {   // what's left of the rectangles R once c is cut out
      const out = []; for (const [a, b, d, e] of R) { const x0 = Math.max(a, c[0]), y0 = Math.max(b, c[1]), x1 = Math.min(d, c[2]), y1 = Math.min(e, c[3]);
        if (x1 - x0 < 0.02 || y1 - y0 < 0.02) { out.push([a, b, d, e]); continue; }
        for (const r of [[a, b, x0, e], [x1, b, d, e], [x0, b, x1, y0], [x0, y1, x1, e]]) if (r[2] - r[0] > 0.02 && r[3] - r[1] > 0.02) out.push(r); }
      return out; };
    const splitBox = (b, mk, lo, hi, plain) => { const I = b.index.array, P = b.attributes.position, N = b.attributes.normal, U = b.attributes.uv, AX = "xyz";
      const pos = [], nor = [], uv = [], idx = []; let any = false;
      const c3 = i => [0, 1, 2].map(a => { const v = a ? P.array[i * 3 + a] : -P.array[i * 3]; return Math.abs(v - lo[a] * M) < Math.abs(v - hi[a] * M) ? lo[a] : hi[a]; });
      for (let t = 0; t < I.length; t += 6) { const q = [I[t], I[t + 1], I[t + 4], I[t + 5]], K = q.map(c3);   // BoxGeometry's face: a, b, d · b, c, d
        const f = [0, 1, 2].find(k => K.every(p => p[k] === K[0][k])), [m, n] = [0, 1, 2].filter(k => k !== f), up = K[0][f] === hi[f] ? 1 : 0;
        let R = [[lo[m], lo[n], hi[m], hi[n]]];
        if (plain) for (const c of SEAMS.C.get(planeKey(mk, f, K[0][f], 1 - up)) || []) R = lessRect(R, c);
        if (R.length !== 1 || R[0].join() !== [lo[m], lo[n], hi[m], hi[n]].join()) any = true;
        const uvAt = (p, S) => { const i = 0, d = [1, 3].map(j => { const a = K[j][m] !== K[i][m] ? m : n; return (p[a] - K[i][a]) / (K[j][a] - K[i][a]); });
          return S(q[0]) + (S(q[1]) - S(q[0])) * d[0] + (S(q[3]) - S(q[0])) * d[1]; };
        for (const r of R) { const o = pos.length / 3, ring = [], cor = K.map(p => { const c = p.slice(); c[m] = p[m] === lo[m] ? r[0] : r[2]; c[n] = p[n] === lo[n] ? r[1] : r[3]; return c; });
          const put1 = p => { pos.push(-p[0] * M, p[1] * M, p[2] * M); nor.push(N.getX(q[0]), N.getY(q[0]), N.getZ(q[0])); uv.push(uvAt(p, i => U.getX(i)), uvAt(p, i => U.getY(i))); };
          for (let e = 0; e < 4; e++) { const p = cor[e], w = cor[(e + 1) % 4], a = p[m] !== w[m] ? m : n, [g, h] = [0, 1, 2].filter(k => k !== a); ring.push(p);
            const on = [...(SEAMS.L.get(lineKey(AX[a], p[g], p[h])) || [])].filter(v => v > Math.min(p[a], w[a]) + 0.01 && v < Math.max(p[a], w[a]) - 0.01);
            if (on.length) any = true;
            for (const v of on.sort((x, y) => (w[a] - p[a]) * (x - y))) { const c = p.slice(); c[a] = v; ring.push(c); } }
          ring.forEach(put1);
          if (ring.length === 4) { idx.push(o, o + 1, o + 3, o + 1, o + 2, o + 3); continue; }
          put1(cor[0].map((v, k) => (v + cor[2][k]) / 2));   // more points along its edges: a fan from its middle
          for (let e = 0; e < ring.length; e++) idx.push(o + ring.length, o + e, o + (e + 1) % ring.length); } }
      if (!any) return b;
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3));
      g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); b.dispose(); return g; };
    const houseBox = (mk, x0, y0, z0, x1, y1, z1, plain) => {
      const w = x1 - x0, h = y1 - y0, d = z1 - z0, r = SMALL && !GOOD_PHONE ? 0 : ROUND[mk] ?? (mk.startsWith("cloth") ? 1.5 : 0), c = v3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
      if (!r) {   // from its exact corners, so two pieces that meet share their edge to the bit (a centre ± half missed by a hair: hairline cracks on the walls)
        const b = new THREE.BoxGeometry(1, 1, 1), P = b.attributes.position;
        for (let i = 0; i < P.count; i++) P.setXYZ(i, -(P.getX(i) > 0 ? x0 : x1) * M, (P.getY(i) > 0 ? y1 : y0) * M, (P.getZ(i) > 0 ? z1 : z0) * M);
        if (SHARED.size && mk !== "glass" && mk !== "contact") {   // BoxGeometry's faces in order: +x (here x0: v3 flips x), -x (x1), +y, -y, +z, -z
          const keys = [fkey("x", x0, y0, y1, z0, z1), fkey("x", x1, y0, y1, z0, z1), fkey("y", y1, x0, x1, z0, z1), fkey("y", y0, x0, x1, z0, z1),
                        fkey("z", z1, x0, x1, y0, y1), fkey("z", z0, x0, x1, y0, y1)];
          if (keys.some(k => SHARED.has(k))) { const I = b.index.array, keep = [];
            b.groups.forEach((gp, f) => { if (!SHARED.has(keys[f])) for (let j = gp.start; j < gp.start + gp.count; j++) keep.push(I[j]); });
            b.setIndex(keep); b.clearGroups(); } }
        return SEAMS && mk !== "glass" && mk !== "contact" && Math.max(w, h, d) > 10 && Math.min(w, h, d) > 0 ? splitBox(b, mk, [x0, y0, z0], [x1, y1, z1], plain) : b; }
      if (CLOTH[mk] && !LOWD) return clothBox(mk, x0, y0, z0, x1, y1, z1, r);
      /* N27: the rounding as fine as it shows: under 0.8 cm one bevel an edge (bevelBox, 44 triangles), under 2 cm two steps (108);
         the big curves as they were */
      const re = Math.max(0.0005, Math.min(r, Math.min(w, h, d) / 2 - 0.05));
      if (!SOFT[mk] && re < 0.8) {
        const { pos, nrm, face } = bevelBox([w * M / 2, h * M / 2, d * M / 2], re * M), AX = [[2, 1], [2, 1], [0, 2], [0, 2], [0, 1], [0, 1]], H = [w, h, d], uv = [];
        for (let i = 0; i < face.length; i++) { const [ua, va] = AX[face[i]]; uv.push(pos[3 * i + ua] / (H[ua] * M) + 0.5, pos[3 * i + va] / (H[va] * M) + 0.5); }
        const b = new THREE.BufferGeometry(); b.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); b.setAttribute("normal", new THREE.Float32BufferAttribute(nrm, 3));
        b.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); b.translate(c.x, c.y, c.z); return b; }
      const b = new RoundedBoxGeometry(w * M, h * M, d * M, SOFT[mk] || (re >= 2 ? 2 : 1), re * M);
      b.translate(c.x, c.y, c.z); return b; };
    /* R4: the soft things as cloth: a finely divided rounded box, shaped: a pillow plumped, a duvet in soft folds (two crossing waves),
       a mattress crowned, a hanging garment narrowing to its shoulders */
    /* one point of a cloth box, from the box's centre (x, y, z) to where it's drawn (and its outward normal) */
    const clothPt = (mk, a, bb, cc, rr, cx, cz, w, h, d, x, y, z) => {
        const sx = x / a, sy = y / bb, sz = z / cc;
        const hang = mk.startsWith("cloth") && h > 40 && Math.min(w, d) < 12;   // a garment on its hanger (seen edge on), not a folded pile
        if (hang) { const top = Math.max(0, sy - 0.62) / 0.38, dd = d > w;   // the shoulders slope in to the hanger's hook, the hem falls in folds
          if (dd) z *= 1 - 0.55 * top * top; else x *= 1 - 0.55 * top * top;
          const f = Math.sin((dd ? z : x) * 0.9 + y * 0.05) * 0.5 * (1 - top); if (dd) x += f * Math.sign(x || 1) * 0.4; else z += f * Math.sign(z || 1) * 0.4; }
        const ix = Math.max(-(a - rr), Math.min(a - rr, x)), iy = Math.max(-(bb - rr), Math.min(bb - rr, y)), iz = Math.max(-(cc - rr), Math.min(cc - rr, z));
        let nx = x - ix, ny = y - iy, nz = z - iz; const ln = Math.hypot(nx, ny, nz);
        if (ln > 1e-6) { nx /= ln; ny /= ln; nz /= ln; x = ix + nx * rr; y = iy + ny * rr; z = iz + nz * rr; } else { nx = 0; ny = 1; nz = 0; }
        if (mk === "pillow") { y *= 1 - 0.5 * (Math.pow(Math.abs(sx), 2.5) + Math.pow(Math.abs(sz), 2.5)) * 0.5 - 0.2 * Math.abs(sx * sz);   // N36: plumper, its corners pinched
          y += 0.35 * Math.sin(x * 0.5 + z * 0.3) * (1 - sx * sx) * (1 - sz * sz); }
        else if (mk === "mattress") { if (ny > 0.5) y += 0.9 * (1 - sx * sx) * (1 - sz * sz); }
        else if (mk === "lycksele" || mk === "leather") { const pf = (1 - sx * sx) * (1 - sy * sy) * (1 - sz * sz);   // upholstered: each face puffed in its middle
          x += nx * 1.8 * pf; y += ny * 2.6 * pf; z += nz * 1.8 * pf; }
        else if (mk === "duvet") { const wx = cx + x, wz = cz + z;
          const f = 1.25 * Math.sin(wx * 0.15 + Math.sin(wz * 0.045) * 1.9) * Math.sin(wz * 0.11 + 0.6) + 0.45 * Math.sin(wx * 0.41 - wz * 0.27) + 0.2 * Math.sin(wz * 0.9 + wx * 0.2);
          const loft = Math.min(4, 0.04 * Math.min(w, d)) * (1 - Math.pow(Math.abs(sx), 4)) * (1 - Math.pow(Math.abs(sz), 4)),   // lofty in the middle, rolled at its edges
            g = 1.1 * Math.sin(wx * 0.09 + Math.sin(wz * 0.04) * 1.6) * Math.sin(wz * 0.07 + 0.6);   // long, slow folds on the top
          x += nx * f * (ny > 0.5 ? 0.6 : 1); y += ny > 0.3 ? ny * (0.5 * f + g + loft) : ny * f; z += nz * f * (ny > 0.5 ? 0.6 : 1); }
        return [x, y, z, nx, ny, nz]; };
    /* N580: a bed's covers as one cloth. The model draws a duvet as boxes (its top, the turn-down, its sides and foot) and a throw as
       three; here each is one surface over the bed: up from the hem, round the edge and across, so nothing shows between its pieces.
       The throw lies on the same surface a little proud, so it follows every fold. bedCovers(boxes) gives { skip: the boxes it stands
       for, geos: [material, geometry] } */
    const smooth = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
    const bedCovers = boxes => {
      const skip = new Set(), geos = [], all = boxes.duvet || [], R0 = 7, step = LOWD ? 7 : 3.2;
      for (const T of all) { if (T[4] - T[1] > 15 || Math.min(T[3] - T[0], T[5] - T[2]) < 70) continue;   // a duvet's top
        const near = q => q !== T && q[0] < T[3] + 2 && q[3] > T[0] - 4 && q[2] < T[5] + 2 && q[5] > T[2] - 4 && q[1] < T[4] && q[4] > T[1];
        const own = all.filter(near), turn = own.find(q => Math.min(q[3] - q[0], q[5] - q[2]) > 10 && q[4] > T[4]);
        const hang = own.filter(q => q[4] - q[1] > 3 * Math.min(q[3] - q[0], q[5] - q[2]));
        if (!turn || hang.length < 3) continue;
        const X = turn[3] - turn[0] < turn[5] - turn[2], A = X ? 0 : 2, C = 2 - A, dir = turn[A] + turn[A + 3] < T[A] + T[A + 3] ? 1 : -1;   // the bed's length and which end its head is
        const head = dir > 0 ? turn[A] : turn[A + 3], foot = dir > 0 ? T[A + 3] : T[A], L = Math.abs(foot - head), W = T[C + 3] - T[C], mid = (T[C] + T[C + 3]) / 2;
        const top = T[4], hem = Math.min(...hang.map(q => q[1])), fold = Math.abs((dir > 0 ? turn[A + 3] : turn[A]) - head);
        /* the cloth at a point (s along from the head, t across, y up) of the box round the bed, `out` proud of it */
        const at = (s, t, y, out) => {
          const is = Math.max(R0, Math.min(L - R0, s)), it = Math.max(R0 - W / 2, Math.min(W / 2 - R0, t)), iy = Math.min(top - R0, y);
          let ns = s - is, nt = t - it, ny = y - iy; const ln = Math.hypot(ns, nt, ny) || 1; ns /= ln; nt /= ln; ny /= ln;
          const up = smooth(0.15, 0.85, ny), dn = Math.max(0, (top - y) / (top - hem));
          const lie = (1 - Math.pow(Math.abs(2 * t / W), 4))
            * smooth(0, 30, L - s) * smooth(0, 14, s);
          const u = Math.abs(nt) >= Math.abs(ns) ? (t < 0 ? s : 2 * L + W - s) : L + t + W / 2;   // along the hem, down one side, across the foot, up the other
          const flat = 2.4 * lie + 1.0 * Math.sin(s * 0.08 + Math.sin(t * 0.045) * 1.7) * Math.sin(t * 0.06 + 0.5)
            + 0.45 * Math.sin(s * 0.21 - t * 0.13 + Math.sin(t * 0.07)) + 0.16 * Math.sin(t * 0.52 + s * 0.17);
          const folds = dn * (1.8 + 1.2 * Math.sin(u * 0.12 + Math.sin(u * 0.043) * 2) + 0.45 * Math.sin(u * 0.29 + 1.1) * dn) + 0.25 * Math.sin(y * 0.3 + u * 0.07);
          const e = out + up * flat + (1 - up) * folds + 3.2 * (1 - smooth(fold - 1.6, fold, s)) * (1 - 0.45 * dn);   // the last: turned down at the pillows, double there
          const a = is + ns * (R0 + e), b = it + nt * (R0 + e), h = iy + ny * (R0 + e) + (1 - up) * dn * 0.3 * Math.sin(u * 0.05 + 0.7);
          return X ? [head + dir * a, h, mid + b] : [mid + b, h, head + dir * a]; };
        const line = (a, b, ends) => { const v = new Set([a, b]);   // close together where the cloth turns over an edge
          for (const [e, w] of ends) for (const k of LOWD ? [0.5, 1] : [0.15, 0.35, 0.55, 0.75, 1]) v.add(e + w * k);
          const lo = ends.filter(q => q[1] > 0).map(q => q[0] + q[1])[0] ?? a, hi = ends.filter(q => q[1] < 0).map(q => q[0] + q[1])[0] ?? b;
          const n = Math.max(1, Math.round((hi - lo) / step)); for (let i = 1; i < n; i++) v.add(lo + (hi - lo) * i / n);
          return [...v].filter(q => q >= a - 1e-6 && q <= b + 1e-6).sort((p, q) => p - q); };
        const sheet = (mk, S, Y, out, ends) => {   // over the top and down the sides (and the head's and foot's faces for the duvet), its edges turned under
          const Q = line(-W / 2, W / 2, [[-W / 2, R0], [W / 2, -R0]]), pos = [], idx = [], ids = new Map(), [c, v0, v1, v2] = [0, 1, 2, 3].map(() => new THREE.Vector3());
          const pt = (s, t, y, o) => { const k = [s, t, y, o].map(q => Math.round(q * 100)).join(); let i = ids.get(k);
            if (i === undefined) { const p = at(s, t, y, o); ids.set(k, i = pos.length / 3); pos.push(-p[0] * M, p[1] * M, p[2] * M); } return i; };
          const face = (U, V, f, n) => { const nw = X ? [-dir * n[0], n[1], n[2]] : [-n[2], n[1], dir * n[0]];
            for (let i = 0; i + 1 < U.length; i++) for (let j = 0; j + 1 < V.length; j++) {
              const q = [f(U[i], V[j]), f(U[i + 1], V[j]), f(U[i + 1], V[j + 1]), f(U[i], V[j + 1])];
              v0.fromArray(pos, q[0] * 3); v1.fromArray(pos, q[1] * 3).sub(v0); v2.fromArray(pos, q[2] * 3).sub(v0);
              if (c.crossVectors(v1, v2).dot(v0.fromArray(nw)) > 0) idx.push(q[0], q[1], q[2], q[0], q[2], q[3]); else idx.push(q[0], q[2], q[1], q[0], q[3], q[2]); } };
          const O = [-0.4, out], s0 = S[0], s1 = S[S.length - 1];
          face(S, Q, (s, t) => pt(s, t, top, out), [0, 1, 0]);
          for (const e of [-1, 1]) { face(S, Y, (s, y) => pt(s, e * W / 2, y, out), [0, 0, e]); if (!ends) face(S, O, (s, o) => pt(s, e * W / 2, Y[0], o), [0, -1, 0]); }
          for (const [s, e] of [[s0, -1], [s1, 1]]) if (ends) face(Q, Y, (t, y) => pt(s, t, y, out), [e, 0, 0]);
            else { face(Q, O, (t, o) => pt(s, t, top, o), [e, 0, 0]); for (const z of [-1, 1]) face(Y, O, (y, o) => pt(s, z * W / 2, y, o), [e, 0, 0]); }
          const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
          g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); geos.push([mk, g]); };
        const S = [...new Set([...line(0, L, [[0, R0], [L, -R0]]), fold - 1.6, fold - 0.8, fold])].sort((a, b) => a - b);
        sheet("duvet", S, line(hem, top, [[top, -R0]]), 0, true); [T, ...own].forEach(q => skip.add(q));
        for (const [mk, list] of Object.entries(boxes)) { if (!mk.startsWith("cloth")) continue;   // a throw across it
          const over = list.find(q => q[4] - q[1] < 4 && Math.abs(q[1] - top) < 1.5
            && q[C] <= T[C] + 1 && q[C + 3] >= T[C + 3] - 1 && q[A] < T[A + 3] && q[A + 3] > T[A]); if (!over) continue;
          const side = list.filter(q => q[A] === over[A] && q[A + 3] === over[A + 3] && q !== over && Math.abs(q[4] - over[1]) < 1.5);
          const e = [over[A], over[A + 3]].map(q => Math.abs(q - head)).sort((a, b) => a - b);
          const sb = Math.min(e[1], L - R0 - 1), low = side.length ? Math.min(...side.map(q => q[1])) : top - R0;
          sheet(mk, line(e[0], sb, []), line(low, top, [[top, -R0]]), 0.9, false); [over, ...side].forEach(q => skip.add(q)); } }
      return { skip, geos }; };
    /* R4: the soft things as cloth: a finely divided rounded box, shaped by clothPt */
    const clothBox = (mk, x0, y0, z0, x1, y1, z1, r) => {
      const w = x1 - x0, h = y1 - y0, d = z1 - z0, a = w / 2, bb = h / 2, cc = d / 2, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, cz = (z0 + z1) / 2;
      const seg = v => Math.min(40, Math.max(3, Math.round(v / 3))), B = new THREE.BoxGeometry(w, h, d, seg(w), seg(h), seg(d));
      const rr = Math.max(0.05, Math.min(r, a - 0.05, bb - 0.05, cc - 0.05)), P0 = B.attributes.position, I0 = B.index.array, map = new Map(), pos = [], idx = [];
      const remap = new Int32Array(P0.count);
      for (let i = 0; i < P0.count; i++) { const k = Math.round(P0.getX(i) * 100) + "," + Math.round(P0.getY(i) * 100) + "," + Math.round(P0.getZ(i) * 100);
        let j = map.get(k); if (j === undefined) { j = pos.length / 3; map.set(k, j); pos.push(P0.getX(i), P0.getY(i), P0.getZ(i)); } remap[i] = j; }
      for (let i = 0; i < I0.length; i++) idx.push(remap[I0[i]]);
      B.dispose();
      for (let i = 0; i < pos.length; i += 3) {
        const [x, y, z] = clothPt(mk, a, bb, cc, rr, cx, cz, w, h, d, pos[i], pos[i + 1], pos[i + 2]);
        pos[i] = -(cx + x) * M; pos[i + 1] = (cy + y) * M; pos[i + 2] = (cz + z) * M;
      }
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
      g.setIndex(idx.map((v, i) => idx[i - (i % 3) + [0, 2, 1][i % 3]]));   // x is mirrored into the world, so each face is wound back
      g.computeVertexNormals(); g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); return g; };
    /* V1: a floor built again with the client's edits (editedFloor); it keeps its group, so what's shown stays as it was */
    HBUILD = (fk, F) => {
      joinDrop(); cur = HFLOOR[fk];
      if (cur) { for (const c of [...cur.children]) { if (c.userData.hlabel) continue; cur.remove(c); c.traverse(o => o.geometry && o.geometry.dispose()); } }
      else { cur = HFLOOR[fk] = new THREE.Group(); houseG.add(cur); }
      const fresh = !cur.userData.built; cur.userData.built = true;
      SHARED = sharedFaces(F); SEAMS = seamsOf(F); const covers = bedCovers(F.boxes);
      /* V2.15 (FINISHES F5): each room's ceiling light (its item "light.<room>") its own group, so a fitting chosen in the tray can stand in for it */
      const tg = F.tags || [], lid = t => (t != null && t >= 0 && typeof tg[t] === "string" && tg[t].startsWith("light.")) ? tg[t].slice(6) : null, LG = {};
      const lgOf = r => LG[r] || (LG[r] = (() => { const g = new THREE.Group(); g.userData.finLight = r; cur.add(g); FIN_PEND[r] = g; return g; })());
      /* N37: one draw a material for each group: a floor's boxes, profiles and turned shapes of one material were two or three */
      const acc = new Map(), add = (g, mk, q) => { let o = acc.get(g); if (!o) acc.set(g, o = {}); (o[mk] = o[mk] || []).push(q); };
      for (const [mk, list] of Object.entries(F.boxes)) { const bt = (F.bt || {})[mk] || [];
        list.forEach((q, i) => { if (covers.skip.has(q)) return;
          const [x0, y0, z0, x1, y1, z1] = q, r = lid(bt[i]); add(r ? lgOf(r) : cur, mk, houseBox(mk, x0, y0, z0, x1, y1, z1, !(bt[i] >= 0))); }); }
      for (const [mk, q] of covers.geos) add(cur, mk, q);
      SHARED = new Set(); SEAMS = null;
      const PSOFT = { lycksele: 2.2, pillow: 3, cloth: 0.7, chair_cloth: 0.7 }, SMOOTH = { tapestry: 1 };
      // N6: the cloth profiles (the chair-bed, the garments) with soft edges, kept to their outline
      const prismGeo = P => {                         // a profile extruded: along x the profile is (z, y), along z it is (x, y)
        const r = SMALL && !GOOD_PHONE ? 0 : Math.min(PSOFT[P.m] ?? (P.m.startsWith("cloth") ? PSOFT.cloth : 0), (P.b - P.a) / 2 - 0.1);
        const g = new THREE.ExtrudeGeometry(new THREE.Shape(P.pts.map(([u, w]) => new THREE.Vector2(u * M, w * M))), r > 0
          ? { depth: (P.b - P.a - 2 * r) * M, bevelEnabled: true, bevelThickness: r * M, bevelSize: r * M, bevelOffset: -r * M, bevelSegments: r < 0.8 ? 1 : 2 }   // N27: the garments' 0.7 cm, one step (as houseBox)
          : { depth: (P.b - P.a) * M, bevelEnabled: false });
        if (r > 0) g.translate(0, 0, r * M);
        if (P.axis === "x") mx.set(0, 0, -1, -P.a * M, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1);
        else if (P.axis === "y") mx.set(-1, 0, 0, 0, 0, 0, 1, P.a * M, 0, 1, 0, 0, 0, 0, 0, 1);   // a plan shape (x, z) raised from a to b (a chair's star base)
        else mx.set(-1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, P.a * M, 0, 0, 0, 1);
        g.applyMatrix4(mx);
        if (P.axis === "z") { const A = Object.values(g.attributes);   // U6: mirrored (x flipped), so its faces turned inside out: wound back
          for (let i = 0; i + 2 < g.attributes.position.count; i += 3) for (const a of A) for (let c = 0; c < a.itemSize; c++) { const t = a.array[(i + 1) * a.itemSize + c]; a.array[(i + 1) * a.itemSize + c] = a.array[(i + 2) * a.itemSize + c]; a.array[(i + 2) * a.itemSize + c] = t; } }
        if (SMOOTH[P.m] || P.sm) {   // N348: a cloth's folds shade smooth (worldUV maps it after); N378: round tubes and rounded bars too
          g.deleteAttribute("normal"); g.deleteAttribute("uv"); const s = mergeVertices(g, 0.001); g.dispose(); s.computeVertexNormals();
          if (P.sm) s.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(s.attributes.position.count * 2), 2));   // merged with the material's boxes
          return s; }
        return g; };
      for (const P of F.prisms) { const r = lid(P.t); add(r ? lgOf(r) : cur, P.m, prismGeo(P)); }   // N349: a light's profiles in its group too (the Annuschka's bar hid with it)
      /* N694: a moulded shape (model.py `loft`): its rings skinned one to the next, smooth; q: quarter turns since it was moved in Measure */
      const loftGeo = L => { const n = L.g[0].length / 3, q = L.q || 0, w = [0, 1].map(k => Math.max(...L.g.flatMap(r => r.filter((_, i) => i % 3 === k * 2).map(Math.abs)))), pos = [], idx = [];
        const [w0, w1] = q % 2 ? [w[1], w[0]] : w, skip = LOWD && n > 60 ? 2 : 1;
        for (const r of L.g) for (let i = 0; i < n; i += skip) { let x = r[i * 3], z = r[i * 3 + 2]; for (let k = 0; k < q; k++) [x, z] = [-z, x];
          pos.push(-x / w0 * L.s[0] * M, r[i * 3 + 1] * M, z / w1 * L.s[1] * M); }
        const N = Math.ceil(n / skip); for (let j = 0; j + 1 < L.g.length; j++) for (let i = 0; i < N; i++) { const a = j * N + i, b = j * N + (i + 1) % N; idx.push(a, b, a + N, b, b + N, a + N); }
        for (const [j, up] of [[0, 0], [L.g.length - 1, 1]]) { const o = pos.length / 3, c = [0, 0, 0];   // its two ends closed flat
          for (let i = 0; i < N; i++) for (let k = 0; k < 3; k++) { const v = pos[(j * N + i) * 3 + k]; c[k] += v / N; pos.push(v); }
          pos.push(...c); for (let i = 0; i < N; i++) { const p = o + i, q2 = o + (i + 1) % N; idx.push(...(up ? [p, q2, o + N] : [q2, p, o + N])); } }
        const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
        g.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); return g; };
      for (const L of F.lathes || []) { if (L.g) { const g = loftGeo(L), c = v3(L.c[0], L.c[1], L.c[2]); g.translate(c.x, c.y, c.z); add(cur, L.m, g); continue; }
        const g = new THREE.LatheGeometry(L.p.map(([r, h]) => new THREE.Vector2(r * M, h * M)), LOWD ? 12 : 28);   // the suite's turned shapes (pans, seats, bowls); a room's light's in its group
        g.scale(L.s[0], 1, L.s[1]); const c = v3(L.c[0], L.c[1], L.c[2]); g.translate(c.x, c.y, c.z); const r = lid(L.t); add(r ? lgOf(r) : cur, L.m, g); }
      for (const [g, o] of acc) for (const [mk, geos] of Object.entries(o)) { const me = put(g, geos, mat3(mk)); if (me && g === cur) me.userData.fm = fk; }
      { const ps = pieceShade(F, m3.shade_piece || (m3.shade_piece = pieceShadeMat())); if (ps) { ps.userData.fm = fk; cur.add(ps); } }   // R2
      { const es = edgeShade(F, m3.shade_edge || (m3.shade_edge = edgeShadeMat())); if (es) cur.add(es); }   // N112
      if (fresh) for (const L of F.labels || []) { label([L.name, [L.use, `about ${L.w.toFixed(1)} × ${L.d.toFixed(1)} m`].filter(Boolean).join(" · ")], L.x, L.y, L.z);
        cur.children[cur.children.length - 1].userData.area = L.w * L.d; }   // the bigger room's name wins where two overlap
      const partG = (P, into, at) => {                 // a part's group on its pivot, its own parts inside it (a bifold's second panel)
        const pv = v3(...P.pivot), g = new THREE.Group(); g.position.copy(pv).sub(at); into.add(g);
        const pm = {}, bb = new THREE.Box3(), ad = (mk, q) => { if (into === cur) { q.computeBoundingBox(); bb.union(q.boundingBox); } (pm[mk] = pm[mk] || []).push(q.translate(-pv.x, -pv.y, -pv.z)); };   // N37: a material one draw (boxes and profiles)
        const covers = bedCovers(P.boxes); for (const [mk, q] of covers.geos) ad(mk, q);
        for (const [mk, list] of Object.entries(P.boxes)) for (const q of list) if (!covers.skip.has(q)) ad(mk, houseBox(mk, ...q));
        for (const Q of P.prisms || []) ad(Q.m, prismGeo(Q));
        for (const L of P.lathes || []) if (L.g) {   // a moulded cloth on a part (the shower curtain)
          const g = loftGeo(L), c = v3(L.c[0], L.c[1], L.c[2]); g.translate(c.x, c.y, c.z); ad(L.m, g); }
        for (const [mk, geos] of Object.entries(pm)) put(g, geos, mat3(mk), true);
        if (into === cur && !bb.isEmpty()) { const V = roomOf({ boundingBox: bb }); if (V) g.userData.room = V[0]; }   // the room that holds it whole (09 roomCull)
        const kids = Object.values(P.parts || {}).map(Q => Object.assign(partG(Q, g, pv), { angle: Q.angle, axis: Q.axis }));
        return { g, kids };
      };
      for (const [pk, P] of Object.entries(F.parts || {})) {   // a piece that moves, its boxes round its hinge (the doors too)
        const { g, kids } = partG(P, cur, new THREE.Vector3());
        const was = HPARTS[pk], kept = shutDoor(pk) ? null : (S.doors || {})[pk];   // a door stays as you left it (this device; not the bin cupboards')
        HPARTS[pk] = { g, kids, angle: P.angle, axis: P.axis, label: P.label, floor: fk, t: was ? was.t : kept != null ? kept : (P.t0 || 0) };
        partPose(HPARTS[pk]);
      }
      pickable(fk, F);   // each piece's boxes, for a tap (the app's bridge too)
      hsolidSet(fk, F); if (HSOLID[fk]) HSOLID[fk].g = cur;   // solid to the eye (shown with its floor)
      if (!fresh) afterFloor(fk);   // N255: built again (a swap, an edit, an Ideas set-up): what's laid on it, then its bake
    };
    for (const [fk, F] of Object.entries(H3.floors)) HBUILD(fk, editedFloor(fk, F));
    houseShade(H3, m3); blindsApply();   // the blinds' cloth exists now
  }
  for (const F of H3 ? [] : HS) {
    cur = HFLOOR[F.id] = new THREE.Group(); houseG.add(cur);
    for (const r of F.rooms) {
      box(r.x0, r.x1, F.y - 6, F.y, r.z0, r.z1, FLOOR[r.id] || (F.id === "first" ? "#d9cbb3" : "#ddd3c2"));
      for (const [xa, xb, za, zb] of [[r.x0, r.x1, r.z0, r.z0 + 6], [r.x0, r.x1, r.z1 - 6, r.z1], [r.x0, r.x0 + 6, r.z0, r.z1], [r.x1 - 6, r.x1, r.z0, r.z1]]) box(xa, xb, F.y, F.y + WH, za, zb, WALL);
      if (r.name) label([r.name, [r.use, `${r.w.toFixed(1)} × ${r.d.toFixed(1)} m`].filter(Boolean).join(" · ")], (r.x0 + r.x1) / 2, F.y + WH + 40, (r.z0 + r.z1) / 2);
    }
    for (const s of F.solids) box(s.x0, s.x1, F.y, F.y + WH + 20, s.z0, s.z1, "#4a463f");
    for (const f of F.fixtures || []) box(f.x0 + 2, f.x1 - 2, F.y, F.y + f.h, f.z0 + 2, f.z1 - 2, "#f4f3ef");   // the fittings the client marked
    for (const s of F.slopes || []) {                                // client: the roof comes into the room (rooms in the roof): low at the east wall
      const b = box(s.x0, s.x1, F.y, F.y + WH + 20, s.z0, s.z1, "#cfc6b6"), pa = b.geometry.attributes.position, h = (WH + 20) * M;
      for (let i = 0; i < pa.count; i++) if (pa.getY(i) > 0 && pa.getX(i) > 0) pa.setY(i, -h / 2 + 40 * M);   // three's +x is the east (x flipped)
      pa.needsUpdate = true; b.geometry.computeVertexNormals();
      if (s.name) label([s.name, s.use], (s.x0 + s.x1) / 2, F.y + WH + 40, (s.z0 + s.z1) / 2);
    }
    for (const w of F.windows) box(w.x0, w.x1, F.y + 70, F.y + WH + 8, w.side === "n" ? F.zn - 4 : F.zs - 6, w.side === "n" ? F.zn + 6 : F.zs + 4, "#9ccbe6");
    for (const d of F.doors) box(d.x0, d.x1, F.y, F.y + 4, d.side === "n" ? F.zn - 8 : F.zs - 4, d.side === "n" ? F.zn + 4 : F.zs + 8, "#8a6a4a");
    const xs = F.rooms.map(r => [r.x0, r.x1]).flat();
    label([F.title.split(" · ")[0], F.title.split(" · ")[1] || ""], (Math.min(...xs) + Math.max(...xs)) / 2, F.y + WH + 160, F.zn - 120);
  }
  /* N181: the gardens round the house and next door's things are built the first time they show (outNeed in 09), not with the house */
  HFLOOR.out = new THREE.Group(); houseG.add(HFLOOR.out); HFLOOR.nextThings = new THREE.Group(); houseG.add(HFLOOR.nextThings);
  OUTLAZY.nextThings = () => buildThings(HFLOOR.nextThings, "next");   // next door's, with Next door
  OUTLAZY.out = () => { const was = cur; cur = HFLOOR.out;
  buildPlants(cur);                                                               // the cordyline in the back garden (with Gardens)
  buildBeyond(cur, null);                                                          // the low building past the far fence
  buildThings(cur, "ours");                                                        // the table and chairs
  // the front: the drive, the small lawn left of it with its low brick wall, a lawn strip by the neighbour's fence with a young tree, the
  // pavement and the close (house/HOUSE.md)
  const G0 = HS.find(F => F.id === "ground"), zf = H3 ? H3.front : G0 ? G0.zs + 20 : 530, gar = G0 && G0.rooms.find(r => r.id === "garage"), hall = G0 && G0.rooms.find(r => r.id === "hall");
  const gx0 = H3 ? H3.garage[0] : gar ? gar.x0 : 0, gx1 = H3 ? H3.garage[1] : gar ? gar.x1 : 290, hx1 = H3 ? H3.hall[1] : hall ? hall.x1 : 495;
  // every layer from next door's base (15 under the floor, survey_data.LEVELS), side by side
  const dr = H3 ? (H3.drive ?? -15) : 0, B0 = H3 ? dr - 6 : -4, gw = H3 ? hx1 - 12 : hx1;
  box(gx0, gx1, B0, dr, zf, zf + 550, "#b4afa5");                    // the drive
  box(gx1, gw, B0, dr - 1, zf, zf + 550, "#5d6a44");                 // the front lawn
  box(gw, gw + 12, dr - 1, dr + 40, zf, zf + 550, "#9a5a43");        // its low brick wall (on our side of the line)
  const ge = H3 ? -125 : gx0 - 160, ge1 = H3 ? hx1 : hx1 + 12;       // from next door's end wall past the alley to the party line
  box(ge, gx0, B0, dr - 1, zf, zf + 550, "#5d6a44");                 // the strip by the alley
  box(ge, ge1, B0, dr + 1, zf + 550, zf + 750, "#5b5b5e");           // N730: the pavement dark grey tarmac, as her picture (it was the pale slabs)
  box(ge, ge1, B0, dr - 2, zf + 750, zf + 1250, "#5b5b5e");          // the road
  if (H3) { box(ge, ge1, -275, B0, zf, zf + 1250, "#6e5b45"); box(-120, -28, -275, B0, 100, zf, "#6e5b45"); }   // the ground the street stands on
  label(["The front garden", "the drive, the lawn · sizes to come"], (gx0 + hx1) / 2, 120, zf + 280);
  label(["The back garden", `about ${Math.round(((R.GARDEN && R.GARDEN.length) || 2500) / 10) / 10} m`], 240, -260 + 160, -309 - 900);
  /* the alley down the east side between the two end walls (ours at -28, next door's at -125): level from the street, then
     stairs down to the garden's level, the gate at the bottom. Rough until measured */
  const ax0 = H3 ? -120 : -115, ax1 = H3 ? -28 : -15, zb = R.WINDOW_Z - 30, zTop = 100, zBot = -180, N = 13, yTop = dr;
  box(ax0, ax1, B0, yTop, zTop, H3 ? zf : zf + 40, "#a7a299");                    // level along the front
  for (let i = 0; i < N; i++) { const za = zTop - (zTop - zBot) * i / N, zz = zTop - (zTop - zBot) * (i + 1) / N, y = yTop - (yTop + 260) * (i + 1) / N;
    box(ax0, ax1, -262, y, zz, za, "#a7a299"); }                                   // the stairs down
  box(ax0, ax1, -264, -260, zb, zBot, "#a7a299");                                  // the foot, by the back of the house
  if (!H3) box(ax0 - 6, ax0, -260, 180, zb, zf + 40, "#8a7f72");                    // the boundary on its far side
  else {                                                                            // a close-board fence, 180 over the alley as it steps down
    box(ax0 - 5, ax0, yTop, yTop + 180, zTop, zf - 12, "#6b5644");
    for (let i = 0; i < N; i++) { const za = zTop - (zTop - zBot) * i / N, zz = zTop - (zTop - zBot) * (i + 1) / N, y = yTop - (yTop + 260) * (i + 1) / N; box(ax0 - 5, ax0, y, y + 180, zz, za, "#6b5644"); }
    box(ax0 - 5, ax0, -260, -80, zb, zBot, "#6b5644");
    // the alley's close-board gate in line with the fronts, 180 high, on two posts
    const zg = zf - 6;
    box(ax0 - 5, ax0 + 5, yTop, yTop + 188, zg - 6, zg + 4, "#5a4636"); box(ax1 - 10, ax1, yTop, yTop + 188, zg - 6, zg + 4, "#5a4636");   // the posts
    box(ax0 + 6, ax1 - 11, yTop + 4, yTop + 182, zg, zg + 2.5, "#6b5644");                                           // the boards
    for (let x = ax0 + 15; x < ax1 - 12; x += 10) box(x, x + 0.6, yTop + 4, yTop + 182, zg + 2.5, zg + 2.9, "#4e3c2e");   // their joints
    for (const yy of [yTop + 25, yTop + 155]) box(ax0 + 8, ax1 - 13, yy, yy + 10, zg - 2.5, zg, "#6b5644");           // ledges inside
    box(ax1 - 22, ax1 - 16, yTop + 100, yTop + 112, zg + 2.9, zg + 4.5, "#26282a");                                 // the latch
  }
  label(["The alley", "stairs down to the garden"], (ax0 + ax1) / 2, 120, -40);
  joinStill(HFLOOR.out);   // N310: Gardens on by default drew ~90 pieces apart: the plain ones one draw a material
  cur = was; };
  finFloorApply();   // the floors chosen in the tray, on their rooms
  bakeApply();
}
/* N255: what's laid on a floor once it's built again (her mirror, her floors and curtains, her doors), each by its name, set once (22_bath,
   23_finish): after a batch of rebuilds each runs once, in the order set, then N268's bake goes back on the floors rebuilt */
const AFTER_FLOOR = new Map(); let AFTER_PEND = null;
function afterFloor(fk) {
  if (!AFTER_PEND) { AFTER_PEND = new Set(); Promise.resolve().then(() => { const fs = AFTER_PEND; AFTER_PEND = null;
    for (const f of [...AFTER_FLOOR.values()]) f(fs); bakeFloors(fs); dirty(); }); }
  AFTER_PEND.add(fk);
}
/* N195: the baked light (house/bake.py, data/bake.json): each shell (walls, floors, ceilings) gets its second UVs and the day's or the
   evening's map, its live direct light kept (the map holds what bounces round the room: colour bleed, soft corners, the shade under each piece).
   A mesh of a baked material the bake didn't see points at the atlas' corner texel, the house's mean light */
/* N310 (Emma, 27 Nov: Gardens on by default): the gardens' plain pieces (boxes, trunks, slabs, cones) joined one mesh a material and
   shadow setting, in the group's own frame; a piece with its own data, children, a hook, see-through or a list of materials stays as it is */
function joinStill(root) {
  if (!root) return; root.updateMatrixWorld(true); const inv = root.matrixWorld.clone().invert(), B = new Map(), hook = THREE.Object3D.prototype.onBeforeRender;
  root.traverse(m => { if (!m.isMesh || m.isInstancedMesh || m.isSkinnedMesh || !m.visible || m.children.length || Array.isArray(m.material) || m.material.transparent
      || Object.keys(m.userData).length || m.onBeforeRender !== hook || Object.keys(m.geometry.morphAttributes).length || m.parent.visible === false) return;
    const g = m.geometry, k = [m.material.uuid, m.castShadow, m.receiveShadow, m.raycast === THREE.Mesh.prototype.raycast, !!g.index, Object.keys(g.attributes).sort().join()].join("|");
    (B.get(k) || B.set(k, []).get(k)).push(m); });
  for (const L of B.values()) { if (L.length < 2) continue;
    const gs = L.map(m => m.geometry.clone().applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld))), geo = mergeGeometries(gs); gs.forEach(g => g.dispose()); if (!geo) continue;
    const j = new THREE.Mesh(geo, L[0].material); j.castShadow = L[0].castShadow; j.receiveShadow = L[0].receiveShadow; j.raycast = L[0].raycast; j.name = "outJoin";
    L.forEach(m => { m.parent.remove(m); m.geometry.dispose(); }); root.add(j); }
}
function bakeApply() {
  if (!BAKE.use || BAKE.done) return;   // in hand before the house is built (start), never applied after
  BAKE.done = true; const j = BAKE.use;
  BAKE.day = bakeTex(j.day); BAKE.eve = bakeTex(j.eve); BAKE.mats = new Set(); BAKE.fg = new Map();
  let off = 0; BAKE.at = {}; BAKE.pre = new Set(); for (const [k, n] of j.meshes) { BAKE.at[k] = [off, n]; off += n * 2; BAKE.pre.add(k.slice(0, k.lastIndexOf(":"))); }
  houseG.updateMatrixWorld(true); bakeUV(houseG);
  BAKE.gain = Math.PI * j.scale * (j.gain || 1) * (+(location.search.match(/[?&]bake=([\d.]+)/) || [])[1] || 1);   // ?bake=N to try a level
  for (const mt of BAKE.mats) bakeMat(mt);
}
function bakeUV(root) {   // each shell under root found by its material, its corners and where they are (bake.py's key), not by order
  const j = BAKE.use, v = new THREE.Vector3();
  root.traverse(m => { if (!m.isMesh || m.isInstancedMesh || Array.isArray(m.material) || !m.material.userData) return;
    if (m.material.userData.hk === "stairpaint") return;   // the stair wall lit as the living room's own walls (unbaked), one colour up the stairs
    const g = m.geometry, P = g.attributes.position, I = g.index, n = I ? I.count : P.count, k0 = (m.material.userData.hk || "") + ":" + n; if (!BAKE.pre.has(k0)) return;
    let sx = 0; for (let c = 0; c < n; c++) { v.fromBufferAttribute(P, I ? I.getX(c) : c).applyMatrix4(m.matrixWorld); sx += v.x + 2 * v.y + 3 * v.z; }
    const e = BAKE.at[k0 + ":" + Math.round(sx)]; if (!e) return;
    const src = j.buf.subarray(e[0], e[0] + e[1] * 2), uv = new Uint16Array(P.count * 2);   // each corner's UVs onto its vertex (the mesh keeps its index)
    for (let c = 0; c < n; c++) { const vi = I ? I.getX(c) : c; uv[vi * 2] = src[c * 2]; uv[vi * 2 + 1] = src[c * 2 + 1]; }
    const flat = BK_FLAT.has(m.material.userData.hk) ? bakeFlat(g, uv, m.material.userData.hk === "stone") : null;   // the walls and ceilings: one light a surface
    for (let i = 1; i < uv.length; i += 2) if (!flat || !flat[i >> 1]) uv[i] = Math.round(uv[i] * BK_F);   // the atlas' rows above the strip
    g.setAttribute("uv1", new THREE.BufferAttribute(uv, 2, true)); BAKE.mats.add(m.material); });
  // the rest of a baked material's meshes (a part the bake didn't see) at the atlas' (0,0), the mean bounce; a piece laid later reads it too
  root.traverse(m => { if (m.isMesh && BAKE.mats.has(m.material) && !m.geometry.attributes.uv1) m.geometry.setAttribute("uv1", new THREE.BufferAttribute(new Uint16Array(m.geometry.attributes.position.count * 2), 2, true)); });
}
/* Emma (17 Dec): "walls occasionally showing straight lines in the middle of a wall and colours changing slightly when they are the same
   wall": the bake lights each piece of a wall as its own island (its own grain, blurred only inside it), so two pieces of one wall met
   at a line in two shades. Each wall (its room, side and line) and each ceiling (its room and height) now takes one light: the mean of
   its pieces' baked light, kept in a strip under the atlas (BK_F of the height the atlas', 256 × 16 blocks); the floors keep theirs */
/* N695 (Emma, 28 Dec: "downward stairwell to the kitchen still has some shade differences on the paint where they should appear as one wall
   and one colour"): the well's side walls run from the kitchen's floor up past the hall's (no room there: they kept the bake's own light)
   and over three rooms' plans; up the well they are the well's, and its rooms' walls on one line take one light */
const BK_WELL = new Set(["lower_stairs", "lower_store", "lower_landing"]);
const BK_F = 16 / 17, BK_FLAT = new Set(["paint", "ceiling", "artex", "stone"]);
function bakeTex(u) {   // the atlas as a canvas with the strip under it, its texels untouched (no colour conversion)
  const t = new THREE.Texture(); t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.channel = 1;
  fetch("tex/" + u).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: "none", premultiplyAlpha: "none" })).then(im => {
    const c = document.createElement("canvas"), H = im.height; c.width = im.width; c.height = Math.round(H / BK_F);
    const g = c.getContext("2d", { willReadFrequently: true }); g.drawImage(im, 0, 0); im.close();
    t.userData = { g, W: c.width, H, done: new Set() }; t.image = c; bakePaint(t); GS.need = true; }).catch(e => caught(e, "bakeTex"));
  return t;
}
function bakeFlat(g, uv, tile) {   // each wall's and ceiling's triangles to its surface's block; their baked light kept to average (bakePaint)
  const P = g.attributes.position, N = g.attributes.normal, I = g.index, n = I ? I.count : P.count, d = FIN.map && FIN.map.image.data; if (!d) return null;
  const at = (x, z, fl) => d[(Math.min(FIN.H - 1, Math.max(0, Math.floor((z + 309) / 2))) + fl * FIN.H) * FIN.W + Math.min(FIN.W - 1, Math.max(0, Math.floor(x / 2)))];
  const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), fn = new THREE.Vector3(), on = new Uint8Array(P.count), U = 1 / 65535, tri = [];
  for (let t = 0; t + 2 < n; t += 3) {
    const vi = [0, 1, 2].map(q => I ? I.getX(t + q) : t + q); A.fromBufferAttribute(P, vi[0]); B.fromBufferAttribute(P, vi[1]); C.fromBufferAttribute(P, vi[2]);
    B.sub(A); C.sub(A); fn.crossVectors(B, C); const area = fn.length() / 2; if (area < 1e-9) continue;
    if (N) fn.fromBufferAttribute(N, vi[0]).normalize(); else fn.normalize();
    B.add(A); C.add(A); const xc = -(A.x + B.x + C.x) / 3 * 100, yc = (A.y + B.y + C.y) / 3 * 100, zc = (A.z + B.z + C.z) / 3 * 100, fl = yc < 0 ? 0 : yc < 260 ? 1 : 2;
    let k = null;
    if (Math.abs(fn.y) < 0.2) { let rm = at(xc - fn.x * 3, zc + fn.z * 3, fl); const nx = -fn.x, nz = fn.z, sl = Math.abs(nx) > Math.abs(nz) ? (nx > 0 ? 2 : 3) : (nz > 0 ? 0 : 1);
      if (!rm && fl) { const r0 = at(xc - fn.x * 3, zc + fn.z * 3, fl - 1); if (BK_WELL.has(FIN.rooms[r0 - 1])) rm = r0; }   // N695: up the stairwell, the well's
      if (rm) k = `${tile ? "t" : "w"}${rm}:${sl}:${Math.round((sl < 2 ? zc : xc) / 4)}`; }
    else if (fn.y < -0.95) { const rm = at(xc, zc, fl); if (rm) k = `c${rm}:${Math.round(yc / 4)}`; }
    else if (fn.y < 0.95) { const rm = at(xc, zc, fl); if (rm) k = `s${rm}:${[fn.x, fn.y, fn.z].map(q => Math.round(q * 10))}:${Math.round((-xc * fn.x + yc * fn.y + zc * fn.z) / 4)}`; }   // a slope
    /* N653 (Emma, 28 Dec: "bedroom 1 paint right below window is different to the wall, triangle near floor"): a wall piece that runs past a
       partition has its triangles' middles in two rooms (or one inside the partition): two lights, met at a diagonal (flatPieces) */
    tri.push({ k, vi, area, p: [A.clone(), B.clone(), C.clone()] });
  }
  flatPieces(tri, tile);
  if (!tile) for (const { k } of tri) if (k && k[0] === "w" && BK_WELL.has(FIN.rooms[parseInt(k.slice(1)) - 1])) {   // the well's walls, one light a side top to bottom
    const W = BAKE.well = BAKE.well || new Map(), sx = k.slice(k.indexOf(":")); if (!W.has(sx)) W.set(sx, k); else bakeJoin(W.get(sx), k); }
  for (const { k, vi, area } of tri) {
    if (!k) continue;
    let G = BAKE.fg.get(k); if (!G) { if (BAKE.fg.size >= 4096) continue; G = { k, i: BAKE.fg.size, s: [], p: 0 }; BAKE.fg.set(k, G); }
    const su = vi.map(v => uv[v * 2] * U), sv = vi.map(v => uv[v * 2 + 1] * U), mu = (su[0] + su[1] + su[2]) / 3, mv = (sv[0] + sv[1] + sv[2]) / 3;
    if (!G.done && !(mu > 0.99 && mv < 0.01) && Math.max(...su, ...sv) > 0) for (let q = -1; q < 3; q++) G.s.push(q < 0 ? mu : (su[q] + mu) / 2, q < 0 ? mv : (sv[q] + mv) / 2, area / 4);   // a face the bake saw
    const bu = Math.round((G.i % 256 + 0.5) / 256 * 65535), bv = Math.round((BK_F + (Math.floor(G.i / 256) + 0.5) / 16 * (1 - BK_F)) * 65535);
    for (const v of vi) { uv[v * 2] = bu; uv[v * 2 + 1] = bv; on[v] = 1; }
  }
  bakePaint(BAKE.day); bakePaint(BAKE.eve); return on;
}
/* one piece's triangles meet at slanted edges (its own cuts; two pieces meet along a wall's upright or level lines), so the ones that share
   such an edge are one piece: those with no room take its surface, and its rooms' surfaces share one light (bakePaint). N695: the
   walls down to the kitchen are one tall profile of many triangles, past three rooms: they showed as slanted patches */
function flatPieces(tri, tile) {
  const at = new Map(), up = tri.map((_, i) => i), root = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, id = p => [p.x, p.y, p.z].map(v => Math.round(v * 2000)).join();
  tri.forEach((t, i) => { for (let e = 0; e < 3; e++) { const a = t.p[e], b = t.p[(e + 1) % 3];
    if ((Math.abs(a.x - b.x) > 1e-3) + (Math.abs(a.y - b.y) > 1e-3) + (Math.abs(a.z - b.z) > 1e-3) < 2) continue;   // upright or level
    const k = [id(a), id(b)].sort().join("/"), o = at.get(k); if (o === undefined) at.set(k, i); else if (sameFace(tri[o], t)) up[root(i)] = root(o); } });
  const P = new Map(); tri.forEach((t, i) => { const r = root(i); (P.get(r) || P.set(r, []).get(r)).push(t); });
  for (const L of P.values()) { const S = new Map(); for (const t of L) if (t.k) S.set(t.k, (S.get(t.k) || 0) + t.area); if (!S.size) continue;
    const [k0] = [...S].sort((a, b) => b[1] - a[1])[0]; for (const t of L) if (!t.k) t.k = k0;
    if (!tile) for (const k of S.keys()) if (k !== k0 && k.slice(k.indexOf(":")) === k0.slice(k0.indexOf(":"))) bakeJoin(k0, k); }
}
function sameFace(s, t) {   // two triangles in one plane, facing one way
  const n = q => q.p[1].clone().sub(q.p[0]).cross(q.p[2].clone().sub(q.p[0])).normalize(); return n(s).dot(n(t)) > 0.999; }
const bakeRoot = k => { while (BAKE.join && BAKE.join.has(k)) k = BAKE.join.get(k); return k; };
function bakeJoin(a, b) { BAKE.join = BAKE.join || new Map(); a = bakeRoot(a); b = bakeRoot(b); if (a !== b) BAKE.join.set(b, a); }
/* each new surface's block: the mean of its light (the atlas holds its fourth root). N598: a room's tiles (the bathroom's) take most
   of all its tiled faces' light, where it is more than their own, so a box end in shade reads as the same tile */
const BK_TILE = 0.7;
function bakePaint(t) {
  const D = t && t.userData; if (!D || !D.g || !BAKE.fg) return; let px = null, any = false; const fresh = [], R = D.R = D.R || {}, J = D.J = D.J || {};
  for (const G of BAKE.fg.values()) { if (D.done.has(G.i)) continue; D.done.add(G.i); any = true; if (++G.p > 1) G.done = true;   // both maps painted: no more samples kept
    px = px || D.g.getImageData(0, 0, D.W, D.H).data; const m = [0, 0, 0]; let w = 0;
    for (let q = 0; q < G.s.length; q += 3) { const o = (Math.min(D.H - 1, Math.floor(G.s[q + 1] * D.H)) * D.W + Math.min(D.W - 1, Math.floor(G.s[q] * D.W))) * 4;
      for (let c = 0; c < 3; c++) m[c] += Math.pow(px[o + c] / 255, 4) * G.s[q + 2]; w += G.s[q + 2]; }
    if (w > 0 && G.k[0] === "t") { const q = R[parseInt(G.k.slice(1))] ||= [0, 0, 0, 0]; m.forEach((v, c) => { q[c] += v; }); q[3] += w; }
    const jk = bakeRoot(G.k); if (jk !== G.k || BAKE.join && [...BAKE.join.values()].includes(jk)) { const q = J[jk] ||= [0, 0, 0, 0]; m.forEach((v, c) => { q[c] += v; }); q[3] += w; }
    fresh.push([G, w > 0 ? m.map(v => v / w) : [0, 1, 2].map(c => Math.pow(px[(D.W + 1) * 4 + c] / 255, 4))]); if (G.done) G.s = []; }   // none seen: the mean bounce (the atlas' corner)
  for (const [G, m0] of fresh) { const q = G.k[0] === "t" && R[parseInt(G.k.slice(1))], jn = J[bakeRoot(G.k)], m = jn && jn[3] > 0 ? jn.slice(0, 3).map(v => v / jn[3]) : m0;
    /* N697: tiles take most of the light's brightness, little of its tint (the bathroom's tiled box read pale pink) */
    let lt = m.map((v, c) => q ? Math.max(v, v + (q[c] / q[3] - v) * BK_TILE) : v);
    if (G.k[0] === "t") { const y = 0.2126 * lt[0] + 0.7152 * lt[1] + 0.0722 * lt[2]; lt = lt.map(v => v + (y - v) * 0.65); }
    const col = lt.map(v => Math.round(Math.pow(v, 0.25) * 255));
    const bw = D.W / 256, bh = (D.g.canvas.height - D.H) / 16;
    D.g.fillStyle = `rgb(${col})`; D.g.fillRect(Math.floor(G.i % 256 * bw), D.H + Math.floor(Math.floor(G.i / 256) * bh), Math.ceil(bw), Math.ceil(bh)); }
  if (any) { t.needsUpdate = true; GS.need = true; }
}
function bakeMat(mt) {   // a baked material's map and its shader's fourth power, once
  if (mt.userData.baked) return; mt.userData.baked = true; const pre = mt.onBeforeCompile, key = mt.customProgramCacheKey;
  mt.lightMap = S.tod === "evening" ? BAKE.eve : BAKE.day; mt.lightMapIntensity = BAKE.gain;
  mt.onBeforeCompile = (sh, r) => { pre.call(mt, sh, r); sh.fragmentShader = sh.fragmentShader.replace("#include <lights_fragment_maps>", THREE.ShaderChunk.lights_fragment_maps.replace("lightMapTexel.rgb", "pow( lightMapTexel.rgb, vec3( 4.0 ) )")); };
  mt.customProgramCacheKey = () => key.call(mt) + "baked"; mt.needsUpdate = true;
}
/* N268: a floor built again (its shells new meshes) gets its bake back: matched as at the start, a new baked material set up once */
function bakeFloors(fs) {
  if (!BAKE.done || !BAKE.mats) return; houseG.updateMatrixWorld(true);
  for (const fk of fs) if (HFLOOR[fk]) bakeUV(HFLOOR[fk]);
  for (const mt of BAKE.mats) bakeMat(mt);
}
function bakeTod() { if (BAKE.mats) for (const mt of BAKE.mats) mt.lightMap = S.tod === "evening" ? BAKE.eve : BAKE.day; }
