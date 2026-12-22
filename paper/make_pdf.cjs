/* paper.md to paper.pdf. node paper/make_pdf.cjs. Needs pandoc and playwright. */
const { execFileSync } = require("node:child_process");
const fs = require("node:fs"), path = require("node:path"), { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");
const site = "https://github.com/markfili-sketch/k0-shield/blob/main/";
const style = `
@page { size: A4; margin: 22mm 20mm }
body { font: 10.5pt/1.5 "Liberation Serif", "Times New Roman", serif; color: #191919 }
h1 { font-size: 19pt; line-height: 1.25; margin: 0 0 10pt } h2 { font-size: 13.5pt; margin: 18pt 0 5pt }
h1, h2 { break-after: avoid } p { margin: 0 0 7pt; orphans: 3; widows: 3 } a { color: inherit }
img { max-width: 100%; display: block; margin: 8pt auto 4pt } p:has(> img) { break-after: avoid; break-inside: avoid }
table { border-collapse: collapse; width: 100%; font-size: 8pt; line-height: 1.35; margin: 6pt 0 10pt; break-inside: avoid }
th, td { text-align: left; padding: 2.5pt 5pt 2.5pt 0; vertical-align: top; border-bottom: .5pt solid #ccc }
th { border-bottom: 1pt solid #191919 } tr { break-inside: avoid } col { width: auto !important }
math[display=block] { margin: 6pt 0 } code { font-size: 9pt }`;

(async () => {
  let html = execFileSync("pandoc", ["-f", "gfm+tex_math_dollars", "-t", "html", "--mathml", "paper.md"],
    { cwd: __dirname, encoding: "utf8" });
  // Links to files of the repository also work outside it.
  html = html.replace(/href="\.\.\/([^"]+)"/g, (_, file) => `href="${site}${file}"`);
  const page_file = path.join(__dirname, ".paper.html");
  fs.writeFileSync(page_file, `<!doctype html><html lang="en"><meta charset="utf-8"><title>Repetition or Confirmation?</title><style>${style}</style>${html}</html>`);
  const channel = process.env.CHROME_CHANNEL, browser = await chromium.launch(channel ? { channel } : {});
  const page = await browser.newPage();
  await page.goto(pathToFileURL(page_file).href);
  await page.pdf({ path: path.join(__dirname, "paper.pdf"), preferCSSPageSize: true, displayHeaderFooter: true,
    headerTemplate: "<span></span>", footerTemplate: '<div style="font-size:8px;width:100%;text-align:center"><span class="pageNumber"></span></div>' });
  await browser.close();
  fs.unlinkSync(page_file);
})();
