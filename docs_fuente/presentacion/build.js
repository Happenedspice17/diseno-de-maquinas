const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");
const { applyTheme } = require("/root/.claude/skills/synced/b37512b4-d496-417b-bea3-1d32865b64d7_5af52747-e673-4c0d-8e71-405008efa867/pptx/scripts/apply_theme.js");
const sizeOf = (f) => { const { execSync } = require("child_process"); const o = execSync(`python3 -c "from PIL import Image;im=Image.open('${f}');print(im.size[0],im.size[1])"`).toString().trim().split(" "); return { w: +o[0], h: +o[1] }; };

const IMG = "/home/claude/prensa/deck/img/";
const OUT = "/home/claude/prensa/deck/Prensa_Dremel_Evolucion_V1-V4.pptx";
const THEME = {
  name: "Prensa Industrial", headFontFace: "Arial", bodyFontFace: "Calibri",
  colors: { dk1: "17191D", lt1: "FFFFFF", dk2: "2A2E35", lt2: "EEF0F3", accent1: "E3600F", accent2: "AEB6BF", accent3: "4A4F56",
            accent4: "C9A24A", accent5: "3E8E6A", accent6: "7C838B", hlink: "E3600F", folHlink: "AEB6BF" },
};
const HEX = THEME.colors;
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Prensa de precisión para herramienta rotativa: evolución V1–V4";
pres.author = "Equipo 3 · Diseño de Máquinas";
const C = pres.SchemeColor;
const W = 13.333, H = 7.5;

// ------------------------------------------------------------------ layouts
const FOOT = (dark) => ([
  { text: { text: "EQUIPO 3 · DISEÑO DE MÁQUINAS · UNIVERSIDAD PANAMERICANA", options: { x: 0.6, y: 7.02, w: 8, h: 0.3, fontSize: 9, color: dark ? C.accent6 : C.accent6, charSpacing: 2, margin: 0 } } },
]);
pres.defineSlideMaster({ title: "PORTADA", background: { color: C.text1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.55, w: 6.4, h: 2.4, fontSize: 40, bold: true, color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
            { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 4.1, w: 6.2, h: 1.2, fontSize: 18, color: C.accent2, valign: "top", align: "left", margin: 0 }, text: "" } }] });
pres.defineSlideMaster({ title: "SECCION", background: { color: C.text1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 3.0, w: 6.4, h: 1.5, fontSize: 36, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
            { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 4.75, w: 6.2, h: 1.4, fontSize: 18, color: C.accent2, valign: "top", align: "left", margin: 0 }, text: "" } }, ...FOOT(true)],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 9, color: C.accent6, align: "right" } });
pres.defineSlideMaster({ title: "CLARO", background: { color: C.background1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.38, w: 12.1, h: 0.8, fontSize: 28, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } }, ...FOOT(false)],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 9, color: C.accent6, align: "right" } });
pres.defineSlideMaster({ title: "OSCURO", background: { color: C.text1 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.38, w: 12.1, h: 0.8, fontSize: 28, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } }, ...FOOT(true)],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 9, color: C.accent6, align: "right" } });

// ------------------------------------------------------------------ helpers
let nObj = 0; const on = (p) => `${p}_${++nObj}`;
function img(s, f, x, y, w, h, opts = {}) {     // encaja conservando proporción, centrado en la caja
  const { w: iw, h: ih } = sizeOf(IMG + f); const r = Math.min(w / iw, h / ih); const ww = iw * r, hh = ih * r;
  const ax = opts.align === "left" ? x : opts.align === "right" ? x + w - ww : x + (w - ww) / 2;
  const ay = opts.valign === "top" ? y : opts.valign === "bottom" ? y + h - hh : y + (h - hh) / 2;
  s.addImage({ path: IMG + f, x: ax, y: ay, w: ww, h: hh, altText: opts.alt || f, objectName: on("img"), rounding: false });
  return { x: ax, y: ay, w: ww, h: hh };
}
function photo(s, f, x, y, w, h, alt) {          // foto recortada a la caja (cover)
  const { w: iw, h: ih } = sizeOf(IMG + f);
  s.addImage({ path: IMG + f, x, y, w, h, sizing: { type: "cover", w, h }, altText: alt, objectName: on("foto") });
}
function txt(s, t, o) { s.addText(t, Object.assign({ isTextBox: true, margin: 0, objectName: on("txt"), fontSize: 14, color: C.text1, valign: "top" }, o)); }
function card(s, x, y, w, h, fill, opts = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: on("card"),
    shadow: opts.shadow ? { type: "outer", color: "000000", opacity: 0.18, blur: 8, offset: 2, angle: 90 } : undefined });
}
function pill(s, t, x, y, w, fill, color) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.34, rectRadius: 0.17, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: on("pill") });
  txt(s, t, { x, y, w, h: 0.34, fontSize: 11, bold: true, color, align: "center", valign: "middle", charSpacing: 1 });
}
function stat(s, num, unit, label, x, y, w, dark, numColor) {
  txt(s, [{ text: num, options: { fontSize: 46, bold: true, color: numColor || C.accent1, fontFace: "Arial" } }, { text: unit ? " " + unit : "", options: { fontSize: 18, bold: true, color: numColor || C.accent1 } }],
      { x, y, w, h: 0.85, valign: "bottom" });
  txt(s, label, { x, y: y + 0.9, w, h: 0.7, fontSize: 13, color: dark ? C.accent2 : C.accent3 });
}
function dot(s, n, x, y, fill, color) {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.5, h: 0.5, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: on("dot") });
  txt(s, String(n), { x, y, w: 0.5, h: 0.5, fontSize: 15, bold: true, color, align: "center", valign: "middle" });
}
function slide(master, section, title) { const s = pres.addSlide({ masterName: master, sectionTitle: section }); if (title) s.addText(title, { placeholder: "title" }); return s; }

