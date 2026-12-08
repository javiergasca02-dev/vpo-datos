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
| ejemplo | siempre `false` |

## Al actualizar

1. Revisar las promociones existentes: estado, si siguen abiertas, precios,
   fechas nuevas (sobre todo `solicitudPrevista` de las previstas).
2. Buscar promociones nuevas de compra (fuentes en `README.md`).
3. Poner la fecha de hoy en `actualizado` (arriba) y en cada promoción tocada.
4. `python3 validar.py` debe decir OK antes de hacer commit.
5. Commit en `main` con un mensaje que resuma los cambios en español.
