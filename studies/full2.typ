// full2.typ · Winter majlis · the SECOND ROUND of complete concepts G1 "Festoon", G2 "Hidden glow", G3 "Hanging globes" (15 Dec 2026):
// one shared white / light-grey palette with a natural wood accent; the three differ in the ceiling and in the way of lighting from above.
// One sheet per concept: the floor finish plan and the reflected ceiling plan (light runs / pendants with positions, lengths, counts, hook
// points) 1 : 50, both wall elevations 1 : 25 (sockets, switch), the colour strip (every hex) and the schedule.
// Included at the end of existing.typ after full.typ (the sheets 16-18 = the pages 22-24 of output/winter_majlis_studies_archive.pdf); it also compiles alone:
// typst compile --root . studies/full2.typ
// Every number comes from the columns G1-G3 of data/concepts_full.csv and from data/concepts_full2_lights.csv (written by 3d/full2_spec.py),
// data/walls.csv (the sockets: the plain-walls rows) and data/measurements.csv. Heights above the DECK; 'along' = from corner E along the
// wall's inner face. The helpers of the first round (studies/full.typ) are reused.
#import "@preview/cetz:0.4.2"
#import "walls.typ": green, dark, red, soft, led, EA, ED, BC, deck-h, crows, fl, frows, num, POST, L, BUILD, FACE-H, f2, hatch, hatch2, hdim, vdim, add, sub, mul, dot, len, unit, perp, pol, dir, B, C, E, A, D, G, nA, nD, wt, Eout, on-wall, to-plan, p-front, hE
#import "full.typ": tr, val as val0, col as col0, hexs as hexs0, qty as qty0, lay, SK, CORN-H, COPING, BEAM-S, soffit, off-poly, clip, P5, open3, deck, deck-c, field, roof, roof-in, y-row0, x-joint0, foot, wallcol, floorcol as floorcol0, metalcol, plan-shell, swatch, q as q0, cell
#set page(paper: "a3", flipped: true, margin: 14mm, fill: rgb("#fbfaf6"))
#set text(font: ("Segoe UI", "Arial", "DejaVu Sans"), size: 8.5pt)
#set par(leading: 0.5em)

// ---------- the data ----------
// G1 was approved with ONE change, the floor colour (15 Dec 2026): its sheet reads the column G1-final of data/concepts_full.csv (the floor
// light lead grey, the owner's grout; every other cell equals G1's). The column G1 stays as rendered in renders/full2/G1 (not changed).
#let K(c) = if c == "G1" { "G1-final" } else { c }
#let val(id, c) = val0(id, K(c)); #let col(id, c) = col0(id, K(c)); #let hexs(id, c) = hexs0(id, K(c)); #let qty(id, c) = qty0(id, K(c))
#let floorcol(c) = floorcol0(K(c)); #let q(id, c) = q0(id, K(c))
#let grows = csv("../data/concepts_full2_lights.csv", row-type: dictionary)
#let gl(c, t) = grows.filter(r => r.concept == c and r.type == t)
#let P1(r) = to-plan((float(r.x), float(r.y)))
#let P2(r) = to-plan((float(r.x2), float(r.y2)))

// the numbers of the second round (3d/full2_spec.py)
#let CORN-D = 0.08                                        // G1, G3: the cornice only seals the ceiling-to-wall gap
#let CEIL2 = 2.49; #let FRAME-D = 0.15; #let FRAME-W = 0.15; #let FRAME-BACK = 0.06; #let FRAME-TR = 0.07; #let COVER = 2.42; #let SLAT = 0.10
#let FRAME-H0 = CEIL2 - FRAME-D
#let LINE-H0 = 2.00; #let GLOBE = 0.15; #let PITCH = 0.35
#let TILE = ("G1": (1.20, 1.20), "G2": (1.20, 0.20), "G3": (1.20, 0.60))
#let ring(t) = off-poly(P5, open3(-POST / 2 - t, -BUILD - t))   // G2: the line t inside the frame's outer face
#let sheet-title(t, sub) = { text(15pt, weight: "bold", fill: green)[Winter majlis · the second round · #t]; linebreak(); text(7pt, fill: gray, sub); v(1pt) }
#let wood(c) = col("CO2", c)
#let top-of(c) = if c == "G2" { FRAME-H0 } else { soffit }
#let tb(b) = box(fill: white.transparentize(18%), inset: 1.5pt, radius: 1pt, text(5.2pt, fill: dark, b))

