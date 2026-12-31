const {chromium}=require('playwright'),assert=require('node:assert/strict');
const base=process.argv[2]||'http://127.0.0.1:8969';
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try {
 for(const [width,mode] of [[390,'movimiento'],[1440,'movimiento'],[390,'interrupción'],[390,'reducido']]){
  const p=await browser.newPage({viewport:{width,height:850},hasTouch:width<600,reducedMotion:mode==='reducido'?'reduce':'no-preference'});
  const errors=[];
  p.on('pageerror',err=>errors.push(err.message));
  await p.addInitScript(()=>{
   window.valores=[];
   const tomar=t=>{
    const a=document.querySelector('[data-r2-lista]'),v=a?.style.getPropertyValue('--division');
    if(v)window.valores.push([t,parseFloat(v),a.querySelector('.reloj b').innerText]);
    requestAnimationFrame(tomar);
   };
   requestAnimationFrame(tomar);
  });
  await p.goto(base+'/',{waitUntil:'domcontentloaded'});
  await p.locator('.deslizador').waitFor();
  assert.equal(await p.locator('[aria-current=true]').innerText(),'Baño');
  await p.locator('[data-r2-slide]:visible img').evaluateAll(imgs=>Promise.all(imgs.map(x=>x.decode())));
  if(mode==='interrupción'){
   await p.waitForFunction(()=>window.valores.some(([,v])=>v<47));
   const b=await p.locator('.deslizador').boundingBox();
   await p.touchscreen.tap(Math.round(b.width*.25),Math.round(b.y+b.height*.44));
  }
  await p.waitForFunction(()=>window.valores.length && window.valores.at(-1)[0]-window.valores[0][0]>2600);
  const a=await p.evaluate(()=>window.valores),v=a.map(r=>r[1]);
  assert.deepEqual(errors,[]);
  if(mode==='movimiento'){
   assert(Math.min(...v)<42 && Math.max(...v)>52);
   assert(v.at(-1)===50 && a.at(-1)[2]==='50%');
   assert(v.slice(-6).every(x=>x===50));
   assert(a.some(x=>x[2]==='60%'));
  }else if(mode==='reducido')assert(v.every(x=>x===50));
  else assert(v.slice(-6).every(x=>Math.abs(x-25)<=1));
  console.log(width,mode,'OK',Math.round(Math.min(...v)),Math.round(Math.max(...v)),a.at(-1)[2]);
  if(width===1440){
   for(const [hash,label] of Object.entries({salon:'Salón',cocina:'Cocina',estudio:'Estudio',bano:'Baño'})){
    await p.goto(base+'/#'+hash);
    await p.locator('[aria-current=true]').filter({hasText:label}).waitFor({timeout:4000});
   }
   console.log('Cuatro enlaces directos correctos');
  }
  await p.close();
 }
 }finally{await browser.close()}
})();
