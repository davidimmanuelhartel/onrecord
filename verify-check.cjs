const {chromium}=require('playwright'),assert=require('assert')
;(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox']})
try{for(const width of [375,1280]){
const p=await b.newPage({viewport:{width,height:820}})
await p.setContent(require('fs').readFileSync('index.html','utf8'))
assert.deepEqual(await p.locator('#vresults strong').allTextContents(),['30.4%','24.6%','9.3%']);for(let i=0;i<3;i++){await p.locator('#vresults button').nth(i).click();assert.equal(await p.locator('dialog blockquote').count(),[1,8,2][i]);await p.keyboard.press('Escape')}
for(const mode of ['expanded','matched','signal','Captured','Cue']){await p.selectOption('#vgroup',mode);assert.equal(await p.locator('#vresults article').count(),3);assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth))}
for(const [group,expected] of Object.entries({Combined:['87.5%','73.0%','64.6%'],Historical:['87.5%','85.7%','79.4%'],Open:['87.5%','33.3%','28.6%']})){
await p.selectOption('#vgroup',group)
assert.deepEqual(await p.locator('.vrow strong').allTextContents(),expected)
assert.deepEqual(await p.locator('.score').allTextContents(),['96.6%','84%','66.7%','30.8%','0%'])
assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth))
}
}}finally{await b.close()}})()
