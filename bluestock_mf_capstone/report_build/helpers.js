const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun,
  Header, Footer, AlignmentType, LevelFormat, HeadingLevel, BorderStyle,
  WidthType, ShadingType, VerticalAlign, PageNumber, PageBreak, TableOfContents
} = require('docx');
const fs = require('fs');
const path = require('path');

const IMG = (name) => fs.readFileSync(path.join(__dirname, 'images', name));

const NAVY = "0F2A4A";
const TEAL = "0E7C7B";
const GOLD = "D9A441";
const MUTED = "6B7A8D";
const LIGHT = "EDF2F5";

// ── Helper functions ─────────────────────────────────────────────────────────
const PAGE_W = 12240, PAGE_H = 15840, MARGIN = 1440;
const CONTENT_W = PAGE_W - 2*MARGIN; // 9360

function h1(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(text)] });
}
function h2(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(text)] });
}
function h3(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(text)] });
}
function body(text, opts={}) {
  return new Paragraph({
    spacing: { after: 160 },
    children: [new TextRun({ text, ...opts })]
  });
}
function bullet(text, opts={}) {
  return new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { after: 60 },
    children: [new TextRun({ text, ...opts })]
  });
}
function caption(text) {
  return new Paragraph({
    spacing: { before: 60, after: 200 },
    alignment: AlignmentType.CENTER,
    children: [new TextRun({ text, italics: true, size: 18, color: MUTED })]
  });
}
function pageBreak() {
  return new Paragraph({ children: [new PageBreak()] });
}

const IMG_DIMS = JSON.parse(fs.readFileSync(path.join(__dirname, 'dims.json'), 'utf8'));

// Image paragraph - scaled to content width, preserving aspect ratio
function imagePara(filename, maxWidthIn=6.5, maxHeightIn=4.2) {
  const [dw, dh] = IMG_DIMS[filename];
  let w = maxWidthIn, h = maxWidthIn * dh / dw;
  if (h > maxHeightIn) { h = maxHeightIn; w = maxHeightIn * dw / dh; }
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 40 },
    children: [ new ImageRun({
      type: filename.endsWith('.png') ? 'png' : 'jpg',
      data: IMG(filename),
      transformation: { width: Math.round(w*96), height: Math.round(h*96) }
    })]
  });
}

// Simple data table builder
function dataTable(headerRow, rows, colWidths) {
  const totalW = colWidths.reduce((a,b)=>a+b,0);
  const border = { style: BorderStyle.SINGLE, size: 1, color: "CCCCCC" };
  const borders = { top: border, bottom: border, left: border, right: border };
  const mkCell = (text, isHeader, width) => new TableCell({
    borders,
    width: { size: width, type: WidthType.DXA },
    shading: isHeader ? { fill: "0F2A4A", type: ShadingType.CLEAR } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    verticalAlign: VerticalAlign.CENTER,
    children: [new Paragraph({
      children: [new TextRun({ text: String(text), bold: isHeader, color: isHeader ? "FFFFFF" : "1B2733", size: isHeader?20:20 })]
    })]
  });
  const headerTR = new TableRow({ children: headerRow.map((t,i)=>mkCell(t,true,colWidths[i])) });
  const dataTRs = rows.map((r,ri) => new TableRow({
    children: r.map((t,i)=>{
      const cell = mkCell(t,false,colWidths[i]);
      if (ri % 2 === 1) cell.options.shading = { fill: "F7F9FA", type: ShadingType.CLEAR };
      return cell;
    })
  }));
  return new Table({
    width: { size: totalW, type: WidthType.DXA },
    columnWidths: colWidths,
    rows: [headerTR, ...dataTRs]
  });
}

module.exports = { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun,
  Header, Footer, AlignmentType, LevelFormat, HeadingLevel, BorderStyle, WidthType, ShadingType,
  VerticalAlign, PageNumber, TableOfContents,
  NAVY, TEAL, GOLD, MUTED, LIGHT, PAGE_W, PAGE_H, MARGIN, CONTENT_W,
  h1, h2, h3, body, bullet, caption, pageBreak, imagePara, dataTable };
