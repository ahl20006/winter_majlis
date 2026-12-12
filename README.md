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