// =================================================================== 1 PORTADA
pres.addSection({ title: "Inicio" });
let s = pres.addSlide({ masterName: "PORTADA", sectionTitle: "Inicio" });
pill(s, "DISEÑO DE MÁQUINAS · AVANCE 3", 0.6, 0.85, 3.6, C.accent1, C.background1);
s.addText("Del prototipo impreso a una máquina industrial", { placeholder: "title" });
s.addText("Prensa de precisión para herramienta rotativa Dremel: cuatro versiones, un mismo objetivo — perforar recto, repetible y seguro.", { placeholder: "body" });
txt(s, "Ian Carlo Olivares Chávez · Carlos Emiliano Escamilla Garibay · Manuel Harari López", { x: 0.6, y: 6.25, w: 6.6, h: 0.35, fontSize: 13, color: C.accent2 });
txt(s, "Equipo 3 · Universidad Panamericana · Noviembre 2026", { x: 0.6, y: 6.6, w: 6.6, h: 0.3, fontSize: 11, color: C.accent6 });
img(s, "v4_hero_t.png", 7.2, 0.3, 5.8, 6.9, { alt: "Render de la versión industrial V4" });
s.addNotes("Abrimos con la versión final industrial: la máquina que podríamos vender. El resto de la presentación cuenta cómo llegamos aquí desde un diseño de internet.");

// =================================================================== 2 RETO
s = slide("CLARO", "Inicio", "El reto: un taladro de banco para una herramienta de mano");
txt(s, "Perforar a pulso con una Dremel produce barrenos inclinados, descentrados y brocas finas rotas. Un taladro de banco comercial es grande y caro para este rango de trabajo.", { x: 0.6, y: 1.45, w: 6.0, h: 1.2, fontSize: 16, color: C.text2 });
const REQ = [["Perpendicular", "Broca a escuadra con la mesa"], ["Repetible", "Tope de profundidad ajustable"], ["Seguro", "Resguardo, topes y retorno automático"], ["Fabricable", "DFM / DFA en cada pieza"]];
REQ.forEach((r, i) => { const y = 2.85 + i * 0.95; dot(s, i + 1, 0.6, y, C.accent1, C.background1);
  txt(s, r[0], { x: 1.3, y: y - 0.02, w: 4.8, h: 0.35, fontSize: 17, bold: true }); txt(s, r[1], { x: 1.3, y: y + 0.32, w: 4.8, h: 0.35, fontSize: 13, color: C.accent3 }); });
card(s, 7.0, 1.45, 5.7, 5.25, C.background2);
stat(s, "0.5–3", "mm", "Rango de brocas: PCB, acrílico, aluminio delgado, madera", 7.4, 1.75, 5.0, false);
stat(s, "60", "mm", "Carrera vertical útil con tope ajustable", 7.4, 3.35, 2.4, false);
stat(s, "150", "N", "Fuerza máxima de diseño en la perilla (caso extremo)", 10.0, 3.35, 2.5, false);
stat(s, "4", "versiones", "Iteradas, calculadas y verificadas", 7.4, 4.95, 5.0, false);
s.addNotes("Planteamos el problema y los cuatro requisitos que guían todas las decisiones.");

// =================================================================== 3 TIMELINE
s = slide("OSCURO", "Inicio", "Cuatro versiones, cada una resuelve lo que falló la anterior");
const TL = [["V1", "Rediseño DFM/DFA", "128 → 72 piezas", null], ["V2", "Palanca con ranura", "Prototipo físico", "foto_v2_completa.jpg"],
            ["V3", "Doble piñón–cremallera", "Calculada y verificada", "v3_01_ensamble_arriba_t.png"], ["V4", "Versión industrial", "Fundición + CNC", "v4_hero_t.png"]];
