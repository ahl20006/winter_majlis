# Winter majlis · 3D model of the existing seating

The **existing** covered corner seating in 3D (existing state v1, frozen): the pentagon, the deck, the walls, the roof, the two trees, the electrical as found and the crack. The owner's furniture is built as functions at its real sizes and placed from `data/layout_2.csv` (layout-2, the owner's arrangement of 11 Dec 2026; layout-1 is taken when only `layout_1.csv` exists; without either the model carries no furniture, as in the frozen existing-v1). The half panels are flat steel sheets in a frame with an open frame section above; the deck has a 0.20 coping and a plank border band; a bin stands by the C–D panel. The TV and its gold table are placeholders (sizes TBC). No design yet.

## How to open it

- **Double-click `3d/viewer.html`** in the file explorer: it opens in the browser (Edge, Chrome or Firefox). No server, no internet, nothing to install.
- From VS Code: right-click `3d/viewer.html` → *Reveal in File Explorer*, then double-click it (or *Open with Live Server* / *Show Preview* if you have such an extension; it is not needed).

In the viewer:

- **orbit** left drag · **zoom** wheel · **pan** right drag;
- **reset view**, **top view** (a true plan), **from the yard**, **from the corner**;
- **roof**, **furniture** and **labels** on / off (switch the roof off for the plan);
- **deck finish:** current brown / sandy grey / light beige · **walls finish:** off-white / beige / warm grey.

## Files

| File | What |
|---|---|
| `viewer.html` | the viewer (three.js, orbit controls, the buttons) |
| `majlis_existing.js` | the geometry: every solid as a prism (a plan polygon + two heights); the two Norfolk pines as explicit meshes (a tapered trunk, flat tiers of five blades, a paver-ringed planter). Written by `build_model.py`: do not edit by hand |
| `walls_spec.py` | the three wall concepts (A, B, C): the common build-up, the arches, the circuits (strip lengths, watts, drivers), the power points; writes `../data/walls.csv`; used by `blender/build_walls.py` and `studies/walls.typ` |
| `build_model.py` | builds `majlis_existing.js` from `../data/measurements.csv` (the same pentagon as `studies/existing.typ`), `../data/furniture.csv` + `../data/layout_2.csv` (the furniture, placed; it prints the smallest gaps) and `../data/site_features.csv` (the trees, the electrical, the crack). Run `python 3d/build_model.py` after the measurements, the furniture, the features or the assumed values change |
| `lib/three.min.js`, `lib/OrbitControls.js` | three.js r147 and its orbit controls, local copies (MIT licence) |

## Geometry

Metres. The origin is **E**, the rear corner, on the paving; X runs along the open front from B to C; Z from E towards the front; Y is up.

**Measured** (`data/measurements.csv`): the walls E–A 4.20 and E–D 4.10 (the wall angle at E comes out at 109.0°), the short sides A–B and C–D 1.40, the open front B–C 4.92, the diagonals E–B 4.30 and E–C 4.20, the deck 0.30 high, the roof beams' underside 2.52 above the deck, the walls 2.82 high from the paving.

## ASSUMED values (to confirm on site)

| What | Value |
|---|---|
| **the half-height panels' height** above the deck (A–B and C–D) | **0.90** |
| the deck's and the roof's projection beyond the posts' line on the three open sides: MEASURED, 3.66 (owner, 11 Dec 2026) − hE 3.466 | 0.194 |
| **the roof's overhang** over the two walls (to their outer face) | **0.20** |
| **the open frame** above the panels' flat steel sheets, to a top rail | **0.90** |
| **the walls' thickness** (nominal), drawn on the outside of E–A and E–D | **0.20** |
| the walls drawn on past A and D (the trees stand against them) | 2.60 |
| the posts (square) | 0.10 |
| the half-height panels' thickness | 0.04 |
| the roof's frame and beams: 0.12 deep, beams 0.05 wide every 0.60, square to the front | schematic |
| the furniture: **real sizes** (`data/furniture.csv`, owner 10 Dec 2026), placed by `data/layout_2.csv` through `place(id, name, x, y, facing_deg)`; the TV table and the TV: placeholder sizes | layout-2 · TV sizes TBC |
| the trees, the pendant, the socket, the cable stubs, the crack (`data/site_features.csv`): positions | approximate |
| the crack and WIRE-L on wall E–A, the socket and WIRE-R on wall E–D | ASSUMED (the owner will confirm) |
| the colours; the light (north is not known yet, so the light is not the sun) | approximate |

The assumed values are at the top of `build_model.py` (`ASSUMED`) and are listed in the viewer's panel.
