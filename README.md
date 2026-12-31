# R² Reformas

Sitio estático para viviendas y comunidades de Vigo y alrededores. La portada, la revista y las nueve fichas se generan con Python. La fuente Manrope se sirve desde el propio dominio y su licencia está en `assets`. La portada permite comparar cuatro estancias con ratón, pantalla táctil o teclado. Sin JavaScript se muestran los cuatro acabados. La edición impresa se guarda en `ediciones/` y se distribuye con el resto de la web.

## Edición

- En `servicios.json` se encuentran los textos y borradores de WhatsApp de cada especialidad. El selector de municipio y trabajo genera un borrador local en `assets/consulta.js`. Los mensajes de base deben funcionar por sí solos sin JavaScript y sin campos entre corchetes.
- En `config.json` se mantienen los datos públicos de contacto y del titular. El teléfono sigue el formato internacional sin espacios. El NIF y el domicilio están pendientes de completar.
- En `build.py` están las plantillas, el mapa de enlaces y la generación del sitemap. En `assets/main.css` se define el diseño.
- Para un nuevo reportaje, seguir la [guía](GUIA.md) y duplicar [la plantilla](plantilla.json). Los originales, justificantes y borradores no se suben al repositorio público.

## Generación y prueba

Usar Python 3.12 o posterior. El sitio inicial se genera solo con la biblioteca estándar. Para compilar reportajes se necesita Pillow en el entorno de Python.

```sh
python3 -B -m unittest -v
python3 -B build.py
python3 -m http.server 8927 -b 127.0.0.1 -d dist
```

La salida regenerable es `dist/`. Con el servidor encendido, ejecutar en otra terminal las pruebas de navegación y accesibilidad con Node 22 o superior y Chrome instalado.

```sh
npm ci
mkdir -p pruebas
node qa/check.cjs
node qa/galeria.cjs http://127.0.0.1:8927
node qa/portada.cjs http://127.0.0.1:8927
node qa/pista.cjs http://127.0.0.1:8927
node qa/consulta.cjs http://127.0.0.1:8927
node qa/cabecera.cjs http://127.0.0.1:8927
node qa/revista.cjs http://127.0.0.1:8927
python3 qa/historias.py
```

La prueba de historias necesita Pillow. Emplea gráficos de colores planos en un directorio temporal. Para comparar la publicación con los archivos locales, usar `python3 qa/public.py https://r2-reformas.pages.dev`. Revisar aparte las redirecciones, el certificado y las posibles transformaciones del dominio.

## Producción

El proyecto de Cloudflare Pages se llama `r2-reformas`. La carga es directa. Los cambios de GitHub no se publican automáticamente. Tras probar, comprimir **el contenido de dist** y conservar `_headers` en la raíz del ZIP. La redirección de www al dominio principal se gestiona mediante una regla en Cloudflare. En Pages elegir el proyecto, crear una implementación de producción y verificar la dirección publicada y el dominio. Con Wrangler autenticado en la cuenta correcta, también puede utilizarse `npx wrangler pages deploy dist --project-name r2-reformas --branch main`.

Cada nueva compilación de producción debe hacerse con todas las fichas y copias aprobadas disponibles. Como los expedientes de fotos se guardan aparte, una copia limpia del repositorio por sí sola no incluye esos materiales. Para retirar una publicación verificar también las URL históricas de despliegue y cachés.

### Actualización de estilos y scripts

Al compilar, cada archivo CSS y JS recibe un nombre que incluye una huella de su contenido. Publica el directorio completo para que el HTML y sus archivos correspondan al mismo despliegue. Ejecuta `node qa/cache.cjs` tras generar el sitio para comprobar la navegación de quienes tienen estilos anteriores en caché.
