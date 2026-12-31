"""v14: the 3D room's piece of the plan page: its controls, its data and its script (room3d.js), plus a standalone copy for
the headless stills (shot3d.py). Three.js comes from jsDelivr, pinned."""
import html, json, pathlib
import room3d_src
import scenes, ideas
import render as R
import geometry as G

HERE = pathlib.Path(__file__).parent
THREE = "https://cdn.jsdelivr.net/npm/three@0.187.0/"
IMPORTMAP = ('<script type="importmap">' + json.dumps({"imports": {"three": THREE + "build/three.module.js",
                                                                   "three/addons/": THREE + "examples/jsm/"}}) + "</script>")

VIEWS = [("room", "The whole room"), ("house", "The whole house"), ("kitchen", "The kitchen"), ("office", "The office"), ("bed2", "Music room"), ("master", "Master bedroom"), ("bath", "Bathroom"), ("windowwall", "Out of the window"), ("window", "From the window"), ("wall", "The media wall"), ("sofa", "From the sofa"), ("door", "From the door"),
         ("stairs", "From the stairs"), ("dining", "The dining cabinet"), ("chairs", "Where the chairs live"), ("sit", "Sitting at the table"),
         ("beside", "Beside the cabinet"), ("breast", "The chimney breast"), ("corner", "Left of the window"),
         ("pc", "The PC side wall"), ("plan", "Bird’s eye"), ("doll", "Dolls’ house")]   # the whole room first; v31: sitting down, beside the cabinet

