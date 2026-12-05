"""Verificación de MEXT 2006 · Sección 1 · Pregunta 3 (B2006-1-3).

2006 no tiene clave oficial: la clave del CSV es «verificación propia» y la resolución ciega
independiente (resolucion_ciega.json) es obligatoria (ESTANDAR.md §7.5 y §15). Aquí se comprueba,
además, con SymPy, que 15/16 es el mínimo de f en (0, ∞) (derivada y límites en los extremos).

Las igualdades con logaritmos y letras las cubre la comprobación explícita de cada renglón
(identidades de SymPy con t = log₂ x o con x positivo).

Uso:  python contenido/oficiales/B2006-1-3/verificar.py      (código de salida 0 = verde)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
t, c, d = V.simbolos("t c d")
(x,) = V.simbolos("x", positive=True)
R = sp.Rational


def lb(arg, base):
    """Logaritmo en la base dada (forma exacta)."""
    return sp.log(arg) / sp.log(base)


def cero(expr):
    """expr es idénticamente 0 (se simplifican los logaritmos)."""
    return sp.simplify(sp.expand_log(sp.expand(expr), force=True)) == 0


def minimo_real(g):
    """Mínimo de la cuadrática g(t) sobre ℝ y el punto donde se alcanza."""
    t0 = sp.solve(sp.diff(g, t), t)[0]
    return sp.simplify(g.subs(t, t0)), t0


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = lb(x, 2)**2 + lb(x, 4) + 1
g = t**2 + t / 2 + 1
# La base común sale solo de LOG.PROP (b^(log_b u) = u y potencias de la base).
# La fórmula general del cambio de base es LOG.BASE (semana 3, posterior a este oficial) y no se atribuye a LOG.PROP.
_x_real = sp.Symbol("_x_real", real=True)
V.ok(sp.solveset(_x_real > 0, _x_real, sp.S.Reals) == sp.Interval.open(0, sp.oo),
     "dominio: los argumentos de log₂x y log₄x exigen x > 0",
     en=("solucion", r"Dominio: $x > 0$"))
V.ok(sp.simplify(4**lb(x, 4) - x) == 0,
     "x = 4^(log₄x) (b^(log_b x) = x)", en=("solucion", r"$x = 4^{\log_4 x}$"))
V.ok(cero(lb(4**lb(x, 4), 2) - lb(x, 4) * lb(4, 2))
     and cero(lb(x, 4) * lb(4, 2) - 2 * lb(x, 4)) and cero(lb(x, 2) - 2 * lb(x, 4)),
     "se toma log₂ en ambos miembros de x = 4^(log₄x): log₂x = log₂4^(log₄x) = log₄x · log₂4 = 2 log₄x",
     en=("solucion", r"\M{\log_2 x = \log_2 4^{\log_4 x} = \log_4 x \cdot \log_2 4 = 2\log_4 x}"))
V.ok(cero(lb(x, 2) - 2 * lb(x, 4)) and sp.simplify(4**lb(x, 4) - x) == 0,
     "Estrategia y Lo que te llevas: x = 4^(log₄x) y log₂x = 2 log₄x")
V.ok(cero(lb(x, 4) - R(1, 2) * lb(x, 2)) and sp.log(4, 2) == 2,
     "despejar: log₄x = ½ log₂x", en=("solucion", r"\M{\log_4 x = \dfrac{1}{2}\log_2 x}"))
_sol = (Path(__file__).parent / "solucion.tex").read_text(encoding="utf-8")
_resp = (Path(__file__).parent / "respuestas.tex").read_text(encoding="utf-8")
_estr = _sol.split(r"\begin{Estrategia}")[1].split(r"\end{Estrategia}")[0]
_antes_disc = _sol.split(r"\begin{Discusion}")[0]
V.ok("cambio de base" not in _antes_disc and r"{\log_2 4}" not in _antes_disc and "LOG.BASE" not in _sol
     and "cambio de base" not in _resp and r"{\log_3 9}" not in _resp and r"{\log_2 4}" not in _resp
     and r"\dfrac{\log_" not in _resp and "LOG.BASE" not in _resp
     and "VerHerramienta{LOG.PROP}" in _estr and "x = 4^{\\log_4 x}" in _estr,
     "Estrategia, Solución y Respuestas: la base común se justifica con LOG.PROP (b^(log_b u) = u y potencias de la base), "
     "sin la fórmula general del cambio de base, que es LOG.BASE (semana 3)")
V.ok(cero(f - g.subs(t, lb(x, 2))), "f(x) = t² + t/2 + 1 con t = log₂x",
     en=("solucion", "\\M{f(x) = t^2 + \\dfrac{t}{2} + 1}"))
V.ok(cero(lb(2**t, 2) - t) and sp.simplify(sp.exp(sp.log(2) * lb(x, 2)) - x) == 0 and all(
    cero(lb(sp.Integer(2)**tv, 2) - tv) for tv in (R(-1, 4), -3, 5)),
     "t = log₂x recorre todo ℝ: log₂(2^t) = t para todo t real, con 2^t > 0",
     en=("solucion", "Sea $t = \\log_2 x$"))
V.ok(sp.expand((t + R(1, 4))**2 - R(1, 16) + 1 - g) == 0 and sp.expand(t**2 + t / 2 + R(1, 16) - (t + R(1, 4))**2) == 0,
     "t² + t/2 + 1 = (t + 1/4)² − 1/16 + 1 (completar el cuadrado, b = 1/2)",
     en=("solucion", "\\Ini[Completar el cuadrado:]{t^2 + \\dfrac{t}{2} + 1}"))
V.ok(sp.expand((t + R(1, 4))**2 + R(15, 16) - g) == 0 and -R(1, 16) + 1 == R(15, 16),
     "(t + 1/4)² − 1/16 + 1 = (t + 1/4)² + 15/16", en=("solucion", "\\Sig{= \\left(t + \\dfrac{1}{4}\\right)^2 + \\dfrac{15}{16}}"))
m, t0 = minimo_real(g)
V.ok(m == R(15, 16) and t0 == R(-1, 4) and g.subs(t, t0) == R(15, 16),
     "mínimo de g(t) = t² + t/2 + 1 sobre ℝ: 15/16, en t = −1/4", en=("solucion", "Como $\\left(t + \\frac{1}{4}\\right)^2 \\ge 0$"))
V.clave([m])
x0 = 2**R(-1, 4)
V.ok(x0 > 0 and cero(lb(x0, 2) + R(1, 4)) and cero(f.subs(x, x0) - R(15, 16)),
     "x = 2^(−1/4) > 0, log₂x = −1/4 y f(x) = 15/16", en=("solucion", "El valor $t = -\\frac{1}{4}$ se alcanza"))
V.ok(R(1, 16) - R(1, 8) + 1 == R(15, 16) and cero(f.subs(x, x0) - R(15, 16)),
     "comprobación: f(2^(−1/4)) = 1/16 − 1/8 + 1 = 15/16", en=("solucion", "Comprobación: $f\\left(2^{-1/4}\\right)"))

# Mínimo global por derivada en x (independiente del cambio de variable)
fp = sp.simplify(sp.diff(f, x))
V.ok(sp.solve(sp.Eq(fp, 0), x) == [x0] and fp.subs(x, R(1, 2)) < 0 and fp.subs(x, 1) > 0
     and sp.limit(f, x, 0, "+") == sp.oo and sp.limit(f, x, sp.oo) == sp.oo,
     "f′(x) = 0 solo en x = 2^(−1/4), f′ < 0 a la izquierda, f′ > 0 a la derecha, f → ∞ en 0⁺ y en ∞: 15/16 es el mínimo global")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: p (log₂x)² + c log₄x + d, con p ≠ 0 (el problema es p = c = d = 1)
(aa,) = V.simbolos("a", positive=True)
kk, pp = V.simbolos("k p", nonzero=True)


def lg(arg, base):
    """log_base(arg) con base simbólica positiva."""
    return sp.log(arg) / sp.log(base)


gen_f = pp * lb(x, 2)**2 + c * lb(x, 4) + d
gen_g = pp * t**2 + c / 2 * t + d
V.ok(cero(gen_f - gen_g.subs(t, lb(x, 2))),
     "p (log₂x)² + c log₄x + d = p t² + (c/2) t + d con t = log₂x (log₄x = t/2)",
     en=("solucion", r"\Ini[Con $t = \log_2 x$:]{f}{= pt^2 + \dfrac{c}{2}\,t + d}"))
V.ok(sp.simplify(pp * (t + c / (4 * pp))**2 + d - c**2 / (16 * pp) - gen_g) == 0
     and sp.simplify(pp * (t + (c / 2) / (2 * pp))**2 - (c / 2)**2 / (4 * pp) - (pp * t**2 + (c / 2) * t)) == 0,
     "p t² + (c/2) t + d = p (t + c/(4p))² + d − c²/(16p) (completar el cuadrado con b = c/2)",
     en=("solucion", r"\SigA{= p\left(t + \dfrac{c}{4p}\right)^2 + d - \dfrac{c^2}{16p}}"))
gen_t0 = sp.solve(sp.diff(gen_g, t), t)[0]
gen_v = sp.simplify(gen_g.subs(t, gen_t0))
V.ok(sp.simplify(gen_t0 + c / (4 * pp)) == 0 and sp.simplify(gen_v - (d - c**2 / (16 * pp))) == 0
     and sp.simplify(sp.diff(gen_g, t, 2) - 2 * pp) == 0
     and cero(lb(2**(-c / (4 * pp)), 2) + c / (4 * pp)),
     "valor extremo d − c²/(16p) en t = −c/(4p), x = 2^(−c/(4p)); g″ = 2p: mínimo si p > 0 y máximo si p < 0",
     en=("solucion", r"Valor extremo $d - \dfrac{c^2}{16p}$, en $x = 2^{-c/(4p)}$"))
gen_caso = {pp: 1, c: 1, d: 1}
V.ok(sp.simplify(gen_v.subs(gen_caso)) == R(15, 16) and gen_t0.subs(gen_caso) == R(-1, 4)
     and cero(gen_f.subs(gen_caso) - f) and 1 - R(1, 16) == R(15, 16),
     "caso p = c = d = 1: 1 − 1/16 = 15/16, en x = 2^(−1/4) (el problema)",
     en=("solucion", r"Con $p = c = d = 1$"))
V.ok(abs(float(x0) - 0.84) < 0.005, "2^(−1/4) ≈ 0.84")
# Hipótesis p ≠ 0: con p = 0 la función es lineal en t, que recorre ℝ, y no tiene mínimo ni máximo
V.ok(gen_g.subs(pp, 0) == c / 2 * t + d and sp.limit((c / 2 * t + d).subs(c, 1), t, sp.oo) == sp.oo
     and sp.limit((c / 2 * t + d).subs(c, 1), t, -sp.oo) == -sp.oo,
     "contraejemplo de la hipótesis p ≠ 0: con p = 0 y c ≠ 0, f = (c/2)t + d no está acotada (sin extremo)")
for pv, cv, dv in ((1, 1, 1), (2, 3, 2), (1, -2, 5), (4, 4, 0), (-1, 2, 7), (-3, -6, 1)):
    fx = lambda xv, pv=pv, cv=cv, dv=dv: pv * lb(xv, 2)**2 + cv * lb(xv, 4) + dv
    xx = sp.Integer(2)**(-R(cv, 4 * pv))
    ext = sp.simplify(fx(xx))
    cerca = all((fx(xx * sp.Rational(r)) - ext).evalf() * (1 if pv > 0 else -1) >= -1e-12 for r in (R(1, 2), R(9, 10), R(11, 10), 2, 5))
    V.ok(sp.simplify(ext - (dv - R(cv**2, 16 * pv))) == 0 and cerca,
         f"fórmula d − c²/(16p) con p = {pv}, c = {cv}, d = {dv}: {'mínimo' if pv > 0 else 'máximo'} en x = 2^(−c/(4p))")

# Regla 1 de «Lo que te llevas»: log_{a^k} x = (1/k) log_a x con a > 0, a ≠ 1, k ≠ 0, x > 0
V.ok(cero(lg(x, aa**kk) - lg(x, aa) / kk) and sp.simplify((aa**kk)**lg(x, aa**kk) - x) == 0
     and all(cero(lb(x, 2**kv) - lb(x, 2) / kv) for kv in (2, 3, -1, R(1, 2))),
     "regla 1: log_{a^k} x = (1/k) log_a x (de x = (a^k)^(log_{a^k} x), tomando log_a); con a = 2, k = 2: log₄x = ½ log₂x")
V.ok(sp.Integer(2)**0 == 1 and sp.log(sp.Integer(2)**0) == 0 and sp.log(x) / sp.log(sp.Integer(2)**0) == sp.zoo * sp.log(x),
     "contraejemplo de k ≠ 0: con k = 0 la «base» a^k = 1 anula log a^k = 0 y log_{a^k} x no existe; la regla 1 exige k ≠ 0")

# 2.2 La matemática detrás
V.ok(lb(1, 2) == 0 and cero(lb(8, 2) - 3) and cero(lb(2, 2) - 1), "1 ≤ x ≤ 8 ⇔ 0 ≤ t ≤ 3 (log₂ creciente, log₂1 = 0, log₂8 = 3)",
     en=("solucion", r"$1 \le x \le 8$ equivale a $0 \le t \le 3$"))
V.ok(sp.solve(sp.diff(g, t), t) == [R(-1, 4)] and R(-1, 4) < 0 and sp.diff(g, t).subs(t, 0) > 0
     and all(sp.diff(g, t).subs(t, tv) > 0 for tv in (R(1, 2), 1, 2, 3)),
     "vértice t = −1/4 fuera de [0, 3] y g creciente allí", en=("solucion", "El vértice $t = -\\frac{1}{4}$ queda fuera"))
V.ok(g.subs(t, 0) == 1 and g.subs(t, 3) == R(23, 2) and 9 + R(3, 2) + 1 == R(23, 2)
     and cero(f.subs(x, 1) - 1) and cero(f.subs(x, 8) - R(23, 2)),
     "en [1, 8]: mínimo g(0) = 1 en x = 1; máximo g(3) = 23/2 en x = 8", en=("solucion", "mínimo $g(0) = 1$"))
V.ok(R(1) != R(15, 16), "con x en [1, 8] el mínimo (1) no es 15/16")

# 2.2 bis. Remisiones de «La matemática detrás» (transferencia), contrastadas con las claves oficiales
rc = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
_cl = lambda i: rc[i]["clave"].replace(" ", "")
(s_,) = V.simbolos("s_")
f13 = (2 + s_) * (5 - s_)  # B2013-1-1 con t = sin x
V.ok(r"(2 + \sin x)(5 - \sin x)" in rc["B2013-1-1"]["enunciado"].replace(r"\(", "").replace(r"\)", "")
     and sp.expand(f13 - (-s_**2 + 3 * s_ + 10)) == 0 and sp.solve(sp.diff(f13, s_), s_) == [R(3, 2)] and R(3, 2) > 1
     and min(f13.subs(s_, -1), f13.subs(s_, 1)) == 6 == int(_cl("B2013-1-1")),
     "cita B2013-1-1: con t = sin x ∈ [−1, 1] el vértice t = 3/2 queda fuera del intervalo (clave oficial 6, en un extremo)")
(X_,) = V.simbolos("X_", positive=True)
(x_,) = V.simbolos("x_")
y14 = 8**x_ - 9 * 4**x_ + 15 * 2**x_
V.ok(r"8^x - 9 \cdot 4^x + 15 \cdot 2^x" in rc["B2014-3"]["enunciado"]
     and sp.simplify(sp.powsimp(sp.expand(y14.subs(x_, sp.log(X_, 2)), force=True), force=True) - (X_**3 - 9 * X_**2 + 15 * X_)) == 0
     and 2**0 == 1 and sp.simplify(2**lb(7, 2) - 7) == 0 and r"\log_27" in _cl("B2014-3"),
     "cita B2014-3: X = 2^x solo toma valores positivos y, con 0 ≤ x ≤ log₂7, recorre [1, 7] (enunciado y clave oficiales)")
al, be, tt_ = V.simbolos("al be tt_")
disc15 = sp.expand(sp.discriminant(sp.expand((tt_ + al) * (tt_ + be) + 1), tt_))
V.ok(sp.expand(disc15 - ((al - be)**2 - 4)) == 0 and "100" in _cl("B2015-1-1") and r"\dfrac{1}{100}" in _cl("B2015-1-1")
     and r"\log_{10}(ax)\log_{10}(bx)+1=0" in rc["B2015-1-1"]["enunciado"].replace(r"\(", "").replace(r"\)", "").replace(" ", ""),
     "cita B2015-1-1: con t = log₁₀x, que recorre ℝ, la ecuación es (t + α)(t + β) + 1 = 0 y tiene solución si y solo si el discriminante (α − β)² − 4 ≥ 0")
V.ok(cero(lb(6, 3) - lb(x, 9) - R(1, 2) - (lb(6, 3) - lb(x, 3) / 2 - R(1, 2)))
     and sp.solve(sp.Eq(lb(6, 3) - lb(x, 3) / 2, R(1, 2)), x) == [12] and 9 == 3**2 and int(_cl("B2016-1-1")) == 12,
     "cita B2016-1-1: log₉x = ½ log₃x (9 = 3²); la ecuación da x = 12 (clave oficial)")

# 2.3 Método directo y método general
(bb,) = V.simbolos("bb")
V.ok(minimo_real(t**2 + bb * t + 1)[0] == 1 - bb**2 / 4 and 1 - (R(1, 2)**2) / 4 == R(15, 16)
     and (d - c**2 / 16).subs({c: 1, d: 1}) == R(15, 16),
     "directo: el mínimo de t² + bt + 1 es 1 − b²/4; con b = 1/2, 1 − (1/2)²/4 = 15/16 (= d − c²/16 con c = d = 1)",
     en=("solucion", "\\min f = 1 - \\dfrac{(1/2)^2}{4}"))
# Notación (ESTANDAR §11): en la Generalización c es el coeficiente de log₄x y b = c/2 el
# coeficiente lineal en t; el Método directo no puede usar c con otro significado.
_dir = _sol.split(r"\begin{MetodoDirecto}")[1].split(r"\end{MetodoDirecto}")[0]
V.ok("$c" not in _dir and "c -" not in _dir and r"$b = \frac{1}{2}$" in _dir and "bt + 1" in _dir,
     "notación: el Método directo no usa la letra c; b es el coeficiente lineal en t, como en la Solución y la Generalización")
V.ok(r"$t$ recorre $\mathbb{R}$, pues $x > 0$ es libre" in _dir and r"mínimo en $\mathbb{R}$ de $t^2 + bt + 1$" in _dir,
     "Método directo: el recuadro enuncia la hipótesis de la fórmula del vértice (t recorre ℝ porque x > 0 es libre)")
V.ok(cero(f - g.subs(t, lb(x, 2))), "directo: f = t² + t/2 + 1 con t = log₂x",
     en=("solucion", "\\M{t = \\log_2 x:\\quad f = t^2 + \\dfrac{t}{2} + 1}"))
V.ok(cero(sp.diff(lb(x, 2), x) - 1 / (x * sp.log(2))), "(log₂x)′ = 1/(x ln 2)",
     en=("solucion", r"\M{f'(x) = \dfrac{1}{x\ln 2}"))
V.ok(cero(sp.diff(f, x) - (2 * lb(x, 2) / (x * sp.log(2)) + 1 / (2 * x * sp.log(2)))),
     "f′(x) = 2 log₂x · 1/(x ln 2) + 1/(2x ln 2) (regla de la cadena)", en=("solucion", r"\M{f'(x) = \dfrac{1}{x\ln 2}"))
V.ok(cero(sp.diff(f, x) - (2 * lb(x, 2) + R(1, 2)) / (x * sp.log(2))),
     "f′(x) = (1/(x ln 2))(2 log₂x + 1/2) (factor común)", en=("solucion", r"\M{f'(x) = \dfrac{1}{x\ln 2}"))
V.ok(sp.solve(sp.Eq(2 * lb(x, 2) + R(1, 2), 0), x) == [x0] and (1 / (x * sp.log(2))).subs(x, 3) > 0,
     "f′(x) = 0 ⇔ log₂x = −1/4, con 1/(x ln 2) > 0", en=("solucion", "La derivada se anula"))
V.ok(R(1, 16) - R(1, 8) + 1 == R(15, 16) and cero(f.subs(x, x0) - R(15, 16)) and cero(lb(x0, 2) + R(1, 4)),
     "método general: el valor mínimo f(2^(−1/4)) = 1/16 − 1/8 + 1 = 15/16, igual que el del método directo",
     en=("solucion", "La derivada se anula"))
V.ok(all((2 * lb(sp.Rational(xv), 2) + R(1, 2)).evalf() < 0 for xv in (R(1, 2), R(1, 4), R(3, 4)))
     and all((2 * lb(sp.Rational(xv), 2) + R(1, 2)).evalf() > 0 for xv in (1, 2, 5)),
     "signo de f′: negativa si log₂x < −1/4 (x < 2^(−1/4) ≈ 0.84), positiva si log₂x > −1/4")

# =============================================================================================
# 3. Trampa
# =============================================================================================
err = t**2 + 2 * t + 1
V.ok(sp.expand(err - (t + 1)**2) == 0 and minimo_real(err) == (0, -1),
     "Trampa: con log₄x = 2 log₂x, f = t² + 2t + 1 = (t + 1)² y su mínimo es 0, en t = −1")
V.ok(cero(lb(4**lb(x, 4), 2) - 2 * lb(x, 4))
     and all(cero(lb(xv, 4) - lb(xv, 2) / 2) for xv in (R(1, 8), R(1, 2), R(3, 4), 1, 4, 10)),
     "Trampa: log₂ 4^(log₄x) = 2 log₄x, de modo que log₄x = ½ log₂x para todo x > 0 (también con 0 < x < 1)",
     en=("solucion", r"\log_2 x = \log_2 4^{\log_4 x} = 2\log_4 x"))
# «Con una base mayor, el logaritmo es menor» solo vale para x > 1.
V.ok(cero(lb(R(1, 2), 4) + R(1, 2)) and float(lb(R(1, 2), 4)) > float(lb(R(1, 2), 2))
     and float(lb(4, 4)) < float(lb(4, 2)),
     "con 0 < x < 1 el logaritmo de base mayor es mayor (log₄½ = −½ > −1 = log₂½); con x > 1, menor")
_trampa = _sol.split(r"\begin{Trampa}")[1].split(r"\end{Trampa}")[0]
V.ok("base mayor" not in _trampa and "para todo $x > 0$" in _trampa,
     "la Trampa no compara tamaños de logaritmos de distinta base; afirma la relación para todo x > 0")
V.ok(cero(f.subs(x, 4) - 6) and 2**2 + 1 + 1 == 6 and 4 + 4 + 1 == 9 and 6 != 9,
     "Trampa: f(4) = 2² + 1 + 1 = 6; con la relación errónea, 4 + 4 + 1 = 9")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
# Gemela: (log₃x)² + 3 log₉x + 2 → 23/16
fg = lb(x, 3)**2 + 3 * lb(x, 9) + 2
gg = t**2 + R(3, 2) * t + 2
mg, tg = minimo_real(gg)
V.ok(cero(fg - gg.subs(t, lb(x, 3))) and sp.simplify(9**lb(x, 9) - x) == 0
     and sp.simplify(3**(2 * lb(x, 9)) - x) == 0 and cero(lb(x, 3) - 2 * lb(x, 9))
     and cero(lb(x, 9) - lb(x, 3) / 2),
     "gemela: x = 9^(log₉x) = 3^(2 log₉x) ⇒ log₃x = 2 log₉x ⇒ log₉x = ½ log₃x",
     en=("respuestas", r"$x = 9^{\log_9 x} = 3^{2\log_9 x}$"))
V.ok(cero(fg - gg.subs(t, lb(x, 3))), "gemela: f = t² + (3/2) t + 2", en=("respuestas", "\\M{t = \\log_3 x:\\quad f"))
V.ok(sp.expand((t + R(3, 4))**2 - R(9, 16) + 2 - gg) == 0 and R(3, 2)**2 / 4 == R(9, 16),
     "gemela: t² + (3/2) t + 2 = (t + 3/4)² − 9/16 + 2", en=("respuestas", "\\Ini[Completar el cuadrado:]{t^2 + \\dfrac{3}{2}"))
V.ok(sp.expand((t + R(3, 4))**2 + R(23, 16) - gg) == 0 and -R(9, 16) + 2 == R(23, 16),
     "gemela: = (t + 3/4)² + 23/16", en=("respuestas", "\\Sig{= \\left(t + \\dfrac{3}{4}\\right)^2 + \\dfrac{23}{16}}"))
V.ok(mg == R(23, 16) and tg == R(-3, 4) and cero(fg.subs(x, 3**R(-3, 4)) - R(23, 16)),
     "gemela: mínimo 23/16, en t = −3/4, x = 3^(−3/4)", en=("respuestas", "Mínimo $\\frac{23}{16}$"))
V.ok(R(9, 16) - R(9, 8) + 2 == R(23, 16), "gemela, comprobación: 9/16 − 9/8 + 2 = 23/16", en=("respuestas", "Comprobación: $\\frac{9}{16}"))
V.ok(mg != R(15, 16) and mg not in (1, 2), "gemela: 23/16 no coincide con ningún oficial del subtema (1, 2, 2, 15/16)")
err_g = t**2 + 6 * t + 2
V.ok(sp.expand((t + 3)**2 - 7 - err_g) == 0 and minimo_real(err_g)[0] == -7,
     "gemela, «Si se obtuvo −7»: con log₉x = 2 log₃x sale t² + 6t + 2 = (t + 3)² − 7")
V.exento("respuestas", "Mínimo $\\frac{23}{16}$", "cubierto por la comprobación explícita anterior") if False else None

# Variación: f = (log₂x)² − 6 log₄x + 3 en 1 ≤ x ≤ 4 → g(t) = t² − 3t + 3 en t ∈ [0, 2]; el vértice queda dentro
# (cubre «vértice dentro y comparar los dos extremos para el máximo»)
fv = lb(x, 2)**2 - 6 * lb(x, 4) + 3
gv = t**2 - 3 * t + 3
V.ok(cero(fv - gv.subs(t, lb(x, 2))), "variación: f = t² − 3t + 3 con t = log₂x (6 log₄x = 3t)",
     en=("respuestas", r"\M{f = t^2 - 3t + 3}"))
V.ok(lb(1, 2) == 0 and cero(lb(4, 2) - 2), "variación: 1 ≤ x ≤ 4 ⇔ 0 ≤ t ≤ 2 (log₂ creciente, log₂1 = 0, log₂4 = 2)",
     en=("respuestas", r"$1 \le x \le 4$ equivale a"))
V.ok(sp.expand((t - R(3, 2))**2 + R(3, 4) - gv) == 0 and -R(9, 4) + 3 == R(3, 4),
     "variación: g(t) = (t − 3/2)² + 3/4", en=("respuestas", r"\M{g(t) = \left(t - \dfrac{3}{2}\right)^2 + \dfrac{3}{4}}"))
V.ok(minimo_real(gv) == (R(3, 4), R(3, 2)) and 0 < R(3, 2) < 2,
     "variación: vértice t = 3/2 dentro de [0, 2]", en=("respuestas", r"$0 < \frac{3}{2} < 2$"))
V.ok(gv.subs(t, R(3, 2)) == R(3, 4) and cero(lb(2**R(3, 2), 2) - R(3, 2)) and sp.sqrt(8) == 2 * sp.sqrt(2) == 2**R(3, 2)
     and cero(fv.subs(x, 2 * sp.sqrt(2)) - R(3, 4)),
     "variación: mínimo g(3/2) = 3/4, en x = 2^(3/2) = 2√2",
     en=("respuestas", r"Mínimo: $g\left(\frac{3}{2}\right) = \frac{3}{4}$"))
V.ok(gv.subs(t, 0) == 3 and gv.subs(t, 2) == 1 and 4 - 6 + 3 == 1 and 3 > 1 and cero(fv.subs(x, 1) - 3),
     "variación: extremos g(0) = 3 y g(2) = 4 − 6 + 3 = 1; el máximo es g(0) = 3, en x = 1 (3 > 1)",
     en=("respuestas", r"Máximo: $g(0) = 3$"))
xs = [1 + R(3 * k, 3000) for k in range(0, 3001)]  # rejilla fina de [1, 4]
vals = [float(fv.subs(x, xv)) for xv in xs]
V.ok(abs(min(vals) - 0.75) < 1e-5 and abs(max(vals) - 3) < 1e-12 and vals[0] == max(vals),
     "variación: en una rejilla fina de [1, 4] el mínimo es 3/4 y el máximo 3, alcanzado en x = 1")
V.ok(gv.subs(t, 2) == 1 and R(3, 4) < 1 and R(3, 2) in sp.Interval(0, 2),
     "variación, «Si se obtuvo mínimo 1»: comparando solo los extremos sale min(3, 1) = 1; el vértice, dentro, da 3/4 < 1")
V.ok(all(v not in (1, 2, R(15, 16)) for v in (3, R(3, 4))), "variación: 3 y 3/4 no coinciden con la clave de ningún oficial del subtema")

# Transferencia: y = log₂(8x) · log₄(x/2) → mínimo −2 en x = 1/2
yt = lb(8 * x, 2) * lb(x / 2, 4)
gt = (t + 3) * (t - 1) / 2
V.ok(cero(lb(8 * x, 2) - (3 + lb(x, 2))), "transferencia: log₂(8x) = 3 + t", en=("respuestas", "\\log_2 (8x) = \\log_2 8 + \\log_2 x = 3 + t"))
V.ok(sp.simplify(4**lb(x / 2, 4) - x / 2) == 0 and sp.simplify(2**(2 * lb(x / 2, 4)) - x / 2) == 0
     and cero(lb(x / 2, 2) - 2 * lb(x / 2, 4)),
     "transferencia: x/2 = 4^(log₄(x/2)) = 2^(2 log₄(x/2)) ⇒ log₂(x/2) = 2 log₄(x/2)",
     en=("respuestas", r"\dfrac{x}{2} = 4^{\log_4 (x/2)} = 2^{2\log_4 (x/2)}"))
V.ok(cero(lb(x / 2, 4) - (lb(x, 2) - 1) / 2), "transferencia: log₄(x/2) = ½ log₂(x/2) = (t − 1)/2",
     en=("respuestas", "\\log_4 \\dfrac{x}{2} = \\dfrac{1}{2}\\log_2 \\dfrac{x}{2}"))
V.ok(cero(yt - gt.subs(t, lb(x, 2))) and sp.expand(gt - (t**2 + 2 * t - 3) / 2) == 0 and sp.expand((t + 3) * (t - 1) - (t**2 + 2 * t - 3)) == 0,
     "transferencia: y = (t + 3)(t − 1)/2 = (t² + 2t − 3)/2", en=("respuestas", "\\M{y = (t + 3) \\cdot \\dfrac{t - 1}{2}"))
V.ok(sp.expand(((t + 1)**2 - 4) / 2 - gt) == 0 and sp.expand((t + 1)**2 - 4 - (t**2 + 2 * t - 3)) == 0,
     "transferencia: (t² + 2t − 3)/2 = ((t + 1)² − 4)/2 = (t + 1)²/2 − 2", en=("respuestas", "\\SigA{= \\dfrac{(t + 1)^2 - 4}{2}"))
V.ok(minimo_real(sp.expand(gt)) == (-2, -1), "transferencia: mínimo −2, en t = −1", en=("respuestas", "Mínimo $-2$, en $t = -1$"))
V.ok(R(1, 2**1) == R(1, 2) and abs(float(yt.subs(x, R(1, 2))) + 2) < 1e-12, "transferencia: x = 2^(−1) = 1/2 y y(1/2) = −2", en=("respuestas", "$x = 2^{-1} = \\dfrac{1}{2}$"))
V.ok(cero(lb(4, 2) - 2) and cero(lb(R(1, 4), 4) + 1) and 8 * R(1, 2) == 4 and R(1, 2) / 2 == R(1, 4)
     and cero(yt.subs(x, R(1, 2)) - lb(4, 2) * lb(R(1, 4), 4)) and 2 * (-1) == -2,
     "transferencia, comprobación: log₂4 · log₄(1/4) = 2 · (−1) = −2", en=("respuestas", "Comprobación: $\\log_2 4"))
rej = [sp.Rational(k, 16) for k in range(1, 200)]
V.ok(min(yt.subs(x, xv).evalf() for xv in rej) >= -2 and abs(min(yt.subs(x, xv).evalf() for xv in rej) + 2) < 1e-9
     and sp.solve(sp.diff(yt, x), x) == [R(1, 2)],
     "transferencia: en una rejilla de x > 0 el mínimo es −2 y la derivada solo se anula en x = 1/2")
V.ok(-2 not in (1, 2, R(15, 16)), "transferencia: −2 no coincide con la clave de ningún oficial del subtema")
V.ok(R(1, 2) > 0 and -1 < 0, "transferencia, «Si se obtuvo x = −1»: −1 es el valor de t; x = 2^t = 1/2 > 0")

# =============================================================================================
# 5. Ninguna práctica da la respuesta de un oficial (ESTANDAR §4.5), contra los 125 oficiales
# =============================================================================================
def _norm(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i: tuple(_norm(tk) for tk in r["clave"].split("|")) for i, r in rc.items()}
# (valores extremos que pide cada práctica, todas sus respuestas incluidos los puntos x donde se alcanzan)
_practicas = {
    "gemela": ({r"\frac{23}{16}"}, {r"\frac{23}{16}"}),
    "variación": ({r"\frac{3}{4}", "3"}, {r"\frac{3}{4}", r"2\sqrt{2}", "3", "1"}),
    "transferencia": ({"-2"}, {"-2", r"\frac{1}{2}"}),
}
_sub = rc["B2006-1-3"]["subtema_cod"]
for _nombre, (_valores_p, _resp_p) in _practicas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp_p]
    # Una clave oficial completa contenida en las respuestas de la práctica sería dar su respuesta si tiene
    # más de una casilla (con una sola casilla, un valor pequeño coincide por azar entre problemas distintos).
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp_p]
    _mismo_subtema = [i for i, r in rc.items() if r["subtema_cod"] == _sub and i != "B2006-1-3"
                      and set(_claves[i]) & _valores_p]
    V.ok(not _iguales and not _contenidas and not _mismo_subtema,
         f"práctica {_nombre}: ninguna clave completa de los {len(_claves)} oficiales coincide con sus respuestas "
         f"y ningún oficial de su sub-tema comparte su valor extremo (§4.5)")

# =============================================================================================
# 5. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

pp_, qq_, tt_ = (sp.Symbol(n_, real=True) for n_ in ("pp_", "qq_", "tt_"))


def num(expr, dps=40):
    return sp.N(expr, dps)


# ---- Combinada (d): (log₂ x)² − 5 log₂ x + 3 = 0, producto y suma de cuadrados de logaritmos de las raíces ----
ec_t = tt_**2 - 5 * tt_ + 3
r1, r2 = sorted(sp.solve(ec_t, tt_), key=lambda v: -float(v))
V.ok(cero(lb(x, 2)**2 - 5 * lb(x, 2) + 3 - ec_t.subs(tt_, lb(x, 2))),
     "combinada: con t = log₂ x la ecuación es t² − 5t + 3 = 0",
     en=("respuestas:combinada", r"\M{t = \log_2 x:\quad t^2 - 5t + 3 = 0}"))
V.ok(sp.discriminant(ec_t, tt_) == 13 > 0 and 5**2 - 4 * 3 == 13 and not sp.sqrt(13).is_rational and r1 != r2
     and all(sp.im(num(rv)) == 0 for rv in (r1, r2)) and all(num(2**rv) > 0 for rv in (r1, r2)),
     "combinada: D = 25 − 12 = 13 > 0: dos raíces reales distintas en t, cada una con un x = 2^t > 0 (dos soluciones en x)",
     en=("respuestas:combinada", r"\M{D = 5^2 - 4 \cdot 3 = 13 > 0}"))
V.ok(sp.simplify(r1 + r2 - 5) == 0 and sp.simplify(r1 * r2 - 3) == 0
     and sp.expand((tt_ - r1) * (tt_ - r2) - ec_t) == 0,
     "combinada: t₁ + t₂ = 5 y t₁t₂ = 3 (Vieta, y comprobación con las raíces explícitas (5 ± √13)/2)",
     en=("respuestas:combinada", r"\M{t_1 + t_2 = 5}"))
x1c, x2c = 2**r1, 2**r2
V.ok(sp.simplify(sp.expand_log(lb(x1c * x2c, 2), force=True) - (r1 + r2)) == 0 and abs(num(lb(x1c, 2)) - num(r1)) < sp.Float("1e-30"),
     "combinada (1): log₂(x₁x₂) = log₂ x₁ + log₂ x₂ = t₁ + t₂ = 5",
     en=("respuestas:combinada", r"\M{\log_2 (x_1 x_2) = \log_2 x_1 + \log_2 x_2 = t_1 + t_2 = 5}"))
V.ok(sp.simplify(x1c * x2c - 32) == 0 and sp.solve(sp.Eq(lb(sp.Symbol("w_", positive=True), 2), 5), sp.Symbol("w_", positive=True)) == [32]
     and all(abs(num(lb(xv, 2)**2 - 5 * lb(xv, 2) + 3)) < sp.Float("1e-30") for xv in (x1c, x2c)),
     "combinada (1): x₁x₂ = 2⁵ = 32, con x₁ = 2^t₁ y x₂ = 2^t₂ soluciones de la ecuación original",
     en=("respuestas:combinada", r"\M{x_1 x_2 = 2^5 = 32}"))
# El inciso (2) usa el logaritmo (x = 2^t y potencia de una potencia, LOG.PROP) con el producto de Vieta;
# sin cambio de base, que es LOG.BASE (semana 3).
V.ok(all(cero(2**lb(xv, 2) - xv) for xv in (x1c, x2c)) and cero(lb(x1c, 2) - r1) and cero(lb(x2c, 2) - r2),
     "combinada (2): x₁ = 2^t₁ y x₂ = 2^t₂ (definición de logaritmo)",
     en=("respuestas:combinada", r"(2) \M{x_1 = 2^{t_1}}"))
V.ok(cero(x1c**lb(x2c, 2) - 2**(r1 * r2)) and cero(x2c**lb(x1c, 2) - 2**(r1 * r2))
     and sp.simplify(sp.powsimp((2**tt_)**sp.Symbol("s_", real=True), force=True) - 2**(tt_ * sp.Symbol("s_", real=True))) == 0,
     "combinada (2): x₁^(log₂ x₂) = (2^t₁)^t₂ = 2^(t₁t₂) y x₂^(log₂ x₁) = (2^t₂)^t₁ = 2^(t₁t₂) (base 2 > 0; con las raíces explícitas)",
     en=[("respuestas:combinada", r"\M{x_1^{\log_2 x_2} = \bigl(2^{t_1}\bigr)^{t_2} = 2^{t_1 t_2}}"),
         ("respuestas:combinada", r"\M{x_2^{\log_2 x_1} = \bigl(2^{t_2}\bigr)^{t_1} = 2^{t_1 t_2}}")])
V.ok(sp.simplify(r1 * r2 - 3) == 0 and 2 * 2**3 == 16 and cero(x1c**lb(x2c, 2) + x2c**lb(x1c, 2) - 16),
     "combinada (2): la suma es 2·2^(t₁t₂) = 2·2³ = 16 (t₁t₂ = 3; comprobado con los x explícitos, 40 cifras)",
     en=("respuestas:combinada", r"\M{x_1^{\log_2 x_2} + x_2^{\log_2 x_1} = 2 \cdot 2^{t_1 t_2}"))
V.ok(sp.sqrt(13) > 3 and r1 == (5 + sp.sqrt(13)) / 2 and r2 == (5 - sp.sqrt(13)) / 2
     and abs(float(r1) - 4.303) < 5e-4 and abs(float(r2) - 0.697) < 5e-4,
     "combinada: las raíces son t = (5 ± √13)/2, es decir, t₁ ≈ 4.303 y t₂ ≈ 0.697 (en el orden de la solución)",
     en=("respuestas:combinada", r"Comprobación numérica"))
V.ok(abs(float(2**r1) - 19.74) < 5e-3 and abs(float(2**r2) - 1.621) < 5e-3 and abs(float(2**r1 * 2**r2) - 32.0) < 1e-9
     and abs(float(r2) - 0.697) < 5e-4 and abs(float(x1c**r2) - 8.00) < 5e-3 and 2**3 == 8,
     "combinada: x₁ = 2^t₁ ≈ 19.74 y x₂ = 2^t₂ ≈ 1.621, con x₁x₂ ≈ 32.0 y x₁^(log₂ x₂) ≈ 19.74^0.697 ≈ 8.00 = 2³",
     en=("respuestas:combinada", r"x_1 = 2^{t_1} \approx 19.74"))
# Usa de verdad las dos ideas: sin Vieta habría que resolver con raíces irracionales; sin las propiedades de log no hay x₁x₂
V.ok(not sp.sqrt(13).is_rational and sp.simplify(x1c * x2c - r1 * r2) != 0 and sp.simplify(r1 * r2 - 3) == 0 and sp.simplify(x1c * x2c - 32) == 0,
     "combinada, «Si se obtuvo x₁x₂ = 3»: 3 es t₁t₂; el producto de las soluciones en x es 2^(t₁+t₂) = 32")
V.ok(not clave_de_algun_oficial(32) and not clave_de_algun_oficial(16),
     "combinada: las respuestas 32 y 16 no son la clave de ningún oficial (la del oficial es 15/16)")

# ---- Inversa (e): f(x) = (log₂ x)² + p log₄ x + q ---------------------------------------------------
def f_pq(xv, pv, qv):
    return lb(xv, 2)**2 + pv * lb(xv, 4) + qv


V.ok(cero(f_pq(x, pp_, qq_) - (lb(x, 2)**2 + pp_ / 2 * lb(x, 2) + qq_)) and cero(lb(x, 4) - lb(x, 2) / 2),
     "inversa: f = t² + (p/2)t + q con t = log₂ x, porque log₄ x = t/2",
     en=("respuestas:inversa", r"\M{f = t^2 + \dfrac{p}{2}\,t + q}"))
V.ok(sp.expand(tt_**2 + pp_ / 2 * tt_ + qq_ - ((tt_ + pp_ / 4)**2 + qq_ - pp_**2 / 16)) == 0,
     "inversa: t² + (p/2)t + q = (t + p/4)² + q − p²/16",
     en=("respuestas:inversa", r"\Ini{t^2 + \dfrac{p}{2}\,t + q}"))
V.ok(sp.solve(sp.diff(tt_**2 + pp_ / 2 * tt_ + qq_, tt_), tt_) == [-pp_ / 4]
     and sp.simplify((tt_**2 + pp_ / 2 * tt_ + qq_).subs(tt_, -pp_ / 4) - (qq_ - pp_**2 / 16)) == 0 and sp.diff(tt_**2, tt_, 2) > 0,
     "inversa: el mínimo (coeficiente principal positivo) se alcanza en t₀ = −p/4 y vale q − p²/16",
     en=("respuestas:inversa", r"Mínimo \M{q - \dfrac{p^2}{16}}"))
V.ok(cero(lb(8, 2) - 3) and sp.solve(sp.Eq(-pp_ / 4, 3), pp_) == [-12],
     "inversa (1): x = 8 da t₀ = log₂ 8 = 3 y −p/4 = 3 da p = −12",
     en=("respuestas:inversa", r"(1) $x = 8$"))
sist = sp.solve([sp.Eq(-pp_ / 4, 3), sp.Eq(qq_ - pp_**2 / 16, -5)], [pp_, qq_], dict=True)
V.ok(sist == [{pp_: -12, qq_: 4}] and sp.solve(sp.Eq(qq_ - sp.Integer(144) / 16, -5), qq_) == [4] and sp.Rational((-12)**2, 16) == 9,
     "inversa (1): el vértice y el mínimo dan el sistema −p/4 = 3, q − p²/16 = −5, con solución única p = −12, q = 4",
     en=("respuestas:inversa", r"\M{q - \dfrac{(-12)^2}{16} = q - 9 = -5}"))
ff = f_pq(x, -12, 4)
V.ok(cero(f_pq(8, -12, 4) + 5) and all(num(f_pq(xv, -12, 4)) >= -5 for xv in (sp.Rational(1, 8), sp.Rational(1, 2), 1, 2, 4, 7, 8, 9, 16, 64, 1000))
     and sp.solve(sp.diff(ff, x), x) == [8] and num(sp.diff(ff, x, 2).subs(x, 8)) > 0
     and sp.limit(ff, x, 0, "+") == sp.oo and sp.limit(ff, x, sp.oo) == sp.oo,
     "inversa (1), comprobación: f(8) = 9 − 18 + 4 = −5 y es el mínimo global: derivada nula solo en x = 8, segunda derivada positiva, f → +∞ en 0⁺ y +∞",
     en=("respuestas:inversa", "Comprobación: \\M{f(8)"))
V.ok(sp.solve(sp.Eq(16 - pp_**2 / 16, 0), pp_) == [-16, 16] and 16 * 16 == 256,
     "inversa (2): q − p²/16 = 16 − p²/16 = 0 ⇔ p² = 256 ⇔ p = ±16",
     en=("respuestas:inversa", r"(2) \M{16 - \dfrac{p^2}{16} = 0}"))
V.ok(sp.Rational(-16, 4) == -4 and 2**sp.Integer(-4) == sp.Rational(1, 16) and cero(f_pq(sp.Rational(1, 16), 16, 16))
     and all(num(f_pq(xv, 16, 16)) >= 0 for xv in (sp.Rational(1, 256), sp.Rational(1, 32), sp.Rational(1, 16), sp.Rational(1, 8), 1, 16, 100)),
     "inversa (2): con p = 16, t₀ = −4, x = 2⁻⁴ = 1/16, y f(1/16) = 0 es el mínimo (f ≥ 0)",
     en=("respuestas:inversa", r"Si $p = 16$"))
V.ok(sp.Rational(16, 4) == 4 and 2**4 == 16 and cero(f_pq(16, -16, 16))
     and all(num(f_pq(xv, -16, 16)) >= 0 for xv in (sp.Rational(1, 16), 1, 4, 8, 16, 32, 256, 1000)),
     "inversa (2): con p = −16, t₀ = 4, x = 2⁴ = 16, y f(16) = 0 es el mínimo (f ≥ 0)",
     en=("respuestas:inversa", r"Si $p = -16$"))
V.ok(sp.expand((tt_ + 4)**2 - (tt_**2 + 8 * tt_ + 16)) == 0 and sp.expand((tt_ - 4)**2 - (tt_**2 - 8 * tt_ + 16)) == 0
     and sp.expand((tt_**2 + sp.Rational(16, 2) * tt_ + 16) - (tt_ + 4)**2) == 0 and sp.expand((tt_**2 - sp.Rational(16, 2) * tt_ + 16) - (tt_ - 4)**2) == 0,
     "inversa (2), comprobación: con p = ±16, f = t² ± 8t + 16 = (t ± 4)², que vale 0 en t = ∓4",
     en=("respuestas:inversa", r"Comprobación: \M{f = (t \pm 4)^2 = 0}"))
# Cuántas: (1) una sola pareja; (2) exactamente dos valores de p, uno por cada signo, y un solo x para cada uno
V.ok(len(sist) == 1 and len(sp.solve(sp.Eq(16 - pp_**2 / 16, 0), pp_)) == 2
     and sp.solve(sp.diff(f_pq(x, 16, 16), x), x) == [sp.Rational(1, 16)] and sp.solve(sp.diff(f_pq(x, -16, 16), x), x) == [16],
     "inversa: (1) tiene una sola pareja (p, q); (2) tiene dos valores de p y, para cada uno, un único x donde se alcanza el mínimo")
# «Si se obtuvo p = −6»: con (log₂ x)² + p log₂ x + q el vértice sería −p/2 = 3, es decir, p = −6; con el modelo correcto
# p = −6 da el vértice en t = 3/2
V.ok(sp.solve(sp.Eq(-pp_ / 2, 3), pp_) == [-6] and sp.Rational(6, 4) == sp.Rational(3, 2) and sp.Rational(3, 2) != 3
     and sp.solve(sp.Eq(-pp_ / 4, 3), pp_) == [-12],
     "inversa, «Si se obtuvo p = −6»: con log₄ x tomado como log₂ x el vértice sería −p/2 = 3 (p = −6); con el modelo correcto, p = −6 da t₀ = 3/2")
V.ok(not clave_de_algun_oficial(-12) and not clave_de_algun_oficial(4) and not clave_de_algun_oficial(16) and not clave_de_algun_oficial(-16)
     and not clave_de_algun_oficial(sp.Rational(1, 16)),
     "inversa: las respuestas (p = −12, q = 4; p = ±16; x = 1/16 o 16) no son la clave de ningún oficial")

V.fin()
