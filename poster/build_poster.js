// Builds the Group 13 poster (one 48 x 36 inch slide) from results/poster_data.json
// and poster/text.json. Every number comes from poster_data.json.
//   node poster/build_poster.js            (needs: npm install pptxgenjs)
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const ROOT = path.join(__dirname, "..");
const D = JSON.parse(fs.readFileSync(path.join(ROOT, "results", "poster_data.json"), "utf8"));
const T = JSON.parse(fs.readFileSync(path.join(__dirname, "text.json"), "utf8"));
const OUT = path.join(__dirname, "Group13_Poster.pptx");

const NAVY = "14213D", RED = "D62839", AMBER = "F4A259", TEAL = "1B998B", INK = "1F2933",
  MUTED = "5B6770", PANEL = "EEF2F6", WHITE = "FFFFFF", GRID = "D5DCE3";
const HEAD = "Cambria", BODY = "Calibri", MONO = "Courier New";

const pres = new pptxgen();
pres.defineLayout({ name: "POSTER", width: 48, height: 36 });
pres.layout = "POSTER";
pres.title = "Clean Accuracy Lies: Stress-Testing SMS Spam Detectors";
pres.author = "Group 13";
const s = pres.addSlide();
s.background = { color: WHITE };

const row = (m) => D.table.find((r) => r.model === m);
const pct = (v, d = 0) => (v * 100).toFixed(d) + "%";

// ---------- header ----------
s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 48, h: 5.2, fill: { color: NAVY }, line: { color: NAVY } });
s.addText(T.title, { x: 1, y: 0.55, w: 34, h: 2.3, fontFace: HEAD, fontSize: 80, bold: true, color: WHITE, margin: 0, isTextBox: true, valign: "top", fit: "none" });
s.addText(T.subtitle, { x: 1, y: 2.95, w: 34, h: 1.1, fontFace: BODY, fontSize: 36, color: "CADCFC", margin: 0, isTextBox: true });
s.addText(T.authors, { x: 1, y: 4.05, w: 34, h: 0.8, fontFace: BODY, fontSize: 26, color: WHITE, margin: 0, isTextBox: true });
s.addText([{ text: "Group 13", options: { fontSize: 54, bold: true, breakLine: true } },
  { text: "Deep Learning (001), Fall 2026\nUniversity of Cincinnati", options: { fontSize: 28 } }],
  { x: 36.5, y: 0.9, w: 10.5, h: 3.6, fontFace: BODY, color: WHITE, align: "right", valign: "middle", margin: 0, isTextBox: true });

// ---------- helpers ----------
const COLX = [1, 16.6, 32.2], COLW = 14.8;
function panel(x, y, w, h, title) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: PANEL }, line: { color: PANEL }, rectRadius: 0.25 });
  s.addText(title, { x: x + 0.5, y: y + 0.35, w: w - 1, h: 1.0, fontFace: HEAD, fontSize: 40, bold: true, color: NAVY, margin: 0, isTextBox: true, valign: "top" });
  return { x: x + 0.5, y: y + 1.55, w: w - 1 };
}
function bullets(items, x, y, w, h, size = 26) {
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: { indent: 24 }, breakLine: i < items.length - 1, paraSpaceAfter: 10 } })),
    { x, y, w, h, fontFace: BODY, fontSize: size, color: INK, valign: "top", margin: 0, isTextBox: true });
}
function richBullets(items, x, y, w, h, size = 26) {
  // items: [[boldLead, rest], ...]
  const runs = [];
  items.forEach(([b, r], i) => {
    runs.push({ text: b, options: { bold: true, color: NAVY, bullet: { indent: 24 } } });
    runs.push({ text: r, options: { breakLine: i < items.length - 1, paraSpaceAfter: 12 } });
  });
  s.addText(runs, { x, y, w, h, fontFace: BODY, fontSize: size, color: INK, valign: "top", margin: 0, isTextBox: true });
}

