/* ---------------------------------------------------------------- go: built the first time the room is on screen (v14.1) */
/* v48 §6, the sun through the window casts the frame, bars and sill plants onto the sill, sofa and floor; its direction geometry.SUN
   (7 am in June, low from the right: the back faces 14° east of north). Always in the scene (no shader rebuilds), dark by night and in Fast */
const SUNCFG = { lux: 80, out: 0.5 };   // tuned on stills: the bars' shadows read on the sofa, the ottoman and the rug, the floor not washed out; outside, higher in the sky, half
/* each floor laid out from house/house.py round the real living room, the lower ground floor to the east and the first floor to the
   west at their own levels, the front drive and lawn */
/* real surfaces drawn in the page, sized to the world (a brick a brick on every wall): brick, roof tiles, the dormer's hung tiles,
   lawn, concrete, paving, road, carpet, tiles, boards. Each: the canvas and the metres it covers */
const HTEX = {}, HI_T = new Set(["tile_w", "tile_f", "door_wood", "chalk"]);
/* R3: finishes without a photo take one of ours (build_textures.finishes), their own colour over a white detail map (TINT) */
const HTEX_AS = { kunit: "gloss", bpanel: "gloss", artisan: "oak", frame_out: "upvc", door_out: "joinery", bin_door: "oak", gutter: "upvc", sill_board: "upvc", skirting: "gloss", door_white: "joinery", door_leaf: "joinery", door_cream: "joinery", door_wood: "joinery", woodwork: "upvc", newel: "joinery", rail_white: "gloss", steel: "brushed", steel_dark: "brushed", sink: "brushed", sink_bowl: "brushed", sink_floor: "brushed", wardrobe: "melamine",
  rattan: "lr_hessian", pnt_green: "joinery", pnt_beige: "joinery", pnt_grey: "joinery", pnt_red: "joinery", pnt_navy: "joinery", pnt_tan: "joinery",
  /* N392: the last flat or drawn surfaces get a made texture (build_textures.textiles): the rugs' wool, sisal's jute, the fabric boxes',
     canvases' and tapestry's weave, painted doors' timber, the eaves' and wardrobe backs' boards, the timber's grain */
  rug: "wool", sisal: "jute", storebox: "canvas", canvas: "canvas", tapestry: "canvas", door_navy: "joinery", door_red: "joinery", door_sage: "joinery",
  eaves: "upvc", wardrobe_back: "melamine", timber: "pine_dark", pegboard: "melamine",
  /* N962: the plain plastics and powder-coated metal (chairs, screens' backs, frames, legs, the white appliances' cases: 790 pieces) a
     satin's fine stipple in their own colour (they drew as flat card); N963: the books' covers a cloth's weave */
  black: "melamine", monitor_back: "melamine", pc_white: "melamine", bin_white: "melamine",
  book0: "canvas", book1: "canvas", book2: "canvas", book3: "canvas", book4: "canvas", book5: "canvas" };   // N276: the shops' cane and painted pieces   // N142: the white units' foil
// N392: the made weaves too
const HTEX_TINT = new Set(["upvc", "gloss", "brushed", "joinery", "melamine", "wool", "jute", "canvas", "felt", "composite", "matchboard"]);   // N111: the doors' painted timber, its grain up the leaf (the skirting's strokes along it, gloss)
const BED_TINT = new Set(["duvet", "pillow", "artisan"]);   // and artisan oak, a hair warmer than the oak it shares   // N113: the bedding's own colour over its cotton photo, a hair below white (it drew the photo at full white: clipped on a phone)
/* N87: the soft things in their own colours over the cotton's white, each with a relief of its kind (blinds woven, felt knitted,
   mats' pile); the rugs, fabric boxes and tapestry their made weaves (N392) */
const SOFT_REL = { blind_cloth: "lycksele", panel: "check", chair_cloth: "check" };
/* the house's ceilings white, or the colour picked in View (the living room's keeps Look's) */
function hceilApply() {
  if (!HMATS) return; const hex = /^#[0-9a-f]{6}$/i.test(S.hceil || "") ? S.hceil : null;
  for (const k of ["ceiling", "artex"]) { const m = HMATS[k]; if (!m) continue;
    if (!m.userData.c0) m.userData.c0 = m.color.clone();
    if (hex) m.color.set(hex).multiplyScalar(m.map ? 1 / 0.95 : 1); else m.color.copy(m.userData.c0); }
}
/* F2: the palette: a wall's or ceiling's colour per room and side with no new draw or shader: a plan of the rooms (2 cm a pixel, a
   band a floor) and a palette (a row a room: back, front, east, west, ceiling); the shader looks up the room 3 cm in front of a face and its
   side from its normal; an empty pixel leaves it as drawn. R3D.finish(room, "walls" | side | "ceiling", "#hex" | null) writes one.
   N214: each wall as built its own (columns 8 on, WK a side; the house file's finish_walls in a small table, finWalls: its line and
   span), the slopes theirs (column 7) */
