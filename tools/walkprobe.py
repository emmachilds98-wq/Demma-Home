"""Walk check_site's WALK route on a phone path (HD, pooled lights) by evening; log every house light slot that jumps (moves or
changes brightness at once) after a step, and whether it was in view.   python3 walkprobe.py [site] [phone|pcfast]"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
SITE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "_site").resolve()
MODE = sys.argv[2] if len(sys.argv) > 2 else "phone"
sys.path.insert(0, str(ROOT / "media-wall/src")); sys.path.insert(0, str(ROOT / "tools"))
import pw, localcdn, check_site
httpd = localcdn.serve(SITE)
PROBE = r"""async () => { const D = R3D._dbg, T = D.THREE, sl = ms => new Promise(r => setTimeout(r, ms)), seen = [], ev = [];
  const L = []; D.scene.traverse(o => { if (o.isLight && o.userData.houseLight) L.push(o); });
  const snap = () => L.map(l => [l.position.x, l.position.y, l.position.z, l.intensity, l.color.getHex()]);
  const inView = (p, reach) => { const v = L[0].position.clone().set(p[0], p[1], p[2]); if (D.camera.position.distanceTo(v) > 6) return false;
    v.project(D.camera); return v.z < 1 && Math.abs(v.x) < 1.6 && Math.abs(v.y) < 1.6; };
  let prev = snap(), t = 0; const FR = { lit: 0, big: 0, n: 0, on: true }; let pf = snap();
  const fr1 = () => { const now = snap(); now.forEach((s, k) => { const o = pf[k], mv = Math.hypot(s[0] - o[0], s[1] - o[1], s[2] - o[2]) > 0.05, m = Math.max(s[3], o[3]);
      if (mv && Math.min(s[3], o[3]) > 0.02 * m && m > 0) FR.lit++; if (m > 0 && Math.abs(s[3] - o[3]) > 0.5 * m) FR.big++; }); pf = now; FR.n++; if (FR.on) requestAnimationFrame(fr1); };
  requestAnimationFrame(fr1);
  const check = () => { const now = snap(); now.forEach((s, k) => { const o = prev[k]; const moved = Math.hypot(s[0] - o[0], s[1] - o[1], s[2] - o[2]) > 0.05, dI = Math.abs(s[3] - o[3]), rel = dI / Math.max(1e-3, Math.max(s[3], o[3]));
      if (moved || rel > 0.25 || (s[4] !== o[4] && Math.max(s[3], o[3]) > 0)) { const vis = (o[3] > 0 && inView(o, L[k].distance)) || (s[3] > 0 && inView(s, L[k].distance));
        ev.push({ t, view: D.S.view, slot: k, moved, from: +o[3].toFixed(2), to: +s[3].toFixed(2), vis, at: [Math.round(-D.camera.position.x * 100), Math.round(D.camera.position.z * 100)] }); } }); prev = now; };
  const at = () => { const c = D.camera.position; return [-c.x * 100, c.z * 100]; };
  const go = async (x, z, n, done) => { for (let i = 0; i < n && !done(); i++) { const c = D.camera.position, dx = -x / 100 - c.x, dz = z / 100 - c.z, l = Math.hypot(dx, dz) || 1;
    D.controls.target.set(c.x + dx / l, c.y - 0.05, c.z + dz / l); D.controls.update(); D.walkMove(0, 1, 0, 0.1); t++; await sl(60); check(); if (seen[seen.length - 1] !== D.S.view) seen.push(D.S.view); if (i % 4 == 3) await sl(160); } };
  const settle = async () => { await sl(300); for (let i = 0; i < 150 && D.flying; i++) await sl(200); await sl(300); };
  if (window.DemmaTools && DemmaTools.isOpen()) DemmaTools.close();
  R3D.set({ view: "hall", tod: "evening" }); await settle(); document.querySelector('[data-rmode="stand"]').click(); await settle(); prev = snap();
  await go(339, -100, 60, () => at()[1] < -60); await go(400, -66, 20, () => at()[0] > 396); await go(437, -66, 15, () => at()[0] > 432);
  await go(437, 600, 40, () => D.WALK.feet > 255 && at()[1] > 215);
  await go(437, 205, 10, () => at()[1] < 207); await go(300, 60, 15, () => false); await sl(400);
  await go(437, 230, 15, () => at()[1] > 226);
  await go(330, 230, 12, () => at()[0] < 340); await go(437, 230, 12, () => at()[0] > 432); await go(437, -300, 40, () => at()[1] < -70);
  await go(339, -70, 20, () => at()[0] < 344); await go(339, 400, 40, () => at()[1] > 150);
  await go(445, 320, 30, () => false); await go(450, 250, 20, () => false);
  await go(430, 320, 30, () => at()[1] > 315); await go(430, -90, 160, () => D.WALK.feet < -250);
  await go(430, 330, 160, () => D.WALK.feet > -5 && at()[1] > 300);
  FR.on = false; return { n: L.length, seen, ev, q: D.S.quality, FR }; }"""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = pw.launch(p, pw.GL)
    phone = MODE == "phone"
    ctx = b.new_context(viewport={"width": 393, "height": 852} if phone else {"width": 1280, "height": 800}, device_scale_factor=1, is_mobile=phone, has_touch=phone, service_workers="block")
    ctx.add_init_script(check_site.PERF_INIT % (json.dumps("Apple GPU" if phone else None), "true" if phone else "false"))
    pg = ctx.new_page(); pg.set_default_timeout(900000); localcdn.route(pg)
    pg.on("pageerror", lambda e: print("pageerror:", e))
    pg.goto(f"http://127.0.0.1:{httpd.server_address[1]}/index.html" + ("?hd" if phone else "?fast"))
    pg.wait_for_function("window.R3D && window.R3D.ready", timeout=600000); pg.wait_for_timeout(3000)
    r = pg.evaluate(PROBE)
    vis = [e for e in r["ev"] if e["vis"]]
    print("per frame:", r["FR"])
    print(MODE, r["q"], "lights", r["n"], "seen", r["seen"], "jumps", len(r["ev"]), "in view", len(vis))
    for e in vis[:60]: print(json.dumps(e))
    b.close()
httpd.shutdown()