CSS = """
/* v25 (Demma, option 1c): the room is the home screen, full screen; one Tools pill holds every control; numbered stickers sit on
   the room. Tokens come from build_viewer's STYLE (with fallbacks here, for the standalone page the stills use). */
.r3d { --cream: #fbf6ec; --ink: #2b2638; --mut: #645d73; --soft: #f1ebde; --shade: 0 14px 34px -12px #000a;
  --spring: cubic-bezier(.3,1.6,.5,1); font-family: Figtree, system-ui, sans-serif; }
.r3d-stage { position: fixed; inset: 0; height: 100vh; height: 100dvh; background: var(--page); overflow: hidden; z-index: 0; }
.r3d-stage canvas { display: block; width: 100%; height: 100%; touch-action: none; -webkit-touch-callout: none; -webkit-user-select: none; user-select: none; cursor: grab; outline: none; }
html body .r3d .r3d-stage canvas:focus-visible { outline: 3px solid var(--oak); outline-offset: -3px; box-shadow: none; }   /* V2.97 (N42): the 3D's ring inside its edge (it fills the screen) */
.r3d-stage canvas:active { cursor: grabbing; }
.r3d-msg { position: absolute; inset: 0; display: grid; place-items: center; padding: 24px; text-align: center; color: #f4efe6; font-size: var(--fs-m); text-shadow: 0 1px 4px #000; }
.r3d-msg a { color: oklch(0.9 0.08 70); }
.r3d-msg[hidden] { display: none; }
.r3d-poster { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: .75; pointer-events: none; }
.r3d.ready .r3d-poster, .r3d-poster:not([src]) { display: none; }
.sr-only { position: absolute !important; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
.ms { font-family: "Material Symbols Rounded"; font-weight: normal; font-style: normal; font-size: var(--fs-xxl); line-height: 1; display: inline-block;
  font-variation-settings: "FILL" 1, "wght" 500; -webkit-font-smoothing: antialiased; text-transform: none; letter-spacing: 0; white-space: nowrap; direction: ltr; }
/* the stickers on the room and the popover under the one you tap */
.r3d-stickers { position: absolute; inset: 0; pointer-events: none; }
.stk { position: absolute; left: 0; top: 0; transform: translate(-50%, -50%) rotate(var(--tilt, -2deg)); pointer-events: auto; display: inline-flex; align-items: center; gap: 8px;
  border: 0; border-radius: var(--r-pill); padding: 6px 14px 6px 6px; background: oklch(0.92 0.06 var(--h)); color: var(--ink); font: 600 14px Fredoka, system-ui, sans-serif;
  box-shadow: var(--shade); cursor: pointer; transition: opacity .25s, transform .3s var(--spring); min-height: 44px; white-space: nowrap; }   /* V3.56: one line, near an edge too */
.stk b { display: grid; place-items: center; width: 30px; height: 30px; border-radius: 50%; background: oklch(0.8 0.11 var(--h)); font-weight: 600; }
.stk:hover, .stk[aria-expanded=true] { transform: translate(-50%, -50%) rotate(0deg) scale(1.06); }
.stk.behind { opacity: .35; }
.stk[hidden] { display: none; }
.r3d.editing .r3d-stickers, .r3d.nogl .r3d-stickers { display: none; }
/* V2.43: the welcome, over the whole house on arriving (19_controls.js welcome); V2.66 (N19): once on a device, a title, three icons of
   two words, two buttons */
.r3d-welcome { position: absolute; left: 50%; bottom: 104px; transform: translateX(-50%); width: min(360px, calc(100% - 32px)); box-sizing: border-box; background: var(--cream); color: var(--ink); border-radius: var(--r-xl); padding: 20px 20px 18px; box-shadow: var(--shade); z-index: 8; text-align: center; }
.r3d-welcome[hidden] { display: none; }
.r3d-welcome h2 { margin: 0 0 14px; font: 600 24px/1.15 Fredoka, system-ui, sans-serif; }
.r3d-welcome ol { list-style: none; margin: 0 0 18px; padding: 0; display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
.r3d-welcome li { display: grid; justify-items: center; gap: 6px; font: 600 13.5px/1.2 Figtree, system-ui, sans-serif; }
.r3d-welcome li > .ms { width: 42px; height: 42px; border-radius: 50%; display: grid; place-items: center; font-size: var(--fs-xxl); color: var(--ink); }
.r3d-welcome li:nth-child(1) > .ms { background: var(--peach); } .r3d-welcome li:nth-child(2) > .ms { background: var(--mint); } .r3d-welcome li:nth-child(3) > .ms { background: var(--lilac); }
.r3d-wbtns { display: flex; gap: 8px; }
.r3d-wbtns button { flex: 1; justify-content: center; font: 600 15px Figtree, system-ui, sans-serif; border: 0; border-radius: var(--r-pill); padding: 11px 14px; cursor: pointer; background: var(--chip); color: var(--ink); display: inline-flex; align-items: center; gap: 8px; }
.r3d-wbtns .primary { background: var(--ink); color: var(--cream); }
.r3d-wbtns button:focus-visible { outline: 3px solid var(--oak); outline-offset: 2px; }
.r3d.welcoming .r3d-mini, .r3d.welcoming .r3d-floors { opacity: 0.35; } .r3d.welcoming .r3d-peg { visibility: hidden; }
@media (max-width: 560px) { .r3d-welcome { bottom: 96px; } }
.r3d-pop { position: absolute; width: 290px; background: var(--cream); color: var(--ink); border-radius: var(--r-l); padding: 16px 16px 14px; box-shadow: var(--shade); z-index: 6; }
.r3d-pop[hidden] { display: none; }
.r3d-pop::before { content: ""; position: absolute; top: -7px; left: var(--ax, 50%); width: 16px; height: 16px; background: var(--cream); transform: translateX(-50%) rotate(45deg); border-radius: 3px; }
.r3d-pop h3 { margin: 0 34px 8px 0; font: 600 19px Fredoka, system-ui, sans-serif; }
.r3d-pop .facts { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 12px; padding: 0; list-style: none; }
.r3d-pop .facts li { background: oklch(0.92 0.06 var(--h)); border-radius: var(--r-pill); padding: 5px 11px; font-size: var(--fs-s); font-weight: 600; }
.r3d-pcs { list-style: none; margin: 0 0 12px; padding: 0; display: grid; gap: 6px; }
.r3d-pcs button { width: 100%; display: grid; grid-template-columns: minmax(0, 1fr) auto 20px; gap: 8px; align-items: center; min-height: 44px; padding: 6px 8px 6px 14px; border: 0; border-radius: var(--r-s); background: oklch(0.95 0.04 var(--h)); color: var(--ink); font: 600 14.5px Figtree, system-ui, sans-serif; text-align: left; cursor: pointer; }
.r3d-pcs small { font-weight: 500; color: var(--mut); white-space: nowrap; }
.r3d-pcs .ms { font-size: var(--fs-xl); }
.r3d-pop .acts { display: flex; gap: 8px; }
.r3d-pop .acts button { flex: 1; min-height: 44px; border: 0; border-radius: var(--r-pill); font: 600 14px Fredoka, system-ui, sans-serif; cursor: pointer; background: var(--soft); color: var(--ink); }
.r3d-pop .acts button.go { background: oklch(0.8 0.11 var(--h)); }
.r3d-pop .x { position: absolute; top: 10px; right: 10px; width: 36px; height: 36px; border: 0; border-radius: 50%; background: var(--soft); color: var(--ink); cursor: pointer; display: grid; place-items: center; }
/* v30: the card for an item you tap in the room: what it is, how it is now, and its controls */
.r3d-act { width: 300px; --h: 50; }
.r3d-act .st { margin: -2px 34px 12px 0; font-size: var(--fs-s); color: var(--mut); }
.r3d-act .acts { flex-wrap: wrap; }
.r3d-act .acts button { flex: 1 1 calc(50% - 4px); padding: 0 12px; }
.r3d-act .acts button[aria-pressed=true] { background: var(--ink); color: var(--cream); }
.r3d-act .acts { max-height: min(56vh, 420px); overflow-y: auto; }
.r3d-act .acts button.sm { flex: 1 1 calc(33.3% - 6px); }
.r3d-act .acts button.q { flex: 0 0 48px; padding: 0; font-size: var(--fs-xl); }
.r3d-actsep { flex: 1 1 100%; margin: 6px 0 -2px; font-size: var(--fs-xs); font-weight: 600; letter-spacing: .04em; text-transform: uppercase; color: var(--mut); }
.r3d-act.above::before { top: auto; bottom: -7px; } .r3d-act.docked::before { display: none; }
.r3d-act.beside::before { top: var(--ay, 50%); left: auto; right: -7px; transform: translateY(-50%) rotate(45deg); }   /* V3.88 (N146): beside the piece, its arrow at it */
.r3d-act.beside.onright::before { right: auto; left: -7px; }
/* N801: the house menu (27_house_menu.js): the cards' box with a tab a room, then the room's five things; it scrolls under its head */
.r3d-act.hm { width: 376px; box-sizing: border-box; padding: 0 16px 14px; overflow-y: auto; scrollbar-width: thin; } .r3d-act.hm > .x, .r3d-act.hm::before { display: none; }
.r3d-act.hm > .grab { margin-top: 0; }
.hm-head { box-sizing: border-box; position: sticky; top: 0; z-index: 3; margin: 0 -16px 10px; padding: 12px 16px 10px; background: var(--cream); box-shadow: 0 1px 0 #0000000f; }
.hm-tabs { display: flex; align-items: flex-start; gap: 6px; padding-right: 44px; } .hm-head .x { top: 12px; right: 12px; }
.hm-row { display: flex; gap: 4px; min-width: 0; overflow-x: auto; scrollbar-width: none; -webkit-overflow-scrolling: touch; mask-image: linear-gradient(90deg, #0000 0, #000 12px calc(100% - 20px), #0000); padding: 0 12px 0 6px; }
.hm-row::-webkit-scrollbar { display: none; } .hm-fl { display: none; }
.hm-row button, .hm-all { flex: none; min-height: 36px; padding: 0 13px; border: 0; border-radius: var(--r-pill); background: none; color: var(--ink); font: 600 14px Fredoka, system-ui, sans-serif; white-space: nowrap; cursor: pointer; }
.hm-all { width: 36px; padding: 0; background: var(--soft); display: grid; place-items: center; } .hm-all .ms { font-size: 20px; }
.hm-row button:hover { background: var(--soft); } .hm-row button[aria-pressed=true], .hm-all[aria-expanded=true] { background: var(--ink); color: var(--cream); }
.hm-head.all .hm-row { flex-wrap: wrap; overflow: visible; mask-image: none; padding: 0; gap: 6px; }
.hm-head.all .hm-row button:not([aria-pressed=true]) { background: var(--soft); }
.hm-head.all .hm-fl { display: block; flex: 1 0 100%; margin: 6px 0 -1px 2px; font: 600 12px Figtree, system-ui, sans-serif; color: var(--mut); } .hm-head.all .hm-fl:first-child { display: none; }
.hm-head.all .hm-all { position: absolute; } .hm-head.all .hm-row button:first-of-type { margin-left: 42px; } .hm-head.all .hm-tabs { padding-right: 0; } #r3d-hm-liv .r3d-dpanel > h2 { display: none; }
.hm-secs { display: flex; margin-top: 10px; padding: 3px; border-radius: var(--r-pill); background: var(--soft); }
.hm-secs button { flex: 1 1 auto; min-height: 34px; padding: 0 6px; border: 0; border-radius: var(--r-pill); background: none; color: var(--mut); font: 600 13.5px Figtree, system-ui, sans-serif; cursor: pointer; }
.hm-secs button[aria-pressed=true] { background: #fff; color: var(--ink); box-shadow: 0 1px 3px #0002; }
.hm-secs b { display: inline-block; min-width: 18px; margin-left: 5px; padding: 0 5px; box-sizing: border-box; border-radius: 9px; background: oklch(0.8 0.11 50); color: var(--ink); font-size: 11.5px; line-height: 18px; }
.hm-back { display: inline-flex; align-items: center; gap: 2px; min-height: 32px; margin: 0 0 2px -8px; padding: 0 10px 0 4px; border: 0; border-radius: var(--r-pill); background: none; color: var(--mut); font: 600 14px Figtree, system-ui, sans-serif; cursor: pointer; } .hm-back .ms { font-size: 20px; }
.r3d-act.hm:not(.sub) > h3 { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
.r3d-act.hm > .st { margin-right: 0; } .r3d-act.hm > .st:empty { display: none; }
.hm-parts { margin-top: 8px; } .hm-parts[hidden] { display: none; } .r3d-act.hm .r3d-finlab { font: 600 15px Fredoka, system-ui, sans-serif; color: var(--ink); margin-top: 6px; }
.dg-l { gap: 16px; } .dg-p { display: grid; gap: 6px; } .dg-p h4 { display: flex; align-items: center; gap: 7px; margin: 0; font: 600 15px Fredoka, system-ui, sans-serif; } .dg-p h4 .ms { font-size: 19px; color: var(--mut); }
.dg-row { box-sizing: border-box; display: grid; grid-template-columns: 36px minmax(0, 1fr) auto 20px; gap: 10px; align-items: center; width: 100%; min-height: 52px; padding: 6px 8px 6px 8px; border: 0; border-radius: var(--r-s); background: #fff; color: var(--ink); text-align: left; cursor: pointer; }
.dg-row:hover { background: var(--soft); } .dg-row i { display: grid; place-items: center; width: 36px; height: 36px; border-radius: 50%; background: var(--c); box-shadow: inset 0 0 0 1px #00000022; } .dg-row i .ms { font-size: 19px; color: #1e1a16aa; }
.dg-row .t { font: 600 14.5px Figtree, system-ui, sans-serif; } .dg-row small { display: block; font-weight: 500; font-size: 13px; color: var(--mut); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .dg-row .go { grid-column: 4; font-size: 20px; color: var(--mut); }
.dg-step { gap: 8px; } .dg-step p { margin: 0; font-size: var(--fs-m); line-height: 1.4; color: var(--mut); }
.dg-nav { display: grid; grid-template-columns: 48px minmax(0, 1fr) 48px; gap: 8px; align-items: center; padding: 6px; border-radius: var(--r-m, 16px); background: #fff; }
.dg-arw { display: grid; place-items: center; width: 48px; height: 48px; border: 0; border-radius: 50%; background: var(--soft); color: var(--ink); cursor: pointer; } .dg-arw .ms { font-size: 26px; } .dg-arw:disabled { opacity: .4; }
.dg-now { display: grid; gap: 1px; text-align: center; } .dg-now b { font: 600 15.5px Fredoka, system-ui, sans-serif; line-height: 1.2; } .dg-now span { font-size: var(--fs-s); color: var(--mut); }
.dg-k { display: grid; } .r3d-other > summary { font: 600 14px Figtree, system-ui, sans-serif; }
.dg-k > summary, .r3d-other > summary { list-style: none; display: flex; align-items: center; gap: 8px; min-height: 44px; font: 600 15px Fredoka, system-ui, sans-serif; cursor: pointer; } .dg-k > summary small { font: 600 12px Figtree, system-ui, sans-serif; color: var(--mut); } .dg-k > .dg-row { margin-bottom: 6px; }
.dg-k > summary::after, .r3d-other > summary::after { content: "expand_more"; margin-left: auto; font: 400 22px/1 "Material Symbols Rounded"; } .dg-k[open] > summary::after, .r3d-other[open] > summary::after { transform: rotate(180deg); }
.r3d-fintray.fin-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(60px, 1fr)); gap: 10px 6px; overflow: visible; } .fin-grid .sw { width: auto; } .fin-grid .sw.hex, .fin-grid .sw.hex input { width: 100%; font-size: 16px; }
.r3d-act .acts .dg-next { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .dg-x { display: grid; place-items: center; width: 44px; background: none; } .dg-x .ms { font-size: 20px; color: var(--mut); }
.dg-ch { grid-column: 3; grid-row: 1; padding: 2px 8px; border-radius: 9px; background: oklch(0.9 0.07 50); font: 600 11.5px Figtree, system-ui, sans-serif; }
.dg-row.up { grid-template-columns: minmax(0, 1fr) auto auto; padding: 0 8px 0 0; cursor: auto; } .dg-row.up button { min-height: 44px; border: 0; cursor: pointer; color: var(--ink); } .dg-row.up .t { padding: 7px 0 7px 12px; background: none; text-align: left; }
.dg-row.up .t small { white-space: normal; } .dg-row.up .dg-ch { grid-column: 2; padding: 2px 12px; min-width: 78px; min-height: 32px; border-radius: var(--r-pill); font-size: 12.5px; background: var(--soft); } .dg-row.up .bought { background: oklch(0.9 0.07 85); } .dg-row.up .done { background: oklch(0.88 0.08 160); }
.r3d-fintray.dg-c { flex-wrap: wrap; gap: 12px 8px; } .r3d-fintray.dg-c .sw { width: 78px; align-content: start; font-size: 12.5px; } .r3d-fintray.dg-c .sw span { max-width: 78px; } .r3d-fintray.dg-c .sw i { width: 48px; height: 48px; margin: 4px 0 2px; }
.dg-c .sw small { padding: 0 7px; border-radius: 8px; background: var(--soft); color: var(--mut); font: 600 11px Figtree, system-ui, sans-serif; line-height: 16px; } .dg-c .sw:disabled { opacity: .45; }
@media (max-width: 899px) {
  .r3d-act.hm { width: auto; padding: 0 16px 14px; } .r3d-act.hm > .grab { margin-top: 8px; } .hm-head { flex: 0 0 calc(100% + 32px) !important; margin: 0 -16px 2px; padding-top: 4px; }
  .hm-head.all .hm-row button:first-of-type { margin-left: 50px; } .hm-head .x { top: 4px; width: 44px; height: 44px; } .hm-tabs { padding-right: 48px; } .hm-row button, .hm-all { min-height: 44px; font-size: 15px; } .hm-all { width: 44px; } .hm-secs { margin-top: 8px; } .hm-secs button { min-height: 44px; }
  .r3d-act.hm > .hm-back { flex: 0 0 auto; min-height: 44px; margin-bottom: -8px; } .r3d-act.hm.sub #r3d-act-h { margin: 0; } .r3d-act.hm > .st { margin: 0 !important; white-space: normal !important; }
  .dg-row.up .dg-ch { min-height: 44px; }
  .r3d-act.hm.sub .hm-tabs > :not(.x), .r3d-act.hm.sub .hm-secs, .r3d-act.hm.low:has(.r3d-fintray) .hm-tabs > :not(.x), .r3d-act.hm.low:has(.r3d-fintray) .hm-secs { display: none; }   /* N1000: one design or a colour: its own card, the menu's rows a Back away */
  .r3d-act.hm.sub > .hm-head { padding: 0; margin-bottom: -8px; background: none; box-shadow: none; } .r3d-act.sub > .hm-back { flex: 0 0 auto; min-height: 44px; } .r3d-act:not(.hm).sub #r3d-act-h { margin-top: 0; }
  .r3d-act.hm.low.sub > .hm-head, .r3d-act.hm.low.sub > .hm-back { display: none; } .r3d-act.hm.low .r3d-fintray.dg-c { flex-wrap: nowrap; }
}
.r3d-act .grab { display: none; }
.r3d canvas { transition: opacity .22s ease; } .r3d.nowfade canvas { opacity: .25; transition: opacity .15s ease; }   /* V3.90 (N151): As it is fades between */
.r3d.editing .r3d-act { display: none; }
/* V1.50: a piece's sizes on its card, a stepper each (tap a piece in the house, Change its size) */
.r3d-actfields { display: grid; gap: 6px; margin: 0 0 10px; }
.r3d-fin { display: grid; gap: 8px; margin: 0 0 10px; }
@media (max-width: 599px) { .r3d.actopen .r3d-peg { display: none; } }
.r3d-finsc { display: flex; gap: 4px; flex-wrap: wrap; }
.r3d-ixwhy { margin: 2px 0 6px; font: 500 12.5px/1.35 Figtree, system-ui, sans-serif; color: #4a463f; }
.r3d-ixwhy b { color: #2a2723; } .r3d-ixwhy span { display: block; color: #5d6b4f; }
.r3d-finlab { font: 600 12px Figtree, system-ui, sans-serif; color: #6b655c; margin-top: 2px; }
.r3d-fin > a { justify-self: start; font: 600 13px Figtree, system-ui, sans-serif; color: #2a2723; text-underline-offset: 3px; padding: 6px 0; }   /* N219: a shop's page */
.r3d-finsc button { font: 600 12.5px Figtree, system-ui, sans-serif; padding: 5px 10px; border-radius: var(--r-pill); border: 1px solid #d9d4ca; background: #fff; color: #2a2723; min-height: 30px; }
.r3d-finsc button[aria-pressed="true"] { background: #2a2723; color: #fff; border-color: #2a2723; }
.r3d-fintray { display: flex; gap: 8px; overflow-x: auto; padding: 2px 2px 6px; scrollbar-width: thin; -webkit-overflow-scrolling: touch; }
.r3d-fintray .sw { flex: 0 0 auto; display: grid; justify-items: center; gap: 3px; width: 58px; padding: 0; border: 0; background: none; font: 500 11px Figtree, system-ui, sans-serif; color: #2a2723; cursor: pointer; }
.r3d-fintray .sw i, .r3d-fintray .sw.any input { width: 40px; height: 40px; border-radius: 50%; background: var(--c); box-shadow: inset 0 0 0 1px rgba(0,0,0,.15); display: block; }
.r3d-fintray .sw[aria-pressed="true"] i { box-shadow: 0 0 0 2px #fff, 0 0 0 4px #2a2723; }
.r3d-fintray .sw i:has(.ms) { display: grid; place-items: center; } .r3d-fintray .sw i .ms { font-size: 21px; color: rgba(30,26,22,.62); }   /* N499 */
.r3d-fintray .sw span { max-width: 58px; text-align: center; line-height: 1.15; overflow-wrap: anywhere; }
.r3d-fintray .sw.any input { padding: 0; border: 0; -webkit-appearance: none; appearance: none; background: conic-gradient(#e66, #ee6, #6e6, #6ee, #66e, #e6e, #e66); cursor: pointer; }
.r3d-fintray .sw.pic i { display: grid; place-items: center; background: #efe7d8; } .r3d-fintray .sw.pic input { position: absolute; width: 1px; height: 1px; opacity: 0; }
.r3d-fintray .sw.hex { width: 88px; } .r3d-fintray .sw.hex input { box-sizing: border-box; width: 88px; height: 40px; padding: 0 8px; border: 1px solid #d9d4ca; border-radius: var(--r-pill); background: #fff; color: #2a2723; font: 500 16px Figtree, system-ui, sans-serif; text-align: center; }
.r3d-finpic { display: grid; gap: 4px; } .r3d-finpic img { width: 100%; max-height: 220px; object-fit: contain; border-radius: var(--r-s); cursor: crosshair; touch-action: manipulation; }
.r3d-fintray .sw.any input::-webkit-color-swatch-wrapper { padding: 0; } .r3d-fintray .sw.any input::-webkit-color-swatch { border: 0; border-radius: 50%; opacity: 0; }
.r3d-actfields .fld { display: flex; align-items: center; justify-content: space-between; gap: 8px; font: 600 13.5px Figtree, system-ui, sans-serif; }
.r3d-actfields .stp { display: flex; align-items: center; gap: 4px; }
.r3d-actfields .stp button { width: 36px; height: 36px; border: 0; border-radius: 50%; background: var(--soft); color: var(--ink); font: 600 18px Fredoka, system-ui, sans-serif; cursor: pointer; }
.r3d-actfields input { width: 68px; height: 36px; border: 1.5px solid #0002; border-radius: var(--r-s); background: #fff; color: var(--ink); font: 600 16px Figtree, system-ui, sans-serif; text-align: center; }
.r3d-actfields .note { margin: 2px 0 0; font-size: var(--fs-s); color: var(--mut); }
.r3d-act:has(.r3d-actfields) { z-index: var(--z-card); }
.r3d-actfields input { appearance: textfield; -moz-appearance: textfield; }
.r3d-actfields input::-webkit-inner-spin-button, .r3d-actfields input::-webkit-outer-spin-button { -webkit-appearance: none; margin: 0; }
/* the tools and their panel. v32, client: "make tools always appear in 3D view": the six buttons are always on the room, in a pill;
   tapping one opens its panel, tapping it again closes it */
.r3d-dock { position: fixed; left: 50%; bottom: 18px; transform: translateX(-50%); display: flex; gap: 10px; align-items: center; z-index: var(--z-dock);
  padding: 6px 12px 4px; border-radius: var(--r-pill); background: color-mix(in oklab, var(--cream) 92%, transparent); box-shadow: var(--shade); }
.r3d-toolsbtn { display: inline-flex; align-items: center; gap: 8px; min-height: 52px; padding: 0 22px 0 16px; border: 0; border-radius: var(--r-pill); background: var(--cream); color: var(--ink);
  font: 600 17px Fredoka, system-ui, sans-serif; box-shadow: var(--shade); cursor: pointer; transition: transform .3s var(--spring); }
.r3d-toolsbtn:hover { transform: scale(1.05); }
.r3d-bubbles { display: flex; gap: 8px; }
.r3d-toolsbtn { display: none; }
.r3d-bub { display: grid; justify-items: center; gap: 2px; width: 58px; padding: 0; border: 0; background: none; color: var(--ink); font: 600 11.5px Figtree, system-ui, sans-serif; cursor: pointer; }
.r3d-bub i { display: grid; place-items: center; width: 46px; height: 46px; border-radius: 50%; background: oklch(0.92 0.06 var(--h)); color: var(--ink); transition: transform .3s var(--spring), background .2s; font-style: normal; }
.r3d-bub:hover i { transform: translateY(-3px) scale(1.06); }
.r3d-bub[aria-selected=true] i, .r3d-bub[aria-pressed=true] i, .r3d-bub.on i { background: oklch(0.8 0.11 var(--h)); box-shadow: 0 0 0 2.5px var(--ink); }   /* N491: the open one, plain to see */
.r3d-bub[aria-selected=true], .r3d-bub[aria-pressed=true], .r3d-bub.on { font-weight: 800; }
.r3d-panel { position: fixed; left: 50%; bottom: 96px; transform: translateX(-50%); width: min(430px, calc(100vw - 24px)); max-height: min(560px, calc(100dvh - 140px));
  display: flex; flex-direction: column; overflow: hidden; background: var(--cream); color: var(--ink); border-radius: var(--r-xl); box-shadow: var(--shade); z-index: var(--z-dock); }
.r3d-panel[hidden] { display: none; }
/* v26: the title and the foot stay put; only the middle scrolls (and it starts at the top on every tab) */
.r3d-pscroll { flex: 1 1 auto; min-height: 0; overflow: auto; overscroll-behavior: contain; padding: 0 18px 8px; scrollbar-width: thin; }
.r3d-panel h2 { position: sticky; top: 0; z-index: 2; margin: 0 -18px 2px; padding: 16px 60px 10px 18px; background: var(--cream); font: 600 20px Fredoka, system-ui, sans-serif; }
@media (max-width: 899px) {
  .stk { font-size: var(--fs-s); gap: 6px; padding: 4px 11px 4px 4px; min-height: 40px; white-space: nowrap; } .stk b { width: 28px; height: 28px; flex: none; } }
.r3d-px { position: absolute; top: 10px; right: 10px; z-index: 3; width: 40px; height: 40px; border: 0; border-radius: 50%; background: var(--soft); color: var(--ink); cursor: pointer; display: grid; place-items: center; }
.r3d-px:hover { background: #e9dfcc; }
.r3d-panel .r3d-gal { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; }
.r3d-panel .r3d-gal figure { gap: 0; }
.r3d-panel .r3d-gal button { border: 0; border-radius: var(--r-s); }
.r3d-panel .r3d-gal figcaption { display: none; }
.r3d-dpanel[hidden] { display: none; }
.r3d-dpanel { display: grid; gap: 14px; }
.r3d-ui .grp { display: grid; gap: 6px; min-width: 0; }
.r3d-ui .label { font: 600 13px Figtree, system-ui, sans-serif; color: var(--mut); }
.r3d-ui .seg { display: flex; flex-wrap: wrap; gap: 6px; }
.r3d-ui .seg button, .r3d-ui .chip, .r3d-ui .btn { min-height: 40px; border: 0; border-radius: var(--r-pill); padding: 8px 14px; background: var(--soft); color: var(--ink);
  font: 500 14px Figtree, system-ui, sans-serif; cursor: pointer; transition: transform .25s var(--spring), background .2s; }
.r3d-ui .seg button:hover, .r3d-ui .chip:hover { transform: scale(1.04); }
.r3d-ui .seg button[aria-pressed=true], .r3d-ui .chip[aria-pressed=true] { background: var(--ink); color: var(--cream); }
.r3d-ui .btn.primary { background: oklch(0.8 0.11 235); color: var(--ink); font-weight: 700; }
.r3d-views { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
.r3d-views .chip { background: var(--sky); text-align: left; }
.r3d-views .chip[aria-pressed=true] { background: oklch(0.8 0.11 235); color: var(--ink); font-weight: 700; }
.r3d-hint2, .r3d-ui .caption { font-size: var(--fs-s); color: var(--mut); }
.r3d-gal { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }
.r3d-gal figure { margin: 0; }
.r3d-gal button { padding: 0; border: 0; border-radius: var(--r-s); overflow: hidden; cursor: zoom-in; background: #0c0a10; display: block; width: 100%; }
.r3d-gal img { display: block; width: 100%; aspect-ratio: 16 / 9; object-fit: cover; }
.r3d-gal figcaption { display: none; }
/* Lights: three big tiles, the time-of-day switch, the table rule, the sliders folded */
.r3d-tiles { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
.r3d-top { margin: 4px 0 10px; }
.r3d-warm { accent-color: #e8a25a; background: linear-gradient(90deg, #ffbf86, #ffe2b8, #fff3e4); border-radius: var(--r-pill); }
.r3d-tiles button { display: grid; gap: 4px; justify-items: start; text-align: left; min-height: 96px; padding: 12px; border: 0; border-radius: var(--r-l); background: var(--butter); color: var(--ink);
  cursor: pointer; transition: transform .3s var(--spring); font: 500 12.5px Figtree, system-ui, sans-serif; }
.r3d-tiles button .ms { font-size: 26px; }
.r3d-tiles button b { font: 600 17px Fredoka, system-ui, sans-serif; }
.r3d-tiles button[aria-pressed=true] { background: oklch(0.8 0.11 95); box-shadow: inset 0 0 0 2px var(--ink); }
.r3d-tiles button.adjusted b::after { content: " · adjusted"; font: 500 12px Figtree, system-ui, sans-serif; color: var(--mut); }
.r3d-tiles button:hover { transform: translateY(-2px); }
.r3d-boost { margin: 0; padding: 8px 12px; border-radius: var(--r-m); background: var(--peach); font-size: var(--fs-s); }
.r3d-boost[hidden] { display: none; }
details.r3d-more > summary { cursor: pointer; font-weight: 600; font-size: var(--fs-m); padding: 6px 0; list-style: none; }
details.r3d-more > summary::before { content: "+ "; }
details.r3d-more[open] > summary::before { content: "– "; }
.r3d-lvs { display: grid; gap: 10px; }
.r3d-lv { display: grid; grid-template-columns: minmax(0, 1fr) auto; grid-template-areas: "lab out" "range range" "cols cols"; gap: 2px 10px; align-items: center; min-width: 0; }
.r3d-lv label { grid-area: lab; font-size: var(--fs-s); }
.r3d-lv input[type=range] { grid-area: range; width: 100%; accent-color: oklch(0.7 0.13 95); }
.r3d-lv output { grid-area: out; font-variant-numeric: tabular-nums; font-size: var(--fs-s); color: var(--mut); }
.r3d-lv .r3d-cols { grid-area: cols; display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
.r3d-lv .r3d-cols:empty { display: none; }
.r3d-ui input[type=color] { width: 40px; height: 32px; padding: 0; border: 0; border-radius: var(--r-s); background: none; cursor: pointer; }
.r3d-master label { font-weight: 700; }
/* Look: the paints as round swatches */
.r3d-swatches { display: flex; flex-wrap: wrap; gap: 10px; }
.r3d-swatches button, .r3d-swatches label { display: grid; justify-items: center; gap: 4px; width: 64px; border: 0; background: none; padding: 0; cursor: pointer; font: 500 12px Figtree, system-ui, sans-serif; color: var(--ink); text-align: center; }
.r3d-swatches i { width: 46px; height: 46px; border-radius: 50%; background: var(--c); box-shadow: inset 0 0 0 3px #fff8; transition: transform .3s var(--spring); }
.r3d-swatches button[aria-pressed=true] i { box-shadow: 0 0 0 3px var(--cream), 0 0 0 5px var(--ink); }
.r3d-swatches label i { position: relative; overflow: hidden; background: conic-gradient(oklch(0.8 0.11 25), oklch(0.8 0.11 95), oklch(0.8 0.11 165), oklch(0.8 0.11 235), oklch(0.8 0.11 300), oklch(0.8 0.11 25)); }
.r3d-swatches label input { position: absolute; inset: 0; opacity: 0; cursor: pointer; width: 100%; height: 100%; }
.r3d-decrow { display: grid; gap: 4px; }
.r3d-anycol { display: inline-flex; align-items: center; gap: 8px; }
.r3d-anycol input { width: 28px; height: 24px; }
.r3d-decrow > span { font-size: var(--fs-s); color: var(--mut); font-weight: 600; }
.r3d-picklist { margin: 0; font-size: var(--fs-m); }
.r3d-cost { font-size: var(--fs-s); color: var(--mut); font-variant-numeric: tabular-nums; }
.r3d.nogl .r3d-dock, .r3d.nogl .r3d-panel { display: none; }
/* Edit room: the bar, the add list and the selection panel over the canvas, as cream pills */
.r3d-edit { position: absolute; top: 84px; left: 0; right: 0; margin: 0 auto; width: min(760px, calc(100% - 24px)); display: grid; gap: 8px; justify-items: center; pointer-events: none; z-index: 5; }   /* V3.87: no transform, so its sheet sits over the dock */
/* V3.87 (N145): Edit light on the room: one bar (Done · + Add · Undo, the rest under ⋯), the piece's tools a sheet over the dock, its turn handle and size on it */
.r3d-editmore { position: relative; } .r3d-editmore > summary { list-style: none; min-height: 40px; min-width: 44px; display: grid; place-items: center; border-radius: var(--r-pill); background: var(--soft); cursor: pointer; font: 600 18px Figtree, system-ui, sans-serif; }
.r3d-editmore > summary::-webkit-details-marker { display: none; }
.r3d-editmore[open] > div { position: absolute; top: calc(100% + 8px); right: 0; display: grid; gap: 6px; background: var(--cream); padding: 8px; border-radius: var(--r-l); box-shadow: var(--shade); white-space: nowrap; z-index: 6; }
.r3d-edit .r3d-sel { position: fixed; left: 0; right: 0; margin: 0 auto; bottom: 96px; width: max-content; max-width: min(760px, calc(100% - 24px)); z-index: var(--z-float); }
.r3d-turnh { position: fixed; width: 44px; height: 44px; margin: -22px 0 0 -22px; border-radius: 50% !important; padding: 0 !important; display: grid; place-items: center; background: var(--ink) !important; color: var(--cream) !important; box-shadow: var(--shade); touch-action: none; cursor: grab; z-index: 7; }
.r3d-turnh[hidden], .r3d-selmeas[hidden] { display: none; }
.r3d-selmeas { position: fixed; transform: translate(-50%, -100%); margin-top: -8px; padding: 3px 10px; border-radius: var(--r-pill); background: var(--cream); color: var(--ink); font: 600 13px Figtree, system-ui, sans-serif; font-variant-numeric: tabular-nums; box-shadow: var(--shade); pointer-events: none !important; white-space: nowrap; z-index: 7; }
.r3d-edit > * { pointer-events: auto; }
.r3d-edit button, .r3d-edit .chip { min-height: 40px; border: 0; border-radius: var(--r-pill); padding: 8px 14px; background: var(--soft); color: var(--ink); font: 500 14px Figtree, system-ui, sans-serif; cursor: pointer; }
.r3d-edit button[aria-pressed=true] { background: var(--ink); color: var(--cream); }
.r3d-edit button.primary { background: var(--ink); color: var(--cream); font-weight: 600; }
.r3d-edit button:disabled { opacity: .5; cursor: default; }
.r3d-editbar, .r3d-sel, .r3d-addlist { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; justify-content: center; background: var(--cream); color: var(--ink); padding: 8px; border-radius: var(--r-xl); box-shadow: var(--shade); max-width: 100%; }
.r3d-editbar[hidden], .r3d-sel[hidden], .r3d-addlist[hidden], .r3d-sel [hidden] { display: none; }
.r3d-hint { color: var(--mut); font-size: var(--fs-s); line-height: 1.3; max-width: 34em; }
.r3d-sel b { font: 600 16px Fredoka, system-ui, sans-serif; margin: 0 4px 0 8px; }
.r3d-sel label { font-size: var(--fs-s); display: inline-flex; gap: 6px; align-items: center; }
.r3d-sel .dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 5px; vertical-align: -1px; }
.r3d-size { font-size: var(--fs-s); color: var(--mut); font-variant-numeric: tabular-nums; }
.r3d.editing canvas { cursor: pointer; }
@media (min-width: 900px) {   /* N485: a menu drags by its top (26_drag_menus.js) */
  #r3d-panel .r3d-dpanel > h2, #r3d-act-h, #r3d-act .st, #r3d-pop-h { cursor: grab; touch-action: none; }
  .r3d-pop.pinned::before { display: none; }
}
body.r3d-dragging, body.r3d-dragging * { cursor: grabbing !important; user-select: none; }
@media (min-width: 900px) {
  .r3d-panel { left: auto; right: 16px; top: auto; bottom: 96px; transform: none; width: min(420px, 38vw); max-height: calc(100dvh - 250px); }   /* N495: by the dock that opened it, under the view's pills (they no longer move) */
}
@media (max-width: 899px) {
  .r3d-dock { left: 8px; right: 8px; transform: none; bottom: max(8px, env(safe-area-inset-bottom)); justify-content: center; padding: 6px 4px 4px; border-radius: var(--r-xl); }
  .r3d-bubbles { gap: 2px; width: 100%; justify-content: space-between; }
  .r3d-bub { width: auto; flex: 1; min-width: 0; }
  .r3d-bub i { width: 42px; height: 42px; }
  .r3d-panel { left: 12px; right: 12px; transform: none; width: auto; bottom: calc(max(8px, env(safe-area-inset-bottom)) + 78px); max-height: calc(50dvh - 20px); border-radius: var(--r-xl); }
  .r3d-edit { top: 74px; }
  .r3d-hint { display: none; } .r3d-hint1:not([hidden]) { display: block; text-align: center; }
  .r3d-edit .r3d-sel { left: 12px; right: 12px; width: auto; max-width: none; bottom: calc(max(8px, env(safe-area-inset-bottom)) + 82px); }
  .r3d-addlist, .r3d-sel { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; justify-content: flex-start; } .r3d-addlist > *, .r3d-sel > * { flex: none; }
  .r3d-pop { left: 12px !important; right: 12px; top: auto !important; bottom: calc(max(8px, env(safe-area-inset-bottom)) + 82px); width: auto; }
  .r3d-pop::before { display: none; }
  .r3d-act .grab { display: block; width: 40px; height: 5px; border-radius: 3px; background: #0002; margin: -8px auto 8px; }   /* V3.88: a sheet: swipe down to close */
  body.sheet-open .r3d-stickers, body.tools-open .r3d-stickers { display: none; }
}
/* v33, the phone home ("On a phone the room is small and buried"): named pins */
@media (max-width: 599px) {
  .stk { padding: 8px 12px; gap: 6px; min-height: 40px; } .stk b { width: 9px; height: 9px; } .stk .t { display: inline; }   /* v39: three named places */
  .r3d-pop { bottom: calc(max(8px, env(safe-area-inset-bottom)) + 76px) !important; z-index: 7; }
}
/* v28: the tour's card, the link's toast, the versions */
.r3d-tour { position: fixed; left: 50%; bottom: 104px; transform: translateX(-50%); width: min(520px, calc(100vw - 24px)); z-index: var(--z-card); background: var(--cream); color: var(--ink);
  border-radius: var(--r-xl); padding: 14px 18px 16px; box-shadow: var(--shade); display: grid; gap: 6px; }
.r3d-tour[hidden] { display: none; }
.r3d-tourn { font: 600 12.5px Figtree, system-ui, sans-serif; color: var(--mut); }
.r3d-tour h3 { margin: 0; font: 600 20px Fredoka, system-ui, sans-serif; }
.r3d-tour p { margin: 0; font-size: var(--fs-m); line-height: 1.4; }
.r3d-tour .acts { display: flex; gap: 6px; align-items: center; margin-top: 4px; }
.r3d-tour .acts button { min-width: 44px; min-height: 44px; border: 0; border-radius: var(--r-pill); background: var(--soft); color: var(--ink); cursor: pointer; display: grid; place-items: center; font: 600 14px Fredoka, system-ui, sans-serif; }
.r3d-tour .acts button.end { margin-left: auto; padding: 0 16px; background: oklch(0.8 0.11 235); }
.r3d-tourbar { display: block; height: 5px; border-radius: var(--r-pill); background: var(--soft); overflow: hidden; }
.r3d-tourbar b { display: block; height: 100%; width: 0; background: oklch(0.8 0.11 235); }
.r3d.touring .r3d-dock { visibility: hidden; }
.r3d-toast { position: fixed; left: 50%; top: 18px; transform: translateX(-50%); z-index: var(--z-sheet); background: var(--ink); color: var(--cream); border-radius: var(--r-pill); padding: 10px 18px;
  font: 600 14px Fredoka, system-ui, sans-serif; box-shadow: var(--shade); max-width: calc(100vw - 24px); }
.r3d-toast[hidden] { display: none; }
.r3d-sub { margin: 6px 0 -4px; font: 600 16px Fredoka, system-ui, sans-serif; color: var(--ink); }
/* v36: Extras' option rows: a row per need, its mode tag, a line between rows. v37, client: "Some buttons in the Extras tab are slightly
   misaligned": each row is a grid (the heading and its tag, See it pinned on the right, the options in even columns, the caption under);
   the heading's -4 bottom margin (it ran into the buttons) is gone here; the tag sits on the heading's centre line, not nudged 2px */
.r3d-optrow { display: grid; grid-template-columns: minmax(0, 1fr) auto; grid-template-areas: "head see" "btns btns" "cap cap"; gap: 8px 10px;
  align-items: center; padding: 12px 0; border-top: 1px solid var(--line); }
.r3d-opts > .r3d-optclear + .r3d-optrow, .r3d-opts > .r3d-opthow + .r3d-optrow { border-top: 0; }
.r3d-optrow > .r3d-sub { grid-area: head; margin: 0; display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; line-height: 1.25; min-width: 0; }
.r3d-optrow > .r3d-optsee { grid-area: see; align-self: start; }
.r3d-optrow > .seg { grid-area: btns; }
.r3d-optrow > .caption { grid-area: cap; margin: 0; }
.r3d-optmode { display: inline-flex; align-items: center; height: 22px; padding: 0 9px; border-radius: var(--r-pill); font: 500 11.5px system-ui, sans-serif; letter-spacing: .02em;
  background: var(--chip); color: var(--muted); }
.r3d-opthow { margin: 2px 0 6px; }
/* v37: every list of choices in Extras on one column grid, so the buttons line up row to row; words start at the same left padding */
.r3d-ui .seg.r3d-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 148px), 1fr)); gap: 6px; }
.r3d-ui .seg.r3d-grid-s { grid-template-columns: repeat(auto-fill, minmax(min(100%, 112px), 1fr)); }
.r3d-ui .seg.r3d-grid > button { width: 100%; text-align: left; line-height: 1.25; }
#r3d-dp-extras .chip { display: inline-flex; align-items: center; justify-content: center; gap: 6px; }
#r3d-dp-extras .chip .ms { vertical-align: 0; }
.r3d-allrow { margin-top: 2px; }
.r3d-moments button .ms, .r3d-ui .chip .ms { font-size: var(--fs-xl); vertical-align: -4px; }
/* v31: the camera: its height, and the move buttons on the room (hold one to keep moving) */
.r3d-eyerow { display: grid; grid-template-columns: auto 1fr 5.5em; gap: 10px; align-items: center; font-size: var(--fs-m); }
.r3d-eyerow input { width: 100%; accent-color: oklch(0.55 0.12 235); }
.r3d-eyerow output { font-variant-numeric: tabular-nums; color: var(--mut); text-align: right; }
.r3d-pad { position: fixed; left: 16px; bottom: 22px; z-index: var(--z-dock); display: grid; grid-template-columns: repeat(3, 44px) 44px; gap: 6px; padding: 8px;
  border-radius: var(--r-l); background: color-mix(in oklab, var(--cream) 88%, transparent); box-shadow: var(--shade); touch-action: none; user-select: none; }
.r3d-pad[hidden] { display: none; }
.r3d-pad button { width: 44px; height: 44px; border: 0; border-radius: var(--r-s); background: var(--soft); color: var(--ink); cursor: pointer; display: grid; place-items: center; }
.r3d-pad button:nth-child(4), .r3d-pad button:nth-child(8) { background: var(--sky); }
.r3d-pad button:active { background: var(--ink); color: var(--cream); }
.r3d-pad .ms { font-size: var(--fs-xxl); }
@media (min-width: 900px) { .r3d-pad { bottom: 104px; } }
@media (max-width: 899px) { .r3d-pad { left: 10px; bottom: calc(max(8px, env(safe-area-inset-bottom)) + 84px); } .r3d.tools-open .r3d-pad { display: none; } }
.r3d.editing .r3d-pad { display: none; }
@media (max-width: 899px) { .r3d-toast { top: 132px; max-width: calc(100vw - 32px); text-align: center; } }   /* v32: under the Menu button too */   /* v30: under the brand pill and the labels switch on a phone */
.r3d-tourgo .btn { display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 48px; font-size: var(--fs-l); }
.r3d-ui .chip .ms, .r3d-ui .btn .ms { font-size: var(--fs-xl); vertical-align: -4px; }
.r3d-svars [hidden] { display: none; }
.r3d-planbox { display: grid; gap: 8px; margin: 4px 0 10px; }
.r3d-planbox[hidden], .r3d-setups[hidden] { display: none; }
.r3d-setups { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.r3d-setups .label { width: 100%; }
.r3d-planbox input[type=text], .r3d-planbox textarea { width: 100%; box-sizing: border-box; border: 0; border-radius: var(--r-s); padding: 8px 10px; background: var(--soft); color: var(--ink); font: 500 16px/1.4 Figtree, system-ui, sans-serif; }
.r3d-planbox textarea { resize: vertical; min-height: 140px; white-space: pre-wrap; }
.r3d-planinc { border: 0; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 4px 12px; }
.r3d-planinc legend { width: 100%; padding: 0; }
.r3d-planinc label { display: inline-flex; align-items: center; gap: 6px; min-height: 32px; font-size: var(--fs-m); }
.r3d-linkbox { width: 100%; margin-top: 4px; min-height: 40px; border: 0; border-radius: var(--r-s); padding: 6px 10px; background: var(--soft); color: var(--ink); font: 500 13px Figtree, system-ui, sans-serif; }
@media (max-width: 899px) { .r3d-tour { left: 12px; right: 12px; transform: none; width: auto; bottom: 92px; } }

/* v39 (the approved redesign): three places as cream pins with a coloured dot; the plan bar (your plan's total, or what the options on add)
   and the Try options switch above the dock; Back to my plan while trying; a card's extra buttons under Details; panels' More folds */
.stk { background: var(--cream); padding: 10px 16px; gap: 8px; transform: translate(-50%, -50%); }
.stk b { width: 10px; height: 10px; background: oklch(0.6 0.12 var(--h)); }
.stk:hover, .stk[aria-expanded=true] { transform: translate(-50%, -50%) scale(1.06); }
.r3d-planbar { position: absolute; left: 50%; transform: translateX(-50%); bottom: 104px; z-index: 6; display: flex; gap: 8px; align-items: center; width: min(560px, calc(100% - 24px)); justify-content: space-between; pointer-events: none; }
.r3d-planbar > * { pointer-events: auto; }
.r3d-plansum { background: color-mix(in oklab, var(--cream) 94%, transparent); border-radius: var(--r-pill); padding: 12px 16px; font: 600 14px Figtree, system-ui, sans-serif; box-shadow: var(--shade); }
.r3d-try { display: inline-flex; align-items: center; gap: 10px; min-height: 48px; padding: 0 10px 0 16px; border: 0; border-radius: var(--r-pill); background: var(--ink); color: var(--cream); font: 700 14px Figtree, system-ui, sans-serif; cursor: pointer; box-shadow: var(--shade); }
.r3d-try i { width: 40px; height: 24px; border-radius: var(--r-pill); background: #57505e; position: relative; transition: background .2s; }
.r3d-try i::after { content: ""; position: absolute; left: 2px; top: 2px; width: 20px; height: 20px; border-radius: 50%; background: var(--cream); transition: transform .25s var(--spring); }
.r3d-try[aria-checked=true] i { background: oklch(0.72 0.13 150); }
.r3d-try[aria-checked=true] i::after { transform: translateX(16px); }
.r3d.trying .r3d-plansum { background: var(--ink); color: var(--cream); }
/* v40.2, client: "take your plan price off and make a button for getting a good view of the room again if I'm positioned wrong and getting
   lost": the total shows only while trying options (as the change they make); Whole room flies back to the view from above */
.r3d:not(.trying) .r3d-plansum, .r3d:not(.trying) .r3d-planbar { display: none; }
.r3d-planbar { justify-content: center; }
.r3d-minib.lost { animation: r3dLost 1.6s ease-in-out 3; }
.r3d-ui .r3d-tryrow { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; } .r3d-tryrow .caption:empty { display: none; }
.r3d-tryrow > button { flex: 1 1 0; width: auto; min-width: max-content; justify-content: center; } .r3d-try { box-shadow: none; }
/* V3.14: the table, the drawers and the record table's lid side by side where they fit */
.r3d-roomsegs { display: flex; flex-wrap: wrap; column-gap: 18px; } .r3d-roomsegs > .grp { flex: none; }
.r3d-painth { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }
.r3d-wallsel { min-height: 40px; border: 0; border-radius: var(--r-pill); padding: 0 14px; background: #efe7d8; color: var(--ink); font: 600 14px Figtree, system-ui, sans-serif; }
#r3d-lightsh .r3d-litst { font: 500 13px Figtree, system-ui, sans-serif; color: var(--mut); margin-left: 6px; }
/* v45, client: "Make whole room and remove labels button smaller buttons on the room not a part of the navigations tab buttons":
   two small pills under the Plan/Build/Buy bar, icon only on a phone */
.r3d-floors { display: flex; gap: 2px; padding: 3px; border-radius: var(--r-pill); background: var(--surface); box-shadow: 0 4px 14px rgba(0,0,0,.18); }
.r3d-floors[hidden] { display: none; }
/* v64: the switches (Gardens, Next door) and a floor's rooms; V2.66 (N20): one row each that slides sideways, never wrapped */
.r3d-floors:not(.r3d-rmode) { flex-wrap: nowrap; overflow-x: auto; max-width: min(94vw, 760px); scrollbar-width: none; }
.r3d-floors:not(.r3d-rmode)::-webkit-scrollbar { display: none; } .r3d-floors button { flex: none; white-space: nowrap; }
/* V1.19, the client: "I need to be able to take more buttons off easily and make it clear how to do this": Hide buttons, in every view,
   its words showing on a phone too, takes every button and panel off; only Show buttons stays, where Hide buttons was (v74 folded the
   floors and rooms only, on the whole house only) */
/* V2.24: in the cream of the buttons beside it (it was the one dark button, the loudest for the least-used thing); dark only as Show
   buttons, when it's the one button left */
.r3d .r3d-mini .r3d-minib.r3d-bare { width: auto; padding: 0 13px 0 10px; }   /* V2.66 (N20): Hide labels and Hide buttons one button (setBare); its words only as Show on a phone */
.r3d .r3d-mini .r3d-minib.r3d-bare .t { position: static; width: auto; height: auto; overflow: visible; clip: auto; font: 600 13px Figtree, system-ui, sans-serif; }
@media (max-width: 899px) { body:not(.bare) .r3d .r3d-mini .r3d-minib.r3d-bare { width: 40px; padding: 0; }
  body:not(.bare) .r3d .r3d-mini .r3d-minib.r3d-bare .t { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); } }
body.bare .brand, body.bare .hnav, body.bare .r3d-dock, body.bare .r3d-panel, body.bare .r3d-stickers, body.bare .r3d-planbar,
body.bare .r3d-mini > :not(#r3d-menu) { display: none !important; }
body.bare .r3d .r3d-mini > .r3d-menu { display: flex; position: static; padding: 0; min-width: 0; background: none; box-shadow: none; }
body.bare .r3d-menu > :not(#r3d-pick) { display: none !important; }
body.bare .r3d .r3d-mini .r3d-minib.r3d-bare { background: var(--ink); color: #fff; box-shadow: 0 4px 18px rgba(0,0,0,.18); }
.r3d-hrooms button { min-height: 30px; padding: 0 10px; font-size: var(--fs-s); }
.r3d-floors button { min-height: 32px; padding: 0 11px; border: 0; border-radius: var(--r-pill); background: transparent; color: var(--ink); font: 600 13px Figtree, system-ui, sans-serif; cursor: pointer; }
.r3d-floors button[aria-pressed="true"] { background: var(--ink); color: #fff; }
/* N331: a computer that is also touch gets 40 px pills, as a finger needs */
@media (any-pointer: coarse) and (min-width: 900px) { .r3d-floors button, .r3d .r3d-mini .r3d-minib { min-height: 40px; } }
/* v71, the client: three ways to see a room, small and smooth (icons only on a phone) */
.r3d-rmode { flex-wrap: nowrap; border-radius: var(--r-pill); }
.r3d-rmode button { display: inline-flex; align-items: center; gap: 5px; transition: background .2s, color .2s; }
.r3d-rmode .ms { font-size: var(--fs-l); }
.r3d-mini { position: fixed; top: max(72px, calc(env(safe-area-inset-top) + 60px)); right: 16px; z-index: var(--z-float); display: flex; flex-wrap: wrap; justify-content: flex-end; align-items: center; gap: 6px; max-width: min(980px, calc(100vw - 32px)); transition: right .3s; }
/* V2.66 (N20): two rows at most under the brand, on a phone and a computer: the view's buttons (Angled · Overhead, or a room's four
   ways), the floors (sliding sideways), Whole house, Hide; then a floor's rooms */
.r3d-mini > #r3d-fview, .r3d-mini > #r3d-rmode { order: 1; } .r3d-mini > #r3d-floors { order: 2; flex: 1 1 0; min-width: 0; max-width: max-content; }
.r3d-mini > #r3d-home { order: 4; }
.r3d .r3d-mini #r3d-now[aria-pressed=true] { background: var(--ink); color: var(--cream); }   /* V3.90 (N151): As it is, on */
/* V4.10 (N174): fewer pills: As it is and Hide labels behind ⋯ (out while it's open, As it is while on, Show while bare); Gardens and Next door on Outside only */
.r3d-mini > #r3d-more { order: 5; } .r3d .r3d-mini #r3d-more[aria-expanded=true] { background: var(--ink); color: var(--cream); }
/* N298, the client: "clean up ui buttons ... we've clogged it up": the row is the floors (the house) or Be there · Above (a room), Ideas,
   Whole house and ⋯; everything else is one list under ⋯ (wide, on its own, angled or overhead, gardens, next door, as it is, labels) */
.r3d .r3d-mini > .r3d-menu { display: none; position: absolute; right: 0; top: calc(100% + 6px); z-index: 2; flex-direction: column; gap: 2px; min-width: 210px;
  padding: 6px; border-radius: 20px; background: var(--surface); box-shadow: 0 8px 24px rgba(0,0,0,.2); }
.r3d .r3d-mini.more > .r3d-menu { display: flex; }
.r3d-mgrp.r3d-mset { border-bottom: 0; margin: 2px 0 0; padding: 4px 0 0; border-top: 1px solid rgba(0,0,0,.08); }
.r3d-gear { display: none !important; }   /* N492: one menu: Share and Settings are the last rows of ⋯ */
.r3d-mgrp { display: flex; flex-direction: column; gap: 2px; padding-bottom: 4px; margin-bottom: 2px; border-bottom: 1px solid rgba(0,0,0,.08); } .r3d-mgrp[hidden] { display: none; }
body:not(.bare) .r3d .r3d-mini .r3d-menu button, body:not(.bare) .r3d .r3d-mini .r3d-menu .r3d-minib.r3d-bare { display: flex; align-items: center; justify-content: flex-start; gap: 10px; width: 100%; height: auto; min-height: 42px;
  padding: 0 14px 0 10px; border: 0; border-radius: 14px; background: transparent; color: var(--ink); font: 600 14px Figtree, system-ui, sans-serif; text-align: left; cursor: pointer; box-shadow: none; transform: none; }
body:not(.bare) .r3d .r3d-mini .r3d-menu button:hover { background: rgba(0,0,0,.06); }
body:not(.bare) .r3d .r3d-mini .r3d-menu .ms { width: 22px; font-size: var(--fs-xl); text-align: center; }
body:not(.bare) .r3d .r3d-mini .r3d-menu button[aria-pressed=true] { background: var(--ink); color: #fff; }
body:not(.bare) .r3d .r3d-mini .r3d-menu .t, body:not(.bare) .r3d .r3d-mini .r3d-menu .r3d-minib.r3d-bare .t { position: static; width: auto; height: auto; overflow: visible; clip: auto; font: inherit; }
.r3d .r3d-mini:has(#r3d-now[aria-pressed=true]) > #r3d-more { background: var(--ink); color: var(--cream); }   /* As it is on: ⋯ says so */
body.hv:not(.hroom) .r3d-mini > #r3d-home { display: none; }   /* the house: Outside is home */
.r3d-mini > .r3d-break { display: none; flex-basis: 100%; height: 0; order: 6; } .r3d-mini:has(> #r3d-hrooms:not([hidden])) > .r3d-break { display: block; }
.r3d-mini > #r3d-hrooms { order: 7; flex: 0 1 auto; min-width: 0; margin-top: 0; }
.r3d .r3d-mini .r3d-minib { position: static; display: inline-flex; align-items: center; gap: 6px; min-height: 36px; padding: 0 12px 0 9px; border: 0; border-radius: var(--r-pill);
  background: color-mix(in oklab, var(--cream) 92%, transparent); color: var(--ink); font: 600 13px Figtree, system-ui, sans-serif; box-shadow: var(--shade); cursor: pointer; transition: transform .25s var(--spring); }
.r3d .r3d-mini .r3d-minib:hover { transform: scale(1.05); }
.r3d .r3d-mini .r3d-minib[hidden] { display: none; }
.r3d .r3d-mini .r3d-minib .ms { font-size: var(--fs-xl); }
.r3d.nogl .r3d-mini, .r3d.editing .r3d-mini { display: none; }
.r3d.touring .r3d-mini { visibility: hidden; }
@media (max-width: 899px) { .r3d-mini { top: max(64px, calc(env(safe-area-inset-top) + 52px)); right: 12px; }
  .r3d .r3d-mini .r3d-minib { width: 44px; height: 44px; min-height: 44px; padding: 0; justify-content: center; }   /* N494: 44 px, a finger's size */
  .r3d .r3d-mini .r3d-minib .t { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); } }
/* V1.2, the client: "too many lists and menus": on a phone the floors and a floor's rooms are one row each, sliding sideways, not blocks */
/* V1.32 (U7): the walk's stick on a phone */
/* V1.53: the drop-in figure (bottom right): drag it onto the house to stand there; while dragged, a ghost of it and the room's name */
.r3d-peg { position: fixed; right: 18px; bottom: 30px; z-index: var(--z-dock); width: 56px; height: 56px; border: 0; border-radius: 50%; background: oklch(0.86 0.12 85); color: var(--ink);
  box-shadow: var(--shade); cursor: grab; display: grid; place-items: center; touch-action: none; -webkit-touch-callout: none; -webkit-user-select: none; user-select: none; -webkit-tap-highlight-color: transparent; }   /* iOS: no callout or selection on a long press */
.r3d-peg .ms { font-size: 32px; }
/* N331: the person button's word under it, as the dock's buttons have */
.r3d-peg .t { position: absolute; top: calc(100% + 3px); left: 50%; transform: translateX(-50%); padding: 1px 7px; border-radius: var(--r-pill); background: var(--cream); color: var(--ink); font: 600 11px Figtree, system-ui, sans-serif; white-space: nowrap; box-shadow: var(--shade); pointer-events: none; }
.r3d.pegging .r3d-peg { opacity: .35; cursor: grabbing; }
.r3d-pegghost { position: absolute; z-index: var(--z-sheet); pointer-events: none; transform: translate(-50%, -100%); display: grid; justify-items: center; gap: 2px; }
.r3d-pegghost .ms { font-size: 44px; color: oklch(0.62 0.02 85); filter: drop-shadow(0 3px 6px #0008); }
.r3d-pegghost.ok .ms { color: oklch(0.86 0.12 85); }
.r3d-pegghost b { font: 600 13px Figtree, system-ui, sans-serif; color: var(--ink); background: var(--cream); border-radius: var(--r-pill); padding: 3px 10px; white-space: nowrap; box-shadow: var(--shade); }
.r3d-pegghost b:empty { display: none; }
@media (max-width: 899px) { .r3d-peg { right: 12px; bottom: calc(max(8px, env(safe-area-inset-bottom)) + 100px); width: 48px; height: 48px; } .r3d.tools-open .r3d-peg { display: none; } }
body.bare .r3d-peg, .r3d.editing .r3d-peg, .r3d.standing .r3d-peg { display: none; }
/* V3.56 (N117): a thin ring, not a grey disc over the picture; the knob shows only while held, a small dot marks the middle */
.r3d-stick { position: fixed; left: 16px; bottom: calc(max(8px, env(safe-area-inset-bottom)) + 96px); z-index: var(--z-float); width: 112px; height: 112px; border-radius: 50%;
  border: 2px solid color-mix(in oklab, var(--cream) 85%, transparent); box-sizing: border-box; box-shadow: 0 0 0 1px rgba(0,0,0,.14), inset 0 0 0 1px rgba(0,0,0,.10);
  background: rgba(0,0,0,.04); touch-action: none; transition: background .15s; }
.r3d-stick::after { content: ""; position: absolute; left: 50%; top: 50%; width: 10px; height: 10px; margin: -5px 0 0 -5px; border-radius: 50%;
  background: color-mix(in oklab, var(--cream) 85%, transparent); box-shadow: 0 0 0 1px rgba(0,0,0,.18); }
.r3d-stick.held { background: color-mix(in oklab, var(--cream) 22%, transparent); }
.r3d-stick.held::after { display: none; }
.r3d-stick[hidden], body.bare .r3d-stick, .r3d.tools-open .r3d-stick, .r3d.editing .r3d-stick, .r3d.welcoming .r3d-stick, .r3d.touring .r3d-stick { display: none; }
.r3d.walking .r3d-toast { top: auto !important; bottom: calc(max(8px, env(safe-area-inset-bottom)) + 222px) !important; }   /* the tip clear of the stick (V1.54: its top let go, or a tablet's 132 stretched it down the screen) */
.r3d-stick i { position: absolute; left: 50%; top: 50%; width: 44px; height: 44px; margin: -22px 0 0 -22px; border-radius: 50%; background: color-mix(in oklab, var(--ink) 80%, transparent);
  box-shadow: 0 2px 8px rgba(0,0,0,.25); transform: translate(var(--x, 0px), var(--y, 0px)); display: none; }
.r3d-stick.held i { display: block; }
/* V4.10 (N175): faint until touched, full while held; on a PC gone once the keys walk, back when the mouse comes near; never over a card or a sheet */
.r3d-stick { opacity: .4; transition: background .15s, opacity .3s; } .r3d-stick.held { opacity: 1; } @media (hover: hover) { .r3d-stick:hover { opacity: 1; } }
.r3d.keyed .r3d-stick:not(.held):not(:hover) { opacity: 0; } .r3d:has(.r3d-pop:not([hidden])) .r3d-stick, body.sheet-open .r3d-stick { display: none; }
/* V1.30 (U3): only the tools that work where you are (room3d.js brandPlace) */
body.hv .r3d-lviews, body.hv .r3d-findgrp, body.hv:not(.dock-room) #r3d-editbtn, body.hv #r3d-dp-look > :not(h2):not(#r3d-finsch) { display: none !important; }
@media (max-width: 899px) { body.dock-room #r3d-editbtn { display: none !important; } }   /* N367: a phone's dock has room for five: Move a piece is on the room card there */
/* N304 (Emma, 27 Nov 2026: the bottom buttons "for every room and not just for the living room"): the dock follows where you are. In a
   house room Room opens that room's card (ideas, add, taken out, changes, colours, lights), View its lights, Look its walls, Measure its
   sizes first; outside Room is the garden's; the living room's own tools (its tour, its lights, its Room panel) only in the living room */
body.hv .r3d-livlights, body.hv .r3d-tourgo { display: none !important; }
.ms-here > .label { color: var(--ink); } .ms-here > .label::after { content: " · you're here"; font-weight: 500; color: var(--mut); }
@media (max-width: 899px) { body.hv .r3d-bubbles { justify-content: center; gap: 28px; } body.hv .r3d-bub { flex: 0 0 auto; } }
/* V1.30: on a phone the small buttons share a row (six rows were the top half of the screen); the floors and rooms a row each, a fade
   where there's more to slide to */
/* V1.35: the row lets taps through to what's under it; only its buttons take them (the tap test found it over the room's pieces) */
.r3d-mini { pointer-events: none; } .r3d-mini > * { pointer-events: auto; }
@media (max-width: 599px) { .r3d-mini { max-width: calc(100vw - 24px); }
  /* V3.79 (N144): a clear fade at whichever end has more to slide to (it was a faint one at the right only: "Ground" read as cut off); on a
     phone the floors' two switches are icons, their names kept for screen readers */
  .r3d-floors.more { -webkit-mask-image: linear-gradient(to right, #000 calc(100% - 40px), transparent); mask-image: linear-gradient(to right, #000 calc(100% - 40px), transparent); }
  .r3d-floors.less { -webkit-mask-image: linear-gradient(to right, transparent, #000 32px); mask-image: linear-gradient(to right, transparent, #000 32px); }
  .r3d-floors.less.more { -webkit-mask-image: linear-gradient(to right, transparent, #000 32px, #000 calc(100% - 40px), transparent); mask-image: linear-gradient(to right, transparent, #000 32px, #000 calc(100% - 40px), transparent); }
  .r3d-toast { top: auto !important; bottom: calc(max(8px, env(safe-area-inset-bottom)) + 92px); } }
@media (max-width: 899px) { .r3d-floors:not(.r3d-rmode) { max-width: calc(100vw - 24px); } }
.ms-row { display: grid; grid-template-columns: minmax(0, 1fr) 84px 44px; gap: 8px; align-items: center; padding: 8px 8px 8px 12px; border-radius: var(--r-m); background: #fff; }
.ms-row .t { font: 600 14px Figtree, system-ui, sans-serif; color: var(--ink); }
.ms-row small { display: block; font-weight: 500; font-size: var(--fs-s); color: var(--mut); }
.ms-row input[type=number] { box-sizing: border-box; min-width: 0; width: 100%; min-height: 44px; border: 0; border-radius: var(--r-s); padding: 0 10px; background: var(--soft); color: var(--ink); font: 600 16px Figtree, system-ui, sans-serif; text-align: right; }
.ms-row.done { background: oklch(0.95 0.05 150); }
.ms-cam { position: relative; display: grid; place-items: center; width: 44px; height: 44px; border-radius: 50%; background: var(--soft); color: var(--ink); cursor: pointer; }
.ms-cam.has { background: oklch(0.85 0.1 150); }
.ms-cam input { position: absolute; inset: 0; opacity: 0; cursor: pointer; }
.ms-elist { display: grid; gap: 8px; }   /* V1.51: the sizes changed in the 3D */
.ms-erow { grid-template-columns: minmax(0, 1fr) auto; }
.ms-erow .ms-ego { border: 0; padding: 0; background: none; text-align: left; cursor: pointer; }
.ms-erow .btn { min-height: 44px; }
.ms-go { border: 0; padding: 0; background: none; color: inherit; font: inherit; cursor: pointer; display: inline-flex; align-items: center; gap: 2px; }
.ms-go .ms { font-size: var(--fs-l); }
@keyframes r3dLost { 50% { box-shadow: 0 0 0 6px oklch(0.8 0.12 85 / .55), var(--shade); } }
.r3d-back { position: absolute; left: 16px; top: max(84px, calc(env(safe-area-inset-top) + 72px)); z-index: 6; display: inline-flex; align-items: center; gap: 6px; min-height: 44px; padding: 0 16px; border: 0; border-radius: var(--r-pill); background: var(--cream); color: var(--ink); font: 700 14px Figtree, system-ui, sans-serif; box-shadow: var(--shade); cursor: pointer; }
.r3d-back[hidden] { display: none; }
.r3d.tools-open .r3d-planbar, .r3d.editing .r3d-planbar, .r3d.touring .r3d-planbar, .r3d.nogl .r3d-planbar { display: none; }
.r3d-actmore { margin-top: 8px; }
.r3d-actmore > summary { cursor: pointer; list-style: none; text-align: center; min-height: 40px; display: flex; align-items: center; justify-content: center; gap: 4px; border: 1.5px solid #e1d6c2; border-radius: var(--r-pill); font: 700 14px Figtree, system-ui, sans-serif; }
.r3d-actmore > summary::-webkit-details-marker { display: none; } .r3d-actmore > summary::after { content: "▾"; }
.r3d-actmore[open] > summary::after { content: "▴"; }
.r3d-actmore .acts { margin-top: 8px; }
.r3d-fold { border-top: 2px dashed var(--line); padding-top: 6px; }
.r3d-fold > summary { min-height: 44px; display: flex; align-items: center; }
.r3d-ui .r3d-momrow { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; }
.r3d-momrow button { flex: none; }
@media (max-width: 899px) { .r3d-planbar { bottom: calc(max(8px, env(safe-area-inset-bottom)) + 84px); } }
/* N293: on a phone the view pills fill the top row (N285), so Back to my plan sits under them, not behind them */
@media (max-width: 899px) { .r3d-back { top: max(124px, calc(env(safe-area-inset-top) + 112px)); }
  body:has(.r3d-mini > #r3d-hrooms:not([hidden])) .r3d-back { top: max(170px, calc(env(safe-area-inset-top) + 158px)); } }
.r3d-find .seg { flex-wrap: nowrap; } .r3d-find input { flex: 1; min-width: 0; min-height: 44px; border: 1.5px solid #e1d6c2; border-radius: var(--r-pill); padding: 0 16px; font: 500 16px Figtree, system-ui, sans-serif; background: #fff; color: var(--ink); }
.r3d-mysc { display: inline-flex; } .r3d-mysc button:first-child { border-radius: var(--r-pill) 0 0 999px !important; } .r3d-myx { border-radius: 0 999px 999px 0 !important; padding: 0 12px !important; }
.r3d.measuring canvas { cursor: crosshair; }
/* V2.88 (N33, the phone and PC look-over): every tap a finger's 44 px on a touch screen; the small pills keep their look (a clear
   border round each) so the screen gets no busier. A card open on a phone puts the stick and the figure away (they sat over it) */
@media (pointer: coarse), (max-width: 599px) {   /* N285: a phone by its width too */
  .r3d .r3d-mini .r3d-minib { min-height: 44px; min-width: 44px; }
  .r3d-floors { padding: 0 3px; }
  .r3d-floors button, .r3d-hrooms button { min-height: 44px; border-top: 6px solid transparent; border-bottom: 6px solid transparent; background-clip: padding-box; }
  .r3d-rmode button { min-width: 44px; justify-content: center; }
  .r3d-px, .r3d-pop .x { width: 44px; height: 44px; top: 8px; right: 8px; }
  .ms-go { min-width: 44px; }
  .stk, .ms-go, .r3d-wallsel, .r3d-ui .seg button, .r3d-ui .chip, .r3d-ui .btn, .r3d-edit button, .r3d-edit .chip, .r3d-actmore > summary, .r3d-editmore > summary { min-height: 44px; }
  .r3d-actfields .stp button, .r3d-actfields input { width: 44px; height: 44px; } .r3d-actfields input { width: 68px; }
  .r3d-theirs button { min-height: 44px; }   /* N222's Keep it · Back to mine */
}
@media (pointer: coarse) and (max-width: 899px), (max-width: 599px) {
  .r3d .r3d-mini .r3d-minib, body:not(.bare) .r3d .r3d-mini .r3d-minib.r3d-bare { width: 44px; height: 44px; }
  body.hv .r3d-bub { min-width: 64px; }
  .r3d-mini { gap: 4px; } .r3d-floors:not(.r3d-rmode) button { padding: 0 9px; }
}
@media (max-width: 899px) { .r3d:has(.r3d-pop:not([hidden])) .r3d-peg { display: none; } }
/* N51 (look-over 2): the chips in Changes, the catalogue's kinds and Look's rows a finger's 44 px on a touch screen (their look the same:
   the outline drawn inside, the clear border the extra); a long chip breaks evenly, not "£15–" then "35"; a toast never takes a tap,
   and on a phone it sits up top while a card or a panel is open (it covered the card's last buttons). Details ▾ on one line */
.r3d-finsc button { text-wrap: balance; }
.r3d-toast { pointer-events: none; }
.r3d-keysb { display: none; } @media (hover: hover) and (pointer: fine) { .r3d .r3d-keysb { display: inline-flex; } }   /* N266: the keys, on a computer (N285: in Settings) */
.r3d-toast.tips { white-space: normal; max-width: min(560px, calc(100vw - 32px)); } @media (min-width: 900px) { .r3d-toast.tips { top: 124px; } }   /* N495: the first-time tips under the view's pills, not over them */ .r3d-toast .tip { display: inline-block; margin: 2px 4px; padding: 4px 10px; border-radius: var(--r-pill); background: rgba(255,255,255,.14); }
.r3d-toast.act { pointer-events: auto; display: flex; align-items: center; gap: 10px; padding: 6px 6px 6px 18px; }   /* V3.75: Put back on it */
.r3d-toast.act[hidden] { display: none; }
.r3d-toast button, .r3d-theirs button { font: 600 14px Fredoka, system-ui, sans-serif; background: var(--cream); color: var(--ink); border: 0; border-radius: var(--r-pill); padding: 8px 14px; min-height: 44px; cursor: pointer; }
/* N222: a look shown over yours (a link, The plan): its name, Keep it · Back to mine; the toasts under it */
.r3d-theirs { position: fixed; left: 50%; top: 18px; transform: translateX(-50%); z-index: var(--z-over); display: flex; align-items: center; gap: 6px; padding: 6px 6px 6px 18px;
  background: var(--ink); color: var(--cream); border-radius: var(--r-pill); font: 600 14px Fredoka, system-ui, sans-serif; box-shadow: var(--shade); max-width: calc(100vw - 32px); white-space: nowrap; }
.r3d-theirs[hidden] { display: none; } @media (min-width: 900px) { .r3d-theirs { top: 78px; } .r3d.theirs .r3d-toast { margin-top: 112px; } }   /* N266: under the view's rows */ .r3d-theirs b { font-weight: 600; margin-right: 4px; overflow: hidden; text-overflow: ellipsis; }
.r3d.theirs .r3d-toast { margin-top: 54px; }
@media (max-width: 899px) { .r3d-theirs { top: 132px; } }
@media (max-width: 599px) { .r3d-theirs { top: 118px; } }
.r3d-theirs.r3d-hist { top: auto; left: auto; right: 16px; transform: none; bottom: calc(max(8px, env(safe-area-inset-bottom)) + 92px); padding: 6px; }   /* N263: Undo · Redo after a change, over the dock's right end */
.r3d-hist button:disabled { opacity: .45; cursor: default; }   /* under the floors, clear of the stick and the toasts (at the foot on a phone) */
@media (min-width: 900px) { .r3d-theirs.r3d-hist { right: auto; left: calc(var(--dockr, 70vw) + 12px); bottom: 26px; } }   /* N502: on a computer beside the dock (its right end, set when the pill shows), clear of the cards and panels over it and the peg */
@media (max-width: 899px) { body:has(#r3d-act:not([hidden])) #r3d-hist, body:has(.r3d-toast.act:not([hidden])) #r3d-hist { top: 128px; bottom: auto; right: 8px; } }   /* N492: a card open on a phone: Undo · Redo move up under the pills (the card no longer has its own Undo) */
.r3d-nudge { display: inline-flex; gap: 2px; } .r3d-nudge button { min-width: 36px; padding-left: 0; padding-right: 0; }
.r3d-nudge[hidden] { display: none; }
@media (pointer: coarse), (max-width: 599px) {   /* N285: a phone by its width too */
  .r3d-finsc { row-gap: 0; }
  .r3d-finsc button { min-height: 44px; border: solid transparent; border-width: 6px 0; background-clip: padding-box; box-shadow: inset 0 0 0 1px #d9d4ca; }
  .r3d-finsc button[aria-pressed="true"] { border-color: transparent; box-shadow: none; }
  .ms-erow .ms-ego { min-height: 44px; }
}
@media (min-width: 600px) and (max-width: 899px) {   /* a tablet's dock the PC's pill, not a bar the screen's width with three buttons in it */
  .r3d-dock { left: 50%; right: auto; transform: translateX(-50%); padding: 6px 16px 4px; }
  .r3d-bubbles, body.hv .r3d-bubbles { width: auto; gap: 12px; } .r3d-bub, body.hv .r3d-bub { flex: 0 0 64px; } }
@media (max-width: 599px) { .r3d:has(.r3d-act.hm:not([hidden])) .r3d-toast { top: 188px !important; bottom: auto !important; } .r3d:is(.tools-open, .actopen):not(:has(.r3d-act.hm:not([hidden]))) .r3d-toast { top: 132px !important; bottom: auto !important; } }
/* N285 (Emma, 24 Nov: "the buttons on mobile are now really crowded and hard to use and read"): one structure on a phone. On the screen:
   the brand and its gear (Settings: Share, quality, labels, help), one row of the view's pills under it, the dock, at most one card or
   panel. A card is a sheet: its name and one line, one row of choices sliding sideways, two or three buttons and More; half the screen
   till More or a drag up. 44 px to touch, 16 px to read, 13 px labels. A computer keeps its floating card and its rows */
.r3d-planb { display: none; }
body.bare .r3d-gear { display: none !important; }
.r3d-setshare { width: 100%; display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 48px; font-size: var(--fs-l); }
@media (max-width: 899px) {
  .hnav { display: none !important; } .r3d-planb { display: grid; }   /* Plan · Build · Buy: the dock's Plan (the sheet has the three) */
  .r3d-theirs { top: calc(max(12px, env(safe-area-inset-top)) + 116px); }
  .r3d-act { display: flex; flex-wrap: wrap; align-content: flex-start; gap: 8px; padding: 8px 16px 14px; }
  .r3d-act > :not(.x) { flex: 0 0 100%; min-width: 0; }
  #r3d-acts { display: contents; }
  .r3d-act .grab { height: 5px; margin: 0 0 2px; border-radius: 0; background: linear-gradient(90deg, transparent calc(50% - 20px), #0002 0 calc(50% + 20px), transparent 0); }
  #r3d-act-h { margin: 6px 52px 0 0; font-size: var(--fs-xl); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  #r3d-act-st { margin: -4px 52px 2px 0; font-size: var(--fs-m); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .r3d-act .acts button, .r3d-act .r3d-actmore > summary { min-height: 48px; font-size: var(--fs-l); }
  .r3d-act .r3d-actmore { flex: 1 1 calc(50% - 4px); margin: 0; } .r3d-act .r3d-actmore[open] { flex-basis: 100%; }
  .r3d-act .r3d-actmore > summary { font-size: 0; } .r3d-act .r3d-actmore > summary::before { content: "More"; font-size: var(--fs-l); } .r3d-act .r3d-actmore > summary::after { font-size: var(--fs-m); margin-left: 6px; }
  .r3d-act .r3d-fin, .r3d-act .r3d-actfields { margin: 0; }
  .r3d-finsc { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; gap: 8px; } .r3d-finsc::-webkit-scrollbar { display: none; }
  .r3d-finsc button { flex: none; font-size: var(--fs-m); padding: 0 14px; white-space: nowrap; }
  .r3d-fintray .sw { width: 66px; font-size: var(--fs-s); } .r3d-fintray .sw span { max-width: 66px; }
  .r3d-fintray .sw i, .r3d-fintray .sw.any input { width: 44px; height: 44px; } .r3d-fintray .sw.hex input { height: 44px; }
  .r3d-finlab, .r3d-actsep, .r3d-actfields .note { font-size: var(--fs-s); } .r3d-ixwhy { font-size: var(--fs-m); }
}
@media (max-width: 599px) {
  .r3d-mini { top: calc(max(12px, env(safe-area-inset-top)) + 60px); left: 12px; right: 12px; max-width: none; justify-content: flex-start; gap: 8px; }
  .r3d .r3d-mini .r3d-minib.r3d-bare .t, .r3d-floors button { font-size: var(--fs-m); } .r3d-floors:not(.r3d-rmode) button { padding: 0 8px; }
  .stk { font-size: var(--fs-m); min-height: 44px; }
  .r3d-bub { font-size: var(--fs-s); } .r3d-bub i { width: 44px; height: 44px; } body.hv .r3d-bubbles { gap: 12px; }
  .r3d-tiles { display: flex; overflow-x: auto; scrollbar-width: none; } .r3d-tiles button { flex: 0 0 136px; min-height: 84px; font-size: var(--fs-s); }
  .r3d-ui .seg button, .r3d-ui .chip, .r3d-ui .btn { font-size: var(--fs-m); }
  .r3d-toast.tips .tip { display: block; white-space: nowrap; }
}
"""


