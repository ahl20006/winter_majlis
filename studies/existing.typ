// existing.typ · Winter majlis · the EXISTING covered corner seating, drawn as a PENTAGON E–A–B–C–D from the owner's measurements (owner's correction, 8 Dec 2026). No design yet.
// Existing state v1 (frozen, 10 Dec 2026): sheets 3–6 record the furniture inventory, the fixed site features (two trees), the electrical as found and the crack. Record only: no arrangement, no proposal.
// The first drawing (commit 9fef142) read the seating as a triangle: that was wrong. A–B = 1.40 (owner, 8 Dec 2026) closes the pentagon: all five sides and two diagonals are measured.
// Compile from the repo root:  typst compile --root . studies/existing.typ output/winter_majlis_studies_archive.pdf
// Every length comes from data/measurements.csv; nothing is invented: what is computed and not measured (the deck / roof projection) is drawn amber / dashed and marked "to confirm on site".
#import "@preview/cetz:0.4.2"
#set page(paper: "a3", flipped: true, margin: 14mm, fill: rgb("#fbfaf6"))
#set text(font: ("Segoe UI", "Arial", "DejaVu Sans"), size: 9pt)
#set par(leading: 0.55em)

#let green = rgb("#2f6b4f")
#let dark = rgb("#3d4a45")
#let red = rgb("#b5452f")
#let amber = rgb("#c98a2b")
#let soft = luma(110)
#let sand = rgb("#ead9bd")
#let panel = rgb("#4a3a2c")                     // the dark half-height panels

// ---------- The measurements (data/measurements.csv) ----------
#let rows = csv("../data/measurements.csv", row-type: dictionary)
#let row(item) = rows.find(r => r.item == item)
#let m(item) = float(row(item).value_m)
#let EA = m("left_wall_length")                 // the left wall: E → the post A at its end
#let ED = m("right_wall_length")                // the right wall: E → the post D at its end
#let BC = m("platform_front_length")            // the open front between the two front posts
#let CD = m("right_column_to_wall")             // the right short side (dark half-height panel)
#let AB = m("a_b_short_side")                   // the left short side (dark half-height panel): owner, 8 Dec 2026
#let BE = m("left_column_to_rear_corner")       // diagonal: the left front post → the rear corner
#let CE = m("right_column_to_rear_corner")      // diagonal: the right front post → the rear corner
#let depth = m("platform_depth")                // "from the front edge back to the rear corner"
#let deck-h = m("platform_height")
#let ceil-h = m("ceiling_height_platform")
#let wall-h = m("wall_height_paving")
#let ge-area = m("google_earth_roof_area")
#let ge-perim = m("google_earth_roof_perimeter")
#let ge-angle = m("google_earth_wall_angle")    // degrees, approximate
#let ga = str(calc.round(ge-angle))             // shown without decimals: it is approximate
#let tol = 0.05                                 // mismatches above this are reported

// ---------- Helpers ----------
#let f2(v) = { let r = int(calc.round(calc.abs(v) * 100)); let d = calc.rem(r, 100); (if v < -0.004 { "−" } else { "" }) + str(calc.quo(r, 100)) + "." + (if d < 10 { "0" } else { "" }) + str(d) }
#let f3(v) = { let r = int(calc.round(calc.abs(v) * 1000)); let d = calc.rem(r, 1000); (if v < -0.0004 { "−" } else { "" }) + str(calc.quo(r, 1000)) + "." + (if d < 10 { "00" } else if d < 100 { "0" } else { "" }) + str(d) }
#let f1(v) = { let r = int(calc.round(calc.abs(v) * 10)); (if v < -0.04 { "−" } else { "" }) + str(calc.quo(r, 10)) + "." + str(calc.rem(r, 10)) }
#let sgn(v) = (if v >= 0 { "+" } else { "" }) + f2(v)
#let ang(a, b, c) = calc.acos((a * a + b * b - c * c) / (2 * a * b))   // the angle between the sides a and b of a triangle, opposite the side c
#let tarea(a, b, g) = 0.5 * a * b * calc.sin(g)
#let pol(r, t) = (r * calc.cos(t), r * calc.sin(t))
#let add(p, q) = (p.at(0) + q.at(0), p.at(1) + q.at(1))
#let sub(p, q) = (p.at(0) - q.at(0), p.at(1) - q.at(1))
#let mul(p, k) = (p.at(0) * k, p.at(1) * k)
#let dot(p, q) = p.at(0) * q.at(0) + p.at(1) * q.at(1)
#let cross(p, q) = p.at(0) * q.at(1) - p.at(1) * q.at(0)
#let len(p) = calc.sqrt(dot(p, p))
#let unit(p) = mul(p, 1 / len(p))
#let perp(p) = (-p.at(1), p.at(0))
#let lerp(p, q, t) = add(p, mul(sub(q, p), t))
#let dir(p) = calc.atan2(p.at(0), p.at(1))
#let dist(p, q) = len(sub(p, q))
#let sarea(ps) = range(ps.len()).map(i => cross(ps.at(i), ps.at(calc.rem(i + 1, ps.len())))).sum() / 2
#let poly-area(ps) = calc.abs(sarea(ps))
#let poly-perim(ps) = range(ps.len()).map(i => dist(ps.at(i), ps.at(calc.rem(i + 1, ps.len())))).sum()
// a polygon with every edge moved outwards by its own distance (mitred corners): ds.at(i) belongs to the edge ps.at(i) → ps.at(i + 1)
#let off-poly(ps, ds) = {
  let n = ps.len()
  let s = if sarea(ps) > 0 { 1 } else { -1 }
  let ls = range(n).map(i => {
    let a = ps.at(i)
    let d = sub(ps.at(calc.rem(i + 1, n)), a)
    (add(a, mul((d.at(1), -d.at(0)), s * ds.at(i) / len(d))), d)
  })
  range(n).map(i => {
    let (p1, d1) = ls.at(i - 1)
    let (p2, d2) = ls.at(i)
    add(p1, mul(d1, cross(sub(p2, p1), d2) / cross(d1, d2)))
  })
}
#let bisect(f, lo, hi) = { let a = lo; let b = hi; for _ in range(44) { let c = (a + b) / 2; if f(c) > 0 { b = c } else { a = c } }; (a + b) / 2 }

// ---------- The pentagon ----------
// three triangles round E, each with its three sides measured: E–D–C, E–C–B, E–B–A
#let aDEC = ang(ED, CE, CD)
#let aCEB = ang(CE, BE, BC)
#let aBEA = ang(BE, EA, AB)
#let wall-angle = aDEC + aCEB + aBEA
#let a-fixed = aDEC + aCEB
#let ar1 = tarea(ED, CE, aDEC)
#let ar2 = tarea(CE, BE, aCEB)
#let ar3 = tarea(BE, EA, aBEA)
#let area = ar1 + ar2 + ar3                     // the area inside the posts
#let perim = EA + AB + BC + CD + ED
#let iA = ang(EA, AB, BE)
#let iB = ang(BE, BC, CE) + ang(BE, AB, EA)
#let iC = ang(CE, CD, ED) + ang(CE, BC, BE)
#let iD = ang(ED, CD, CE)
#let hE = 2 * ar2 / BC                          // the height from the front B–C to the rear corner E
#let sens = (ang(BE, EA, AB + 0.1) - ang(BE, EA, AB - 0.1)).deg() / 2   // degrees of wall angle per 0.10 m of A–B
#let ab-ge = calc.sqrt(BE * BE + EA * EA - 2 * BE * EA * calc.cos(ge-angle * 1deg - a-fixed))   // the A–B that Google Earth's wall angle would need
// the vertices in the local frame of the CSV: origin E, x along the right wall E → D, y square to it towards the seating
#let V = (E: (0.0, 0.0), D: pol(ED, 0deg), C: pol(CE, aDEC), B: pol(BE, a-fixed), A: pol(EA, wall-angle))
#let P5 = (V.E, V.A, V.B, V.C, V.D)             // the edges in this order: E–A (wall), A–B, B–C, C–D, D–E (wall)

