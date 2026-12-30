/* ---------------------------------------------------------------- renderer */
let canvas = qs("canvas");
let gl;
/* N990: an iPhone draws through the composer in HD and Fast (its own target is the anti-aliased one), so the screen's buffer isn't
   anti-aliased as well (about 40 MB on a chip where Safari takes the 3D away when memory runs short) */
const BARE = SMALL && /iphone/i.test(navigator.userAgent) && !/[?&](noao|q=)/.test(location.search);
try {
  gl = new THREE.WebGLRenderer({ canvas, antialias: !BARE, powerPreference: "high-performance" });
} catch (e) {
  root.classList.add("nogl");
  msg.innerHTML = 'Your browser can’t show the 3D room here (no WebGL). The <a href="#views" data-go="views">drawn views</a> show every option.';
  throw e;
}
gl.debug.checkShaderErrors = !!navigator.webdriver || /[?&]debug\b/.test(location.search);   // N97, the client 10 Nov 2026: "smooth motion like im there when walking through the house": each new shader asked the graphics card for its error log, a wait of its own; the checks (and CI) keep it, ?debug too
gl.outputColorSpace = THREE.SRGBColorSpace;
gl.toneMapping = THREE.AgXToneMapping;   // AgX over ACES: the wall reads nearer Card Room Green and the glass case and window keep their highlights
/* a PC asks for the high-performance GPU; a real graphics card starts in HD and keeps full resolution while moving unless slow */
const GPU = (() => { try { const c = gl.getContext(), e = c.getExtension("WEBGL_debug_renderer_info"); return String(e ? c.getParameter(e.UNMASKED_RENDERER_WEBGL) : c.getParameter(c.RENDERER)); } catch (e) { return ""; } })();
/* N124: a desktop browser that hides the card's name (no maker, not software) is taken as one with a card; slowDev still decides */
const MASKED = !SMALL && !matchMedia("(pointer: coarse)").matches && !/nvidia|geforce|rtx|gtx|quadro|amd|radeon|ati\b|intel|apple|adreno|mali|immortalis|xclipse|powervr|qualcomm|arm\b|swiftshader|llvmpipe|software|basic render|microsoft|vmware|virtualbox|parallels|mesa|google/i.test(GPU);
/* N320: one quality governor. The chip's name picks a tier once (a first guess; ?q=pc|phone|low|other forces one); each tier's
   settings are a row of TIERS; Q holds what the speed checks have stepped since (17_render_loop.js qMove, qStill). The old names
   (BIG_GPU, GOOD_PHONE, HI, LOWD, PHONE_HD) are read from it */
const TIERS = {   // hd: opens in HD · ratio: HD's sharpness cap · map: live shadow size · post: through the composer · ao: the shade from the start
                  // gap/slowGap: ms between pictures at least (fast screen / slow device) · msaa, aoN: samples
  pc:    { hd: true,  ratio: 2,   map: 2048, post: true,  ao: true,  gap: 12, slowGap: 30, msaa: 8, aoN: 16 },   // a real graphics card (N888: 8 samples)
  phone: { hd: true,  ratio: 2,   map: 2048, post: true,  ao: false, gap: 0,  slowGap: 0,  msaa: 4, aoN: 16 },   // an iPhone, a strong Android (N682: no live shade)
  low:   { hd: false, ratio: 1.5, map: 1024, post: false, ao: false, gap: 0,  slowGap: 0,  msaa: 0, aoN: 8 },    // a phone without a strong chip
  other: { hd: false, ratio: 1.5, map: 1024, post: false, ao: false, gap: 0,  slowGap: 30, msaa: 4, aoN: 16 },   // a laptop's own chip, a tablet
};
/* the steps the speed checks take, in ms (a frame's middle while moving; a whole still picture at the start) */
const STEP = { tooSlowMove: 50, slowMove: 28, quickMove: 14, capMove: 24, houseMove: 40, tooSlowStill: 100, 
  toHd: 20, hdNever: 120, toFast: { phone: 90, desk: 70 }, slowFast: 30, caps: [1.5, 1.25],   // caps: a slow phone's sharpness while it moves, a step at a time (N991)
  pcStill: 12, phoneFast: 10 };   // N323: an HD still picture under pcStill on a computer: the pc row next visit; a Fast one under phoneFast on a phone: the phone row
const Q = (() => {
  const big = MASKED || !matchMedia("(pointer: coarse)").matches && /nvidia|geforce|rtx|gtx|quadro|radeon\s*(rx|pro|r9)|radeon\(tm\) rx|intel.*\barc\b|apple m\d/i.test(GPU) && !/swiftshader|llvmpipe|software|basic render/i.test(GPU);
  const strong = SMALL && /apple gpu|adreno[^0-9]*([6-9]\d{2})|mali-g(5[7-9]|6\d|7\d|[1-9]\d{2})|immortalis|xclipse/i.test(GPU);
  const asked = (location.search.match(/[?&]q=(pc|phone|low|other)\b/) || [])[1];
  /* N323: the name is only a first guess; the speed check's verdict on this chip is kept (qSave) and used from the next visit (an Intel
     Iris/UHD, an AMD "Radeon Graphics", a Snapdragon X or an Apple M that draws HD quickly gets the pc row; a card drawing slowly, other) */
  const guess = big ? "pc" : strong ? "phone" : SMALL ? "low" : "other", seen = store.get("r3d-tier", null);
  const desk = t => t === "pc" || t === "other", once = guess === "phone" && seen && seen.tier === "low" && !(seen.n >= 2);   // N992: a strong phone is slow only after two slow visits running
  const kept = seen && !once && seen.gpu === GPU.slice(0, 120) && TIERS[seen.tier] && desk(seen.tier) === desk(guess) ? seen.tier : null;
  const tier = asked || kept || guess, T = TIERS[tier];
  /* the live state the speed checks step: houseLite, the house at 1x; ao: the live shade (GTAO); cap: the phone's sharpness while it moves, max: at most (N991); slow: a slow device
     (lower resolution while moving, the slow frame cap); low: drawing lower right now */
  return { tier, T, asked, guess, kept, houseLite: /[?&]houselite\b/.test(location.search), ao: T.ao, max: 2, cap: STEP.caps[0], capDue: false, slow: !T.hd, low: false };
})();
const BIG_GPU = Q.tier === "pc", GOOD_PHONE = Q.tier === "phone";
if (Q.T.hd && (BIG_GPU || !S.picked)) S.quality = "hd";   // a real card opens in HD on every visit (a saved Fast too) and never steps itself down; a capable phone starts in HD unless you picked
/* N994 (Emma, 30 Dec: "Slow to load I haven't even seen it on my phone because it freezes"): a phone opens in Fast and HD is built beside
   it a few pieces at a time (17 hdStep), shown once it's all ready. HD's shaders were all built before, or on, one picture. r3d-hdtry
   counts builds that never finished (a page that froze or was killed): after one, HD is less sharp; after two, only when picked */
