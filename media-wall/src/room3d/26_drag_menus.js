
/* N481 (Emma, 18 Dec: "make menus draggable across the screen so i can use it while seeing what im doing"): on a computer or a wide
   tablet (900 px up) the dock's panel, a piece's card and a sticker's card drag by their top (the 56 px under the edge, not its
   buttons). Each stays where it was put, this visit and the next (localStorage); a double-click on its top puts it back. A card that's
   been put somewhere loses its arrow and no longer follows its piece. A phone keeps its sheets. Functions, not consts: 15 and 16 call
   menuPut before this part has run. */
var menuPos = null;
function menuAll() {
  if (!menuPos) { try { menuPos = JSON.parse(localStorage.getItem("demma-v1:menupos") || "{}") || {}; } catch (e) { menuPos = {}; } }
  return menuPos;
}
function menuSave() { try { localStorage.setItem("demma-v1:menupos", JSON.stringify(menuAll())); } catch (e) { /* private mode */ } }
function menuOn() { return matchMedia("(min-width: 900px)").matches; }
function menuFixed(el) { return getComputedStyle(el).position === "fixed"; }
function menuPar(el) {
  return menuFixed(el) ? { left: 0, top: 0, width: innerWidth, height: innerHeight } : (el.offsetParent || document.body).getBoundingClientRect();
}
function menuSet(el, x, y) {   // x, y from its parent's corner; at least 120 px of it and its top kept on screen
  const p = menuPar(el), w = el.offsetWidth || 300;
  x = Math.round(Math.max(120 - w, Math.min(p.width - 120, x))); y = Math.round(Math.max(8, Math.min(p.height - 56, y)));
  el.style.left = x + "px"; el.style.top = y + "px";
  if (menuFixed(el)) { el.style.right = "auto"; el.style.bottom = "auto"; el.style.transform = "none"; }
  el.classList.add("pinned"); el.classList.remove("beside", "onright", "above");
  return [x, y];
}
function menuFree(el) {
  if (!el.classList.contains("pinned")) return;
  el.classList.remove("pinned");
  if (el.id === "r3d-panel") ["left", "top", "right", "bottom", "transform"].forEach(k => el.style.removeProperty(k));
}
function menuPut(el) {   // true: it was put somewhere, so it's placed there and not by its piece
  const at = el && menuAll()[el.id];
  if (!at || !menuOn()) { if (el) menuFree(el); return false; }
  menuSet(el, at[0], at[1]); return true;
}
function menuBack(el) {
  delete menuAll()[el.id]; menuSave(); menuFree(el);
  if (el.id === "r3d-act" && GS.actId) placeAct();
  if (el.id === "r3d-pop" && popId && stickEls[popId]) placePop(stickEls[popId]);
}
{
  const SEL = "#r3d-panel, #r3d-act, #r3d-pop", BTN = "button, a, input, select, textarea, summary, label, .chip, [role=slider], [contenteditable]";
  const top = e => {   // the press's menu, when it's on its top and not on a button
    if (!menuOn() || !e.target.closest) return null;
    const el = e.target.closest(SEL); if (!el || el.hidden || e.target.closest(BTN)) return null;
    return e.clientY - el.getBoundingClientRect().top <= 56 ? el : null;
  };
  addEventListener("pointerdown", e => {
    if (e.button !== 0) return; const el = top(e); if (!el) return;
    e.preventDefault(); e.stopPropagation();   // before the 3D's own capture listeners: no orbit, no pick under it
    const p = menuPar(el), r = el.getBoundingClientRect(), sx = e.clientX, sy = e.clientY, x0 = r.left - p.left, y0 = r.top - p.top;
    let moved = false;
    const mv = ev => { const dx = ev.clientX - sx, dy = ev.clientY - sy; if (!moved && Math.hypot(dx, dy) < 4) return;
      if (!moved) { moved = true; document.body.classList.add("r3d-dragging"); }
      menuAll()[el.id] = menuSet(el, x0 + dx, y0 + dy); };
    const up = () => { removeEventListener("pointermove", mv, true); removeEventListener("pointerup", up, true); removeEventListener("pointercancel", up, true);
      document.body.classList.remove("r3d-dragging"); if (moved) menuSave(); };
    addEventListener("pointermove", mv, true); addEventListener("pointerup", up, true); addEventListener("pointercancel", up, true);
  }, true);
  addEventListener("dblclick", e => { const el = top(e); if (el) { e.preventDefault(); e.stopPropagation(); menuBack(el); } }, true);
  const panel = document.getElementById("r3d-panel");
  if (panel) { new MutationObserver(() => { if (!panel.hidden) menuPut(panel); }).observe(panel, { attributes: true, attributeFilter: ["hidden"] }); menuPut(panel); }
  addEventListener("resize", () => { if (panel && !panel.hidden) menuPut(panel); });
  document.querySelectorAll("#r3d-panel .r3d-dpanel > h2, #r3d-act-h, #r3d-pop-h").forEach(h => { h.title = "Drag to move · double-click to put back"; });
}
