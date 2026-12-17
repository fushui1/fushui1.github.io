// Render the public catalog cover with the same local type and artwork as the site.
const { chromium }=require('playwright')
const path=require('node:path')
;(async()=>{
  const browser=await chromium.launch()
  try {
    const p=await browser.newPage({viewport:{width:1200,height:630}})
    const root=path.resolve(__dirname,'..')
    await p.goto('file://'+root+'/index.html')
    await p.setContent(`<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="file://${root}/assets/site.css">
    <style>.banner{height:630px;display:grid}.hero{width:90%}.brand{margin-bottom:45px;font-size:36px}.hero h1{font-size:60px}.hero p{font-size:25px}</style>
    <div class="banner"><div class="wrap hero"><div><div class="brand"><img src="file://${root}/assets/mark.svg" width="54">Fushui</div>
    <h1>Apps &amp; extensions<br><em>for everyday work.</em></h1><p>Chrome · Edge · iPhone · Mac</p></div>
    <img class="desk" src="file://${root}/assets/desk.svg"></div></div>`)
    await p.screenshot({path:root+'/assets/catalog.png'})
  } finally {await browser.close()}
})()
