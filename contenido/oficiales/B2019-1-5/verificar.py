"""Verificación de MEXT 2019 · Sección 1 · Pregunta 5 (B2019-1-5)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun as C  # noqa: E402

V = Item(__file__)
x, theta = V.simbolos("x theta")

# 1. Solución del oficial
f = sp.sin(x) + sp.cos(x)
ident = sp.sqrt(2) * sp.sin(x + sp.pi / 4)
V.ok(sp.simplify(f - ident) == 0, "sin x + cos x = sqrt(2) sin(x + pi/4)")

# Dominio |x| <= pi/2 => u = x + pi/4 en [-pi/4, 3pi/4]
u_min, u_max = -sp.pi / 2 + sp.pi / 4, sp.pi / 2 + sp.pi / 4
V.ok(u_min == -sp.pi / 4 and u_max == 3 * sp.pi / 4,
     "|x| <= pi/2 equivale a -pi/4 <= u <= 3pi/4",
     en=[("solucion", "De $|x| \\le \\dfrac{\\pi}{2}$"),
         ("solucion", "el argumento $u = x + \\dfrac{\\pi}{4}$")])
V.ok(sp.pi / 2 >= u_min and sp.pi / 2 <= u_max and sp.sin(sp.pi / 2) == 1,
     "u = pi/2 (x = pi/4) está en el arco y da sin u = 1",
     en=("solucion", "alcanza su máximo $1$ en $u = \\dfrac{\\pi}{2}$"))
V.ok((-sp.pi / 2 < u_min) and sp.sin(-sp.pi / 4) == -sp.sqrt(2) / 2 and sp.sin(3 * sp.pi / 4) == sp.sqrt(2) / 2
     and -sp.sqrt(2) / 2 < sp.sqrt(2) / 2,
     "u = -pi/2 queda fuera del arco; mínimo de sin u en u = -pi/4 vale -sqrt(2)/2",
     en=("solucion", "el mínimo de $\\sin u$ es $-\\dfrac{\\sqrt{2}}{2}$"))

# Ningún polo sur -pi/2 + 2k*pi en [-pi/4, 3pi/4]; sin u crece hasta pi/2 y decrece después (derivada cos u)
V.ok(all(not (-sp.pi / 4 <= -sp.pi / 2 + 2 * k * sp.pi <= 3 * sp.pi / 4) for k in range(-3, 4))
     and all(sp.cos(z) > 0 for z in [-sp.pi / 4, 0, sp.pi / 4, sp.pi / 3])
     and all(sp.cos(z) < 0 for z in [2 * sp.pi / 3, 3 * sp.pi / 4]),
     "ningún polo sur en el arco [-pi/4, 3pi/4]; sin u crece en [-pi/4, pi/2] y decrece en [pi/2, 3pi/4] (signo de cos u)",
     en=("solucion", r"Ningún polo sur $-\dfrac{\pi}{2} + 2k\pi$ pertenece al arco"))

mx = sp.simplify(f.subs(x, sp.pi / 4))
mn = sp.simplify(f.subs(x, -sp.pi / 2))
V.confirmar("solucion", "mx", mx)
V.confirmar("solucion", "mn", mn)
V.ok(mx == sp.sqrt(2) and mn == -1, "máximo sqrt(2), mínimo -1",
     en=[("solucion", "Máximo: $\\sqrt{2} \\cdot 1 = \\sqrt{2}$"),
         ("solucion", "Máximo en $u = \\dfrac{\\pi}{2}$"),
         ("solucion", "\\M{\\sin x + \\cos x = \\sqrt{2}\\sin\\left(x + \\dfrac{\\pi}{4}\\right)}")])
V.clave([mx, mn])

# 2. Figura (figuras/solucion.tex)
V.ok(sp.cos(-sp.pi / 4) == sp.sqrt(2) / 2 and sp.sin(-sp.pi / 4) == -sp.sqrt(2) / 2
     and sp.cos(3 * sp.pi / 4) == -sp.sqrt(2) / 2 and sp.sin(3 * sp.pi / 4) == sp.sqrt(2) / 2,
     "figura: extremos del arco en (sqrt(2)/2, -sqrt(2)/2) y (-sqrt(2)/2, sqrt(2)/2)")

# 3. Discusión y Trampa
df = sp.diff(f, x)
V.ok(sp.simplify(df - (sp.cos(x) - sp.sin(x))) == 0
     and sp.solve(sp.Eq(sp.tan(x), 1), x) == [sp.pi / 4]
     and f.subs(x, -sp.pi / 2) == -1 and sp.simplify(f.subs(x, sp.pi / 4)) == sp.sqrt(2) and f.subs(x, sp.pi / 2) == 1,
     "método general: f'(x) = cos x - sin x = 0 en x = pi/4; f(-pi/2) = -1, f(pi/4) = sqrt(2), f(pi/2) = 1",
     en=[("solucion", "$f'(x) = \\cos x - \\sin x = 0$"),
         ("solucion", "$f\\left(-\\dfrac{\\pi}{2}\\right) = -1$")])
V.ok(sp.simplify(f.subs(x, -3 * sp.pi / 4)) == -sp.sqrt(2),
     "trampa: -sqrt(2) ocurre en x = -3pi/4, fuera de [-pi/2, pi/2]")

# 4. Prácticas y respuestas
# Gemela: sqrt(3)*sin x + cos x en [0, pi/2]
fg = sp.sqrt(3) * sp.sin(x) + sp.cos(x)
V.ok(sp.simplify(fg - 2 * sp.sin(x + sp.pi / 6)) == 0, "gemela: sqrt(3)sin x + cos x = 2 sin(x + pi/6)")
V.ok(sp.pi / 6 <= sp.pi / 2 <= 2 * sp.pi / 3
     and sp.sin(sp.pi / 6) == sp.Rational(1, 2) and sp.sin(2 * sp.pi / 3) == sp.sqrt(3) / 2,
     "gemela: u en [pi/6, 2pi/3], máximo en u = pi/2, mínimo en u = pi/6",
     en=[("respuestas", "Con $0 \\le x \\le \\dfrac{\\pi}{2}$, se tiene $\\dfrac{\\pi}{6} \\le x + \\dfrac{\\pi}{6} \\le \\dfrac{2\\pi}{3}$"),
         ("respuestas", "el máximo de $\\sin u$ es $1$ en $u = \\dfrac{\\pi}{2}$"),
         ("respuestas", "el mínimo es $\\dfrac{1}{2}$ en $u = \\dfrac{\\pi}{6}$")])
V.confirmar("respuestas", "mx", sp.simplify(fg.subs(x, sp.pi / 3)))
V.confirmar("respuestas", "mn", sp.simplify(fg.subs(x, 0)))
V.ok(sp.simplify(fg.subs(x, sp.pi / 3)) == 2 and sp.simplify(fg.subs(x, 0)) == 1,
     "gemela: máximo 2, mínimo 1 (distintos de todos los oficiales)",
     en=("respuestas", "Máximo: $2 \\cdot 1 = 2$"))

# Variación: sin x - sqrt(3)*cos x en [-pi/2, pi/3] (polo sur dentro, polo norte fuera, comparación real de bordes)
fv = sp.sin(x) - sp.sqrt(3) * sp.cos(x)
V.ok(sp.simplify(fv - 2 * sp.sin(x - sp.pi / 3)) == 0, "variación: sin x - sqrt(3) cos x = 2 sin(x - pi/3)")
V.ok(-sp.pi / 2 - sp.pi / 3 == -5 * sp.pi / 6 and sp.pi / 3 - sp.pi / 3 == 0,
     "variación: u en [-5pi/6, 0]",
     en=("respuestas", r"De $-\dfrac{\pi}{2} \le x \le \dfrac{\pi}{3}$ resulta"))
V.ok(-5 * sp.pi / 6 <= -sp.pi / 2 <= 0 and fv.subs(x, -sp.pi / 6) == -2
     and all(not (-5 * sp.pi / 6 <= sp.pi / 2 + 2 * k * sp.pi <= 0) for k in range(-4, 4)),
     "variación: el polo sur u = -pi/2 está en el arco (x = -pi/6, f = -2) y ningún polo norte lo está",
     en=[("respuestas", r"El polo sur $u = -\dfrac{\pi}{2}$ pertenece a"),
         ("respuestas", "Ningún polo norte pertenece al arco")])
V.ok(sp.sin(-5 * sp.pi / 6) == sp.Rational(-1, 2) < 0 == sp.sin(0)
     and fv.subs(x, -sp.pi / 2) == -1 and fv.subs(x, sp.pi / 3) == 0,
     "variación: los bordes dan f(-pi/2) = -1 y f(pi/3) = 0; el máximo es el borde derecho",
     en=("respuestas", r"Máximo: $2 \cdot 0 = 0$"))
V.confirmar("respuestas", "mx", sp.simplify(fv.subs(x, sp.pi / 3)))
V.confirmar("respuestas", "mn", sp.simplify(fv.subs(x, -sp.pi / 6)))
# Comprobación independiente: muestreo denso del intervalo (máximo 0 en pi/3, mínimo -2 en -pi/6)
muestras = [(-sp.pi / 2 + i * (5 * sp.pi / 6) / 600) for i in range(601)]
valores = [float(fv.subs(x, m)) for m in muestras]
V.ok(abs(max(valores) - 0) < 1e-4 and abs(min(valores) + 2) < 1e-4,
     "variación: el muestreo de f en [-pi/2, pi/3] da máximo 0 y mínimo -2",
     en=("respuestas", r"Máximo: $2 \cdot 0 = 0$"))
# Ninguna práctica da la respuesta de un oficial (√2 y -1)
V.ok((0, -2) != (sp.sqrt(2), -1), "variación: (0, -2) no coincide con la clave del oficial")

# Transferencia: L(theta) = 4*cos(theta) + 4*sqrt(3)*sin(theta) en [0, pi/3]
L = 4 * sp.cos(theta) + 4 * sp.sqrt(3) * sp.sin(theta)
V.ok(sp.simplify(L - 8 * sp.sin(theta + sp.pi / 6)) == 0, "transferencia: L(theta) = 8 sin(theta + pi/6)")
V.ok(sp.pi / 6 <= sp.pi / 3 + sp.pi / 6 == sp.pi / 2,
     "transferencia: u en [pi/6, pi/2]",
     en=("respuestas", "Para $0 \\le \\theta \\le \\dfrac{\\pi}{3}$, se cumple $\\dfrac{\\pi}{6} \\le \\theta + \\dfrac{\\pi}{6} \\le \\dfrac{\\pi}{2}$"))
AP_t, BP_t = 4 * sp.cos(theta), 4 * sp.sin(theta)
V.ok(sp.simplify(AP_t**2 + BP_t**2 - 16) == 0 and AP_t.subs(theta, 0) == 4 and BP_t.subs(theta, 0) == 0,
     "transferencia: AP = 4 cos θ, BP = 4 sin θ con AP² + BP² = AB² = 16; en θ = 0 (P = B) dan AP = 4, BP = 0",
     en=[("respuestas", "Para $\\theta > 0$, como $\\mathrm{AB} = 4$ es diámetro"),
         ("respuestas", "$\\mathrm{AP} = 4\\cos\\theta$, $\\mathrm{BP} = 4\\sin\\theta$")])
V.confirmar("respuestas", "mn", sp.simplify(L.subs(theta, 0)))
V.confirmar("respuestas", "mx", sp.simplify(L.subs(theta, sp.pi / 3)))
V.ok(sp.simplify(L.subs(theta, 0)) == 4 and sp.simplify(L.subs(theta, sp.pi / 3)) == 8,
     "transferencia: mínimo 4 en theta = 0, máximo 8 en theta = pi/3",
     en=[("respuestas", "Mínimo en $\\theta = 0$"),
         ("respuestas", "En $\\left[\\dfrac{\\pi}{6}, \\dfrac{\\pi}{2}\\right]$, $\\sin u$ crece")])

# Citas de la Discusión contra sus claves oficiales
r_csv = {r["id"]: r for r in C.leer_csv(C.DATOS / "problemas.csv")}
# B2018-1-4: mismo guion con el argumento 3x (sin 3x en [5pi/18, 2pi/3]; clave 1/2 y -1)
V.ok(r"\sin 3x" in r_csv["B2018-1-4"]["enunciado"]
     and sp.sin(3 * sp.Rational(5, 18) * sp.pi) == sp.Rational(1, 2)
     and sp.sin(3 * sp.Rational(2, 3) * sp.pi) == 0
     and r"\dfrac{1}{2}" in r_csv["B2018-1-4"]["clave"],
     "cita B2018-1-4: enunciado con sin 3x en un intervalo y clave oficial 1/2 y -1")
# B2023-1-5: 1/(4 - a^3) es creciente en [-3/2, 3/2]: el mínimo está en el borde a = -3/2 (clave 8/59)
a_ = sp.Symbol("a", real=True)
h = 1 / (4 - a_**3)
V.ok(sp.simplify(sp.diff(h, a_) - 3 * a_**2 / (4 - a_**3)**2) == 0
     and sp.simplify(h.subs(a_, sp.Rational(-3, 2)) - sp.Rational(8, 59)) == 0
     and r"\dfrac{8}{59}" in r_csv["B2023-1-5"]["clave"],
     "cita B2023-1-5: h(a) = 1/(4 - a^3) tiene h' = 3a^2/(4 - a^3)^2 >= 0: extremo en el borde (clave oficial 8/59)")

# =============================================================================================
# 5. Prácticas adicionales (§4.5): combinada (d) e inversa (e)
# =============================================================================================
# La gemela conserva la propiedad del oficial: intervalo asimétrico en que el mínimo cae
# en un extremo y no en -amplitud (aquí amplitud 2, mínimo 1 en x = 0; ni el polo sur ni la cota -2 están en el arco)
V.ok(sp.simplify(fg.subs(x, 0)) == 1 and sp.simplify(fg.subs(x, sp.pi / 2)) == sp.sqrt(3)
     and all(not (sp.pi / 6 <= -sp.pi / 2 + 2 * k * sp.pi <= 2 * sp.pi / 3) for k in range(-3, 4))
     and (sp.pi / 6 + 2 * sp.pi / 3) / 2 != sp.pi / 2
     and sp.simplify(fg.subs(x, 0)) != -2,
     "gemela: arco asimétrico [pi/6, 2pi/3] sin polo sur; el mínimo 1 está en el extremo x = 0 y no en -2 (propiedad del oficial)")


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


# --- Combinada (d): f(x) = x + 2 cos x en [0, pi] (TRI.MAXMIN con CAL.EXTR)
fc = x + 2 * sp.cos(x)
dfc = sp.diff(fc, x)
V.ok(sp.simplify(dfc - (1 - 2 * sp.sin(x))) == 0
     and sp.solveset(sp.Eq(sp.sin(x), sp.Rational(1, 2)), x, sp.Interval(0, sp.pi)) == sp.FiniteSet(sp.pi / 6, 5 * sp.pi / 6),
     "combinada: f'(x) = 1 - 2 sin x y f' = 0 en [0, pi] solo en pi/6 y 5pi/6",
     en=[("respuestas:combinada", r"$f'(x) = 1 - 2\sin x$"),
         ("respuestas:combinada", r"En $[0, \pi]$, $\sin x = \dfrac{1}{2}$ ocurre solo")])
_signos = [(sp.Rational(1, 12), 1), (sp.pi / 2, -1), (sp.Rational(11, 12) * sp.pi, 1)]
V.ok(all(sp.sign(sp.N(dfc.subs(x, p))) == s for p, s in _signos)
     and all(sp.N(dfc.subs(x, p)) > 0 for p in (0, sp.pi / 12, sp.pi / 7, sp.pi))
     and all(sp.N(dfc.subs(x, p)) < 0 for p in (sp.pi / 5, sp.pi / 3, sp.pi / 2, sp.pi * sp.Rational(2, 3), sp.pi * sp.Rational(4, 5)))
     and all((sp.sin(p) < sp.Rational(1, 2)) == (sp.N(dfc.subs(x, p)) > 0) for p in (sp.pi / 12, sp.pi / 3, sp.pi / 2, 11 * sp.pi / 12)),
     "combinada: f' > 0 en [0, pi/6) y (5pi/6, pi]; f' < 0 en (pi/6, 5pi/6) (signo de 1 - 2 sin x)",
     en=("respuestas:combinada", r"$f'(x) > 0$ si $\sin x < \dfrac{1}{2}$"))
V.ok(fc.subs(x, 0) == 2 and sp.simplify(fc.subs(x, sp.pi)) == sp.pi - 2,
     "combinada: f(0) = 2 y f(pi) = pi - 2", en=("respuestas:combinada", r"$f(0) = 2$ y $f(\pi) = \pi - 2$"))
V.ok(sp.simplify(fc.subs(x, sp.pi / 6) - (sp.pi / 6 + sp.sqrt(3))) == 0
     and sp.simplify(fc.subs(x, 5 * sp.pi / 6) - (5 * sp.pi / 6 - sp.sqrt(3))) == 0,
     "combinada: f(pi/6) = pi/6 + sqrt(3) y f(5pi/6) = 5pi/6 - sqrt(3)",
     en=("respuestas:combinada", r"$f\left(\dfrac{\pi}{6}\right) = \dfrac{\pi}{6} + 2"))
_vals = {0: fc.subs(x, 0), sp.pi / 6: fc.subs(x, sp.pi / 6), 5 * sp.pi / 6: fc.subs(x, 5 * sp.pi / 6), sp.pi: fc.subs(x, sp.pi)}
V.ok([round(float(v), 2) for v in _vals.values()] == [2.0, 2.26, 0.89, 1.14],
     "combinada: valores aproximados 2, 2.26, 0.89, 1.14",
     en=("respuestas:combinada", "Valores aproximados"))
V.ok(sp.simplify((_vals[sp.pi / 6] - _vals[0]) - (_vals[sp.pi] - _vals[5 * sp.pi / 6])) == 0
     and sp.simplify(_vals[sp.pi / 6] - _vals[0] - (sp.pi / 6 + sp.sqrt(3) - 2)) == 0,
     "combinada: f(pi/6) - f(0) = pi/6 + sqrt(3) - 2 = f(pi) - f(5pi/6)",
     en=("respuestas:combinada", r"\M{f\left(\dfrac{\pi}{6}\right) - f(0)"))
V.ok(float(sp.pi / 6) > float(2 - sp.sqrt(3)) and round(float(sp.pi / 6), 2) == 0.52 and round(float(2 - sp.sqrt(3)), 2) == 0.27
     and _vals[sp.pi / 6] > _vals[0] and _vals[5 * sp.pi / 6] < _vals[sp.pi],
     "combinada: pi/6 ≈ 0.52 > 0.27 ≈ 2 - sqrt(3), de donde f(pi/6) > f(0) y f(5pi/6) < f(pi)",
     en=("respuestas:combinada", r"Esa diferencia es positiva"))
_dens = [sp.Rational(i, 3000) * sp.pi for i in range(3001)]
_muestra = [float(fc.subs(x, p)) for p in _dens]
V.ok(max(_vals.values(), key=float) == _vals[sp.pi / 6] and min(_vals.values(), key=float) == _vals[5 * sp.pi / 6]
     and abs(max(_muestra) - float(sp.pi / 6 + sp.sqrt(3))) < 1e-5 and abs(min(_muestra) - float(5 * sp.pi / 6 - sp.sqrt(3))) < 1e-5,
     "combinada: el máximo es pi/6 + sqrt(3) y el mínimo 5pi/6 - sqrt(3) (los cuatro candidatos y un muestreo de 3001 puntos)",
     en=("respuestas:combinada", r"El máximo es $f\left(\dfrac{\pi}{6}\right)"))
V.ok(sp.simplify(sp.pi / 6 + sp.sqrt(3) - (5 * sp.pi / 6 - sp.sqrt(3))) != 0
     and not claves_chocan([sp.pi / 6 + sp.sqrt(3), 5 * sp.pi / 6 - sp.sqrt(3)]),
     "combinada: su respuesta no coincide con la clave de ningún oficial de datos/problemas.csv")
# «Si se obtuvo 2 y pi - 2»: los bordes solos dan 2 y pi - 2, pero los puntos críticos los superan
V.ok(_vals[0] == 2 and _vals[sp.pi] == sp.pi - 2 and _vals[sp.pi / 6] > 2 and _vals[5 * sp.pi / 6] < sp.pi - 2
     and 2 != _vals[sp.pi / 6] and (2, sp.pi - 2) != (sp.pi / 6 + sp.sqrt(3), 5 * sp.pi / 6 - sp.sqrt(3)),
     "combinada, «Si se obtuvo 2 y pi - 2»: son los valores de los bordes; pi/6 + sqrt(3) > 2 y 5pi/6 - sqrt(3) < pi - 2")

# --- Inversa (e): a sin x + 2 cos x en [0, pi/2] con máximo 3; luego el mínimo
fa = a_ * sp.sin(x) + 2 * sp.cos(x)
malla = [sp.Rational(i, 400) * sp.pi / 2 for i in range(401)]


def extremos_inv(av):
    vv = [float(fa.subs({a_: av, x: p})) for p in malla]
    return max(vv), min(vv)


V.ok(all(abs(extremos_inv(av)[0] - 2) < 1e-9 for av in map(sp.Rational, ("0", "-1/2", "-1", "-3", "-7")))
     and all(sp.N(sp.diff(fa, x).subs({a_: av, x: p})) <= 0 for av in map(sp.Rational, ("0", "-1", "-5")) for p in malla)
     and fa.subs({a_: -4, x: 0}) == 2,
     "inversa (1): con a <= 0, f no crece en [0, pi/2] y su máximo es f(0) = 2 != 3",
     en=[("respuestas:inversa", r"Si $a \le 0$: $a\sin x$ no crece"),
         ("respuestas:inversa", r"El máximo es entonces $f(0) = 2 \ne 3$")])
V.ok(all(sp.simplify(av * sp.sin(x) + 2 * sp.cos(x) - sp.sqrt(av**2 + 4) * sp.sin(x + sp.atan2(2, av))) == 0
         for av in map(sp.Rational, ("1", "2", "3", "5", "1/2")))
     and all(0 < sp.atan2(2, av) < sp.pi / 2 for av in map(sp.Rational, ("1", "2", "3", "1/2"))),
     "inversa (1): con a > 0, a sin x + 2 cos x = sqrt(a^2 + 4) sin(x + phi), sin phi = 2/sqrt(a^2+4), cos phi = a/sqrt(a^2+4), phi agudo",
     en=("respuestas:inversa", r"Si $a > 0$: $f(x) = \sqrt{a^2 + 4}"))
V.ok(all(sp.atan2(2, av) < sp.pi / 2 < sp.atan2(2, av) + sp.pi / 2 for av in map(sp.Rational, ("1", "2", "3", "1/2", "5")))
     and all(abs(extremos_inv(av)[0] - float(sp.sqrt(av**2 + 4))) < 1e-4 for av in map(sp.Rational, ("1", "2", "3", "1/2"))),
     "inversa (1): el arco [phi, phi + pi/2] contiene pi/2 y el máximo es sqrt(a^2 + 4) (muestreo para a = 1/2, 1, 2, 3)",
     en=[("respuestas:inversa", r"Con $0 \le x \le \frac{\pi}{2}$, el argumento $u = x + \varphi$"),
         ("respuestas:inversa", r"El máximo de $f$ es $\sqrt{a^2 + 4}$")])
a_sol = sp.solve(sp.Eq(sp.sqrt(a_**2 + 4), 3), a_)
V.ok(sorted(a_sol, key=float) == [-sp.sqrt(5), sp.sqrt(5)] and [s for s in a_sol if s > 0] == [sp.sqrt(5)]
     and sp.expand(sp.sqrt(5)**2 + 4 - 9) == 0,
     "inversa (1): sqrt(a^2 + 4) = 3 da a^2 = 5; con a > 0, a = sqrt(5)",
     en=("respuestas:inversa", r"$\sqrt{a^2 + 4} = 3 \iff"))
V.confirmar("respuestas:inversa", "a", sp.sqrt(5))
_phi = sp.asin(sp.Rational(2, 3))
V.ok(sp.simplify(sp.cos(_phi) - sp.sqrt(5) / 3) == 0 and sp.simplify(sp.sin(_phi) - sp.Rational(2, 3)) == 0
     and sp.simplify(sp.tan(sp.pi / 2 - _phi) - sp.sqrt(5) / 2) == 0 and 0 < sp.pi / 2 - _phi < sp.pi / 2
     and sp.simplify(fa.subs({a_: sp.sqrt(5), x: sp.atan(sp.sqrt(5) / 2)}) - 3) == 0,
     "inversa (1): con a = sqrt(5), sin phi = 2/3, cos phi = sqrt(5)/3 y el máximo 3 se alcanza en x = arctan(sqrt(5)/2) de (0, pi/2)",
     en=("respuestas:inversa", r"Comprobación: con $a = \sqrt{5}$"))
V.ok(0 < _phi < sp.pi / 2 and _phi + sp.pi / 2 < sp.pi
     and all(not (_phi <= -sp.pi / 2 + 2 * kk * sp.pi <= _phi + sp.pi / 2) for kk in range(-4, 5))
     and all(sp.cos(_phi + t_) > 0 for t_ in (0,)) and sp.pi / 2 in sp.Interval(_phi, _phi + sp.pi / 2),
     "inversa (2): el arco [phi, phi + pi/2] contiene el polo norte pi/2 y ningún polo sur (queda dentro de (0, pi))",
     en=("respuestas:inversa", r"(2) Con $a = \sqrt{5}$, $f(x) = 3\sin(x + \varphi)$"))
V.ok(sp.simplify(sp.sin(_phi + sp.pi / 2) - sp.sqrt(5) / 3) == 0 and 2 < sp.sqrt(5) and sp.Rational(2, 3) < sp.sqrt(5) / 3
     and sp.simplify(3 * sp.sin(_phi) - 2) == 0,
     "inversa (2): sin(phi) = 2/3 < sqrt(5)/3 = sin(phi + pi/2); el menor es 2/3, en x = 0",
     en=("respuestas:inversa", r"$\sin\varphi = \frac{2}{3}$ y $\sin\left(\varphi + \frac{\pi}{2}\right)"))
mn_a, mx_a = extremos_inv(sp.sqrt(5))[1], extremos_inv(sp.sqrt(5))[0]
V.ok(abs(mn_a - 2) < 1e-9 and abs(mx_a - 3) < 1e-4 and fa.subs({a_: sp.sqrt(5), x: 0}) == 2,
     "inversa (2): con a = sqrt(5) el mínimo de f en [0, pi/2] es 2 (muestreo) y el máximo es 3",
     en=("respuestas:inversa", r"el mínimo es $3 \cdot \frac{2}{3} = 2$"))
V.ok(fa.subs({a_: sp.sqrt(5), x: 0}) == 2 and fa.subs({a_: sp.sqrt(5), x: sp.pi / 2}) == sp.sqrt(5) and 2.23 < float(sp.sqrt(5)) < 2.24,
     "inversa (2): f(0) = 2 y f(pi/2) = sqrt(5) ≈ 2.24",
     en=("respuestas:inversa", "Comprobación directa"))
# Unicidad: el máximo M(a) vale 2 si a <= 0 y sqrt(a^2 + 4) si a > 0, estrictamente creciente para a > 0
M = lambda av: 2 if av <= 0 else sp.sqrt(av**2 + 4)  # noqa: E731
_mallaA = [sp.Rational(i, 4) for i in range(-24, 25)]
V.ok([av for av in _mallaA if M(av) == 3] == [] and all(M(u) < M(w) for u, w in zip(_mallaA, _mallaA[1:]) if u > 0)
     and [av for av in _mallaA if abs(extremos_inv(av)[0] - 3) < 1e-4] == [] and abs(extremos_inv(sp.sqrt(5))[0] - 3) < 1e-4,
     "inversa (1): M(a) = 2 si a <= 0 y sqrt(a^2 + 4) si a > 0 (creciente): vale 3 una sola vez, en a = sqrt(5) (no es un múltiplo de 1/4)")
V.ok(extremos_inv(-sp.sqrt(5))[0] == 2 and fa.subs({a_: -sp.sqrt(5), x: 0}) == 2 and sp.sqrt(5)**2 == 5 == (-sp.sqrt(5))**2,
     "inversa, «Si se obtuvo a = ±sqrt(5)»: con a = -sqrt(5) el máximo de f en [0, pi/2] es 2, no 3")
V.ok(all(fa.subs({a_: sp.sqrt(5), x: p}) >= 0 for p in malla[::20]) and 3 * sp.sin(_phi) > 0
     and extremos_inv(sp.sqrt(5))[1] > 0,
     "inversa, «Si se obtuvo -3»: con a > 0, ambos sumandos son no negativos en [0, pi/2] y f >= 0; el mínimo es 2")
V.ok(not claves_chocan([sp.sqrt(5), 2]) and not claves_chocan([sp.sqrt(5)]) and sp.sqrt(5) != 2,
     "inversa: sus respuestas (sqrt(5) y 2) no coinciden con la clave de ningún oficial de datos/problemas.csv")
V.ok(claves_chocan([sp.sqrt(2), -1]) == ["B2019-1-5"],
     "control de la comprobación de claves: (sqrt(2), -1) se detecta como la clave de este oficial y solo de él")

V.fin()
