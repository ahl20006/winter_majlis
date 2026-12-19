// final.typ · Winter majlis · the sheet "G1 FINAL" (15 Dec 2026): the FINAL version of the concept G1 "Festoon". The owner approved G1 as on
// page 22 with ONE change, the floor colour: light lead grey #B2B1AD (was #C9C6C0), grout #A5A4A0. Everything else exactly as G1.
// The four renders (renders/final/G1, blender/build_final.py) and the colour and material schedule (data/g1_final_materials.csv, written by
// 3d/final_spec.py) with the hex code and the market name of each material. The lighting and the tones: the column G1-final of
// data/concepts_full.csv. The drawings of G1 (plans, elevations, strings): sheet 16 (page 22), now with the final floor colour.
// Included at the end of existing.typ after full2.typ (sheet 19 = page 25 of output/winter_majlis_studies_archive.pdf); it also compiles alone:
// typst compile --root . studies/final.typ
#import "walls.typ": green, dark, red, soft, led
#import "full.typ": tr, val, hexs
#set page(paper: "a3", flipped: true, margin: 14mm, fill: rgb("#fbfaf6"))
#set text(font: ("Segoe UI", "Arial", "DejaVu Sans"), size: 8.5pt)
#set par(leading: 0.5em)

#let K = "G1-final"
#let mats = csv("../data/g1_final_materials.csv", row-type: dictionary)
#let m(id) = mats.find(r => r.id == id)
#let was = hexs("FL1", "G1")                              // the floor of G1 as rendered in the second round
#let shot(file, label) = block(spacing: 0pt, breakable: false, {
  image("../renders/final/G1/" + file + ".png", width: 100%)
  v(-7pt)
  text(6.6pt, fill: dark, label)
})
#let chip(hx, w: 9mm, h: 9mm) = rect(width: w, height: h, fill: rgb(hx), stroke: 0.4pt + dark)
#let big(label, hx, sub) = box(width: 100%, {
  rect(width: 100%, height: 13mm, fill: rgb(hx), stroke: 0.4pt + dark)
  v(-7pt)
  text(6.2pt, weight: "bold", fill: dark, label); linebreak(); text(6.6pt, fill: dark, raw(hx)); linebreak(); text(5.4pt, fill: soft, sub)
})
#let tx(t, s: 6pt, ..a) = text(s, ..a, t)

