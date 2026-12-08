// existing.typ · Winter majlis · the EXISTING covered corner seating, drawn as a PENTAGON E–A–B–C–D from the owner's measurements (owner's correction, 8 Dec 2026). No design yet.
// The first drawing (commit 9fef142) read the seating as a triangle: that was wrong.
// Compile from the repo root:  typst compile --root . studies/existing.typ output/winter_majlis.pdf
// Every length comes from data/measurements.csv; nothing is invented: what the measurements do not fix is drawn red / dashed and listed as "to measure on the next visit".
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

// ---------- The measurements (data/measurements.csv) ----------
#let rows = csv("../data/measurements.csv", row-type: dictionary)
#let row(item) = rows.find(r => r.item == item)
#let m(item) = float(row(item).value_m)
#let EA = m("left_wall_length")                 // the left wall: E → the post A at its end
#let ED = m("right_wall_length")                // the right wall: E → the post D at its end
#let BC = m("platform_front_length")            // the open front between the two front posts
#let CD = m("right_column_to_wall")             // the right short side
#let BE = m("left_column_to_rear_corner")       // diagonal: the left front post → the rear corner
#let CE = m("right_column_to_rear_corner")      // diagonal: the right front post → the rear corner
#let AB = m("edge_AB_provisional")              // NOT measured: Google Earth, provisional
#let depth = m("platform_depth")                // "from the front edge back to the rear corner"
#let deck-h = m("platform_height")
#let ceil-h = m("ceiling_height_platform")
#let wall-h = m("wall_height_paving")
#let ge-area = m("google_earth_roof_area")
#let ge-perim = m("google_earth_roof_perimeter")
#let tol = 0.05                                 // mismatches above this are reported

// ---------- Helpers ----------
#let f2(v) = { let r = int(calc.round(calc.abs(v) * 100)); let d = calc.rem(r, 100); (if v < -0.004 { "−" } else { "" }) + str(calc.quo(r, 100)) + "." + (if d < 10 { "0" } else { "" }) + str(d) }
#let f3(v) = { let r = int(calc.round(calc.abs(v) * 1000)); let d = calc.rem(r, 1000); (if v < -0.0004 { "−" } else { "" }) + str(calc.quo(r, 1000)) + "." + (if d < 10 { "00" } else if d < 100 { "0" } else { "" }) + str(d) }
#let f1(v) = { let r = int(calc.round(calc.abs(v) * 10)); str(calc.quo(r, 10)) + "." + str(calc.rem(r, 10)) }
#let sgn(v) = (if v >= 0 { "+" } else { "" }) + f2(v)
#let ang(a, b, c) = calc.acos((a * a + b * b - c * c) / (2 * a * b))   // the angle between the sides a and b of a triangle, opposite the side c
#let tarea(a, b, g) = 0.5 * a * b * calc.sin(g)

