// full.typ · Winter majlis · the THREE COMPLETE concepts F1 "Cream & stone", F2 "Oak & sand", F3 "Soft white & greige" (14 Dec 2026):
// floor + deck edge + walls + ceiling + lighting + colours together. One sheet per concept: the floor finish plan and the reflected ceiling
// plan (lights, circuits) 1 : 50, both wall elevations 1 : 25 (sockets, switch), the colour strip (every hex) and the schedule.
// Included at the end of existing.typ after plain.typ (the sheets 13-15 = the pages 19-21 of output/winter_majlis_studies_archive.pdf); it also compiles alone:
// typst compile --root . studies/full.typ
// Every number comes from data/concepts_full.csv and data/concepts_full_lights.csv (written by 3d/full_spec.py), data/walls.csv (the sockets:
// the plain-walls rows) and data/measurements.csv. Heights above the DECK; 'along' = from corner E along the wall's inner face.
#import "@preview/cetz:0.4.2"
#import "walls.typ": green, dark, red, soft, led, EA, ED, BC, deck-h, crows, fl, frows, num, POST, L, BUILD, FACE-H, f2, hatch, hatch2, hdim, vdim, add, sub, mul, dot, len, unit, perp, pol, dir, B, C, E, A, D, G, nA, nD, wt, Eout, on-wall, to-plan, p-front, hE
#import "plain.typ": scallop
#set page(paper: "a3", flipped: true, margin: 14mm, fill: rgb("#fbfaf6"))
#set text(font: ("Segoe UI", "Arial", "DejaVu Sans"), size: 8.5pt)
#set par(leading: 0.5em)

// ---------- the data ----------
#let trows = csv("../data/concepts_full.csv", row-type: dictionary)
#let tr(id) = trows.find(r => r.id == id)
#let val(id, c) = tr(id).at(c)
#let col(id, c) = rgb(tr(id).at(c + "_colour"))
#let hexs(id, c) = tr(id).at(c + "_colour")
#let qty(id, c) = float(val(id, c))
#let lrows = csv("../data/concepts_full_lights.csv", row-type: dictionary)
#let lts(c) = lrows.filter(r => r.concept == c)
#let lay = read("../data/layout_2.csv").split("\n").slice(1).filter(l => l.trim() != "").map(l => l.split(","))      // id, item, x, y, facing (the notes carry commas)
#let furn = csv("../data/furniture.csv", row-type: dictionary)
#let SIZE = ("TVTABLE": (0.60, 0.45))                     // the TV table: placeholder size (TBC)
#let fsize(item) = if item in SIZE { SIZE.at(item) } else { let r = furn.find(r => r.id == item); (float(r.length_m), float(r.depth_m)) }

