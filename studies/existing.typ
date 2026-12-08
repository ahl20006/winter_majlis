// existing.typ · Winter majlis · the EXISTING covered corner seating: the first drawing from the site measurements (first visit, 5 Dec 2026) and the geometry check. No design yet.
// Compile from the repo root:  typst compile --root . studies/existing.typ output/winter_majlis.pdf
// Every length comes from data/measurements.csv; nothing is invented: what the measurements do not fix is drawn dashed / hollow and listed as "to measure on the next visit".
#import "@preview/cetz:0.4.2"
#set page(paper: "a3", flipped: true, margin: 14mm, fill: rgb("#fbfaf6"))
#set text(font: ("Segoe UI", "Arial", "DejaVu Sans"), size: 9pt)
#set par(leading: 0.55em)

#let green = rgb("#2f6b4f")
#let dark = rgb("#3d4a45")
#let red = rgb("#b5452f")
#let amber = rgb("#c98a2b")
#let soft = luma(110)

// ---------- The measurements (data/measurements.csv) ----------
#let rows = csv("../data/measurements.csv", row-type: dictionary)
#let m(item) = float(rows.find(r => r.item == item).value_m)
#let front = m("platform_front_length")        // the platform's long front edge, end to end
#let depth = m("platform_depth")               // from the front edge back to the rear corner
#let deck-h = m("platform_height")
#let ceil-h = m("ceiling_height_platform")
#let wall-h = m("wall_height_paving")
#let n-posts = int(m("columns_count"))
#let post-off = m("right_column_to_wall")      // one post 1.40 from the right wall
#let pl = m("left_column_to_rear_corner")      // front-left post → rear corner
#let pr = m("right_column_to_rear_corner")     // front-right post → rear corner
#let wl = m("left_wall_length")                // first reading
#let wr = m("right_wall_length")               // first reading
#let wl2 = 4.30                                // the second reading, from the CSV's notes column (left wall)
#let wr2 = 4.20                                // the second reading, from the CSV's notes column (right wall)
#let tol = 0.05                                // mismatches above this are reported

// ---------- Helpers ----------
#let f2(v) = { let r = int(calc.round(calc.abs(v) * 100)); let d = calc.rem(r, 100); (if v < -0.004 { "−" } else { "" }) + str(calc.quo(r, 100)) + "." + (if d < 10 { "0" } else { "" }) + str(d) }
#let f1(v) = { let r = int(calc.round(calc.abs(v) * 10)); str(calc.quo(r, 10)) + "." + str(calc.rem(r, 10)) }
#let sgn(v) = (if v >= 0 { "+" } else { "" }) + f2(v)
// a triangle from its three sides: a = left side, b = right side (both from the rear corner), c = the front edge
#let tri(a, b, c) = {
  let g = calc.acos((a * a + b * b - c * c) / (2 * a * b))
  let area = 0.5 * a * b * calc.sin(g)
  (a: a, b: b, c: c, g: g.deg(), h: 2 * area / c, area: area,
   al: calc.acos((a * a + c * c - b * b) / (2 * a * c)).deg(), ar: calc.acos((b * b + c * c - a * a) / (2 * b * c)).deg())
}
#let T1 = tri(wl, wr, front)      // the walls' first readings
#let T2 = tri(pl, pr, front)      // the posts to the rear corner (= the walls' second readings)
// the reverse checks: what the measured depth would need
#let chord-if-depth = calc.sqrt(pl * pl - depth * depth) + calc.sqrt(pr * pr - depth * depth)   // the front chord if 3.72 were the true height under sides 4.30 / 4.20
#let T3 = tri(pl, pr, chord-if-depth)
// sides needed for the front 4.92 with the height 3.72, keeping the measured difference left − right
#let need = {
  let L = pl
  for i in range(30) { let x = ((pl - pr) * (2 * L - (pl - pr)) + front * front) / (2 * front); L = calc.sqrt(x * x + depth * depth) }
  (l: L, r: L - (pl - pr))
}
#let oblique = calc.sqrt(depth * depth - T2.h * T2.h)   // how far off the square line a 3.72 tape would land on the front edge

