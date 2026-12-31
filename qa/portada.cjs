const {chromium}=require('playwright'),assert=require('node:assert/strict');
const base=process.argv[2]||'http://127.0.0.1:8968';
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try {
 for(const width of [390,320,1440,861,1850]){
  const mobile=width<600;
  const ctx=await browser.newContext({hasTouch:mobile,isMobile:mobile,viewport:{width,height:mobile?860:930},reducedMotion:'reduce'});
  const p=await ctx.newPage(),errors=[];
  p.setDefaultTimeout(9000);
  p.on('pageerror',e=>errors.push(e.message));
  p.on('response',r=>{if(r.status()>=400&&!r.url().includes('favicon'))errors.push(r.url())});
  await p.goto(base+'/');
  await p.evaluate(()=>document.fonts.ready);
  const input=p.locator('.deslizador'),mark=p.locator('.corte span'),ctrl=p.locator('.controls');
  assert.equal(await input.inputValue(),'50');
  assert.equal(await p.locator('[data-r2-slide]').count(),4);
  assert(!/generada con IA|simulación|ilustrativ[ao]/i.test(await p.content()));
  const hero=await input.boundingBox(),panel=await ctrl.boundingBox(),gauge=await p.locator('.potencia').boundingBox();
  assert(gauge.x+gauge.width<=panel.x || gauge.y+gauge.height<panel.y);
  if([390,1440].includes(width))await p.screenshot({path:'pruebas/inicio-'+width+'.png'});
  const touch=mobile?await ctx.newCDPSession(p):null;
  const y=Math.round(hero.y+hero.height*.44);
  const move=async(from,to)=>{
   if(mobile){
    const send=(type,x)=>touch.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x:Math.round(x),y}]});
    await send('touchStart',from);
    for(let i=1;i<=8;i++)await send('touchMove',from+(to-from)*i/8);
    await send('touchEnd',to);
   }else{
    await p.mouse.move(from,y);await p.mouse.down();await p.mouse.move(to,y,{steps:10});await p.mouse.up()
   }
  };
  assert.equal(await p.locator('[aria-current=true]').innerText(),'Baño');
  assert.equal(await p.locator('[data-r2-slide]:visible img[fetchpriority=high]').count(),2);
  await p.locator('[data-r2-slide]:visible img').evaluateAll(imgs=>Promise.all(imgs.map(img=>img.decode())));
  if([390,1440].includes(width))await p.screenshot({path:'pruebas/banera-'+width+'.png'});
  await move(width/2,1);
  assert(Number(await input.inputValue())>=99,'Al desplazar hacia la izquierda debe verse la ducha, '+width+' '+await input.inputValue());
  assert(await p.locator('.potencia strong').isVisible());
  assert.match(await p.locator('.potencia strong').innerText(),/R² Reformas\s+a otra potencia/);
  const l=await mark.boundingBox();
  assert(l.x>=0);
  if([390,1440].includes(width))await p.screenshot({path:'pruebas/plato-'+width+'.png'});
  await move(l.x+l.width/2,width-1);
  assert(Number(await input.inputValue())<=1);
  const r=await mark.boundingBox();assert(r.x+r.width<=width);
  assert(!await p.locator('.potencia strong').isVisible());
  await input.press('End');
  assert.equal(await input.inputValue(),'100');
  await input.press('ArrowRight');assert.equal(await input.inputValue(),'99');
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width);
  await p.goto(base+'/#bano');
  await p.reload();
  assert.equal(await p.locator('[aria-current=true]').innerText(),'Baño');
  assert.equal(await input.inputValue(),'50');
  assert.deepEqual(errors,[]);console.log(width, mobile?'arrastre táctil':'ratón','OK. Baño en ambas direcciones, controles, teclado y potencia');
  await ctx.close();
 }
 }finally{await browser.close()}
})();
