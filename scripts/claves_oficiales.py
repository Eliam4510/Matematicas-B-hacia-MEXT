"""Valores numéricos de las claves oficiales, para comprobar que una práctica no repite la respuesta de un oficial.

Uso en un verificar.py (ESTANDAR §4.5, requisito de las prácticas adicionales):

    from claves_oficiales import clave_de_algun_oficial
    V.ok(not clave_de_algun_oficial(sp.Rational(63, 16)), "la respuesta 63/16 no es la clave de ningún oficial")

`clave_de_algun_oficial(v)` devuelve los ids de los oficiales cuya clave completa es el número v (clave de una sola casilla,
leída de datos/problemas.csv, columna respuesta_oficial). `casilla_de_algun_oficial(v)` amplía a cualquier casilla de
cualquier clave: sirve de aviso, no de falla, porque los enteros pequeños aparecen como casilla suelta en muchos oficiales.
"""
import re
from functools import lru_cache

import sympy as sp

import comun as C


def _simple(linea):
    """Número exacto que es la casilla entera, o None si no es un número simple (intervalos, pares, expresiones con letras)."""
    s = re.sub(r"Puntuaci.n.*", "", linea).strip()
    s = s.replace(r"\(", "").replace(r"\)", "").strip()
    s = re.sub(r"\((?:tambi.n|el |es decir|la desv)[^)]*\)", "", s).strip()
    s = re.sub(r"^[①-⑨]\s*", "", s)
    s = re.sub(r"^\([0-9]\)\s*", "", s)
    s = re.sub(r"^[A-I]\s*=\s*", "", s).strip()
    t = s.replace(r"\dfrac", "").replace(r"\frac", "").replace("−", "-")
    t = re.sub(r"\\sqrt\{(\d+)\}", r"sqrt(\1)", t)
    t = re.sub(r"\{(-?[^{}]+)\}\{([^{}]+)\}", r"((\1)/(\2))", t)
    t = t.replace(r"\pi", "pi").replace(" ", "")
    t = re.sub(r"(\d)(sqrt|pi)", r"\1*\2", t)
    try:
        v = sp.sympify(t, rational=True)
    except Exception:
        return None
    if not isinstance(v, sp.Basic) or v.free_symbols:
        return None
    return sp.nsimplify(v)


@lru_cache(maxsize=1)
def _tablas():
    unica, cualquiera = {}, {}
    for fila in C.leer_csv(C.DATOS / "problemas.csv"):
        lineas = [x for x in fila["respuesta_oficial"].split("<br>") if x.strip() and not x.strip().startswith("Puntuaci")]
        valores = [_simple(x) for x in lineas]
        for v in valores:
            if v is not None:
                cualquiera.setdefault(v, []).append(fila["id"])
        if len(lineas) == 1 and valores[0] is not None:
            unica.setdefault(valores[0], []).append(fila["id"])
    return unica, cualquiera


def clave_de_algun_oficial(valor):
    """Ids de los oficiales cuya clave de una sola casilla es exactamente `valor` (lista vacía si ninguno)."""
    return list(_tablas()[0].get(sp.nsimplify(sp.sympify(valor)), []))


def casilla_de_algun_oficial(valor):
    """Ids de los oficiales con alguna casilla igual a `valor` (aviso informativo)."""
    return list(_tablas()[1].get(sp.nsimplify(sp.sympify(valor)), []))
