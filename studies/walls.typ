// walls.typ · Winter majlis · the THREE wall concepts (A round arch / B pointed arch / C full stone + light oak): execution drawings.
// Included at the end of existing.typ (the sheets 7-15 of output/winter_majlis_studies_archive.pdf); it also compiles alone: typst compile --root . studies/walls.typ
// Scope: the two walls E-A and E-D only. Every number comes from data/walls.csv (written by 3d/walls_spec.py) and data/measurements.csv.
// Heights are above the DECK. 'along' = the distance from corner E along the wall's inner face. Elevations seen from inside the seating.
// Owner's update (12 Dec 2026): all wall colours LIGHT; the contrast through the relief, the pearl sheen and the grazing light.
#import "@preview/cetz:0.4.2"
#set page(paper: "a3", flipped: true, margin: 14mm, fill: rgb("#fbfaf6"))
#set text(font: ("Segoe UI", "Arial", "DejaVu Sans"), size: 8.5pt)
#set par(leading: 0.5em)

#let green = rgb("#2f6b4f")
#let dark = rgb("#3d4a45")
#let red = rgb("#b5452f")
#let amber = rgb("#c98a2b")
#let soft = luma(110)
#let sand = rgb("#ead9bd")
#let led = rgb("#e0a030")

// ---------- the data ----------
#let mrows = csv("../data/measurements.csv", row-type: dictionary)
#let m(item) = float(mrows.find(r => r.item == item).value_m)
#let EA = m("left_wall_length"); #let ED = m("right_wall_length"); #let BC = m("platform_front_length"); #let CD = m("right_column_to_wall")
#let AB = m("a_b_short_side"); #let BE = m("left_column_to_rear_corner"); #let CE = m("right_column_to_rear_corner")
#let deck-h = m("platform_height"); #let ceil-h = m("ceiling_height_platform"); #let depth = m("platform_depth")
#let wrows = csv("../data/walls.csv", row-type: dictionary)
#let crows(c) = wrows.filter(r => r.concept == c)
#let crow(c, id) = wrows.find(r => r.concept == c and r.id == id)
#let fl(t) = float(t)
#let frows = csv("../data/site_features.csv", row-type: dictionary)
#let num(t, key) = float(t.match(regex("\\b" + key + " (-?[0-9.]+)")).captures.at(0))

// the common numbers (3d/walls_spec.py)
#let POST = 0.10
#let L = ("E-A": EA - POST / 2, "E-D": ED - POST / 2)     // the new face runs from E to the post's near face
#let BUILD = 0.065; #let CAV = 0.050; #let BOARD = 0.012; #let SKIM = 0.003
#let CORN-H = 0.15; #let CORN-D = 0.12; #let SK-H = 0.15; #let SK-T = 0.012; #let FACE-H = ceil-h
#let ARCH-C = 1.44; #let ARCH-W = 1.50; #let ARCH-TOP = 2.25; #let BAND = 0.10; #let BAND-P = 0.06; #let NICHE = 0.02
#let S0 = ARCH-C - ARCH-W / 2; #let S1 = ARCH-C + ARCH-W / 2
#let RISE = 0.90
#let PC = (RISE * RISE - (ARCH-W / 2) * (ARCH-W / 2)) / ARCH-W     // the pointed arch: the arcs' centres PC inside the opposite springing
#let spring(kind) = if kind == "round" { ARCH-TOP - ARCH-W / 2 } else { ARCH-TOP - RISE }
#let SCONCES = (0.90, 2.10, 3.30)
#let NAMES = ("A": "round arch, calm", "B": "pointed arch, Najdi / Islamic", "C": "full stone + light oak, bold")
#let KIND = ("A": "round", "B": "pointed", "C": none)
#let COL = ("A": (field: rgb("#EFE8DC"), relief: rgb("#E6D9C3")), "B": (field: rgb("#ECE4D6"), relief: rgb("#F3EEE5"), wains: rgb("#E9DFCC")), "C": (field: rgb("#EDE3D0"), relief: rgb("#EDE3D0"), oak: rgb("#D9C3A0")))

// ---------- helpers ----------
#let f2(v) = { let r = int(calc.round(calc.abs(v) * 100)); let d = calc.rem(r, 100); (if v < -0.004 { "−" } else { "" }) + str(calc.quo(r, 100)) + "." + (if d < 10 { "0" } else { "" }) + str(d) }
#let pol(r, t) = (r * calc.cos(t), r * calc.sin(t))
#let add(p, q) = (p.at(0) + q.at(0), p.at(1) + q.at(1))
#let sub(p, q) = (p.at(0) - q.at(0), p.at(1) - q.at(1))
#let mul(p, k) = (p.at(0) * k, p.at(1) * k)
#let dot(p, q) = p.at(0) * q.at(0) + p.at(1) * q.at(1)
#let len(p) = calc.sqrt(dot(p, p))
#let unit(p) = mul(p, 1 / len(p))
#let perp(p) = (-p.at(1), p.at(0))
#let lerp(p, q, t) = add(p, mul(sub(q, p), t))
#let dir(p) = calc.atan2(p.at(0), p.at(1))
#let ang(a, b, c) = calc.acos((a * a + b * b - c * c) / (2 * a * b))
#let relief-fill = tiling(size: (3.2pt, 3.2pt))[#place(dx: 0.6pt, dy: 0.6pt, circle(radius: 0.55pt, fill: luma(120), stroke: none))]
#let hatch = tiling(size: (4pt, 4pt))[#line(start: (0%, 100%), end: (100%, 0%), stroke: 0.3pt + luma(90))]
#let hatch2 = tiling(size: (3pt, 3pt))[#line(start: (0%, 0%), end: (100%, 100%), stroke: 0.25pt + luma(140))]
#let star-fill = tiling(size: (6pt, 6pt))[#place(dx: 1pt, dy: 1pt, rotate(45deg, origin: center, square(size: 4pt, fill: none, stroke: 0.3pt + luma(110)))) #place(dx: 1pt, dy: 1pt, square(size: 4pt, fill: none, stroke: 0.3pt + luma(110)))]

