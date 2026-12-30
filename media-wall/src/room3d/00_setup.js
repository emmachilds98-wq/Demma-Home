/* the room in 3D, from the plan's own geometry (export3d.py). Room cm: x from the east wall, y up, z from the room (negative) to
   the alcove's back; three.js metres, x mirrored so the picture isn't flipped. */
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { mergeGeometries, mergeVertices } from "three/addons/utils/BufferGeometryUtils.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { FullScreenQuad } from "three/addons/postprocessing/Pass.js";
import { Sky } from "three/addons/objects/Sky.js";   // the sky over the whole house   // the lights' glow

const GS = { need: 2, moving: false, tween: null, baseFov: 50, livOut: false, hfloor: "all", hfview: "angle", roomKey: "", RMODE: "in", hereRoom: null, standSpot: null, cabSnap: false, bar1: null, actId: null };   // N203: the state more than one part sets (an ES module can't set another's binding)
const MOD_AT = performance.now();   // when this script began (R3D.timing)
const root = document.getElementById("r3d");
const SC = await (async () => { const el = document.getElementById("scene3d-data");   // N256: on Pages a file of its own (scene.<hash>.json, preloaded)
  if (el.dataset.src) { const r = await fetch(el.dataset.src, { credentials: "same-origin" }); if (r.ok) return r.json(); throw new Error("The scene didn't load: " + r.status); }
  return JSON.parse(el.textContent); })();
const R = SC.room;
{ const sb = R.SHELF_B, gap = 10, len = Math.abs(sb.z[0] - sb.z[1]), end = R.PIPE_BOX.z[1] + gap; sb.gap = gap; sb.z = [end + len, end]; }   // the stairs-wall shelf always ends 10 cm short of the pipe boxing, whatever the data says
const M = 0.01;
const v3 = (x, y, z) => new THREE.Vector3(-x * M, y * M, z * M);
const qs = s => root.querySelector(s), qsa = s => [...root.querySelectorAll(s)];
const msg = qs("#r3d-msg");

const store = { get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
                set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; /* private mode or full: not kept */ } },
                raw(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },   // N328: a plain string kept as it is ("1", "on", a picture)
                put(k, s) { try { localStorage.setItem(k, s); } catch (e) { /* private mode or full: not kept */ } } };   // the one way the 3D keeps anything on this device
const CAUGHT = { n: 0, at: [] };   // N327: a caught error that needn't stop the page is counted here (?perf, Send), listed in the console under ?debug
function caught(e, where) { CAUGHT.n++; CAUGHT.at.push(where); if (CAUGHT.at.length > 8) CAUGHT.at.shift(); if (/[?&]debug\b/.test(location.search)) console.warn("soft:", where, e); }
const ERRS = { t: 0, busy: false, db: null };   // an error trap: any error shows a note and is kept (the last 20 here, R3D.errors(); the deck's "errors" database)
function noteError(kind, m, stack) {
  if (ERRS.busy) return; ERRS.busy = true;
  try {
    const c = gl && gl.getContext && gl.getContext(), dbg = c && c.getExtension("WEBGL_debug_renderer_info");
    const e = { at: new Date().toISOString(), v: R.VERSION || "", kind, msg: String(m || "").slice(0, 400), stack: String(stack || "").slice(0, 1200),
      ua: navigator.userAgent, dpr: devicePixelRatio, size: [innerWidth, innerHeight], frame: window.top !== window ? "embedded" : "page",
      gpu: dbg ? String(c.getParameter(dbg.UNMASKED_RENDERER_WEBGL)) : "", state: (() => { try { return JSON.stringify(S).slice(0, 3000); } catch (x) { return ""; } })() };
    const log = store.get("r3d-errors", []); log.push(e); store.set("r3d-errors", log.slice(-20));
    if (window.sharedStore && window.sharedStore.use) (ERRS.db || (ERRS.db = window.sharedStore.use("db"))).then(db => db && db.doc("errors/" + e.at.replace(/[^0-9]/g, "")).set(e)).catch(() => {});
    if (performance.now() - ERRS.t > 10000) { ERRS.t = performance.now(); toast("Something went wrong in the 3D room: it's been noted. " + e.msg.slice(0, 90)); }
  } catch (x) { /* the trap itself must never throw */ } finally { ERRS.busy = false; }
}
/* N711: the kept errors this version made (the log holds the last 20 across visits and versions: her PC's "8" may be older ones), each as a
   short what and where for Send (the message's first words and its file:line, never the state) */
