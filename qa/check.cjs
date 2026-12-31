const { chromium }=require('playwright'), Axe=require('@axe-core/playwright').default,assert=require('node:assert/strict'),fs=require('node:fs');
const config=require('../config.json'),base=process.argv[2]||'http://127.0.0.1:8927';
const paths=Array.from(fs.readFileSync('dist/sitemap.xml','utf8').matchAll(/<loc>(.*?)<\/loc>/g),m=>new URL(m[1]).pathname).concat('/aviso-legal/',config.simulaciones?['/revista/']:[]);
(async()=>{
const browser=await chromium.launch({channel:'chrome',headless:true});
try {
const failures=[];
for(const width of [390,955,1440,320,360,820,768,1024]){
const ctx=await browser.newContext({viewport:{width,height:width<800?844:930},hasTouch:width<800});
const p=await ctx.newPage();
p.on('pageerror',err=>failures.push(err.message));
p.on('response',res=>{if(res.status()>=400&&!res.url().includes('favicon'))failures.push([res.url(),res.status()])});
for(const path of paths){
 const response=await p.goto(base+path,{waitUntil:'load',timeout:25000});
 assert.equal(response.status(),200);
 assert.equal(await p.locator('.foto figcaption').count(),0);
 assert(!/simulaci[oó]n|simulad[ao]|generad[ao]s? (con|por) IA|inteligencia artificial|ilustrativ[ao]/i.test(await p.content()));
 if(path!='/aviso-legal/')assert(!(await p.content()).includes(config.titular.split(' ')[0]));
 assert.equal(await p.locator('nav a[href="/instalaciones-electricas/"]').count(),1);
 if(path=='/'||path=='/reformas-integrales/'){
  const copy=await p.locator('main').innerText();
  for(const term of ['reforma integral','pintura','techos','paredes','tabiquería seca','fontanería','aerotermia','calefacción','electricidad'])assert(copy.toLowerCase().includes(term),term);
 }
 await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode()}))});
 assert.equal(await p.locator('.brand img[alt="R² Reformas"]').count(),2);
 assert(await p.locator('.small').evaluate(el=>el.offsetHeight>=44));
 const data=await p.evaluate(()=>({w:document.documentElement.scrollWidth,n:document.querySelectorAll('h1').length,links:[...document.links].map(a=>a.getAttribute('href')),bad:[...document.images].filter(e=>!e.alt||!e.naturalWidth||(!e.closest('.brand')&&!e.closest('figure'))||(e.closest('.r2-foto')&&!e.closest('figure').querySelector('figcaption'))).length,canonical:document.querySelector('[rel=canonical]').href}));
 if(data.w>width||data.n!==1||data.bad||data.canonical!==config.url+path)failures.push([width,path,data]);
 for(let l of data.links){
   if(l.startsWith('https://wa.me/')){assert.equal(new URL(l).pathname,'/'+config.whatsapp);assert(!/[\[\]]/.test(new URL(l).searchParams.get('text')||''))}
   if(l.endsWith('.pdf'))assert(fs.existsSync('dist'+l));else if(l.startsWith('/'))assert(paths.includes(l.split('#')[0]),l);
   if(l.startsWith('mailto:'))assert.equal(l,'mailto:'+config.correo);
 }
 if([390,955,1440].includes(width)){
 const results=await new Axe({page:p}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze();
 for(const v of results.violations)failures.push([width,path,v.id,v.nodes.map(n=>n.target)]);
 }
 if(['/',paths[3],paths[6],paths[7]].includes(path))await p.screenshot({path:'pruebas/'+width+'-'+paths.indexOf(path)+'.jpg',quality:80});
}
for(const [id,path] of [['vivienda',paths[3]],['comunidades',paths[6]],['comunidades',paths[7]],['vivienda',paths[7]],['vivienda','/reformas-integrales/'],['vivienda','/instalaciones-electricas/']]){
 await p.goto(base+'/');
 if(width<=860){await p.locator('#menu').focus();await p.keyboard.press('Enter');await p.keyboard.press('Escape');assert(await p.locator('#menu').evaluate(el=>document.activeElement===el));await p.locator('#menu').click()}
 await p.locator('nav a[href="/#'+id+'"]').click(); await p.locator('#'+id+' .worklinks a[href="'+path+'"]').click();
 assert.equal(new URL(p.url()).pathname,path);
 assert((await p.locator('main a.cta').getAttribute('href')).includes(config.whatsapp));
}
console.log(width,paths.length,'páginas, 6 rutas',failures.length,'incidencias');
await ctx.close()
}
if(failures.length){console.log(JSON.stringify(failures).slice(0,2000));process.exitCode=1}
}finally{await browser.close()}
})()
