"""Verificación de MEXT 2007 · Sección 1 · Pregunta 1 (B2007-1-1).

V.fin() comprueba cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola;
  4. las prácticas (respuesta única, números limpios, ninguna igual a la del oficial) y sus soluciones;
  5. las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, y, m, n, s, t, z = V.simbolos("x y m n s t z")
R = sp.S.Reals

# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
V.ok(sp.simplify(2**x * 4**y - 2**(x + 2 * y)) == 0 and sp.simplify(3**x / 9**y - 3**(x - 2 * y)) == 0
     and sp.simplify(5**x / 125**y - 5**(x - 3 * y)) == 0,
     "reescritura con una sola base: 2^x·4^y = 2^(x+2y), 3^x/9^y = 3^(x−2y), 5^x/125^y = 5^(x−3y)")
V.ok(2**5 == 32 and 3**1 == 3 and 4 == 2**2 and 9 == 3**2 and 125 == 5**3,
     "32 = 2⁵, 3 = 3¹, 4 = 2², 9 = 3², 125 = 5³")
V.ok(sp.solve(sp.Eq(2**s, 32), s) == [5],
     "2^s = 32 ⇔ s = 5 (inyectividad): x + 2y = 5",
     en=("solucion", r"\M{2^{x + 2y} = 32 = 2^5 \iff x + 2y = 5}"))
V.ok(sp.solve(sp.Eq(3**s, 3), s) == [1],
     "3^s = 3 ⇔ s = 1: x − 2y = 1",
     en=("solucion", r"\M{3^{x - 2y} = 3 = 3^1 \iff x - 2y = 1}"))
sol = sp.solve([x + 2 * y - 5, x - 2 * y - 1], [x, y], dict=True)
V.ok(sol == [{x: 3, y: 1}], "el sistema x + 2y = 5, x − 2y = 1 tiene solución única x = 3, y = 1")
V.confirmar("solucion", "x", sol[0][x])
V.confirmar("solucion", "y", sol[0][y])
V.ok(2**3 * 4**1 == 32 and sp.Rational(3**3, 9**1) == 3 and sp.Rational(5**3, 125**1) == 1,
     "comprobación: 2³·4 = 32, 3³/9 = 3, 5³/125 = 1",
     en=("solucion", r"Comprobación: $2^3 \cdot 4^1 = 8 \cdot 4 = 32$"))
V.ok(sp.simplify(sp.Rational(5 - 3, 2) - 1) == 0, "y = (5 − 3)/2 = 1",
     en=("solucion", r"Sumando las dos ecuaciones: $2x = 6$"))
V.clave([sp.Rational(5**3, 125**1)])

# =============================================================================================
# 2. Discusión
# =============================================================================================
gen = sp.solve([x + 2 * y - m, x - 2 * y - n], [x, y], dict=True)[0]
V.confirmar("solucion", "x", gen[x])
V.confirmar("solucion", "y", gen[y])
V.ok(sp.simplify(gen[x] - 3 * gen[y] - (5 * n - m) / 4) == 0
     and sp.simplify((gen[x] - 3 * gen[y]).subs({m: 5, n: 1})) == 0,
     "generalización: x − 3y = (5n − m)/4; con m = 5, n = 1 vale 0",
     en=("solucion", r"Con $m = 5$ y $n = 1$"))
V.ok(sp.solve(sp.Eq((5 * n - m) / 4, 0), m) == [5 * n] and sp.simplify(5**((5 * n - m) / 4)).subs({m: 5, n: 1}) == 1,
     "generalización: lo pedido es 5^((5n − m)/4) y vale 1 ⇔ m = 5n; 32 = 2⁵ y 3 = 3¹ cumplen m = 5n con m = 5, n = 1")
# Método directo: x − 3y = (x − 2y) − y = 1 − y; restando, 4y = 4
V.ok(sp.expand((x - 2 * y) - y - (x - 3 * y)) == 0
     and sp.expand((1 - y) - ((x - 2 * y) - y).subs(x, 1 + 2 * y)) == 0,
     "método directo: x − 3y = (x − 2y) − y = 1 − y, con x − 2y = 1",
     en=("solucion", r"\Ini{x - 3y}{= (x - 2y) - y = 1 - y}"))
V.ok(sp.expand((x + 2 * y) - (x - 2 * y)) == 4 * y and 5 - 1 == 4 and sp.solve(4 * y - 4, y) == [1] and 1 - 1 == 0,
     "método directo: (x + 2y) − (x − 2y) = 4y = 5 − 1 = 4, y = 1, x − 3y = 1 − y = 0",
     en=("solucion", r"Restando las dos ecuaciones: $4y = 4$"))
# La combinación lineal general: hallar α, β es otro sistema 2×2
al, be = sp.symbols("al be")
cab = sp.solve([al + be - 1, 2 * al - 2 * be + 3], [al, be], dict=True)
V.ok(cab == [{al: -sp.Rational(1, 4), be: sp.Rational(5, 4)}]
     and sp.expand(-sp.Rational(1, 4) * (x + 2 * y) + sp.Rational(5, 4) * (x - 2 * y) - (x - 3 * y)) == 0
     and -sp.Rational(1, 4) * 5 + sp.Rational(5, 4) * 1 == 0,
     "combinación general: α(x + 2y) + β(x − 2y) = x − 3y ⇔ α + β = 1, 2α − 2β = −3 ⇔ α = −1/4, β = 5/4 (y −5/4 + 5/4 = 0)")
# Método general: el párrafo dice que hallar α y β es otro sistema 2×2 y lo
# escribe (α + β = 1, 2α − 2β = −3); los valores de α y β no se imprimen (el método directo los evita).
_mg = (V.carpeta / "solucion.tex").read_text(encoding="utf-8").split(r"\TituloMetodo{Método general}")[1].split(r"\end{Discusion}")[0]
V.ok(r"hallar $\alpha$ y $\beta$ es otro sistema de dos ecuaciones" in _mg
     and r"$\alpha + \beta = 1$ y $2\alpha - 2\beta = -3$" in _mg and "-1/4" not in _mg and "5/4" not in _mg,
     "método general: el texto dice que hallar α y β es otro sistema de dos ecuaciones y lo escribe (α + β = 1, 2α − 2β = −3), sin imprimir sus valores")

# Remisiones de la Discusión, contra problemas.csv
filas = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok("2^{x+2} - 2^{-x}" in filas["B2018-1-2"]["enunciado"] and "2^x - 2^{-x}" in filas["B2012-1-2"]["enunciado"]
     and filas["B2018-1-2"]["subtema_cod"] == filas["B2012-1-2"]["subtema_cod"] == "EXP.ECEXP",
     "cita: MEXT 2018 · 1-(2) y 2012 · 1-(2) son ecuaciones exponenciales en base 2 con una sola incógnita")
V.ok(r"8^x - 9 \cdot 4^x + 15 \cdot 2^x" in filas["B2014-3"]["enunciado"]
     and sp.simplify(8**x - (2**x)**3) == 0 and sp.simplify(4**x - (2**x)**2) == 0,
     "cita: MEXT 2014 · 3 escribe 8^x = (2^x)³ y 4^x = (2^x)²")
V.ok(r"\log_{9} x" in filas["B2016-1-1"]["enunciado"] and 9 == 3**2
     and sp.simplify(sp.log(x, 9) - sp.log(x, 3) / 2) == 0,
     "cita: MEXT 2016 · 1-(1) tiene log₉ x, con 9 = 3² en la base (log₉ x = ½ log₃ x)")
V.ok("3^x = 2^y = 5" in filas["B2013-1-5"]["enunciado"] and all(3**k != 5 and 2**k != 5 for k in range(0, 4)),
     "cita: MEXT 2013 · 1-(5): 3^x = 2^y = 5, y 5 no es potencia entera de 3 ni de 2 (sin base común)")

# =============================================================================================
# 3. Trampa (sumar exponentes en lugar de multiplicarlos)
# =============================================================================================
err = sp.solve([x + y + 2 - 5, x - (y + 2) - 1], [x, y], dict=True)
V.ok(err == [{x: 3, y: 0}] and 3 - 0 - 3 == 0 and 5**0 == 1
     and sp.simplify(2**x * 2**(y + 2) - 2**(x + y + 2)) == 0 and sp.simplify(3**x / 3**(y + 2) - 3**(x - y - 2)) == 0
     and sp.simplify(5**x / 5**(y + 3) - 5**(x - y - 3)) == 0,
     "Trampa: con 4^y = 2^(y+2), 9^y = 3^(y+2) queda x + y = 3, x − y = 3 ⇒ x = 3, y = 0, y con 125^y = 5^(y+3) la casilla da 5⁰ = 1")
V.ok(sp.Rational(5**3, 125**1) == 1 and 2**3 * 4**0 == 8 and 8 != 32,
     "Trampa: la casilla coincide con la clave (1) por casualidad, pero x = 3, y = 0 no cumple 2^x·4^y = 32 (da 8)")
V.ok(4**1 == 4 and 2**(1 + 2) == 8 and 4 != 8 and 5**0 == 1,
     "Trampa, comprobación: 4¹ = 4 y 2^(1+2) = 8; 5⁰ = 1")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela: 2^x·8^y = 128, 3^x/9^y = 9, pide 5^x/125^y
V.ok(sp.simplify(2**x * 8**y - 2**(x + 3 * y)) == 0 and 8 == 2**3 and 128 == 2**7 and 9 == 3**2
     and sp.solve(sp.Eq(2**s, 128), s) == [7],
     "gemela: 8 = 2³, 128 = 2⁷, 9 = 3²; 2^x·8^y = 2^(x+3y) = 2⁷ ⇔ x + 3y = 7",
     en=("respuestas", r"\M{2^{x + 3y} = 128 = 2^7 \iff x + 3y = 7}"))
V.ok(sp.solve(sp.Eq(3**s, 9), s) == [2], "gemela: 3^s = 9 ⇔ s = 2",
     en=("respuestas", r"\M{3^{x - 2y} = 9 = 3^2 \iff x - 2y = 2}"))
sg = sp.solve([x + 3 * y - 7, x - 2 * y - 2], [x, y], dict=True)
V.ok(sg == [{x: 4, y: 1}], "gemela: x + 3y = 7, x − 2y = 2 ⇒ x = 4, y = 1 (única)")
V.confirmar("respuestas", "x", 4)
V.confirmar("respuestas", "y", 1)
V.ok(2**4 * 8**1 == 128 and sp.Rational(3**4, 9**1) == 9 and sp.Rational(5**4, 125**1) == 5,
     "gemela: comprobación 2⁴·8 = 128, 3⁴/9 = 9, y 5⁴/125 = 5",
     en=("respuestas", r"Comprobación: $2^4 \cdot 8 = 128$"))
V.ok(5 * 1 == 5 and 7 - 3 * 1 == 4,
     "gemela: restando, 5y = 5 (y = 1) y x = 7 − 3y = 4",
     en=("respuestas", r"Restando: $5y = 5$"))
V.ok(5 != 1 and 5**7 == 78125 and 4 + 3 * 1 == 7,
     "gemela: respuesta 5 ≠ 1 (oficial); «Si se obtuvo 78125»: 5^(x + 3y) = 5⁷")

# Variación: 2^x·2^y = 8, 4^x + 4^y = 20
V.ok(sp.simplify(2**x * 2**y - 2**(x + y)) == 0 and sp.simplify(4**x - (2**x)**2) == 0 and sp.simplify(4**y - (2**y)**2) == 0,
     "variación: 2^x·2^y = 2^(x+y) y 4^x = (2^x)², 4^y = (2^y)²",
     en=("respuestas", r"$t = 2^x > 0$ y $s = 2^y > 0$"))
V.ok(sp.expand((t + s)**2 - (t**2 + s**2 + 2 * t * s)) == 0 and 20 + 2 * 8 == 36,
     "variación: (t + s)² = t² + s² + 2ts = 20 + 16 = 36",
     en=("respuestas", r"\M{(t + s)^2 = t^2 + s^2 + 2ts = 20 + 16 = 36}"))
V.ok(sorted(sp.solve(sp.Eq(z**2, 36), z)) == [-6, 6],
     "variación: (t + s)² = 36 ⇒ t + s = 6 o −6; con t, s > 0 solo vale 6",
     en=("respuestas", r"\M{t + s = 6}"))
V.ok(sp.expand((z - 2) * (z - 4)) == z**2 - 6 * z + 8 and sp.solve(sp.Eq(z**2 - 6 * z + 8, 0), z) == [2, 4],
     "variación: z² − 6z + 8 = (z − 2)(z − 4) = 0 ⇒ z = 2 o 4",
     en=("respuestas", r"\M{z^2 - 6z + 8 = (z - 2)(z - 4) = 0}"))
V.ok(sp.solve(sp.Eq(2**s, 2), s) == [1] and sp.solve(sp.Eq(2**s, 4), s) == [2],
     "variación: 2^x = 2 ⇒ x = 1; 2^y = 4 ⇒ y = 2",
     en=("respuestas", r"Si $2^x = 2$ y $2^y = 4$"))
pares = [(1, 2), (2, 1)]
V.ok(all(2**px * 2**py == 8 and 4**px + 4**py == 20 for px, py in pares),
     "variación: (1, 2) y (2, 1) cumplen las dos ecuaciones",
     en=("respuestas", r"Comprobación: $2^1 \cdot 2^2 = 8$"))
tp, sq = sp.symbols("tp sq")
sv = sp.solve([tp * sq - 8, tp**2 + sq**2 - 20], [tp, sq], dict=True)
pos = [(d[tp], d[sq]) for d in sv if d[tp] > 0 and d[sq] > 0]
V.ok(sorted(pos) == [(2, 4), (4, 2)] and len(sv) == 4 and any(d[tp] < 0 for d in sv),
     "variación: con t, s > 0 hay exactamente dos soluciones (2, 4) y (4, 2); las otras dos tienen t, s < 0",
     en=("respuestas", r"$\{t, s\} = \{2, 4\}$"))
V.ok(sp.solveset(sp.Eq(2**x, -2), x, R) == sp.S.EmptySet,
     "variación, «Si se obtuvo t + s = ±6»: 2^x = −2 no tiene solución real")
V.ok(all(p != (3, 1) for p in pares), "variación: ninguna respuesta coincide con la del oficial (x = 3, y = 1)")

# Transferencia: vidas medias 2 h y 3 h, 96 g y 12 g
mA = 96 * 2**(-t / 2)
mB = 12 * 2**(-t / 3)
V.ok(96 == 3 * 2**5 and 12 == 3 * 2**2 and 2**5 == 32 and 2**2 == 4,
     "transferencia: 96 = 3·2⁵, 12 = 3·2²", en=("respuestas", r"\M{96 = 3 \cdot 2^5, \qquad 12 = 3 \cdot 2^2}"))
V.ok(sp.simplify(mA - 3 * 2**(5 - t / 2)) == 0 and sp.simplify(mB - 3 * 2**(2 - t / 3)) == 0,
     "transferencia: mA = 3·2^(5 − t/2), mB = 3·2^(2 − t/3)",
     en=("respuestas", r"\Ini[(1)]{3 \cdot 2^{5 - t/2}}{= 3 \cdot 2^{2 - t/3}}"))
V.ok(sp.solve(sp.Eq(5 - t / 2, 2 - t / 3), t) == [18],
     "transferencia: 5 − t/2 = 2 − t/3 ⇒ t = 18",
     en=[("respuestas", r"\M{5 - \dfrac{t}{2} = 2 - \dfrac{t}{3}}"), ("respuestas", r"\M{3 = \dfrac{t}{2} - \dfrac{t}{3} = \dfrac{t}{6}}")])
V.confirmar("respuestas", "t", sp.solve(sp.Eq(5 - t / 2, 2 - t / 3), t)[0])
V.ok(sp.simplify(mA.subs(t, 18)) == sp.Rational(3, 16) == sp.simplify(mB.subs(t, 18)) and 2**9 == 512
     and sp.Rational(96, 512) == sp.Rational(3, 16) and sp.Rational(12, 64) == sp.Rational(3, 16),
     "transferencia: mA(18) = 96/512 = 3/16 = mB(18) = 12/64",
     en=[("respuestas", r"\Ini[(2)]{96 \cdot 2^{-18/2}}"), ("respuestas", r"Comprobación: $12 \cdot 2^{-18/3}")])
V.ok(sp.solve(sp.Eq(96 * 2**(t / 2), 12 * 2**(t / 3)), t) == [-18],
     "transferencia, «Si se obtuvo −18»: con 2^(t/2) y 2^(t/3) (masas que crecen) sale t = −18")
V.ok(sp.simplify(mA.subs(t, t + 2) - mA / 2) == 0 and sp.simplify(mB.subs(t, t + 3) - mB / 2) == 0
     and mA.subs(t, 0) == 96 and mB.subs(t, 0) == 12,
     "transferencia: la masa de A se divide entre 2 cada 2 h (96 g iniciales) y la de B cada 3 h (12 g)",
     en=("respuestas", r"Masa de A: $96 \cdot 2^{-t/2}$"))
V.ok(18 != 3 and sp.Rational(3, 16) != 1, "prácticas: ninguna respuesta coincide con la del oficial (1)")

# =============================================================================================
# 5. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
# --- Combinada: 4^x − 10·2^x + 16 ≤ 0 (EXP.ECEXP con CUA.DESIG) ---
cc, = V.simbolos("cc")
f_comb = 4**x - 10 * 2**x + 16
sol_comb = sp.solve_univariate_inequality(f_comb <= 0, x, relational=False)
V.ok(sp.simplify(4**x - (2**x)**2) == 0 and (2**x).is_positive and sp.simplify(4**sp.Rational(3, 2) - (2**sp.Rational(3, 2))**2) == 0,
     "combinada: 4^x = (2^x)² y 2^x > 0 para todo x real",
     en=("respuestas:combinada", "Con $t = 2^x > 0$"))
V.ok(sp.simplify(f_comb - (t**2 - 10 * t + 16).subs(t, 2**x)) == 0
     and all((f_comb.subs(x, v) <= 0) == ((t**2 - 10 * t + 16).subs(t, 2**v) <= 0) for v in map(sp.Rational, ("-3", "0", "1/2", "1", "2", "5/2", "3", "4"))),
     "combinada: 4^x − 10·2^x + 16 = t² − 10t + 16 con t = 2^x (identidad), y las desigualdades equivalen en ocho valores de x",
     en=("respuestas:combinada", r"4^x - 10 \cdot 2^x + 16 \le 0 \iff t^2 - 10t + 16 \le 0"))
V.ok(sp.expand((t - 2) * (t - 8)) == t**2 - 10 * t + 16 and 10**2 - 4 * 16 == 36 and sorted(sp.solve(t**2 - 10 * t + 16, t)) == [2, 8]
     and (10 + 6) / 2 == 8 and (10 - 6) / 2 == 2,
     "combinada: t² − 10t + 16 = (t − 2)(t − 8); D = 100 − 64 = 36; raíces (10 ± 6)/2 = 2 y 8",
     en=("respuestas:combinada", r"t^2 - 10t + 16 = (t - 2)(t - 8)"))
V.ok(sp.solveset((t - 2) * (t - 8) <= 0, t, R) == sp.Interval(2, 8)
     and sp.solveset(t**2 - 10 * t + 16 <= 0, t, R) == sp.Interval(2, 8),
     "combinada: (t − 2)(t − 8) ≤ 0 ⇔ 2 ≤ t ≤ 8 (solveset)",
     en=("respuestas:combinada", r"(t - 2)(t - 8) \le 0 \iff 2 \le t \le 8"))
V.ok(2 == 2**1 and 8 == 2**3 and sp.solve_univariate_inequality(2 <= 2**x, x, relational=False) == sp.Interval(1, sp.oo)
     and sp.solve_univariate_inequality(2**x <= 8, x, relational=False) == sp.Interval(-sp.oo, 3),
     "combinada: 2 = 2¹ y 8 = 2³; 2 ≤ 2^x ⇔ x ≥ 1 y 2^x ≤ 8 ⇔ x ≤ 3",
     en=("respuestas:combinada", r"2 \le 2^x \le 8 \iff 2^1 \le 2^x \le 2^3"))
V.ok(sol_comb == sp.Interval(1, 3) and sp.Interval(1, 3) == sp.Interval(1, sp.oo).intersect(sp.Interval(-sp.oo, 3)),
     "combinada: la desigualdad original tiene como solución [1, 3] (solve_univariate_inequality, independiente de la factorización)",
     en=("respuestas:combinada", r"1 \le x \le 3"))
ent_comb = [k_ for k_ in range(-40, 41) if f_comb.subs(x, k_) <= 0]
V.ok(ent_comb == [1, 2, 3] and len(ent_comb) == 3 and all(k_ in sol_comb for k_ in ent_comb)
     and 1 in sol_comb and 3 in sol_comb and f_comb.subs(x, 1) == 0 and f_comb.subs(x, 3) == 0,
     "combinada: los enteros de [1, 3] son 1, 2 y 3 (tres); los extremos cumplen la igualdad",
     en=("respuestas:combinada", "Enteros: 1, 2 y 3"))
V.ok(4**1 - 20 + 16 == 0 and 4**3 - 80 + 16 == 0 and f_comb.subs(x, 0) == 7 == 1 - 10 + 16 and 7 > 0
     and f_comb.subs(x, 1) == 0 and f_comb.subs(x, 3) == 0,
     "combinada: comprobación f(1) = 4 − 20 + 16 = 0, f(3) = 64 − 80 + 16 = 0, f(0) = 7 > 0",
     en=("respuestas:combinada", "Comprobación: $x = 1$"))
V.ok([k_ for k_ in range(-40, 41) if f_comb.subs(x, k_) < 0] == [2] and f_comb.subs(x, 1) == 0 == f_comb.subs(x, 3),
     "combinada, «Si se obtuvo un solo entero, el 2»: con la desigualdad estricta solo el 2 cumple f(x) < 0; en 1 y 3 vale 0")
V.ok(sp.Interval(1, 3) != sp.Interval(1, 3).intersect(sp.Interval.open(1, 3)) and ent_comb != [2] and f_comb.subs(x, 1) == f_comb.subs(x, 3) == 0,
     "combinada: los extremos 1 y 3 pertenecen a la solución (no estricta) y cambian la cuenta de 1 a 3")

# --- Inversa: 2^x · 4^y = 256, 3^x / 9^y = 3^c con x > 0, y > 0 ---
V.ok(sp.simplify(2**x * 4**y - 2**(x + 2 * y)) == 0 and sp.simplify(2**x * 4**y - 2**x * 2**(2 * y)) == 0,
     "inversa: 2^x · 4^y = 2^x · 2^(2y) = 2^(x + 2y)",
     en=("respuestas:inversa", r"\Ini{2^x \cdot 4^y}"))
V.ok(sp.solve(sp.Eq(2**s, 256), s) == [8] and 256 == 2**8,
     "inversa: 2^(x + 2y) = 256 = 2⁸ ⇔ x + 2y = 8 (inyectividad)",
     en=("respuestas:inversa", r"\M{2^{x + 2y} = 256 = 2^8 \iff x + 2y = 8}"))
V.ok(sp.simplify(3**x / 9**y - 3**(x - 2 * y)) == 0 and sp.solve(sp.Eq(3**s, 3**cc), s) == [cc] and 9 == 3**2,
     "inversa: 3^x / 9^y = 3^(x − 2y) = 3^c ⇔ x − 2y = c",
     en=("respuestas:inversa", r"\dfrac{3^x}{9^y} = 3^{x - 2y} = 3^c"))
sol_c = sp.solve([x + 2 * y - 8, x - 2 * y - cc], [x, y], dict=True)
V.ok(len(sol_c) == 1 and sp.expand(2 * sol_c[0][x] - (8 + cc)) == 0 and sp.expand(4 * sol_c[0][y] - (8 - cc)) == 0,
     "inversa: sumando y restando x + 2y = 8 y x − 2y = c: 2x = 8 + c y 4y = 8 − c",
     en=("respuestas:inversa", "Sumando y restando"))
V.ok(sol_c == [{x: (8 + cc) / 2, y: (8 - cc) / 4}] and sp.Matrix([[1, 2], [1, -2]]).det() == -4,
     "inversa: x = (8 + c)/2, y = (8 − c)/4 es la única solución para cada c (determinante −4)",
     en=("respuestas:inversa", r"x = \dfrac{8 + c}{2}"))
V.ok(sp.solveset((8 + cc) / 2 > 0, cc, R) == sp.Interval.open(-8, sp.oo)
     and sp.solveset((8 - cc) / 4 > 0, cc, R) == sp.Interval.open(-sp.oo, 8),
     "inversa (1): x > 0 ⇔ c > −8 e y > 0 ⇔ c < 8",
     en=("respuestas:inversa", r"(1) $x > 0 \iff c > -8$"))
V.ok(sp.solveset((8 + cc) / 2 > 0, cc, R).intersect(sp.solveset((8 - cc) / 4 > 0, cc, R)) == sp.Interval.open(-8, 8)
     and all((((8 + sp.Rational(c_, 4)) / 2 > 0) and ((8 - sp.Rational(c_, 4)) / 4 > 0)) == (-8 < sp.Rational(c_, 4) < 8) for c_ in range(-60, 61)),
     "inversa (1): las dos a la vez: −8 < c < 8 (solveset y 121 valores de c)",
     en=("respuestas:inversa", "Las dos a la vez"))
pares_ent = [(xv, yv) for xv in range(1, 9) for yv in range(1, 5) if xv + 2 * yv == 8]
V.ok(pares_ent == [(2, 3), (4, 2), (6, 1)] and all(8 - 2 * yv > 0 for yv in (1, 2, 3)) and 8 - 2 * 4 == 0,
     "inversa (2): los pares de enteros positivos con x + 2y = 8 son (6, 1), (4, 2) y (2, 3); con y = 4 resulta x = 0",
     en=("respuestas:inversa", "(2) $x$ e $y$ enteros positivos"))
V.ok(sorted(xv - 2 * yv for xv, yv in pares_ent) == [-4, 0, 4] and all(-8 < xv - 2 * yv < 8 for xv, yv in pares_ent)
     and [6 - 2, 4 - 4, 2 - 6] == [4, 0, -4],
     "inversa (2): c = x − 2y = 6 − 2 = 4, 4 − 4 = 0 y 2 − 6 = −4, los tres en (−8, 8)",
     en=("respuestas:inversa", "$c = x - 2y$"))
c_ent = [c_ for c_ in range(-7, 8) if sp.Rational(8 + c_, 2).is_integer and sp.Rational(8 - c_, 4).is_integer and (8 + c_) / 2 > 0 and (8 - c_) / 4 > 0]
V.ok(c_ent == [-4, 0, 4],
     "inversa (2): entre los enteros −7 ≤ c ≤ 7, x = (8 + c)/2 e y = (8 − c)/4 son enteros positivos solo con c = −4, 0 y 4")
V.ok(2**6 * 4**1 == 256 and sp.Rational(3**6, 9**1) == 81 == 3**4 and 2**2 * 4**3 == 256
     and sp.Rational(3**2, 9**3) == sp.Rational(1, 81) == sp.Rational(3)**(-4),
     "inversa: comprobación para c = 4 (x = 6, y = 1) y c = −4 (x = 2, y = 3)",
     en=("respuestas:inversa", "Comprobación: $2^6"))
V.ok(sol_c[0][x].subs(cc, 8) > 0 and sol_c[0][y].subs(cc, 8) == 0 and sol_c[0][x].subs(cc, -8) == 0 and sol_c[0][y].subs(cc, -8) == 4,
     "inversa, «Si se obtuvo −8 ≤ c ≤ 8»: con c = 8 resulta y = 0 y con c = −8, x = 0")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene pocas respuestas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {"1", "3"},
    "inversa (1)": {"-8", "8"},
    "inversa (2)": {"4", "0", "-4"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    # la contención solo tiene sentido con pocas respuestas (un conjunto largo contiene por azar cualquier clave corta)
    _contenidas = [i for i, cl in _claves.items() if len(_resp) <= 4 and len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
