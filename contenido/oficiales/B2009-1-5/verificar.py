"""Verificación de MEXT 2009 · Sección 1 · Pregunta 5 (B2009-1-5).

Comprueba la reducción de fracciones conjugadas a 2/cos²θ = 6, la obtención de tan θ = √2
con justificación de dominio y signo en (0, π/2), la generalización en k > 2, la Trampa y
las tres prácticas (verificando existencia de θ y no repetición de respuestas de TRI.PIT).

Uso:  python contenido/oficiales/B2009-1-5/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
th, k, t = V.simbolos("theta k t")
R = sp.Rational

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
s, c = sp.sin(th), sp.cos(th)
lhs = 1 / (1 - s) + 1 / (1 + s)
V.exento("solucion", "Como $0 < \\theta < \\dfrac{\\pi}{2}$, se tiene", "dominio en el primer cuadrante: 0 < sin θ < 1, 0 < cos θ < 1")
V.ok(sp.trigsimp(lhs - 2 / (1 - s**2)) == 0 and sp.trigsimp(2 / (1 - s**2) - 2 / c**2) == 0,
     "suma de conjugados: 1/(1 - sin θ) + 1/(1 + sin θ) = 2/(1 - sin²θ) = 2/cos²θ",
     en=[("solucion", "\\Ini{\\dfrac{1}{1 - \\sin\\theta} + \\dfrac{1}{1 + \\sin\\theta}}"),
         ("solucion", "\\Sig{= \\dfrac{2}{1 - \\sin^2\\theta} = \\dfrac{2}{\\cos^2\\theta}}")])
c2 = sp.solve(sp.Eq(2 / t, 6), t)[0]  # t = cos²θ
V.ok(c2 == R(1, 3) and 1 / c2 == 3,
     "2/cos²θ = 6 ⇔ 1/cos²θ = 3 (cos θ ≠ 0)",
     en=("solucion", "\\dfrac{2}{\\cos^2\\theta} = 6 \\iff \\dfrac{1}{\\cos^2\\theta} = 3"))
tan2 = sp.solve(sp.Eq(1 + t, 3), t)[0]
V.ok(tan2 == 2 and sp.trigsimp(1 + sp.tan(th)**2 - 1 / c**2) == 0,
     "1 + tan²θ = 3 ⇔ tan²θ = 2",
     en=("solucion", "1 + \\tan^2\\theta = 3 \\iff \\tan^2\\theta = 2"))
tan_val = sp.sqrt(tan2)
th_sol = sp.atan(tan_val)
V.ok(tan_val == sp.sqrt(2) and 0 < float(th_sol) < float(sp.pi / 2)
     and sp.simplify(lhs.subs(th, th_sol) - 6) == 0
     and sp.simplify(sp.cos(th_sol)**2 - R(1, 3)) == 0
     and sp.simplify(sp.sin(th_sol)**2 - R(2, 3)) == 0,
     "en (0, π/2), tan θ = √2 > 0; comprobación cos²θ = 1/3, sin²θ = 2/3, suma = 6",
     en=[("solucion", "Como $0 < \\theta < \\dfrac{\\pi}{2}$ (primer cuadrante)"),
         ("solucion", "Comprobación: $\\cos^2\\theta = \\dfrac{1}{1 + (\\sqrt{2})^2}")])

# Clave oficial
V.clave([tan_val])

# =============================================================================================
# 2. Discusión y Trampa
# =============================================================================================
tan_gen = sp.sqrt((k - 2) / 2)
V.ok(sp.simplify(tan_gen.subs(k, 6) - sp.sqrt(2)) == 0
     and sp.simplify(2 / (1 / (1 + tan_gen**2)) - k) == 0,
     "Discusión: para 2/cos²θ = k (k > 2), tan θ = √((k − 2)/2); con k = 6 da √2",
     en=("solucion", "\\tan\\theta = \\sqrt{\\dfrac{k - 2}{2}}"))
V.ok(sp.simplify(lhs.subs(th, sp.pi / 3) - 8) == 0,
     "Trampa: tan θ = √3 (θ = π/3) da 1/(1 - √3/2) + 1/(1 + √3/2) = 8 ≠ 6")

# Discusión: caso k = 2 (la ecuación exige cos²θ = 1, es decir sin θ = 0) y k < 2 (sin solución)
malla = [sp.pi / 2 * i / 2000 for i in range(1, 2000)]  # puntos de (0, π/2)
V.ok(sp.solve(sp.Eq(2 / t, 2), t) == [1]
     and sp.simplify(1 - c**2 - s**2) == 0   # cos²θ = 1 ⇒ sin²θ = 1 − cos²θ = 0
     and all(float((2 / c**2).subs(th, a)) > 2 for a in malla),
     "Discusión: k = 2 ⇒ cos²θ = 1 ⇒ sin θ = 0 (θ = nπ), sin solución en (0, π/2); 2/cos²θ > 2 en todo (0, π/2)")

# Método alternativo: cos²θ = 1/3, sin²θ = 2/3, tan²θ = sin²θ/cos²θ = 2 (una sola raíz al final)
cos2_alt, sin2_alt = R(1, 3), 1 - R(1, 3)
V.ok(sin2_alt == R(2, 3) and sin2_alt / cos2_alt == 2 and sp.sqrt(sin2_alt / cos2_alt) == sp.sqrt(2)
     and sp.sqrt(cos2_alt) == 1 / sp.sqrt(3) and sp.sqrt(sin2_alt) == sp.sqrt(2) / sp.sqrt(3)
     and sp.simplify(sp.sqrt(sin2_alt) / sp.sqrt(cos2_alt) - sp.sqrt(2)) == 0,
     "método alternativo: tan²θ = (2/3)/(1/3) = 2; cos θ = 1/√3, sin θ = √2/√3 en (0, π/2)")

# Citas de la Discusión contra datos/problemas.csv
r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# B2008-1-1: √(6 + √a) + √(6 − √a) = √14; al elevar al cuadrado aparece (6 + √a)(6 − √a) = 36 − a
a_ = V.simbolos("a")[0]
e08 = r_csv["B2008-1-1"]
V.ok(r"\sqrt{6 + \sqrt{a}} + \sqrt{6 - \sqrt{a}} = \sqrt{14}" in e08["enunciado"] and e08["clave"].strip() == "35"
     and sp.expand((6 + sp.sqrt(a_)) * (6 - sp.sqrt(a_)) - (36 - a_)) == 0
     and sp.expand((sp.sqrt(6 + sp.sqrt(35)) + sp.sqrt(6 - sp.sqrt(35)))**2 - 14).simplify() == 0,
     "cita B2008-1-1: suma de radicales conjugados; al elevar al cuadrado aparece (6 + √a)(6 − √a) = 36 − a (a = 35)")
# B2014-1-1: hermana (sin θ ± cos θ)² = 1 ± 2 sin θ cos θ; clave √2/4
e14 = r_csv["B2014-1-1"]
V.ok(r"\sin\theta" in e14["enunciado"] and r"\cos\theta" in e14["enunciado"]
     and "two solutions" in e14["enunciado"] and r"\dfrac{\sqrt{2}}{4}" in e14["clave"]
     and sp.trigsimp((s + c)**2 - (1 + 2 * s * c)) == 0 and sp.trigsimp((s - c)**2 - (1 - 2 * s * c)) == 0,
     "cita B2014-1-1: las raíces son sin θ y cos θ y la clave usa (sin θ + cos θ)² = 1 + 2 sin θ cos θ")
# B2015-1-2: cos θ > 0 y sin θ < 0 dados con signos explícitos fijan el cuadrante (θ en el cuarto)
e15 = r_csv["B2015-1-2"]
V.ok(r"\cos \theta = \sqrt" in e15["enunciado"] and r"\sin \theta = -\sqrt" in e15["enunciado"]
     and r"\dfrac{15}{4}" in e15["clave"],
     "cita B2015-1-2: signos de cos θ (+) y sin θ (−) dados en el enunciado fijan el cuadrante de θ")

# =============================================================================================
# 3. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# Oficiales del sub-tema TRI.PIT: B2009-1-5 (√2) y B2014-1-1 (√2/4)
claves_subtema = {sp.sqrt(2), sp.sqrt(2) / 4}

# Gemela: suma = 12 en (0, π/2) ⇒ tan θ = √5 (irracional, como la clave √2 del oficial)
from claves_oficiales import clave_de_algun_oficial, casilla_de_algun_oficial  # noqa: E402
V.exento("respuestas", "En $0 < \\theta < \\dfrac{\\pi}{2}$ vale", "dominio en (0, π/2)")
c2_g = sp.solve(sp.Eq(2 / t, 12), t)[0]  # t = cos²θ
tan2_g = sp.solve(sp.Eq(1 + t, 1 / c2_g), t)[0]
tan_g = sp.sqrt(tan2_g)
th_g = sp.atan(tan_g)
V.ok(c2_g == R(1, 6) and tan2_g == 5 and tan_g == sp.sqrt(5)
     and 0 < float(th_g) < float(sp.pi / 2)
     and sp.simplify(lhs.subs(th, th_g) - 12) == 0
     and sp.simplify(sp.cos(th_g)**2 - R(1, 6)) == 0
     and sp.simplify(lhs.subs(th, sp.atan(sp.sqrt(6))) - 14) == 0,
     "gemela: 2/cos²θ = 12 ⇔ 1/cos²θ = 6 ⇔ tan²θ = 5 ⇔ tan θ = √5 en (0, π/2); comprobación cos²θ = 1/6; √6 da 14 ≠ 12",
     en=[("respuestas:gemela", "\\dfrac{1}{1 - \\sin\\theta} + \\dfrac{1}{1 + \\sin\\theta} = \\dfrac{2}{1 - \\sin^2\\theta}"),
         ("respuestas", "En el dominio $\\cos\\theta \\neq 0$: $\\dfrac{2}{\\cos^2\\theta} = 12"),
         ("respuestas", "$1 + \\tan^2\\theta = 6 \\iff \\tan^2\\theta = 5$"),
         ("respuestas", "Como $0 < \\theta < \\dfrac{\\pi}{2}$, $\\tan\\theta > 0$, luego $\\tan\\theta = \\sqrt{5}$")])
V.ok(not clave_de_algun_oficial(tan_g) and not casilla_de_algun_oficial(tan_g) and tan_g not in claves_subtema,
     "gemela: √5 no es la clave ni una casilla de ningún oficial (scripts/claves_oficiales.py)")

# Variación: 1/(1-cos θ) + 1/(1+cos θ) = 8 en (π/2, π) ⇒ tan θ = -√3/3
V.exento("respuestas", "En $\\dfrac{\\pi}{2} < \\theta < \\pi$ se tiene", "dominio en el segundo cuadrante (π/2, π)")
lhs_v = 1 / (1 - c) + 1 / (1 + c)
th_v = R(5, 6) * sp.pi
tan_v = sp.tan(th_v)
V.ok(sp.trigsimp(lhs_v - 2 / s**2) == 0
     and float(sp.pi / 2) < float(th_v) < float(sp.pi)
     and sp.simplify(lhs_v.subs(th, th_v) - 8) == 0
     and sp.simplify(tan_v + sp.sqrt(3) / 3) == 0
     and tan_v not in claves_subtema,
     "variación: 2/sin²θ = 8 en (π/2, π) ⇒ θ = 5π/6, tan θ = −√3/3 < 0 (distinta de oficiales)",
     en=[("respuestas", "\\dfrac{1}{1 - \\cos\\theta} + \\dfrac{1}{1 + \\cos\\theta} = \\dfrac{2}{1 - \\cos^2\\theta}"),
         ("respuestas", "Con $\\sin\\theta \\neq 0$: $\\dfrac{2}{\\sin^2\\theta} = 8"),
         ("respuestas", "Con $\\sin\\theta, \\cos\\theta \\neq 0$: $1 + \\dfrac{1}{\\tan^2\\theta} = 4"),
         ("respuestas", "Como $\\dfrac{\\pi}{2} < \\theta < \\pi$ (segundo cuadrante)")])

# Transferencia: sin θ - cos θ = 1/5 en (0, π/2) ⇒ sin θ cos θ = 12/25, sin θ + cos θ = 7/5
V.ok(2 - R(1, 5)**2 == R(49, 25) and sp.sqrt(R(49, 25)) == R(7, 5),
     "transferencia, vía corta: (sin θ + cos θ)² = 2 − (sin θ − cos θ)² = 2 − 1/25 = 49/25",
     en=("respuestas", "Calculamos el cuadrado de la suma"))
s_tr, c_tr = R(4, 5), R(3, 5)
th_tr = sp.asin(s_tr)
prod_tr = s_tr * c_tr
sum_tr = s_tr + c_tr
V.ok(s_tr**2 + c_tr**2 == 1 and s_tr - c_tr == R(1, 5)
     and 0 < float(th_tr) < float(sp.pi / 2)
     and prod_tr == R(12, 25) and sum_tr == R(7, 5)
     and prod_tr not in claves_subtema and sum_tr not in claves_subtema,
     "transferencia: existe θ ∈ (0, π/2) con sin θ = 4/5, cos θ = 3/5; sin θ cos θ = 12/25 y sin θ + cos θ = 7/5",
     en=[("respuestas", "Elevamos al cuadrado $\\sin\\theta - \\cos\\theta = \\dfrac{1}{5}$"),
         ("respuestas", "2\\sin\\theta\\cos\\theta = 1 - \\dfrac{1}{25}"),
         ("respuestas", "Calculamos el cuadrado de la suma"),
         ("respuestas", "Como $0 < \\theta < \\dfrac{\\pi}{2}$, se tiene $\\sin\\theta > 0$")])

# =============================================================================================
# 4. Prácticas adicionales: combinada (TRI.PIT con LOG.PROP) e inversa (la condición sobre k)
# =============================================================================================
malla_ang = [sp.pi / 2 * R(i, 40) for i in range(1, 40)]  # θ en (0, π/2)

# Combinada: log₂(1 − sin θ) + log₂(1 + sin θ) = −4, 0 < θ < π/2 ⇒ cos θ = 1/4, tan θ = √15
EC = "respuestas:combinada"
V.ok(all(float((1 - s).subs(th, a)) > 0 and float((1 + s).subs(th, a)) > 0 for a in malla_ang)
     and all(0 < float(s.subs(th, a)) < 1 for a in malla_ang),
     "combinada: en (0, π/2) es 0 < sin θ < 1, luego 1 ± sin θ > 0 y los dos logaritmos existen",
     en=(EC, "luego $1 - \\sin\\theta > 0$"))
V.ok(all(abs(float(sp.N((sp.log(1 - s, 2) + sp.log(1 + s, 2) - sp.log((1 - s) * (1 + s), 2)).subs(th, a), 30))) < 1e-20
         for a in malla_ang),
     "combinada: log₂(1 − sin θ) + log₂(1 + sin θ) = log₂[(1 − sin θ)(1 + sin θ)] en 39 puntos de (0, π/2)",
     en=(EC, "Sean $u = 1 - \\sin\\theta$ y $v = 1 + \\sin\\theta$"))
V.ok(sp.expand((1 - s) * (1 + s) - (1 - s**2)) == 0 and sp.trigsimp(1 - s**2 - c**2) == 0,
     "combinada: (1 − sin θ)(1 + sin θ) = 1 − sin²θ = cos²θ",
     en=(EC, "uv = (1 - \\sin\\theta)(1 + \\sin\\theta) = 1 - \\sin^2\\theta = \\cos^2\\theta"))
th_c = sp.acos(R(1, 4))
V.ok(0 < float(th_c) < float(sp.pi / 2)
     and sp.simplify(sp.log(sp.cos(th_c)**2, 2) + 4) == 0
     and sp.simplify(sp.log(1 - sp.sin(th_c), 2) + sp.log(1 + sp.sin(th_c), 2) + 4) == 0,
     "combinada: θ = arccos(1/4) está en (0, π/2) y cumple log₂(cos²θ) = −4, es decir, la ecuación original",
     en=(EC, "La ecuación queda"))
V.ok(sp.solve(sp.log(sp.Symbol("u", positive=True), 2) + 4, sp.Symbol("u", positive=True)) == [R(1, 16)]
     and R(2)**-4 == R(1, 16),
     "combinada: log₂ u = −4 ⇔ u = 2⁻⁴ = 1/16",
     en=(EC, "\\cos^2\\theta = 2^{-4}"))
V.ok(sp.cos(th_c) == R(1, 4) and sp.cos(th_c) > 0 and sp.solve(sp.Eq(sp.Symbol("w", real=True)**2, R(1, 16)), sp.Symbol("w", real=True)) == [-R(1, 4), R(1, 4)],
     "combinada: cos²θ = 1/16 da cos θ = ±1/4; con cos θ > 0 en (0, π/2), cos θ = 1/4",
     en=(EC, "es $\\cos\\theta > 0$, luego"))
V.ok(1 - R(1, 16) == R(15, 16) and sp.simplify(sp.sin(th_c) - sp.sqrt(15) / 4) == 0 and sp.sin(th_c) > 0 and sp.sqrt(R(15, 16)) == sp.sqrt(15) / 4,
     "combinada: sin²θ = 1 − 1/16 = 15/16 y sin θ = √15/4 > 0",
     en=(EC, "\\sin^2\\theta = 1 - \\dfrac{1}{16}"))
tan_c = sp.tan(th_c)
V.ok(sp.simplify(tan_c - sp.sqrt(15)) == 0 and (sp.sqrt(15) / 4) / R(1, 4) == sp.sqrt(15)
     and sp.simplify(1 + tan_c**2 - 1 / sp.cos(th_c)**2) == 0 and 1 + 15 == 16,
     "combinada: tan θ = (√15/4)/(1/4) = √15 (y 1 + tan²θ = 16 = 1/cos²θ)",
     en=(EC, "\\tan\\theta = \\dfrac{\\sin\\theta}{\\cos\\theta}"))
V.ok(sp.expand((1 - sp.sqrt(15) / 4) * (1 + sp.sqrt(15) / 4)) == R(1, 16) and sp.log(R(1, 16), 2) == -4
     and 0 < float(1 - sp.sqrt(15) / 4) and float(1 - sp.sqrt(15) / 4) < 1,
     "combinada: (1 − √15/4)(1 + √15/4) = 1 − 15/16 = 1/16 y log₂(1/16) = −4",
     en=(EC, "Comprobación: \\M{\\left(1 - \\dfrac{\\sqrt{15}}{4}"))
V.ok(sp.cos(th_c) != R(1, 16) and sp.log(R(1, 16)**2, 2) == -8 and sp.log(R(1, 256), 2) == -8,
     "combinada, «Si se obtuvo cos θ = 1/16»: con cos θ = 1/16, log₂(cos²θ) = log₂(1/256) = −8 ≠ −4",
     en=(EC, "\\cos\\theta = \\frac{1}{16}"))
# Sin el dominio la cuenta tampoco funcionaría: con cos θ < 0 (segundo cuadrante) no sale 1/4
V.ok(abs(sp.N(sp.cos(sp.pi - th_c) + R(1, 4))) < 1e-12 and abs(sp.N(sp.cos(sp.pi - th_c)**2 - R(1, 16))) < 1e-12
     and float(sp.pi - th_c) > float(sp.pi / 2),
     "combinada: en (π/2, π) la misma ecuación daría cos θ = −1/4 (por eso el cuadrante fija el signo)")

# Inversa: 1/(1 − sin θ) + 1/(1 + sin θ) = k tan θ, 0 < θ < π/2
EI = "respuestas:inversa"
V.ok(all(float((1 - s).subs(th, a)) > 0 and float((1 + s).subs(th, a)) > 0 and float(c.subs(th, a)) > 0
         and float(sp.tan(th).subs(th, a)) > 0 for a in malla_ang),
     "inversa: en (0, π/2) los denominadores son positivos y tan θ > 0",
     en=(EI, "(1) En $0 < \\theta < \\dfrac{\\pi}{2}$ es $0 < \\sin\\theta < 1$ y $\\cos\\theta > 0$"))
V.ok(sp.trigsimp(lhs - 2 / c**2) == 0 and sp.trigsimp(2 / c**2 - 2 * (1 + sp.tan(th)**2)) == 0
     and all(abs(float(sp.N((lhs - 2 * (1 + sp.tan(th)**2)).subs(th, a), 30))) < 1e-20 for a in malla_ang),
     "inversa: 1/(1 − sin θ) + 1/(1 + sin θ) = 2/cos²θ = 2(1 + tan²θ)",
     en=[(EI, "\\Ini{\\dfrac{1}{1 - \\sin\\theta} + \\dfrac{1}{1 + \\sin\\theta}}"),
         (EI, "\\Sig{= \\dfrac{2}{\\cos^2\\theta} = 2\\bigl(1 + \\tan^2\\theta\\bigr)}")])
V.ok(sp.expand(2 * (1 + t**2) - k * t - (2 * t**2 - k * t + 2)) == 0 and sp.tan(sp.atan(t)) == t
     and all(sp.atan(R(i, 4)) < sp.pi / 2 for i in range(1, 400)),
     "inversa: con t = tan θ > 0, 2(1 + t²) = kt ⇔ 2t² − kt + 2 = 0; cada t > 0 da un solo θ de (0, π/2) (θ = arctan t)",
     en=(EI, "Con $t = \\tan\\theta$, la ecuación es"))
disc = sp.discriminant(2 * t**2 - k * t + 2, t)
V.ok(sp.expand(disc - (k**2 - 16)) == 0 and k**2 - 4 * 2 * 2 == k**2 - 16,
     "inversa: discriminante de 2t² − kt + 2 es k² − 16",
     en=(EI, "\\Delta = k^2 - 4 \\cdot 2 \\cdot 2"))
_r1, _r2 = sp.solve(2 * t**2 - k * t + 2, t)
V.ok(sp.simplify(_r1 * _r2 - 1) == 0 and sp.simplify(_r1 + _r2 - k / 2) == 0 and R(2, 2) == 1,
     "inversa: suma de raíces k/2 y producto 2/2 = 1 (Vieta)",
     en=(EI, "Suma y producto de las raíces"))


def _sols_inversa(kv):
    """Soluciones θ de (0, π/2) de la ecuación original para k = kv, calculadas con t = tan θ y comprobadas en la ecuación original."""
    sol = []
    for rt in sp.solve(2 * t**2 - kv * t + 2, t):
        if rt.is_real and rt > 0:
            ang = sp.atan(rt)
            if abs(float(sp.N((lhs - kv * sp.tan(th)).subs(th, ang), 30))) < 1e-12:
                sol.append(ang)
    return sol


_ks = [R(-10), R(-5), R(-4), R(-7, 2), R(-1), R(0), R(1), R(3), R(39, 10), R(4), R(41, 10), R(5), R(52, 5), R(12), R(100)]
_nsol = {kv: len(_sols_inversa(kv)) for kv in _ks}
V.ok(all(_nsol[kv] == 0 for kv in _ks if kv < 4) and _nsol[R(4)] == 1 and all(_nsol[kv] == 2 for kv in _ks if kv > 4),
     "inversa: número de soluciones de la ecuación original en (0, π/2): 0 si k < 4, 1 si k = 4 y 2 si k > 4 (15 valores de k)",
     en=[(EI, "Si $-4 < k < 4$"), (EI, "Si $k = 4$"), (EI, "Si $k > 4$")])
# Confirmación independiente: k = 2/(cos²θ tan θ) = 4/sin 2θ ≥ 4 en (0, π/2), con igualdad solo en θ = π/4
_kfun = 2 / (c**2 * sp.tan(th))
V.ok(all(abs(float(sp.N((_kfun - 4 / sp.sin(2 * th)).subs(th, a), 30))) < 1e-20 for a in malla_ang)
     and all(float(_kfun.subs(th, a)) >= 4 - 1e-12 for a in malla_ang)
     and sp.simplify(_kfun.subs(th, sp.pi / 4)) == 4
     and all(float(_kfun.subs(th, a)) > 4 for a in malla_ang if a != sp.pi / 4),
     "inversa: la k que corresponde a cada θ es 4/sin 2θ ≥ 4 (mínimo 4 en θ = π/4), independiente del discriminante")
V.ok(sp.solve(2 * t**2 - 4 * t + 2, t) == [1] and sp.factor(2 * t**2 - 4 * t + 2) == 2 * (t - 1)**2 and sp.atan(1) == sp.pi / 4,
     "inversa: k = 4 da 2(t − 1)² = 0, t = 1, θ = π/4",
     en=(EI, "\\theta = \\dfrac{\\pi}{4}"))
kk = sp.Symbol("kk", real=True)
k2 = sp.solve(2 * (1 + 5**2) - kk * 5, kk)[0]
V.ok(k2 == R(52, 5) and 2 * (1 + 5**2) == 52 and 52 == 5 * k2,
     "inversa (2): tan θ = 5 en 2(1 + t²) = kt da 52 = 5k, k = 52/5",
     en=(EI, "(2) Con $\\tan\\theta = 5$"))
V.ok(k2 > 4 and sp.expand(R(5, 2) * (2 * t**2 - k2 * t + 2) - (5 * t**2 - 26 * t + 5)) == 0,
     "inversa (2): 52/5 > 4 (dos soluciones) y 2t² − (52/5)t + 2 = 0 ⇔ 5t² − 26t + 5 = 0 (por 5/2)",
     en=(EI, "Como $\\dfrac{52}{5} > 4$"))
V.ok(sp.expand((5 * t - 1) * (t - 5) - (5 * t**2 - 26 * t + 5)) == 0 and sp.solve(5 * t**2 - 26 * t + 5, t) == [R(1, 5), 5]
     and R(1, 5) * 5 == 1,
     "inversa (2): 5t² − 26t + 5 = (5t − 1)(t − 5), raíces 5 y 1/5 (producto 1)",
     en=(EI, "(5t - 1)(t - 5) = 0"))
V.ok(sorted(float(a) for a in _sols_inversa(R(52, 5))) == sorted([float(sp.atan(5)), float(sp.atan(R(1, 5)))]),
     "inversa (2): con k = 52/5 las soluciones de la ecuación original son θ = arctan 5 y arctan(1/5)",
     en=(EI, "La otra solución tiene"))
V.ok(abs(sp.N(sp.atan(5) + sp.atan(R(1, 5)) - sp.pi / 2, 30)) < 1e-25 and sp.simplify(sp.tan(sp.pi / 2 - sp.atan(5)) - R(1, 5)) == 0,
     "inversa: los dos ángulos suman π/2 (tan θ₂ = 1/tan θ₁)")
V.ok(2 * (1 + R(1, 25)) == R(52, 25) == R(52, 5) * R(1, 5)
     and sp.simplify((lhs - R(52, 5) * sp.tan(th)).subs(th, sp.atan(R(1, 5)))) == 0
     and sp.simplify((lhs - R(52, 5) * sp.tan(th)).subs(th, sp.atan(5))) == 0,
     "inversa (2): comprobación en la ecuación original con tan θ = 1/5 (y con tan θ = 5): ambos miembros valen 52/25 (52)",
     en=(EI, "Comprobación con $\\tan\\theta = \\dfrac{1}{5}$"))
V.ok(sp.solve(sp.Eq(k**2 - 16, 0), k) == [-4, 4] and all(_nsol[kv] == 0 for kv in (R(-4), R(-5), R(-10)))
     and sp.solve(2 * t**2 + 5 * t + 2, t) == [-2, -R(1, 2)],
     "inversa, «Si se obtuvo k ≤ −4 o k ≥ 4»: con k ≤ −4 hay raíces reales, pero negativas, y ninguna solución en (0, π/2)")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {i_: tuple(_norm_clave(tk) for tk in r_["clave"].split("|")) for i_, r_ in r_csv.items()}
_nuevas = {
    "combinada": {r"\frac{1}{4}", r"\sqrt{15}"},
    "inversa (2)": {r"\frac{52}{5}", r"\frac{1}{5}"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i_ for i_, cl in _claves.items() if set(cl) == _resp or (len(cl) == 1 and cl[0] in _resp)]
    _contenidas = [i_ for i_, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")
V.ok(len({sp.sqrt(15), R(1, 4), R(52, 5), R(1, 5), sp.sqrt(5), -sp.sqrt(3) / 3, R(12, 25), R(7, 5), sp.sqrt(2)}) == 9,
     "prácticas nuevas: sus respuestas son distintas de las de la gemela, la variación, la transferencia y el oficial")

V.fin()