// ---------- The pentagon ----------
// three triangles round E: E–D–C (all three sides measured), E–C–B (all three measured), E–B–A (E–A and B–E measured, A–B provisional)
#let aDEC = ang(ED, CE, CD)
#let aCEB = ang(CE, BE, BC)
#let aBEA = ang(BE, EA, AB)
#let wall-angle = aDEC + aCEB + aBEA
#let a-fixed = aDEC + aCEB                      // the part of the wall angle the measurements fix: D–E–B
#let ar1 = tarea(ED, CE, aDEC)
#let ar2 = tarea(CE, BE, aCEB)
#let ar3 = tarea(BE, EA, aBEA)
#let area = ar1 + ar2 + ar3
#let perim = EA + AB + BC + CD + ED
#let iA = ang(EA, AB, BE)
#let iB = ang(BE, BC, CE) + ang(BE, AB, EA)
#let iC = ang(CE, CD, ED) + ang(CE, BC, BE)
#let iD = ang(ED, CD, CE)
#let hE = 2 * ar2 / BC                          // the height from the front B–C to the rear corner E
#let sens = (ang(BE, EA, AB + 0.1) - ang(BE, EA, AB - 0.1)).deg() / 2   // degrees of wall angle per 0.10 m of A–B
// the vertices in the local frame of the CSV: origin E, x along the right wall E → D, y square to it towards the seating
#let pol(r, t) = (r * calc.cos(t), r * calc.sin(t))
#let V = (E: (0.0, 0.0), D: pol(ED, 0deg), C: pol(CE, aDEC), B: pol(BE, a-fixed), A: pol(EA, wall-angle))
#let dist(p, q) = calc.sqrt(calc.pow(p.at(0) - q.at(0), 2) + calc.pow(p.at(1) - q.at(1), 2))
// Google Earth: the roof's outline against the deck
#let dA = ge-area - area
#let k-mitre = (wall-angle, iA, iB, iC, iD).map(a => calc.tan((180deg - a) / 2)).sum()
#let d-all = (-perim + calc.sqrt(perim * perim + 4 * k-mitre * dA)) / (2 * k-mitre)   // an even overhang on all five sides that gives the Google Earth area
#let perim-off = perim + 2 * k-mitre * d-all
#let d-open = dA / (AB + BC + CD)               // the same area on the three open sides only (first order)

// ---------- Checks ----------
#let issues = ()
#for (n, p) in V {
  let parts = row("vertex_" + n).notes.split(";")
  let x = float(parts.at(0).trim().slice(1).trim()); let y = float(parts.at(1).trim().slice(1).trim())
  if calc.abs(x - p.at(0)) > 0.0015 or calc.abs(y - p.at(1)) > 0.0015 { issues.push("vertex " + n + ": the CSV (" + str(x) + ", " + str(y) + ") differs from the computed (" + f3(p.at(0)) + ", " + f3(p.at(1)) + ")") }
}
#if calc.abs((wall-angle + iA + iB + iC + iD).deg() - 540) > 0.01 { issues.push("the pentagon's angles do not sum to 540°") }
#if (wall-angle, iA, iB, iC, iD).any(a => a >= 180deg) { issues.push("the pentagon is not convex") }

// ---------- Title ----------
#text(17pt, weight: "bold", fill: green)[Winter majlis · the existing corner seating · a pentagon (owner's measurements)]\
#text(8.5pt, fill: gray)[The owner's existing covered seating in the yard's corner (his old house) · data/measurements.csv, first site visit 5 Dec 2026, the owner's reading of 8 Dec 2026 · existing state only, no design · metres · plan 1 m = 3.2 cm · DRAFT: A–B is not measured yet]
#v(4pt)

// ---------- Plan geometry: the open front B–C along the bottom, the rear corner E above ----------
#let B = (0.0, 0.0)
#let C = (BC, 0.0)
#let E = (calc.sqrt(BE * BE - hE * hE), hE)
#let add(p, q) = (p.at(0) + q.at(0), p.at(1) + q.at(1))
#let sub(p, q) = (p.at(0) - q.at(0), p.at(1) - q.at(1))
#let mul(p, k) = (p.at(0) * k, p.at(1) * k)
#let dot(p, q) = p.at(0) * q.at(0) + p.at(1) * q.at(1)
#let len(p) = calc.sqrt(dot(p, p))
#let unit(p) = mul(p, 1 / len(p))
#let perp(p) = (-p.at(1), p.at(0))
#let lerp(p, q, t) = add(p, mul(sub(q, p), t))
#let dir(p) = calc.atan2(p.at(0), p.at(1))
#let tB = dir(sub(B, E))
#let tC = dir(sub(C, E))
#let D = add(E, pol(ED, tC + aDEC))             // beyond C, away from B
#let A = add(E, pol(EA, tB - aBEA))             // beyond B, away from C (PROVISIONAL: A–B)
#let G = mul(add(add(add(add(A, B), C), D), E), 0.2)
#let out(p, q) = { let n = perp(unit(sub(q, p))); if dot(n, sub(G, p)) > 0 { mul(n, -1) } else { n } }   // the outward normal of the edge p–q
#let nA = out(E, A)
#let nD = out(E, D)
#let wt = 0.15                                  // the walls' thickness: NOT measured, a nominal band for the drawing only
#let Eout = add(E, mul(add(nA, nD), wt / (1 + dot(nA, nD))))
#let ps = 0.10                                  // the posts' symbol (the section is not measured)
#let inr = 2 * area / perim
#let inset(p, d) = lerp(G, p, 1 - d / inr)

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

