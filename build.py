"""Compila exclusivamente los documentos y recursos de publicación."""
import json, re, shutil, os
from pathlib import Path
from html import escape as esc
from urllib.parse import quote
from editorial import render

root = Path(__file__).resolve().parent
os.chdir(root)
cfg = json.loads(Path("config.json").read_text())
origin, tel = cfg["url"], cfg["whatsapp"]
if not re.fullmatch(r"[1-9][0-9]{7,14}",tel):
    raise ValueError("WhatsApp internacional inválido")
services = {s["slug"]:s for s in json.loads(Path("servicios.json").read_text())}
links = dict(pintura="/pintura/",pladur="/pladur/",banos="/reforma-de-banos/",cocinas="/reforma-de-cocinas/",
             electricidad="/instalaciones-electricas/",patios="/patios-de-luces/",tejados="/impermeabilizacion-de-tejados/")
pics = dict(portada="Un vano de madera comunica el comedor con un salón iluminado de lado.",
            bano="Encuentro de los azulejos verdes con el plato blanco de ducha y la mampara de vidrio.",
            patio="Patio de luces visto desde abajo, con paredes claras, ventanas y una bajante lateral.",
            tejado="Hileras de tejas de barro sobre una cubierta inclinada.")
out = Path("dist")
if out.is_dir(): shutil.rmtree(out)
(out/"assets").mkdir(parents=True)
for path in Path("assets").iterdir():
    if path.is_file() and path.suffix in (".woff2",".webp",".svg",".js",".css",".txt"):
        shutil.copy(path,out/"assets")

stories = {}
for path in sorted(Path("obras").glob("*.json")):
    data = json.loads(path.read_text())
    if data.get("aprobada") is not True: continue
    frag = render(dict(data,whatsapp=tel))
    if not frag or not re.fullmatch("[a-z0-9-]+",path.stem) or data["ruta_servicio"] not in links.values():
        raise ValueError(f"Revisar permisos y campos en {path}")
    for photo in data["fotos"]:
        from PIL import Image
        f = Path(photo["src"].lstrip("/"))
        if not f.resolve().is_relative_to(root/"assets/obras") or f.stat().st_size>1500000:
            raise ValueError(f)
        with Image.open(f) as im:
            if im.size != (photo["ancho"],photo["alto"]) or im.getexif() or im.info.get("xmp"):
                raise ValueError(f)
            im.verify()
        (out/f).parent.mkdir(exist_ok=True,parents=True)
        shutil.copy(f,out/f)
    stories["/reportajes/"+path.stem+"/"]=(data,frag)
if stories:
    for fn in ("comparador.css","comparador.js"): shutil.copy(fn,out/"assets")
storylink='<a href="/reportajes/">Reportajes</a>' if stories else ''
brand='<a class="brand" href="/" aria-label="R² Reformas, inicio"><b>R²</b> Reformas</a>'
arrow='<span aria-hidden="true">↗</span>'
chat='<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3.3 16.9A10 10 0 1 1 7 20.7L2 22z"/><path d="M8.2 6.6 10 10l-1.1 1.3q1.2 2.4 3.9 3.4l1.2-1.5 3.3 1.6c-.6 4.8-7.5 1-9.7-2.7-1.7-2.7-1.3-5 .6-5.5Z" fill="currentColor" stroke-width=".6"/></svg>'
generic="Hola, Rodrigo. Quiero consultar una reforma en [municipio]. Me gustaría valorar [trabajo]."
def wa(msg=generic,label="Escribir a Rodrigo por WhatsApp",style="cta"):
    return f'<a class="{style}" href="https://wa.me/{tel}?text={quote(msg,safe="")}">{chat}{label}</a>'

def photo(name,first=False):
    h = 1788 if name in ("bano","patio") else 967
    loading='fetchpriority="high"' if first else 'loading="lazy"'
    return f'''<figure class="foto {name}"><img width="1440" height="{h}" {loading} alt="{pics[name]}"
    src="/assets/{name}.webp" srcset="/assets/{name}-sm.webp 720w, /assets/{name}.webp 1440w" sizes="(max-width: 800px) 94vw, 52vw">
    <figcaption>Imagen ilustrativa generada con IA</figcaption></figure>'''

