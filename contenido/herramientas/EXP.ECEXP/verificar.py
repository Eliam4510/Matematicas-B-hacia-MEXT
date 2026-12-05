"""Verificación de la Herramienta «Ecuaciones exponenciales» (EXP.ECEXP).

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
Se comprueba: la monotonía de a^x (a > 1 y 0 < a < 1) y la inyectividad; la positividad; a^x = c ⇔
x = log_a c solo con c > 0; las leyes de los exponentes del cambio t = a^x; el contraejemplo a = 1;
los datos de la figura; los ejemplos de «Cuándo no sirve», en forma exacta; y las citas
(B2007-1-1, B2018-1-2, B2012-1-2, B2014-3, B2015-1-3, B2013-1-5) contra problemas.csv.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, k, u, v, w = V.simbolos("x k u v w")
a = sp.Symbol("a", positive=True)
t = sp.Symbol("t", positive=True)
c = sp.Symbol("c", positive=True)
R = sp.S.Reals

# =============================================================================================
# Resultado y demostración
# =============================================================================================
# La demostración parte de a^x = e^(x ln a), sin usar la monotonía para probarse a sí misma
# (a^(v−u) > 1 sería la propia monotonía vista desde 0).
mal = [(sp.Rational(p, 2), sp.Rational(q, 2), sp.Rational(r, 2)) for p in range(3, 9) for q in range(-6, 6) for r in range(1, 7)]
V.ok(all(sp.log(av) > 0 and uv * sp.log(av) < (uv + dv) * sp.log(av)
         and sp.exp(uv * sp.log(av)) < sp.exp((uv + dv) * sp.log(av))
         and sp.simplify(sp.exp(uv * sp.log(av)) - av**uv) == 0 for av, uv, dv in mal)
     and sp.diff(sp.exp(x), x) == sp.exp(x),
     "a > 1: ln a > 0, u < v ⇒ u ln a < v ln a ⇒ a^u = e^(u ln a) < e^(v ln a) = a^v (e^s creciente: (e^s)′ = e^s > 0; malla de casos)",
     en=("herramienta", r"Si $a > 1$, entonces $\ln a > 0$"))
V.ok(all(sp.log(av) < 0 and sp.diff(av**x, x).subs(x, xv) < 0
         for av in (sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(9, 10)) for xv in (-3, 0, 2))
     and sp.simplify(sp.diff(a**x, x) - sp.log(a) * a**x) == 0,
     "0 < a < 1: ln a < 0 y (a^x)′ = ln a · a^x < 0: a^x estrictamente decreciente",
     en=("herramienta", r"Si $0 < a < 1$, entonces $\ln a < 0$"))
inj = True
for av in (sp.Rational(1, 3), sp.Rational(1, 2), 2, 3, 10):
    vals = [av**sp.Rational(j, 3) for j in range(-9, 10)]
    inj &= len(set(sp.nsimplify(vv) for vv in vals)) == len(vals)
V.ok(inj and sp.solveset(sp.Eq(2**x, 2**3), x, R) == sp.FiniteSet(3),
     "inyectividad: a^u = a^v ⇔ u = v (valores distintos de u dan potencias distintas)",
     en=("herramienta", r"En ambos casos $u \neq v$ implica"))
V.ok(sp.simplify(sp.exp(x * sp.log(a)) - a**x) == 0 and all(sp.exp(xv * sp.log(sp.Rational(1, 3))) > 0 for xv in (-5, 0, 2)),
     "a^x = e^(x ln a) > 0", en=("herramienta", r"a^x = e^{x \ln a} > 0"))
V.ok(sp.solve(sp.Eq(x * sp.log(a), sp.log(c)), x) == [sp.log(c) / sp.log(a)]
     and sp.simplify(sp.log(c) / sp.log(a) - sp.log(c, a)) == 0
     and sp.simplify(a**(sp.log(c) / sp.log(a)) - c) == 0
     and sp.log(2) != 0,
     "a^x = c ⇔ x ln a = ln c ⇔ x = ln c / ln a = log_a c (a ≠ 1: ln a ≠ 0)",
     en=("herramienta", r"a^x = c \iff x \ln a = \ln c"))
V.ok(sp.simplify(a**(x + k) - a**k * a**x) == 0 and sp.simplify(a**(-x) - 1 / a**x) == 0
     and sp.simplify(a**(2 * x) - (a**x)**2) == 0
     and sp.simplify(a**(x + k).subs(x, sp.log(t) / sp.log(a)) - a**k * t) == 0,
     "con t = a^x: a^(x+k) = a^k t, a^(−x) = 1/t y a^(2x) = t²",
     en=("herramienta", r"$a^{x + k} = a^k t$"))
V.ok(all(sp.solveset(sp.Eq(3**x, t0), x, R) == sp.S.EmptySet for t0 in (0, -1, -sp.Rational(1, 4))),
     "a^x = t₀ ≤ 0 no tiene solución real (a = 3; t₀ = 0, −1, −1/4)",
     en=("herramienta", r"no hay $x$ real con $a^x = t_0$"))
# Resultado: hipótesis exactas
V.ok(all(sp.Integer(1)**uv == sp.Integer(1)**vv for uv, vv in [(2, 3), (-1, 5)]) and 2 != 3,
     "a = 1: 1^u = 1^v para todo u, v (2 ≠ 3 pero 1² = 1³): la equivalencia falla",
     en=("herramienta", r"Con $a = 1$, $1^u = 1^v$ para todo $u$ y $v$"))
V.ok(sp.solveset(sp.Eq(2**x, 0), x, R) == sp.S.EmptySet
     and sp.solveset(sp.Eq(2**x, -3), x, R) == sp.S.EmptySet
     and sp.solveset(sp.Eq(2**x, 5), x, R) == sp.FiniteSet(sp.log(5, 2)),
     "c ≤ 0: sin solución; c > 0: única solución log_a c (a = 2)")
V.ok(sp.simplify((a**u)**v - a**(u * v)) == 0 and sp.simplify(a**(u + v) - a**u * a**v) == 0
     and sp.simplify(a**(-u) - 1 / a**u) == 0,
     "leyes de los exponentes: a^(u+v) = a^u a^v, (a^u)^v = a^(uv), a^(−u) = 1/a^u (a > 0)")
V.ok(sp.Integer(4) == 2**2 and sp.Integer(9) == 3**2 and sp.Integer(125) == 5**3,
     "cuándo sirve: 4 = 2², 9 = 3², 125 = 5³")

# =============================================================================================
# Figura (figuras/herramienta.tex): y = 2^x, recta y = c = 3, x0 = log_2 3 ≈ 1.585
# =============================================================================================
x0 = sp.log(3, 2)
V.ok(abs(sp.N(x0) - 1.585) < 1e-3 and sp.simplify(2**x0 - 3) == 0,
     "figura: la recta y = 3 corta y = 2^x en x₀ = log₂ 3 ≈ 1.585")
V.ok(2**sp.Rational(232, 100) < 5 and 0 < x0 < 3.0 and 3 < 5,
     "figura: la curva sale por la ventana en x = 2.32 (2^2.32 ≈ 4.99 < 5) y el punto (1.585, 3) cabe en [−2.6, 3.0] × [−0.3, 5]")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
# 2^x = 3^(x+1): 2 y 3 no son potencias de un mismo número (2^m = 3^n solo con m = n = 0) → logaritmos
V.ok(all(2**m != 3**n for m in range(1, 12) for n in range(1, 8)),
     "cuándo no sirve: 2^m ≠ 3^n para m, n enteros positivos (factorización única)")
sol = sp.solve(sp.Eq(x * sp.log(2), (x + 1) * sp.log(3)), x)
V.ok(sol == [sp.log(3) / (sp.log(2) - sp.log(3))]
     and sp.simplify(sol[0] - sp.log(3, sp.Rational(2, 3))) == 0
     and abs(sp.N(2**sol[0] - 3**(sol[0] + 1))) < 1e-12,
     "cuándo no sirve: 2^x = 3^(x+1) ⇒ x ln 2 = (x + 1) ln 3 ⇒ x = ln 3/(ln 2 − ln 3) = log_{2/3} 3 (comprobado)")
# 2^x = x + 2: x = 2 por inspección; f'' > 0 ⇒ a lo sumo dos raíces, y f cambia de signo en (−2, −1): dos en total
f = 2**x - x - 2
V.ok(2**2 == 2 + 2 and all(sp.diff(f, x, 2).subs(x, xv) > 0 for xv in (-5, 0, 5))
     and f.subs(x, -2) > 0 and f.subs(x, -1) < 0,
     "cuándo no sirve: 2^x = x + 2 tiene x = 2 por inspección y otra raíz en (−2, −1); 2^x − x − 2 es convexa: "
     "exactamente dos cortes de las gráficas")
texto = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
cns = texto.split(r"\begin{CuandoNoSirve}")[1].split(r"\end{CuandoNoSirve}")[0]
V.ok(all(fr in cns for fr in (r"$2^x = 3^{x + 1}$", r"$x \ln 2 = (x + 1)\ln 3$", r"= \log_{2/3} 3$", r"$2^x = x + 2$",
                              r"($x = 2$)", r"$3^x = 2^y = 5$"))
     and "Lambert" not in cns and r"\approx" not in cns,
     "cuándo no sirve: el texto trae las cifras comprobadas arriba, en forma exacta (sin decimales ni función W)")
# 3^x = 2^y = 5 no se resuelve «igualando exponentes» sino con la segunda
# equivalencia del Resultado (a^x = c ⇔ x = log_a c); 2^x = x + 2 dice cuántas raíces hay, dónde está la
# segunda y que no se despeja con funciones elementales (se expresa con la función W de Lambert; que no sea
# un número elemental es una conjetura —depende de la de Schanuel— y el texto no la afirma ni se comprueba).
raiz2 = sp.nsolve(2**x - x - 2, x, -1.7)
w0 = -2 - sp.LambertW(-sp.log(2) / 4) / sp.log(2)
w1 = -2 - sp.LambertW(-sp.log(2) / 4, -1) / sp.log(2)
V.ok(-2 < raiz2 < -1 and abs(sp.N(w0) - raiz2) < 1e-12 and abs(sp.N(w1) - 2) < 1e-12
     and abs(sp.N(2**raiz2 - raiz2 - 2)) < 1e-12,
     "cuándo no sirve: la segunda raíz de 2^x = x + 2 es ≈ −1.69, está en (−2, −1); W₀ da esa raíz y W₋₁ da x = 2 "
     "(se expresa con la función W de Lambert; el texto solo dice que no se despeja con funciones elementales)")
V.ok(sp.solveset(sp.Eq(3**x, 5), x, R) == sp.FiniteSet(sp.log(5, 3)) and sp.solveset(sp.Eq(2**x, 5), x, R) == sp.FiniteSet(sp.log(5, 2)),
     "cuándo no sirve: 3^x = 5 y 2^y = 5 se resuelven con a^x = c ⇔ x = log_a c (segunda equivalencia del Resultado)")
V.ok(r"no se pueden igualar los exponentes" in cns and r"se aplica la segunda equivalencia del Resultado" in cns
     and r"se cortan dos veces" in cns and r"$(-2, -1)$" in cns and r"no se despeja con funciones elementales" in cns
     and "expresión exacta" not in cns,
     "cuándo no sirve: el texto dice que no se igualan exponentes y se aplica la segunda equivalencia del Resultado, "
     "que las gráficas se cortan dos veces, la segunda raíz en (−2, −1) y que no se despeja con funciones elementales")
# Sin paréntesis anidados (\VerProblema ya imprime «(día s.d)»: ninguna remisión entre paréntesis)
# y la variable del cambio (t = a^x, t = a^y) se declara cuando cambia.
V.ok(not re.search(r"\(\s*[^()]*\\VerProblema", texto) and not re.search(r"\\VerProblema\{[^}]*\}\s*\)", texto)
     and r"$t = a^y$" in texto,
     "cuándo sirve: ninguna remisión \\VerProblema entre paréntesis y la variable del cambio se declara al pasar de a^x a a^y")

# Resultado ≤ 8 líneas (§8). Las leyes de los exponentes y el contraejemplo a = 1 van en la
# Demostración, no en el Resultado, que se acota a como mucho 2 fórmulas en display y ≤ 300 caracteres
# de prosa (unas 6 líneas en la caja con figura lateral).
res = texto.split(r"\begin{Resultado}")[1].split(r"\end{Resultado}")[0]
n_display = res.count(r"\[")
prosa_res = re.sub(r"\s+", " ", re.sub(r"\\\[.*?\\\]", "", res, flags=re.S)).strip()
V.ok(n_display <= 2 and len(prosa_res) <= 300 and "a^{u + v}" not in res and "1^u" not in res,
     f"Resultado ≤ 8 líneas (§8): {n_display} fórmulas en display y {len(prosa_res)} caracteres de prosa (≤ 300)")

# Citas, contra el enunciado y la clave de problemas.csv
filas = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
e07 = filas["B2007-1-1"]["enunciado"]
V.ok(filas["B2007-1-1"]["subtema_cod"] == "EXP.ECEXP" and all(z in e07 for z in ("2^x", "4^y", "3^x", "9^y", "5^x", "125^y"))
     and sp.simplify(2**x * 4**v - 2**(x + 2 * v)) == 0 and sp.simplify(3**x / 9**v - 3**(x - 2 * v)) == 0
     and filas["B2007-1-1"]["clave"].strip() == "1",
     "cita: MEXT 2007 · 1-(1) mezcla las bases 2, 3 y 5; con una base por ecuación queda un sistema lineal")
V.ok(filas["B2018-1-2"]["subtema_cod"] == "EXP.ECEXP" and "2^{x+2}" in filas["B2018-1-2"]["enunciado"]
     and "2^{-x}" in filas["B2018-1-2"]["enunciado"] and "+ 3 = 0" in filas["B2018-1-2"]["enunciado"]
     and sp.solveset(2**(x + 2) - 2**(-x) + 3, x, R) == sp.FiniteSet(-2) and filas["B2018-1-2"]["clave"].strip() == "-2",
     "cita: MEXT 2018 · 1-(2) suma 2^(x+2), 2^(−x) y una constante: pide el cambio t = 2^x (clave −2)")
c12 = (2**x - 2**(-x)) / (2**x + 2**(-x))
V.ok(filas["B2012-1-2"]["subtema_cod"] == "EXP.ECEXP" and "2^x - 2^{-x}" in filas["B2012-1-2"]["enunciado"]
     and sp.simplify(c12.subs(x, sp.Rational(1, 2)) - sp.Rational(1, 3)) == 0
     and filas["B2012-1-2"]["clave"].strip() == r"\dfrac{1}{2}",
     "cita: MEXT 2012 · 1-(2) combina 2^x y 2^(−x): con t = 2^x se resuelve (clave 1/2)")
X = sp.Symbol("X", positive=True)
y14 = 8**x - 9 * 4**x + 15 * 2**x
V.ok(r"8^x - 9 \cdot 4^x + 15 \cdot 2^x" in filas["B2014-3"]["enunciado"] and r"Let \(X\) denote \(2^x\)" in filas["B2014-3"]["enunciado"]
     and sp.expand(sp.simplify(y14.subs(x, sp.log(X, 2)))) == X**3 - 9 * X**2 + 15 * X
     and "X^3 - 9X^2 + 15X" in filas["B2014-3"]["clave"] and r"0 \le x \le \log_2 7" in filas["B2014-3"]["enunciado"]
     and 2**0 == 1 and sp.simplify(2**sp.log(7, 2) - 7) == 0,
     "cita: MEXT 2014 · 3 pasa con X = 2^x a un polinomio (clave X³ − 9X² + 15X) y 0 ≤ x ≤ log₂ 7 a 1 ≤ X ≤ 7")
V.ok(all(sp.Rational(pv, 2) <= sp.Rational(qv, 2) and 2**sp.Rational(pv, 2) <= 2**sp.Rational(qv, 2)
         for pv in range(-6, 6) for qv in range(pv, 7)),
     "cuándo sirve: con a > 1, p ≤ x ≤ q pasa a a^p ≤ t ≤ a^q (monotonía; a = 2, malla)")
V.ok("2^{y} - 2^{-y}" in filas["B2015-1-3"]["enunciado"] and sp.simplify(sp.Integer(2)**(-v) - 1 / sp.Integer(2)**v) == 0,
     "cita: MEXT 2015 · 1-(3) pide 2^y − 2^(−y), con 2^(−y) = 1/2^y")
V.ok("3^x = 2^y = 5" in filas["B2013-1-5"]["enunciado"] and sp.solveset(3**x - 5, x, R) == sp.FiniteSet(sp.log(5) / sp.log(3))
     and 5 not in (3**m for m in range(0, 4)),
     "cita: MEXT 2013 · 1-(5) da 3^x = 2^y = 5: 5 no es potencia entera de 3 ni de 2, se pasa a logaritmos")

V.fin()