// ---------- the floor finish plan ----------
#let gplan(c) = cetz.canvas(length: 2cm, {                // 1 : 50
  import cetz.draw: *
  let (tl, tw) = TILE.at(c); let jc = luma(125); let third = c == "G2"
  line(..deck, close: true, fill: floorcol(c), stroke: none)
  let rows = calc.ceil((hE - y-row0) / tw)
  for r in range(rows + 1) { let s = clip((-2.0, y-row0 + r * tw), (BC + 2.0, y-row0 + r * tw), field); if s != none { line(..s, stroke: 0.3pt + jc) } }
  for r in range(rows) {
    let x0 = x-joint0 - (if third and calc.even(r) { tl / 3 } else { 0.0 })
    for k in range(-3, 6) { let x = x0 + k * tl; let s = clip((x, y-row0 + r * tw), (x, y-row0 + (r + 1) * tw), field); if s != none { line(..s, stroke: 0.3pt + jc) } }
  }
  for i in (1, 2, 3) { line(deck.at(i), deck.at(calc.rem(i + 1, 5)), deck-c.at(calc.rem(i + 1, 5)), deck-c.at(i), close: true, fill: floorcol(c).darken(6%), stroke: 0.4pt + dark) }
  for k in range(-2, 5) { let x = x-joint0 + k * tl; if x > deck-c.at(2).at(0) and x < deck-c.at(3).at(0) { line((x, -p-front), (x, y-row0), stroke: 0.3pt + jc) } }
  line(..deck, close: true, fill: none, stroke: 0.7pt + dark)
  for r in lay.filter(r => r.at(0) != "TV1") { line(..foot(r), close: true, fill: none, stroke: (paint: luma(120), thickness: 0.35pt, dash: "dashed")) }
  line((BC / 2, -p-front - 0.10), (BC / 2, hE - 0.55), stroke: (paint: red, thickness: 0.4pt, dash: "dash-dotted"))
  content((BC / 2 + 0.05, -p-front - 0.13), anchor: "west", text(5pt, fill: red)[axis of B–C: a tile centred on it])
  plan-shell(c)
  for W in ("E-A", "E-D") { line(on-wall(W, 0.08, BUILD + 0.006), on-wall(W, L.at(W), BUILD + 0.006), stroke: (paint: floorcol(c).darken(25%), thickness: 1pt)) }
  content((BC / 2, 0.95), tb[*#val("FL1", c)* · #raw(hexs("FL1", c)) \ matte · anti-slip R10 · 2 mm joints, epoxy grout #raw(hexs("FL3", c)) \ #val("FL2", c) \ field #f2(qty("Q_FLOOR", c)) m²])
  line((BC / 2 - 0.6, 1.62), (BC / 2 + 0.6, 1.62), stroke: 0.5pt + dark, mark: (start: ">", end: ">", scale: 0.35, fill: dark)); content((BC / 2, 1.70), text(5pt, fill: dark)[long side #f2(tl)])
  content((BC / 2 - 0.1, -p-front - 0.13), anchor: "east", text(5pt, fill: dark)[*bullnose coping #f2(COPING)* + *riser #f2(deck-h)*: the SAME tile · *NO lights*: the #tr("FL5").element.match(regex("the (\\d+) step")).captures.at(0) step lights removed, the holes filled])
  let what = if third [plank] else [tile]
  content(on-wall("E-A", 2.5, 0.20), angle: dir(sub(E, A)), text(5pt, fill: dark)[skirting #f2(SK): the floor #what])
  content(on-wall("E-D", 2.5, 0.20), angle: dir(sub(D, E)), text(5pt, fill: dark)[skirting #f2(SK): the floor #what])
})

// ---------- the reflected ceiling plan (seen from above, the same way round as the floor plan) ----------
#let grcp(c) = cetz.canvas(length: 2cm, {                 // 1 : 50
  import cetz.draw: *
  let lc = led.darken(15%)
  let cross-mark(p, s: 0.04) = { line(add(p, (-s, -s)), add(p, (s, s)), stroke: 0.5pt + dark); line(add(p, (-s, s)), add(p, (s, -s)), stroke: 0.5pt + dark) }
  line(..roof, close: true, fill: metalcol(c), stroke: 0.5pt + dark)
  line(..roof-in, close: true, fill: col("CE1", c), stroke: 0.3pt + dark)
  // the beams (0.05 every 0.60 from the axis of B–C), numbered 1-11 from the A side; G2: hidden above the closed ceiling
  for k in range(-5, 6) {
    let x = BC / 2 + k * BEAM-S; let s = clip((x, -1.0), (x, hE + 1.0), roof-in)
    if s != none {
      if c == "G2" { line(..s, stroke: (paint: luma(170), thickness: 0.3pt, dash: "dashed")) } else { line(..s, stroke: (paint: dark, thickness: 3.3pt)); line(..s, stroke: (paint: col("CE2", c), thickness: 2.5pt)) }
    }
  }
  if c != "G2" { for (p, q) in ((A, B), (B, C), (C, D)) { line(p, q, stroke: (paint: dark, thickness: 4.6pt)); line(p, q, stroke: (paint: metalcol(c), thickness: 3.8pt)) } }
  if c == "G2" {                                          // the slats (parallel to B–C) inside the frame; the frame; the strip in its trough
    let r0 = ring(0.0); let r3 = ring(FRAME-W); let rs = ring(FRAME-BACK + FRAME-TR / 2)
    line(..r0, close: true, fill: col("CE1", c), stroke: 0.4pt + dark)
    let n = calc.ceil((hE + 0.2) / SLAT)
    for r in range(n) { let y = POST / 2 + r * SLAT; let s = clip((-2.0, y), (BC + 2.0, y), r3); if s != none { line(..s, stroke: 0.2pt + luma(150)) } }
    line(..r3, close: true, fill: none, stroke: 0.4pt + dark)
    line(..rs, close: true, fill: none, stroke: 1.2pt + lc)
  }
  plan-shell(c)
  if c != "G2" {                                          // the cornice along both walls: no light in it
    for W in ("E-A", "E-D") { let Lw = L.at(W); line(on-wall(W, BUILD / 1.4, BUILD), on-wall(W, Lw, BUILD), on-wall(W, Lw, BUILD + CORN-D), on-wall(W, (BUILD + CORN-D) / 1.4, BUILD + CORN-D), close: true, fill: wallcol(c), stroke: 0.3pt + dark) }
  }
  // the lanterns (kept)
  let lr = gl(c, "the existing 3 star lanterns").first(); let lp = P1(lr)
  circle(lp, radius: 0.15, fill: none, stroke: 0.5pt + wood(c).darken(15%))
  for k in range(3) { circle(add(lp, pol(0.17, k * 120deg + 60deg)), radius: 0.06, fill: wood(c), stroke: 0.4pt + dark) }
  if c == "G1" {
    for r in gl(c, "festoon string") { line(P1(r), P2(r), stroke: 0.7pt + lc) }
    for r in gl(c, "festoon hook") { cross-mark(P1(r), s: 0.03) }
    for r in gl(c, "festoon bulb") { circle(P1(r), radius: 0.03, fill: led, stroke: 0.25pt + dark) }
    for k in range(-5, 6) {                               // per beam: its number, the bulbs and the string's length
      let n = k + 6; let rs = gl(c, "festoon string").filter(r => r.on == "beam " + str(n))
      let x = BC / 2 + k * BEAM-S
      content((x, -p-front - 0.16), text(5pt, weight: "bold", fill: dark)[#n])
      content((x, -p-front - 0.30), text(4.4pt, fill: lc.darken(25%))[#rs.map(r => r.count).join(" + ")])
      content((x, -p-front - 0.43), text(4.4pt, fill: lc.darken(25%))[#rs.map(r => r.length_m).join(" + ")])
    }
    content((-0.95, -p-front - 0.16), anchor: "east", text(5pt, fill: dark)[beam])
    content((-0.95, -p-front - 0.30), anchor: "east", text(4.4pt, fill: lc.darken(25%))[bulbs])
    content((-0.95, -p-front - 0.43), anchor: "east", text(4.4pt, fill: lc.darken(25%))[string m])
    content((BC / 2, 2.72), tb[*L1* a festoon string under each beam: bulbs every #f2(PITCH), sag 0.10 between 2 hooks (×) \ hooks 0.05 from the cornice and from the roof bar · the lowest bulb's bottom 2.29])
    content((BC / 2 - 0.85, 2.22), tb[*L3* the 3 star lanterns (kept): \ the centre beam's string stops 0.30 \ either side of their plate])
    content((BC / 2, 0.62), tb[*L2* ONE string along the top of both walls under the cornice, round the corner E: #gl(c, "festoon string").filter(r => r.circuit == "L2").map(r => r.length_m).join(" + ") m \ #gl(c, "festoon string").filter(r => r.circuit == "L2").map(r => r.count).join(" + ") bulbs · the first 0.20 from E, then every #f2(PITCH) · a clip at every socket])
    content((BC / 2 + 1.55, 0.10), tb[OPAL white roof panels (daylight) · beams warm white \ panel edges + the beam-to-wall line sealed])
  }
  if c == "G2" {
    for r in gl(c, "perimeter strip") {
      let p = P1(r); let q = P2(r); let m = mul(add(p, q), 0.5); let inw = unit(sub(G, m))
      let a = dir(sub(q, p)); let a = if a > 90deg { a - 180deg } else if a < -90deg { a + 180deg } else { a }
      content(add(m, mul(inw, if r.on.starts-with("side") { -0.52 } else { 0.22 })), angle: a, text(5pt, fill: lc.darken(25%))[*L1* strip #r.length_m m · #r.watts W])
    }
    content((BC / 2, 1.78), tb[CLOSED white slat ceiling #f2(CEIL2): \ solid panels with a slat face, slats parallel to B–C, \ module #f2(SLAT), grooves closed · beams hidden (dashed)])
    content((BC / 2 - 0.45, 0.68), tb[perimeter frame #f2(FRAME-D) deep × #f2(FRAME-W) wide (underside #f2(FRAME-H0)): \ the hidden strip in its trough faces UP; the trough closed flush by an opal cover at #f2(COVER) \ no fitting is seen · outside the frame: a plain white soffit to the fascia])
    content(add(lp, (0, 0.36)), tb[*L2* the 3 star lanterns (kept)])
    let h = (L.at("E-D") - 0.55, L.at("E-D") - 0.15, 0.30, 0.60)
    line(on-wall("E-D", h.at(0), h.at(2)), on-wall("E-D", h.at(1), h.at(2)), on-wall("E-D", h.at(1), h.at(3)), on-wall("E-D", h.at(0), h.at(3)), close: true, fill: luma(225), stroke: (paint: dark, thickness: 0.5pt, dash: "dashed"))
    content(on-wall("E-D", h.at(0) - 0.05, 1.0), tb[driver above: \ sealed hatch 0.40 × 0.30])
  }
  if c == "G3" {
    for r in gl(c, "globe pendant") {
      let p = P1(r)
      circle(p, radius: GLOBE / 2, fill: white, stroke: 0.6pt + lc.darken(20%)); cross-mark(p, s: 0.03)
      content(add(p, (0.11, 0.0)), anchor: "west", text(4.6pt, fill: dark)[*#r.id* · #r.height_above_deck_m])
    }
    for k in range(-5, 6) { content((BC / 2 + k * BEAM-S, -p-front - 0.16), text(5pt, weight: "bold", fill: dark)[#(k + 6)]) }
    content((-0.95, -p-front - 0.16), anchor: "east", text(5pt, fill: dark)[beam])
    content((BC / 2, -p-front - 0.36), text(4.8pt, fill: dark)[× = the hook point on the beam's axis · the number = the globe's bottom above the deck · none within 0.80 of the posts' line B–C (the walkway)])
    content(add(lp, (0, -0.36)), tb[*L2* the 3 star lanterns (kept)])
    content((BC / 2, 0.50), tb[*L1* 9 clear glass globe pendants dia #f2(GLOBE) on white cords, one on each of the beams 2–10, \ alternately 0.50 and 1.20 in front of the wall face (beam 6: 0.90), measured along the beam])
    content((BC / 2 + 1.55, 0.10), tb[OPAL white roof panels (daylight) · beams warm white \ panel edges + the beam-to-wall line sealed])
  }
})

// ---------- the elevation of one wall ----------
#let gelev(c, W) = cetz.canvas(length: 4cm, {             // 1 : 25
  import cetz.draw: *
  let Lw = L.at(W); let wc = wallcol(c)
  let X(s) = if W == "E-A" { Lw - s } else { s }          // E-A seen from inside: E at the right
  let xE = X(0.0); let xP = X(Lw); let sd = if W == "E-A" { -1 } else { 1 }
  let top-h = top-of(c)
  let uW = unit(sub(if W == "E-A" { A } else { D }, E)); let nW = if W == "E-A" { nA } else { nD }; let nO = if W == "E-A" { nD } else { nA }
  rect((0, 0), (Lw, FACE-H), fill: wc, stroke: none)
  content((Lw * 0.5, 1.42), text(6pt, fill: soft)[PLAIN wall: smooth exterior plaster, satin · #val("WA1", c).split(", ").last() #raw(hexs("WA1", c)) · no relief, no arch, no pattern · sealed build-up · NO light fitting on the wall])
  line((0, LINE-H0), (Lw, LINE-H0), stroke: (paint: red.lighten(30%), thickness: 0.3pt, dash: "dotted"))
  content((if W == "E-A" { 0.03 } else { Lw - 0.03 }, LINE-H0 - 0.045), anchor: if W == "E-A" { "west" } else { "east" }, text(5pt, fill: red)[2.00 · no light below this line])
  if c == "G2" {                                          // the slat ceiling and its frame: the lip hides the strip, the back of the trough is lit
    rect((0, CEIL2), (Lw, FACE-H), fill: hatch2, stroke: 0.3pt + dark)
    rect((0, COVER), (Lw, CEIL2), fill: led.lighten(72%), stroke: 0.3pt + dark)
    rect((0, FRAME-H0), (Lw, COVER), fill: metalcol(c), stroke: 0.4pt + dark)
    content((Lw * 0.5, FRAME-H0 - 0.07), text(6pt, fill: dark)[perimeter frame #f2(FRAME-D) deep (underside #f2(FRAME-H0)) · *L1 hidden strip* in its trough, facing UP at #f2(COVER) · slat ceiling #f2(CEIL2) · beams hidden above (underside #f2(FACE-H))])
  } else {
    rect((0, soffit), (Lw, FACE-H), fill: wc.darken(7%), stroke: 0.4pt + dark)
    content((Lw * 0.5, FACE-H - CORN-H / 2), text(6pt, fill: dark)[cornice #f2(CORN-H) × #f2(CORN-D) · NO light in it: it only seals the ceiling-to-wall gap · beams above (underside #f2(FACE-H))])
  }
  if c == "G1" {                                          // the wall string under the cornice
    let bs = gl(c, "festoon bulb").filter(r => r.on == W); let ss = bs.map(r => float(r.length_m)).sorted(); let bh = float(bs.first().height_above_deck_m)
    line((X(0.05), soffit - 0.01), (X(Lw), soffit - 0.01), stroke: 0.6pt + luma(120))
    for s in ss { line((X(s), soffit - 0.01), (X(s), bh + 0.02), stroke: 0.5pt + luma(120)); circle((X(s), bh), radius: 0.0225, fill: led, stroke: 0.4pt + dark) }
    content((Lw * 0.5, 2.19), text(5.8pt, fill: dark)[*L2* the wall string under the cornice: #ss.len() amber G45 bulbs 2200 K, bottoms #f2(bh - 0.035) · the strings under the beams (*L1*): bulbs' bottoms from 2.29 (ceiling plan)])
    let y0 = -0.34
    hdim(xE, X(ss.first()), y0, [#f2(ss.first())], col: led.darken(30%), size: 5.5pt)
    hdim(X(ss.first()), X(ss.last()), y0, [#(ss.len() - 1) × #f2(PITCH) = #f2(ss.last() - ss.first())], col: led.darken(30%), size: 5.5pt)
    hdim(X(ss.last()), xP, y0, [#f2(Lw - ss.last())], col: led.darken(30%), size: 5.5pt)
  }
  if c == "G3" {                                          // the pendants on this wall's side, seen in front of the wall
    for r in gl(c, "globe pendant") {
      let v = sub(P1(r), E); let s = dot(v, uW); let dn = -dot(v, nW); let dother = -dot(v, nO)
      if dn <= dother + 0.02 and s > 0.1 and s < Lw - 0.1 {
        let b = float(r.height_above_deck_m)
        line((X(s), FACE-H), (X(s), b + GLOBE + 0.05), stroke: 0.5pt + luma(110))
        rect((X(s) - 0.02, b + GLOBE - 0.005), (X(s) + 0.02, b + GLOBE + 0.055), fill: wood(c), stroke: 0.3pt + dark)
        circle((X(s), b + GLOBE / 2), radius: GLOBE / 2, fill: white.transparentize(40%), stroke: 0.5pt + dark)
        circle((X(s), b + GLOBE / 2), radius: 0.016, fill: led, stroke: none)
        content((X(s), b - 0.045), text(5pt, fill: dark)[*#r.id* #f2(b)])
      }
    }
    content((Lw * 0.55, 1.86), text(5.8pt, fill: dark)[*L1* the pendants on this side, seen in front of the wall (0.4–1.0 m off it): bottoms 2.05–2.25, white cords, cups and holders in light wood])
  }
  rect((0, 0), (Lw, SK), fill: floorcol(c), stroke: 0.4pt + dark)
  content((Lw * 0.5, SK / 2), text(5.5pt, fill: dark)[skirting #f2(SK) · the floor #if c == "G2" [plank] else [tile] · sealed to the floor and to the wall])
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
  // the feeds (and G2's driver)
  if W == "E-D" {
    if c == "G2" { content((Lw - 0.14, FACE-H + 0.08), anchor: "east", text(5.5pt, fill: dark)[driver above the slat ceiling near D · sealed hatch]) }
    let wr = num(frows.find(r => r.id == "WIRE-R").approx_position, "along")
    line((X(wr), FACE-H + 0.02), (X(wr), FACE-H - 0.06), stroke: 1pt + dark); content((X(wr), FACE-H + 0.08), text(5.5pt, fill: dark)[feed: stub WIRE-R (#f2(wr))])
    content((X(1.20), 1.76), text(5pt, fill: red)[(SKT1 removed)])
  } else {
    let wl = num(frows.find(r => r.id == "WIRE-L").approx_position, "along")
    line((X(wl), FACE-H + 0.02), (X(wl), FACE-H - 0.06), stroke: 1pt + dark); content((X(wl) - 0.05, FACE-H + 0.08), anchor: "east", text(5.5pt, fill: dark)[feed: stub WIRE-L (#f2(wl))])
  }
  hdim(xE, xP, FACE-H + 0.20, [wall #W · #f2(Lw) to the post (E → #if W == "E-A" [A] else [D] #f2(if W == "E-A" { EA } else { ED }))])
  let xv = if W == "E-A" { -0.16 } else { Lw + 0.26 }
  vdim(0, SK, xv, [#f2(SK)], side: sd); vdim(SK, top-h, xv, [#f2(top-h - SK)], side: sd); vdim(top-h, FACE-H, xv, [#f2(FACE-H - top-h)], side: sd)
  vdim(0, FACE-H, xv + 0.15 * sd, [deck → beams #f2(FACE-H)], side: sd)
})

// ---------- the colour strip ----------
#let colour-strip(c) = {
  let items = (("structure · half panels" + (if c == "G2" { " · slats · frame" } else { " · beams" }), hexs("CO1", c), none),)
  if c != "G2" { items.push(("opal roof panels", hexs("CE1", c), "sheet")) }
  items += (("walls" + (if c != "G2" { " · cornice" } else { "" }), hexs("WA1", c), none), ("floor · coping · riser · skirting", hexs("FL1", c), none), ("epoxy grout", hexs("FL3", c), if c == "G1" { "owner's" } else { "assumed" }),
            ("accent: light wood", hexs("CO2", c), "where: assumed"), ("socket plates", hexs("WA3", c), none))
  grid(columns: items.map(_ => 1fr), column-gutter: 2.5pt, ..items.map(i => swatch(i.at(0), i.at(1), note: i.at(2))))
}

// ---------- the schedule, the circuits, the runs ----------
#let gschedule(c, ids) = table(columns: (1fr, auto, auto), stroke: none, inset: (x: 2.5pt, y: 1.9pt), fill: (_, y) => if calc.even(y) { rgb("#efece4") },
  table.header(..([quantity], [], [unit]).map(t => text(6.4pt, weight: "bold", t))),
  ..ids.filter(id => qty(id, c) != 0).map(id => (cell(tr(id).element), align(right, text(6.2pt, weight: if id == "GW_TOTAL" { "bold" } else { "regular" }, q(id, c))), cell(tr(id).unit))).flatten())
#let gcircuits(c) = table(columns: (auto, 1fr), stroke: none, inset: (x: 2.5pt, y: 2pt), fill: (_, y) => if calc.even(y) { rgb("#efece4") },
  table.header(..([circuit], [what · fitting · number / length · watts · supply]).map(t => text(6.4pt, weight: "bold", t))),
  ..("L1", "L2", "L3").filter(k => val("G" + k, c) != "none").map(k => (text(6.4pt, weight: "bold", fill: led.darken(30%), k), text(5.9pt, val("G" + k, c)))).flatten())
#let runs(c) = {
  let hd(..t) = table.header(..t.pos().map(x => text(5.8pt, weight: "bold", x)))
  let tx(x) = text(5.6pt, x)
  let st = (stroke: none, inset: (x: 2.5pt, y: 1.3pt), fill: (_, y) => if calc.even(y) { rgb("#efece4") })
  if c == "G1" {
    let cap(r, k) = { let m = r.note.match(regex("hook to hook ([0-9.]+), sag ([0-9.]+)")); if m == none { [–] } else { m.captures.at(k) } }
    table(columns: (auto, 1fr, auto, auto, auto, auto), ..st, hd([string], [under], [hook to hook], [string m], [bulbs], [sag]),
      ..gl(c, "festoon string").map(r => (tx(strong(r.id)), tx(r.on.replace("cornice soffit, wall", "cornice,")), tx(cap(r, 0)), tx(r.length_m), tx(r.count), tx(cap(r, 1)))).flatten())
  } else if c == "G2" {
    table(columns: (auto, 1fr, auto, auto), ..st, hd([run], [along], [strip m], [W]),
      ..gl(c, "perimeter strip").map(r => (tx(strong(r.id)), tx(r.on), tx(r.length_m), tx(r.watts))).flatten())
  } else {
    table(columns: (auto, auto, 1fr, auto, auto), ..st, hd([pendant], [hook on], [in front of the wall face], [bottom], [cord]),
      ..gl(c, "globe pendant").map(r => (tx(strong(r.id)), tx(r.on), tx(r.note.match(regex("([0-9.]+) in front")).captures.at(0)), tx(r.height_above_deck_m), tx(r.length_m))).flatten())
  }
}

// ---------- the sheets ----------
#let full2-sheet(c, n) = {
  pagebreak(weak: true)
  set page(margin: 10mm)
  sheet-title([#c · #val0("NAME", c)], [sheet #n (page #(n + 6) of the PDF) · #if c == "G1" [#text(fill: red, weight: "bold")[APPROVED · the floor UPDATED to the final colour: light lead grey #raw(hexs("FL1", c)) (was #raw(hexs0("FL1", c))), grout #raw(hexs("FL3", c))] (the final version: sheet 19; the renders of this round keep the earlier floor) · ]ONE shared palette: structure + half panels warm white #raw(hexs("CO1", c)), walls off-white #raw(hexs("WA1", c)) plain, large light #if c == "G1" [lead grey] else [warm-grey] porcelain matte R10 with epoxy grout, skirting 0.10, the accent natural light wood #raw(hexs("CO2", c)) · owner's rules: NO light on the walls, NO low light (the step lights removed, nothing below 2.00), ALL light from ABOVE, warm 2200–2700 K, dimmable, the 3 star lanterns kept, everything solid and sealed · not changed: the structure, the half panels' geometry, layout-2, the trees, the paving · heights above the deck · data/concepts_full.csv])
  grid(columns: (1fr, 1fr), column-gutter: 8mm, align(center, gelev(c, "E-A")), align(center, gelev(c, "E-D")))
  v(-2pt)
  grid(columns: (auto, auto, 1fr), column-gutter: 3mm,
    align(center, [#gplan(c) #v(-4pt) #text(6pt, fill: soft)[floor finish plan · 1 : 50 · dashed = the furniture of layout-2 (not changed)]]),
    align(center, [#grcp(c) #v(-4pt) #text(6pt, fill: soft)[reflected ceiling plan · 1 : 50 · the same way round as the floor plan]]),
    [
      #text(7.5pt, weight: "bold", fill: green)[Lighting · the circuits (S1: #val("WA3", c).split("+ ").last().split(" (").first())]
      #v(-3pt)
      #gcircuits(c)
      #v(-4pt)
      #runs(c)
      #v(-3pt)
      #text(5.7pt, fill: dark)[*Supply:* #val("LX", c). *Ceiling:* #val("CE3", c). *Daylight:* #val("CE4", c). *Tones* (CIE L\* of the colours): #val("CO4", c).]
    ])
  v(-3pt)
  grid(columns: (1.2fr, 1fr, 1fr, 0.8fr), column-gutter: 4mm,
    [#text(7.5pt, weight: "bold", fill: green)[Colours · one shared palette] #v(-2pt) #colour-strip(c) #v(-2pt) #text(5.8pt, fill: dark)[*Accent:* #val("CO2", c). Paint only on the posts, the brackets, the fascia, the beams and the half panels.]],
    gschedule(c, ("Q_FLOOR", "Q_COPING", "Q_RISER", "Q_SKIRT", "Q_TILE", "Q_WALL", "Q_CORNICE")),
    gschedule(c, ("GQ_CEIL", "GQ_BEAMS", "GQ_FRAME", "GQ_STRIP", "GQ_FESTOON", "GQ_STRINGS", "GQ_BULBS", "GQ_PENDANTS", "GQ_HOOKS")),
    gschedule(c, ("GW_L1", "GW_L2", "GW_L3", "GW_TOTAL")))
}

#full2-sheet("G1", 16)
#full2-sheet("G2", 17)
#full2-sheet("G3", 18)
