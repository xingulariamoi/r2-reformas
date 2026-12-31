const {chromium}=require('playwright'),assert=require('node:assert/strict');
const base=process.argv[2]||'http://127.0.0.1:8960';
const titulo='El oficio se ve en los detalles';
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try {
 for(const width of [390,1440,320,861]){
  const p=await browser.newPage({viewport:{width,height:920},hasTouch:width<600});
  p.setDefaultTimeout(7500);
  const errors=[];
  p.on('pageerror',err=>errors.push(err.message));
  await p.goto(base+'/');
  assert.equal(await p.locator('#oficio h2').innerText(),titulo);
  if(width<=860)await p.locator('#menu').click();
  const link=p.locator('nav a[href="/revista/"]');
  assert.equal(await link.innerText(),titulo);
  await link.click();
  assert.equal(await p.locator('h1').innerText(),titulo);
  assert.match(await p.locator('meta[name=robots]').getAttribute('content'),/noindex/);
  await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode()}))});
  assert.equal(await p.locator('[data-r2-comparador][data-activo]').count(),3);
  assert.equal(await p.locator('.pliego .credito').count(),3);
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width);
  assert(!/antes y después/i.test(await p.locator('h1,h2,h3,nav').allInnerTexts().then(a=>a.join(' '))));
  if([390,1440].includes(width))await p.screenshot({path:'pruebas/edicion-'+width+'.jpg',quality:85,fullPage:true});
  for(const [j,id] of ['galeria','dormitorio','patio'].entries()){
   await p.locator('.sumario a').nth(j).click();
   assert.equal(new URL(p.url()).hash,'#'+id);
   const area=p.locator('#'+id),range=area.locator('input');
   assert.equal(await range.inputValue(),j===1?'40':'50');
   await range.press('Home');assert.equal(await range.inputValue(),'0');
   await range.press('End');assert.equal(await range.inputValue(),'100');
   for(const v of ['100','0','50']){
    const b=area.locator('[data-valor="'+v+'"]');
    if(width<600)await b.tap();else await b.click();
    assert.equal(await range.inputValue(),v);
    assert.equal(await b.getAttribute('aria-pressed'),'true');
   }
   await range.press('ArrowRight');assert.equal(await range.inputValue(),'51');
   await area.locator('.volver').click();
  }
  if(width<=860)await p.locator('#menu').click();
  await p.locator('nav a[href="/trabajos-verticales/"]').click();
  assert.equal(await p.locator('h1').innerText(),'Trabajos verticales');
  await p.locator('main a.cta').click();
  assert.equal(await p.locator('#trabajo').inputValue(),'verticales');
  assert.deepEqual(errors,[]);
  console.log(width,'OK menú, sumario, tres comparadores, teclado y consulta verticales');
  await p.close();
 }
 const fallback=await browser.newPage({javaScriptEnabled:false,viewport:{width:360,height:800}});
 await fallback.goto(base+'/revista/');
 assert.equal(await fallback.locator('.r2-foto img:visible').count(),6);
 assert.equal(await fallback.locator('.r2-mandos:visible').count(),0);
 assert.equal(await fallback.evaluate(()=>document.documentElement.scrollWidth),360);
 assert(!(await (await fallback.request.get(base+'/sitemap.xml')).text()).includes('/revista/'));
 console.log('OK sin JS y fuera del sitemap');
 }finally{await browser.close()}
})();
