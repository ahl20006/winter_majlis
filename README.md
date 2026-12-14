# Winter majlis · مجلس الشتاء

A side project of the Taif / Palm House, kept in the same folder as the house project but as its own repository.

## Aim

Redesign the existing covered corner seating of the farm into a **winter and Ramadan majlis**:

- a raised platform (the seating level above the ground),
- steel posts carrying a **polycarbonate roof**,
- **two boundary walls** on the closed sides, the other sides open to the garden,
- the seating, the fire / coffee corner, light and shade, and the Ramadan evening use.

## Workflow (as the house)

- `photos/` · the site photos of the existing seating (numbered; referenced from the data).
- `data/` · the measurements and the design data as CSV (`measurements.csv`: `item,description,value_m,photo,notes`; `furniture.csv`: the owner's set at its real sizes; `site_features.csv`: the trees, the electrical as found, the crack).
- `studies/` · the Typst studies (options, checks, sketches), one file per study.
- `output/` · the compiled PDFs.
- a presentation set from the studies, once there is something to show.
- `3d/` · the 3D model of the existing seating: double-click `3d/viewer.html` (see `3d/README.md`).
- `blender/` · the Blender render pipeline (`build_scene.py`, `render.py`); `renders/` · the rendered pictures (see *Renders* below).
- `data/layout_2.csv` · **layout-2, the owner's arrangement (11 Dec 2026)**: where each piece of the furniture stands (id, item, x, y, facing_deg in the vertex frame of `measurements.csv`); read by the 3D model and by Blender. `data/layout_1.csv` · layout-1, the first (rule-based) try, kept for the record; the model takes layout-2 when it exists.

## Conventions

Metres, wall centre lines unless "clear"; the local frame and the north direction are fixed in the first measurement study.

## Site brief (first visit, 5 Dec 2026)

The seating is **a pentagon in the yard's corner: two walls from the rear corner E, the open front B–C, two short sides** (A–B on the left, C–D on the right, both 1.40), with a steel post at each of A, B, C and D (owner's correction, 8 Dec 2026; vertices and the geometry note in `data/measurements.csv`). A raised deck (0.30 above the paving); a **flat roof** of dark beams with translucent amber panels at 2.52 above the deck; a **dark half-height panel on each short side** (A–B and C–D), between its two posts. The measurements are in `data/measurements.csv`.

Aim: a winter and Ramadan majlis to replace the owner's current corner.

Open items:

- the electrics (decided in the design);
- a long stepped **crack** in the rear-left wall, to be inspected before any work;
- the compass direction and the wind;
- photos;
- the distance to the house door;
- the deck's and the roof's projection beyond the posts' line (≈ 0.25 m computed, to confirm on site);
- the height of the two half-panels.

Closed: the left short side A–B = 1.40 (owner, 8 Dec 2026), the same as C–D; the pentagon is closed (wall angle at E ≈ 109°). The two front posts are 4.70 apart face to face; the deck's front edge (4.92) projects past them; the drawing is kept as it is (owner, 10 Dec 2026).

## Existing state v1 (frozen) · tag `existing-v1` · 10 Dec 2026

What is recorded (record only: no arrangement, no proposal; the design of changes comes later in a separate step):

