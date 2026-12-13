// Rebuild the report and its interactive depth panel from the frozen experiment.
// Dependencies: playwright, pdf-lib. Install Chromium with "npx playwright install chromium"
// or set CHROME_BIN to a local Chrome executable. Run: node report/build_pdf.cjs
// Use --short for the three-page version, --both for the two Russian reports,
// or --english for the English report with English statistics and the shared Russian explorer.
// Build and layout checks prepared with OpenAI Codex (https://openai.com/codex/).
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');
const { PDFDocument, PDFDict, PDFHexString, PDFName } = require('pdf-lib');

const projectTitle = 'The Impact of Short-Dated Option Hedging on the Stability of an Agent-Based Market';
const report = __dirname;
const RU = require('./Report.ru.json');
const project = path.dirname(report);
const experiments = path.join(project, 'comparison/hedge-frequency-and-rv');
const english = process.argv[2] === '--english';
const source = path.join(report, english ? 'Report.html' : RU.full_manuscript);
const output = path.join(project, 'output/pdf', english ? '0DTE Hedging Report.pdf' : RU.full_pdf);
const shortSource = path.join(report, RU.short_manuscript);
const shortOutput = path.join(project, RU.short_pdf_path);
const fullTable = path.join(project, 'output/H3-depth.html');
const testTables = english ? 'Tests-en.html' : 'Tests-ru.html';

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
    const values = (data[depth] ??= [english ? depth : depth.replace('.', ','), Array(32).fill(null)])[1];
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

// Chromium can omit the space at a wrapped heading in the PDF bookmarks.
// Restore title strings, retaining the existing targets and hierarchy.
function labelBookmarks(doc, headings) {
  const items = [];
  function visit(node) {
    while (node) {
      items.push(node);
      visit(node.lookupMaybe(PDFName.of('First'), PDFDict));
      node = node.lookupMaybe(PDFName.of('Next'), PDFDict);
    }
  }
  const root = doc.catalog.lookup(PDFName.of('Outlines'), PDFDict);
  visit(root.lookup(PDFName.of('First'), PDFDict));
  if (items.length !== headings.length) throw new Error('Incomplete PDF outline');
  const title = PDFName.of('Title');
  items.forEach((item, i) => {
    // CSS uses uppercase on the first part label, unlike the source text.
    const flat = s => s.normalize('NFC').toUpperCase().replace(/\s+/g, '');
    if (flat(item.lookup(title).decodeText()) !== flat(headings[i]))
      throw new Error('Unexpected PDF heading ' + headings[i]);
    item.set(title, PDFHexString.fromText(headings[i]));
  });
}

