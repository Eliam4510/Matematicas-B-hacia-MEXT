"""Verificación de la Herramienta «Desigualdad entre las medias aritmética y geométrica» (ALG.AMGM).

La demostración tiene letras (a, b, u, v, w, Q) y desigualdades: se comprueba con las identidades
exactas que la sostienen (símbolos positivos o reales según la hipótesis de cada renglón) y con
mallas de valores para las equivalencias. También: la figura, los ejemplos de «Cuándo no sirve» y
las dos citas de «Cuándo sirve» contra la clave oficial.

Uso:  python contenido/herramientas/ALG.AMGM/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
a, b, c, u, v, w = sp.symbols("a b c u v w", positive=True)
ar, br = V.simbolos("ar br")                 # reales cualesquiera
xn = sp.Symbol("xn", negative=True)
xp = sp.Symbol("xp", positive=True)
X, = V.simbolos("X")
mitad = sp.Rational(1, 2)

# =============================================================================================
# Demostración, dos variables
# =============================================================================================
V.ok(all(sp.expand((sp.sqrt(p) - sp.sqrt(q))**2) >= 0 for p in (0, 1, 2, 5) for q in (0, 1, 3, 8))
     and sp.simplify(sp.expand((sp.sqrt(a) - sp.sqrt(b))**2) - (a + b - 2 * sp.sqrt(a * b))) == 0
     and sp.sqrt(a) * sp.sqrt(b) == sp.sqrt(a * b),
     "(√a − √b)² = a + b − 2√(ab) ≥ 0 (√a√b = √(ab) para a, b ≥ 0; cuadrado de un real, malla de 16 pares)",
     en=("herramienta", "\\Ini{\\bigl(\\sqrt{a} - \\sqrt{b}\\bigr)^2}{= a + b - 2\\sqrt{ab} \\ge 0}"))
V.ok(sp.simplify((a + b) / 2 - sp.sqrt(a * b) - (sp.sqrt(a) - sp.sqrt(b))**2 / 2) == 0,
     "a + b − 2√(ab) ≥ 0 ⇔ (a + b)/2 ≥ √(ab): la diferencia (a + b)/2 − √(ab) es (√a − √b)²/2",
     en=("herramienta", "a + b - 2\\sqrt{ab} \\ge 0 \\iff \\dfrac{a + b}{2} \\ge \\sqrt{ab}"))
V.ok(sp.solve(sp.sqrt(a) - sp.sqrt(b), a) == [b] and sp.sqrt(a)**2 == a
     and all((sp.sqrt(p) == sp.sqrt(q)) == (p == q) for p in (0, 1, 2, 4) for q in (0, 1, 2, 4)),
     "igualdad: (√a − √b)² = 0 ⇔ √a = √b ⇔ a = b",
     en=("herramienta", "Igualdad: $\\bigl(\\sqrt{a} - \\sqrt{b}\\bigr)^2 = 0"))
V.ok(sp.expand(((ar + br) / 2)**2 - ar * br - ((ar - br) / 2)**2) == 0
     and all((((p + q) / 2)**2 - p * q >= 0) and (p * q <= ((p + q) / 2)**2)
             for p in (-3, -1, 0, 2, 5) for q in (-4, -1, 0, 1, 3)),
     "forma sin raíces: ((a + b)/2)² − ab = ((a − b)/2)² ≥ 0 ⇔ ab ≤ ((a + b)/2)², para a y b reales cualesquiera (25 pares con negativos)",
     en=("herramienta", "\\left(\\dfrac{a + b}{2}\\right)^2 - ab = \\left(\\dfrac{a - b}{2}\\right)^2"))

# =============================================================================================
# Demostración, tres variables (a, b, c ≥ 0; u, v, w sus raíces cúbicas, también ≥ 0)
# =============================================================================================
Q = u**2 + v**2 + w**2 - u * v - v * w - w * u
S3 = ((u - v)**2 + (v - w)**2 + (w - u)**2)
V.ok(sp.expand(Q - S3 / 2) == 0
     and all(S3.subs({u: p, v: q, w: r_}) >= 0 for p, q, r_ in ((1, 2, 3), (0, 5, 5), (2, 2, 2), (1, 0, 4))),
     "con u = ∛a, v = ∛b, w = ∛c (≥ 0) y Q = u² + v² + w² − uv − vw − wu: Q = ½[(u − v)² + (v − w)² + (w − u)²] ≥ 0 (desarrollo exacto; suma de cuadrados reales, cuatro ternas)",
     en=[("herramienta", "Sean $u = \\sqrt[3]{a}$"), ("herramienta", "\\M{Q = \\tfrac{1}{2}")])
V.ok(sp.simplify(a + b + c - 3 * sp.cbrt(a * b * c)
                 - (sp.cbrt(a)**3 + sp.cbrt(b)**3 + sp.cbrt(c)**3 - 3 * sp.cbrt(a) * sp.cbrt(b) * sp.cbrt(c))) == 0
     and sp.cbrt(a)**3 == a and sp.cbrt(b)**3 == b and sp.cbrt(c)**3 == c
     and sp.cbrt(a) * sp.cbrt(b) * sp.cbrt(c) == sp.cbrt(a * b * c)
     and all(sp.simplify(sp.root(p, 3) * sp.root(q, 3) * sp.root(r_, 3) - sp.root(p * q * r_, 3)) == 0
             for p, q, r_ in ((1, 8, 27), (2, 4, 16), (1, 1, 1))),
     "a + b + c − 3∛(abc) = u³ + v³ + w³ − 3uvw (u³ = a, v³ = b, w³ = c; uvw = ∛a·∛b·∛c = ∛(abc), también con tres ternas numéricas)",
     en=("herramienta", "\\Ini{a + b + c - 3\\sqrt[3]{abc}}{= u^3 + v^3 + w^3 - 3uvw}"))
tern = [(p, q, r_) for p in (0, 1, 2) for q in (0, 1, 2) for r_ in (0, 1, 2)]
Qn = lambda p, q, r_: p**2 + q**2 + r_**2 - p * q - q * r_ - r_ * p
V.ok(sp.expand(u**3 + v**3 + w**3 - 3 * u * v * w - (u + v + w) * Q) == 0
     and all(p**3 + q**3 + r_**3 - 3 * p * q * r_ == (p + q + r_) * Qn(p, q, r_)
             and p + q + r_ >= 0 and Qn(p, q, r_) >= 0 for p, q, r_ in tern),
     "identidad: u³ + v³ + w³ − 3uvw = (u + v + w)·Q, y ambos factores son ≥ 0 si u, v, w ≥ 0 (27 ternas de {0, 1, 2}³)",
     en=("herramienta", "\\SigA{= (u + v + w)\\,Q \\ge 0}"))
# Igualdad: (u + v + w)·S = 0 ⇔ u + v + w = 0 o S = 0; con u, v, w ≥ 0 ambas dan u = v = w
V.ok(all((((p + q + r_) * ((p - q)**2 + (q - r_)**2 + (r_ - p)**2) == 0) == (p == q == r_)) for p, q, r_ in tern)
     and all((p + q + r_ == 0) <= (p == q == r_ == 0) for p, q, r_ in tern)
     and all((((p - q)**2 + (q - r_)**2 + (r_ - p)**2 == 0) == (p == q == r_)) for p, q, r_ in tern)
     and sp.expand(((u - v)**2 + (v - w)**2 + (w - u)**2) - 2 * Q) == 0,
     "igualdad en tres variables: con u, v, w ≥ 0 (27 triples de {0, 1, 2}³), el producto es nulo ⇔ u = v = w; u + v + w = 0 obliga a u = v = w = 0",
     en=("herramienta", "Igualdad: el producto es nulo si $u + v + w = 0$"))

# Extensión (ESTANDAR §8): la Demostración de una Herramienta tiene 3–8 renglones \F
_dem = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
_dem = _dem.split("\\begin{Demostracion}")[1].split("\\end{Demostracion}")[0]
_n_dem = _dem.count("\\F{")
V.ok(3 <= _n_dem <= 8, f"extensión: la Demostración tiene {_n_dem} renglones \\F (§8: 3–8)")

# =============================================================================================
# Resultado: las dos formas del examen
# =============================================================================================
s, P = sp.symbols("s P", positive=True)
V.ok(sp.expand((s / 2)**2 - (s / 2) * (s - s / 2)) == 0
     and sp.simplify(sp.diff(a * (s - a), a).subs(a, s / 2)) == 0
     and sp.simplify(a * (s - a) - s**2 / 4 + (a - s / 2)**2) == 0,
     "suma fija: a(s − a) = s²/4 − (a − s/2)² ≤ s²/4, con igualdad en a = b = s/2")
V.ok(sp.simplify(a + P / a - 2 * sp.sqrt(P) - (sp.sqrt(a) - sp.sqrt(P / a))**2) == 0 and sp.sqrt(P) * sp.sqrt(P) == P,
     "producto fijo: a + P/a − 2√P = (√a − √(P/a))² ≥ 0, con igualdad en a = b = √P")

# =============================================================================================
# Figura (figuras/herramienta.tex): a = 1, b = 4
# =============================================================================================
a0, b0 = 1, 4
radio = sp.Rational(a0 + b0, 2)
V.ok(radio == sp.Rational(5, 2) and sp.sqrt(a0 * b0) == 2
     and (a0 - radio)**2 + sp.sqrt(a0 * b0)**2 == radio**2 and sp.sqrt(a0 * b0) <= radio,
     "figura: semicircunferencia de diámetro 5 (centro 2.5, radio 2.5); el punto (1, 2) está en ella y √(ab) = 2 ≤ 2.5")
V.ok(5 * 7.5 <= 41.9 and 2.5 * 7.5 <= 41.9, "figura: 5 unidades × 7.5 mm = 37.5 mm ≤ 41.9 mm de ancho")

# =============================================================================================
# Cuándo sirve: dos citas contra la clave oficial
# =============================================================================================
r = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
bq = sp.Symbol("bq", positive=True)
V.ok(sp.simplify(2 * bq + 1 / (2 * bq) - 2 - (2 * bq - 1)**2 / (2 * bq)) == 0
     and sp.solve(2 * bq - 1 / (2 * bq), bq) == [mitad]
     and r"\dfrac{1}{2}" in r["B2017-2"]["respuesta_oficial"] and r"\dfrac{4}{3}" in r["B2017-2"]["respuesta_oficial"]
     and "minimum" in r["B2017-2"]["enunciado"],
     "cita: MEXT 2017 · Sección 2 (3) minimiza b − a = 2b + 1/(2b), con b > 0: términos de producto constante (clave 4/3 en b = 1/2)")
p6, t6 = sp.symbols("p6 t6", positive=True)
tan6 = 9 * p6**2 / (2 * (9 * p6**4 + 1))
V.ok(sp.simplify(tan6 - sp.Rational(9, 2) / (9 * p6**2 + 1 / p6**2)) == 0
     and sp.solve(9 * p6**2 - 1 / p6**2, p6) == [1 / sp.sqrt(3)]
     and sp.simplify(tan6.subs(p6, 1 / sp.sqrt(3))) == sp.Rational(3, 4)
     and r"\dfrac{3}{4}" in r["B2006-3"]["respuesta_oficial"],
     "cita: MEXT 2006 · Sección 3 (3) maximiza tan θ = (9/2)/(9p² + 1/p²): suma de producto constante 9 (clave 3/4)")

# --- Ejemplo de la primera señal: 2x + 5y = 20 (a = 2x, b = 5y) --------------------------------
xe, ye = sp.symbols("xe ye", positive=True)
ge = xe * (20 - 2 * xe) / 5
V.ok(2 * 5 + 5 * 2 == 20 and 10 * xe * ye == (2 * xe) * (5 * ye) and sp.Rational(20, 2)**2 == 100
     and sp.solve(sp.diff(ge, xe), xe) == [5] and ge.subs(xe, 5) == 10 and (20 - 2 * 5) / 5 == 2
     and all(ge.subs(xe, v) < 10 for v in (1, 3, 4, 6, 8)),
     "ejemplo: con 2x + 5y = 20, a = 2x, b = 5y: ab = 10xy ≤ (20/2)² = 100, xy ≤ 10, con igualdad en 2x = 5y = 10 (x = 5, y = 2; derivada y cinco puntos)")
# --- Partir un término: x² + 1/x = x² + 1/(2x) + 1/(2x) ≥ 3∛(1/4) ------------------------------
xs_ = sp.Symbol("xs_", positive=True)
g3 = xs_**2 + 1 / xs_
V.ok(sp.simplify(xs_**2 + 1 / (2 * xs_) + 1 / (2 * xs_) - g3) == 0
     and sp.simplify(xs_**2 * (1 / (2 * xs_)) * (1 / (2 * xs_))) == sp.Rational(1, 4)
     and sp.solve(sp.diff(g3, xs_), xs_) == [sp.cbrt(sp.Rational(1, 2))]
     and sp.simplify(sp.cbrt(sp.Rational(1, 2))**3) == sp.Rational(1, 2)
     and sp.simplify(g3.subs(xs_, sp.cbrt(sp.Rational(1, 2))) - 3 * sp.cbrt(sp.Rational(1, 4))) == 0
     and sp.simplify(sp.cbrt(sp.Rational(1, 2))**2 - 1 / (2 * sp.cbrt(sp.Rational(1, 2)))) == 0
     and all(g3.subs(xs_, v) > 3 * sp.cbrt(sp.Rational(1, 4)) for v in (sp.Rational(1, 2), 1, 2)),
     "partir un término: x² + 1/(2x) + 1/(2x) tiene producto constante 1/4; mínimo 3∛(1/4) en x³ = 1/2 (derivada y tres puntos)")
# --- Cociente t/(at² + b), con a, b, t > 0: B2006-3 (t = p²). B2007-2 y B2010-5 los remite el Para profundizar de B2018-1-1 ---
t_, a_, b_ = sp.symbols("t_ a_ b_", positive=True)
V.ok(sp.simplify(t_ / (a_ * t_**2 + b_) - 1 / (a_ * t_ + b_ / t_)) == 0
     and sp.simplify(1 / (2 * sp.sqrt(a_ * b_)) - 1 / (a_ * t_ + b_ / t_)
                     - (sp.sqrt(a_ * t_) - sp.sqrt(b_ / t_))**2 / (2 * sp.sqrt(a_ * b_) * (a_ * t_ + b_ / t_))) == 0
     and sp.solve(a_ * t_ - b_ / t_, t_) == [sp.sqrt(b_ / a_)]
     and sp.simplify(tan6.subs(p6, sp.sqrt(t6)) - sp.Rational(9, 2) * t6 / (9 * t6**2 + 1)) == 0
     and sp.Rational(9, 2) / (2 * sp.sqrt(9 * 1)) == sp.Rational(3, 4),
     "cociente: t/(at² + b) = 1/(at + b/t) ≤ 1/(2√(ab)) para a, b, t > 0, con igualdad en el mismo t = √(b/a) que minimiza el denominador; en 2006 · 3, con t = p², tan θ = (9/2)·t/(9t² + 1) (a = 9, b = 1) y la cota da 3/4")
# La hipótesis a, b > 0 hace falta: con a < 0 o b < 0 el denominador at + b/t es estrictamente monótono en t > 0,
# no tiene mínimo y no hay cota 2√(ab) (ni siquiera es real)
tq = sp.Symbol("tq", positive=True)
V.ok(sp.simplify(sp.diff(-tq + 1 / tq, tq) + 1 + 1 / tq**2) == 0 and (-1 - 1 / tq**2).is_negative
     and sp.limit(-tq + 1 / tq, tq, sp.oo) == -sp.oo
     and (-1 * 2 + 1 / sp.Integer(2)) < (-1 * 1 + 1 / sp.Integer(1)) and not (2 * sp.sqrt(-1 * 1)).is_real
     and sp.simplify(sp.diff(tq - 1 / tq, tq) - 1 - 1 / tq**2) == 0 and (1 + 1 / tq**2).is_positive
     and sp.limit(tq - 1 / tq, tq, 0, "+") == -sp.oo
     and not (2 * sp.sqrt(1 * -1)).is_real,
     "contraejemplo de la hipótesis a, b > 0: con a = −1, b = 1 el denominador −t + 1/t decrece sin cota (→ −∞) y con a = 1, b = −1, t − 1/t crece desde −∞: ninguno tiene mínimo ni cota 2√(ab) real")

# --- Ligadura cuadrática (ley de cosenos): B2008-2 ----------------------------------------------
xl, yl, dl, fl = sp.symbols("xl yl dl fl", positive=True)
V.ok(sp.expand(xl**2 + yl**2 - 2 * xl * yl * sp.cos(fl) - 2 * xl * yl * (1 - sp.cos(fl)) - (xl - yl)**2) == 0
     and all(1 - sp.cos(v) > 0 for v in (sp.pi / 6, sp.pi / 3, sp.pi / 2, 2 * sp.pi / 3, 5 * sp.pi / 6)),
     "ligadura cuadrática: d² − 2xy(1 − cos φ) = (x − y)² ≥ 0 (con 1 − cos φ > 0), de modo que xy ≤ d²/(2(1 − cos φ)), igualdad en x = y")
ac2 = 5**2 + 4**2 - 2 * 5 * 4 * sp.cos(sp.pi / 3)
V.ok(ac2 == 21 and sp.cos(sp.pi - sp.pi / 3) == -sp.Rational(1, 2)
     and sp.Rational(21) / (2 * (1 - sp.cos(2 * sp.pi / 3))) == 7
     and sp.simplify(sp.Rational(1, 2) * 7 * sp.sin(2 * sp.pi / 3) + sp.Rational(1, 2) * 5 * 4 * sp.sin(sp.pi / 3)
                     - 27 * sp.sqrt(3) / 4) == 0
     and r"\dfrac{27\sqrt{3}}{4}" in r["B2008-2"]["respuesta_oficial"],
     "cita: MEXT 2008 · Sección 2 (3): AC² = 21, ∠D = 120°, xy ≤ 21/(2·3/2) = 7, área ACD ≤ ½·7·sin 120° y con ABC = 5√3 suma 27√3/4 (clave)")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
V.ok(sp.simplify(xn + 1 / xn + 2 - (xn + 1)**2 / xn) == 0 and (xn + 1)**2 >= 0 and xn < 0
     and (-1) + 1 / (-1) == -2 and all(sp.Rational(q) + 1 / sp.Rational(q) <= -2 for q in (-1, -2, sp.Rational(-1, 3))),
     "cuándo no sirve: para x < 0, x + 1/x + 2 = (x + 1)²/x ≤ 0, de modo que x + 1/x ≤ −2 (y vale −2 en x = −1)")
f = X + 1 / X
V.ok(sp.solveset(sp.diff(f, X) > 0, X, sp.Interval(3, sp.oo)) == sp.Interval(3, sp.oo)
     and f.subs(X, 3) == sp.Rational(10, 3) and sp.Rational(10, 3) > 2 and 1 < 3
     and sp.Rational(3) + sp.Rational(1, 3) == sp.Rational(10, 3),
     "cuándo no sirve: en x ≥ 3, f(x) = x + 1/x crece (f′ = 1 − 1/x² > 0); su mínimo es 3 + 1/3 = 10/3 en x = 3, no 2 (la igualdad pide x = 1 ∉ [3, ∞))")
V.ok(sp.solveset(sp.diff(f, X) >= 0, X, sp.Interval(1, sp.oo)) == sp.Interval(1, sp.oo)
     and sp.solveset(sp.diff(f, X) < 0, X, sp.Interval.open(0, 1)) == sp.Interval.open(0, 1),
     "cuándo no sirve: f(x) = x + 1/x crece para x ≥ 1 (f′ = 1 − 1/x² ≥ 0) y decrece en (0, 1): su mínimo en x > 0 es 2, en x = 1")
sn = sp.Symbol("sn", real=True)
fp = (2 + sn) * (5 - sn)
V.ok(sp.expand((2 + sn) + (5 - sn)) == 7 and sp.solve(2 + sn - (5 - sn), sn) == [sp.Rational(3, 2)]
     and sp.solveset(sp.Eq(2 + sn, 5 - sn), sn, sp.Interval(-1, 1)) == sp.S.EmptySet
     and sp.Rational(3, 2) > 1 and sp.Rational(49, 4) > 6
     and sp.minimum(fp, sn, sp.Interval(-1, 1)) == 6 and r["B2013-1-1"]["respuesta_oficial"].strip() == "6"
     and "minimum" in r["B2013-1-1"]["enunciado"],
     "un solo sentido: en 2013 · 1 (1) los factores 2 + sin x y 5 − sin x suman 7, suma fija (producto ≤ 49/4, igualdad en sin x = 3/2 ∉ [−1, 1]: 2 + sin x = 5 − sin x no tiene solución, la igualdad no se alcanza); se pide el mínimo, 6 (clave)")
texto = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok(all(f_ in texto for f_ in ("$3 + 1/3 = 10/3$", "$x + 1/x \\le -2$", "$x + 1/x \\ge 2$", "$x \\ge 3$", "$x \\ge 1$",
                                "$2x + 5y = 20$", "$x^3 = 1/2$", "$x^2 + y^2 \\ge 2xy$"))
     and "\\VerProblema{B2013-1-1} la suma de los factores es fija, pero se pide el mínimo del producto y la igualdad no se alcanza" in texto
     and all(k_ in texto for k_ in ("B2017-2", "B2006-3", "B2008-2", "B2013-1-1", "\\VerProfundizar{B2018-1-1}", "$a, b, t > 0$"))
     and not any(k_ in texto for k_ in ("B2007-2", "B2010-5")),
     "el texto usa las cifras y remisiones comprobadas arriba (10/3, −2, 2, x ≥ 3, x ≥ 1, 2x + 5y = 20, x³ = 1/2, a, b, t > 0, B2017-2, B2006-3, B2008-2, B2013-1-1; en 2013 · 1, suma fija e igualdad no alcanzada) y deja B2007-2 y B2010-5 al Para profundizar")

V.fin()