const HDW = { on: false, busy: false, ask: false, n: 4, done: new WeakSet(), tries: store.get("r3d-hdtry", 0) };
if (SMALL && !/[?&]hd\b/.test(location.search) && (S.wantHd || S.quality === "hd")) {
  S.quality = "fast"; S.picked = false; HDW.on = HDW.tries < 2; if (HDW.tries) Q.max = 1.5; }
const HI = BIG_GPU || GOOD_PHONE, LOWD = Q.tier === "low";   // LOWD: a phone without a capable chip, the only one still drawn lighter
const LIVE_SHADOW = THREE.PCFShadowMap, LIVE_MAP = Q.T.map;   // a real graphics card gets the pictures' soft 2048 shadows live
gl.shadowMap.type = LIVE_SHADOW;   // PCF while you look round; the saved HD pictures use soft shadows
gl.shadowMap.autoUpdate = false;          // shadows don't move with the camera, so they're redrawn only when the room changes
const CHG = { n: 0, t: 0 };   // counts the room changing (a piece moved, a colour, a light): the mirrors draw their room again (09 mirrorStep)
const viewShadow = () => { gl.shadowMap.needsUpdate = true; };   // only what's in view changed: the mirrors keep theirs
const reshadow = () => { viewShadow(); CHG.n++; CHG.t = performance.now(); };
/* the lights the renderer sees are a fixed set per quality (an "off" light at zero; one shadow-casting head a bar in HD), so a
   switch builds no shaders; a light in a hideable group moves to the always-shown lightRig. still() (LIVE false) draws as it always did */
const lightRig = new THREE.Group(); lightRig.name = "lightRig";
const RIGGED = [];
function shownChain(o) { for (; o && o.parent; o = o.parent) if (!o.visible) return false; return true; }
/* N299 (Emma, 27 Nov: "lighting shouldnt be changing as i walk and should be visible from other rooms including lamps and leds"): on a
   real graphics card the whole house is lit and drawn at once: every room's ceiling light and lamp, every window, the living room's own
   strips, spots and lamps in every room's set; nothing culled room by room, nothing swapped as you walk. Phones keep the pool (09). ?pool
   for the old way */
const WHOLE = BIG_GPU && !/[?&]pool\b/.test(location.search);
/* N685 (Emma, 28 Dec: "it looks like some lights switch on as i walk in, this should not happen"): one set in every view on a phone too: the
   house's lights and the living room's own. From the hall two stand-ins and two strips lit it (N294, N295) till you were in it */
function lightIn(l) {                 // in the renderer's set for this quality
  if (LIVE && R.HOUSE3) { if (l.userData.houseLight) return !(l.userData.win || l.userData.hdOnly) || S.quality === "hd"; if (l.isHemisphereLight || l.userData.sun) return true; }
  if (l.userData.win) return false;
  const hd = S.quality === "hd";
  if (l.userData.owner) return hd;     // an idea's or a suggestion's light: always in HD's set (at nothing while it's hidden), never in Fast's
  if (l.isRectAreaLight) return hd;
  if (l.userData.fill) return !hd;      // Fast's stand-ins for the area lights
  if (!hd && l.userData.barIx !== undefined) return l.userData.barIx % 2 === 0;
  return true;
}
/* N303 (Emma, 27 Nov: "the lighting is very bright by default"): with every light on (WHOLE) the living room's strips, spots and lamps
   lit the hall, the stairwell and the rooms round it through their walls (only two spots cast shadows): the house's own pieces take
   only the house's lights. The renderer lists the lights in the scene's order, the house's (20_go) before the living room's, so a
   house material's shader stops its point and area loops after the house's own and leaves the spots (all the living room's) out */
const OWNL = { chunk: null };
const ownCount = () => { let p = 0, r = 0; for (const l of ROOMLIGHTS) if (l.visible) p++; for (const l of WINLIGHTS) if (l.visible) r++; return p + "," + r; };
/* N685: on a phone the house's six lights are the nearest rooms', and lit the living room through its floor and ceiling, others from the hall
   than from inside: there its pieces take only its own lights (liv), but the stair wall, one plane with the landing's */