async function printReport(html, input, isShort) {
  const browser = await chromium.launch({ executablePath: process.env.CHROME_BIN || undefined });
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', err => errors.push(String(err)));
    page.on('requestfailed', request => errors.push('Missing asset ' + request.url()));
    await page.emulateMedia({ media: 'print' });
    // Serve this snapshot at its real file URL so relative assets and anchors resolve.
    const url = pathToFileURL(input).href;
    await page.route(url, route => route.fulfill({ contentType: 'text/html; charset=utf-8', body: html }));
    await page.goto(url, { waitUntil: 'load' });
    if (!isShort) {
      // A local file URL may bypass routing, depending on the browser build.
      const snapshot = html.match(/id="depth-values">([\s\S]+?)<\/script>/)[1];
      const loaded = () => page.locator('#depth-values').textContent();
      if (await loaded() !== snapshot) await page.setContent(html, { waitUntil: 'load' });
      if (await loaded() !== snapshot) throw new Error('Stale HTML depth table');
    }
    await page.evaluate(async () => {
      await Promise.all([...document.images].map(image => image.decode()));
      await document.fonts.ready;
    });
    if (errors.length) throw new Error(errors.join('\n'));
    const { pageCount, headings } = await page.evaluate(short => {
      const pages = [...document.querySelectorAll('section.page')];
      const ids = [...document.querySelectorAll('[id]')].map(node => node.id);
      if (ids.length !== new Set(ids).size) throw new Error('Duplicate HTML destination');
      for (const a of document.querySelectorAll('a[href^="#"]')) {
        if (!document.getElementById(a.hash.slice(1))) throw new Error('Broken anchor ' + a.hash);
      }
      for (const [i, sheet] of pages.entries()) {
        if (sheet.classList.contains('cover')) continue;
        const body = sheet.querySelector(short ? 'main' : '.body');
        const footer = sheet.querySelector(short ? 'footer' : '.foot');
        if (footer.lastElementChild.textContent.trim() !== (i+1) + ' / ' + pages.length)
          throw new Error('Wrong folio on page ' + (i+1));
        const floor = footer.getBoundingClientRect().top;
        const bounds = body.getBoundingClientRect();
        for (const el of body.querySelectorAll('table,td,th,h1,h2,h3,p,pre,figure,img,figcaption,.katex-display')) {
          const rect = el.getBoundingClientRect();
          if (rect.width === 0) continue;
          if (rect.bottom > floor - 7 || rect.right > bounds.right + 2 ||
              rect.left < bounds.left - 2 || el.scrollWidth > el.clientWidth + 2)
            throw new Error('Content overflow on page ' + (i+1) + ' near ' + el.textContent.slice(0,55));
        }
      }
      if (short) {
        if (pages.length !== 3) throw new Error('The short report must occupy three pages');
      } else {
        const choices = [...document.querySelectorAll('#depth-panel .depth-choices button')];
        const depths = JSON.parse(document.getElementById('depth-values').textContent);
        if (choices.length !== 40 || new Set(choices.map(b => b.dataset.depth)).size !== 40 ||
            choices.some(b => !depths[b.dataset.depth] || b.getClientRects().length))
          throw new Error('Depth controls must be available in HTML only');
        for (const row of document.querySelectorAll('#contents .toc tbody tr')) {
          const [label, range] = row.querySelectorAll('a');
          const target = document.getElementById(label.hash.slice(1));
          if (label.hash !== range.hash || pages.indexOf(target)+1 !== parseInt(range.textContent, 10))
            throw new Error('Incorrect contents entry ' + label.textContent);
        }
        if (document.getElementById('depth-reading').textContent !== '1×')
          throw new Error('Unexpected default depth');
        if (document.querySelectorAll('.size-detail tbody tr').length !== 36 ||
            new Set([...document.querySelectorAll('#research a.paper, #measuring a.paper')].map(a => a.hash)).size !== 11 ||
            document.querySelectorAll('.extra-tests tbody tr').length !== 36 ||
            document.querySelectorAll('#cover .author-name').length !== 3)
          throw new Error('Incomplete sensitivity appendix or literature review');
        if (document.querySelector('.katex-error')) throw new Error('Unrendered formula');
      }
      const headings = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')]
        .map(h => h.textContent.trim().replace(/\s+/g, ' '));
      return { pageCount: pages.length, headings };
    }, isShort);
    const bytes = await page.pdf({
      preferCSSPageSize: true, printBackground: true, displayHeaderFooter: false, outline: true, tagged: true,
    });
    const doc = await PDFDocument.load(bytes, { updateMetadata: false });
    if (doc.getPageCount() !== pageCount) throw new Error('Unexpected PDF pagination');
    if (headings[0] !== projectTitle)
      throw new Error('The report cover must use the approved project title.');
    labelBookmarks(doc, headings);
    doc.setAuthor('Kondratev Makar, Charikov Nikita, Velikih Igor');
    doc.setLanguage(english ? 'en-US' : 'ru-RU');
    doc.setTitle(projectTitle);
    doc.setSubject(projectTitle);
    doc.setKeywords(english ? ['0DTE', 'SPY', 'agent-based model', 'hedging', 'volatility']
                            : ['0DTE', 'SPY', RU.agent_based_model, RU.hedging, RU.volatility]);
    if (isShort) return await doc.save();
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
    const explorer = fs.readFileSync(fullTable);
    if (!explorer.includes('id="tab3"') || !explorer.includes('"mix":{'))
      throw new Error('Expected the three-tab depth explorer with fixed buyer counts.');
    await doc.attach(explorer, 'H3-depth.html', {
      mimeType: 'text/html', description: english ? 'Interactive market depth and dealer composition tables (Russian)'
                                                 : RU.explorer_description,
    });
    await doc.attach(fs.readFileSync(path.join(report, testTables)), testTables, {
      mimeType: 'text/html', description: english ? 'Supplementary statistical tests' : RU.tests_description,
    });
    return doc.save();
  } finally {
    await browser.close();
  }
}

async function buildFull() {
  const old = fs.readFileSync(source, 'utf8');
  const tag = /(<script type="application\/json" id="depth-values">)[\s\S]*?(<\/script>)/;
  if (!tag.test(old)) throw new Error('Expected depth-values snapshot in report');
  const data = depthData();
  const snapshot = Object.entries(data).sort(([a], [b]) => +a - +b)
    .map(([depth, values]) => JSON.stringify(depth) + ':' + JSON.stringify(values)).join(',\n');
  const html = old.replace(tag, (_, start, end) => start + '{\n' + snapshot + '\n}' + end);
  const pdf = await printReport(html, source, false);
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
async function buildShort() {
  const html = fs.readFileSync(shortSource, 'utf8');
  const pdf = await printReport(html, shortSource, true);
  const temp = fs.mkdtempSync(path.join(path.dirname(shortOutput), '.short-'));
  try {
    fs.writeFileSync(path.join(temp, 'short.pdf'), pdf);
    if (fs.readFileSync(shortSource, 'utf8') !== html) throw new Error('Short HTML changed during print');
    fs.renameSync(path.join(temp, 'short.pdf'), shortOutput);
  } finally {
    fs.rmSync(temp, { recursive: true, force: true });
  }
}
async function main() {
  const mode = process.argv[2] || '--full';
  if (!['--full', '--short', '--both', '--english'].includes(mode)) throw new Error('Use --full, --short, --both or --english');
  fs.mkdirSync(path.dirname(output), { recursive: true });
  if (mode !== '--short') await buildFull();
  if (mode === '--short' || mode === '--both') await buildShort();
}
main().catch(err => { console.error(err); process.exitCode = 1; });