// ---------- Title ----------
#text(17pt, weight: "bold", fill: green)[Winter majlis · the existing corner seating · first drawing and geometry check]\
#text(8.5pt, fill: gray)[The owner's existing covered corner seating (his old house) · from data/measurements.csv, first site visit 5 Dec 2026 · existing state only, no design · metres · plan 1 : 25 on A3 · DRAFT: several lengths do not agree yet (see the check)]
#v(4pt)

// ---------- Plan geometry (drawn on the triangle T2: the two posts 4.30 / 4.20 from the rear corner, the front edge 4.92 between them) ----------
#let A = (0.0, 0.0)                                  // the left wall's end = the front-left post
#let B = (front, 0.0)                                // the right wall's end = the front-right post
#let C = (calc.sqrt(pl * pl - T2.h * T2.h), T2.h)    // the rear corner
#let add(p, q) = (p.at(0) + q.at(0), p.at(1) + q.at(1))
#let sub(p, q) = (p.at(0) - q.at(0), p.at(1) - q.at(1))
#let mul(p, k) = (p.at(0) * k, p.at(1) * k)
#let dot(p, q) = p.at(0) * q.at(0) + p.at(1) * q.at(1)
#let len(p) = calc.sqrt(dot(p, p))
#let unit(p) = mul(p, 1 / len(p))
#let perp(p) = (-p.at(1), p.at(0))
#let lerp(p, q, t) = add(p, mul(sub(q, p), t))
#let dL = unit(sub(A, C))                            // along the left wall, from the corner
#let dR = unit(sub(B, C))                            // along the right wall, from the corner
#let nL = { let n = perp(dL); if dot(n, sub(B, C)) > 0 { mul(n, -1) } else { n } }   // outward normals
#let nR = { let n = perp(dR); if dot(n, sub(A, C)) > 0 { mul(n, -1) } else { n } }
#let Wl = add(C, mul(dL, wl))                        // the left wall's end by its first reading
#let Wr = add(C, mul(dR, wr))                        // the right wall's end by its first reading
#let wt = 0.15                                       // the walls' thickness: NOT measured, a nominal band for the drawing only
#let Cout = add(C, mul(add(nL, nR), wt / (1 + dot(nL, nR))))
#let P3 = (front - post-off, 0.0)                    // the post 1.40 from the right wall: ASSUMED on the front edge, 1.40 along it
#let ps = pl - wl                                    // the posts' size as drawn: the difference of the two readings (not measured)
#let inc = { let s = front + pl + pr; mul(add(add(mul(A, pr), mul(B, pl)), mul(C, front)), 1 / s) }   // incentre (for the roof line drawn just inside)
#let inset(p, d) = lerp(inc, p, 1 - d / (T2.area / ((front + pl + pr) / 2)))

#let dim(a, b, off, body, size: 7pt, col: dark) = {
  import cetz.draw: *
  let d = unit(sub(b, a)); let n = perp(d); let sg = if off < 0 { -1 } else { 1 }
  let a2 = add(a, mul(n, off)); let b2 = add(b, mul(n, off))
  line(a, add(a2, mul(n, 0.06 * sg)), stroke: 0.3pt + col)
  line(b, add(b2, mul(n, 0.06 * sg)), stroke: 0.3pt + col)
  line(a2, b2, stroke: 0.5pt + col)
  for p in (a2, b2) { line(add(p, mul(add(d, n), -0.05)), add(p, mul(add(d, n), 0.05)), stroke: 0.8pt + col) }
  let ang = calc.atan2(d.at(0), d.at(1))
  let flip = ang > 90deg or ang <= -90deg
  let ang2 = if flip { ang + 180deg } else { ang }
  let up = if flip { mul(n, -1) } else { n }
  content(add(lerp(a2, b2, 0.5), mul(up, 0.09)), angle: ang2, text(size, fill: col, body))
}
#let post(p, d, hollow: false) = {
  import cetz.draw: *
  let n = perp(d); let k = ps / 2
  line(add(p, add(mul(d, -k), mul(n, -k))), add(p, add(mul(d, k), mul(n, -k))), add(p, add(mul(d, k), mul(n, k))), add(p, add(mul(d, -k), mul(n, k))), close: true,
    fill: if hollow { white } else { dark }, stroke: if hollow { (paint: red, thickness: 0.9pt, dash: "dashed") } else { 0.5pt + dark })
}

