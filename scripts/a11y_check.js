// Accessibility check: axe-core (WCAG 2.0/2.1/2.2 A and AA rules) on the main pages, in light and dark themes,
// plus a check that the case table is present with JavaScript disabled. Fails on any serious or critical issue.
// Usage: node scripts/a11y_check.js http://localhost:8000
// Needs: playwright and @axe-core/playwright (installed outside the repo in CI; see .github/workflows/a11y.yml).
// Copyright (c) 2026 Social Impact Enterprises LLC. MIT License.
const { chromium } = require("playwright");
const { AxeBuilder } = require("@axe-core/playwright");

const base = (process.argv[2] || "http://localhost:8000").replace(/\/$/, "");
const pages = ["/", "/atcon", "/about", "/corrections", "/briefs/"];

(async () => {
  const browser = await chromium.launch();
  let failures = 0;
  for (const scheme of ["light", "dark"]) {
    for (const path of pages) {
      const ctx = await browser.newContext({ colorScheme: scheme });
      const page = await ctx.newPage();
      await page.goto(base + path, { waitUntil: "networkidle" });
      const r = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
      const bad = r.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
      failures += bad.length;
      console.log(`${scheme} ${path}: ${r.violations.length} issue(s), ${bad.length} serious or critical`);
      for (const v of bad) for (const n of v.nodes.slice(0, 5)) console.log(`  ${v.id} (${v.impact}): ${n.target.join(" ")}`);
      await ctx.close();
    }
  }
  const noJs = await browser.newContext({ javaScriptEnabled: false });
  const p = await noJs.newPage();
  await p.goto(base + "/");
  const rows = await p.locator("#caseRows tr").count();
  console.log(`no JavaScript: ${rows} case rows in the table`);
  if (rows === 0) failures++;
  await browser.close();
  process.exit(failures ? 1 : 0);
})();
