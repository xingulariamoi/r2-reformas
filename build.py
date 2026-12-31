"""Compila exclusivamente los documentos y recursos de publicación."""
import json, re, shutil, os
from hashlib import sha256
from pathlib import Path
from html import escape as esc
from urllib.parse import quote
from editorial import render
import revista

root = Path(__file__).resolve().parent
os.chdir(root)
cfg = json.loads(Path("config.json").read_text())
origin, tel = cfg["url"], cfg["whatsapp"]
if not re.fullmatch(r"[1-9][0-9]{7,14}",tel):
    raise ValueError("WhatsApp internacional inválido")
services = {s["slug"]:s for s in json.loads(Path("servicios.json").read_text())}
links = dict(pintura="/pintura/",pladur="/pladur/",banos="/reforma-de-banos/",cocinas="/reforma-de-cocinas/",
             electricidad="/instalaciones-electricas/",patios="/patios-de-luces/",tejados="/impermeabilizacion-de-tejados/",integral="/reformas-integrales/",verticales="/trabajos-verticales/")
pics = dict(portada="Un vano de madera comunica el comedor con un salón iluminado de lado.",
            bano="Encuentro de los azulejos verdes con el plato blanco de ducha y la mampara de vidrio.",
            patio="Patio de luces visto desde abajo, con paredes claras, ventanas y una bajante lateral.",
            tejado="Hileras de tejas rojizas sobre una cubierta inclinada.")
pics.update(cocina="Encimera clara bajo dos ventanas y muebles en tonos de madera.",
            estudio="Mesa y baldas en un hueco del tabique junto a la ventana.",
            luz="Mecanismos de luz junto a un paso de madera en un pasillo iluminado.")
pics["revista-umbral"]="Revista abierta por una doble página con una galería acristalada y un suelo de damero."
pics["revista-verticales"]="Vista desde el patio de los desconchones junto a la bajante y las ventanas superiores."
simulaciones=cfg.get("simulaciones") is True
out = Path("dist")
if out.is_dir(): shutil.rmtree(out)
(out/"assets").mkdir(parents=True)
for path in Path("assets").iterdir():
    if not simulaciones and path.name.startswith(("sim-", "revista-junta", "revista-mesilla", "revista-umbral")):
        continue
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
if stories or simulaciones:
    for fn in ("comparador.css","comparador.js"): shutil.copy(fn,out/"assets")
# Cada HTML nuevo solicita su propia versión de CSS y JS, incluso con caché previa.
recursos = {}
for archivo in (out/"assets").iterdir():
    if archivo.suffix in (".css", ".js"):
        version = sha256(archivo.read_bytes()).hexdigest()[:16]
        destino = archivo.with_stem(f"{archivo.stem}-{version}")
        recursos[archivo.name] = "/" + destino.relative_to(out).as_posix()
        archivo.rename(destino)

storylink='<a href="/reportajes/">Obras reales</a>' if stories else ''
ruta_revista="/revista/" if simulaciones else "/reportajes/"
nombre_revista=revista.titulo
enlace_revista=f'<a href="{ruta_revista}">{nombre_revista}</a>' if simulaciones or stories else ""
brand='<a class="brand" href="/" aria-label="R² Reformas, inicio"><img src="/assets/r2-reformas.webp" alt="R² Reformas" width="660" height="440"></a>'
arrow='<svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1"><path d="M3 12H21M13 4l8 8-8 8"/></svg>'
chat='<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3.3 16.9A10 10 0 1 1 7 20.7L2 22z"/><path d="M8.2 6.6 10 10l-1.1 1.3q1.2 2.4 3.9 3.4l1.2-1.5 3.3 1.6c-.6 4.8-7.5 1-9.7-2.7-1.7-2.7-1.3-5 .6-5.5Z" fill="currentColor" stroke-width=".6"/></svg>'
generic="Hola. Me gustaría consultar una reforma."
areas=["Vigo","Nigrán","Baiona","Cangas","Redondela"]
options={k:(services[k]["opcion"],services[k]["consulta"]) for k in ("integral","electricidad","banos","cocinas","pintura","pladur","patios","tejados","verticales")}
options.update(fontaneria=("Fontanería","Hola. Quisiera pedir presupuesto para un trabajo de fontanería."),
               calefaccion=("Calefacción","Hola. Quisiera consultar la instalación de calefacción."),
               aerotermia=("Aerotermia","Hola. Quisiera consultar la instalación de aerotermia."),
               superficies=("Paredes y techos","Hola. Quisiera pedir presupuesto para renovar paredes y techos."),
               comunidad=("Obra en una comunidad","Hola. Me gustaría consultar una obra en una comunidad de propietarios."),
               otro=("Otro trabajo","Hola. Me gustaría hacer una consulta."))