s.addShape(pres.shapes.LINE, { x: 0.9, y: 5.62, w: 11.6, h: 0, line: { color: HEX.accent3, width: 2 }, objectName: on("linea") });
TL.forEach((t, i) => { const x = 0.6 + i * 3.1;
  if (t[3]) { if (t[3].startsWith("foto")) photo(s, t[3], x + 0.35, 1.45, 2.1, 3.7, "Foto V2"); else img(s, t[3], x, 1.4, 2.8, 3.85, { alt: t[1] }); }
  else { card(s, x + 0.2, 1.6, 2.4, 3.5, C.text2); stat(s, "−44", "%", "piezas frente al diseño original de internet", x + 0.45, 2.3, 2.0, true); }
  s.addShape(pres.shapes.OVAL, { x: x + 1.25, y: 5.45, w: 0.34, h: 0.34, fill: { color: i === 3 ? C.accent1 : C.accent2 }, line: { color: HEX.dk1, width: 3 }, objectName: on("hito") });
  txt(s, t[0], { x, y: 5.9, w: 2.8, h: 0.4, fontSize: 20, bold: true, color: i === 3 ? C.accent1 : C.background1, align: "center" });
  txt(s, t[1], { x, y: 6.28, w: 2.8, h: 0.3, fontSize: 13, color: C.background1, align: "center" });
  txt(s, t[2], { x, y: 6.55, w: 2.8, h: 0.3, fontSize: 11, color: C.accent2, align: "center" }); });
s.addNotes("Línea del tiempo: V1 se quedó en diseño, V2 se imprimió y falló, V3 corrige la mecánica con cálculo y V4 lleva el diseño a procesos industriales.");

// =================================================================== 4 V1
pres.addSection({ title: "V1 y V2" });
s = slide("SECCION", "V1 y V2", "V1 · Rediseño DFM/DFA");
s.addText("Partimos de una prensa de internet para Dremel con perfil 2020 y palanca.", { placeholder: "body" });
txt(s, "01", { x: 0.6, y: 1.2, w: 3, h: 1.6, fontSize: 96, bold: true, color: C.accent1, fontFace: "Arial" });
card(s, 7.7, 1.2, 5.0, 5.3, C.text2);
stat(s, "128", "piezas", "Diseño original de internet", 8.1, 1.5, 4.2, true, C.accent2);
txt(s, "↓", { x: 8.1, y: 3.15, w: 1, h: 0.6, fontSize: 32, bold: true, color: C.accent1 });
stat(s, "72", "piezas", "V1: piezas agrupadas, tornillería estandarizada M3/M4/M5 e interfaces modulares", 8.1, 3.6, 4.2, true);
txt(s, "Base 2040 · columna 2020 · guía LML12B · palanca tipo yugo con 624ZZ · 2 resortes de 2\"", { x: 8.1, y: 5.6, w: 4.3, h: 0.7, fontSize: 12, color: C.accent2 });
s.addNotes("V1: aplicamos DFM y DFA al diseño de internet; pasamos de 128 a 72 piezas, un 44 % menos.");

// =================================================================== 5 V2 fotos
s = slide("OSCURO", "V1 y V2", "V2 · Primer prototipo físico: palanca con ranura");
photo(s, "foto_v2_completa.jpg", 0.6, 1.4, 3.6, 5.35, "Prototipo V2 completo");
photo(s, "foto_v2_mecanismo.jpg", 4.4, 1.4, 3.0, 5.35, "Mecanismo de palanca V2");
photo(s, "foto_v2_detalle.jpg", 7.6, 1.4, 2.4, 5.35, "Detalle de rodillos y resorte V2");
txt(s, "Cómo funciona", { x: 10.3, y: 1.45, w: 2.5, h: 0.4, fontSize: 18, bold: true, color: C.accent1 });
txt(s, [{ text: "El mango gira sobre el soporte fijo al perfil 2020.", options: { breakLine: true } }, { text: " ", options: { breakLine: true, fontSize: 6 } },
        { text: "Las ranuras de sus brazos empujan rodillos montados en el deslizador, que baja sobre un riel MGN12H.", options: { breakLine: true } }, { text: " ", options: { breakLine: true, fontSize: 6 } },
        { text: "Dos pares de resortes de extensión lo regresan." }], { x: 10.3, y: 1.95, w: 2.5, h: 4.2, fontSize: 14, color: C.background1 });
s.addNotes("Estas son fotos reales del prototipo V2: lo imprimimos, lo armamos y lo probamos.");

// =================================================================== 6 V2 fallas
s = slide("CLARO", "V1 y V2", "Lo que nos enseñó la V2");
const FA = [["Rodillo impreso", "Se desgastaba y frenaba el avance."], ["Pared de 4.7 mm", "Flexionaba alrededor de la ranura bajo carga."], ["Detalles sin definir", "Barrenos, anclajes de resortes y tornillería que no ensamblaba."]];
FA.forEach((f, i) => { const y = 1.5 + i * 1.6; card(s, 0.6, y, 6.2, 1.35, C.background2);
  s.addShape(pres.shapes.OVAL, { x: 0.85, y: y + 0.38, w: 0.6, h: 0.6, fill: { color: C.accent1 }, line: { color: HEX.accent1, width: 0 }, objectName: on("ico") });
  txt(s, "!", { x: 0.85, y: y + 0.38, w: 0.6, h: 0.6, fontSize: 22, bold: true, color: C.background1, align: "center", valign: "middle" });
  txt(s, f[0], { x: 1.75, y: y + 0.2, w: 4.8, h: 0.4, fontSize: 18, bold: true }); txt(s, f[1], { x: 1.75, y: y + 0.65, w: 4.8, h: 0.6, fontSize: 14, color: C.accent3 }); });
