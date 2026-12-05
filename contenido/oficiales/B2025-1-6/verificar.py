"""Verificación de MEXT 2025 · Sección 1 · Pregunta 6 (B2025-1-6).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  5. las coordenadas de la figura y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.

Uso:  python contenido/oficiales/B2025-1-6/verificar.py      (código de salida 0 = verde)
"""
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
a, b, n, x, y = V.simbolos("a b n x y")
RAIZ = Path(__file__).resolve().parents[3]
filas = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}


def soluciones(ec, cota=400):
    """Pares enteros (a, b) con b en [-cota, cota] que cumplen ec(a, b) == 0 (a se despeja entero)."""
    res = []
    for bv in range(-cota, cota + 1):
        for av in sp.solve(ec(a, sp.Integer(bv)), a):
            if av.is_integer:
                res.append((int(av), bv))
    return sorted(set(res), key=lambda p: (p[1], p[0]))


def divisores_con_signo(N):
    return sorted([d for d in sp.divisors(N)] + [-d for d in sp.divisors(N)])


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
eq = lambda aa, bb: aa * (bb + 1) - 2 * (bb + 4)  # noqa: E731
sol = soluciones(eq)
V.ok(sol == [(1, -7), (0, -4), (-1, -3), (-4, -2), (8, 0), (5, 1), (4, 2), (3, 5)],
     "búsqueda directa en b ∈ [−400, 400]: los ocho pares enteros (a, b) de la ecuación")
# Renglones 1 y 2: el factor b + 1 ya está a la vista, no hace falta desarrollar
V.ok(sp.expand(2 * (b + 4) - (2 * (b + 1) + 6)) == 0,
     "2(b + 4) = 2(b + 1) + 6 (identidad): el segundo miembro escrito con el factor b + 1",
     en=("solucion", "\\M{2(b + 4) = 2(b + 1) + 6}"))
V.ok(sp.expand((a * (b + 1) - (2 * (b + 1) + 6)) - ((a - 2) * (b + 1) - 6)) == 0
     and sp.expand(eq(a, b) - (a * (b + 1) - (2 * (b + 1) + 6))) == 0,
     "a(b + 1) = 2(b + 1) + 6 ⇔ (a − 2)(b + 1) = 6: las dos diferencias coinciden idénticamente (pasar 2(b + 1) y sacar factor común)",
     en=("solucion", "a(b + 1) = 2(b + 1) + 6 \\iff (a - 2)(b + 1) = 6"))
# Receta de desarrollar y completar el producto (regla 1 y variación): ab + a − 2b = 8 ⇔ (a − 2)(b + 1) = 6
V.ok(sp.expand(eq(a, b) - (a * b + a - 2 * b - 8)) == 0 and sp.expand((a - 2) * (b + 1) - (a * b + a - 2 * b - 2)) == 0
     and 8 - 2 == 6,
     "regla 1 aplicada al oficial: a(b + 1) = 2(b + 4) ⇔ ab + a − 2b = 8 ⇔ (a − 2)(b + 1) = 8 − 2 = 6")
V.ok(sp.expand(0 * (a - 2)) == 0 and 0 != 6 and eq(a, -1) == -6 != 0,
     "b = −1 no es solución: el producto sería 0 ≠ 6 (y a·0 − 2·3 = −6 ≠ 0 para todo a)",
     en=("solucion", "$b + 1 \\neq 0$: si fuera 0, el producto sería $0 \\neq 6$"))
div6 = divisores_con_signo(6)
V.ok(div6 == [-6, -3, -2, -1, 1, 2, 3, 6] and sorted(set(div6)) == sorted({-6, -3, -2, -1, 1, 2, 3, 6}),
     "divisores de 6, con signo: ±1, ±2, ±3, ±6",
     en=("solucion", "b + 1 \\in \\{-6, -3, -2, -1, 1, 2, 3, 6\\}"))
V.ok(sorted(p[1] for p in sol) == sorted(d - 1 for d in div6) == [-7, -4, -3, -2, 0, 1, 2, 5],
     "b = divisor − 1, y son exactamente los b de la búsqueda directa",
     en=("solucion", "\\M{b \\in \\{-7, -4, -3, -2, 0, 1, 2, 5\\}}"))
a_de_b = {bv: 2 + sp.Rational(6, bv + 1) for bv in (-7, -4, -3, -2, 0, 1, 2, 5)}
V.ok(all(v.is_integer for v in a_de_b.values()) and [a_de_b[k] for k in sorted(a_de_b)] == [1, 0, -1, -4, 8, 5, 4, 3]
     and {(int(v), k) for k, v in a_de_b.items()} == set(sol),
     "a = 2 + 6/(b + 1) toma los valores 1, 0, −1, −4, 8, 5, 4, 3 en el orden de b",
     en=("solucion", "a = 2 + \\dfrac{6}{b + 1} \\in \\{1, 0, -1, -4, 8, 5, 4, 3\\}"))
V.ok(min(p[1] for p in sol) == -7 and max(p[1] for p in sol) == 5 and (1, -7) in sol and (3, 5) in sol,
     "el menor b es −7 (a = 1) y el mayor es 5 (a = 3)",
     en=("solucion", "Extremos: $b = -7$ con $a = 1$, y $b = 5$ con $a = 3$"))
V.ok(1 * (-6) == -6 == 2 * (-3) and 3 * 6 == 18 == 2 * 9 and eq(1, -7) == 0 and eq(3, 5) == 0,
     "comprobaciones numéricas de los dos extremos en la ecuación original",
     en=[("solucion", "1 \\cdot (-6) = -6 = 2 \\cdot (-3)"), ("solucion", "3 \\cdot 6 = 18 = 2 \\cdot 9")])
V.clave([min(p[1] for p in sol), max(p[1] for p in sol)])
V.ok(float(V.fila["puntos"]) == 5 + 5, "nota de la respuesta: 5 puntos por casilla = los 10 del problema")

