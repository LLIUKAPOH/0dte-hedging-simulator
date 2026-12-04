// Rebuild the report and its interactive depth panel from the frozen experiment.
// Dependencies: playwright, pdf-lib. Install Chromium with "npx playwright install chromium"
// or set CHROME_BIN to a local Chrome executable. Run: node report/build_pdf.cjs
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');
const { PDFDocument, PDFDict, PDFName } = require('pdf-lib');

const report = __dirname;
const project = path.dirname(report);
const experiments = path.join(project, 'comparison/hedge-frequency-and-rv');
const source = path.join(report, 'Отчёт.html');
const output = path.join(project, 'output/pdf/Отчёт — хеджирование опционов 0DTE.pdf');
const fullTable = path.join(experiments, 'h3-rv-depth/Глубина и хедж.html');

function depthData() {
  // All fields in this project's summary are numeric or single-word categories.
  const [header, ...rows] = fs.readFileSync(path.join(experiments, 'h3-schedule-grid-replication/summary.csv'), 'utf8')
    .trim().split(/\r?\n/);
  const names = header.split(',');
  const intervals = [1, 3, 5, 15];
  const data = {};
  for (const row of rows) {
    const fields = row.split(',');
    if (fields.length !== names.length) throw new Error('Unexpected summary.csv record');
    const r = Object.fromEntries(names.map((name, i) => [name, fields[i]]));
    if (r.clock !== 'pooled') continue;
    const depth = String(Number(r.depth));
    const gamma = Number(r.gamma), hedge = intervals.indexOf(+r.hedge), rv = intervals.indexOf(+r.rv_minutes);
    if (![1, -1].includes(gamma) || hedge < 0 || rv < 0 || +r.n !== 256 || !Number.isFinite(+r.mean_pp)) {
      throw new Error('Unexpected pooled experiment configuration');
    }
    const values = (data[depth] ??= [depth.replace('.', ','), Array(32).fill(null)])[1];
    const index = (gamma === 1 ? 0 : 16) + 4 * hedge + rv;
    if (values[index] !== null) throw new Error('Duplicate pooled cell');
    if (!['lower', 'higher', 'inconclusive'].includes(r.direction)) throw new Error('Unknown test outcome');
    values[index] = [+r.wins, +r.mean_pp, r.direction];
  }
  if (Object.keys(data).length !== 40 || !data['1'] || Object.values(data).some(([, cells]) => cells.includes(null))) {
    throw new Error('Incomplete depth grid');
  }
  return data;
}

async function printReport(html) {
  const browser = await chromium.launch({ executablePath: process.env.CHROME_BIN || undefined });
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', err => errors.push(String(err)));
    await page.goto(pathToFileURL(source).href);
    await page.emulateMedia({ media: 'print' });
    await page.setContent(html, { waitUntil: 'load' });
    await page.evaluate(async () => {
      await Promise.all([...document.images].map(image => image.decode()));
      await document.fonts.ready;
    });
    if (errors.length) throw new Error(errors.join('\n'));
    const pageCount = await page.evaluate(() => {
      const links = [...document.querySelectorAll('#depth-panel .depth-choices a')];
      if (links.length !== 40 || links.some(a => !document.getElementById(a.hash.slice(1)))) {
        throw new Error('Every depth must link to its rows in the PDF atlas');
      }
      return document.querySelectorAll('section.page').length;
    });
    const bytes = await page.pdf({
      preferCSSPageSize: true, printBackground: true, displayHeaderFooter: false, outline: true, tagged: true,
    });
    const doc = await PDFDocument.load(bytes, { updateMetadata: false });
    if (doc.getPageCount() !== pageCount) throw new Error('Unexpected PDF pagination');
    // Preview resolves explicit page destinations more reliably than Chromium's named links.
    const named = doc.catalog.lookup(PDFName.of('Dests'), PDFDict);
    for (const pdfPage of doc.getPages()) {
      for (const ref of pdfPage.node.Annots()?.asArray() || []) {
        const annotation = doc.context.lookup(ref, PDFDict);
        const destination = annotation.get(PDFName.of('Dest'));
        if (destination instanceof PDFName) {
          const target = named.get(destination);
          if (!target) throw new Error('Missing PDF destination ' + destination);
          annotation.set(PDFName.of('Dest'), target);
        }
      }
    }
    await doc.attach(fs.readFileSync(fullTable), 'H3-depth.html', {
      mimeType: 'text/html', description: 'Полная интерактивная таблица H3 и графики по глубине рынка',
    });
    return doc.save();
  } finally {
    await browser.close();
  }
}

async function main() {
  const old = fs.readFileSync(source, 'utf8');
  const tag = /(<script type="application\/json" id="depth-values">)[\s\S]*?(<\/script>)/;
  if (!tag.test(old)) throw new Error('Expected depth-values snapshot in report');
  const data = depthData();
  const snapshot = Object.entries(data).sort(([a], [b]) => +a - +b)
    .map(([depth, values]) => JSON.stringify(depth) + ':' + JSON.stringify(values)).join(',\n');
  const html = old.replace(tag, (_, start, end) => start + '{\n' + snapshot + '\n}' + end);
  const pdf = await printReport(html);
  const temp = fs.mkdtempSync(path.join(path.dirname(output), '.build-'));
  try {
    fs.writeFileSync(path.join(temp, 'report.pdf'), pdf);
    if (fs.readFileSync(source, 'utf8') !== old) throw new Error('HTML changed during print');
    if (html !== old) {
      fs.writeFileSync(path.join(temp, 'report.html'), html);
      fs.renameSync(path.join(temp, 'report.html'), source);
    }
    fs.renameSync(path.join(temp, 'report.pdf'), output);
  } finally {
    fs.rmSync(temp, { recursive: true, force: true });
  }
}
main().catch(err => { console.error(err); process.exitCode = 1; });