// the arch edge in the wall plane: (along, h) from the left springing over the top to the right springing, offset off outwards; the jambs down to the skirting
#let arch-pts(kind, off: 0.0, n: 36) = {
  let s0 = S0 - off; let s1 = S1 + off; let sp = spring(kind)
  let pts = ((s0, SK-H), (s0, sp))
  if kind == "round" {
    let R = ARCH-W / 2 + off
    for i in range(1, n) { pts.push((ARCH-C - R * calc.cos(180deg * i / n), sp + R * calc.sin(180deg * i / n))) }
  } else {
    let R = ARCH-W / 2 + PC + off
    let cl = ARCH-C + PC; let cr = ARCH-C - PC
    let a-top = calc.atan2(PC, ARCH-TOP - sp)
    let h = calc.quo(n, 2)
    for i in range(1, h + 1) { let t = 180deg - (180deg - a-top) * i / h; pts.push((cl + R * calc.cos(t), sp + R * calc.sin(t))) }
    for i in range(1, h + 1) { let t = a-top - a-top * i / h; pts.push((cr + R * calc.cos(t), sp + R * calc.sin(t))) }
  }
  pts.push((s1, sp)); pts.push((s1, SK-H))
  pts
}

#let hdim(x0, x1, y, body, col: dark, size: 6pt, k: 1.0) = {
  import cetz.draw: *
  line((x0, y), (x1, y), stroke: 0.4pt + col)
  for x in (x0, x1) { line((x - 0.03 * k, y - 0.03 * k), (x + 0.03 * k, y + 0.03 * k), stroke: 0.7pt + col) }
  content(((x0 + x1) / 2, y + 0.07 * k), text(size, fill: col, body))
}
#let vdim(y0, y1, x, body, col: dark, size: 6pt, side: 1, k: 1.0) = {
  import cetz.draw: *
  line((x, y0), (x, y1), stroke: 0.4pt + col)
  for y in (y0, y1) { line((x - 0.03 * k, y - 0.03 * k), (x + 0.03 * k, y + 0.03 * k), stroke: 0.7pt + col) }
  content((x + 0.09 * k * side, (y0 + y1) / 2), angle: 90deg, text(size, fill: col, body))
}
#let sheet-title(t, sub) = { text(16pt, weight: "bold", fill: green)[Winter majlis · the walls · #t]; linebreak(); text(8pt, fill: gray, sub); v(3pt) }