function ownLights(m, liv) {
  if (!m || m.userData.ownL || !m.isMeshStandardMaterial) return;
  /* N611: not the stair wall. It carries the living room's own wall up the stairs in one plane and one paint, so without that room's
     lights it was a shade darker from the line where the room's wall stops */
  if (m.userData.hk === "stairpaint") return;
  m.userData.ownL = true; m.userData.mine = Object.hasOwn(m, "onBeforeCompile") || Object.hasOwn(m, "customProgramCacheKey"); const before = m.onBeforeCompile, key = m.customProgramCacheKey;
  if (!OWNL.chunk) OWNL.chunk = THREE.ShaderChunk.lights_fragment_begin;
  m.onBeforeCompile = (sh, r) => { if (before) before.call(m, sh, r); const [p, a] = ownCount().split(",").map(Number);
    const from = (s, w, n) => s.replace(`int i = 0; i < ${w};`, `int i = ${n}; i < ${w};`);
    if (liv === true) { sh.fragmentShader = sh.fragmentShader.replace("#include <lights_fragment_begin>",
      from(from(OWNL.chunk, "NUM_POINT_LIGHTS", Math.min(p, sh.numPointLights)), "NUM_RECT_AREA_LIGHTS", Math.min(a, sh.numRectAreaLights))); return; }
    sh.fragmentShader = sh.fragmentShader.replace("#include <lights_fragment_begin>", OWNL.chunk.replace("i < NUM_POINT_LIGHTS;", `i < ${Math.min(p, sh.numPointLights)};`)
      .replace("i < NUM_SPOT_LIGHTS;", "i < 0;").replace("i < NUM_RECT_AREA_LIGHTS;", `i < ${Math.min(a, sh.numRectAreaLights)};`)); };
  m.customProgramCacheKey = () => key.call(m) + (liv === true ? "|liv" : "|own") + ownCount();
  m.needsUpdate = true;
}
function adoptLight(l, scn) {
  if (l.userData.adopted) return;
  l.userData.adopted = true;
  let v = l.visible, i = l.intensity, cs = l.castShadow;
  const owner = l.parent && l.parent !== scn && l.parent !== fixtures ? l.parent : null;
  if (owner) { l.userData.owner = owner; l.userData.lp = l.position.clone(); lightRig.add(l); RIGGED.push(l); }
  const on = () => v && (!owner || shownChain(owner));
  Object.defineProperty(l, "visible", { configurable: true, get: () => { const s = LIVE ? lightIn(l) : on(); return s && l.isRectAreaLight && !LTC.ok ? (ltc(), false) : s; }, set: x => { v = x; } });
  Object.defineProperty(l, "intensity", { configurable: true, get: () => (on() ? i : 0), set: x => { i = x; } });
  Object.defineProperty(l, "castShadow", { configurable: true, set: x => { cs = x; },
    get: () => (LIVE ? S.quality === "hd" && ((l.isSpotLight && (l === lights.bar1[0] || l === lights.bar2[0])) || !!l.userData.sun) : cs) });   // and the sun
}
function adoptLights(scn) {           // after anything that builds lights (the start, applyState, Edit room's add)
  const found = []; scn.traverse(o => { if (o.isLight && !o.userData.adopted) found.push(o); });
  found.forEach(l => adoptLight(l, scn));
}
/* hidden parts (the open table, the chairs, ...) drawn one at a time at 1 × 1 (camera layer 31, three's own colour space and
   tone mapping) once the room is still a second, so their shaders are ready before they're shown; again after a quality change */
const PRE = { queue: [], done: 0, rt: null, idleT: 0 };
function precompile() {
  PRE.queue.length = 0;
  const hiddenUp = o => { for (let p = o.parent; p; p = p.parent) if (!p.visible) return true; return false; };
  scene.traverse(o => { if (!o.isLight && o.visible === false && !hiddenUp(o)) PRE.queue.push(o); });
}
function precompileStep() {           // from the frame loop, when nothing's moving: one hidden part, drawn off screen
  if (!PRE.queue.length || !LIVE || (gl.shadowMap.enabled && gl.shadowMap.needsUpdate)) return false;   // never while the shadows are due a redraw
  const o = PRE.queue.shift(), shown = [], tagged = [];
  if (o.visible !== false || !o.parent) return true;
  if (!PRE.rt) { PRE.rt = new THREE.WebGLRenderTarget(1, 1); PRE.rt.isXRRenderTarget = true; PRE.rt.texture.colorSpace = gl.outputColorSpace; }
  if (!PRE.rtAO) PRE.rtAO = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: Q.T.msaa });   // like the composer's (AO live)
  scene.traverse(c => { if (c.isLight) c.layers.enable(31); });
  o.traverse(c => { if (!c.isLight) { if (c.visible === false) { shown.push(c); c.visible = true; } if (!c.layers.isEnabled(31)) { tagged.push(c); c.layers.enable(31); } } });
  const mask = camera.layers.mask, was = gl.getRenderTarget();
  camera.layers.set(31); gl.setRenderTarget(postLive() ? PRE.rtAO : PRE.rt);
  try { gl.render(scene, camera); } finally {
    gl.setRenderTarget(was); camera.layers.mask = mask;
    shown.forEach(c => { c.visible = false; }); tagged.forEach(c => c.layers.disable(31));
  }
  PRE.done++;
  return true;
}
/* where shaders build in parallel, hidden parts are asked for a dozen at a time (compileClipped) beside the page */
function precompileBatch() {
  if (PRE.busy || !PRE.queue.length || !LIVE || (gl.shadowMap.enabled && gl.shadowMap.needsUpdate)) return false;
  const roots = PRE.queue.splice(0, 12).filter(o => o.visible === false && o.parent);
  if (!roots.length) return true;
  if (!PRE.rt) { PRE.rt = new THREE.WebGLRenderTarget(1, 1); PRE.rt.isXRRenderTarget = true; PRE.rt.texture.colorSpace = gl.outputColorSpace; }
  if (!PRE.rtAO) PRE.rtAO = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: Q.T.msaa });
  const was = gl.getRenderTarget(); let job;
  try { gl.setRenderTarget(postLive() ? PRE.rtAO : PRE.rt); job = compileClipped(camera, false, roots); } catch (e) { job = Promise.resolve(); } finally { gl.setRenderTarget(was); }
  PRE.busy = true; Promise.race([job.catch(() => {}), new Promise(r => setTimeout(r, 8000))]).then(() => { PRE.busy = false; PRE.done += roots.length; });
  return true;
}
/* three builds for the cutting planes of whatever it drew last, so the scene compiles in groups that share planes, each after
   a speck with those planes is drawn off screen (prime) */