// the common numbers (3d/full_spec.py)
#let SK = 0.10; #let CORN-H = 0.15; #let COPING = 0.20; #let ROOF-W = 0.20; #let FRAME-W = 0.06; #let BEAM-S = 0.60; #let BEAM-W = 0.05
#let CORN-D = ("F1": 0.22, "F2": 0.12, "F3": 0.0)
#let CEIL3 = 2.45; #let SLOT = 0.05; #let BOARD-W = 0.14; #let G-OFF = 0.15; #let LINE-H0 = 2.00
#let TILE = ("F1": (1.20, 0.60), "F2": (1.20, 0.20), "F3": (1.20, 1.20))
#let soffit = FACE-H - CORN-H
#let NAMES = ("F1": "Cream & stone", "F2": "Oak & sand", "F3": "Soft white & greige")
#let cross(p, q) = p.at(0) * q.at(1) - p.at(1) * q.at(0)
#let sarea(ps) = range(ps.len()).map(i => cross(ps.at(i), ps.at(calc.rem(i + 1, ps.len())))).sum() / 2
#let off-poly(ps, ds) = {                                 // every edge ps[i] → ps[i + 1] moved outwards by ds[i], mitred corners
  let n = ps.len(); let s = if sarea(ps) > 0 { 1 } else { -1 }
  let ls = range(n).map(i => { let a = ps.at(i); let d = sub(ps.at(calc.rem(i + 1, n)), a); (add(a, mul((d.at(1), -d.at(0)), s * ds.at(i) / len(d))), d) })
  range(n).map(i => { let (p1, d1) = ls.at(i - 1); let (p2, d2) = ls.at(i); add(p1, mul(d1, cross(sub(p2, p1), d2) / cross(d1, d2))) })
}
#let clip(p, q, poly) = {                                 // the part of the segment p-q inside a convex polygon (none if outside)
  let s = if sarea(poly) > 0 { 1 } else { -1 }
  let t0 = 0.0; let t1 = 1.0; let d = sub(q, p); let ok = true
  for i in range(poly.len()) {
    let a = poly.at(i); let e = sub(poly.at(calc.rem(i + 1, poly.len())), a)
    let nu = s * cross(e, sub(p, a)); let de = s * cross(e, d)
    if calc.abs(de) < 1e-9 { if nu < 0 { ok = false } } else { let t = -nu / de; if de > 0 { t0 = calc.max(t0, t) } else { t1 = calc.min(t1, t) } }
  }
  if ok and t0 < t1 { (add(p, mul(d, t0)), add(p, mul(d, t1))) } else { none }
}
#let P5 = (E, A, B, C, D)                                 // the edges: E–A (wall), A–B, B–C, C–D, D–E (wall)
#let open3(d, w) = (w, d, d, d, w)
#let deck = off-poly(P5, open3(p-front, 0.0))
#let deck-c = off-poly(P5, open3(p-front - COPING, 0.0))
#let field = off-poly(P5, open3(p-front - COPING, -BUILD))
#let roof = off-poly(P5, open3(p-front, ROOF-W))
#let roof-in = off-poly(P5, open3(p-front - FRAME-W, ROOF-W - FRAME-W))
#let uA = unit(sub(A, E)); #let uD = unit(sub(D, E))
#let y-row0 = -(p-front - COPING)                         // the first row starts at the coping's inner edge and runs back towards E
#let x-joint0 = BC / 2 - 0.60                             // a 1.20 tile centred on the axis of B–C
#let foot(r) = {                                          // a piece's footprint in the plan, from its layout row
  let c = (float(r.at(2)), float(r.at(3))); let f = float(r.at(4)) * 1deg; let (Lp, Dp) = fsize(r.at(1))
  let fr = (calc.cos(f), calc.sin(f)); let ac = (-calc.sin(f), calc.cos(f))
  ((-1, -1), (1, -1), (1, 1), (-1, 1)).map(k => to-plan(add(c, add(mul(ac, k.at(0) * Lp / 2), mul(fr, k.at(1) * Dp / 2)))))
}
#let sheet-title(t, sub) = { text(15pt, weight: "bold", fill: green)[Winter majlis · the full concepts · #t]; linebreak(); text(7pt, fill: gray, sub); v(1pt) }
#let wallcol(c) = col("WA1", c); #let floorcol(c) = col("FL1", c); #let ceilcol(c) = col("CE1", c); #let metalcol(c) = col("CO1", c)
#let grazers(W) = lts("F1").filter(r => r.type == "grazer downlight" and r.wall == W).map(r => float(r.along_from_E_m))
#let corner-along = float(lts("F1").find(r => r.id == "CORNER").along_from_E_m)