// ================= COLUMN 1 =================
let c = panel(COLX[0], 6.0, COLW, 8.6, "1. Clean SMS spam is solved");
s.addText(T.solved_intro, { x: c.x, y: c.y, w: c.w, h: 2.0, fontFace: BODY, fontSize: 30, color: INK, margin: 0, isTextBox: true, valign: "top" });
const svm = row("svm_char"), bert = row("distilbert");
const stats = [
  [pct(svm.acc, 1), "accuracy, linear SVM\non character n-grams"],
  [svm.train_s.toFixed(1) + " s", "to train it\n(laptop CPU)"],
  [pct(bert.acc, 1), "accuracy,\nfine-tuned DistilBERT"],
];
stats.forEach(([big, small], i) => {
  const x = c.x + i * (c.w / 3);
  s.addText(big, { x, y: c.y + 2.2, w: c.w / 3 - 0.2, h: 1.6, fontFace: HEAD, fontSize: 72, bold: true, color: RED, margin: 0, isTextBox: true, align: "left" });
  s.addText(small, { x, y: c.y + 3.8, w: c.w / 3 - 0.2, h: 1.3, fontFace: BODY, fontSize: 26, color: MUTED, margin: 0, isTextBox: true, valign: "top" });
});
s.addText(T.solved_point, { x: c.x, y: c.y + 5.3, w: c.w, h: 1.4, fontFace: BODY, fontSize: 30, italic: true, bold: true, color: NAVY, margin: 0, isTextBox: true, valign: "top" });

c = panel(COLX[0], 15.2, COLW, 10.3, "2. But spammers do not send clean text");
s.addText(T.threat, { x: c.x, y: c.y, w: c.w, h: 2.0, fontFace: BODY, fontSize: 28, color: INK, margin: 0, isTextBox: true, valign: "top" });
const ex = [["original", D.examples.original], ["look-alike letters (yes, it looks identical)", D.examples.homoglyph], ["leetspeak", D.examples.leet],
  ["separators", D.examples.separator], ["typos", D.examples.typo]];
s.addTable(ex.map(([k, v], i) => [
  { text: k, options: { bold: true, color: i === 0 ? NAVY : RED, fontFace: BODY, fontSize: 24 } },
  { text: v, options: { fontFace: MONO, fontSize: 23, color: INK } }]),
  { x: c.x, y: c.y + 2.1, w: c.w, colW: [3.4, c.w - 3.4], border: { type: "solid", pt: 1, color: GRID }, fill: { color: WHITE }, margin: 0.1, rowH: 1.1 });
s.addText(T.threat_note, { x: c.x, y: c.y + 7.85, w: c.w, h: 0.7, fontFace: BODY, fontSize: 24, color: MUTED, margin: 0, isTextBox: true, valign: "top" });

c = panel(COLX[0], 26.1, COLW, 8.9, "3. What we built");
richBullets(T.method, c.x, c.y, c.w, 7.2, 27);

// ================= COLUMN 2 =================
c = panel(COLX[1], 6.0, COLW, 12.6, "4. Obfuscation breaks word models");
s.addText(T.curve_caption, { x: c.x, y: c.y, w: c.w, h: 1.2, fontFace: BODY, fontSize: 28, color: INK, margin: 0, isTextBox: true, valign: "top" });
const curveModels = T.curve_models;
const palette = [RED, AMBER, "8E6C8A", NAVY, TEAL, "3A86FF"];
s.addChart(pres.charts.LINE, curveModels.map((m) => ({
  name: D.curves[m].label, labels: D.curves[m].x.map((v) => pct(v)), values: D.curves[m].recall.map((v) => +(v * 100).toFixed(1)),
})), {
  x: c.x, y: c.y + 1.3, w: c.w, h: 9.4, chartColors: palette.slice(0, curveModels.length), lineSize: 6, lineDataSymbolSize: 16,
  catAxisTitle: "share of words given look-alike letters", showCatAxisTitle: true, catAxisTitleFontSize: 20,
  valAxisTitle: "spam caught (%)", showValAxisTitle: true, valAxisTitleFontSize: 20, valAxisMinVal: 0, valAxisMaxVal: 100,
  catAxisLabelFontSize: 20, valAxisLabelFontSize: 20, catAxisLabelColor: MUTED, valAxisLabelColor: MUTED,
  catAxisLabelFontFace: BODY, valAxisLabelFontFace: BODY, catAxisTitleColor: MUTED, valAxisTitleColor: MUTED,
  valGridLine: { color: GRID, size: 1 }, catGridLine: { style: "none" },
  showLegend: true, legendPos: "b", legendFontSize: 20, legendFontFace: BODY, plotArea: { fill: { color: WHITE } },
});

c = panel(COLX[1], 19.2, COLW, 15.8, "5. Spam caught at full obfuscation");
s.addText(T.table_caption, { x: c.x, y: c.y, w: c.w, h: 1.3, fontFace: BODY, fontSize: 28, color: INK, margin: 0, isTextBox: true, valign: "top" });
const attacks = ["homoglyph", "leet", "separator", "typo", "mixed"];
const hdr = ["Model", "clean", "look-alike", "leet", "separ.", "typo", "mixed"].map((t) => ({
  text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 24, fontFace: BODY, align: "center" } }));
