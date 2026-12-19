// plain.typ · Winter majlis · the PLAIN walls, three variants that differ ONLY in the lighting (13 Dec 2026): P1 cornice wash only,
// P2 top + bottom glow (cornice 60 % + floating skirting), P3 scallops (grazer downlights in the cornice soffit + one corner downlight).
// Included at the end of existing.typ after walls.typ (the sheets 10-12 = the pages 16-18 of output/winter_majlis_studies_archive.pdf); it also compiles alone:
// typst compile --root . studies/plain.typ
// One sheet per variant: the two elevations 1 : 25 with the light fittings and the sockets, a short schedule (strip lengths / number of
// downlights, watts per circuit). Every number comes from data/walls.csv (rows P1, P2, P3, written by 3d/walls_spec.py) and
// data/measurements.csv. Heights above the DECK; 'along' = from corner E along the wall's inner face; elevations seen from inside.
#import "@preview/cetz:0.4.2"
#import "walls.typ": green, dark, red, amber, soft, led, EA, ED, deck-h, crows, crow, fl, frows, num, POST, L, BUILD, CAV, BOARD, CORN-H, CORN-D, SK-H, SK-T, FACE-H, f2, hatch, hdim, vdim
#set page(paper: "a3", flipped: true, margin: 14mm, fill: rgb("#fbfaf6"))
#set text(font: ("Segoe UI", "Arial", "DejaVu Sans"), size: 8.5pt)
#set par(leading: 0.5em)

#let PCOL = rgb("#EFE8DC")                               // smooth exterior plaster, warm light off-white, satin
#let PNAMES = ("P1": "cornice wash only", "P2": "top + bottom glow", "P3": "scallops")
#let GAP = 0.02                                          // P2: the floating skirting stands 0.02 off the face
#let G-OFF = 0.15; #let PITCH = 0.70; #let CORN-D3 = 0.20   // P3: the grazers 0.15 from the face, every 0.70; the cornice 0.20 deep
#let G-BEAM = 24deg; #let C-BEAM = 40deg
#let soffit = FACE-H - CORN-H
#let corn-d(v) = if v == "P3" { CORN-D3 } else { CORN-D }
#let grazers(W) = crow("P3", "L1").along_from_E_m.split("; ").find(t => t.starts-with(W)).slice(5).split(" / ").map(float)
#let corner-along = float(crow("P3", "L2").along_from_E_m.split(" ").at(0))
#let watts(r) = float(r.light_spec.split(" W").at(0))
#let lights(v) = crows(v).filter(r => r.id.starts-with("L"))
#let total(v) = lights(v).map(watts).sum()
#let hatch-s(v) = crow(v, "W8").along_from_E_m.split(" to ").map(float)
#let sheet-title(t, sub) = { text(16pt, weight: "bold", fill: green)[Winter majlis · the plain walls · #t]; linebreak(); text(8pt, fill: gray, sub); v(3pt) }

// the beam's edge on the wall: a downlight `off` in front of the face, shining straight down, the cone's half angle a; (dx, depth below the soffit)
#let scallop(a, off, depth, n: 24) = {
  let d0 = off / calc.tan(a)
  if d0 >= depth { () } else {
    let side = range(n + 1).map(i => { let d = d0 + (depth - d0) * i / n; (calc.sqrt(calc.max(0.0, calc.pow(d * calc.tan(a), 2) - off * off)), d) })
    side.rev().map(p => (-p.at(0), p.at(1))) + side.slice(1)
  }
}

