// implementation.typ · Winter majlis · THE CONTRACTOR'S DOCUMENT for the approved design G1-final (tag g1-final), 19 Dec 2026.
// Arabic first, right to left, A4. Clean: no study history, no options, no other concept. The owner's problems come FIRST.
//   1 the owner's problems · 2 problems, causes, fixes · 3 the approved design (cover) · 4 the four renders + the colours · 5 floor plan 1:50 ·
//   6 wall elevations 1:25 · 7 ceiling / roof plan 1:50 · 8 work sequence · 9 the contractor's rules · 10-11 the purchase list (landscape) ·
//   12 the electrical schedule.
// Build from the repo root (the Arabic font is in fonts/):
//   python 3d/impl_spec.py && typst compile --root . --font-path fonts studies/implementation.typ output/G1_final_implementation.pdf
// Data: data/G1_purchase_list.csv, data/G1_electrical.csv and data/g1_final_impl.csv (3d/impl_spec.py), the column G1-final of
// data/concepts_full.csv (3d/final_spec.py), data/concepts_full2_lights.csv (the festoon), data/walls.csv (the sockets: the plain-walls rows),
// data/layout_2.csv, data/measurements.csv, data/site_features.csv. The geometry helpers are those of the study sheets (studies/walls.typ, studies/full.typ).
// The renders are reused (renders/final/G1); the wall paint #E3DFD8 is one shade darker than in the pictures (not re-rendered).
// Heights above the DECK unless said otherwise; 'from E' = along the wall's inner face from the corner E. No new design decision is taken here;
// the flashing, the gutter, the downpipe, the deck light line and the sub-board are the owner's fixes (brief of 19 Dec 2026).
#import "@preview/cetz:0.4.2"
#import "walls.typ": EA, ED, BC, AB, CD, deck-h, depth, crows, fl, frows, num, POST, L, BUILD, FACE-H, f2, add, sub, mul, dot, len, unit, perp, pol, dir, B, C, E, A, D, G, nA, nD, wt, Eout, on-wall, to-plan, p-front, hE
#import "full.typ": tr, val, hexs, lay, fsize, SK, CORN-H, COPING, BEAM-S, soffit, off-poly, clip, P5, open3, deck, deck-c, field, roof, roof-in, y-row0, x-joint0, foot, uA, uD

#let K = "G1-final"
#let DATE = "19 ديسمبر 2026"
#let green = rgb("#2f6b4f")
#let dark = rgb("#33403b")
#let red = rgb("#b5452f")
#let blue = rgb("#2b5f9e")
#let soft = luma(95)
#let led = rgb("#e0a030")
#let AR = ((name: "Segoe UI", covers: regex("[\u{0021}-\u{007E}×²°·–±≈≥≤→]")), "Noto Naskh Arabic", "Segoe UI")