function compileClipped(cam, shownOnly, roots) {   // shownOnly: what's shown now (the rooms' warm-up), not every hidden part too; roots: only these hidden parts
  const key = m => gl.localClippingEnabled && m.clippingPlanes && m.clippingPlanes.length ? m.clippingPlanes.length + (m.clipIntersection ? "i" : "u") : "0";
  const G = new Map(), D = new Map(), put = (M, k, o, m) => { if (!M.has(k)) M.set(k, []); M.get(k).push([o, m]); };
  const each = roots ? f => roots.forEach(r => r.traverse(f)) : f => scene[shownOnly ? "traverseVisible" : "traverse"](f);
  each(o => { const m = [].concat(o.material || [])[0]; if (m && (o.isMesh || o.isLine || o.isPoints || o.isSprite)) put(G, key(m), o, o.material); });
  const lit = []; scene.traverseVisible(l => { if (l.isLight) lit.push(l); });   // N35: the shadows' own materials: a one-of-a-kind stand-in put on each caster for the asking (and taken off)
  if (gl.shadowMap.enabled) { const pts = new Set(lit.filter(l => l.castShadow).map(l => !!l.isPointLight));   // N180: the hidden parts' shadows too (a lower-floor piece's sun shadow built mid-walk)
    const sig = lit.map(l => l.type + +l.castShadow).sort().join(), wide = !LITS.has(sig) && LITS.size > 0 && (shownOnly || roots);   // N182: a shadow's shader carries the count of lights on, so each set seen is kept and every set asked for;
    if (!LITS.has(sig)) LITS.set(sig, lit);   // a new set (the living room's lights on) takes every caster's, hidden ones too: else a lower-floor piece built its own on the way down
    const one = new Set();   // one caster a kind of shadow shader is enough (the same stand-in, the same shape's attributes)
    for (const pt of pts) (wide ? f => scene.traverse(f) : each)(o => { if (!o.isMesh || !o.castShadow || !o.material) return; const d = Array.isArray(o.material) ? o.material.map(m => depthMat(m, pt)) : depthMat(o.material, pt), d0 = [].concat(d)[0], g = o.geometry, ma = g.morphAttributes;
      const u = [[].concat(d).map(x => x.id).join("."), o.isInstancedMesh && (o.instanceColor ? 2 : 1), o.isSkinnedMesh, o.isBatchedMesh, ma.position && ma.position.length, ma.normal && 1, ma.color && 1, g.attributes.uv1 && 1, g.attributes.uv2 && 1, g.attributes.uv3 && 1].join();
      if (!one.has(u)) { one.add(u); put(D, "s" + (d0.clipShadows ? key(d0) : "0"), o, d); } }); }
  const jobs = [], was = gl.getRenderTarget();
  if (!PRE.rtAO) PRE.rtAO = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: Q.T.msaa });
  try {
    for (const [k, objs] of [...G, ...D]) {   // the shadows' into a plain target, as theirs are
      if (k[0] === "s") gl.setRenderTarget(PRE.rtAO);
      prime(k === "s0" ? null : objs[0][1], cam);
      const was_ = objs.map(([o]) => o.material); objs.forEach(([o, m]) => { o.material = m; });
      try { if (k[0] === "s") for (const L of LITS.values()) jobs.push(gl.compileAsync({ traverse: f => objs.forEach(([o]) => f(o)), traverseVisible: f => L.forEach(f) }, cam, PRIMES));   // the shadows': no fog, as three's; in every set of lights
        else jobs.push(gl.compileAsync({ traverse: f => objs.forEach(([o]) => f(o)), traverseVisible() {} }, cam, scene)); }
      finally { objs.forEach(([o], i) => { o.material = was_[i]; }); }
    }
  } finally { gl.setRenderTarget(was); }
  return Promise.all(jobs);
}
const PRIME = new THREE.Mesh(new THREE.PlaneGeometry(1e-4, 1e-4), new THREE.MeshBasicMaterial()), PRIMES = new THREE.Scene().add(PRIME);   // the speck (one tiny unlit shader a plane set) drawn into the 1 × 1 target
PRIME.frustumCulled = false;
function prime(mat, cam) {
  const m = [].concat(mat || {})[0], p = PRIME.material, su = gl.shadowMap.needsUpdate;
  p.clippingPlanes = m.clippingPlanes && m.clippingPlanes.length ? m.clippingPlanes : null; p.clipIntersection = !!m.clipIntersection;
  gl.shadowMap.needsUpdate = false;
  try { gl.render(PRIMES, cam); } finally { gl.shadowMap.needsUpdate = su; }
}
const LITS = new Map();   // N182: each set of lights a warm-up has seen (by kind and shadow), for the shadows' shaders
const DEPTHS = new Map();   // kept, never disposed: one disposed would take its shader with it
function depthMat(m, pt) {   // as three's getDepthMaterial makes it (PCF shadows)
  const side = m.shadowSide != null ? m.shadowSide : [THREE.BackSide, THREE.FrontSide, THREE.DoubleSide][m.side];
  const cut = m.userData.hk && livSunPlanes(m), planes = cut || m.clippingPlanes, inter = !!cut || m.clipIntersection;   // N685
  const clip = m.clipShadows && planes && planes.length ? planes.length + (inter ? "i" : "u") : "";
  const k = [pt, side, !!m.map, !!m.alphaMap, m.alphaTest > 0, !!(m.displacementMap && m.displacementScale), !!m.wireframe, clip].join();
  let d = DEPTHS.get(k); if (!d) DEPTHS.set(k, d = pt ? new THREE.MeshDistanceMaterial() : new THREE.MeshDepthMaterial());
  Object.assign(d, { side, map: m.map, alphaMap: m.alphaMap, alphaTest: m.alphaTest, wireframe: m.wireframe, clipShadows: m.clipShadows, clippingPlanes: planes, clipIntersection: inter,
    displacementMap: m.displacementMap, displacementScale: m.displacementScale, displacementBias: m.displacementBias });
  return d;
}
/* N13: the shade's shaders built in the warm-up, textures sent in slices, shadows drawn a frame before the first
   picture, so no one frame does it all */
