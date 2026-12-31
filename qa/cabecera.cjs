const {chromium}=require('playwright'),assert=require('node:assert/strict');
const base=process.argv[2]||'http://127.0.0.1:8954';
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try {
 const p=await browser.newPage();
 await p.goto(base+'/');
 await p.evaluate(()=>document.fonts.ready);
 assert.equal(await p.locator('.nav-integral').textContent(),'Reformas integrales');
 const size=width=>p.setViewportSize({width,height:840});
 for(const w of [320,360,375,390,540,570,571,580,600,768,820,860,861,880,940,941,955,1024,1031,1051,1101,1140,1280,1440,1920]){
  await size(w);
  if([861,955,1031,1101,1440].includes(w))await p.screenshot({path:'pruebas/barra-'+w+'.png',clip:{x:0,y:0,width:w,height:102}});
  const x=await p.evaluate(()=>({width:document.documentElement.scrollWidth,
    integral:[...document.querySelectorAll('.bar a[href="/reformas-integrales/"]')].filter(a=>a.offsetWidth).length,
    electric:[...document.querySelectorAll('.bar a[href="/instalaciones-electricas/"]')].filter(a=>a.offsetWidth).length,
    overflow:[...document.querySelectorAll('.bar a, .bar button,.lema')].filter(a=>{
      if(!a.offsetWidth)return false;
      const rect=a.getBoundingClientRect();
      if(rect.left<0||rect.right>innerWidth)return true;
      // Medir el texto, ya que las flechas giran y el logo recorta el margen blanco.
      return [...a.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).some(n=>{
       const range=document.createRange();range.selectNode(n);
       const text=range.getBoundingClientRect();
       return text.left<rect.left-1 || text.right>rect.right+1;
      });
    }).map(a=>a.className)}));
  assert.equal(x.width,w);assert.equal(x.integral,1);assert.equal(x.electric,w>860?1:0);assert.deepEqual(x.overflow,[],w+' contenido de cabecera');
 }
 for(const width of [320,360,390,412,549,571,768,860]){
  await p.setViewportSize({width,height:width===549?1216:844});
  const direct=p.locator('.movil-integral');
  assert.equal((await direct.innerText()).replace(/\s+/g,' '),'Reforma integral de vivienda');
  assert.equal(await p.locator('#vivienda .worklinks a').first().getAttribute('href'),'/reformas-integrales/');
  const rect=await direct.boundingBox(),slogan=await p.locator('.lema').boundingBox();
  assert(rect.y>=71 && Math.abs(rect.y-slogan.y)<2 && rect.x>width*.35 && rect.height>=44);
  await p.screenshot({path:'pruebas/integral-'+width+'.png'});
  await direct.click();assert.equal(new URL(p.url()).pathname,'/reformas-integrales/');
  await p.locator('.small').click();assert.equal(await p.locator('#trabajo').inputValue(),'integral');
  await p.keyboard.press('Escape');
  await p.locator('#menu').click();await p.locator('nav a[href="/instalaciones-electricas/"]').click();
  assert.equal(new URL(p.url()).pathname,'/instalaciones-electricas/');
  await p.goto(base+'/');
 }
 const focused=sel=>p.waitForFunction(s=>document.activeElement.matches(s),sel,{timeout:2500});
 await size(860);await p.focus('#menu');await p.keyboard.press('Enter');await p.keyboard.press('Tab');await focused('nav a');await p.keyboard.press('Escape');await focused('#menu');
 await size(861);await focused('nav a:first-child');
 await p.focus('nav .nav-integral');await size(860);await focused('.movil-integral');
 await size(861);await focused('nav .nav-integral');await p.focus('nav a:first-child');await size(860);await focused('#menu');
 console.log('25 anchos y 4 cambios de foco correctos');
 }finally{await browser.close()}
})();
