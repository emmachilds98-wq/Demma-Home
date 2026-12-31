# Notes from the threads: how things work, what bit us, what's left

What the agents learned while doing each task, so a new team doesn't find it again from zero. Until 8 Nov 2026 these lived only in
the project's memory, outside GitHub. Facts about the house are in `house/HOUSE.md`, the client's choices in `docs/DECISIONS.md`,
what's true now in `docs/STATE.md`. Two older reviews are in `docs/archive/reviews/` (the 6 Nov upgrade review and mobile audit, both at V2.44).

## Short top (read this; the sections are for when you touch that part)
- **Sandbox:** jsDelivr is blocked: `npm ci`, then `THREE_LOCAL=node_modules/three` for any browser run (section 1).
- **CI red?** Read the failing job's log once. "Bake the light" timing out means the page never started: load `index.html?nobake` and read the page errors.
- **The 3D is one scope:** 34 parts joined in order; a new top-level name can clash (`checks.py` `names`); no new line over 200 characters.
- **No new lights or shaders** without the speed budget (`tools/perf_budget.json`); reuse `FIN.mat3` materials and glow cards (section 3).
- **Finishes are slots** (`23_finish.js` `SLOTS`): a new choice is a row there, so Share, Send, undo and Changes carry it (section 6).
- **Merging side by side:** claim the row, one row a PR, `ship.py` takes the version (section 2).
- **Comments say what and why, not when:** no version tag at a comment's head (`lean` fails a new one); history is HISTORY and git. A headless run serves the site with `localcdn.serve(dir)`.
- Contents: 1 the sandbox · 2 merging · 3 speed · 4 the house beside its photos · 5 the features, where they live · 6 finishes and furniture.

## 1. Working in the sandbox
- **Merging from a cloud session (2 Dec, N360–N364):** `ship.py`'s `gh pr merge` is refused (GraphQL); after it pushes the version, merge with `gh api -X PUT repos/emmachilds98-wq/Demma-Home/pulls/N/merge -f merge_method=merge` (wait for `mergeable_state` to leave `unknown`). A `:root` token swap: keep the `:root` block itself literal (a `--ink: var(--ink)` loop turns the page black).
- **One import line, one name (2 Dec, V5.01):** `vendor.addons()` builds the import map from `import { X } from "three/addons/..."` lines; it now reads several names on a line, but a red "Bake the light" (waiting for `R3D.ready`) is first a page that never started: load `index.html?nobake` and read the page errors.
- **three.js:** jsDelivr is blocked. `npm ci` gives the local bundle; for the browser checks set `THREE_LOCAL` to an unpacked
  `three` package (`node_modules/three` after `npm ci`). fonts.googleapis is reachable.
- **Python:** `pip install -r media-wall/requirements.txt` (it pins `playwright==1.63.0` to match the browser in `/opt/pw-browsers`;
  set `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`). Test scripts use `localcdn.route(pg)` and `pw.launch(p, pw.GL)` from `media-wall/src`.
- **Speed of a run:** the full `tools/checks.py` takes over 10 minutes here: run it in the background. CI takes about 35 minutes (8 of them the bake, when it runs).
- **Merge to live (N399, 16 Dec):** main publishes in about 2 to 3 minutes with the newest kept bake (a changed shell takes the mean bounce), then the `bake` job bakes afresh (about 5 minutes) and `deploy-baked` publishes again. The speed budget (`sizes`) only warns on main: an overrun blocked every deploy from 13 to 16 Dec. A red bake or `sizes` on main never takes the site down; fix it from the log.
- **Software graphics:** headless Chromium draws with SwiftShader, 0.25–3 s a frame, and has no `KHR_parallel_shader_compile` (the
  iPhone's Safari has it since 14.5). Frame times mean nothing; count shaders, uploads and draws a frame. Key tests count frames, not sleeps;
  to test frame-time logic, fake the rAF timestamp (+30 ms a frame) in an init script.
- **Faking a device:** Playwright at 393 × 852, DPR 3, `isMobile`, `hasTouch`, an init script that answers "Apple GPU" for
  `UNMASKED_RENDERER` (0x9246), or an RTX 5070 for the PC's HD path. Wrap WebGL `linkProgram`, `texStorage2D`, `drawElements` and rAF
  to count compiles, uploads and draws per frame. Tag the shadow pass by wrapping `shadowMap.render`.
- **No shader built:** dump `R3D._dbg.gl.info.programs` (name | cacheKey) before and after; after must be a subset.
- **A free camera:** `R3D.set({aim})` keeps the camera in the view's room. Set `R3D._dbg.camera.position` instead, in metres:
  world = (−x/100, y/100, z/100) from the model's cm (x mirrored). Raycast `R3D._dbg.scene` (every parent visible) to see what a pixel is.
- **Touches:** Playwright's touchscreen only taps; for drags, pinches and twists send CDP `Input.dispatchTouchEvent` (a
  `new_cdp_session`, `touchStart` / `touchMove` / `touchEnd` with `touchPoints`). The rig's ~1 s frames fold quick moves into one
  `pointermove`, so a flick is sent as `PointerEvent`s from the page. Chrome hands each finger's move on as its own
  `pointermove`, so a two-finger gesture must wait till both have moved before it decides what it is (N52's tilt read as a pan).
- **Textures:** CC0 sites (Poly Haven, ambientCG) and GitHub release downloads are blocked; new textures are made in
  `house/textures/build_textures.py` (`--finishes`).
- **Glaze and lippage (N84):** a normal map's step is 1/127.5: a tile's tilt under about 0.01 doesn't show; 0.012–0.02 a tile breaks the reflections as real lippage does.
- **Background colours (N115):** `scene.background` as a colour is the clear colour: straight to the screen it shows as typed, but through
  the HD composer it's tone mapped (AgX at the exposure, 0.4 in a room) and comes out much darker; pass the colour through AgX's inverse
  (`19_view_controls.js` `agxIn`). A background texture in sRGB is never tone mapped on Fast (three r160 sets `toneMapped` off for it)
  but is through the composer; a linear one is tone mapped on both. Test both paths: `?ao` forces the composer in the sandbox.
- **Testing a link's `#share=` (N118):** going from the page to the same address with only a new `#...` doesn't reload it (Playwright's
  `goto` too), so nothing reads the link: go to `about:blank` first. Serving `_site` with `python3 -m http.server` for several browser
  contexts stalled on the photos; abort `tex/`, `photos.` and the fonts in a test that needs no picture, and wait for `domcontentloaded`.
- **Matching the fog (N169):** three mixes fog after the colour conversion, with `fogColor` in the screen's space when drawing to it and linear into a render target (`refreshFogUniforms`). A custom shader that must match the fog (the sky's haze, `11_lights.js` `skyHaze`) mixes at the same point and sets its colour the same way in `onBeforeRender`; a plain copy of `fog.color` comes out too blue on Fast.
- **Ticks (N118):** every tick store saves through `localStorage.setItem`; `measure.js` wraps it for the five keys in `TICKS` and times
  each changed key (`demma-ticks-at`). A new store of ticks only needs adding to `TICKS` (and `pull_edits.TICKS`, `tick_val`).
- **Comment trims (N176, N179):** prove nothing changed by building `--fast` before and after and comparing `_site/index.html` byte for byte. A comment inside a shader's template text ships with it (and esbuild then renames identifiers too): leave those or accept the change.
- **Git:** force-push is refused. After a merged PR, restart the branch from `origin/main` (a fast-forward push works).
- **The gallery:** `tools/gallery.py _site` shoots fixed views; a before/after pixel diff proves a code trim changed nothing.
  `--catalogue k,k` puts catalogue pieces in the garage (`_shots/catalogue.jpg`). Bedding needs a viewport over 700 px (`clothBox` is skipped on `LOWD`).

- **The picture check (N190):** build main into one folder and the branch into `_site`, then
  `python3 tools/gallery.py --diff <main's site> [--views house,room]`: a line a view with the share of pixels that moved (more than 8 in
  a channel), `_shots/diff/<view>.jpg` (main | branch | where in pink). The same build twice moves 0.00%, so a code-only change should too.
- **The names check (N191):** `checks.py`'s "names" joins the 3D's parts (`_shots/room3d.js`) and runs ESLint's recommended rules
  (`tools/eslint.config.mjs`). A page global the 3D reads (`window.X &&`) goes in that file's globals.

- **Baked light (N195):** `python3 -m pip install bpy==5.3.0` (Blender as a module; Python 3.13 only), then
  `python3 house/bake.py --size 2048 --samples 64` after a build; on by default on an HD path (`HI`; `?nobake` to compare). On for everyone it must be in the page before the house's warm-up, or every house material is built twice (#306: 112 shaders on the first picture). A mesh of a baked material without baked UVs reads the atlas' (0,0), kept as the mean bounce, so joins and pieces laid later match. The export reads the page's own
  meshes (`houseG`, named for it) in the order the page builds them, so a bake belongs to one build of the 3D. Blender's merge drops
  slivers of no area: each corner carries its own index (`oci`) so the UVs map back. The raw light is kept in `_shots/bake/` to write
  again without baking. On for everyone since V4.35: `start()` waits (2.5 s at most) for `BAKE.p` before building anything, and only a bake in hand then (`BAKE.use`) is applied; one that lands later would rebuild every house material (#306's 112 shaders). A material that shares another's program on purpose (the concrete's plain key in the living room's view, `garageFloor`) stays out of the bake (`bake.py` `SHELL`): baked, its key was its own and the hitch walk caught it built mid-walk (#307's merge, #308). On CI the bake takes about 8 min (4 cores); here about 16 with other work running. three.js 0.187 lights in physical units: the sun 80 lux beside a lamp of a few candela, hence the fourth-root curve.
- **KTX2 (N196):** GitHub's basisu can't be built here (cloning works; building it was refused) and its release binaries are blocked; npm's
  `ktx2-encoder` (basisu 2.x as WebAssembly, MIT) runs under Node, here and on CI alike (`npm ci`). Made from our JPEGs, KTX2 can't be
  sharper than them: per 1024² photo, UASTC came out 5–9 times the JPEG's bytes (46–56 dB against it), ETC1S about 1.2 times (35–40 dB,
  like a JPEG at 60). ETC1S normal maps flattened the roof's tiles (the gallery showed it): reliefs and roughness stay JPEG. What it buys
  is the chip's memory (a 1024² colour photo 1.4 MB as BC7, 0.7 as ETC2, 5.6 as RGBA with mips) and no decode on the page. To read a
  KTX2 back in Node (to measure it), run three's `basis_transcoder.js` through `new Function(...)`: it declares `BASIS`, exports nothing.
  SwiftShader takes BC7 (`bptcSupported`); its transcodes are slow (45–60 s for all on the RTX path with the box loaded), so `gallery.py`
  waits till the photos stop landing; a test that counts compressed textures must wait as long.

## 2. Merging when threads run side by side
- **Merge only with `ship.py` (28 Dec, PRs 628 and 623):** two PRs merged straight through `gh api .../merge` took no version and no HISTORY line, and their threads reported the version that was next at the time (V6.88, V6.91), which other PRs then took. `ship.py` itself never repeats a number (it merges main, takes main + 0.01, retries if main moved). After `ship.py` prints "merged", report the version it printed.
- **Merging a chain of stream PRs (27 Nov):** check out each PR's own branch under its own name (`git checkout -B <branch> origin/<branch>`), not a short local name: `ship.py` pushes to the local branch's name, and a short name pushed a stray branch (`s397`) the sandbox can't delete. Conflicts were only in `REAL_PLAN.md` rows (take main's file, then the PR's own row) and the budget file's long note (main's note plus the PR's sentence). `lean` fails a merge that adds a line over 200 characters: split it. A draft PR must be marked ready before the merge call.
- **Push everything at once (22 Nov 2026):** three rounds lost work to usage limits (N219's shop pieces, N221's saved looks, an iPhone fix, V4.41 once), each committed or merged only on the machine that stopped. Every commit is pushed when made; helpers push their own branch after each step; a merge is pushed straight away. To keep a running PR's CI, push to another branch (your own, or the helper's) and fold it into the PR with the next push.
- **Versions at merge only (N248, N249).** If the PR's merge is refused because main moved, run `ship.py` again: a clash only in the version lines takes main's and the next number. Only the lead touches `VERSION`, `docs/HISTORY.md`, `docs/STATE.md`'s version line and
  `docs/HANDOVER.md`'s headings, and only through `python3 tools/ship.py "words"` at merge: it merges main, takes the next free version,
  writes those lines, runs the quick checks, pushes and merges. A row's own PR edits only its row's files and its plan row. STATE's
  version line holds the current version only; what each version did is HISTORY's one line. Numbers lost in races are simply skipped.
- **A helper's brief (A5),** pasted into every helper's prompt: "Work in your own worktree on your own branch `claude/<session>-n###`
  (from `tools/claim.py N###`). Push after every commit. Touch only the row's files (its row names them); never VERSION, HISTORY, STATE
  or HANDOVER. Per change: `python3 tools/checks.py --quick` and `python3 house/privacy_check.py`, nothing longer. Never write the
  house's address. Hand back the branch name and the last pushed sha."