#set document(title: "الجلسة الشتوية - التصميم النهائي G1 - مستند التنفيذ", author: ())
#set text(font: AR, lang: "ar", dir: rtl, size: 10pt, fill: dark, top-edge: 0.80em, bottom-edge: -0.24em)
#set par(leading: 0.62em, spacing: 1.0em)
#let lr(b) = box(text(dir: ltr, b))                      // numbers with a sign between them and codes keep their order inside Arabic
#show regex("#[0-9A-Fa-f]{6}"): m => lr(m)
#show regex("\d[\d.]*\s?[×–:/]\s?\d[\d.]*(\s?[×–]\s?\d[\d.]*)?"): m => lr(m)
#set page(paper: "a4", margin: (x: 12mm, top: 17mm, bottom: 13mm),
  header: context { if counter(page).get().first() > 1 { grid(columns: (1fr, auto), text(8pt, fill: soft)[الجلسة الشتوية · التصميم النهائي G1 · مستند التنفيذ للمقاول], text(8pt, fill: soft, DATE)); v(-7pt); line(length: 100%, stroke: 0.4pt + luma(185)) } },
  footer: context { if counter(page).get().first() > 1 { align(center, text(8pt, fill: soft)[صفحة #counter(page).get().first() من #counter(page).final().first()]) } })

// ---------- the data ----------
#let facts = csv("../data/g1_final_impl.csv", row-type: dictionary)
#let fact(k) = float(facts.find(r => r.key == k).value)
#let buy = csv("../data/G1_purchase_list.csv", row-type: dictionary)
#let elec = csv("../data/G1_electrical.csv", row-type: dictionary)
#let grows = csv("../data/concepts_full2_lights.csv", row-type: dictionary)
#let gl(t) = grows.filter(r => r.concept == "G1" and r.type == t)
#let P1(r) = to-plan((float(r.x), float(r.y)))
#let P2(r) = to-plan((float(r.x2), float(r.y2)))
#let floorc = rgb(hexs("FL1", K)); #let groutc = rgb(hexs("FL3", K)); #let wallc = rgb(hexs("WA1", K)); #let steelc = rgb(hexs("CO1", K))
#let opalc = rgb(hexs("CE1", K)); #let woodc = rgb(hexs("CO3", K)); #let platec = rgb(hexs("WA3", K))
#let points = crows("P2").filter(r => r.id in ("P1", "P2", "P3", "P4", "P5", "S1"))
#let PNAME = ("P1": [فيش مزدوج + لوحة HDMI/بيانات (التلفزيون)], "P2": [فيش مع USB (شحن)], "P3": [فيش مع USB (شحن)], "P4": [فيش مفرد], "P5": [فيش الدفاية 16 أمبير، خط مستقل], "S1": [مفتاح ديمر 3 خطوط (L1 · L2 · L3)])
#let FNAME = ("SOFA2": [كنبة], "CHAIR1": [كرسي], "TABLE": [طاولة], "TVTABLE": [طاولة TV], "TV": [TV])
#let PITCH = fact("pitch"); #let CORN-D = fact("cornice_d")
#let TREE1 = to-plan((fact("tree1_x"), fact("tree1_y")))
#let uAB = unit(sub(B, A)); #let nAB = (uAB.at(1), -uAB.at(0))            // the outward normal of the side A–B
#let DP = add(B, mul(nAB, 0.10))                                            // the downpipe: on the post B's outer face (side A–B)
#let FLASH = ("E-A": fact("flash_ea"), "E-D": fact("flash_ed"))

// ---------- small parts ----------
#let title(t, sub) = { pagebreak(weak: true); text(17pt, weight: "bold", fill: green, t); linebreak(); text(8.5pt, fill: soft, sub); v(2pt) }
#let chip(hx, w: 9mm, h: 5.5mm) = box(baseline: 1.2mm, rect(width: w, height: h, fill: rgb(hx), stroke: 0.4pt + dark))
#let cap(b) = text(8pt, fill: soft, b)
#let th(t) = text(8.5pt, weight: "bold", fill: white, t)
#let zebra(hd: green) = (_, y) => if y == 0 { hd } else if calc.even(y) { rgb("#f1efe9") }
#let norm(a) = if a > 90deg { a - 180deg } else if a <= -90deg { a + 180deg } else { a }
#let dnum(v) = text(6.6pt, fill: dark, f2(v))
#let f3(v) = str(calc.round(v, digits: 3))
#let f0(v) = str(int(calc.round(v)))
#let f1(v) = str(calc.round(v, digits: 1))
// an aligned dimension between two points, offset square to them
#let adim(p, q, off, body, col: dark, ext: 0.0) = {
  import cetz.draw: *
  let u = unit(sub(q, p)); let n = perp(u); let s = if off < 0 { -1 } else { 1 }
  let p1 = add(p, mul(n, off)); let q1 = add(q, mul(n, off))
  for (a, b) in ((p, p1), (q, q1)) { line(add(a, mul(n, s * ext)), add(b, mul(n, s * 0.05)), stroke: 0.25pt + col) }
  line(p1, q1, stroke: 0.4pt + col)
  for x in (p1, q1) { line(add(x, mul(add(u, n), -0.04)), add(x, mul(add(u, n), 0.04)), stroke: 0.7pt + col) }
  let a = norm(dir(u)); let up = (-calc.sin(a), calc.cos(a)); let k = if dot(up, mul(n, s)) >= 0 { 1 } else { -1 }
  content(add(mul(add(p1, q1), 0.5), mul(up, k * 0.085)), angle: a, text(6.6pt, fill: col, body))
}
#let tag(p, n, col: red) = {                              // a numbered callout
  import cetz.draw: *
  circle(p, radius: 0.085, fill: white, stroke: 0.5pt + col); content(p, text(6pt, weight: "bold", fill: col, str(n)))
}
#let cross-mark(p, s: 0.035) = { import cetz.draw: *; line(add(p, (-s, -s)), add(p, (s, s)), stroke: 0.5pt + dark); line(add(p, (-s, s)), add(p, (s, -s)), stroke: 0.5pt + dark) }
#let shell(wall: true) = {                                // the walls, the new face, the half panels, the posts, the letters
  import cetz.draw: *
  let A2 = add(E, mul(uA, EA + 0.33)); let D2 = add(E, mul(uD, ED + 0.33))
  line(E, A2, add(A2, mul(nA, wt)), Eout, close: true, fill: luma(135), stroke: none)
  line(E, D2, add(D2, mul(nD, wt)), Eout, close: true, fill: luma(135), stroke: none)
  if wall { for W in ("E-A", "E-D") { line(on-wall(W, 0, 0), on-wall(W, L.at(W), 0), on-wall(W, L.at(W), BUILD), on-wall(W, 0, BUILD), close: true, fill: wallc, stroke: 0.3pt + dark) } }
  for (p, q) in ((A, B), (C, D)) { line(p, q, stroke: (paint: dark, thickness: 2.4pt)); line(p, q, stroke: (paint: steelc, thickness: 1.6pt)) }
  for p in (add(A, mul(nA, -POST / 2)), B, C, add(D, mul(nD, -POST / 2))) { rect(add(p, (-0.05, -0.05)), add(p, (0.05, 0.05)), fill: steelc, stroke: 0.6pt + dark) }
  content(add(Eout, mul(unit(sub(Eout, G)), 0.17)), text(9pt, weight: "bold", fill: dark)[E])
  for (n, p, k) in (("A", A, 0.30), ("B", B, 0.30), ("C", C, 0.30), ("D", D, 0.30)) { content(add(p, mul(unit(sub(p, G)), k)), text(9pt, weight: "bold", fill: dark)[#n]) }
}
#let gutter-downpipe(label: true) = {                     // the gutter on the front edge (falling to B), the downpipe on post B, the run to tree 1
  import cetz.draw: *
  let g0 = add(roof.at(2), (0, -0.05)); let g1 = add(roof.at(3), (0, -0.05))
  line(g1, g0, stroke: (paint: blue, thickness: 1.6pt))
  for k in (0.25, 0.5, 0.75) { let p = add(g1, mul(sub(g0, g1), k)); line(add(p, (0.14, -0.10)), add(p, (-0.02, -0.10)), stroke: 0.6pt + blue, mark: (end: ">", scale: 0.35, fill: blue)) }
  circle(DP, radius: 0.045, fill: white, stroke: 0.9pt + blue)
  line(add(g0, (0, 0)), DP, stroke: (paint: blue, thickness: 0.8pt))
  let e = add(TREE1, mul(unit(sub(DP, TREE1)), 0.50))
  line(add(B, mul(nAB, p-front)), e, stroke: (paint: blue, thickness: 0.8pt, dash: "dashed"))
  circle(TREE1, radius: 0.50, fill: none, stroke: (paint: luma(120), thickness: 0.4pt, dash: "dotted"))
  circle(TREE1, radius: 0.12, fill: luma(200), stroke: 0.4pt + luma(120))
  content(add(TREE1, (0, -0.62)), text(6.5pt, fill: soft)[شجرة 1 (الحوض)])
  if label { content(add(mul(add(g0, g1), 0.5), (0, -0.22)), text(6.8pt, fill: blue)[مزراب على كامل الحافة الأمامية · ميل #f0(fact("gutter_fall")) مم/م نحو B]) }
}

// =====================================================================================================================
// 1 · the owner's problems (nothing before this page)
// =====================================================================================================================
#page(header: none, footer: none)[
  #v(10mm)
  #text(21pt, weight: "bold", fill: red)[المشاكل الحالية التي يعاني منها المالك - يجب حلها أولاً]
  #v(6mm)
  #let prob(n, t) = (table.cell(fill: red, align: center + horizon, text(15pt, weight: "bold", fill: white, str(n))), table.cell(align: horizon, text(13.5pt, t)))
  #table(columns: (13mm, 1fr), stroke: (x, y) => (bottom: 0.5pt + luma(200)), inset: (x: 8pt, y: 9pt),
    ..prob(1, [فتحة بين السقف والجدارين: تدخل منها الشمس والغبار والحشرات والمطر، ولا يمكن الجلوس وقت المطر.]),
    ..prob(2, [ماء المطر ينزل من حافة السقف الأمامية على الدكة.]),
    ..prob(3, [لمبات واجهة الإطار الحديد خربت من أول مطر، والماء دخل الحديد والكهرباء (خطر).]),
    ..prob(4, [لمبات الدرجة خربت من ثاني يوم.]),
    ..prob(5, [البلاط الحالي يجمع الغبار بشكل كبير.]),
    ..prob(6, [الكهرباء سيئة: سلك واحد، وأسلاك معلقة ومكشوفة، وأفياش غير مناسبة.]),
    ..prob(7, [شرخ في الجدار ورطوبة في أسفله.]),
  )
  #v(8mm)
  #block(width: 100%, inset: (x: 10pt, y: 9pt), radius: 2pt, fill: rgb("#fbeeea"), stroke: 0.6pt + red)[
    #text(14pt, weight: "bold")[كل هذه المشاكل سببها دخول الماء وسوء التنفيذ. لن تُستلم الأعمال إلا بعد اختبار الماء وأول مطر.]
  ]
  #v(1fr)
  #align(center, text(8.5pt, fill: soft)[الجلسة الشتوية · التصميم النهائي G1 · مستند التنفيذ للمقاول · #DATE · صفحة 1 من #context counter(page).final().first()])
]

// =====================================================================================================================
// 2 · problems, causes and the required fixes
// =====================================================================================================================
#title[المشاكل وأسبابها والحلول المطلوبة][كل حل في هذا الجدول ملزم للمقاول · التفاصيل في المخططات وخطوات العمل وقائمة المشتريات]
#set text(8.8pt)
#set par(leading: 0.55em)
#let fx(k, p, c, s) = (table.cell(fill: green, align: center + horizon, text(11pt, weight: "bold", fill: white, k)), table.cell(align: horizon, text(weight: "bold", p)), c, s)
#table(columns: (7mm, 30mm, 44mm, 1fr), stroke: (x, y) => (bottom: 0.4pt + luma(200)), inset: (x: 5pt, y: 4.2pt), fill: zebra(),
  table.header(th[], th[المشكلة], th[السبب], th[الحل المطلوب]),
  ..fx[أ][فتحة بين السقف والجدارين (على الجدارين)][إطار السقف بُني ملاصقاً للجدارين ولم يُحكَم أبداً.][*فلاشينج معدني* (ألومنيوم أو مجلفن) يدخل في *مجرى (Reglet)* مقطوع في الجدار فوق خط السقف ويسقط فوق حافة اللوح، ويُحكَم بمادة *بولي يوريثان خارجية*؛ ومن الداخل *الكورنيش* يغلق الخط من الأسفل. ميل السقف *بعيداً عن الجدارين* نحو الحافة الأمامية.],
  ..fx[ب][ماء المطر من الحافة الأمامية على الدكة][لا يوجد مزراب على الحافة.][*مزراب على كامل الحافة الأمامية* بميل نحو *اليسار* (جهة A–B، نحو شجرة 1)؛ *نازل* على العمود B المجاور لشجرة 1، يُدهن بلون الحديد، يصب في حوض الشجرة على *حصى / حجر رشّ*؛ *شبك أوراق* على المزراب (الصنوبر يسقط إبره).],
  ..fx[ج][ألواح السقف ومثبتاتها][تراكبات وبراغٍ غير محكمة.][فحص *كل تراكب وكل برغي*؛ ألواح *بولي كربونيت أوبال* جديدة مثبتة ببراغٍ *بحلقات إحكام*، مع *أغطية طرفية* وحواف محكمة.],
  ..fx[د][لمبات واجهة الإطار الحديد خربت من أول مطر][دخل الماء اللمبات وصندوق الحديد المجوف (صدأ حول كل فتحة). *خطر: ماء + كهرباء + حديد.*][*تُزال كلها*، تُسد الفتحات (صفيحة ملحومة أو سدادة محكمة)، معالجة الصدأ، *ثقوب تصريف صغيرة* أسفل القطاعات المجوفة، إعادة الدهان. *لا يُعاد تركيبها.*],
  ..fx[هـ][لمبات الدرجة في قائمة الدكة خربت][دخول الماء.][تُزال وتُملأ فتحاتها بالبلاط الجديد. بدلها *خط إنارة واحد متصل*: نيون فلكس سيليكون *24 فولت IP67/IP68، 2200 كلفن*، في *بروفيل ألومنيوم تحت أنف الكوبنج* يغسل القائمة بالضوء؛ تركيب *بالكبس* ليُستبدل دون تكسير البلاط؛ *المحول فوق الأرض* في صندوق IP66 محكم يمكن الوصول إليه؛ على *مؤقت / حساس ضوئي*.],
  ..fx[و][البلاط يجمع الغبار][سطح بنقشة خشب بارزة، ألواح ضيقة قطرية = فواصل كثيرة بعضها مفتوح.][بورسلان *120×120 أملس نصف مطفي* رمادي رصاصي فاتح #hexs("FL1", K) مع *ترويبة إيبوكسي*؛ فوق البلاط القديم *فقط إن كان سليماً غير مطبّل* (يُفحص بالطرق)، وإلا يُزال.],
  ..fx[ز][الكهرباء][كيبل تغذية واحد، أسلاك سائبة متدلية من فتحة السقف، فيش واحد مرتفع.][*يُنزع كل شيء ويُعاد التأسيس*: التغذية إلى *لوحة فرعية خارجية* صغيرة للجلسة بقاطع تسرب *30 مللي أمبير* ودوائر مستقلة (إنارة / أفياش / دفاية)؛ *كل كيبل داخل ماسورة* في فراغ الجدار الجديد والكورنيش؛ *لا شيء سائب أو معلق*.],
  ..fx[ح][شرخ في الجدار ورطوبة في أسفله][يحدده المختص؛ الرطوبة صاعدة من القاعدة.][*فحص الشرخ من مختص قبل الأعمال* وتنفيذ ما يوصي به؛ *معالجة الرطوبة* قبل تركيب وجه الجدار الجديد.],
)
#v(2mm)
#block(width: 100%, inset: (x: 8pt, y: 6pt), radius: 2pt, fill: rgb("#f6efe2"), stroke: 0.5pt + led.darken(15%))[
  #text(9.5pt, weight: "bold")[اختبار الماء شرط للاستمرار:] بعد أعمال السقف (الفلاشينج والمزراب والألواح) يُرش السقف بخرطوم ماء ويُراقب الداخل: *ولا نقطة واحدة داخل الجلسة*. لا تبدأ أعمال الجدران والأرضية قبل نجاح الاختبار (الخطوة 6 في صفحة 8).
]
#set text(10pt)
#set par(leading: 0.62em)

// =====================================================================================================================
// 3 · the approved design (the cover)
// =====================================================================================================================
#pagebreak(weak: true)
#v(2mm)
#align(center)[
  #text(26pt, weight: "bold", fill: green)[الجلسة الشتوية - التصميم النهائي G1]
  #v(-3mm)
  #text(13pt)[التصميم المعتمد · مستند التنفيذ للمقاول · المخططات، خطوات العمل، قائمة المشتريات]
  #v(1mm)
  #image("../renders/final/G1/CAM4_night.png", width: 100%)
  #v(-1mm)
  #text(13pt, weight: "bold")[#DATE]
]
#v(2mm)
#grid(columns: (1fr, 1fr), column-gutter: 8mm,
  [
    #text(11pt, weight: "bold", fill: green)[محتويات المستند]
    #v(-1mm)
    #table(columns: (auto, 1fr), stroke: none, inset: (x: 3pt, y: 2.6pt),
      [1], [المشاكل الحالية التي يعاني منها المالك],
      [2], [المشاكل وأسبابها والحلول المطلوبة],
      [3–4], [التصميم المعتمد وصوره والألوان],
      [5], [مسقط الأرضية 1:50، خطة التبليط، المزراب],
      [6], [واجهتا الجدارين E–A و E–D بمقياس 1:25],
      [7], [مسقط السقف 1:50: الفلاشينج، المزراب، حبال الإنارة],
      [8], [خطوات العمل بالترتيب],
      [9], [قواعد ملزمة للمقاول],
      [10–11], [قائمة المشتريات والكميات],
      [12], [جدول الكهرباء])
  ],
  [
    #text(11pt, weight: "bold", fill: green)[قبل البدء]
    #v(-1mm)
    #set text(9.3pt)
    - المقاسات بالمتر، والارتفاعات من سطح الدكة (المنصة المرتفعة #f2(deck-h) م عن البلاط الخارجي) إلا ما ذُكر غير ذلك.
    - الأحرف E و A و B و C و D هي أركان الجلسة: E الزاوية الخلفية بين الجدارين، والأعمدة الحديدية عند A و B و C و D.
    - عبارة «من E» تعني المسافة على وجه الجدار من الزاوية E.
    - هيكل الحديد والأثاث والأشجار والبلاط الخارجي تبقى كما هي؛ الحديد يُدهن فقط.
    - كل ما كُتب عنده «يُقاس في الموقع» يُقاس قبل الشراء.
    - الإنارة الخارجية كلها 24 فولت (قاعدة المالك).
  ])

