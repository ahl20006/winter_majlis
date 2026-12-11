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
- **The 3D model** (`3d/viewer.html`): the trees, the pendant, the socket, the cable stubs and the crack added; no seats placed.

**TBC (to measure on the next visit):** the TV table's size; the TV's size; the trees' exact positions; the crack's start, end and width.

**Wall assumption (the owner will confirm):** the crack and WIRE-L are on wall **E–A** (the left wall); the socket and WIRE-R are on wall **E–D** (the right wall). It is flagged in the CSV, on sheets 5 and 6 and in the 3D viewer.