const FIN = { W: 234, H: 404, WK: 6, cols: {}, map: null, pal: null, walls: null, rooms: [], kind: { paint: 0, ceiling: 1, artex: 1, duvet: 2, pillow: 2, skirting: 3, door_leaf: 3, woodwork: 3, rail_white: 3.5, newel: 3.5, kunit: 3.5, gloss: 3.5, gap: 3.5 }, inv: new THREE.Matrix4() };   // N5d: the bedding (palette slot 5; its room from where it is in the house, as a bed's lid moves)   // not the stair wall: it's the living room's (Look)
function finSetup() {
  if (FIN.map || !R.HOUSE3 || !R.HOUSE3.finish_pieces) return FIN.map;
  FIN.rooms = R.HOUSE3.finish_rooms;
  const W = FIN.W, H = FIN.H, d = new Uint8Array(W * H * 3);
  ["lower", "ground", "first"].forEach((f, fi) => { for (const [ri, x0, x1, z0, z1] of R.HOUSE3.finish_pieces[f] || []) {
    for (let j = Math.max(0, Math.floor((z0 + 309) / 2)); j < Math.min(H, Math.ceil((z1 + 309) / 2)); j++)
      for (let i = Math.max(0, Math.floor(x0 / 2)); i < Math.min(W, Math.ceil(x1 / 2)); i++) d[(fi * H + j) * W + i] = ri + 1; } });
  FIN.map = new THREE.DataTexture(d, W, H * 3, THREE.RedFormat, THREE.UnsignedByteType);
  const PW = 8 + 4 * FIN.WK, wd = new Float32Array(4 * FIN.WK * 64 * 4).fill(1e5);   // a wall no point lies on: from 1e5 to -1e5
  for (let i = 1; i < wd.length; i += 2) wd[i] = -1e5;
  FIN.pal = new THREE.DataTexture(new Uint8Array(PW * 64 * 4), PW, 64, THREE.RGBAFormat, THREE.UnsignedByteType);
  FIN.rooms.forEach((room, ri) => { const n = [0, 0, 0, 0];
    FIN.cols[room] = ((R.HOUSE3.finish_walls || {})[room] || []).map(([s, l0, l1, a0, a1]) => { const j = n[s]++; if (j >= FIN.WK) return null;
      wd.set([l0, l1, a0, a1], ((ri + 1) * 4 * FIN.WK + s * FIN.WK + j) * 4); return 8 + s * FIN.WK + j; }); });
  FIN.walls = new THREE.DataTexture(wd, 4 * FIN.WK, 64, THREE.RGBAFormat, THREE.FloatType);
  for (const t of [FIN.map, FIN.pal, FIN.walls]) { t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; }
  return FIN.map;
}
const FIN_RW = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); FIN_RW.needsUpdate = true;
function finPatch(m, k) {   // the walls' and ceilings' materials read the palette (their program keyed apart, so nothing else changes)
  if (!(k in FIN.kind) || !finSetup()) return m;
  const room = -1, scale = m.map ? 1 / 0.95 : 1;
  if (FIN.kind[k] >= 1 && !m.roughnessMap) m.roughnessMap = FIN_RW;   // white (roughness × 1): the ceilings', the bedding's and the woodwork's maps alike, one shader (N237)
  /* the woodwork shares the bedding's program (V4.49), and N237 the ceilings' too: their kind a uniform, so one text and one shader at
     the first picture (the walls' their own: no map, the emulsion) */
  const wall = FIN.kind[k] === 0;
  m.customProgramCacheKey = () => "finish" + (wall ? 0 : 1) + (room > 0 ? "r" : "");
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { finMap: { value: FIN.map }, finPal: { value: FIN.pal }, finWalls: { value: FIN.walls }, finKind: { value: FIN.kind[k] }, finRoom: { value: room }, finScale: { value: scale }, finInv: { value: FIN.inv } , finGar: { value: garageAt() } });
    sh.vertexShader = "uniform mat4 finInv;\nuniform float finKind;\nvarying vec3 vFinP;\nvarying vec3 vFinN;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\n " + (wall ? "vFinP = transformed; vFinN = objectNormal;"
      : "if (finKind > 1.5) { vFinP = (finInv * modelMatrix * vec4(transformed, 1.0)).xyz; vFinN = (finInv * modelMatrix * vec4(objectNormal, 0.0)).xyz; } else { vFinP = transformed; vFinN = objectNormal; }"));   // N216: a door's leaf swings: its room from where it is (a ceiling's as drawn)
    sh.fragmentShader = "uniform vec2 finGar;\nuniform sampler2D finMap;\nuniform sampler2D finPal;\nuniform sampler2D finWalls;\nuniform float finKind;\nuniform float finRoom;\nuniform float finScale;\nvarying vec3 vFinP;\nvarying vec3 vFinN;\n" +
      `int finAt(vec2 c, int fl) { ivec2 t = ivec2(int(clamp(floor(c.x / 2.0), 0.0, ${FIN.W - 1}.0)), int(clamp(floor((c.y + 309.0) / 2.0), 0.0, ${FIN.H - 1}.0)) + fl * ${FIN.H}); return int(texelFetch(finMap, t, 0).r * 255.0 + 0.5); }\n` +
      sh.fragmentShader.replace("vec4 diffuseColor = vec4( diffuse, opacity );", `vec3 finD = diffuse;
  { vec3 fn = normalize(vFinN); float xc = -vFinP.x * 100.0, zc = vFinP.z * 100.0, yc = vFinP.y * 100.0;
    int fl = yc < 0.0 ? 0 : (yc < 260.0 ? 1 : 2); int rm = int(finRoom); if (finKind > 3.2) rm = 0;   // N825: 3.5, woodwork's light, its own colour
    if (rm < 0) { float o = finKind < 0.5 || finKind > 2.5 ? 3.0 : 0.0;
      ivec2 t = ivec2(int(clamp(floor((xc - fn.x * o) / 2.0), 0.0, ${FIN.W - 1}.0)), int(clamp(floor((zc + fn.z * o + 309.0) / 2.0), 0.0, ${FIN.H - 1}.0)) + fl * ${FIN.H});
      rm = int(texelFetch(finMap, t, 0).r * 255.0 + 0.5); }${!wall ? `
    if (finKind > 2.5 && finKind < 3.2) for (int d = 1; d <= 8 && rm == 0; d++) { float s = float(d) * 4.0;   // a door's lining, in the opening: the nearest room's
      rm = finAt(vec2(xc + s, zc), fl); if (rm == 0) rm = finAt(vec2(xc - s, zc), fl); if (rm == 0) rm = finAt(vec2(xc, zc + s), fl); if (rm == 0) rm = finAt(vec2(xc, zc - s), fl); }` : ""}
    if (rm > 0) { float nx = -fn.x, nz = fn.z; int sl = finKind > 2.5 ? 6 : finKind > 1.5 ? 5 : finKind > 0.5 ? 4 : (abs(nx) > abs(nz) ? (nx > 0.0 ? 2 : 3) : (nz > 0.0 ? 0 : 1));
      vec4 fc = texelFetch(finPal, ivec2(sl, rm), 0);${wall ? `
      { float ln = sl < 2 ? zc : xc, al = sl < 2 ? xc : zc;   // N214: the wall it's on (its line and span), its own colour if it has one
        for (int j = 0; j < ${FIN.WK}; j++) { vec4 w = texelFetch(finWalls, ivec2(sl * ${FIN.WK} + j, rm), 0);
          if (ln > w.x - 2.0 && ln < w.y + 2.0 && al > w.z - 2.0 && al < w.w + 2.0) { vec4 c2 = texelFetch(finPal, ivec2(8 + sl * ${FIN.WK} + j, rm), 0); if (c2.a > 0.5) fc = c2; break; } } }` : `
      if (finKind < 1.5 && abs(fn.y) > 0.2 && abs(fn.y) < 0.95) { vec4 c2 = texelFetch(finPal, ivec2(7, rm), 0); if (c2.a > 0.5) fc = c2; }   // N214: a slope's own`}
      if (fc.a > 0.5) finD = fc.rgb * finScale;
      if (finKind > 1.5) rm = 0; }   // the bedding and the woodwork (N216): their colour, no room shade
    if (rm > 0) {
      /* V2.23 (REAL_PLAN R2): the shade a real room has where its surfaces meet: a wall darker at its foot, a little at its top and into
         a corner; a ceiling a little at its edges (where the room ends in the plan the palette reads); worked out here, nothing baked */
      float hh = yc - (fl == 0 ? -260.0 : (fl == 1 ? 0.0 : 260.0)), shd = 1.0, cn = 0.0;
      vec2 c0 = vec2(xc - fn.x * (finKind < 0.5 ? 3.0 : 0.0), zc + fn.z * (finKind < 0.5 ? 3.0 : 0.0));
      if (finKind < 0.5) {
        shd -= 0.11 * exp(-max(hh, 0.0) / 14.0) + 0.07 * exp(-max(235.0 - hh, 0.0) / 16.0);
        vec2 tg = abs(fn.x) > abs(fn.z) ? vec2(0.0, 1.0) : vec2(1.0, 0.0);
        for (int d = 3; d >= 1; d--) { float dd = float(d) * 7.0; if (finAt(c0 + tg * dd, fl) != rm || finAt(c0 - tg * dd, fl) != rm) cn = 1.0 - float(d - 1) / 3.0; }
        shd -= 0.09 * cn;
      } else {
        for (int d = 3; d >= 1; d--) { float dd = float(d) * 8.0;
          if (finAt(c0 + vec2(dd, 0.0), fl) != rm || finAt(c0 - vec2(dd, 0.0), fl) != rm || finAt(c0 + vec2(0.0, dd), fl) != rm || finAt(c0 - vec2(0.0, dd), fl) != rm) cn = 1.0 - float(d - 1) / 3.0; }
        shd -= 0.08 * cn;
      }
      ${"{ float wm = max(finD.r, max(finD.g, finD.b)); if (wm > WMX) finD *= WMX / wm; }".replace(/WMX/g, Math.pow(WHITE_MAX, 2.2).toFixed(4))}
      finD *= shd;${wall ? `
      if (rm == int(finGar.x)) { float gh = yc - finGar.y, gm = pgN(vPgP * 0.8 + 11.0), gd = pgN(vec3(xc, yc * 0.3, zc) * 0.05);
        finD *= vec3(0.95, 0.95, 0.96) * (0.94 + 0.1 * gm) * (1.0 - (0.08 + 0.08 * gd) * exp(-max(gh + 15.0, 0.0) / 30.0)); }` : ""} } }
  vec4 diffuseColor = vec4( finD, opacity );`);
    /* Emma (16 Dec): "the lighting keeps making ceilings appear yellow when they shouldnt": a ceiling (and slope) takes the light's
       brightness but not its tint (warm bulbs, the floors' bounce in the bake, the hemi's brown ground), so it reads as its own
       colour, as the eye sees a white ceiling under warm bulbs (17 Dec: all of it, "like the entrance hall"); walls and floors keep the warmth. Same program.
       N597: without the bake (a laptop's own chip) a slope or a boxed-in vent facing off the window got none of its bounce and read as a
       darker paint beside the flat ceiling: a share of the room's fill stands in for it */
    if (!wall) sh.fragmentShader = sh.fragmentShader.replace("#include <opaque_fragment>", `if (finKind > 0.5 && finKind < 1.5 || finKind > 2.5) {   // N588: the white woodwork too, most of it
    vec3 lw = vec3(0.2126, 0.7152, 0.0722); float ly = dot(outgoingLight, lw), ld = max(dot(diffuseColor.rgb, lw), 1e-4);
    #if !defined( USE_LIGHTMAP ) && NUM_HEMI_LIGHTS > 0
    if (finKind < 1.5) { float up = 0.0; for (int i = 0; i < NUM_HEMI_LIGHTS; i++) up += dot(hemisphereLights[i].skyColor, lw);
      ly += ld * RECIPROCAL_PI * up * 1.6 * (1.0 - smoothstep(0.7, 1.0, abs(normalize(vFinN).y))); }
    #endif
    // N697: a white door or skirting facing into a room, where no lamp reaches, drew blue-grey: a little of its own colour back (N696's china)
    if (finKind > 2.5) ly += ld * 0.12; else ly += ld * ${CEIL_LIFT.toFixed(3)};
    outgoingLight = mix(outgoingLight, diffuseColor.rgb * (ly / ld), finKind > 2.5 ? 0.88 : 1.0); }
  #include <opaque_fragment>`);
    if (wall) paintGrain(sh);   // N172: the emulsion's tone and sheen
  };
  return m;
}
/* N172 (the garage): its room in the palette's numbering and its floor's height (the room's; its slab lies 15 lower, by the step down from the hall); its walls a cooler masonry paint, its mottle and the dust
   and scuffs at their foot (still smooth) (above), its floor's slab (garageFloor) */
