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
  assert.equal(await p.locator('[data-r2-estado]').textContent(),['Baño','Salón','Cocina','Estudio'][i]+' · Imagen '+(i+1)+' de 4');
  await p.locator('[data-r2-slide]:visible img').evaluateAll(imgs=>Promise.all(imgs.map(i=>i.decode())));
  const rect=await p.locator('[data-r2-slide]:visible img:first-child').boundingBox();assert.equal(rect.width,width);
  const title=await p.locator('h1').boundingBox();assert(title.y>=rect.y&&title.y+title.height<=rect.y+rect.height);
  const controls=await p.locator('.controls').boundingBox();assert(controls.x>=title.x+title.width||controls.y+controls.height<=title.y||controls.y>=title.y+title.height);
  if(width==390||width==955)await p.screenshot({path:'pruebas/galeria-'+width+'-'+i+'.jpg',quality:90});
 };
 const slide=p.locator('.deslizador');
 const scene=p.locator('.scene');
 const check=async(i)=>{
  await p.locator('[data-r2-ir="'+i+'"]').click();await current(i);
  const rect=await slide.boundingBox();
  assert.equal(await slide.inputValue(),'50');
  if(width<800)await p.touchscreen.tap(Math.round(rect.x+rect.width*.2),Math.round(rect.y+rect.height*.44));
  else{
   await p.mouse.move(rect.x+rect.width*.5,rect.y+rect.height*.44);
   await p.mouse.down();await p.mouse.move(rect.x+rect.width*.2,rect.y+rect.height*.44,{steps:10});await p.mouse.up()
  }
  assert(Math.abs(Number(await slide.inputValue())-80)<2,await slide.inputValue());
  assert.equal(await p.locator('.reloj b').innerText(),(await slide.inputValue())+'%');
  await slide.press('Home');assert.equal(await slide.inputValue(),'0');
  await slide.press('End');assert.equal(await slide.inputValue(),'100');
  assert(await p.locator('.potencia strong').isVisible());
  if(i===0 && [390,955].includes(width))await p.screenshot({path:'pruebas/ducha-'+width+'.jpg',quality:90});
 };
 await current(0);
 for(const i of [3,2,1,0])await check(i);
 let next=p.locator('[data-r2-next]');
 await next.focus();await p.keyboard.press('Enter');await current(1);
 await p.keyboard.press('End');await current(3);await p.keyboard.press('ArrowRight');await current(0);
 assert(await next.evaluate(e=>document.activeElement===e));
 await p.locator('[data-r2-prev]').click();await current(3);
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
 const p=await ctx.newPage();await p.goto(base+'/');assert.equal(await p.locator('[data-r2-slide]:visible').count(),4);assert.equal(await p.locator('.controls:visible').count(),0);assert(await p.locator('nav').isVisible());console.log('Sin JavaScript, 4 imágenes y menú disponibles');
}finally{await browser.close()}
})()