card(s, 7.3, 1.5, 5.4, 4.55, C.text1);
txt(s, "La ranura, calculada «como si fuera acero»", { x: 7.65, y: 1.75, w: 4.8, h: 0.7, fontSize: 17, bold: true, color: C.background1 });
txt(s, "Viga empotrada · 370 N por brazo · Goodman, n = 2", { x: 7.65, y: 2.45, w: 4.8, h: 0.4, fontSize: 12, color: C.accent2 });
stat(s, "3.4", "mm", "Pared mínima en acero AISI 1020", 7.65, 2.95, 2.4, true, C.accent2);
stat(s, "≈ 10", "mm", "Pared mínima en PLA: el doble de lo que tenía", 10.1, 2.95, 2.4, true);
txt(s, "Conclusión: el mecanismo de ranura no es adecuado para plástico impreso → evaluamos 5 alternativas.", { x: 7.65, y: 4.85, w: 4.8, h: 0.9, fontSize: 14, bold: true, color: C.background1 });
s.addNotes("La falla nos obligó a cambiar de mecanismo, no solo de espesor.");

// =================================================================== 7 alternativas
s = slide("CLARO", "V1 y V2", "Cinco mecanismos evaluados; elegimos piñón–cremallera");
const ALT = [["Piñón–cremallera", "Avance lineal constante, como un taladro de banco; la carga se reparte entre varios dientes.", true],
             ["Biela", "Fuerza variable a lo largo de la carrera.", false], ["Yugo escocés", "Ranura sometida a desgaste, igual que la V2.", false],
             ["Leva", "Carrera fija por perfil; contacto puntual.", false], ["Husillo con motor", "Agrega electrónica y costo; avance lento.", false]];
ALT.forEach((a, i) => { const x = 0.6 + i * 2.48; const sel = a[2];
  card(s, x, 1.55, 2.28, 4.2, sel ? C.text1 : C.background2, { shadow: sel });
  txt(s, String(i + 1).padStart(2, "0"), { x: x + 0.25, y: 1.8, w: 1.5, h: 0.6, fontSize: 28, bold: true, color: sel ? C.accent1 : C.accent6 });
  txt(s, a[0], { x: x + 0.25, y: 2.5, w: 1.85, h: 0.75, fontSize: 16, bold: true, color: sel ? C.background1 : C.text1 });
  txt(s, a[1], { x: x + 0.25, y: 3.3, w: 1.85, h: 1.9, fontSize: 13, color: sel ? C.accent2 : C.accent3 });
  if (sel) pill(s, "ELEGIDO", x + 0.25, 5.2, 1.4, C.accent1, C.background1); });
txt(s, "Matriz ponderada: piñón–cremallera obtuvo 3.35/5; se eligió por funcionamiento y por ser la solución probada de los taladros de banco.", { x: 0.6, y: 6.05, w: 12.1, h: 0.5, fontSize: 13, color: C.accent3 });
s.addNotes("Explicar por qué no ganó por puntaje pero sí por función: es el mecanismo que usan todos los taladros de banco.");

// =================================================================== 8 V3 sección
pres.addSection({ title: "V3" });
s = slide("SECCION", "V3", "V3 · Doble piñón–cremallera");
s.addText("Diseño de detalle completo, calculado y verificado antes de imprimir una sola pieza.", { placeholder: "body" });
txt(s, "03", { x: 0.6, y: 1.2, w: 3, h: 1.6, fontSize: 96, bold: true, color: C.accent1, fontFace: "Arial" });
img(s, "v3_01_ensamble_arriba_t.png", 7.3, 0.4, 5.6, 6.4, { alt: "Render V3" });
s.addNotes("La V3 es el diseño que corrige todo lo aprendido. Se modeló de forma paramétrica en CadQuery.");

// =================================================================== 9 V3 decisiones
s = slide("CLARO", "V3", "Cinco decisiones de ingeniería que la hacen funcionar a la primera");
img(s, "v3_05_corte_engrane_t.png", 0.4, 1.3, 4.9, 5.5, { alt: "Corte del engrane V3" });
const DEC = [["Doble cremallera simétrica", "Dos piñones a los lados del riel: no hay momento lateral sobre la guía."],
             ["z = 18 dientes", "Cada cara del hex de 60° equivale a 3 dientes: los piñones quedan en fase solos."],
             ["Eje hexagonal FRC de 1/2\"", "Transmite el par por caras planas, sin opresores; lo presta robótica."],
             ["Cabezal partido, cero soportes", "Las 17 piezas se imprimen sin material de soporte."],
             ["Buje orientable para Dremel 8250", "El buje gira dentro de la abrazadera: botones al frente con un solo tornillo."]];