def scenes_json():
    return json.dumps({k: {"name": n, "levels": lv} for k, n, _, lv, _ in scenes.SCENES})


def rules_json():
    """v25: the table rule and where the old scene keys went (room3d.js maps saved choices with it)."""
    return json.dumps({"boost": scenes.TABLE_BOOST, "old": scenes.OLD_TO_NEW})


LIGHTS = [("strip", "Ceiling LED strip", None), ("uprights", "Upright grooves and the side shelf (smart colour strips)", "strips"), ("bias", "TV bias light", None),
          ("bar1", "Bar 1, TV to window (smart colour)", "bar1"), ("bar2", "Bar 2, by the stairs (smart colour)", "bar2"),
          ("lamp", "Red lamp: top, middle, bottom", "lamp"), ("accent", "Accents: the glass case, the bar, the PC", None)]
# the five Tools tabs (were v22's drawers): (key, name, icon, hue)
# client: "Relocate the lights controls so they sit under 'View' in the main buttons menu": four tabs, the lights in Views
DRAWERS = [("views", "View", "photo_camera", 235), ("room", "Rooms", "chair", 50), ("look", "Look", "palette", 165),
           ("measure", "Measure", "straighten", 95)]   # what's still a guess, to measure (measure.js saves it)
ROOM_NAMES = {"bed3": "Office", "airing": "Boiler cupboard", "porch": "Front door", "lower_landing": "Lower landing", "lower_stairs": "Lower stairs",
              "lower_store": "Store", "kitchen_cupboard": "Kitchen cupboard", "secret": "The secret room", "living": "Living room"}
