const { chromium } = require('playwright')
const assert = require('node:assert/strict')
;(async () => {
  const browser = await chromium.launch({executablePath:'/usr/bin/chromium', args:['--no-sandbox']})
  try {
    for (const width of [375,1280]) {
      const page = await browser.newPage({viewport:{width,height:840}})
      page.setDefaultTimeout(3000)
      const errors = []
      page.on('pageerror', e => errors.push(e))
      await page.setContent(require('node:fs').readFileSync('index.html','utf8'))
      assert(await page.evaluate(() => document.querySelector('nav').scrollHeight <= document.querySelector('nav').clientHeight))
      for (const tab of await page.locator('nav button').all()) {
        await tab.click()
        await tab.locator('xpath=self::*[@aria-current="page"]').waitFor()
        assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth))
      }
      for (const name of ['Politics','Business']) {
        await page.locator('.space').filter({hasText:name}).click()
        assert.equal(await page.locator('dialog h2').innerText(),name)
        await page.keyboard.press('Escape')
      }
      await page.click('.space.active')
      await page.waitForSelector('#board')
      assert.deepEqual(errors,[])
    }
  } finally { await browser.close() }
})()