def wa(msg=generic,label="Preparar WhatsApp",style="cta"):
    return f'<a class="{style}" href="https://wa.me/{tel}?text={quote(msg,safe="")}">{chat}{label}</a>'

towns="".join(f'<option>{town}</option>' for town in areas)
jobs="".join(f'<option value="{key}" data-msg="{esc(msg)}">{esc(label)}</option>' for key,(label,msg) in options.items())
dialog=f"""<dialog id="consulta" aria-labelledby="nombre-consulta">
<div class="cabecera"><h2 id="nombre-consulta">Tu consulta</h2><button type="button" aria-label="Cerrar consulta" id="cerrar">×</button></div>
<div class="campos">
<label>Municipio<select id="municipio"><option value="">Elige el municipio</option>{towns}<option value="otro">Otro municipio</option></select></label>
<label id="localidad" hidden>Nombre del municipio<input id="otro-municipio" autocomplete="address-level2" maxlength="70"></label>
<label>Trabajo<select id="trabajo"><option value="" data-msg="{esc(generic)}">Elige el trabajo</option>{jobs}</select></label>
<label id="detalle" hidden>¿Qué necesitas?<input id="otro-trabajo" maxlength="160"></label>
</div>
<p class="vista">Tu mensaje</p><div role="status" id="borrador"></div>
<p class="nota">Los campos son opcionales. Puedes editar el mensaje en WhatsApp.</p>
<a class="cta" id="continuar" href="https://wa.me/{tel}">{chat}Continuar a WhatsApp</a>
<a id="directo" href="https://wa.me/{tel}">Abrir WhatsApp sin mensaje</a>
</dialog>"""

def photo(name,first=False,slide=False):
    w,small,h=1440,720,(1788 if name in ("bano","patio") else 967)
    if name in ("cocina","luz","estudio","inicio-ducha"): w,small,h=1800,840,(1005 if name=="cocina" else 1208)
    if name=="revista-umbral": w,small,h=1580,790,1060
    if name=="revista-verticales": w,small,h=1218,638,1512
    loading='fetchpriority="high"' if first else 'loading="lazy"'
    flag="data-r2-slide" if slide else ""
    return f"""<figure class="foto {name}" {flag}><img width="{w}" height="{h}" {loading} alt="{pics[name]}"
    src="/assets/{name}.webp" srcset="/assets/{name}-sm.webp {small}w, /assets/{name}.webp {w}w" sizes="100vw"></figure>"""

def item(k,label=""):
    return f'<a class="item" href="{links[k]}">{label or services[k]["titulo"]}{arrow}</a>'
def email():
    return f'<!--email_off--><a href="mailto:{esc(cfg["correo"])}">{esc(cfg["correo"])}</a><!--/email_off-->' if cfg["correo"] else ""