def item(k,label=""):
    return f'<a class="item" href="{links[k]}">{label or services[k]["titulo"]}{arrow}</a>'
def section(k):
    return '<span class="tag">'+k+'</span>'
def email():
    return f'<!--email_off--><a href="mailto:{esc(cfg["correo"])}">{esc(cfg["correo"])}</a><!--/email_off-->' if cfg["correo"] else ""

urls=[]
def page(url,title,desc,html,msg=generic,index=True):
    full=origin+url
    if index: urls.append(full)
    filename=out/url.strip("/")/"index.html" if url!="/404.html" else out/"404.html"
    filename.parent.mkdir(parents=True,exist_ok=True)
    extra = '<link rel="stylesheet" href="/assets/comparador.css">' if 'r2-obra' in html else ''
    if 'data-r2-comparador' in html: extra+='<script defer src="/assets/comparador.js"></script>'
    meta={"@context":"https://schema.org","@type":"Organization","name":"R² Reformas","url":origin+"/","telephone":"+"+tel,"areaServed":["Vigo","Nigrán","Baiona","Cangas","Redondela"]}
    if url in links.values(): meta={"@context":"https://schema.org","@type":"Service","name":title,"url":full,"provider":meta}
    filename.write_text(f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · R² Reformas</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{full}"><meta name="robots" content="{'index,follow' if index else 'noindex,follow'}">
<meta property="og:title" content="{esc(title)} · R² Reformas"><meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="{full}"><meta property="og:locale" content="es_ES">
<link rel="icon" href="/assets/icon.svg"><link rel="preload" href="/assets/manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/main.css">{extra}<script defer src="/assets/menu.js"></script>
<script type="application/ld+json">{json.dumps(meta,ensure_ascii=False).replace("<",r"\u003c")}</script></head>
<body><a class="skip" href="#contenido">Saltar al contenido</a>
<header class="bar wrap">{brand}<button id="menu" aria-controls="enlaces" aria-expanded="false">Menú</button>
<nav id="enlaces" aria-label="Principal"><a href="/#vivienda">Vivienda</a><a href="/#comunidades">Comunidades</a><a href="{links['tejados']}">Tejados</a>{storylink}<a href="/#rodrigo">Rodrigo</a></nav>{wa(msg,"WhatsApp","cta small")}</header>
<main id="contenido">{html}</main>
<footer class="bottom" id="contacto"><div class="wrap"><div class="contact"><div>{section("Contacto directo")}<h2>¿Qué tienes <em>en mente?</em></h2>
<p>Cuéntale a Rodrigo qué necesitas y en qué zona. Puedes editar el mensaje antes de enviarlo.</p></div>
<div>{wa(msg)}<div class="phone">+{tel[:2]} {tel[2:5]} {tel[5:7]} {tel[7:9]} {tel[9:]}</div>{email()}</div></div>
<p class="areas">Vigo · Nigrán · Baiona · Cangas · Redondela<br>Rodrigo confirma cada desplazamiento según la ubicación de la obra.</p>
<div class="fine">{brand}<a href="/aviso-legal/">Aviso legal y privacidad</a><a href="#contenido">Volver arriba ↑</a></div></div></footer></body></html>''')

home=f'''<section class="wrap hero"><div class="intro">{section("Viviendas y comunidades")}
<h1>Reformas en Vigo <em>y alrededores</em></h1>
<p>Rodrigo estudia contigo qué merece la pena cambiar, qué se puede conservar y cómo cuidar el acabado sin perder de vista tu presupuesto.</p>
{wa()}<div class="quick"><a href="{links['banos']}">Baños</a><a href="{links['patios']}">Patios de luces</a><a href="{links['tejados']}">Tejados</a></div></div>{photo("portada",True)}</section>
<div class="wrap paths" id="servicios"><section id="vivienda">{section("01  /  Vivienda")}<h2>Quiero reformar mi casa</h2>
{item("banos")}{item("cocinas")}{item("tejados")}{item("pintura")}{item("pladur")}{item("electricidad")}</section>
<section id="comunidades">{section("02  /  Comunidades")}<h2>Gestiono una comunidad</h2>{item("patios")}{item("tejados")}
<p>¿Presides la comunidad o administras la finca? Indica el municipio, el tipo de edificio y el problema que habéis observado.</p>
{wa("Hola, Rodrigo. Gestiono una comunidad en [municipio]. Se trata de [tipo de edificio] y hemos observado [problema].","Consultar por la comunidad","textlink")}</section></div>
<section class="feature"><div class="wrap split">{photo("tejado")}<div>{section("Impermeabilización de tejados")}
<h2>¿Hace falta cambiar <em>todo el tejado?</em></h2>
<p>Una gotera puede tener su origen lejos de la mancha. El primer paso es localizar la entrada de agua y valorar qué parte de la cubierta se puede conservar.</p>{item("tejados","Ver el tratamiento por capas")}</div></div></section>
<section class="wrap split reverse"><div>{section("Patios de luces y trabajos en altura")}<h2>Antes de pintar, <em>sanear.</em></h2>
<p>En un patio de luces importa tanto el estado de la pared como la pintura que se elija. La seguridad de quienes trabajan en altura tiene prioridad sobre el precio y el plazo.</p>{item("patios","Valorar el patio de luces")}</div>{photo("patio")}</section>
<section class="wrap split line" id="rodrigo">{photo("bano")}<div>{section("Reformas Rodrigo")}<h2>El oficio se ve <em>en los detalles.</em></h2>
<p>R² se lee «erre al cuadrado». Las dos erres son las de Reformas Rodrigo. Es Rodrigo quien valora la obra contigo y quien la realiza.</p>
<p>Al cambiar una bañera por una ducha, por ejemplo, antes de retirar una sola pieza conviene decidir cómo unir los azulejos que se conservan con el plato nuevo.</p>
{item("banos","Cómo plantear la reforma del baño")}{storylink}</div></section>'''
page("/","Reformas en Vigo y alrededores","Reformas de viviendas y comunidades en Vigo. Baños, cocinas, pintura de patios de luces e impermeabilización de tejados. Habla directamente con Rodrigo.",home)
tips={
"banos":("¿Qué se queda en el baño?","Indica si quieres cambiar solo la bañera o también el suelo, el lavabo y la distribución.","bano","cocinas"),
"cocinas":("El espacio que necesitas para moverte","Cuenta qué recorrido se te hace incómodo y qué muebles o electrodomésticos quieres conservar.","","electricidad"),
"electricidad":("Dónde hacen falta las tomas","Indica qué estancia vas a renovar y qué aparatos vas a utilizar en ella.","","cocinas"),
"pladur":("Antes de cerrar el tabique","Explica qué espacio quieres dividir y qué uso tendrá cada lado.","","pintura"),
"pintura":("El estado de la pared","Describe las habitaciones y si observas manchas, grietas o pintura suelta.","","pladur"),
"patios":("La seguridad va primero","Para valorar el patio, indica el municipio, el tipo de edificio y dónde se desprende la pintura. Si ya hay manchas de humedad, señala cuándo aparecieron.","patio","tejados"),
"tejados":("Saneado y aplicación por capas","Indica el municipio, el tipo de edificio y dónde y desde cuándo se aprecia la filtración. No subas al tejado para hacer fotos.","tejado","patios")}
for k,s in services.items():
    sub,tip,pic,related=tips[k]
    heading=s["titulo"]
    intro=s["intro"]
    question=""
    if k=="tejados":
        q,intro=intro.split("? ",1)
        question=f'<h2>{q}?</h2>'
    first=photo(pic,True) if pic else ''
    title=("Pintura de patios de luces" if k=="patios" else heading)+" en Vigo"
    desc=("¿Hace falta cambiar todo el tejado si hay filtraciones? Cómo valorar las tejas, preparar la cubierta y aplicar el impermeabilizante por capas en Vigo." if k=="tejados" else intro)
    action="Consultar la filtración por WhatsApp" if k=="tejados" else "Escribir a Rodrigo por WhatsApp"
    body=f'''<div class="wrap"><a class="back" href="/#servicios">← Todos los servicios</a>
    <section class="service {k} {"split" if pic else "typographic"}"><div>{section("Vigo y alrededores")}<h1>{heading}</h1>{question}
    <p>{intro}</p>{wa(s["consulta"],action)}</div>{first}</section>
    <div class="paths details"><section><h2>{sub}</h2><p>{s["valorar"]}</p></section>
    <section><h2>Cómo pedir presupuesto</h2><p>{tip}</p>{wa(s["consulta"],"Consultar por WhatsApp","textlink")}</section></div>
    <aside>{section("También puede interesarte")}{item(related)}</aside></div>'''
    page(links[k],title,desc,body,s["consulta"])
if stories:
    listing=""
    for url,(d,frag) in stories.items():
        listing+=f'<a class="item" href="{url}">{esc(d["titulo"])}{arrow}</a>'
        page(url,d["titulo"],d["pregunta"],f'<div class="wrap story"><h1>{esc(d["servicio"])}</h1>{frag}</div>',d["consulta_whatsapp"])
    page("/reportajes/","El oficio se ve en los detalles","Reportajes de reformas de viviendas y comunidades.",f'<div class="wrap story"><h1>El oficio se ve en los detalles</h1>{listing}</div>')
page("/aviso-legal/","Aviso legal y privacidad","Titular y canales de contacto de R² Reformas.",f'''
<div class="wrap legal"><h1>Aviso legal y privacidad</h1>
<h2>Titular</h2><p>{esc(cfg["titular"])} · R² Reformas<br>NIF {esc(cfg["nif"])} {"(pendiente de completar)" if cfg["nif"]=="XXXXXXXX" else ""}<br>
{esc(cfg["domicilio"]) or "Domicilio profesional pendiente de confirmación."}<br>{email()}</p>
<h2>Contacto y datos personales</h2>
<p>Rodrigo atiende las consultas que le envías por correo o WhatsApp. Utiliza los datos de contacto y la información de la obra para responder a tu solicitud y, si lo pides, preparar un presupuesto. El tratamiento se basa en las gestiones previas a la contratación solicitadas por ti. Los datos se conservan mientras se tramita la consulta y, cuando corresponda, durante los plazos legales aplicables.</p>
<p>Puedes solicitar acceso, rectificación, supresión, limitación, oposición o portabilidad de tus datos escribiendo a {email()}. También puedes presentar una reclamación ante la <a href="https://www.aepd.es/">Agencia Española de Protección de Datos</a>.</p>
<h2>Navegación</h2><p>Cloudflare sirve la web y procesa información técnica de conexión. Esta web no instala cookies publicitarias ni incorpora herramientas de seguimiento comercial. Los enlaces a WhatsApp abren un servicio externo sujeto a su <a href="https://www.whatsapp.com/legal/privacy-policy-eea">política de privacidad</a>. Tú decides si envías el mensaje.</p>
<p>Las imágenes identificadas como ilustraciones generadas con IA sirven para explicar los servicios y no acreditan trabajos realizados.</p></div>''',index=False)
page("/404.html","Página no encontrada","Volver a R² Reformas.",'<div class="wrap legal"><h1>No encontramos esa página</h1><a href="/">Volver a la portada</a></div>',index=False)
(out/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{esc(u)}</loc></url>' for u in urls)+'</urlset>')
(out/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {origin}/sitemap.xml\n")
(out/"_redirects").write_text(f'https://www.r2reformas.es/* {origin}/:splat 301\n')
(out/"_headers").write_text("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Content-Security-Policy: default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; object-src 'none'
""")
print(len(urls),"URL indexables,",len(stories),"reportajes publicados")