// ---------- the elevation of one wall ----------
#let pelev(v, W) = cetz.canvas(length: 4cm, {                      // 1 : 25
  import cetz.draw: *
  let Lw = L.at(W)
  let X(s) = if W == "E-A" { Lw - s } else { s }                   // E-A seen from inside: E at the right
  let xE = X(0.0); let xP = X(Lw)
  let cl(x) = calc.max(0.0, calc.min(Lw, x))
  // the plain face, the cornice, the skirting, the post
  rect((0, 0), (Lw, FACE-H), fill: PCOL, stroke: none)
  // the light on the wall
  if v == "P3" {
    for s in grazers(W) {
      let pts = scallop(G-BEAM / 2, G-OFF, soffit - SK-H).map(p => (cl(X(s) + p.at(0)), soffit - p.at(1)))
      line(..pts, close: false, fill: led.lighten(78%), stroke: (paint: led, thickness: 0.5pt, dash: "dashed"))
    }
    let cp = scallop(C-BEAM / 2, G-OFF, soffit - SK-H).map(p => (cl(X(corner-along) + p.at(0)), soffit - p.at(1)))
    line(..cp, close: false, fill: led.lighten(62%), stroke: (paint: led.darken(10%), thickness: 0.6pt, dash: "dashed"))
  } else {
    for i in range(int(Lw / 0.35)) { let x = 0.2 + i * 0.35; line((x, soffit - 0.03), (x, soffit - 0.30), stroke: 0.5pt + led, mark: (end: ">", scale: 0.35, fill: led)) }
    if v == "P2" { for i in range(int(Lw / 0.35)) { let x = 0.2 + i * 0.35; line((x, SK-H + 0.03), (x, SK-H + 0.24), stroke: 0.5pt + led, mark: (end: ">", scale: 0.35, fill: led)) } }
  }
  content((Lw * 0.5, if v == "P3" { 1.95 } else { 1.38 }), text(6pt, fill: soft)[PLAIN: smooth exterior plaster · #raw("#EFE8DC") warm light off-white · satin · no relief, no pattern, no arch])
  rect((0, soffit), (Lw, FACE-H), fill: PCOL.darken(8%), stroke: 0.4pt + dark)
  rect((0, 0), (Lw, SK-H), fill: rgb("#E9DFCC"), stroke: 0.4pt + dark)
  if v == "P3" {
    content((Lw * 0.5, FACE-H - CORN-H / 2), text(6pt, fill: dark)[cornice 0.15 × #f2(CORN-D3) · NO strip · *L1: #grazers(W).len() grazer downlights* 3 W 24° in the soffit, #f2(G-OFF) from the face])
    for s in grazers(W) { circle((X(s), soffit), radius: 0.0175, fill: led, stroke: 0.5pt + dark) }
    circle((X(corner-along), soffit), radius: 0.03, fill: led.darken(15%), stroke: 0.5pt + dark)
    content((X(corner-along) + (if W == "E-A" { -0.33 } else { 0.33 }), soffit - 0.09), text(5.5pt, fill: dark)[*L2* corner downlight \ 6 W 40° · soft])
    content((X(grazers(W).at(2)), 1.02), box(fill: white.transparentize(25%), inset: 2pt, text(5.5pt, fill: dark)[dashed = the 24° beam on the wall (half intensity): \ the scallop's tip #f2(G-OFF / calc.tan(G-BEAM / 2)) below the soffit]))
  } else {
    line((0, soffit + 0.012), (Lw, soffit + 0.012), stroke: (paint: led, thickness: 1.2pt))
    content((Lw * 0.5, FACE-H - CORN-H / 2), text(6pt, fill: dark)[cornice 0.15 × #f2(CORN-D) · LED channel facing down at the lip · *L1 wall-wash* #f2(Lw) m#if v == "P2" [ · at 60 %]])
  }
  if v == "P2" {
    line((0, SK-H - 0.008), (Lw, SK-H - 0.008), stroke: (paint: led, thickness: 1.2pt))
    content((Lw * 0.5, SK-H / 2 - 0.01), text(6pt, fill: dark)[FLOATING skirting 0.15 · #f2(GAP) off the face · *L2 strip* #f2(Lw) m behind the top edge, shining UP · slot and ends sealed])
  } else {
    content((Lw * 0.5, SK-H / 2), text(6pt, fill: dark)[skirting 0.15 · light cream travertine porcelain, matte · sealed to the deck])
  }
  rect((xP - (if W == "E-A" { POST } else { 0 }), 0), (xP + (if W == "E-A" { 0 } else { POST }), FACE-H), fill: dark, stroke: none)
  content((xP + (if W == "E-A" { -POST / 2 } else { POST / 2 }), FACE-H + 0.08), text(6pt, fill: dark)[post #if W == "E-A" [A] else [D]])
  content((xE, FACE-H + 0.08), text(7pt, weight: "bold", fill: dark)[E])
  line((xE, -0.02), (xE, FACE-H + 0.02), stroke: 0.8pt + dark)
  rect((0, 0), (Lw, FACE-H), stroke: 0.6pt + dark, fill: none)
  // the grazers' set-out (P3)
  let y0 = -0.22
  if v == "P3" {
    let gs = grazers(W)
    hdim(xE, X(gs.at(0)), y0, [#f2(gs.at(0))], col: led.darken(30%))
    for i in range(gs.len() - 1) { hdim(X(gs.at(i)), X(gs.at(i + 1)), y0, [#f2(gs.at(i + 1) - gs.at(i))], col: led.darken(30%)) }
    hdim(X(gs.last()), xP, y0, [#f2(Lw - gs.last())], col: led.darken(30%))
    y0 = -0.36
  }
  // the power points and the switch (from data/walls.csv)
  let pts = crows(v).filter(r => (r.id.starts-with("P") or r.id == "S1") and r.wall == W)
  let k = 0
  for r in pts {
    let s = fl(r.along_from_E_m); let h = fl(r.height_above_deck_m); let w = if r.id == "S1" { 0.146 } else { 0.086 }
    rect((X(s) - w / 2, h - 0.043), (X(s) + w / 2, h + 0.043), fill: white, stroke: 0.6pt + red)
    content((X(s), h + 0.11), text(6pt, weight: "bold", fill: red)[#r.id])
    hdim(xE, X(s), y0 - 0.12 * k, [#f2(s)], col: red); vdim(0, h, X(s) + (if W == "E-A" { -0.14 } else { 0.14 }), [#f2(h)], col: red, side: if W == "E-A" { -1 } else { 1 })
    k += 1
  }
  // the driver box (E-D, in the cornice near D) and the feeds
  if W == "E-D" {
    let (h0, h1) = hatch-s(v)
    rect((X(h0), soffit + 0.01), (X(h1), FACE-H - 0.01), fill: hatch, stroke: (paint: dark, thickness: 0.5pt, dash: "dashed"))
    content((X(h1) - 0.02, FACE-H + 0.08), anchor: "east", text(5.5pt, fill: dark)[driver box · hatch #f2(h0)–#f2(h1)])
    let wr = num(frows.find(r => r.id == "WIRE-R").approx_position, "along")
    line((X(wr), FACE-H + 0.02), (X(wr), FACE-H - 0.10), stroke: 1pt + dark); content((X(wr), FACE-H + 0.15), text(5.5pt, fill: dark)[feed: existing stub WIRE-R (#f2(wr))])
    rect((X(1.20) - 0.04, 2.12 - 0.04), (X(1.20) + 0.04, 2.12 + 0.04), stroke: (paint: red, thickness: 0.5pt, dash: "dashed"), fill: none); content((X(1.20), 2.25), text(5.5pt, fill: red)[SKT1 removed])
  } else {
    let wl = num(frows.find(r => r.id == "WIRE-L").approx_position, "along")
    line((X(wl), FACE-H + 0.02), (X(wl), FACE-H - 0.10), stroke: 1pt + dark); content((X(wl), FACE-H + 0.15), text(5.5pt, fill: dark)[feed: existing stub WIRE-L (#f2(wl))])
  }
  // the overall dims
  hdim(xE, xP, FACE-H + 0.22, [wall #W · #f2(Lw) to the post (E → #if W == "E-A" [A] else [D] #f2(if W == "E-A" { EA } else { ED }))])
  let xv = if W == "E-A" { -0.18 } else { Lw + 0.28 }
  let sd = if W == "E-A" { -1 } else { 1 }
  vdim(0, SK-H, xv, [0.15], side: sd); vdim(SK-H, soffit, xv, [#f2(soffit - SK-H)], side: sd); vdim(soffit, FACE-H, xv, [0.15], side: sd)
  vdim(0, FACE-H, xv + 0.16 * sd, [deck → beams #f2(FACE-H)], side: sd)
})

// ---------- the details 1 : 5 ----------
#let detail-float = cetz.canvas(length: 20cm, {                   // P2: the floating skirting
  import cetz.draw: *
  rect((-0.10, -0.05), (0, 0.26), fill: hatch, stroke: 0.5pt + dark)
  rect((0, 0), (CAV, 0.26), fill: none, stroke: (paint: dark, thickness: 0.3pt, dash: "dotted"))
  rect((0, 0), (CAV, 0.04), fill: luma(200), stroke: 0.3pt + dark)
  rect((CAV, 0), (CAV + BOARD, 0.26), fill: luma(170), stroke: 0.4pt + dark)
  rect((CAV + BOARD, 0), (BUILD, 0.26), fill: PCOL, stroke: 0.3pt + dark)
  rect((BUILD, 0), (BUILD + GAP, SK-H - 0.012), fill: luma(140), stroke: 0.4pt + dark)                        // the aluminium carrier
  rect((BUILD + 0.004, SK-H - 0.030), (BUILD + GAP - 0.004, SK-H - 0.012), fill: white, stroke: 0.3pt + dark)  // the strip's channel
  rect((BUILD + 0.006, SK-H - 0.028), (BUILD + GAP - 0.006, SK-H - 0.024), fill: led, stroke: none)            // the strip, facing up
  rect((BUILD, SK-H - 0.012), (BUILD + GAP, SK-H - 0.004), fill: rgb("#f6ecd2"), stroke: 0.4pt + dark)         // the opal diffuser in the top lip
  rect((BUILD + GAP, 0), (BUILD + GAP + SK-T, SK-H), fill: rgb("#E9DFCC"), stroke: 0.5pt + dark)               // the tile
  rect((0, -0.05), (0.36, 0), fill: rgb("#d9b68c"), stroke: 0.4pt + dark)
  for (x, y) in ((BUILD + 0.002, SK-H - 0.004), (BUILD + GAP - 0.002, SK-H - 0.004), (BUILD + GAP + SK-T + 0.004, 0.004)) { circle((x, y), radius: 0.005, fill: red, stroke: none) }
  for i in range(3) { line((BUILD + 0.004 + i * 0.006, SK-H + 0.01), (BUILD + 0.002 + i * 0.004, SK-H + 0.09), stroke: 0.5pt + led, mark: (end: ">", scale: 0.35, fill: led)) }
  content((0.20, 0.245), anchor: "west", text(5.5pt, fill: dark)[the plain face: board + skim, satin paint])
  content((0.20, 0.205), anchor: "west", text(5.5pt, fill: led.darken(25%))[L2: the wash UP the wall base])
  content((0.20, SK-H - 0.008), anchor: "west", text(5.5pt, fill: red)[● opal diffuser FLUSH in the top lip, sealed both sides: \ the 0.02 slot is closed (it lifts out for the strip)])
  content((0.20, 0.085), anchor: "west", text(5.5pt, fill: dark)[porcelain 12 mm on a continuous aluminium carrier; \ the LED strip in its channel, facing up])
  content((0.20, 0.03), anchor: "west", text(5.5pt, fill: red)[● end caps at the posts A and D, the corner E mitred: sealed \ ● PU sealant to the deck])
  content((0.24, -0.025), anchor: "west", text(6pt, fill: dark)[the deck])
  hdim(BUILD, BUILD + GAP, -0.075, [0.02], k: 0.2); hdim(0, BUILD + GAP + SK-T, -0.11, [0.097], k: 0.2); vdim(0, SK-H, BUILD + GAP + SK-T + 0.035, [0.15], k: 0.2)
})

#let detail-grazer = cetz.canvas(length: 20cm, {                  // P3: the cornice with a grazer
  import cetz.draw: *
  let y0 = soffit
  rect((-0.10, y0 - 0.16), (0, FACE-H + 0.03), fill: hatch, stroke: 0.5pt + dark)
  rect((0, y0 - 0.16), (CAV, y0), fill: none, stroke: (paint: dark, thickness: 0.3pt, dash: "dotted"))
  rect((CAV, y0 - 0.16), (CAV + BOARD, y0), fill: luma(170), stroke: 0.4pt + dark)
  rect((CAV + BOARD, y0 - 0.16), (BUILD, y0), fill: PCOL, stroke: 0.3pt + dark)
  rect((0, y0), (BUILD + CORN-D3, FACE-H), fill: PCOL.darken(8%), stroke: 0.6pt + dark)
  rect((BUILD + CORN-D, y0), (BUILD + CORN-D, FACE-H), stroke: (paint: dark, thickness: 0.3pt, dash: "dashed"))
  rect((BUILD + G-OFF - 0.0175, y0), (BUILD + G-OFF + 0.0175, y0 + 0.06), fill: luma(120), stroke: 0.4pt + dark)
  rect((BUILD + G-OFF - 0.011, y0 - 0.002), (BUILD + G-OFF + 0.011, y0 + 0.004), fill: led, stroke: none)
  line((BUILD + G-OFF, y0), (BUILD + G-OFF - 0.16 * calc.tan(G-BEAM / 2), y0 - 0.16), stroke: (paint: led, thickness: 0.6pt, dash: "dashed"))
  line((BUILD + G-OFF, y0), (BUILD + G-OFF + 0.16 * calc.tan(G-BEAM / 2), y0 - 0.16), stroke: (paint: led, thickness: 0.6pt, dash: "dashed"))
  line((BUILD + G-OFF, y0), (BUILD + G-OFF, y0 - 0.16), stroke: (paint: led, thickness: 0.4pt, dash: "dotted"))
  rect((-0.10, FACE-H), (0.30, FACE-H + 0.03), fill: rgb("#5a3a22"), stroke: none)
  circle((BUILD + 0.004, y0 + 0.004), radius: 0.005, fill: red, stroke: none)
  circle((BUILD + G-OFF + 0.0175, y0), radius: 0.004, fill: red, stroke: none)
  content((0.12, FACE-H + 0.015), anchor: "west", text(6pt, fill: white)[beams])
  content((0.27, y0 + 0.10), anchor: "west", text(5.5pt, fill: dark)[cornice 0.15 × #f2(CORN-D3) in P3 (dashed: the 0.12 of P1 / P2)])
  content((0.27, y0 + 0.04), anchor: "west", text(5.5pt, fill: dark)[mini downlight 3 W 24° IP65, recessed, dia 0.035 \ the cut-out sealed round the trim])
  content((0.27, y0 - 0.04), anchor: "west", text(5.5pt, fill: led.darken(25%))[the 24° beam meets the face #f2(G-OFF / calc.tan(G-BEAM / 2)) below the soffit])
  content((0.27, y0 - 0.10), anchor: "west", text(5.5pt, fill: red)[● PU sealant: the cavity closed at the top])
  hdim(BUILD, BUILD + G-OFF, y0 - 0.19, [0.15], k: 0.2); hdim(BUILD, BUILD + CORN-D3, y0 - 0.225, [0.20], k: 0.2); vdim(y0, FACE-H, BUILD + CORN-D3 + 0.03, [0.15], k: 0.2)
})

// ---------- the short schedule ----------
#let circuits-table(v) = table(columns: (auto, 2.2fr, 2.6fr, auto, auto), stroke: none, inset: 2.6pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
  table.header(..([circuit], [what], [fitting], [length / number], [load · driver · dimmer]).map(t => text(7pt, weight: "bold", t))),
  ..lights(v).map(r => (text(6.5pt, weight: "bold", r.id), text(6.5pt, r.element), text(6.5pt, r.material), text(6.5pt)[#r.qty #r.unit], text(6.5pt, r.light_spec))).flatten(),
  text(6.5pt, weight: "bold")[total], text(6.5pt)[installed, all circuits at 100 %], [], [], text(6.5pt, weight: "bold")[#calc.round(total(v), digits: 1) W])

#let points-table(v) = table(columns: (auto, 1fr, auto, auto, auto), stroke: none, inset: 2.4pt, fill: (_, y) => if calc.even(y) { rgb("#efece4") },
  table.header(..([id], [socket / switch], [wall], [from E], [height]).map(t => text(7pt, weight: "bold", t))),
  ..crows(v).filter(r => r.id.starts-with("P") or r.id == "S1").map(r => (text(6.5pt, weight: "bold", fill: red, r.id), text(6.5pt, r.element), text(6.5pt, r.wall), text(6.5pt, r.along_from_E_m), text(6.5pt, r.height_above_deck_m))).flatten())

// ---------- the sheets ----------
#let plain-sheet(pv, n) = {
  pagebreak(weak: true)
  sheet-title([#pv · #PNAMES.at(pv) · elevations 1 : 25], [sheet #n (page #(n + 6) of the PDF) · walls E–A and E–D seen from inside the seating · PLAIN walls: no relief, no pattern, no arch, no wood · P1, P2 and P3 differ ONLY in the lighting · the same build-up as the wall concepts (steel frame + cement board, every edge sealed, cables inside: sheets 7.1 / 7.2) · all light 2700 K, CRI ≥ 90, IP65, warm only · heights above the deck · data/walls.csv])
  grid(columns: (1fr, 1fr), column-gutter: 10mm, align(center, pelev(pv, "E-A")), align(center, pelev(pv, "E-D")))
  v(3pt)
  grid(columns: (1.5fr, 0.95fr, if pv == "P1" { 0.9fr } else { 1.3fr }), column-gutter: 7mm,
    [
      #text(8pt, weight: "bold", fill: green)[Lighting · the circuits (each on its own dimmer on S1)]
      #v(1pt)
      #circuits-table(pv)
      #v(2pt)
      #text(6.5pt, fill: dark)[
        #if pv == "P1" [*P1:* the cornice strip alone washes both walls from the top; nothing else on the walls. The lanterns (L3) and the step lights (L4) are the existing ones.]
        #if pv == "P2" [*P2:* the cornice wash set to 60 % (#calc.round(watts(crow(pv, "L1")) * 0.6, digits: 1) W of #watts(crow(pv, "L1")) W) + the skirting's strip washing UP the wall base: in use #calc.round(total(pv) - watts(crow(pv, "L1")) * 0.4, digits: 1) W. The skirting strip 4.8 W/m is ASSUMED (half the cornice strip).]
        #if pv == "P3" [*P3:* *#crow(pv, "L1").qty grazers* (#grazers("E-A").len() on E–A + #grazers("E-D").len() on E–D): the first #f2(PITCH) from E, then every #f2(PITCH), the last #f2(L.at("E-A") - grazers("E-A").last()) / #f2(L.at("E-D") - grazers("E-D").last()) from the posts A / D. *1 corner downlight* #f2(corner-along) from E on the corner's bisector, #f2(G-OFF) from both faces. The cornice is #f2(CORN-D3) deep in P3 only: a downlight #f2(G-OFF) from the face does not fit the 0.12 cornice.]
      ]
    ],
    [
      #text(8pt, weight: "bold", fill: green)[Power · sockets and switch]
      #v(1pt)
      #points-table(pv)
      #v(2pt)
      #text(6.5pt, fill: dark)[P2 / P3 back at 2.06 from E (no arch). IP44 flush plates with flip covers. Sockets P1–P4 / heater P5 (16 A) / lighting on separate MCBs, all on a 30 mA RCD. SKT1 removed.]
    ],
    [
      #if pv == "P2" [#align(center, detail-float) #v(1pt) #align(center, text(6.5pt, fill: soft)[the floating skirting · 1 : 5 · red dots = sealing points])]
      #if pv == "P3" [#align(center, detail-grazer) #v(1pt) #align(center, text(6.5pt, fill: soft)[the cornice with a grazer · 1 : 5])]
      #if pv == "P1" [#text(6.5pt, fill: dark)[*Finish (P1, P2, P3):* smooth exterior plaster (the skim on the cement board), exterior acrylic #raw("#EFE8DC") warm light off-white, matte with a very soft sheen (satin), no texture. A smooth plain wall under grazing light shows every wave and joint: a level-5 skim, checked with a raking lamp before paint. \ *Skirting:* 0.15 light cream travertine porcelain, matte. *Cornice:* 0.15 × 0.12 under the beams with the L1 channel at its lip: the detail on sheet 7.1. \ *Inspect the crack (CRACK1) and the damp base before works.* The loose bin at 3.72 from E is to be moved (P5).]]
    ])
}

#plain-sheet("P1", 10)
#plain-sheet("P2", 11)
#plain-sheet("P3", 12)