// ---------- The deck / roof beyond the posts' line (computed, NOT measured: to confirm on site) ----------
#let own-area = BC * depth                      // the owner's 4.92 × 3.72
#let p-front = depth - hE                       // what the measured depth gives at the front
#let even(d) = (d, d, d, d, d)
#let open3(d, w) = (w, d, d, d, w)
#let d-all = bisect(d => poly-area(off-poly(P5, even(d))) - ge-area, 0.0, 1.0)     // an even projection on all five sides that gives the Google Earth area
#let d-own = bisect(d => poly-area(off-poly(P5, even(d))) - own-area, 0.0, 1.0)    // the same for the owner's 4.92 × 3.72
#let perim-all = poly-perim(off-poly(P5, even(d-all)))
#let d-open = bisect(d => poly-area(off-poly(P5, open3(d, 0.0))) - ge-area, 0.0, 1.5)   // on the three open sides only
#let deck-open = poly-area(off-poly(P5, open3(p-front, 0.0)))                      // the deck if it runs p-front past the three open sides
#let w-roof = bisect(w => poly-area(off-poly(P5, open3(p-front, w))) - ge-area, 0.0, 1.0)   // the roof over the walls that then gives the Google Earth area
#let perim-model = poly-perim(off-poly(P5, open3(p-front, w-roof)))
#let proj-lo = calc.min(d-all, d-own, p-front)
#let proj-hi = calc.max(d-all, d-own, p-front)

// ---------- Checks ----------
#let issues = ()
#for (n, p) in V {
  let parts = row("vertex_" + n).notes.split(";")
  let x = float(parts.at(0).trim().slice(1).trim()); let y = float(parts.at(1).trim().slice(1).trim())
  if calc.abs(x - p.at(0)) > 0.0015 or calc.abs(y - p.at(1)) > 0.0015 { issues.push("vertex " + n + ": the CSV (" + str(x) + ", " + str(y) + ") differs from the computed (" + f3(p.at(0)) + ", " + f3(p.at(1)) + ")") }
}
#if calc.abs((wall-angle + iA + iB + iC + iD).deg() - 540) > 0.01 { issues.push("the pentagon's angles do not sum to 540°") }
#if (wall-angle, iA, iB, iC, iD).any(a => a >= 180deg) { issues.push("the pentagon is not convex") }
#if calc.abs(poly-area(P5) - area) > 0.001 { issues.push("the area by the vertices differs from the area by the three triangles") }
#if calc.abs(dist(V.A, V.B) - AB) > 0.001 { issues.push("A–B by the vertices differs from the measured " + f2(AB)) }

// ---------- Title ----------
#text(17pt, weight: "bold", fill: green)[Winter majlis · the existing corner seating · the pentagon closed (A–B = #f2(AB))]\
#text(8.5pt, fill: gray)[The owner's existing covered seating in the yard's corner (his old house) · data/measurements.csv, first site visit 5 Dec 2026, the owner's reading and A–B of 8 Dec 2026 · existing state only, no design · metres · plan 1 m = 3.2 cm]
#v(4pt)

// ---------- Plan geometry: the open front B–C along the bottom, the rear corner E above ----------
#let B = (0.0, 0.0)
#let C = (BC, 0.0)
#let E = (calc.sqrt(BE * BE - hE * hE), hE)
#let tB = dir(sub(B, E))
#let tC = dir(sub(C, E))
#let D = add(E, pol(ED, tC + aDEC))             // beyond C, away from B
#let A = add(E, pol(EA, tB - aBEA))             // beyond B, away from C
#let G = mul(add(add(add(add(A, B), C), D), E), 0.2)
#let out(p, q) = { let n = perp(unit(sub(q, p))); if dot(n, sub(G, p)) > 0 { mul(n, -1) } else { n } }   // the outward normal of the edge p–q
#let nA = out(E, A)
#let nD = out(E, D)
#let wt = 0.20                                  // the walls' thickness: NOT measured, a nominal band for the drawing only
#let Eout = add(E, mul(add(nA, nD), wt / (1 + dot(nA, nD))))
#let ps = 0.10                                  // the posts' symbol (the section is not measured)
#let pw = 0.07                                  // the half-panels' band (the thickness is not measured)
#let Q5 = (E, A, B, C, D)
#let deck-edge = off-poly(Q5, open3(p-front, 0.0))        // E, A', (corner at A), (corner at B), (corner at C), ...: the deck past the three open sides
#let roof-edge = off-poly(Q5, open3(p-front, w-roof))     // the roof: the same, and over the walls

#let dim(a, b, off, body, size: 7.5pt, col: dark) = {
  import cetz.draw: *
  let d = unit(sub(b, a)); let n = perp(d); let sg = if off < 0 { -1 } else { 1 }
  let a2 = add(a, mul(n, off)); let b2 = add(b, mul(n, off))
  line(add(a, mul(n, 0.1 * sg)), add(a2, mul(n, 0.06 * sg)), stroke: 0.3pt + col)
  line(add(b, mul(n, 0.1 * sg)), add(b2, mul(n, 0.06 * sg)), stroke: 0.3pt + col)
  line(a2, b2, stroke: 0.5pt + col)
  for p in (a2, b2) { line(add(p, mul(add(d, n), -0.05)), add(p, mul(add(d, n), 0.05)), stroke: 0.8pt + col) }
  let t = dir(d)
  let flip = t > 90deg or t <= -90deg
  content(add(lerp(a2, b2, 0.5), mul(if flip { mul(n, -1) } else { n }, 0.1)), angle: if flip { t + 180deg } else { t }, text(size, fill: col, body))
}
#let arc-at(c, r, t0, t1, col, w: 0.8pt) = {
  import cetz.draw: *
  line(..range(25).map(i => add(c, pol(r, t0 + (t1 - t0) * i / 24))), stroke: w + col)
}
#let tag(p, body) = { import cetz.draw: *; content(p, box(fill: sand, inset: 1.2pt, body)) }
// a half-height panel between two posts: a dark band on the posts' line
#let half-panel(a, b) = {
  import cetz.draw: *
  let d = unit(sub(b, a)); let n = mul(perp(d), pw / 2)
  let a1 = add(a, mul(d, ps / 2)); let b1 = add(b, mul(d, -ps / 2))
  line(add(a1, n), add(b1, n), sub(b1, n), sub(a1, n), close: true, fill: panel, stroke: 0.4pt + panel)
  line(a1, b1, stroke: (paint: sand, thickness: 0.4pt, dash: "dashed"))
}