const cell = (v, base) => {
  const drop = base - v;
  const color = drop > 0.25 ? RED : drop > 0.08 ? "B7791F" : TEAL;
  return { text: pct(v), options: { color, bold: drop > 0.25, fontSize: 25, fontFace: BODY, align: "center" } };
};
const tRows = T.table_models.map((m) => {
  const r = row(m);
  return [{ text: r.label, options: { fontSize: 24, fontFace: BODY, color: INK } },
    { text: pct(r.recall_clean), options: { fontSize: 25, fontFace: BODY, color: INK, align: "center" } },
    ...attacks.map((a) => cell(r["r_" + a], r.recall_clean))];
});
s.addTable([hdr, ...tRows], { x: c.x, y: c.y + 1.4, w: c.w, colW: [4.4, 1.6, 1.8, 1.55, 1.55, 1.45, 1.45], rowH: 1.0,
  border: { type: "solid", pt: 1, color: GRID }, fill: { color: WHITE }, margin: 0.06, valign: "middle" });
s.addText(T.table_note, { x: c.x, y: c.y + 1.8 + 1.0 * (tRows.length + 1), w: c.w, h: 1.6, fontFace: BODY, fontSize: 24, color: MUTED, margin: 0, isTextBox: true, valign: "top" });

// ================= COLUMN 3 =================
c = panel(COLX[2], 6.0, COLW, 11.4, "6. Adaptive attack: worst case");
s.addText(T.adaptive_caption, { x: c.x, y: c.y, w: c.w, h: 1.9, fontFace: BODY, fontSize: 28, color: INK, margin: 0, isTextBox: true, valign: "top" });
const am = T.adaptive_models.filter((m) => row(m).adaptive8 !== null);
s.addChart(pres.charts.BAR, [{ name: "evaded within 8 edits", labels: am.map((m) => row(m).label), values: am.map((m) => +(row(m).adaptive8 * 100).toFixed(1)) }], {
  x: c.x, y: c.y + 2.0, w: c.w, h: 7.6, barDir: "bar", chartColors: am.map((m) => (row(m).adaptive8 > 0.4 ? RED : row(m).adaptive8 > 0.2 ? AMBER : TEAL)),
  showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 24, dataLabelFormatCode: '0"%"', dataLabelColor: INK,
  catAxisLabelFontSize: 22, valAxisLabelFontSize: 20, catAxisLabelColor: INK, valAxisLabelColor: MUTED, catAxisLabelFontFace: BODY, valAxisLabelFontFace: BODY,
  valAxisMinVal: 0, valAxisMaxVal: 100, valGridLine: { color: GRID, size: 1 }, catGridLine: { style: "none" }, showLegend: false,
  catAxisOrientation: "maxMin", valAxisTitle: "% of caught spam that the attack gets through", showValAxisTitle: true, valAxisTitleFontSize: 18, valAxisTitleColor: MUTED,
});

c = panel(COLX[2], 18.0, COLW, 8.6, "7. What each defense costs");
const costH = ["Model", "clean F1", "ham blocked", "CPU ms/msg", "size MB"].map((t) => ({
  text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 24, fontFace: BODY, align: "center" } }));
const costRows = T.cost_models.map((m) => {
  const r = row(m);
  const o = { fontSize: 25, fontFace: BODY, color: INK, align: "center" };
  return [{ text: r.label, options: { fontSize: 24, fontFace: BODY, color: INK } }, { text: r.f1.toFixed(3), options: o },
    { text: pct(r.fpr, 2), options: o }, { text: r.cpu_ms.toFixed(1), options: o }, { text: r.size_mb.toFixed(1), options: o }];
});
s.addTable([costH, ...costRows], { x: c.x, y: c.y, w: c.w, colW: [4.6, 2.2, 2.4, 2.4, 2.2], rowH: 1.0,
  border: { type: "solid", pt: 1, color: GRID }, fill: { color: WHITE }, margin: 0.06, valign: "middle" });

c = panel(COLX[2], 27.2, COLW, 7.8, "8. Takeaways and next steps");
richBullets(T.takeaways, c.x, c.y, c.w, 6.0, 25);

// footer
s.addText(T.footer, { x: 1, y: 35.25, w: 46, h: 0.6, fontFace: BODY, fontSize: 20, color: MUTED, margin: 0, isTextBox: true });

pres.writeFile({ fileName: OUT }).then(() => console.log("wrote " + OUT));