- **A PR that conflicts with main gets no CI** (no merge ref): merge main first. A draft PR once got no runs until marked ready.
- **Docs-only PRs** skip the browser jobs (the workflow's "Only documents changed?" step) and take no version.
- **Flaky checks:** `browser (site)` "Measure didn't keep the number typed" was a fixed wait against Measure's 600 ms debounce;
  #135 waits for the saved row. Draw counts in CI vary: once `rtx draws_house 817 > 640` against 569 locally and on main, and once
  `iphone draws_living 945 over 295` locally. Re-run before hunting a cause; screenshots are in each run's `screenshots-site` artifact.
- **`20_go.js` split (V4.37, N194):** older notes, comments and plan rows that say `20_go.js` mean one of `20_1_house_materials.js`
  (`HTEX`, the palette `FIN`, `finish`, `garageFloor`, `liftBlack`), `20_2_house_outside.js` (plants, trees, the street, `worldUV`),
  `20_3_house_shade.js` (`houseShade`, `pieceShade`, `edgeShade`, `joinBuild`), `20_4_house_build.js` (`buildHouse`, `bakeApply`) or
  `20_5_go.js` (`buildSun`, `start`, `R3D`). Cut at top-level statements, so the joined script is the same byte for byte.
- **Moulded shapes (N694):** `o.loft(m, rings)` skins rings of points (`rring`: a rectangle with round corners), kept among the lathes, so moving, swapping, solids and Measure work as they do for a turned shape. **Seams (N692):** a pale dashed line where two wall pieces meet is the hidden end of one of them touching the edge, not a crack: `splitBox` cuts it away.
- **CI's caches are per branch:** a PR's bake (and renders) aren't reused by main after the merge, so main bakes again (about 8 min). Local browser checks here take 40+ min on 4 cores with helpers running: let CI measure, run `checks.py --quick` locally.
- **The 3D's parts share one scope** (`room3d_src.py` joins them): a new top-level name can clash (`shown` once stopped `R3D.ready`
  ever firing). Put a `// note` at a line's end only: one put mid-line in a one-line statement commented out the rest of it.
- **Moving a top-level name between parts (N203):** a `let` (or `const`) moved to an earlier part is always safe (it only leaves its
  dead zone sooner), unless its starting value needs something made later. Moved to a later part, it is safe only if nothing the script
  runs while it loads reaches it before the new place: everything else waits (`start()` waits for the bake; listeners, timers and
  observers run after the script). To check, parse the joined parts with espree and eslint-scope (both from `npm ci`), take the code
  run at load before the new place (top-level statements, and callbacks handed to `forEach` and the like, not to `addEventListener`,
  timers, `then` or observers), follow the functions it calls, and look for the name in what is reached. Each part now sets only its
  own `let`s; what two parts set is in `GS`. Keep it so: a new `let` set from another part goes in `GS` or moves to the part that sets it.

## 3. Speed: what was done, how, what's left
- **Gardens on by default (27 Nov, V4.122):** the whole house drew 250 with Gardens on, 160 off. The extra was `HFLOOR.out` (the drive, lawns, walls, fences, slabs: about 90 pieces, many sharing a colour's material). `joinStill()` (20_4) joins the plain ones per material and shadow setting after `OUTLAZY.out` builds them: 201. What's left is one-of-a-kind materials and instanced trees; joining further means one material for several colours (vertex colours). To count draws by group fast, a 30-line probe that loads `check_site.py` as a module and evaluates `R3D.perf().calls` beats a full `check_site.py` run. Local shader counts are not CI's (phone 29 here, under 20 on CI): budget `shaders_first` from CI's log, draws from either.
- **The hitch walk (N177, V4.9):** its own check (`checks.py --only hitch`, `check_site.py --hitch`, its own CI job: inside the site job it took that past 40 min). `check_site.py` `HITCH_INIT`/`HITCH_WARM`/`HITCH_WALK`. A faked clock must move `performance.now()` with the
  rAF time (each frame 1/144 s on, time inside a frame as it passes): faking only rAF's timestamp left tweens started from `performance.now()`
  with a negative k, and the camera flew off to x = 287 km. A link inside three's `compile`/`compileAsync` is the warm-up's (on a PC it builds
  beside the page) and doesn't count; one used on the frame the draw linked it does. Wrap `renderBufferDirect` to name what drew it (the
  shadow pass goes through it too). New shadow maps (2048² render targets) are sometimes made going down to the lower floor: allocations,
  not photos, so not counted; worth a look if a PC still stutters there.
  N180 (V4.14): `compileClipped`'s shadow stand-ins once went only with the pieces on show; a hidden piece's sun shadow then built
  mid-walk. They now take the same pieces as the colours: a new kind of piece that casts needs nothing more.
  N182 (V4.20): three keys every shader, a shadow's too, by the count of lights on (`numPointLights` and the rest), and the house
  has two sets (the whole house's; with the living room's lights on). `compileClipped` keeps each set it meets (`LITS`) and asks for the
  shadows in all of them. To name a mid-walk shader, diff its `gl.info.programs[i].cacheKey` against the warm-up's (index 33 on is the lights).
- **The first picture (N12, N13, N14):** photos sent a few at a time (`upStep`, `gl.initTexture`; `texPut` disposes every clone first:
  they share GL storage); the house's materials always carry 6 clip planes (`houseClip`) so a cut builds no shader; `compileClipped`
  (`01_renderer`) asks for shaders grouped by plane set, each group primed by a light-less speck (`prime`); `postWarm`, `texWarm`,
  `preDraw` warm the composer, photos and shadows; only what the landing shows is built first, the rest after the picture (`warmRest`).
- **Room to room (N35):** `14_views_walk` `warmNear` warms a room within 1.5 m (`warmRoom`). three 0.160's shared `_depthMaterial`
  keeps the program of the first object drawn per light state, so stand-in depth materials (`depthMat`) cover every (side, map) mix.
  Walking hall → living room → landing → lower floor built 36 shaders on the frame that drew them; now 1.
- **From the house (N54):** warmSwitch only ran standing in a room, so picking the living room from the house built its 58 (its
  36 lights) on the spot; `warmHouse` visits it and each floor (`hfloor`) off screen, `livShow()` first (it's put away from outside).
  A cube camera's pass with `localClippingEnabled = false` builds a whole set of 0-plane shaders: move the planes aside instead
  (`roomEnv`). Find such shaders by diffing `gl.info.programs` cacheKeys before/after a step: index 48 + 2 per define is
  `numClippingPlanes`. `check_site` `SPOT` counts programs first used on the frame they were linked (rAF and WebGL2 wrapped).
- **A hidden card name (N124):** some browsers give no renderer name ("WebKit WebGL", "Mozilla"): `BIG_GPU` was false and the PC took the
  unknown-computer path (lowRes resize on every drag, no composer). `MASKED` treats a computer with no maker in the name as a card. Test by
  spoofing `getParameter` for 0x9245, 0x9246 and 0x1F01. Send's `gpu` reads `hidden` then.
- **Moving (N11, N17):** the page draws only when something changes (`17_render_loop` `need`). Damping is frame-rate free (`DAMP`).
  A slow phone walks without the shade and glow, then draws at 1.5× (`phoneCap`).
  N240 (V4.56): a real card steps down too: moving frames over 28 ms (`MV`, gaps under 250 ms only, so CI's seconds-long frames never
  count) set `slowDev`, and its walk, look or drag draws at 0.6× (0.75 at least) until 0.25 s still (`sizeRenderer(true)`: the
  sharpness only, the lens kept). The walk runs on the frame's real time to 0.25 s in steps of 0.05 (`walkSteps`). To compare two
  versions' per-frame work, `git archive` the old one into the scratchpad, build both, read `R3D.perf()` calls/triangles and the rAF
  callback's own time after a short key walk: software graphics' frame gaps (seconds) say nothing.
- **Draws (N16, N37):** `20_go.js` `put()` sorts a floor's merged meshes by room (`userData.rooms` spans); `09` `roomCull` cuts rooms by
  draw range through a door graph (`RLINK`). `HBUILD` makes one draw per (group, material); from outside `joinBuild` joins floors and
  `houseJoin` sets one draw range. The house opens in 188 draws (was 287). Left: rooms gained little (frustum culling already did most);
  the landing's ~380 on a phone is the living room down the stairwell; HD draws about twice (the GTAO normal pass). Next: the living
  room's own draws, or the GTAO pass.
  N47 (V3.12): the living room's fixed parts one draw a material (`04` `bucket`, `mergeStatic` on the cabinet, stairs, chairs). What's left
  standing in it (phone 235): the house round it ~60 (`G#65`, `roomCull`), the record table under the coffee table 19 and the pouf 22
  (07, nested groups `mergeStatic` skips), the shell's suggestion groups ~33 (07, 10), the walls a draw each paint (each wall its own
  material, so Look can colour one). `check_site.py`'s `draws_living` sometimes reads the house's number (185) on the PC and iPhone paths: the view hadn't landed; count a frame yourself. V3.26: its `still()` now waits for a frame drawn since (CI's frames take seconds, so 600 ms read the fly's last frame, house and room both: 770–945).
- **Fewer draws (N193):** count a frame's draws by owner before changing anything (patch `gl.renderBufferDirect` for one frame from the
  main camera, name each mesh by its movable, option, part or house material; the shadows' pass left out). From outside the house the
  doors and lids at rest were 32 of 196 and the shade bands 26 (a transparent `DoubleSide` material draws twice: back, then front);
  inside the living room nearly every piece has its own material, so a join there saves little. `BatchedMesh` is a new shader variant:
  merged geometry keeps the count. `forceSinglePass` builds one `DoubleSide` program in place of the back and front pair (no more
  shaders); only for a material whose two passes blend the same in either order (black shade). A merged copy that a part must leave
  while it moves: empty its span (degenerate triangles, `addUpdateRange`) and show the part's own meshes, as `joinOut`; map a tap's
  `faceIndex * 3` back through the spans (`joinSrc`). Hidden insides (a shut cabinet) are free draws: hang the visibility on the doors' anims.
- **Plain pieces in one draw (N424, `20_3` `plainMat`):** in `joinBuild`, house materials alike but for colour, roughness, metalness and
  reflection share one material that reads those from each corner; the span keeps each piece's own material (taps, doors, Look), and
  `plainSync` copies a change before the next draw. A material with its own shader, glow or see-through stays apart, as must any that a
  switch hides by `material.visible` (add its key to `PLAIN_NOT`). A new house piece in a plain colour costs no draw. Comparing pictures:
  wait for the photos first (up to 5 minutes on software graphics), or wood shows flat and looks like a fault.
- **Pieces that move, at rest (V3.77, N153):** `13_edit_room.js` `restMerge(g, live, skip)` copies a piece's parts (its own meshes and
  its moving groups at rest) into one mesh a material and shows it while every part is at rest; the moving groups show only while one
  moves (the sofa bed's `RS`, the chaise's lid). A part's anim must call the switch (`sync()`), or it moves hidden. Nested groups that
  never move are better merged at build (`lazyVis(g, build, true)`); a material made per item (`own(c)` in a loop) can't merge: share them.
  What a phone draws standing in the living room, by piece: patch `gl.renderBufferDirect` for one frame and tally each mesh's movable,
  option (`SUGG_G`) or house key: `python3 tools/draws.py`.
