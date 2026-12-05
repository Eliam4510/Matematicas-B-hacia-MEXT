"""Verificación de MEXT 2016 · Sección 1 · Pregunta 3 (B2016-1-3)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, y, t, alpha, beta = V.simbolos("x y t alpha beta")

# 1. Solución del oficial
V.ok(sp.simplify(sp.sin(x) + sp.sin(y) - 2 * sp.sin((x + y) / 2) * sp.cos((x - y) / 2)) == 0,
     "identidad suma a producto para sin x + sin y")
V.ok(2 * sp.sin(sp.pi / 3) == sp.sqrt(3) and sp.simplify((x - (2 * sp.pi / 3 - x)) / 2 - (x - sp.pi / 3)) == 0,
     "con x + y = 2pi/3, sin x + sin y = sqrt(3) cos(x - pi/3)",
     en=[("solucion", "Como $x + y = \\dfrac{2\\pi}{3}$"),
         ("solucion", "Además, $y = \\dfrac{2\\pi}{3} - x$"),
         ("solucion", "Así, $\\sin x + \\sin y = \\sqrt{3}\\cos\\left(x - \\dfrac{\\pi}{3}\\right)$")])
V.ok(0 - sp.pi / 3 == -sp.pi / 3 and 2 * sp.pi / 3 - sp.pi / 3 == sp.pi / 3,
     "x en [0, 2pi/3] equivale a u = x - pi/3 en [-pi/3, pi/3]",
     en=[("solucion", "Las condiciones $x \\ge 0$"),
         ("solucion", "Con $u = x - \\dfrac{\\pi}{3}$")])
V.ok(sp.cos(0) == 1 and sp.cos(sp.pi / 3) == sp.Rational(1, 2) and sp.cos(-sp.pi / 3) == sp.Rational(1, 2),
     "cos u en [-pi/3, pi/3]: max 1 en 0, min 1/2 en +-pi/3",
     en=("solucion", "alcanza su máximo $1$ en $u = 0$"))

f_sub = sp.sin(x) + sp.sin(2 * sp.pi / 3 - x)
mx = sp.simplify(f_sub.subs(x, sp.pi / 3))
mn = sp.simplify(f_sub.subs(x, 0))
V.confirmar("solucion", "mx", mx)
V.confirmar("solucion", "mn", mn)
V.ok(mx == sp.sqrt(3) and mn == sp.sqrt(3) / 2,
     "máximo sqrt(3), mínimo sqrt(3)/2",
     en=("solucion", "Máximo: $\\sqrt{3} \\cdot 1 = \\sqrt{3}$"))
V.clave([mx, mn])

# 2. Figura de solución (figuras/solucion.tex)
V.ok(sp.cos(sp.pi / 3) == sp.Rational(1, 2) and sp.sin(sp.pi / 3) == sp.sqrt(3) / 2
     and sp.sin(-sp.pi / 3) == -sp.sqrt(3) / 2,
     "figura solucion: extremos en (1/2, +-sqrt(3)/2) y máximo en (1, 0)")

# 3. Discusión y Trampa
g = sp.sin(x) + sp.sin(2 * sp.pi / 3 - x)
V.ok(sp.simplify(g - (sp.Rational(3, 2) * sp.sin(x) + sp.sqrt(3) / 2 * sp.cos(x))) == 0,
     "método general: sin x + sin(2pi/3 - x) = (3/2)sin x + (sqrt(3)/2)cos x")
dg = sp.diff(g, x)
V.ok(sp.simplify(dg.subs(x, sp.pi / 3)) == 0 and sp.tan(sp.pi / 3) == sp.sqrt(3)
     and all(dg.subs(x, v) > 0 for v in [0, sp.pi / 6]) and all(dg.subs(x, v) < 0 for v in [sp.pi / 2, 2 * sp.pi / 3]),
     "comprobación por derivada: g'(pi/3) = 0 (tan x = sqrt(3)), g crece antes y decrece después")
# Método general (síntesis armónica): r = sqrt(9/4 + 3/4) = sqrt(3), phi = pi/6, arco [pi/6, 5pi/6]
V.ok(sp.simplify(g - sp.sqrt(3) * sp.sin(x + sp.pi / 6)) == 0
     and sp.sqrt(sp.Rational(9, 4) + sp.Rational(3, 4)) == sp.sqrt(3)
     and sp.cos(sp.pi / 6) == sp.Rational(3, 2) / sp.sqrt(3) and sp.sin(sp.pi / 6) == (sp.sqrt(3) / 2) / sp.sqrt(3),
     "método general: g = (3/2) sin x + (sqrt(3)/2) cos x = sqrt(3) sin(x + pi/6), con r = sqrt(3) y phi = pi/6",
     en=("solucion", "\\Sig{= \\sqrt{3}\\sin\\left(x + \\dfrac{\\pi}{6}\\right)}"))
V.ok(sp.sin(sp.pi / 6) == sp.Rational(1, 2) and sp.sin(5 * sp.pi / 6) == sp.Rational(1, 2)
     and sp.pi / 6 < sp.pi / 2 < 5 * sp.pi / 6,
     "método general: x + pi/6 recorre [pi/6, 5pi/6], que contiene pi/2 y cuyos bordes dan sin = 1/2",
     en=("solucion", "De $0 \\le x \\le \\dfrac{2\\pi}{3}$ resulta $\\dfrac{\\pi}{6}"))
V.ok(sp.simplify(g.subs(x, sp.pi / 3)) == sp.sqrt(3) and sp.simplify(g.subs(x, 0)) == sp.sqrt(3) / 2
     and sp.simplify(g.subs(x, 2 * sp.pi / 3)) == sp.sqrt(3) / 2
     and sp.sqrt(3) * sp.Rational(1, 2) == sp.sqrt(3) / 2,
     "método general: máximo sqrt(3) en x = pi/3; mínimo sqrt(3)/2 en x = 0 y x = 2pi/3",
     en=("solucion", "Máximo $\\sqrt{3}$ en $x = \\dfrac{\\pi}{3}$"))
V.ok(sp.simplify(g.subs(x, sp.pi / 3)) == sp.sqrt(3),
     "método directo: máximo sqrt(3) en u = 0",
     en=[("solucion", "\\M{\\sin x + \\sin y = \\sqrt{3}\\cos\\left(x - \\dfrac{\\pi}{3}\\right)}"),
         ("solucion", "Máximo en $u = 0$")])

# Trampa: cos((x - y)/2) = -1 exige |x - y| >= 2pi, imposible porque |x - y| <= 2pi/3; la variante -sqrt(3)/2
V.ok(all(abs((x_ - (2 * sp.pi / 3 - x_))) <= 2 * sp.pi / 3 for x_ in [0, sp.pi / 3, 2 * sp.pi / 3])
     and all(abs(2 * (2 * m + 1) * sp.pi) >= 2 * sp.pi for m in range(-4, 4))
     and sp.sqrt(3) * sp.cos(2 * sp.pi / 3) == -sp.sqrt(3) / 2,
     "trampa: cos((x-y)/2) = -1 exige |x - y| = 2(2m+1)pi >= 2pi, y en el dominio |x - y| <= 2pi/3; con (x-y)/2 en [-2pi/3, 2pi/3] saldría -sqrt(3)/2")

# La matemática detrás: g(x) = sin x + sin(S - x) es cóncava y simétrica respecto de S/2 si S <= pi;
# el mínimo de una cóncava está en un extremo
SS = 2 * sp.pi / 3
gS = sp.sin(x) + sp.sin(SS - x)
V.ok(sp.simplify(sp.diff(gS, x, 2) + gS) == 0 and all(sp.diff(gS, x, 2).subs(x, v) < 0 for v in [sp.pi / 12, sp.pi / 3, sp.pi / 2])
     and sp.simplify(gS.subs(x, SS - x) - gS) == 0,
     "discusión: g''(x) = -g(x) < 0 en [0, 2pi/3] (cóncava) y g(S - x) = g(x) (simétrica respecto de S/2)")
# Generalización y regla S > pi: máximo 2 sin(S/2) en el centro y mínimo sin S en los bordes (0 < S < 2pi)
malos_S = []
for Sk in range(1, 12):
    S_ = math.pi * Sk / 6
    n_ = 600
    vals = [math.sin(S_ * i / n_) + math.sin(S_ - S_ * i / n_) for i in range(n_ + 1)]
    if abs(max(vals) - 2 * math.sin(S_ / 2)) > 1e-4 or abs(min(vals) - math.sin(S_)) > 1e-4:
        malos_S.append(Sk)
V.ok(not malos_S,
     "generalización: para 0 < S < 2pi, el máximo de sin x + sin(S - x) en [0, S] es 2 sin(S/2) y el mínimo es sin S (muestreo, S = k pi/6)")

# 4. Prácticas y respuestas
# Gemela: x + y = pi/2, x, y >= 0, sin x + sin y
fg = sp.sin(x) + sp.sin(sp.pi / 2 - x)
V.ok(sp.simplify(fg - sp.sqrt(2) * sp.cos(x - sp.pi / 4)) == 0,
     "gemela: sin x + sin(pi/2 - x) = sqrt(2) cos(x - pi/4)",
     en=[("respuestas", "\\Ini{\\sin x + \\sin y}"),
         ("respuestas", "2\\sin\\dfrac{\\pi}{4}\\cos\\left(x - \\dfrac{\\pi}{4}\\right)")])
V.ok(0 - sp.pi / 4 == -sp.pi / 4 and sp.pi / 2 - sp.pi / 4 == sp.pi / 4
     and sp.cos(sp.pi / 4) == sp.sqrt(2) / 2 and sp.cos(0) == 1,
     "gemela: u en [-pi/4, pi/4], cos u entre sqrt(2)/2 y 1",
     en=[("respuestas", "De $x \\ge 0$ e $y = \\dfrac{\\pi}{2} - x \\ge 0$"),
         ("respuestas", "En $\\left[-\\dfrac{\\pi}{4}, \\dfrac{\\pi}{4}\\right]$, $\\cos u$ varía")])
V.confirmar("respuestas", "mx", sp.simplify(fg.subs(x, sp.pi / 4)))
V.confirmar("respuestas", "mn", sp.simplify(fg.subs(x, 0)))
V.ok(sp.simplify(fg.subs(x, sp.pi / 4)) == sp.sqrt(2) and sp.simplify(fg.subs(x, 0)) == 1,
     "gemela: max sqrt(2), min 1",
     en=("respuestas", "Máximo: $\\sqrt{2} \\cdot 1 = \\sqrt{2}$"))

# Variación: cos x + cos y con x + y = 3pi/2, x, y >= 0 (el factor 2 cos(3pi/4) = -sqrt(2) invierte máximo y mínimo)
fv = sp.cos(x) + sp.cos(3 * sp.pi / 2 - x)
V.ok(sp.simplify(fv + sp.sqrt(2) * sp.cos(x - 3 * sp.pi / 4)) == 0 and 2 * sp.cos(3 * sp.pi / 4) == -sp.sqrt(2),
     "variación: cos x + cos(3pi/2 - x) = 2 cos(3pi/4) cos(x - 3pi/4) = -sqrt(2) cos(x - 3pi/4)",
     en=[("respuestas", r"\Ini{\cos x + \cos y}"),
         ("respuestas", r"2\cos\dfrac{3\pi}{4}\cos\left(x - \dfrac{3\pi}{4}\right)"),
         ("respuestas", r"\Sig{= -\sqrt{2}\cos\left(x - \dfrac{3\pi}{4}\right)}")])
V.ok(0 - 3 * sp.pi / 4 == -3 * sp.pi / 4 and 3 * sp.pi / 2 - 3 * sp.pi / 4 == 3 * sp.pi / 4
     and sp.cos(3 * sp.pi / 4) == -sp.sqrt(2) / 2 and sp.cos(-3 * sp.pi / 4) == -sp.sqrt(2) / 2 and sp.cos(0) == 1,
     "variación: u en [-3pi/4, 3pi/4], cos u entre -sqrt(2)/2 (bordes) y 1 (u = 0)",
     en=[("respuestas", r"De $x \ge 0$ e $y = \dfrac{3\pi}{2} - x \ge 0$"),
         ("respuestas", r"su máximo $1$ en $u = 0$ y su mínimo $-\dfrac{\sqrt{2}}{2}$")])
mx_v, mn_v = sp.simplify(fv.subs(x, 0)), sp.simplify(fv.subs(x, 3 * sp.pi / 4))
V.confirmar("respuestas", r"mx", mx_v)
V.confirmar("respuestas", r"mn", mn_v)
mues = [float(fv.subs(x, sp.Rational(i, 600) * 3 * sp.pi / 2)) for i in range(601)]
V.ok(abs(max(mues) - 1) < 1e-4 and abs(min(mues) + math.sqrt(2)) < 1e-4
     and mx_v == 1 and sp.simplify(fv.subs(x, 3 * sp.pi / 2)) == 1 and mn_v == -sp.sqrt(2),
     "variación: máximo 1 en los bordes, mínimo -sqrt(2) en x = y = 3pi/4 (muestreo denso)",
     en=("respuestas", r"El factor $-\sqrt{2}$ invierte los papeles"))
V.ok(max(mues) < math.sqrt(2) - 0.1,
     "variación: «Si se obtuvo sqrt(2)»: leer cos u en [-sqrt(2)/2, 1] sin el signo daría máximo sqrt(2), que el muestreo desmiente (máximo real 1)")

# §4.5: ninguna práctica da la respuesta (completa) de un oficial; se compara con todas las claves del CSV
r_csv = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def oficiales_con_clave(valores):
    """Oficiales cuya clave completa coincide, casilla a casilla, con los valores dados."""
    coinciden = []
    for id_, fila in r_csv.items():
        partes = [c.strip() for c in fila.get("clave", "").split(" | ") if c.strip()]
        if len(partes) == len(valores) and all(V._coincide(v, c) for v, c in zip(valores, partes)):
            coinciden.append(id_)
    return coinciden


for nombre_p, vals_p in [("gemela", [sp.sqrt(2), 1]), ("variación", [1, -sp.sqrt(2)]),
                         ("transferencia", [2, sp.sqrt(3)])]:
    V.ok(not oficiales_con_clave(vals_p),
         f"{nombre_p}: su respuesta {vals_p} no coincide con la clave de ningún oficial de datos/problemas.csv "
         f"(coinciden: {oficiales_con_clave(vals_p) or 'ninguno'})")
V.ok(oficiales_con_clave([sp.Rational(1, 2), -1]) == ["B2018-1-4"],
     "control de la comprobación anterior: (1/2, -1) sí se detecta como clave de B2018-1-4")

# Transferencia: S = 2(sin alpha + sin beta) con alpha + beta = pi/3, alpha, beta >= 0
ft = 2 * (sp.sin(alpha) + sp.sin(sp.pi / 3 - alpha))
V.ok(sp.simplify(ft - 2 * sp.cos(alpha - sp.pi / 6)) == 0,
     "transferencia: S = 2 cos(alpha - pi/6)",
     en=("respuestas", "\\triangle\\mathrm{OAB} + \\triangle\\mathrm{OBC}"))
V.ok(0 - sp.pi / 6 == -sp.pi / 6 and sp.pi / 3 - sp.pi / 6 == sp.pi / 6,
     "transferencia: u en [-pi/6, pi/6]",
     en=[("respuestas", "Como $\\alpha + \\beta = \\dfrac{\\pi}{3}$"),
         ("respuestas", "Como $\\alpha, \\beta \\ge 0$"),
         ("respuestas", "en $u = 0$ ($\\alpha = \\beta = \\dfrac{\\pi}{6}$)")])
V.confirmar("respuestas", "mx", sp.simplify(ft.subs(alpha, sp.pi / 6)))
V.confirmar("respuestas", "mn", sp.simplify(ft.subs(alpha, 0)))
V.ok(sp.simplify(ft.subs(alpha, sp.pi / 6)) == 2 and sp.simplify(ft.subs(alpha, 0)) == sp.sqrt(3),
     "transferencia: max 2, min sqrt(3)",
     en=("respuestas", "Máximo: $2 \\cdot 1 = 2$"))

# 5. Para profundizar (profundizar.tex) y su figura
V.ok(sp.simplify(sp.sin(x) + sp.sin(y) - 2 * sp.sin((x + y) / 2) * sp.cos((x - y) / 2)) == 0
     and sp.simplify(sp.sin(x) - sp.sin(y) - 2 * sp.cos((x + y) / 2) * sp.sin((x - y) / 2)) == 0
     and sp.simplify(sp.cos(x) + sp.cos(y) - 2 * sp.cos((x + y) / 2) * sp.cos((x - y) / 2)) == 0
     and sp.simplify(sp.cos(x) - sp.cos(y) + 2 * sp.sin((x + y) / 2) * sp.sin((x - y) / 2)) == 0,
     "profundizar: las 4 identidades suma a producto",
     en=[("profundizar", "\\Ini{\\sin x - \\sin y}"),
         ("profundizar", "\\Sig{= 2\\cos\\dfrac{x + y}{2}\\sin\\dfrac{x - y}{2}}"),
         ("profundizar", "\\Ini{\\cos x + \\cos y}"),
         ("profundizar", "\\Sig{= 2\\cos\\dfrac{x + y}{2}\\cos\\dfrac{x - y}{2}}"),
         ("profundizar", "\\Ini{\\cos x - \\cos y}"),
         ("profundizar", "\\Sig{= -2\\sin\\dfrac{x + y}{2}\\sin\\dfrac{x - y}{2}}")])
V.ok(sp.diff(sp.sin(t), t) == sp.cos(t) and sp.diff(sp.sin(t), t, 2) == -sp.sin(t),
     "profundizar: h''(t) = -sin t <= 0 en [0, pi]",
     en=("profundizar", "Para $h(t) = \\sin t$ en $[0, \\pi]$"))
V.ok(sp.simplify(sp.sin(x) + sp.sin(y) - 2 * sp.sin((x + y) / 2) * sp.cos((x - y) / 2)) == 0
     and float((sp.sin(0.5) + sp.sin(2.1)) / 2) < float(sp.sin(1.3)),
     "profundizar + figura: concavidad y Jensen (en 0.5 y 2.1: cuerda 0.6713 < sin 1.3 = 0.9636)",
     en=[("profundizar", "\\M{\\dfrac{\\sin x + \\sin y}{2} \\le \\sin\\dfrac{x + y}{2}}"),
         ("profundizar", "\\M{\\sin x + \\sin y = 2\\sin\\dfrac{x + y}{2}\\cos\\dfrac{x - y}{2} \\le 2\\sin\\dfrac{x + y}{2}}"),
         ("profundizar", "Con suma fija $x + y = S \\in (0, \\pi]$"),
         ("profundizar", "el máximo cae en el centro $x = y = \\frac{S}{2}$")])
# S en (pi, 2pi): cos((x-y)/2) decrece con |x - y| porque |x - y|/2 en [0, S/2] y S/2 < pi; máximo 2 sin(S/2), mínimo sin S < 0
malos_S = []
for Sk in (7, 8, 9, 10, 11):
    S_ = math.pi * Sk / 6
    n_ = 600
    vals = [math.sin(S_ * i / n_) + math.sin(S_ - S_ * i / n_) for i in range(n_ + 1)]
    if not (S_ / 2 < math.pi and math.sin(S_) < 0 and abs(max(vals) - 2 * math.sin(S_ / 2)) < 1e-4
            and abs(min(vals) - math.sin(S_)) < 1e-4):
        malos_S.append(Sk)
V.ok(not malos_S, "profundizar: con pi < S < 2pi el máximo sigue en el centro (2 sin(S/2)) y el mínimo sin S < 0 en los bordes (muestreo)",
     en=("profundizar", "Si $\\pi < S < 2\\pi$, Jensen deja de valer"))

# Cierre de «Dónde ahorra tiempo»: con x + y fijo, el factor constante 2 sin((x+y)/2) (suma de senos) o 2 cos((x+y)/2)
# (suma de cosenos) puede ser negativo,
# y entonces máximo y mínimo se intercambian respecto del caso positivo. Contraejemplo con senos y S = 5pi/2 (2 sin(S/2) < 0):
# en x en [S/2 - pi/3, S/2 + pi/3], cos((x-y)/2) = cos(x - S/2) recorre [1/2, 1]; el máximo de la suma es c/2 en los bordes y
# el mínimo c en el centro (al revés que con c > 0). Con cosenos, S = 5pi/3 da 2 cos(S/2) < 0 y ocurre lo mismo.
# La frase de cierre es prosa sin relaciones (no es un renglón que en= pueda cubrir): se ancla leyendo profundizar.tex,
# de modo que un cambio en su redacción hace fallar esta comprobación.
_prof = (Path(__file__).resolve().parent / "profundizar.tex").read_text(encoding="utf-8")
_cierre = (r"con $x + y$ fijo, el factor constante, $2\sin\frac{x + y}{2}$ en la suma de senos y "
           r"$2\cos\frac{x + y}{2}$ en la de cosenos, intercambia el máximo y el mínimo si es negativo")
V.ok(_cierre in " ".join(_prof.split()),
     "profundizar: la frase de cierre limita el factor constante al caso x + y fijo y a las sumas (lo que se comprueba abajo)")
for nombre_, f_, S_s in (("senos", sp.sin, 5 * sp.pi / 2), ("cosenos", sp.cos, 5 * sp.pi / 3)):
    c_ = 2 * f_(S_s / 2)
    suma_ = f_(x) + f_(S_s - x)
    en_x = sp.simplify(suma_ - c_ * sp.cos(x - S_s / 2)) == 0
    centro_ = sp.simplify(suma_.subs(x, S_s / 2))
    borde_ = sp.simplify(suma_.subs(x, S_s / 2 - sp.pi / 3))
    fn_ = sp.lambdify(x, suma_, "math")
    a_, b_ = float(S_s / 2 - sp.pi / 3), float(S_s / 2 + sp.pi / 3)
    mues_ = [fn_(a_ + (b_ - a_) * i / 1200) for i in range(1201)]
    V.ok(en_x and c_ < 0 and sp.simplify(centro_ - c_) == 0 and sp.simplify(borde_ - c_ / 2) == 0 and c_ < c_ / 2
         and abs(min(mues_) - float(c_)) < 1e-6 and abs(max(mues_) - float(c_) / 2) < 1e-6,
         f"profundizar: con x + y = S fijo y factor constante negativo en la suma de {nombre_} (S = {S_s}): "
         f"en |x - S/2| <= pi/3 el mínimo es c en el centro y el máximo c/2 en los bordes (muestreo denso)")

# Citas en «Dónde ahorra tiempo en el examen» contra sus claves oficiales (r_csv se cargó en el apartado 4)
# B2008-2: triángulo ABC (AB = 5, BC = 4, B = 60°): AC = sqrt(21), R = sqrt(7), angulo central AOC = 120°.
# D en el arco menor AC: con t1 = AOD y t2 = DOC (t1 + t2 = 120°), el cuadrilátero OADC tiene área
# (1/2) R^2 (sin t1 + sin t2); restando el triángulo fijo OAC queda el área de ACD (se comprueba con coordenadas).
AC08 = sp.sqrt(5**2 + 4**2 - 2 * 5 * 4 * sp.cos(sp.pi / 3))
R08 = sp.simplify(AC08 / (2 * sp.sin(sp.pi / 3)))
area_ABC = sp.Rational(1, 2) * 5 * 4 * sp.sin(sp.pi / 3)
dd = sp.Symbol("dd", real=True)
A_ = sp.Matrix([R08 * sp.cos(-sp.pi / 3), R08 * sp.sin(-sp.pi / 3)])
C_ = sp.Matrix([R08 * sp.cos(sp.pi / 3), R08 * sp.sin(sp.pi / 3)])
D_ = sp.Matrix([R08 * sp.cos(dd), R08 * sp.sin(dd)])
area_ACD_coord = sp.Abs((C_ - A_)[0] * (D_ - A_)[1] - (C_ - A_)[1] * (D_ - A_)[0]) / 2
t1_, t2_ = dd + sp.pi / 3, sp.pi / 3 - dd
formula = sp.Rational(1, 2) * R08**2 * (sp.sin(t1_) + sp.sin(t2_)) - sp.Rational(1, 2) * R08**2 * sp.sin(2 * sp.pi / 3)
malos08 = [dv for dv in (-1.0, -0.6, -0.2, 0.0, 0.3, 0.7, 1.0)
           if abs(float(area_ACD_coord.subs(dd, dv)) - float(formula.subs(dd, dv))) > 1e-9]
area_ACD_max = sp.simplify(formula.subs(dd, 0))
V.ok(sp.simplify(AC08**2 - 21) == 0 and sp.simplify(R08**2 - 7) == 0 and not malos08
     and sp.simplify(area_ABC + area_ACD_max - 27 * sp.sqrt(3) / 4) == 0
     and r"\dfrac{27\sqrt{3}}{4}" in r_csv["B2008-2"]["respuesta_oficial"],
     "cita B2008-2: area(ACD) = (1/2) R^2 (sin t1 + sin t2) - (1/2) R^2 sin 120° con t1 + t2 = 120° (coordenadas), centro del arco da 27 sqrt(3)/4 (clave oficial)")

# B2006-2: sin(t1 + t2) = sin(t2) con t1, t2 > 0 y t1 + t2 < pi => t1 + 2*t2 = pi
t1, t2 = V.simbolos("t1 t2")
V.ok(sp.simplify(sp.sin(t1 + t2) - sp.sin(t2) - 2 * sp.cos(t2 + t1 / 2) * sp.sin(t1 / 2)) == 0
     and r"\dfrac{5\sqrt{15}}{16}" in r_csv["B2006-2"]["respuesta_oficial"],
     "cita B2006-2: sin(t1 + t2) - sin(t2) = 2 cos(t2 + t1/2) sin(t1/2) = 0 => t1 + 2 t2 = pi")

# B2019-1-5: sin x + cos x = sin x + sin(pi/2 - x) = sqrt(2) cos(x - pi/4)
V.ok(sp.simplify(sp.sin(x) + sp.sin(sp.pi / 2 - x) - sp.sqrt(2) * sp.cos(x - sp.pi / 4)) == 0
     and r"\sqrt{2}" in r_csv["B2019-1-5"]["respuesta_oficial"],
     "cita B2019-1-5: sin x + cos x = sin x + sin(pi/2 - x) = sqrt(2) cos(x - pi/4) (clave oficial)")

# B2019-1-5: el arco de x - pi/4 para |x| <= pi/2 es [-3pi/4, pi/4], no simétrico respecto de 0
V.ok(-sp.pi / 2 - sp.pi / 4 == -3 * sp.pi / 4 and sp.pi / 2 - sp.pi / 4 == sp.pi / 4
     and -3 * sp.pi / 4 != -(sp.pi / 4)
     and sp.simplify(sp.sin(x) + sp.sin(sp.pi / 2 - x) - sp.sqrt(2) * sp.cos(x - sp.pi / 4)) == 0,
     "cita B2019-1-5: con x en [-pi/2, pi/2] el arco de x - pi/4 es [-3pi/4, pi/4], no simétrico respecto de 0")

# B2016-1-2: alpha + beta = pi/4 fija tan(alpha + beta) = 1 y (tan alpha + 1)(tan beta + 1) = 2 (clave oficial 2)
V.ok(all(sp.simplify((sp.tan(av) + 1) * (sp.tan(sp.pi / 4 - av) + 1) - 2) == 0
         for av in [sp.pi / 12, sp.pi / 8, sp.pi / 6, sp.pi / 5])
     and sp.tan(sp.pi / 4) == 1 and r_csv["B2016-1-2"]["clave"].strip() == "2",
     "cita B2016-1-2: con alpha + beta = pi/4, tan(alpha + beta) = 1 y (tan alpha + 1)(tan beta + 1) = 2 (clave oficial)")

# =============================================================================================
# 5. Prácticas adicionales (§4.5): combinada (d) e inversa (e)
# =============================================================================================
# La gemela conserva la propiedad del oficial: x + y = S con 0 < S <= pi (concavidad: mínimo en los
# extremos) y semidiferencia con valor notable en el borde (aquí S = pi/2, cos(pi/4) = sqrt(2)/2)
V.ok(0 < sp.pi / 2 <= sp.pi and fg.subs(x, 0) == 1 == fg.subs(x, sp.pi / 2) and sp.simplify(fg.subs(x, sp.pi / 4)) == sp.sqrt(2)
     and sp.cos(sp.pi / 4) == sp.sqrt(2) / 2
     and min(float(fg.subs(x, sp.pi / 2 * sp.Rational(i, 200))) for i in range(201)) == 1.0,
     "gemela: S = pi/2 <= pi, mínimo 1 en los extremos x = 0 y x = pi/2 (concavidad) y semidiferencia pi/4 en el borde con coseno notable sqrt(2)/2")


def claves_chocan(valores):
    """Oficiales cuya clave coincide con los valores dados, o (si la clave tiene varias casillas) está contenida en ellos."""
    chocan = []
    for id_, fila in r_csv.items():
        partes = [c.strip() for c in fila.get("clave", "").split(" | ") if c.strip()]
        if not partes:
            continue
        igual = len(partes) == len(valores) and all(V._coincide(v, c) for v, c in zip(valores, partes))
        libres, contenida = list(valores), len(partes) >= 2
        for c in partes:  # cada casilla de la clave debe casar con un valor distinto
            hallado = next((v for v in libres if V._coincide(v, c)), None)
            if hallado is None:
                contenida = False
                break
            libres.remove(hallado)
        if igual or contenida:
            chocan.append(id_)
    return chocan


# --- Combinada (d): sin x sin y - sin x - sin y con x + y = 2pi/3 (TRI.MAXMIN con CUA.VERT)
v_ = sp.Symbol("v", real=True)
Sc = 2 * sp.pi / 3
fcomb = sp.sin(x) * sp.sin(Sc - x) - sp.sin(x) - sp.sin(Sc - x)
vx = sp.cos(x - sp.pi / 3)  # v = cos((x - y)/2) con y = 2pi/3 - x
V.ok(sp.simplify(sp.sin(x) + sp.sin(Sc - x) - sp.sqrt(3) * vx) == 0 and sp.simplify((x - (Sc - x)) / 2 - (x - sp.pi / 3)) == 0
     and 2 * sp.sin(sp.pi / 3) == sp.sqrt(3),
     "combinada: sin x + sin y = 2 sin(pi/3) cos((x - y)/2) = sqrt(3) v, con v = cos(x - pi/3)",
     en=("respuestas:combinada", r"\M{\sin x + \sin y = 2\sin\dfrac{x + y}{2}"))
V.ok(sp.simplify(sp.sin(x) * sp.sin(Sc - x) - (vx**2 - sp.Rational(1, 4))) == 0
     and sp.simplify(sp.cos(x - (Sc - x)) - (2 * vx**2 - 1)) == 0 and sp.cos(Sc) == -sp.Rational(1, 2)
     and sp.expand(sp.Rational(1, 2) * ((2 * v_**2 - 1) + sp.Rational(1, 2)) - (v_**2 - sp.Rational(1, 4))) == 0,
     "combinada: sin x sin y = (1/2)[cos(x - y) - cos(x + y)] = (1/2)[(2v^2 - 1) + 1/2] = v^2 - 1/4",
     en=[("respuestas:combinada", r"\Ini{\sin x\sin y}{= \dfrac{1}{2}"),
         ("respuestas:combinada", r"\Sig{= \dfrac{1}{2}\left[(2v^2 - 1)")])
V.ok(sp.simplify(fcomb - (vx**2 - sp.Rational(1, 4) - sp.sqrt(3) * vx)) == 0,
     "combinada: sin x sin y - sin x - sin y = v^2 - 1/4 - sqrt(3) v",
     en=("respuestas:combinada", r"\Ini{\sin x\sin y - \sin x - \sin y}"))
V.ok(sp.expand((v_ - sp.sqrt(3) / 2)**2 - 1 - (v_**2 - sp.Rational(1, 4) - sp.sqrt(3) * v_)) == 0
     and sp.simplify(fcomb - ((vx - sp.sqrt(3) / 2)**2 - 1)) == 0,
     "combinada: v^2 - sqrt(3) v - 1/4 = (v - sqrt(3)/2)^2 - 1, también como función de x",
     en=("respuestas:combinada", r"\Sig{= \left(v - \dfrac{\sqrt{3}}{2}\right)^2 - 1}"))
_xs = [Sc * sp.Rational(i, 1200) for i in range(1201)]  # incluye x = pi/6 (i = 300), pi/2 (i = 900) y los bordes
V.ok(0 - sp.pi / 3 == -sp.pi / 3 and Sc - sp.pi / 3 == sp.pi / 3 and sp.cos(sp.pi / 3) == sp.Rational(1, 2)
     and min(float(vx.subs(x, m)) for m in _xs) > 0.5 - 1e-12 and max(float(vx.subs(x, m)) for m in _xs) <= 1.0
     and abs(Sc - 0 - 2 * sp.pi / 3) == 0,
     "combinada: |x - y| <= 2pi/3, la semidiferencia está en [-pi/3, pi/3] y v = cos((x - y)/2) va de 1/2 a 1 (muestreo de 1201 puntos)",
     en=("respuestas:combinada", r"se tiene $\lvert x - y \rvert \le \frac{2\pi}{3}$"))
V.ok(sp.Rational(1, 2) < sp.sqrt(3) / 2 < 1 and round(float(sp.sqrt(3) / 2), 2) == 0.87 and sp.cos(sp.pi / 6) == sp.sqrt(3) / 2
     and ((v_ - sp.sqrt(3) / 2)**2 - 1).subs(v_, sp.sqrt(3) / 2) == -1 and sp.Poly((v_ - sp.sqrt(3) / 2)**2, v_).LC() > 0,
     "combinada: el vértice v = sqrt(3)/2 ≈ 0.87 está en [1/2, 1], la parábola abre hacia arriba y su valor mínimo es -1",
     en=("respuestas:combinada", r"El vértice $v = \frac{\sqrt{3}}{2}"))
_mins = [(sp.pi / 2, sp.pi / 6), (sp.pi / 6, sp.pi / 2)]
V.ok(all(sp.simplify(sp.cos((a1 - b1) / 2) - sp.sqrt(3) / 2) == 0 and a1 + b1 == Sc and abs(a1 - b1) == sp.pi / 3
         and sp.simplify(sp.sin(a1) * sp.sin(b1) - sp.sin(a1) - sp.sin(b1)) == -1 for a1, b1 in _mins)
     and sp.solveset(sp.Eq(sp.cos(x - sp.pi / 3), sp.sqrt(3) / 2), x, sp.Interval(0, Sc)) == sp.FiniteSet(sp.pi / 6, sp.pi / 2)
     and sp.Rational(1, 2) * (Sc + sp.pi / 3) == sp.pi / 2 and sp.Rational(1, 2) * (Sc - sp.pi / 3) == sp.pi / 6,
     "combinada: cos((x - y)/2) = sqrt(3)/2 con x + y = 2pi/3 da (x, y) = (pi/2, pi/6) o (pi/6, pi/2), y allí la expresión vale -1",
     en=("respuestas:combinada", r"Mínimo con $\cos"))
V.ok(abs(sp.Rational(1, 2) - sp.sqrt(3) / 2) > abs(1 - sp.sqrt(3) / 2) and round(float(abs(sp.Rational(1, 2) - sp.sqrt(3) / 2)), 2) == 0.37
     and round(float(abs(1 - sp.sqrt(3) / 2)), 2) == 0.13
     and ((v_ - sp.sqrt(3) / 2)**2 - 1).subs(v_, sp.Rational(1, 2)) > ((v_ - sp.sqrt(3) / 2)**2 - 1).subs(v_, 1),
     "combinada: v = 1/2 está más lejos del vértice (0.37) que v = 1 (0.13), y la parábola da más en v = 1/2 que en v = 1",
     en=("respuestas:combinada", r"El máximo está en el extremo más alejado del vértice"))
V.ok(sp.simplify((sp.Rational(1, 2) - sp.sqrt(3) / 2)**2 - 1 + sp.sqrt(3) / 2) == 0 and sp.expand((1 - sp.sqrt(3))**2) == 4 - 2 * sp.sqrt(3)
     and sp.simplify((4 - 2 * sp.sqrt(3)) / 4 - 1 + sp.sqrt(3) / 2) == 0
     and sp.simplify(fcomb.subs(x, 0) + sp.sqrt(3) / 2) == 0 and sp.simplify(fcomb.subs(x, Sc) + sp.sqrt(3) / 2) == 0
     and abs(Sc - 0 - 2 * sp.pi / 3) == 0 and abs(0 - Sc) == Sc,
     "combinada: el máximo es (1/2 - sqrt(3)/2)^2 - 1 = (4 - 2 sqrt(3))/4 - 1 = -sqrt(3)/2, con |x - y| = 2pi/3, es decir, (0, 2pi/3) o (2pi/3, 0)",
     en=("respuestas:combinada", r"Máximo: $\left(\dfrac{1}{2} - \dfrac{\sqrt{3}}{2}\right)^2 - 1"))
V.ok(sp.simplify(sp.sin(sp.pi / 2) * sp.sin(sp.pi / 6) - sp.sin(sp.pi / 2) - sp.sin(sp.pi / 6)) == -1
     and sp.simplify(sp.sin(0) * sp.sin(Sc) - sp.sin(0) - sp.sin(Sc) + sp.sqrt(3) / 2) == 0 and 1 * sp.Rational(1, 2) - 1 - sp.Rational(1, 2) == -1,
     "combinada: comprobación directa en (pi/2, pi/6): 1/2 - 1 - 1/2 = -1 y en (0, 2pi/3): -sqrt(3)/2",
     en=("respuestas:combinada", r"Comprobación: con $(x, y)"))
_fv = [float(fcomb.subs(x, m)) for m in _xs]
mx_c, mn_c = -sp.sqrt(3) / 2, sp.Integer(-1)
V.ok(abs(max(_fv) - float(mx_c)) < 1e-12 and abs(min(_fv) - float(mn_c)) < 1e-12 and not claves_chocan([mx_c, mn_c]),
     "combinada: el muestreo de la expresión en x de [0, 2pi/3] da máximo -sqrt(3)/2 y mínimo -1; ninguna clave oficial coincide con (-sqrt(3)/2, -1)")
V.ok(sp.simplify(fcomb.subs(x, sp.pi / 3) - (sp.Rational(3, 4) - sp.sqrt(3))) == 0 and (sp.Rational(3, 4) - sp.sqrt(3)) < -sp.sqrt(3) / 2
     and round(float(sp.Rational(3, 4) - sp.sqrt(3)), 2) == -0.98 and round(float(-sp.sqrt(3) / 2), 2) == -0.87
     and sp.simplify(((v_ - sp.sqrt(3) / 2)**2 - 1).subs(v_, 1) - (sp.Rational(3, 4) - sp.sqrt(3))) == 0,
     "combinada, «Si se obtuvo 3/4 - sqrt(3)»: es el valor en v = 1 (x = y = pi/3), ≈ -0.98 < -sqrt(3)/2 ≈ -0.87, luego no es el máximo")

# --- Inversa (e): x + y = S, 0 < S <= pi, mínimo de sin x + sin y igual a 1/2
S_ = sp.Symbol("S", positive=True)
V.ok(sp.simplify(sp.sin(x) + sp.sin(S_ - x) - 2 * sp.sin(S_ / 2) * sp.cos(x - S_ / 2)) == 0
     and sp.simplify((x - (S_ - x)) / 2 - (x - S_ / 2)) == 0,
     "inversa: sin x + sin(S - x) = 2 sin(S/2) cos(x - S/2), con (x - y)/2 = x - S/2",
     en=("respuestas:inversa", r"\M{\sin x + \sin y = 2\sin\dfrac{S}{2}"))


def extremos_S(Sv, n=1200):
    vv = [math.sin(float(Sv) * i / n) + math.sin(float(Sv) * (n - i) / n) for i in range(n + 1)]
    return max(vv), min(vv)


_Ss = [sp.pi * sp.Rational(k, 12) for k in range(1, 13)]  # S = k pi/12, k = 1..12, es decir, (0, pi]
V.ok(all(abs(extremos_S(Sv)[0] - float(2 * sp.sin(Sv / 2))) < 1e-9 and abs(extremos_S(Sv)[1] - float(sp.sin(Sv))) < 1e-9 for Sv in _Ss)
     and all(abs(Sv - 0) <= Sv for Sv in _Ss) and all(0 < Sv / 2 <= sp.pi / 2 for Sv in _Ss),
     "inversa: con 0 < S <= pi, el máximo de sin x + sin y es 2 sin(S/2) y el mínimo, sin S (muestreo para S = k pi/12, k = 1..12)",
     en=[("respuestas:inversa", r"Con $x, y \ge 0$: $\lvert x - y \rvert \le x + y = S$"),
         ("respuestas:inversa", "En ese arco")])
V.ok(sp.simplify(2 * sp.sin(S_ / 2) * sp.cos(S_ / 2) - sp.sin(S_)) == 0
     and sp.solveset(sp.Eq(sp.sin(S_), sp.Rational(1, 2)), S_, sp.Interval.Lopen(0, sp.pi)) == sp.FiniteSet(sp.pi / 6, 5 * sp.pi / 6),
     "inversa (1): sin S = 1/2 con 0 < S <= pi da S = pi/6 o S = 5pi/6",
     en=("respuestas:inversa", r"(1) El mínimo es $\sin S"))
_malla_S = [sp.pi * sp.Rational(k, 12) for k in range(1, 13)]
V.ok([Sv for Sv in _malla_S if abs(extremos_S(Sv)[1] - 0.5) < 1e-9] == [sp.pi / 6, 5 * sp.pi / 6],
     "inversa (1): en la malla S = k pi/12, el mínimo de sin x + sin y vale 1/2 solo para S = pi/6 y S = 5pi/6 (muestreo de la suma)")
_s12 = (sp.sqrt(6) - sp.sqrt(2)) / 4
V.ok(sp.simplify(sp.sin(sp.pi / 12) - _s12) == 0 and sp.simplify(sp.sin(sp.pi / 4 - sp.pi / 6) - sp.sin(sp.pi / 4) * sp.cos(sp.pi / 6)
                                                            + sp.cos(sp.pi / 4) * sp.sin(sp.pi / 6)) == 0
     and sp.simplify(sp.sqrt(2) / 2 * sp.sqrt(3) / 2 - sp.sqrt(2) / 2 * sp.Rational(1, 2) - _s12) == 0 and sp.pi / 4 - sp.pi / 6 == sp.pi / 12,
     "inversa (2): sin(pi/12) = sin(pi/4 - pi/6) = (sqrt(2)/2)(sqrt(3)/2) - (sqrt(2)/2)(1/2) = (sqrt(6) - sqrt(2))/4",
     en=("respuestas:inversa", r"(2) Con $S = \frac{\pi}{6}$, el máximo es"))
V.ok(sp.simplify(2 * _s12 - (sp.sqrt(6) - sp.sqrt(2)) / 2) == 0 and abs(extremos_S(sp.pi / 6)[0] - float((sp.sqrt(6) - sp.sqrt(2)) / 2)) < 1e-9
     and round(float((sp.sqrt(6) - sp.sqrt(2)) / 2), 4) == 0.5176,
     "inversa (2): con S = pi/6 el máximo es 2 sin(pi/12) = (sqrt(6) - sqrt(2))/2 ≈ 0.5176 (muestreo)",
     en=("respuestas:inversa", r"El máximo es $2 \cdot \dfrac{\sqrt{6} - \sqrt{2}}{4}"))
_s512 = (sp.sqrt(6) + sp.sqrt(2)) / 4
V.ok(sp.simplify(sp.sin(5 * sp.pi / 12) - _s512) == 0 and sp.pi / 4 + sp.pi / 6 == 5 * sp.pi / 12
     and sp.simplify(sp.sqrt(2) / 2 * sp.sqrt(3) / 2 + sp.sqrt(2) / 2 * sp.Rational(1, 2) - _s512) == 0,
     "inversa (2): sin(5pi/12) = sin(pi/4 + pi/6) = (sqrt(2)/2)(sqrt(3)/2) + (sqrt(2)/2)(1/2) = (sqrt(6) + sqrt(2))/4",
     en=("respuestas:inversa", r"Con $S = \frac{5\pi}{6}$, el máximo es"))
V.ok(sp.simplify(2 * _s512 - (sp.sqrt(6) + sp.sqrt(2)) / 2) == 0 and abs(extremos_S(5 * sp.pi / 6)[0] - float((sp.sqrt(6) + sp.sqrt(2)) / 2)) < 1e-9
     and round(float((sp.sqrt(6) + sp.sqrt(2)) / 2), 4) == 1.9319
     and abs(extremos_S(5 * sp.pi / 6)[1] - 0.5) < 1e-9,
     "inversa (2): con S = 5pi/6 el máximo es 2 sin(5pi/12) = (sqrt(6) + sqrt(2))/2 ≈ 1.9319 y el mínimo sigue siendo 1/2 (muestreo)",
     en=("respuestas:inversa", r"El máximo es $2 \cdot \dfrac{\sqrt{6} + \sqrt{2}}{4}"))
V.ok(0 < 5 * sp.pi / 6 <= sp.pi and abs(extremos_S(5 * sp.pi / 6)[1] - 0.5) < 1e-9 and sp.pi / 6 != 5 * sp.pi / 6
     and sp.simplify(sp.sin(5 * sp.pi / 6) - sp.sin(sp.pi / 6)) == 0,
     "inversa, «Si se obtuvo solo S = pi/6»: S = 5pi/6 también cumple 0 < S <= pi y da el mismo mínimo 1/2 (sin(5pi/6) = sin(pi/6)), con otro máximo")
V.ok(not claves_chocan([sp.pi / 6, 5 * sp.pi / 6, (sp.sqrt(6) - sp.sqrt(2)) / 2, (sp.sqrt(6) + sp.sqrt(2)) / 2])
     and not claves_chocan([(sp.sqrt(6) - sp.sqrt(2)) / 2, (sp.sqrt(6) + sp.sqrt(2)) / 2]),
     "inversa: sus respuestas (pi/6, 5pi/6; (sqrt(6) - sqrt(2))/2, (sqrt(6) + sqrt(2))/2) no coinciden con la clave de ningún oficial de datos/problemas.csv")
V.ok(claves_chocan([sp.sqrt(3), sp.sqrt(3) / 2]) == ["B2016-1-3"],
     "control de la comprobación de claves: (sqrt(3), sqrt(3)/2) se detecta como la clave de este oficial y solo de él")

V.fin()