- **The geometry** as before: the pentagon E–A–B–C–D, the wall angle 109°, `data/measurements.csv` unchanged (sheets 1–2 of `output/winter_majlis.pdf`).
- **The furniture inventory** (`data/furniture.csv`, sheet 3): SOFA2 ×2 (1.20 × 0.67, total 0.71, seat 0.40, arm 0.57), CHAIR1 ×4 (0.65 × 0.67, the same heights), TABLE ×2 (0.94 × 0.50 × 0.35, white metal frame, **bronze** smoked glass top), TVTABLE ×1 (carved gold wooden side table with turned legs), TV ×1 (Panasonic flat screen). Sofa and chair: white metal box frame on sled legs, wooden armrest tops, light seat pads. The pieces are drawn to scale, not placed; the 3D model carries them as functions, ready for the layout step.
- **The fixed site features** (`data/site_features.csv`, sheet 4): TREE1 (Norfolk pine, planter ⌀ 1.0, h ≈ 5.5, next to A–B against the wall that continues E–A) and TREE2 (Norfolk pine, planter ⌀ 1.2, h ≈ 4.0, next to C–D against the wall that continues E–D; many dry brown branches, needs care). Both stay. Positions approximate.
- **The electrical as found** (sheet 5): LIGHT1 (a pendant cluster of 3 shades on a round plate near the ceiling's centre), WIRE-L and WIRE-R (loose cable stubs at the walls' tops under the beam), SKT1 (one switched socket, high, ≈ 1.2 m from E). The ceiling: dark brown timber-look beams over translucent yellowish panels.
- **The defect** (sheet 6): CRACK1, a stepped diagonal crack on wall E–A from near the top close to E down towards the floor, following the block joints. **Inspect before any chasing.**
- **The 3D model** (`3d/viewer.html`): the trees, the pendant, the socket, the cable stubs and the crack added; no seats placed at the tag (layout-1 was added afterwards, see below).

**TBC (to measure on the next visit):** the TV table's size; the TV's size; the trees' exact positions; the crack's start, end and width.

**Wall assumption (the owner will confirm):** the crack and WIRE-L are on wall **E–A** (the left wall); the socket and WIRE-R are on wall **E–D** (the right wall). It is flagged in the CSV, on sheets 5 and 6 and in the 3D viewer.

## Renders

Photorealistic renders of the **existing state** (the shell, the layout-2 furniture, the two trees) from four cameras, as the baseline to judge realism before any design work. **v2** (12 Dec 2026) is in `renders/existing_v2/`; v1 (11 Dec) stays in `renders/existing/` for comparison. Built entirely from the repo's data: `blender/build_scene.py` runs `3d/build_model.py` for the geometry (the same frame and solids as the three.js model), then adds the materials, the lights, the Taif afternoon sky and the cameras; `blender/render.py` renders with Cycles.

Blender 5.3 (installed with `winget install BlenderFoundation.Blender`). From the repo root, in PowerShell:

```powershell
$B = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $B -b -P blender/build_scene.py                      # rebuilds blender/majlis.blend (git-ignored) from the CSVs
& $B -b blender/majlis.blend -P blender/render.py      # renders renders/existing_v2/CAM1.png … CAM4.png, prints the time per camera
```

The pictures in `renders/existing_v2/` (and v1 in `renders/existing/`) are the **quick preview** (64 samples, 1200 × 900, denoised); the full setting is 128 samples at 1600 × 1200. Options after `--`: `--samples 64 --size 1200 900` for the preview, `--cams CAM1,CAM4`, `--out DIR`, `--exposure -2.4` (the default: the walls read warm beige, not white). Cycles uses the GPU when it finds one (OptiX / CUDA / HIP / oneAPI / Metal), else the CPU; 128 samples, denoised, 1600 × 1200, AgX view, PNG.

Cameras (eye height 1.60 m, 24 mm): `CAM1_inside_to_AB` (on the deck near C–D, looking at the A–B corner and the TV), `CAM2_outside_tree1` (on the paving beside TREE1, looking in), `CAM3_outside_tree2` (beside TREE2, looking at the C–D side), `CAM4_front_to_E` (in front of the B–C opening, centred, looking at corner E).

**What v2 shows (owner's brief and site photos, 11 Dec 2026):** the deck 3.66 deep from E (the deck and the roof ≈ 0.19 past the posts' line); the furniture in layout-2; the real pieces (white square-tube frames, OPEN backs of two bars, a middle vertical bar on the sofas, thin beige textilene slings, closed sled side frames, wood-look armrest tops; white-framed bronze-glass tables); dense Norfolk Island pines (TREE2 about 35 % dry sprays); the walls in warm beige sand plaster with mottling, faint drip stains, a hairline stepped crack (3 mm, grey-brown) and a 0.10–0.20 damp / salt / flaking band at the floor junction on both walls; loose cable stubs at the walls' top; the half panels as FLAT dark rust-brown steel sheets in a steel frame with an open frame section above; lace-cut L brackets at the post tops; three 8-point star lanterns of parchment with Edison bulbs on a black plate with a ring; dark brown wood-grain beams, yellowish translucent roof panels, a dark fascia; the deck with a light wood-look porcelain coping 0.20 along the front edge (mitred), a darker wood-look riser with the step lights, diagonal planks inside a straight border band; brown-grey herringbone pavers with a charcoal soldier course along the deck's foot and a few sunken pavers; the grey bin by the C–D panel; cream boundary walls 3.0 m with bulkhead lights continuing to a two-storey house facade; a round table with four grey rattan chairs near A–B; a lightly clouded sky, no bare horizon.