# Figura (figuras/solucion.tex): ventana b ∈ [−8.2, 6.2], a ∈ [−5, 9.5]
curva = lambda bv: 2 + sp.Rational(6, 1) / (bv + 1)  # noqa: E731
V.ok(all(sp.expand((p[0] - 2) * (p[1] + 1)) == 6 for p in sol),
     "figura: los ocho puntos dibujados (b, a) están en la hipérbola (a − 2)(b + 1) = 6")
V.ok(all(-8.2 <= p[1] <= 6.2 and -5 <= p[0] <= 9.5 for p in sol),
     "figura: los ocho puntos caben en la ventana b ∈ [−8.2, 6.2], a ∈ [−5, 9.5]")
V.ok(abs(float(curva(sp.Rational(-1, 5))) - 9.5) < 1e-9 and abs(float(curva(sp.Rational(-13, 7))) - (-5)) < 1e-9,
     "figura: la rama derecha entra en la ventana en b = −0.2 (a = 9.5) y la izquierda sale en b = −13/7 ≈ −1.857 (a = −5)")
V.ok(float(curva(6.2)) < 3 and float(curva(-8.2)) > 1,
     "figura: en los bordes b = 6.2 y b = −8.2 la curva queda dentro de la ventana (a ≈ 2.83 y a ≈ 1.17)")
V.ok(sp.limit(curva(b), b, sp.oo) == 2 and sp.limit(curva(b), b, -sp.oo) == 2
     and sp.limit(curva(b), b, -1, "+") == sp.oo and sp.limit(curva(b), b, -1, "-") == -sp.oo,
     "figura y Discusión: la curva tiene por asíntotas a = 2 y b = −1")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: a(b + 1) = 2(b + n) con n > 1, N = 2(n − 1); número de soluciones y caso b > 0
N = sp.Symbol("N")
V.ok(sp.expand((a - 2) * (b + 1) - 2 * (n - 1) - (a * (b + 1) - 2 * (b + n))) == 0,
     "a(b + 1) = 2(b + n) ⇔ (a − 2)(b + 1) = 2(n − 1) = N")