WALK_IN = {"living", "kitchen", "bed3", "bed2", "master", "bathroom", "landing", "hall", "garage", "wc"}   # room3d.js ROOM_VIEW: a room with its own view


def measure_panel():
    """V1.2: the sizes still guessed (house/measure.py, through the house file), by room: a number in cm and a photo each. measure.js saves
    them (the shared page's database, or this device and a link) for tools/pull_edits.py, as the V1 app did; a room's name flies there"""
    import sys
    sys.path.insert(0, str(HERE.parents[1] / "house"))
    import export_house
    h = export_house.house()
    names = {r["id"]: ROOM_NAMES.get(r["id"], r["name"]) for r in h["rooms"]}
    rows = h["measure"]
    out = [f'<p class="caption"><b id="ms-count">0 of {len(rows)} measured</b></p>',   # N265: the tape measure lives here (it was in View)
           '<div class="grp"><div class="seg"><button type="button" class="chip" id="r3d-measure"><span class="ms" aria-hidden="true">straighten</span> Tape measure</button></div></div>']
    for room in dict.fromkeys(m["room"] for m in rows):
        nm = html.escape(names.get(room, room.capitalize()))
        head = f'<button type="button" class="ms-go" data-hroom="{room}">{nm} <span class="ms" aria-hidden="true">arrow_forward</span></button>' if room in WALK_IN else nm
        out.append(f'<div class="grp" data-mroom="{room}"><span class="label">{head}</span>')
        for m in rows:
            if m["room"] != room:
                continue
            what = html.escape(m["what"])
            drawn = f'Drawn {m["drawn"]:g} cm' if m.get("drawn") is not None else "Not drawn yet"
            out.append(f'<div class="ms-row" data-row="{m["id"]}"><span class="t">{what}<small>{drawn} · {html.escape(m["where"])}</small></span>'
                       f'<input type="number" inputmode="decimal" min="0" step="0.5" placeholder="cm" data-measure="{m["id"]}" data-what="{what}" aria-label="{what}, in cm">'
                       f'<label class="ms-cam" title="Add a photo"><span class="ms" aria-hidden="true">photo_camera</span>'
                       f'<input type="file" accept="image/*" capture="environment" data-mphoto="{m["id"]}" aria-label="A photo of {what.lower()}"></label></div>')
        out.append("</div>")
    out.append('<div class="grp" id="ms-edits" hidden><span class="label">Changed in the 3D</span><div class="ms-elist" id="ms-elist"></div></div>')   # room3d.js fills it
    out.append('<div class="grp" id="ms-takes" hidden><span class="label">What your colours and floors take</span><div class="ms-elist" id="ms-tlist"></div>'
               '<p class="caption">Two coats, about 12 m² a litre (E); floors +10% for cuts. Rough until measured.</p></div>')   # 23_finish.js fills it
    out.append('<div class="grp"><span class="caption" id="ms-st" aria-live="polite">Saved as you type. Share, at the top, sends them.</span></div>')   # N261: one Share
    return "".join(out)