function postWarm() {                 // the composer's own shaders, in parallel (01's aoComposer made early)
  if (!postLive() || !gl.compileAsync) return Promise.resolve();
  const sz = gl.getSize(new THREE.Vector2()); aoComposer(sz.x, sz.y, gl.getPixelRatio()); AO.w = sz.x; AO.h = sz.y; AO.pr = gl.getPixelRatio();
  const scr = new THREE.Scene(), tgt = new THREE.Scene(), geo = new THREE.PlaneGeometry(2, 2).deleteAttribute("normal"), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const fake = { outputColorSpace: gl.outputColorSpace, toneMapping: gl.toneMapping, setRenderTarget() {}, render() {}, clear() {}, getRenderTarget: () => null };
  for (const p of AO.c.passes) {
    if (p === AO.g && !aoDeep()) continue;   // N990: a phone has no live shade to build
    if (p instanceof OutputPass) {   // its defines are set as it first draws
      try { p.render(fake, null, AO.c.readBuffer); } catch (e) { caught(e, "warm output pass"); } scr.add(new THREE.Mesh(geo, p.material)); continue; }
    for (const v of Object.values(p)) for (const m of [].concat(v)) if (m && m.isShaderMaterial) tgt.add(new THREE.Mesh(geo, m));
  }
  if (!PRE.rtAO) PRE.rtAO = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: Q.T.msaa });
  const was = gl.getRenderTarget();
  try { gl.setRenderTarget(PRE.rtAO); gl.render(new THREE.Mesh(geo, new THREE.MeshBasicMaterial()), cam);   // three builds for the cutting planes last drawn: none here
    const a = gl.compileAsync(tgt, cam); gl.setRenderTarget(null); return Promise.all([a, gl.compileAsync(scr, cam)]); }
  catch (e) { return Promise.resolve(); } finally { gl.setRenderTarget(was); }
}
function texWarm() {                  // every texture onto the chip in slices of 8 ms while the shaders build (none in the first frame)
  const T = new Set();
  scene.traverse(o => { for (const m of [].concat(o.material || [])) for (const k in m) { const t = m[k]; if (t && t.isTexture && !t.isRenderTargetTexture && t.image) T.add(t); } });
  const L = [...T], step = () => { const t0 = performance.now();
    while (L.length && performance.now() - t0 < 8) { try { gl.initTexture(L.pop()); } catch (e) { caught(e, "warm texture"); } } if (L.length) setTimeout(step, 0); };
  step();
}
const GEO_DONE = new WeakSet(), GEO_Q = []; let geoT = 0, geoH = null;   // N103: a room's shapes uploaded after its warm-up's shaders, a few between frames, drawn 1 × 1 in one plain material
function geoWarm(list) {
  for (const o of list) if (o.isMesh && o.geometry && !GEO_DONE.has(o.geometry) && o.onBeforeRender === THREE.Object3D.prototype.onBeforeRender) { GEO_DONE.add(o.geometry); GEO_Q.push(o); }
  if (GEO_Q.length && !geoT) geoT = setTimeout(geoStep, 0);
}
const GEO_C = new WeakSet(); let geoP = null;   // N123: each queued shape's plain-material variant compiled beside the page (compileAsync) before it's drawn
function geoStep() {
  geoT = 0; if (!PRE.rt) return;
  if (!geoH) { geoH = new THREE.Scene(); geoH.overrideMaterial = new THREE.MeshBasicMaterial(); geoH.matrixWorldAutoUpdate = false; geoP = new THREE.Scene(); geoP.matrixWorldAutoUpdate = false; }
  const fresh = GEO_Q.filter(o => !GEO_C.has(o));
  if (fresh.length) { fresh.forEach(o => GEO_C.add(o)); geoP.children = fresh.filter(o => !o.isSkinnedMesh && !o.isBatchedMesh).map(o => { const m = o.isInstancedMesh ? new THREE.InstancedMesh(o.geometry, geoH.overrideMaterial, 1) : new THREE.Mesh(o.geometry, geoH.overrideMaterial); if (o.instanceColor) m.instanceColor = o.instanceColor; m.matrixAutoUpdate = false; m.matrixWorldAutoUpdate = false; m.matrixWorld.copy(o.matrixWorld); m.receiveShadow = o.receiveShadow; m.layers.mask = o.layers.mask; return m; });   // as it's drawn: a mirrored shape's own variant
    const was = gl.getRenderTarget(); let job = Promise.resolve();
    try { gl.setRenderTarget(PRE.rt); job = gl.compileAsync(geoP, camera); } catch (e) { caught(e, "precompile"); } finally { gl.setRenderTarget(was); geoP.children = []; }
    geoT = -1; job.catch(() => {}).then(() => { geoT = setTimeout(geoStep, 0); }); return; }
  const was = gl.getRenderTarget(), su = gl.shadowMap.needsUpdate, au = gl.shadowMap.autoUpdate, ar = gl.info.autoReset, t0 = performance.now();
  try { gl.shadowMap.autoUpdate = false; gl.info.autoReset = false; gl.setRenderTarget(PRE.rt);
    while (GEO_Q.length && performance.now() - t0 < 3) {
      const o = GEO_Q.splice(0, 6), fc = o.map(m => m.frustumCulled); o.forEach(m => { m.frustumCulled = false; });
      geoH.children = o; try { gl.render(geoH, camera); } finally { geoH.children = []; o.forEach((m, i) => { m.frustumCulled = fc[i]; }); } }
  } catch (e) { GEO_Q.length = 0; }
  finally { gl.setRenderTarget(was); gl.shadowMap.needsUpdate = su; gl.shadowMap.autoUpdate = au; gl.info.autoReset = ar; }
  if (GEO_Q.length) geoT = setTimeout(geoStep, 16);
}
function preDraw() {                  // the frame before the first: the shadows (and their depth shaders) drawn off screen, at 1 × 1
  livingFromOutside();               // what the first frame hides first (outside, the living room), so its shadows aren't drawn twice
  if (!gl.shadowMap.enabled) return; reshadow();   // always (the start may have drawn them already: their depth shaders weren't built)
  if (!PRE.rt) { PRE.rt = new THREE.WebGLRenderTarget(1, 1); PRE.rt.isXRRenderTarget = true; PRE.rt.texture.colorSpace = gl.outputColorSpace; }
  if (!PRE.rtAO) PRE.rtAO = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: Q.T.msaa });
  const was = gl.getRenderTarget(); gl.setRenderTarget(postLive() ? PRE.rtAO : PRE.rt);
  try { gl.render(scene, camera); } finally { gl.setRenderTarget(was); }
}
/* GTAO in HD pictures and live on a real card (aoLive); the warm-up draws into a target of the composer's kind so the shaders
   match. N46: the shade reads that target's depth (no second normals pass) */
