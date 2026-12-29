const { check, assert } = require("./browser.cjs");
check("spaces", async (page) => {
  assert(
    await page.evaluate(
      () =>
        document.querySelector("nav").scrollHeight <=
        document.querySelector("nav").clientHeight,
    ),
  );
  for (const tab of await page.locator("nav button").all()) {
    await tab.click();
    await tab.locator('xpath=self::*[@aria-current="page"]').waitFor();
    assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth));
  }
  await page.click("[data-page=statements]");
  await page.waitForSelector("#records summary");
  assert.equal(await page.locator("#records summary").count(), 20);
  assert.match(await page.locator("#guide").innerText(), /^180 checks/);
  await page.click("#explorer button:nth-child(2)");
  assert.match(await page.locator("#guide").innerText(), /^112 checks/);
  await page.click("#explorer button:nth-child(3)");
  assert.match(await page.locator("#guide").innerText(), /^68 checks/);
  for (const key of ["politics", "business"]) {
    const button = page.locator(`[data-space="${key}"]`);
    assert(await button.isDisabled());
    assert.equal(await button.locator("em").innerText(), "Coming soon");
    await page.evaluate((hash) => (location.hash = hash), key);
    await page.waitForSelector("#board");
    assert(await page.locator("#explorer").isHidden());
    assert.equal(
      (await page.locator(".space.active").innerText()).trim(),
      "AI",
    );
    assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth));
  }
});

check(
  "local preview spaces",
  async (page) => {
    for (const name of ["Politics", "Business"]) {
      await page.locator(".space").filter({ hasText: name }).click();
      await page.waitForSelector("#explorer summary");
      await page.locator("#explorer summary").first().click();
      await page.waitForSelector("#records article a");
      assert(
        await page.evaluate(() => document.body.scrollWidth <= innerWidth),
      );
    }
    await page.click("#explorer button:nth-child(2)");
    assert.equal(await page.locator("#records article").count(), 21);
    await page.locator(".space").first().click();
    await page.waitForSelector("#board");
  },
  "../artifacts/preview.html",
);
