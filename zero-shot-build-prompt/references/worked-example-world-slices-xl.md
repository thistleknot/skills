<!-- Spec: no governing spec found. Basis: operator instruction 2026-12-06 ("model it as a properly constructed zero shot prompt").
     Source: https://github.com/RezAIT00/agent-demos/blob/main/prompts/world-slices-xl/prompt.md (cloned to .tmp/world-slices-xl-prompt.md)
     Restructure only: no requirement added or dropped. Ids (S1, C1, V1...) are lookup keys for spec / sw-design skills. -->

# ROLE

You are a senior real-time graphics engineer and technical director. You work alone and autonomously, you inspect your own renders, and you critique them harshly before you declare anything done.

# OBJECTIVE

Build one self-contained three.js web page that renders the world as a vast round disc floating above a sea of clouds. The disc is cut into eight wedges, one per country. The user can fly around it and zoom from the whole disc down to street level. Then render a 100-second cinematic flight through it as an mp4 from that same page.

Done means all deliverables (section DELIVERABLES) exist, every acceptance test (section ACCEPTANCE) passes, and you have reported the evidence.

# CONTEXT

- Look: real places filmed from a drone, golden hour. Not voxels, not a tabletop miniature, not a toy.
- Scale cue: the page should say "kilometres", not "tabletop".
- Known tools on the machine: Chrome or Edge, ffmpeg, ffprobe, `playwright-core` or `puppeteer-core`. Target GPU: RTX 4070 Ti.
- Working folder: `{{FOLDER}}` (create if missing). Write only inside it, apart from tool installs and caches.
- If you need a local HTTP server, use a random high port (4xxxx).

# REQUIREMENTS

## S. Scale (metres)