- **A hidden material is still compiled (V3.77):** `material.visible = false` hides a mesh but the start's warm-up (`compileClipped`)
  still builds its shader for the first picture (V3.76's bulb glow: 21 to 22). Hide the meshes (`mesh.visible = false`): the idle
  warm-up (`precompile`) builds hidden meshes' shaders after the first picture.
- **Bytes (N2–N4, N25, N32, N43):** photos a hashed JPEG each in `_site/tex`, kept across versions (`demma-keep`); half-size set for
  `LOWD` phones; esbuild minifies the page; icon font subset; sheets in their own file; fonts don't block; no texel finer than a 4K
  screen shows (`build_textures.PX`, `--slim`). Tried and dropped: lower JPEG quality (3–8 dB lost for 5–10%), progressive JPEGs.
  `sw.js` waits 1 s for the page (`WAIT`, N562; was 2), then serves the kept copy (tested with a local server whose delay is set by a `.txt` file).
  N109 (V3.58): `PX` takes one picture of a key too (`road_nor`); `--slim` re-saves in place, then the gallery pixel-diff proves it (mean
  difference under 0.1 of 255). A view's nearest distance decides: a floor 1.6 m, the outside's relief 2–4 m, the road the drive's width.
- **Photos and lamps (N870 to N873):** sending a photo must not ask for a picture each, nor wait for the warm-up: `upStep` sends what's on
  screen first and shows it every 0.3 s; between those pictures one frame has nothing to draw, which is the warm-up's turn (N756). Compare two
  builds one at a time, never side by side: together they read three times apart, alone twice. A light at nought still costs its full
  shading in three's loops: `directLight.visible` is its own word for "adds nothing" (01 softLamps). Don't undo either when touching lights.
- **Opening (N560 to N562, V6.46):** a file only the module names is found late: page, `room3d`, three, the tables, the bake's list, its data
  were six steps one after another. A new file the start waits for goes in `EARLY_JS` (and is asked for only where it's used). Software graphics build shaders
  on the page's thread, so a timer or an import in that wait fires late there; `loadPhotos()` is called straight, not by a timer. What the start costs
  the processor here (about 1.4 s): the living room 0.6 (hidden from outside, N563), the house 0.6. The service worker isn't registered on
  http: register it by hand from a probe to test it.
- **The loop stopping (N610):** headless Chromium sometimes gives two frames running the same time. A site check where the camera never moved
  (eye still at 1461, turned +0.000, `said ''`) was most likely this (never caught in the act on CI), not a slow machine. To force it: wrap `requestAnimationFrame` before the page
  loads and hand one callback the last time again.
- **KTX2 (N196, was N22/N31 and #133):** the colour photos also as KTX2 (ETC1S), made at build by npm's `ktx2-encoder` (basisu as
  WebAssembly: no binary to build), cached in `.ktx2cache`; three's `KTX2Loader` (its own file, three from the one bundle) and basis
  transcoder (0.58 MB) copied into `_site`; the compressed data put into the same texture objects so no shader changes; JPEG fallback.
  The tint must stay at build (compressed textures can't be tinted on the page). Section 1 has the numbers.
- **Lean code (N28, N41):** method: join the parts (`room3d_src.js()`), run ESLint 9 `no-unused-vars` on the one file (install ESLint
  in a scratch folder, not the repo), read each part, grep every name across `media-wall/src`, `tools`, `house`, `projects` (`R3D.*`
  hooks are called by `shot3d.py` and `check_site.py`), prove with the gallery. N48 (V3.05) cut 12, 13, 14, 16 and 20's;
  `movable`'s `_flat` stays by place (04 and 07 pass it). N120 (V3.67): `optC`, 19's `d.cab`, bar 2's six copies (`BAR2` is one bar now),
  page.js's `user`/`need`, fit.py's four functions defined twice (pyflakes: "redefinition of unused"). ESLint finds nothing more in the
  joined room3d file. Left: 15's `LOOK_STR` `cab`; pyflakes' unused locals in fit.py, build_viewer.py, room3d_page.py, plan_ui.py, model.py.
  N176 (V4.7): `checks.py` `lean` now watches for it. A comment-only trim is proved by esbuild: the joined parts minified (`--minify-whitespace
  --minify-syntax`) before and after must be byte-identical; a one-line comment goes at the end of the line it explains.

- **One light a wall (N455, 17 Dec):** the bake's islands each carry their own grain, so a wall built of pieces showed a line and two shades. `bakeFlat` (20_4) groups the paint, ceiling and artex triangles by room (the palette's map), side and line, gives each group one block in a strip under the atlas (the canvas 17/16 the atlas' height; every other uv1's v × 16/17) holding the mean of its pieces' light. A new baked shell key that should be even joins `BK_FLAT`. The test without Blender: `bake.write` with a made-up atlas and random UVs over `bake.export`'s meshes.
- **Ceilings not yellow (16 Dec, Emma: "the lighting keeps making ceilings appear yellow"):** the house's ceilings and slopes (`finPatch`, finKind 1) keep the light's brightness but 80% of its tint is taken out at `opaque_fragment` (warm bulbs, the bake's floor bounce, the hemi's brown ground), so a ceiling reads as its chosen colour; walls and floors keep the warmth. Don't warm the ceilings back through the lights.
- **A room's light (N80):** `applyLight` zeroes every light but the fill in a room of the house; it must leave the house's own (`userData.houseLight`) and the sun alone, as `placeRoomLights` runs before it, not after (a second change of a light left rooms lit by the fill alone). To compare a room with the living room, shoot both and take the mean grey (about 150 is the living room's by day).
- **A material that's lost (N82):** a key with no row in `model.MATS` draws as `mat3`'s grey `#cccccc`, matt, with no error. A `# note` mid-line in that dict once dropped three (V3.14 to V3.32). To check: every quoted first argument of `o.box`/`o.prism`/... in `model.py` against `model.MATS`; a raycast in the page shows `material.color` `cccccc`.
- **One light (N63):** to compare rooms' light, shoot each view (`R3D.set({view, tod, quality})`, 3.5 s) at 640 × 400 with the UI hidden
  and take the mean grey: the rooms' own colours spread it about ±20, so look for a view outside that. A light that's always visible
  (the sun, `skyFill`, `hemi`) can change intensity or colour freely (no shader); `visible` or a new light rebuilds them. In Fast the living
  room has no window light, so `skyFill` (otherwise 0 there) fills it. After setting a light by hand, `dispatchEvent(new Event('resize'))` to redraw.

- **The GPU at rest (N93, V3.41):** the loop draws only when `need` is set, so a busy card while still means something keeps setting it. Measured on the client's PC (headless Chrome `--use-angle=d3d11`, a temp profile, CDP; wrap `bindFramebuffer` and the draw calls to count frames drawn to the screen, and sum `\GPU Engine(*engtype_3D)\Utilization Percentage`): with no welcome the house warms in about 6 s and then draws 0 frames a second. The welcome's `controls.autoRotate` drew every frame (three's turn is a step a frame, so a 155 Hz screen spun 2.6× too fast); now `SPIN` in `17_render_loop.js`. Anything new that animates on its own should go through the same cap.

- **Seen through an opening (N188, V4.27):** `09_house_views.js` `wellCull`, run from `scene.onBeforeRender` for the main camera, leaves
  out of that draw (layer 0 off) a living-room piece the eye can't see down the stairwell and a piece out of doors it can't see through
  any window or outside door of a room seen (`outPorts`). The test (`seenThrough`) projects a box's corners from the eye onto an opening's
  plane and keeps it if their bounds touch the opening; a box not wholly beyond the plane is kept. It only ever over-draws. The shadows'
  redraw (`gl.shadowMap.render`, wrapped) turns them back on first: three makes the camera's list before the shadows, so they still cast.
  The check: before/after screenshots at fixed eyes must match once settled (a piece first drawn takes a frame or two to match).
  The landing's stop pushed the site job past its 40 minutes, so the HD paths' speed budget (iPhone, RTX) moved to the hitch job
  (`check_site.py --hitch`, in CI two jobs: `hitch-speed` and `hitch-walk`, N654; `_shots/perf-hitch.json`); the site job keeps the phone's and the PC's Fast paths.

- **three.js 0.187 (V4.29, N192):** `PCFSoftShadowMap` is gone (PCF with each light's `shadow.radius`); `RoomEnvironment` lights its
  room at 900 where 0.160 used 5 without a renderer (`studioRoom` in `09` sets 5 and its lamps plain); the sky draws its own clouds and
  lost 0.160's tone curve (our patch in `11_lights.js` keeps the curve and the haze, and leaves the sun's disc out of the outdoor light).
  Shaders are keyed on `hasPositionAttribute` and `vertexNormals`, and the shadow maps use basic depth packing: the warm-up's stand-ins
  (`postWarm`'s plane without normals, `depthMat` without RGBA packing, `10_plants`' leaf depth) must match what is drawn, or the real
  shaders get built mid-walk (the hitch check). To compare shader lists between builds, record `R3D._dbg.gl.info.programs` (name and
  cacheKey) at `r3d-first` with the GPU spoofed as `check_site.py`'s PERF_INIT does.
- **First-picture budgets (V4.32, V4.34):** anything that adds a mesh or a material at open (a scheme's fittings, curtains or prints; a
  light map arriving after the warm-up) shows in `shaders_first` and `draws_house` on the Fast paths or the HD ones. Measure with the
  site and hitch checks before merging; CI is slower than a sandbox, so a race that passes locally can fail there.

### The speed budget's note (why each number in `tools/perf_budget.json` is what it is)
- **HD ahead on a phone (N994):** `hdAs(fn)` runs `fn` as HD would have it (the lights' set follows `S.quality`), so shaders can be asked for while Fast shows; the dot they're drawn into has the real target's samples, as Metal finishes a shader per sample count at its first draw. To test it: open without `?hd`, click `[data-quality=hd]`, count `__spot` (0 at the switch; software graphics then steps back to Fast by itself). `?hd` skips it, so CI's iPhone path still opens straight in HD.
V2.75 (N26): the speed budget. tools/checks.py fails a round that goes over: 'site' (tools/check_site.py) measures the paths, 'sizes' the built files. Each number is V2.74's plus about 10%. Lower one when a round wins; raise one only on purpose, saying why in the PR. Measured numbers: _shots/perf.json. V2.87 (N35): shaders_first +1 for Fast (phone, computer): the speck that sets a group's cutting planes before its shaders are asked for (one tiny shader, no lights, kept), so none of the group's own is built on the spot. V2.98 (N37): draws_house lowered to the new numbers plus about 10% (188 phone and PC, 189 iPhone, 371 RTX). V3.04 (N46): the RTX's draws lowered to the new numbers plus about 10% (the shade reads the picture's depth: no second pass; 190 house, 387 living room); the iPhone path runs without the shade in software graphics, so its numbers stay. V3.09 (N54): shaders_spot, the HD paths' shaders built on the frame that first drew them, from the whole house into the living room once the house has warmed it (was 58 on the RTX path, 27 on the iPhone's; now 0). V3.12 (N47): draws_living to the new numbers plus about 10%, the living room's fixed parts one draw a material (a frame standing in it: phone 246 to 235, PC 364 to 350, iPhone 260 to 249, RTX 387 to 373). V3.58 (N109): photos_mb 9.5 to 8.7, six pictures no view needs at full size made 512 (the road, the lawn's, brick's, hessian's and cord's relief): 9.5 MB to 7.9. V4.2 (N166): the house on its own (V4.1, N157) draws about 187 on every path (it was about 204) and builds two shaders fewer first: draws_house 210 to 205 on each path; shaders_first phone 21 to 20, computer 22 to 21, iPhone and RTX 54 to 44. The living room's stay (CI reads them higher than a local run). V4.27 (N188): draws_landing, a frame's draws standing on the landing (the stairwell in view), new: the measured numbers plus about 10% (phone 229, PC 232, iPhone 244, RTX 250; it was about 380 before the stairwell's pieces were drawn only where seen). N196: ktx2_mb, the colour photos also as KTX2 (6.08 MB, plus about 10%), fetched instead of their JPEGs (photos_mb) where the chip takes them: a visit counts only the set it fetched (first_visit_mb); three_mb 0.95 to 0.96, the 4 KB of three's names the KTX2 loader takes from the one file (its own copy of them was 250 KB more). N193: draws_house and draws_landing to the new numbers plus about 10% (a door or lid at rest and the floors' shades in the house's join, the shades one pass, the lawn one draw, the cabinet's insides not drawn behind a shut door): house 196 to 146 phone and PC, 197 to 147 iPhone, 195 to 148 RTX; landing 233 to 204, 236 to 207, 247 to 217, 254 to 226 (a local run). The living room's fell under 10% and stay. V4.45 (N216): shaders_first +1 for Fast (phone 20 to 21, computer 21 to 22): each room's woodwork (skirting, doors, frames, radiators) reads the palette, one program the three share (finish3); the HD paths' 44 hold it. V4.49 (section 27): phone first_visit_mb 5.8 to 6.0: the page 60 KB bigger (1.16 to 1.22 MB) for the customisation Emma asked for (the 142 shop pieces' data 24 KB, swap, add, her own piece, saved looks, the living room's swaps); CI measured 5.86 on #318. Loading the shop data only when a card opens would save 24 KB: a row if the phone path needs it. N237: shaders_first back to phone 20, computer 21: the ceilings join the bedding's and the woodwork's program (one key, finish1; the white roughness map they lacked), measured 19 on the phone path (20 before, 21 for the computer before); first_visit_mb stays 6.0 (5.89 a local run, 5.87 CI): the customisation's code is read at the start (saved looks applied), so loading it on a card's first tap is a row of its own. N284: no budget raised; main had gone over in the V4.60-V4.72 burst (no browser run finished): N271's weathering built 3 programs at the first picture (4 on HD, the roof baked), now one (the garage's slab in it, the roof out of the bake): measured phone 20 to 19, computer 22 to 20, iPhone and RTX 47 to 44 (local, baked); the Plan's Sources list (121 KB) fetched when it comes into view: phone first_visit_mb 6.07 to 5.94. N310 (Emma, 27 Nov: Gardens on by default, her fences, drive and paths always there): the whole house drew 250 with Gardens on (160 off); the gardens' plain pieces now one draw a material (joinStill, 20_4): 201 measured; draws_house phone and computer 161 to 222 (201 plus about 10%); the computer's shaders_first 21 to 31 (CI read 30: the gardens' own materials at the first picture). The HD paths passed on CI and stay. N324: three_mb 0.96 to 0.78: the area lights' tables (247 KB) a file of their own, fetched only where an area light shows (HD); the one file 0.71 MB, 178 KB zipped (was 282). N377 (3 Dec): the phone's shaders_first 20 to 27: the gardens (N310, on by default) reach the phone's first picture too (CI read 29); the outside's materials now carry the house's six far cutting planes (`noCut`, 20_2), so they share its shaders (29 to 25 measured), the rest is the gardens' own (as the computer's 21 to 31). N376 (3 Dec 2026): the iPhone's and the RTX's draws_house 162 and 163 to 222, the phone's and the computer's since N310 (Gardens on by default: the whole house 205 with the gardens, as on Fast); the RTX's landing back inside 249 (460 to about 246: from upstairs the living room drawn only where the stairwell shows it, as off a real card, and the display case's fills one draw a material). The iPhone's and the RTX's shaders_first 44 to 60: Gardens on added 14 on HD (local 38 to 52; CI 58 and 55 before N377 shared the house's planes with the outside). 16 Dec 2026: photos_mb 8.7 to 9.2: V5.42's textures (rugs, boxes, roof felt, fences, porch tiles) measured 8.93 on CI, and the failed build left the live site on V5.38 for three days.

- **N711, a Send link's `err`**: the error log (`r3d-errors`) keeps the last 20 across visits and versions, so a count alone can be weeks old. Count and Send now take this version's only, each with its first words and file:line (`R3D.errBrief`); `pull_edits.py --link` prints them. A spoofed RTX in SwiftShader showed none in her base: a real card's error needs her link's lines.

## 4. The house beside its photos
- `tools/compare.py` pairs a photo with a view (`PAIRS`; a second photo of a room is `<view>_<what>`, e.g. `hall_front`);
  `tools/camfit.py` fits the camera. A sweep can't find the bathroom or the master: they need hand starts (`camfit.START`, solved from
  the photo's corners) and the bathroom door open (`compare.OPEN`).
- **The lens cap:** the page's `fitFov` caps a tall view at 95° and reads `aim.fov` as a 16:9 lens, so a phone's 0.5× photo (about 108°
  on a tall photo) can't be matched. Put the key in `compare.TRUE_FOV` / `LENS` and start near 108° (portrait) or 90° (landscape).
- **A hand start (N49):** read a few points whose room cm are sure (a wall's four corners, a ceiling corner, a fanlight, a switch) off the
  photo on a pixel grid, then solve the eye, turn, tilt and roll at the photo's lens by least squares (scipy, in a scratch folder); a
  wall seen square on gives its own sizes by its four corners alone (a homography). A wide (landscape) 0.5× photo is about 90° up.
  Clutter and the client's planned furniture fool `camfit`'s edge score: check the side-by-side by eye.
- The outside photos are wide-angle and distorted, so fits don't converge: read heights as shares of drive-to-gutter in one column of
  the picture; the first floor's sills and heads (0.71 / 0.96) are the ruler.
- The kitchen-from-the-landing photo couldn't be fitted and was dropped. Bedroom 2 is the music room: no bed there.

- **The top floor's inner walls (27 Nov):** `model.first_walls` draws them as whatever lies between the rooms (every bit inside the
  outline in no room is wall; rooms that touch get 4 cm from the smaller room), so each face sits on its own room's edge and takes that
  room's paint (Look, Room → Walls). Don't go back to each room drawing half of each gap: where an edge faced two rooms the halves
  missed or ran past each other (slots, other rooms' colours). The other floors still use `walls_for`'s halves.

## 5. The site's features: where they live
- **Her base reaches a device once (N770):** `seedBase` (08_house_edits.js) copies `house/base_edits.json`'s rows only on a device's first visit, so a base row changed later never reaches her phone. To take one back, list it under `dropped` (row id: the value seeded): a device still holding exactly that value loses it once. Moving a piece with another: `on=` (a rider) in `model.py`.
- **The house menu** (N801, `27_house_menu.js`): the dock's Rooms opens the cards' own box (`#r3d-act`, class `hm`) with a head: a tab a room (`HM_FLOORS`), then Designs · Walls · Floor · Lights · Changes. Its cards are ids in `GS.actId`: `dg:<room>` (Designs by part), `dg:<room>:<key>` (a group: a KOPT slot, or cook, hob, fridge, rug, plant, ideas), `fin:`, `hlit:`, `win:`, `ups:`, `hout:`; `hmId` turns the old `here:` and `fin:<room>:1xx` ids into them. `hmGo` is a tab's journey, `hmSync` (from `dockSync`, `brandPlace`) moves the tab when you walk. Anything that shut the card on a room change calls `actLeave`, not `closeAct`, so the menu comes along. The living room's panel (`#r3d-dp-room`) is moved into its tab and back (`hmLiv`).
- **A new design:** a group in `KOPT()` (`22_kitopts.js`) with `room`, `name`, `plan`, `part` and its choices, and its slot in `23_finish.js` SLOTS; the menu shows it by itself. To swap a piece out, list it in the "now" choice only.
- **The dock** (N304, `25_dock.js`): body `dock-room` in a house room; Measure puts the room's `data-mroom` group first. The living room's own lights and tour are `.r3d-livlights`, `.r3d-tourgo` (hidden in `hv`).
- **Look's rows** (`23_finish.js`, `S.fin[room]`): 0–3 walls, 4 ceiling, 5 floor, 6 bulb, 7 lux, 8 fitting, 9–10 outside, 11–16 the
  living room's walls by name, 17 the woodwork (the living room's skirting and door in its Look; any other room's through the palette, N216), 18 rug, 19 curtains, 20 bedding, 21 picture, 22 picture's wall, 23 plant,
  24–25 wallpaper, 26–27 panelling (N57; `finWallRun` gives any wall its face, openings and ceiling line), 28 storage ideas, 29 the slopes
  (N214: none with the ceiling, `walls`, or a colour), 30 on each wall as built (N214: 30 + its number in the house file's
  `finish_walls[room]`, `[side, line from, to, along from, to, m²]` from `surfaces.walls`), 70 on each window (N227: 70 + its number
  among its room's windows, `winsOf`, from the house file's `windows_in` matched to its window item; `"kind.finish"` or `"none"`, no colon:
  `pull_edits` keeps `[\w.-]` only). A new slot goes in `finClean`, the Paste filter, `roomUps` and a cost in `UPC`; a slot that isn't a
  colour must stay out of `finApplyAll`'s palette loop and This room's clearing of the 30s (both now stop at 70).
  **A window** (N227): a tap on its glass, frame or what's on it opens `win:<room>:<j>` (`winAt`, before the piece's card; The frame
  goes to that). None set, a window shows the room's old curtains (19), else the plan's (bedroom 2's and the office's roller blinds:
  `winPlan`). Her own hides the plan's blind by folding its vertices to a point (`winPlanHide`, the blind is merged into the floor's
  mesh; back while Hold to compare). Its inside face is the window item's room side (a dormer's frame sits 25 in from the room's edge).
  `HBUILD` is wrapped so a floor rebuilt by an edit (it clears the floor's group) gets what's laid on it again (`finFloorApply`).
  Each wall (N214): `finAt` finds the wall a tap is on as the shader does (its side, then the line within 2 cm and the span within 2);
  This wall sets it, This room and Whole house set 0–3 and drop the 30s; a side with more than one says "the west wall (2 of 3)"
  (`finWallName`); a face under 15 cm or 0.1 m² (a return, a strip) is on none and keeps its side's colour. `check_model.py` checks every
  face lies on one wall. Wallpaper and panelling still go on a side (`finSide`). A ceiling with slopes (`finish_areas[room].slope`) has
  Slopes on its card; a tap on a slope opens it.
  A floor (N209) has three sources: the plan's (`plan_finishes.json`, merged into `S.fin` once a version, so it reads like a pick), the one
  laid now (`finish_areas[room].fk`, from `surfaces.by_room`) and theirs; Changes counts any but the one laid now, the card prices only theirs. The garage (`FIN_OWN`) keeps its slab.
  Her own colours (N213): a wall's card takes a code (`data-finhex`, `finHex`: `#` optional, three digits doubled; its `change` sets
  it, and Enter sends one: a value set by a script never fires `change` on blur); `finName` calls a colour that's neither a paint nor the plan's (`finPlanHex`) "your colour #3A6B5A"; "Yours"
  (`finMine`) is read from her rows each time, nothing new kept. The look link's `fc` carries each room's slots 0–4, 9, 10, 17, 29 and the 30s (`finLook`) that
  differ from the plan's (the plan's scheme is merged into `S.fin`, so the link leaves those out); `fl` the floors.
  The palette (`20_1_house_materials.js` `FIN`): a row a room, 32 columns: 0–3 the sides, 4 ceiling, 5 bedding, 6 woodwork (N216: `skirting`,
  `door_white`, `woodwork`, FIN.kind 3, found in the house's own frame as the bedding is, so a swinging door keeps its room), 7 the slopes
  (a ceiling's fragment with its normal 0.2–0.95 up), 8 on each wall's own: 8 + side × `FIN.WK` (6) + its number on that side
  (`FIN.cols[room]`). `FIN.walls` (a float texture, a row a room, `WK` a side) holds each wall's line and span; the walls' shader loops
  its side's 6 to find it. Same programs, no new draws; more than 6 walls a side would need `WK` raised (`check_model` fails first).
- **Changes and costs** (`16_cards.js`): `UPC` rough UK costs (E, Nov 2026; a floor per m²), `roomUps(room)` a room's changes, card id
  `ups:<room>`; done ticks in `localStorage` `dh-done` (this device only, not in Send); `upsAll()` gives the total for Plan and Measure.
  The 3D's `qs` is scoped to its root: use `document.getElementById` for the sheets' elements.
- **The catalogue** (`08_house_catalogue.js`): every piece has a `ref` to a `fit.SOURCES` row and a short `src`; `checks.py` sizes fails
  a piece with none. Soft edges come from the material (`20_go.js` `ROUND`/`CLOTH`).
  **A swap** (N217) is drawn at the new piece's own size (`swapBox`/`pieceBase`: its back where the old one's was, from the same end of
  its wall if that was within 10 of the room's, else from its middle; a chair centred and facing as the old one did), so a swapped piece's
  `w`, `h`, `along` rows read from that base (`pieceNow`, `pieceDelta`, `setPiece`) and a new swap clears them. What swaps is
  `HSWAP_OF` by id (a decor `rug` too). `fitWhy(id)` is the page's fit check for any changed piece (the swap card and `pieceLine`): the
  room's walls (its box, the notches where it's L-shaped, the knee walls), the slope or ceiling (`model.headroom`), the doors' swings
  (`opening.swing` in the house file; N230: as it opens, `model.swing_into` and the page's `swingInto` the same sums: rays from the hinge every 2° to `deg`, a bifold's reach half its width past 45°, the astroid below) and the walks (`storage_ideas.reserves()` named "walk"),
  all from `R.HOUSE3.fit` (`export3d._fit`), then `clashes`; a rug only the walls. A new walk goes in `reserves()` (the model check keeps
  the storage ideas clear of it too). **Riders:** a piece that stands on or hangs from another is `o.item(..., on="host")` (the house
  file's `on`); `riderBox` moves it with its host (the same offset from the host's back-left corner, the same height over its top) and
  hides it when the host is taken out, or the new top is under less than 90% of it (hung: when it no longer meets it); a turned host
  turns it too (N230: worked out on the host's box before its turn, turned round the host's middle, drawn as an edit with that `turn`). Riders
  are bedroom 2's monitors, interface, 88-key, headphones and mic on the L desk and the office's two screen setups on its desk; not the
  office lamp (its light would stay behind). N230: two of a thing are two items (`kitchen.stool`, `kitchen.stool2`; a number on the id:
  `HSWAP_OF`, `hcSoft` and the walk's soft pieces allow it); a seat kind (`hcSeat`: chairs, stools) swaps centred, facing as before.
  A kind with no house pieces (bar stools) gets real ones as rows in `house/data/N219_catalogue.json` (read date, the listing's W × D × H).
  **Adding** (N218): the add card's kinds are chips, ‹ › goes through that kind (`hcAddOf`); `addSpot` puts a new piece (and each piece
  picked for it) back to the room's wall nearest the tap where `roomWhy` and the pieces find it clear, stored as the row's `x, z` on the
  wall line (0.5 in), which `syncAdds` reads back as against that wall. The space kept clear (`fit.keep`, from `reserves()`) names the
  piece it's for (the Kallax's drawers), which that piece may take. **Real pieces and her own** (N219): `house/data/N219_catalogue.json` (the
  research, 142 pieces) is read by `fit.shop_pieces()`: each its own `fit.SOURCES` row under `fit.shop_key` (a hash of its page and name,
  so a row in Send or a link keeps meaning it; one page can sell two sizes), and by `export3d.shop_row` into `R.SHOP` (its kind, a look for
  the builder, its materials from the finish's words, a door or drawer count). `08_house_catalogue.js` puts them in `HCAT` (`shop`, `p`,
  `url`), drawn by `hcMake` with the house's materials only (no new shader at the first picture); they join the swap lists by kind and
  `HCAT_ADD`. A card's line is `hcLine` ("86 × 50 × 87 cm · Fits · £103 · Habitat"), its tray a chip a shop and the shop's page
  (`hcShopTray`). Her own piece lives in its row's value, `own|<look>|<material>|W|D|H|<name>` (`hcOwn` checks each part and registers it
  in `HCAT` the first time it's read: `syncAdds`, `heOk`), so the look link and Send carry it with no new row shape; `ownPut` rewrites it
  and stands it back where it fits (`addSpot`). Twelve materials (`OWN_MATS`, hex from `house/model.py`); `pull_edits` lists both,
  with an added piece's other rows, and lists any row it can't read by its item's id (never its value).
  **The living room's swaps** (N220, `13_edit_room.js` top): the house file has no living-room items, so a swap there is
  `S.layout[id].sw` (an `HCAT` key of the piece's kind: `LIV_SWAP` by movable id, `LIV_SWAP_T` by an added piece's `CATALOGUE` type),
  drawn by `livSwapDraw` from the catalogue piece's own builder (`C.b`, as `hcBuild` calls it) into the movable's pivot, in
  `livHm` materials (the house material's colour on the room's kinds: oak grain, cloth weave; made on the first swap, so nothing new at
  the first picture). `placeAll` draws what `S.layout` says, so undo, reload, As it is and the look link (`sw`, checked) follow.
  `livWhy` is its fit line (the room's walls, the pieces it wasn't over as planned). The card is N217's `swapCard` (`lswap:`,
  `data-lswapgo`). Not in Send: the living room's Edit never was (its layout rides the look link and Save my plan).
  **House edits in the look link** (`he` in `lookOf`): each edits row
  as `[item, field, value]` (an add with its room, x, z, y), every one checked by `heOk` on the way in (as `pieceNow` and `syncAdds` read
  rows) and put into Measure's store, once it is up (a link opens before `measure.js` has run).
- **Lamps:** `survey_data.LAMPS` → `model.room_lamps`; the viewer reuses the room lights' uniforms (no rebuild). **Shade under pieces:**
  `model.piece_shade`, moved with edits (`08_house_edits.js editedFloor`).
  **Shade where walls meet** (V3.63, N112): `model.edge_shade` finds each room's walls from the boxes as built (`EDGE_M` faces within
  1.6 cm of the room's edge, `skirting` faces), so bands never cross a door, a stairwell (`stair_wells`) or two pieces of one room; drawn by
  `20_go.js` `edgeShade` in its own material key `shade_edge` (HMATS), so Above and On its own cut it like the walls, and left out while
  `aoLive()` (a `visible` getter on the mesh, so it costs no draw then). A band at a piece's shade strength
  (0.24) didn't show at room distance: the walls' own gradient peaks at 0.42.
- **The refresh button:** `.hello .ver` in Plan; the ↻ is CSS `::after` (`qa.py` reads the text); `version.txt`; handler at the end of
  `page.js`. To see a new round on the phone: open Plan, tap the version.
  The version also shows faintly in the brand pill (`.brand .bver`, V3.16): the client looks for it on the first screen, not in Plan.
  On an iPhone SE (375) the brand and Plan · Build · Buy already touch (the nav's 44 px min-widths), so it's hidden at 380 px and under.
- **Landing and welcome:** `build_viewer.LANDING_JS`, `r3d-first` → `demma-landed`; the welcome once a device (`demma-welcome`);
  automated browsers skip both unless `?landing` / `?welcome`.
- **Who gets a press first** (N52): OrbitControls listens on the canvas from `01` (first), Look round's turn (`14` `LD_`) in the
  canvas's capture phase, Edit's drag on the 3D's root in capture (`13`), so it can `stopPropagation` before any of them; `controls.enabled
  = false` in a later listener doesn't stop the capture ones. `movable`'s 8th argument isn't "fixed": the rug drags (only `extra.fixed` holds a piece, and none has it now).
  Synthetic `PointerEvent`s can't take `setPointerCapture`: drive touches through CDP `Input.dispatchTouchEvent` (`check_site.py` `edit_drag`).
  A test that works out a screen point with `project(camera)` right after the view turned must call `camera.updateMatrixWorld()` first
  (only a drawn frame updates it; CI's take seconds), and wait for the page's state (the selection, the saved layout), never a fixed time (V3.55).
- **The green sofa bed** (V3.71 N126, V3.72 N127; the client's "test sizing and fit" of a sofa she may buy): sizes in `geometry.SOFABED`
  (exported in `export3d.room_spec`), cited in `fit.SOURCES["amelia"]`. Built by `12_furniture_options.js` `buildSofaBed` as two movables,
  `sofa2` (the run, corner, arm, stools, the pull-out bed) and `chaise2` (the loose storage chaise), shown by `S.sofa === "bed"` (their
  `when`); your sofa (`sofa`) and the navy ottoman (`pouf`) hide then. `S.sbed` pulls the bed out (`WORK.sbed`: 0–0.7 slides, 0.7–1 rises)
  and moves the coffee table 78 towards the media wall (`WORK.cof` on `coffeeG`, `04_living_shell.js`); the chaise's lid is `S.lid`, as
  the ottoman's (`WORK.lid2`); all eased in `05` `placeWork`. Watch the bed open is the dining table's show made general: `06`
  `showOpen("bed")` runs `bedSteps()` (a step may carry `aim` for `flyTo`), `showStop` puts the bed back (`SH.kind`). The switch: Room's
  first row (`room3d_page.py`, `data-sofa`, `data-showopen="bed"`), the cards `mov:sofa`, `mov:sofa2`, `mov:chaise2` (`16_cards.js`), the
  clicks in `19_controls.js`, the link and Save my plan (`LOOK_STR.sofa`, `LOOK_BOOL` `sbed`, `SETUP_KEYS`). Upholstery: `cushGeo(w, h, d,
  crown, bulge, r)` is a box subdivided densely at its edges, pushed onto a rounded edge, its top crowned and sides swelled (bottom flat),
  normals recomputed; `cush()` places one, `tufts()` merges buttons into one mesh; `mergeStatic` keeps each part one draw a material. A
  lid that opens past upright clips the cushion behind it (`-1.5` rad). To look at it in the sandbox: `R3D.set({sofa: "bed", sbed: true,
  lid: true, view: "room"})`, then the free camera (section 1) and `R3D.still(w, h)`.
  V3.73: true to the item: `sec_d` 165 (the corner section's side back), `d` 230 with the chaise (`end_z` -66); the bed's anim runs
  three stages on one `WORK.sbed` (0–0.5 out past its rest by `bed_over`, 0.5–0.8 the top lifts, 0.8–1 back against the seats), so its
  tween and the show's acts are linear. What stands at the open end follows the shown sofa (`12` `openEndShift()`: the C-table, the floor
  plant, the seagrass basket; the blanket basket's spot is `z` or `z_old`). The tap test taps the red lamp close up, by its top shade.
  It's the default (`SOFABED["default"]` → `DEF.sofa`, a saved room moved once by `S.v373`). Placed round it in `geometry.py` just
  after `SOFABED`: `COFFEE` (40 off the seats), `SOFA_POUF` (beside the table, for your sofa), the lamp's "sofa" spot, `LAMP_READ` (the
  lamp's purple head, `11_lights.js`), `SOFABED["cof_out"]` (how far the table steps for the open bed, read by `04`). `clash.py` knows the
  sofa bed's parts (`SOFABED_PARTS`, one piece with your sofa) and the open bed; the site check drags `chaise2`, the tap test opens it.
  The lights' aims are `geometry.LIGHT_AIMS` (bar 1 through `BAR1_HEADS`, bar 2 through `render.spot_heads2`); a `None` stays straight down.
  A house box under 0.2 cm in any direction is dropped by `model.box` (a 2 mm rug border vanished); the music room's rug colour is its
  drawn weave in `20_go.js` `T.rug`, not `model.MATS`.
  V3.74: the sofa bed's fabric is `02` `CHENILLE` (colour, near white so the piece's colour and Edit's tint it) and `CHENILLE_B` (relief);
  `cushGeo` maps each face in real cm (`T` 0.2 m a tile) by the way it faces, and gives the cloth a slight lie. The C-table is out of
  `FIRM.ideas`: the plan's pages gate it on `"ctable" in FIRM["ideas"]` (`build_doc.CT_IN`, costs, instructions, chapters, pieces, fit,
  clash); put it back in `FIRM.ideas` and every row returns. A `//` comment mid-line in a call comments out the rest of it: the 3D then
  doesn't start ("missing ) after argument list"); `node --check` each part. The plan's coffee table is the lift-top
  (`FIRM.sugg` "liftcoffee"); the record table's rows are gated on `"recordtable" in FIRM["sugg"]` as the C-table's (`build_doc.RT_IN`).
  V3.78 (N135): its colour is set for HD (all the client's devices): measure a change with `R3D.set({quality: 'hd'})` from a fixed eye,
  the seat tops' median beside the listing's photos (hue, saturation, lightness). A movable's `tints` ([material, share]) follow its
  colour; `follow: id` takes another's colour unless it has its own (the chaise, the sofa bed's). Two movables must never share a
  material that Edit colours: `placeAll` sets each in turn, so the last one placed wins.
  V3.81 (N137): `cushGeo` gives each cushion a `color` attribute, its shade (underside 0.55, the sides' foot 0.68, the top 1); the cloth
  takes `vertexColors`, so every shape it's on needs a colour: `vcol(geo, mat)` (13) adds white to boxes, pipes, tufts and loops; `cush`
  drops it for materials without (the feet's steel must still merge with plain boxes); `restMerge` keeps `color`. A shape with the cloth and
  no colour draws black.
  V3.82 (N138): Make up the bed (`S.made`, `WORK.made.sync`, shown once `WORK.sbed.p` is 1; `restMerge` skips it and the chaise's `fold`).
  The chaise is hollow: a base and four 3.2-thick walls round the lining, the folded bedding on its floor.
- **The grey corner sofa bed** (N440): `12` `buildSofaBed2`, movables `sofa3` and `ott3`, shown by `S.sofa === "grey"`; your sofa and the
  navy ottoman by `sofaMine()` (not `S.sofa !== "bed"` any more: three values). Its pull-out is `WORK.sbed2`, on `S.sbed` (05).
- **The iPhone path's `draws_living` once read 680** (#260, V3.87; budget 273): the same build gave 195 locally and main's run passed;
  a frame's count (`FT.calls`, `gl.info.render.calls` after the frame) takes in any shadows redrawn that frame, and after a room change
  `shStag` spreads those over the next frames; all three frames read carried some. V4.4 (N165) reads six and keeps the least.
- **`shaders_spot` wobbles** (seen on #254, V3.81): on the RTX path, main and a branch alike build 0 or 5 shaders on the spot stepping
  into the living room after the warm-up (CI once 30, on a slow runner): shadow-depth programs with the living room's 2 clipping planes,
  which the warm-up's stand-ins (`01` `depthMat`) don't always reach first. Measure with `check_site.SPOT` after waiting for `WARMED`;
  compare a branch with main before blaming it. A row of its own: warm the living room's depth variants with its own planes.
  The sofa bed's stools (`WORK.stools`, `S.stools`, one group) slide `stool_out` out of the arm's side; its five headrests (`WORK.hr[i]`,
  `S.hr[i]`, a group each) flip up on their hinge (V3.75, below).
  V3.75 (N132–N134): the listing is Amazon UK B0HDC8WYBT; its 14 photos come down from the page's `"hiRes"` URLs (m.media-amazon.com, reachable
  here; the page's prices show in US dollars from the sandbox). Its text: 95 high, seat 43 × 53, 65 wide, back 50 above the seat,
  "Clic-Clac" headrests ("3x" in the text; five pads in the photos, and the client confirmed five, 12 Nov). `SOFABED["head"]` (w, d, t, over, up): each headrest's
  group sits at the back frame's front top edge (`back_h` 81, the run's `-hd + t`, the side's `xi`); the pad hangs back from it with `over`
  in front; `rotation.x` (the run) or `rotation.z` (the side) by `up` lifts the back of the pad, so its foot dips behind the back cushion.
  `head_up_h` (106) is the raised top; `clash.py` checks it. The scissor links are their own group in the bed (`lk`, not merged), set each
  frame from the top's rise (`linkAt`). The chenille (`02` `CHENILLE`, `CHENILLE_B`; since V4.8 made by `build_textures.py --fabrics`
  as `chenille_map` and `chenille_pile_map`, pixel for pixel the old drawing, loaded with the photos on every device): 4 px loops (1.6 mm), a twill
  `sin((x + y)π/4)`, sines for the mottle so it tiles (any random block or row reads at room distance). The colour is drawn greener and
  greyer than the photos (`#586b4c`): the room's warm light turns a green about 25° yellower. Tufts take `dimp` (the cloth × 0.8), not `seam`.
- **As it is** (V3.90 N151, `23_finish.js` `nowMode`): `NOWV` (08) set aside, never changed: `finHold` holds the colours (the living
  room's own apart from the house's palette, which waits for the house), `applyHEdits({})` shows the house's pieces as drawn and
  `storeEdits()` brings yours back, `placeAll` reads no layout while it's on. `store.set` skips the room's key while it's on;
  `finPush` and `setEdit(true)` switch it off first.
- **Saved looks and a look shown** (N221, N222, `23_finish.js` after `FIN_COPY`): a look is `{name, fin, he, lay}` in `dh-fin-schemes`
  (8 at most); `lookPut` wears one, `lookAside` + `lookPut` + `lookPill` show one over yours (a link, The plan). Set aside = `ASIDE`
  (the old `S` as JSON, the Send's `fin`) and the edits rows: `window.DemmaStore` swapped for a copy in memory (`lookMem`), so every
  `DS()` reader draws the shown look and Measure's own rows, `localStorage` and Send stay the device's. `store.set` skips `KEY` while
  `ASIDE`; `lookMine` puts `S` back key by key (keeping `view`, the layout through `restoreLayout`) and the real store; `lookKeep`
  writes the shown rows into it. A link opened before Measure's store is up waits for its first `demma-rows` (`lookHe`).
- **Edit's handle and sheet** (V3.87 N145, `13_edit_room.js` after `select`): `selOverlay()` places `#r3d-turnh` and `#r3d-selmeas`
  from the piece's box projected, a frame at a time while a piece is picked; the handle's drag turns round the box's middle on screen,
  its sign found by projecting the piece's front at two angles (so it follows the finger from any side), 15° a step, and on letting go
  keeps to the walls as `turnItem`. `.r3d-edit` has no transform so `.r3d-sel` (fixed) sits over the dock. The hint's flag: `mw-edithint`.
- **Taking a piece out and putting it back** (V3.75 N133, `13_edit_room.js`): `outList()` is what's out (`mov:<id>` by
  `S.layout[id].off`; `sugg:<k>` / `idea:<k>` off while in `R.FIRM` or in `S.gone`); `takeOut(key)` and `putBack(key | "all")` do it
  (an undo step each; an added catalogue piece goes for good); `outRow()` fills Room → Taken out (`#r3d-outrow`, from `syncButtons`), and
  `addList()` puts the same at the head of Edit's + Add. Buttons anywhere in the 3D's root: `data-takeout`, `data-outback`, `data-turnit`
  (`19_controls.js`); `toast(t, {outback})` shows Put back on the toast (`.r3d-toast.act` takes the pointer). A card that sits in a movable
  (the lift-top, the record table) takes the movable out (`mov:coffee`). A house piece's toast has `hputback`. A new piece that stands in
  the room needs no more than its movable: its card's generic row and Taken out come with it. Every other room (V3.80, N149): `16_cards.js`
  `roomOuts(room)` (a house item `pieceNow(k).removed`), its floor card's Taken out (n) opens `hout:<room>`; `data-hputback`, `data-hputall`
  (`19_controls.js`) clear the Measure row and re-render the card. Edit's nudges (`nudge`, `#r3d-sel` `nl nu nd
  nr`) step 5 cm along the room's axis nearest the screen's direction. A card's 5th item (`tray`) sits above its buttons; its 6th (`extra`)
  goes inside More.
- **Back** (`09_house_views.js` `roomHist`), **Esc** (`19_controls.js` `ESC`, top layer only), **Overhead/Angled** and a room's **Above** (`19_view_controls.js` `mapMode`: its own drags, the orbit's off there, V3.08 N53, V3.13 N55; a touch on a living-room sticker joins the drag from the root's capture, and moves are read on `window`, as the sticker keeps its finger; it turns them off in a canvas capture listener after 14's, and Edit's root capture keeps a piece's press from it).
- **Swinging round a spot and looking into a floor** (V3.68 N125): a rigid turn of the eye and the point looked at round the grabbed spot keeps that spot still on screen (`mapSwing`: the turn round the upright, then the lean round the level line, both through it; `lookAt` keeps no roll). Before the swing the point looked at is slid along the view to the spot's depth, so nothing jumps. `mapPick` raycasts the scene once a press (the eased wheel asks each frame: one ray kept for 400 ms). A floor's cut (`09` `floorCut`) moves one plane's number in `FLCLIP`, in 20 cm steps with `reshadow()` on a change: the house's materials always carry six planes, so no shader. The living room's own walls (`03` `CLIP`) aren't cut by it. Test with Playwright's mouse at 1280 × 800: project the picked point before and after the drag (it moved 5 px in 8 moves).
- **The rows' fades** (V3.79 N144, `09` `fadeRows(show)`): `.more` and `.less` mask whichever end of a sliding row has more; `show` (from the
  view's change, never a scroll) slides the chosen button into view. A switch shown as an icon on a phone keeps its word in `.t`, hidden
  but read (an icon's ligature text is no name).
- **The labels on the room** (V3.70 N117): `15` `placeStickers` places the biggest first, each at the nearest clear spot (12 px steps down and up, then half a label aside), 8 px from the others and off `keepOuts()` (the bars, dock, stick and figure, read twice a second); no room, it's hidden. From above (`RMODE` above/alone or a view with `above` before walking) none fades as `behind`. The stick's knob shows only while held (`.held`); the walk hint is once a device (`demma-walkhint`).
- **The stick** (V3.15 N59): `14_views_walk.js` `STICK` sets `WALK.stick`; walking reads it in `walkTick`, the map's and the free views in
  `19_view_controls.js` `mapKeys` (with the held keys), a view from the eyes calls `startWalk` (`eyeView`). A mouse drag on it in Playwright
  is enough to test it (it never reads `pointerType`); check `stick_all`.
- **Moving a breast piece to another wall** (N64): the media wall's groups (`G.*` from `scene3d.json`) and the ideas (`IDEA_G`) are built
  in the breast's place; turning one round onto the window wall is a group transform, not a rebuild: rotation.y = π, x = −(old centre +
  new centre)·M, z = the new wall's z·M (`06` `placeCorner`; x is mirrored in `v3`). The plan's layout is one name (`geometry.PLANT_LAYOUT`),
  but the plan's text, fit rows, buy rows and build steps name places in words: grep "breast", "corner" and the piece's name across
  `media-wall/src/*.py` when a piece moves (`clash.py` proves nothing overlaps).
- **What stops a walk** (V3.48 N100, `14_views_walk.js`): `bodyBlocked` tests a knee, a hip and the head. Walls, doors, windows, stairs, banisters and fittings (`HSOLID.wb`, `livWalls`) meet all three; the furnishings (an item whose kind is in `WALK_OVER`, `livFurn`) only the head, so you pass over a sofa but not a wardrobe; `floorAt1` reads `HSOLID.fl` (no furnishings: you never climb onto them). Mind: a walk that starts inside something moves freely (the step-out rule), so a body stuck in the living room's radiator walked through the window wall before V3.48.
- **Doors:** `14_views_walk.js` `walkDoors` opens a door within 95 cm (and draws the stair curtain back, V3.31) (not the bin cupboards': `BINS`). A door's open state is kept on the device (`S.doors`), so a fix to how a door opens must also ignore what a device already saved (V3.17 N61: the bin doors kept open from before V2.99 still showed as a second front door). The stairs: both flights 85 wide
  (`geometry.RECESS_W`), `model.stair_soffit` over the lower flight; the site check walks through the living room door at x 339.
- **A piece's room for the culling** (`20_go` `roomOf`) is the one room outline that holds it whole; the lower flight lies in the store's
  outline, so the house file's `wells.flight` claims it for the lower stairs (V3.37). Anything drawn per room edge (`houseShade`'s bands)
  must skip the stairwells' openings (`wells.floor`, `wells.ceil`), or it hangs in the air. In the living room's view the house under the
  landing's floor over the room is cut away (`09` `livClip`) except `stairpaint`: a piece that must show there takes that material.
- **The stairwell's light from each end (N550):** walking up, the view hands over from the living room (its own 36 lights) to the landing (feet 60) and every surface is relit: the living room's bars become `livStand` points. A stand-in near a wall paints a hot square on it and lights faces the room's own lights never reach (the stairwell's far wall), so the shade jumps at the hand-over. Keep them 120 cm off the side walls; to compare, walk the flight in small steps and screenshot each side of feet 60. (N685: no more stand-ins, one light set in every view.)
- **What a room draws of the house** (`09` `applyFloors`): its own floor, the one above, the outside; the landing (and since V3.49 N101 any first-floor room that sees the landing through an open door, `roomSees`) also the ground floor and the living room's pieces down the stairwell. Anything a room sees that isn't drawn shows what's behind it: the party wall's brick, next door. To find it, raycast a grid from the eye (NOTES 1) and list the hit materials.
- **Built the first time they show** (N181, V4.16): the gardens round the house (`HFLOOR.out`), next door's things (`HFLOOR.nextThings`), the hill and its trees, the street. `OUTLAZY` in `09` holds their builders; `outNeed(k)` at the top of `applyFloors` runs one once (Gardens or Next door on, or any house room with the house shown), and `outdoor()` builds the hill and the street on `room || S.hgarden` / `room || S.hstreet`. The warm-up's room visits build them off screen soon after the start, so a room never builds them on the frame it opens. `S.hgarden` and `S.hstreet` are set false after the saved state loads (`00`), so every open starts without them. A new outside piece goes in one of those builders, not at the house's build.
- **The rooms' light by their size** (`09` `placeRoomLights` `ks`, 0.75 to 1.3): it evens how bright the rooms look (one strength for all made the small rooms brighter and the spread wider, N92). A light's level comes from its own room only (`lightAt`, V3.57), never from the room you're in, or walking through a door changes it (the client: "From room to room the lights shouldn't turn off and on"). A neighbour's light has no wall between (no shadows): `roomReach` keeps its spill short.
- **Glass by evening** (V3.52, N104): the dusk veil (`11` `duskVeil`, renderOrder 5, no depth write) draws over anything see-through that writes no depth, so a nearly opaque pane must write depth (`glassTod`: frosted) or it turns the veil's navy. A material's colour, emissive, opacity and depthWrite change without a shader; a map it didn't have would build one.
- **The outside by evening, on hold** (N163, 13 Nov: the client, "No time of day yet"; #273 landed docs only): it was built by the clock (`11` `clockEve`, the sky's `cloudDusk` gradient, `09` `glassOut` warm glass, `20` `STREET_POOL` lamp pools, no bloom outside so the first picture's shaders don't change with the clock); Time of day defaults to evening, so following it would open the house at dusk. Its code is in #273's commits (`git log --all -S cloudDusk`) for when she asks.
- **Outside pieces without new shaders** (V3.44): the phone's first picture has no shader to spare (21 of 21), and a plain map-and-relief material outside is new (the ground's lawn is its own "grass" program). So the street copies the house's own materials (`FIN.mat3(k).clone()`, its `onBeforeCompile` and cache key carried over, `houseClip(m, [], false)` for six uncut planes): no new program. Check with the programs' ids (`gl.properties.get(m).currentProgram.id`).
- **The photos budget is full** (V3.53, `tools/perf_budget.json` `photos_mb` 9.5): a new texture needs room made. V3.53 re-saved `artex_nor` (402 to 352 KB), `board_map` and `chipboard_map` at quality 78; `--floors` saves at 84, so re-save `board_map` at 78 after running it again.
- **A mirror's first reflection (N185, V4.22):** the stock `RoomEnvironment` reflects as a flat grey in a fully metal mirror (its walls are
  plain and dim), and `envLevels` (`12_furniture_options.js`) rewrites every registered material's `envMapIntensity` from `userData.envK`
  (set it, or your intensity is lost on the next light change). `mirrorRoom` (`09`) is a PMREM of a few `MeshBasicMaterial` boxes, the
  same kind as the stock room's lights, so it builds no shader (check `gl.info.programs` at `r3d-first`).
- **Drawing into a render target makes new shaders** unless the frame already goes through one (V3.57): three keys a program by its output (tone mapping, colour space), so a reflection drawn into a cube target compiles every visible material again when the page draws straight to the screen. The mirrors only run with `postLive()` (the composer draws the scene into a target already). Check with `gl.info.programs.length` before and after.

### N225, built 23 Nov 2026 (V4.52)
- **Where it is:** `room3d/22_bath.js` (the tiles: `TILE_ROOMS`, `tileTex`, `tileApply`, `tileCard`, `tileUps`), hooked in one line each
  in `23_finish.js` (`finAt`, `finCard`, `finClean`, `finApplyAll`, `finHold`) and `16_cards.js` (`roomUps`). Numbered 22, not 24 as
  first planned: `23_finish.js` runs code at load (`finSchDraw`) that reaches `finClean`, and a `const` of a later part is not yet made then.
- **The suites:** shop pieces like N219's (`house/data/N219_catalogue.json`, kinds `toilet` and `basin`), so their size, price, page and
  `fit.SOURCES` row come for free; `HCAT_KINDS` names them non-enumerably (no chips in the add card: a suite is swapped, never added);
  `SUITE_OF` lets the four pieces swap though hung or lidded (`swapKind`'s first line), `swapBox` sets their height. `hcBuild` passes
  a 7th argument, `end` (the piece stands in its wall's far corner), and `L` an oval (`sc`, along its wall and out).
- **Learned:** swapping a material's `map`, `normalMap` and `roughnessMap` for canvas textures (only the slots it already has) builds no
  new program (checked on the software path; the iPhones' KTX2 maps are swapped the same way); its `roughness` set to 1 while shown (the drawn map holds the absolute value), its own back after. A test's
  `pointerup` on a card's button that a re-render has replaced never reaches the card: send it to `#r3d-act`. The view for the bathroom is
  `bath` (`ROOM_VIEW`).

### N224's units (V4.55)
- **Where:** `room3d/22_kitchen.js`; `house/model.py` draws the units, wall cupboards and their handles in `kunit` and `khandle` (the
  same colours as `gloss` and `handle_black`; `HTEX_AS.kunit = "gloss"`, `ROUND`), so the kitchen alone changes. Hooks: `finAt`
  (`kitAt`), `finCard` (slot 92), `finClean` (`kitOk`, before the tiles' 90), `finApplyAll` and `finHold` (`kitApply`), `roomUps`
  (`kitUps`), the piece card's Fronts and worktop (a unit is a piece: its tap opens the piece's card first).
- **Keys** in a look link must be 4–8 letters (`finLook`): "oakwood", not "oak". A photo texture swapped onto another material is a
  `texClone` with its own repeat (the material's UVs are in its own photo's metres), so the shared photo is left alone.

### N226 (V4.54)
- **Where:** `room3d/22_doors.js`; hooks in `23_finish.js` (`finClean`: `room === "doors"` first; `finApplyAll`, `finHold`, the N227 floor
  rebuild wrapper call `doorApply`) and `16_cards.js` (the door's card's tray and buttons; `roomUps` calls `doorUps`).
- **How a door is redrawn:** a door is its own part (`HPARTS["door.<id>"]`, a group on its hinge) with a mesh a material: the leaf
  (`door_leaf`), the boards' V-joints (`gap`), the chrome (its hinges and levers). The leaf's geometry is swapped for boxes made in the
  part's frame (from the plan's leaf's bounding box and the group's pivot: `doorFrame`), the V-joints hidden, the levers' faces folded to
  a point (hinges within 20 cm of the pivot kept), new meshes (`userData.door226`) in the group for the mouldings, glass and black
  handles. A floor rebuilt by an edit makes fresh meshes: `DOOR0` (by mesh) is empty for them and they're styled again. `joinDrop()`
  after a change, as N227's blinds: the house's outside join holds a copy of the doors.
- **The rows** need the doors before the house is built (a look link or Send is cleaned before `HBUILD`): `doorIds` reads the house
  file's parts (a part with `door_leaf` boxes and no nested part: the office's bifold is left out), not `HPARTS`.

### N224, N231, N232 (V4.53)
- **The splashback** is `22_bath.js`'s tiles card with `TILE_ROOMS.kitchen = "metro"`; a style's 7th field 2 marks a glass panel (kitchen
  only, `tileStyles`): one flat gloss face a 60 cm panel wide, a seam at each panel's edge, no grout row, costed without a tiler.
- **A look's cost** (`23_finish.js` `lookRows`): Changes' own `roomUps` run with `S.fin` set for a moment to the look's rows (the plan's
  scheme taken out, as `lookSlim` does) and `noEd` (the device's pieces left out); the look's own `he` rows priced by `upCat`. Compare
  a look with yours by pricing yours the same way (`lookCost(lookNow())`): the device's Changes count the plan's scheme as changes.
- **N232 carried on:** its commit conflicted with N225 and N236 only where both added lines (the builders, `shop_row`'s looks, the
  piece card's tray); keeping both was right. The site's `PICK` is per floor (`lower`, `ground`, `first`): the WC and the kitchen are
  on the lower floor; a check that looks for a piece looks on every floor.

### N237 (23 Nov 2026): one palette program for the ceilings, bedding and woodwork
- Two materials share a program only if three's parameters match too, not just `customProgramCacheKey`: the ceilings and the bedding
  differed by a roughness map alone (`roughnessMapUv`), so the ceilings now take the same white 1 × 1 map (`FIN_RW`, roughness × 1).
  Keep the shader's text the same for every kind in a key: branch on the `finKind` uniform (vertex too), never on the JS kind.
- Compare cache keys field by field (`gl.info.programs[i].cacheKey.split(",")`) at `r3d-first` to find the one parameter apart. A scratch
  folder may hold an older session's `_site`: build the baseline into a fresh `DEMMA_SITE` (and `npm ci` first, or the page has no
  three bundle and no minify, and every number moves).

### N243 (24 Nov 2026): the ideas data (spots, the catalogue, what fits where), for N244's Ideas pill
- **Where:** `house/storage_ideas.py` (`spots()`, `spot_fits()`, `for_page()`, the shared fit test `_tester()`), `house/data/N243_catalogue.json`
  (188 pieces from 20 shops, each read on its own page 23–24 Nov), `media-wall/src/fit.py` (`cat_pieces()`, each a `SOURCES` row by
  `shop_key`, its own block after N242's), `media-wall/src/export3d.py` (`cat_row`; a row's `form` names its look; `side` and `console`
  are tables). `tools/build.py` writes **`_site/data/ideas.json`** (about 80 KB, 20 KB gzipped): not in the page, so the first visit
  is unchanged; fetch it when the Ideas pill first opens (`fetch("data/ideas.json")`, as `data/bake.json`).
- **The shape** (`v: 1`): `spots` [{id, room, n (its name), at ("floor", "wall", "over door", "alcove", "slope", "ceiling", "top": on a
  fixed piece), b [x0, y0, z0, x1, y1, z1] (house cm, the most it may take), back ("x0", "x1", "z0", "z1": the side on the wall; "y1" the
  ceiling), face ("+x", "-x", "+z", "-z", "down"), w (along its wall), d (out from it), h, uses [what suits it], idea (a storage idea's
  own spot: its id in `R.HOUSE3.storage`)}]; `pieces` [rows: `cols` names them: key, kind, look, name, shop, w, d, h, price, url, mat,
  mat2, count, on ("floor", "wall", "ceil"), uses (comma-joined)], the first 13 the same as `R.SHOP`'s and `I.o`'s, so `hcMake(kind,
  look, mat, mat2, count)` draws one and an "idea" kind uses the ideas' own builders (`ideaOptKey`'s way); `fits` {spot id: [keys that
  fit it]}; `rooms` {room: [uses a room suits]} (a set-up's pieces: those whose uses meet the room's); `n` {spots, pieces, placed}.
- **What fits a spot** (`fits_spot`): the piece's place matches the spot's (floor, wall or ceiling), a use in common, its W ≤ the spot's
  w, D ≤ its d and H ≤ its h (1 cm spare; a free-standing piece may turn). N242's buys keep their own spots too. Placed in a spot: back
  on its wall (`back`), centred along it, as `optBox` does for an idea's buy; a "top" spot stands on the wall cabinets' top.
- **Checked** (`check_model.py` via `storage_ideas.checks()`): every new spot in its room, clear of the house's solid boxes (the living
  room: its plan's pieces from `media-wall/src/clash.py` and the LPs on the side wall's ledge), the doors' swings (an over-door spot
  starts 211 up, over the 205 swing), the walks and space kept clear (`reserves()`), the slopes; a hung spot's back on a wall; a spot in
  every room; every catalogue piece cited, every spot with a piece that fits. Floor spots stand 2 off the wall (the skirting).
- **Lessons:** `room_sizes()` has no living room (its own scene): `_tester` takes `living_shell()`'s box. The landing's fanlights sit
  in the wall's thickness, so a shelf over a landing door starts 2 in from the wall. A web research job returns some wrong rows (a
  bad URL, sizes swapped, a set's price): read each before it goes in.

### N347 (27 Nov 2026): walking the stairs
- **Reproduce a walk bug with `walkMove` in the page, not with keys.** Headless frames take seconds, so held keys say little. Put the eye with
  `R3D._dbg.camera.position` (metres, x flipped), set `WALK.feet`, aim `controls.target`, call `_dbg.walkMove(side, fwd, 0, 1/hz)` in a loop at
  120, 60 and 30 Hz, log x, z, feet. `bodyBlocked`, `floorAtCm` and `HSOLID` (its `wb`/`pb` for the body, `w`/`pw` for the head) say what stops you.
- **The two flights share a plan:** the kitchen's runs right under the living room's (x 382–467). A rule that tests only x and z for one
  (the living room flight's "face down it", `onFlight`) catches the other: give it a height too.
- **A step's reach (24) must beat the feet's lag:** easing the feet at 12 a second left them 20–30 behind when running up, more so at 120 Hz;
  the body then met the next tread or lost the floor. A rule tied to speed needs testing at a phone's 120 Hz, not only CI's slow frames.
- **Skirting runs round a room's every open edge:** `skirting()` cuts only for the same room or a void; open pairs (`OPEN_PAIRS`) need cutting too.

- **Menus that drag** (N487, shipped labelled N485; `26_drag_menus.js`): `#r3d-panel`, `#r3d-act`, `#r3d-pop` drag by their top 56 px (not a button) at 900 px up, from a `window` capture `pointerdown` that stops it before the 3D's root capture listeners. Where they were put is `localStorage` `demma-v1:menupos`; `placeAct`/`placePop` call `menuPut` first and stop there (a function, as 15 and 16 run before 26). Double-click its top: back.
- **Does the light hold still? (N680-N684)** Turn the camera on the spot, warp one picture onto the other (same eye, so only the turn differs) and count what differs: anything that does is the light, not the view. Bloom moved 34% of the evening kitchen on a tilt, GTAO 2 to 5% at edges. So no screen-space effect may weigh much, and nothing may switch by moving or still.
- **Patching three's light chunks:** they sit in unrolled loops, so a declared name needs its own `{ }` block, and a brace can't share a line with `#endif`. A failed shader draws old or black and only logs: check the console for "WebGLProgram" before trusting a picture.
- **Does a room change as you walk in? (N685)** Keep the camera still in the doorway and switch the view (`hall`, then `livstand`): the two pictures should match. Phones in Fast still hold only four house lights, so theirs can swap.
- **White ceilings under warm lamps are on purpose** (`finPatch`, `20_1`: Emma, 16 and 17 Dec); don't warm them to match the walls.

- **Designs a step at a time (N1000-N1005):** all in `27_house_menu.js` from `dgF` down. A new KOPT group steps by itself; its "none" or "now" choice is what Take it out or As it is goes back to (`dgBase`). `dgIdeas` and `dgMade` turn storage ideas and `ideas.json`'s made rows into the same groups (`data-dgfit="room|idea or made|id|key"`); a made row whose place is also an idea's id shows once, as the idea. `GS.hmFrom` is the menu card a piece's card goes Back to (cleared by a tap in the room). `dgFace` turns you to a piece, and stands you back (`dgBack`) when it's at your feet; on a phone it aims above the sheet. A phone's sheet drops low only for a colour or rug pick (`.r3d-fintray`).

## 6. Finishes and furniture (section 14, N56–N58; section 17 stream A)
- **N697 (indoor whites, mat, ceilings, tiles):** a white face looking into a room gets almost no light and draws blue-grey: give its own colour back (the woodwork in `finPatch`'s kind 3, `door_white` in `GLOWS`), never a new light. A tinted photo key multiplies its MATS colour by the photo, so the bath mat's `#76767a` over the grey carpet (avg `#6f6f73`) draws a charcoal near `#2f2f30`. Tiles' baked light is pulled 65% to grey in `bakePaint` (a warm or bled tint read pink on the stone); walls keep theirs.
- **The walls' emulsion (N172):** `paintGrain` (`03_materials.js`) adds a world-position varying and value noise to a wall's shader (tone at `color_fragment`, sheen at `roughnessmap_fragment`). It runs on `paintMat`'s walls (key `paintwall`), the stair wall (`stairMat`: a `clone()` drops `onBeforeCompile`, so it's set again) and the house's `paint` (inside `finPatch`, `finish0`). A material's `clone()` never carries `onBeforeCompile` or `customProgramCacheKey`. HD shots in the rig sometimes catch the GTAO unsettled (a dark speckle by the landing's newel): shoot twice before blaming a change.
- **One room's finish in a shared material (N172 garage):** the garage's floor is the drive's `concrete`; `garageFloor` (`20_go.js`) patches that material and acts only inside `H3.rooms.garage`'s outline (its slab lies 15 cm under the room's y). The walls' palette shader (`finPatch`) knows each pixel's room (`rm`): `finGar` holds the garage's number for its masonry look.
- **Items' finishes (N960-N963):** a piece with no photo takes a made one by `HTEX_AS` (`20_1`), tinted (`HTEX_TINT`) so its colour holds: it shares that photo and, with the same maps, that program (no new shader). `liftBlack` runs on tinted maps too. A photo's colour is changed in place by a `build_textures.py` step that records itself in `textures.json` (`--contrast`, `--grade`), never by hand. **Headless before/after shots:** the big photos land minutes after the view (a 4 px stand-in, no grain), so wait until no `userData.hk` material's `map.image.width` is 4 before the picture, or the before and after look the same.
- **New floors** are made, not downloaded: `build_textures.py --floors` cuts the oak veneer's own grain into blocks or planks (a block's
  look keyed by its place in the repeat so the picture wraps: herringbone repeats every 2 × n × √2 × width); tiles by `tiles` (`TILED`,
  looks `veins`, `stone`, `lime`). A floor key needs a `model.MATS` row, `FIN_FLOORS`, `UPC.floor` and a `fit.SOURCES` row.
  The restored pine (N372, `--pine`) is drawn, not cut from a photo: rings as arches round each board's pith, knots, nails; drawn at 2× then
  halved (thin lines alias otherwise). Headless shots: a laid floor's photo lands 20–30 s after it's on screen (a 4 px stand-in till then).
- **On a wall** (`23_finish.js`): `finWallRun(room, side)` gives the wall's face, ends, doors and windows and the ceiling over it; the
  wallpaper and the panelling (`finPanelApply`: real boxes, one draw a kind a room) both build on it. Look's rows 24–27.
- **Seeing a finish without tapping:** `R3D.setFinishes({room: {slot: value}})` then a screenshot (views: `bed3` is `office`, `bathroom` is `bath`).
- **A made finish's grain runs up the picture's v** (`MADE` `joinery`, N111): on a house box that's up a door's leaf, but across a skirting or a rail, so those stay on `gloss` (strokes along u). `HTEX_AS` picks a key's map; `HTEX_TINT` keeps its own colour.
- **A tiled panel's grid (N183):** a house material's UVs are world-sized from the house's origin (`worldUV`), so a tiled piece's grout falls wherever the world puts it; a small panel must be one box (not tiles as boxes with gaps, which double the grout off the grid) and take an offset from its own corner (`gridFrom`, as `tile_w`). Glaze is roughness alone (≤ 0.07, `finishEnv` gives it 0.9 of the room's reflection): no clearcoat, which would be a new shader.
- **Whites (N184):** `capWhite` holds a house material's colour at #dc (sRGB, hue kept) and `finPatch` does the same to the palette's colour in linear before the corner shade (capping after it would flatten the shade). A photo map drawn untinted (`#ffffff`) isn't capped: its photo sets its own white. In software graphics the small rooms' whites sit at about 240, not 255: judge by the shading's spread, not clipping counts.
- **A catalogue piece's own price:** `UPC.piece[key]` beats its kind's (`upCat`).
- Don't rebuild `_site` while `checks.py` runs: a local site check once failed Edit's ottoman drag mid-rebuild; CI passed.
- **Whites (N113):** a textured piece draws its map at full white and ignores its `model.MATS` colour unless its key is tinted (`HTEX_TINT`,
  or `BED_TINT` for the bedding): change the colour of the duvet, pillows or anything else with a photo map there, or nothing moves. To
  measure a material on screen, swap every mesh whose `material.userData.hk` is that key for a flat red `MeshBasicMaterial`, nudge the
  controls (`dispatchEvent({type: 'change'})`), screenshot, swap back: the red pixels are its mask. In software graphics nothing reached
  250 even before N113 (the master's bedding top 5% at 226–233): the glare the review saw was the near-white shoulder, not true clipping.
- **A queue of stacked PRs** (each PR's head merging the one before, to land as V3.63, V3.64, ...): the last one carries all of them, so
  merging it lands them all and a failure in an earlier one (#228's `draws_house 211`) holds every later one. When taking over one of
  them, cherry-pick its own commit onto `main` instead.

### Lessons of 22 Nov 2026 (V4.45–V4.48)
- A material that newly reads the palette is a new program (its own `customProgramCacheKey`): the Fast paths' `shaders_first`
  counts it (V4.45: +1, budget raised on purpose in `tools/perf_budget.json`). Adding columns or a data texture to an existing
  program (N214's 32-column palette and wall table) costs no program.
- Splitting a shared material (`upvc` → `woodwork` for frames and radiators) is how a few pieces take a room's colour without the
  rest (the window frames); a model material name must be new (`trim` was taken by the dormer).
- **Storage ideas** (N223): most are made to their spot (`storage_ideas.MADE`), so a size is the spot's and the cost is `oak(m²)`: the
  oak at the Snowdon board's price (`fit.SOURCES` "snowdonoak", a quarter more for the cuts, then whole boards) plus what else it takes.
  The 3D's pieces (`st_*` in `08_house_catalogue.js`) use the house's `artisan` (the media wall's and the office cubes' oak) and only
  materials the house already has; `stLip` is the media wall's ledge and lip, `stTen` a bracket tenoned through its shelf. Photograph one
  with `R3D._dbg.openAct('fin:<room>:5')`, wait 400 ms (a click under 350 ms after a card opens is ignored), click `[data-finidea="*"]`,
  then `R3D.set({aim: {eye, at, fov}})` (house cm; the store isn't a view: the whole house, Lower, `above: true`).
- CI cancels a branch's running workflow on each push: batch pushes, or a run never finishes.
- Worktree agents: give each a task whose files don't overlap; merge with `git merge <their branch>`; `check_site.py`'s step
  strings (`WOOD`, `EACH`, `FITS`, `ADD`, `SWAP`) can be run alone by a small Playwright script that pulls them out with a regex.

### Lessons of 23 Nov 2026 (N230, N236, N232)
- **A made piece's details** (N236): a catalogue builder gets a 6th argument, a number from where the piece stands (`hcBuild`), so
  copies of one idea differ (the face-out ledges' sleeves). The house's boxes are rounded to 1 mm (`hcBuild`): a detail proud of a face
  by less than that vanishes, so labels and bands stand 1 mm out. A material in `GRAIN_ALONG` (`artisan`) carries its boxes' sizes
  into `worldUV`, which turns each face's picture so its grain (up the picture) runs the face's longer way; any other material keeps
  the world's directions (up a wall, along z on a top).
- **A walk kept clear has no piece (`of` null), and a new piece has no `self` (null):** `roomWhy` skipped each reserve with
  `of !== self`, so `null !== null` let every added piece (Ideas' set-ups, + Add storage, a tapped add) stand in bedroom 2's walk to
  the desk; it showed only in the fresh-page features job (24 Nov). Now `!of || of !== self`.

### Lessons of 24 Nov 2026 (N284, main green again)
- **A card's tray is one element:** `renderAct` (16) puts in only the tray's first element and removes `.r3d-fin` on each render, so
  anything a card adds goes inside its `.r3d-fin` wrapper (N282's why line in front of it hid Ideas' chips and + Add storage, and
  stacked a copy on each render; the features job died at IDEAS).
- **A merge burst skips the browser jobs:** main's V4.60–V4.72 landed in 30 minutes with every run cancelled, so the first finished run
  carried three regressions at once. To find what a burst added to the first picture, build the last green version beside main
  (`git archive <sha> | tar -x -C <dir>`, `node_modules` linked in) and diff `gl.info.programs` at `r3d-first` with each program's
  users (`gl.properties.get(m).currentProgram` over the scene) on each path: here N271's weathering, 3 programs (brick, roof, the
  garage's slab; +1 baked roof on HD). Now one ("weather", 03 `outShade`): the outside's tone, the brick's dirt and the garage's slab
  are uniforms, and each has a roughness map (white where it has none), so the brick's and the roof's feature sets match.
- **`bake.py` `SHELL` matches a key by its start:** "tile" took the roof (outside) with the rooms' `tile_w`; now "tile_".
- **The sheets' bytes:** the Plan's Sources list grows a line with every shop piece (121 KB at 593); it is now its own file
  (`sources.<hash>.html`, `build_viewer.split_sources`), fetched when it comes into view, so the phone's first visit no longer grows
  with the catalogue.

### N285 (24 Nov 2026): the phone's one structure
- **On the screen at once:** the brand and its gear (Settings), one row of the view's pills under it, the dock, at most one card or
  panel. Under 600 wide: a room's row is its four ways + Ideas + Whole house + ⋯; the house's is Angled/Overhead as one button (the
  other way), the floors (sliding), ⋯ (As it is, Hide labels, the garden's Ideas). Plan · Build · Buy leave the top under 900 wide:
  the dock's Plan opens the sheet (it has the three).
- **Settings** (the gear, `#r3d-gear`; a panel with no bubble, `#r3d-dp-settings`): Share (`#r3d-link`), Full screen, Help (the
  welcome), Keys (a computer), the version (`.ver`, get the latest), Quality, Labels, Move buttons. Share and Keys left the top row on
  every screen; Full screen, Quality, Labels and Move buttons left View.
- **A card on a phone is a sheet** (`renderAct`, the kit, so every card at once): its name and one line (each one line, cut with …),
  one row of choices that slides (chips and swatches, 44 px, labels under), the first swatch tray kept (else two chip rows), the rest
  of its tray and its buttons after three under More; half the screen till More or a drag up (`.full`), down to its peek, down
  again to close. A computer keeps its floating card.
- **Sizes:** 44 × 44 to touch, 16 px buttons, 15 px chips, 13 px labels; a phone counts by its width too (`(max-width: 599px)` beside
  `(pointer: coarse)`: headless Chromium reports a fine pointer). `check_site.py` PHONEUI checks it at 375 × 812 (the house, bedroom 2,
  a wall's card, Settings). A closed `<details>`' contents still have boxes in Chrome: a check skips them.

### N348 (2 Dec 2026): thin rounded boxes tear
- A box thinner than twice its material's `ROUND` (20_4) turns inside out at its bevel: the hall tapestry's 0.5 strips with a 0.6 round
  tore. Its strips also left slits between folds, and a `whole` texture (u from z) streaks on faces along z. A cloth is one prism
  (axis "y", its folds in plan), `SMOOTH` in 20_4's prismGeo; never strips of boxes.
- A prism with a tag taps (08 pickable). A storage spot's back can lean on the tapestry's prism (storage_ideas `fixed`).
- The house's lamps and LED pieces have glow cards (09 bulbHalos `ls`), so they read as lit through doorways at no light or shader cost.

16 Dec 2026 (main green): the Plan, Build and Buy sheets (about 0.9 MB) are no longer fetched at idle after the first picture; a press on Plan, Build, Buy or a sticker starts the fetch (`SHEETS_JS` in `build_viewer.py`). The phone's first_visit_mb 6.54 to 5.56 locally, inside its 6.0 budget (kept).

### Lessons of 27 Dec 2026 (section 83)
- A piece exactly 0.2 thick was dropped by float rounding (2.9 - 2.7): `Out.box` now keeps it. A blank picture or a missing trim: count what `box` returns early on.
- A window's `RectAreaLight` is bright enough (40) to burn anything within a few cm in front of its plane: keep the plane on the wall's inner face, never tipped.
- A bed's covers are read from the model's boxes: a duvet top at least 70 wide and 15 thin at most, a turn-down higher than it, three hanging sides; a throw is a `cloth*` box lying on the top. Keep those and `bedCovers` draws them as one cloth.
- The bake runs here: `pip install bpy` (PyPI), then `house/bake.py _site --size 1024 --samples 32 --keep DIR` (about 3.5 minutes).
- A test browser has no real graphics card, so it draws WITHOUT the baked light and rooms look greyer and more contrasty than on the client's devices: open `index.html?q=pc` (or `?q=phone`) before judging any light or colour.
- A window frame gets none of its own window's light (it stands behind the light's plane), and stronger reflections barely lift it: raise its colour instead, only from inside a room (`frameLift`), or the same white plastic burns outside in the sun.
- Two surfaces of one paint in two shades on a computer only: check `ownLights` (`|own` in the material's program key) before the bake. The house's pieces leave out the living room's lights; a piece that carries on that room's wall must take them (N611).
- To look at a mirror in a slow test browser, call `R3D._dbg.mirrorStep()` until it answers false (six faces), then draw: its own steps wait for idle frames and may not come for a minute (N630).
- GTAO's denoiser works in metres: `depthPhi: 2` blurred across two metres of depth, so a piece's lit front paled the wall behind it (N633: 0.06). Judge the shade at `device_scale_factor=2`: at 1 the test browser draws it four times coarser than a real screen.
- A diagonal line across a plain wall is one box face whose two triangles were told apart (N653: by the room under each one's middle). Raycast it in the page and read the two faces' `uv1` before looking for overlapping paint. Judge baked light only with a bake at the workflow's size and samples: a quick 32-sample one shows smudges that aren't on the site.
- `photos_mb` counts the baked maps too (about 0.5 MB), which only the workflow adds: `python3 house/bake.py _site --put DIR` then `checks.py --only sizes` before pushing a new photo.
- `shaders_spot` far over (24 to 36) with nothing changed: read "warm after N s" in the check's line first (N665). The test browser has no parallel shader building, so the hidden parts go one at a time before any room is warmed; stepping in before that builds the living room's for its six extra lamps. On a PC the rooms go first, and a tap waits for them (`readyThen`).
- A jagged, blocky edge that comes and goes with the view: two faces in one plane too few depth steps apart. Under 10 `polygonOffsetUnits` between them still ties; the shades have 24 (N753). Raise the units in the page with `R3D._dbg` first: if the blocks go, that's it.
- The still view's smoothing is off in a test browser (it is too slow there): `?ss`, or call `R3D._dbg.ssStep()` 8 times and read the canvas (N753).