gen_ok = True
for nv in range(2, 31):
    Nv = 2 * (nv - 1)
    s_n = soluciones(lambda aa, bb: aa * (bb + 1) - 2 * (bb + nv), cota=Nv + 5)
    por_divisor = sorted((2 + Nv // u, u - 1) for u in divisores_con_signo(Nv))
    gen_ok &= sorted(s_n) == por_divisor and len(s_n) == 2 * sp.divisor_count(Nv)
    gen_ok &= min(p[1] for p in s_n) == -Nv - 1 and max(p[1] for p in s_n) == Nv - 1
V.ok(gen_ok, "n = 2, …, 30: las soluciones son exactamente (a, b) = (2 + N/u, u − 1) con u divisor de N de cualquier signo, hay 2·d(N) "
             "y b va de −N − 1 a N − 1 (búsqueda directa)")
V.ok(2 * (4 - 1) == 6 and sp.divisor_count(6) == 4 and 2 * sp.divisor_count(6) == 8 and len(sol) == 8,
     "número de soluciones: para n = 4, N = 6 y 2·d(6) = 2 · 4 = 8")
V.ok(2 * (1 - 1) == 0 and sp.expand(a * (b + 1) - 2 * (b + 1)).subs(b, -1) == 0
     and sp.expand(a * (b + 1) - 2 * (b + 1)).subs(a, 2) == 0,
     "n = 1: N = 0 y a(b + 1) = 2(b + 1) se cumple con b = −1 (cualquier a) y con a = 2 (cualquier b): sin extremos")

# 2.2 La matemática detrás
V.ok(all(sp.expand(2 * (b + 4) - (2 * (b + 1) + 6)) == 0 for _ in [0]), "2(b + 4) = 2(b + 1) + 6")
V.ok(all(p[0] - 2 >= -6 and p[0] - 2 <= 6 for p in sol) and all(abs(p[1] + 1) <= 6 for p in sol),
     "los ocho puntos cumplen |a − 2| ≤ 6 y |b + 1| ≤ 6 (acotación por 6)")
V.ok(all(sp.solve(eq(a, sp.Integer(-1)), a) == [] for _ in [0]),
     "b = −1 no tiene ningún a: está en la asíntota y no en la curva")
# citas a otros problemas
r17, r08 = filas["B2017-1-6"], filas["B2008-1-5"]
sols17 = [(i, j, k) for i in range(1, 8) for j in range(i + 1, 40) for k in range(j + 1, 100)
          if sp.Rational(1, i) + sp.Rational(1, j) + sp.Rational(1, k) == 1]
V.ok(sols17 == [(2, 3, 6)] and r17["clave"].replace(" ", "") == "2|3|6" and "x<y<z" in r17["metodo"].replace(" ", ""),
     "cita: MEXT 2017 · 1-(6) se resuelve acotando por el orden x < y < z (clave 2, 3, 6)")
sols08 = [(i, 96 - i) for i in range(1, 48) if sp.gcd(i, 96 - i) == 16]
V.ok(sols08 == [(16, 80)] and r08["clave"].replace(" ", "") == "16|80" and "gcd" in r08["metodo"],
     "cita: MEXT 2008 · 1-(5) se resuelve con el máximo común divisor, escribiendo x = 16m, y = 16n (clave 16, 80)")
r12, r07 = filas["B2012-1-5"], filas["B2007-3"]
V.ok("n^2 - 18n + 77" in r12["enunciado"] and "prime" in r12["enunciado"] and r12["clave"].strip() == "5"
     and sp.expand((n - 7) * (n - 11) - (n**2 - 18 * n + 77)) == 0
     and [nv for nv in range(1, 60) if sp.isprime((nv - 7) * (nv - 11))] == [6, 12],
     "cita: MEXT 2012 · 1-(5) es p = (n − 7)(n − 11) primo, con un factor ±1 (negativo en n = 6; clave oficial 5)")
V.ok("[" in r07["enunciado"] and "n^2 + 8n + 10" in r07["enunciado"] and "n + 9" in r07["enunciado"]
     and sp.expand((n + 9) * (n - 1) + 19 - (n**2 + 8 * n + 10)) == 0
     and sp.simplify((n**2 + 8 * n + 10) / (n + 9) - (n - 1 + sp.Rational(19, 1) / (n + 9))) == 0
     and sum((nv**2 + 8 * nv + 10) // (nv + 9) for nv in range(1, 31)) == 445 and r07["clave"].strip() == "445",
     "cita: MEXT 2007 · 3 separa la parte entera (n² + 8n + 10)/(n + 9) = n − 1 + 19/(n + 9) (suma 445, clave oficial)")
V.ok("integer" in filas["B2025-1-6"]["enunciado"] and "natural number" in r17["enunciado"] and "natural number" in r08["enunciado"],
     "Estrategia y Trampa: el enunciado dice «integer», mientras que MEXT 2017 · 1-(6) y MEXT 2008 · 1-(5) dicen «natural numbers»")
# 2.3 Método directo y método general
V.ok(all(abs(p[1] + 1) <= 6 and abs(p[0] - 2) >= 1 for p in sol),
     "método directo: (a − 2)(b + 1) = 6 con |a − 2| ≥ 1 da |b + 1| ≤ 6",
     en=("solucion", "\\Rightarrow \\lvert b + 1 \\rvert \\le 6"))
V.ok(6 // -6 == -1 and 6 // 6 == 1 and -6 * -1 == 6 and 6 * 1 == 6,
     "método directo: b + 1 = −6 ⇒ a − 2 = −1 y b + 1 = 6 ⇒ a − 2 = 1",
     en=("solucion", "b + 1 = -6 \\Rightarrow a - 2 = -1"))
V.ok(-6 - 1 == -7 and 6 - 1 == 5, "método directo: b mínimo −7, b máximo 5",
     en=("solucion", "b_{\\min} = -7"))
# Método general por divisibilidad: no repite la factorización de la Solución.
V.ok(len(sp.solve(sp.Eq(a * (b + 1), 2 * (b + 4)), a)) == 1 and sp.simplify(sp.solve(sp.Eq(a * (b + 1), 2 * (b + 4)), a)[0] - 2 * (b + 4) / (b + 1)) == 0 and sp.solve(eq(a, sp.Integer(-1)), a) == []
     and eq(a, -1) == -6 and 0 * a == 0,
     "método general: con b ≠ −1, a = 2(b + 4)/(b + 1); con b = −1 el primer miembro vale 0 y el segundo 2·3 = 6",
     en=("solucion", "\\M{a = \\dfrac{2(b + 4)}{b + 1}}: $b + 1$ divide a"))
V.ok(sp.expand(2 * (b + 4) - 2 * (b + 1)) == 6
     and all(6 % (bv + 1) == 0 for bv in range(-400, 401) if bv != -1 and (2 * (bv + 4)) % (bv + 1) == 0),
     "método general: b + 1 divide a 2(b + 4) y a 2(b + 1), luego a 2(b + 4) − 2(b + 1) = 6 (y en la malla, (b + 1) | 2(b + 4) ⇒ (b + 1) | 6)",
     en=("solucion", "divide a $2(b + 4) - 2(b + 1) = 6$"))
# Recíproco: (b + 1) | 6 ⇒ (b + 1) | 2(b + 1) + 6 = 2(b + 4) ⇒ a entero; da exactamente los ocho pares de la búsqueda directa
V.ok(all(((2 * (bv + 4)) % (bv + 1) == 0) == (6 % (bv + 1) == 0) for bv in range(-400, 401) if bv != -1)
     and sorted((2 * (bv + 4) // (bv + 1), bv) for bv in range(-400, 401) if bv != -1 and 6 % (bv + 1) == 0)
     == sorted(sol) and sp.expand(2 * (b + 1) + 6 - 2 * (b + 4)) == 0,
     "método general: recíprocamente, (b + 1) | 6 ⇒ (b + 1) | 2(b + 1) + 6 = 2(b + 4) y a es entero: los ocho pares de la Solución")
# Alcance: a(2b + 1) = b + 4 ⇒ (2b + 1) | 2(b + 4) − (2b + 1) = 7: cuatro candidatos para b
cand = sorted((u - 1) // 2 for u in divisores_con_signo(7))
sol_ej = soluciones(lambda aa, bb: aa * (2 * bb + 1) - (bb + 4), cota=200)
V.ok(sp.expand(2 * (b + 4) - (2 * b + 1)) == 7 and cand == [-4, -1, 0, 3]
     and all((2 * (bv + 4)) % (2 * bv + 1) != 0 or 7 % (2 * bv + 1) == 0 for bv in range(-200, 201))
     and sorted(p[1] for p in sol_ej) == cand,
     "método general, alcance: en a(2b + 1) = b + 4, 2b + 1 divide a 2(b + 4) − (2b + 1) = 7; candidatos b ∈ {−4, −1, 0, 3}, y los cuatro son solución")
V.ok("a(2b + 1) = b + 4" not in (RAIZ / "contenido" / "oficiales" / "B2025-1-6" / "practica.tex").read_text(encoding="utf-8"),
     "método general, alcance: el ejemplo a(2b + 1) = b + 4 no es ninguna de las prácticas")
# La matemática detrás: atribución del Simon's Favorite Factoring Trick a la regla 1 (sumar una constante)
V.ok(sp.expand(eq(a, b) - (a * b + a - 2 * b - 8)) == 0 and sp.expand((a * b + a - 2 * b - 2) - (a - 2) * (b + 1)) == 0,
     "la matemática detrás: la ecuación desarrollada es ab + a − 2b = 8; sumar −2 da (a − 2)(b + 1) = 6 (regla 1 con p = 2, q = −1)")
V.ok(sum(p[0] for p in sol) == 16 and len(sol) == 8,
     "método general: el número (8) y la suma de las a (16) exigen todos los pares; los extremos de b no")


# Alcance del método directo: en (x − c)(y − d) = N, con c, d enteros
# y N ≠ 0, los extremos x = c ± |N| valen si las incógnitas recorren todos los enteros; con
# incógnitas positivas pueden fallar, como en (x − 8)(y − 8) = 64 de la práctica de transferencia.
def extremos_x(c, d, N0, positivos, cota=200):
    xs = [xv for xv in range(-cota, cota + 1) if xv != c and N0 % (xv - c) == 0
          and (not positivos or (xv > 0 and N0 // (xv - c) + d > 0))]
    return min(xs), max(xs)


V.ok(all(extremos_x(c, d, N0, False) == (c - abs(N0), c + abs(N0))
         for c in range(-4, 5) for d in range(-4, 5) for N0 in (-12, -6, -1, 1, 6, 36)),
     "método directo: en (x − c)(y − d) = N con c, d enteros y N ≠ 0 sobre todos los enteros, x va de c − |N| a c + |N| (frase final de la Discusión)")
V.ok(extremos_x(8, 8, 64, True) == (9, 72) and extremos_x(8, 8, 64, False) == (-56, 72),
     "método directo: con x, y positivos en (x − 8)(y − 8) = 64 el mínimo de x es 9, no 8 − 64 = −56 (frase final de la Discusión)")
V.ok(all(p[0] - 2 != 0 and p[1] + 1 != 0 and 1 <= abs(p[0] - 2) <= 6 and 1 <= abs(p[1] + 1) <= 6 for p in sol),
     "la matemática detrás: en los puntos enteros los dos factores son no nulos, con valor absoluto entre 1 y 6")

# =============================================================================================
# 3. Trampa
# =============================================================================================
pos = [d - 1 for d in (1, 2, 3, 6)]
V.ok(pos == [0, 1, 2, 5] and min(pos) == 0 and max(pos) == 5,
     "Trampa: solo con los divisores positivos de 6 se obtiene b ∈ {0, 1, 2, 5}, menor 0 y mayor 5")
V.ok((-1) * (-6) == 6 and -7 == -6 - 1 and 1 * (-6) == -6 == 2 * (-3) and (1, -7) in sol,
     "Trampa: (−1)(−6) = 6; con b + 1 = −6, b = −7 y a = 1 es solución")
V.ok(sorted({p[1] for p in sol} - set(pos)) == [-7, -4, -3, -2],
     "Trampa: la lista con solo divisores positivos omite b ∈ {−7, −4, −3, −2}")
# Reglas
p_, q_, r_ = V.simbolos("p q r")
V.ok(sp.expand((a - p_) * (b - q_) - (a * b - q_ * a - p_ * b + p_ * q_)) == 0
     and sp.expand((a * b - q_ * a - p_ * b - r_) - ((a - p_) * (b - q_) - (r_ + p_ * q_))) == 0,
     "regla 1 (la forma de la Herramienta): ab − qa − pb = r ⇔ (a − p)(b − q) = r + pq (las dos diferencias coinciden idénticamente)")
V.ok(sp.expand(eq(a, b) - (a * b - (-1) * a - 2 * b - 8)) == 0 and 8 + 2 * (-1) == 6,
     "regla 1 con p = 2, q = −1, r = 8: ab + a − 2b = 8 ⇔ (a − 2)(b + 1) = 8 + 2·(−1) = 6")
V.ok(sp.expand(2 * (b + 4) - (2 * (b + 1) + 6)) == 0,
     "regla 1: con el factor b + 1 a la vista, 2(b + 4) = 2(b + 1) + 6")
V.ok([min(q[1] + 1 for q in sol), max(q[1] + 1 for q in sol)] == [-6, 6] and [-6 - 1, 6 - 1] == [-7, 5],
     "regla 3: los extremos de b + 1 son −6 y 6 (error previsible: responder −6 y 6); se deshace el desplazamiento: −7 y 5")

# =============================================================================================
# 4. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# 4.1 Gemela: a(b + 1) = 4(b + 3)
eg = lambda aa, bb: aa * (bb + 1) - 4 * (bb + 3)  # noqa: E731
solg = soluciones(eg)
V.ok(solg == [(3, -9), (2, -5), (0, -3), (-4, -2), (12, 0), (8, 1), (6, 3), (5, 7)],
     "gemela: ocho pares enteros, búsqueda directa")
V.ok(sp.expand(eg(a, b) - (a * b + a - 4 * b - 12)) == 0,
     "gemela: a(b + 1) = 4(b + 3) ⇔ ab + a − 4b = 12", en=("respuestas", "a(b + 1) = 4(b + 3) \\iff ab + a - 4b = 12"))
V.ok(sp.expand((a - 4) * (b + 1) - (a * b + a - 4 * b - 4)) == 0,
     "gemela: (a − 4)(b + 1) = ab + a − 4b − 4", en=("respuestas", "\\M{(a - 4)(b + 1) = ab + a - 4b - 4}"))
V.ok(sp.expand((a - 4) * (b + 1) - 8 - eg(a, b)) == 0 and 12 - 4 == 8,
     "gemela: (a − 4)(b + 1) = 12 − 4 = 8", en=("respuestas", "\\M{(a - 4)(b + 1) = 12 - 4 = 8}"))
V.ok(divisores_con_signo(8) == [-8, -4, -2, -1, 1, 2, 4, 8] and sorted(p[1] + 1 for p in solg) == divisores_con_signo(8),
     "gemela: b + 1 ∈ {−8, −4, −2, −1, 1, 2, 4, 8}", en=("respuestas", "b + 1 \\in \\{-8, -4, -2, -1, 1, 2, 4, 8\\}"))
V.ok(sorted(p[1] for p in solg) == [-9, -5, -3, -2, 0, 1, 3, 7],
     "gemela: b ∈ {−9, −5, −3, −2, 0, 1, 3, 7}", en=("respuestas", "b \\in \\{-9, -5, -3, -2, 0, 1, 3, 7\\}"))
ag = [4 + sp.Rational(8, bv + 1) for bv in (-9, -5, -3, -2, 0, 1, 3, 7)]
V.ok(ag == [3, 2, 0, -4, 12, 8, 6, 5] and all(v.is_integer for v in ag) and {(int(v), bv) for v, bv in zip(ag, (-9, -5, -3, -2, 0, 1, 3, 7))} == set(solg),
     "gemela: a = 4 + 8/(b + 1) toma los valores 3, 2, 0, −4, 12, 8, 6, 5",
     en=("respuestas", "a = 4 + \\dfrac{8}{b + 1} \\in \\{3, 2, 0, -4, 12, 8, 6, 5\\}"))
V.ok(3 * (-8) == -24 == 4 * (-6) and 5 * 8 == 40 == 4 * 10 and (3, -9) in solg and (5, 7) in solg,
     "gemela: comprobación de los extremos (−9, a = 3) y (7, a = 5)",
     en=[("respuestas", "\\M{3 \\cdot (-8) = -24 = 4 \\cdot (-6)}"), ("respuestas", "\\M{5 \\cdot 8 = 40 = 4 \\cdot 10}")])
V.ok([min(p[1] for p in solg), max(p[1] for p in solg)] == [-9, 7] and [-9, 7] != [-7, 5],
     "gemela: respuesta ① −9 ② 7, distinta de la del oficial")
V.ok(min([d - 1 for d in (1, 2, 4, 8)]) == 0 and (3, -9) in solg,
     "gemela, «Si se obtuvo (i) 0»: solo divisores positivos de 8 dan b mínimo 0; falta b = −9")

# 4.2 Variación: 2ab − 3a + 4b = 16
ev = lambda aa, bb: 2 * aa * bb - 3 * aa + 4 * bb - 16  # noqa: E731
solv = []
for bv in range(-60, 61):
    for av in sp.solve(ev(a, sp.Integer(bv)), a):
        if av.is_integer:
            solv.append((int(av), bv))
solv = sorted(set(solv), key=lambda p: p[1])
V.ok(solv == [(-4, -1), (-12, 1), (8, 2), (0, 4)] and len(solv) == 4,
     "variación: cuatro pares enteros (búsqueda directa en b ∈ [−60, 60]); la respuesta es única")
V.ok(sp.expand((a + 2) * (2 * b - 3) - (2 * a * b - 3 * a + 4 * b - 6)) == 0,
     "variación: (a + 2)(2b − 3) = 2ab − 3a + 4b − 6", en=("respuestas", "\\M{(a + 2)(2b - 3) = 2ab - 3a + 4b - 6}"))
V.ok(sp.expand((a + 2) * (2 * b - 3) - 10 - ev(a, b)) == 0 and 16 - 6 == 10,
     "variación: (a + 2)(2b − 3) = 16 − 6 = 10", en=("respuestas", "\\M{(a + 2)(2b - 3) = 16 - 6 = 10}"))
imp = [d for d in divisores_con_signo(10) if d % 2 != 0]
V.ok(imp == [-5, -1, 1, 5] and sorted(2 * p[1] - 3 for p in solv) == imp and all(sp.Rational(d + 3, 2).is_integer for d in imp)
     and not any(sp.Rational(d + 3, 2).is_integer for d in (-10, -2, 2, 10)),
     "variación: 2b − 3 es impar y divide a 10: {−5, −1, 1, 5}; ±2 y ±10 no dan b entero",
     en=("respuestas", "2b - 3 \\in \\{-5, -1, 1, 5\\}"))
for u, (av, bv) in zip((1, 5, -1, -5), ((8, 2), (0, 4), (-12, 1), (-4, -1))):
    V.ok((u + 3) // 2 == bv and 10 // u - 2 == av and (av, bv) in solv and 10 % u == 0,
         f"variación: 2b − 3 = {u} ⇒ b = {bv}; a + 2 = {10 // u} ⇒ a = {av}",
         en=("respuestas", f"\\M{{2b - 3 = {u} \\Rightarrow b = {bv};\\quad a + 2 = {10 // u} \\Rightarrow a = {av}}}"))
V.ok(2 * 8 * 2 - 3 * 8 + 4 * 2 == 32 - 24 + 8 == 16 and 2 * 0 * 4 - 0 + 4 * 4 == 16
     and 2 * (-12) * 1 + 36 + 4 == 16 and 2 * (-4) * (-1) + 12 - 4 == 16,
     "variación: comprobación de los cuatro pares en la ecuación original",
     en=[("respuestas", "Comprobación: $2 \\cdot 8 \\cdot 2"), ("respuestas", "$2 \\cdot (-12) \\cdot 1 + 36 + 4 = 16$")])
V.ok([sp.Rational(d + 3, 2) for d in (-10, -2, 2, 10)] == [sp.Rational(-7, 2), sp.Rational(1, 2), sp.Rational(5, 2), sp.Rational(13, 2)],
     "variación, «Si se obtuvo ocho pares»: 2b − 3 = ±2, ±10 dan b = −7/2, 1/2, 5/2, 13/2")

# 4.3 Transferencia: 1/x + 1/y = 1/8, enteros positivos, x ≤ y (otro denominador que la variación de MEXT 2017 · 1-6, 1/6)
solt = [(i, j) for i in range(1, 200) for j in range(i, 2000) if sp.Rational(1, i) + sp.Rational(1, j) == sp.Rational(1, 8)]
ordenados = [(i, j) for i in range(1, 200) for j in range(1, 2000) if sp.Rational(1, i) + sp.Rational(1, j) == sp.Rational(1, 8)]
V.ok(solt == [(9, 72), (10, 40), (12, 24), (16, 16)] and len(ordenados) == 7,
     "transferencia: cuatro pares con x ≤ y y siete pares ordenados (búsqueda directa)")
V.ok(sp.simplify(sp.expand((x - 8) * (y - 8)) - (x * y - 8 * x - 8 * y + 64)) == 0
     and sp.simplify(sp.together(1 / x + 1 / y - sp.Rational(1, 8)) * 8 * x * y - (8 * y + 8 * x - x * y)) == 0,
     "transferencia: 1/x + 1/y = 1/8 ⇔ 8y + 8x = xy ⇔ (x − 8)(y − 8) = 64",
     en=[("respuestas", "\\M{\\dfrac{1}{x} + \\dfrac{1}{y} = \\dfrac{1}{8} \\iff 8y + 8x = xy}"),
         ("respuestas", "\\M{(x - 8)(y - 8) = xy - 8x - 8y + 64}"), ("respuestas", "\\M{(x - 8)(y - 8) = 64}")])
V.ok(all(sp.Rational(1, i) < sp.Rational(1, 8) and i > 8 for i, j in solt),
     "transferencia: 1/x = 1/8 − 1/y < 1/8, de donde x > 8 (y lo mismo para y)",
     en=("respuestas", "de donde $x > 8$; igual, $y > 8$"))
V.ok(sp.divisors(64) == [1, 2, 4, 8, 16, 32, 64] and [d for d in sp.divisors(64) if d <= 8] == [1, 2, 4, 8]
     and sp.sqrt(64) == 8,
     "transferencia: divisores positivos de 64 que no superan √64 = 8: 1, 2, 4, 8",
     en=("respuestas", "x - 8 \\in \\{1, 2, 4, 8\\}"))
V.ok([64 // d for d in (1, 2, 4, 8)] == [64, 32, 16, 8], "transferencia: y − 8 = 64, 32, 16, 8",
     en=("respuestas", "y - 8 = 64, 32, 16, 8"))
V.ok([(d + 8, 64 // d + 8) for d in (1, 2, 4, 8)] == solt, "transferencia: sumar 8 da los cuatro pares",
     en=("respuestas", "(x, y) = (9, 72),\\ (10, 40),\\ (12, 24),\\ (16, 16)"))
V.ok(3 * 2 + 1 == 7 == len(ordenados), "transferencia: pares ordenados 3·2 + 1 = 7",
     en=("respuestas", "Pares ordenados: $3 \\cdot 2 + 1 = 7$"))
V.ok(sp.Rational(1, 9) + sp.Rational(1, 72) == sp.Rational(8 + 1, 72) == sp.Rational(1, 8),
     "transferencia: comprobación 1/9 + 1/72 = 9/72 = 1/8", en=("respuestas", "Comprobación: $\\dfrac{1}{9} + \\dfrac{1}{72}"))
V.ok(sp.Rational(1, 7) + sp.Rational(1, -56) == sp.Rational(1, 8) and (7 - 8) * (-56 - 8) == 64 and -56 < 0,
     "transferencia, «Si se obtuvo (7, −56)»: cumple la ecuación, pero y < 0")
# Ni la ecuación ni el denominador coinciden con la variación de MEXT 2017 · 1-6 (1/x + 1/y = 1/6, x < y)
p17 = (RAIZ / "contenido" / "oficiales" / "B2017-1-6" / "practica.tex").read_text(encoding="utf-8")
p25 = (RAIZ / "contenido" / "oficiales" / "B2025-1-6" / "practica.tex").read_text(encoding="utf-8")
V.ok("\\frac{1}{x} + \\frac{1}{y} = \\frac{1}{6}" in p17 and "\\frac{1}{x} + \\frac{1}{y} = \\frac{1}{8}" in p25
     and "\\frac{1}{6}" not in p25 and "(x - 6)(y - 6)" not in (RAIZ / "contenido" / "oficiales" / "B2025-1-6" / "respuestas.tex").read_text(encoding="utf-8"),
     "transferencia: usa 1/8, no el 1/6 de la variación de MEXT 2017 · 1-6 (el lector no resuelve la misma ecuación dos veces)")
# ninguna práctica da la respuesta de un oficial
claves = {r["clave"].replace(" ", "") for r in filas.values()}
V.ok("-9|7" not in claves and "7|-9" not in claves, "gemela: su clave (−9 | 7) no es la de ningún oficial")

# =============================================================================================
# 5. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
# --- Combinada: x² − kx + k + 14 = 0 con dos raíces enteras (Vieta + factorización de ALG.ENT) ---
kk, al, be = V.simbolos("kk al be")


def raices_enteras(kv):
    """Raíces de x² − kv·x + kv + 14 si son las dos enteras (con multiplicidad), o None."""
    rs = sp.roots(sp.Poly(x**2 - kv * x + kv + 14, x))
    if sum(rs.values()) == 2 and all(r.is_integer for r in rs):
        return sorted(r for r, m in rs.items() for _ in range(m))
    return None


ks_comb = {kv: raices_enteras(kv) for kv in range(-300, 301) if raices_enteras(kv) is not None}
V.ok(ks_comb == {18: [2, 16], 10: [4, 6], -14: [-14, 0], -6: [-4, -2]},
     "combinada: de −300 ≤ k ≤ 300, solo k = 18, 10, −14, −6 dan dos raíces enteras: {2, 16}, {4, 6}, {−14, 0}, {−4, −2}")
V.ok(all(sp.expand((x - r1) * (x - r2) - (x**2 - kv * x + kv + 14)) == 0 and r1 + r2 == kv and r1 * r2 == kv + 14
         for kv, (r1, r2) in ks_comb.items()),
     "combinada: con esos k, x² − kx + k + 14 = (x − α)(x − β), α + β = k y αβ = k + 14 (Vieta)",
     en=("respuestas:combinada", "relaciones de Vieta"))
V.ok(sp.expand((x - al) * (x - be) - (x**2 - (al + be) * x + al * be)) == 0
     and all((al_ * be_ == (al_ + be_) + 14) == (al_ * be_ == al_ + be_ + 14) for al_ in range(-40, 41) for be_ in range(-40, 41)),
     "combinada: (x − α)(x − β) = x² − (α + β)x + αβ; igualar con x² − kx + k + 14 da α + β = k y αβ = k + 14 (k = α + β)",
     en=("respuestas:combinada", "Con $\\alpha$ y $\\beta$ las raíces"))
V.ok(sp.simplify((al * be - (kk + 14)).subs(kk, al + be) - (al * be - (al + be) - 14)) == 0
     and all((al_ * be_ == al_ + be_ + 14) == (al_ * be_ - al_ - be_ == 14) for al_ in range(-40, 41) for be_ in range(-40, 41)),
     "combinada: sustituir k = α + β en αβ = k + 14 da αβ = (α + β) + 14 (−40 ≤ α, β ≤ 40)",
     en=("respuestas:combinada", r"\alpha\beta = (\alpha + \beta) + 14"))
V.ok(sp.expand((al - 1) * (be - 1) - (al * be - al - be + 1)) == 0
     and all((al_ * be_ - al_ - be_ == 14) == ((al_ - 1) * (be_ - 1) == 15) for al_ in range(-60, 61) for be_ in range(-60, 61)),
     "combinada: (α − 1)(β − 1) = αβ − α − β + 1, y αβ − α − β = 14 ⇔ (α − 1)(β − 1) = 15 (−60 ≤ α, β ≤ 60)",
     en=("respuestas:combinada", r"(\alpha - 1)(\beta - 1) = \alpha\beta"))
V.ok(sp.divisors(15) == [1, 3, 5, 15] and [(d_, 15 // d_) for d_ in sp.divisors(15) if d_ <= 15 // d_] == [(1, 15), (3, 5)]
     and all(sp.Integer(d_)**2 != 15 for d_ in range(-16, 17)),
     "combinada: los divisores positivos de 15 son 1, 3, 5, 15 y 15 no es un cuadrado perfecto (las dos parejas positivas tienen factores distintos)",
     en=("respuestas:combinada", "15 no es cuadrado perfecto"))
V.ok(sorted(u_ for u_ in range(-60, 61) if u_ != 0 and 15 % u_ == 0) == divisores_con_signo(15)
     and sorted({u_ for u_, v_ in product(range(-60, 61), repeat=2) if u_ * v_ == 15}) == divisores_con_signo(15),
     "combinada: los enteros u con u·v = 15 para algún entero v son exactamente los divisores de 15 con los dos signos",
     en=("respuestas:combinada", "son enteros de producto 15"))
V.ok({tuple(sorted((d_, 15 // d_))) for d_ in divisores_con_signo(15)} == {(1, 15), (3, 5), (-15, -1), (-5, -3)}
     and all(d_ * (15 // d_) == 15 for d_ in divisores_con_signo(15)),
     "combinada: las parejas no ordenadas de enteros de producto 15 son {1, 15}, {3, 5}, {−1, −15}, {−3, −5}",
     en=("respuestas:combinada", "Parejas $\\{\\alpha - 1, \\beta - 1\\}$"))
V.ok(sorted(tuple(sorted((p_[0] + 1, p_[1] + 1))) for p_ in [(1, 15), (3, 5), (-1, -15), (-3, -5)])
     == sorted(tuple(r_) for r_ in ks_comb.values()) == [(-14, 0), (-4, -2), (2, 16), (4, 6)],
     "combinada: sumar 1 a cada factor da las raíces {2, 16}, {4, 6}, {0, −14}, {−2, −4}",
     en=("respuestas:combinada", "Raíces $\\{\\alpha, \\beta\\}$"))
V.ok(sorted(sum(r_) for r_ in ks_comb.values()) == sorted([18, 10, -14, -6])
     and sorted(ks_comb) == sorted([18, 10, -14, -6]),
     "combinada: k = α + β = 18, 10, −14, −6",
     en=("respuestas:combinada", r"k = \alpha + \beta = 18"))
V.ok(sp.expand((x - 4) * (x - 6) - (x**2 - 10 * x + 24)) == 0 and 10 + 14 == 24
     and sp.expand(x * (x + 14) - (x**2 + 14 * x)) == 0 and -14 + 14 == 0,
     "combinada: comprobación k = 10: x² − 10x + 24 = (x − 4)(x − 6); k = −14: x² + 14x = x(x + 14)",
     en=("respuestas:combinada", "Comprobación: $k = 10$"))
V.ok(sp.expand((x - 2) * (x - 16) - (x**2 - 18 * x + 32)) == 0 and 18 + 14 == 32
     and sp.expand((x + 2) * (x + 4) - (x**2 + 6 * x + 8)) == 0 and -6 + 14 == 8,
     "combinada: comprobación k = 18: x² − 18x + 32 = (x − 2)(x − 16); k = −6: x² + 6x + 8 = (x + 2)(x + 4)",
     en=("respuestas:combinada", "$k = 18$ da"))
V.ok(sorted(k_ for k_, r_ in ks_comb.items() if all(q_ > 0 for q_ in ((r_[0] - 1) * (r_[1] - 1), r_[0] - 1))) == [10, 18]
     and sorted(k_ for k_ in ks_comb if k_ not in (10, 18)) == [-14, -6]
     and [sorted((-1 + 1, -15 + 1)), sorted((-3 + 1, -5 + 1))] == [[-14, 0], [-4, -2]],
     "combinada, «Si se obtuvo 18 y 10»: son los k de las parejas positivas; las negativas dan {0, −14} y {−2, −4}, k = −14 y −6")

# --- Inversa: a(b + 1) = k(b + 4), k entero positivo; el mayor b fija k ---
def pares_k(kv, cota=400):
    """Pares enteros (a, b) con a(b + 1) = kv(b + 4), b ∈ [−cota, cota] (aritmética entera)."""
    return [(kv * (bv + 4) // (bv + 1), bv) for bv in range(-cota, cota + 1)
            if bv + 1 != 0 and (kv * (bv + 4)) % (bv + 1) == 0]


kk_ = sp.Symbol("kk_")
V.ok(sp.expand(a * (b + 1) - kk_ * (b + 4) - ((a - kk_) * (b + 1) - 3 * kk_)) == 0
     and sp.expand(kk_ * (b + 4) - (kk_ * (b + 1) + 3 * kk_)) == 0,
     "inversa: a(b + 1) = k(b + 4) ⇔ (a − k)(b + 1) = 3k (diferencia nula; k(b + 4) = k(b + 1) + 3k)",
     en=("respuestas:inversa", r"a(b + 1) = k(b + 4) \iff (a - k)(b + 1) = 3k"))
V.ok(all(kv * (-1 + 4) != 0 for kv in range(1, 50)) and all(0 != 3 * kv for kv in range(1, 50)),
     "inversa: con b = −1 la ecuación da 0 = 3k ≠ 0 para todo k > 0, así que b + 1 ≠ 0",
     en=("respuestas:inversa", "$b + 1 \\neq 0$"))
V.ok(all(all(-3 * kv <= bv + 1 <= 3 * kv and (3 * kv) % (bv + 1) == 0 for _, bv in pares_k(kv)) for kv in range(1, 25)),
     "inversa: en toda solución, b + 1 divide a 3k y −3k ≤ b + 1 ≤ 3k (k = 1..24)",
     en=("respuestas:inversa", "$b + 1$ divide a $3k > 0$"))
V.ok(all((kv + 1, 3 * kv - 1) in pares_k(kv) for kv in range(1, 60))
     and all((kv + 1 - kv) * (3 * kv - 1 + 1) == 3 * kv for kv in range(1, 60)),
     "inversa: (a, b) = (k + 1, 3k − 1) es solución: a − k = 1 y b + 1 = 3k (k = 1..59)",
     en=("respuestas:inversa", "(1) El valor $b + 1 = 3k$ se alcanza"))
V.ok(all(max(bv for _, bv in pares_k(kv)) == 3 * kv - 1 and min(bv for _, bv in pares_k(kv)) == -3 * kv - 1 for kv in range(1, 60))
     and [kv for kv in range(1, 200) if max(bv for _, bv in pares_k(kv)) == 8] == [3]
     and sp.solve(sp.Eq(3 * kk_ - 1, 8), kk_) == [3],
     "inversa (1): el mayor b es 3k − 1 para todo k = 1..59 y vale 8 solo con k = 3 (k < 200)",
     en=("respuestas:inversa", "El mayor $b$ es $3k - 1$"))
V.ok(3 * 3 == 9 and sp.expand((a - 3) * (b + 1) - 9 - (a * (b + 1) - 3 * (b + 4))) == 0,
     "inversa (2): con k = 3, a(b + 1) = 3(b + 4) ⇔ (a − 3)(b + 1) = 9",
     en=("respuestas:inversa", "(2) Con $k = 3$"))
p3 = pares_k(3)
V.ok(sp.divisors(9) == [1, 3, 9] and divisores_con_signo(9) == [-9, -3, -1, 1, 3, 9]
     and [bv + 1 for _, bv in p3] == [-9, -3, -1, 1, 3, 9],
     "inversa (2): b + 1 recorre los divisores de 9 con los dos signos: −9, −3, −1, 1, 3, 9",
     en=("respuestas:inversa", r"b + 1 \in \{-9, -3, -1, 1, 3, 9\}"))
V.ok([bv for _, bv in p3] == [-10, -4, -2, 0, 2, 8],
     "inversa (2): b = −10, −4, −2, 0, 2, 8",
     en=("respuestas:inversa", r"b \in \{-10, -4, -2, 0, 2, 8\}"))
V.ok([av for av, _ in p3] == [2, 0, -6, 12, 6, 4]
     and all(3 + sp.Rational(9, bv + 1) == av for av, bv in p3),
     "inversa (2): a = 3 + 9/(b + 1) = 2, 0, −6, 12, 6, 4 en el orden de b",
     en=("respuestas:inversa", r"a = 3 + \dfrac{9}{b + 1}"))
V.ok(min(bv for _, bv in p3) == -10 and (2, -10) in p3 and len(p3) == 6 == 2 * len(sp.divisors(9))
     and all(av * (bv + 1) == 3 * (bv + 4) for av, bv in p3),
     "inversa (2): el menor b es −10 (con a = 2) y hay 6 = 2·d(9) pares; los seis cumplen a(b + 1) = 3(b + 4)",
     en=("respuestas:inversa", "El menor $b$ es $-10$"))
V.ok(4 * 9 == 36 == 3 * 12 and 2 * (-9) == -18 == 3 * (-6) and (4, 8) in p3 and (2, -10) in p3,
     "inversa: comprobación (4, 8): 4·9 = 36 = 3·12; (2, −10): 2·(−9) = −18 = 3·(−6)",
     en=("respuestas:inversa", "Comprobación: $(a, b) = (4, 8)$"))
V.ok(-8 not in [bv for _, bv in p3] and 9 % (-8 + 1) != 0 and -(8) != -10 and min(bv for _, bv in p3) + 1 == -9,
     "inversa, «Si se obtuvo −8»: b = −8 no es solución (−7 no divide a 9); b + 1 va de −9 a 9 y el menor b es −10")
V.ok(max(bv for _, bv in p3) == 8 and 3 * 3 - 1 == 8 and all(bv != 6 for _, bv in p3),
     "inversa: k = 3 es único (el mayor b crece con k)")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene pocas respuestas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {"18", "10", "-14", "-6"},
    "combinada (raíces)": {"2", "16", "4", "6", "0", "-14", "-2", "-4"},
    "inversa (1)": {"3"},
    "inversa (2)": {"-10", "6"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    # la contención solo tiene sentido con pocas respuestas (un conjunto largo contiene por azar cualquier clave corta)
    _contenidas = [i for i, cl in _claves.items() if len(_resp) <= 4 and len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