#grid(columns: (auto, 1fr), column-gutter: 16pt,
  cetz.canvas(length: 4cm, {
    import cetz.draw: *
    // the paving in front
    content((front / 2, -1.25), text(7.5pt, fill: soft)[garden / paving ±0.00 · the open front])
    // the deck
    line(A, B, C, close: true, fill: rgb("#ead9bd"), stroke: none)
    // the walls (nominal band, thickness not measured)
    line(C, Wl, add(Wl, mul(nL, wt)), Cout, close: true, fill: dark, stroke: none)
    line(C, Wr, add(Wr, mul(nR, wt)), Cout, close: true, fill: dark, stroke: none)
    // the deck's outline
    line(A, B, stroke: 1.2pt + dark)
    line(A, C, B, stroke: 0.6pt + dark)
    // the roof outline: flat, assumed over the deck's outline (drawn just inside it for legibility)
    line(inset(A, 0.07), inset(B, 0.07), inset(C, 0.07), close: true, stroke: (paint: amber, thickness: 1pt, dash: "dashed"), fill: amber.transparentize(88%))
    // the measured depth: where 3.72 from the rear corner lands
    let ex = depth - T2.h
    line((0, -ex), (front, -ex), stroke: (paint: red, thickness: 0.9pt, dash: "dashed"))
    content((front - 0.05, -ex - 0.05), anchor: "north-east", text(6.5pt, fill: red)[the measured depth #f2(depth) ends here: #f2(ex) m in front of the wall-end line])
    // the height from the front edge to the rear corner
    let F = (C.at(0), 0.0)
    line(C, F, stroke: (paint: green, thickness: 0.8pt, dash: "dotted"))
    line(F, (C.at(0), -ex), stroke: (paint: red, thickness: 0.8pt, dash: "dotted"))
    content((C.at(0) + 0.09, T2.h * 0.42), angle: 90deg, text(7pt, fill: green)[height computed *#f2(T2.h)*  ·  depth measured #f2(depth)])
    line(add(F, (0.1, 0)), add(F, (0.1, 0.1)), add(F, (0, 0.1)), stroke: 0.4pt + green)
    // the angle at the rear corner
    let r = 0.55
    let a0 = calc.atan2(dL.at(0), dL.at(1)); let a1 = calc.atan2(dR.at(0), dR.at(1))
    line(..range(21).map(i => { let t = a0 + (a1 - a0) * i / 20; add(C, (r * calc.cos(t), r * calc.sin(t))) }), stroke: 0.8pt + green)
    content(add(C, (0.0, -0.78)), box(fill: rgb("#ead9bd"), inset: 1.5pt, text(9pt, weight: "bold", fill: green)[#f1(T2.g)°]))
    content(add(C, (0.0, -0.97)), box(fill: rgb("#ead9bd"), inset: 1pt, text(6pt, fill: green)[(#f1(T1.g)° with the walls' first readings)]))
    content(add(A, (0.42, 0.16)), text(7pt, fill: soft)[#f1(T2.al)°]); content(add(B, (-0.42, 0.16)), text(7pt, fill: soft)[#f1(T2.ar)°])
    // the posts
    post(lerp(Wl, A, 0.5), dL); post(lerp(Wr, B, 0.5), dR)
    post(P3, (1.0, 0.0), hollow: true)
    content(add(P3, (0, 0.42)), align(center, text(6.5pt, fill: red)[post 3 · #f2(post-off) from the right wall\ ASSUMED on the front edge:\ its place to measure]))
    dim(P3, B, 0.17, [#f2(post-off)], col: red)
    content((front * 0.30, 0.5), align(center, text(6.5pt, fill: red)[post 4 (of #n-posts): not located\ in the measurements]))
    content(add(lerp(Wl, A, 0.5), (-0.14, -0.2)), anchor: "east", text(6.5pt)[front-left post\ against the wall])
    content(add(lerp(Wr, B, 0.5), (0.14, -0.2)), anchor: "west", text(6.5pt)[front-right post\ against the wall])
    // labels
    content(add(Cout, (0, 0.14)), text(8pt, weight: "bold")[rear corner])
    content((C.at(0) - 0.62, 1.5), align(center, text(8pt)[*deck +#f2(deck-h)*\ #text(6.5pt, fill: amber.darken(25%))[flat roof over it,\ underside +#f2(ceil-h) above the deck\ (outline assumed = the deck;\ overhang to measure)]]))
    content(add(lerp(C, A, 0.42), mul(nL, 1.3)), angle: calc.atan2(dL.at(0), dL.at(1)) + 180deg, text(6.5pt, fill: red)[LEFT WALL · a long stepped crack (rear-left): to inspect, place to record])
    content(add(lerp(C, B, 0.42), mul(nR, 1.3)), angle: calc.atan2(dR.at(0), dR.at(1)), text(6.5pt, fill: soft)[RIGHT WALL · dark half-height panel on this side: place and height to measure])
    // dimensions on every edge
    dim(A, B, -0.62, [front edge #f2(front) (end to end)], size: 8pt)
    dim(C, Wl, -0.42, [wall #f2(wl) (2nd reading #f2(wl2))])
    dim(C, A, -0.82, [post → corner #f2(pl)], size: 8pt)
    dim(Wr, C, -0.42, [wall #f2(wr) (2nd reading #f2(wr2))])
    dim(B, C, -0.82, [post → corner #f2(pr)], size: 8pt)
    // north: not measured
    let N = (front + 0.75, T2.h + 0.05)
    line(add(N, (0, -0.45)), N, stroke: (paint: soft, thickness: 1pt, dash: "dashed"), mark: (end: ">"))
    content(add(N, (0, 0.13)), text(9pt, weight: "bold", fill: soft)[N ?])
    content(add(N, (0, -0.62)), align(center, text(6.5pt, fill: red)[north:\ to confirm]))
    // scale bar
    let s0 = (0.0, -1.55)
    for i in range(4) { rect(add(s0, (i * 0.5, 0)), add(s0, (i * 0.5 + 0.5, 0.06)), fill: if calc.even(i) { dark } else { white }, stroke: 0.4pt + dark) }
    content(add(s0, (0, -0.1)), text(6.5pt)[0]); content(add(s0, (1, -0.1)), text(6.5pt)[1]); content(add(s0, (2, -0.1)), text(6.5pt)[2 m])
    content(add(s0, (2.2, 0.03)), anchor: "west", text(6.5pt, fill: soft)[1 : 25 · drawn on the triangle "posts #f2(pl) / #f2(pr) + front #f2(front)" · solid = measured · dashed / hollow / red = assumed or not agreeing])
  }),
  [
    #text(11pt, weight: "bold", fill: green)[Geometry check · the triangle]
    #v(-2pt)
    The seating is a triangle: two boundary walls from the rear corner, the open front edge between the two wall ends. Three sides give one triangle, so the wall angle and the height follow and the measured depth can be checked against them.
    #table(columns: (1fr, auto, auto, auto), stroke: none, inset: 3pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [], [*A · the walls'\ first readings*], [*B · posts → corner\ (= 2nd readings)*], [*C · if #f2(depth) were\ the true height*],
      [left side (m)], [#f2(T1.a)], [#f2(T2.a)], [#f2(T3.a)],
      [right side (m)], [#f2(T1.b)], [#f2(T2.b)], [#f2(T3.b)],
      [front edge (m)], [#f2(T1.c)], [#f2(T2.c)], [*#f2(T3.c)* (not #f2(front))],
      [*angle between the walls*], [*#f1(T1.g)°*], [*#f1(T2.g)°*], [#f1(T3.g)°],
      [angles at the left / right end], [#f1(T1.al)° / #f1(T1.ar)°], [#f1(T2.al)° / #f1(T2.ar)°], [#f1(T3.al)° / #f1(T3.ar)°],
      [*height, front edge → corner (m)*], [*#f2(T1.h)*], [*#f2(T2.h)*], [#f2(T3.h)],
      [measured depth #f2(depth): difference], [#text(fill: red)[*#sgn(depth - T1.h)*]], [#text(fill: red)[*#sgn(depth - T2.h)*]], [0.00],
      [area (m²)], [#f2(T1.area)], [#f2(T2.area)], [#f2(T3.area)],
    )
    #text(8pt, fill: soft)[The plan is drawn on B. C is only a reverse check: it shows what the front edge would have to be.]
    #v(3pt)
    #text(11pt, weight: "bold", fill: green)[Mismatches over #f2(tol) m]
    #v(-2pt)
    + *The depth.* Measured #f2(depth) m; the triangle's height is #f2(T2.h) (B) or #f2(T1.h) (A): the depth is *#f2(depth - T2.h) to #f2(depth - T1.h) m too long* for a front edge of #f2(front). For the three to agree the walls would have to be ≈ #f2(need.l) / #f2(need.r) (not #f2(pl) / #f2(pr)), or the front chord ≈ #f2(chord-if-depth) (not #f2(front)). \
      _Most likely:_ the deck's front edge is not the line between the two wall ends: the deck (or its step / nosing) *projects ≈ #f2(depth - T2.h) m in front of the posts' line*, and the depth was taken to that edge. \
      _Also possible:_ the tape was not square to the front edge (from the corner to a point ≈ #f2(oblique) m off the square line it reads #f2(depth)); or #f2(front) is the deck's edge and is longer than the chord between the wall ends.
    + *The walls' two readings.* Left #f2(wl) then #f2(wl2), right #f2(wr) then #f2(wr2): *#f2(wl2 - wl) m apart on both walls.* The second readings equal the posts' distances to the corner exactly (#f2(pl) / #f2(pr)). \
      _Most likely:_ the first reading stops at the wall's end (the post's near face), the second runs to the post's far face: the posts stand at the wall ends and are ≈ #f2(ps) m. Drawn so; the post section is not measured.
    #v(2pt)
    *Not a mismatch, but not fixed by the measurements:* the wall angle itself. It is #f1(T2.g)° only if #f2(front) is the chord between the two wall ends; it would be #f1(T3.g)° if #f2(depth) were the true height. One direct measurement settles it (the list on sheet 2, item 1).
    #v(3pt)
    #text(11pt, weight: "bold", fill: green)[How to read the drawing]
    #v(-2pt)
    - *Solid:* the two walls from the rear corner, the two front posts at the wall ends, the front edge #f2(front) between them, the deck +#f2(deck-h).
    - *Red dashed line:* where the measured depth #f2(depth) ends.
    - *Hollow post:* "one post #f2(post-off) from the right wall": drawn on the front edge, #f2(post-off) along it from the wall end (an assumption; square to the wall it would be #f2(post-off / calc.sin(T2.ar * 1deg) - post-off) m further left). The fourth post is not located.
    - *Amber dashed:* the flat roof, taken over the deck's outline; its real outline and overhang are not measured.
    - The walls' thickness is not measured (a nominal band). North is not measured.
  ],
)

#pagebreak()
#text(17pt, weight: "bold", fill: green)[Winter majlis · the existing seating · measurements, heights and open items]\
#text(8.5pt, fill: gray)[data/measurements.csv (first visit, 5 Dec 2026) · existing state only]
#v(6pt)
#grid(columns: (1.25fr, 1fr), column-gutter: 18pt,
  [
    #text(11pt, weight: "bold", fill: green)[The measurements]
    #table(columns: (auto, 1fr, auto, 1fr), stroke: none, inset: 3.5pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [*Item*], [*What*], [*Value*], [*Note*],
      ..rows.map(r => ([#raw(r.item)], [#r.description], [*#r.value_m*#if r.item != "columns_count" [ m]], [#r.notes])).flatten(),
    )
    #v(6pt)
    #text(11pt, weight: "bold", fill: green)[Heights (schematic section through the rear corner, 1 : 50)]
    #v(2pt)
    #cetz.canvas(length: 2cm, {
      import cetz.draw: *
      let d = T2.h; let top = deck-h + ceil-h
      line((-1.6, 0), (d + 0.6, 0), stroke: 0.8pt + dark)                                         // the paving
      rect((0, 0), (d, deck-h), fill: rgb("#ead9bd"), stroke: 0.6pt + dark)                        // the deck
      rect((d, 0), (d + 0.15, wall-h), fill: dark, stroke: none)                                   // the rear wall (nominal thickness)
      line((0, top), (d, top), stroke: (paint: amber, thickness: 1.6pt))                           // the roof's underside
      line((0.05, deck-h), (0.05, top), stroke: 1.6pt + dark)                                      // a front post
      line((-0.55, 0), (-0.55, deck-h), stroke: 0.5pt + dark, mark: (start: "|", end: "|")); content((-0.65, deck-h / 2), anchor: "east", text(7pt)[#f2(deck-h)])
      line((-0.55, deck-h), (-0.55, top), stroke: 0.5pt + dark, mark: (start: "|", end: "|")); content((-0.65, deck-h + ceil-h / 2), anchor: "east", text(7pt)[#f2(ceil-h) deck → the roof beams' underside])
      line((d + 0.5, 0), (d + 0.5, wall-h), stroke: 0.5pt + dark, mark: (start: "|", end: "|")); content((d + 0.6, wall-h / 2), anchor: "west", text(7pt)[#f2(wall-h) the walls, paving → roof])
      content((d / 2, deck-h / 2), text(6.5pt)[deck])
      content((d / 2, top + 0.14), text(6.5pt, fill: amber.darken(25%))[flat roof: dark beams, translucent amber panels (depth and build-up not measured)])
      content((-1.0, -0.14), text(6.5pt, fill: soft)[paving ±0.00]); content((d / 2, -0.14), text(6.5pt, fill: soft)[front edge → rear corner: #f2(T2.h) computed · #f2(depth) measured])
    })
    #v(2pt)
    #text(8pt, fill: soft)[Check: #f2(ceil-h) + #f2(deck-h) = #f2(ceil-h + deck-h) = the walls' #f2(wall-h): #if calc.abs(ceil-h + deck-h - wall-h) <= tol [agrees.] else [DOES NOT AGREE.] The roof is flat (the same height at the front and the back).]
  ],
  [
    #text(11pt, weight: "bold", fill: green)[To measure on the next visit]
    #v(-2pt)
    + *The chord between the two wall ends* (post to post, outer faces). With the two walls it fixes the wall angle whatever the deck's edge does. Expected ≈ #f2(front) if the front edge is that chord.
    + *The wall angle directly:* mark 2.00 m from the rear corner along each wall and measure between the two marks (expected ≈ #f2(2 * 2 * calc.sin(T2.g * 0.5deg)) for #f1(T2.g)°, ≈ #f2(2 * 2 * calc.sin(T3.g * 0.5deg)) for #f1(T3.g)°).
    + *The deck's front edge against the posts' line:* how far it projects in front of the posts (expected ≈ #f2(depth - T2.h) if that is the cause), and whether it runs past the wall ends sideways.
    + *The depth again,* square to the front edge, noting from which edge to the corner.
    + *Each wall's length again,* saying to which face of the post; *the post section.*
    + *The four posts:* which post is #f2(post-off) from the right wall, measured along the front or square to the wall; where the fourth post stands; *the spacing between the two front posts.*
    + *The right half-panel:* its height, its length and between which posts.
    + *The roof's outline:* its overhang past the posts and the walls; the beams' direction, spacing and depth.
    + *The walls' thickness* and what they are built of.
    + *The crack in the rear-left wall:* where it starts and ends, its width, photos with a scale; to be inspected before any work.
    + *The compass direction* (north on the plan) and *the wind.*
    + *Photos,* numbered, into `photos/`, referenced in the CSV.
    + *The distance to the house door.*
    + *The electrics:* the nearest supply point (the layout itself is decided in the design).
    #v(4pt)
    #text(11pt, weight: "bold", fill: green)[Open items (README)]
    #v(-2pt)
    #table(columns: (auto, 1fr), stroke: none, inset: 3pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      [*Item*], [*State*],
      [The crack in the rear-left wall], [open: inspect before any work (next visit, item 10)],
      [The compass and the wind], [open: north on the plan is "to confirm"],
      [The electrics], [open: decided in the design; the supply point to note],
      [Photos], [open: none in `photos/` yet],
      [The distance to the house door], [open],
      [The spacing between the two front posts], [open: assumed #f2(front - post-off) if post 3 is on the front edge (#f2(front) − #f2(post-off))],
      [The height of the right half-panel], [open],
      [*New from this check:* the depth #f2(depth) against the triangle], [open: #f2(depth - T2.h) to #f2(depth - T1.h) m unexplained (items 1 to 4)],
      [*New:* the walls' two readings], [open: #f2(wl2 - wl) m apart, likely the post (item 5)],
    )
  ],
)
