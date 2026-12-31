const {chromium}=require('playwright'), Axe=require('@axe-core/playwright').default,assert=require('node:assert/strict');
const config=require('../config.json'),base=process.argv[2]||'http://127.0.0.1:8953';
const paths=['/','/pintura/','/pladur/','/reforma-de-banos/','/reforma-de-cocinas/','/instalaciones-electricas/','/patios-de-luces/','/impermeabilizacion-de-tejados/','/reformas-integrales/','/trabajos-verticales/'];
const types=['','pintura','pladur','banos','cocinas','electricidad','patios','tejados','integral','verticales'];
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try {
 for(const width of [390,1440,320]){
 const ctx=await browser.newContext({viewport:{width,height:width===320?568:844},hasTouch:width<600});
 const p=await ctx.newPage();const errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 p.on('request',req=>{if(new URL(req.url()).hostname==='wa.me')errors.push('Salida inesperada')});
 const modal=p.locator('#consulta');
 const job=p.locator('#trabajo'),town=p.locator('#municipio');
 const check=async()=>{
  const url=new URL(await p.locator('#continuar').getAttribute('href'));
  assert.equal(url.origin,'https://wa.me');assert.equal(url.pathname,'/'+config.whatsapp);
  const msg=url.searchParams.get('text');
  assert.equal(msg,await p.locator('#borrador').innerText());
  assert(!/[\[\]]|undefined|null/.test(msg));
  assert(await modal.evaluate(e=>e.scrollWidth<=e.clientWidth));
  return msg;
 };
 for(const [i,path] of paths.entries()){
  await p.goto(base+path);
  const links=p.locator('a[aria-haspopup=dialog]');
  assert.equal(await links.count(),3);
  for(let n=0;n<3;n++){
   const link=links.nth(n);
   if(width<600)await link.tap();else {await link.focus();await p.keyboard.press('Enter')}
   assert(await modal.isVisible());assert(await town.evaluate(e=>document.activeElement===e));
   assert.equal(await job.inputValue(),!i&&n===1?'comunidad':types[i]);
   await check();
   if(i===0&&n===0){
    await job.selectOption('electricidad');await town.selectOption('Nigrán');
    const msg=await check();assert(msg.includes('eléctrica')&&msg.includes('Nigrán'));
    await p.screenshot({path:'pruebas/consulta-'+width+'.png'});
    const audit=await new Axe({page:p}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze();
    assert.deepEqual(audit.violations.map(v=>[v.id,v.nodes.map(n=>n.target)]),[]);
    for(const choice of await job.locator('option').evaluateAll(opts=>opts.map(o=>o.value))){
     await job.selectOption(choice);assert((await check()).includes('Nigrán'));
    }
    await town.selectOption('otro');await p.fill('#otro-municipio','O Porriño');await p.fill('#otro-trabajo','Pintura y pladur');
    assert((await check()).includes('Pintura y pladur. La obra es en O Porriño'));
    await p.fill('#otro-trabajo','Hola. ¿Se puede mover el fregadero?');
    assert.equal(await check(),'Hola. ¿Se puede mover el fregadero? La obra es en O Porriño.');
    await town.selectOption('Vigo');await job.selectOption('');assert(!(await check()).includes('Porriño'));
    assert.equal(await p.locator('#directo').getAttribute('href'),'https://wa.me/'+config.whatsapp);
   }
   if(n===0)await p.keyboard.press('Escape');else await p.locator('#cerrar').click();
   await p.waitForFunction(()=>!document.querySelector('dialog').open);
   // El evento close del diálogo se entrega de forma asíncrona.
   await p.waitForFunction(e=>document.activeElement===e,await link.elementHandle(),{timeout:1500});
   assert(await link.evaluate(e=>document.activeElement===e));
  }
 }
 assert.deepEqual(errors,[]);
 console.log(width,'30 accesos, revisión del mensaje y accesibilidad correctos');
 await ctx.close();
 }
 const p=await browser.newPage({javaScriptEnabled:false});
 await p.goto(base+'/instalaciones-electricas/');
 const url=new URL(await p.locator('main a.cta').getAttribute('href'));
 assert(url.searchParams.get('text').includes('eléctrica'));assert(!/[\[\]]/.test(url.searchParams.get('text')));
 console.log('Contacto sin JavaScript correcto, sin envíos');
 }finally{await browser.close()}
})();
