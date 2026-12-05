"""Verificación de MEXT 2007 · Sección 1 · Pregunta 5 (B2007-1-5).

V.fin() comprueba cada renglón con los valores «% verif» de los .tex. Aquí van:
  1. la solución del oficial: raíces complejas calculadas con SymPy, valor del producto y clave oficial;
  2. la Discusión (generalización con a, b, c; raíces explícitas; método general) y la Trampa;
  3. las tres prácticas (datos, respuesta única, número limpio, que ninguna dé el 13 del oficial);
  4. «Para profundizar» (recurrencia de sumas de potencias, raíz conocida) y las citas a otros
     problemas, contra su enunciado y su clave oficial.
Sin figuras: el problema es algebraico.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, y, a, b, c, n = V.simbolos("x y a b c n")
al, be = sp.symbols("alpha beta")  # raíces genéricas (complejas permitidas)
I = sp.I
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def raices(poli):
    """Las dos raíces (con parte imaginaria o valor creciente: primero la de signo +)."""
    r = sp.roots(sp.Poly(poli, x), multiple=True)
    return sorted(r, key=lambda z: (sp.re(z), sp.im(z)), reverse=True)


def vieta_ok(poli):
    A_, B_, C_ = sp.Poly(poli, x).all_coeffs()
    r1, r2 = raices(poli)
    return sp.simplify(r1 + r2 + sp.Rational(B_, A_)) == 0 and sp.simplify(r1 * r2 - sp.Rational(C_, A_)) == 0


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f0 = 3 * x**2 + 6 * x + 7
V.ok("3x^2 + 6x + 7 = 0" in probs["B2007-1-5"]["enunciado"] and "(2\\alpha - \\beta)(2\\beta - \\alpha)" in probs["B2007-1-5"]["enunciado"],
     "los datos del enunciado: 3x² + 6x + 7 = 0 y (2α − β)(2β − α)")
r_pos, r_neg = sorted(raices(f0), key=lambda z: sp.im(z), reverse=True)
V.confirmar("solucion", "alpha", r_pos)
V.confirmar("solucion", "beta", r_neg)
V.ok(sp.simplify(r_pos + r_neg) == -2 and sp.simplify(r_pos * r_neg) == sp.Rational(7, 3) and sp.im(r_pos) != 0
     and sp.discriminant(f0, x) == -48 and vieta_ok(f0),
     "Vieta con las raíces complejas explícitas: α + β = −2, αβ = 7/3; discriminante −48 < 0")
valor = sp.simplify(sp.expand((2 * r_pos - r_neg) * (2 * r_neg - r_pos)))
V.ok(valor == 13, "el valor del producto con las raíces calculadas es 13 (sin Vieta)")
V.clave([valor])
V.ok(sp.expand((2 * al - be) * (2 * be - al) - (4 * al * be - 2 * al**2 - 2 * be**2 + al * be)) == 0
     and sp.expand((2 * al - be) * (2 * be - al) - (5 * al * be - 2 * (al**2 + be**2))) == 0,
     "desarrollo simbólico: (2α − β)(2β − α) = 5αβ − 2(α² + β²)")
# Los resultados parciales: α² + β² = −2/3
V.ok(sp.simplify(r_pos**2 + r_neg**2) == sp.Rational(-2, 3), "α² + β² = −2/3 con las raíces explícitas")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: (2α − β)(2β − α) = 9αβ − 2(α + β)² = (9ac − 2b²)/a²
s_, p_ = al + be, al * be
V.ok(sp.expand((2 * al - be) * (2 * be - al) - (9 * p_ - 2 * s_**2)) == 0
     and sp.expand(5 * p_ - 2 * (s_**2 - 2 * p_) - (9 * p_ - 2 * s_**2)) == 0,
     "generalización: 5αβ − 2{(α + β)² − 2αβ} = 9αβ − 2(α + β)²",
     en=("solucion", "5\\alpha\\beta - 2\\{(\\alpha + \\beta)^2 - 2\\alpha\\beta\\}"))
Dd = sp.sqrt(b**2 - 4 * a * c)
al_g, be_g = (-b + Dd) / (2 * a), (-b - Dd) / (2 * a)
V.ok(sp.simplify((2 * al_g - be_g) * (2 * be_g - al_g) - (9 * c * a - 2 * b**2) / a**2) == 0
     and sp.simplify(9 * (c / a) - 2 * (-b / a)**2 - (9 * a * c - 2 * b**2) / a**2) == 0
     and sp.simplify(al_g + be_g + b / a) == 0 and sp.simplify(al_g * be_g - c / a) == 0,
     "generalización: con α, β = (−b ± √(b² − 4ac))/(2a): 9αβ − 2(α + β)² = 9c/a − 2(b/a)² = (9ac − 2b²)/a²",
     en=("solucion", "9\\alpha\\beta - 2(\\alpha + \\beta)^2 = 9 \\cdot \\dfrac{c}{a}"))
V.ok(sp.Rational(9 * 3 * 7 - 2 * 6**2, 3**2) == 13, "generalización: (9·3·7 − 2·36)/9 = (189 − 72)/9 = 13")
V.ok(all(sp.im(sp.expand((2 * r - rr) * (2 * rr - r))) == 0 and sp.im(r) != 0
         for r, rr in [(r_pos, r_neg), (r_neg, r_pos)])
     and sp.simplify(sp.conjugate(r_pos) - r_neg) == 0,
     "generalización: las raíces complejas son conjugadas y la expresión simétrica es real")

# 2.2 La matemática detrás: raíces explícitas
tv = 2 * sp.sqrt(3) / 3
V.ok(sp.simplify(sp.sqrt(-48) - 4 * sp.sqrt(3) * I) == 0 and sp.simplify(tv**2 - sp.Rational(4, 3)) == 0
     and sp.simplify((-6 + 4 * sp.sqrt(3) * I) / 6 - (-1 + tv * I)) == 0,
     "raíces: (−6 ± √−48)/6 = −1 ± ti con t = 2√3/3, t² = 4/3 (√−48 = 4√3 i)")
V.confirmar("solucion", "t", tv)
V.confirmar("solucion", "alpha", r_pos)
V.confirmar("solucion", "beta", r_neg)
V.ok(sp.simplify(r_pos**2 + 2 * r_pos * r_neg + r_neg**2 - (r_pos + r_neg)**2) == 0
     and sp.simplify(sp.re(r_pos) - (-1)) == 0,
     "α y β con parte real −1: la suma es −2 y el producto (−1)² + t² = 7/3")
V.ok(sp.expand(((2 * be - al) * (2 * al - be)) - ((2 * al - be) * (2 * be - al))) == 0,
     "al intercambiar α y β, (2α − β)(2β − α) pasa a (2β − α)(2α − β): los factores se permutan y el producto no cambia",
     en=("solucion", "Al intercambiar $\\alpha$ y $\\beta$"))
V.ok(sp.expand((2 * be - al) * (2 * al - be) - (2 * al - be) * (2 * be - al)) == 0
     and sp.expand(5 * al * be - 2 * (al**2 + be**2) - (5 * p_ - 2 * (s_**2 - 2 * p_))) == 0,
     "en el desarrollo, solo α² + β² se reescribe: (α + β)² − 2αβ (αβ ya es producto)",
     en=("solucion", "Al intercambiar"))

# 2.3 Método directo y general
V.ok(sp.Rational(9) * sp.Rational(7, 3) - 2 * 4 == 13 and 21 - 8 == 13 and (-2)**2 == 4,
     "método directo: 9·7/3 − 2·4 = 21 − 8 = 13")
ctx_g = sp.simplify(2 * r_pos - r_neg + 1 - 3 * tv * I) == 0 and sp.simplify(2 * r_neg - r_pos + 1 + 3 * tv * I) == 0
V.ok(ctx_g and sp.simplify(sp.expand((-1 + 3 * tv * I) * (-1 - 3 * tv * I)) - (1 + 9 * tv**2)) == 0
     and 1 + 9 * sp.Rational(4, 3) == 13,
     "método general: 2α − β = −1 + 3ti, 2β − α = −1 − 3ti; producto 1 + 9t² = 13")
# Una expresión no simétrica no sale de s y p: 2α − β cambia al intercambiar (valores distintos)
V.ok(sp.simplify((2 * r_pos - r_neg) - (2 * r_neg - r_pos)) != 0,
     "método general: 2α − β no es simétrica (con las raíces del problema 2α − β ≠ 2β − α)")

# 2.4 Vía intermedia: como α + β = −2, 2α − β = 3α + 2 y 2β − α = 3β + 2; producto 9αβ + 6(α + β) + 4 = 13
V.ok(sp.expand((2 * al - be) - (3 * al + 2) + (be + al + 2)) == 0 and sp.expand((2 * be - al) - (3 * be + 2) + (be + al + 2)) == 0
     and sp.expand((3 * al + 2) * (3 * be + 2) - (9 * al * be + 6 * (al + be) + 4)) == 0
     and 9 * sp.Rational(7, 3) + 6 * (-2) + 4 == 13 and 21 - 12 + 4 == 13
     and sp.simplify((3 * r_pos + 2) * (3 * r_neg + 2)) == 13
     and sp.simplify(2 * r_pos - r_neg - (3 * r_pos + 2)) == 0 and sp.simplify(2 * r_neg - r_pos - (3 * r_neg + 2)) == 0,
     "vía intermedia: con β = −2 − α, 2α − β = 3α + 2 y 2β − α = 3β + 2; (3α + 2)(3β + 2) = 9αβ + 6(α + β) + 4 = 21 − 12 + 4 = 13")
_sol2 = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
# La matemática detrás: la parábola no corta el eje x; −b/(2a) = −1 es la parte real de las dos raíces conjugadas
V.ok(sp.discriminant(f0, x) < 0 and f0.subs(x, -1) == 4 > 0 and -sp.Rational(6, 2 * 3) == -1
     and sp.simplify(sp.re(r_pos) + 1) == 0 and sp.simplify(sp.re(r_neg) + 1) == 0 and sp.simplify(r_pos + r_neg) == -2
     and r"x = -\frac{b}{2a} = -1" in _sol2,
     "la matemática detrás: 3x² + 6x + 7 no corta el eje x (mínimo 4 en x = −1); −b/(2a) = −1 es la parte real común de las raíces y α + β = −2 es real")
V.ok("polinomios simétricos" in _sol2 and "El teorema de Vieta para cuadráticas dice que" not in _sol2,
     "la matemática detrás enuncia el teorema de los polinomios simétricos, sin repetir el enunciado de Vieta de la Herramienta (que ya se leyó)")
# Lo que te llevas: la 3.ª regla es general (simetría de la expresión completa), no la identidad particular de este problema
_lq = _sol2[_sol2.index(r"\begin{LoQueTeLlevas}"):]
V.ok(_lq.count(r"\Regla") == 3 and r"9\alpha\beta - 2(\alpha + \beta)^2" not in _lq and "ningún factor lo sea" in _lq
     and r"a \ne 0" in _lq and "polinómica simétrica" in _lq,
     "lo que te llevas: 3 reglas; la 3.ª enuncia la simetría de la expresión completa (no la identidad particular); la 1.ª con a ≠ 0")
# Cuando la expresión no es simétrica, el valor depende de cuál raíz se llame α (2α − β ≠ 2β − α). El texto no
# remite aquí a B2014-1-1 ni a B2013-3: repetiría las citas de la Herramienta y del «Para profundizar».
V.ok(sp.simplify((2 * r_pos - r_neg) - (2 * r_neg - r_pos)) != 0 and "cuál raíz se llame" in _sol2
     and r"\VerProblema{B2014-1-1}" not in _sol2 and r"\VerProblema{B2013-3}" not in _sol2,
     "método general: una expresión no simétrica depende de cuál raíz se llame α (2α − β ≠ 2β − α); sin remisiones repetidas a B2014-1-1 y B2013-3")

# =============================================================================================
# 3. Trampa: olvidar dividir entre el coeficiente principal a = 3 al aplicar Vieta
# =============================================================================================
s_err, p_err = -6, 7
sq_err = s_err**2 - 2 * p_err
val_err = 5 * p_err - 2 * sq_err
V.ok(sq_err == 22 and 5 * p_err == 35 and 2 * sq_err == 44 and val_err == -9 and val_err != 13
     and 9 * p_err - 2 * s_err**2 == -9,
     "Trampa: sin dividir por a = 3 se toma α + β = −6 y αβ = 7 ⇒ α² + β² = (−6)² − 2·7 = 22 y 5αβ − 2(α² + β²) = 35 − 44 = −9 ≠ 13")
f0_norm = sp.expand(f0 / 3)
V.ok(f0_norm == x**2 + 2 * x + sp.Rational(7, 3)
     and sp.simplify(r_pos + r_neg) == -2 and sp.simplify(r_pos * r_neg) == sp.Rational(7, 3)
     and sp.simplify(r_pos**2 + r_neg**2) == sp.Rational(-2, 3) < 0
     and 6**2 - 4 * 3 * 7 == 36 - 84 == -48 < 0 and sp.simplify(sp.conjugate(r_pos) - r_neg) == 0,
     "Trampa, dónde está el error: dividir por a = 3 da x² + 2x + 7/3 = 0, α + β = −2, αβ = 7/3, α² + β² = −2/3 < 0 (D = 36 − 84 < 0: raíces complejas conjugadas)")
V.ok(sp.simplify(sp.conjugate(2 * r_pos - r_neg) - (2 * r_neg - r_pos)) == 0
     and sp.simplify(sp.Abs(2 * r_pos - r_neg)**2 - valor) == 0 and valor > 0 and val_err < 0,
     "Trampa, comprobación: los factores 2α − β y 2β − α son conjugados, luego su producto |2α − β|² = 13 > 0 y descarta −9")

V.ok(f0_norm == x**2 + 2 * x + sp.Rational(7, 3) and "denominador $a = 3$" in _sol2 and "normalizar antes" in _sol2
     and "Confirmar que el coeficiente de $x^2$ sea $1$" not in _sol2,
     "Trampa, comprobación: no sugiere que Vieta solo valga con a = 1; se lee con el denominador a = 3 o se normaliza a x² + 2x + 7/3 = 0")

# =============================================================================================
# 4. Prácticas (respuestas.tex)
# =============================================================================================
# Gemela: 2x² + 4x + 5 = 0, (3α − β)(3β − α)
fg = 2 * x**2 + 4 * x + 5
g1, g2 = sorted(raices(fg), key=lambda z: sp.im(z), reverse=True)
V.confirmar("respuestas", "alpha", g1)
V.confirmar("respuestas", "beta", g2)
V.ok(sp.discriminant(fg, x) == -24 and vieta_ok(fg) and sp.simplify(g1 + g2) == -2 and sp.simplify(g1 * g2) == sp.Rational(5, 2),
     "gemela: discriminante −24 < 0, α + β = −2, αβ = 5/2")
vg = sp.simplify(sp.expand((3 * g1 - g2) * (3 * g2 - g1)))
V.ok(vg == 28 and vg != 13, "gemela: (3α − β)(3β − α) = 28 con las raíces explícitas; distinta de la del oficial (13)")
V.ok(sp.expand((3 * al - be) * (3 * be - al) - (9 * p_ - 3 * al**2 - 3 * be**2 + p_)) == 0
     and sp.expand((3 * al - be) * (3 * be - al) - (10 * p_ - 3 * (al**2 + be**2))) == 0
     and sp.expand((3 * al - be) * (3 * be - al) - (16 * p_ - 3 * s_**2)) == 0,
     "gemela: (3α − β)(3β − α) = 10αβ − 3(α² + β²) = 16αβ − 3(α + β)²")
V.ok(sp.simplify(g1**2 + g2**2) == -1 and 4 - 5 == -1,
     "gemela: α² + β² = 4 − 5 = −1", en=("respuestas", "\\alpha^2 + \\beta^2 = (-2)^2 - 2 \\cdot \\dfrac{5}{2} = -1"))
V.ok(sp.Rational(45, 2) + 3 == sp.Rational(51, 2) and 9 * sp.Rational(5, 2) - 3 * (-1) == sp.Rational(51, 2) != 28
     and sp.expand((3 * al - be) * (3 * be - al) - (9 * p_ - 3 * (al**2 + be**2))) == p_,
     "gemela, «Si se obtuvo 51/2»: sin el término +αβ queda 9αβ − 3(α² + β²) = 45/2 + 3")
V.ok(sp.expand(vg) == 28 and sp.simplify(g1 * g2) != 0,
     "gemela: respuesta única y entera (28); las raíces son distintas de las del oficial")

# Variación: 2x² − 9x + c = 0 con raíces α y 2α
al_v = sp.Symbol("al_v")
sol_v = sp.solve(sp.Eq(al_v + 2 * al_v, sp.Rational(9, 2)), al_v)
V.ok(sol_v == [sp.Rational(3, 2)], "variación: α + 2α = 9/2 tiene solución única α = 3/2")
V.confirmar("respuestas", "alpha", sol_v[0])
c_v = sp.solve(sp.Eq(2 * (sol_v[0] * 2 * sol_v[0]), c), c)
V.ok(c_v == [9], "variación: c/2 = α·2α = 9/2, c = 9 (único)")
V.confirmar("respuestas", "c", c_v[0])
V.ok(sp.expand((2 * x - 3) * (x - 3)) == 2 * x**2 - 9 * x + 9 and sorted(sp.solve(2 * x**2 - 9 * x + 9, x)) == [sp.Rational(3, 2), 3],
     "variación: 2x² − 9x + 9 = (2x − 3)(x − 3), raíces 3/2 y 3",
     en=("respuestas", "2x^2 - 9x + 9 = (2x - 3)(x - 3)"))
r36 = sp.roots(sp.Poly(2 * x**2 - 9 * x + 36, x), multiple=True)
V.ok(sp.simplify(sum(r36)) == sp.Rational(9, 2) and sp.simplify(sum(r36)) != 9 and 3 * 3 == 9 and 2 * (3 * 6) == 36,
     "variación, «Si se obtuvo c = 36»: α + 2α = 9 da α = 3, c = 2·(3·6) = 36; las raíces de 2x² − 9x + 36 suman 9/2, no 9")
# La suma conocida permite reducir cada factor a una sola raíz también con la gemela (3α − β)(3β − α), α + β = −2: 4α + 2 y 4β + 2
V.ok(sp.expand((3 * al - be) - (4 * al + 2) + (be + al + 2)) == 0 and sp.expand((3 * be - al) - (4 * be + 2) + (be + al + 2)) == 0
     and sp.simplify((4 * g1 + 2) * (4 * g2 + 2) - vg) == 0,
     "la vía intermedia vale igual en la gemela: (4α + 2)(4β + 2) = 28 con las raíces de 2x² + 4x + 5 = 0")
V.ok(sp.Poly(2 * x**2 - 9 * x + 18, x).degree() == 2 and sp.discriminant(2 * x**2 - 9 * x + 18, x) == 81 - 144 < 0
     and 3 + 2 * 3 == 9 and 3 * (2 * 3) == 18 and 18 != 9
     and sorted(sp.solve(2 * x**2 - 9 * x + 18, x), key=sp.im) != [3, 6],
     "variación, «Si se obtuvo c = 18»: sin dividir entre a = 2 ni en la suma ni en el producto, α + 2α = 9 da α = 3 y c = α·2α = 18; 2x² − 9x + 18 tiene discriminante −63 < 0")
V.ok(sp.discriminant(2 * x**2 - 9 * x + 9, x) == 9 and sp.Poly(2 * x**2 - 9 * x + 9, x).degree() == 2,
     "variación: c = 9 da discriminante 9 > 0 (dos raíces reales distintas, una el doble de la otra)")
# Con la raíz doble de la otra hay una sola posibilidad: ninguna otra c cumple r2 = 2·r1 o r1 = 2·r2
cs = [cc for cc in range(-40, 41) if any(
    r_[0] == 2 * r_[1] or r_[1] == 2 * r_[0]
    for r_ in [sp.roots(sp.Poly(2 * x**2 - 9 * x + cc, x), multiple=True)] if len(r_) == 2)]
V.ok(cs == [9], "variación: entre c = −40…40, solo c = 9 hace que una raíz sea el doble de la otra")

# Transferencia: x² − 5x + 3 = 0
ft = x**2 - 5 * x + 3
t1, t2 = sorted(raices(ft), reverse=True)
V.confirmar("respuestas", "alpha", t1)
V.confirmar("respuestas", "beta", t2)
V.ok(sp.discriminant(ft, x) == 13 and vieta_ok(ft) and sp.simplify(t1 + t2) == 5 and sp.simplify(t1 * t2) == 3,
     "transferencia: raíces (5 ± √13)/2, α + β = 5, αβ = 3")
S_t = sp.simplify(t1 / t2 + t2 / t1)
V.ok(S_t == sp.Rational(19, 3), "transferencia (1): α/β + β/α = 19/3 con las raíces explícitas")
V.confirmar("respuestas", "S", S_t)
P_t = sp.simplify((t1 / t2) * (t2 / t1))
V.confirmar("respuestas", "P", P_t)
V.ok(sp.simplify((t1**2 + t2**2) / (t1 * t2) - S_t) == 0 and 5**2 - 2 * 3 == 19,
     "transferencia (1): α/β + β/α = (α² + β²)/(αβ) y α² + β² = 25 − 6 = 19",
     en=("respuestas", "(1) \\M{\\dfrac{\\alpha}{\\beta} + \\dfrac{\\beta}{\\alpha} = \\dfrac{\\alpha^2 + \\beta^2}{\\alpha\\beta}}"))
nueva = 3 * x**2 - 19 * x + 3
nueva_calc = sp.Poly(sp.expand((x - t1 / t2) * (x - t2 / t1) * 3), x)
V.ok(all(sp.simplify(u - v) == 0 for u, v in zip(nueva_calc.all_coeffs(), sp.Poly(nueva, x).all_coeffs()))
     and sp.igcd(sp.igcd(3, 19), 3) == 1,
     "transferencia (2): 3(x − α/β)(x − β/α) = 3x² − 19x + 3, coeficientes enteros sin factor común",
     en=("respuestas", "x^2 - \\dfrac{19}{3}\\,x + 1 = 0 \\iff 3x^2 - 19x + 3 = 0"))
V.ok(sp.expand(x**2 - sp.Rational(19, 3) * x + 1 - nueva / 3) == 0 and sp.discriminant(nueva, x) == 325,
     "transferencia (2): x² − (19/3)x + 1 = 0 equivale a 3x² − 19x + 3 = 0 (discriminante 325)")
V.ok(sp.Poly(3 * x**2 + 19 * x + 3, x).all_coeffs()[1] == -sp.Poly(nueva, x).all_coeffs()[1]
     and sp.simplify((3 * x**2 + 19 * x + 3).subs(x, t1 / t2)) != 0,
     "transferencia, «Si se obtuvo 3x² + 19x + 3 = 0»: es la ecuación con el signo de la suma cambiado y α/β no es su raíz")
V.ok(13 not in (vg, S_t) and sp.Rational(19, 3) != 13 and 28 != 13,
     "ninguna respuesta de las prácticas (28, c = 9 con raíces 3/2 y 3, 19/3, 3x² − 19x + 3) coincide con la del oficial (13)")

# =============================================================================================
# 5. Para profundizar (profundizar.tex)
# =============================================================================================
# Recurrencia: s_n = −(b/a)s_{n−1} − (c/a)s_{n−2}
al_n, be_n = sp.symbols("alpha beta")
ok_rec = True
for polinomio in (3 * x**2 + 6 * x + 7, 2 * x**2 + 4 * x + 5, x**2 - 5 * x + 3, x**2 - 2 * x + 1, 2 * x**2 - 9 * x + 9):
    A_, B_, C_ = sp.Poly(polinomio, x).all_coeffs()
    rr = sp.roots(sp.Poly(polinomio, x), multiple=True)
    s_ = [sp.simplify(rr[0]**k + rr[1]**k) for k in range(8)]
    ok_rec &= s_[0] == 2 and sp.simplify(s_[1] + sp.Rational(B_, A_)) == 0
    for k in range(2, 8):
        ok_rec &= sp.simplify(s_[k] + sp.Rational(B_, A_) * s_[k - 1] + sp.Rational(C_, A_) * s_[k - 2]) == 0
V.ok(ok_rec, "recurrencia: s₀ = 2, s₁ = −b/a, s_n = −(b/a)s_{n−1} − (c/a)s_{n−2} para n = 2…7 en 5 cuadráticas (con complejas y raíz doble)",
     en=("profundizar", "\\M{s_n = -\\dfrac{b}{a}\\,s_{n-1} - \\dfrac{c}{a}\\,s_{n-2}}"))
V.ok(all(sp.simplify(r**2 + sp.Rational(b_, a_) * r + sp.Rational(c_, a_)) == 0
         for (a_, b_, c_) in [(3, 6, 7), (2, -9, 9)] for r in sp.roots(sp.Poly(a_ * x**2 + b_ * x + c_, x), multiple=True)),
     "cada raíz cumple α² = −(b/a)α − c/a (dividir ax² + bx + c = 0 entre a)",
     en=("profundizar", "\\alpha^2 = -\\dfrac{b}{a}\\,\\alpha - \\dfrac{c}{a}"))
V.ok(sp.simplify(al_n**n - (-b / a * al_n**(n - 1) - c / a * al_n**(n - 2)) - al_n**(n - 2) * (al_n**2 + b / a * al_n + c / a)) == 0
     and sp.simplify(be_n**n - (-b / a * be_n**(n - 1) - c / a * be_n**(n - 2)) - be_n**(n - 2) * (be_n**2 + b / a * be_n + c / a)) == 0,
     "multiplicar por α^(n−2) y β^(n−2): α^n = −(b/a)α^(n−1) − (c/a)α^(n−2) (la diferencia es α^(n−2)·(α² + (b/a)α + c/a))",
     en=("profundizar", "\\alpha^n = -\\dfrac{b}{a}\\,\\alpha^{n-1}"))
V.ok(sp.simplify((al_n**n + be_n**n) - (-b / a * (al_n**(n - 1) + be_n**(n - 1)) - c / a * (al_n**(n - 2) + be_n**(n - 2)))
                 - (al_n**(n - 2) * (al_n**2 + b / a * al_n + c / a) + be_n**(n - 2) * (be_n**2 + b / a * be_n + c / a))) == 0,
     "sumar las dos igualdades: s_n = −(b/a)s_{n−1} − (c/a)s_{n−2}",
     en=("profundizar", "sumar las igualdades"))
# Raíz conocida: la regla (otra raíz = −b/a − r = c/(ar)) vive en la Herramienta CUA.VIETA, donde se verifica; aquí solo
# se aplica a un ejemplo (más abajo) y el «Para profundizar» no la presenta como atajo nuevo con fórmula ni demostración.
_prof0 = (V.carpeta / "profundizar.tex").read_text(encoding="utf-8")
_form = _prof0[_prof0.index(r"\begin{Formula}"):_prof0.index(r"\end{Formula}")]
_dem5 = _prof0[_prof0.index(r"\Subtema{Demostración}"):_prof0.index(r"\Subtema{Aplicación al problema}")]
V.ok(r"\VerHerramienta{CUA.VIETA}" in _prof0 and "raíz conocida" in _prof0
     and "raíz conocida" not in _form and "r \ne 0" not in _form and "Si $r$ es una raíz" not in _dem5
     and "Los dos atajos salen de que cada raíz cumple la propia ecuación" not in _prof0
     and "la raíz conocida, en cambio, sale de las relaciones de Vieta" in _prof0,
     "profundizar: la raíz conocida remite a la Herramienta (sin fórmula ni demostración propias) y solo la recurrencia sale de que cada raíz cumple su ecuación")
# La remisión a CUA.VIETA para la raíz conocida va una sola vez (en el Puente), el Puente no presenta la
# raíz conocida como segundo «atajo» y el título dice que es un ejemplo.
_puente0 = _prof0[_prof0.index(r"\Puente{"):_prof0.index("La recurrencia sale")]
V.ok(_prof0.count(r"\VerHerramienta{CUA.VIETA}") == 1 and r"\VerHerramienta{CUA.VIETA}" in _puente0
     and "Dos atajos" not in _prof0 and "{Sumas de potencias y un ejemplo de raíz conocida}" in _prof0,
     "profundizar: una sola remisión a CUA.VIETA (en el Puente), un único atajo (la recurrencia) y el título anuncia la raíz conocida como ejemplo")
# Aplicación: s2 y s3 de 3x² + 6x + 7 (la pieza no calcula s₄)
rr0, rr1 = raices(f0)
sk = [sp.simplify(rr0**k + rr1**k) for k in range(5)]
V.confirmar("profundizar", "s_2", sk[2])
V.confirmar("profundizar", "s_3", sk[3])
V.ok(sk[0] == 2 and sk[1] == -2 and sk[2] == sp.Rational(-2, 3) and sk[3] == 6,
     "s₀ = 2, s₁ = −2, s₂ = −2/3, s₃ = 6 con las raíces complejas explícitas")
V.confirmar("profundizar", "alpha", r_pos)
V.confirmar("profundizar", "beta", r_neg)
V.ok(-2 * sk[1] - sp.Rational(7, 3) * sk[0] == sk[2] and -2 * sk[2] - sp.Rational(7, 3) * sk[1] == sk[3],
     "la recurrencia s_n = −2s_{n−1} − (7/3)s_{n−2} reproduce s₂ y s₃")
_prof = (V.carpeta / "profundizar.tex").read_text(encoding="utf-8")
V.ok("s_4" not in _prof, "profundizar: no calcula s₄ (no añade nada a s₂ y s₃ y no tiene anclaje en el corpus)")
# Raíz conocida: circunferencia x² + y² = 5 y recta y = 3x − 5 por (2, 1) (distinta de B2017-1-4: otra circunferencia y otro punto)
sist = sp.expand(x**2 + (3 * x - 5)**2 - 5)
V.ok(sist == 10 * x**2 - 30 * x + 20 and 2**2 + 1**2 == 5 and 3 * 2 - 5 == 1,
     "recta y = 3x − 5 y circunferencia x² + y² = 5 pasan por (2, 1); x² + (3x − 5)² = 5 ⇔ 10x² − 30x + 20 = 0",
     en=("profundizar", "x^2 + (3x - 5)^2 = 5 \\iff 10x^2 - 30x + 20 = 0"))
V.ok(sist.subs(x, 2) == 0 and 40 - 60 + 20 == 0,
     "x = 2 es raíz de 10x² − 30x + 20: 40 − 60 + 20 = 0", en=("profundizar", "es raíz: $40 - 60 + 20 = 0$"))
V.ok(sorted(sp.solve(sist, x)) == [1, 2] and -sp.Rational(-30, 10) - 2 == 1 and sp.Rational(20, 10 * 2) == 1,
     "otra raíz: −(−30)/10 − 2 = 1 (suma) y 20/(10·2) = 1 (producto); coincide con solve",
     en=[("profundizar", "La otra raíz es"), ("profundizar", "Comprobación: $\\dfrac{20}{10 \\cdot 2}")])
V.ok(3 * 1 - 5 == -2 and 1**2 + (-2)**2 == 5 and sp.expand(1**2 + (3 * 1 - 5)**2 - 5) == 0,
     "el punto (1, −2) está en la recta y = 3x − 5 y en la circunferencia: 1 + 4 = 5",
     en=[("profundizar", "El punto es"), ("profundizar", "$1^2 + (-2)^2 = 5$")])
# El ejemplo no repite el de B2017-1-4 (x² + y² = 1, recta por (−1, 0))
V.ok("x^2 + y^2 = 1" not in _prof and "(-1, 0)" not in _prof,
     "profundizar: el ejemplo no repite B2017-1-4 (circunferencia unidad, punto (−1, 0))")

# ---- «Dónde ahorra tiempo»: citas contra enunciado y clave oficial --------------------------
p17 = probs["B2017-1-4"]
tt = sp.Symbol("t", real=True)
# recta por (−1, 0) y (0, t): y = t(x + 1); x² + t²(x + 1)² = 1; raíz conocida −1; producto de raíces (t² − 1)/(t² + 1)
eq17 = sp.expand(x**2 + tt**2 * (x + 1)**2 - 1)
A17, B17, C17 = sp.Poly(eq17, x).all_coeffs()
otra = sp.simplify(C17 / A17 / (-1))
V.ok("(-1, 0)" in p17["enunciado"] and "(0, t)" in p17["enunciado"] and "x^{2} + y^{2} = 1" in p17["enunciado"]
     and sp.simplify(otra - (1 - tt**2) / (1 + tt**2)) == 0 and sp.simplify(eq17.subs(x, -1)) == 0
     and sp.simplify(-B17 / A17 + 1 - otra) == 0
     and p17["clave"].replace(" ", "").startswith("1|0|-1"),
     "cita: MEXT 2017 · Sección 1 · Pregunta 4: recta por (−1, 0) y (0, t) con x² + y² = 1; raíz −1 conocida; suma y producto dan la misma otra raíz (1 − t²)/(1 + t²) (clave oficial 1, 0, −1)")
p13 = probs["B2013-3"]
sm = sp.Symbol("m", positive=True)
q1 = x**2 - (3 + sm) * x + 2
q2 = x**2 - (3 - sm) * x + 2
sq = lambda S_: (S_**2 - 2 * 2) / 2**2  # 1/α² + 1/β² con suma S y producto 2
s_total = sp.simplify(sq(3 + sm) + sq(3 - sm))

def soluciones_13(mv):
    """Soluciones reales de |x² − 3x + 2| = mx, resueltas por casos según el signo de x² − 3x + 2."""
    out = set()
    for expr, valido in ((x**2 - 3 * x + 2 - mv * x, lambda r_: r_**2 - 3 * r_ + 2 >= 0),
                         (-(x**2 - 3 * x + 2) - mv * x, lambda r_: r_**2 - 3 * r_ + 2 <= 0)):
        for r_ in sp.roots(sp.Poly(expr, x), multiple=True):
            if r_.is_real and valido(r_):
                out.add(sp.nsimplify(r_))
    return out


def sumas_13(mv):
    return sum(1 / r_**2 for r_ in soluciones_13(mv))


mv_ = sp.Rational(1, 10)
raices_q = set(sp.roots(sp.Poly(q1.subs(sm, mv_), x), multiple=True)) | set(sp.roots(sp.Poly(q2.subs(sm, mv_), x), multiple=True))
V.ok("|x^2 - 3x + 2| = mx" in p13["enunciado"] and sp.simplify(s_total - (sm**2 + 5) / 2) == 0
     and sp.Poly(q1, x).all_coeffs()[2] == 2 and sp.Poly(q2, x).all_coeffs()[2] == 2
     and len(soluciones_13(mv_)) == 4 and soluciones_13(mv_) == {sp.nsimplify(r_) for r_ in raices_q}
     and sp.simplify(sumas_13(mv_) - (mv_**2 + 5) / 2) == 0
     and "\\dfrac{1}{2}(m^2 + 5)" in p13["clave"],
     "cita: MEXT 2013 · Sección 3, las cuatro soluciones son las raíces de x² − (3 ± m)x + 2 = 0; 1/α² + 1/β² = (S² − 4)/4 con S = 3 ± m; la suma da (m² + 5)/2 (clave oficial)")
p23 = probs["B2023-1-4"]
cub = x**3 - 3 * x**2 + 1
rec = (1 - (-3)) / sp.Integer(3 - (-1)) * (x - 3) + 1
corte = sp.expand(cub - rec)
V.ok("y = x^{3} - 3x^{2} + 1" in p23["enunciado"] and sp.Poly(corte, x).all_coeffs() == [1, -3, -1, 3]
     and sorted(sp.solve(corte, x)) == [-1, 1, 3] and 3 + (-1) + 1 == 3 and rec.subs(x, 1) == -1
     and p23["clave"].replace(" ", "") == "(1,-1)",
     "cita: MEXT 2023 · Sección 1 · Pregunta 4, cúbica x³ − 3x² + 1 y la recta por (3, 1) y (−1, −3): tercera abscisa 3 − (3 + (−1)) = 1, punto (1, −1) (clave oficial)")

# Los cuatro problemas de la reducción por la propia ecuación (B2014-1-1 no se cita aquí: la Herramienta lo verifica)
# B2008-1-2: x³ ≡ −1 y x^2007 ≡ −1 módulo x² − x + 1 (cada raíz cumple x² = x − 1)
p08 = probs["B2008-1-2"]
V.ok("x^3" in p08["enunciado"] and "x^2 - x + 1" in p08["enunciado"]
     and sp.rem(x**3, x**2 - x + 1, x) == -1 and sp.rem(sp.Poly(x**2007, x), sp.Poly(x**2 - x + 1, x)).as_expr() == -1
     and p08["clave"].replace(" ", "") == "-1|-1",
     "cita: MEXT 2008 · Sección 1 · Pregunta 2, restos de x³ y x^2007 entre x² − x + 1: −1 y −1, con la raíz que cumple x² = x − 1 (clave oficial)")
# B2010-2: con x² = −2x + 2, P = x³ + x² + ax + 1 = (4 + a)x − 1; racional para a = −4 y entonces vale −1
p10 = probs["B2010-2"]
_ap = sp.Symbol("a_p")
_Pred = sp.rem(sp.Poly(x**3 + x**2 + _ap * x + 1, x), sp.Poly(x**2 + 2 * x - 2, x)).as_expr()
V.ok("x^3 + x^2 + ax + 1" in p10["enunciado"] and sp.expand(_Pred - ((4 + _ap) * x - 1)) == 0
     and sp.solve(4 + _ap, _ap) == [-4] and _Pred.subs(_ap, -4) == -1
     and p10["clave"].replace(" ", "") == "-4|-1",
     "cita: MEXT 2010 · Problema 2, x³ + x² + ax + 1 reducido con x² + 2x − 2 = 0 queda (4 + a)x − 1: racional si a = −4, y vale −1 (clave oficial)")
# B2009-1-1: ω² + ω + 1 = 0 ⇒ ω³ = 1; ω^10 + ω^5 + 3 = ω + ω² + 3 = 2
p09 = probs["B2009-1-1"]
_w = sp.Rational(-1, 2) + sp.sqrt(3) / 2 * sp.I
V.ok("x^2 + x + 1 = 0" in p09["enunciado"] and sp.simplify(_w**2 + _w + 1) == 0 and sp.simplify(_w**3 - 1) == 0
     and sp.simplify(_w**10 + _w**5 + 3 - 2) == 0 and p09["clave"].strip() == "2",
     "cita: MEXT 2009 · Sección 1 · Pregunta 1, ω² + ω + 1 = 0 ⇒ ω³ = 1 y ω^10 + ω^5 + 3 = ω + ω² + 3 = 2 (clave oficial)")
# B2024-2 (3): x³ − 2x² − 2x + 1 = (x + 1)(x² − 3x + 1); α² = 3α − 1 ⇒ α³ = 8α − 3; b = 1/3 y c = 8/3
p24b = probs["B2024-2"]
_bb, _cc = sp.symbols("b_b c_c")
_f = x**3 - 2 * x**2 - 2 * x + 1
_red = sp.rem(sp.Poly(_bb * x**3 - _cc * x + 1, x), sp.Poly(x**2 - 3 * x + 1, x)).as_expr()
V.ok("f_a(x) = x^{3} + 2ax^{2} + 2ax + 1" in p24b["enunciado"] and sp.expand(_f - (x + 1) * (x**2 - 3 * x + 1)) == 0
     and sp.solve([sp.Poly(_red, x).coeff_monomial(x), sp.Poly(_red, x).coeff_monomial(1)], [_bb, _cc]) == {_bb: sp.Rational(1, 3), _cc: sp.Rational(8, 3)}
     and "\\dfrac{1}{3}" in p24b["clave"] and "\\dfrac{8}{3}" in p24b["clave"],
     "cita: MEXT 2024 · Problema 2 (3), las raíces no enteras de x³ − 2x² − 2x + 1 cumplen x² = 3x − 1; bx³ − cx + 1 se reduce a (8b − c)x − 3b + 1: b = 1/3 y c = 8/3 (clave oficial)")
V.ok(all(r"\VerProblema{" + q + "}" in _prof for q in ("B2008-1-2", "B2010-2", "B2009-1-1", "B2024-2"))
     and r"\VerHerramienta{ALG.PMIN}" in _prof,
     "profundizar: el cuarto punto de «Dónde ahorra tiempo» cita B2008-1-2, B2010-2, B2009-1-1 y B2024-2 y remite a la Herramienta ALG.PMIN")

# Extensión de la Estrategia (§8, nivel 2: 4–6 líneas). Calibrado con la vista previa: 660 caracteres de
# fuente ocupan 7 líneas; para que quepa en 6 se fija un tope de fuente de 560 caracteres y se exige que diga
# «cómo procedemos» (§4.4) sin repetir la Solución con «Procedemos así».
_sol = (V.carpeta / "solucion.tex").read_text(encoding="utf-8")
_est = _sol[_sol.index(r"\begin{Estrategia}") + len(r"\begin{Estrategia}"):_sol.index(r"\end{Estrategia}")].strip()
V.ok(len(_est) <= 560 and "Procedemos así" not in _est and "se desarrolla el producto" in _est
     and r"\VerHerramienta{CUA.VIETA}" in _est,
     f"Estrategia de nivel 2 en ≤ 6 líneas: {len(_est)} caracteres de fuente (tope 560)")

# =============================================================================================
# 6. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
import re  # noqa: E402


def _num(tok):
    """Casilla de una clave del CSV como número cuando es entero, decimal o \\dfrac{p}{q}; si no, la cadena."""
    tok = tok.replace(" ", "")
    m_ = re.fullmatch(r"(-?)\\dfrac\{(\d+)\}\{(\d+)\}", tok)
    if m_:
        return sp.Rational(int(m_[2]), int(m_[3])) * (-1 if m_[1] else 1)
    return sp.Rational(tok) if re.fullmatch(r"-?\d+(\.\d+)?", tok) else tok


claves_num = {i_: [_num(c_.strip()) for c_ in r_["clave"].split("|")] for i_, r_ in probs.items() if i_ != "B2007-1-5"}


def repite_clave(valores):
    """Oficiales (anteriores o posteriores) cuya clave tiene exactamente estas casillas (mismo conjunto)."""
    mios = {sp.nsimplify(v_) for v_ in valores}
    return [i_ for i_, cl_ in claves_num.items() if set(cl_) == mios]


kk = sp.Symbol("kk", real=True)
an = sp.Symbol("an", nonzero=True)             # raíz genérica no nula
xc = sp.Symbol("xc")                           # incógnita compleja

# --- Combinada: CUA.VIETA (producto 1 ⇒ β = 1/α) + ALG.SIM (potencias de α + 1/α)
fcm = x**2 - 7 * x + 1
rc1, rc2 = sp.solve(fcm, x)                                      # (7 ± 3√5)/2, reales y positivas
V.ok(sp.simplify(rc1 + rc2) == 7 and sp.simplify(rc1 * rc2) == 1 and sp.Poly(fcm, x).all_coeffs() == [1, -7, 1],
     "combinada (1): con los coeficientes 1, −7 y 1, α + β = 7 y αβ = 1/1 = 1 (comprobado con las raíces explícitas)",
     en=("respuestas:combinada", r"\alpha + \beta = 7, \qquad \alpha\beta = \dfrac{1}{1} = 1"))
V.ok(sp.simplify(rc2 - 1 / rc1) == 0 and sp.simplify(rc1 - 1 / rc2) == 0 and fcm.subs(x, 0) != 0
     and sp.simplify((an * (1 / an) - 1)) == 0,
     "combinada (1): αβ = 1 ⇔ β = 1/α (α ≠ 0 porque 0 no es solución); con las raíces, β = 1/α y α = 1/β",
     en=("respuestas:combinada", r"\alpha\beta = 1 \iff \beta = \dfrac{1}{\alpha}"))
V.ok(sp.discriminant(fcm, x) == (-7)**2 - 4 * 1 * 1 == 45 > 0 and rc1 > 0 and rc2 > 0 and 7 > 0 and 1 > 0
     and rc1.is_real and rc2.is_real,
     "combinada (1): D = 45 > 0, soluciones reales; suma 7 y producto 1 positivos ⇒ ambas positivas",
     en=("respuestas:combinada", "Discriminante: $(-7)^2"))
V.ok(sp.simplify(rc1 + 1 / rc1 - 7) == 0 and sp.simplify(rc1 + rc2 - (rc1 + 1 / rc1)) == 0,
     "combinada (2): t = α + 1/α = α + β = 7",
     en=("respuestas:combinada", r"(2) \M{t = \alpha + \dfrac{1}{\alpha}"))
V.ok(sp.expand((an + 1 / an)**2 - (an**2 + 2 + 1 / an**2)) == 0 and sp.simplify(an**2 + 1 / an**2 - ((an + 1 / an)**2 - 2)) == 0
     and sp.simplify(rc1**2 + 1 / rc1**2) == 49 - 2 == 47,
     "combinada (2): t² = α² + 2 + 1/α², de donde α² + 1/α² = t² − 2 = 47 (también con la raíz explícita)",
     en=("respuestas:combinada", r"t^2 = \alpha^2 + 2 + \dfrac{1}{\alpha^2}"))
V.ok(sp.expand((an + 1 / an)**3 - (an**3 + 3 * an + 3 / an + 1 / an**3)) == 0
     and sp.simplify(an**3 + 1 / an**3 - ((an + 1 / an)**3 - 3 * (an + 1 / an))) == 0
     and sp.simplify(rc1**3 + 1 / rc1**3) == 7**3 - 3 * 7 == 343 - 21 == 322,
     "combinada (2): t³ = α³ + 3α + 3/α + 1/α³, de donde α³ + 1/α³ = t³ − 3t = 322 (también con la raíz explícita)",
     en=("respuestas:combinada", r"t^3 = \alpha^3 + 3\alpha"))
V.ok(sp.expand((an**2 + 1 / an**2)**2 - (an**4 + 2 + 1 / an**4)) == 0 and 47**2 == 2209 and 47**2 - 2 == 2207
     and sp.simplify(rc1**4 + 1 / rc1**4) == 2207 == sp.simplify(rc2**4 + 1 / rc2**4),
     "combinada (2): (α² + 1/α²)² = α⁴ + 2 + 1/α⁴, de donde α⁴ + 1/α⁴ = 47² − 2 = 2207 (también con las raíces explícitas)",
     en=("respuestas:combinada", r"\left(\alpha^2 + \dfrac{1}{\alpha^2}\right)^2"))
sn = [sp.simplify(rc1**m_ + rc1**(-m_)) for m_ in range(5)]
V.ok(all(sp.simplify(rc**2 - (7 * rc - 1)) == 0 for rc in (rc1, rc2))
     and all(sp.simplify(sn[m_] - (7 * sn[m_ - 1] - sn[m_ - 2])) == 0 for m_ in range(2, 5))
     and 7 * 47 - 7 == 322 and 7 * 322 - 47 == 2207 and sn[1:] == [7, 47, 322, 2207],
     "combinada (2): s_n = α^n + 1/α^n cumple s_n = 7s_{n−1} − s_{n−2} (α² = 7α − 1): 7, 47, 322, 2207",
     en=("respuestas:combinada", r"Comprobación: $s_n = \alpha^n"))
V.ok(7**3 - 7 == 336 != 322 and 47**2 == 2209 != 2207 and sp.expand((an + 1 / an)**3 - (an**3 + 1 / an**3 + 3 * (an + 1 / an))) == 0,
     "combinada, «Si se obtuvo 336» y «Si se obtuvo 2209»: t³ − t = 336 omite el 3 de 3t; 47² = 2209 omite el −2")
V.ok(repite_clave([47, 322, 2207]) == [] and repite_clave([47]) == [] and repite_clave([322]) == []
     and repite_clave([2207]) == [] and repite_clave([1, 7]) == [],
     "combinada: las respuestas (1, 47, 322, 2207) no son la clave de ningún oficial, y ninguna es el 13 del oficial")

# --- Inversa: 3x² + kx + 7 = 0 con (2α − β)(2β − α) = 19
finv = 3 * x**2 + kk * x + 7
ri1, ri2 = sp.solve(finv, x)
V.ok(sp.simplify(ri1 + ri2 + kk / 3) == 0 and sp.simplify(ri1 * ri2 - sp.Rational(7, 3)) == 0,
     "inversa (1): α + β = −k/3 y αβ = 7/3 (con las raíces simbólicas de 3x² + kx + 7)",
     en=("respuestas:inversa", r"\alpha + \beta = -\dfrac{k}{3}, \qquad \alpha\beta = \dfrac{7}{3}"))
V.ok(sp.expand((2 * al - be) * (2 * be - al) - (9 * al * be - 2 * (al + be)**2)) == 0
     and sp.simplify((2 * ri1 - ri2) * (2 * ri2 - ri1) - (9 * ri1 * ri2 - 2 * (ri1 + ri2)**2)) == 0,
     "inversa (1): (2α − β)(2β − α) = 9αβ − 2(α + β)², también con las raíces simbólicas",
     en=("respuestas:inversa", r"(2\alpha - \beta)(2\beta - \alpha) = 9\alpha\beta - 2(\alpha + \beta)^2"))
V.ok(sp.simplify(9 * sp.Rational(7, 3) - 2 * (-kk / 3)**2 - (21 - 2 * kk**2 / 9)) == 0
     and sp.simplify((2 * ri1 - ri2) * (2 * ri2 - ri1) - (21 - 2 * kk**2 / 9)) == 0 and 9 * sp.Rational(7, 3) == 21,
     "inversa (1): 9αβ − 2(α + β)² = 9·7/3 − 2(−k/3)² = 21 − 2k²/9 (comprobado con las raíces simbólicas)",
     en=("respuestas:inversa", r"9 \cdot \dfrac{7}{3} - 2\left(-\dfrac{k}{3}\right)^2"))
ks = sp.solve(sp.Eq(21 - 2 * kk**2 / 9, 19), kk)
V.ok(sorted(ks) == [-3, 3] and sp.solve(sp.Eq(kk**2, 9), kk) == ks and 2 * 9 == 18,
     "inversa (1): 21 − 2k²/9 = 19 ⇔ k² = 9 ⇔ k = ±3",
     en=("respuestas:inversa", r"21 - \dfrac{2k^2}{9} = 19 \iff k^2 = 9"))
V.ok(all(sp.simplify((2 * r1_ - r2_) * (2 * r2_ - r1_) - 19) == 0
         for kv in (3, -3) for r1_, r2_ in [sp.solve(finv.subs({kk: kv, x: xc}), xc)])
     and all(len(sp.solve(sp.Eq(21 - 2 * kk**2 / 9, val_), kk)) == nsol_ for val_, nsol_ in ((19, 2), (21, 1), (25, 0), (20, 2), (-5, 2)))
     and sp.maximum(21 - 2 * kk**2 / 9, kk, sp.S.Reals) == 21 and sp.solve(sp.Eq(21 - 2 * kk**2 / 9, 21), kk) == [0],
     "inversa (1): con k = ±3 el producto vale 19; la expresión 21 − 2k²/9 tiene máximo 21 (k = 0): "
     "dos valores de k para 19, uno para 21 y ninguno para 25",
     en=("respuestas:inversa", "Hay dos valores: la expresión solo depende de"))
V.ok(sp.simplify(finv.subs(kk, -kk).subs(x, -x) - finv) == 0 and sp.simplify((21 - 2 * kk**2 / 9) - (21 - 2 * (-kk)**2 / 9)) == 0,
     "inversa, «Si se obtuvo k = 3 solamente»: 3x² − kx + 7 en x equivale a 3x² + kx + 7 en −x (soluciones opuestas) y el valor depende de k²")
V.ok(sp.discriminant(finv, x) == kk**2 - 4 * 3 * 7 and all(sp.discriminant(finv.subs(kk, kv), x) == 9 - 84 == -75 < 0 for kv in (3, -3)),
     "inversa (2): D = k² − 4·3·7 = 9 − 84 = −75 < 0 con k = 3 y con k = −3",
     en=("respuestas:inversa", "(2) Discriminante: $D = k^2 - 4"))
al3 = (-3 + 5 * sp.sqrt(3) * sp.I) / 6
be3 = (-3 - 5 * sp.sqrt(3) * sp.I) / 6
V.ok(sp.simplify(finv.subs(kk, 3).subs(x, al3)) == 0 and sp.simplify(finv.subs(kk, 3).subs(x, be3)) == 0
     and sp.simplify(2 * al3 - be3 - (-3 + 15 * sp.sqrt(3) * sp.I) / 6) == 0
     and sp.simplify(sp.expand((2 * al3 - be3) * (2 * be3 - al3)) - 19) == 0
     and sp.Rational((-3)**2 + 15**2 * 3, 36) == sp.Rational(684, 36) == 19,
     "inversa (2): con k = 3, α = (−3 + 5√3 i)/6 y β = (−3 − 5√3 i)/6 son soluciones (√−75 = 5√3 i), 2α − β y 2β − α son conjugados "
     "y (2α − β)(2β − α) = ((−3)² + 15²·3)/36 = 684/36 = 19",
     en=[("respuestas:inversa", "Comprobación con $k = 3$"), ("respuestas:inversa", r"2\alpha - \beta = \dfrac{-3 + 15"),
         ("respuestas:inversa", r"(2\alpha - \beta)(2\beta - \alpha) = \dfrac{(-3)^2")])
V.ok(repite_clave([3, -3]) == [] and repite_clave([3]) == [] and repite_clave([-75]) == [] and repite_clave([3, -3, -75]) == [],
     "inversa: las respuestas (k = ±3, D = −75) no son la clave de ningún oficial")


V.fin()
