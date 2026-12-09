# vpo-datos

Datos de la app Android **VPO Madrid** (personal). La app descarga
`promociones.json` desde:

https://raw.githubusercontent.com/javiergasca02-dev/vpo-datos/main/promociones.json

Todo lo que se suba a `main` llega al móvil la próxima vez que se abra la app.

## Qué busca el usuario

- **Solo vivienda protegida en COMPRA** en la Comunidad de Madrid: VPPB, VPPL,
  VPO, cooperativas, promociones privadas y públicas (EMVS, EMSV
  municipales...) que se vendan.
- **Nunca alquiler**: ni Plan Vive, ni alquiler asequible, ni alquiler con
  opción a compra. No añadir nada de eso.
- Toda la Comunidad: Madrid capital (todos los distritos, también el norte:
  Valdebebas, Madrid Nuevo Norte, Fuencarral...) y todos los municipios.
- No necesita vivienda adaptada (PMR), pero las promociones "solo PMR" se
  mantienen marcadas con `"soloPMR": true` (la app las puede ocultar).

## Formato de cada promoción (`promociones.json`)

```
{"actualizado": "AAAA-MM-DD", "promociones": [ { ... }, ... ]}
```

Campos (lo que no se sepa va a `null` o lista vacía; NO inventar datos):

| campo | qué es |
|---|---|
| id | único, en minúsculas con guiones (`mileta-berrocales`). No cambiarlo nunca: la app lo usa |
| nombre, promotora | texto |
| municipio | nombre exacto como en `zonas.geojson` (p. ej. `Las Rozas de Madrid`) |
| distrito | solo si municipio = `Madrid`: uno de los 21 distritos (`Vicálvaro`, `Hortaleza`...) |
| barrio, direccion | texto |
| lat, lon | coordenadas; si no hay dirección, el centro del desarrollo o del municipio. Deben caer dentro de su zona |
| ubicacionAproximada | `true` si el punto no es la dirección exacta |
| regimen | `VPPB · cooperativa`, `VPPL`, `VPPB · promoción pública`... |
| estado | `PREVISTA`, `INSCRIPCION_ABIERTA`, `INSCRIPCION_CERRADA`, `EN_VENTA`, `EN_CONSTRUCCION`, `AGOTADA`, `ENTREGADA` |
| solicitable | `true` si ahora mismo se puede solicitar o comprar; `false` si no; `null` si no se sabe |
| soloPMR | `true` si solo quedan viviendas reservadas a discapacidad |
| solicitudPrevista | para las previstas: `AAAA-MM` o `AAAA` en que se espera poder solicitar, SOLO si una fuente lo dice |
| solicitudPrevistaNota | de dónde sale esa fecha o por qué no la hay |
| numViviendas, plantas | números |
| ascensor, garaje, trastero | `true`/`false`/`null` |
| plazasGaraje, garajeNota | plazas por vivienda y aclaración |
| zonasComunes | lista de textos |
| tipologias | lista de `{dormitorios, unidades, superficieUtil, terraza, precioDesde, precioHasta}` |
| precioDesde, precioHasta | euros (indicar en `notas` si es sin IVA) |
| entradaPct, plazosPago | % que se paga antes de la entrega y explicación |
| requisitos | lista de textos |
| fechas | lista de `{tipo, fecha (AAAA, AAAA-MM o AAAA-MM-DD), confirmada, nota}` |
| web | web oficial de la promoción |
| fuentes | lista de `{titulo, url}`: SIEMPRE al menos una |
| actualizado | fecha en que se revisó esa promoción |
| notas | texto libre |
| preinscripcion, capitalSocial | euros que se pagan al apuntarse a la cooperativa (si se sabe) |
| historial | lista de `{fecha, cambio}`: AÑADIR una entrada cada vez que cambie algo importante (estado, solicitable, precio, fecha prevista). No borrar entradas |
| ejemplo | siempre `false` |

## Noticias (`noticias.json`)

```
{"actualizado": "AAAA-MM-DD", "noticias": [ { ... } ]}
```

Pestaña "Novedades" de la app. Noticias de internet sobre vivienda protegida
EN VENTA en la Comunidad de Madrid: promociones anunciadas, aperturas o
cierres de plazos, planes urbanísticos, cambios de requisitos, precios y
ayudas. Nada de alquiler.

| campo | qué es |
|---|---|
| id | único, minúsculas con guiones |
| fecha | fecha de la noticia (`AAAA-MM-DD`, o `AAAA-MM` si no se sabe el día) |
| titulo | titular corto escrito con tus palabras |
| resumen | 1–2 frases con tus palabras (no copiar el texto de la noticia) |
| tipo | `PROMOCION`, `FECHAS`, `PLAN`, `REQUISITOS`, `PRECIOS_AYUDAS` |
| zona | clave de `zonas.geojson` (`Madrid · Vicálvaro`, `Getafe`...) o `null` si es general |
| promocionId | id de la promoción relacionada en promociones.json, o `null` |
| fuentes | lista de `{titulo, url}`, al menos una |

