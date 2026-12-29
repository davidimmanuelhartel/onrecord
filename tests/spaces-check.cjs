const { check, assert } = require("./browser.cjs");
check("spaces", async (page) => {
  assert(
    await page.evaluate(
      () =>
        document.querySelector("nav").scrollHeight <=
        document.querySelector("nav").clientHeight,
    ),
  );
  assert(await page.locator("[data-page=statements].on").isVisible());
  assert(await page.locator("#records summary").first().isVisible());
  for (const tab of await page.locator("nav button").all()) {
    await tab.click();
    await tab.locator('xpath=self::*[@aria-current="page"]').waitFor();
    assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth));
  }
  await page.click("[data-page=statements]");
  await page.waitForSelector("#records summary");
  assert.equal(await page.locator("#records summary").count(), 22);
  assert.match(await page.locator("#guide").innerText(), /^425 checks/);
  await page.click("#explorer button:nth-child(2)");
  assert.match(await page.locator("#guide").innerText(), /^179 checks/);
  await page.click("#explorer button:nth-child(3)");
  assert.match(await page.locator("#guide").innerText(), /^246 checks/);
  await page.click("#sample30");
  assert.equal(await page.locator("#records summary").count(), 2);
  assert.match(await page.innerText("#guide"), /^61 checks/);
  await page.click('#explorer [data-index="1"]');
  assert.equal(await page.locator("#records summary").count(), 2);
  assert.match(await page.innerText("#records"), /Elon Musk/);
  const su = page.locator("#records details").filter({ hasText: "Lisa Su" });
  assert.match(await su.innerText(), /29 \/ 32/);
  await su.locator("summary").click();
  await su.locator("article").first().waitFor();
  assert.equal(await su.locator("article").count(), 32);
  assert.equal(
    await su.locator("article").filter({ hasText: "Miss" }).count(),
    3,
  );
  await page.click('#explorer [data-index="0"]');
  assert.equal(await page.locator("#records summary").count(), 10);
  assert.equal(await page.evaluate(() => location.hash), "#statements/30");
  const ranks = page.locator("#records .rankNumber");
  assert.deepEqual(await ranks.allTextContents(), [
    "1",
    "1",
    "1",
    "1",
    "5",
    "5",
    "7",
    "8",
    "9",
    "10",
  ]);
  const simon = page
    .locator("#records details")
    .filter({ hasText: "Simon Willison" });
  await simon.locator("summary").click();
  await simon.locator("article").first().waitFor();
  assert.equal(await simon.locator("article").count(), 31);
  assert.equal(
    await simon.locator("article").filter({ hasText: "Contradicted" }).count(),
    1,
  );
  assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth));
  await page.fill("#minChecks", "31");
  assert.equal(await page.locator("#records summary").count(), 4);
  await page.fill("#minChecks", "99");
  assert.match(await page.innerText("#records"), /No matches/);
  await page.click("#showAll");
  assert.equal(await page.locator("#records summary").count(), 22);
  await page.evaluate(() => {
    location.hash = "statements/30/facts";
  });
  await page.waitForSelector("#sample30[aria-pressed=true]");
  assert.equal(await page.inputValue("#minChecks"), "30");
  assert.equal(await page.locator("#records summary").count(), 2);
  for (const key of ["politics", "business"]) {
    const button = page.locator(`[data-space="${key}"]`);
    assert(await button.isDisabled());
    assert.equal(await button.locator("em").innerText(), "Coming soon");
    await page.evaluate((hash) => (location.hash = hash), key);
    await page.waitForSelector("#records summary");
    assert(await page.locator("#explorer").isVisible());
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
    await page.waitForSelector("#records summary");
  },
  "../artifacts/preview.html",
);
