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
  for (const name of ["Politics", "Business"]) {
    await page.locator(".space").filter({ hasText: name }).click();
    assert.equal(await page.locator("dialog h2").innerText(), name);
    await page.keyboard.press("Escape");
  }
  await page.click(".space.active");
  await page.waitForSelector("#board");
});