#pagebreak(weak: true)
#set page(margin: 10mm)
#text(15pt, weight: "bold", fill: green)[Winter majlis · G1 FINAL · Festoon]
#linebreak()
#text(7pt, fill: gray)[sheet 19 (page 25 of the PDF) · the owner approved G1 as on page 22 with ONE change: *the floor colour* · floor, coping, riser and skirting tile: light lead grey #raw(hexs("FL1", K)) (was #raw(was)), the same 120 × 120 matte R10 · grout #raw(hexs("FL3", K)), 2 mm epoxy · everything else exactly as G1: structure #raw(hexs("CO1", K)), walls #raw(hexs("WA1", K)), opal panels, the festoon strings under the beams, the wall string on its own dimmer, the star lanterns, the furniture, layout-2 · the drawings (plans, elevations, strings, sockets): sheet 16 (page 22) · data/g1_final_materials.csv · data/concepts_full.csv, the column G1-final]
#v(1pt)
#grid(columns: (236mm, 1fr), column-gutter: 5mm,
  [
    #grid(columns: (1fr, 1fr), column-gutter: 2.5mm, row-gutter: 2.5mm,
      shot("CAM4_day", [*1 · CAM4 day* · from the front, centred on the corner E]),
      shot("CAM4_night", [*2 · CAM4 night* · the same view, the sun off, all the lights on]),
      shot("CAM2_night", [*3 · CAM2 night* · from beside tree 1, looking in]),
      shot("CAM1_day", [*4 · CAM1 day* · inside, looking towards A–B and the TV]))
    #v(-2pt)
    #text(5.6pt, fill: soft)[Blender Cycles, 64 samples, 1200 × 900, denoised, AgX · the same exposures as the earlier series (day −2.4 EV, night −0.6 EV) · renders/final/G1/\*.png and sheet.png · the earlier renders are not changed (renders/full2/G1 keep the floor #raw(was))]
    #v(1pt)
    #text(7.5pt, weight: "bold", fill: green)[The palette]
    #v(-3pt)
    #grid(columns: (1.25fr, 1fr, 1fr, 1fr, 1fr, 1fr, 1fr), column-gutter: 2.5pt,
      big([floor · coping · riser · skirting], hexs("FL1", K), [light lead grey · CHANGED (was #was)]),
      big([grout], hexs("FL3", K), [2 mm epoxy · the owner's colour]),
      big([walls · cornice], hexs("WA1", K), [off-white · as G1]),
      big([all steel], hexs("CO1", K), [warm white · as G1]),
      big([opal roof panels], hexs("CE1", K), [the sheet's look · as G1]),
      big([lantern frames], hexs("CO3", K), [light wood tone · as G1]),
      big([socket plates], hexs("WA3", K), [ivory · as G1]))
    #v(-1pt)
    #text(6pt, fill: dark)[*Tones* (CIE L\* of the colours): #val("CO4", K). The floor is now clearly the darkest of the three (L\* 72; it was L\* #calc.round(float(val("CO4", "G1").match(regex("floor L\\* (\\d+)")).captures.at(0)))).]
  ],
  [
    #text(7.5pt, weight: "bold", fill: green)[Colour and material schedule]
    #v(-3pt)
    #table(columns: (10mm, 27mm, 1fr, 13mm, 17mm), stroke: none, inset: (x: 2.5pt, y: 2.6pt), align: (x, _) => if x == 4 { right } else { left },
      fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      table.header(..([], [element], [market name · finish / size], [hex], [quantity]).map(t => tx(t, s: 6.4pt, weight: "bold"))),
      ..mats.map(r => (
        chip(r.hex, w: 9mm, h: 7.5mm),
        tx([*#r.id* · #r.element], s: 6pt),
        [#tx(strong(r.market_name), s: 6pt) #linebreak() #tx([#r.finish_size], s: 5.7pt) #linebreak() #tx(r.note, s: 5.3pt, fill: soft)],
        tx(raw(r.hex), s: 6.2pt),
        tx(if r.quantity == "" [by the tiler] else [#r.quantity #r.unit.replace("m2", "m²")], s: 6pt),
      )).flatten())
    #v(-3pt)
    #text(5.7pt, fill: dark)[*Market names* = the generic trade names to ask a supplier for: no brand and no product code is chosen here; each colour is matched to its hex (or to a sample) by the supplier. The tile is ordered in ONE batch: #m("M1").note.match(regex("([0-9.]+) m2")).captures.at(0) m² with the coping, the riser, the skirting and 10 % waste.]
    #v(1pt)
    #text(7.5pt, weight: "bold", fill: green)[Lighting · exactly as G1 (S1: #val("WA3", K).split("+ ").last().split(" (").first())]
    #v(-3pt)
    #table(columns: (auto, 1fr), stroke: none, inset: (x: 2.5pt, y: 2pt), fill: (_, y) => if calc.even(y) { rgb("#efece4") },
      ..("L1", "L2", "L3").map(k => (tx(k, s: 6.4pt, weight: "bold", fill: led.darken(30%)), tx(val("G" + k, K), s: 5.8pt))).flatten())
    #v(-3pt)
    #text(5.7pt, fill: dark)[*Installed:* L1 #val("GW_L1", K).split(".").first() W + L2 #val("GW_L2", K).split(".").first() W + L3 #val("GW_L3", K).split(".").first() W = *#val("GW_TOTAL", K).split(".").first() W*, three dimmers. *Supply:* #val("LX", K). *Owner's rules kept:* no low light (nothing below 2.00, the step lights removed), all light from above, warm 2200–2700 K, dimmable.]
  ])