Approximations for the picture only (not measured): north is taken so that the open front faces north and the sun comes from the west over the A–B side; the finishes' colours; the open frame above the panel sheets (0.90 high); the step lights and the bulkhead lights (seen, not counted or measured); the brackets' scroll pattern (quarter arcs and spokes in an L frame); the lanterns' size and shape (a stellated octahedron 0.34 across) and the plate's ring; the trees are mesh strips built in Python (NOT geometry nodes: ~39 000 strips for TREE1, ~25 000 for TREE2); the damp band's extent; the house facade, the yard's size (the house line 6.3 m beyond the posts' line) and its windows; the garden table and chairs (sizes guessed); the hills; the bin's position; the TV and its gold table (placeholder sizes, TBC); all materials procedural (no downloaded textures).

## Walls: three concepts (A, B, C)

Scope: the two walls E–A and E–D only (finishes, arches, stone relief, paint, cornice, skirting, wall lighting, sockets, switches, cabling). The shell, layout-2, the trees and the existing renders are not touched. Owner's verdict behind the brief: arches + stone relief in pearl paint under warm grazing light, warm beige / sand; **no perforations, no open gaps** (geckos / insects); owner's update of 12 Dec 2026: **all wall colours light**, the contrast through the relief, the pearl sheen and the grazing light.

- `3d/walls_spec.py` · the one source of the numbers: the common build-up (base repair, 50 mm galvanised stud cavity, 12 mm exterior cement board, taped joints, full skim, every cavity edge closed and PU-sealed, cables in conduit inside the cavity from the existing stubs, cornice 0.15 × 0.12 with a down-facing LED channel, skirting 0.15 light cream travertine porcelain), the arches (one per wall centred 1.44 from E, clear 1.50, top 2.25, band 0.10 × 0.06, niche 0.02), the circuits L1–L4 (strip lengths, watts, drivers), the points P1–P5 and S1. `python 3d/walls_spec.py` writes `data/walls.csv` (every element × concept with quantities).
- **A · round arch, calm:** semicircular arches, crumpled stone relief in light sand pearl (#E6D9C3), walls light warm off-white (#EFE8DC); L2 = a halo strip behind each band's inner edge + one 3 W mini downlight at each apex.
- **B · pointed arch, Najdi / Islamic:** pointed arches (springing 1.35), SOLID 8-point star relief 15–20 mm in warm white pearl (#F3EEE5), wainscot 0 → 1.10 in light travertine / cream porcelain 60 × 120 (matte, epoxy grout), walls above light beige (#ECE4D6); L2 = a grazing strip along each arch's inner edge.
- **C · full stone + light oak, bold:** wall E–A full-height crumpled stone relief in light champagne / ivory pearl (#EDE3D0) grazed from the cornice; wall E–D light oak / natural ash fluted WPC full height, sealed edges; three up/down sconces (2 × 3 W, IP54, light bronze / white) at 1.80 high, 0.90 / 2.10 / 3.30 from E.
- **Lighting:** all LED 2700 K, CRI ≥ 90, IP65 strips (9.6 W/m) in aluminium channels with frosted diffusers, 24 V; the drivers in one sealed box inside the cornice near D with an access hatch; four dimmer circuits on S1: L1 cornice wall-wash 8.20 m / 78.7 W; L2 A 10.12 m + 2 × 3 W = 103.2 W, B 10.96 m = 105.2 W, C 3 sconces 18 W; L3 the existing lanterns 12 W (230 V, trailing-edge); L4 the existing 7 step lights 10.5 W.
- **Power:** SKT1 removed; P1 TV (E–A, 3.90 from E = 0.30 from A, 0.40 high), P2 / P3 charging USB (0.30 high; **moved from 2.06 to 2.35 from E in A and B** because 2.06 falls inside the arch; 2.06 in C), P4 corner (E–D, 0.20, 0.30 high), P5 heater 16 A (E–D, 3.70, 0.40 high, own circuit; the loose bin at 3.72 is to be moved), S1 4-gang dimmers (E–D, 3.85, 1.20 high); all on a 30 mA RCD, circuits lighting / sockets / heater.
- **Renders** (`blender/build_walls.py`, 64 samples, 1200 × 900, denoised, AgX): `renders/walls/A|B|C/CAM4_day, CAM4_night, CAM2_night, CAM5_close_night.png` (CAM5: seated eye 1.10 m, 2.0 m from wall E–A, looking at the arch / relief) and the grid `renders/walls/compare.png` (`python blender/compare_walls.py`). Night = the sun off, a dim moonlit sky, all the warm lights on (exposure −0.6 EV; day −2.4 EV).
- **Execution drawings:** sheets 7–15 of `output/winter_majlis.pdf` (`studies/walls.typ`, included by `studies/existing.typ`): per concept the elevations of both walls at 1 : 25 fully dimensioned (arch, finishes, cornice, skirting, every light, socket and switch with its distance from E and height above the deck), the wall section 1 : 25 with details 1 : 5 (build-up, cornice with the LED channel, skirting / base, arch band and niche, sealing points), the lighting & power plan 1 : 40 (circuits, points, driver box, cable routes) and the schedule from `data/walls.csv`.
- **Approximations:** the relief surfaces in the renders are procedural heightfields (crumpled noise; a star tiling) standing in for the PU / GRC panels; the pearl paint, the LED strips (emissive ribbons + area lights) and the light levels are a guess at the real products; the night sky is invented; the sconces, the plates and the driver box are schematic; the seats against the walls are pushed 0.065 off the old face in the concept pictures (data/layout_2.csv is unchanged: with the build-up the tables' clearance to the sofas drops from 0.40 to 0.335 unless the tables slide 0.065 too); the wall section's "0.20 nominal" old wall is not measured; the drivers' sizes are 1.25 × the load rounded up to stock sizes.

```powershell
$B = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $B -b -P blender/build_walls.py                        # renders renders/walls/A|B|C/*.png (options after --: --samples --size --concepts A,B --views CAM4_day,...)
python blender/compare_walls.py                           # renders/walls/compare.png
```

## Plain walls: P1, P2, P3 (the lighting only) · 13 Dec 2026

A test of **plain** walls: E–A and E–D with **no stone relief, no pattern, no arch, no fluted wood**, three variants that differ **only in the lighting**, so that the owner can see what light alone does. The shell, layout-2, the trees and the existing renders (v1, v2, walls A / B / C) are not touched.

- **Common to P1, P2, P3:** the same build-up as the wall concepts (steel stud frame + 12 mm cement board, every edge sealed, cables inside the cavity); smooth exterior plaster in warm light off-white **#EFE8DC**, matte with a very soft sheen (satin), no texture; skirting 0.15 light cream travertine porcelain, matte; the cornice under the beams along both walls; the sockets and the switch as before with **P2 / P3 back at 2.06 from E** (no arch in the way); all light 2700 K, CRI ≥ 90, IP65, warm only. `3d/walls_spec.py` carries the numbers (`PLAIN`, `plain_circuits`, `plain_rows`) and writes the rows P1–P3 of `data/walls.csv`.
- **P1 · cornice wash only:** the LED strip in the cornice (8.20 m, 9.6 W/m) washes down both walls; nothing else. L1 78.7 W (driver 100 W) · L3 lanterns 12 W · L4 step lights 10.5 W · **101.2 W**; a 3-gang dimmer plate.
- **P2 · top + bottom glow:** the cornice wash set to 60 % (47.2 W of 78.7 W) + a **floating skirting**: the porcelain stands 0.02 off the wall face on a continuous aluminium carrier, a strip (8.20 m, 4.8 W/m, assumed) behind its top edge washing UP the wall base; the 0.02 slot is closed by an opal diffuser flush in the top lip, sealed both sides, end caps at the posts and a mitred, sealed corner: no gap left open. L1 78.7 W · L2 39.4 W (driver 60 W) · L3 12 W · L4 10.5 W · **140.6 W installed, 109.1 W in use**.
- **P3 · scallops:** no cornice strip; **10 recessed wall-grazer downlights** (3 W, 24°) in the cornice soffit, 0.15 from the wall face, every 0.70 m: 5 on E–A + 5 on E–D at 0.70 / 1.40 / 2.10 / 2.80 / 3.50 from E; + **one** wider soft downlight (6 W, 40°) in the corner E on the bisector, 0.15 from both faces, above the corner chair. The cornice is **0.20 deep in P3 only** (0.12 in P1 / P2): a downlight 0.15 from the face does not fit a 0.12 cornice; the driver hatch moves 0.05 towards D, clear of the grazer at 3.50. L1 30 W (driver 60 W) · L2 6 W (driver 30 W) · L3 12 W · L4 10.5 W · **58.5 W**.
- **Renders** (`blender/build_plain.py`, 64 samples, 1200 × 900, denoised, AgX, the same cameras and exposures as the wall concepts): `renders/plain/P1|P2|P3/CAM4_day, CAM4_night, CAM2_night, CAM5_close_night.png`, the grid `renders/plain/compare.png` and `renders/plain/vs_A.png` (P2 CAM4 night beside walls A CAM4 night) from `python blender/compare_plain.py`. Night = the sun off, all the warm lights on.
- **Drawings:** sheets 10–12 (pages 16–18) of `output/winter_majlis.pdf` (`studies/plain.typ`, included by `studies/existing.typ`): per variant the two elevations 1 : 25 with the light fittings, the sockets and the switch, the circuits (strip lengths / number of downlights, watts per circuit), and a 1 : 5 detail (the floating skirting; the cornice with a grazer).
- **Approximations:** the light levels are a guess at real products on ONE scale (the cornice strip taken as 680 lm/m behind its diffuser = the wall concepts' wash; the 4.8 W/m skirting strip half of that; a 3 W grazer 210 lm, the 6 W corner downlight 450 lm, Gaussian beams); the beams are Blender spot cones with a soft edge; the strips are area lights + a glowing diffuser; the satin paint is a roughness of 0.55; the fittings' shapes are schematic; the seats against the walls are pushed 0.085 off the old face (build-up + the floating skirting's 0.02) in all three variants, in the pictures only; the cornice and the skirting are mitred at the corner E (in the wall concepts' pictures the two cornice boxes overlap there and show a small black patch). In CAM5 (the close view of wall E–A above the sofa) P2's skirting glow is out of the frame.

```powershell
& $B -b -P blender/build_plain.py                        # renders renders/plain/P1|P2|P3/*.png (options after --: --samples --size --variants P1,P3 --views CAM4_day,...)
python blender/compare_plain.py                           # renders/plain/compare.png and renders/plain/vs_A.png
```

## Full concepts: F1, F2, F3 (floor + deck edge + walls + ceiling + lighting + colours) · 14 Dec 2026

Three **complete** concepts of the majlis. Not changed: the structure (posts, roof frame, the beams' positions), the half panels' geometry, the furniture and layout-2, the trees, the outside paving, the existing renders.

- **The owner's rules (all three):** **no light on the deck edge / riser and no low light at all**: the step lights come out of the riser, the holes are filled and the same tile goes over; no floating skirting, no floor uplight, no light fitting below 2.00 m. **No wall-mounted fitting** (insects, geckos): all light from the ceiling / cornice, recessed and sealed. Walls **plain** (smooth exterior plaster on the sealed build-up: steel frame + cement board, every edge sealed, cables inside). Everything solid and sealed, no cavity left open. Floor: exterior porcelain, **matte, anti-slip R10, epoxy grout**. Light 2700 K, CRI ≥ 90, IP65, each circuit on its own dimmer; the 3 star lanterns kept. Sockets and switch as the plain-walls rows of `data/walls.csv` (P2 / P3 at 2.06 from E). Colours all **light but layered**: ceiling → walls → floor, one accent; posts, brackets, fascia and the half panels A–B / C–D repainted (paint only); nothing dark except the TV.
- **F1 · Cream & stone (daylight kept):** floor cream travertine-look porcelain 60 × 120 **#E3D5BE**, straight joints, long side parallel to B–C, 2 mm epoxy joints; bullnose coping and riser in the same tile. Walls ivory **#EFE8DC**, skirting 0.10 in the floor tile. Ceiling: the beams kept, ceiling and beams warm white **#F6F1E8**, the yellow roof panels replaced by **opal white** translucent panels; panel edges and the beam-to-wall line sealed. Posts, brackets, fascia, half panels soft greige **#CFC4B4**; accent champagne metal (the lantern frames). Light: L1 10 wall grazers 3 W 24° in the cornice soffit every 0.70 (30 W, driver 60 W) · L2 cornice wall-wash 8.20 m at 30 % (78.7 W installed, 23.6 W in use, driver 100 W) · L3 lanterns 12 W · L4 one corner downlight 6 W 40° (driver 30 W) · **126.7 W installed, 71.6 W in use**.
- **F2 · Oak & sand:** floor light natural-oak wood-look porcelain planks 20 × 120 **#D6BC96**, parallel to B–C; coping and riser the same plank. Walls sand **#E9DFCF**, skirting 0.10 in the plank. Ceiling: the bays between the beams closed with light oak WPC tongue-and-groove boards (solid, sealed edges), boards and beams **#DCC6A4**. Posts, brackets, fascia, half panels warm taupe-beige **#C2B39F**; accent light oak. Light: L1 continuous cornice wall-wash 8.20 m (78.7 W, driver 100 W) · L2 4 recessed pinhole downlights 7 W 36°, two over each coffee table (28 W, driver 60 W) · L3 lanterns 12 W · **118.7 W**.
- **F3 · Soft white & greige:** floor 120 × 120 light warm-grey stone-look porcelain **#D8D2C8**; coping and riser the same. Walls warm white **#F1EBE1**, skirting 0.10 in the floor tile. Ceiling: **fully closed** flat ceiling under the beams (exterior cement board, sealed), soft white **#F8F5EF**, at 2.45, with a recessed perimeter light slot 0.05 wide along both walls and 4 recessed downlights in a grid over the seating; the beams hidden; **the daylight through the roof panels is lost**. Posts, brackets, fascia, half panels light greige **#C9C1B5**. Accent: ONE recessed vertical light line in the corner E, 2.00 → the ceiling. Light: L1 slot wall-wash 8.20 m (78.7 W, driver 100 W) · L2 4 downlights 7 W 36° (28 W, driver 60 W) · L3 lanterns 12 W · L4 corner line 0.45 m (2.2 W, driver 30 W) · **120.9 W**.
- **Data:** `3d/full_spec.py` carries every number and writes `data/concepts_full.csv` (element × F1, F2, F3 with the colours, the quantities and the watts per circuit) and `data/concepts_full_lights.csv` (every fitting with its position).
- **Renders** (`blender/build_full.py`, 64 samples, 1200 × 900, denoised, AgX, the same cameras and exposures as the earlier series; the script keeps the laptop awake while it renders): `renders/full/F1|F2|F3/CAM4_day, CAM4_night, CAM2_night, CAM5_close_night.png` and the grid `renders/full/compare.png` from `python blender/compare_full.py`. Night = the sun off, all the lights on.
- **Tone check** (`renders/full/tones.csv`): for every render the script finds the pixels that show the floor, the walls and the ceiling, takes the median colour of each and compares them (CIE Lab, ΔE ≥ 4 = distinct). Result: **F1** distinct in CAM4 day, CAM4 night and CAM2 night (CAM5 shows the wall only). **F2** distinct in CAM4 day and CAM2 night; in **CAM4 night NOT distinct**: the oak floor and the oak ceiling read as the same tone (ΔE 1.8), the walls stand apart. **F3** distinct in CAM2 night; in **CAM4 day and CAM4 night NOT distinct**: the walls and the ceiling read as one tone (ΔE 0.4 / 2.3), which is what a warm white on a soft white gives under the same light. CAM5 never shows the floor (F2 / F3: walls and ceiling distinct). The order ceiling → walls → floor holds in the day views of F1 and F3; at night the ceiling is the darkest of the three in F1 and F2 and the walls the lightest, because all the light is aimed down the walls and none at the ceiling. Nothing was tuned to pass the check.
- **Drawings:** sheets 13–15 (pages 19–21) of `output/winter_majlis.pdf` (`studies/full.typ`, included by `studies/existing.typ`): per concept the floor finish plan and the reflected ceiling plan (lights, circuits) 1 : 50, both wall elevations 1 : 25 (sockets, switch, the 2.00 line), the colour strip with every hex, and the schedule (m² of floor tile, wall finish and ceiling, strip lengths, numbers of downlights / grazers, watts per circuit).
- **Assumptions and approximations:**
  - *Not given by the owner, assumed:* the grout colours (one tone deeper than the tile: #D6C7AD / #C9AE88 / #CBC5BA); the champagne (#D9C7A3) and the opal (#F4F2EC) hexes; the lanterns' frame colour in F2 / F3 (as the posts); the socket plates (#E6E3D7); the bonds and the set-out (F1 / F3 straight joints, F2 end joints a third offset; a tile centred on the axis of B–C, rows from the coping's inner edge); the coping keeps the existing 0.20 width, a 0.02 nose; the riser tile is 10 mm over the old riser; the finished floor level stays at +0.30.
  - *F1:* the cornice is 0.22 deep (grazers 0.15 from the face + the wash channel do not fit 0.12); the cornice box runs up between the beams and closes the beam-to-wall line.
  - *F2:* boards 0.14 wide spanning beam to beam, 0.03 above the beams' underside; **the daylight is lost in F2 too** (the solid boards close the bays); by the given colours the oak ceiling (L* 81) is **deeper than the sand walls (L* 89)**, against "ceiling lightest": applied as written, to be decided by the owner; each pair of pinholes on its table's long axis, 0.31 either side of the centre, clear of the beams.
  - *F3:* the downlights' 7 W 36° (as F2's), the grid 1.80 × 1.20 centred on the axis of B–C and on the lantern plate; the corner line 4.8 W/m, shown dimmed to 40 %; the slot strip sits at the top of the slot in a sealed profile and faces down; the drivers above the ceiling near D behind a sealed hatch 0.40 × 0.30; an edge trim on the three open sides; the lanterns' plate is re-fixed on the new ceiling (cords 0.07 shorter).
  - *The lanterns* stay where they hang: in the model their shades are below the 2.00 line (cord lengths not measured: to measure on the next visit). They are the owner's kept fittings, not new low lights.
  - *The step lights:* 7 in the model (seen on site, not counted: to count on the next visit). The yard's existing lights outside the majlis are not touched.
  - *Pictures:* the light levels are a guess at real products on the earlier series' scale (strip 680 lm/m behind its diffuser, a 3 W grazer 210 lm, the 6 W corner downlight 450 lm, a 7 W downlight 560 lm, the 4.8 W/m corner line 340 lm/m; Gaussian beams as Blender spot cones); the lights are on in the day view too; tile and wood are procedural textures (joints, slight variation), not product scans; the seats against the walls are pushed 0.065 off the old face; the beams are lifted 1.5 mm and the brackets' flat pieces 0.5 mm apart (coincident faces render black under light paint), in the pictures only; the loose objects (the grey bin, the gold TV table, the bronze glass tops) are not part of the concepts and keep their colours.

```powershell
python 3d/full_spec.py                                    # data/concepts_full.csv + data/concepts_full_lights.csv, prints the circuits
& $B -b -P blender/build_full.py                         # renders renders/full/F1|F2|F3/*.png + tones.csv (options after --: --samples --size --concepts F1,F3 --views CAM4_day,...)
python blender/compare_full.py                            # renders/full/compare.png
```
