const {chromium}=require('playwright'),assert=require('node:assert/strict');
const base=process.argv[2]||'http://127.0.0.1:8952';
(async()=>{
const browser=await chromium.launch({channel:'chrome',headless:true});
try{
 for(let width of [955,390,320,768,1440,1920]){
 const ctx=await browser.newContext({viewport:{width,height:width<600?844:920},hasTouch:width<800,reducedMotion:'reduce'});
 const p=await ctx.newPage();await p.goto(base+'/');
 await p.evaluate(()=>document.fonts.ready);
 const current=async i=>{
  assert.equal(await p.locator('[data-r2-slide]:visible').count(),1);
  assert.equal(await p.locator('[data-r2-ir][aria-current=true]').getAttribute('data-r2-ir'),String(i));
  assert.equal(await p.locator('[data-r2-estado]').textContent(),'Imagen '+(i+1)+' de 3');
  await p.locator('[data-r2-slide]:visible img').evaluate(i=>i.decode());
  const rect=await p.locator('[data-r2-slide]:visible img').boundingBox();assert.equal(rect.width,width);
  const title=await p.locator('h1').boundingBox();assert(title.y>=rect.y&&title.y+title.height<=rect.y+rect.height);
  const controls=await p.locator('.controls').boundingBox();assert(controls.x>=title.x+title.width||controls.y+controls.height<=title.y);
  if(width==390||width==955)await p.screenshot({path:'pruebas/galeria-'+width+'-'+i+'.jpg',quality:90});
 };
 await current(0);
 let next=p.locator('[data-r2-next]');
 await next.focus();await p.keyboard.press('Enter');await current(1);
 await p.keyboard.press('End');await current(2);await p.keyboard.press('ArrowRight');await current(0);
 assert(await next.evaluate(e=>document.activeElement===e));
 await p.locator('[data-r2-prev]').click();await current(2);
 if(width<800)await p.locator('[data-r2-ir="1"]').tap();else await p.locator('[data-r2-ir="1"]').click();
 await current(1);
 assert(await p.locator('.controls button').evaluateAll(bs=>bs.every(b=>b.offsetHeight>=44&&b.offsetWidth>=44)));
 for(const dest of ['reforma-de-banos','patios-de-luces','tejados']){
 await p.locator('.quick a[href*="'+dest+'"]').click();assert(p.url().includes(dest));
 await p.locator('.trail a').click();assert(p.url().endsWith('#servicios'));
 }
 await ctx.close();console.log(width,'galería y accesos correctos');
 }
 const ctx=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
 const p=await ctx.newPage();await p.goto(base+'/');assert.equal(await p.locator('[data-r2-slide]:visible').count(),3);assert.equal(await p.locator('.controls:visible').count(),0);assert(await p.locator('nav').isVisible());console.log('Sin JavaScript, 3 imágenes y menú disponibles');
}finally{await browser.close()}
})()
