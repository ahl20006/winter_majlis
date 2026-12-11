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
- `data/` · the measurements and the design data as CSV (`measurements.csv`: `item,description,value_m,photo,notes`; `furniture.csv`: the owner's set at its real sizes; `furniture_layout.csv`: where each piece stands in the first layout).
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

The furniture (owner, 10 Dec 2026): 2 two-seat sofas 1.20 × 0.67, 4 chairs 0.65 × 0.67 (seat 0.40, arms 0.57, back 0.71; white metal, light wood armrests, grey cushions) and 2 coffee tables 0.94 × 0.50 × 0.35 (grey glass): `data/furniture.csv`, drawn on the plan and in the 3D model in a first layout (`data/furniture_layout.csv`).