const errsNow = () => store.get("r3d-errors", []).filter(x => x && x.v === (R.VERSION || ""));
const errBrief = x => { const f = (String(x.stack || "").match(/([\w.-]+\.js):(\d+)/) || []).slice(1).join(":");
  return (String(x.msg || "").replace(/https?:\/\/\S+/g, "").replace(/[^\w .:,()'-]/g, "").trim().slice(0, 80) + (f ? " @" + f : "")); };
addEventListener("error", e => { if (e.error || e.message) noteError("error", e.message, e.error && e.error.stack); });
addEventListener("unhandledrejection", e => { const r = e.reason || {}; noteError("promise", r.message || r, r.stack); });
{ const ce = console.error.bind(console); console.error = (...a) => { ce(...a); noteError("console", a.map(x => (x && x.message) || String(x)).join(" "), a.find(x => x && x.stack) && a.find(x => x && x.stack).stack); }; }
const SMALL = window.matchMedia && matchMedia("(pointer: coarse), (max-width: 700px)").matches;   // phones and tablets start on Fast
const WARM = "#ffe2b8";
const DEF = { site: "C", dining: "folded",   // the dining cabinet is the plan
              scene: "evening", tod: "evening", paint: "mint", custom: "#dbffc8",   /* the client's pale mint */ lamp: "corner", drawers: false,   // Cosy first
              quality: SMALL ? "fast" : "hd", view: "room",   // the whole room first
              // every light on a slider (the scenes fill them in), the smart bars and the lamp in any colour, ceiling and skirting paints
              lv: null, master: 100, warm: 25, col: { strips: WARM, bar1: WARM, bar2: WARM, lamp0: R.LAMP_RGB[0], lamp1: R.LAMP_RGB[1], lamp2: R.LAMP_RGB[2] },
              ceil: "#f2efe8", skirt: "match", laser: false, lbox: true, curtains: false, pc: true, ideas: {},   // ideas all off
              // the plant stand and the record shelf's layout, your own moves (edit mode) and the things you've added; the grow lights
              plants: R.PLANT_LAYOUT || "breast", layout: {}, added: [], grow: true,
              chairs: "cupboard",   // the chair cupboard beside the table (doors shut); "open", "hooks" or "away" (the garage)
              // client: "give more decor variation and options": the rug, sofa cushions, the curtains, what's in the glass case and its frame
              decor: { rug: "yours", cushions: "none", curtains: "hessian", fill: "collect", frame: "oak", oak: "artisan", floor: "carpet", shelf: "black", pads: "olive", ceiling: "asis", plants: "mix", pots: "mine" },   // the oak, the floor, your shelf; the seat pads
              sugg: {},     // the suggested furniture and decor, all off
              seat: "off",
              cab: "compact", cabw: "90", tdoor: false,   // cabw, the compact cabinet's table: 90 wide (the plan) or 80 (10 shorter)
              cam: "orbit", pad: false, foot: false, beside: "clear", sofa: R.SOFABED && R.SOFABED.default ? "bed" : "mine", sbed: false, stools: false, hr: {},   // your sofa or the green sofa bed; its bed out (the sofa bed by default)
              blind: "down", lp: false, trolley: "park", lid: false, barflap: false, ctop: false, sdraw: false, scopen: false };   // the step drawers out   // the blind (a suggestion) down or rolled up; a record lifted out of the vinyl stand; the trolley parked or at the table   // what's beside the compact cabinet   // a drag circles round a spot or looks round from where you stand; the move buttons on the room   // the compact cabinet (the plan) or the sliding one; the table door open with the table folded   // the fold-down seat at the stair end (an option): "off", "up" (folded) or "down"   // the chair cupboard beside the table (doors shut); "open", "hooks" or "away" (the garage)
DEF.lamp = R.LAMP_DEFAULT || "sofa";
if (R.FIRM) { DEF.sugg = Object.fromEntries(R.FIRM.sugg.map(k => [k, true])); DEF.svar = Object.assign({}, R.FIRM.svar);   // the room opens on the client's plan (geometry.FIRM); every other choice is an option to look at
  DEF.beside = R.FIRM.beside; DEF.cabw = R.FIRM.cabw; DEF.decor = Object.assign({}, DEF.decor, R.FIRM.decor);
  DEF.ideas = Object.fromEntries((R.FIRM.ideas || []).map(k => [k, true])); }
/* N99: the stair curtain up by default, drawn back so the stairs stay open */
if (R.STAIR_CURTAIN) { DEF.sugg.stairscurtain = true; DEF.scopen = true; }
/* N890, the client 29 Dec: "i want my version of the house plan to be what appears for everyone": her V7.14 link's living room */
const MINE29 = { paint: "card_room", sofa: "grey", scene: "film", lv: { strip: 10, uprights: 15, bias: 0, bar1: 60, bar2: 10, lamp: 60, accent: 35 } };
Object.assign(DEF, MINE29);   // the C-table is in the plan   // the window corner holds the plant stand or the record shelf   // the table by the stairs by default; the laser off
const KEY = "mw18-3d";
const S = Object.assign({}, DEF, store.get(KEY, {}));
S.hgarden = true; S.hstreet = false;   // N310, the client 27 Nov: "remove neighbours by default but ensure my fences, driveway and walkways still exist unless i choose to remove them"; N181 (13 Nov): every open starts so (a saved choice doesn't come back)
if (!S.open147) { S.curtains = false; S.blinds = false; S.open147 = true; }   // the client: "pull blinds up and open curtains in all rooms": once, whatever was saved
if (!S.v45) {   // client: "stipple ceiling as default and cosy lighting": once, a saved room moves to them; your own choices stay after
  S.v45 = 1; S.scene = "cosy"; S.tod = "evening"; S.lv = null; S.decor = Object.assign({}, S.decor, { ceiling: "stipple" });
}
if (!S.v46) {   // client: "default view could balance lighting throughout the room using all fixtures": once, a saved room moves to Evening
  S.v46 = 1; S.scene = "evening"; S.lv = null; S.master = 100; }
if (!S.v51) {   // client: their phone plan is the main plan, "Switch to the pale mint": once, a saved room moves to it
  S.v51 = 1; S.paint = "mint"; S.walls = {}; S.ceil = DEF.ceil; S.skirt = "match"; S.ideas = Object.assign({}, S.ideas, DEF.ideas); }
if (!S.v525) {   // N370, the client 2 Dec: "the ceilings should be white unless I change them via the menu": once, the old default (the walls' colour) goes white; a colour picked stays
  S.v525 = 1; if (S.ceil === "match") S.ceil = DEF.ceil; }
if (!S.v314) {  // client: "It's now definite I also want the plant shelf on the chimney breast and records on the left of the living room window": once, a saved room moves to it
  S.v314 = 1; S.plants = DEF.plants; for (const k of ["plants", "records"]) if (S.layout && S.layout[k]) delete S.layout[k]; if (S.sugg) S.sugg.alcoveshelves = false; }
if (!S.v373 && R.SOFABED && R.SOFABED.default) {   // client: "make the new green version the main version showing in the room": once, a saved room moves to it
  S.v373 = 1; S.sofa = "bed"; S.sbed = false; }
if (!S.v374) {   // client: "remove the c table over the end": once, a saved room takes it away (it's an idea to switch on again)
  S.v374 = 1; S.ideas = Object.assign({}, S.ideas, { ctable: false }); if (S.layout && S.layout.ctable) delete S.layout.ctable;
  S.sugg = Object.assign({}, S.sugg, { recordtable: false, liftcoffee: true }); S.svar = Object.assign({}, S.svar, { liftcoffee: "oak" }); }   // and "I want the storage coffee table fit into the room by default": the lift-top in the record table's place
if (!S.scback && R.STAIR_CURTAIN) {   // N99: once, a saved room gets the stair curtain back, drawn open
  S.scback = 1; S.sugg = Object.assign({}, S.sugg, { stairscurtain: true }); S.scopen = true; }
if (!S.v50) {   // client: "make the natural default light a bit cosier and less overly light washed": once, a saved room moves to the new Evening
  S.v50 = 1; S.scene = "evening"; S.lv = null; S.master = 100; S.warm = DEF.warm; }

S.col = Object.assign({}, DEF.col, S.col || {});
if (!S.ideas || typeof S.ideas !== "object") S.ideas = {};
if (!S.sugg || typeof S.sugg !== "object") S.sugg = {};
if (!S.svar || typeof S.svar !== "object" || Array.isArray(S.svar)) S.svar = {};   // each suggestion's version (its first by default)
S.decor = Object.assign({}, DEF.decor, (S.decor && typeof S.decor === "object") ? S.decor : {});
if (!Number.isFinite(S.nowp)) S.nowp = 0;   // the LP facing out on the ledge
if (SMALL && !S.hdback) {   // N993: once, a phone put in Fast by a lost graphics context (saved as if picked) opens in HD again
  S.hdback = 1; if (S.quality === "fast" && store.get("r3d-errors", []).some(e => e && e.kind === "context")) S.picked = false; }
if (!S.picked) S.quality = "fast";   // every device starts in Fast; HD follows if its first frames are quick (autoQuality)
if (!S.layout || typeof S.layout !== "object" || Array.isArray(S.layout)) S.layout = {};
if (!Array.isArray(S.added)) S.added = [];
if (!(S.plants in R.PLANT_LAYOUTS)) S.plants = DEF.plants;
S.edit = false;
if (!S.seen21) { S.view = "room"; S.seen21 = true; }   // everyone starts once on the new whole-room view
if (!/[?&]room\b/.test(location.search) && !/^#look-/.test(location.hash)) S.view = "house";   // the page opens on the house (?room opens the living room; a #look- link its look)
if (S.dining === "eight") S.dining = "six";                              // the cabinet seats six (once eight)
if (!(S.paint in R.PAINTS) && S.paint !== "custom") S.paint = DEF.paint;
/* each wall a named surface; S.walls holds a colour for a wall that differs ("match" or missing: the walls' paint) */
const WALLS = [["media", "Media wall"], ["breast", "Chimney breast"], ["door", "Door wall"], ["stairs", "Stairs wall"], ["window", "Window wall"], ["pc", "PC wall"]];
const WALL_NAME = Object.fromEntries(WALLS);
if (!S.walls || typeof S.walls !== "object") S.walls = {};
/* a fixture turns as a whole (S.fix[id], degrees); each head (S.head["bar1:0"]) its own on/off, level, colour and aim. A turn
   rebuilds the fixture with as many lights: no new shaders (v35) */
if (!S.fix || typeof S.fix !== "object" || Array.isArray(S.fix)) S.fix = {};
if (!S.head || typeof S.head !== "object" || Array.isArray(S.head)) S.head = {};
const FIX_NAME = { bar1: "Spot bar 1, over the sofa", bar2: "Spot bar 2, over the table", lamp: "Your red lamp" };
const HEAD_COLS = [[null, "Its own colour"], ["#ffe2b8", "Warm white"], ["#f2f5ff", "Cool white"], ["#ffb35c", "Amber"], ["#ff7fb6", "Pink"], ["#7fd6ff", "Blue"], ["#8cf09a", "Green"]];
const fixDeg = id => +(S.fix[id] || 0);
const headOf = k => S.head[k] || {};
const fixKey = id => JSON.stringify([fixDeg(id), Object.entries(S.head).filter(([k]) => k.startsWith(id + ":")).map(([k, h]) => [k, h.yaw || 0, h.tilt || 0])]);
function aimDir(dir, rad, h) {          // a head's aim (world): its plan aim, turned with its fixture, then its own turn and tilt
  const Y = new THREE.Vector3(0, 1, 0), d = dir.clone().applyAxisAngle(Y, rad);
  if (h.yaw) d.applyAxisAngle(Y, h.yaw * Math.PI / 180);
  if (h.tilt) { const ax = new THREE.Vector3().crossVectors(d, Y); if (ax.lengthSq() > 1e-6) d.applyAxisAngle(ax.normalize(), h.tilt * Math.PI / 180); }
  if (d.y > -0.05) d.y = -0.05;          // a head can aim level, not at the ceiling
  return d.normalize();
}
function setWall(id, v) {        // a paint's key, a colour, or "match"; the walls' own paint counts as "match"
  const h = v === "match" ? null : R.PAINTS[v] ? R.PAINTS[v].hex : v;
  if (h && /^#[0-9a-f]{6}$/i.test(h) && h.toLowerCase() !== paintHex().toLowerCase()) S.walls[id] = h; else delete S.walls[id];
}

/* ---------------------------------------------------------------- the lighting presets (scenes.py): v25, three presets; dinner a
   rule (the table open lifts bar 2), daytime a switch (S.tod). Old saved choices map across once. */
const SCENES = JSON.parse(document.getElementById("scenes-data").textContent);
const LIGHT_RULES = JSON.parse((document.getElementById("lightrules-data") || {}).textContent || '{"boost":{"bar2_min":45,"bar2_max":55,"bar1_max":15,"strip_max":40,"bias":0},"old":{}}');
const OLD_SCENE = LIGHT_RULES.old || {};
function oldScene(o) {               // an old scene key in o (saved state, a link, a still) becomes a preset, with daytime as a switch
  if (o.scene && !(o.scene in SCENES) && o.scene in OLD_SCENE) { if (o.scene === "day") o.tod = "day"; o.scene = OLD_SCENE[o.scene]; if (o === S) S.lv = null; }
  return o;
}
oldScene(S);
if (!(S.scene in SCENES)) S.scene = DEF.scene;
if (S.tod !== "day") S.tod = "evening";
const LAYERS = ["strip", "uprights", "bias", "bar1", "bar2", "lamp", "accent"];   // accent, the glass case, the bar, the PC and the like
if (!S.v890) {   // N890: once, a device still on the old defaults (pale mint, the green sofa bed, Evening as it came) moves to hers; its own picks stay
  S.v890 = 1; if (S.paint === "mint") S.paint = MINE29.paint; if (S.sofa === "bed") S.sofa = MINE29.sofa;
  if (S.scene === "evening" && (!S.lv || LAYERS.every(k => (S.lv[k] ?? 0) === (SCENES.evening.levels[k] ?? 0))) && S.master === 100) S.scene = "film", S.lv = Object.assign({}, MINE29.lv); }
if (S.lv === DEF.lv) S.lv = Object.assign({}, MINE29.lv);   // her levels, its own copy
if (!S.lv) S.lv = Object.assign({}, SCENES[S.scene].levels);
if (S.lv.accent === undefined) S.lv.accent = SCENES[S.scene].levels.accent ?? 70;      // a room saved before Accents
const tableOpen = () => S.dining && S.dining !== "folded";
function lvl(k) {                     // a layer's level: the slider, the table rule when the flip-top is open, then the master slider
  let v = S.lv[k] ?? 0;
  if (tableOpen()) { const B = LIGHT_RULES.boost; if (k === "bar2") v = Math.min(Math.max(v, B.bar2_min), B.bar2_max ?? 100); else if (k === "strip") v = Math.min(v, B.strip_max ?? 100); else if (k === "bar1") v = Math.min(v, B.bar1_max); else if (k === "bias") v = B.bias; }
  return Math.max(0, Math.min(100, v * S.master / 100));
}