function garageAt() { const r = ((R.HOUSE3 || {}).rooms || {}).garage; return new THREE.Vector2(r ? FIN.rooms.indexOf("garage") + 1 : -1, r ? r[4] : 0); }
/* the garage's slab, the concrete's own photo kept: a saw-cut joint across it towards the door (clear of the cover), the dust along the walls, the tyres' two tracks a
   shade darker and polished, an old oil mark where an engine stood, darker and glossier. Only inside the garage's outline (the drive
   shares the concrete), worked out from where the pixel is; N284: in the outside's one program (03_materials outShade, "weather"), the
   drive's tone off as before */
function garageFloor(m) {
  const r = ((R.HOUSE3 || {}).rooms || {}).garage; if (!r) return m;
  /* in the living room's own view (its 2 planes, cut where both cut) the garage is never seen: there the concrete keeps the plain program
     the house's photos share, warmed with that view (its own was built mid-walk on a PC) */
  const plain = THREE.Material.prototype.onBeforeCompile.toString();
  outShade(m, { tone: 0, dirt: 0, gR: [r[0], r[1], r[2], r[3]], gY: r[4] }); const ob = m.onBeforeCompile;
  m.customProgramCacheKey = () => m.clipIntersection ? plain : "weather"; m.userData.livPlain = true;
  m.onBeforeCompile = (sh, gl) => { if (!m.clipIntersection) ob(sh, gl); };
  return m;
}
const FIN_SLOT = { back: [0], front: [1], east: [2], west: [3], walls: [0, 1, 2, 3], ceiling: [4], bedding: [5], woodwork: [6], slopes: [7] };   // N216: skirting, doors, frames, radiators
function finish(room, surface, hex) {   // R3D.finish: a room's walls (or one side, or one wall: 30 + its number) or its ceiling to a colour; null puts it back as drawn; no room: every one
  if (!finSetup()) return false;
  const one = surface >= 30 && (FIN.cols[room] || [])[surface - 30], rows = room == null ? FIN.rooms.map((_, i) => i + 1) : [FIN.rooms.indexOf(room) + 1], slots = one ? [one] : FIN_SLOT[surface || "walls"];
  if (!slots || rows.some(r => r < 1)) return false;
  const c = hex ? new THREE.Color(hex) : null, d = FIN.pal.image.data;   // linear, as the material's own colour
  for (const r of rows) for (const s of slots) { const i = (r * FIN.pal.image.width + s) * 4;
    if (c) { d[i] = Math.round(Math.min(1, c.r) * 255); d[i + 1] = Math.round(Math.min(1, c.g) * 255); d[i + 2] = Math.round(Math.min(1, c.b) * 255); d[i + 3] = 255; } else d[i + 3] = 0; }
  FIN.pal.needsUpdate = true; dirty(); return true;
}
/* N96: a plain colour darker than #383838 is raised to it, its hue kept, so black pieces show their form; screens, glass and
   the shade stay as they are */