#grid(columns: (auto, 1fr), column-gutter: 14pt,
  cetz.canvas(length: 3.2cm, {
    import cetz.draw: *
    // the deck beyond the posts' line (computed, to confirm) and the deck inside the posts
    line(..deck-edge, close: true, fill: sand.lighten(45%), stroke: none)
    line(E, A, B, C, D, close: true, fill: sand, stroke: none)
    // the diagonals (measured)
    line(B, E, stroke: (paint: soft, thickness: 0.6pt, dash: "dashed")); line(C, E, stroke: (paint: soft, thickness: 0.6pt, dash: "dashed"))
    content(add(lerp(E, B, 0.62), mul(perp(unit(sub(B, E))), 0.09)), angle: dir(sub(E, B)), text(7pt, fill: soft)[diagonal B–E #f2(BE)])
    content(add(lerp(E, C, 0.62), mul(perp(unit(sub(C, E))), 0.09)), angle: dir(sub(C, E)), text(7pt, fill: soft)[diagonal C–E #f2(CE)])
    // the two walls (nominal band outside the deck)
    line(E, A, add(A, mul(nA, wt)), Eout, close: true, fill: dark, stroke: none)
    line(E, D, add(D, mul(nD, wt)), Eout, close: true, fill: dark, stroke: none)
    // the open front (the posts' line) and the two short sides: a dark half-height panel between the posts of each
    line(B, C, stroke: (paint: dark, thickness: 0.7pt, dash: "dash-dotted"))
    half-panel(A, B); half-panel(C, D)
    // the deck / roof edge: computed, to confirm on site
    line(..roof-edge, close: true, stroke: (paint: amber, thickness: 1.1pt, dash: "dashed"))
    // the measured depth: where 3.72 from the rear corner lands, square to the front
    let F = (E.at(0), 0.0)
    line(E, F, stroke: (paint: green, thickness: 0.8pt, dash: "dotted"))
    line(F, (E.at(0), -p-front), stroke: (paint: amber.darken(20%), thickness: 0.8pt, dash: "dotted"))
    line(add(F, (0.1, 0)), add(F, (0.1, 0.1)), add(F, (0, 0.1)), stroke: 0.4pt + green)
    content((E.at(0), -p-front - 0.07), anchor: "north", text(6.5pt, fill: amber.darken(30%))[#f2(depth) from E ends here: *#f2(p-front)* beyond B–C · owner 11 Dec 2026])
    content((E.at(0) + 0.1, hE * 0.33), angle: 90deg, text(7pt, fill: green)[E → the posts' line: *#f2(hE)* · to the edge #f2(depth) measured])
    // the angles at E
    let tA = dir(sub(A, E)); let tD = dir(sub(D, E))
    arc-at(E, 0.75, tA, tD, green, w: 1pt)
    arc-at(E, 0.52, tB, tC, soft, w: 0.5pt)
    tag(add(E, (0.0, -0.95)), text(9.5pt, weight: "bold", fill: green)[#f1(wall-angle.deg())°])
    tag(add(E, (0.0, -1.14)), text(6pt, fill: soft)[the wall angle · Google Earth ≈ #ga°])
    content(add(E, pol(0.62, (tB + tC) / 2 - 12deg)), text(6pt, fill: soft)[#f1(aCEB.deg())°])
    content(add(E, pol(0.98, (tC + tD) / 2)), text(6pt, fill: soft)[#f1(aDEC.deg())°])
    content(add(E, pol(0.98, (tA + tB) / 2)), text(6pt, fill: soft)[#f1(aBEA.deg())°])
    // the interior angles at A, B, C, D
    for (p, a) in ((A, iA), (B, iB), (C, iC), (D, iD)) { content(lerp(p, G, 0.17), text(6.5pt, fill: soft)[#f1(a.deg())°]) }
    // the four posts
    for p in (A, B, C, D) { rect(add(p, (-ps / 2, -ps / 2)), add(p, (ps / 2, ps / 2)), fill: dark, stroke: 0.5pt + dark) }
    // the vertices
    content(add(Eout, mul(unit(sub(Eout, G)), 0.2)), text(12pt, weight: "bold", fill: dark)[E])
    for (n, p) in (("A", A), ("B", B), ("C", C), ("D", D)) { content(add(p, mul(unit(sub(p, G)), 0.5)), text(12pt, weight: "bold", fill: dark)[#n]) }
    content(add(Eout, (0, 0.42)), text(7.5pt)[the rear corner, where the two walls meet])
    content(add(A, (-0.45, 0.42)), anchor: "east", align(right, text(6.5pt)[post A, at the\ left wall's end]))
    content((0.06, -p-front - 0.07), anchor: "north-west", text(6.5pt)[post B · left front])
    content((BC - 0.06, -p-front - 0.07), anchor: "north-east", text(6.5pt)[post C · right front])
    content(add(D, (0.45, 0.42)), anchor: "west", text(6.5pt)[post D, at the\ right wall's end])
    // labels
    content((3.3, 1.1), align(center, text(8.5pt)[*deck +#f2(deck-h)*\ #text(6.5pt, fill: amber.darken(25%))[flat roof over it,\ underside +#f2(ceil-h) above the deck]]))
    content((1.55, 0.3), box(fill: sand, inset: 1.5pt, text(7.5pt)[inside the posts *#f2(area) m²*]))
    content(add(lerp(E, A, 0.5), mul(nA, 1.0)), angle: dir(sub(E, A)), text(6.5pt, fill: soft)[LEFT WALL · a long stepped crack (rear-left): to inspect])
    content(add(lerp(E, D, 0.5), mul(nD, 1.0)), angle: dir(sub(D, E)), text(6.5pt, fill: soft)[RIGHT WALL])
    content(add(lerp(A, B, 0.5), mul(out(A, B), 1.0)), angle: dir(sub(B, A)), text(6.5pt, fill: panel)[left short side · dark half-height panel])
    content(add(lerp(C, D, 0.5), mul(out(C, D), 1.0)), angle: dir(sub(D, C)), text(6.5pt, fill: panel)[right short side · dark half-height panel])
    content((BC / 2, -1.42), text(7.5pt, fill: soft)[the yard / paving ±0.00 · the open front])
    // dimensions on every edge (outside)
    dim(E, A, -0.5, [E–A · left wall #f2(EA)], size: 8pt)
    dim(A, B, -0.58, [A–B #f2(AB)], size: 8pt)
    dim(B, C, -0.82, [B–C · the open front between the two front posts #f2(BC)], size: 8pt)
    dim(C, D, -0.58, [C–D #f2(CD)], size: 8pt)
    dim(D, E, -0.5, [D–E · right wall #f2(ED)], size: 8pt)
    // north: not measured
    let N = (D.at(0) + 0.45, hE + 0.25)
    line(add(N, (0, -0.45)), N, stroke: (paint: soft, thickness: 1pt, dash: "dashed"), mark: (end: ">"))
    content(add(N, (0, 0.13)), text(9pt, weight: "bold", fill: soft)[N ?])
    content(add(N, (0, -0.62)), align(center, text(6.5pt, fill: red)[north:\ to confirm]))
    // scale bar and legend
    let s0 = (A.at(0) - 0.45, -1.78)
    for i in range(4) { rect(add(s0, (i * 0.5, 0)), add(s0, (i * 0.5 + 0.5, 0.06)), fill: if calc.even(i) { dark } else { white }, stroke: 0.4pt + dark) }
    content(add(s0, (0, -0.1)), text(6.5pt)[0]); content(add(s0, (1, -0.1)), text(6.5pt)[1]); content(add(s0, (2, -0.1)), text(6.5pt)[2 m])
    content(add(s0, (2.2, 0.03)), anchor: "west", text(6.5pt, fill: soft)[1 m = 3.2 cm · black = measured · #text(fill: amber.darken(25%))[amber dashed = the deck / roof edge from the measured depth 3.66 (owner, 11 Dec 2026)] · walls, posts and panels: nominal thickness])
  }),
  [
    #text(11pt, weight: "bold", fill: green)[The pentagon E–A–B–C–D]
    #v(-2pt)
    #table(columns: (auto, auto, 1fr), stroke: none, inset: 2.6pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [*Edge*], [*m*], [*What*],
      [E–A], [#f2(EA)], [the left wall, to the post A at its end],
      [*A–B*], [*#f2(AB)*], [the left short side: dark half-height panel between its posts (owner, 8 Dec 2026)],
      [B–C], [#f2(BC)], [the open front between the two front posts],
      [C–D], [#f2(CD)], [the right short side: the same dark half-height panel],
      [D–E], [#f2(ED)], [the right wall, to the post D at its end],
      [B–E], [#f2(BE)], [diagonal, the left front post → the rear corner],
      [C–E], [#f2(CE)], [diagonal, the right front post → the rear corner],
      [*perimeter*], [*#f2(perim)*], [on the posts' line],
    )
    #v(2pt)
    *How it is built.* Three triangles round E, each with its three sides measured: E–D–C (#f2(ED), #f2(CD), #f2(CE)), E–C–B (#f2(CE), #f2(BC), #f2(BE)) and E–B–A (#f2(BE), #f2(AB), #f2(EA)). The seven lengths fix the pentagon exactly; none is spare, so one check diagonal is still worth taking.
    #table(columns: (1fr, auto, auto), stroke: none, inset: 2.6pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [*Angle at E*], [*°*], [],
      [D–E–C (right wall → diagonal C–E)], [#f1(aDEC.deg())], [],
      [C–E–B (between the two diagonals)], [#f1(aCEB.deg())], [],
      [B–E–A (diagonal B–E → left wall)], [#f1(aBEA.deg())], [],
      [*the wall angle A–E–D*], [*#f1(wall-angle.deg())*], [Google Earth ≈ #ga],
      [interior angles at A / B / C / D], [], [#f1(iA.deg()) / #f1(iB.deg()) / #f1(iC.deg()) / #f1(iD.deg())],
    )
    #text(8pt, fill: soft)[The wall angle is #f1(wall-angle.deg() - ge-angle)° more than Google Earth's; it moves ≈ #f1(sens)° per 0.10 m of A–B (Google Earth's angle would need A–B ≈ #f2(ab-ge)). The pentagon is nearly symmetric: the short sides #f2(AB) / #f2(CD), the angles at A / D and at B / C almost equal.]
    #v(2pt)
    #text(11pt, weight: "bold", fill: green)[Area · the deck / roof beyond the posts]
    #v(-2pt)
    - *Inside the posts: #f2(area) m²* = #f2(ar1) (E–D–C) + #f2(ar2) (E–C–B) + #f2(ar3) (E–B–A).
    - *The deck / roof is ≈ 18 m²:* the owner's #f2(BC) × #f2(depth) = #f2(own-area) m², Google Earth #f2(ge-area) m² (perimeter #f2(ge-perim) m). That is #f2(ge-area - area) m² more than inside the posts: the deck and the roof project beyond the posts' line.
    - *An even projection on all five sides:* *#f2(d-all) m* gives #f2(ge-area) m² (perimeter #f2(perim-all) m, #sgn(perim-all - ge-perim) against Google Earth); #f2(d-own) m gives #f2(own-area) m².
    - *The depth:* #f2(depth) m measured to the rear corner against #f2(hE) m from the posts' line B–C: the edge is *#f2(p-front) m* in front of the posts.
    - *Drawn (amber):* #f2(p-front) m past the three open sides (the deck then #f2(deck-open) m²) and the roof ≈ #f2(w-roof) m over the walls: #f2(ge-area) m², perimeter #f2(perim-model) m. On the open sides alone #f2(ge-area) m² would need #f2(d-open) m, which the depth does not allow.
    - #box(fill: rgb("#f6e7c8"), inset: 3pt, radius: 2pt)[*Projection = #f2(p-front) m beyond the posts' line: the depth 3.66 measured by the owner on 11 Dec 2026 (the first reading was 3.72); the computed range was #f2(proj-lo) to #f2(proj-hi).*]
    - The walls' second readings (4.30 / 4.20) equal the two diagonals (#f2(BE) / #f2(CE)): probably the diagonals read again. The walls are taken at #f2(EA) / #f2(ED).
    #if issues.len() == 0 { text(fill: green, weight: "bold")[✓ The CSV's vertices match the computed pentagon; A–B closes at #f2(AB) m; the pentagon is convex (540°).] } else { block(fill: rgb("#fbe3dd"), inset: 5pt, radius: 2pt)[#text(fill: red, weight: "bold")[WARNING]\ #issues.map(i => [• #i]).join(linebreak())] }
  ],
)

#pagebreak()
#text(17pt, weight: "bold", fill: green)[Winter majlis · the existing seating · measurements, heights and what to measure next]\
#text(8.5pt, fill: gray)[data/measurements.csv · the owner's rows of the first visit (5 Dec 2026) and A–B of 8 Dec 2026; the pentagon's rows added 8 Dec 2026 · existing state only]
#v(6pt)
#grid(columns: (1.2fr, 1fr), column-gutter: 18pt,
  [
    #text(11pt, weight: "bold", fill: green)[The owner's measurements]
    #table(columns: (auto, 1fr, auto, 1fr), stroke: none, inset: 3pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [*Item*], [*What*], [*Value*], [*Note*],
      ..rows.filter(r => r.item != "geometry_note" and not r.item.starts-with("vertex_") and not r.item.starts-with("google_earth")).map(r => ([#raw(r.item)], [#r.description], [*#r.value_m*#if r.item != "columns_count" [ m]], [#r.notes])).flatten(),
    )
    #v(3pt)
    #text(11pt, weight: "bold", fill: green)[The pentagon's vertices (computed)]
    #table(columns: (auto, auto, auto, 1fr), stroke: none, inset: 3pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [*Item*], [*x*], [*y*], [*Note*],
      ..("E", "A", "B", "C", "D").map(n => ([vertex *#n*], [#f3(V.at(n).at(0))], [#f3(V.at(n).at(1))], [#if n == "E" [the rear corner = the origin; x along the right wall E → D, y square to it] else if n == "A" [the left wall's end (with A–B #f2(AB))] else if n == "D" [the right wall's end] else if n == "B" [the left front post] else [the right front post]])).flatten(),
      table.cell(colspan: 4)[Google Earth (provisional): the roof's outline *#f2(ge-area) m²*, perimeter *#f2(ge-perim) m*, the wall angle *≈ #ga°*],
    )
    #v(3pt)
    #text(11pt, weight: "bold", fill: green)[Heights (schematic section, the front B–C → the rear corner E, 1 m = 2 cm)]
    #v(2pt)
    #cetz.canvas(length: 2cm, {
      import cetz.draw: *
      let d = hE; let top = deck-h + ceil-h; let p = p-front
      line((-1.9, 0), (d + 0.7, 0), stroke: 0.8pt + dark)                                         // the paving
      rect((0, 0), (d, deck-h), fill: sand, stroke: 0.6pt + dark)                                  // the deck inside the posts
      rect((-p, 0), (0, deck-h), fill: sand.lighten(45%), stroke: (paint: amber, thickness: 0.8pt, dash: "dashed"))   // the deck beyond the posts' line: to confirm
      rect((d, 0), (d + wt, wall-h), fill: dark, stroke: none)                                     // the walls at the rear corner (nominal thickness)
      line((0, top), (d, top), stroke: (paint: amber, thickness: 1.6pt))                           // the roof's underside
      line((-p, top), (0, top), stroke: (paint: amber, thickness: 1.6pt, dash: "dashed"))          // the roof beyond the posts' line: to confirm
      line((0, deck-h), (0, top), stroke: 1.6pt + dark)                                            // a front post
      line((-0.85, 0), (-0.85, deck-h), stroke: 0.5pt + dark, mark: (start: "|", end: "|")); content((-0.95, deck-h / 2), anchor: "east", text(7pt)[#f2(deck-h)])
      line((-0.85, deck-h), (-0.85, top), stroke: 0.5pt + dark, mark: (start: "|", end: "|")); content((-0.95, deck-h + ceil-h / 2), anchor: "east", text(7pt)[#f2(ceil-h) deck → the roof beams' underside])
      line((d + 0.6, 0), (d + 0.6, wall-h), stroke: 0.5pt + dark, mark: (start: "|", end: "|")); content((d + 0.7, wall-h / 2), anchor: "west", text(7pt)[#f2(wall-h) the walls, paving → roof])
      line((-p, deck-h + 0.4), (0, deck-h + 0.4), stroke: 0.5pt + amber.darken(25%), mark: (start: "|", end: "|"))
      content((0.08, deck-h + 0.4), anchor: "west", text(6.5pt, fill: amber.darken(30%))[#f2(p) beyond the posts' line · owner 11 Dec 2026])
      content((d / 2, deck-h / 2), text(6.5pt)[deck])
      content((d / 2, top + 0.14), text(6.5pt, fill: amber.darken(25%))[flat roof: dark beams, translucent amber panels (depth, build-up and edge not measured)])
      content((-1.3, -0.14), text(6.5pt, fill: soft)[paving ±0.00]); content((d / 2, -0.14), text(6.5pt, fill: soft)[the posts' line B–C → E: #f2(hE) computed · the edge → E: #f2(depth) measured])
    })
    #v(1pt)
    #text(8pt, fill: soft)[Check: #f2(ceil-h) + #f2(deck-h) = #f2(ceil-h + deck-h) = the walls' #f2(wall-h): #if calc.abs(ceil-h + deck-h - wall-h) <= tol [agrees.] else [DOES NOT AGREE.] The roof is flat (the same height at the front and the back). The two dark half-height panels stand on the short sides A–B and C–D (not in this section); their height is not measured.]
  ],
  [
    #text(11pt, weight: "bold", fill: green)[To measure on the next visit]
    #v(-2pt)
    + *The deck's and the roof's edges against the posts' lines:* how far each runs past A–B, B–C and C–D (≈ #f2(p-front) expected at the front), and how far the roof reaches over the two walls (≈ #f2(w-roof) computed). *The depth again,* square to the front, noting from which edge.
    + *One check diagonal* (the seven lengths have none spare): A–D (expected #f2(dist(V.A, V.D))), B–D (#f2(dist(V.B, V.D))) or A–C (#f2(dist(V.A, V.C))).
    + *The wall angle directly:* mark 2.00 m from E along each wall and measure between the two marks (#f2(4 * calc.sin(wall-angle / 2)) for #f1(wall-angle.deg())°; #f2(4 * calc.sin(ge-angle * 0.5deg)) for Google Earth's #ga°).
    + *The walls again:* E–A and E–D to the posts (the second readings 4.30 / 4.20 look like the diagonals); the walls' thickness and material.
    + *The posts' section;* whether A and D stand at the wall ends or against the walls' faces.
    + *The two half-height panels* (A–B and C–D): their height, thickness and material; fixed or removable.
    + *The roof:* the beams' direction, spacing and depth.
    + *The crack in the rear-left wall (E–A):* where it starts and ends, its width, photos with a scale; to be inspected before any work.
    + *The compass direction* (north on the plan) and *the wind.*
    + *Photos,* numbered, into `photos/`, referenced in the CSV.
    + *The distance to the house door.*
    + *The electrics:* the nearest supply point (the layout is decided in the design).
    #v(4pt)
    #text(11pt, weight: "bold", fill: green)[Open items]
    #v(-2pt)
    #table(columns: (auto, 1fr), stroke: none, inset: 3pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [*Item*], [*State*],
      [#text(fill: green)[*A–B, the left short side*]], [#text(fill: green)[closed: #f2(AB), the same as C–D (owner, 8 Dec 2026)]],
      [*The wall angle at E*], [#f1(wall-angle.deg())° from the measurements; Google Earth ≈ #ga°: a direct check (items 2 and 3)],
      [#text(fill: amber.darken(30%))[*The deck / roof projection*]], [open: #f2(p-front) m beyond the posts' line from the depth 3.66 (owner, 11 Dec 2026); over the walls ≈ #f2(w-roof) computed, to confirm (item 1)],
      [The crack in the rear-left wall], [open: inspect before any work (item 8)],
      [The compass and the wind], [open: north on the plan is "to confirm"],
      [The electrics], [open: decided in the design; the supply point to note],
      [Photos], [open: none in `photos/` yet],
      [The distance to the house door], [open],
      [#text(fill: green)[*The spacing between the two front posts*]], [#text(fill: green)[closed: #f2(m("front_posts_spacing")) face to face (owner, 10 Dec 2026); the deck's front edge is the #f2(BC): it projects past the posts; the drawing is kept as it is (owner)]],
      [The height of the two half-panels], [open (item 6)],
    )
  ],
)

// ====================================================================================================================
// ---------- Existing state v1 (frozen, 10 Dec 2026): the furniture inventory, the fixed site features, the electrical as found, the defects ----------
// Record only. data/furniture.csv (the owner's set at its real sizes; the TV table and the TV: TBC) and data/site_features.csv (positions APPROXIMATE).
#let furn = csv("../data/furniture.csv", row-type: dictionary)
#let feat = csv("../data/site_features.csv", row-type: dictionary)
#let frow(id) = feat.find(r => r.id == id)
#let num(t, key) = float(t.match(regex("\\b" + key + " (-?[0-9.]+)")).captures.at(0))   // "x -1.14; y 5.00 (…)" → the number after the key
#let tD = dir(sub(D, E))
#let to-plan(p) = add(E, pol(len(p), tD - dir(p)))      // the vertex frame of the CSV (origin E, x along E → D, y towards the seating) → this plan
#let leaf = rgb("#3e6b3a")
#let leaf-fill = rgb("#cfe0c3")
#let wire = rgb("#1e1e1e")
#let wood = rgb("#d8b98c")
#let crack-col = rgb("#8a2d1c")
#let wx = 2.6                                   // the boundary walls drawn on past A and D (they continue; the trees stand against them)
#let A2 = add(A, mul(unit(sub(A, E)), wx))
#let D2 = add(D, mul(unit(sub(D, E)), wx))
#let on-wall(wall, along) = if wall == "E-A" { add(E, mul(unit(sub(A, E)), along)) } else { add(E, mul(unit(sub(D, E)), along)) }
#let tree-c(id) = { let r = frow(id); to-plan((num(r.approx_position, "x"), num(r.approx_position, "y"))) }
#let assumption = block(fill: rgb("#fbe3dd"), inset: 5pt, radius: 2pt, width: 100%)[#text(fill: red, weight: "bold")[ASSUMPTION · the owner will confirm:] the crack CRACK1 and the cable stub WIRE-L are on wall *E–A* (the left wall); the socket SKT1 and the cable stub WIRE-R are on wall *E–D* (the right wall). All positions on the walls and on the ceiling are approximate (not measured).]
#let sheet-title(t, sub) = { text(17pt, weight: "bold", fill: green)[Winter majlis · existing state v1 · #t]; linebreak(); text(8.5pt, fill: gray, sub); v(4pt) }

// the base plan for the sheets 4–6: the deck, the two walls (continued), the posts, the panels, the roof edge, the letters
#let plan-base() = {
  import cetz.draw: *
  line(..deck-edge, close: true, fill: sand.lighten(45%), stroke: none)
  line(E, A, B, C, D, close: true, fill: sand, stroke: none)
  line(E, A2, add(A2, mul(nA, wt)), Eout, close: true, fill: dark, stroke: none)
  line(E, D2, add(D2, mul(nD, wt)), Eout, close: true, fill: dark, stroke: none)
  line(B, C, stroke: (paint: dark, thickness: 0.7pt, dash: "dash-dotted"))
  half-panel(A, B); half-panel(C, D)
  line(..roof-edge, close: true, stroke: (paint: amber, thickness: 0.9pt, dash: "dashed"))
  for p in (A, B, C, D) { rect(add(p, (-ps / 2, -ps / 2)), add(p, (ps / 2, ps / 2)), fill: dark, stroke: 0.5pt + dark) }
  content(add(Eout, mul(unit(sub(Eout, G)), 0.22)), text(11pt, weight: "bold", fill: dark)[E])
  for (n, p) in (("A", A), ("B", B), ("C", C), ("D", D)) { content(add(p, mul(unit(sub(p, G)), 0.42)), text(11pt, weight: "bold", fill: dark)[#n]) }
  content(add(lerp(E, A, 0.5), mul(nA, 0.1)), angle: dir(sub(E, A)), text(6pt, fill: white)[wall E–A #f2(EA) · continues past A])
  content(add(lerp(E, D, 0.5), mul(nD, 0.1)), angle: dir(sub(D, E)), text(6pt, fill: white)[wall E–D #f2(ED) · continues past D])
  content((BC / 2, -p-front - 0.3), text(7pt, fill: soft)[the open front B–C #f2(BC) · the yard / paving ±0.00])
  content((BC / 2, hE * 0.16), text(7pt, fill: soft)[deck +#f2(deck-h) · roof underside +#f2(ceil-h) above it])
}
#let tree-circle(id) = {
  import cetz.draw: *
  let r = frow(id); let c = tree-c(id); let dia = num(r.size, "dia")
  circle(c, radius: dia / 2, fill: leaf-fill, stroke: 0.8pt + leaf)
  for k in range(8) { line(c, add(c, pol(dia / 2 - 0.04, k * 45deg)), stroke: 0.4pt + leaf) }
  circle(c, radius: 0.06, fill: rgb("#5a4030"), stroke: none)
}
// a wall elevation seen from inside the seating: wall "E-A" with E at the right, "E-D" with E at the left; items at (along from E, height above the paving)
#let elev(wall, L, items: (), crack: none, blocks: false, scale: 1.0) = {
  import cetz.draw: *
  let X(along) = if wall == "E-A" { L - along } else { along }
  let top = wall-h
  rect((0, 0), (L, top), fill: rgb("#f3f0e8"), stroke: 0.6pt + dark)
  if blocks {                                                                              // a schematic block pattern (the joints the crack follows): 0.40 × 0.20, NOT surveyed
    for j in range(int(top / 0.2) + 1) { line((0, j * 0.2), (L, j * 0.2), stroke: 0.25pt + luma(200)) }
    for j in range(int(top / 0.2) + 1) { for i in range(int(L / 0.4) + 2) { let x = i * 0.4 - (if calc.odd(j) { 0.2 } else { 0 }); if x > 0 and x < L { line((x, j * 0.2), (x, calc.min(top, (j + 1) * 0.2)), stroke: 0.25pt + luma(200)) } } }
  }
  rect((0, 0), (L, deck-h), fill: sand, stroke: 0.4pt + dark)                              // the deck against the wall
  rect((0, top), (L, top + 0.12), fill: rgb("#4a3a2c"), stroke: none)                      // the roof beams / frame on the wall's top
  line((0, -0.02), (L, -0.02), stroke: 0.8pt + dark)                                        // the paving
  content((L / 2, deck-h / 2), text(6pt)[deck +#f2(deck-h)])
  content((L / 2, top + 0.06), text(6pt, fill: white)[beams' underside +#f2(wall-h) · dark beams, yellowish panels])
  content((L / 2, -0.15), text(6.5pt, fill: soft)[wall #wall · #f2(L) × #f2(wall-h) · seen from inside the seating])
  content((X(0), top + 0.3), text(10pt, weight: "bold", fill: dark)[E])
  content((X(L), top + 0.3), text(10pt, weight: "bold", fill: dark)[#if wall == "E-A" [A] else [D]])
  for it in items {
    let (id, along, h, kind) = it
    let p = (X(along), h)
    if kind == "wire" { line(p, add(p, (0.04, -0.09)), add(p, (-0.03, -0.17)), stroke: 1.2pt + wire); circle(p, radius: 0.03, fill: wire, stroke: none) }
    if kind == "socket" { rect(add(p, (-0.043, -0.043)), add(p, (0.043, 0.043)), fill: white, stroke: 0.7pt + dark); circle(p, radius: 0.012, fill: dark, stroke: none) }
    let side = if X(along) > L / 2 { -1 } else { 1 }
    if kind == "wire" { line(p, (X(along), top + 0.3), stroke: 0.4pt + red) }
    content(if kind == "wire" { (X(along), top + 0.38) } else { add(p, (side * 0.14, 0)) }, anchor: if kind == "wire" { "center" } else if side > 0 { "west" } else { "east" }, text(6.5pt, fill: red)[*#id* · #if kind == "wire" [loose cable stub] else [switched socket] · #f2(along) from E, #f2(h) high · approx.])
  }
  if crack != none {
    line(..crack.map(((t, h)) => (X(t), h)), stroke: (paint: crack-col, thickness: 1.6pt))
    let (t0, h0) = crack.first(); let (t1, h1) = crack.last()
    content((X(t0) + (if wall == "E-A" { -0.12 } else { 0.12 }), h0 - 0.1), anchor: if wall == "E-A" { "east" } else { "west" }, text(6.5pt, fill: crack-col)[*CRACK1* starts near the top, close to E · approx.])
    content((X(t1), h1 - 0.1), anchor: "north", text(6.5pt, fill: crack-col)[runs down to ≈ #f2(h1) above the paving · path schematic])
  }
}
#let crack-path = ((0.30, 2.70), (0.55, 2.70), (0.55, 2.30), (0.85, 2.30), (0.85, 1.90), (1.15, 1.90), (1.15, 1.45), (1.45, 1.45), (1.45, 1.00), (1.75, 1.00), (1.75, 0.40))   // the same schematic path as 3d/build_model.py
#let feat-table(ids) = table(columns: (auto, auto, 1fr, 1fr, auto, auto, 1fr), stroke: none, inset: 2.8pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
  [*Id*], [*Type*], [*Location*], [*Approx. position*], [*Size*], [*Status*], [*Note*],
  ..ids.map(id => { let r = frow(id); ([*#r.id*], [#r.type], [#r.location], [#r.approx_position], [#r.size], [#r.status], [#r.note]) }).flatten(),
)

// ---------- Sheet 3 · Furniture inventory ----------
#pagebreak()
#sheet-title([Furniture inventory], [data/furniture.csv · the owner's set at its real sizes (10 Dec 2026) · plan-view outlines to scale, NOT placed in the majlis (the arrangement is not part of the frozen state) · the TV table and the TV: sizes TBC · metres])
#table(columns: (auto, 1fr, auto, auto, auto, auto, auto, 1.4fr, 1fr), stroke: none, inset: 3pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
  [*Id*], [*Item*], [*qty*], [*L × D (m)*], [*H total*], [*seat*], [*arm*], [*Material*], [*Note*],
  ..furn.map(r => ([*#r.id*], [#r.item], [#r.qty], [#if r.length_m == "" [— (TBC)] else [#r.length_m × #r.depth_m]], [#if r.height_total_m == "" [—] else [#r.height_total_m]], [#r.seat_h_m], [#r.arm_h_m], [#r.material], [#r.note])).flatten(),
)
#v(6pt)
#text(11pt, weight: "bold", fill: green)[Plan-view outlines · 1 m = 5 cm · the front of each seat at the bottom]
#v(2pt)
#let outline(id, x0) = {
  import cetz.draw: *
  let r = furn.find(r => r.id == id)
  if r.length_m != "" {
    let L = float(r.length_m); let Dp = float(r.depth_m)
    if id == "TABLE" {
      rect((x0, 0), (x0 + L, Dp), fill: rgb("#c9b08a"), stroke: 0.6pt + dark)                                   // the bronze smoked glass top
      rect((x0 + 0.03, 0.03), (x0 + L - 0.03, Dp - 0.03), stroke: (paint: dark, thickness: 0.4pt, dash: "dashed"))   // the metal frame under it
    } else {
      rect((x0, 0), (x0 + L, Dp), fill: rgb("#e6e0d2"), stroke: 0.6pt + dark)                                   // the seat pad
      rect((x0, 0), (x0 + 0.06, Dp), fill: wood, stroke: 0.4pt + dark); rect((x0 + L - 0.06, 0), (x0 + L, Dp), fill: wood, stroke: 0.4pt + dark)   // the wooden armrest tops
      rect((x0 + 0.06, Dp - 0.14), (x0 + L - 0.06, Dp), fill: rgb("#d4cdbd"), stroke: 0.4pt + dark)              // the back pad
      if id == "SOFA2" { line((x0 + L / 2, 0), (x0 + L / 2, Dp - 0.14), stroke: 0.4pt + dark) }
    }
    dim((x0, 0), (x0 + L, 0), -0.16, [#f2(L)], size: 7pt)
    dim((x0 + L, 0), (x0 + L, Dp), -0.16, [#f2(Dp)], size: 7pt)
    content((x0 + L / 2, Dp + 0.2), text(8pt, weight: "bold")[#r.id · #r.item · ×#r.qty])
  } else {
    let L = if id == "TV" { 1.10 } else { 0.60 }; let Dp = if id == "TV" { 0.10 } else { 0.45 }
    rect((x0, 0), (x0 + L, Dp), stroke: (paint: red, thickness: 0.6pt, dash: "dashed"))
    content((x0 + L / 2, Dp / 2), text(7pt, fill: red)[size TBC])
    content((x0 + L / 2, Dp + 0.2), text(8pt, weight: "bold")[#r.id · #r.item · ×#r.qty])
    content((x0 + L / 2, -0.16), text(6.5pt, fill: red)[to be measured · box not to scale])
  }
}
#cetz.canvas(length: 5cm, {
  import cetz.draw: *
  outline("SOFA2", 0); outline("CHAIR1", 1.6); outline("TABLE", 2.6); outline("TVTABLE", 4.3); outline("TV", 5.7)
})
#v(10pt)
#grid(columns: (auto, 1fr), column-gutter: 20pt,
  [
    #text(11pt, weight: "bold", fill: green)[Side view · sofa and chair (the same profile) · table · 1 m = 5 cm]
    #v(2pt)
    #cetz.canvas(length: 5cm, {
      import cetz.draw: *
      let Dp = 0.67; let HS = 0.40; let HA = 0.57; let H = 0.71
      line((-0.2, 0), (2.2, 0), stroke: 0.8pt + dark)
      rect((0, 0), (Dp, 0.03), fill: white, stroke: 0.5pt + dark)                                     // the sled runner
      rect((0, HS - 0.12), (Dp, HS - 0.09), fill: white, stroke: 0.5pt + dark)                         // the box frame
      line((0.03, 0.03), (0.03, HS - 0.12), stroke: 0.8pt + dark); line((Dp - 0.03, 0.03), (Dp - 0.03, HS - 0.12), stroke: 0.8pt + dark)
      rect((0.14, HS - 0.09), (Dp - 0.01, HS), fill: rgb("#e6e0d2"), stroke: 0.5pt + dark)              // the seat pad
      rect((0.035, HS), (0.14, H), fill: rgb("#d4cdbd"), stroke: 0.5pt + dark)                          // the back pad
      line((0.035, HS - 0.09), (0.035, H), stroke: 0.8pt + dark)                                       // the back frame
      rect((0, HA - 0.03), (Dp, HA), fill: wood, stroke: 0.5pt + dark)                                  // the wooden armrest top
      line((0.03, HS - 0.09), (0.03, HA - 0.03), stroke: 0.8pt + dark); line((Dp - 0.03, HS - 0.09), (Dp - 0.03, HA - 0.03), stroke: 0.8pt + dark)
      dim((Dp, 0), (Dp, HS), -0.14, [seat #f2(HS)], size: 6.5pt); dim((Dp, 0), (Dp, HA), -0.3, [arm #f2(HA)], size: 6.5pt); dim((Dp, 0), (Dp, H), -0.46, [total #f2(H)], size: 6.5pt)
      dim((0, 0), (Dp, 0), -0.12, [#f2(Dp)], size: 6.5pt)
      content((Dp / 2, H + 0.12), text(7.5pt, weight: "bold")[SOFA2 / CHAIR1 · side])
      let x0 = 1.45; let W = 0.50; let HT = 0.35
      rect((x0, HT - 0.012), (x0 + W, HT), fill: rgb("#c9b08a"), stroke: 0.5pt + dark)                 // the bronze glass top
      line((x0 + 0.03, 0), (x0 + 0.03, HT - 0.012), stroke: 0.8pt + dark); line((x0 + W - 0.03, 0), (x0 + W - 0.03, HT - 0.012), stroke: 0.8pt + dark)
      dim((x0 + W, 0), (x0 + W, HT), -0.14, [#f2(HT)], size: 6.5pt); dim((x0, 0), (x0 + W, 0), -0.12, [#f2(W)], size: 6.5pt)
      content((x0 + W / 2, HT + 0.14), text(7.5pt, weight: "bold")[TABLE · end view])
    })
  ],
  [
    #text(11pt, weight: "bold", fill: green)[Notes]
    - *Recorded, not arranged:* the pieces are listed and drawn at their sizes; where they stand today is not part of the frozen state, and no arrangement is proposed here.
    - *Sofa and chair:* white metal box frame on sled legs, wooden armrest tops, light seat pads; seat 0.40, armrest 0.57, back 0.71 above the floor.
    - *Coffee table:* white metal frame, *bronze smoked glass* top (an earlier "grey glass" was wrong), 0.94 × 0.50 × 0.35.
    - *TBC:* the carved gold wooden side table (turned legs) and the Panasonic flat screen: sizes to be measured on the next visit.
    - The 3D model (`3d/build_model.py`) carries the sofa, the chair and the table as functions at these sizes, ready for the layout step; nothing is placed in it.
  ],
)

// ---------- Sheet 4 · Fixed site features ----------
#pagebreak()
#sheet-title([Fixed site features · the two trees], [data/site_features.csv · TREE1 and TREE2 stay (FIXED) · drawn outside the deck on the paving · *approx. positions* (not measured) · the walls continue past A and D (drawn on #f2(wx) m) · 1 m = 2.2 cm])
#grid(columns: (auto, 1fr), column-gutter: 14pt,
  cetz.canvas(length: 2.2cm, {
    import cetz.draw: *
    plan-base()
    tree-circle("TREE1"); tree-circle("TREE2")
    let c1 = tree-c("TREE1"); let c2 = tree-c("TREE2")
    content(add(c1, (0, -num(frow("TREE1").size, "dia") / 2 - 0.3)), align(center, text(7pt, fill: leaf)[*TREE1* · Norfolk pine · h ≈ #f2(num(frow("TREE1").size, "height"))\ planter ⌀ #f2(num(frow("TREE1").size, "dia")) · *approx. position*\ #text(fill: soft)[against the wall that continues E–A]]))
    content(add(c2, (0, -num(frow("TREE2").size, "dia") / 2 - 0.3)), align(center, text(7pt, fill: leaf)[*TREE2* · Norfolk pine · h ≈ #f2(num(frow("TREE2").size, "height"))\ planter ⌀ #f2(num(frow("TREE2").size, "dia")) · *approx. position*\ #text(fill: red)[many dry brown branches · needs care]]))
    let N = (D.at(0) + 0.5, hE + 0.3)
    line(add(N, (0, -0.45)), N, stroke: (paint: soft, thickness: 1pt, dash: "dashed"), mark: (end: ">"))
    content(add(N, (0, 0.13)), text(9pt, weight: "bold", fill: soft)[N ?])
  }),
  [
    #text(11pt, weight: "bold", fill: green)[The trees]
    #v(-2pt)
    - Both trees are *fixed*: they stay, and the design must work round them (their roots and planters, their shade, the branches near the roof's edge).
    - Their positions are *approximate*: judged from the site, not measured. To measure next: the planter's centre from the posts A and D and from the walls, the trunk's diameter, the crown's spread over the roof.
    - TREE2 has many dry brown branches: care (watering, pruning of the dead wood) before any work near it.
    - The vertex frame of the positions: origin E, x along the wall E → D, y square to it towards the seating (as the vertex rows of `data/measurements.csv`).
  ],
)
#v(4pt)
#feat-table(("TREE1", "TREE2"))

// ---------- Sheet 5 · Electrical as found ----------
#pagebreak()
#sheet-title([Electrical as found], [data/site_features.csv · LIGHT1, WIRE-L, WIRE-R, SKT1 as found on 10 Dec 2026 · all positions *approximate* · the electrics of the majlis are decided in the design, later · plan 1 m = 2.0 cm · elevations 1 m = 2.3 cm])
#assumption
#v(4pt)
#grid(columns: (auto, 1fr), column-gutter: 14pt,
  cetz.canvas(length: 2.0cm, {
    import cetz.draw: *
    plan-base()
    let lc = to-plan((num(frow("LIGHT1").approx_position, "x"), num(frow("LIGHT1").approx_position, "y")))
    circle(lc, radius: 0.125, fill: white, stroke: 0.8pt + dark)
    for k in range(3) { circle(add(lc, pol(0.16, k * 120deg + 17deg)), radius: 0.1, fill: rgb("#ead9b8"), stroke: 0.5pt + dark) }
    content(add(lc, (0, 0.5)), align(center, text(7pt)[*LIGHT1* · pendant, 3 shades on a round plate\ near the ceiling's centre · approx.]))
    let wl = on-wall("E-A", num(frow("WIRE-L").approx_position, "along")); let wr = on-wall("E-D", num(frow("WIRE-R").approx_position, "along")); let sk = on-wall("E-D", num(frow("SKT1").approx_position, "along"))
    circle(wl, radius: 0.07, fill: wire, stroke: none); circle(wr, radius: 0.07, fill: wire, stroke: none)
    rect(add(sk, (-0.07, -0.07)), add(sk, (0.07, 0.07)), fill: white, stroke: 0.8pt + dark)
    content(add(wl, mul(nA, 0.45)), angle: dir(sub(E, A)), text(6.5pt, fill: red)[WIRE-L · cable stub at the wall's top · on E–A: ASSUMED])
    content(add(wr, mul(nD, 0.45)), angle: dir(sub(D, E)), text(6.5pt, fill: red)[WIRE-R · cable stub at the wall's top · on E–D: ASSUMED])
    content(add(sk, mul(nD, 0.75)), angle: dir(sub(D, E)), text(6.5pt, fill: red)[SKT1 · socket, high · on E–D: ASSUMED])
  }),
  [
    #cetz.canvas(length: 2.3cm, { elev("E-A", EA, items: (("WIRE-L", num(frow("WIRE-L").approx_position, "along"), num(frow("WIRE-L").approx_position, "h"), "wire"),)) })
    #v(8pt)
    #cetz.canvas(length: 2.3cm, { elev("E-D", ED, items: (("WIRE-R", num(frow("WIRE-R").approx_position, "along"), num(frow("WIRE-R").approx_position, "h"), "wire"), ("SKT1", num(frow("SKT1").approx_position, "along"), num(frow("SKT1").approx_position, "h"), "socket"))) })
  ],
)
#v(4pt)
#feat-table(("LIGHT1", "WIRE-L", "WIRE-R", "SKT1", "CEILING"))

// ---------- Sheet 6 · Defects ----------
#pagebreak()
#sheet-title([Defects · the crack in wall E–A], [data/site_features.csv · CRACK1: a stepped diagonal crack following the block joints, from near the top close to corner E down towards the floor · *inspect before chasing* · the drawn path is schematic (start, end and direction from the owner's description; the block pattern is not surveyed) · elevation 1 m = 3.4 cm])
#assumption
#v(4pt)
#grid(columns: (auto, 1fr), column-gutter: 16pt,
  cetz.canvas(length: 3.4cm, { elev("E-A", EA, crack: crack-path, blocks: true) }),
  [
    #cetz.canvas(length: 1.5cm, {
      import cetz.draw: *
      plan-base()
      let p0 = on-wall("E-A", crack-path.first().at(0)); let p1 = on-wall("E-A", crack-path.last().at(0))
      line(add(p0, mul(nA, 0.1)), add(p1, mul(nA, 0.1)), stroke: (paint: crack-col, thickness: 2.4pt))
      content(add(lerp(p0, p1, 0.5), mul(nA, 0.55)), angle: dir(sub(E, A)), text(7pt, fill: crack-col)[*CRACK1* on E–A · ≈ #f2(crack-path.first().at(0)) to #f2(crack-path.last().at(0)) from E · ASSUMED wall])
    })
    #v(4pt)
    #block(fill: rgb("#f6e7c8"), inset: 5pt, radius: 2pt, width: 100%)[*Inspect before chasing.* No chasing, drilling or fixing into wall E–A near the crack until it has been inspected: its width, whether it is through the wall, whether it moves (a tell-tale), and its cause (the foundation, the roof's load on the wall, the tree's roots nearby). Photos with a scale on the next visit.]
    - *What to record next:* the crack's start and end measured from E and from the paving; its width at three points; both faces of the wall; the block size and bond (the drawn 0.40 × 0.20 pattern is schematic).
    - The wall E–A is the one with TREE1 against its continuation past A: note whether the crack is on the tree's side.
  ],
)
#v(4pt)
#feat-table(("CRACK1",))

// ---------- the wall concepts A, B, C (sheets 7-15): studies/walls.typ ----------
#include "walls.typ"

// ---------- the plain walls P1, P2, P3: the lighting only (sheets 10-12, the pages 16-18): studies/plain.typ ----------
#include "plain.typ"

// ---------- the full concepts F1, F2, F3: floor + deck edge + walls + ceiling + lighting + colours (sheets 13-15, the pages 19-21): studies/full.typ ----------
#include "full.typ"

// ---------- the second round G1, G2, G3: one white / light-grey palette, festoon / hidden glow / globes (sheets 16-18, the pages 22-24): studies/full2.typ ----------
#include "full2.typ"

// ---------- G1 FINAL: the approved concept G1 with the floor in light lead grey: the four renders + the colour and material schedule (sheet 19, the page 25): studies/final.typ ----------
#include "final.typ"
