/* N422, Emma 18 Dec: "make menus draggable across the screen so i can use it while seeing what im doing": a card, a place's card or the
   tools panel moves by its heading (phone and PC), stays on screen, and is back in place when it closes */
(() => {
  const mk = (el, grip) => { if (!el) return; let st = null, dx = 0, dy = 0;
    const put = () => { el.style.translate = dx || dy ? `${dx}px ${dy}px` : ""; el.classList.toggle("dragged", !!(dx || dy)); };
    el.addEventListener("pointerdown", e => { const h = e.target.closest(grip); if (!h || e.button || e.target.closest("button, a, input, select")) return;
      st = { x: e.clientX, y: e.clientY, dx, dy, id: e.pointerId, r: el.getBoundingClientRect() }; if (h.setPointerCapture) h.setPointerCapture(e.pointerId); e.preventDefault(); });
    el.addEventListener("pointermove", e => { if (!st || e.pointerId !== st.id) return; const r = st.r;
      const mx = Math.max(8 - r.left, Math.min(innerWidth - 8 - r.right, e.clientX - st.x)), my = Math.max(8 - r.top, Math.min(innerHeight - 8 - r.bottom, e.clientY - st.y));
      dx = st.dx + mx; dy = st.dy + my; put(); });
    const end = e => { if (st && e.pointerId === st.id) st = null; };
    el.addEventListener("pointerup", end); el.addEventListener("pointercancel", end);
    new MutationObserver(() => { if (el.hidden) { dx = dy = 0; put(); } }).observe(el, { attributes: true, attributeFilter: ["hidden"] }); };
  mk(document.getElementById("r3d-act"), "#r3d-act-h"); mk(document.getElementById("r3d-pop"), "#r3d-pop-h"); mk(document.getElementById("r3d-panel"), "h2");
})();
