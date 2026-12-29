const { check, assert } = require("./browser.cjs");
check("rankings", async (p) => {
  await p.click('[data-page="pilot"]');
  assert(await p.evaluate(() => document.body.scrollWidth <= innerWidth));
  assert.deepStrictEqual(await p.locator(".score").allTextContents(), [
    "96.6%",
    "84%",
    "66.7%",
    "30.8%",
    "0%",
  ]);

  assert.deepEqual(
    await p.locator("#board tbody td:nth-child(5)").allTextContents(),
    ["28 / 29", "21 / 25", "2 / 3", "12 / 39", "0 / 1"],
  );
  assert.doesNotMatch(
    await p.innerText("#rankingsPage"),
    /early rates are unstable|Small sample/i,
  );
  for (const [stage, rates] of [
    ["7", ["100%", "83.3%", "34.3%"]],
    ["6", ["100%", "82.6%", "30%"]],
    ["5", ["100%", "81.8%", "30%"]],
    ["4", ["100%", "81%", "31%"]],
    ["3", ["100%", "78.9%", "28%"]],
    ["0", ["100%", "73.3%", "20%"]],
    ["1", ["100%", "76.5%", "20%"]],
    ["2", ["100%", "78.9%", "27.3%"]],
  ]) {
    await p.selectOption("#stage", stage);
    assert.deepStrictEqual(await p.locator(".score").allTextContents(), rates);
  }
  await p.click("text=Review progress");
  await p.click("text=See all new reviews");
  assert.equal(await p.locator("details").count(), 9);
  await p.keyboard.press("Escape");
  await p.click(".person");
  await p.waitForSelector("text=95% Wilson interval", {
    state: "attached",
  });
  await p.click("summary");
  assert((await p.locator("a:visible").count()) > 0);
  await p.selectOption("#compare", "M");
  await p.click("#versus button");
  await p.keyboard.press("Escape");
  await p.click("text=Explore monthly");
  await p.keyboard.press("Escape");
  for (let t of ["Markets", "Capability", "Adoption", "Delivery"]) {
    await p.selectOption("#topic", t);
    await p.selectOption("#period", "2025");
    assert.match(await p.innerText("#count"), /scored/);
    assert.equal(await p.innerText("#periodHeading"), "2025");
  }
  await p.click("text=Methodology");
});