const AO = { c: null, g: null };
/* an iPhone starts at 2× (4× anti-aliasing) and in HD always draws through the composer, the shade on or off, so the speed
   check never rebuilds the shaders in sight */
const PHONE_HD = GOOD_PHONE, dragLite = () => PHONE_HD && S.quality === "hd" && postLive();
const postLive = () => BARE || S.quality === "hd" && (Q.T.post || /[?&]ao\b/.test(location.search)) && !/[?&]noao\b/.test(location.search);   // drawn through the composer
const aoDeep = () => !LIVE || Q.T.ao || /[?&]ao\b/.test(location.search);   // N990: the shade reads the picture's depth; without it the depth isn't copied out each frame
const aoLive = () => S.quality === "hd" && postLive()
  && (Q.ao || /[?&]ao\b/.test(location.search)) && !(Q.houseLite && R.HOUSE3 && HOUSEV(S.view));   // ?ao tries it anywhere; N682: never off and on as you move
/* N633: the shade is worked out at half size, and stretched up it bled over every edge: a pale, blotchy fringe round furniture and frames.
   Laid on, each pixel now takes it from the nearest of the four half-size points that lie at its own depth. The same one pass */
function aoSharp(g) {
  const m = g.blendMaterial, from = g.gtaoMaterial.uniforms;
  for (const k of ["tDepth", "cameraNear", "cameraFar"]) m.uniforms[k] = from[k];   // shared, so they follow the pass's own
  m.fragmentShader = `uniform float intensity, cameraNear, cameraFar; uniform sampler2D tDiffuse; uniform highp sampler2D tDepth; varying vec2 vUv;
    float away(vec2 p) { return cameraNear * cameraFar / (cameraFar - textureLod(tDepth, p, 0.0).r * (cameraFar - cameraNear)); }
    void main() {
      vec2 n = vec2(textureSize(tDiffuse, 0)), p = vUv * n - 0.5, i = floor(p), f = p - i; float z = away(vUv), all = 0.0, a = 0.0;
      for (int k = 0; k < 4; k++) {
        vec2 o = vec2(float(k & 1), float(k >> 1)), q = (i + o + 0.5) / n, b = mix(1.0 - f, f, o);
        float w = (b.x * b.y + 0.02) / (0.004 + abs(away(q) - z) / z); all += w; a += w * textureLod(tDiffuse, q, 0.0).r; }
      gl_FragColor = vec4(vec3(mix(1.0, a / all, intensity)), 1.0); }`;
  m.needsUpdate = true;
}
function aoComposer(w, h, pr) {
  if (!AO.c) {
    /* N990: the scene always goes into the second target, the only one anti-aliased and with a depth; the first takes whole pictures */
    AO.c = new EffectComposer(gl, new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false }));
    AO.c.renderTarget2.dispose();
    AO.rt = AO.c.renderTarget2 = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: Q.T.msaa || (BARE ? 4 : 0), resolveDepthBuffer: false });   // anti-aliased, as on screen
    AO.c.addPass(new RenderPass(scene, camera));
    AO.g = new GTAOPass(scene, camera, w, h);
    AO.g.blendIntensity = 0.5;   // N682: half as strong, over the drawn edge shade (it shifts at edges as you turn)
    { const gs = AO.g.setSize.bind(AO.g); AO.g.setSize = (w_, h_) => LIVE ? gs(Math.ceil(w_ / 2), Math.ceil(h_ / 2)) : gs(w_, h_); }   // the soft shade at half size while you look round (a quarter of its cost); the saved pictures at full
    aoSharp(AO.g);
    AO.g.updateGtaoMaterial({ radius: 0.3, distanceExponent: 1.4, thickness: 1.2, scale: 1.1, samples: Q.T.aoN, distanceFallOff: 1 });
    AO.g.updatePdMaterial({ lumaPhi: 10, depthPhi: 0.06, normalPhi: 3, radius: 8, rings: 2, samples: Q.T.aoN });   // N633: within 6 cm of depth: 2 m let a cushion lighten the wall
    AO.c.addPass(AO.g);
    AO.c.addPass(new OutputPass());
  }
  if (aoDeep() !== !!AO.rt.depthTexture) {
    AO.rt.dispose(); AO.rt.depthTexture = aoDeep() ? new THREE.DepthTexture(w, h) : null; AO.rt.resolveDepthBuffer = aoDeep();
    if (AO.rt.depthTexture) AO.g.setGBuffer(AO.rt.depthTexture); }   // N46: shades from the picture's own depth (normals from it), no second pass
  AO.c.setPixelRatio(pr); AO.c.setSize(w, h); compStart();
  return AO.c;
}
const compStart = () => { AO.c.readBuffer = AO.rt; AO.c.writeBuffer = AO.c.renderTarget1; };   // N990: each picture from here, however many times the last one swapped them
/* N991: a phone measured slow draws less sharply only while it moves, inside the composer: the screen's own buffer never changes size */
const postPr = () => dragLite() && Q.low ? Math.min(gl.getPixelRatio(), Q.cap) : gl.getPixelRatio();
function draw() {                     // a frame: through the composer with AO, or straight to the screen
  backdrop();   // N115: Above and On its own over the cream, not black (19_view_controls.js)
  if (postLive()) { const sz = gl.getSize(new THREE.Vector2()), pr = postPr();
    if (!AO.c || AO.w !== sz.x || AO.h !== sz.y || AO.pr !== pr) { aoComposer(sz.x, sz.y, pr); AO.w = sz.x; AO.h = sz.y; AO.pr = pr; }
    AO.g.enabled = aoLive(); compStart();
    gl.info.autoReset = false; gl.info.reset(); AO.c.render(); gl.info.autoReset = true; }   // the count covers every pass
  else gl.render(scene, camera);
}
/* N753 (edge speckle): a moulding's step is a fraction of a pixel wide across a room, so it drew as dashes. Once the picture has been
   still a quarter second it is drawn SS_N times more, each a part of a pixel along, and the average shown: smooth edges, nothing extra
   while you move (PCs' fans, N296). Not in the checks (software drawing takes seconds a picture); ?ss to try it there, ?noss for none */
