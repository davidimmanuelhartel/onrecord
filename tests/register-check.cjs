const { check, assert } = require("./browser.cjs");
check("register", async (p) => {
  await p.click('[data-page="pilot"]');
  for (const name of [
    "Mark Zuckerberg",
    "Rodney Brooks",
    "Mitchell Kapor",
    "Ray Kurzweil",
  ]) {
    await p.locator("#newPeople button").filter({ hasText: name }).click();
    await p.waitForSelector("#registerList details[open] a");
    assert.equal(await p.inputValue("#regPerson"), name);
    await p.click("nav [data-page=pilot]");
    await p.waitForSelector("#board");
  }
  await p.click("#regNav");
  await p.waitForSelector("#registry details");
  let check = async (n) =>
    assert.equal(await p.locator("#registry details").count(), n);
  await check(17);
  await p.click("#registry summary");
  assert(await p.evaluate(() => document.body.scrollWidth <= innerWidth));
  await p.selectOption("#regYear", "2026");
  await check(6);
  await p.selectOption("#regPerson", "Sam Altman");
  await check(1);
  await p.click("text=Needs protocol >> nth=0");
  await check(18);
  await p.click(".metrics button:last-child");
  await check(20);
  await p.click("#nextReg");
  await p.selectOption("#regFlag", "Scheduled");
  await check(8);
  await p.fill("#regSearch", "Dojo");
  await check(1);
  await Promise.all([p.waitForEvent("download"), p.click("text=Export CSV")]);
  await p.click(".metrics button:nth-child(3)");
  await check(4);
  await p.selectOption("#regPerson", "Ray Kurzweil");
  await check(1);
  await p.click("text=All records");
  await p.selectOption("#regFlag", "Source pending");
  await check(1);
  for (let page of ["history", "methodology", "coverage", "submit"]) {
    await p.click('[data-page="' + page + '"]');
    await p.waitForFunction(
      (page) => document.querySelector("nav .on").dataset.page === page,
      page,
    );
    assert(await p.isVisible("#reader h2"));
    if (page === "submit") {
      const options = p.locator('#tip select[name="person"] option');
      assert.equal(new Set(await options.allTextContents()).size, 22);
    }
    assert(!(await p.isVisible("dialog")));
    assert(
      await p.evaluate(() => document.body.scrollWidth <= innerWidth),
      page,
    );
  }
  await p.click("nav [data-page=pilot]");
  await p.waitForSelector("#board");
  assert.equal(await p.locator(".score").count(), 5);
});
