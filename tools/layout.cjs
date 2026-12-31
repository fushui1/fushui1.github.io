// Run from the site root with Playwright available and an external screenshot directory.
const {chromium}=require('playwright')
const path=require('node:path'),http=require('node:http'),fs=require('node:fs')
const output=process.argv[2]
const roots=[process.cwd(),path.resolve('../extension-studio/docs')]
const server=http.createServer((req,res)=>{
  let u=new URL(req.url,'http://localhost').pathname
  const project=u.startsWith('/extension-studio/')
  if(project)u=u.slice('/extension-studio'.length)
  if(u.endsWith('/'))u+='index.html'
  const file=path.join(roots[Number(project)],u)
  const mime={'.html':'text/html;charset=utf-8','.css':'text/css','.js':'text/javascript','.png':'image/png','.svg':'image/svg+xml','.webp':'image/webp'}
  fs.readFile(file,(err,bytes)=>{
    res.statusCode=err?404:200
    res.setHeader('Content-Type',mime[path.extname(file)]||'text/plain')
    res.end(bytes)
  })
})
server.listen(0,'127.0.0.1',async()=>{
  let browser
  try {
    const base='http://127.0.0.1:'+server.address().port
    browser=await chromium.launch()
    let checked=0,failed=0
    async function test(p,route,width=320,save='',colorScheme='light'){
      await p.setViewportSize({width,height:950})
      await p.emulateMedia({colorScheme})
      await p.goto(base+route,{timeout:90000})
      if(save) await p.screenshot({path:path.join(output,save+'.png')})
      if(route==='/'){
        await p.fill('#search input','csv')
        if(await p.locator('[data-item]:visible').count()<2)throw Error('Search')
        await p.fill('#search input','no__results_42')
        await p.click('#reset',{timeout:3000})
        if(await p.locator('[data-item][hidden]').count())throw Error('Reset')
      }
      const issues=await p.evaluate(()=>{
        document.querySelectorAll('details').forEach(d=>d.open=true)
        const broken=[...document.images].filter(i=>i.loading!=='lazy'&&!i.naturalWidth).map(i=>i.src)
        if(document.documentElement.scrollWidth>innerWidth+1)broken.push('scroll '+document.documentElement.scrollWidth)
        for (const e of document.querySelectorAll('.languages div, .card, .tabs a, header a, aside a')){
          const r=e.getBoundingClientRect()
          if(r.left< -1 || r.right>innerWidth+1)broken.push(e.className+Math.round(r.left))
        }
        return broken
      })
      if(issues.length){console.log('FAIL',route,width,issues);failed++}
      checked++
    }
    const p=await browser.newPage()
    for(const args of [['/',1350,'home'],['/',390,'mobile'],['/mac/',1280,'mac'],['/ios/drawpivot/',1280,'app'],['/ios/batchpetal/ja/support/',390,'jp','dark'],['/ios/chordharbor/zh-hans/support/',390,'ios-cn'],['/ios/roamquill/de/privacy/',320,'policy-de','dark'],['/ios/pt-br/',1280,'ios-br'],['/mac/commaloom/',1320,'csv'],['/extension-studio/',1340,'studio'],['/extension-studio/tablattice/guides/export-paginated-tables/',390,'guide']])await test(p,...args)
    if (!process.argv.includes('--quick')){
      let routes=roots.flatMap((root,i)=>fs.globSync('**/index.html',{cwd:root}).map(f=>(i?'/extension-studio/':'/')+f.slice(0,-10)))
      await Promise.all(Array.from({length:2},async()=>{
        const page=await browser.newPage()
        while(routes.length)await test(page,routes.shift())
      }))
    }
    console.log({checked,failed})
    if(failed)process.exitCode=1
  }catch(e){console.error(e);process.exitCode=1}finally{await browser?.close();server.close()}
})