urls=[]
def page(url,title,desc,html,msg=generic,index=True):
    full=origin+url
    if index: urls.append(full)
    filename=out/url.strip("/")/"index.html" if url!="/404.html" else out/"404.html"
    filename.parent.mkdir(parents=True,exist_ok=True)
    extra = f'<link rel="stylesheet" href="{recursos["comparador.css"]}">' if 'r2-obra' in html else ''
    if 'data-r2-comparador' in html: extra+=f'<script defer src="{recursos["comparador.js"]}"></script>'
    galeria_js = f'<script defer src="{recursos["galeria.js"]}"></script>' if url=="/" else ""
    meta={"@context":"https://schema.org","@type":"Organization","name":"R² Reformas","logo":origin+"/assets/r2-reformas.webp","url":origin+"/","telephone":"+"+tel,"areaServed":areas}
    if url in links.values(): meta={"@context":"https://schema.org","@type":"Service","name":title,"url":full,"description":desc,"areaServed":meta["areaServed"],"provider":meta}
    filename.write_text(f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · R² Reformas</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{full}"><meta name="robots" content="{'index,follow' if index else 'noindex,follow'}">
<meta property="og:title" content="{esc(title)} · R² Reformas"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{origin}/assets/r2-reformas.webp"><meta property="og:image:alt" content="R² Reformas"><meta property="og:type" content="website"><meta property="og:url" content="{full}"><meta property="og:locale" content="es_ES">
<link rel="icon" href="/assets/icon.svg"><link rel="preload" href="/assets/manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{recursos["main.css"]}">{extra}<script defer src="{recursos["menu.js"]}"></script>
{galeria_js}<noscript><style>#menu{{display:none}}#enlaces{{display:flex;position:static;flex-wrap:wrap;width:100%;order:4}}.bar{{flex-wrap:wrap}}</style></noscript>
<script type="application/ld+json">{json.dumps(meta,ensure_ascii=False).replace("<",r"\u003c")}</script></head>
<body><a class="skip" href="#contenido">Saltar al contenido</a>
<header class="bar">{brand}<span class="lema">Reformas a otra potencia</span><button id="menu" aria-controls="enlaces" aria-expanded="false">Menú</button>
<nav id="enlaces" aria-label="Principal"><a href="/#vivienda">Vivienda</a><a class="nav-integral" href="{links['integral']}">Reformas integrales</a><a href="/#comunidades">Comunidades</a><a href="{links['tejados']}">Tejados</a><a href="{links['electricidad']}">Electricidad</a><span class="suplemento"><a href="{links['verticales']}">Trabajos verticales</a>{enlace_revista}</span></nav>{wa(msg,"WhatsApp","cta small")}<a class="movil-integral" href="{links['integral']}"><span>Reforma integral de vivienda</span>{arrow}</a></header>
<main id="contenido">{html}</main>
<footer class="bottom" id="contacto"><div class="contact"><div class="wrap"><h2>¿Qué obra tienes en mente?</h2>
<p>Elige el municipio y el trabajo. Podrás revisar la consulta antes de enviarla.</p>
{wa(msg)}</div></div>
<div class="wrap footerinfo">{brand}<div><a href="tel:+{tel}">+{tel[:2]} {tel[2:5]} {tel[5:7]} {tel[7:9]} {tel[9:]}</a><br>{email()}</div>
<p>Vigo, Nigrán, Baiona, Cangas y Redondela.<br>¿Estás en otra localidad? Consulta si nos desplazamos.</p></div>
<div class="wrap fine"><a href="/aviso-legal/">Aviso legal y privacidad</a><a href="#contenido">Volver arriba ↑</a></div></footer>{dialog}<script src="{recursos["consulta.js"]}" defer></script></body></html>''')

scenes=[
    ("inicio-ducha","banera","Baño","Baño con bañera alta, cortina y azulejos ocres."),
    ("portada","salon","Salón","Salón con paredes empapeladas, suelo de terrazo y carpintería oscura."),
    ("cocina","cocina","Cocina","Cocina con muebles amarillos y azulejos con cenefa."),
    ("estudio","estudio","Estudio","Armario cerrado de madera oscura junto a una ventana."),
]
pics["inicio-ducha"]="Baño luminoso con plato de ducha blanco, mampara de vidrio y mueble de roble."
def vista(i,final,inicial,sala,alt):
    w,small,h=(1440,720,967) if inicial=="salon" else (1800,840,1005 if inicial=="cocina" else 1208)
    prioridad='fetchpriority="high"' if not i else 'loading="lazy"'
    antes=f'<img class="previa" width="{w}" height="{h}" {prioridad} alt="{alt}" src="/assets/inicio-{inicial}.webp" srcset="/assets/inicio-{inicial}-sm.webp {small}w, /assets/inicio-{inicial}.webp {w}w" sizes="100vw">'
    ancla="bano" if inicial=="banera" else inicial
    return photo(final,i==0,True).replace('data-r2-slide',f'data-r2-slide data-sala="{sala}" data-ancla="{ancla}"').replace('</figure>',antes+'</figure>')
gallery="".join(vista(i,*scene) for i,scene in enumerate(scenes))
pick="".join(f'<button type="button" data-r2-ir="{i}" aria-label="Mostrar {label.lower()}">{label}</button>' for i,(_,_,label,_) in enumerate(scenes))
teaser=""
if simulaciones:
    pdf=Path("ediciones/R2-El-oficio-se-ve-en-los-detalles-01.pdf")
    cubierta=photo("revista-umbral")
    if pdf.is_file():
        (out/"revista").mkdir(exist_ok=True)
        shutil.copy(pdf,out/"revista"/"r2-01.pdf")
        cubierta='<a class="cubierta" href="/revista/r2-01.pdf" aria-label="Abrir el número 01 en PDF"><figure><img alt="Portada del número 01 de El oficio se ve en los detalles" width="840" height="1140" src="/assets/cubierta-01.webp"></figure></a>'
        storylink='<a class="pdf-link" href="/revista/r2-01.pdf">Leer la revista en PDF <span>12 páginas</span>'+arrow+'</a>'+storylink
    teaser=f"""<section id="oficio"><div class="edicion">
    {photo("revista-umbral")}<div><span class="folio">Revista R² / Nº 01</span>
    <h2>{nombre_revista}</h2><p>Una junta de latón, una lámpara al alcance de la mano y un patio de luces. Tres reportajes para ver de cerca qué cambia con cada decisión.</p>
    <a class="item" href="/revista/">Abrir la revista {arrow}</a></div></div></section>"""
    page("/revista/",nombre_revista,"Tres decisiones de reforma en una galería, un dormitorio y un patio de luces.",revista.edicion(cubierta,item,storylink),index=False)
elif stories:
    teaser=f'<section id="oficio"><div class="wrap decision"><h2>{nombre_revista}</h2>{storylink}</div></section>'
home=f"""<section class="view" data-r2-galeria aria-label="Espacios de vivienda">
<div class="scene"><h1>Reformas integrales <br>en Vigo y alrededores<span class="dot" aria-hidden="true"></span></h1>
{gallery}
<div class="revela" data-r2-revela hidden>
<div class="potencia" aria-hidden="true">
<div class="reloj"><svg viewBox="0 0 110 64" fill="none" stroke-width="8">
<path d="M7 56a48 48 0 0 1 96 0" pathLength="100" stroke="#616265"/>
<path class="carga" d="M7 56a48 48 0 0 1 96 0" pathLength="100" stroke="currentColor"/>
<path d="M7 56a48 48 0 0 1 96 0" pathLength="100" stroke="#191a1c" stroke-dasharray="1 4"/>
</svg><b>50%</b></div>
<span class="ayuda">Desliza la línea</span><strong>R² Reformas<br><em>a otra potencia</em></strong></div>
<span class="lado inicial" aria-hidden="true">Antes</span><span class="lado final" aria-hidden="true">Después</span>
<div class="corte" aria-hidden="true"><span><svg width="32" height="22" viewBox="0 0 32 22" fill="none" stroke="currentColor" stroke-width="2.6"><path d="M11 4l-7 7 7 7m10-14 7 7-7 7"/></svg></span></div>
<input class="deslizador" type="range" dir="rtl" min="0" max="100" value="50" aria-label="Comparar la reforma del baño">
</div></div>
<div class="controls" data-r2-controles hidden>
<button type="button" data-r2-prev aria-label="Imagen anterior">{arrow}</button>{pick}
<button type="button" data-r2-next aria-label="Imagen siguiente">{arrow}</button></div>
<span class="sr" data-r2-estado aria-live="polite" aria-atomic="true"></span></section>
<div class="choose" id="servicios"><div class="quick">{item('banos','Baños')}{item('patios','Patios de luces')}{item('tejados','Tejados')}</div>
<div class="wrap choices"><a href="{links['integral']}">Reforma integral de vivienda {arrow}</a><a href="#comunidades">Obras en la comunidad {arrow}</a></div></div>
{teaser}
<section class="wrap living" id="vivienda"><h2>De la distribución a la pintura</h2>
<p>En R² Reformas nos encargamos de la reforma integral de tu vivienda. Redistribuimos los espacios con tabiquería seca, renovamos la fontanería, la electricidad y la calefacción, instalamos aerotermia y terminamos las paredes y los techos con la pintura que elijas.</p>
<div class="worklinks">{item("integral","Reforma integral de vivienda")}{item("electricidad","Instalaciones eléctricas")}{item("banos")}{item("cocinas")}{item("pintura","Pintura")}{item("pladur","Pladur")}{item("tejados")}</div>
{photo("bano")}<div class="decision"><h3>De la bañera a la ducha.<br>¿Qué azulejos se quedan?</h3>
<p>Al retirar la bañera puede quedar una franja de pared al descubierto. Antes de empezar hay que prever cómo cubrirla y cómo rematar la junta con el plato de ducha.</p>
{item("banos","Ver opciones para el baño")}</div></section>
<section class="community" id="comunidades"><div class="wrap"><h2>Tu comunidad</h2>
<p>¿Ha aparecido una mancha en el último piso después de llover? ¿Cae pintura del patio? Si administras la finca o presides la comunidad, te ayudamos a concretar qué trabajos llevar a la próxima junta.</p>
<div class="worklinks">{item("patios","Pintura de patios de luces")}{item("verticales")}{item("tejados")}</div>
{wa("Hola. Me gustaría consultar una obra en una comunidad de propietarios.","Consultar por WhatsApp","textlink")}</div>
{photo("revista-verticales")}<div class="wrap decision"><h2>Trabajos verticales</h2>
<p>¿Se desprende la pintura bajo una ventana alta del patio? Revisamos cómo llegar a la pared y qué zonas de paso hay que proteger. Si el trabajo no se puede hacer con seguridad, no lo hacemos.</p>{item("verticales","Cómo valoramos el acceso al patio")}</div></section>
<section class="roof">{photo("tejado")}<div class="wrap decision"><h2>¿Hay que cambiar todo el tejado?</h2>
<p>Si hay goteras, primero localizamos la entrada de agua. Cuando la cubierta se puede conservar, sustituimos las tejas rotas, saneamos la superficie y aplicamos el impermeabilizante en varias capas.</p>
{item("tejados","Ver la impermeabilización de tejados")}</div></section>"""
page("/","Reformas en Vigo para viviendas y comunidades","Consulta una instalación eléctrica o la reforma de tu vivienda en Vigo. Para comunidades, pintura de patios de luces e impermeabilización de tejados.",home)
details={
"verticales":("revista-verticales","patios","Trabajos verticales en Vigo para comunidades. Valoramos el acceso y la protección de zonas de paso para sanear y pintar paredes en patios de luces."),
"banos":("bano","cocinas","Cambio de bañera por ducha y reforma de baños en Vigo. Consulta qué azulejos se pueden conservar y cómo rematar la unión con el plato de ducha."),
"cocinas":("cocina","electricidad","Reforma de cocinas en Vigo. Estudia cómo ganar espacio de paso y qué muebles, electrodomésticos y conexiones puedes aprovechar."),
"integral":("portada","electricidad","Reforma integral de pisos y casas en Vigo. Distribución, techos, paredes, electricidad, fontanería, calefacción, aerotermia y pintura. Pide presupuesto."),
"electricidad":("luz","integral","Pide presupuesto para renovar la instalación eléctrica de tu piso en Vigo o cambiar enchufes, interruptores y puntos de luz. Consulta también trabajos por estancias."),
"pladur":("estudio","pintura","Tabiques de pladur en Vigo para separar estancias. Planifica la entrada de luz, el paso y los refuerzos para baldas y muebles."),
"pintura":("portada","pladur","Pintura de viviendas en Vigo. Revisamos manchas y pintura suelta antes de pintar. Pide presupuesto para las habitaciones que quieras renovar."),
"patios":("patio","tejados","Pintura de patios de luces y trabajos en altura para comunidades en Vigo. Qué conviene revisar y qué comparar antes de llevar el presupuesto a la junta."),
"tejados":("tejado","patios","Impermeabilización de tejados en Vigo. Ante una filtración, revisamos si es posible conservar la cubierta, sustituir tejas rotas y protegerla por capas.")}
for k,s in services.items():
    pic,related,desc=details[k]
    heading=s["titulo"]
    intro=s["intro"]
    question=f'<h2>{s["pregunta"]}</h2>' if s.get("pregunta") else ""
    safety=f'<h2>Trabajos en altura</h2><p>{s["seguridad"]}</p>' if s.get("seguridad") else ""
    first=photo(pic,True)
    title={"patios":"Pintura de patios de luces en Vigo","integral":"Reformas integrales de viviendas en Vigo","electricidad":"Electricista en Vigo para pisos y casas","pladur":"Tabiques de pladur en Vigo"}.get(k,heading+" en Vigo")
    sections="".join(f'<h2>{esc(h)}</h2><p>{esc(p)}</p>' for h,p in s.get("bloques",[]))
    more={"patios":["verticales"],"integral":["banos","cocinas","pladur","pintura"],"electricidad":["cocinas"],"cocinas":["integral"],"banos":["integral"],"pintura":["integral"],"pladur":["electricidad","integral"]}.get(k,[])
    related_links="".join(item(slug,{"integral":"Reforma integral de vivienda","electricidad":"Instalaciones eléctricas"}.get(slug,"")) for slug in [related,*more])
    if simulaciones and k in ("verticales","integral","electricidad"):
        relato=next(r for r in revista.relatos if r["servicio"]==k)
        related_links+=f'<a class="item" href="/revista/#{relato["id"]}">Revista R² · {relato["titulo"]}{arrow}</a>'
    action=s["accion"]+" por WhatsApp"
    body=f"""<div class="service {k}"><div class="wrap trail"><a href="/#servicios">← Volver a los servicios</a><span>Vigo y alrededores</span></div>
    {first}<div class="wrap reading"><h1>{heading}</h1>{question}<p class="lead">{intro}</p>
    <h2>{s["subtitulo"]}</h2><p>{s["valorar"]}</p>{sections}{safety}<h2>Para empezar</h2><p>{s["orientacion"]}</p>
    {wa(s["consulta"],action)}<aside><h2>También puede interesarte</h2>{related_links}</aside></div></div>"""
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
<p>El titular atiende las consultas por correo o WhatsApp. Utiliza los datos de contacto y la información de la obra para responder a tu solicitud y, si lo pides, preparar un presupuesto. El tratamiento se basa en las gestiones previas a la contratación solicitadas por ti. Los datos se conservan mientras se tramita la consulta y, cuando corresponda, durante los plazos legales aplicables.</p>
<p>Puedes solicitar acceso, rectificación, supresión, limitación, oposición o portabilidad de tus datos escribiendo a {email()}. También puedes presentar una reclamación ante la <a href="https://www.aepd.es/">Agencia Española de Protección de Datos</a>.</p>
<h2>Navegación</h2><p>Cloudflare sirve la web y procesa información técnica de conexión. Esta web no instala cookies publicitarias ni incorpora herramientas de seguimiento comercial. Los enlaces a WhatsApp abren un servicio externo sujeto a su <a href="https://www.whatsapp.com/legal/privacy-policy-eea">política de privacidad</a>. Tú decides si envías el mensaje.</p></div>''',index=False)
page("/404.html","Página no encontrada","Volver a R² Reformas.",'<div class="wrap legal"><h1>No encontramos esa página</h1><a href="/">Volver a la portada</a></div>',index=False)
(out/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{esc(u)}</loc></url>' for u in urls)+'</urlset>')
(out/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {origin}/sitemap.xml\n")
# Cloudflare gestiona la redirección de www mediante una regla del dominio.
(out/"_headers").write_text("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Content-Security-Policy: default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; object-src 'none'
/revista/r2-01.pdf
  X-Robots-Tag: noindex
""")
print(len(urls),"URL indexables,",len(stories),"reportajes reales,", len(revista.relatos) if simulaciones else 0,"simulaciones")