const SS_N = 8, SS = { n: 0, s: 0.6, rt: null, q: null }, SS_TRY = /[?&]ss\b/.test(location.search), SS_ON = SS_TRY || !/[?&]noss\b/.test(location.search) && !navigator.webdriver;
// never in the way of photos or parts still loading
const ssDue = now => SS_ON && SS.n < SS_N && started && S.quality === "hd" && postLive() && LIVE && !Q.low && (!Q.slow || SS_TRY) && AO.c
  && now - (LOOP.drawnT || 0) > 250 && !UPQ.length && !upShade && !warmDue();
const halton = (i, b) => { let f = 1, r = 0; for (; i > 0; i = Math.floor(i / b)) { f /= b; r += f * (i % b); } return r - 0.5; };
function ssStep() {
  const c = AO.c, w = AO.w, h = AO.h, k = SS.n, pw = Math.floor(w * AO.pr), ph = Math.floor(h * AO.pr);
  if (!SS.q) SS.q = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: null }, a: { value: 1 } }, transparent: true, depthTest: false, depthWrite: false, toneMapped: false,
    vertexShader: "varying vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }",
    fragmentShader: "uniform sampler2D t; uniform float a; varying vec2 u; void main() { gl_FragColor = vec4(texture2D(t, u).rgb, a); }" }));
  if (!SS.rt) SS.rt = new THREE.WebGLRenderTarget(pw, ph, { type: THREE.HalfFloatType, depthBuffer: false }); else if (SS.rt.width !== pw || SS.rt.height !== ph) SS.rt.setSize(pw, ph);
  const u = SS.q.material.uniforms, auto = gl.autoClear, put = (to, tex, a) => { u.t.value = tex; u.a.value = a; gl.setRenderTarget(to); SS.q.render(gl); };
  camera.setViewOffset(w, h, shift.x + halton(k + 1, 2) * SS.s / AO.pr, shift.y + halton(k + 1, 3) * SS.s / AO.pr, w, h);
  c.renderToScreen = false; gl.info.autoReset = false; compStart();
  try { c.render(); gl.autoClear = false; put(SS.rt, c.readBuffer.texture, 1 / (k + 1)); if (k > 1) put(null, SS.rt.texture, 1); }
  finally { c.renderToScreen = true; gl.autoClear = auto; gl.info.autoReset = true; gl.setRenderTarget(null); applyShift(); }
  SS.n++;
}
function syncRig() {                  // each frame: a rigged light follows its owner, and leaves with it (a rebuilt cabinet)
  for (let k = RIGGED.length - 1; k >= 0; k--) {
    const l = RIGGED[k], o = l.userData.owner;
    let top = o; while (top && top.parent) top = top.parent;
    if (!l.parent || !o || top !== scene) { lightRig.remove(l); RIGGED.splice(k, 1); continue; }
    o.updateWorldMatrix(true, false); l.position.copy(l.userData.lp).applyMatrix4(o.matrixWorld);
  }
}
/* N324: the area lights' tables (241 KB of three's 933) a file of their own, fetched only where an area light shows (HD); till then
   those lights stay out of the set. A device that opens in HD waits for them here, so its first shaders are its last */
