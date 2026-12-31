// Simula un visitante con una hoja de estilos anterior aún vigente cuatro horas.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs'),http=require('node:http'),path=require('node:path');
const {createHash}=require('node:crypto');
const root=path.resolve('dist');
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.webp':'image/webp','.woff2':'font/woff2','.svg':'image/svg+xml'};
let visitas=0;
const server=http.createServer((req,res)=>{
 const url=new URL(req.url,'http://localhost').pathname;
 if(url==='/anterior/'){
  res.writeHead(200,{'Content-Type':types['.html']});
  return res.end('<link rel="stylesheet" href="/assets/main.css"><header>Versión anterior</header>');
 }
 if(url==='/assets/main.css'){
  visitas++;
  res.writeHead(200,{'Cache-Control':'public, max-age=14400, must-revalidate','Content-Type':'text/css'});
  return res.end('header{display:none!important}');
 }
 const file=path.resolve(root,'.'+url+(url.endsWith('/')?'index.html':''));
 if(!file.startsWith(root+path.sep)||!fs.existsSync(file)){res.writeHead(404);return res.end()}
 res.writeHead(200,{'Content-Type':types[path.extname(file)]||'application/octet-stream'});
 res.end(fs.readFileSync(file));
});
(async()=>{
 for(const page of fs.readdirSync(root,{recursive:true}).filter(x=>x.endsWith('.html'))){
  const html=fs.readFileSync(path.join(root,page),'utf8');
  for(const [,asset] of html.matchAll(/(?:src|href)="(\/assets\/[^"]+\.(?:css|js))"/g)){
   const digest=createHash('sha256').update(fs.readFileSync(path.join(root,asset))).digest('hex').slice(0,16);
   assert(asset.endsWith('-'+digest+path.extname(asset)),page+' '+asset);
  }
 }
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try {
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const base='http://127.0.0.1:'+server.address().port;
  const p=await browser.newPage({viewport:{width:1850,height:910}});
  for(const n of [1,2]){
   await p.goto(base+'/anterior/?visita='+n);
   assert(!await p.locator('header').isVisible());
  }
  assert.equal(visitas,1,'Chrome debe haber reutilizado el CSS anterior');
  await p.goto(base+'/');
  await p.evaluate(()=>document.fonts.ready);
  for(const width of [1850,1440,955,861,860,390,320]){
   await p.setViewportSize({width,height:910});
   const mobile=width<=860;
   assert.equal(await p.locator('.movil-integral').isVisible(),mobile);
   assert.equal(await p.locator('.bar a[href="/reformas-integrales/"]:visible').count(),1);
   if(mobile)await p.locator('#menu').click();
   const links=p.locator('.suplemento a');
   assert.equal(await links.count(),2);
   const one=await links.first().boundingBox(),two=await links.last().boundingBox();
   assert(mobile?one.y+one.height<=two.y:one.y===two.y && one.x+one.width<=two.x);
   if(mobile)await p.keyboard.press('Escape');
   assert(await p.locator('.small').isVisible());
   if(width===1850)await p.screenshot({path:'pruebas/cabecera-cache.png',clip:{x:0,y:0,width,height:102}});
  }
  console.log('Caché antigua verificada, recursos versionados y navegación correcta en siete anchos');
 }finally{server.close();await browser.close()}
})();