# four dock buttons, View, Room, Look and Edit. Room holds Layout and Extras, grouped by
# place; each panel opens on its main choices with everything else under a More fold
# One Tools button holds every 3D control: the pill (on a laptop) or the bottom bar's Tools button (on a phone, [data-tools-toggle])
# opens the bubble row; a bubble opens its panel. The last tab is remembered (mw22-drawer); Esc and the pill close it.
DRAWER_JS = """(() => { const r = document.getElementById("r3d"); if (!r) return;
  const K = "mw22-drawer", tabs = [...r.querySelectorAll("[data-drawer]")], panel = document.getElementById("r3d-panel"), btns = [...document.querySelectorAll("[data-tools-toggle]")];
  let cur = "room", shown = ""; const SCR = {}; try { cur = localStorage.getItem(K) || "room"; } catch (e) {}
  if (cur === "lights") cur = "views";                                   // v37: the lights moved into Views
  if (cur === "layout" || cur === "extras") cur = "room";                // v39: Layout and Extras are Room
  if (!tabs.some(t => t.dataset.drawer === cur)) cur = "room";
  const sync = open => { r.classList.toggle("tools-open", open); document.body.classList.toggle("tools-open", open);
    document.querySelectorAll("[data-tools-toggle]").forEach(b => { b.setAttribute("aria-expanded", String(open)); const i = b.querySelector(".ms"); if (i) i.textContent = open ? "close" : "tune"; }); };
  const showing = () => !panel.hidden;
  const gear = document.getElementById("r3d-gear");   // N285: Settings, the gear by the brand (no bubble)
  const show = k => { cur = k; tabs.forEach(t => { const on = t.dataset.drawer === k; t.setAttribute("aria-selected", String(on)); t.tabIndex = on || panel.hidden ? 0 : -1; });
    r.querySelectorAll(".r3d-dpanel").forEach(p => { p.hidden = p.id !== "r3d-dp-" + k; }); if (gear) gear.setAttribute("aria-expanded", String(k === "settings"));
    const sc = panel.querySelector(".r3d-pscroll"); if (sc && shown && !panel.hidden) SCR[shown] = sc.scrollTop; shown = k;   // V3.89 (N148): each panel opens where you left it
    if (typeof arts === "function") arts(document.getElementById("r3d-dp-" + k));
    panel.hidden = false; if (sc) sc.scrollTop = SCR[k] || 0; panel.setAttribute("aria-labelledby", k === "settings" ? "r3d-gear" : "r3d-dt-" + k); if (k !== "settings") try { localStorage.setItem(K, k); } catch (e) {} };
  const open = k => { sync(true); show(k || (cur === "settings" ? "room" : cur)); window.dispatchEvent(new CustomEvent("demma-tools", { detail: true })); };
  const close = () => { const sc = panel.querySelector(".r3d-pscroll"); if (sc && shown && !panel.hidden) SCR[shown] = sc.scrollTop; sync(false); panel.hidden = true; tabs.forEach(t => { t.setAttribute("aria-selected", "false"); t.tabIndex = 0; }); if (gear) gear.setAttribute("aria-expanded", "false"); window.dispatchEvent(new CustomEvent("demma-tools", { detail: false })); };
  window.DemmaTools = { open, close, toggle() { r.classList.contains("tools-open") ? close() : open(); }, isOpen: () => r.classList.contains("tools-open") };
  document.addEventListener("click", e => { if (e.target.closest("[data-tools-toggle]")) window.DemmaTools.toggle(); });   // the phone's bottom bar comes later in the page
  // v32: the bubbles are always on the room: one opens its panel (and marks the tools open), the open one again closes it
  tabs.forEach((t, i) => { t.addEventListener("click", () => { if (showing() && cur === t.dataset.drawer) close(); else open(t.dataset.drawer); });
    t.addEventListener("keydown", e => { const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (!d) return;
      const n = tabs[(i + d + tabs.length) % tabs.length]; n.focus(); show(n.dataset.drawer); }); });
  if (gear) gear.addEventListener("click", () => { if (showing() && cur === "settings") close(); else open("settings"); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && r.classList.contains("tools-open") && !document.body.classList.contains("sheet-open")) close(); });
  sync(false); panel.hidden = true;
})();"""
SUGG_SHORT = {"floorplant": "Tall floor plant", "sidetable": "Round side table", "pouffe": "Knitted pouffe", "art": "Print over the sofa",
              "clock": "Clock over the door", "tray": "Coffee-table tray",
              "fairy": "Fairy lights on the pole", "hanger": "Hanging plant in the window", "trail": "Trailing plant, top shelf",
              "throw": "Knit throw on the sofa", "pclamp": "Mushroom lamp, PC shelf", "basket": "Seagrass basket",
              "candles": "LED candles on the shelf", "runner": "Table runner and vase", "floorcush": "Floor cushions",
              "lantern": "Rattan floor lantern", "mirror": "Arched mirror", "shelfled": "LED strip under the shelf",
              "barcase": "Drinks cabinet, breast", "bartrolley": "Drinks trolley", "blind": "Blackout blind", "cablights": "Lights in the cabinet",
              "barside": "Drinks cabinet, by the sofa", "blanketbasket": "Blanket basket", "cotswoldbasket": "Lidded seagrass basket", "recordtable": "Record table", "liftcoffee": "Lift-top coffee table", "doorshelf": "Shelf over the door",
              "shelfboxes": "Boxes on your shelf",
              "stairdrawers": "Drawers in the steps", "alcoveshelves": "Alcove shelves", "windowseat": "Storage window seat", "hallbench": "Bench with cubbies",
              "wardrobe": "Built-in cupboard", "wallcabs": "Wall cabinets, sofa", "overdoor": "Hook rail over the door", "radshelf": "Radiator shelf, drying rails", "seatdrawers": "Window seat, two drawers",
              "growlights": "Grow lights, plant stand", "curtainmotor": "Curtain motors", "lpledges": "LP ledges, side wall", "cordlamp": "Lamp on the C-table", "stairscurtain": "Curtain round the stairs"}   # # # # # # # the buttons' words for ideas.SUGGEST
