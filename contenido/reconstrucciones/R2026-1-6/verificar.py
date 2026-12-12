"""Verificación de R19 · MEXT 2026 · Sección 1 · Pregunta 6 (R2026-1-6), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado (leídos de la columna «enunciado» de reconstrucciones.csv) y la clave consensuada
     (V.clave): la casilla ① es el desarrollo de 2x_{n+1}² − y_{n+1}² tras sustituir el sistema, y ② ③ salen de
     una búsqueda exhaustiva en el intervalo, no de la cadena;
  2. la cadena desde (1, 1) y el descenso con el sistema al revés, probado en general (desigualdades con
     x_n ≥ 3 escritas como polinomios de coeficientes positivos) y, además, por búsqueda hasta x_n ≤ 100000;
  3. la Discusión (identidad general con p, q, r y contraejemplos de sus hipótesis, la forma con √2, el
     tanteo del método general), la Trampa y las afirmaciones de la Estrategia;
  4. la práctica gemela (datos leídos de practica.tex): misma propiedad (p² − qr = 1, solución evidente
     (1, 1), descenso), respuesta única en su intervalo, su solución y V.clave_ajena con los \\Valor impresos.

Uso:  python contenido/reconstrucciones/R2026-1-6/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from math import isqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
xn, yn, p, q, r = V.simbolos("x_n y_n p q r")
s = sp.Symbol("s", nonnegative=True)          # x_n = 3 + s con s ≥ 0, para las desigualdades con x_n ≥ 3
CARPETA = Path(__file__).resolve().parent
ENUNCIADO = re.sub(r"\s+", " ", V.fila["enunciado"])


def es_cuadrado(n):
    return n >= 0 and isqrt(n) ** 2 == n


def positivo_si_x_ge_3(expr):
    """expr(x_n) > 0 para todo x_n ≥ 3: con x_n = 3 + s, todos los coeficientes en s son positivos o nulos y el
    término independiente es positivo."""
    cs = sp.Poly(sp.expand(expr.subs(xn, 3 + s)), s).all_coeffs()
    return all(c >= 0 for c in cs) and cs[-1] > 0


def cadena(paso, inicio, cota):
    """Pares que da el sistema desde «inicio» mientras la primera coordenada no pase de «cota»."""
    out = [inicio]
    while True:
        nuevo = paso(*out[-1])
        if nuevo[0] > cota:
            return out, nuevo
        out.append(nuevo)


# =============================================================================================
# 1. Solución: casilla ① (datos del enunciado impreso)
# =============================================================================================
V.ok("x_{n+1} = 3x_n + 2y_n" in ENUNCIADO and "y_{n+1} = 4x_n + 3y_n" in ENUNCIADO
     and "2x_{n+1}^{2} - 1y_{n+1}^{2}" in ENUNCIADO and "10 < x_n, y_n < 100" in ENUNCIADO,
     "datos del enunciado: sistema (3, 2; 4, 3), expresión 2x² − 1·y² e intervalo 10 < x_n, y_n < 100")
_sx = re.search(r"x_\{n\+1\} = (\d+)x_n \+ (\d+)y_n", ENUNCIADO)
_sy = re.search(r"y_\{n\+1\} = (\d+)x_n \+ (\d+)y_n", ENUNCIADO)
A, B = int(_sx.group(1)), int(_sx.group(2))              # x_{n+1} = A x_n + B y_n (leídos del enunciado)
C, D = int(_sy.group(1)), int(_sy.group(2))              # y_{n+1} = C x_n + D y_n
V.ok((A, B, C, D) == (3, 2, 4, 3), "coeficientes del sistema leídos del enunciado: (3, 2; 4, 3)")
_ex = re.search(r"(\d+)x_\{n\+1\}\^\{2\} - (\d+)y_\{n\+1\}\^\{2\}", ENUNCIADO)
_iv = re.search(r"(\d+) < x_n, y_n < (\d+)", ENUNCIADO)
K1, K2 = int(_ex.group(1)), int(_ex.group(2))            # expresión K1·x² − K2·y² (leída del enunciado)
LO, HI = int(_iv.group(1)), int(_iv.group(2))            # intervalo LO < x_n, y_n < HI (leído del enunciado)
V.ok((K1, K2, LO, HI) == (2, 1, 10, 100), "expresión e intervalo leídos del enunciado: 2x² − 1·y², 10 < x_n, y_n < 100")


def F(u, v):
    return A * u + B * v, C * u + D * v


def E(u, v):
    return K1 * u**2 - K2 * v**2


casilla1 = sp.expand(E(*F(xn, yn)))
V.ok(sp.expand(K1 * (A * xn + B * yn)**2 - K2 * (C * xn + D * yn)**2 - casilla1) == 0
     and sp.expand(casilla1 - (2 * xn**2 - yn**2)) == 0,
     "2x_{n+1}² − y_{n+1}² = 2(3x_n + 2y_n)² − (4x_n + 3y_n)² = 2x_n² − y_n² (desarrollo de la sustitución)",
     en=("solucion", "= 2(3x_n + 2y_n)^2 - (4x_n + 3y_n)^2"))
V.ok(sp.Poly(sp.expand(K1 * (A * xn + B * yn)**2), xn, yn).coeff_monomial(xn * yn) == 24
     and sp.Poly(sp.expand(K2 * (C * xn + D * yn)**2), xn, yn).coeff_monomial(xn * yn) == 24,
     "los términos en x_n y_n valen 24 x_n y_n en los dos sumandos y se cancelan")
cuad1 = sp.Poly(sp.expand(K1 * (A * xn + B * yn)**2), xn, yn)
cuad2 = sp.Poly(sp.expand(K2 * (C * xn + D * yn)**2), xn, yn)
V.ok((cuad1.coeff_monomial(xn**2), cuad1.coeff_monomial(yn**2)) == (18, 8)
     and (cuad2.coeff_monomial(xn**2), cuad2.coeff_monomial(yn**2)) == (16, 9)
     and sp.expand((18 - 16) * xn**2 + (8 - 9) * yn**2 - casilla1) == 0,
     "al restar: (18 − 16)x_n² + (8 − 9)y_n² = 2x_n² − y_n² es la sustitución completa",
     en=("solucion", "(18 - 16)x_n^2 + (8 - 9)y_n^2 = 2x_n^2 - y_n^2"))
V.ok(sp.expand(casilla1 - E(xn, yn)) == 0,
     "casilla ①: el resultado es la misma expresión 2x_n² − y_n² (con n en lugar de n + 1)",
     en=("solucion", "Casilla \\cnum{1}: $2x_n^2 - y_n^2$, la misma expresión"))

# Casillas ② ③: búsqueda exhaustiva en el intervalo (independiente de la cadena)
en_rango = [(u, v) for u in range(LO + 1, HI) for v in range(LO + 1, HI) if E(u, v) == 1]
V.ok(len(en_rango) == 1, f"búsqueda exhaustiva: en {LO} < x_n, y_n < {HI} hay una sola solución, {en_rango}")
x2, y2 = en_rango[0]
V.clave([casilla1, x2, y2])

# Cadena desde (1, 1)
V.ok(E(1, 1) == 1 and [v for v in range(-5, 6) if E(1, v) == 1] == [-1, 1],
     "(1, 1) es solución; con x_n = 1, el menor entero positivo, la única y_n positiva es 1",
     en=("solucion", "el par $(1, 1)$ es solución"))
cad, siguiente = cadena(F, (1, 1), HI)
V.ok(cad == [(1, 1), (5, 7), (29, 41)] and siguiente == (169, 239) and all(E(*c) == 1 for c in cad + [siguiente]),
     "cadena desde (1, 1): (5, 7), (29, 41) y luego (169, 239), todos con 2x² − y² = 1")
V.ok(F(1, 1) == (5, 7) and E(5, 7) == 1 and not (5 > LO),
     "(3·1 + 2·1, 4·1 + 3·1) = (5, 7), 2·25 − 49 = 1, y 5 < 10 queda fuera",
     en=("solucion", "= (5, 7)$, y $2 \\cdot 25 - 49 = 1$"))
V.ok(F(5, 7) == (29, 41) == (x2, y2) and E(29, 41) == 1 and LO < 29 < HI and LO < 41 < HI,
     "(3·5 + 2·7, 4·5 + 3·7) = (29, 41), 2·841 − 1681 = 1, dentro del intervalo",
     en=("solucion", "= (29, 41)$, y $2 \\cdot 841 - 1681 = 1$"))
V.ok(F(29, 41) == (169, 239) and 169 > HI, "(3·29 + 2·41, 4·29 + 3·41) = (169, 239), con 169 > 100",
     en=("solucion", "= (169, 239)$"))
V.ok(sp.expand(F(xn, yn)[0] - xn - (2 * xn + 2 * yn)) == 0 and sp.expand(F(xn, yn)[1] - yn - (4 * xn + 2 * yn)) == 0,
     "con x_n, y_n > 0: x_{n+1} − x_n = 2x_n + 2y_n > 0 e y_{n+1} − y_n = 4x_n + 2y_n > 0; los pares siguientes crecen",
     en=("solucion", "$x_{n+1} - x_n = 2x_n + 2y_n > 0$"))

# Sistema al revés y descenso
Ginv = (3 * xn - 2 * yn, -4 * xn + 3 * yn)
V.ok(A * D - B * C == 1 and [sp.expand(c) for c in F(*Ginv)] == [xn, yn]
     and [sp.expand(c) for c in (lambda u, v: (3 * u - 2 * v, -4 * u + 3 * v))(*F(xn, yn))] == [xn, yn],
     "sistema al revés: x_{n−1} = 3x_n − 2y_n, y_{n−1} = −4x_n + 3y_n (determinante 3·3 − 2·4 = 1; F∘G = G∘F = id)",
     en=("solucion", "$x_{n-1} = 3x_n - 2y_n$, $y_{n-1} = -4x_n + 3y_n$"))
V.ok(sp.expand(E(*Ginv) - E(xn, yn)) == 0, "el sistema al revés también conserva 2x_n² − y_n²",
     en=("solucion", "2(3x_n - 2y_n)^2 - (-4x_n + 3y_n)^2 = 2x_n^2 - y_n^2"))
V.ok(2 * 2**2 - 1 == 7 and not es_cuadrado(7) and [v for v in range(0, 10) if E(2, v) == 1] == [],
     "x_n = 2 daría y_n² = 7, que no es un cuadrado: una solución positiva con x_n ≥ 2 tiene x_n ≥ 3",
     en=("solucion", "Con $x_n = 2$ sería $y_n^2 = 7$"))
Y2 = 2 * xn**2 - 1                                       # y_n² en una solución
V.ok(sp.expand(9 * xn**2 - 4 * Y2 - (xn**2 + 4)) == 0 and positivo_si_x_ge_3(xn**2 + 4)
     and sp.expand((3 * xn - 2 * yn) * (3 * xn + 2 * yn) - (9 * xn**2 - 4 * yn**2)) == 0,
     "9x_n² − 4y_n² = x_n² + 4 > 0 y (3x_n − 2y_n)(3x_n + 2y_n) = 9x_n² − 4y_n² con 3x_n + 2y_n > 0: x_{n−1} > 0",
     en=("solucion", "9x_n^2 - 4y_n^2 = 9x_n^2 - 4(2x_n^2 - 1) = x_n^2 + 4 > 0"))
V.ok(sp.expand(Y2 - xn**2 - (xn**2 - 1)) == 0 and positivo_si_x_ge_3(xn**2 - 1)
     and sp.expand(Ginv[0] - xn - 2 * (xn - yn)) == 0,
     "y_n² − x_n² = x_n² − 1 > 0 para x_n ≥ 3: y_n > x_n y x_{n−1} − x_n = 2(x_n − y_n) < 0",
     en=("solucion", "y_n^2 - x_n^2 = x_n^2 - 1 > 0"))
V.ok(sp.expand(9 * Y2 - 16 * xn**2 - (2 * xn**2 - 9)) == 0 and positivo_si_x_ge_3(2 * xn**2 - 9)
     and 2 * 2**2 - 9 < 0 and sp.expand((3 * yn - 4 * xn) * (3 * yn + 4 * xn) - (9 * yn**2 - 16 * xn**2)) == 0,
     "9y_n² − 16x_n² = 2x_n² − 9 > 0 para x_n ≥ 3 (con x_n = 2 sería negativo): y_{n−1} = 3y_n − 4x_n > 0",
     en=("solucion", "9y_n^2 - 16x_n^2 = 18x_n^2 - 9 - 16x_n^2 = 2x_n^2 - 9 > 0"))
# Descenso de verdad: todas las soluciones positivas con x_n ≤ 100000 y su bajada con el sistema al revés
N = 100000
todas = [(u, isqrt(2 * u * u - 1)) for u in range(1, N + 1) if es_cuadrado(2 * u * u - 1)]
larga, _ = cadena(F, (1, 1), N)
baja_ok = True
for u, v in todas:
    while (u, v) != (1, 1):
        u2, v2 = 3 * u - 2 * v, -4 * u + 3 * v
        baja_ok &= 0 < u2 < u and v2 > 0 and E(u2, v2) == 1
        if not baja_ok:
            break
        u, v = u2, v2
V.ok(todas == larga and baja_ok,
     f"descenso: las {len(todas)} soluciones positivas con x_n ≤ {N} son exactamente la cadena desde (1, 1), y cada una "
     "baja con el sistema al revés a otra positiva con x_n menor hasta (1, 1)",
     en=("solucion", "Los enteros positivos no bajan sin fin"))

# =============================================================================================
# 2. Discusión
# =============================================================================================
gen = sp.expand(r * (p * xn + q * yn)**2 - q * (r * xn + p * yn)**2 - (p**2 - q * r) * (r * xn**2 - q * yn**2))
V.ok(gen == 0, "generalización: r(p x_n + q y_n)² − q(r x_n + p y_n)² = (p² − qr)(r x_n² − q y_n²) para todo p, q, r",
     en=[("solucion", "r u^2 - q v^2}{= r(p x_n + q y_n)^2"),
         ("solucion", "r u^2 - q v^2 = (p^2 - qr)(r x_n^2 - q y_n^2)")])
cruz = sp.Poly(sp.expand(r * (p * xn + q * yn)**2), xn, yn).coeff_monomial(xn * yn)
V.ok(cruz == 2 * p * q * r and sp.Poly(sp.expand(q * (r * xn + p * yn)**2), xn, yn).coeff_monomial(xn * yn) == cruz,
     "generalización: los términos cruzados son ±2pqr x_n y_n y se cancelan")
# «se conserva para todo par si y solo si p² − qr = 1» (con q, r no ambos nulos)
kk = p**2 - q * r - 1
pol = sp.Poly(sp.expand(r * (p * xn + q * yn)**2 - q * (r * xn + p * yn)**2 - (r * xn**2 - q * yn**2)), xn, yn)
V.ok(sp.expand(pol.coeff_monomial(xn**2) - r * kk) == 0 and sp.expand(pol.coeff_monomial(yn**2) + q * kk) == 0
     and pol.coeff_monomial(xn * yn) == 0,
     "generalización: la diferencia entre después y antes tiene coeficientes r(p² − qr − 1) y −q(p² − qr − 1): es "
     "nula para todo par si y solo si p² − qr = 1 o q = r = 0")
cero = {p: 2, q: 0, r: 0}
V.ok(sp.expand((r * (p * xn + q * yn)**2 - q * (r * xn + p * yn)**2).subs(cero)) == 0
     and (r * xn**2 - q * yn**2).subs(cero) == 0 and (p**2 - q * r).subs(cero) == 4,
     "hipótesis «q y r no ambos nulos»: con q = r = 0 y p = 2 la expresión r x² − q y² es 0 y se conserva, "
     "aunque p² − qr = 4 ≠ 1")
gen_uv = (p * xn + q * yn, r * xn + p * yn)
dato = {p: A, q: B, r: C}
V.ok(A == D and [sp.expand(c.subs(dato) - f) for c, f in zip(gen_uv, F(xn, yn))] == [0, 0]
     and A**2 - B * C == 1 and sp.expand(C * xn**2 - B * yn**2 - 2 * (2 * xn**2 - yn**2)) == 0,
     "en el problema p = 3, q = 2, r = 4: (u, v) = (x_{n+1}, y_{n+1}), p² − qr = 9 − 8 = 1 y "
     "4x_n² − 2y_n² = 2(2x_n² − y_n²)",
     en=("solucion", "En el problema, $p = 3$, $q = 2$, $r = 4$"))
F7 = (3 * xn + yn, 2 * xn + 3 * yn)
V.ok(3**2 - 1 * 2 == 7 and sp.expand(2 * F7[0]**2 - F7[1]**2 - 7 * (2 * xn**2 - yn**2)) == 0
     and E(*(3 + 1, 2 + 3)) == 7 * E(1, 1),
     "contraejemplo de p² − qr = 1: u = 3x_n + y_n, v = 2x_n + 3y_n da 2u² − v² = 7(2x_n² − y_n²)",
     en=("solucion", "Con $u = 3x_n + y_n$ y $v = 2x_n + 3y_n$: $p^2 - qr = 7$ y $2u^2 - v^2 = 7(2x_n^2 - y_n^2)$"))
Fd = (3 * xn + 2 * yn, 4 * xn + 2 * yn)
dif = sp.expand(4 * Fd[0]**2 - 2 * Fd[1]**2)
V.ok(dif == sp.expand(4 * xn**2 + 16 * xn * yn + 8 * yn**2) and sp.Poly(dif, xn, yn).coeff_monomial(xn * yn) != 0,
     "contraejemplo de la diagonal igual: 4(3x_n + 2y_n)² − 2(4x_n + 2y_n)² = 4x_n² + 16x_n y_n + 8y_n², con término en x_n y_n",
     en=("solucion", "$4(3x_n + 2y_n)^2 - 2(4x_n + 2y_n)^2 = 4x_n^2 + 16x_n y_n + 8y_n^2$"))
# «Lo que te llevas», regla 1: hipótesis «p, q, r enteros» (sin ella, una solución entera va a una no entera)
pr, qr_, rr = sp.Rational(3, 2), sp.Rational(5, 4), 1
img = (pr * 1 + qr_ * 0, rr * 1 + pr * 0)
V.ok(pr**2 - qr_ * rr == 1 and rr * 1**2 - qr_ * 0**2 == 1 and rr * img[0]**2 - qr_ * img[1]**2 == 1
     and not img[0].is_integer,
     "regla 1, hipótesis «enteros»: con p = 3/2, q = 5/4, r = 1 (p² − qr = 1) la solución entera (1, 0) de "
     "x² − (5/4)y² = 1 va a (3/2, 1), que cumple la ecuación pero no es entera")
# Regla 2: hipótesis «positivos» y «distinta de (1, 1)»
V.ok(E(1, -1) == 1 and (1, -1) not in larga and (3 * 1 - 2 * 1, -4 * 1 + 3 * 1) == (1, -1),
     "regla 2, hipótesis «positivos»: (1, −1) es solución entera y no está en la cadena; el sistema al revés lleva "
     "(1, 1) a (1, −1), que no es positiva: el descenso se detiene en (1, 1)")
# La matemática detrás: forma con √2
r2 = sp.sqrt(2)
V.ok(sp.expand((yn + r2 * xn) * (yn - r2 * xn) - (yn**2 - 2 * xn**2)) == 0
     and sp.expand((3 + 2 * r2) * (yn + r2 * xn) - ((4 * xn + 3 * yn) + r2 * (3 * xn + 2 * yn))) == 0,
     "y² − 2x² = (y + √2 x)(y − √2 x) y el sistema es multiplicar y_n + √2 x_n por 3 + 2√2",
     en=[("solucion", "= (4x_n + 3y_n) + \\sqrt{2}\\,(3x_n + 2y_n)"),
         ("solucion", "\\M{(3 + 2\\sqrt{2})(y_n + \\sqrt{2}\\,x_n)}"),
         ("solucion", "y_n^2 - 2x_n^2 = (y_n + \\sqrt{2}\\,x_n)(y_n - \\sqrt{2}\\,x_n)")])
na, nb, nc, nd = V.simbolos("a b c d")
norma = lambda e, f: e**2 - 2 * f**2                      # N(e + f√2)
V.ok(sp.expand(norma(na * nc + 2 * nb * nd, na * nd + nb * nc) - norma(na, nb) * norma(nc, nd)) == 0
     and sp.expand((na + nb * r2) * (nc + nd * r2) - ((na * nc + 2 * nb * nd) + (na * nd + nb * nc) * r2)) == 0
     and norma(3, 2) == 1
     and sp.expand(norma(F(xn, yn)[1], F(xn, yn)[0]) - norma(yn, xn)) == 0
     and sp.expand((na + nb * r2) * (na - nb * r2) - norma(na, nb)) == 0,
     "norma de α = a + b√2: N(α) = (a + b√2)(a − b√2) = a² − 2b², N(αβ) = N(α)N(β) (identidad general), "
     "N(3 + 2√2) = 9 − 8 = 1 y el sistema conserva y² − 2x²",
     en=("solucion", "N(\\alpha\\beta) = N(\\alpha)\\,N(\\beta)"))
# Estrategia: el sistema multiplica y_n + √2 x_n por 3 + 2√2 y el sistema al revés, por su conjugado (el inverso)
_rev = sp.expand((3 - 2 * r2) * (yn + r2 * xn))
V.ok(sp.expand(_rev - (Ginv[1] + r2 * Ginv[0])) == 0
     and sp.expand((3 + 2 * r2) * (3 - 2 * r2)) == 1
     and sp.expand((3 - 2 * r2) * ((F(xn, yn)[1]) + r2 * F(xn, yn)[0])) == sp.expand(yn + r2 * xn),
     "Estrategia: (3 − 2√2)(y_n + √2 x_n) = (−4x_n + 3y_n) + √2 (3x_n − 2y_n), el sistema al revés; "
     "3 − 2√2 es el conjugado e inverso de 3 + 2√2 y deshace el sistema")
herr_raci = (CARPETA.parents[1] / "herramientas" / "ALG.RACI" / "herramienta.tex").read_text(encoding="utf-8")
V.ok(r"\idea{conjugado}" in herr_raci
     and r"\bigl(p + q\sqrt{d}\bigr)\bigl(p - q\sqrt{d}\bigr) = p^2 - q^2 d" in herr_raci
     and "Si además $p^2 - q^2 d = 1$, también aquí el conjugado es el inverso" in herr_raci,
     "la Herramienta ALG.RACI trata el conjugado, el producto (p + q√d)(p − q√d) = p² − q²d (la norma) y "
     "«si p² − q²d = 1, el conjugado es el inverso»")
V.ok(sp.expand((1 + r2)**2) == 3 + 2 * r2 and sp.expand((3 + 2 * r2) * (3 - 2 * r2)) == 1,
     "3 + 2√2 = (1 + √2)² y (3 + 2√2)(3 − 2√2) = 1",
     en=("solucion", "3 + 2\\sqrt{2} = (1 + \\sqrt{2})^2"))
potencias = [sp.expand((1 + r2)**(2 * k + 1)) for k in range(6)]
pares = [(int(pt.coeff(r2)), int(pt.subs(r2, 0))) for pt in potencias]
V.ok(pares == larga[:6] and pares[1] == (5, 7) and pares[2] == (29, 41),
     "(1 + √2)^(2k+1) = y + √2 x da los pares (1, 1), (5, 7), (29, 41), … de la cadena (k = 0, …, 5)",
     en=("solucion", "(1 + \\sqrt{2})^3 = 7 + 5\\sqrt{2}"))
V.ok(all(E(u, v) == 1 for u, v in pares), "cada (1 + √2)^(2k+1) da una solución de 2x² − y² = 1")
uu, vv = sp.symbols("uu vv", positive=True)
aprox = [sp.Rational(v, u) for u, v in larga[:6]]
V.ok(sp.simplify((r2 - vv / uu) - 1 / (uu * (r2 * uu + vv)) - (2 * uu**2 - vv**2 - 1) / (uu * (r2 * uu + vv))) == 0
     and all(a < r2 for a in aprox) and all(r2 - aprox[i + 1] < r2 - aprox[i] for i in range(5))
     and aprox[:3] == [1, sp.Rational(7, 5), sp.Rational(41, 29)],
     "y_n/x_n < √2 (por defecto), √2 − y/x = 1/(x(√2x + y)) en una solución, y la aproximación mejora: 1, 7/5, 41/29")
V.ok(all(F(*c)[0] > c[0] and F(*c)[1] > c[1] for c in larga), "infinitas soluciones: la cadena crece sin fin")
V.ok(len(sp.factor_list(2 * xn**2 - yn**2)[1]) == 1 and sp.factor_list(2 * xn**2 - yn**2)[1][0][1] == 1,
     "2x² − y² no se factoriza con coeficientes enteros (Estrategia)")
herr = (CARPETA.parents[1] / "herramientas" / "ALG.ENT" / "herramienta.tex").read_text(encoding="utf-8")
V.ok(all(k in herr for k in (r"\Entrada{Acotar.}", r"\Entrada{Factorizar.}", r"\Entrada{Máximo común divisor.}"))
     and "ab - qa - pb = r" in herr,
     "la Herramienta citada trata tres recursos: acotar recíprocos, factorizar ab − qa − pb = r y el mcd")
# Método general: tanteo
cota = max(v for v in range(LO + 1, HI)) ** 2 + 1
xmax = max(u for u in range(1, 200) if 2 * u * u <= cota)
V.ok(cota == 9802 and xmax == 70 and len(range(LO + 1, xmax + 1)) == 60,
     "método general: y_n ≤ 99 da 2x_n² ≤ 9802, x_n ≤ 70, y quedan 60 valores (de 11 a 70)")
V.ok(cad[2] == (x2, y2) and all(not (LO < u < HI and LO < v < HI) for u, v in larga if (u, v) != (x2, y2)),
     "método directo: el tercer par de la cadena es el único que cumple el intervalo")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(E(5, 7) == 1 and not (LO < 5) and not (LO < 7) and (5, 7) != (x2, y2),
     "Trampa: (5, 7) cumple la ecuación pero no 10 < x_n, y_n: no es la respuesta")
V.ok(2 * 29**2 == 1682 and 41**2 == 1681 and E(29, 41) == 1 and F(29, 41)[0] > HI,
     "Trampa, comprobación: 1682 − 1681 = 1, 29 y 41 en el intervalo, y el par siguiente pasa de 100")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
prac = re.sub(r"\s+", " ", (CARPETA / "practica.tex").read_text(encoding="utf-8"))
V.ok("x_{n+1} = 5x_n + 4y_n" in prac and "y_{n+1} = 6x_n + 5y_n" in prac
     and "3x_{n+1}^{2} - 2y_{n+1}^{2}" in prac and "50 < x_n, y_n < 150" in prac,
     "gemela: datos de su enunciado (sistema (5, 4; 6, 5), expresión 3x² − 2y², intervalo 50 < x_n, y_n < 150)")
_gsx = re.search(r"x_\{n\+1\} = (\d+)x_n \+ (\d+)y_n", prac)
_gsy = re.search(r"y_\{n\+1\} = (\d+)x_n \+ (\d+)y_n", prac)
_gex = re.search(r"(\d+)x_\{n\+1\}\^\{2\} - (\d+)y_\{n\+1\}\^\{2\}", prac)
_giv = re.search(r"(\d+) < x_n, y_n < (\d+)", prac)
gA, gB = int(_gsx.group(1)), int(_gsx.group(2))          # leídos del enunciado de la gemela
gC, gD = int(_gsy.group(1)), int(_gsy.group(2))
gK1, gK2 = int(_gex.group(1)), int(_gex.group(2))
gLO, gHI = int(_giv.group(1)), int(_giv.group(2))
V.ok((gA, gB, gC, gD, gK1, gK2, gLO, gHI) == (5, 4, 6, 5, 3, 2, 50, 150),
     "gemela: coeficientes, expresión e intervalo leídos de su enunciado")


def Fg(u, v):
    return gA * u + gB * v, gC * u + gD * v


def Eg(u, v):
    return gK1 * u**2 - gK2 * v**2


gc1 = sp.expand(Eg(*Fg(xn, yn)))
V.ok(sp.expand(gc1 - Eg(xn, yn)) == 0 and gA == gD and gA**2 - gB * gC == 1
     and sp.expand(gC * xn**2 - gB * yn**2 - 2 * Eg(xn, yn)) == 0,
     "gemela: misma propiedad que el problema (diagonal igual, p² − qr = 25 − 24 = 1); 3x_{n+1}² − 2y_{n+1}² = 3x_n² − 2y_n²",
     en=[("respuestas", "= 3(5x_n + 4y_n)^2 - 2(6x_n + 5y_n)^2"), ("respuestas", ": casilla \\cnum{1}")])
g_rango = [(u, v) for u in range(gLO + 1, gHI) for v in range(gLO + 1, gHI) if Eg(u, v) == 1]
V.ok(len(g_rango) == 1, f"gemela: respuesta única en {gLO} < x_n, y_n < {gHI}: {g_rango}")
gx, gy = g_rango[0]
gcad, gsig = cadena(Fg, (1, 1), gHI)
V.ok(Eg(1, 1) == 1, "gemela: (1, 1) es solución", en=("respuestas", "el par $(1, 1)$ es solución"))
V.ok(gcad == [(1, 1), (9, 11), (89, 109)] and Eg(9, 11) == 1 and not (gLO < 9),
     "gemela: (5·1 + 4·1, 6·1 + 5·1) = (9, 11), 243 − 242 = 1, y 9 < 50 queda fuera",
     en=("respuestas", "= (9, 11)$"))
V.ok(Fg(9, 11) == (89, 109) == (gx, gy) and Eg(89, 109) == 1 and 89**2 == 7921 and 109**2 == 11881,
     "gemela: (5·9 + 4·11, 6·9 + 5·11) = (89, 109), 23763 − 23762 = 1, dentro del intervalo",
     en=("respuestas", "= (89, 109)$"))
V.ok(gsig == (881, 1079) and 881 > gHI and all(Fg(*c)[0] > c[0] and Fg(*c)[1] > c[1] for c in gcad + [gsig]),
     "gemela: el par siguiente es (881, 1079), fuera del intervalo, y los siguientes crecen",
     en=("respuestas", "= (881, 1079)$"))
V.ok(sp.expand(Fg(xn, yn)[0] - xn - (4 * xn + 4 * yn)) == 0 and sp.expand(Fg(xn, yn)[1] - yn - (6 * xn + 4 * yn)) == 0,
     "gemela: x_{n+1} − x_n = 4x_n + 4y_n > 0 e y_{n+1} − y_n = 6x_n + 4y_n > 0 con x_n, y_n > 0",
     en=("respuestas", "x_{n+1} - x_n = 4x_n + 4y_n > 0"))
gGinv = (5 * xn - 4 * yn, -6 * xn + 5 * yn)
V.ok(gA * gD - gB * gC == 1 and [sp.expand(c) for c in Fg(*gGinv)] == [xn, yn]
     and sp.expand(Eg(*gGinv) - Eg(xn, yn)) == 0,
     "gemela: x_{n−1} = 5x_n − 4y_n, y_{n−1} = −6x_n + 5y_n invierte el sistema y conserva 3x_n² − 2y_n²",
     en=("respuestas", "también conserva $3x_n^2 - 2y_n^2$"))
V.ok(3 * 2**2 - 1 == 11 and 11 % 2 == 1 and [v for v in range(0, 10) if Eg(2, v) == 1] == [],
     "gemela: x_n = 2 daría 2y_n² = 11, imposible (11 es impar)", en=("respuestas", "sería $2y_n^2 = 11$"))
gY2 = (3 * xn**2 - 1) / 2
V.ok(sp.expand(25 * xn**2 - 16 * gY2 - (xn**2 + 8)) == 0 and positivo_si_x_ge_3(xn**2 + 8)
     and sp.expand(25 * xn**2 - 8 * (3 * xn**2 - 1) - (xn**2 + 8)) == 0,
     "gemela: 25x_n² − 16y_n² = x_n² + 8 > 0, de donde 5x_n > 4y_n y x_{n−1} > 0",
     en=("respuestas", "25x_n^2 - 16y_n^2 = 25x_n^2 - 8(3x_n^2 - 1)"))
V.ok(sp.expand(gY2 - xn**2 - (xn**2 - 1) / 2) == 0 and positivo_si_x_ge_3(xn**2 - 1)
     and sp.expand(gGinv[0] - xn - 4 * (xn - yn)) == 0,
     "gemela: y_n² − x_n² = (x_n² − 1)/2 > 0, y_n > x_n y x_{n−1} − x_n = 4(x_n − y_n) < 0",
     en=("respuestas", "y_n^2 - x_n^2 = \\dfrac{x_n^2 - 1}{2} > 0"))
V.ok(sp.expand(25 * gY2 - 36 * xn**2 - (3 * xn**2 - 25) / 2) == 0 and positivo_si_x_ge_3(3 * xn**2 - 25)
     and 3 * 2**2 - 25 < 0,
     "gemela: 25y_n² − 36x_n² = (3x_n² − 25)/2 > 0 para x_n ≥ 3 (3x_n² ≥ 27), de donde y_{n−1} > 0",
     en=("respuestas", "25y_n^2 - 36x_n^2 = \\dfrac{3x_n^2 - 25}{2} > 0"))
gtodas = []
for u in range(1, N + 1):
    t2 = 3 * u * u - 1
    if t2 % 2 == 0 and es_cuadrado(t2 // 2):
        gtodas.append((u, isqrt(t2 // 2)))
glarga, _ = cadena(Fg, (1, 1), N)
V.ok(gtodas == glarga, f"gemela: las {len(gtodas)} soluciones positivas con x_n ≤ {N} son la cadena desde (1, 1)",
     en=("respuestas", "se baja hasta $(1, 1)$"))
V.ok(Fg(1, 1) == (9, 11) and Eg(9, 11) == 1 and (9, 11) != (gx, gy) and not (gLO < 9) and not (gLO < 11),
     "gemela, «Si se obtuvo x_n = 9, y_n = 11»: es el par tras una sola aplicación; cumple la ecuación, no el intervalo")
V.ok((gx, gy) != (x2, y2) and sp.expand(gc1 - casilla1) != 0, "gemela: respuesta distinta de la del problema")
V.clave_ajena([gc1, gx, gy])

V.fin()