// ---------- the elevation of one wall ----------
#let elev(c, W) = cetz.canvas(length: 4cm, {                      // 1 : 25
  import cetz.draw: *
  let Lw = L.at(W); let kind = KIND.at(c); let col = COL.at(c)
  let X(s) = if W == "E-A" { Lw - s } else { s }                   // E-A seen from inside: E at the right
  let xE = X(0.0); let xP = X(Lw)
  // the face, the cornice, the skirting, the post
  rect((0, 0), (Lw, FACE-H), fill: col.field, stroke: none)
  if c == "C" and W == "E-A" { rect((0, SK-H), (Lw, FACE-H - CORN-H), fill: relief-fill, stroke: none) }
  if c == "C" and W == "E-D" { rect((0, SK-H), (Lw, FACE-H - CORN-H), fill: col.oak, stroke: none); for i in range(int(Lw / 0.045)) { line((0.0225 + i * 0.045, SK-H), (0.0225 + i * 0.045, FACE-H - CORN-H), stroke: 0.25pt + luma(150)) } }
  if c == "B" {
    let hole-a = if W == "E-A" { X(S1 + BAND) } else { S0 - BAND }; let hole-b = if W == "E-A" { X(S0 - BAND) } else { S1 + BAND }
    rect((0, SK-H), (hole-a, 1.10), fill: col.wains, stroke: 0.3pt + luma(120))
    rect((hole-b, SK-H), (Lw, 1.10), fill: col.wains, stroke: 0.3pt + luma(120))
    line((0, SK-H + 0.60), (Lw, SK-H + 0.60), stroke: 0.3pt + luma(120))
    for i in range(int(Lw / 1.20) + 2) { line((i * 1.20, SK-H), (i * 1.20, SK-H + 0.60), stroke: 0.3pt + luma(120)); line((i * 1.20 + 0.60, SK-H + 0.60), (i * 1.20 + 0.60, 1.10), stroke: 0.3pt + luma(120)) }
    rect((hole-a, SK-H), (hole-b, 1.10), fill: col.field, stroke: none)
    content((Lw * 0.5, 1.03), text(5.5pt, fill: soft)[wainscot: light travertine-look porcelain 60 × 120, matte, epoxy grout · 0.15 → 1.10])
  }
  rect((0, FACE-H - CORN-H), (Lw, FACE-H), fill: col.field.darken(8%), stroke: 0.4pt + dark)
  line((0, FACE-H - CORN-H + 0.012), (Lw, FACE-H - CORN-H + 0.012), stroke: (paint: led, thickness: 1.2pt))
  content((Lw * 0.5, FACE-H - CORN-H / 2), text(6pt, fill: dark)[cornice 0.15 × 0.12 · cement-board box · LED channel facing down at the lip · *L1 wall-wash* #f2(Lw) m])
  rect((0, 0), (Lw, SK-H), fill: rgb("#E9DFCC"), stroke: 0.4pt + dark)
  content((Lw * 0.5, SK-H / 2), text(6pt, fill: dark)[skirting 0.15 · light cream travertine porcelain · sealed to the deck])
  rect((xP - (if W == "E-A" { POST } else { 0 }), 0), (xP + (if W == "E-A" { 0 } else { POST }), FACE-H), fill: dark, stroke: none)
  content((xP + (if W == "E-A" { -POST / 2 } else { POST / 2 }), FACE-H + 0.08), text(6pt, fill: dark)[post #if W == "E-A" [A] else [D]])
  content((xE, FACE-H + 0.08), text(7pt, weight: "bold", fill: dark)[E])
  line((xE, -0.02), (xE, FACE-H + 0.02), stroke: 0.8pt + dark)
  rect((0, 0), (Lw, FACE-H), stroke: 0.6pt + dark, fill: none)
  // the arch
  if kind != none {
    let outer = arch-pts(kind, off: BAND).map(p => (X(p.at(0)), p.at(1))); let inner = arch-pts(kind).map(p => (X(p.at(0)), p.at(1)))
    line(..outer, close: true, fill: col.field.darken(5%), stroke: 0.5pt + dark)
    line(..inner, close: true, fill: if c == "A" { relief-fill } else { star-fill }, stroke: 0.5pt + dark)
    line(..inner, close: true, fill: none, stroke: (paint: led, thickness: 1.1pt, dash: "dashed"))
    content((X(ARCH-C), spring(kind) + 0.12), box(fill: white.transparentize(20%), inset: 2pt, text(5.5pt, fill: dark)[#if c == "A" [crumpled stone relief · light sand pearl #raw("#E6D9C3")] else [SOLID 8-point star relief 15–20 mm · warm white pearl #raw("#F3EEE5")] \ set back 0.02 in the niche · *L2 strip* along the inner edge]))
    if c == "A" { circle((X(ARCH-C), ARCH-TOP - 0.04), radius: 0.035, fill: led, stroke: 0.4pt + dark); content((X(ARCH-C), ARCH-TOP - 0.13), text(5.5pt, fill: dark)[mini downlight 3 W 24°]) }
    // dims
    hdim(xE, X(S0), -0.22, [#f2(S0)]); hdim(X(S0), X(S1), -0.22, [clear #f2(ARCH-W)]); hdim(xE, X(S0 - BAND), -0.34, [#f2(S0 - BAND)]); hdim(xE, X(S1 + BAND), -0.46, [#f2(S1 + BAND) (band 0.10)])
    hdim(xE, X(ARCH-C), -0.58, [#f2(ARCH-C) arch centre])
    let xd = if W == "E-A" { X(S1 + BAND) - 0.12 } else { X(S0 - BAND) - 0.12 }
    vdim(SK-H, spring(kind), xd, [springing #f2(spring(kind))], side: -1); vdim(spring(kind), ARCH-TOP, xd, [#f2(ARCH-TOP - spring(kind))], side: -1)
    vdim(0, ARCH-TOP, xd - 0.14, [top of the arch #f2(ARCH-TOP)], side: -1)
  }
  // the sconces (C, E-D)
  if c == "C" and W == "E-D" {
    for s in SCONCES { rect((X(s) - 0.05, 1.70), (X(s) + 0.05, 1.90), fill: rgb("#d8c7a8"), stroke: 0.4pt + dark); line((X(s), 1.90), (X(s), 2.25), stroke: (paint: led, thickness: 0.8pt, dash: "dotted")); line((X(s), 1.70), (X(s), 1.35), stroke: (paint: led, thickness: 0.8pt, dash: "dotted")); hdim(xE, X(s), -0.22 - 0.12 * SCONCES.position(v => v == s), [#f2(s)]) }
    content((X(2.10), 2.05), text(5.5pt, fill: dark)[3 up/down sconces 2 × 3 W · IP54 · light bronze / white · at 1.80 · *L2*])
    vdim(0, 1.80, X(3.30) + 0.12, [1.80], side: 1)
  }
  if c == "C" and W == "E-A" { content((Lw * 0.5, 1.30), box(fill: white.transparentize(15%), inset: 2pt, text(6pt, fill: dark)[full-height crumpled stone relief · PU / GRC panels · light champagne / ivory pearl #raw("#EDE3D0") · grazed from the cornice])) }
  if c == "C" and W == "E-D" { content((Lw * 0.5, 2.15), box(fill: white.transparentize(15%), inset: 2pt, text(6pt, fill: dark)[light oak / natural ash fluted WPC · panels 0.16, flutes 0.03 at 0.045 · all edges sealed])) }
  // the power points and the switch (from data/walls.csv)
  let pts = crows(c).filter(r => (r.id.starts-with("P") or r.id == "S1") and r.wall == W)
  let k = 0
  for r in pts {
    let s = fl(r.along_from_E_m); let h = fl(r.height_above_deck_m); let w = if r.id == "S1" { 0.146 } else { 0.086 }
    rect((X(s) - w / 2, h - 0.043), (X(s) + w / 2, h + 0.043), fill: white, stroke: 0.6pt + red)
    content((X(s), h + 0.11), text(6pt, weight: "bold", fill: red)[#r.id])
    hdim(xE, X(s), -0.70 - 0.12 * k, [#f2(s)], col: red); vdim(0, h, X(s) + (if W == "E-A" { -0.14 } else { 0.14 }), [#f2(h)], col: red, side: if W == "E-A" { -1 } else { 1 })
    k += 1
  }
  // the driver box (E-D, in the cornice near D) and the feeds
  if W == "E-D" {
    rect((X(Lw - 0.55), FACE-H - CORN-H + 0.01), (X(Lw - 0.15), FACE-H - 0.01), fill: hatch, stroke: (paint: dark, thickness: 0.5pt, dash: "dashed"))
    content((X(Lw - 0.35), FACE-H + 0.08), text(5.5pt, fill: dark)[driver box · access hatch 0.40 below])
    let wr = num(frows.find(r => r.id == "WIRE-R").approx_position, "along")
    line((X(wr), FACE-H + 0.02), (X(wr), FACE-H - 0.10), stroke: 1pt + dark); content((X(wr), FACE-H + 0.15), text(5.5pt, fill: dark)[feed: existing stub WIRE-R (#f2(wr))])
    let sk = crow(c, "E0"); rect((X(1.20) - 0.04, 2.12 - 0.04), (X(1.20) + 0.04, 2.12 + 0.04), stroke: (paint: red, thickness: 0.5pt, dash: "dashed"), fill: none); content((X(1.20), 2.25), text(5.5pt, fill: red)[SKT1 removed])
  } else {
    let wl = num(frows.find(r => r.id == "WIRE-L").approx_position, "along")
    line((X(wl), FACE-H + 0.02), (X(wl), FACE-H - 0.10), stroke: 1pt + dark); content((X(wl), FACE-H + 0.15), text(5.5pt, fill: dark)[feed: existing stub WIRE-L (#f2(wl))])
  }
  // the overall dims
  hdim(xE, xP, FACE-H + 0.22, [wall #W · #f2(Lw) to the post (E → #if W == "E-A" [A] else [D] #f2(if W == "E-A" { EA } else { ED }))])
  let xv = if W == "E-A" { -0.18 } else { Lw + 0.28 }
  vdim(0, SK-H, xv, [0.15], side: if W == "E-A" { -1 } else { 1 }); vdim(SK-H, FACE-H - CORN-H, xv, [#f2(FACE-H - CORN-H - SK-H)], side: if W == "E-A" { -1 } else { 1 }); vdim(FACE-H - CORN-H, FACE-H, xv, [0.15], side: if W == "E-A" { -1 } else { 1 })
  vdim(0, FACE-H, xv + (if W == "E-A" { -0.16 } else { 0.16 }), [deck → beams #f2(FACE-H)], side: if W == "E-A" { -1 } else { 1 })
  content((if W == "E-A" { Lw - 0.9 } else { 0.9 }, -0.10), text(6pt, fill: soft)[the deck +#f2(deck-h) above the paving · heights above the deck])
})

// ---------- the wall section and the details ----------
#let section(c) = cetz.canvas(length: 4cm, {                        // 1 : 25, through the arch (A, B) / the relief (C): the old wall at the left, the seating at the right
  import cetz.draw: *
  let kind = KIND.at(c); let col = COL.at(c)
  rect((-0.20, -deck-h), (0, FACE-H + 0.12), fill: hatch, stroke: 0.5pt + dark)                 // the existing wall (nominal 0.20)
  content((-0.10, FACE-H / 2), angle: 90deg, text(6pt, fill: dark)[existing wall (stays) · crack and damp base behind the new face])
  rect((0, 0), (CAV, FACE-H - CORN-H), fill: none, stroke: (paint: dark, thickness: 0.3pt, dash: "dotted"))
  for y in (0.4, 1.2, 2.0) { rect((0, y), (CAV, y + 0.05), fill: luma(200), stroke: 0.3pt + dark) }
  rect((CAV, SK-H), (CAV + BOARD, FACE-H - CORN-H), fill: luma(170), stroke: 0.4pt + dark)
  rect((CAV + BOARD, SK-H), (BUILD, FACE-H - CORN-H), fill: col.field, stroke: 0.3pt + dark)
  rect((0, FACE-H - CORN-H), (BUILD + CORN-D, FACE-H), fill: col.field.darken(8%), stroke: 0.5pt + dark)
  rect((BUILD + CORN-D - 0.03, FACE-H - CORN-H - 0.002), (BUILD + CORN-D - 0.012, FACE-H - CORN-H + 0.012), fill: led, stroke: 0.3pt + dark)
  rect((0, 0), (BUILD + SK-T, SK-H), fill: rgb("#E9DFCC"), stroke: 0.4pt + dark)
  rect((-0.20, -0.02), (0, 0.30), fill: rgb("#cfe3f0"), stroke: none)
  content((-0.1, 0.14), angle: 90deg, text(5pt, fill: dark)[base repair 0–0.30 · waterproofing slurry])
  line((-0.45, 0), (1.3, 0), stroke: 1pt + dark); line((-0.45, -deck-h), (-0.20, -deck-h), stroke: 0.6pt + dark)
  rect((0, -deck-h), (1.3, 0), fill: rgb("#d9b68c"), stroke: 0.4pt + dark)
  content((0.7, -deck-h / 2), text(6pt, fill: dark)[the deck +#f2(deck-h)])
  content((-0.32, -deck-h - 0.08), text(6pt, fill: dark)[paving ±0.00])
  rect((-0.45, FACE-H), (1.3, FACE-H + 0.12), fill: rgb("#5a3a22"), stroke: none); content((0.7, FACE-H + 0.06), text(6pt, fill: white)[roof beams · underside +#f2(FACE-H)])
  if kind != none {
    rect((BUILD - NICHE, SK-H), (BUILD + 0.02, ARCH-TOP), fill: relief-fill, stroke: 0.3pt + dark)
    rect((BUILD - NICHE, ARCH-TOP), (BUILD + BAND-P, ARCH-TOP + BAND), fill: col.field.darken(5%), stroke: 0.5pt + dark)
    content((BUILD + BAND-P + 0.45, ARCH-TOP + 0.05), anchor: "west", text(6pt, fill: dark)[arch band 0.10 × 0.06 proud · top #f2(ARCH-TOP)])
    content((BUILD + 0.45, 1.4), anchor: "west", text(6pt, fill: dark)[relief in the niche, 0.02 behind the face · pearl paint])
    rect((BUILD + 0.012, ARCH-TOP - 0.02), (BUILD + 0.024, ARCH-TOP), fill: led, stroke: none); content((BUILD + 0.45, ARCH-TOP - 0.12), anchor: "west", text(5.5pt, fill: dark)[L2 strip in the reveal, hidden behind the band])
  } else {
    rect((BUILD - 0.01, SK-H), (BUILD + 0.03, FACE-H - CORN-H), fill: relief-fill, stroke: 0.3pt + dark)
    content((BUILD + 0.2, 1.4), anchor: "west", text(6pt, fill: dark)[E-A: full-height stone relief (PU / GRC) 25–35 mm, pearl \ E-D: fluted light oak WPC 12 mm])
  }
  for (y, t) in ((FACE-H - CORN-H / 2, "sealed: top, under the cornice"), (SK-H / 2, "sealed: bottom, on the skirting")) { circle((BUILD + 0.012, y), radius: 0.03, fill: red, stroke: none); content((BUILD + 0.75, y), anchor: "west", text(5.5pt, fill: red)[● #t · PU sealant]) }
  content((BUILD + 0.75, 0.75), anchor: "west", text(5.5pt, fill: red)[● both ends sealed at the posts A and D])
  hdim(-0.20, 0, -deck-h - 0.15, [0.20 nominal]); hdim(0, CAV, -deck-h - 0.27, [0.05]); hdim(CAV, BUILD, -deck-h - 0.39, [0.015]); hdim(0, BUILD, -deck-h - 0.51, [new face 0.065 proud])
  hdim(BUILD, BUILD + CORN-D, FACE-H + 0.2, [0.12])
  vdim(FACE-H - CORN-H, FACE-H, BUILD + CORN-D + 0.1, [0.15]); vdim(0, SK-H, BUILD + SK-T + 0.1, [0.15]); vdim(0, FACE-H, 1.15, [#f2(FACE-H)])
  content((0.25, 1.95), anchor: "west", text(6pt, fill: dark)[galvanised studs 50 mm at 0.40 c/c \ 12 mm exterior cement board, joints taped \ 3 mm skim · screws hidden \ conduit in the cavity])
})

#let detail-cornice(c) = cetz.canvas(length: 20cm, {              // 1 : 5
  import cetz.draw: *
  let col = COL.at(c); let y0 = FACE-H - CORN-H
  rect((-0.12, y0 - 0.25), (0, FACE-H + 0.06), fill: hatch, stroke: 0.5pt + dark)
  rect((0, y0 - 0.25), (CAV, y0), fill: none, stroke: (paint: dark, thickness: 0.3pt, dash: "dotted"))
  rect((CAV, y0 - 0.25), (CAV + BOARD, y0), fill: luma(170), stroke: 0.4pt + dark)
  rect((CAV + BOARD, y0 - 0.25), (BUILD, y0), fill: col.field, stroke: 0.3pt + dark)
  rect((0, y0), (BUILD + CORN-D, FACE-H), fill: col.field.darken(8%), stroke: 0.6pt + dark)
  rect((0.02, y0 + 0.02), (BUILD + CORN-D - 0.04, FACE-H - 0.02), fill: none, stroke: (paint: dark, thickness: 0.3pt, dash: "dashed"))
  rect((BUILD + CORN-D - 0.035, y0 - 0.002), (BUILD + CORN-D - 0.012, y0 + 0.016), fill: luma(130), stroke: 0.4pt + dark)
  rect((BUILD + CORN-D - 0.031, y0 + 0.004), (BUILD + CORN-D - 0.016, y0 + 0.010), fill: led, stroke: none)
  line((BUILD + CORN-D - 0.035, y0), (BUILD + CORN-D - 0.012, y0), stroke: 1pt + rgb("#f0e0c0"))
  rect((-0.12, FACE-H), (0.5, FACE-H + 0.06), fill: rgb("#5a3a22"), stroke: none)
  circle((0.01, y0 + 0.01), radius: 0.008, fill: red, stroke: none)
  content((0.25, FACE-H + 0.03), anchor: "west", text(6pt, fill: white)[beams])
  content((0.30, y0 + 0.075), anchor: "west", text(5.5pt, fill: dark)[cement-board box 0.15 × 0.12 · the drivers' box inside near D])
  content((0.30, y0 - 0.03), anchor: "west", text(5.5pt, fill: dark)[aluminium LED channel recessed at the lip, facing down, frosted diffuser · L1 2700 K IP65 24 V])
  content((0.30, y0 - 0.08), anchor: "west", text(5.5pt, fill: red)[● PU sealant: the cavity closed at the top])
  content((0.30, y0 - 0.14), anchor: "west", text(5.5pt, fill: dark)[board + skim, matte paint · the stud frame behind])
  hdim(0, BUILD + CORN-D, y0 - 0.21, [0.185], k: 0.2); vdim(y0, FACE-H, BUILD + CORN-D + 0.03, [0.15], k: 0.2)
})

#let detail-base(c) = cetz.canvas(length: 20cm, {                 // 1 : 5
  import cetz.draw: *
  let col = COL.at(c)
  rect((-0.12, -0.12), (0, 0.40), fill: hatch, stroke: 0.5pt + dark)
  rect((-0.12, -0.12), (0, 0.30), fill: rgb("#cfe3f0").transparentize(40%), stroke: none)
  rect((0, 0), (CAV, 0.40), fill: none, stroke: (paint: dark, thickness: 0.3pt, dash: "dotted"))
  rect((0, 0), (CAV, 0.04), fill: luma(200), stroke: 0.3pt + dark)
  rect((CAV, SK-H), (CAV + BOARD, 0.40), fill: luma(170), stroke: 0.4pt + dark)
  rect((CAV + BOARD, SK-H), (BUILD, 0.40), fill: col.field, stroke: 0.3pt + dark)
  rect((0, 0), (BUILD + SK-T, SK-H), fill: rgb("#E9DFCC"), stroke: 0.5pt + dark)
  rect((0, -0.12), (0.5, 0), fill: rgb("#d9b68c"), stroke: 0.4pt + dark)
  circle((BUILD + SK-T + 0.004, 0.004), radius: 0.006, fill: red, stroke: none)
  circle((BUILD + 0.004, SK-H + 0.004), radius: 0.006, fill: red, stroke: none)
  content((0.30, 0.34), anchor: "west", text(5.5pt, fill: dark)[board 12 mm on the studs · the bottom track on the deck])
  content((0.30, 0.22), anchor: "west", text(5.5pt, fill: red)[● PU sealant: skirting to the face, skirting to the deck])
  content((0.30, 0.08), anchor: "west", text(5.5pt, fill: dark)[skirting 0.15: light cream travertine porcelain 12 mm])
  content((0.25, -0.06), anchor: "west", text(6pt, fill: dark)[the deck · wood-look porcelain])
  content((-0.06, 0.15), angle: 90deg, text(5pt, fill: dark)[old plaster removed 0–0.30 · waterproofing slurry])
  hdim(0, BUILD + SK-T, -0.17, [0.077], k: 0.2); vdim(0, SK-H, BUILD + SK-T + 0.04, [0.15], k: 0.2)
})

#let detail-arch(c) = cetz.canvas(length: 20cm, {                 // 1 : 5, horizontal section through the arch's jamb (A, B)
  import cetz.draw: *
  let col = COL.at(c)
  rect((-0.12, -0.05), (0, 0.45), fill: hatch, stroke: 0.5pt + dark)
  rect((0, 0.12), (CAV, 0.45), fill: none, stroke: (paint: dark, thickness: 0.3pt, dash: "dotted"))
  rect((CAV, 0.12), (CAV + BOARD, 0.45), fill: luma(170), stroke: 0.4pt + dark)
  rect((CAV + BOARD, 0.12), (BUILD, 0.45), fill: col.field, stroke: 0.3pt + dark)
  rect((BUILD - NICHE, 0.0), (BUILD + BAND-P, 0.12), fill: col.field.darken(5%), stroke: 0.5pt + dark)      // the band (cement-board box) 0.10 wide: here 0.12 incl. the reveal
  rect((0, -0.05), (BUILD - NICHE - 0.03, 0.0), fill: luma(170), stroke: 0.4pt + dark)
  rect((BUILD - NICHE - 0.03, -0.05), (BUILD - NICHE, 0.0), fill: relief-fill, stroke: 0.3pt + dark)
  line((BUILD - NICHE, -0.05), (BUILD + 0.025, -0.05), stroke: 0.3pt + dark)
  rect((BUILD + 0.012, 0.0), (BUILD + 0.024, 0.012), fill: led, stroke: 0.3pt + dark)
  content((0.30, 0.40), anchor: "west", text(5.5pt, fill: dark)[the wall face outside the arch: board + skim, matte])
  content((0.30, 0.26), anchor: "west", text(5.5pt, fill: dark)[the band: cement-board box, 0.10 wide, 0.06 proud of the face])
  content((0.30, 0.14), anchor: "west", text(5.5pt, fill: dark)[the reveal closes the niche: no open gap])
  content((0.30, 0.03), anchor: "west", text(5.5pt, fill: led.darken(20%))[L2 strip in a channel in the reveal, hidden behind the band])
  content((0.30, -0.03), anchor: "west", text(5.5pt, fill: dark)[the relief panel (PU / GRC) on the board, set back 0.02, pearl paint])
  hdim(BUILD - NICHE, BUILD + BAND-P, -0.09, [0.08], k: 0.2); hdim(0, BUILD, -0.09, [0.065], k: 0.2); vdim(0.0, 0.12, BUILD + BAND-P + 0.03, [band 0.10 + reveal], k: 0.2)
})

// ---------- the lighting & power plan ----------
#let aDEC = ang(ED, CE, CD); #let aCEB = ang(CE, BE, BC); #let aBEA = ang(BE, EA, AB)
#let hE = CE * BE * calc.sin(aCEB) / BC
#let B = (0.0, 0.0); #let C = (BC, 0.0); #let E = (calc.sqrt(BE * BE - hE * hE), hE)
#let tB = dir(sub(B, E)); #let tC = dir(sub(C, E))
#let D = add(E, pol(ED, tC + aDEC)); #let A = add(E, pol(EA, tB - aBEA))
#let G = mul(add(add(add(add(A, B), C), D), E), 0.2)
#let out(p, q) = { let n = perp(unit(sub(q, p))); if dot(n, sub(G, p)) > 0 { mul(n, -1) } else { n } }
#let nA = out(E, A); #let nD = out(E, D)
#let wt = 0.20
#let Eout = add(E, mul(add(nA, nD), wt / (1 + dot(nA, nD))))
#let on-wall(W, along, inward) = if W == "E-A" { add(add(E, mul(unit(sub(A, E)), along)), mul(nA, -inward)) } else { add(add(E, mul(unit(sub(D, E)), along)), mul(nD, -inward)) }
#let tD = dir(sub(D, E))
#let to-plan(p) = add(E, pol(len(p), tD - dir(p)))                 // the CSV's vertex frame → this plan
#let p-front = depth - hE

#let plan(c) = cetz.canvas(length: 2.5cm, {                         // 1 : 40 (the sheet also carries the schedule)
  import cetz.draw: *
  let kind = KIND.at(c)
  let A2 = add(E, mul(unit(sub(A, E)), EA + 0.4)); let D2 = add(E, mul(unit(sub(D, E)), ED + 0.4))
  line(E, A, B, C, D, close: true, fill: sand.lighten(40%), stroke: none)
  line(E, A2, add(A2, mul(nA, wt)), Eout, close: true, fill: luma(80), stroke: none)
  line(E, D2, add(D2, mul(nD, wt)), Eout, close: true, fill: luma(80), stroke: none)
  for (W, Lw, n) in (("E-A", L.at("E-A"), nA), ("E-D", L.at("E-D"), nD)) {                 // the new build-up band (0.065) on the inner face
    line(on-wall(W, 0, 0), on-wall(W, Lw, 0), on-wall(W, Lw, BUILD), on-wall(W, 0, BUILD), close: true, fill: hatch2, stroke: 0.4pt + dark)
    line(on-wall(W, 0, BUILD), on-wall(W, Lw, BUILD), on-wall(W, Lw, BUILD + CORN-D), on-wall(W, 0, BUILD + CORN-D), close: true, fill: none, stroke: (paint: dark, thickness: 0.4pt, dash: "dashed"))
    line(on-wall(W, 0.02, BUILD + CORN-D - 0.02), on-wall(W, Lw - 0.02, BUILD + CORN-D - 0.02), stroke: 1.2pt + led)
    if kind != none {
      line(on-wall(W, S0 - BAND, BUILD), on-wall(W, S1 + BAND, BUILD), on-wall(W, S1 + BAND, BUILD + BAND-P), on-wall(W, S0 - BAND, BUILD + BAND-P), close: true, fill: luma(120), stroke: none)
      line(on-wall(W, S0, BUILD - NICHE), on-wall(W, S1, BUILD - NICHE), on-wall(W, S1, BUILD + BAND-P), on-wall(W, S0, BUILD + BAND-P), close: true, fill: relief-fill, stroke: 0.3pt + dark)
      line(on-wall(W, S0 + 0.01, BUILD + 0.02), on-wall(W, S1 - 0.01, BUILD + 0.02), stroke: 1pt + led)
      content(on-wall(W, ARCH-C, 0.42), angle: if W == "E-A" { dir(sub(E, A)) } else { dir(sub(D, E)) }, text(5pt, fill: dark)[arch #f2(S0)–#f2(S1) · L2 strip #if c == "A" [+ downlight]])
    }
    if c == "C" and W == "E-D" { for s in SCONCES { circle(on-wall(W, s, BUILD + 0.06), radius: 0.05, fill: led, stroke: 0.4pt + dark) }; content(on-wall(W, 2.1, 0.42), angle: dir(sub(D, E)), text(5pt, fill: dark)[3 sconces at 0.90 / 2.10 / 3.30 · L2]) }
    if c == "C" and W == "E-A" { content(on-wall(W, 2.0, 0.42), angle: dir(sub(E, A)), text(5pt, fill: dark)[full stone relief · grazed by L1]) }
  }
  content(on-wall("E-A", 2.0, -0.11), angle: dir(sub(E, A)), text(5pt, fill: white)[wall E–A · L1 cornice strip #f2(L.at("E-A"))])
  content(on-wall("E-D", 2.0, -0.11), angle: dir(sub(D, E)), text(5pt, fill: white)[wall E–D · L1 cornice strip #f2(L.at("E-D"))])
  // the driver box, the feeds and the cable routes in the cavity
  let dbx = on-wall("E-D", L.at("E-D") - 0.35, BUILD + 0.06)
  rect(add(dbx, (-0.2, -0.065)), add(dbx, (0.2, 0.065)), fill: white, stroke: 0.6pt + dark); content(add(dbx, (0, -0.2)), text(5pt, fill: dark)[driver box (in the cornice) · 24 V drivers · hatch])
  let wl = num(frows.find(r => r.id == "WIRE-L").approx_position, "along"); let wr = num(frows.find(r => r.id == "WIRE-R").approx_position, "along")
  for (W, s, t) in (("E-A", wl, "WIRE-L"), ("E-D", wr, "WIRE-R")) { circle(on-wall(W, s, BUILD / 2), radius: 0.04, fill: dark, stroke: none); content(on-wall(W, s, 0.62), angle: if W == "E-A" { dir(sub(E, A)) } else { dir(sub(D, E)) }, text(5pt, fill: dark)[feed: #t (#f2(s) from E, top of the wall)]) }
  line(on-wall("E-D", wr, BUILD / 2), on-wall("E-D", L.at("E-D") - 0.35, BUILD / 2), stroke: (paint: dark, thickness: 0.6pt, dash: "dashed"))
  line(on-wall("E-A", wl, BUILD / 2), on-wall("E-A", 0.0, BUILD / 2), on-wall("E-D", 0.0, BUILD / 2), on-wall("E-D", wr, BUILD / 2), stroke: (paint: dark, thickness: 0.6pt, dash: "dashed"))
  content(on-wall("E-D", 1.0, -0.6), angle: dir(sub(D, E)), text(5pt, fill: dark)[cables in conduit INSIDE the cavity (dashed) · no chasing of the old wall])
  // the points
  for r in crows(c).filter(r => r.id.starts-with("P") or r.id == "S1") {
    let p = on-wall(r.wall, fl(r.along_from_E_m), BUILD + 0.05)
    if r.id == "S1" { rect(add(p, (-0.07, -0.04)), add(p, (0.07, 0.04)), fill: white, stroke: 0.6pt + red) } else { circle(p, radius: 0.045, fill: white, stroke: 0.6pt + red); line(add(p, (-0.03, 0)), add(p, (0.03, 0)), stroke: 0.5pt + red) }
    content(add(p, mul(if r.wall == "E-A" { mul(nA, -1) } else { mul(nD, -1) }, 0.17)), text(5pt, weight: "bold", fill: red)[#r.id #f2(fl(r.along_from_E_m)) / h #f2(fl(r.height_above_deck_m))])
  }
  // the existing lanterns (L3) and the step lights (L4)
  let lp = frows.find(r => r.id == "LIGHT1").approx_position; let LC = to-plan((num(lp, "x"), num(lp, "y")))
  circle(LC, radius: 0.16, fill: none, stroke: 0.6pt + led); for k in range(3) { circle(add(LC, pol(0.17, k * 120deg + 60deg)), radius: 0.06, fill: led, stroke: none) }
  content(add(LC, (0, -0.32)), text(5pt, fill: dark)[L3 · the 3 star lanterns (existing) · own dimmer])
  for (p, q) in ((A, B), (B, C), (C, D)) { let d = unit(sub(q, p)); let Lq = len(sub(q, p)) + 2 * p-front; let cnt = calc.max(1, int(Lq / 1.0)); let p0 = add(p, mul(d, -p-front)); let n = perp(d); let nn = if dot(n, sub(G, p)) > 0 { mul(n, -1) } else { n }; for j in range(cnt) { rect(add(add(p0, mul(d, Lq * (j + 0.5) / cnt - 0.05)), mul(nn, p-front - 0.02)), add(add(p0, mul(d, Lq * (j + 0.5) / cnt + 0.05)), mul(nn, p-front + 0.02)), fill: led, stroke: none) } }
  content((BC / 2, -p-front - 0.2), text(5pt, fill: dark)[L4 · the step lights on the riser (existing) · own dimmer · 24 V from the driver box])
  line(B, C, stroke: (paint: dark, thickness: 0.6pt, dash: "dash-dotted"))
  for p in (A, B, C, D) { rect(add(p, (-0.05, -0.05)), add(p, (0.05, 0.05)), fill: dark, stroke: none) }
  content(add(Eout, mul(unit(sub(Eout, G)), 0.2)), text(10pt, weight: "bold", fill: dark)[E])
  for (n, p) in (("A", A), ("B", B), ("C", C), ("D", D)) { content(add(p, mul(unit(sub(p, G)), 0.3)), text(10pt, weight: "bold", fill: dark)[#n]) }
  content((BC / 2, -p-front - 0.62), box(fill: white.transparentize(10%), inset: 3pt, width: 11cm, text(5pt, fill: dark)[
    *Circuits* (each on its own dimmer on S1): *L1* cornice wall-wash · *L2* #if c == "A" [arch halo strips + 2 mini downlights] else if c == "B" [arch grazing strips] else [3 sconces] · *L3* lanterns · *L4* step lights \
    *Power*: P1–P4 on one 16 A socket circuit · P5 heater on its own 16 A circuit · all on a 30 mA RCD · the lighting circuit feeds the driver box and S1
  ]))
})

// ---------- the schedule ----------
#let schedule(c) = {
  let rs = crows(c)
  table(columns: (auto, 2.6fr, 2.2fr, 1.5fr, 1.3fr, auto, auto), stroke: none, inset: 2.4pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
    table.header(text(7pt, weight: "bold")[id], text(7pt, weight: "bold")[item], text(7pt, weight: "bold")[spec], text(7pt, weight: "bold")[colour / light], text(7pt, weight: "bold")[location (along from E / height)], text(7pt, weight: "bold")[qty], text(7pt, weight: "bold")[unit]),
    ..rs.map(r => {
      let opt(pre, v) = if v != "" { pre + v } else { "" }
      (text(6.5pt, weight: "bold", r.id), text(6.5pt, r.element + opt(" · ", r.note)), text(6.5pt, r.material + opt(" · ", r.size)), text(6.5pt, r.colour + opt(" · ", r.light_spec)), text(6.5pt, r.wall + opt(" · ", r.along_from_E_m) + opt(" / h ", r.height_above_deck_m)), text(6.5pt, r.qty), text(6.5pt, r.unit))
    }).flatten()
  )
}

#let circuits(c) = {
  let ls = crows(c).filter(r => r.id.starts-with("L"))
  table(columns: (auto, 1fr, auto), stroke: none, inset: 2.5pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
    table.header(text(7pt, weight: "bold")[circuit], text(7pt, weight: "bold")[what], text(7pt, weight: "bold")[length · load · driver · dimmer]),
    ..ls.map(r => (text(6.5pt, weight: "bold", r.id), text(6.5pt, r.element + " · " + r.note), text(6.5pt, (if r.unit == "m" { r.qty + " m · " } else { "" }) + r.light_spec))).flatten())
}

// ---------- the sheets ----------
#let concept-sheets(c, n0) = {
  let kind = KIND.at(c)
  pagebreak(weak: true)
  sheet-title([concept #c · #NAMES.at(c) · elevations 1 : 25], [sheet #n0 · walls E–A and E–D seen from inside the seating · the new face 0.065 in front of the existing wall · heights above the deck · all LED 2700 K CRI ≥ 90 IP65 24 V · all colours LIGHT (owner, 12 Dec 2026) · data/walls.csv])
  grid(columns: (1fr, 1fr), column-gutter: 10mm, align(center, elev(c, "E-A")), align(center, elev(c, "E-D")))
  v(4pt)
  text(7pt, fill: dark)[
    *Common build-up:* base repair 0–0.30 + waterproofing slurry · galvanised stud frame 50 mm at 0.40 c/c · 12 mm exterior cement board, taped joints, full skim, screws hidden · every cavity edge closed and PU-sealed (top under the cornice, bottom on the skirting, both ends at the posts) · cables in conduit inside the cavity from the stubs WIRE-L / WIRE-R · cornice 0.15 × 0.12 with a down-facing LED channel (L1) · skirting 0.15 light cream travertine porcelain · exterior acrylic paint: relief PEARL / satin, flat areas matte · "stone relief" = exterior PU / GRC panels (not gypsum), joints textured over. *Inspect the crack (CRACK1) and the damp base before works.* #if c != "C" [*P2 / P3 moved* from 2.06 (inside the arch) to #f2(fl(crow(c, "P2").along_from_E_m)) from E, past the band's outer edge, still beside the chair.] *P5:* the loose bin at 3.72 from E is to be moved.
  ]
  pagebreak(weak: true)
  sheet-title([concept #c · wall section and details], [sheet #n0.1 · the section 1 : 25 through #if kind != none [the arch] else [the relief] · details 1 : 5 · the existing wall stays; nothing is chased · red dots = sealing points])
  grid(columns: (1.1fr, 1fr, 1fr), column-gutter: 8mm, row-gutter: 6mm,
    grid.cell(rowspan: 2, align(center + top, [#section(c) #v(2pt) #text(6.5pt, fill: soft)[section 1 : 25]])),
    align(center + top, [#detail-cornice(c) #v(2pt) #text(6.5pt, fill: soft)[the cornice with the L1 channel · 1 : 5]]),
    align(center + top, [#if kind != none [#detail-arch(c) #v(2pt) #text(6.5pt, fill: soft)[the arch band and the niche, plan section · 1 : 5]] else [#detail-base(c) #v(2pt) #text(6.5pt, fill: soft)[the skirting and the base · 1 : 5]]]),
    align(center + top, [#if kind != none [#detail-base(c) #v(2pt) #text(6.5pt, fill: soft)[the skirting and the base · 1 : 5]] else [#text(7pt, fill: dark)[*Wall E–D (C):* the fluted WPC panels (0.16 wide, closed profiles) screwed to the board through the flutes, screws covered; the panel ends sealed at the skirting, the cornice and the post D. *Wall E–A (C):* the stone-relief panels glued and screwed to the board, joints filled and textured over, pearl paint.]]]),
    align(center + top, text(7pt, fill: dark)[*Panels and paint:* #crow(c, "F1").element · #crow(c, "F1").material · #crow(c, "F1").colour. #crow(c, "F2").element · #crow(c, "F2").colour. #if crow(c, "F3") != none [#crow(c, "F3").element · #crow(c, "F3").colour.]]),
  )
  pagebreak(weak: true)
  sheet-title([concept #c · lighting & power plan 1 : 40 · schedule], [sheet #n0.2 · circuits L1–L4, sockets P1–P5, switch S1, the driver box, the cable routes · the schedule from data/walls.csv (3d/walls_spec.py)])
  grid(columns: (1fr, 1fr), column-gutter: 5mm,
    align(center + top, [#plan(c) #v(2pt) #text(6.5pt, fill: soft)[lighting & power plan · 1 : 40 · E at the top, the open front B–C below]]),
    [#circuits(c) #v(5pt) #schedule(c)])
}

#concept-sheets("A", 7)
#concept-sheets("B", 8)
#concept-sheets("C", 9)
