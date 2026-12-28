const { chromium } = require("playwright");
const { existsSync, readFileSync } = require("node:fs");
const { resolve } = require("node:path");
const assert = require("node:assert/strict");
const { test } = require("node:test");
const html = readFileSync(resolve(__dirname, "../dist/index.html"), "utf8");

function check(name, run) {
  for (const width of [375, 1280]) {
    test(name + " at " + width + "px", async (t) => {
      const browser = await chromium.launch({
        executablePath:
          process.env.CHROMIUM ||
          (existsSync("/usr/bin/chromium") ? "/usr/bin/chromium" : undefined),
      });
      t.after(() => browser.close());
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      const errors = [];
      page.on("pageerror", (error) => errors.push(error.message));
      page.setDefaultTimeout(5000);
      await page.setContent(html);
      await run(page, width);
      assert.deepEqual(errors, []);
    });
  }
}
module.exports = { check, assert };