// ---------- the base of both plans: the walls, the posts, the half panels, the letters ----------
#let plan-shell(c) = {
  import cetz.draw: *
  let A2 = add(E, mul(uA, EA + 0.33)); let D2 = add(E, mul(uD, ED + 0.33))
  line(E, A2, add(A2, mul(nA, wt)), Eout, close: true, fill: luma(120), stroke: none)
  line(E, D2, add(D2, mul(nD, wt)), Eout, close: true, fill: luma(120), stroke: none)
  for W in ("E-A", "E-D") { line(on-wall(W, 0, 0), on-wall(W, L.at(W), 0), on-wall(W, L.at(W), BUILD), on-wall(W, 0, BUILD), close: true, fill: wallcol(c), stroke: 0.3pt + dark) }
  for (p, q) in ((A, B), (C, D)) { line(p, q, stroke: (paint: dark, thickness: 2.2pt)); line(p, q, stroke: (paint: metalcol(c), thickness: 1.5pt)) }
  for p in (add(A, mul(nA, -POST / 2)), B, C, add(D, mul(nD, -POST / 2))) { rect(add(p, (-0.05, -0.05)), add(p, (0.05, 0.05)), fill: metalcol(c), stroke: 0.5pt + dark) }
  content(add(Eout, mul(unit(sub(Eout, G)), 0.16)), text(8pt, weight: "bold", fill: dark)[E])
  for (n, p, k) in (("A", A, 0.42), ("B", B, 0.38), ("C", C, 0.38), ("D", D, 0.42)) { content(add(p, mul(unit(sub(p, G)), k)), text(8pt, weight: "bold", fill: dark)[#n]) }
}

// ---------- the floor finish plan ----------
#let fplan(c) = cetz.canvas(length: 2cm, {                // 1 : 50
  import cetz.draw: *
  let (tl, tw) = TILE.at(c); let jc = luma(125)
  line(..deck, close: true, fill: floorcol(c), stroke: none)
  // the joints of the field: rows from the coping's inner edge back towards E; F2: the end joints a third offset in every other row
  let rows = calc.ceil((hE - y-row0) / tw)
  for r in range(rows + 1) { let s = clip((-2.0, y-row0 + r * tw), (BC + 2.0, y-row0 + r * tw), field); if s != none { line(..s, stroke: 0.3pt + jc) } }
  for r in range(rows) {
    let x0 = x-joint0 - (if c == "F2" and calc.even(r) { tl / 3 } else { 0.0 })
    for k in range(-3, 6) { let x = x0 + k * tl; let s = clip((x, y-row0 + r * tw), (x, y-row0 + (r + 1) * tw), field); if s != none { line(..s, stroke: 0.3pt + jc) } }
  }
  // the coping: bullnose pieces along the three open edges, mitred at the two front corners
  for i in (1, 2, 3) { line(deck.at(i), deck.at(calc.rem(i + 1, 5)), deck-c.at(calc.rem(i + 1, 5)), deck-c.at(i), close: true, fill: floorcol(c).darken(6%), stroke: 0.4pt + dark) }
  for k in range(-2, 5) { let x = x-joint0 + k * tl; if x > deck-c.at(2).at(0) and x < deck-c.at(3).at(0) { line((x, -p-front), (x, y-row0), stroke: 0.3pt + jc) } }
  line(..deck, close: true, fill: none, stroke: 0.7pt + dark)
  // the furniture of layout-2 (not changed), the axis of B–C
  for r in lay.filter(r => r.at(0) != "TV1") { line(..foot(r), close: true, fill: none, stroke: (paint: luma(120), thickness: 0.35pt, dash: "dashed")) }
  line((BC / 2, -p-front - 0.10), (BC / 2, hE - 0.55), stroke: (paint: red, thickness: 0.4pt, dash: "dash-dotted"))
  content((BC / 2 + 0.05, -p-front - 0.13), anchor: "west", text(5pt, fill: red)[axis of B–C: a tile centred on it])
  plan-shell(c)
  for W in ("E-A", "E-D") { line(on-wall(W, 0.08, BUILD + 0.006), on-wall(W, L.at(W), BUILD + 0.006), stroke: (paint: floorcol(c).darken(25%), thickness: 1pt)) }
  // the labels
  let tb(b) = box(fill: white.transparentize(18%), inset: 1.5pt, radius: 1pt, text(5.2pt, fill: dark, b))
  content((BC / 2, 0.95), tb[*#val("FL1", c)* · #raw(hexs("FL1", c)) \ matte · anti-slip R10 · 2 mm joints, epoxy grout #raw(hexs("FL3", c)) \ #val("FL2", c) \ field #f2(qty("Q_FLOOR", c)) m²])
  line((BC / 2 - 0.6, 1.62), (BC / 2 + 0.6, 1.62), stroke: 0.5pt + dark, mark: (start: ">", end: ">", scale: 0.35, fill: dark)); content((BC / 2, 1.70), text(5pt, fill: dark)[long side #f2(tl)])
  content((BC / 2 - 0.1, -p-front - 0.13), anchor: "east", text(5pt, fill: dark)[*bullnose coping #f2(COPING)* + *riser #f2(deck-h)*: the SAME tile · *NO lights*: the #tr("FL5").element.match(regex("the (\\d+) step")).captures.at(0) step lights removed, the holes filled])
  content(on-wall("E-A", 2.5, 0.20), angle: dir(sub(E, A)), text(5pt, fill: dark)[skirting #f2(SK): the floor tile])
  content(on-wall("E-D", 2.5, 0.20), angle: dir(sub(D, E)), text(5pt, fill: dark)[skirting #f2(SK): the floor tile])
})

// ---------- the reflected ceiling plan (seen from above, the same way round as the floor plan) ----------
#let rcp(c) = cetz.canvas(length: 2cm, {                  // 1 : 50
  import cetz.draw: *
  let lc = led.darken(15%)
  let tb(b) = box(fill: white.transparentize(18%), inset: 1.5pt, radius: 1pt, text(5.2pt, fill: dark, b))
  line(..roof, close: true, fill: metalcol(c), stroke: 0.5pt + dark)
  line(..roof-in, close: true, fill: ceilcol(c), stroke: 0.3pt + dark)
  if c == "F2" { let n = calc.ceil((hE + 0.6) / BOARD-W); for r in range(n) { let s = clip((-2.0, -p-front + r * BOARD-W), (BC + 2.0, -p-front + r * BOARD-W), roof-in); if s != none { line(..s, stroke: 0.2pt + luma(140)) } } }
  // the beams (0.05 every 0.60 from the axis of B–C) and the bars on the posts' lines: F1 painted, F2 oak, F3 hidden above the ceiling
  for k in range(-6, 7) {
    let x = BC / 2 + k * BEAM-S; let s = clip((x, -1.0), (x, hE + 1.0), roof-in)
    if s != none and calc.abs(s.at(1).at(1) - s.at(0).at(1)) > 0.15 {
      if c == "F3" { line(..s, stroke: (paint: luma(170), thickness: 0.3pt, dash: "dashed")) } else { line(..s, stroke: (paint: dark, thickness: 3.3pt)); line(..s, stroke: (paint: if c == "F1" { col("CE2", c) } else { ceilcol(c).darken(8%) }, thickness: 2.5pt)) }
    }
  }
  if c != "F3" { for (p, q) in ((A, B), (B, C), (C, D)) { line(p, q, stroke: (paint: dark, thickness: 4.6pt)); line(p, q, stroke: (paint: metalcol(c), thickness: 3.8pt)) } }
  plan-shell(c)
  // the cornice (F1, F2) / the light slot (F3) along both walls
  for W in ("E-A", "E-D") {
    let Lw = L.at(W); let ang = if W == "E-A" { dir(sub(E, A)) } else { dir(sub(D, E)) }
    if c == "F3" {
      line(on-wall(W, 0.08, BUILD), on-wall(W, Lw, BUILD), on-wall(W, Lw, BUILD + SLOT), on-wall(W, 0.12, BUILD + SLOT), close: true, fill: white, stroke: 0.3pt + dark)
      line(on-wall(W, 0.12, BUILD + SLOT / 2), on-wall(W, Lw - 0.02, BUILD + SLOT / 2), stroke: 1.1pt + lc)
      content(on-wall(W, 2.3, 0.26), angle: ang, text(5pt, fill: lc.darken(20%))[*L1* light slot #f2(SLOT) · strip #f2(Lw) m])
    } else {
      let cd = CORN-D.at(c)
      line(on-wall(W, BUILD / 1.4, BUILD), on-wall(W, Lw, BUILD), on-wall(W, Lw, BUILD + cd), on-wall(W, (BUILD + cd) / 1.4, BUILD + cd), close: true, fill: wallcol(c), stroke: 0.3pt + dark)
      line(on-wall(W, 0.25, BUILD + cd - 0.025), on-wall(W, Lw - 0.02, BUILD + cd - 0.025), stroke: 1.1pt + lc)
      content(on-wall(W, 2.35, cd + 0.34), angle: ang, text(4.8pt, fill: lc.darken(20%))[#if c == "F1" [*L2* wash strip #f2(Lw) m · 30 % · *L1* #grazers(W).len() grazers every 0.70] else [*L1* wash strip #f2(Lw) m · cornice 0.15 × #f2(cd)]])
    }
  }
  // the fittings (data/concepts_full_lights.csv)
  for r in lts(c) {
    if r.type == "grazer downlight" { circle(on-wall(r.wall, float(r.along_from_E_m), BUILD + G-OFF), radius: 0.035, fill: lc, stroke: 0.3pt + dark) }
    if r.type == "corner downlight" { let p = to-plan((float(r.x), float(r.y))); circle(p, radius: 0.055, fill: lc.darken(15%), stroke: 0.4pt + dark); content(add(p, (0.0, -0.62)), tb[*L4* corner downlight \ 6 W 40° · above the corner chair]) }
    if r.type in ("pinhole downlight", "downlight") { let p = to-plan((float(r.x), float(r.y))); circle(p, radius: 0.075, fill: white, stroke: 0.6pt + lc.darken(20%)); circle(p, radius: 0.03, fill: lc, stroke: none) }
    if r.type == "corner light line" { let p = on-wall("E-D", 0.07, BUILD + 0.03); rect(add(p, (-0.04, -0.04)), add(p, (0.04, 0.04)), fill: lc, stroke: 0.4pt + dark); content(add(p, (0.05, -0.36)), tb[*L4* corner light line \ #r.height_above_deck_m.replace(" to ", " → ") · #r.watts W]) }
    if r.type.contains("lanterns") { let p = to-plan((float(r.x), float(r.y))); circle(p, radius: 0.15, fill: none, stroke: 0.5pt + lc); for k in range(3) { circle(add(p, pol(0.17, k * 120deg + 60deg)), radius: 0.06, fill: col("CO3", c), stroke: 0.4pt + dark) }; content(add(p, (0, -0.36)), tb[*L3* the 3 star lanterns (kept)]) }
  }
  if c == "F2" {
    for id in ("T1", "T2") { let r = lay.find(r => r.at(0) == id); line(..foot(r), close: true, fill: none, stroke: (paint: luma(110), thickness: 0.35pt, dash: "dashed")) }
    content(to-plan((1.775 + 0.55, 1.320 + 0.75)), tb[*L2* 2 pinholes \ 7 W 36° over T1]); content(to-plan((0.670 - 0.15, 2.108 + 0.95)), tb[*L2* 2 pinholes \ 7 W 36° over T2])
    content((BC / 2, -0.02), tb[oak T&G boards #f2(BOARD-W), beam to beam · bays closed, solid, sealed · beams light oak])
  }
  if c == "F1" { content((BC / 2 + 1.25, 0.10), tb[OPAL white roof panels (daylight) · beams warm white \ panel edges + the beam-to-wall line sealed]) }
  if c == "F3" {
    let g = lts(c).filter(r => r.type == "downlight").map(r => to-plan((float(r.x), float(r.y))))
    let xs = g.map(p => p.at(0)); let ys = g.map(p => p.at(1)); let x0 = calc.min(..xs); let x1 = calc.max(..xs); let y0 = calc.min(..ys); let y1 = calc.max(..ys)
    hdim(x0, x1, y0 - 0.22, [#f2(x1 - x0)], size: 5pt, k: 1.6); vdim(y0, y1, x1 + 0.22, [#f2(y1 - y0)], size: 5pt, k: 1.6)
    content(((x0 + x1) / 2, y0 - 0.46), tb[*L2* 4 downlights 7 W 36° · grid on the axis of B–C])
    content((BC / 2, 2.25), tb[closed flat ceiling #f2(CEIL3) \ cement board, sealed \ beams hidden (dashed)])
    let h = (L.at("E-D") - 0.55, L.at("E-D") - 0.15, 0.20, 0.50)
    line(on-wall("E-D", h.at(0), h.at(2)), on-wall("E-D", h.at(1), h.at(2)), on-wall("E-D", h.at(1), h.at(3)), on-wall("E-D", h.at(0), h.at(3)), close: true, fill: luma(225), stroke: (paint: dark, thickness: 0.5pt, dash: "dashed"))
    content(add(on-wall("E-D", h.at(0), 0.9), (0.0, 0.0)), tb[drivers above: \ sealed hatch 0.40 × 0.30])
  } else {
    let s0 = L.at("E-D") - (if c == "F1" { 0.50 } else { 0.55 })
    line(on-wall("E-D", s0, BUILD + 0.01), on-wall("E-D", s0 + 0.40, BUILD + 0.01), on-wall("E-D", s0 + 0.40, BUILD + 0.08), on-wall("E-D", s0, BUILD + 0.08), close: true, fill: luma(225), stroke: 0.3pt + dark)
    content(add(on-wall("E-D", s0 - 0.1, 0.75), (0.0, 0.0)), tb[driver box in the cornice \ hatch #f2(s0)–#f2(s0 + 0.40)])
  }
})

// ---------- the elevation of one wall ----------
#let felev(c, W) = cetz.canvas(length: 4cm, {             // 1 : 25
  import cetz.draw: *
  let Lw = L.at(W); let cd = CORN-D.at(c); let wc = wallcol(c)
  let X(s) = if W == "E-A" { Lw - s } else { s }          // E-A seen from inside: E at the right
  let xE = X(0.0); let xP = X(Lw); let sd = if W == "E-A" { -1 } else { 1 }
  let cl(x) = calc.max(0.0, calc.min(Lw, x))
  let top-h = if c == "F3" { CEIL3 } else { soffit }
  rect((0, 0), (Lw, FACE-H), fill: wc, stroke: none)
  // the light on the wall
  if c == "F1" {
    for s in grazers(W) { let pts = scallop(12deg, G-OFF, soffit - SK).map(p => (cl(X(s) + p.at(0)), soffit - p.at(1))); line(..pts, close: false, fill: led.lighten(80%), stroke: (paint: led, thickness: 0.5pt, dash: "dashed")) }
    let cp = scallop(20deg, G-OFF, soffit - SK).map(p => (cl(X(corner-along) + p.at(0)), soffit - p.at(1)))
    line(..cp, close: false, fill: led.lighten(66%), stroke: (paint: led.darken(10%), thickness: 0.6pt, dash: "dashed"))
  } else { for i in range(int(Lw / 0.35)) { let x = 0.2 + i * 0.35; line((x, top-h - 0.03), (x, top-h - 0.30), stroke: 0.5pt + led, mark: (end: ">", scale: 0.35, fill: led)) } }
  content((Lw * 0.5, 1.42), text(6pt, fill: soft)[PLAIN wall: smooth exterior plaster, satin · #val("WA1", c).split(", ").last() #raw(hexs("WA1", c)) · no relief, no arch, no pattern, no wood · sealed build-up])
  // the 2.00 line: no light below it
  line((0, LINE-H0), (Lw, LINE-H0), stroke: (paint: red.lighten(30%), thickness: 0.3pt, dash: "dotted"))
  content((if W == "E-A" { 0.03 } else { Lw - 0.03 }, LINE-H0 - 0.045), anchor: if W == "E-A" { "west" } else { "east" }, text(5pt, fill: red)[2.00 · no light fitting below this line])
  // the cornice (F1, F2) / the ceiling and its light slot (F3)
  if c == "F3" {
    rect((0, CEIL3), (Lw, FACE-H), fill: hatch2, stroke: 0.3pt + dark)
    line((0, CEIL3), (Lw, CEIL3), stroke: 0.9pt + dark); line((0, CEIL3 + 0.035), (Lw, CEIL3 + 0.035), stroke: (paint: led, thickness: 1.2pt))
    content((Lw * 0.5, 2.08), text(6pt, fill: dark)[closed ceiling #f2(CEIL3) · *L1 light slot* #f2(SLOT) wide along the wall: strip #f2(Lw) m in a sealed profile, washing down · beams hidden above (underside #f2(FACE-H))])
    if W == "E-D" { line((xE + 0.012, LINE-H0), (xE + 0.012, CEIL3), stroke: (paint: led, thickness: 2pt)); content((xE + 0.05, 1.90), anchor: "west", text(5.5pt, fill: dark)[*L4* corner light line #f2(LINE-H0) → #f2(CEIL3) · recessed, sealed profile]) } else { line((xE - 0.012, LINE-H0), (xE - 0.012, CEIL3), stroke: (paint: led, thickness: 2pt)) }
  } else {
    rect((0, soffit), (Lw, FACE-H), fill: wc.darken(7%), stroke: 0.4pt + dark)
    line((0, soffit + 0.012), (Lw, soffit + 0.012), stroke: (paint: led, thickness: 1.2pt))
    if c == "F1" {
      content((Lw * 0.5, FACE-H - CORN-H / 2), text(6pt, fill: dark)[cornice 0.15 × #f2(cd) · *L1: #grazers(W).len() grazers* 3 W 24° in the soffit, #f2(G-OFF) from the face · *L2 wash* strip #f2(Lw) m at the lip, 30 %])
      for s in grazers(W) { circle((X(s), soffit), radius: 0.0175, fill: led, stroke: 0.5pt + dark) }
      circle((X(corner-along), soffit), radius: 0.03, fill: led.darken(15%), stroke: 0.5pt + dark)
      content((X(corner-along) + sd * 0.34, soffit - 0.09), text(5.5pt, fill: dark)[*L4* corner downlight \ 6 W 40° · soft])
    } else { content((Lw * 0.5, FACE-H - CORN-H / 2), text(6pt, fill: dark)[cornice 0.15 × #f2(cd) · LED channel facing down at the lip · *L1 wall-wash* #f2(Lw) m · oak boards above, #f2(FACE-H + 0.03)]) }
  }
  rect((0, 0), (Lw, SK), fill: floorcol(c), stroke: 0.4pt + dark)
  content((Lw * 0.5, SK / 2), text(5.5pt, fill: dark)[skirting #f2(SK) · the floor #if c == "F2" [plank] else [tile] · sealed to the floor and to the wall])
  rect((xP - (if W == "E-A" { POST } else { 0 }), 0), (xP + (if W == "E-A" { 0 } else { POST }), FACE-H), fill: metalcol(c), stroke: 0.5pt + dark)
  content((xP + (if W == "E-A" { -POST / 2 } else { POST / 2 }), FACE-H + 0.08), text(6pt, fill: dark)[post #if W == "E-A" [A] else [D]])
  content((xE, FACE-H + 0.08), text(7pt, weight: "bold", fill: dark)[E])
  line((xE, -0.02), (xE, FACE-H + 0.02), stroke: 0.8pt + dark)
  rect((0, 0), (Lw, FACE-H), stroke: 0.6pt + dark, fill: none)
  // the power points and the switch (the plain-walls rows of data/walls.csv: P2 / P3 at 2.06 from E), one running dimension from E
  let pts = crows("P2").filter(r => (r.id.starts-with("P") or r.id == "S1") and r.wall == W)
  line((xE, -0.10), (xP, -0.10), stroke: 0.4pt + red)
  for r in pts {
    let s = fl(r.along_from_E_m); let h = fl(r.height_above_deck_m); let w = if r.id == "S1" { 0.146 } else { 0.086 }
    rect((X(s) - w / 2, h - 0.043), (X(s) + w / 2, h + 0.043), fill: white, stroke: 0.6pt + red)
    let up = r.id == "S1" or r.id == "P1"
    content((X(s) + (if r.id == "S1" { -sd * 0.20 } else { 0 }), h + (if up { 0.11 } else { 0.105 })), text(5.5pt, weight: "bold", fill: red)[#r.id · h #f2(h)])
    line((X(s), h - 0.043), (X(s), -0.13), stroke: (paint: red, thickness: 0.3pt, dash: "dotted"))
    content((X(s) + (if r.id == "S1" { sd * 0.07 } else if r.id == "P5" { -sd * 0.07 } else { 0 }), -0.17), text(5.5pt, fill: red)[#f2(s)])
  }
  content((xE - sd * 0.02, -0.17), anchor: if W == "E-A" { "west" } else { "east" }, text(5.5pt, fill: red)[from E])
  if c == "F1" {
    let gs = grazers(W); let y0 = -0.34
    hdim(xE, X(gs.at(0)), y0, [#f2(gs.at(0))], col: led.darken(30%), size: 5.5pt)
    for i in range(gs.len() - 1) { hdim(X(gs.at(i)), X(gs.at(i + 1)), y0, [#f2(gs.at(i + 1) - gs.at(i))], col: led.darken(30%), size: 5.5pt) }
    hdim(X(gs.last()), xP, y0, [#f2(Lw - gs.last())], col: led.darken(30%), size: 5.5pt)
  }
  // the driver box (E-D) and the feeds
  if W == "E-D" {
    if c != "F3" { let s0 = Lw - (if c == "F1" { 0.50 } else { 0.55 }); rect((X(s0), soffit + 0.01), (X(s0 + 0.40), FACE-H - 0.01), fill: hatch, stroke: (paint: dark, thickness: 0.5pt, dash: "dashed")); content((X(s0 + 0.40) - 0.02, FACE-H + 0.08), anchor: "east", text(5.5pt, fill: dark)[driver box · hatch #f2(s0)–#f2(s0 + 0.40)]) } else { content((Lw - 0.14, FACE-H + 0.08), anchor: "east", text(5.5pt, fill: dark)[driver box above the ceiling near D · sealed hatch]) }
    let wr = num(frows.find(r => r.id == "WIRE-R").approx_position, "along")
    line((X(wr), FACE-H + 0.02), (X(wr), FACE-H - 0.06), stroke: 1pt + dark); content((X(wr), FACE-H + 0.08), text(5.5pt, fill: dark)[feed: stub WIRE-R (#f2(wr))])
    content((X(1.20), if c == "F3" { 1.76 } else { 2.12 }), text(5pt, fill: red)[(SKT1 removed)])
  } else {
    let wl = num(frows.find(r => r.id == "WIRE-L").approx_position, "along")
    line((X(wl), FACE-H + 0.02), (X(wl), FACE-H - 0.06), stroke: 1pt + dark); content((X(wl) - 0.05, FACE-H + 0.08), anchor: "east", text(5.5pt, fill: dark)[feed: stub WIRE-L (#f2(wl))])
  }
  // the overall dims
  hdim(xE, xP, FACE-H + 0.20, [wall #W · #f2(Lw) to the post (E → #if W == "E-A" [A] else [D] #f2(if W == "E-A" { EA } else { ED }))])
  let xv = if W == "E-A" { -0.16 } else { Lw + 0.26 }
  vdim(0, SK, xv, [#f2(SK)], side: sd); vdim(SK, top-h, xv, [#f2(top-h - SK)], side: sd); vdim(top-h, FACE-H, xv, [#f2(FACE-H - top-h)], side: sd)
  vdim(0, FACE-H, xv + 0.15 * sd, [deck → beams #f2(FACE-H)], side: sd)
})

// ---------- the colour strip ----------
#let swatch(label, hx, note: none) = box(width: 100%, {
  rect(width: 100%, height: 9mm, fill: rgb(hx), stroke: 0.4pt + dark)
  v(-7pt)
  text(5.6pt, weight: "bold", fill: dark, label); linebreak(); text(5.6pt, fill: dark, raw(hx)); if note != none { text(5.2pt, fill: soft)[ #note] }
})
#let colour-strip(c) = {
  let items = (("ceiling" + (if c == "F1" { ": beams, paint" } else if c == "F2" { ": oak boards + beams" } else { "" }), hexs(if c == "F1" { "CE2" } else { "CE1" }, c), none),)
  if c == "F1" { items.push(("opal roof panels", hexs("CE1", c), "sheet")) }
  items += (("walls · cornice", hexs("WA1", c), none), ("floor · coping · riser · skirting", hexs("FL1", c), none), ("epoxy grout", hexs("FL3", c), "assumed"),
            ("posts · brackets · fascia · half panels", hexs("CO1", c), none), ("lantern frames" + (if c == "F1" { " (the accent)" } else { "" }), hexs("CO3", c), if c == "F1" { "assumed hex" } else { "assumed" }), ("socket plates", hexs("WA3", c), none))
  grid(columns: items.map(_ => 1fr), column-gutter: 2.5pt, ..items.map(i => swatch(i.at(0), i.at(1), note: i.at(2))))
}

// ---------- the schedule ----------
#let q(id, c) = { let v = qty(id, c); if v == 0 { [–] } else if tr(id).unit in ("pcs",) { [#int(v)] } else { [#f2(v)] } }
#let cell(t) = text(6.2pt, t)
#let schedule(c, ids) = table(columns: (1fr, auto, auto), stroke: none, inset: (x: 2.5pt, y: 1.9pt), fill: (_, y) => if calc.even(y) { rgb("#efece4") },
  table.header(..([quantity], [], [unit]).map(t => text(6.4pt, weight: "bold", t))),
  ..ids.map(id => (cell(tr(id).element), align(right, text(6.2pt, weight: if id.starts-with("W_T") or id == "W_USE" { "bold" } else { "regular" }, q(id, c))), cell(tr(id).unit))).flatten())
#let circuits(c) = table(columns: (auto, 1fr), stroke: none, inset: (x: 2.5pt, y: 2pt), fill: (_, y) => if calc.even(y) { rgb("#efece4") },
  table.header(..([circuit], [what · fitting · number / length · watts · driver]).map(t => text(6.4pt, weight: "bold", t))),
  ..("L1", "L2", "L3", "L4").filter(k => val(k, c) != "none").map(k => (text(6.4pt, weight: "bold", fill: led.darken(30%), k), text(5.9pt, val(k, c)))).flatten())

// ---------- the sheets ----------
#let full-sheet(c, n) = {
  pagebreak(weak: true)
  set page(margin: 10mm)
  sheet-title([#c · #val("NAME", c)], [sheet #n (page #(n + 6) of the PDF) · floor + deck edge + walls + ceiling + lighting + colours · owner's rules: NO light on the deck edge / riser, nothing below 2.00, no wall-mounted fitting, walls plain, everything solid and sealed, porcelain matte R10 with epoxy grout, light 2700 K CRI ≥ 90 IP65 recessed, each circuit on its own dimmer, all colours LIGHT · not changed: the structure, the half panels' geometry, layout-2, the trees, the paving · heights above the deck · data/concepts_full.csv])
  grid(columns: (1fr, 1fr), column-gutter: 8mm, align(center, felev(c, "E-A")), align(center, felev(c, "E-D")))
  v(-2pt)
  grid(columns: (auto, auto, 1fr), column-gutter: 3mm,
    align(center, [#fplan(c) #v(-4pt) #text(6pt, fill: soft)[floor finish plan · 1 : 50 · dashed = the furniture of layout-2 (not changed)]]),
    align(center, [#rcp(c) #v(-4pt) #text(6pt, fill: soft)[reflected ceiling plan · 1 : 50 · the same way round as the floor plan]]),
    [
      #text(7.5pt, weight: "bold", fill: green)[Lighting · the circuits (S1: #val("WA3", c).split("+ ").last().split(" (").first())]
      #v(-3pt)
      #circuits(c)
      #v(-3pt)
      #text(5.9pt, fill: dark)[*Drivers:* #val("LX", c). *Ceiling:* #val("CE3", c). *Daylight:* #val("CE4", c). *Tones* (CIE L\* of the colours): #val("CO4", c)#if c == "F2" [ — the oak ceiling is deeper than the sand walls by the given colours].]
    ])
  v(-3pt)
  grid(columns: (1.2fr, 1fr, 1fr, 0.8fr), column-gutter: 4mm,
    [#text(7.5pt, weight: "bold", fill: green)[Colours · all light, layered] #v(-2pt) #colour-strip(c) #v(-2pt) #text(5.8pt, fill: dark)[*Accent:* #val("CO2", c). Paint only on the posts, the brackets, the fascia and the half panels. No dark colour except the TV.]],
    schedule(c, ("Q_FLOOR", "Q_COPING", "Q_RISER", "Q_SKIRT", "Q_TILE", "Q_WALL", "Q_CORNICE")),
    schedule(c, ("Q_CEIL", "Q_BEAMS", "Q_STRIP", "Q_LINE", "Q_GRAZERS", "Q_DOWN")),
    schedule(c, ("W_L1", "W_L2", "W_L3", "W_L4", "W_TOTAL", "W_USE")))
}

#full-sheet("F1", 13)
#full-sheet("F2", 14)
#full-sheet("F3", 15)