#grid(columns: (auto, 1fr), column-gutter: 14pt,
  cetz.canvas(length: 3.2cm, {
    import cetz.draw: *
    // the deck
    line(E, A, B, C, D, close: true, fill: sand, stroke: none)
    // the flat roof: taken over the deck's outline (drawn just inside it for legibility)
    line(..(E, A, B, C, D).map(p => inset(p, 0.07)), close: true, stroke: (paint: amber, thickness: 1pt, dash: "dashed"), fill: amber.transparentize(90%))
    // the diagonals (measured)
    line(B, E, stroke: (paint: soft, thickness: 0.6pt, dash: "dashed")); line(C, E, stroke: (paint: soft, thickness: 0.6pt, dash: "dashed"))
    content(add(lerp(E, B, 0.62), mul(perp(unit(sub(B, E))), 0.09)), angle: dir(sub(E, B)), text(7pt, fill: soft)[diagonal B–E #f2(BE)])
    content(add(lerp(E, C, 0.62), mul(perp(unit(sub(C, E))), 0.09)), angle: dir(sub(C, E)), text(7pt, fill: soft)[diagonal C–E #f2(CE)])
    // the two walls (nominal band outside the deck)
    line(E, A, add(A, mul(nA, wt)), Eout, close: true, fill: dark, stroke: none)
    line(E, D, add(D, mul(nD, wt)), Eout, close: true, fill: dark, stroke: none)
    // the open sides
    line(B, C, D, stroke: 1.2pt + dark)
    line(A, B, stroke: (paint: red, thickness: 1.4pt, dash: "dashed"))
    // the measured depth: where 3.72 from the rear corner lands, square to the front
    let ex = depth - hE
    let F = (E.at(0), 0.0)
    line(E, F, stroke: (paint: green, thickness: 0.8pt, dash: "dotted"))
    line(F, (E.at(0), -ex), stroke: (paint: red, thickness: 0.8pt, dash: "dotted"))
    line(add(F, (0.1, 0)), add(F, (0.1, 0.1)), add(F, (0, 0.1)), stroke: 0.4pt + green)
    line((0, -ex), (BC, -ex), stroke: (paint: red, thickness: 0.9pt, dash: "dashed"))
    content((BC - 0.05, -ex - 0.05), anchor: "north-east", text(6.5pt, fill: red)[the measured depth #f2(depth) ends here: #f2(ex) m in front of the posts' line B–C])
    content((E.at(0) + 0.1, hE * 0.33), angle: 90deg, text(7pt, fill: green)[E → front: *#f2(hE)* computed · #f2(depth) measured])
    // the angles at E
    let tA = dir(sub(A, E)); let tD = dir(sub(D, E))
    arc-at(E, 0.75, tA, tD, green, w: 1pt)
    arc-at(E, 0.52, tB, tC, soft, w: 0.5pt)
    tag(add(E, (0.0, -0.95)), text(9.5pt, weight: "bold", fill: green)[#f1(wall-angle.deg())°])
    tag(add(E, (0.0, -1.14)), text(6pt, fill: red)[the wall angle · provisional (A–B)])
    content(add(E, pol(0.62, (tB + tC) / 2 - 12deg)), text(6pt, fill: soft)[#f1(aCEB.deg())°])
    content(add(E, pol(0.98, (tC + tD) / 2)), text(6pt, fill: soft)[#f1(aDEC.deg())°])
    content(add(E, pol(0.98, (tA + tB) / 2)), text(6pt, fill: red)[#f1(aBEA.deg())°])
    // the interior angles at A, B, C, D
    for (p, a, c) in ((A, iA, red), (B, iB, red), (C, iC, soft), (D, iD, soft)) { content(lerp(p, G, 0.16), text(6.5pt, fill: c)[#f1(a.deg())°]) }
    // the four posts
    for p in (A, B, C, D) { rect(add(p, (-ps / 2, -ps / 2)), add(p, (ps / 2, ps / 2)), fill: dark, stroke: 0.5pt + dark) }
    // the vertices
    for (n, p, c) in (("E", Eout, dark), ("A", A, red), ("B", B, dark), ("C", C, dark), ("D", D, dark)) { content(add(p, mul(unit(sub(p, G)), 0.22)), text(12pt, weight: "bold", fill: c)[#n]) }
    content(add(Eout, (0, 0.42)), text(7.5pt)[the rear corner, where the two walls meet])
    content(add(A, (-0.3, 0.3)), anchor: "east", align(right, text(6.5pt)[post A, at the left wall's end\ #text(fill: red)[its place depends on A–B]]))
    content((0.12, -0.12), anchor: "west", text(6.5pt)[post B · left front post])
    content((BC - 0.12, -0.12), anchor: "east", text(6.5pt)[post C · right front post])
    content(add(D, (0.3, 0.22)), anchor: "west", text(6.5pt)[post D, at the\ right wall's end])
    // labels
    content((0.05, 1.5), align(center, text(8.5pt)[*deck +#f2(deck-h)*\ #text(6.5pt, fill: amber.darken(25%))[flat roof over it,\ underside +#f2(ceil-h) above the deck\ (outline taken on the deck's;\ its overhang to measure)]]))
    content(add(lerp(E, A, 0.5), mul(nA, 0.95)), angle: dir(sub(E, A)), text(6.5pt, fill: red)[LEFT WALL · its direction is provisional · a long stepped crack (rear-left): to inspect])
    content(add(lerp(E, D, 0.5), mul(nD, 0.95)), angle: dir(sub(D, E)), text(6.5pt, fill: soft)[RIGHT WALL])
    content(add(lerp(C, D, 0.5), mul(out(C, D), 0.95)), angle: dir(sub(D, C)), text(6.5pt, fill: soft)[right short side, open · the half-height panel here? to confirm])
    content((BC / 2, -1.22), text(7.5pt, fill: soft)[the yard / paving ±0.00 · the open front])
    // dimensions on every edge (outside)
    dim(E, A, -0.45, [E–A · left wall #f2(EA)], size: 8pt)
    dim(A, B, -0.4, [A–B ≈ #f2(AB) · to measure], col: red)
    dim(B, C, -0.68, [B–C · the open front between the two front posts #f2(BC)], size: 8pt)
    dim(C, D, -0.4, [C–D #f2(CD)], size: 8pt)
    dim(D, E, -0.45, [D–E · right wall #f2(ED)], size: 8pt)
    // north: not measured
    let N = (D.at(0) + 0.35, hE + 0.2)
    line(add(N, (0, -0.45)), N, stroke: (paint: soft, thickness: 1pt, dash: "dashed"), mark: (end: ">"))
    content(add(N, (0, 0.13)), text(9pt, weight: "bold", fill: soft)[N ?])
    content(add(N, (0, -0.62)), align(center, text(6.5pt, fill: red)[north:\ to confirm]))
    // scale bar
    let s0 = (A.at(0) - 0.3, -1.55)
    for i in range(4) { rect(add(s0, (i * 0.5, 0)), add(s0, (i * 0.5 + 0.5, 0.06)), fill: if calc.even(i) { dark } else { white }, stroke: 0.4pt + dark) }
    content(add(s0, (0, -0.1)), text(6.5pt)[0]); content(add(s0, (1, -0.1)), text(6.5pt)[1]); content(add(s0, (2, -0.1)), text(6.5pt)[2 m])
    content(add(s0, (2.2, 0.03)), anchor: "west", text(6.5pt, fill: soft)[1 m = 3.2 cm · black = measured · red = not measured / not agreeing · walls' thickness and posts' size nominal])
  }),
  [
    #text(11pt, weight: "bold", fill: green)[The pentagon E–A–B–C–D]
    #v(-2pt)
    #table(columns: (auto, auto, 1fr), stroke: none, inset: 2.6pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [*Edge*], [*m*], [*What*],
      [E–A], [#f2(EA)], [the left wall, to the post A at its end],
      [#text(fill: red)[A–B]], [#text(fill: red)[*≈ #f2(AB)*]], [#text(fill: red)[the left short open side: NOT measured · Google Earth, provisional]],
      [B–C], [#f2(BC)], [the open front between the two front posts],
      [C–D], [#f2(CD)], [the right short open side],
      [D–E], [#f2(ED)], [the right wall, to the post D at its end],
      [B–E], [#f2(BE)], [diagonal, the left front post → the rear corner],
      [C–E], [#f2(CE)], [diagonal, the right front post → the rear corner],
      [*perimeter*], [*#f2(perim)*], [with A–B ≈ #f2(AB)],
    )
    #v(2pt)
    *How it is built.* Triangle E–D–C from #f2(ED), #f2(CD) and #f2(CE) m; triangle E–C–B from #f2(CE), #f2(BC) and #f2(BE) m: both fully measured. Then A on the left wall at #f2(EA) from E. *The measurements do not fix the left wall's direction:* only A–B does. So A–B is taken as ≈ #f2(AB) (Google Earth) and everything that depends on it is red.
    #table(columns: (1fr, auto, auto), stroke: none, inset: 2.6pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [*Angle at E*], [*°*], [],
      [D–E–C (right wall → diagonal C–E)], [#f1(aDEC.deg())], [measured sides],
      [C–E–B (between the two diagonals)], [#f1(aCEB.deg())], [measured sides],
      [#text(fill: red)[B–E–A (diagonal B–E → left wall)]], [#text(fill: red)[#f1(aBEA.deg())]], [#text(fill: red)[from A–B]],
      [*the wall angle A–E–D*], [*#text(fill: red)[#f1(wall-angle.deg())]*], [#text(fill: red)[provisional]],
      [interior angles at A / B / C / D], [], [#f1(iA.deg()) / #f1(iB.deg()) / #f1(iC.deg()) / #f1(iD.deg())],
    )
    #text(8pt, fill: soft)[The wall angle moves ≈ #f1(sens)° for every 0.10 m of A–B. The part fixed by the measurements, D–E–B, is #f1(a-fixed.deg())°.]
    #v(2pt)
    #text(11pt, weight: "bold", fill: green)[Area · Google Earth · depth]
    #v(-2pt)
    - *Area #f2(area) m²* = #f2(ar1) (E–D–C) + #f2(ar2) (E–C–B) + #text(fill: red)[#f2(ar3) (E–B–A, provisional)]: #f2(ar1 + ar2) m² fixed by the measurements.
    - *Google Earth (the roof's outline): #f2(ge-area) m², perimeter #f2(ge-perim) m.* The pentagon is #f2(dA) m² (#f1(dA / ge-area * 100) %) smaller and #f2(ge-perim - perim) m shorter. An even roof overhang of *≈ #f2(d-all) m on all five sides* gives #f2(ge-area) m² and a perimeter of #f2(perim-off) m (#sgn(perim-off - ge-perim) against Google Earth): the two agree as "the deck plus an overhang". On the three open sides only it would be ≈ #f2(d-open) m. The overhang is not measured.
    - *Depth.* Measured #f2(depth) m "from the front edge back to the rear corner"; the pentagon gives *#f2(hE) m* from the posts' line B–C square to E: #text(fill: red)[*#sgn(depth - hE) m*]. #if calc.abs(depth - hE) > tol [_Most likely:_ the deck's front edge runs ≈ #f2(depth - hE) m in front of the posts' line (the same direction as the roof's overhang above). To measure.] else [Agrees.]
    - *Note.* D–E–B is #f1(a-fixed.deg())°: the left front post B stands square to the right wall from the corner. If the two walls themselves were square, B would be on the left wall and A–B only #f2(calc.abs(BE - EA)) m; Google Earth's #f2(ge-area) m² speaks against that (the area would be #f2(ar1 + ar2) m²).
    - The walls' second readings (4.30 / 4.20) equal the two diagonals (#f2(BE) / #f2(CE)): probably the diagonals read again. The walls are taken at #f2(EA) / #f2(ED).
    #if issues.len() == 0 { text(fill: green, weight: "bold")[✓ The CSV's vertices match the computed pentagon; the pentagon is convex (540°).] } else { block(fill: rgb("#fbe3dd"), inset: 5pt, radius: 2pt)[#text(fill: red, weight: "bold")[WARNING]\ #issues.map(i => [• #i]).join(linebreak())] }
  ],
)

#pagebreak()
#text(17pt, weight: "bold", fill: green)[Winter majlis · the existing seating · measurements, heights and what to measure next]\
#text(8.5pt, fill: gray)[data/measurements.csv · the owner's rows of the first visit (5 Dec 2026) unchanged; the pentagon's rows added 8 Dec 2026 · existing state only]
#v(6pt)
#grid(columns: (1.2fr, 1fr), column-gutter: 18pt,
  [
    #text(11pt, weight: "bold", fill: green)[The owner's measurements]
    #table(columns: (auto, 1fr, auto, 1fr), stroke: none, inset: 3pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [*Item*], [*What*], [*Value*], [*Note*],
      ..rows.filter(r => r.item != "geometry_note" and not r.item.starts-with("vertex_") and not r.item.starts-with("google_earth") and r.item != "edge_AB_provisional").map(r => ([#raw(r.item)], [#r.description], [*#r.value_m*#if r.item != "columns_count" [ m]], [#r.notes])).flatten(),
    )
    #v(3pt)
    #text(11pt, weight: "bold", fill: green)[Added with the pentagon (8 Dec 2026)]
    #table(columns: (auto, auto, auto, 1fr), stroke: none, inset: 3pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [*Item*], [*x*], [*y*], [*Note*],
      ..("E", "A", "B", "C", "D").map(n => ([vertex *#n*], [#f3(V.at(n).at(0))], [#f3(V.at(n).at(1))], [#if n == "E" [the rear corner = the origin; x along the right wall E → D, y square to it] else if n == "A" [#text(fill: red)[provisional: depends on A–B]] else if n == "D" [the right wall's end] else if n == "B" [the left front post] else [the right front post]])).flatten(),
      table.cell(colspan: 4)[A–B *≈ #f2(AB) m* (Google Earth, provisional) · Google Earth roof outline *#f2(ge-area) m²*, perimeter *#f2(ge-perim) m* (provisional)],
    )
    #v(3pt)
    #text(11pt, weight: "bold", fill: green)[Heights (schematic section, the front B–C → the rear corner E, 1 m = 2 cm)]
    #v(2pt)
    #cetz.canvas(length: 2cm, {
      import cetz.draw: *
      let d = hE; let top = deck-h + ceil-h
      line((-1.6, 0), (d + 0.6, 0), stroke: 0.8pt + dark)                                         // the paving
      rect((0, 0), (d, deck-h), fill: sand, stroke: 0.6pt + dark)                                  // the deck
      rect((d, 0), (d + 0.15, wall-h), fill: dark, stroke: none)                                   // the walls at the rear corner (nominal thickness)
      line((0, top), (d, top), stroke: (paint: amber, thickness: 1.6pt))                           // the roof's underside
      line((0.05, deck-h), (0.05, top), stroke: 1.6pt + dark)                                      // a front post
      line((-0.55, 0), (-0.55, deck-h), stroke: 0.5pt + dark, mark: (start: "|", end: "|")); content((-0.65, deck-h / 2), anchor: "east", text(7pt)[#f2(deck-h)])
      line((-0.55, deck-h), (-0.55, top), stroke: 0.5pt + dark, mark: (start: "|", end: "|")); content((-0.65, deck-h + ceil-h / 2), anchor: "east", text(7pt)[#f2(ceil-h) deck → the roof beams' underside])
      line((d + 0.5, 0), (d + 0.5, wall-h), stroke: 0.5pt + dark, mark: (start: "|", end: "|")); content((d + 0.6, wall-h / 2), anchor: "west", text(7pt)[#f2(wall-h) the walls, paving → roof])
      content((d / 2, deck-h / 2), text(6.5pt)[deck])
      content((d / 2, top + 0.14), text(6.5pt, fill: amber.darken(25%))[flat roof: dark beams, translucent amber panels (depth, build-up and overhang not measured)])
      content((-1.0, -0.14), text(6.5pt, fill: soft)[paving ±0.00]); content((d / 2, -0.14), text(6.5pt, fill: soft)[B–C → E: #f2(hE) computed · #f2(depth) measured])
    })
    #v(1pt)
    #text(8pt, fill: soft)[Check: #f2(ceil-h) + #f2(deck-h) = #f2(ceil-h + deck-h) = the walls' #f2(wall-h): #if calc.abs(ceil-h + deck-h - wall-h) <= tol [agrees.] else [DOES NOT AGREE.] The roof is flat (the same height at the front and the back).]
  ],
  [
    #text(11pt, weight: "bold", fill: green)[To measure on the next visit]
    #v(-2pt)
    + *A–B, the left short side* (post A to post B). It fixes the left wall's direction, the wall angle and the area. Google Earth says ≈ #f2(AB).
    + *Two check diagonals:* A–D (expected ≈ #f2(dist(V.A, V.D)) if A–B is #f2(AB)), and A–C (≈ #f2(dist(V.A, V.C))) or B–D (#f2(dist(V.B, V.D)), which does not depend on A–B: it checks the measured part).
    + *The wall angle directly:* mark 2.00 m from E along each wall and measure between the two marks (≈ #f2(4 * calc.sin(wall-angle / 2)) for #f1(wall-angle.deg())°; 2.83 for a square corner).
    + *The deck's edge against the posts' lines* on the three open sides: how far it runs past A–B, B–C and C–D (≈ #f2(depth - hE) expected at the front). *The depth again,* square to the front, noting from which edge.
    + *The roof's outline:* its overhang past the posts and over the walls (Google Earth suggests ≈ #f2(d-all) to #f2(d-open) m); the beams' direction, spacing and depth.
    + *The walls again:* E–A and E–D to the posts (the second readings 4.30 / 4.20 look like the diagonals); the walls' thickness and material.
    + *The posts' section;* whether A and D stand at the wall ends or against the walls' faces.
    + *The right half-panel:* its height, its length and on which side (C–D?).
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
      [#text(fill: red)[*A–B, the left short side*]], [open: not measured; ≈ #f2(AB) from Google Earth (item 1)],
      [#text(fill: red)[*The wall angle at E*]], [open: #f1(wall-angle.deg())° provisional, ± #f1(sens)° per 0.10 m of A–B (items 1 to 3)],
      [*The depth #f2(depth)*], [open: #f2(depth - hE) m more than the posts' line gives (item 4)],
      [*The roof against Google Earth*], [open: #f2(dA) m² larger than the deck: the overhang (item 5)],
      [The crack in the rear-left wall], [open: inspect before any work (item 9)],
      [The compass and the wind], [open: north on the plan is "to confirm"],
      [The electrics], [open: decided in the design; the supply point to note],
      [Photos], [open: none in `photos/` yet],
      [The distance to the house door], [open],
      [The spacing between the two front posts], [B–C #f2(BC) by the owner's reading: confirm it is post to post],
      [The height of the right half-panel], [open],
    )
  ],
)