IDEA_SHORT = {"case": "Glass case on the breast", "glass": "Glass plant shelves", "ctable": "Sofa C-table", "sync": "TV backlight, picture sync",
              "cushions": "Cushions and a throw", "plantlight": "Uplight under the plants", "rugpad": "Rug pad (corner turned back)",
              "button": "Scene button by the door", "night": "Stair nightlights", "clean": "Record-care caddy"}   # every idea in the room
# decor to try in the 3D room (room3d.js S.decor; the keys match its RUG_LOOKS, CUSHION_COLS, CURTAIN_COLS, the case's PRESETS, CASE_FRAMES)
DECOR = [("rug", "Rug", [("yours", "Arches (the plan's)"), ("jute", "Jute flatweave"), ("blue", "Deep blue"), ("stripes", "Sage stripes"), ("none", "No rug")]),
         ("cushions", "Sofa cushions", [("none", "None"), ("rust", "Rust and ochre"), ("blues", "Blues"), ("sage", "Sage and cream")]),
         ("curtains", "Curtains", [("hessian", "Your hessian"), ("linen", "White linen"), ("sage", "Sage"), ("blue", "Deep blue"), ("rust", "Rust")]),
         ("fill", "In the glass case", [("collect", "Collectibles"), ("games", "Retro games"), ("singles", "7-inch singles and tapes"), ("plants", "Plants and ceramics"), ("mixed", "A bit of each")]),
         ("frame", "The case's frame", [("oak", "Oak"), ("black", "Black"), ("white", "White")]),
         # more to try: the oak's finish (every new oak piece), the floor, your black shelf
         ("oak", "The oak, on everything new", [("artisan", "Artisan oak (the plan)"), ("pale", "Pale, white-oiled"), ("smoked", "Smoked oak"), ("walnut", "Walnut")]),
         ("floor", "The floor", [("carpet", "Your grey carpet"), ("oatmeal", "Oatmeal carpet"), ("boards", "Oak floorboards")]),
         ("shelf", "Your shelf by the stairs", [("black", "Black (yours)"), ("oak", "Oak"), ("white", "White")]),
         # ceiling designs to try, for later (an option, not the plan)
         # plants and pots to try (the plan keeps your mix)
         ("plants", "Plant style", [("mix", "Your mix (the plan)"), ("lush", "Lush"), ("easy", "Easy care")]),
         ("pots", "Pots", [("mine", "As they are"), ("terracotta", "Terracotta"), ("white", "White glazed"), ("black", "Matte black")]),
         ("ceiling", "Design", [("asis", "As it is"), ("smooth", "Smooth"), ("stipple", "Artex stipple"), ("swirl", "Artex swirl"), ("fan", "Artex fan"),
                                ("basket", "Basket weave"), ("beams", "Oak-effect beams"), ("coffers", "Coffers"), ("cove", "LED cove")]),
]
# one line each on what a ceiling design takes and costs (fit.SOURCES: skimartex, artextest, pubeam, orac)
CEIL_NOTE = ("Smooth £300–700; a pattern £200–600; beams about £1,050; coffers £450–900; an LED cove £750–850. "
             "Test old Artex for asbestos first.")   # the tie-on seat pads went with the FRÖSVI (your padded chairs need none)
DECOR_GROUPS = [("Plants", ("plants", "pots")), ("Wood and floor", ("oak", "floor", "shelf")), ("Soft things", ("cushions", "curtains")), ("The glass case", ("fill", "frame"))]   # the ceiling and the rug lead Look


def tour():
    """v28, from the optimisation plan: "a guided tour": the room's main views in turn, a caption each (numbers from geometry, so they
    follow the next round). set: choices shown for that stop only (put back after it)."""
    g = G
    s = g.summary()
    return [
        dict(view="room", title="The whole room", text=f"From above the window, the near wall cut away: the media wall, the breast, the door, the stairs and the dining cabinet, under a {g.CEIL:g} ceiling."),
        dict(view="wall", title="The media wall", text=f"Artisan oak in Card Room Green across the {g.ALC_W:g} cm alcove: the TV in line with the sofa, the turntable and the LP crates on the left, the consoles under the TV."),
        dict(view="dining", title="The dining cabinet, open", set={"site": "C", "dining": "six", "cab": "compact"},
             text=f"The table door swings back flat and the table folds down to {g.CAB['len_open']:g} × {g.CAB['top'][0]:g} for six. Folded, the table and all six chairs pack into {g.CAB['len']:.0f} cm of wall."),
        dict(view="sofa", title="From the sofa", text=f"About {s['view_dist'] / 100:.2f} m from the screen: the 55-inch fills about {s['view_angle']:.0f}° of your view, right for films and games."),
        dict(view="plan", title="From above", text="Everything to scale from the plan's own measurements. Drag to look round when the tour ends."),
    ]


PAGES_URL = "https://emmachilds98-wq.github.io/Demma-Home/plan.html"   # "Copy link to this view" always gives a link anyone can open


def svar_json():
    """v28: each suggestion's versions for room3d.js (colours) and Your picks (names)."""
    return json.dumps({k: [[v, n, c] for v, n, c in vs] for k, vs in ideas.SUGG_VARS.items()}, separators=(",", ":"))


