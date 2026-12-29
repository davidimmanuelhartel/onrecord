const { check, assert } = require("./browser.cjs");
check("evidence", async (p) => {
  await p.click('[data-page="pilot"]');
  assert.equal(await p.innerText("#shift"), "93 → 97 resolved forecasts");
  assert.equal(await p.locator("#people16 button").count(), 18);
  assert.equal(await p.innerText("#trackerCount"), "18 speakers · 276 reviews");
  for (const person of await p.locator("#people16 button").all()) {
    await person.click();
    assert(await p.locator("#panel article a").count());
    await p.keyboard.press("Escape");
  }
  await p.selectOption("#stage", "9");
  assert.deepEqual(await p.locator(".score").allTextContents(), [
    "96.6%",
    "84%",
    "30.8%",
  ]);
  await p.click("text=460 source checks");
  assert((await p.innerText("#panel")).includes("28/29"));
  await p.keyboard.press("Escape");
  await p.click("text=Earlier review ·");
  assert.equal(await p.locator(".evidence13").count(), 11);
  assert(await p.evaluate(() => panel.scrollWidth <= panel.clientWidth + 1));
  await p.keyboard.press("Escape");
  await p.selectOption("#stage", "7");
  assert.deepEqual(await p.locator(".score").allTextContents(), [
    "100%",
    "83.3%",
    "34.3%",
  ]);
  await p.selectOption("#stage", "8");
  assert.deepEqual(await p.locator(".score").allTextContents(), [
    "100%",
    "84%",
    "30.8%",
  ]);
  await p.click("nav [data-page=history]");
  await p.waitForSelector("#ledger");
  assert.equal(await p.locator("#ledger details").count(), 108);
  assert.equal(
    await p
      .locator("#ledger details")
      .filter({ hasText: "Targeted review" })
      .count(),
    6,
  );
});
