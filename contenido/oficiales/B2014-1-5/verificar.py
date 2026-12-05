"""Verificación de MEXT 2014 · Sección 1 · Pregunta 5 (B2014-1-5).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  3. la Discusión (variantes de la pregunta, método general) y la Trampa;
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import re
import sys
from itertools import product
from math import isqrt, prod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)


def divisores(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def tau(n):
    return len(divisores(n))


def sigma(n):
    return sum(divisores(n))


def es_cuadrado(n):
    return isqrt(n) ** 2 == n


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
V.ok(6 * 100 == 600 == (2 * 3) * (2**2 * 5**2) == 2**3 * 3 * 5**2 and sp.factorint(600) == {2: 3, 3: 1, 5: 2},
     "600 = 6·100 = (2·3)(2²·5²) = 2³·3·5²", en=("solucion", "$600 = 6 \\cdot 100 = (2 \\cdot 3)"))
V.ok(sorted(2**a * 3**b * 5**c for a in range(4) for b in range(2) for c in range(3)) == divisores(600),
     "los divisores de 600 son 2^a·3^b·5^c con a ≤ 3, b ≤ 1, c ≤ 2 (24 números, todos distintos)",
     en=("solucion", "Los divisores son $2^{b_1} \\cdot 3^{b_2} \\cdot 5^{b_3}$"))
V.ok(tau(600) == (3 + 1) * (1 + 1) * (2 + 1) == 4 * 2 * 3 == 24, "τ(600) = 4·2·3 = 24",
     en=("solucion", "\\tau(600) = (3 + 1)(1 + 1)(2 + 1)"))
V.ok(sigma(600) == (1 + 2 + 4 + 8) * (1 + 3) * (1 + 5 + 25), "σ(600) = (1 + 2 + 4 + 8)(1 + 3)(1 + 5 + 25)",
     en=("solucion", "\\sigma(600) = (1 + 2 + 4 + 8)(1 + 3)(1 + 5 + 25)"))
V.ok(1 + 2 + 4 + 8 == 15 == (2**4 - 1) // (2 - 1) and 1 + 3 == 4 and 1 + 5 + 25 == 31 == (5**3 - 1) // (5 - 1),
     "1 + 2 + 4 + 8 = 15 = (2⁴ − 1)/(2 − 1); 1 + 3 = 4; 1 + 5 + 25 = 31 = (5³ − 1)/(5 − 1)",
     en=("solucion", "$1 + 2 + 4 + 8 = 15$,"))
V.ok(15 * 4 * 31 == 60 * 31 == 1860 == sigma(600), "σ(600) = 15·4·31 = 60·31 = 1860",
     en=("solucion", "\\sigma(600) = 15 \\cdot 4 \\cdot 31"))
V.ok(2**3 * 3 * 5**2 == 8 * 75 == 600, "comprobación: 2³·3·5² = 8·75 = 600",
     en=("solucion", "Comprobación: $2^3 \\cdot 3 \\cdot 5^2 = 8 \\cdot 75 = 600$"))
V.ok(15 * 4 * 31 == 15 * 124 == 1860 and 4 * 31 == 124, "comprobación: 15·4·31 = 15·124 = 1860",
     en=("solucion", "Comprobación: $15 \\cdot 4 \\cdot 31 = 15 \\cdot 124 = 1860$"))
V.ok(not es_cuadrado(600) and any(e % 2 for e in sp.factorint(600).values()) and tau(600) % 2 == 0
     and all((tau(n) % 2 == 1) == es_cuadrado(n) for n in range(1, 2000)),
     "criterio de la Regla 3 (τ(n) impar ⇔ n cuadrado), comprobado para n < 2000; la Solución no lo aplica a 600 por escrito "
     "(600 tiene exponentes impares, no es cuadrado y τ(600) = 24 es par)")
V.ok("la paridad de $\\tau$" not in (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
     and "$\\tau(n)$ es impar solo si $n$ es un cuadrado perfecto" in (V.carpeta / "solucion.tex").read_text(encoding="utf-8"),
     "extensión: la paridad de τ se dice una sola vez (Regla 3), no también al cerrar el método general")
# Errores típicos que la comprobación por remultiplicación detecta
V.ok(2**2 * 3 * 5**2 == 300 != 600 and 2**3 * 3 * 5 == 120 != 600,
     "comprobación: las factorizaciones erróneas típicas (2²·3·5² = 300, 2³·3·5 = 120) no dan 600")
V.clave([tau(600), sigma(600)])
V.ok(float(V.fila["puntos"]) == 5 + 5 and V.fila["pts_por_casilla"] == "5.0" and V.fila["casillas"] == "2",
     "nota de la respuesta: 5 puntos por casilla = los 10 del problema")

# Cita (Estrategia): el oficial B2019-1-1 tiene la misma estructura
filas = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok(filas["B2019-1-1"]["clave"] == "4 | 2696" and "positive divisors" in filas["B2019-1-1"]["enunciado"]
     and tau(2019) == 4 and sigma(2019) == 2696 and set(sp.factorint(2019).values()) == {1},
     "cita: MEXT 2019 · 1-(1) pide lo mismo para 2019 = 3·673, con exponentes 1 (clave oficial 4 | 2696)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
imp = [d for d in divisores(600) if d % 2 == 1]
V.ok(len(imp) == 2 * 3 == 6 and imp == divisores(75) and 75 == 3 * 5**2,
     "impares: a = 0, b y c libres: 2·3 = 6 divisores, los de 75 = 3·5²",
     en=("solucion", "Impares: $b_1 = 0$"))
m5 = [d for d in divisores(600) if d % 5 == 0]
V.ok(len(m5) == 4 * 2 * 2 == 16 and sorted(m5) == sorted(2**a * 3**b * 5**c for a in range(4) for b in range(2) for c in (1, 2)),
     "múltiplos de 5: c ∈ {1, 2}: 4·2·2 = 16 divisores", en=("solucion", "Múltiplos de 5: $b_3 \\in \\{1, 2\\}$"))
cua = [d for d in divisores(600) if es_cuadrado(d)]
V.ok(len(cua) == 2 * 1 * 2 == 4 and cua == [1, 4, 25, 100]
     and sorted(2**a * 3**b * 5**c for a in (0, 2) for b in (0,) for c in (0, 2)) == cua,
     "cuadrados perfectos: a ∈ {0, 2}, b = 0, c ∈ {0, 2}: 2·1·2 = 4 divisores, 1, 4, 25, 100",
     en=("solucion", "Cuadrados perfectos: $b_1 \\in \\{0, 2\\}$"))
V.ok((1 + 3) * (1 + 5 + 25) == 4 * 31 == 124 and sum(imp) == 124 == sigma(75),
     "suma de los divisores impares de 600: (1 + 3)(1 + 5 + 25) = 4·31 = 124", en=("solucion", "Suma de los impares"))
prods = [x * y * z for x, y, z in product([1, 2, 4, 8], [1, 3], [1, 5, 25])]
V.ok(len(prods) == 4 * 2 * 3 == 24 and len(set(prods)) == 24 and sorted(prods) == divisores(600)
     and sum(prods) == sigma(600) == (1 + 2 + 4 + 8) * (1 + 3) * (1 + 5 + 25),
     "al desarrollar (1 + 2 + 4 + 8)(1 + 3)(1 + 5 + 25) salen 24 productos distintos: son los 24 divisores y suman σ(600)",
     en=[("solucion", "Al desarrollar $(1 + 2 + 4 + 8)(1 + 3)(1 + 5 + 25)$"),
         ("solucion", "Son los 24 divisores, sin repetir")])
divs = divisores(600)
V.ok(sorted(600 // d for d in divs) == divs and sum(sp.Rational(1, d) for d in divs) == sp.Rational(sigma(600), 600)
     == sp.Rational(1860, 600) == sp.Rational(31, 10),
     "corolario: Σ 1/d = (1/600)·Σ 600/d = σ(600)/600 = 1860/600 = 31/10 (600/d recorre los divisores)",
     en=("solucion", "Suma de los inversos"))
V.ok(prod(divs) == 600**12 == 600**(tau(600) // 2) and len([d for d in divs if d < 600 // d]) == 12,
     "corolario: el producto de los 24 divisores es 600¹², 12 pares d·(600/d) = 600",
     en=("solucion", "Producto de los divisores: $600^{12}$"))
# Estructura de «La matemática detrás»: el anuncio de «dos corolarios» va justo antes de los dos renglones que lo son
_sol = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
_i_teorema = _sol.index("Son los 24 divisores, sin repetir")
_i_anuncio = _sol.index("dos corolarios")
_i_suma_inv = _sol.index("Suma de los inversos")
_i_producto = _sol.index("Producto de los divisores")
V.ok(_i_teorema < _i_anuncio < _i_suma_inv < _i_producto
     and _sol[_i_anuncio:_i_suma_inv].count("\\F{") == 1
     and "todo divisor de 600 tiene sus exponentes en la caja" in _sol
     and sorted(e for e in sp.factorint(600).values() if e > 1) == [2, 3]
     and "dos de los tres primos llevan exponente mayor que 1" in _sol
     and all(any(d == 2**a * 3**b * 5**c for a in range(4) for b in range(2) for c in range(3)) for d in divisores(600)),
     "estructura: los dos primeros renglones (teorema fundamental) preceden al anuncio de los corolarios; todo divisor "
     "de 600 tiene sus exponentes en la caja 4×2×3; en 600 solo dos de los tres exponentes superan 1")
# Método directo y general
V.ok(tau(600) == 4 * 2 * 3 == 24, "método directo: τ = 4·2·3 = 24", en=("solucion", "600 = 2^3 \\cdot 3 \\cdot 5^2 \\implies"))
V.ok(15 * 4 * 31 == 1860 == sigma(600), "método directo: σ = 15·4·31 = 1860", en=("solucion", "\\sigma = 15 \\cdot 4 \\cdot 31 = 1860"))
peq = [d for d in range(1, 25) if 600 % d == 0]
comp = [600 // d for d in peq]
V.ok(24**2 == 576 < 600 < 625 == 25**2 and isqrt(600) == 24,
     "método general: 24² = 576 < 600 < 625 = 25²", en=("solucion", "$24^2 = 576 < 600 < 625 = 25^2$: basta"))
V.ok(peq == [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 24] and len(peq) == 12 and 2 * len(peq) == 24 == tau(600)
     and all(d != 600 // d for d in peq),
     "método general: 12 divisores ≤ 24, ninguno igual a su complementario; τ = 2·12 = 24",
     en=("solucion", "Divisores $d \\le 24$"))
V.ok(comp == [600, 300, 200, 150, 120, 100, 75, 60, 50, 40, 30, 25], "método general: complementarios 600/d",
     en=("solucion", "Complementarios: $600, 300"))
V.ok(1 + 2 + 3 + 4 + 5 + 6 + 8 + 10 + 12 + 15 + 20 + 24 == 110 == sum(peq), "método general: suma de los d = 110",
     en=("solucion", "$1 + 2 + 3 + 4 + 5 + 6 + 8 + 10 + 12 + 15 + 20 + 24 = 110$"))
V.ok(600 + 300 + 200 + 150 + 120 + 100 == 1470 == sum(comp[:6]),
     "método general: 600 + 300 + 200 + 150 + 120 + 100 = 1470",
     en=("solucion", "$600 + 300 + 200 + 150 + 120 + 100 = 1470$"))
V.ok(75 + 60 + 50 + 40 + 30 + 25 == 280 == sum(comp[6:]) and 1470 + 280 == 1750 == sum(comp),
     "método general: 75 + 60 + 50 + 40 + 30 + 25 = 280 y 1470 + 280 = 1750 = suma de los complementarios",
     en=("solucion", "$75 + 60 + 50 + 40 + 30 + 25 = 280$"))
V.ok(110 + 1470 + 280 == 110 + 1750 == 1860 == sigma(600) and sorted(peq + comp) == divisores(600),
     "método general: σ = 110 + 1750 = 1860; las dos listas son todos los divisores", en=("solucion", "\\sigma = 110 + 1470 + 280 = 110 + 1750 = 1860"))
V.ok(len(peq) + len(peq) - 1 == 23 and len(range(1, 25)) == 24, "método general: 24 pruebas y 23 sumas")
# Trampa (el error de σ es omitir el 1 de cada paréntesis)
V.ok(3 + 1 + 2 == 6 and (2 + 4 + 8) * 3 * (5 + 25) == 14 * 3 * 30 == 1260
     and [d for d in divisores(600) if d < 10] == [1, 2, 3, 4, 5, 6, 8] and 7 > 6
     and 4 * 2 * 3 == 24 and 15 * 4 * 31 == 1860,
     "Trampa: 3 + 1 + 2 = 6; (2 + 4 + 8)·3·(5 + 25) = 1260; siete divisores < 10 (1, 2, 3, 4, 5, 6, 8)")
V.ok(sorted(divisores(600))[-5:] == [120, 150, 200, 300, 600] and 600 + 300 + 200 + 150 + 120 == 1370 > 1260
     and 1370 > (1 + 8) * (1 + 3) * (1 + 25) == 936 and 1370 > 36,
     "Trampa: los cinco mayores divisores suman 1370 > 1260 (también descarta 936 y 36)")

# =============================================================================================
# 3. Prácticas y soluciones
# =============================================================================================
# Gemela
V.ok(72 * 10 == 720 == (2**3 * 3**2) * (2 * 5) == 2**4 * 3**2 * 5 and sp.factorint(720) == {2: 4, 3: 2, 5: 1},
     "gemela: 720 = 72·10 = (2³·3²)(2·5) = 2⁴·3²·5", en=("respuestas", "$720 = 72 \\cdot 10"))
V.ok(tau(720) == (4 + 1) * (2 + 1) * (1 + 1) == 5 * 3 * 2 == 30, "gemela: τ(720) = 5·3·2 = 30",
     en=("respuestas", "\\tau(720) = (4 + 1)(2 + 1)(1 + 1)"))
V.ok(sigma(720) == (1 + 2 + 4 + 8 + 16) * (1 + 3 + 9) * (1 + 5), "gemela: σ(720) = (1 + 2 + 4 + 8 + 16)(1 + 3 + 9)(1 + 5)",
     en=("respuestas", "\\sigma(720) = (1 + 2 + 4 + 8 + 16)"))
V.ok(1 + 2 + 4 + 8 + 16 == 31 == (2**5 - 1) // (2 - 1) and 1 + 3 + 9 == 13 == (3**3 - 1) // (3 - 1) and 1 + 5 == 6,
     "gemela: 1 + 2 + 4 + 8 + 16 = 31; 1 + 3 + 9 = 13; 1 + 5 = 6", en=("respuestas", "$1 + 2 + 4 + 8 + 16 = 31$"))
V.ok(31 * 13 == 403 and 403 * 6 == 2418 == sigma(720), "gemela: σ(720) = 31·13·6 = 403·6 = 2418",
     en=("respuestas", "\\sigma(720) = 31 \\cdot 13 \\cdot 6"))
V.ok(26**2 == 676 < 720 < 729 == 27**2 and not es_cuadrado(720) and tau(720) % 2 == 0,
     "gemela: 26² = 676 < 720 < 729 = 27²: 720 no es cuadrado y τ = 30 es par", en=("respuestas", "Comprobación: $26^2 = 676 < 720"))
V.ok((tau(720), sigma(720)) == (30, 2418) and (tau(720), sigma(720)) not in {(4, 2696), (24, 1860)},
     "gemela: respuesta ① 30 ② 2418, distinta de las de MEXT 2019 · 1-(1) y de este oficial")
V.ok(4 + 2 + 1 == 7 != tau(720) and [d for d in divisores(720) if d < 10] == [1, 2, 3, 4, 5, 6, 8, 9]
     and len([d for d in divisores(720) if d < 10]) == 8 > 7,
     "gemela, «Si se obtuvo τ = 7»: 4 + 2 + 1 = 7 pero hay ocho divisores menores que 10 (1, 2, 3, 4, 5, 6, 8, 9)")

# Variación (divisores pares, que la Discusión no resuelve)
V.ok(18 * 100 == 1800 == (2 * 3**2) * (2**2 * 5**2) == 2**3 * 3**2 * 5**2 and sp.factorint(1800) == {2: 3, 3: 2, 5: 2},
     "variación: 1800 = 18·100 = (2·3²)(2²·5²) = 2³·3²·5²", en=("respuestas", "$1800 = 18 \\cdot 100"))
par18 = [d for d in divisores(1800) if d % 2 == 0]
imp18 = [d for d in divisores(1800) if d % 2 == 1]
V.ok(all((d % 2 == 0) == (sp.factorint(d).get(2, 0) in (1, 2, 3)) for d in divisores(1800)),
     "variación: un divisor de 1800 es par si y solo si su exponente de 2 está en {1, 2, 3}",
     en=("respuestas", "es par si y solo si $b_1 \\in \\{1, 2, 3\\}$"))
V.ok(len(par18) == 3 * (2 + 1) * (2 + 1) == 27, "variación: τ = 3·3·3 = 27",
     en=("respuestas", "\\tau = 3 \\cdot (2 + 1)(2 + 1) = 27"))
V.ok(sum(par18) == (2 + 4 + 8) * (1 + 3 + 9) * (1 + 5 + 25) == 14 * 13 * 31 == 5642,
     "variación: σ = (2 + 4 + 8)(1 + 3 + 9)(1 + 5 + 25) = 14·13·31 = 5642",
     en=[("respuestas", "\\Ini{\\sigma}{= (2 + 4 + 8)(1 + 3 + 9)(1 + 5 + 25)}"),
         ("respuestas", "\\Sig{= 14 \\cdot 13 \\cdot 31 = 5642}")])
V.ok(sigma(1800) == 15 * 13 * 31 == 6045 and sum(imp18) == 13 * 31 == 403,
     "variación, comprobación: σ(1800) = 15·13·31 = 6045 y los impares suman 13·31 = 403",
     en=("respuestas", "Comprobación: $\\sigma(1800) = 15 \\cdot 13 \\cdot 31 = 6045$"))
V.ok(6045 - 403 == 5642 == sum(par18) and 36 - 9 == 27 == len(par18) and tau(1800) == 36 and len(imp18) == 9,
     "variación, comprobación: 6045 − 403 = 5642 y 36 − 9 = 27", en=("respuestas", "6045 - 403 = 5642"))
V.ok(tau(1800) == (3 + 1) * (2 + 1) * (2 + 1) == 36 and {1, 3, 5} <= set(imp18),
     "variación, «Si se obtuvo 36»: τ(1800) = 4·3·3 = 36 incluye los impares 1, 3, 5")
V.ok((len(par18), sum(par18)) not in {(4, 2696), (24, 1860)} and 5642 != 1860,
     "variación: la respuesta (27, 5642) no es la de un oficial")
sol_tex = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
gen_tex = sol_tex.split("\\Apartado{Generalización}")[1].split("\\Apartado")[0]
V.ok("Suma de los impares" in sol_tex and "Impares:" in gen_tex
     and not re.search(r"\\F\{Pares|divisores pares|suma de los pares", gen_tex),
     "variación: la Discusión resuelve los impares, no los pares; la variación no la repite")
V.ok(("palabra por palabra" in sol_tex and "volvió a usar en 2019" in sol_tex
      and filas["B2014-1-5"]["enunciado"].replace("600", "2019") == filas["B2019-1-1"]["enunciado"]),
     "Estrategia: el enunciado de 2014 es el mismo que el de 2019 cambiando solo el número (cronología correcta)")

# Transferencia
V.ok(sorted(tuple(sorted(f, reverse=True)) for f in [(12,), (6, 2), (4, 3), (3, 2, 2)]) == [(3, 2, 2), (4, 3), (6, 2), (12,)]
     and all(prod(f) == 12 and all(x >= 2 for x in f) for f in [(12,), (6, 2), (4, 3), (3, 2, 2)]),
     "transferencia: las formas de escribir 12 con factores ≥ 2 son 12, 6·2, 4·3, 3·2·2")


def formas(n, minimo=2):
    """Factorizaciones desordenadas de n en factores ≥ 2 (no crecientes)."""
    if n == 1:
        return [()]
    res = []
    for d in range(minimo, n + 1):
        if n % d == 0:
            res += [(d,) + r for r in formas(n // d, d)]
    return res


V.ok(sorted(formas(12)) == [(2, 2, 3), (2, 6), (3, 4), (12,)],
     "transferencia: hay exactamente 4 formas de escribir 12 como producto no ordenado de factores ≥ 2",
     en=("respuestas", "(1) Formas de escribir 12"))
V.ok(sorted(tuple(sorted(f - 1 for f in ff)) for ff in formas(12)) == sorted([(1, 1, 2), (2, 3), (1, 5), (11,)]),
     "transferencia: exponentes posibles (11), (5, 1), (3, 2), (2, 1, 1)", en=("respuestas", "Exponentes posibles"))
V.ok(2**11 == 2048 and 2**5 * 3 == 96 and 2**3 * 3**2 == 72 and 2**2 * 3 * 5 == 60
     and [tau(n) for n in (2048, 96, 72, 60)] == [12, 12, 12, 12],
     "transferencia: 2¹¹ = 2048, 2⁵·3 = 96, 2³·3² = 72, 2²·3·5 = 60, los cuatro con 12 divisores",
     en=("respuestas", "Menor en cada forma"))
cand = [n for n in range(1, 2100) if tau(n) == 12]
V.ok(min(cand) == 60 and [n for n in cand if n < 100] == [60, 72, 84, 90, 96],
     "transferencia: el menor entero con 12 divisores es 60 (búsqueda exhaustiva hasta 2099)")
V.ok(tau(60) == (2 + 1) * (1 + 1) * (1 + 1) == 12, "transferencia: τ(60) = 3·2·2 = 12",
     en=("respuestas", "El menor es $n = 60$"))
V.ok(sigma(60) == (1 + 2 + 4) * (1 + 3) * (1 + 5), "transferencia: σ(60) = (1 + 2 + 4)(1 + 3)(1 + 5)",
     en=("respuestas", "\\Ini[(2)]{\\sigma(60)}"))
V.ok(7 * 4 == 28 and 28 * 6 == 168 == sigma(60), "transferencia: σ(60) = 7·4·6 = 168", en=("respuestas", "\\Sig{= 7 \\cdot 4 \\cdot 6 = 168}"))
V.ok(tau(72) == 12 and 72 > 60, "transferencia, «Si se obtuvo n = 72»: 72 tiene 12 divisores, pero 60 también y es menor")
V.ok((60, 168) not in {(4, 2696), (24, 1860)} and (tau(60), sigma(60)) != (24, 1860),
     "transferencia: la respuesta (60, 168) no es la de un oficial")


# =============================================================================================
# 3b. Prácticas adicionales (d combinada, e inversa)
# =============================================================================================
dd, d1, d2, aa, bb = V.simbolos("d d1 d2 a b")


def tau_f(n):
    """τ por la fórmula del producto, rápido para exponentes grandes (la comprobación por listado sería lenta)."""
    return prod(e + 1 for e in sp.factorint(n).values())


filas = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def _no_choca(*valores):
    """La respuesta no es la clave completa de ningún oficial ni contiene la clave completa de uno de varias casillas."""
    mias = [str(sp.nsimplify(v)) for v in valores]
    for k in ([c.strip() for c in f["clave"].split("|")] for f in filas.values()):
        if len(k) == 1 and len(mias) == 1 and k == mias:
            return False
        if len(k) >= 2 and all(c in mias for c in k):
            return False
    return True


# --- Combinada (d): ALG.DIV con ALG.AMGM — rectángulo de área 1000 con lados enteros ---------
A = 1000
pares = sorted((dv, A // dv) for dv in divisores(A) if dv <= A // dv)
suma = {dv: dv + A // dv for dv, _ in pares}
V.ok(all(dv + A // dv == (A // dv) + dv for dv in divisores(A)) and min(2 * s for s in suma.values()) == 130
     and min(suma.values()) == 65 and suma[25] == 65,
     "combinada: P = 2(d + 1000/d) con d | 1000; el mínimo sobre todos los divisores es 130 (suma 65, d = 25)",
     en=("respuestas:combinada", r"\M{P = 2\left(d + \dfrac{1000}{d}\right)}"))
V.ok(all(dv + sp.Rational(A, dv) >= 2 * sp.sqrt(A) for dv in range(1, 3000)) and 63.2 < float(2 * sp.sqrt(A)) < 63.3
     and sp.simplify(sp.sqrt(dd * (A / dd)) - sp.sqrt(A)) == 0,
     "combinada: d + 1000/d ≥ 2√(d · 1000/d) = 2√1000 ≈ 63.2 (AM-GM con producto constante)",
     en=("respuestas:combinada", r"2\sqrt{d \cdot \dfrac{1000}{d}} = 2\sqrt{1000} \approx 63.2"))
V.ok(sp.solve(sp.Eq(dd, A / dd), dd) == [-10 * sp.sqrt(10), 10 * sp.sqrt(10)] and 31 < float(sp.sqrt(A)) < 32
     and not sp.sqrt(A).is_rational and 31**2 < A < 32**2,
     "combinada: la igualdad pide d = 1000/d, es decir, d = √1000 ≈ 31.6, que no es entero",
     en=("respuestas:combinada", "La igualdad exige"))
V.ok(sp.simplify((d1 + A / d1) - (d2 + A / d2) - (d2 - d1) * (A - d1 * d2) / (d1 * d2)) == 0
     and all((d1_ + sp.Rational(A, d1_)) > (d2_ + sp.Rational(A, d2_))
             for d1_ in range(1, 32) for d2_ in range(d1_ + 1, 32)),
     "combinada: (d1 + 1000/d1) − (d2 + 1000/d2) = (d2 − d1)(1000 − d1d2)/(d1d2), positivo si d1 < d2 < √1000 (todos los pares de 1 a 31)",
     en=[("respuestas:combinada", r"\Ini{s(d_1) - s(d_2)}"), ("respuestas:combinada", r"\Sig{> 0}"),
         ("respuestas:combinada", r"Sea $s(d) = d + \dfrac{1000}{d}$")])
V.ok(all(sorted((dv, A // dv)) == sorted((A // dv, dv)) for dv in divisores(A)) and 31**2 < A < 32**2
     and [dv for dv in divisores(A) if dv < sp.sqrt(A)] == [dv for dv in divisores(A) if dv <= 31],
     "combinada: d y 1000/d dan el mismo rectángulo; los divisores menores que √1000 son los que cumplen d ≤ 31",
     en=("respuestas:combinada", "dan el mismo rectángulo"))
V.ok(sp.factorint(A) == {2: 3, 5: 3} and tau(A) == (3 + 1) * (3 + 1) == 16,
     "combinada: 1000 = 2³·5³ y τ(1000) = 4·4 = 16",
     en=("respuestas:combinada", r"$1000 = 2^3 \cdot 5^3$"))
V.ok([dv for dv in divisores(A) if dv <= 31] == [1, 2, 4, 5, 8, 10, 20, 25] == sorted(2**i * 5**j for i in range(4) for j in range(4) if 2**i * 5**j <= 31)
     and len([dv for dv in divisores(A) if dv <= 31]) == 8 == tau(A) // 2
     and not any(A % dv == 0 for dv in range(26, 32)),
     "combinada: los divisores de 1000 hasta 31 son 1, 2, 4, 5, 8, 10, 20, 25 (8 = τ/2) y ninguno está entre 26 y 31",
     en=("respuestas:combinada", r"Divisores $d \le 31$"))
V.ok(A // 25 == 40 and 25 + 40 == 65 and 65 > 63.2 and max(dv for dv in divisores(A) if dv <= 31) == 25,
     "combinada: el mayor divisor ≤ 31 es 25, con 1000/25 = 40 y 25 + 40 = 65 > 63.2",
     en=("respuestas:combinada", "El mayor es $d = 25$"))
V.ok(20 + A // 20 == 70 > 65 and A // 20 == 50 and [suma[dv] for dv in (1, 2, 4, 5, 8, 10, 20, 25)] == [1001, 502, 254, 205, 133, 110, 70, 65]
     and all(x > y for x, y in zip([1001, 502, 254, 205, 133, 110, 70, 65], [502, 254, 205, 133, 110, 70, 65])),
     "combinada: el siguiente divisor, 20, da 20 + 50 = 70 > 65 (las sumas 1001, 502, 254, 205, 133, 110, 70, 65 decrecen)",
     en=("respuestas:combinada", "El siguiente es $d = 20$"))
V.ok(2 * 65 == 130 and min(2 * (x + y) for x, y in pares) == 130 and (25, 40) in pares and 25 * 40 == A
     and [(x, y) for x, y in pares if 2 * (x + y) == 130] == [(25, 40)],
     "combinada: P = 2 · 65 = 130, alcanzado solo por el rectángulo 25 × 40 (búsqueda sobre los 8 pares)",
     en=("respuestas:combinada", r"\M{P = 2 \cdot 65 = 130}"))
V.ok(sp.solve(sp.Eq(dd**2 - 64 * dd + A, 0), dd) == [32 - 2 * sp.sqrt(6), 32 + 2 * sp.sqrt(6)] and 32**2 - A == 24
     and not sp.sqrt(24).is_rational and all(s != 64 for s in suma.values())
     and sp.ceiling(2 * sp.sqrt(A)) == 64,
     "combinada: 64 = ⌈2√1000⌉ es el redondeo de la cota y tampoco se alcanza: d² − 64d + 1000 = 0 tiene discriminante "
     "reducido 32² − 1000 = 24, no cuadrado, y ningún divisor la da",
     en=("respuestas:combinada", r"d^2 - 64d + 1000 = 0"))
V.ok(2 * sp.sqrt(A) * 2 < 127 and 126.4 < float(4 * sp.sqrt(A)) < 126.5 and 127 % 2 == 1
     and all(2 * s != 127 for s in suma.values()),
     "combinada, «Si se obtuvo P ≈ 126.5 o 127»: 4√1000 ≈ 126.49 es la cota de AM-GM; 127 es impar y ningún rectángulo entero da perímetro 127")
V.ok(_no_choca(130) and _no_choca(25, 40) and _no_choca(130, 25, 40) and 130 != 600 and 1000 != 600,
     "combinada: la respuesta (130; 25 × 40) no es la clave de ningún oficial")

# --- Inversa (e): τ dado → exponente; τ dado → todos los números de una forma -----------------
V.ok([a_ for a_ in range(1, 40) if tau_f(2**a_ * 15) == 32] == [7]
     and all(tau_f(2**a_ * 15) == 4 * (a_ + 1) for a_ in range(1, 12))
     and sp.solve(sp.Eq(4 * (aa + 1), 32), aa) == [7],
     "inversa (1): τ(2^a·3·5) = (a + 1)·2·2 = 4(a + 1) y 4(a + 1) = 32 ⇔ a = 7 (única)",
     en=[("respuestas:inversa", r"\M{\tau(n) = (a + 1)(1 + 1)(1 + 1) = 4(a + 1)}"),
         ("respuestas:inversa", r"\M{4(a + 1) = 32 \iff a + 1 = 8 \iff a = 7}")])
V.ok(2**7 * 3 * 5 == 128 * 15 == 1920 and tau(1920) == 32 and sp.factorint(1920) == {2: 7, 3: 1, 5: 1},
     "inversa (1): n = 2⁷·3·5 = 128·15 = 1920, con 32 divisores",
     en=("respuestas:inversa", r"\M{n = 2^7 \cdot 3 \cdot 5 = 128 \cdot 15 = 1920}"))
V.ok(sigma(1920) == (1 + 2 + 4 + 8 + 16 + 32 + 64 + 128) * (1 + 3) * (1 + 5),
     "inversa (1): σ(n) = (1 + 2 + ⋯ + 128)(1 + 3)(1 + 5)",
     en=("respuestas:inversa", r"\Ini{\sigma(n)}{= (1 + 2 + 4 + \cdots + 128)(1 + 3)(1 + 5)}"))
V.ok(sum(2**i for i in range(8)) == 255 == 2**8 - 1,
     "inversa (1): 1 + 2 + 4 + ⋯ + 128 = 255 = 2⁸ − 1",
     en=("respuestas:inversa", r"$1 + 2 + 4 + \cdots + 128 = 2^8 - 1 = 255$"))
V.ok(255 * 4 * 6 == 255 * 24 == 6120 == sigma(1920) and 255 * 24 == 6120,
     "inversa (1): σ(1920) = 255·4·6 = 255·24 = 6120",
     en=("respuestas:inversa", r"\M{\sigma(1920) = 255 \cdot 4 \cdot 6 = 255 \cdot 24 = 6120}"))
V.ok(all(tau_f(2**a_ * 3**b_ * 5) == 2 * (a_ + 1) * (b_ + 1) for a_ in range(1, 8) for b_ in range(1, 8)),
     "inversa (2): τ(2^a·3^b·5) = (a + 1)(b + 1)·2",
     en=("respuestas:inversa", r"\M{\tau(n) = (a + 1)(b + 1)(1 + 1) = 2(a + 1)(b + 1)}"))
V.ok(sp.solve(sp.Eq(2 * (aa + 1) * (bb + 1), 24), bb) == [12 / (aa + 1) - 1] or sp.simplify(sp.solve(sp.Eq(2 * (aa + 1) * (bb + 1), 24), bb)[0] - (12 / (aa + 1) - 1)) == 0,
     "inversa (2): 2(a + 1)(b + 1) = 24 ⇔ (a + 1)(b + 1) = 12",
     en=("respuestas:inversa", r"\M{2(a + 1)(b + 1) = 24 \iff (a + 1)(b + 1) = 12}"))
pares_ab = [(u, 12 // u) for u in range(2, 13) if 12 % u == 0 and 12 // u >= 2]
V.ok(pares_ab == [(2, 6), (3, 4), (4, 3), (6, 2)] and [(u, 12 // u) for u in (1, 12)] == [(1, 12), (12, 1)]
     and sorted(tuple(sorted(f)) for f in formas(12) if len(f) == 2) == [(2, 6), (3, 4)],
     "inversa (2): (a + 1, b + 1) = (2, 6), (3, 4), (4, 3), (6, 2); 1·12 y 12·1 darían un exponente 0",
     en=("respuestas:inversa", r"$(a + 1, b + 1) = (2, 6),"))
V.ok([(u - 1, v - 1) for u, v in pares_ab] == [(1, 5), (2, 3), (3, 2), (5, 1)],
     "inversa (2): (a, b) = (1, 5), (2, 3), (3, 2), (5, 1)",
     en=("respuestas:inversa", r"$(a, b) = (1, 5),"))
n_ab = [2**a_ * 3**b_ * 5 for a_, b_ in [(1, 5), (2, 3), (3, 2), (5, 1)]]
V.ok(n_ab == [2430, 540, 360, 480] and 2 * 243 * 5 == 2430 and 4 * 27 * 5 == 540 and 8 * 9 * 5 == 360 and 32 * 3 * 5 == 480,
     "inversa (2): n = 2·243·5 = 2430, 4·27·5 = 540, 8·9·5 = 360, 32·3·5 = 480",
     en=[("respuestas:inversa", r"\M{n = 2 \cdot 243 \cdot 5 = 2430,"), ("respuestas:inversa", r"\M{n = 8 \cdot 9 \cdot 5 = 360,")])
V.ok([tau(n_) for n_ in (2430, 540, 360, 480)] == [24] * 4 and 2 * 6 * 2 == 3 * 4 * 2 == 4 * 3 * 2 == 6 * 2 * 2 == 24,
     "inversa (2): τ(2430) = 2·6·2, τ(540) = 3·4·2, τ(360) = 4·3·2, τ(480) = 6·2·2, todos 24",
     en=("respuestas:inversa", "Comprobación: $\\tau(2430)"))
# Unicidad y completitud: todos los n = 2^a·3^b·5 (a, b ≥ 1) con 24 divisores, por búsqueda exhaustiva
todos = sorted(2**a_ * 3**b_ * 5 for a_ in range(1, 25) for b_ in range(1, 25)
               if prod(e + 1 for e in sp.factorint(2**a_ * 3**b_ * 5).values()) == 24)
V.ok(todos == [360, 480, 540, 2430] and [a_ for a_ in range(1, 60) if 4 * (a_ + 1) == 32] == [7],
     "inversa: la respuesta es completa y única: (1) a = 7; (2) exactamente 360, 480, 540, 2430 (a, b ≤ 24)")
V.ok(sorted(n_ for n_ in n_ab if (sp.factorint(n_)[2] <= sp.factorint(n_)[3])) == [540, 2430]
     and sorted(n_ for n_ in n_ab if (sp.factorint(n_)[2] > sp.factorint(n_)[3])) == [360, 480],
     "inversa, «Si se obtuvo 540 y 2430»: son los de a ≤ b; con a > b salen 360 y 480")
V.ok(_no_choca(7, 1920, 6120) and _no_choca(360, 480, 540, 2430) and tau(1920) != 24 and 1920 not in (600, 720, 1800, 60),
     "inversa: las respuestas (7, 1920, 6120) y (360, 480, 540, 2430) no son la clave de ningún oficial ni los números de las otras prácticas")

V.fin()