// =====================================================================================================================
// 4 · the four renders + the colours
// =====================================================================================================================
#let shot(file, label) = block(spacing: 0pt, breakable: false, { image("../renders/final/G1/" + file + ".png", width: 100%); v(-6.5pt); text(8.5pt, label) })
#title[صور التصميم المعتمد][أربع لقطات من النموذج ثلاثي الأبعاد · التصميم G1 «حبال الإنارة» بأرضية رمادي رصاصي فاتح]
#grid(columns: (1fr, 1fr), column-gutter: 3mm, row-gutter: 3mm,
  shot("CAM4_day", [*1* · من الأمام نهاراً، باتجاه الزاوية E]),
  shot("CAM4_night", [*2* · المنظر نفسه ليلاً والإنارة كلها مضاءة]),
  shot("CAM2_night", [*3* · ليلاً من جهة الشجرة، باتجاه الداخل]),
  shot("CAM1_day", [*4* · من الداخل نهاراً، باتجاه الضلع A–B والتلفزيون]))
#v(0.5mm)
#block(width: 100%, inset: (x: 8pt, y: 5pt), radius: 2pt, fill: rgb("#f6efe2"), stroke: 0.5pt + led.darken(15%))[
  #chip(hexs("WA1", K)) #h(4pt) #text(10.5pt, weight: "bold")[لون الجدار المعتمد #hexs("WA1", K) أغمق بدرجة من الصور] #h(1fr) #text(8pt, fill: soft)[كل لون يُطابَق على الكود السداسي في محل الدهانات ويُعتمد على عينة]
]
#v(0.5mm)
#text(11pt, weight: "bold", fill: green)[الألوان المعتمدة]
#v(-1.5mm)
#set text(9pt)
#table(columns: (12mm, 1fr, 21mm, 1.42fr), stroke: none, inset: (x: 4pt, y: 2.6pt), align: horizon, fill: zebra(),
  table.header(th[], th[العنصر], th[كود اللون], th[اللون والتشطيب]),
  chip(hexs("FL1", K)), [أرضية الدكة، الكوبنج، القائمة، النعلة], [#hexs("FL1", K)], [بورسلان رمادي رصاصي فاتح 120×120، سطح أملس نصف مطفي، مانع للانزلاق R10],
  chip(hexs("FL3", K)), [ترويبة البلاط], [#hexs("FL3", K)], [ترويبة إيبوكسي رمادية، فواصل 2 مم],
  chip(hexs("WA1", K)), [الجداران والكورنيش], [#hexs("WA1", K)], [دهان خارجي أكريليك *مطفي*، أوف وايت دافئ، سطح أملس بدون نقشة],
  chip(hexs("CO1", K)), [كل الحديد (أعمدة، جسور، زخارف، إطار السقف، البانوهان، المزراب والنازل)], [#hexs("CO1", K)], [دهان حديد خارجي نصف لمعة، أبيض دافئ],
  chip(hexs("CE1", K)), [ألواح السقف], [#hexs("CE1", K)], [بولي كربونيت أوبال (أبيض حليبي نصف شفاف) · الكود تقريبي],
  chip(hexs("CO3", K)), [إطارات الفوانيس الثلاثة], [#hexs("CO3", K)], [دهان حديد نصف لمعة بلون خشب طبيعي فاتح],
  chip(hexs("WA3", K)), [أغطية الأفياش والمفتاح], [#hexs("WA3", K)], [عاجي، IP44 بغطاء قلاب],
  chip("#FFC27B"), [لمبات الحبال وخط إنارة الدكة], [#lr[2200 K]], [ليد فتيلة G45 بزجاج عنبري 24 فولت · نيون فلكس 24 فولت، ضوء دافئ، قابلة للتعتيم])

#set text(10pt)
// =====================================================================================================================
// 5 · the floor plan
// =====================================================================================================================
#let fplan = cetz.canvas(length: 2cm, {                   // 1 : 50
  import cetz.draw: *
  let jc = floorc.darken(38%); let T = 1.20
  line(..deck, close: true, fill: floorc, stroke: none)
  let rows = calc.ceil((hE - y-row0) / T)
  for r in range(rows + 1) { let s = clip((-2.0, y-row0 + r * T), (BC + 2.0, y-row0 + r * T), field); if s != none { line(..s, stroke: 0.4pt + jc) } }
  for r in range(rows) { for k in range(-3, 6) { let x = x-joint0 + k * T; let s = clip((x, y-row0 + r * T), (x, y-row0 + (r + 1) * T), field); if s != none { line(..s, stroke: 0.4pt + jc) } } }
  for i in (1, 2, 3) { line(deck.at(i), deck.at(calc.rem(i + 1, 5)), deck-c.at(calc.rem(i + 1, 5)), deck-c.at(i), close: true, fill: floorc.darken(9%), stroke: 0.4pt + dark) }
  for k in range(-2, 5) { let x = x-joint0 + k * T; if x > deck-c.at(2).at(0) and x < deck-c.at(3).at(0) { line((x, -p-front), (x, y-row0), stroke: 0.4pt + jc) } }
  line(..deck, close: true, fill: none, stroke: 0.9pt + dark)
  // the deck light line under the coping's nose (the three open sides)
  line(deck.at(1), deck.at(2), deck.at(3), deck.at(4), stroke: (paint: led, thickness: 1.0pt, dash: "dashed"))
  // the furniture of layout-2 and the TV
  for r in lay.filter(r => r.at(0) != "TV1") {
    let f = foot(r); let c = mul(add(add(f.at(0), f.at(1)), add(f.at(2), f.at(3))), 0.25)
    line(..f, close: true, fill: white.transparentize(35%), stroke: 0.45pt + dark)
    content(c, text(5.6pt, fill: dark, FNAME.at(r.at(1))))
  }
  let tvf = foot(lay.find(r => r.at(0) == "TT1"))        // the TV stands on its table (sizes to measure)
  // the axis of B-C and the start line
  line((BC / 2, -p-front - 0.10), (BC / 2, hE - 0.45), stroke: (paint: red, thickness: 0.5pt, dash: "dash-dotted"))
  line(deck-c.at(2), deck-c.at(3), stroke: (paint: red, thickness: 1.1pt))
  line((BC / 2 + 1.5, y-row0 + 0.04), (BC / 2 + 1.5, y-row0 + 0.42), stroke: 0.7pt + red, mark: (end: ">", scale: 0.4, fill: red))
  shell()
  for W in ("E-A", "E-D") { line(on-wall(W, 0.08, BUILD + 0.012), on-wall(W, L.at(W), BUILD + 0.012), stroke: (paint: floorc.darken(30%), thickness: 1.2pt)) }
  gutter-downpipe(label: false)
  // the dimensions
  adim(E, A, -(wt + 0.22), dnum(EA), ext: wt); adim(D, E, -(wt + 0.22), dnum(ED), ext: wt)
  adim(A, B, -0.50, dnum(AB), ext: 0.26); adim(C, D, -0.50, dnum(CD), ext: 0.26)
  adim(B, C, -(p-front + 0.62), dnum(BC), ext: p-front + 0.06)
  adim(deck.at(2), deck.at(3), -0.90, [حافة الدكة والمزراب #f2(len(sub(deck.at(3), deck.at(2))))], ext: 0.04)
  adim((x-joint0, -p-front), (BC / 2, -p-front), -0.30, dnum(0.60), col: red, ext: 0.03); adim((BC / 2, -p-front), (x-joint0 + T, -p-front), -0.30, dnum(0.60), col: red, ext: 0.03)
  adim((x-joint0 + T, -p-front), (x-joint0 + 2 * T, -p-front), -0.30, dnum(T), col: red, ext: 0.03)
  let xr = D.at(0) + 0.95
  adim((xr, -p-front), (xr, hE), 0.0, [من الزاوية E إلى حافة الدكة: #f2(depth)])
  line((E.at(0), hE), (xr + 0.06, hE), stroke: (paint: dark, thickness: 0.25pt, dash: "dotted")); line((deck.at(3).at(0), -p-front), (xr + 0.06, -p-front), stroke: (paint: dark, thickness: 0.25pt, dash: "dotted"))
  // the callouts
  tag(on-wall("E-A", 2.9, -wt / 2), 1); tag(on-wall("E-D", 1.45, 0.30), 2); tag(add(B, (0.0, 0.24)), 3); tag(mul(add(C, D), 0.5), 4)
  tag((BC / 2 - 1.75, -p-front + COPING / 2), 5); tag((BC / 2 + 1.5, y-row0 + 0.55), 6); tag((BC / 2, 0.55), 7)
  let tvc = mul(add(add(tvf.at(0), tvf.at(1)), add(tvf.at(2), tvf.at(3))), 0.25); line(tvc, add(tvc, (0.50, -0.34)), stroke: 0.4pt + red); tag(add(tvc, (0.50, -0.34)), 8); tag(on-wall("E-A", 3.25, 0.26), 9)
  tag((BC / 2 + 0.9, -p-front - 0.22), 10, col: blue); tag(add(DP, (-0.22, -0.12)), 11, col: blue); tag(add(deck.at(4), (0.22, 0.30)), 12, col: led.darken(20%))
})
#title[مسقط الأرضية · مقياس 1:50][الجدران، الأعمدة، حدود الدكة، الكوبنج، خطة تبليط البورسلان 120×120، توزيع الأثاث، المزراب والنازل · المقاسات بالمتر]
#align(center, fplan)
#v(-2mm)
#set text(9.3pt)
#grid(columns: (1.12fr, 1fr), column-gutter: 6mm,
  [
    #table(columns: (9mm, 1fr), stroke: none, inset: (x: 4pt, y: 2.9pt), fill: zebra(),
      table.header(th[رقم], th[البيان]),
      [1], [الجدار القائم (بلوك) يبقى كما هو؛ الشرخ والرطوبة يُعالجان ثم يبقيان خلف الوجه الجديد],
      [2], [وجه الجدار الجديد: هيكل مجلفن 50 مم + لوح أسمنتي 12 مم + معجون 3 مم = #f3(fact("buildup")) م أمام الجدار القديم],
      [3], [الأعمدة الحديدية الأربعة عند A و B و C و D (تُدهن فقط)],
      [4], [بانوه حديد نصف ارتفاع على الضلعين A–B و C–D (يُدهن فقط)],
      [5], [كوبنج بحرف بلنوز بعرض #f2(COPING) م من نفس البلاط على الأضلاع المفتوحة الثلاثة، وتحته القائمة بارتفاع #f2(deck-h) م],
      [6], [*خط بداية التبليط* (الخط الأحمر): الحافة الداخلية للكوبنج على الضلع B–C، والصفوف ترجع نحو الزاوية E],
      [7], [محور الضلع B–C: بلاطة كاملة متمركزة عليه، فالفواصل على بعد 0.60 م من المحور ثم كل 1.20 م],
      [8], [مكان التلفزيون على طاولته عند الضلع A–B (الفيش P1 خلفه)],
      [9], [نعلة بارتفاع #f2(SK) م من نفس البلاط على طول الجدارين],
      table.cell(fill: blue.lighten(80%))[10], table.cell(fill: blue.lighten(80%))[*المزراب* على كامل حافة السقف الأمامية (#f2(fact("gutter_m")) م) بميل #f0(fact("gutter_fall")) مم/م نحو B، مع شبك أوراق الشجر],
      table.cell(fill: blue.lighten(80%))[11], table.cell(fill: blue.lighten(80%))[*النازل* ⌀ 80 مم على الوجه الخارجي للعمود B، ثم فوق الكوبنج ونزولاً على القائمة، ثم على الأرض نحو #f1(fact("downpipe_ground")) م (يُقاس) إلى حوض شجرة 1 على حصى وحجر رشّ],
      table.cell(fill: led.lighten(75%))[12], table.cell(fill: led.lighten(75%))[*خط إنارة الدكة* (الخط المتقطع): نيون فلكس 24 فولت في بروفيل تحت أنف الكوبنج على الأضلاع الثلاثة، #f2(fact("neon_m")) م، يبدأ عند D])
  ],
  [
    #text(10.5pt, weight: "bold", fill: green)[خطة التبليط]
    #v(-1mm)
    - بلاط 120×120 بفواصل مستقيمة متقابلة، عرض الفاصل 2 مم، ترويبة إيبوكسي.
    - القص يكون عند الجدارين وعند الضلعين الجانبيين فقط.
    - مساحة الأرضية داخل الكوبنج #f2(float(val("Q_FLOOR", K))) م².
    - فوق البلاط القديم فقط إن كان سليماً غير مطبّل، وإلا يُزال.
    - لا توجد أي لمبة داخل القائمة أو حافة الدكة: خط الإنارة في بروفيل تحت أنف الكوبنج.
    #v(1mm)
    #text(10.5pt, weight: "bold", fill: green)[الأثاث (كما هو، التوزيع المعتمد)]
    #v(-1mm)
    - كنبتان بمقعدين (طول 1.20 م وعمق 0.67 م)، ظهرهما على الجدارين.
    - أربعة كراسي (عرض 0.65 م وعمق 0.67 م)، أحدها في الزاوية E.
    - طاولتان (طول 0.94 م وعرض 0.50 م) أمام الكنبتين.
    - مقاس التلفزيون وطاولته يُقاس في الموقع.
  ])
#set text(10pt)

// =====================================================================================================================
// 6 · the wall elevations
// =====================================================================================================================
#let elev(W) = cetz.canvas(length: 4cm, {                 // 1 : 25
  import cetz.draw: *
  let Lw = L.at(W)
  let X(s) = if W == "E-A" { Lw - s } else { s }          // seen from inside: on E-A the corner E is at the right
  let xE = X(0.0); let xP = X(Lw); let sd = if W == "E-A" { -1 } else { 1 }
  rect((0, 0), (Lw, FACE-H), fill: wallc, stroke: none)
  rect((0, soffit), (Lw, FACE-H), fill: wallc.darken(7%), stroke: 0.4pt + dark)
  content((X(Lw * 0.58), FACE-H - CORN-H / 2), text(7pt)[كورنيش: ارتفاع #f2(CORN-H) وبروز #f2(CORN-D) · بدون إنارة · يغلق خط التقاء السقف بالجدار من الأسفل])
  // the wall string under the cornice
  let bs = gl("festoon bulb").filter(r => r.on == W); let ss = bs.map(r => float(r.length_m)).sorted(); let bh = float(bs.first().height_above_deck_m)
  line((X(0.05), soffit - 0.01), (X(Lw), soffit - 0.01), stroke: 0.6pt + luma(120))
  for s in ss { line((X(s), soffit - 0.01), (X(s), bh + 0.02), stroke: 0.5pt + luma(120)); circle((X(s), bh), radius: 0.0225, fill: led, stroke: 0.4pt + dark) }
  content((X(Lw * 0.60), 2.19), text(7pt)[حبل الإنارة L2 تحت الكورنيش (24 فولت): #ss.len() لمبة · الأولى على #f2(ss.first()) م من E ثم كل #f2(PITCH) م])
  content((X(Lw * 0.60), 1.93), text(7.5pt, fill: soft)[جدار أملس: معجون خارجي + دهان أكريليك مطفي #hexs("WA1", K) · بدون نقشة])
  rect((0, 0), (Lw, SK), fill: floorc, stroke: 0.4pt + dark)
  content((Lw * 0.5, SK / 2), text(6.5pt)[نعلة #f2(SK) م من بلاط الأرضية · محكمة مع الأرضية والجدار])
  rect((xP - (if W == "E-A" { POST } else { 0 }), 0), (xP + (if W == "E-A" { 0 } else { POST }), FACE-H), fill: steelc, stroke: 0.5pt + dark)
  content((xP + (if W == "E-A" { -POST / 2 } else { POST / 2 }), FACE-H + 0.07), text(7.5pt, weight: "bold")[#if W == "E-A" [A] else [D]])
  content((xE + sd * 0.07, FACE-H + 0.06), text(8.5pt, weight: "bold")[E])
  line((xE, -0.02), (xE, FACE-H + 0.02), stroke: 0.9pt + dark)
  rect((0, 0), (Lw, FACE-H), stroke: 0.7pt + dark, fill: none)
  // the sub-board's enclosure (E-D only)
  if W == "E-D" {
    let a = fact("db_along"); let w = fact("db_w"); let b = fact("db_bottom"); let t = fact("db_top")
    rect((a - w / 2, b), (a + w / 2, t), fill: luma(228), stroke: 0.8pt + blue)
    content((a, (b + t) / 2 + 0.10), text(6.5pt, weight: "bold", fill: blue)[DB1]); content((a, (b + t) / 2 + 0.01), text(5.8pt, fill: blue)[لوحة فرعية + محولات]); content((a, (b + t) / 2 - 0.07), text(5.8pt, fill: blue)[IP66 · #f2(w) × #f2(t - b)]); content((a, (b + t) / 2 - 0.15), text(5.8pt, fill: blue)[محورها #f2(a) من E])
    adim((a + w / 2 + 0.06, 0), (a + w / 2 + 0.06, b), 0.0, text(fill: blue, f2(b)), col: blue)
  }
  // the finished heights (inside the plain field)
  let xv = X(0.725); let xt = X(1.075)
  adim((xv, 0), (xv, SK), 0.0, dnum(SK)); adim((xv, SK), (xv, soffit), 0.0, dnum(soffit - SK)); adim((xv, soffit), (xv, FACE-H), 0.0, dnum(CORN-H))
  adim((xt, 0), (xt, FACE-H), 0.0, [من الدكة إلى أسفل الجسور #f2(FACE-H)])
  // the existing feed stub at the top
  let wr = num(frows.find(r => r.id == (if W == "E-A" { "WIRE-L" } else { "WIRE-R" })).approx_position, "along")
  line((X(wr), FACE-H + 0.03), (X(wr), FACE-H - 0.025), stroke: 1.3pt + red)
  content((X(wr) + sd * 0.06, FACE-H + 0.07), anchor: if sd == 1 { "west" } else { "east" }, text(6.8pt, fill: red)[طرف التغذية الحالي · #f2(wr) من E (تقريبي) · علبة IP66])
  // the sockets and the switch: one running dimension from E
  let pts = points.filter(r => r.wall == W)
  line((xE, -0.11), (xP, -0.11), stroke: 0.45pt + red)
  line((xE, -0.07), (xE, -0.15), stroke: 0.7pt + red)
  for r in pts {
    let s = fl(r.along_from_E_m); let h = fl(r.height_above_deck_m); let w = if r.id == "S1" { 0.146 } else { 0.086 }
    rect((X(s) - w / 2, h - 0.043), (X(s) + w / 2, h + 0.043), fill: platec, stroke: 0.8pt + red)
    content((X(s) + (if r.id == "S1" { -sd * 0.17 } else { 0 }), h + 0.10), text(7.5pt, weight: "bold", fill: red)[#r.id])
    line((X(s), h - 0.043), (X(s), -0.15), stroke: (paint: red, thickness: 0.35pt, dash: "dotted"))
    adim((X(s) + sd * 0.10, 0), (X(s) + sd * 0.10, h), 0.0, text(fill: red, f2(h)), col: red)
    content((X(s) + (if r.id == "S1" { sd * 0.075 } else if r.id == "P5" { -sd * 0.075 } else { 0 }), -0.19), text(7pt, weight: "bold", fill: red)[#f2(s)])
  }
  content((xE - sd * 0.03, -0.19), anchor: if W == "E-A" { "west" } else { "east" }, text(6.8pt, fill: red)[من E])
  adim((xE, FACE-H), (xP, FACE-H), if W == "E-A" { -0.15 } else { 0.15 }, text(8pt)[*#if W == "E-A" [الجدار E–A (الأيسر) · الزاوية E على اليمين] else [الجدار E–D (الأيمن) · الزاوية E على اليسار]* · وجه الجدار حتى العمود #f2(Lw) · من E إلى محور العمود #f2(if W == "E-A" { EA } else { ED })], ext: 0.11)
  // the points' table, inside the plain field
  content((X(if W == "E-A" { 2.95 } else { 2.55 }), 1.22), box(fill: white.transparentize(10%), stroke: 0.4pt + luma(170), inset: 0pt,
    table(columns: (auto, auto, auto, auto), stroke: none, inset: (x: 4pt, y: 2.6pt), fill: (_, y) => if y == 0 { red.lighten(82%) },
      ..([النقطة], [النوع], [من E], [الارتفاع]).map(t => text(7pt, weight: "bold", t)),
      ..pts.map(r => (text(7pt, weight: "bold", fill: red, r.id), text(7pt, PNAME.at(r.id)), text(7pt, f2(fl(r.along_from_E_m))), text(7pt, f2(fl(r.height_above_deck_m))))).flatten())))
})
#title[واجهتا الجدارين · مقياس 1:25][من داخل الجلسة · الارتفاعات من سطح الدكة · كل فيش والمفتاح ببعده عن E وارتفاعه · أغطية IP44 بغطاء قلاب · مكان DB1 مقترح · الفلاشينج: صفحة 7]
#align(center, elev("E-A"))
#align(center, elev("E-D"))

// =====================================================================================================================
// 7 · the ceiling / roof plan
// =====================================================================================================================
#let cplan = cetz.canvas(length: 2cm, {                   // 1 : 50, seen from above, the same way round as the floor plan
  import cetz.draw: *
  let lc = led.darken(15%)
  line(..roof, close: true, fill: steelc, stroke: 0.6pt + dark)
  line(..roof-in, close: true, fill: opalc, stroke: 0.3pt + dark)
  for k in range(-5, 6) { let x = BC / 2 + k * BEAM-S; let s = clip((x, -1.0), (x, hE + 1.0), roof-in); if s != none { line(..s, stroke: (paint: dark, thickness: 3.6pt)); line(..s, stroke: (paint: steelc, thickness: 2.8pt)) } }
  for (p, q) in ((A, B), (B, C), (C, D)) { line(p, q, stroke: (paint: dark, thickness: 4.8pt)); line(p, q, stroke: (paint: steelc, thickness: 4.0pt)) }
  shell(wall: false)
  for W in ("E-A", "E-D") { let Lw = L.at(W); line(on-wall(W, BUILD / 1.4, BUILD), on-wall(W, Lw, BUILD), on-wall(W, Lw, BUILD + CORN-D), on-wall(W, (BUILD + CORN-D) / 1.4, BUILD + CORN-D), close: true, fill: wallc, stroke: 0.3pt + dark) }
  // the flashing over both walls (in the wall, above the roof line)
  for W in ("E-A", "E-D") { line(on-wall(W, 0.04, -wt / 2), on-wall(W, FLASH.at(W) - 0.12, -wt / 2), stroke: (paint: blue, thickness: 2.0pt, dash: "dashed")) }
  // the gutter, the downpipe
  gutter-downpipe(label: false)
  // the lanterns
  let lr = gl("the existing 3 star lanterns").first(); let lp = P1(lr)
  circle(lp, radius: 0.15, fill: none, stroke: 0.6pt + woodc.darken(20%))
  for k in range(3) { circle(add(lp, pol(0.17, k * 120deg + 60deg)), radius: 0.06, fill: woodc, stroke: 0.4pt + dark) }
  // the strings, the hooks, the bulbs
  for r in gl("festoon string") { line(P1(r), P2(r), stroke: 0.8pt + lc) }
  for r in gl("festoon hook") { cross-mark(P1(r)) }
  for r in gl("festoon bulb") { circle(P1(r), radius: 0.032, fill: led, stroke: 0.25pt + dark) }
  for k in range(-5, 6) { content((BC / 2 + k * BEAM-S, -p-front - 0.30), text(7.5pt, weight: "bold", fill: dark)[#(k + 6)]) }
  adim((BC / 2, -p-front - 0.42), (BC / 2 + BEAM-S, -p-front - 0.42), -0.16, dnum(BEAM-S)); adim((BC / 2 + BEAM-S, -p-front - 0.42), (BC / 2 + 2 * BEAM-S, -p-front - 0.42), -0.16, dnum(BEAM-S))
  line((BC / 2, -p-front - 0.64), (BC / 2, hE - 0.30), stroke: (paint: red, thickness: 0.4pt, dash: "dash-dotted"))
  // the lanterns' place from the two walls
  let la = fact("lantern_along_ED"); let lo = fact("lantern_off_ED"); let foot-d = add(E, mul(uD, la))
  line(foot-d, lp, stroke: (paint: red, thickness: 0.4pt, dash: "dotted"))
  tag(add(lp, (0.36, 0.10)), 3); tag((BC / 2 - 1.5, 1.25), 1); tag(on-wall("E-D", 2.6, 0.34), 2); tag((BC / 2 + 2.05, 0.50), 4); tag(on-wall("E-A", 3.2, -0.36), 5); tag((BC / 2 - 1.55, -p-front + 0.03), 6)
  tag(on-wall("E-A", 1.6, -wt / 2 - 0.26), 7, col: blue); tag(on-wall("E-D", 1.3, -wt / 2 - 0.26), 7, col: blue); tag((BC / 2 + 1.3, -p-front - 0.22), 8, col: blue); tag(add(DP, (-0.24, -0.12)), 9, col: blue); tag((BC / 2 - 1.0, -p-front - 0.22), 10, col: blue)
})
#title[مسقط السقف · مقياس 1:50][منظور من أعلى وبنفس اتجاه مسقط الأرضية · الجسور، ألواح الأوبال، خطا الفلاشينج، المزراب واتجاه ميله، النازل، حبال الإنارة بأطوالها وعدد لمباتها، نقاط التعليق، مكان الفوانيس]
#align(center, cplan)
#v(-3mm)
#align(center, cap[الأرقام 1–11 تحت الرسم = أرقام الجسور من جهة A · الجسور كل #f2(BEAM-S) م من محور الضلع B–C (الخط الأحمر) · × = خطاف · ● = لمبة · الأزرق المتقطع على الجدارين = الفلاشينج · الأزرق على الحافة = المزراب])
#v(-1mm)
#set text(8.6pt)
#grid(columns: (1fr, 1.02fr), column-gutter: 5mm,
  [
    #table(columns: (8mm, 1fr), stroke: none, inset: (x: 3.5pt, y: 2.6pt), fill: zebra(),
      table.header(th[رقم], th[البيان]),
      [1], [*L1* · حبل فيستون تحت كل جسر، يُعلَّق بخطافين: الأول على #f2(fact("hook_in")) م من الكورنيش والثاني على #f2(fact("hook_in")) م من إطار السقف، بارتخاء #f2(fact("sag")) م في الوسط، لمبة كل #f2(PITCH) م],
      [2], [*L2* · حبل واحد تحت الكورنيش على طول الجدارين ويلف عند الزاوية E، مشبك عند كل دواية (بدون ارتخاء)، أول لمبة على #f2(fact("wall_first_bulb")) م من E],
      [3], [*L3* · الفوانيس الثلاثة تبقى في مكانها (نحو #f2(fact("lantern_along_ED")) م من E على امتداد الجدار E–D و #f2(fact("lantern_off_ED")) م عن وجهه): تُدهن إطاراتها، لمبات 24 فولت، على المفتاح S1؛ حبل الجسر 6 يتوقف 0.30 م قبل قاعدتها وبعدها],
      [4], [ألواح بولي كربونيت أوبال بدل الألواح الصفراء على كامل السقف (#f2(fact("roof_area")) م²)، ببراغٍ بحلقات إحكام وأغطية طرفية، وكل تراكب محكم؛ الميل بعيداً عن الجدارين نحو الحافة الأمامية],
      [5], [الكورنيش (ارتفاع #f2(CORN-H) م وبروز #f2(CORN-D) م) على طول الجدارين: يسد خط التقاء الجسور بالجدار من الأسفل، والتغذية 24 فولت داخله],
      [6], [إطار السقف والجسور: دهان فقط #hexs("CO1", K)، بعد إزالة لمبات الواجهة وسد فتحاتها ومعالجة الصدأ],
      table.cell(fill: blue.lighten(80%))[7], table.cell(fill: blue.lighten(80%))[*الفلاشينج* فوق خط السقف على الجدارين: صاج مثني يدخل في مجرى مقطوع في الجدار ويسقط 10 سم فوق اللوح، محكم بالبولي يوريثان · #f2(FLASH.at("E-A")) م فوق E–A + #f2(FLASH.at("E-D")) م فوق E–D],
      table.cell(fill: blue.lighten(80%))[8], table.cell(fill: blue.lighten(80%))[*المزراب* على كامل الحافة الأمامية (#f2(fact("gutter_m")) م)، أعلاه نحو #f2(fact("gutter_h")) م عن البلاط الخارجي، بميل #f0(fact("gutter_fall")) مم/م نحو B، حوامل كل 0.50 م، شبك أوراق على طوله],
      table.cell(fill: blue.lighten(80%))[9], table.cell(fill: blue.lighten(80%))[*النازل* ⌀ 80 مم عند B: إزاحة بكوعين من المخرج إلى العمود، نزولاً على العمود إلى الدكة، كوع فوق الكوبنج ونزولاً على القائمة، حذاء على الأرض وماسورة إلى حوض شجرة 1],
      table.cell(fill: blue.lighten(80%))[10], table.cell(fill: blue.lighten(80%))[*لمبات الواجهة تُزال كلها* وتُسد فتحاتها (صفيحة ملحومة أو سدادة محكمة)؛ *ثقوب تصريف* ⌀ 6 مم أسفل كل قطاع مجوف من الإطار؛ لا تُركَّب أي لمبة في وجه الحديد])
  ],
  [
    #let capn(r, k) = { let m = r.note.match(regex("hook to hook ([0-9.]+), sag ([0-9.]+)")); if m == none { [–] } else { m.captures.at(k) } }
    #let where(r) = if r.on.starts-with("beam") { [الجسر #r.on.split(" ").last()] } else { [الكورنيش · #r.on.split(" ").last().replace("-", "–")] }
    #table(columns: (auto, 1fr, auto, auto, auto, auto), stroke: none, inset: (x: 3.5pt, y: 2.7pt), align: (x, _) => if x > 1 { center } else { start }, fill: zebra(),
      table.header(th[الحبل], th[الموضع], th[بين الخطافين], th[طول الكيبل], th[اللمبات], th[الارتخاء]),
      ..gl("festoon string").map(r => (text(8.2pt, weight: "bold", r.id), text(8.2pt, where(r)), text(8.2pt, capn(r, 0)), text(8.2pt, weight: "bold", r.length_m), text(8.2pt, weight: "bold", r.count), text(8.2pt, capn(r, 1)))).flatten(),
      table.cell(colspan: 3, text(8.2pt, weight: "bold")[المجموع: #f0(fact("n_strings")) حبلاً]), text(8.2pt, weight: "bold", f2(fact("festoon_m"))), text(8.2pt, weight: "bold", f0(fact("n_bulbs"))), [])
    #cap[الأطوال بالمتر · W-A و W-D جزءا حبل الجدارين الواحد · أطراف التغذية غير محسوبة · اللمبات 24 فولت E27 عنبرية 2200 كلفن]
    #v(0.5mm)
    - أسفل أوطى لمبة على ارتفاع #f2(fact("lowest_bulb")) م من الدكة.
    - كل دائرة على محول 24 فولت قابل للتعتيم وديمر مستقل في S1: الجسور (L1) #f0(fact("w_l1")) واط، الجدارين (L2) #f0(fact("w_l2")) واط، الفوانيس (L3) #f0(fact("w_l3")) واط؛ وخط الدكة (L4) #f0(fact("w_l4")) واط على المؤقت.
    - كل حبل ينتهي بوصلة محكمة IP67 عند الكورنيش.
  ])
#set text(10pt)

// =====================================================================================================================
// 8 · the work sequence
// =====================================================================================================================
#title[خطوات العمل بالترتيب][تُنفَّذ بهذا الترتيب · لا يبدأ أي عمل في الجدار قبل فحص الشرخ (الخطوة 2) · لا تبدأ الجدران والأرضية قبل نجاح اختبار الماء (الخطوة 6)]
#let step(n, t, b) = (
  table.cell(fill: green, align: center + horizon, text(13pt, weight: "bold", fill: white, str(n))),
  [#text(10.2pt, weight: "bold", t) #linebreak() #text(9pt, b)],
)
#let phase(t) = (table.cell(colspan: 2, fill: rgb("#e6efe9"), inset: (x: 6pt, y: 2.5pt), text(9.5pt, weight: "bold", fill: green, t)),)
#set par(leading: 0.58em)
#table(columns: (10mm, 1fr), stroke: (x, y) => (bottom: 0.4pt + luma(200)), inset: (x: 6pt, y: 3.0pt),
  ..phase[قبل الأعمال],
  ..step(1, [فصل لمبات الواجهة الآن], [تُفصل تغذية لمبات واجهة الإطار الحديد من القاطع فوراً وتبقى مفصولة (ماء داخل الحديد والكهرباء).]),
  ..step(2, [فحص شرخ الجدار من مختص], [شرخ متدرج في الجدار E–A يبدأ قرب الزاوية E من الأعلى وينزل نحو الأرضية (نحو 3 م). يفحصه مختص إنشائي ويُنفَّذ ما يوصي به قبل أي عمل في الجدار.]),
  ..step(3, [اعتماد العينات وعروض الأسعار], [عينة البلاط (أملس نصف مطفي #hexs("FL1", K))، عينة دهان الجدار (مطفي #hexs("WA1", K))، عينة دهان الحديد (نصف لمعة #hexs("CO1", K)) تُعتمد من المالك، وتُقدَّم عروض الأسعار على قائمة المشتريات (صفحتا 10–11).]),
  ..phase[الأعمال],
  ..step(4, [النزع], [تُزال لمبات الواجهة ولمبات الدرج (#f0(fact("steplights")) في المخطط، تُعدّ في الموقع) وكل الكيبلات القديمة والسائبة والفيش المرتفع على الجدار E–D. يبقى طرفا التغذية أعلى الجدارين داخل علبتين IP66 لحين التمديد الجديد.]),
  ..step(5, [السقف], [الفلاشينج في مجرى مقطوع في الجدارين فوق خط السقف محكم بالبولي يوريثان؛ المزراب على الحافة الأمامية بميل نحو B والنازل على العمود B إلى حوض شجرة 1؛ ألواح الأوبال ببراغٍ بحلقات إحكام وأغطية طرفية؛ سد فتحات لمبات الواجهة؛ ثقوب التصريف أسفل القطاعات المجوفة؛ معالجة الصدأ بمحوّل الصدأ ثم الأساس.]),
  ..step(6, [اختبار الماء], [يُرش السقف بخرطوم ماء (الجدارين، التراكبات، الحافة الأمامية) لمدة كافية: *ولا نقطة واحدة داخل الجلسة*، والمزراب يصرف كله إلى حوض الشجرة. *لا يُستكمل العمل قبل نجاح الاختبار.*]),
  ..step(7, [معالجة الرطوبة عند قاعدة الجدارين], [تُزال اللياسة المتقشرة بارتفاع 0.30 م على طول الجدارين (الارتفاع الفعلي يُقاس)، ثم عازل أسمنتي مانع للرطوبة طبقتان.]),
  ..step(8, [التأسيس الكهربائي الأول], [اللوحة الفرعية DB1 بقاطع التسرب 30 مللي أمبير والقواطع، وكل المواسير والعلب (P1–P5، S1، علب التوزيع، تغذية الكورنيشين وحافة الدكة) من اللوحة داخل الفراغ، *قبل إغلاق الجدران*. لا تكسير في الجدار القديم.]),
  ..step(9, [وجه الجدار الجديد], [قوائم ومجاري مجلفنة 50 مم كل #f2(fact("stud_c")) م، ألواح أسمنتية 12 مم، شريط وشبك فايبر مغمور في معجون خارجي 3 مم بسطح أملس (السماكة #f3(fact("buildup")) م)، صندوق الكورنيش (#f2(CORN-H) × #f2(CORN-D) م) تحت الجسور. *كل الحواف تُحكَم*: أعلى وأسفل وعند العمودين والزاوية E.]),
  ..step(10, [التبليط], [يُفحص البلاط القديم بالطرق: يبقى إن كان سليماً وإلا يُزال. بورسلان 120×120 بلاصق C2TE على الأرضية وظهر البلاطة، فواصل 2 مم، ترويبة إيبوكسي، من خط البداية ومحور B–C (صفحة 5). الكوبنج بحرف بلنوز ومجرى *بروفيل خط الإنارة تحت أنفه*، ثم القائمة والنعلة من نفس البلاط.]),
  ..step(11, [الدهان], [الحديد أولاً (أساس مانع للصدأ ووجهان نصف لمعة #hexs("CO1", K)، ومعه المزراب والنازل)، ثم الجدران والكورنيش (أساس ووجهان مطفي #hexs("WA1", K)) *بعد اعتماد رقعة تجريبية* من المالك.]),
  ..step(12, [الإنارة والكهرباء], [حبال الفيستون ولمباتها، الفوانيس بإطاراتها المدهونة #hexs("CO3", K) ولمبات 24 فولت، خط إنارة الدكة في بروفيله، الأفياش والمفتاح S1، المحولات والمؤقت في صندوق اللوحة، كل الوصلات داخل علب IP66 بجلب كيبل.]),
  ..phase[التسليم],
  ..step(13, [الاختبار الكامل], [اختبار قاطع التسرب (زر الفحص وجهاز)، كل فيش ومنافذ USB وفيش الدفاية تحت الحمل، الديمرات الثلاثة والمؤقت، كل اللمبات؛ *اختبار ماء ثانٍ* للسقف؛ ومراجعة كل خط التقاء: *لا فتحة في أي مكان* تدخل منها حشرات أو وزغ. تُسلَّم اللمبات الاحتياطية وبقايا البلاط والدهان للمالك.]),
  ..step(14, [الدفعة الأخيرة بعد أول مطر حقيقي], [لا تُدفع الدفعة الأخيرة إلا بعد أول مطر حقيقي والجلسة *جافة بالكامل وكل شيء يعمل*.]),
)
#set par(leading: 0.62em)

// =====================================================================================================================
// 9 · the contractor's rules
// =====================================================================================================================
#title[قواعد ملزمة للمقاول][مختصرة وواضحة · أي مخالفة لها تُصحَّح على حساب المقاول]
#v(2mm)
#let rule(n, t, s) = (table.cell(fill: red, align: center + horizon, text(14pt, weight: "bold", fill: white, str(n))), table.cell(align: horizon)[#text(12.5pt, weight: "bold", t) #if s != none [#linebreak() #text(9.5pt, fill: soft, s)]])
#table(columns: (13mm, 1fr), stroke: (x, y) => (bottom: 0.5pt + luma(200)), inset: (x: 8pt, y: 6.2pt),
  ..rule(1, [كل التجهيزات الخارجية IP65 فأعلى، و IP67 في الأماكن التي يصلها الماء.], [الأفياش والمفتاح على الجدارين تحت السقف: IP44 بغطاء قلاب كحد أدنى.]),
  ..rule(2, [الإنارة الخارجية كلها 24 فولت.], [الحبال والفوانيس وخط الدكة من محولات 24 فولت داخل صندوق اللوحة الفرعية.]),
  ..rule(3, [كل وصلة داخل صندوق IP66 محكم، بجلب كيبل (غلاند) وحلقة تقطير (Drip loop) قبل كل مدخل.], none),
  ..rule(4, [لا لمبات في وجه الحديد. أبداً.], [فتحات اللمبات القديمة تُسد وتُدهن.]),
  ..rule(5, [قاطع تسرب 30 مللي أمبير على كل دوائر الجلسة.], none),
  ..rule(6, [لا فتحات في أي مكان.], [بين السقف والجدارين، حول العلب، عند الكورنيش والنعلة والعمودين: كل خط التقاء محكم؛ لا حشرات ولا وزغ ولا ماء.]),
  ..rule(7, [الألوان تُعتمد على عينة من المالك قبل التنفيذ.], [يُطابق اللون على الكود السداسي في محل الدهانات · لا ماركة محددة.]),
  ..rule(8, [البلاط أملس نصف مطفي مع ترويبة إيبوكسي.], [لا نقشة بارزة ولا فواصل مفتوحة.]),
  ..rule(9, [ضوء دافئ 2200 كلفن فقط.], [كل اللمبات والشرائط؛ لا أبيض ولا أبيض بارد.]),
  ..rule(10, [لا شيء سائب أو معلق أو مكشوف.], [كل كيبل داخل ماسورة في فراغ الجدار أو الكورنيش.]),
  ..rule(11, [اختبار الماء قبل الجدران، واختبار ثانٍ عند التسليم.], [ولا نقطة واحدة داخل الجلسة.]),
  ..rule(12, [الاستلام والدفعة الأخيرة بعد أول مطر حقيقي.], [والجلسة جافة بالكامل وكل شيء يعمل.]),
)

// =====================================================================================================================
// 10-11 · the purchase list (landscape)
// =====================================================================================================================
#set page(flipped: true, margin: (x: 7mm, top: 12mm, bottom: 9mm))
#title[قائمة المشتريات][الكمية للشراء = الصافي + الهدر مقرَّباً إلى وحدة البيع (العبوة في الملاحظات) · بدون ماركة: الصنف بمواصفاته واللون يُطابق على الكود السداسي في محل الدهانات · الأصفر الغامق = يُقاس في الموقع قبل الشراء]
#let groups = buy.map(r => r.group).dedup()
#set par(leading: 0.34em)
#let pc(t, ..a) = text(6.7pt, ..a, t)
#table(columns: (5.5mm, 41mm, 36mm, 60mm, 30mm, 11mm, 7.5mm, 11mm, 9mm, 1fr), stroke: (x, y) => (bottom: 0.3pt + luma(205)), inset: (x: 2pt, y: 1.15pt),
  align: (x, _) => if x in (0, 5, 6, 7, 8) { center + horizon } else { start + horizon },
  table.header(..([No.], [البند (الاسم في السوق)], [English name], [المواصفات], [اللون], [الكمية الصافية], [الهدر %], [الكمية للشراء], [الوحدة], [ملاحظات · العبوة]).map(t => table.cell(fill: green, text(7.5pt, weight: "bold", fill: white, t)))),
  ..groups.map(g => (
    (table.cell(colspan: 10, fill: rgb("#e6efe9"), inset: (x: 4pt, y: 1.2pt), text(7.5pt, weight: "bold", fill: green, g)),),
    ..buy.filter(r => r.group == g).map(r => (
      pc(r.no, weight: "bold"),
      pc(r.item_ar, weight: "bold"),
      text(6.2pt, dir: ltr, r.item_en),
      pc(r.spec_ar),
      if r.hex == "" { pc[–] } else { [#box(baseline: 0.5mm, rect(width: 4mm, height: 2.2mm, fill: rgb(r.hex), stroke: 0.4pt + dark)) #text(6.2pt, r.hex) #text(6.2pt, r.colour_ar)] },
      pc(r.net),
      pc(if r.waste_pct == "0" { [–] } else { r.waste_pct }),
      table.cell(fill: if r.site == "1" { rgb("#fbe8b8") } else { rgb("#fbf3df") }, text(7.5pt, weight: "bold", r.buy)),
      pc(r.unit_ar),
      text(6.2pt)[*#r.pack_ar*#if r.note_ar != "" [ · #r.note_ar]],
    )),
  ).flatten()).flatten())
#v(0.8mm)
#block(width: 100%, breakable: false, inset: (x: 7pt, y: 2.5pt), radius: 2pt, fill: rgb("#f6efe2"), stroke: 0.5pt + led.darken(15%))[
  #set text(6.9pt)
  #set par(leading: 0.42em, spacing: 0.3em)
  #grid(columns: (auto, 1fr, 1fr), column-gutter: 5mm,
    text(8.5pt, weight: "bold", fill: red)[تنبيهات#linebreak()قبل الشراء],
    [*(أ) عدد البلاط:* المساحة مع هدر 10% = #f1(fact("tile_order")) م² = #f0(fact("tiles_area_count")) بلاطة. لكن خطة التبليط تمس #f0(fact("setout_full") + fact("setout_cut")) بلاطة في الأرضية (#f0(fact("setout_full")) كاملة + #f0(fact("setout_cut")) مقصوصة) وتحتاج الحواف نحو #f0(fact("edge_tiles")) بلاطات، فقد يلزم حتى #f0(fact("setout_full") + fact("setout_cut") + fact("edge_tiles")) بلاطة إن لم تُستعمل القصاصات: يُراجع العدد مع المبلّط قبل الطلب.
    *(ب) دهان الحديد:* المساحة #f1(fact("steel_area")) م² من النموذج بمقاطع مفترضة لم تُقس، والزخارف الأربع غير محسوبة: تُؤكَّد في الموقع.],
    [*(ج) يُقاس في الموقع قبل الشراء:* شكل وسماكة ألواح السقف الحالية (ومعها البراغي والأغطية)، عدد لمبات الواجهة (صفائح السد)، طول النازل على الأرض إلى حوض شجرة 1، كيبل التغذية من لوحة المنزل، ارتفاع الرطوبة، سماكة البلاط (الترويبة)، عدد إنارات الدرج القديمة، مقاس التلفزيون وطاولته، طول الفلاشينج فوق كل جدار.
    *(د) الكهرباء:* مقاسات الكيبلات والقواطع مقترحة ويؤكدها كهربائي مرخّص حسب كود البناء السعودي؛ الأطوال داخل الجلسة فقط. *(هـ) المعدلات:* اللاصق، المعجون، العازل، تغطية الدهان، مادة الإحكام، واط/م للنيون، عدد براغي السقف: افتراضية وتُؤكَّد من نشرة كل منتج.])
]

// =====================================================================================================================
// 12 · the electrical schedule
// =====================================================================================================================
#set page(flipped: false, margin: (x: 12mm, top: 17mm, bottom: 13mm))
#set par(leading: 0.55em)
#title[جدول الكهرباء][اللوحة الفرعية والدوائر وكل نقطة بمكانها وارتفاعها ودرجة حمايتها · الارتفاعات من سطح الدكة · المقاسات مقترحة ويؤكدها كهربائي مرخّص]
#set text(8.2pt)
#let ecell(t, ..a) = text(7.8pt, ..a, t)
#let brd = elec.filter(r => r.kind == "board").first()
#text(10.5pt, weight: "bold", fill: green)[اللوحة الفرعية DB1 والدوائر]
#v(-1mm)
#table(columns: (12mm, 1fr, 26mm, 16mm, 30mm, 46mm), stroke: none, inset: (x: 3.5pt, y: 2.2pt), align: (x, _) => if x in (2, 3) { center + horizon } else { start + horizon }, fill: zebra(),
  table.header(th[الرمز], th[البيان], th[القاطع / الحماية], th[الحمل (واط)], th[المكان], th[ملاحظات]),
  ecell(brd.id, weight: "bold", fill: blue), ecell(brd.name_ar), ecell(brd.breaker), ecell[#f0(fact("w_total")) إنارة], ecell[جدار #brd.wall.replace("-", "–") · #brd.along_m م من E · #brd.height_m–#brd.height2_m م · #brd.ip], ecell(brd.note_ar),
  ..elec.filter(r => r.kind == "circuit").map(r => (ecell(r.id, weight: "bold", fill: blue), ecell(r.name_ar), ecell(r.breaker), ecell(if r.watts == "" { "–" } else { r.watts }), ecell[داخل DB1], ecell(r.note_ar))).flatten())
#v(2mm)
#text(10.5pt, weight: "bold", fill: green)[النقاط]
#v(-1mm)
#let where(r) = if r.along_m == "" and r.height_m == "" { r.wall } else { r.wall.replace("-", "–") }
#table(columns: (10mm, 1fr, 26mm, 20mm, 22mm, 24mm, 10mm, 9mm, 24mm), stroke: none, inset: (x: 3pt, y: 2.2pt), align: (x, _) => if x in (3, 4, 5, 6, 7) { center + horizon } else { start + horizon }, fill: zebra(),
  table.header(th[الرمز], th[البيان], th[المكان], th[من E (م)], th[الارتفاع (م)], th[الحماية], th[الدائرة], th[واط], th[المحول / القاطع]),
  ..elec.filter(r => r.kind == "point").map(r => (ecell(r.id, weight: "bold", fill: red), ecell[#r.name_ar#if r.note_ar != "" [ · #text(fill: soft, r.note_ar)]], ecell(where(r)), ecell(if r.along_m == "" { "–" } else { r.along_m }),
    ecell(if r.height_m == "" { "–" } else if r.height2_m == "" { r.height_m } else { r.height_m + "–" + r.height2_m }), ecell(r.ip), ecell(r.circuit), ecell(if r.watts == "" { "–" } else { r.watts }), ecell(if r.breaker == "" { "–" } else { r.breaker }))).flatten())
#v(2mm)
#grid(columns: (1fr, 1fr), column-gutter: 6mm,
  [
    #text(10pt, weight: "bold", fill: green)[قواعد التمديد]
    #v(-1mm)
    - التغذية من لوحة المنزل إلى DB1 بكيبل يحدده الكهربائي (مقترح 3×6 مم²)؛ الكيبل الحالي (الطرف WIRE-R) يُفحص قبل الاعتماد عليه.
    - 230 فولت: كيبل 3×2.5 مم² للأفياش والدفاية، 5×1.5 مم² بين S1 والمحولات، كله داخل مواسير 20 مم في فراغ الجدار.
    - 24 فولت: كيبل 2×1.5 مم² مطاطي من المحولات إلى علبتي الكورنيشين (JB3، JB4)، ومنهما وصلات IP67 لكل حبل، وإلى الفوانيس وحافة الدكة.
    - المحولات: L1 #f0(fact("drv_l1")) واط، L2 #f0(fact("drv_l2")) واط، L3 #f0(fact("drv_l3")) واط (قابلة للتعتيم Trailing-edge من S1)، L4 #f0(fact("drv_l4")) واط على المؤقت الفلكي.
    - كل دخول كيبل إلى صندوق بجلبة M20 IP68 وحلقة تقطير؛ لا وصلة خارج علبة.
  ],
  [
    #text(10pt, weight: "bold", fill: green)[الاختبار عند التسليم]
    #v(-1mm)
    - قاطع التسرب: زر الفحص + جهاز قياس زمن الفصل.
    - مقاومة العزل والاستمرارية لكل دائرة، وقراءات مكتوبة تُسلَّم للمالك.
    - كل فيش بجهاز فحص الأفياش، منافذ USB بالشحن، فيش الدفاية تحت الحمل.
    - الديمرات الثلاثة من أدنى إلى أعلى إضاءة بدون وميض؛ المؤقت يشغّل خط الدكة عند الغروب.
    - رش الماء على السقف والكورنيش أثناء تشغيل الإنارة: لا تسرب ولا فصل.
  ])