def controls(gallery=""):
    """v25: the Tools panels. Same data-* hooks as v24's drawers (room3d.js binds to them), new containers: pill rows, preset tiles,
    round paint swatches. gallery: the HD pictures (build_viewer.gallery3d), shown under Views."""
    seg = lambda attr, items, lab, extra="": (f'<div class="grp"><span class="label">{lab}</span><div class="seg" role="group" aria-label="{html.escape(lab)}">'
                                              + "".join(f'<button type="button" data-{attr}="{k}" aria-pressed="false">{v}</button>' for k, v in items) + extra + "</div></div>")
    rows = []
    for k, lab, col in LIGHTS:
        cols = ""
        if col == "lamp":
            cols = "".join(f'<input type="color" data-col="lamp{i}" value="{c}" aria-label="Lamp bulb {n} colour">' for i, (c, n) in enumerate(zip(G.LAMP_HEADS_RGB, ("top", "middle", "bottom"))))
        elif col:
            cols = f'<input type="color" data-col="{col}" value="#ffe2b8" aria-label="{html.escape(lab)} colour"><button type="button" class="chip" data-colreset="{col}">Warm white</button>'
        rows.append(f'<div class="r3d-lv"><label for="lv-{k}">{html.escape(lab)}</label><input type="range" id="lv-{k}" min="0" max="100" step="1" data-lv="{k}">'
                    f'<output data-lvout="{k}">0%</output><span class="r3d-cols">{cols}</span></div>')
    TILE_SUB = {"evening": "Every light, low and warm", "bright": "Everything up", "cosy": "Low and warm", "film": "Films and games"}   # the tiles' second line, whole
    icons = {"evening": "wb_twilight", "bright": "light_mode", "cosy": "local_fire_department", "film": "movie"}
    tiles = "".join(f'<button type="button" data-scene="{k}" aria-pressed="false"><span class="ms" aria-hidden="true">{icons.get(k, "lightbulb")}</span><b>{html.escape(n)}</b>'
                    f'<span>{html.escape(TILE_SUB.get(k, d.split(":")[0].split(",")[0]))}</span></button>' for k, n, d, *_ in scenes.SCENES)
    lights = (f'<div class="r3d-livlights"><div class="grp"><span class="label">Presets (tap again to undo your changes)</span><div class="r3d-tiles" role="group" aria-label="Lighting presets">{tiles}</div></div>'
              # the whole room in two moves, before the light-by-light sliders
              '<div class="r3d-lvs r3d-top"><div class="r3d-lv r3d-master"><label for="lv-master">Brightness</label><input type="range" id="lv-master" min="0" max="100" step="1" data-lv="master"><output data-lvout="master">100%</output><span></span></div>'
              '<div class="r3d-lv r3d-master"><label for="lv-warm">Warmth</label><input type="range" id="lv-warm" min="0" max="100" step="1" data-lv="warm" class="r3d-warm"><output data-lvout="warm">warm white</output><span></span></div></div>'
              # item 13: your own scenes, next to the presets (this device)
              '<div class="grp" id="r3d-myscenes"><span class="label">Your own scenes</span><div class="seg" id="r3d-myscl"></div>'
              '<div class="seg r3d-find"><input type="text" id="r3d-myname" placeholder="Our evening" aria-label="Name for these lights" maxlength="24">'
              '<button type="button" class="chip" id="r3d-mysave">Save these lights</button></div></div>'
              f'<p class="r3d-boost" id="r3d-boost" hidden><span class="ms" aria-hidden="true">restaurant</span> The table\'s open, so bar 2 lights it.</p>'
              + '</div>'   # N304: the living room's own lights, then the time of day (every room's), then its fine-tuning
              + seg("tod", scenes.TOD, "Time of day")
              + '<div class="r3d-livlights"><details class="r3d-more"><summary>Fine-tune each light</summary>'
              '<div class="r3d-lvs">' + "".join(rows) + '</div></details>'
              '<div class="grp"><span class="label">Switch on or off</span><div class="seg" role="group" aria-label="Light box, laser, PC and curtains"><button type="button" data-tog="lbox" aria-pressed="false">IKEA light box</button>'
              '<button type="button" data-tog="laser" aria-pressed="false">Laser</button>'
              '<button type="button" data-tog="pc" aria-pressed="false">PC lit</button>'
              '<button type="button" data-tog="curtains" aria-pressed="false">Curtains drawn</button></div></div></div>')
    ideas_g = ('<div class="grp"><span class="label">Ideas (not in the plan)</span>'
               '<div class="seg r3d-grid" role="group" aria-label="Ideas, not in the plan">'
               + "".join(f'<button type="button" data-idea="{k}" aria-pressed="false" title="{html.escape(size)}">{html.escape(IDEA_SHORT[k])}</button>'
                         for k, _t, size, *_ in ideas.idea_options() if k != "cushions")      # the cushions are Decor's
               + '</div></div>')
    dec = {k: (lab, opts) for k, lab, opts in DECOR}
    MAIN_DECOR = (("rug", "The rug"), ("ceiling", "The ceiling (to try, for later)"))
    decor_main = "".join(f'<div class="grp r3d-decor"><span class="label">{html.escape(t)}</span><div class="seg" role="group" aria-label="{html.escape(t)}">'
                         + "".join(f'<button type="button" data-decor="{k}:{v}" aria-pressed="false">{html.escape(n)}</button>' for v, n in dec[k][1]) + '</div>'
                         + (f'<p class="r3d-hint2">{html.escape(CEIL_NOTE)}</p>' if k == "ceiling" else "") + '</div>' for k, t in MAIN_DECOR)
    decor_g = "".join('<div class="grp r3d-decor"><span class="label">' + html.escape(title) + '</span>'
               + "".join(f'<div class="r3d-decrow"><span>{html.escape(dec[k][0])}</span><div class="seg" role="group" aria-label="{html.escape(dec[k][0])}">'
                         + "".join(f'<button type="button" data-decor="{k}:{v}" aria-pressed="false">{html.escape(n)}</button>' for v, n in dec[k][1]) + '</div></div>'
                         for k in keys) + (f'<p class="r3d-hint2">{html.escape(CEIL_NOTE)}</p>' if "ceiling" in keys else "") + '</div>' for title, keys in DECOR_GROUPS)
    # the ceiling and the skirting (with the door and its frame) back in Look: the walls' colour, white, or any colour
    trims = "".join(f'<div class="grp"><span class="label">{lab}</span><div class="seg" role="group" aria-label="{lab}">'
                    f'<button type="button" data-{key}="match" aria-pressed="false">Same as the walls</button><button type="button" data-{key}="#f2efe8" aria-pressed="false">White</button>'
                    f'<label class="chip r3d-anycol">Any colour <input type="color" id="r3d-{key}" value="#f2efe8" aria-label="{lab}: any colour"></label></div></div>'
                    for key, lab in (("ceil", "The ceiling"), ("skirt", "Skirting, the door and its frame")))
    sugg_g = ('<div class="grp"><span class="label">Every suggestion, one by one (not in the plan)</span>'
              '<div class="seg r3d-grid" role="group" aria-label="Suggested furniture and decor">'
              + "".join(f'<button type="button" data-sugg="{k}" aria-pressed="false" title="{html.escape(size)}">{html.escape(SUGG_SHORT[k])}</button>' for k, _t, size, *_ in ideas.SUGGEST)
              + '</div><div class="seg r3d-allrow"><button type="button" class="chip" data-suggall="on">All on</button><button type="button" class="chip" data-suggall="off">All off</button></div></div>'
              # two or three versions of each, a row for every suggestion that's switched on
              '<div class="grp r3d-svars" id="r3d-svars"><span class="label">Choose a version</span>'
              '<p class="caption" id="r3d-svnone">Switch one on to see its versions.</p>'
              + "".join(f'<div class="r3d-decrow" data-svrow="{k}" hidden><span>{html.escape(SUGG_SHORT[k])}</span><div class="seg r3d-grid r3d-grid-s" role="group" aria-label="{html.escape(SUGG_SHORT[k])}: version">'
                        + "".join(f'<button type="button" data-svar="{k}:{v}" aria-pressed="false">{html.escape(n)}</button>' for v, n, _c in ideas.SUGG_VARS[k]) + '</div></div>'
                        for k, *_ in ideas.SUGGEST)
              + '</div>'
              '<div class="grp"><span class="label">Something of your own</span><div class="seg"><button type="button" class="chip" id="r3d-addfrom">'
              '<span class="ms" aria-hidden="true">add</span> Add a piece of furniture</button></div>'
              '<span class="caption">Then drag it where you like.</span></div>')
    HOUSE_ROOMS = {"house", "kitchen", "office", "bed2", "master", "bath"}   # reached through the 3D (the floors' row, a tap), not a list here
    views = "".join(f'<button type="button" class="chip" data-view="{k}" aria-pressed="false">{v}</button>' for k, v in VIEWS if k not in HOUSE_ROOMS)
    # client: "explore what could go next to the dining cabinet in the compact version": the wall between it and the pipe boxing
    BESIDE_SEG = ('<h3 class="r3d-sub">Beside the cabinet</h3>'
                  + seg("beside", [(k, v["name"]) for k, v in G.BESIDE["opts"].items()], f"The {G.BESIDE['len']:.0f} cm of wall by the pipe boxing")
                  + '<p class="caption">The table door opens here: '
                  f'{G.BESIDE["depth"]:g} cm deep at most. <button type="button" class="chip" data-view="beside">See it</button></p>')
    picks = ('<div class="grp r3d-picks" id="r3d-picks"><span class="label">Your picks</span>'
             '<p class="r3d-picklist" id="r3d-picklist" aria-live="polite">Nothing switched on yet: turn on an idea, a suggestion or a decor choice and it shows here.</p>'
             '<div class="seg"><button type="button" class="chip" id="r3d-pickcopy">Copy as a note</button>'
             '<button type="button" class="chip" id="r3d-picksave" hidden>Save for the next round</button><span class="r3d-hint2" id="r3d-pickst" aria-live="polite"></span></div></div>')
    paints = [(k, h, n.split(" No.")[0].split(" (")[0].replace("Farrow & Ball ", "").replace("Little Greene ", "")) for k, (h, n) in R.PAINTS.items()]
    walls = [("all", "All walls"), ("media", "Media wall"), ("breast", "Chimney breast"), ("door", "Door wall"), ("stairs", "Stairs wall"), ("window", "Window wall"), ("pc", "PC wall")]
    swatches = ('<div class="grp"><div class="r3d-painth"><span class="label">Paint</span>'   # the paints first; one wall from the list
                '<select id="r3d-wallsel" class="r3d-wallsel" aria-label="Which wall">' + "".join(f'<option value="{k}">{n}</option>' for k, n in walls) + '</select>'
                '<button type="button" class="chip" data-wallmatch="1" hidden>Same as the others</button></div>'
                '<div class="r3d-swatches" role="group" aria-label="Wall paint">'
                + "".join(f'<button type="button" data-paint="{k}" aria-pressed="false"><i style="--c:{h}"></i>{html.escape(n)}</button>' for k, h, n in paints)
                + '<button type="button" data-paintcustom="#2c5643" aria-pressed="false"><i style="--c:#2c5643"></i>Deep green</button>'
                '<label><i><input type="color" id="r3d-custom" value="#899081" aria-label="Any colour for the walls"></i>Any colour</label></div></div>')
    return {
        # Find flies to any piece or view, so nobody hunts through menus
        "views": '<div class="grp r3d-find r3d-findgrp"><label class="label" for="r3d-find">Find something in the room</label><div class="seg">'
                 '<input type="search" id="r3d-find" list="r3d-findlist" placeholder="The record table, the bar, the lamp…" autocomplete="off">'
                 '<button type="button" class="chip" id="r3d-findgo">Go</button></div><datalist id="r3d-findlist"></datalist></div>'
                 + f'<div class="grp r3d-tourgo"><div class="seg"><button class="chip" type="button" id="r3d-tourbtn" title="{len(tour())} stops, about a minute"><span class="ms" aria-hidden="true">play_circle</span> Take the tour</button>'
                 '</div></div>'
                 + f'<div class="grp r3d-lviews"><span class="label">Where you look from</span><div class="r3d-views" role="group" aria-label="Camera">{views}</div></div>'
                 # the lights live here now (they were their own tab): the presets, daytime, every light's slider and colour, the quality
                 + '<h3 class="r3d-sub" id="r3d-lightsh">Lights <span class="r3d-litst" id="r3d-litst"></span></h3>' + lights
                 + '<details class="r3d-more r3d-fold"><summary>More: moving round, pictures</summary>'
                 + '<h3 class="r3d-sub">Moving round</h3>'
                 # client: "make camera movement easier within the 3d render. being able to adjust height would be good"
                 + '<div class="grp r3d-move"><span class="label">Move round</span>'
                 '<div class="r3d-eyerow"><label for="r3d-eye">Eye height</label><input type="range" id="r3d-eye" min="40" max="220" step="5" value="160">'
                 '<output id="r3d-eyeout" for="r3d-eye">160 cm</output></div>'
                 '<div class="seg" role="group" aria-label="Eye height"><button type="button" data-eye="115">Sitting, 115</button><button type="button" data-eye="160">Standing, 160</button>'
                 '<button type="button" data-eye="210">High, 210</button><button type="button" data-level="1">Level the view</button></div></div>'
                 + seg("cam", [("orbit", "Circle round a spot"), ("look", "Look round from here")], "Dragging the room")
                 + '<div class="grp r3d-save"><button class="btn primary" type="button" id="r3d-save">Save as HD picture</button>'
                 '<span class="caption" id="r3d-savest" aria-live="polite">3840 × 2160, with shadows</span></div>'
                 + (f'<div class="grp"><span class="label">HD pictures (tap one to see it big)</span>{gallery.replace(chr(34) + "gallery" + chr(34), chr(34) + "gallery r3d-gal" + chr(34), 1)}</div>' if gallery else "")
                 + '<p class="caption">Tap a door, drawer, light or blind to work it.</p>'
                 + '<p class="caption">Drag to look round, pinch to zoom. Keys: WASD walk, Q E turn, R F up and down.</p></details>',
        # N285 (Emma, 24 Nov: "Share can be in settings"): the gear by the brand: Share, then what's rarely changed
        "settings": '<div class="grp"><button type="button" class="btn primary r3d-setshare" id="r3d-link"><span class="ms" aria-hidden="true">ios_share</span> Share</button>'
                    '<span class="caption">One link: this view, your sizes, colours, changes and ticks</span></div>'
                    + '<div class="grp"><div class="seg"><button type="button" class="chip" id="r3d-full"><span class="ms" aria-hidden="true">fullscreen</span> Full screen</button>'
                    '<button type="button" class="chip" id="r3d-help"><span class="ms" aria-hidden="true">help</span> Help</button>'
                    '<button type="button" class="chip r3d-keysb" id="r3d-keys"><span class="ms" aria-hidden="true">keyboard</span> Keys</button>'
                    f'<button type="button" class="chip ver" data-v="{_label()}" title="Get the latest version">{_label()} · get the latest</button></div></div>'
                    + seg("quality", [("hd", "HD, with shadows"), ("fast", "Fast")], "Quality")
                    + seg("labels", [("on", "Show"), ("off", "Hide")], "Labels on the room")
                    + seg("pad", [("on", "Show"), ("off", "Hide")], "Move buttons on the room"),
        # client: "upgrade the views and layouts area of the site to ensure it reflects our recent upgrades": grouped, the compact cabinet
        # first, with what goes beside it, how it opens, the floor it needs, and ready-made set-ups to try
        # Room, by place (the approved redesign): the set-ups, then one main choice for each place; the rest under More
        # the client: "Adjust and optimise the living room menu": a set-up first, the three things you open and shut side by side,
        # the plant stand's choice gone (it's decided), shorter words; Try options beside Save my plan at the foot
        "room": "".join([
            '<div class="grp"><span class="label">Set it for</span><div class="seg r3d-moments r3d-momrow" role="group" aria-label="Set the room for">'
            '<button type="button" data-moment="dinner">Dinner for six</button><button type="button" data-moment="film">Film night</button>'
            '<button type="button" data-moment="games">Games night</button><button type="button" data-moment="drinks">Drinks</button>'
            '<button type="button" data-moment="four">Lunch for four</button><button type="button" data-moment="morning">Morning</button></div></div>',
            # client: "interchange my current sofa and ottoman with this sofabed ... make the ui to switch between the sofa designs easy to find"
            seg("sofa", [("mine", "Yours"), ("bed", "Green sofa bed"), ("grey", "Grey corner")], "The sofa",   # N440: the BTM, to try
                '<button type="button" class="chip" data-showopen="bed"><span class="ms" aria-hidden="true">play_arrow</span> Watch the bed open</button>'),
            decor_main,   # N806: the rug and the rest of its things with its furniture (they were in Look)
            # client: "Make sure anything that I can remove can be re added via the ui menu": what's out of the room, a tap each to put back
            '<div class="grp r3d-outrow" id="r3d-outrow" hidden><span class="label">Taken out</span><div class="seg r3d-outl" id="r3d-outl"></div></div>',
            # the table, the media wall's drawers and the coffee table's top in one row of switches (V3.75: the lift-top's the plan's)
            '<div class="grp"><span class="label">The table, drawers and top</span><div class="seg r3d-switchrow" role="group" aria-label="The table, the drawers and the coffee table">'
            '<button type="button" data-dining="folded" aria-pressed="false">Folded</button><button type="button" data-dining="four" aria-pressed="false">Four</button>'
            '<button type="button" data-dining="six" aria-pressed="false">Six</button><button type="button" data-flip="drawers" aria-pressed="false">Drawers out</button>'
            f'<button type="button" data-flip="ctop" aria-pressed="false">{"Top up" if "liftcoffee" in G.FIRM["sugg"] else "Lid up"}</button></div></div>',
            '<details class="r3d-more r3d-fold"><summary>More: doors, curtains, options and ideas</summary>',
            seg("cabw", [("90", f"{G.CAB['top'][0]:g} wide (the plan)"), ("80", f"{G.CAB80['top'][0]:g} wide, four chairs")], "The table's width"),
            seg("tdoor", [("shut", "Shut"), ("open", "Open")], "The table door"),
            seg("chairs", [("cupboard", "Shut"), ("open", "Open")], "The chair door"),
            '<div class="grp"><div class="seg"><button type="button" class="chip" data-showopen="1"><span class="ms" aria-hidden="true">play_arrow</span> Watch it open</button></div></div>',
            seg("foot", [("off", "Hide"), ("on", "Show")], "The floor it needs, open"),
            '<div class="grp"><div class="seg"><button type="button" data-tog="curtains" aria-pressed="false">Curtains drawn</button></div></div>',
            BESIDE_SEG,
            decor_g, opts_html(), picks, ideas_g, sugg_g,
            '<p class="caption"><button type="button" class="chip" data-nav="ideas">Every idea, with pictures</button></p></details>',
            # item 13: "Save my plan"; v50, client: "Improve the save copy paste criteria and selection to get better info ... now
            # we have a lot of custom options": choose what goes in, read it, then share, copy or save it for us
            '<div class="grp r3d-tryrow"><button type="button" class="btn primary" data-myplan="1" aria-expanded="false" aria-controls="r3d-planbox"><span class="ms" aria-hidden="true">send</span> Save my plan</button>'
            '<button type="button" class="r3d-try" id="r3d-try" role="switch" aria-checked="false" title="What else could go in each place">Try options <i aria-hidden="true"></i></button>'
            '<span class="caption" id="r3d-myplanst" aria-live="polite"></span></div>'
            '<div class="r3d-planbox" id="r3d-planbox" hidden>'
            '<div class="r3d-setups" id="r3d-setups" hidden></div>'
            '<input type="text" id="r3d-planname" maxlength="60" placeholder="Name it, e.g. Our plan, 24 Oct" aria-label="A name for this plan">'
            '<fieldset class="r3d-planinc"><legend class="label">Put in</legend>'
            + "".join(f'<label><input type="checkbox" data-inc="{k}" checked> {t}</label>' for k, t in (
                ("picks", "Picks and costs"), ("setup", "The room's set-up"), ("colours", "Colours and decor"), ("lights", "Lights"),
                ("moves", "Furniture moved or added"), ("link", "A link to the room")))
            + '<label><input type="checkbox" data-inc="changed"> Only what differs from the plan</label></fieldset>'
            '<textarea id="r3d-plantext" rows="9" readonly aria-label="What will be sent"></textarea>'
            '<div class="seg"><button type="button" class="btn" id="r3d-plancopy"><span class="ms" aria-hidden="true">content_copy</span> Copy</button>'
            '</div></div>']),
        "measure": measure_panel(),
        "look": ('<div class="grp" id="r3d-finsch"><span class="label">Your plans</span><div class="seg" id="r3d-finschl"></div>'   # N221: colours, floors and furniture; N541: the whole build plan, named
                 '<div class="seg r3d-find"><input type="text" id="r3d-finschname" placeholder="Plan A" aria-label="Name for this plan" maxlength="24">'
                 '<button type="button" class="chip" id="r3d-finschsave">Save this plan</button></div></div>') + swatches + '<div class="grp"><span class="label">A feature wall</span><div class="seg" role="group" aria-label="A feature wall">'
                 '<button type="button" data-feature="breast">The breast in Green Smoke</button><button type="button" data-feature="media">The media wall in Green Smoke</button>'
                 '<button type="button" data-feature="none">All one colour</button></div></div>' + '<details class="r3d-more r3d-fold"><summary>More: the oak and the floor</summary>' + trims + '</details>'
                 # the house's ceilings, white or any colour (N265: here in Look, out of View)
                 + seg("hceil", [("white", "White")], "The house's ceilings",
                       '<label class="chip r3d-anycol">Any colour <input type="color" id="r3d-hceil" value="#f4f3ef" aria-label="The house\'s ceilings: any colour"></label>'),
    }


def opts_json():
    """v36: the option groups (ideas.OPTION_GROUPS) with what each item is, where it goes, its size and cost, and where to look."""
    import item_shots
    sug = {k: (t, size, c, where) for k, t, size, c, _why, where in ideas.SUGGEST}
    B = G.BESIDE
    extra = {"rail": ("An oak blanket rail beside the dining cabinet", f"{B['rail']['w']:g} wide, four 28 mm oak rails, 12 off the wall", (25, 45),
                      "On the wall beside the dining cabinet, under your black shelf: the open table door lies back over it while you eat."),
             "on": ("Your storage ottoman, the lid on", "76 × 76 × 45", None, "On the rug by the coffee table."),
             "off": ("Your storage ottoman, the lid off", f"{G.OTTO_GAMES['games']} square games and the cards inside", None, "On the rug by the coffee table."),
             # built in beside the cabinet, and the shoe cabinets in the same place
             "barbeside": ("A bar built in beside the dining cabinet", f"{G.BAR_BUILT['w']:g} wide, an oak counter at {G.BAR_BUILT['counter']:g}, {G.BAR_BUILT['front']:g} deep; {G.BAR_BUILT['bottles']} bottles", (110, 200),
                           "Between the dining cabinet and the pipe boxing, fixed to the wall and the floor. Set the drinks out before you open the table: the open table door lies back over it."),
             "shoes": ("Two shoe cabinets beside the dining cabinet", f"two IKEA TRONES {G.TRONES[0]:g} × {G.TRONES[1]:g} × {G.TRONES[2]:g}, about eight pairs", (25, 30),
                       "On the wall between the dining cabinet and the pipe boxing, behind the open table door's line.")}
    view = {"rail": dict(view="beside"), "barbeside": dict(view="beside"), "shoes": dict(view="beside"), "on": dict(eye=[300, 150, -60], at=[238, 30, -157], fov=50), "off": dict(eye=[300, 150, -60], at=[238, 30, -157], fov=50)}
    groups = []
    for key, title, mode, note, items in ideas.OPTION_GROUPS:
        its = []
        for v, label, setv in items:
            t, size, cost, where = sug[v] if v in sug else extra[v]
            a = item_shots.AIM.get(f"3d_sg_{v}")
            aim = view.get(v) or (dict(eye=a[0], at=a[1], fov=a[2]) if a else None)
            its.append(dict(v=v, label=label, set=setv, title=t, size=size, cost=list(cost) if cost else None, where=where, aim=aim))
        groups.append(dict(k=key, title=title, mode=mode, note=note, items=its))
    return json.dumps(dict(groups=groups), separators=(",", ":"))


def opts_html():
    """v36, client: "make sure its clear how to manage all these options in the 3D room": Extras opens on one row per need."""
    rows = ""
    for key, title, mode, note, items in ideas.OPTION_GROUPS:
        btns = ('<button type="button" data-opt="%s:none" aria-pressed="false">None</button>' % key) if mode == "one" else ""
        btns += "".join(f'<button type="button" data-opt="{key}:{v}" aria-pressed="false">{html.escape(label)}</button>' for v, label, _s in items)
        how = {"one": "Pick one", "any": "Switch on any", "lid": "Open or shut"}[mode]
        rows += (f'<div class="r3d-optrow" data-optgrp="{key}"><h3 class="r3d-sub">{html.escape(title)} <span class="r3d-optmode">{how}</span></h3>'
                 f'<button type="button" class="chip r3d-optsee" data-optsee="{key}" aria-label="See it: {html.escape(title)}"><span class="ms" aria-hidden="true">visibility</span> See it</button>'
                 f'<div class="seg r3d-grid" role="group" aria-label="{html.escape(title)}">{btns}</div>'
                 f'<p class="caption" data-optcap="{key}" aria-live="polite">{html.escape(note)}</p></div>')
    return ('<div class="grp r3d-opts" id="r3d-opts"><span class="label">Storage and a bar: your options</span>'
            '<p class="caption r3d-opthow">Pick one and the room shows it; <b>None</b> takes it away. Your picks and their cost show below.</p>'
            # everything off in one go, back to the plan as it is
            '<div class="seg r3d-optclear"><button type="button" class="chip" data-optclear="1"><span class="ms" aria-hidden="true">restart_alt</span> Clear all extras</button></div>'
            + rows + '</div>')


def picks_json():
    """v22: what "Your picks" needs to name and cost what's switched on (ideas.IDEAS and ideas.SUGGEST)."""
    out = {"ideas": {k: [t, c[0], c[1]] for k, t, _s, c, *_ in ideas.IDEAS},
           "sugg": {k: [t, c[0], c[1]] for k, t, _s, c, *_ in ideas.SUGGEST},
           "decor": {k: [lab, dict(opts)] for k, lab, opts in DECOR},
           "svar": {k: {v: n for v, n, _c in vs} for k, vs in ideas.SUGG_VARS.items()}}
    import costs, build_doc                                                              # the plan's total, for the plan bar
    ov = costs.overview(build_doc.TRACK); out["plan"] = [sum(r[1] for r in ov), sum(r[2] for r in ov)]
    out["version"] = build_doc.VERSION                                                     # named in a saved plan
    return json.dumps(out, separators=(",", ":"))


def _label():
    import build_doc                                                                       # N285: the version in Settings
    return build_doc.LABEL


def _money(lo, hi):
    return f"£{lo:,}–{hi:,}"