Ordenadas de más nueva a más antigua. Borrar las de más de 12 meses.

## Segunda mano (`segundamano.json`)

```
{"actualizado": "AAAA-MM-DD", "anuncios": [ { ... } ], "edificios": [ { ... } ]}
```

Pestaña "Segunda mano" de la app. Dos tipos de anuncio, SOLO venta:

1. **A precio de protegida**: cualquier piso en venta cuyo precio total entre
   sus m² sea como mucho el precio máximo de la VPPL de su municipio + 200 €/m².
   Límite 2026: zona A 2.983,03 + 200 = **3.183 €/m²**; zona B 2.570,48 + 200
   = 2.770 €/m²; zona C 2.306,03 + 200 = 2.506 €/m² (zonas en `validar.py`).
2. **Dice ser protegida**: anuncios con el texto VPO, VPP, VPPB, VPPL o
   "protección oficial" (`"protegida": true`), aunque pasen del límite.

NO añadir: nuda propiedad, pisos ocupados o "sin posesión", subastas, cesiones
de remate, cuotas/porcentajes de una vivienda, alquiler, multipropiedad,
locales o trasteros. Prioridad: norte y noreste de Madrid (Pinar de
Chamartín, Hortaleza, Sanchinarro, Las Tablas, Valdebebas, Montecarmelo,
Arroyo del Fresno, Tres Olivos) y Alcobendas / San Sebastián de los Reyes;
después el resto de la Comunidad.

Presupuesto del usuario: **hasta 250.000 €** (la app filtra; se pueden
guardar más caros, pero busca sobre todo los que entren).

Cómo buscar (las webs de portales no se pueden abrir directamente; usar el
buscador web): consultas como `"VPPL" piso venta Sanchinarro`,
`"protección oficial" piso Las Tablas idealista`, `site:idealista.com/inmueble
VPPB Hortaleza`, `"precio máximo legal" piso venta Alcobendas`, y las páginas
`idealista.com/buscar/venta-viviendas/madrid-madrid/viviendas_vppl/` (también
`viviendas_vppb`, `vpo`, `proteccion_oficial`; y `alcobendas-madrid`,
`san-sebastian-de-los-reyes-madrid`, `tres-cantos-madrid`). Las cooperativas
y promociones nuevas van a `promociones.json`, no aquí.

`anuncios`:

| campo | qué es |
|---|---|
| id | único, minúsculas con guiones |
| fecha | día en que se encontró (`AAAA-MM-DD`) |
| titulo | corto, con tus palabras |
| zona | clave de `zonas.geojson` (`Madrid · Hortaleza`, `Alcobendas`...) |
| barrio, regimen | texto o `null` |
| m2 | superficie que pone el anuncio (normalmente construida) |
| m2Utiles | solo si el anuncio la da |
| dormitorios, precioPedido | números |
| protegida | `true` si el anuncio dice VPO/VPP/VPPB/VPPL/protección oficial; si no, `false` |
| lat, lon | punto del anuncio o centro del barrio; debe caer dentro de su zona |
| ubicacionAproximada | `true` si no es la dirección exacta |
| url | enlace al anuncio |
| fuente | portal (Idealista, Fotocasa...) |
| nota | texto o `null` |

Lo que no se sepa: `null` (NO inventar). Sin `precioPedido` y `m2` solo se
admite si `protegida` es `true`. Borrar los anuncios de más de 30 días o que
ya no existan.

`edificios` (urbanizaciones con vivienda protegida, para saber dónde buscar):
`id, nombre, zona, barrio, regimen, viviendas, finProteccion (texto, p. ej.
"≈2031"), nota, fuentes` (al menos una fuente).

## Al actualizar

1. Revisar las promociones existentes: estado, si siguen abiertas, precios,
   fechas nuevas (sobre todo `solicitudPrevista` de las previstas).
2. Buscar promociones nuevas de compra (fuentes en `README.md`).
3. Buscar reventas de vivienda protegida para `segundamano.json` (sobre todo
   en el norte) y quitar anuncios caducados.
4. Añadir a `noticias.json` las noticias nuevas encontradas y, en cada
   promoción que cambie, una entrada en su `historial`.
5. Poner la fecha de hoy en `actualizado` (arriba, en los tres archivos) y en
   cada promoción tocada.
6. `python3 validar.py` debe decir OK antes de hacer commit.
7. Commit en `main` con un mensaje que resuma los cambios en español.