const LTC = { ok: false, p: null };
const ltc = () => LTC.p || (LTC.p = import("three/addons/lights/RectAreaLightUniformsLib.js")
  .then(m => { m.RectAreaLightUniformsLib.init(); LTC.ok = true; GS.need = Math.max(GS.need, 2); }).catch(e => console.warn("area lights:", e)));
if (S.quality === "hd") await ltc();

/* N681 (Emma, 28 Dec: "make lighting and reflections of light feel more natural, lighting, lamps and more should not adjust and change in
   my vision as i move around"): a lamp was a point with no size, so gloss held a hard bright disc of it that slid as you walked. Its
   highlight is now as wide as the lamp is (the GGX lobe widened by the lamp's half size over its distance, as Karis 2013, so what it
   gains in width it loses in brightness), and with every room lit (WHOLE) it stays in the lamp's own room: the lamps cast no shadow, so
   one shone in the next room's screens and worktops through the wall. In three's own light loop: no light and no program added */
const LAMP_R = 0.3, SPOT_R = 0.15;   // a pendant or batten, a spot's head (m)
function softLamps() {
  const C = THREE.ShaderChunk, H = R.HOUSE3, f = v => v.toFixed(3); let pars = "", n = 0;
  if (WHOLE && H && H.rooms) {   // in the order the renderer lists them (09 placeRoomLights' POOL.pts)
    const L = Object.values(H.floors).flatMap(F => [...(F.lights || []), ...(F.lamps || [])]), h = H.ceil || 235; n = L.length;
    const box = L.map(l => H.rooms[l.room] || [-1e4, 1e4, -1e4, 1e4, -1e4]);
    const arr = (k, g) => `const vec3 ${k}[${n}] = vec3[${n}](${box.map(r => `vec3(${g(r).map(v => f(v * M)).join(",")})`).join(",")});\n`;
    if (n) pars = `#if NUM_POINT_LIGHTS >= ${n}\n${arr("LAMP_LO", r => [-r[1], r[4], r[2]])}${arr("LAMP_HI", r => [-r[0], r[4] + h, r[3]])}#endif\n`;
  }
  const loop = (kind, size, own) => { const call = "RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );";
    const at = C.lights_fragment_begin.indexOf(call, C.lights_fragment_begin.indexOf(`get${kind}LightInfo(`)); if (at < 0) return;
    const lamp = kind === "Point" ? "pointLight" : "spotLight";
    const soft = `if ( directLight.visible ) {
		#ifdef STANDARD
		{ float lampRough = material.roughness; vec3 lampWas = reflectedLight.directSpecular;
		material.roughness = sqrt( min( 1.0, lampRough * lampRough + ${f(size / 2)} / max( 0.2, length( ${lamp}.position - geometryPosition ) ) ) );
		${call}
		material.roughness = lampRough;
		${own ? `#if ( NUM_POINT_LIGHTS >= ${n} ) && ( UNROLLED_LOOP_INDEX < ${n} )
		vec3 lampOut = max( max( LAMP_LO[ i ] - lampAt, lampAt - LAMP_HI[ i ] ), 0.0 );
		reflectedLight.directSpecular = mix( reflectedLight.directSpecular, lampWas, smoothstep( 0.0, 0.1, length( lampOut ) ) );
		#endif` : ""}
		}
		#else
		${call}
		#endif
		}`;
    C.lights_fragment_begin = C.lights_fragment_begin.slice(0, at) + soft + C.lights_fragment_begin.slice(at + call.length); };
  loop("Point", LAMP_R, n > 0); loop("Spot", SPOT_R, false);
  /* N873: a lamp that's off or whose reach ends short of this pixel adds nothing, yet each was worked out in full for every pixel (most of
     the house's, in any one room): it's skipped, the picture the same to the bit. An area light only by its colour (its tables are looked up) */
  { const a = "RE_Direct_RectArea( rectAreaLight,"; C.lights_fragment_begin = C.lights_fragment_begin.replace(a, "if ( rectAreaLight.color != vec3( 0.0 ) ) " + a); }
  if (n) { C.lights_pars_begin = pars + C.lights_pars_begin;   // where this pixel is in the house, once
    C.lights_fragment_begin = C.lights_fragment_begin.replace("IncidentLight directLight;", "IncidentLight directLight;\nvec3 lampAt = geometryPosition * mat3( viewMatrix ) + cameraPosition;"); }
}
softLamps();

const scene = new THREE.Scene();
scene.background = new THREE.Color("#0d100e");
scene.fog = new THREE.Fog("#cbd8e3", 1e4, 2e4);   // the haze over the whole house (outdoor()); here from the start, so turning it up builds no shaders
const camera = new THREE.PerspectiveCamera(50, 16 / 9, 0.05, 120);   // far enough for the whole house and the garden
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.09;
controls.maxDistance = 6;          // 6 m inside the room (the views from above lift it), never closer than 30 cm
controls.minDistance = 0.3;
controls.screenSpacePanning = false;   // a right-drag slides along the floor
// it stops soon after you let go; a drag, pinch or scroll moves it about half as far
const DAMP = 0.2; controls.dampingFactor = DAMP;   // per 60th of a second (17_render_loop scales it to the frame)
controls.rotateSpeed = 0.55; controls.zoomSpeed = 0.6; controls.panSpeed = 0.6;
controls.zoomToCursor = true;   // U2, the client: "how quick the render can ... zoom": a scroll or a pinch goes towards what you point at, not the middle
controls.addEventListener("change", () => { dirty(); if (typeof syncEye === "function") syncEye(); });

