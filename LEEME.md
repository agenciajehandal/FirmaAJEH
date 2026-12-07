# Firma 6 — fuente canónica

Propuesta derivada de la Firma 5 (`C:\Claude\firma5-netlify`): todo igual, salvo
que las empresas del grupo **corren en una cinta continua**, sin pausas, a la
derecha de Grupo ATRIA, que queda fijo (50 px/s, 25 fps, ciclo de 8,6 s). Es un
solo GIF (`firma6-grupo.gif`, ~1,5 MB), enlazado entero a Grupo ATRIA: un GIF no
admite un enlace por logo. Pesa porque en una cinta que no para cambian todos
los pixeles en cada cuadro (a 1 px por cuadro serian 2,8 MB). Con
`CONTINUO = False` en el generador vuelve el carrusel con pausas (~600 KB).
El primer cuadro muestra los seis logos en fila: es lo que ve Outlook clásico.

Firma con **texto vivo** y **logo animado**, inspirada en la de Focus Garment
Tech que mandó lferrera (correo «LINK PAGINA WEB EN FIRMA», guardado en
`_fuentes/ejemplo-focus.msg`). Bajo la franja final van, sin rótulo, el logo de
Grupo ATRIA a la izquierda y sus empresas a la derecha: deja implícito que la
agencia es miembro del grupo.

Sitio de Netlify: **https://firmacorreoageh.netlify.app/**, conectado al repo
https://github.com/agenciajehandal/FirmaAJEH (rama main): cada push se publica
solo. Constante `SITIO` en `generar-firma6.py`. Las URLs de las imagenes quedan
en todos los correos enviados: no renombrar archivos ni el sitio.

## Qué contiene

    firma6-logo.gif        logo de la agencia con destello y respiración, 508x112 -> 254x56 (enlaza a la web)
    firma6-atria.png       logo de Grupo ATRIA bajo la franja, a la izquierda, 189x60 -> 94x30 (enlaza a
                           https://grupoatria.netlify.app/, constante GRUPO_ATRIA_URL)
    firma6-<red>.png       facebook, instagram, linkedin (64 -> 28 px)
    firma6-c-<dato>.png    telefono, whatsapp, web, ubicacion junto a cada dato (36 -> 18 px)
    firma6-linea.png       franja roja y azul de cierre
    firma6-grupo.gif       las empresas en cinta continua, 854x64 -> 427x32 (enlaza a Grupo ATRIA)
    index.html             vista previa (generada)
    outlook/Firma6.htm     firma de Outlook con imágenes remotas en Netlify (generada)
    outlook/Firma6-local.htm  la misma con imágenes en Firma6_archivos/ (generada)
    instalar-outlook.ps1   instala la variante local como «Firma6» en Outlook
    outlook/Firma6.txt     versión texto plano (generada)
    generar-firma6.py      rehace TODO lo anterior; no editar los generados a mano
    _fuentes/              logos (agencia, Grupo ATRIA y empresas del grupo en grupo/), «Iconos AGJEH.ai» (iconos oficiales) y el correo de ejemplo

## La animación

Frame 1: logo completo, quieto 2,2 s → un destello diagonal lo recorre (0,9 s)
→ el logo «respira»: crece un 3 % y vuelve (1,3 s, 16 cuadros de 80 ms) →
pausa 2,4 s → bucle de 6,7 s. Outlook clásico de escritorio solo pinta el
primer frame: ahí se ve el logo entero y quieto.

Pesa 167 KB: la respiración cambia todo el logo en cada cuadro y el GIF no
puede reaprovechar nada (solo el destello pesaba 34 KB). Con la firma local
eso viaja dentro de cada correo; con la de Netlify solo se descarga al abrir.

## Cambiar datos o persona

Editar `PERSONA`, `DIRECCION` o `ENLACES_REDES` en `generar-firma6.py` y correr

    python generar-firma6.py

Para otra persona del equipo basta cambiar `PERSONA`: las imágenes son las
mismas para todos.

## Desplegar

Igual que las firmas 3 y 4 (ver su LEEME): Netlify → Deploy manually →
arrastrar **esta carpeta completa** → nombre `firma6` → Visitor access
**Public**. Si el nombre sale distinto, cambiar `SITIO` y regenerar.
Después copiar `outlook/Firma6.htm` y `.txt` a `%APPDATA%\Microsoft\Signatures\`.

Las reglas de siempre: no renombrar archivos ni el sitio una vez enviado el
primer correo; las imágenes en la raíz; el sitio público.

## Instalada en Outlook (2026-12-07)

Instalada como **Firma6** con `instalar-outlook.ps1`, en su variante **local**:
las imágenes viven en `%APPDATA%\Microsoft\Signatures\Firma6_archivos` y
Outlook las incrusta en cada correo. No depende de Netlify. Cuando el sitio
esté publicado se puede pasar a `outlook/Firma6.htm` (imágenes remotas, correo
más liviano). Tras cambiar algo: `python generar-firma6.py` y volver a correr
el instalador.

## Trampas de Outlook (motor de Word), comprobadas

Se reproducen sin enviar correos: abrir `Firma6.htm` con Word por COM y
guardarlo como PDF (`SaveAs2(ruta, 17)`); Word pinta igual que Outlook.

- `line-height:0` en una celda con imagen la recorta por abajo, y
  `line-height:Npx` exacto la recorta por arriba. Las celdas con imágenes van
  **sin** `font-size`/`line-height`.
- Una imagen cuya tinta toca el borde pierde esa fila al escalarse (pantallas
  al 125 %): todos los PNG llevan un margen transparente.
- Una fila cuyo ancho suma justo el de la tabla recorta el último elemento:
  la tira del grupo lleva 8 px de holgura.
- `quantize(palette=...)` de Pillow manda el blanco a 252: el GIF fija a mano
  la entrada del fondo en blanco puro.

## Página de firmas para todo el personal

`index.html` (https://firmacorreoageh.netlify.app/) muestra una firma por cada
fila de `empleados.csv`, con buscador y tres botones por persona: **Copiar
firma** (Outlook nuevo y web, Gmail, webmail de iPage, iPhone), **Copiar solo
texto** (apps de Android) y **Descargar para Outlook** (el `.htm` para
`%APPDATA%\Microsoft\Signatures` en Outlook clásico). Las instrucciones para cada
programa están en la propia página. La vista de una sola firma pasó a
`vista-previa.html`.

Para agregar o cambiar a alguien: editar `empleados.csv` (columnas
`nombre,cargo,telefono,whatsapp,correo,direccion`; teléfono y WhatsApp
aceptan `2617-8899` o `+(504) 2617-8899`; una celda vacía quita esa fila de la
firma; sin `direccion` se usa la de la agencia), correr
`python generar-firma6.py` y subir a GitHub. El CSV no se sirve en el sitio
(`_redirects`).

Por qué una página: el correo está en iPage (POP3, MX webhost4life), que no
permite una firma central; cada persona la pone en su programa.
