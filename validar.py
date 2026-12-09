#!/usr/bin/env python3
"""Comprueba promociones.json antes de subirlo.

Uso:  python3 validar.py            (devuelve código 1 si hay errores)

Revisa: JSON válido, campos obligatorios, estados permitidos, fechas con
formato AAAA, AAAA-MM o AAAA-MM-DD, ids únicos, que no haya nada de
alquiler en el régimen, y que cada punto (lat, lon) caiga dentro de su zona de
zonas.geojson. Solo usa la librería estándar.
"""
import json
import re
import sys

ESTADOS = {"PREVISTA", "INSCRIPCION_ABIERTA", "INSCRIPCION_CERRADA", "EN_VENTA",
           "EN_CONSTRUCCION", "AGOTADA", "ENTREGADA"}
OBLIGATORIOS = ["id", "nombre", "municipio", "estado"]
FECHA = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")


def dentro(lon, lat, anillo):
    """Punto en polígono (ray casting)."""
    c = False
    j = len(anillo) - 1
    for i in range(len(anillo)):
        xi, yi = anillo[i]
        xj, yj = anillo[j]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def en_zona(lon, lat, geom):
    polis = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    for p in polis:
        if dentro(lon, lat, p[0]) and not any(dentro(lon, lat, h) for h in p[1:]):
            return True
    return False


def main():
    errores = []
    datos = json.load(open("promociones.json", encoding="utf-8"))
    zonas = {f["properties"]["clave"]: f["geometry"]
             for f in json.load(open("zonas.geojson", encoding="utf-8"))["features"]}
    if not FECHA.match(datos.get("actualizado") or ""):
        errores.append("'actualizado' falta o no tiene formato AAAA-MM-DD")
    vistos = set()
    for p in datos.get("promociones", []):
        pid = p.get("id", "?")
        for c in OBLIGATORIOS:
            if not p.get(c):
                errores.append(f"{pid}: falta '{c}'")
        if pid in vistos:
            errores.append(f"{pid}: id repetido")
        vistos.add(pid)
        if p.get("estado") not in ESTADOS:
            errores.append(f"{pid}: estado '{p.get('estado')}' no válido")
        if "alquiler" in ((p.get("regimen") or "") + " " + p.get("nombre", "")).lower():
            # El usuario solo quiere COMPRA (ni alquiler ni opción a compra).
            errores.append(f"{pid}: el régimen o el nombre es de alquiler (solo se admiten promociones de compra)")
        for h in p.get("historial", []):
            if not FECHA.match(h.get("fecha", "")) or not h.get("cambio"):
                errores.append(f"{pid}: entrada de historial mal escrita {h}")
        for f in p.get("fechas", []):
            if not FECHA.match(f.get("fecha", "")):
                errores.append(f"{pid}: fecha mal escrita '{f.get('fecha')}'")
        if p.get("solicitudPrevista") and not FECHA.match(p["solicitudPrevista"]):
            errores.append(f"{pid}: solicitudPrevista mal escrita")
        clave = f"Madrid · {p.get('distrito')}" if p.get("municipio") == "Madrid" else p.get("municipio")
        if clave not in zonas:
            errores.append(f"{pid}: zona '{clave}' no existe en zonas.geojson (¿distrito o municipio mal escrito?)")
        elif p.get("lat") is None or p.get("lon") is None:
            errores.append(f"{pid}: faltan lat/lon")
        elif not en_zona(p["lon"], p["lat"], zonas[clave]):
            errores.append(f"{pid}: el punto ({p['lat']}, {p['lon']}) cae fuera de '{clave}'")
    # ---- noticias.json ----
    TIPOS = {"PROMOCION", "FECHAS", "PLAN", "REQUISITOS", "PRECIOS_AYUDAS"}
    noticias = json.load(open("noticias.json", encoding="utf-8"))
    if not FECHA.match(noticias.get("actualizado") or ""):
        errores.append("noticias.json: 'actualizado' falta o está mal escrito")
    ids_n = set()
    for n in noticias.get("noticias", []):
        nid = n.get("id", "?")
        for c in ["id", "fecha", "titulo", "resumen", "tipo"]:
            if not n.get(c):
                errores.append(f"noticia {nid}: falta '{c}'")
        if nid in ids_n:
            errores.append(f"noticia {nid}: id repetido")
        ids_n.add(nid)
        if not FECHA.match(n.get("fecha") or ""):
            errores.append(f"noticia {nid}: fecha mal escrita")
        if n.get("tipo") not in TIPOS:
            errores.append(f"noticia {nid}: tipo '{n.get('tipo')}' no válido")
        if n.get("zona") and n["zona"] not in zonas:
            errores.append(f"noticia {nid}: zona '{n['zona']}' no existe")
        if n.get("promocionId") and n["promocionId"] not in vistos:
            errores.append(f"noticia {nid}: promocionId '{n['promocionId']}' no existe")
        if not n.get("fuentes"):
            errores.append(f"noticia {nid}: sin fuentes")
        if "alquiler" in (n.get("titulo") or "").lower():
            errores.append(f"noticia {nid}: es de alquiler (solo compra)")
    # ---- segundamano.json ----
    sm = json.load(open("segundamano.json", encoding="utf-8"))
    if not FECHA.match(sm.get("actualizado") or ""):
        errores.append("segundamano.json: 'actualizado' falta o está mal escrito")
    ids_s = set()
    for a in sm.get("anuncios", []):
        aid = a.get("id", "?")
        for c in ["id", "fecha", "titulo", "zona", "url", "fuente"]:
            if not a.get(c):
                errores.append(f"anuncio {aid}: falta '{c}'")
        if aid in ids_s:
            errores.append(f"anuncio {aid}: id repetido")
        ids_s.add(aid)
        if not FECHA.match(a.get("fecha") or ""):
            errores.append(f"anuncio {aid}: fecha mal escrita")
        if a.get("zona") and a["zona"] not in zonas:
            errores.append(f"anuncio {aid}: zona '{a['zona']}' no existe")
        if "alquiler" in ((a.get("titulo") or "") + (a.get("regimen") or "")).lower():
            errores.append(f"anuncio {aid}: es de alquiler (solo compra)")
    for e in sm.get("edificios", []):
        eid = e.get("id", "?")
        for c in ["id", "nombre", "zona"]:
            if not e.get(c):
                errores.append(f"edificio {eid}: falta '{c}'")
        if eid in ids_s:
            errores.append(f"edificio {eid}: id repetido")
        ids_s.add(eid)
        if e.get("zona") and e["zona"] not in zonas:
            errores.append(f"edificio {eid}: zona '{e['zona']}' no existe")
        if not e.get("fuentes"):
            errores.append(f"edificio {eid}: sin fuentes")
    total = len(datos.get("promociones", []))
    if errores:
        print(f"{len(errores)} error(es) en {total} promociones:")
        print("\n".join("  - " + e for e in errores))
        sys.exit(1)
    print(f"OK: {total} promociones, {len(ids_n)} noticias y {len(sm.get('anuncios', []))} anuncios + {len(sm.get('edificios', []))} edificios de 2ª mano válidos (actualizado {datos['actualizado']}).")


if __name__ == "__main__":
    main()