DEC.forEach((d, i) => { const y = 1.35 + i * 1.07; dot(s, i + 1, 5.6, y + 0.05, C.accent1, C.background1);
  txt(s, d[0], { x: 6.3, y, w: 6.4, h: 0.38, fontSize: 17, bold: true }); txt(s, d[1], { x: 6.3, y: y + 0.4, w: 6.4, h: 0.55, fontSize: 13, color: C.accent3 }); });
s.addNotes("Cada decisión responde a una falla o restricción concreta.");

// =================================================================== 10 V3 números
s = slide("OSCURO", "V3", "Cada pieza tiene número detrás");
const NUM = [["14.4", "MPa", "Esfuerzo de Lewis en el diente con 150 N y UN solo piñón (límite 15)"], ["5.0", "", "Factor de seguridad del eje (Von Mises, flexión + torsión)"],
             ["4.1", "", "Factor estático del balero más cargado (548 N)"], ["0", "", "Interferencias en 7 posiciones de la carrera"]];
NUM.forEach((n, i) => { const x = 0.6 + (i % 2) * 3.2, y = 1.5 + Math.floor(i / 2) * 2.55; card(s, x, y, 3.0, 2.3, C.text2); stat(s, n[0], n[1], n[2], x + 0.3, y + 0.15, 2.5, true); });
s.addChart(pres.charts.BAR, [{ name: "Factor de seguridad", labels: ["Diente (Lewis)", "Eje", "Balero", "Riel (uso normal)", "Riel (abuso 300 N)"], values: [1.04, 5.0, 4.1, 6.2, 1.13] }],
  { x: 7.2, y: 1.45, w: 5.5, h: 4.8, barDir: "bar", chartColors: [HEX.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelColor: HEX.lt1, dataLabelFontSize: 12, dataLabelFormatCode: "0.0#",
    catAxisLabelColor: HEX.accent2, valAxisLabelColor: HEX.accent6, catAxisLabelFontSize: 12, valAxisLabelFontSize: 10, valGridLine: { color: HEX.dk2, size: 0.5 }, catGridLine: { style: "none" },
    showLegend: false, showTitle: true, title: "Factores de seguridad V3", titleColor: HEX.lt1, titleFontSize: 14, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", objectName: on("chart") });
txt(s, "Shigley: Lewis σ = Wt/(b·m·Y), Y(18) = 0.309 · σ adm PLA = 15 MPa · catálogo HIWIN MGN9H", { x: 7.2, y: 6.35, w: 5.5, h: 0.4, fontSize: 10, color: C.accent6 });
s.addNotes("El diente de PLA queda justo en el límite: por eso la versión industrial pasa a acero.");

// =================================================================== 11 V3 documentación
s = slide("CLARO", "V3", "Documentación lista para fabricar y armar");
img(s, "plano-06.png", 0.6, 1.4, 6.3, 4.5, { alt: "Plano del piñón" });
img(s, "manual-09.png", 7.1, 1.4, 2.6, 4.5, { alt: "Página del manual" });
const DOC = [["17", "piezas impresas, sin soportes"], ["15", "planos con cotas críticas"], ["29", "páginas de manual de armado"], ["122", "piezas de tornillería ≤ 20 mm"]];
DOC.forEach((d, i) => { const y = 1.4 + i * 1.15; txt(s, d[0], { x: 10.0, y, w: 2.8, h: 0.6, fontSize: 36, bold: true, color: C.accent1 }); txt(s, d[1], { x: 10.0, y: y + 0.6, w: 2.8, h: 0.4, fontSize: 13, color: C.accent3 }); });
txt(s, "Además: CAD paramétrico, STEP, STL orientados para imprimir, BOM en Excel y memoria de cálculo.", { x: 0.6, y: 6.15, w: 12.1, h: 0.4, fontSize: 13, color: C.accent3 });
s.addNotes("Mostrar que la V3 no es solo un modelo: tiene planos, manual y BOM.");

// =================================================================== 12 V4 sección
pres.addSection({ title: "V4 industrial" });
s = slide("SECCION", "V4 industrial", "V4 · Versión industrial");
s.addText("La misma cinemática validada en la V3, ahora en hierro, aluminio y acero: fundición, CNC y engranes tallados.", { placeholder: "body" });
txt(s, "04", { x: 0.6, y: 1.2, w: 3, h: 1.6, fontSize: 96, bold: true, color: C.accent1, fontFace: "Arial" });
img(s, "v4_hero_izq_t.png", 7.2, 0.35, 5.8, 6.5, { alt: "Render V4" });
s.addNotes("Aquí está el salto: de prototipo a producto que se puede fabricar en serie.");

// =================================================================== 13 V4 explosionado
s = slide("CLARO", "V4 industrial", "Arquitectura V4: menos piezas, todas de metal");
img(s, "v4_exp_t.png", 0.4, 1.25, 6.4, 5.6, { alt: "Vista explosionada V4" });
const ARQ = [["Base", "Hierro gris fundido, mesa fresada con 4 ranuras en T · 7 kg"], ["Columna", "Barra Ø30 de acero 1045 con cromo duro"],
             ["Cabezal", "Una sola pieza de aluminio A356-T6 que sustituye 5 piezas impresas"], ["Tren de engranes", "Piñones m 2 tallados y cremalleras de acero con temple"],
             ["Deslizador", "Aluminio 6061-T6 en CNC con la abrazadera del Dremel integrada"], ["Retorno", "Resorte espiral en caja: sustituye los resortes externos"]];
ARQ.forEach((a, i) => { const y = 1.35 + i * 0.9; txt(s, a[0], { x: 7.1, y, w: 5.6, h: 0.35, fontSize: 16, bold: true, color: C.accent1 }); txt(s, a[1], { x: 7.1, y: y + 0.36, w: 5.6, h: 0.45, fontSize: 13, color: C.text2 }); });
s.addNotes("Recorrer la vista explosionada de abajo hacia arriba.");

// =================================================================== 14 V4 procesos
s = slide("OSCURO", "V4 industrial", "De la impresora al taller: un proceso para cada pieza");
const PRO = [["FUNDICIÓN EN ARENA", "Base", "Hierro gris ASTM A48 Cl. 30: amortigua vibración y da masa"], ["MOLDE PERMANENTE", "Cabezal", "Aluminio A356-T6, maquinado en alojamientos y caras"],
             ["CNC", "Deslizador, eje, buje", "6061-T6, 4140 bonificado y latón"], ["TALLADO + TEMPLE", "Piñones y cremalleras", "Acero 1045, flancos templados por inducción"],
             ["INYECCIÓN A PRESIÓN", "Volante", "Zamak 3 cromado, perillas DIN 39 comerciales"], ["COMERCIAL", "Guía, baleros, resorte", "MGN12H, 6001-2RS, resorte espiral"]];
PRO.forEach((p, i) => { const x = 0.6 + (i % 3) * 4.1, y = 1.5 + Math.floor(i / 3) * 2.65; card(s, x, y, 3.85, 2.4, C.text2);
  txt(s, p[0], { x: x + 0.3, y: y + 0.25, w: 3.3, h: 0.35, fontSize: 12, bold: true, color: C.accent1, charSpacing: 2 });
  txt(s, p[1], { x: x + 0.3, y: y + 0.7, w: 3.3, h: 0.5, fontSize: 20, bold: true, color: C.background1 });
  txt(s, p[2], { x: x + 0.3, y: y + 1.3, w: 3.3, h: 0.9, fontSize: 13, color: C.accent2 }); });
s.addNotes("Cada proceso se eligió según el volumen (≈ 1 000 piezas al año), la carga y el costo.");

// =================================================================== 15 V4 engrane
s = slide("CLARO", "V4 industrial", "Detalle del tren de engranes V4");
img(s, "v4_engrane_t.png", 0.6, 1.3, 4.6, 5.5, { alt: "Detalle del engrane V4" });
img(s, "v4_cabezal_corte_t.png", 5.3, 1.3, 2.9, 5.5, { alt: "Cabezal V4 en transparencia" });
const ENG = [["m 2 · z 18 · b 16 mm", "Acero: el módulo baja de 3 a 2, más ventaja mecánica"], ["Cuñas DIN 6885", "Fijan la fase de los dos piñones por maquinado"],
             ["2 baleros 6001-2RS", "Asientos J7 en el cabezal y seguros DIN 472: sin tapas"], ["Pasadores en las cremalleras", "Posición exacta: ya no se sincronizan a mano"]];
ENG.forEach((e, i) => { const y = 1.4 + i * 1.3; txt(s, e[0], { x: 8.5, y, w: 4.3, h: 0.4, fontSize: 17, bold: true }); txt(s, e[1], { x: 8.5, y: y + 0.42, w: 4.3, h: 0.7, fontSize: 13, color: C.accent3 }); });
s.addNotes("En metal el engrane deja de ser el punto débil.");

// =================================================================== 16 V3 vs V4 ingeniería
s = slide("OSCURO", "V4 industrial", "Ingeniería V4: más fuerte, más rígida y más suave");
const CMP = [["17×", "más rígida la columna: 0.007° de giro con 50 N (V3: 0.12°)"], ["3.9", "factor de seguridad del diente en acero 1045 (V3: 1.04)"],
             ["3.3", "ventaja mecánica: 113 mm por vuelta, 191° para 60 mm"], ["8 N", "fuerza del resorte en la mano al fondo (V3: ≈ 21 N)"]];
CMP.forEach((c, i) => { const x = 0.6 + i * 3.1; card(s, x, 1.55, 2.85, 2.55, C.text2); stat(s, c[0], "", c[1], x + 0.3, 1.7, 2.3, true); });
s.addChart(pres.charts.BAR, [{ name: "V3 (PLA)", labels: ["Diente", "Eje", "Balero", "Riel (uso normal)"], values: [1.04, 5.0, 4.1, 6.2] },
                              { name: "V4 (metal)", labels: ["Diente", "Eje", "Balero", "Riel (uso normal)"], values: [3.9, 6.6, 3.7, 15.0] }],
  { x: 0.6, y: 4.3, w: 12.1, h: 2.5, barDir: "col", barGrouping: "clustered", chartColors: [HEX.accent6, HEX.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelColor: HEX.lt1, dataLabelFontSize: 11, dataLabelFormatCode: "0.0#",
    catAxisLabelColor: HEX.accent2, valAxisLabelColor: HEX.accent6, catAxisLabelFontSize: 12, valAxisLabelFontSize: 10, valGridLine: { color: HEX.dk2, size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "r", legendColor: HEX.lt1, legendFontSize: 12, showTitle: false, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", objectName: on("chart") });
s.addNotes("Factores de seguridad: diente con 150 N en la perilla y un solo piñón; eje 4140 bonificado con Kt = 2 del cuñero; balero 6001 con 630 N; riel MGN12H (M0Y = 36.3 N·m). Detalle en la memoria de cálculo, sección 10.");

// =================================================================== 17 Costos
s = slide("CLARO", "V4 industrial", "Costo unitario estimado a 1 000 piezas al año");
s.addChart(pres.charts.DOUGHNUT, [{ name: "Costo", labels: ["Tren de engranes", "Base fundida", "Cabezal fundido", "Deslizador CNC", "Volante, resorte, tope y buje", "Guía y baleros", "Columna y anillo", "Ensamble y empaque"],
  values: [940, 760, 695, 670, 535, 510, 345, 280] }],
  { x: 0.4, y: 1.3, w: 7.0, h: 5.5, holeSize: 58, chartColors: [HEX.accent1, HEX.accent3, "F08A4B", HEX.accent2, HEX.accent4, HEX.dk2, HEX.accent6, "D7DBE0"],
    showLegend: true, legendPos: "r", legendFontSize: 12, legendColor: HEX.dk2, showValue: false, showPercent: true, dataLabelColor: HEX.lt1, dataLabelFontSize: 11,
    legendFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", objectName: on("chart") });
card(s, 7.9, 1.4, 4.8, 5.3, C.text1);
stat(s, "$4,800", "MXN", "Costo unitario estimado (materiales, procesos, ensamble y amortización de moldes)", 8.25, 1.6, 4.2, true);
stat(s, "$245k", "MXN", "Herramentales: modelo de fundición, molde permanente del cabezal y molde del volante", 8.25, 3.3, 4.2, true, C.accent2);
stat(s, "≈ 46", "%", "Margen bruto con un precio sugerido de $8,990 MXN", 8.25, 5.0, 4.2, true, C.accent4);
txt(s, "Estimaciones de orden de magnitud para la propuesta; se confirman con cotización de proveedores.", { x: 0.6, y: 6.6, w: 7.0, h: 0.35, fontSize: 10, color: C.accent6 });
s.addNotes("Herramentales amortizados en 3 años a 1 000 piezas por año (≈ $82 por pieza).");

// =================================================================== 18 Comparativa
s = slide("CLARO", "V4 industrial", "Comparativa de versiones");
const hd = (t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk1 }, fontSize: 13 } });
const rows = [[hd(""), hd("V2 · Palanca"), hd("V3 · Piñón–cremallera"), hd("V4 · Industrial")],
  ["Mecanismo", "Palanca con ranura y rodillos", "Doble piñón m 3 y cremalleras", "Doble piñón m 2 de acero templado"],
  ["Material", "PLA impreso", "PLA impreso", "Hierro, aluminio, acero, zamak"],
  ["Guía / columna", "MGN12H · perfil 2020", "MGN9H · perfil 2020", "MGN12H · columna Ø30 cromada"],
  ["Retorno", "2 pares de resortes", "1–2 resortes por lado", "Resorte espiral en caja"],
  ["Ajuste de altura", "No", "Reposicionar el cabezal", "Abrazadera rápida en la columna"],
  ["Estado", "Probada: falló", "Calculada, verificada y en impresión", "Diseño industrial y costeo"]];
s.addTable(rows.map((r, i) => i === 0 ? r : r.map((c, j) => ({ text: c, options: { bold: j === 0, color: j === 3 ? HEX.accent1 : HEX.dk2, fontSize: 13, fill: { color: i % 2 ? "FFFFFF" : HEX.lt2 } } }))),
  { x: 0.6, y: 1.45, w: 12.1, colW: [2.2, 3.1, 3.3, 3.5], rowH: 0.62, border: { type: "solid", pt: 0.5, color: "D5D9DE" }, valign: "middle", fontFace: "Calibri", objectName: on("tabla") });
s.addNotes("Lectura horizontal: cada fila muestra la evolución de un subsistema.");

// =================================================================== 19 Seguridad
s = slide("OSCURO", "V4 industrial", "Seguridad integrada al diseño");
img(s, "v4_lateral_t.png", 0.5, 1.3, 4.6, 5.5, { alt: "Vista lateral V4" });
const SEG = [["Resguardo del engrane", "Piñones dentro del cabezal; aberturas según ISO 13857"], ["Topes mecánicos", "Superior, inferior y de profundidad con escala grabada"],
             ["Retorno automático", "El resorte espiral sube el husillo si se suelta el volante"], ["Base estable", "7 kg de hierro y ranuras para sujetar la pieza con prensas"],
             ["Normativa", "Guardas y dispositivos según NOM-004-STPS-1999"]];
SEG.forEach((g, i) => { const y = 1.4 + i * 1.05; dot(s, i + 1, 5.6, y, C.accent1, C.background1);
  txt(s, g[0], { x: 6.3, y: y - 0.02, w: 6.4, h: 0.38, fontSize: 17, bold: true, color: C.background1 }); txt(s, g[1], { x: 6.3, y: y + 0.38, w: 6.4, h: 0.45, fontSize: 13, color: C.accent2 }); });
s.addNotes("La seguridad no se agregó al final: viene del mecanismo y de los topes.");

// =================================================================== 20 Roadmap
pres.addSection({ title: "Cierre" });
s = slide("CLARO", "Cierre", "Siguientes pasos");
const RD = [["05/11", "V3 en PLA", "Impresión y ensamble con eje y baleros hex"], ["12/11", "Pruebas V3", "Fuerza, escuadra, retorno y barrenado"],
            ["26/11", "V4 industrial", "Planos de fabricación y cotización con proveedores"], ["2027", "Piloto", "Lote de prueba con piezas fundidas y maquinadas"]];
s.addShape(pres.shapes.LINE, { x: 1.0, y: 2.85, w: 11.3, h: 0, line: { color: HEX.accent2, width: 2 }, objectName: on("linea") });
RD.forEach((r, i) => { const x = 0.6 + i * 3.1; s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: 2.67, w: 0.36, h: 0.36, fill: { color: i === 2 ? C.accent1 : C.text1 }, line: { color: "FFFFFF", width: 3 }, objectName: on("hito") });
  txt(s, r[0], { x, y: 1.6, w: 2.8, h: 0.6, fontSize: 30, bold: true, color: i === 2 ? C.accent1 : C.text1 });
  txt(s, r[1], { x, y: 3.25, w: 2.8, h: 0.4, fontSize: 18, bold: true }); txt(s, r[2], { x, y: 3.7, w: 2.7, h: 0.9, fontSize: 13, color: C.accent3 }); });
photo(s, "foto_v2_completa.jpg", 0.6, 5.0, 1.7, 1.85, "Foto V2");
txt(s, "V2", { x: 2.4, y: 6.4, w: 0.8, h: 0.4, fontSize: 16, bold: true, color: C.accent6 });
img(s, "v3_01_ensamble_arriba_t.png", 3.6, 4.9, 2.6, 2.0, { alt: "Render V3" });
txt(s, "V3", { x: 6.2, y: 6.4, w: 0.8, h: 0.4, fontSize: 16, bold: true, color: C.accent6 });
txt(s, "→", { x: 7.0, y: 5.5, w: 0.8, h: 0.6, fontSize: 32, bold: true, color: C.accent1 });
img(s, "v4_hero_t.png", 8.0, 4.75, 2.6, 2.15, { alt: "Render V4" });
txt(s, "V4", { x: 10.6, y: 6.4, w: 0.8, h: 0.4, fontSize: 16, bold: true, color: C.accent1 });
s.addNotes("Cerramos con fechas concretas.");

// =================================================================== 21 Cierre
s = pres.addSlide({ masterName: "PORTADA", sectionTitle: "Cierre" });
pill(s, "EQUIPO 3", 0.6, 0.85, 1.6, C.accent1, C.background1);
s.addText("Del plástico al acero, con números en cada paso", { placeholder: "title" });
s.addText("Gracias. ¿Preguntas?", { placeholder: "body" });
const EQ = [["Ian Carlo Olivares Chávez", "Verificación, pruebas y seguridad"], ["Carlos Emiliano Escamilla Garibay", "CAD, cálculos e impresión"], ["Manuel Harari López", "DFM/DFA, BOM, manual e impresión"]];
EQ.forEach((e, i) => { txt(s, e[0], { x: 0.6, y: 5.05 + i * 0.55, w: 6.2, h: 0.3, fontSize: 14, bold: true, color: C.background1 }); txt(s, e[1], { x: 0.6, y: 5.33 + i * 0.55, w: 6.2, h: 0.25, fontSize: 11, color: C.accent2 }); });
img(s, "v4_abajo_t.png", 7.2, 0.3, 5.8, 6.9, { alt: "Render V4 con la carrera abajo" });

(async () => { await pres.writeFile({ fileName: OUT }); await applyTheme(OUT, THEME); console.log("ok", OUT); })();