const BLACK_MIN = 0x38 / 255, BLACK_KEEP = new Set(["contact", "screen", "glass_dark", "pc_glow", "led", "black_app", "ring"]);   // N586: a cooker's black enamel and hotplates
function liftBlack(c) { const t = {}; c.getRGB(t, THREE.SRGBColorSpace); const mx = Math.max(t.r, t.g, t.b); if (mx >= BLACK_MIN) return c;
  if (mx < 1e-3) return c.setRGB(BLACK_MIN, BLACK_MIN, BLACK_MIN, THREE.SRGBColorSpace);
  const f = BLACK_MIN / mx; return c.setRGB(t.r * f, t.g * f, t.b * f, THREE.SRGBColorSpace); }
/* N184: the other end: a white over #dc is held to it, its hue kept, so the small rooms' baths, units, walls and ceilings keep their
   shading under the clip as the living room's do (the light the same; only how much a white sends back) */
const WHITE_MAX = 0xdc / 255, WHITE_KEEP = new Set(["led", "bulb", "bar_lit", "dome_lit", "shade_lit", "pc_glow", "mirror", "glass", "glass_frost", "contact"]);
function capWhite(c) { const t = {}; c.getRGB(t, THREE.SRGBColorSpace); const mx = Math.max(t.r, t.g, t.b); if (mx <= WHITE_MAX) return c;
  const f = WHITE_MAX / mx; return c.setRGB(t.r * f, t.g * f, t.b * f, THREE.SRGBColorSpace); }
