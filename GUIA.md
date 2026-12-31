# Reportajes de R² Reformas

MKT-20261231-82 v2 · Módulo editorial para producción pública directa. No hay demostración publicable. La plantilla vacía produce una cadena vacía.

## Alta de una historia

1. Duplicar `plantilla.json` en la carpeta de entradas `obras/`. Un archivo UTF-8 por obra, con un identificador estable sin datos privados. Mantener `aprobada` en `false` durante la revisión. No servir los JSON, originales ni pruebas al público.
2. Registrar en `pregunta` la pregunta real del cliente con permiso para reproducirla, sin datos personales. Dar a `titulo` una frase concreta sobre la decisión. No numerar las obras. Rellenar `punto_de_partida`, `decision`, `detalle` y `resultado` con lo observado, qué se conservó o cambió y por qué, el problema que evitó un detalle de ejecución y qué cambió al final. Usar texto plano. Omitir direcciones en todos los campos. Dejar `municipio` vacío y `publicar_municipio` en `false` salvo permiso específico para el topónimo.
3. Guardar originales aparte. Seleccionar pocas fotos reales, preparar copias optimizadas y verificar la retirada de metadatos de ubicación. Revisar caras, reflejos, documentos, matrículas, números de portal, nombres de archivo y cualquier dato identificable. Excluir material sin autorización. No usar IA, reconstrucciones ni fotos de otra obra.
4. En `fotos` dejar una toma `antes` y otra `despues`. Eliminar los objetos completos de `durante` y `detalle` si no existen esas imágenes. Se pueden repetir estas dos fases en orden documental. Para una cubierta se pueden incluir saneado y aplicación por capas solo cuando haya fotografías reales de esos momentos. El servicio de tejados es independiente del reportaje.
5. Cada foto requiere `src` de la copia pública, `ancho` y `alto` reales en píxeles enteros, `pie` que explique qué se aprecia, `alt` que describa la imagen y `autoria` con el crédito autorizado para mostrar. Usar rutas desde la raíz como `/assets/obras/identificador/antes.webp`, con directorios y nombre en letras ASCII, números, guiones o guiones bajos. Extensiones admitidas en minúscula, avif, webp, jpg, jpeg o png. Marcar en cada foto `real`, `permiso` y `privacidad_revisada` como `true` solo después de comprobarlo y conservar los justificantes en privado.
6. Dejar `comparables` en `false` si cambia el ángulo, la distancia o el encuadre, o si hay dudas. Se mostrarán fotos en secuencia con pies. Para superponerlas hay que verificar el mismo punto de vista y marcar `true`. El módulo exige además igual proporción. No deformar ni recortar para forzar la coincidencia.
7. Indicar `servicio`, una `ruta_servicio` interna comprobada o cadena vacía y `consulta_whatsapp` como mensaje editable por el visitante que mencione el servicio y pida su municipio. No guardar un número en la ficha. El archivo `config.json` aporta el teléfono confirmado. Ningún mensaje se envía al cargar el fragmento.
8. Tras verificar que la obra es real, que está autorizada para publicación y que se ha validado el reportaje completo, marcar respectivamente `real`, `permiso_publicacion` y `aprobada` como `true`. Revalidar cualquier cambio. Se rechazan campos desconocidos. No usar cadenas de texto ni números para los permisos. La validación comprueba declaraciones, no sustituye la revisión de evidencias, de imágenes o de derechos.

## Archivos y publicación

Copia la plantilla en `obras/nombre-del-reportaje.json`, usando solo minúsculas sin tildes, dígitos y guiones. Mantén las copias destinadas a la web en `assets/obras/nombre-del-reportaje/`. Las dos carpetas quedan fuera del repositorio público. Conserva una copia de seguridad junto con los originales. El identificador se convierte en la ruta pública del artículo. Usa en `ruta_servicio` el enlace exacto de la ficha, por ejemplo `/impermeabilizacion-de-tejados/`.

Con Pillow instalado, ejecuta `python3 -B build.py`. Se comprueba tamaño de archivo hasta 1,5 MB, dimensiones y ausencia de EXIF y XMP detectables. Revisa también cada imagen visualmente. El índice y el enlace del menú aparecen al aprobar la primera historia y desaparecen al retirar la última. Cambiar una sola bandera de publicación de una foto de una obra ya aprobada impide compilar. Retira primero la aprobación del reportaje para excluirlo. Publica el resultado según el README.

## Comprobación local

En terminal, en la carpeta que contiene `editorial.py`, `plantilla.json` y `test_editorial.py`, ejecutar `python3 -B -m unittest -v test_editorial`. No requiere instalación, servidor, imágenes ni conexión. Los marcadores de prueba se crean solo en memoria.

En la integración final, revisar también con móvil real y teclado. Al tabular debe verse el foco. Flechas ajustan la parte visible de Antes, Inicio muestra Después y Fin muestra Antes. Los botones Antes, Mitad y mitad y Después deben funcionar sin arrastrar. Revisar los dos pies y textos alternativos, probar sin JavaScript y confirmar que un gesto vertical desplaza la página. Para repetir la regresión, arrastrar hasta aproximadamente el 78 %, soltar y deslizar hacia arriba desde el 22 % de la barra. Al terminar deben conservarse valor, recorte, texto accesible y estado de los botones. Una pulsación breve en ese mismo punto sí debe cambiar el valor. Comprobar también que se puede ampliar con dos dedos. Para ángulos distintos no debe existir barra. Verificar los enlaces sin enviar mensajes.

Para WhatsApp escribe una consulta completa sin corchetes, direcciones ni nombres del cliente. El selector permite elegir otro servicio e indicar el municipio antes de abrir la aplicación.
