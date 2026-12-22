/* Takes the test with keyboard and mouse in a real browser. node usertest/browser.cjs [engine] */
const assert = require("node:assert"), fs = require("node:fs"), os = require("node:os"), path = require("node:path"), { pathToFileURL } = require("node:url");
const { execFileSync } = require("node:child_process");
const engine = process.argv[2] || "chromium", launcher = require("playwright")[engine];
const address = pathToFileURL(path.join(__dirname, "index.html")).href;
const cases = JSON.parse(fs.readFileSync(path.join(__dirname, "cases.json"))).cases;
(async () => {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), "k0-")), browser = await launcher.launch(), problems = [], requests = [];
  const seen = { A: 0, B: 0 };
  for (const [group, locale] of [["A", "en-GB"], ["B", "it-IT"], ["B", "en-GB"], ["A", "it-IT"]]) {
    const page = await (await browser.newContext({ locale, viewport: { width: 375, height: 800 }, acceptDownloads: true })).newPage();
    page.on("pageerror", e => problems.push(e.message)); page.on("console", m => m.type() === "error" && problems.push(m.text()));
    page.on("request", r => !r.url().startsWith(address) && !r.url().startsWith("blob:") && requests.push(r.url()));
    await page.goto(address + "#" + group);
    await page.click("form button");
    assert.equal(await page.$("table"), null, "the test must not start without consent");
    await page.check("form input"); await page.click("form button");
    const claims = new Set();
    for (let i = 0; i < 6; i++) {
      const claim = await page.textContent("h1"), found = cases.find(c => Object.values(c.claim).includes(claim));
      claims.add(claim);
      assert.equal(await page.$$eval("tbody tr", r => r.length), 10);
      if (await page.$(".panel")) seen[group]++;
      await page.click("form button");
      assert.equal(await page.textContent("h1"), claim, "every question needs an answer");
      assert.ok(await page.textContent(".problem"));
      await page.check(`[name=origins][value=${group === "B" ? found.answer : "many"}]`);
      await page.check("[name=action][value=verify]"); await page.check("[name=proof][value=no]"); await page.check("[name=sure][value='3']");
      const [wide, width] = await page.evaluate(() => [document.documentElement.scrollWidth, innerWidth]);
      assert.ok(wide <= width, `the page scrolls sideways (${wide} over ${width})`);
      await page.click("form button");
    }
    assert.equal(claims.size, 6);
    await page.fill("#note", "È <b>chiaro</b>");
    const [download] = await Promise.all([page.waitForEvent("download"), page.click("#save")]);
    const file = path.join(folder, `answers-${group}-${locale}.json`);
    await download.saveAs(file);
    const saved = JSON.parse(fs.readFileSync(file));
    assert.deepEqual(Object.keys(saved), ["version", "participant", "group", "language", "answers", "note"]);
    assert.deepEqual([saved.group, saved.language, saved.answers.length, saved.note], [group, locale.slice(0, 2), 6, "È <b>chiaro</b>"]);
  }
  await browser.close();
  assert.deepEqual([seen, problems, requests], [{ A: 0, B: 12 }, [], []]);
  const python = process.env.PYTHON || "python3", out = JSON.parse(execFileSync(python, [path.join(__dirname, "score.py"), folder]));
  assert.ok(Math.abs(out.measures.origins.A - 2 / 6) < 1e-9 && out.measures.origins.B === 1);
  assert.match(out.verdict, /too few/);
  fs.rmSync(folder, { recursive: true });
  console.log(`${engine}: four participants, two languages, no network request, no error`);
})().catch(e => { console.error(e); process.exit(1); });