/* N585: worn cloth over a garment's own colour, drawn here (nothing to download): flecked thread, the slightest folds (sofas and prints wear it too). One picture
   for every garment, 30 cm a repeat as the weave's relief (its folds meet at the edges) */
function wornMap() {
  const n = SMALL ? 256 : 512, T2 = Math.PI * 2;
  return canvasTex(n, n, g => { const im = g.createImageData(n, n), d = im.data; let s = 4177; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
    const warp = Array.from({ length: n }, rnd), weft = Array.from({ length: n }, rnd);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = T2 * x / n, v = T2 * y / n, w = u + 0.07 * Math.sin(v);
      const fold = 0.5 * Math.sin(3 * w) + 0.3 * Math.sin(5 * w + 1.3) + 0.2 * Math.sin(7 * w + 0.25 * Math.sin(v) + 2.1);
      const c = 255 * Math.min(1, 0.91 + 0.055 * fold - 0.09 * warp[x] - 0.09 * weft[y] + 0.1 * (rnd() - 0.5)), i = 4 * (y * n + x);
      d[i] = d[i + 1] = d[i + 2] = c; d[i + 3] = 255; }
    g.putImageData(im, 0, 0); });
}
/* N589: the rugs' own weave over their colour, drawn here: rows of tufts (rug, 20 cm a repeat) and plaited jute cords (sisal, 30 cm) */
function rugMap(k) {
  const n = SMALL ? 256 : 512, jute = k === "sisal", R = jute ? 12 : 14;
  return canvasTex(n, n, g => { const im = g.createImageData(n, n), d = im.data; let s = 9173; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
    const tone = Array.from({ length: R * R * 2 }, rnd);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const v = R * y / n, r = Math.floor(v), fy = v - r - 0.5; let c;
      if (jute) { const u = 2 * R * x / n + (r % 2 ? 1 : -1) * fy * 1.6 + 2 * R, q = Math.floor(u) % (2 * R), fx = u - Math.floor(u) - 0.5;   // each cord's strands lean the other way
        c = (1.04 - 1.5 * Math.pow(Math.abs(fy), 2.8)) * (1 - 0.8 * Math.pow(Math.abs(fx), 2.4)) - 0.16 * tone[(r * 2 * R + q) % tone.length]; }
      else { const u = R * x / n + (r % 2) * 0.5, q = Math.floor(u) % R, fx = u - Math.floor(u) - 0.5;
        c = 1.08 - 0.95 * (fx * fx + fy * fy) - 0.2 * tone[r * R + q]; }
      c = 255 * Math.max(0, Math.min(1, c + 0.12 * (rnd() - 0.5))); const i = 4 * (y * n + x); d[i] = d[i + 1] = d[i + 2] = c; d[i + 3] = 255; }
    g.putImageData(im, 0, 0); });
}
function houseTex(k) {
  if (k in HTEX) return HTEX[k];
  if (k === "paint") return (HTEX[k] = null);
  if (k === "rug" || k === "sisal") { const J = houseTex(k === "rug" ? "wool" : "jute");
    return (HTEX[k] = J ? { map: rugMap(k), normal: J.normal, size: J.size, bump: 0, rough: null, roughMean: 0, tint: true } : null); }
  /* N697: the bath mat the grey carpet's own pile, in its colour (it was the poplin's flat white under black: no pile showed) */
  if (k === "bathmat") { const J = houseTex("carpet_grey"); return (HTEX[k] = J ? Object.assign({}, J, { tint: true }) : null); }
  const worn = /^cloth\d$/.test(k), rel = worn ? "check" : SOFT_REL[k];
  if (rel) { const J = houseTex(rel), W = worn && J ? { map: HTEX.worn || (HTEX.worn = wornMap()) } : houseTex("duvet");   // N82: the garments in their own colours over the poplin's white, with the knit's relief (they were flat card); a map and a relief, as the throw's: no shader of their own
    return (HTEX[k] = J && J.normal && W && W.map ? { map: W.map, normal: J.normal, size: J.size, bump: 0, rough: null, roughMean: 0, tint: true } : null); }   // N87: the other soft things the same way, each its own relief   // the client: "ensure walls are all smooth": flat emulsion, no plaster relief
  /* CC0 photos (house/SOURCES.md) and our own (build_textures.py) where we have them; the drawn ones below for the rest */
  const pkey = { party: "brick", soldier: "brick", pillow: "duvet", mattress: "duvet", ceiling: "artex", knob: "pine_dark", ...HTEX_AS }[k] || k, pm = PMETA[pkey];   // the bedding's one cotton
  if (pkey !== k && pm && pm.map) return (HTEX[k] = houseTex(pkey));   // one texture per finish, shared
  if (pm && pm.map) {   // its mean colour and a flat relief until the photos land (loadPhotos), then the photo in the same texture
    const img = (f, srgb, fill) => { const t = canvasTex(4, 4, g => { g.fillStyle = fill; g.fillRect(0, 0, 4, 4); }, srgb);   // as sharp at a slant as the card allows (was 4)
      whenPhoto(pkey, f, src => { decodeImg(src).then(im => texSet(t, im, true)); }, t); return t; };   // queued (upStep)
    const rg = pm.rough ? Math.round(pm.rough * 255) : 0, grey = `rgb(${rg},${rg},${rg})`;   // U5: its roughness map, if it has one
    const map = img("map", true, pm.avg || "#888888"); map.userData.grass = pkey === "lawn"; map.userData.weather = { brick: "brick", tile: "roof", concrete: "ground", paving: "ground", hung: "roof" }[pkey];   // N271: 03_materials weathered   // N22: its materials take the lawn's patchwork (03_materials grassy)
    return (HTEX[k] = { map, normal: pm.nor ? img("nor", false, "#8080ff") : null, size: [pm.size, pm.size], bump: 0,
      rough: pm.rough && !LOWD ? img("rough", false, grey) : null, roughMean: pm.rough || 0, tint: HTEX_TINT.has(k) });
  }
  let s = 7 + k.length * 101; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const noise = (g, w, h, n, a, cols) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[i % cols.length]; g.globalAlpha = a * rnd(); g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2, 1 + rnd() * 2); } g.globalAlpha = 1; };
  const T = {
    tile_f: [0.6, 0.6, (g, w, h) => { g.fillStyle = "#dcd7ce"; g.fillRect(0, 0, w, h); noise(g, w, h, 5000, 0.2, ["#b8b2a6", "#fff"]);
      g.fillStyle = "#a9a296"; for (let i = 0; i < 2; i++) { g.fillRect(i * w / 2, 0, 3, h); g.fillRect(0, i * h / 2, w, 3); } }],
    board: [1.2, 0.6, (g, w, h) => { const pl = ["#c4b296", "#bba98b", "#cbb99c", "#b6a283"];
      for (let i = 0; i < 4; i++) { g.fillStyle = pl[i]; g.fillRect(0, i * h / 4, w, h / 4); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, i * h / 4, w, 2); g.fillRect(rnd() * w, i * h / 4, 2, h / 4); }
      noise(g, w, h, 6000, 0.2, ["#7a6448", "#e6d6bb"]); }],
    chipboard: [0.6, 0.6, (g, w, h) => { g.fillStyle = "#c8ad80"; g.fillRect(0, 0, w, h);   // the garage's chipboard box: pressed flakes
      noise(g, w, h, 9000, 0.55, ["#a88a5a", "#ddc596", "#8d7046", "#e8d4ab", "#b49461"]); }],
  };
  /* N596: a chalkboard door: one drawing for its height, chalk wiped with a cloth and doodled over (no words) */
  T.chalk = [0.8, 2.05, (g, w, h) => {
    g.fillStyle = "#232524"; g.fillRect(0, 0, w, h); g.scale(1, 0.8 / 2.05); h *= 2.05 / 0.8;   // drawn in square units
    g.lineCap = "round";
    for (let i = 0; i < 70; i++) { const x = rnd() * w, y = rnd() * h, a = rnd() * 0.9 - 0.45, l = 60 + rnd() * 150;   // the cloth's wide pale sweeps
      g.strokeStyle = "#e9ece8"; g.globalAlpha = 0.012 + rnd() * 0.022; g.lineWidth = 24 + rnd() * 46;
      g.beginPath(); g.moveTo(x - l, y - l * a); g.quadraticCurveTo(x, y + 30 * rnd(), x + l, y + l * a); g.stroke(); }
    const cs = ["#f2a7c8", "#a6d4f2", "#f6c08e", "#f1f1ec", "#cfb0ee", "#f3a5a0", "#bfe3b0"];
    const chalk = (c, path) => { g.strokeStyle = c; for (let p = 0; p < 4; p++) { g.globalAlpha = 0.34; g.lineWidth = p ? 1.1 + rnd() : 3.2;   // a dry stick's thin lines
      g.save(); g.translate(rnd() * 1.6 - 0.8, rnd() * 1.6 - 0.8);
      g.setLineDash(p ? [3 + rnd() * 9, 1 + rnd() * 2] : []); g.beginPath(); path(); g.stroke(); g.restore(); } g.setLineDash([]); };
    for (let r = 0; r < 7; r++) for (let q = 0; q < 3; q++) { const x = w * (q + 0.3 + rnd() * 0.4) / 3, y = h * (r + 0.3 + rnd() * 0.4) / 7, z = 24 + rnd() * 24,
      c = cs[Math.floor(rnd() * cs.length)], t = Math.floor(rnd() * 5);
      if (t === 0) chalk(c, () => { for (let a = 0; a <= 5; a++) { const f = a * Math.PI * 0.8 - Math.PI / 2; g[a ? "lineTo" : "moveTo"](x + z * Math.cos(f), y + z * Math.sin(f)); } });   // a star
      else if (t === 1) { chalk(cs[3], () => g.arc(x, y, z * 0.3, 0, 7));
        for (let a = 0; a < 6; a++) chalk(c, () => g.arc(x + z * 0.62 * Math.cos(a * 1.047), y + z * 0.62 * Math.sin(a * 1.047), z * 0.3, 0, 7)); }   // a flower
      else if (t === 2) chalk(c, () => { for (let a = 0; a < 44; a++) { const f = a * 0.36, m = z * a / 44; g[a ? "lineTo" : "moveTo"](x + m * Math.cos(f), y + m * Math.sin(f)); } });   // a swirl
      else if (t === 3) chalk(c, () => { g.moveTo(x, y + z * 0.8); g.bezierCurveTo(x - z * 1.6, y - z * 0.4, x - z * 0.5, y - z * 1.2, x, y - z * 0.3);
        g.bezierCurveTo(x + z * 0.5, y - z * 1.2, x + z * 1.6, y - z * 0.4, x, y + z * 0.8); });   // a heart
      else chalk(c, () => { g.moveTo(x - z * 1.2, y);
        for (let a = 1; a < 5; a++) g.quadraticCurveTo(x - z * 1.2 + z * (a - 0.5) * 0.6, y + (a % 2 ? -z : z) * 0.7, x - z * 1.2 + z * a * 0.6, y); }); }   // a wave
    g.globalAlpha = 1; }];
  /* B2: a fine bump where the real thing has texture */
  const grain = (g, w, h, base, line, n, wave) => { g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let k = 0; k < n; k++) { g.strokeStyle = line + (0.06 + rnd() * 0.16) + ")"; g.lineWidth = 1 + rnd() * 2.2; const yy = rnd() * h; g.beginPath(); g.moveTo(0, yy);
      g.bezierCurveTo(w * 0.33, yy + rnd() * wave - wave / 2, w * 0.66, yy + rnd() * wave - wave / 2, w, yy + rnd() * wave / 2 - wave / 4); g.stroke(); } };
  T.door_wood = [0.8, 1.0, (g, w, h) => grain(g, w, h, "#b0713f", "rgba(110,60,25,", 70, 12)];
  T.door_white = [0.8, 0.8, (g, w, h) => { g.fillStyle = "#efece5"; g.fillRect(0, 0, w, h); noise(g, w, h, 6000, 0.05, ["#d8d4cb"]); }];
  T.tile_w = [0.3, 0.3, (g, w, h) => { g.fillStyle = "#c9c7c0"; g.fillRect(0, 0, w, h);   // the WC's 15 × 15 white tiles, grey grout
    for (let r = 0; r < 2; r++) for (let c = 0; c < 2; c++) { g.fillStyle = "#f2f2ef"; g.fillRect(c * w / 2 + 3, r * h / 2 + 3, w / 2 - 6, h / 2 - 6);
      g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(c * w / 2 + 3, r * h / 2 + 3, w / 2 - 6, 6); } }];
  if (!T[k]) return (HTEX[k] = null);
  const [sw, sh, draw] = T[k], px = !SMALL && HI_T.has(k) ? 1024 : 512, tex = canvasTex(px, px, (g, w, h) => { g.scale(w / 512, h / 512); draw(g, 512, 512); });   // B3: the surfaces seen close drawn at 1k on a computer (the same drawing, crisper), 512 on a phone
  const BUMP = { door_wood: 0.4, tile_w: 0.8 };
  return (HTEX[k] = { map: tex, size: [sw, sh], bump: BUMP[k] || 0 });
}