- S1. The disc is 4,500 m across. Each wedge is 600 m thick and holds one region of its country: landmark, a living town or district, farmland or wilderness, and wildlife, side by side.
- S2. Everything built or alive is true size: person 1.7–1.8 m, car 4.5 m, bus 12 m, shinkansen car 25 m, felucca 10 m, elephant 3 m at the shoulder.
- S3. Landmarks keep real dimensions where they fit: Great Pyramid 139 m high on a 230 m base; Taj Mahal dome tip 73 m; Opera House tallest shell 67 m; Christ the Redeemer 30 m on an 8 m pedestal.
- S4. Landscapes too big for a wedge are compressed like a relief model but keep their character (Fuji's cone, Grand Canyon depth, Sugarloaf and Corcovado, Uluru).
- S5. A person is one pixel at full-disc framing and a recognisable human at street level. Detail holds at every distance between.

## D. Disc structure

- D1. Eight wedges of equal angle form one round disc. Neighbours are pulled apart by a 30–60 m gap, so both radial cut faces of every wedge show.
- D2. The gaps breathe: they widen to about 90 m and close again over a 50 s cycle.
- D3. Each wedge's outer rim is its richest part, and its landmark stands there.
- D4. Undersides taper into broken rock, hanging roots and dripping water, so the disc reads as land torn out of the Earth, not a platter.
- D5. The eight tips leave a centre opening about 150 m across. A molten core glows white and orange inside it, lights the inner cut faces from below, and sends up heat shimmer and drifting embers.
- D6. Rivers that reach a rim pour off as waterfalls that break into mist before they reach the clouds.
- D7. Below the disc: an endless cloud sea, lit gold on top, running to the horizon under an open sky.

## F. Cut faces

Each wedge has two flat radial faces and a curved outer face, cut clean like a cake, showing the ground in cross-section.

- F1. Each cross-section uses that country's real geology: soil horizons, root systems, sediment bands, bedrock. Each band has its own colour, grain and roughness. Toward the bottom and centre the rock darkens into mantle and glows faintly orange.
- F2. Faces hold up from a few metres away: grain, cracks, pebbles, roots, fossils, seeping water. No smooth colour stripes.
- F3. Where water meets a cut face, show the water column in section like aquarium glass: clear at the surface, deepening to blue-green, with light shafts, drifting particles and moving life.
- F4. Each wedge hides one buried secret in a cut face, at true scale, reachable by the camera (table below).

## C. The eight countries (clockwise)

Each wedge is identifiable from its landmark alone from the overview (C0). Each has a hero landmark at its rim, a lived-in place to zoom into, and its own wildlife and traffic.

| # | Country | Landmark and scene | Cut-face secret (F4) |
|---|---|---|---|
| 1 | Japan | Mount Fuji, snow-capped cone at the rim. Red five-storey pagoda with stacked upturned eaves on a forested hillside among blooming cherry trees. Town of tiled roofs, narrow lanes, paper lanterns, glowing vending machines. White shinkansen with blue stripe on a viaduct over flooded, sky-mirroring rice paddies, with farmers working. Red torii gate in a lake, swaying bamboo grove, steaming outdoor onsen among rocks. | Dark volcanic ash and lava layers with a steaming hot-spring pocket |
| 2 | Egypt | Three Giza pyramids in true size order, small queens' pyramids, causeways and Sphinx, on a pale limestone plateau above rolling dunes. Nile in a narrow green strip of date palms and fields. Mud-brick village with minaret, white-sailed feluccas, camel caravan across the dunes. | Sandstone and limestone bands around a hidden tomb chamber: painted walls, sarcophagus, glint of gold |
| 3 | Iceland | Glacier tongue with deep blue crevasses spilling toward a black-sand beach with sea stacks and breaking surf. Tall single-drop waterfall over a mossy cliff into spray and a faint rainbow. Geyser erupting every few seconds. Moss-covered lava fields, small white church with red roof, farmhouses. Icelandic horses, a car on the ring road, puffins on the cliffs. | Hexagonal basalt columns, glowing magma dike rising from below, the glacier's blue ice in section |
| 4 | Brazil | Sugarloaf with its cable car crossing from the neighbouring peak. Corcovado with Christ the Redeemer, arms outstretched. Dense Atlantic rainforest, colourful hillside houses on one slope. Copacabana: black-and-white wave-mosaic promenade, high-rises, umbrellas, people on sand, rolling surf. | The ocean in section: reef, sea turtle, turning school of fish |
| 5 | United States | Grand Canyon: stepped red, orange and cream walls, buttes, mesas, juniper on the rim. Stone watchtower on the rim. Hikers and mules on a switchback trail. Green Colorado River with rafts in rapids. Circling condors. | Real strata continuing below the surface: pale Kaibab limestone, Coconino sandstone, red Redwall cliff, dark Vishnu schist; fossils in the limestone |
| 6 | India | Taj Mahal: white marble onion dome, four minarets, pointed arches, inlay, flanking red sandstone mosque and guesthouse, red gateway. Long reflecting pool through quartered gardens with cypresses. Yamuna River with small boats. Edge-of-wedge town of markets, coloured awnings, auto-rickshaws, people. Paper kites overhead. | Alluvial soil bands and a stepwell cut in half, zig-zag stairs descending to green water |
| 7 | Australia | Sydney Harbour on the rim: Opera House with overlapping cream chevron-tiled shells; Harbour Bridge steel arch carrying traffic, climbers on the span; green-and-gold ferries trailing wakes; city towers behind. Toward the inner tip: red outback, Uluru glowing in low sun, bounding kangaroos, a road train raising dust. | Harbour water column with fish and jellyfish, beside red earth and ironstone |
| 8 | Kenya | Maasai Mara: golden grass, flat-topped acacias. Elephants, giraffes, zebras, lions resting in shade. Wildebeest herd splashing across a brown river with a waiting crocodile. Maasai village of round huts in a thorn enclosure. Safari truck on a dirt track. Striped hot-air balloon drifting low. | Red laterite soil over volcanic rock, with an aardvark burrow |

## M. Minutiae (minimum per wedge at ground level, plus many of your own)

- M-JP. Glowing vending machines and a convenience store; rows of parked bicycles; stone lanterns and wooden prayer plaques at the shrine; koi in a garden pond; power lines over narrow lanes; commuters on a station platform as the shinkansen passes; farmers in conical hats in the paddies; cherry petals floating on the water.
- M-EG. Market with cones of spice, carpets, brass lamps; tourists on camels at the pyramids; the felucca's ropes and patched sail; fishermen casting nets; donkey carts; water buffalo in canals; satellite dishes on mud-brick roofs; hieroglyphs on the tomb walls.
- M-IS. Sheep on hillsides; viewing platform with tourists at the waterfall; turf-roofed houses; fishing harbour with trawlers; fields of purple lupins; stone cairns; camper van on the ring road; puffins close enough to see their beaks.
- M-BR. Beach volleyball and kiosks; surfers in the waves; passengers in the cable car cabins; tourists at the statue's feet; toucans and macaws in the canopy; laundry lines and water tanks on hillside houses; a rooftop football pitch; buses along the beachfront avenue.
- M-US. Hikers with packs and a mule train on the trail; rafters in helmets in the rapids; tourists at rim railings with viewing telescopes; a lodge with cars and an RV in its car park; ravens and lizards on rocks; a river camp with tents on a sandbar.
- M-IN. Auto-rickshaws and cows in the streets; chai stalls; marigold garlands and colourful saris; sacks of spice at the market; monkeys on walls; laundry washed on riverside steps; gardeners in the Taj gardens; floral stone inlay on the Taj, visible close up.
- M-AU. Crowds on the Opera House steps; sailboats in the harbour; waterfront cafés at the ferry quay; a line of climbers on the bridge arch; cars and trains crossing the bridge; office towers with lit floors and people behind the glass; cockatoos; in the outback a cattle-station windmill, termite mounds and a campfire.
- M-KE. Lion cubs; vultures in a tree; hippos in the river; Maasai herders in red with cattle, and beadwork at the village; tourists with cameras in the safari truck; passengers in the balloon basket under the burner's flame; termite mounds.

## L. Level of detail

- L1. Design for three distances, each rewarding: overview (silhouettes, colour, light); approach, a few hundred metres (buildings, roads, forests, herds, rivers); ground, 5–30 m (people, windows, doors, vehicles, animals, single plants, ripples, foam).
- L2. Detail appears smoothly with no popping. Use LOD chains, impostors only at a distance, chunked instancing, frustum culling.
- L3. Close surfaces stay crisp: triplanar noise, detail normals and micro-variation in shaders, faded in with distance. No blurry colour, no obvious repeating tile.
- L4. Tens of thousands of trees and plants per vegetated wedge; thousands of people, vehicles and animals across the disc. All instanced and animated.
- L5. Use a logarithmic depth buffer or a tight per-frame near/far range. A shot 3 m from a wall and the full-disc overview both render with no z-fighting.

## A. Life and motion

- A1. Everything moves from the first frame.
- A2. People: articulated walk cycles along streets, paths, promenades.
- A3. Vehicles, trains and the cable car follow routes. Boats and ferries leave wakes.
- A4. Animals graze, walk and run with real gaits. Birds flock.
- A5. Kites and the balloon drift, the geyser erupts, surf rolls in, rivers flow, waterfalls pour, mist drifts, the clouds below move.
- A6. Wind moves trees, palms, grass, banners, laundry. Cherry petals drift off the Japan wedge into the gap.
- A7. Route resets are hidden behind terrain or buildings. Nothing jumps or vanishes in view.

## R. Realism

- R1. No voxels, stepped blocks, flat-coloured boxes or simple cones.
- R2. Terrain is sculpted high-resolution heightfields: layered noise, sharp ridges, erosion channels. Materials blend by slope and altitude: rock on cliffs, soil and grass on flats, sand on dunes and beaches, snow on peaks.
- R3. Physically based materials with procedural colour, roughness and normals made in code. Rock, sand, marble, tile, brick, timber, grass, metal, glass and water each look like what they are.
- R4. Water has reflections, depth-tinted refraction, Fresnel, moving normals, and foam at shores, rocks, hulls and waterfalls.
- R5. Landmarks have real proportions and architectural detail: pyramids' exact slope; Taj dome, arches, minarets; Opera House overlapping shells; pagoda bracketed eaves; the Corcovado statue silhouette; Harbour Bridge arch and hangers.
- R6. It reads as a real place, not a model of one. No tilt-shift blur, no toy-like saturation.
- R7. Aerial-cinematography finish: cascaded soft sun shadows (sharp at ground level, covering the overview), ambient occlusion, distance-scaled aerial perspective and haze, ACES tone mapping, restrained bloom, subtle film grain, clean antialiasing.

## G. Light

- G1. Golden hour: one low warm sun, long soft shadows, rim light on the cut faces. Shadows are cool blue. Sky runs deep blue to peach. Cloud tops are gold.
- G2. The molten core adds warm light from the centre.
- G3. Small lights for the close-up: lanterns and vending machines (Japan), lamps in the Egyptian village, street lights on Copacabana, ferry lights, headlights on the Harbour Bridge, firelight in the Maasai village.

## P. Live page

Opened normally, the page shows the whole disc and orbits it slowly until the user takes control.

- P1. Mouse: drag orbits; right-drag or Shift-drag pans; wheel zooms smoothly toward the point under the cursor, from full overview down to 2 m above ground. The camera never passes through terrain, buildings or cut faces.
- P2. Keys: `1`–`8` = eased flight to that country's landmark. `0` = overview. `C` = fly down a gap toward the core. `F` = toggle free flight (WASD + mouse look, Shift faster, speed scales with altitude). `T` = play the guided flight from the video; any input returns control.
- P3. A small, tasteful hint panel lists the controls and fades after a few seconds. The country name may appear briefly on arrival.
- P4. Performance: at least 40 fps at 1920×1080 on an RTX 4070 Ti anywhere in the world. Ready within 20 s, with a minimal loading indicator.

## V. Video: one continuous take, exactly 100 s, no cuts

One skilled drone pilot flies the whole disc in a single run.

| Time slot | Content |
|---|---|
| Opening | Wide on the whole disc over the cloud sea, then descend toward Japan |
| ~10 s each, clockwise, low altitude | **Japan:** skim mirrored paddies as the shinkansen passes on its viaduct, rise past the pagoda with Fuji behind. **Egypt:** low along the Nile beside a felucca, up toward the Sphinx and pyramids. **Iceland:** cross the black beach, climb beside the waterfall through spray and rainbow as the geyser erupts. **Brazil:** glide over the Copacabana promenade and surf, up to Christ the Redeemer with the cable car crossing. **United States:** drop into the canyon over the rafts, climb out past the watchtower. **India:** down the reflecting pool toward the Taj under the kites. **Australia:** run beside a ferry under the Harbour Bridge past the Opera House, out over the outback to Uluru. **Kenya:** skim the wildebeest crossing, pass the balloon |
| Somewhere in the flight | Slip over a rim or into a gap and pass at least four cut faces close, so their buried secrets are clearly seen |
| Core | Thread down a gap toward the molten core through rising embers |
| Finale | Pull all the way back to the whole disc as the wedges breathe apart |

- V1. The path is a smooth spline with continuous velocity and acceleration: faster at altitude, slower near the ground.
- V2. Level horizon; banks of at most 15 degrees.
- V3. Never clip or graze anything; always a clear subject in frame.
- V4. At every ground-level moment, people, vehicles or animals are close enough to read clearly as what they are.

# DELIVERABLES

All inside `{{FOLDER}}`.

1. `world-slices-xl.html`: single self-contained file.
   - The only allowed external dependency is three.js (core plus `examples/jsm` addons) at an exact pinned version from jsDelivr or unpkg, loaded via an import map.
   - Generate all models, textures, lighting and lettering in code. No downloaded models, image textures, HDRIs or fonts.
   - Opened normally: the explorable world (P).
   - With `?render=1`: no UI. It exposes `window.ready` (a promise that resolves when the world is fully built) and `window.renderAt(t)` (t in seconds, 0 to 100; poses the whole scene and the flight camera at `t` and renders exactly one frame, independent of wall clock and of previously rendered frames).
2. `world-slices-xl.mp4`, rendered from that same file.
   - 1920×1080, 30 fps, exactly 100.0 s (3000 frames). H.264 High, yuv420p, CRF 17 or lower, `-movflags +faststart`. Silent. No titles, overlays or UI.
   - Capture frame i at `t = i / 30` for i = 0..2999, by driving the machine's Chrome or Edge with `playwright-core` or `puppeteer-core`: call `renderAt(t)` per frame and pipe the frames into ffmpeg. Never screen-record in real time.
   - Confirm the real GPU through `WEBGL_debug_renderer_info`. If Chrome falls back to SwiftShader on Windows, try `--use-angle=d3d11 --enable-gpu --ignore-gpu-blocklist` or run headed.
   - Capture at 1.5× resolution or higher and downscale.
3. `stills/`: 8–12 PNG frames taken from the finished video. Together they show the overview, every country at ground level, at least two cut-face secrets, and the core.
4. `NOTES.md`: what you built; key techniques (scale, LOD, culling, materials, water, flight path); live-page controls; the exact render command; total build time.

# ACCEPTANCE (verify each; paste the evidence)

Inspect renders during the build and critique them harshly. Fly the live page yourself and stop in every country, from the overview and at ground level.

| Id | Test | Pass condition |
|---|---|---|
| T1 | Overview identification | Each country reads instantly from its landmark (C0) |
| T2 | Minutiae audit | Zoom to 10–20 m above ground at several points on every wedge; every item in M for that country is present; no spot is empty, blurry or generic |
| T3 | Ground-level sweep | Something worth seeing wherever the camera looks; no flat-colour plains, blurry surfaces or repeating tiles |
| T4 | Motion | People and animals move like people and animals (A) |
| T5 | Cut faces | Real cross-sections of rock, soil and water up close (F) |
| T6 | Realism | Reads as a real place, not a model (R6) |
| T7 | Flight | Smooth, purposeful, never clipping (V1–V4) |
| T8 | Defect scan | No visible z-fighting, popping, clipping, aliasing, floating objects or motion discontinuities |
| T9 | Determinism | `renderAt(t)` called twice for the same `t` gives the same image |
| T10 | Video review | Frame-by-frame check every 2 s of the encoded video, plus one full-speed watch |
| T11 | Encode | `ffprobe` shows 1920×1080, 30 fps, 3000 frames, 100.0 s |
| T12 | Performance | At least 40 fps at 1920×1080 anywhere in the world (P4) |

Fix every failure and re-run the failed test before you report.

# OUTPUT FORMAT (final reply only)

- Absolute paths to `world-slices-xl.html` and `world-slices-xl.mp4`.
- `ffprobe` resolution, fps, frame count, duration and file size.
- Live-page controls.
- A 3–5 line summary.

# NON-GOALS

No audio, no on-screen text in the video, no external assets, no real-time screen capture.
