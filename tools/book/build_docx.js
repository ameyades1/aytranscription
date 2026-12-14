// Build a book's Word file (.docx) from blocks.json (made by docx_blocks.py).
// Usage: node build_docx.js <blocks.json> <out.docx> "<title>"; run through build_docx.sh.
// A5 page, Noto Serif Devanagari, same layout as the HTML/PDF (intro pages, contents, part pages, chapters).
const fs = require("fs");
const d = require("docx");
const { Document, Packer, Paragraph, TextRun, ImageRun, AlignmentType, HeadingLevel,
        LevelFormat, Footer, PageNumber, BorderStyle } = d;

const [, , inFile, outFile, title] = process.argv;
const blocks = JSON.parse(fs.readFileSync(inFile, "utf8"));
const FONT = "Noto Serif Devanagari";
const MM = 56.7;                    // twips per mm
const EMU_PX = (mm) => Math.round(mm * 96 / 25.4); // docx-js sizes images in px at 96 dpi
const pt = (n) => Math.round(n * 2);
const sp = (mm) => Math.round(mm * MM);

function runs(b, opts = {}) {
  const out = [];
  for (const r of b.runs || []) {
    if (r.br) { out.push(new TextRun({ break: 1 })); continue; }
    out.push(new TextRun({
      text: r.text, bold: r.bold || opts.bold, italics: r.italics, superScript: r.sup,
      size: opts.size, font: opts.font, color: opts.color,
    }));
  }
  return out;
}

const children = [];
let numRef = 0;
let lastList = null;

for (let i = 0; i < blocks.length; i++) {
  const b = blocks[i];
  const pb = !!b.pageBreak;
  const C = AlignmentType.CENTER;
  let p;
  if (b.kind === "img") {
    let wmm = { "photo-main": 98, "photo-small": 56, "four-yogas": 56 }[b.cls] || 30;
    let hmm = wmm * b.h / b.w;
    const maxH = { "photo-main": 112, "photo-small": 66 }[b.cls];
    if (maxH && hmm > maxH) { wmm = wmm * maxH / hmm; hmm = maxH; }
    p = new Paragraph({ alignment: C, pageBreakBefore: pb, spacing: { before: sp(4), after: sp(5) },
      children: [new ImageRun({ type: b.path.endsWith(".png") ? "png" : "jpg",
        data: fs.readFileSync(b.path),
        transformation: { width: EMU_PX(wmm), height: EMU_PX(hmm) },
        altText: { title: b.alt, description: b.alt, name: b.alt } })] });
    children.push(p); continue;
  }
  if (b.kind !== "li") lastList = null;
  switch (b.kind) {
    case "h1":
      p = new Paragraph({ heading: HeadingLevel.HEADING_1, alignment: C, pageBreakBefore: pb, children: runs(b) });
      break;
    case "h2":
      p = new Paragraph({ heading: HeadingLevel.HEADING_2, pageBreakBefore: pb,
        alignment: b.intro ? C : AlignmentType.LEFT, children: runs(b) });
      break;
    case "li": {
      if (lastList === null) { numRef++; lastList = numRef; }
      p = new Paragraph({ pageBreakBefore: pb, alignment: AlignmentType.LEFT,
        numbering: { reference: b.list === "ol" ? "num" : "bul", level: 0, instance: lastList },
        spacing: { after: sp(1) }, children: runs(b) });
      break;
    }
    case "partpage":
      p = new Paragraph({ alignment: C, pageBreakBefore: true, spacing: { before: sp(60) },
        children: runs(b, { bold: true, size: pt(18) }) });
      break;
    case "part":
      p = new Paragraph({ spacing: { before: sp(4), after: sp(1) }, keepNext: true, children: runs(b, { bold: true }) });
      break;
    case "ch":
      p = new Paragraph({ indent: { left: sp(5) }, spacing: { after: sp(1) }, children: runs(b) });
      break;
    case "gap":
      p = new Paragraph({ spacing: { after: sp(9) }, children: [] });
      break;
    case "rule":
      p = new Paragraph({ alignment: C, indent: { left: sp(32), right: sp(32) }, spacing: { before: sp(1), after: sp(1) },
        border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "222222", space: 1 } }, children: [] });
      break;
    default: {
      const S = { invocation: [10.5, 0, 4], main: [30, 10, 2, true], sub: [12.5, 0, 3], tagline: [11, 0, 9],
        verse: [10.5, 3, 3], "caption-name": [b.pair ? 13 : 15, 0, 2, true], caption: [b.pair ? 9.5 : 10.5, 0, 6],
        "pair-head": [14, 0, 6, true], ornament: [11, 3, 3], motto: [11, 2, 3, true] }[b.kind];
      if (S) {
        p = new Paragraph({ alignment: C, pageBreakBefore: pb, spacing: { before: sp(S[1]), after: sp(S[2]) },
          children: runs(b, { size: pt(S[0]), bold: S[3], color: b.kind === "ornament" ? "555555" : undefined }) });
      } else if (b.quote) {
        const first = i === 0 || !blocks[i - 1].quote;
        const last = i === blocks.length - 1 || !blocks[i + 1].quote;
        p = new Paragraph({ pageBreakBefore: pb, keepNext: !last, keepLines: true,
          indent: { left: sp(8), right: sp(6) },
          spacing: { before: first ? sp(4) : 0, after: last ? sp(4) : sp(1) },
          border: { left: { style: BorderStyle.SINGLE, size: 12, color: "999999", space: 8 } },
          children: runs(b) });
      } else if (b.imprint) {
        p = new Paragraph({ pageBreakBefore: pb, spacing: { after: 0 },
          children: runs(b, b.cls === "latin" ? { font: "Noto Sans", size: pt(9.5) } : {}) });
      } else {
        p = new Paragraph({ pageBreakBefore: pb, alignment: AlignmentType.JUSTIFIED, children: runs(b) });
      }
    }
  }
  children.push(p);
}

const doc = new Document({
  title, creator: "Antar Yog Foundation",
  styles: {
    default: { document: { run: { font: FONT, size: pt(11), color: "111111" },
      paragraph: { spacing: { after: sp(3), line: 396 } } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: pt(17), bold: true },
        paragraph: { spacing: { before: sp(6), after: sp(8), line: 336 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: pt(13), bold: true },
        paragraph: { spacing: { before: sp(7), after: sp(2) }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: sp(7), hanging: sp(4) } } } }] },
    { reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: sp(7), hanging: sp(5) } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 8391, height: 11906 },
      margin: { top: sp(18), right: sp(15), bottom: sp(20), left: sp(15) } }, titlePage: true },
    footers: {
      default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
        children: [new TextRun({ children: [PageNumber.CURRENT], size: pt(9) })] })] }),
      first: new Footer({ children: [new Paragraph({ children: [] })] }),
    },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(outFile, buf); console.log("wrote", outFile); });
