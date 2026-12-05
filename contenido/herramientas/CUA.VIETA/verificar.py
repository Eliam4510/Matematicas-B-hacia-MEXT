"""Verificación de la Herramienta «Relaciones entre raíces y coeficientes» (CUA.VIETA).

Los renglones de la demostración son identidades polinómicas con letras (a, b, c, α, β): se
comprueban de forma simbólica con SymPy (expand, coeficientes) y, además, sobre una malla de
cuadráticas concretas (raíces reales y complejas). Se comprueban también las afirmaciones de
«Cuándo sirve» y «Cuándo no sirve» y sus citas contra los enunciados y las claves oficiales.

Uso:  python contenido/herramientas/CUA.VIETA/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, = V.simbolos("x")
a, b, c, s, p, th, k = sp.symbols("a b c s p theta k")  # a ≠ 0, complejos permitidos
al, be = sp.symbols("alpha beta")

# =============================================================================================
# Demostración
# =============================================================================================
V.ok(sp.expand(a * (x - al) * (x - be) - (a * x**2 - a * (al + be) * x + a * al * be)) == 0,
     "a(x − α)(x − β) = ax² − a(α + β)x + aαβ (desarrollo)",
     en=("herramienta", "$a(x - \\alpha)(x - \\beta) = ax^2 - a(\\alpha + \\beta)\\,x + a\\alpha\\beta$"))
# El teorema del factor: si α y β son las raíces de ax² + bx + c, entonces el polinomio se factoriza así.
# Comprobación sobre una malla de cuadráticas con raíces reales, complejas y dobles.
malla = [(1, -3, 2), (3, 6, 7), (2, 4, 5), (1, -2, 5), (1, -2, 1), (-4, 0, 9), (5, 3, 0), (2, -9, 9), (1, 0, 1)]
todo_ok = True
for A, B, C in malla:
    r1, r2 = sp.roots(sp.Poly(A * x**2 + B * x + C, x), multiple=True)
    todo_ok &= sp.expand(A * (x - r1) * (x - r2) - (A * x**2 + B * x + C)) == 0
    todo_ok &= sp.simplify(r1 + r2 + sp.Rational(B, A)) == 0 and sp.simplify(r1 * r2 - sp.Rational(C, A)) == 0
V.ok(todo_ok, "ax² + bx + c = a(x − α)(x − β) y las dos relaciones se cumplen en 9 cuadráticas (raíces reales, complejas, dobles)",
     en=("herramienta", "$ax^2 + bx + c = a(x - \\alpha)(x - \\beta)$"))
coefs = sp.Poly(sp.expand(a * (x - al) * (x - be)), x).all_coeffs()
V.ok(len(coefs) == 3 and sp.expand(coefs[0] - a) == 0 and sp.expand(coefs[1] + a * (al + be)) == 0
     and sp.expand(coefs[2] - a * al * be) == 0,
     "comparando coeficientes de x² y de x y el término independiente: b = −a(α + β) y c = aαβ",
     en=("herramienta", "b = -a(\\alpha + \\beta)"))
V.ok(sp.simplify(-a * (al + be) / a + (al + be)) == 0 and sp.simplify(a * al * be / a - al * be) == 0
     and (b / a).subs(b, -a * (al + be)) == -(al + be) and (c / a).subs(c, a * al * be) == al * be,
     "α + β = −b/a y αβ = c/a (dividir entre a ≠ 0)",
     en=("herramienta", "$\\alpha + \\beta = -\\dfrac{b}{a}$ y $\\alpha\\beta = \\dfrac{c}{a}$"))
V.ok(sp.expand((x - al) * (x - be) - (x**2 - (al + be) * x + al * be)) == 0
     and sp.expand((x - al) * (x - be) - (x**2 - s * x + p).subs({s: al + be, p: al * be})) == 0,
     "recíproco: (x − α)(x − β) = x² − (α + β)x + αβ = x² − sx + p",
     en=("herramienta", "Recíproco:"))
V.ok(sp.expand((al + be)**2 - (al**2 + 2 * al * be + be**2)) == 0
     and sp.expand((al + be)**2 - 2 * al * be - (al**2 + be**2)) == 0,
     "(α + β)² = α² + 2αβ + β², de donde α² + β² = (α + β)² − 2αβ",
     en=("herramienta", "$(\\alpha + \\beta)^2 = \\alpha^2 + 2\\alpha\\beta + \\beta^2$"))
V.ok(sp.expand((al - be)**2 - ((al + be)**2 - 4 * al * be)) == 0
     and sp.simplify((-b / a)**2 - 4 * c / a - (b**2 - 4 * a * c) / a**2) == 0
     and sp.simplify(((al - be)**2).subs({al: (-b + sp.sqrt(b**2 - 4 * a * c)) / (2 * a),
                                          be: (-b - sp.sqrt(b**2 - 4 * a * c)) / (2 * a)}) - (b**2 - 4 * a * c) / a**2) == 0,
     "(α − β)² = (α + β)² − 4αβ = b²/a² − 4c/a = (b² − 4ac)/a² (también con las raíces de la fórmula general)",
     en=("herramienta", "$(\\alpha - \\beta)^2 = (\\alpha + \\beta)^2 - 4\\alpha\\beta"))

# Resultado: α³ + β³ y 1/α + 1/β (ejemplos de la lista de «Cuándo sirve»), en la malla
V.ok(all(sp.simplify(sum(r**3 for r in sp.roots(sp.Poly(A * x**2 + B * x + C, x), multiple=True))
                     - ((-sp.Rational(B, A))**3 - 3 * sp.Rational(C, A) * (-sp.Rational(B, A)))) == 0 for A, B, C in malla),
     "resultado: α³ + β³ = (α + β)³ − 3αβ(α + β), en 9 cuadráticas")
V.ok(all(sp.simplify(sum(1 / r for r in sp.roots(sp.Poly(A * x**2 + B * x + C, x), multiple=True)) + sp.Rational(B, C)) == 0
         for A, B, C in malla if C != 0),
     "resultado: 1/α + 1/β = (α + β)/(αβ) = −b/c, en las cuadráticas con c ≠ 0")
V.ok(all(sp.simplify(sum(r**2 for r in sp.roots(sp.Poly(A * x**2 + B * x + C, x), multiple=True))
                     - ((sp.Rational(B, A))**2 - 2 * sp.Rational(C, A))) == 0 for A, B, C in malla),
     "resultado: α² + β² = (α + β)² − 2αβ, en 9 cuadráticas (con raíces complejas incluidas)")
V.ok(any(B**2 - 4 * A * C < 0 for A, B, C in malla), "resultado: la malla incluye discriminantes negativos (las relaciones valen igual)")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
# Una raíz es el doble de la otra: 3α = −b/a, 2α² = c/a ⇒ 2b² = 9ac
al_ = sp.Symbol("alpha")
elim = sp.simplify((2 * (-b / (3 * a))**2 - c / a) * 9 * a**2 / 1)  # = 2b² − 9ac
V.ok(sp.simplify(elim - (2 * b**2 - 9 * a * c)) == 0
     and all(2 * B**2 == 9 * A * C for A, B, C in [(2, -9, 9), (1, -3, 2), (1, -6, 8), (3, 9, 6)]
             if sorted(sp.roots(sp.Poly(A * x**2 + B * x + C, x), multiple=True))[1] == 2 * sorted(sp.roots(sp.Poly(A * x**2 + B * x + C, x), multiple=True))[0]
             or sorted(sp.roots(sp.Poly(A * x**2 + B * x + C, x), multiple=True))[0] == 2 * sorted(sp.roots(sp.Poly(A * x**2 + B * x + C, x), multiple=True))[1]),
     "cuándo sirve: raíces α y 2α ⇒ 3α = −b/a, 2α² = c/a ⇒ 2b² = 9ac (también en cuadráticas con raíces 1 y 2, 2 y 4, 3/2 y 3, −1 y −2)",
     en=None)
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# B2014-1-1: las raíces son sin θ y cos θ; s² = 1 + 2p fija el parámetro
p14 = probs["B2014-1-1"]
kk = sp.Symbol("k", positive=True)
s14, pr14 = sp.sqrt(3) / sp.sqrt(2), kk / sp.sqrt(2)  # a = √2, b = −√3, c = k
V.ok("\\sqrt{2}x^2 - \\sqrt{3}x + k = 0" in p14["enunciado"] and "\\sin\\theta" in p14["enunciado"] and "\\cos\\theta" in p14["enunciado"]
     and sp.solve(sp.Eq(s14**2, 1 + 2 * pr14), kk) == [sp.sqrt(2) / 4] and "\\dfrac{\\sqrt{2}}{4}" in p14["clave"],
     "cita: MEXT 2014 · Sección 1 · Pregunta 1, sin θ y cos θ raíces de √2x² − √3x + k = 0: s² = 1 + 2p da k = √2/4 (clave oficial)")
# B2024-1-5: el producto de los valores de a es el cociente c/a de a² − 5a + 5 = 0
p24 = probs["B2024-1-5"]
Mt = sp.Matrix([[k - 3, 1, 1], [1, k - 2, 2], [k - 2, k - 1, 4]])  # (a − 3)x + y + z = 0; x + (a − 2)y + 2z = 0; (a − 2)x + (a − 1)y + 4z = 0
det = sp.expand(Mt.det())
V.ok("ax + y + z = 3x" in p24["enunciado"] and sp.Poly(det, k).all_coeffs() == [1, -5, 5]
     and sp.simplify(sp.prod(sp.solve(det, k)) - 5) == 0 and p24["clave"].strip() == "5",
     "cita: MEXT 2024 · Sección 1 · Pregunta 5, det = a² − 5a + 5 con a real doble: el producto de las raíces es 5 (clave oficial)")
# «Cuándo sirve», 3.er punto: producto = c/a y suma = −b/a (no c/a). En a² − 5a + 5 coinciden (5 y 5);
# en general no: con 2t² − 3t + 7 el producto es 7/2 y la suma 3/2. El texto debe dar las dos reglas.
_co = sp.Poly(det, k).all_coeffs()
_t = sp.Symbol("t")
_r2 = sp.solve(2 * _t**2 - 3 * _t + 7, _t)
_ht = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok(sp.simplify(sum(sp.solve(det, k)) + sp.Rational(_co[1], _co[0])) == 0
     and sp.simplify(sp.prod(sp.solve(det, k)) - sp.Rational(_co[2], _co[0])) == 0
     and sp.simplify(sum(_r2) - sp.Rational(3, 2)) == 0 and sp.simplify(sp.prod(_r2) - sp.Rational(7, 2)) == 0
     and "el producto es el cociente del término independiente entre el coeficiente principal" in _ht
     and "la suma, el del coeficiente de primer grado cambiado de signo" in _ht,
     "cuándo sirve: producto de los valores del parámetro = c/a y suma = −b/a (a² − 5a + 5: 5 y 5; 2t² − 3t + 7: 7/2 y 3/2)")
# El ∎ cierra la demostración: una sola vez y en su último renglón (§6.3), tras el recíproco y (α − β)².
_dem = _ht[_ht.index(r"\begin{Demostracion}"):_ht.index(r"\end{Demostracion}")]
_ren = [r for r in _dem.splitlines() if r.lstrip().startswith(r"\F{")]
V.ok(_dem.count(r"\FinDemostracion") == 1 and r"\FinDemostracion" in _ren[-1] and r"(\alpha - \beta)^2" in _ren[-1],
     f"el ∎ está en el último de los {len(_ren)} renglones de la demostración, después de todo lo que enuncia el Resultado")
V.ok(sp.discriminant(det, k) > 0, "cita MEXT 2024 · 1-(5): las dos raíces de a² − 5a + 5 son reales (discriminante 5 > 0)")
# Ecuación con raíces f(α), f(β): ejemplo con α + 1 y β + 1 (suma y producto)
# f(t) = t + 1: S = f(α) + f(β) = (α + β) + 2 y P = f(α)f(β) = αβ + (α + β) + 1; x² − Sx + P tiene raíces f(α), f(β)
_S_f, _P_f = sp.symbols("S P")
_Sv, _Pv = (al + 1) + (be + 1), (al + 1) * (be + 1)
_ok_SP = sp.expand(_Sv - ((al + be) + 2)) == 0 and sp.expand(_Pv - (al * be + (al + be) + 1)) == 0
_ok_SP &= sp.expand((x - (al + 1)) * (x - (be + 1)) - (x**2 - _S_f * x + _P_f).subs({_S_f: _Sv, _P_f: _Pv})) == 0
_ht_SP = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok(_ok_SP and r"x^2 - Sx + P = 0" in _ht_SP and r"$S = f(\alpha) + f(\beta)$" in _ht_SP and r"$P = f(\alpha)\,f(\beta)$" in _ht_SP
     and "la suma $s$ y el producto $p$ de esas raíces" not in _ht_SP,
     "cuándo sirve: con f(t) = t + 1, S = (α + β) + 2 y P = αβ + (α + β) + 1 dan x² − Sx + P = 0; el punto usa S y P (s y p son α + β y αβ)")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
r5 = sp.roots(sp.Poly(x**2 - 2 * x + 5, x), multiple=True)
V.ok(sorted(r5, key=lambda z: sp.im(z)) == [1 - 2 * sp.I, 1 + 2 * sp.I] and sum(r5) == 2 and sp.expand(r5[0] * r5[1]) == 5,
     "cuándo no sirve: x² − 2x + 5 = 0 tiene suma 2, producto 5 y raíces 1 ± 2i",
     en=None)
V.ok(r"1 \pm 2i" in (V.carpeta / "herramienta.tex").read_text(encoding="utf-8"),
     "el texto de «Cuándo no sirve» escribe las raíces como 1 ± 2i")
# En B2014-1-1 hay que comprobar el discriminante: con k = √2/4 vale 1 > 0 (raíces reales)
V.ok(sp.simplify(3 - 4 * sp.sqrt(2) * (sp.sqrt(2) / 4)) == 1 > 0,
     "cuándo no sirve (cita B2014-1-1): con el k de Vieta el discriminante vale 1 > 0, las raíces son reales")
# α − β solo se conoce hasta el signo: el cuadrado es (b² − 4ac)/a²; ejemplo x² − 3x + 2 con raíces 1 y 2
_r12 = sorted(sp.roots(sp.Poly(x**2 - 3 * x + 2, x), multiple=True))
V.ok(_r12 == [1, 2] and (_r12[0] - _r12[1]) == -(_r12[1] - _r12[0]) != (_r12[1] - _r12[0])
     and (_r12[0] - _r12[1])**2 == (_r12[1] - _r12[0])**2 == sp.Rational(3**2 - 4 * 1 * 2, 1**2),
     "cuándo no sirve: α − β cambia de signo al intercambiar (raíces 1 y 2: −1 y 1), su cuadrado (b² − 4ac)/a² = 1 no")
V.ok(sp.simplify(((al**2 + be) - (be**2 + al)).subs({al: 1, be: 2})) == -2 and (1**2 + 2) != (2**2 + 1),
     "cuándo no sirve: α² + β no es simétrica (con 1 y 2 vale 3 o 5 según el orden)")


# =============================================================================================
# Identidades del Resultado, simetría, B2013-3, raíz conocida, β − α
# =============================================================================================
_ht2 = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
# Renglón de la demostración: α³ + β³ y los inversos, con símbolos y sobre la malla
V.ok(sp.expand((al + be)**3 - 3 * al * be * (al + be) - (al**3 + be**3)) == 0
     and sp.simplify(1 / al + 1 / be - (al + be) / (al * be)) == 0
     and sp.simplify(1 / al**2 + 1 / be**2 - (al**2 + be**2) / (al * be)**2) == 0
     and all(sp.simplify(sum(1 / r**2 for r in sp.roots(sp.Poly(A * x**2 + B * x + C, x), multiple=True))
                         - ((sp.Rational(B, A))**2 - 2 * sp.Rational(C, A)) / sp.Rational(C, A)**2) == 0
             for A, B, C in malla if C != 0),
     "demostración: α³ + β³ = (α + β)³ − 3αβ(α + β); 1/α + 1/β = (α + β)/(αβ); 1/α² + 1/β² = (α² + β²)/(αβ)² (y = (s² − 2p)/p² en la malla, c ≠ 0)",
     en=("herramienta", "\\alpha^3 + \\beta^3 = (\\alpha + \\beta)^3 - 3\\alpha\\beta(\\alpha + \\beta)"))
# Resultado en s y p: α² + β² = s² − 2p, α³ + β³ = s³ − 3sp, (α − β)² = s² − 4p, 1/α² + 1/β² = (s² − 2p)/p²
V.ok(sp.expand((al**2 + be**2) - ((al + be)**2 - 2 * al * be)) == 0
     and sp.expand((al**3 + be**3) - ((al + be)**3 - 3 * (al + be) * al * be)) == 0
     and sp.expand((al - be)**2 - ((al + be)**2 - 4 * al * be)) == 0
     and sp.simplify((1 / al + 1 / be) - (al + be) / (al * be)) == 0
     and sp.simplify((1 / al**2 + 1 / be**2) - ((al + be)**2 - 2 * al * be) / (al * be)**2) == 0
     and r"\alpha^3 + \beta^3 = s^3 - 3sp" in _ht2 and r"\frac{s^2 - 2p}{p^2}" in _ht2,
     "resultado: α³ + β³ = s³ − 3sp, 1/α + 1/β = s/p y 1/α² + 1/β² = (s² − 2p)/p² (p ≠ 0), como se imprimen")
# Simetría de la expresión completa: (mα + nβ)(mβ + nα) es simétrica aunque ningún factor lo sea
mm, nn = sp.symbols("m n")
_pr = (mm * al + nn * be) * (mm * be + nn * al)
_perm = {al: be, be: al}
V.ok(sp.expand(_pr - _pr.subs(_perm, simultaneous=True)) == 0
     and sp.expand((mm * al + nn * be) - (mm * al + nn * be).subs(_perm, simultaneous=True)) != 0
     and sp.expand((mm * be + nn * al) - (mm * be + nn * al).subs(_perm, simultaneous=True)) != 0
     and sp.expand(_pr - (mm * nn * (al**2 + be**2) + (mm**2 + nn**2) * al * be)) == 0
     and r"(m\alpha + n\beta)(m\beta + n\alpha)" in _ht2,
     "resultado: (mα + nβ)(mβ + nα) = mn(α² + β²) + (m² + n²)αβ es simétrica aunque ningún factor lo sea (el intercambio los permuta)")
# Cuándo sirve, 1.er punto: B2013-3 (suma de inversos de cuadrados con dos cuadráticas)
p13 = probs["B2013-3"]
sm = sp.Symbol("m", positive=True)
_q = lambda S_: (S_**2 - 2 * 2) / sp.Integer(2)**2  # 1/α² + 1/β² con suma S y producto 2
mv = sp.Rational(1, 10)
_sol13 = set()
for _e, _v in ((x**2 - 3 * x + 2 - mv * x, lambda r_: r_**2 - 3 * r_ + 2 >= 0),
               (-(x**2 - 3 * x + 2) - mv * x, lambda r_: r_**2 - 3 * r_ + 2 <= 0)):
    for r_ in sp.roots(sp.Poly(_e, x), multiple=True):
        if r_.is_real and _v(r_):
            _sol13.add(sp.nsimplify(r_))
V.ok("|x^2 - 3x + 2| = mx" in p13["enunciado"] and len(_sol13) == 4
     and sp.simplify(sum(1 / r_**2 for r_ in _sol13) - (mv**2 + 5) / 2) == 0
     and sp.simplify(_q(3 + sm) + _q(3 - sm) - (sm**2 + 5) / 2) == 0
     and "\\dfrac{1}{2}(m^2 + 5)" in p13["clave"] and r"\VerProblema{B2013-3}" in _ht2,
     "cita: MEXT 2013 · Sección 3, las cuatro soluciones son las raíces de dos cuadráticas de producto 2; (s² − 2p)/p² con s = 3 ± m da (m² + 5)/2 (clave oficial)")
# Cuándo sirve, 3.er punto: las raíces del parámetro deben ser admisibles (a² − 5a + 5: discriminante 5 > 0)
_u = sp.Symbol("u")
V.ok(sp.discriminant(det, k) == 5 > 0 and all(r_.is_real for r_ in sp.solve(det, k))
     and sp.discriminant(_u**2 - 2 * _u + 5, _u) < 0
     and "admisibles (reales, si se pide, y no excluidas)" in _ht2,
     "cuándo sirve: las raíces de a² − 5a + 5 son reales (discriminante 5); con u² − 2u + 5 no lo serían y el producto 5 no bastaría")
# Cuándo sirve, 4.º punto: raíz conocida y la otra por suma o por producto (B2017-1-4)
p17 = probs["B2017-1-4"]
tt = sp.Symbol("t", real=True)
eq17 = sp.expand(x**2 + tt**2 * (x + 1)**2 - 1)
A17, B17, C17 = sp.Poly(eq17, x).all_coeffs()
V.ok("(-1, 0)" in p17["enunciado"] and "x^{2} + y^{2} = 1" in p17["enunciado"] and sp.simplify(eq17.subs(x, -1)) == 0
     and sp.simplify(-B17 / A17 - (-1) - (1 - tt**2) / (1 + tt**2)) == 0
     and sp.simplify(C17 / (A17 * (-1)) - (1 - tt**2) / (1 + tt**2)) == 0
     and p17["clave"].replace(" ", "").startswith("1|0|-1") and r"\VerProblema{B2017-1-4}" in _ht2,
     "cita: MEXT 2017 · Sección 1 · Pregunta 4, raíz conocida x = −1: −b/a − (−1) y c/(a·(−1)) dan la misma otra raíz (1 − t²)/(1 + t²) (clave oficial 1, 0, −1)")
_ok_conocida = True
for A, B, C in malla:
    if C == 0:
        continue
    rr_ = sp.roots(sp.Poly(A * x**2 + B * x + C, x), multiple=True)
    for r1, r2 in (tuple(rr_), tuple(rr_)[::-1]):
        _ok_conocida &= sp.simplify(-sp.Rational(B, A) - r1 - r2) == 0 and sp.simplify(sp.Rational(C, A) / r1 - r2) == 0
V.ok(_ok_conocida and r"\beta = \frac{c}{a\alpha}" in _ht2,
     "cuándo sirve: con una raíz conocida r ≠ 0, la otra es −b/a − r y c/(ar), en la malla y con cada raíz como conocida")
# Cuándo no sirve: β − α = √(b² − 4ac)/|a| con α < β reales (a > 0 y a < 0)
_ok_dif = True
for A, B, C in malla:
    if B**2 - 4 * A * C > 0:
        rr_ = sp.roots(sp.Poly(A * x**2 + B * x + C, x), multiple=True)
        _ok_dif &= sp.simplify(max(rr_) - min(rr_) - sp.sqrt(B**2 - 4 * A * C) / abs(A)) == 0
V.ok(_ok_dif and any(A < 0 and B**2 - 4 * A * C > 0 for A, B, C in malla)
     and r"\frac{\sqrt{b^2 - 4ac}}{\lvert a \rvert}" in _ht2,
     "cuándo no sirve: α < β reales ⇒ β − α = √(b² − 4ac)/|a|, también con a < 0 (malla)")
# B2025-2 (1)(iii): C₂: y = −2x² + 3 y la tangente y = 2x + 3/2 a C₁ en x = 1/2 se cortan en las raíces de 2x² + 2x − 3/2 = 0
p25 = probs["B2025-2"]
_corte = sp.expand((-2 * x**2 + 3) - (2 * x + sp.Rational(3, 2)))
_Ac, _Bc, _Cc = sp.Poly(_corte, x).all_coeffs()
_dif = sp.sqrt(_Bc**2 - 4 * _Ac * _Cc) / abs(_Ac)
_raices_c = sorted(sp.solve(_corte, x))
V.ok("-2x^{2} + a" in p25["enunciado"] and "\\log(2x)" in p25["enunciado"]
     and sp.diff(sp.log(2 * x), x).subs(x, sp.Rational(1, 2)) == 2
     and _dif == 2 and sp.integrate(_corte, (x, _raices_c[0], _raices_c[1])) == sp.Rational(8, 3)
     and sp.Abs(_Ac) * _dif**3 / 6 == sp.Rational(8, 3)
     and "\\dfrac{8}{3}" in p25["clave"] and r"\VerProblema{B2025-2}" in _ht2,
     "cita: MEXT 2025 · Sección 2 (1)(iii): C₂ y la tangente a C₁ en x = 1/2 se cortan en las raíces de 2x² + 2x − 3/2 = 0, β − α = √16/2 = 2 y |a|(β − α)³/6 = 8/3 (clave oficial)")
# B2013-2 (3): f = F' = 3x² − 4x + 1, raíces 1/3 y 1; área |a|(β − α)³/6 = 4/27 con β − α = √(16 − 12)/3 = 2/3
p132 = probs["B2013-2"]
_f132 = sp.diff(x**3 - 2 * x**2 + x, x)
_r132 = sorted(sp.solve(_f132, x))
V.ok("x^3 - 2x^2 + x - a" in p132["enunciado"] and sp.simplify(_r132[1] - _r132[0] - sp.sqrt(16 - 12) / 3) == 0
     and sp.Abs(sp.integrate(_f132, (x, _r132[0], _r132[1]))) == sp.Rational(4, 27)
     and sp.Integer(3) * (_r132[1] - _r132[0])**3 / 6 == sp.Rational(4, 27)
     and "\\dfrac{4}{27}" in p132["clave"] and r"\VerProblema{B2013-2}" in _ht2,
     "cita: MEXT 2013 · Sección 2 (3): f = 3x² − 4x + 1 con raíces 1/3 y 1, β − α = √(16 − 12)/3 = 2/3 y el área |a|(β − α)³/6 = 4/27 (clave oficial)")
# «Cuándo sirve»: 4 puntos como máximo (§4.2: 2–4)
_cs = _ht2[_ht2.index(r"\begin{CuandoSirve}"):_ht2.index(r"\end{CuandoSirve}")]
V.ok(_cs.count(r"\item") == 4, "cuándo sirve: 4 puntos (§4.2: 2–4)")

# «Cuándo no sirve»: 1–3 frases (§4.2). Se cuentan los puntos finales fuera de las fórmulas y de las remisiones.
import re  # noqa: E402
_ini = r"\begin{CuandoNoSirve}"
_cns = _ht2[_ht2.index(_ini) + len(_ini):_ht2.index(r"\end{CuandoNoSirve}")]
_cns = re.sub(r"\$[^$]*\$", "M", _cns)
_cns = re.sub(r"\\Ver\w+\{[^}]*\}", "R", _cns)
_frases = [f for f in re.split(r"\.(?:\s|$)", _cns.strip()) if f.strip()]
V.ok(len(_frases) == 3, f"cuándo no sirve: {len(_frases)} frases (§4.2: 1–3)")

V.fin()