def hotspots():
    """v25: the six numbered stickers on the room. at: the anchor in room cm; n: the wall's normal (room coords, the side the camera
    must be on to see it face on; None for the sofa); cut: the dolls'-house cutaway that opens that wall (room3d.js updateCut);
    view: Fly here; chapter: Open in the plan. Facts come from geometry, ideas and the buy list, so they follow the next round."""
    import build_doc as B
    def ph(*names):
        lo = sum(r[4] for r in B.TRACK if r[2] in names and r[4] is not None); hi = sum(r[5] for r in B.TRACK if r[2] in names and r[5] is not None)
        return _money(lo, hi)
    g = G
    pc_z = (g.PC_Z[0] + g.PC_Z[1]) / 2
    rug_w, rug_d = g.RUG["x"][1] - g.RUG["x"][0], g.RUG["z"][1] - g.RUG["z"][0]
    # client: "drill down into tasks for each piece of the room when I click on them": six places, each card lists its pieces
    import pieces as P, chapters as C
    out = []
    for pid, name, hue, at, nrm, cut, view, chapter in P.PLACES:
        ps = [p for p in P.PIECES if p["place"] == pid]
        lo = sum(r[3] for p in ps for r in C.buy_rows(p["buy"])); hi = sum(r[4] for p in ps for r in C.buy_rows(p["buy"]))
        out.append(dict(id=pid, short=name, n=len(out) + 1, name=name, hue=hue, at=at, nrm=nrm, cut=cut, view=view, chapter=chapter,
                        facts=[f"{len(ps)} {'piece' if len(ps) == 1 else 'pieces'}", _money(lo, hi)],
                        pieces=[[("job-" if p.get("job") else "mk-") + p["key"], p["title"]] for p in ps]))
    return out


def progress_json():
    """V3.60 (N118): the ticks the last round kept (tools/pull_edits.py, house/client_progress.json), merged on every device by measure.js"""
    f = HERE.parents[1] / "house" / "client_progress.json"
    d = json.loads(f.read_text()) if f.exists() else {}
    d.pop("from", None)
    return json.dumps(d, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")


def section(gallery=""):
    """v25: the room as the home screen. The stage fills the screen; the stickers sit on it; the Tools pill (laptop) or the bottom
    bar's Tools button (phone, in build_viewer) opens the five panels; Edit room is a bubble beside them."""
    panels = controls(gallery)
    bubbles = "".join(f'<button type="button" class="r3d-bub" role="tab" id="r3d-dt-{k}" aria-controls="r3d-dp-{k}" aria-selected="false" data-drawer="{k}" style="--h:{h}">'
                      f'<i class="ms" aria-hidden="true">{ic}</i>{html.escape(n)}</button>' for k, n, ic, h in DRAWERS)
    drawers = "".join(f'<div class="r3d-ui r3d-dpanel" role="tabpanel" id="r3d-dp-{k}" aria-labelledby="r3d-dt-{k}" hidden><h2>{html.escape(n)}</h2>{panels[k]}</div>' for k, n, *_ in DRAWERS + [("settings", "Settings")])
    stickers = "".join(f'<button type="button" class="stk" data-hot="{h["id"]}" style="--h:{h["hue"]};--tilt:0deg" aria-expanded="false" aria-controls="r3d-pop" aria-label="{html.escape(h["name"])}" hidden>'
                       f'<b aria-hidden="true"></b><span class="t">{html.escape(h["name"])}</span></button>' for h in hotspots())
    sc = json.loads((HERE / "scene3d.json").read_text())
    photos = json.dumps((sc["room"].get("HOUSE3") or {}).pop("photo_tex", {}), separators=(",", ":"))   # the photos after the first picture
    data = json.dumps(sc, separators=(",", ":"))
    return f"""<div class="r3d" id="r3d">
  <div class="r3d-stage">
    <!-- V2.97 (N42): the view's buttons first, in the order they read across the top, then the 3D (Tab goes as the eye does) -->
    <div class="r3d-mini" role="group" aria-label="The view"><div class="r3d-floors r3d-rmode" id="r3d-rmode" role="group" aria-label="How to see the room" hidden><button type="button" data-rmode="stand" aria-pressed="false" title="Stand in it, first person: W S or the wheel walk, ← → turn, drag to look (a stick on a phone)"><span class="ms" aria-hidden="true">accessibility_new</span><span class="t">Be there</span></button><button type="button" data-rmode="above" aria-pressed="false" title="From above, the ceiling off"><span class="ms" aria-hidden="true">map</span><span class="t">Above</span></button></div><div class="r3d-floors" id="r3d-floors" role="group" aria-label="Floors" hidden><button type="button" data-hfloor="all" aria-pressed="true">Outside</button><button type="button" data-hfloor="first" aria-pressed="false">First</button><button type="button" data-hfloor="ground" aria-pressed="false">Ground</button><button type="button" data-hfloor="lower" aria-pressed="false">Lower</button></div><button type="button" class="r3d-minib" id="r3d-home" title="The whole house: pick a floor, then a room (H)"><span class="ms" aria-hidden="true">home</span><span class="t">Whole house</span></button><button type="button" class="r3d-minib" id="r3d-more" aria-expanded="false" aria-controls="r3d-menu" title="More ways to look"><span class="ms" aria-hidden="true">more_horiz</span><span class="t">More</span></button><div class="r3d-menu" id="r3d-menu" role="group" aria-label="More ways to look"><div class="r3d-mgrp" id="r3d-rmode2" hidden><button type="button" data-rmode="in" aria-pressed="true" title="In the room, wide"><span class="ms" aria-hidden="true">visibility</span><span class="t">Wide view</span></button><button type="button" data-rmode="alone" aria-pressed="false" title="The room on its own, the rest of the house away"><span class="ms" aria-hidden="true">deployed_code</span><span class="t">On its own</span></button></div><div class="r3d-mgrp" id="r3d-fview" hidden><button type="button" data-hfview="angle" aria-pressed="true" title="The whole floor from an angle"><span class="ms" aria-hidden="true">view_in_ar</span><span class="t">Angled</span></button><button type="button" data-hfview="top" aria-pressed="false" title="The whole floor from straight above"><span class="ms" aria-hidden="true">map</span><span class="t">Overhead</span></button></div><div class="r3d-mgrp" id="r3d-htogs" hidden><button type="button" class="tog" data-htog="hgarden" aria-pressed="true" title="Your drive, paths, fences and gardens"><span class="ms" aria-hidden="true">yard</span><span class="t">Gardens</span></button><button type="button" class="tog" data-htog="hstreet" aria-pressed="false" title="The neighbours' houses and gardens"><span class="ms" aria-hidden="true">holiday_village</span><span class="t">Next door</span></button></div><button type="button" class="r3d-minib" id="r3d-now" aria-pressed="false" title="Today: only the changes ticked done (tap again for your plan)"><span class="ms" aria-hidden="true">history</span><span class="t">Today</span></button><button type="button" class="r3d-minib r3d-bare" id="r3d-pick" aria-pressed="false" title="Hide labels"><span class="ms" aria-hidden="true">label_off</span><span class="t">Hide labels</span></button><div class="r3d-mgrp r3d-mset"><button type="button" data-mset="share"><span class="ms" aria-hidden="true">ios_share</span><span class="t">Share</span></button><button type="button" data-mset="settings"><span class="ms" aria-hidden="true">settings</span><span class="t">Settings and help</span></button></div></div><span class="r3d-break" aria-hidden="true"></span><div class="r3d-floors r3d-hrooms" id="r3d-hrooms" role="group" aria-label="Rooms" hidden></div></div>
    <canvas tabindex="0" aria-label="The whole house in 3D: drag to look round, scroll or pinch to zoom"></canvas>
    <img class="r3d-poster" data-art="3d_room" alt="" aria-hidden="true">
    <div class="r3d-msg" id="r3d-msg" role="status">Building the house…</div>
    <p class="r3d-cap sr-only" id="r3d-cap"></p>
    <div class="r3d-stickers" id="r3d-stickers">{stickers}</div>
    <!-- v39: your plan and its total; Try options shows what else could go in each place, with the change to the total -->
    <div class="r3d-planbar" id="r3d-planbar"><span class="r3d-plansum" id="r3d-plansum" aria-live="polite">Your plan</span></div>
    <button type="button" class="r3d-back" id="r3d-back" hidden><span class="ms" aria-hidden="true">arrow_back</span> Back to my plan</button>
    <div class="r3d-tour" id="r3d-tour" role="region" aria-label="Tour of the room" aria-live="polite" hidden><span class="r3d-tourn" id="r3d-tourn"></span><h3 id="r3d-tourh"></h3><p id="r3d-tourp"></p>
      <div class="acts"><button type="button" data-tour="prev" aria-label="Back one stop"><span class="ms" aria-hidden="true">skip_previous</span></button><button type="button" data-tour="pause" aria-label="Pause"><span class="ms" aria-hidden="true">pause</span></button><button type="button" data-tour="next" aria-label="Next stop"><span class="ms" aria-hidden="true">skip_next</span></button><button type="button" class="end" data-tour="stop">End the tour</button></div>
      <i class="r3d-tourbar"><b id="r3d-tourbar"></b></i></div>
    <div class="r3d-tour r3d-show" id="r3d-show" role="region" aria-label="Watch it open" aria-live="polite" hidden><span class="r3d-tourn" id="r3d-shown"></span><h3 id="r3d-showh"></h3><p id="r3d-showp"></p>
      <div class="acts"><button type="button" data-show="prev" aria-label="Back a step"><span class="ms" aria-hidden="true">skip_previous</span></button><button type="button" data-show="pause" aria-label="Pause"><span class="ms" aria-hidden="true">pause</span></button><button type="button" data-show="next" aria-label="Next step"><span class="ms" aria-hidden="true">skip_next</span></button><button type="button" class="end" data-show="stop">Stop</button></div>
      <i class="r3d-tourbar"><b id="r3d-showbar"></b></i></div>
    <div class="r3d-toast" id="r3d-toast" role="status" hidden></div>
    <div class="r3d-theirs" id="r3d-theirs" role="status" hidden><b>Emma's look</b><button type="button" data-lookkeep="1">Keep it</button><button type="button" data-lookmine="1">Back to mine</button></div>
    <div class="r3d-theirs r3d-hist" id="r3d-hist" role="group" aria-label="Undo and redo" hidden><button type="button" data-hist="undo" title="Undo (Ctrl+Z)">Undo</button><button type="button" data-hist="redo" title="Redo (Ctrl+Shift+Z)">Redo</button></div>
    <div class="r3d-pad" id="r3d-pad" role="group" aria-label="Move the camera (hold a button to keep moving)" hidden><button type="button" data-walk="tl" aria-label="Turn left" title="Turn left"><span class="ms" aria-hidden="true">rotate_left</span></button><button type="button" data-walk="f" aria-label="Walk forward" title="Walk forward"><span class="ms" aria-hidden="true">arrow_upward</span></button><button type="button" data-walk="tr" aria-label="Turn right" title="Turn right"><span class="ms" aria-hidden="true">rotate_right</span></button><button type="button" data-walk="u" aria-label="Up" title="Up"><span class="ms" aria-hidden="true">keyboard_arrow_up</span></button><button type="button" data-walk="l" aria-label="Step left" title="Step left"><span class="ms" aria-hidden="true">arrow_back</span></button><button type="button" data-walk="b" aria-label="Walk back" title="Walk back"><span class="ms" aria-hidden="true">arrow_downward</span></button><button type="button" data-walk="r" aria-label="Step right" title="Step right"><span class="ms" aria-hidden="true">arrow_forward</span></button><button type="button" data-walk="dn" aria-label="Down" title="Down"><span class="ms" aria-hidden="true">keyboard_arrow_down</span></button></div>
    <div class="r3d-pop" id="r3d-pop" role="dialog" aria-modal="false" aria-labelledby="r3d-pop-h" hidden><button type="button" class="x" aria-label="Close"><span class="ms" aria-hidden="true">close</span></button>
      <h3 id="r3d-pop-h"></h3><ul class="facts"></ul><ul class="r3d-pcs" aria-label="Its pieces"></ul><div class="acts"><button type="button" data-popgo="fly">Fly here</button><button type="button" data-popgo="plan">Read about it</button></div></div>
    <div class="r3d-pop r3d-act" id="r3d-act" role="dialog" aria-modal="false" aria-labelledby="r3d-act-h" hidden><span class="grab" aria-hidden="true"></span><button type="button" class="x" aria-label="Close"><span class="ms" aria-hidden="true">close</span></button>
      <h3 id="r3d-act-h"></h3><p class="st" id="r3d-act-st" aria-live="polite"></p><div class="acts" id="r3d-acts"></div></div>
    <div class="r3d-edit">
      <div class="r3d-editbar" id="r3d-editbar" hidden><button type="button" id="r3d-editdone" class="primary">✓ Done</button><button type="button" id="r3d-add">+ Add</button><button type="button" id="r3d-undo" disabled title="Undo (Ctrl+Z)">↶ Undo</button>
        <details class="r3d-editmore"><summary aria-label="More">⋯</summary><div><button type="button" id="r3d-layreset">Reset layout</button></div></details>
        <span class="r3d-hint r3d-hint1" id="r3d-edithint" hidden>Drag a thing to move it, its ⟳ to turn it. Tap a wall to paint it.</span></div>
      <button type="button" class="r3d-turnh" id="r3d-turnh" hidden aria-label="Turn it: drag round" title="Drag round to turn it (15° steps)"><span class="ms" aria-hidden="true">rotate_right</span></button><button type="button" class="r3d-turnh" id="r3d-sizew" hidden aria-label="Resize: drag to make it wider or narrower" title="Drag to resize its width"><span class="ms" aria-hidden="true">width</span></button><button type="button" class="r3d-turnh" id="r3d-sizeht" hidden aria-label="Resize: drag to make it taller or lower" title="Drag to resize its height"><span class="ms" aria-hidden="true">height</span></button><span class="r3d-selmeas" id="r3d-selmeas" hidden></span>
      <div class="r3d-addlist" id="r3d-addlist" hidden></div>
      <div class="r3d-sel" id="r3d-sel" hidden><b id="r3d-selname"></b><span class="r3d-size" id="r3d-selsize"></span><button type="button" data-sel="turn" title="A quarter turn; against a wall it stays against it">⟳ Turn</button><button type="button" data-sel="turn45" title="An eighth of a turn">45°</button><button type="button" data-sel="turn15" title="15°; hold Shift for 5°">15°</button><button type="button" data-sel="wall" title="Push it to the nearest wall, its back to the wall">⇥ Back to the wall</button><span class="r3d-nudge" role="group" aria-label="Nudge it 5 cm (Shift: 1 cm)"><button type="button" data-sel="nl" aria-label="Nudge it left">←</button><button type="button" data-sel="nu" aria-label="Nudge it away">↑</button><button type="button" data-sel="nd" aria-label="Nudge it nearer">↓</button><button type="button" data-sel="nr" aria-label="Nudge it right">→</button></span>
        <label>Colour <input type="color" id="r3d-selcol" value="#888888"></label><span id="r3d-swatches" hidden></span>
        <button type="button" data-sel="copy" hidden>Copy</button><button type="button" data-sel="remove">Take it out</button><button type="button" data-sel="done">Done</button></div></div>
  </div>
  <div class="r3d-welcome" id="r3d-welcome" role="dialog" aria-labelledby="r3d-wh" hidden><h2 id="r3d-wh">Welcome home</h2><ol><li><span class="ms" aria-hidden="true">ads_click</span><span data-wk="in"></span></li><li><span class="ms" aria-hidden="true">360</span><span data-wk="look"></span></li><li><span class="ms" aria-hidden="true">touch_app</span><span data-wk="change"></span></li></ol><div class="r3d-wbtns"><button type="button" class="primary" data-wgo="in"><span class="ms" aria-hidden="true">door_front</span>Walk in</button><button type="button" data-wgo="look">Look round</button></div></div>
  <div class="r3d-dock"><button type="button" class="r3d-toolsbtn" data-tools-toggle aria-expanded="false" aria-controls="r3d-panel"><span class="ms" aria-hidden="true">tune</span>Tools</button>
    <div class="r3d-bubbles" role="tablist" aria-label="3D room controls">{bubbles}
      <button type="button" class="r3d-bub" id="r3d-editbtn" aria-pressed="false" style="--h:25" title="Move, turn, recolour, remove and add things; tap a wall to paint it"><i class="ms" aria-hidden="true">edit</i>Edit</button>
      <button type="button" class="r3d-bub r3d-planb" data-nav="plan" style="--h:300" title="Plan, Build and Buy"><i class="ms" aria-hidden="true">checklist</i>Plan</button></div></div>
  <div class="r3d-panel" id="r3d-panel" role="region" aria-label="3D room controls" hidden><button type="button" class="r3d-px" data-tools-toggle aria-label="Close the tools"><span class="ms" aria-hidden="true">close</span></button>
    <div class="r3d-pscroll">{drawers}</div>
    </div>
</div>
<script type="application/json" id="picks-data">{picks_json()}</script>
<script type="application/json" id="scene3d-data">{data}</script>
<script type="application/json" id="scenes-data">{scenes_json()}</script>
<script type="application/json" id="lightrules-data">{rules_json()}</script>
<script type="application/json" id="svar-data">{svar_json()}</script>
<script type="application/json" id="opt-data">{opts_json()}</script>
<script type="application/json" id="tour-data">{json.dumps(dict(stops=tour(), pages=PAGES_URL), separators=(",", ":"))}</script>
<script type="application/json" id="hotspots-data">{json.dumps(hotspots(), separators=(",", ":"))}</script>
<script type="module">{room3d_src.js()}</script>
<script type="application/json" id="progress-data">{progress_json()}</script>
<script type="module">{(HERE / "measure.js").read_text()}</script>
<script type="application/json" id="photo-data">{photos}</script>
<script>{DRAWER_JS}</script>
<script>setTimeout(() => {{ const r = document.getElementById("r3d"), m = document.getElementById("r3d-msg");
  if (r && !r.classList.contains("ready") && !r.classList.contains("nogl")) m.innerHTML = 'The 3D room needs a moment, or your connection blocked its 3D library. The <a href="#plan" data-go="views">drawn views</a> show every option.'; }}, 20000);</script>"""


def standalone(path=HERE / "room3d_test.html"):
    css = "body{margin:0;background:#fbf6ec;font:15px system-ui}"
    path.write_text(f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                    f'<title>Room in 3D</title>{IMPORTMAP}<style>{css}{CSS}</style></head><body><div class="wrap">{section()}</div></body></html>')
    return path




if __name__ == "__main__":
    print(standalone())
