# Winter majlis · 3D model of the existing seating

The **existing** covered corner seating in 3D, with the owner's furniture at its real sizes in a first layout, as the base for designing the majlis. No design yet. **No TV.**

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
| `majlis_existing.js` | the geometry: every solid as a prism (a plan polygon + two heights). Written by `build_model.py`: do not edit by hand |
| `build_model.py` | builds `majlis_existing.js` from `../data/measurements.csv` (the same pentagon as `studies/existing.typ`), `../data/furniture.csv` and `../data/furniture_layout.csv`; it checks the layout (tables ≥ 0.45 from the seats, the aisle between the tables and the walkway behind B–C ≥ 0.80) and prints what is short. Run `python 3d/build_model.py` after the measurements, the furniture or the assumed values change |
| `lib/three.min.js`, `lib/OrbitControls.js` | three.js r147 and its orbit controls, local copies (MIT licence) |

## Geometry

Metres. The origin is **E**, the rear corner, on the paving; X runs along the open front from B to C; Z from E towards the front; Y is up.

**Measured** (`data/measurements.csv`): the walls E–A 4.20 and E–D 4.10 (the wall angle at E comes out at 109.0°), the short sides A–B and C–D 1.40, the open front B–C 4.92, the diagonals E–B 4.30 and E–C 4.20, the deck 0.30 high, the roof beams' underside 2.52 above the deck, the walls 2.82 high from the paving.

## ASSUMED values (to confirm on site)

| What | Value |
|---|---|
| **the half-height panels' height** above the deck (A–B and C–D) | **0.90** |
| **the deck's projection** beyond the posts' line, on the three open sides | **0.25** |
| **the roof's overhang** beyond the posts' line on the three open sides, and over the two walls | **0.20** |
| **the walls' thickness** (nominal), drawn on the outside of E–A and E–D | **0.20** |
| the walls drawn on past A and D | 1.50 |
| the posts (square) | 0.10 |
| the half-height panels' thickness | 0.04 |
| the roof's frame and beams: 0.12 deep, beams 0.05 wide every 0.60, square to the front | schematic |
| the furniture: **real sizes** (`data/furniture.csv`, owner 10 Dec 2026: 2 two-seat sofas, 4 chairs, 2 coffee tables); its **places** are a first layout (`data/furniture_layout.csv`), not where the pieces stand today | layout |
| the colours; the light (north is not known yet, so the light is not the sun) | approximate |

The assumed values are at the top of `build_model.py` (`ASSUMED`) and are listed in the viewer's panel.
