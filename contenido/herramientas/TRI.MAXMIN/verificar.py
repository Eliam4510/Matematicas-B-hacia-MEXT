"""Verificación de la Herramienta «Máximos y mínimos trigonométricos» (TRI.MAXMIN)."""
import math
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, y, a, b, phi, S, p, q, t, k = V.simbolos("x y a b phi S p q t k")
alpha, beta, u = V.simbolos("alpha beta u")
EPS = 1e-12
DOS_PI = 2 * math.pi

# 1. Síntesis armónica: (a/r)^2 + (b/r)^2 = 1 y r*sin(x + phi) = a*sin(x) + b*cos(x)
r = sp.sqrt(a**2 + b**2)
V.ok(sp.simplify((a / r)**2 + (b / r)**2) == 1,
     "(a/r)^2 + (b/r)^2 = 1 en la circunferencia unitaria",
     en=("herramienta", "\\left(\\frac{a}{r}\\right)^2 + \\left(\\frac{b}{r}\\right)^2 = 1"))

expr_arm = sp.expand_trig(r * sp.sin(x + phi)).subs({sp.cos(phi): a / r, sp.sin(phi): b / r})
V.igual(expr_arm, a * sp.sin(x) + b * sp.cos(x),
        "r sin(x + phi) = a sin x + b cos x cuando cos(phi) = a/r y sin(phi) = b/r",
        en=[("herramienta", "\\Ini{a\\sin x + b\\cos x}"),
            ("herramienta", "\\Sig{= r\\sin(x + \\phi)}")])


# 2. Lectura en el arco: regla del Resultado frente a un muestreo denso del arco
def polo_en_arco(u1, u2, base):
    """¿Hay algún base + 2n*pi (n entero) en [u1, u2]?"""
    n0 = math.ceil((u1 - base) / DOS_PI - EPS)
    return base + DOS_PI * n0 <= u2 + EPS


def lectura(f, u1, u2):
    """(máximo, mínimo) de sin o cos en [u1, u2] según la regla: polo dentro, ±1; si no, los bordes."""
    polo_norte, polo_sur = (math.pi / 2, -math.pi / 2) if f is math.sin else (0.0, math.pi)
    v1, v2 = f(u1), f(u2)
    mx = 1.0 if polo_en_arco(u1, u2, polo_norte) else max(v1, v2)
    mn = -1.0 if polo_en_arco(u1, u2, polo_sur) else min(v1, v2)
    return mx, mn


def muestreo(g, t1, t2, n=3000):
    vals = [g(t1 + (t2 - t1) * i / n) for i in range(n + 1)]
    return max(vals), min(vals)


malas = []
n_arcos = 0
doce = [Fr(i, 12) for i in range(-24, 25)]
for f in (math.sin, math.cos):
    for i, r1 in enumerate(doce):
        for r2 in doce[i + 1:]:
            u1, u2 = math.pi * float(r1), math.pi * float(r2)
            mx, mn = lectura(f, u1, u2)
            mxm, mnm = muestreo(f, u1, u2)
            n_arcos += 1
            if abs(mx - mxm) > 1e-4 or abs(mn - mnm) > 1e-4:
                malas.append((f.__name__, r1, r2))
V.ok(not malas and n_arcos == 2 * len(doce) * (len(doce) - 1) // 2,
     f"lectura en el arco: la regla coincide con el muestreo en {n_arcos} arcos de sin y cos (múltiplos de pi/12)",
     en=[("herramienta", "Sin polo norte en el arco, el máximo no está en un polo sur"),
         ("herramienta", "en un polo norte $\\sin u$ vale $1$ y en un polo sur vale $-1$")])

V.ok(all(abs(math.cos(math.pi / 2 + n * math.pi)) < 1e-12 for n in range(-6, 7))
     and all(abs(math.sin(math.pi / 2 + n * math.pi) - (-1)**n) < 1e-12 for n in range(-6, 7))
     and sp.simplify(sp.diff(sp.sin(u), u) - sp.cos(u)) == 0,
     "(sin u)' = cos u se anula en pi/2 + n*pi, donde sin u = (-1)^n (polos norte y sur alternados)",
     en=("herramienta", "Un extremo de $\\sin u$ en $[u_1, u_2]$ está en un borde"))

# La regla también vale tras la síntesis armónica con un desfase cualquiera (a, b racionales)
malas = []
for aa, bb in [(1, 1), (3, 1), (1, -3), (2, 5), (-4, 3), (5, -12), (-1, -2)]:
    rr = math.hypot(aa, bb)
    ph = math.atan2(bb, aa)
    for x1, x2 in [(-math.pi / 2, math.pi / 2), (0.0, math.pi), (-1.0, 4.0), (0.3, 0.9), (-3.0, 3.0)]:
        mx, mn = lectura(math.sin, x1 + ph, x2 + ph)
        mxm, mnm = muestreo(lambda s: aa * math.sin(s) + bb * math.cos(s), x1, x2)
        if abs(rr * mx - mxm) > 1e-4 or abs(rr * mn - mnm) > 1e-4:
            malas.append((aa, bb, x1, x2))
V.ok(not malas, "síntesis armónica: r * (lectura en el arco de x + phi) coincide con el muestreo de a sin x + b cos x")

# 3. Cuadrática restringida: derivada 2k(t - p) y regla del vértice frente a un muestreo
g = k * (t - p)**2 + q
V.ok(sp.simplify(sp.diff(g, t) - 2 * k * (t - p)) == 0,
     "g'(t) = 2k(t - p) solo cambia de signo en t = p (k != 0)",
     en=("herramienta", "Sea $g(t) = k(t - p)^2 + q$ con $k \\neq 0$"))


def regla_cuadratica(kk, pp, t1, t2):
    """(máximo, mínimo) de kk*(t - pp)^2 en [t1, t2] según la regla del Resultado."""
    gg = lambda tt: kk * (tt - pp)**2
    if t1 <= pp <= t2:
        lejano = t1 if abs(t1 - pp) >= abs(t2 - pp) else t2
        return (gg(lejano), gg(pp)) if kk > 0 else (gg(pp), gg(lejano))
    return max(gg(t1), gg(t2)), min(gg(t1), gg(t2))


malas = []
n_casos = 0
cuartos = [Fr(i, 4) for i in range(-4, 5)]
for kk in (Fr(-3), Fr(-1), Fr(-1, 2), Fr(1, 2), Fr(2)):
    for pp in (Fr(-2), Fr(-1), Fr(-1, 2), Fr(0), Fr(1, 4), Fr(1), Fr(3, 2)):
        for i, t1 in enumerate(cuartos):
            for t2 in cuartos[i + 1:]:
                mx, mn = regla_cuadratica(kk, pp, t1, t2)
                mxm, mnm = muestreo(lambda tt: float(kk) * (tt - float(pp))**2, float(t1), float(t2), 800)
                n_casos += 1
                if abs(float(mx) - mxm) > 1e-3 or abs(float(mn) - mnm) > 1e-3:
                    malas.append((kk, pp, t1, t2))
V.ok(not malas,
     f"cuadrática: la regla (vértice + borde más alejado; monótona si p queda fuera) coincide con el muestreo en {n_casos} casos",
     en=[("herramienta", "Si $p \\notin [t_1, t_2]$, $g$ es monótona y sus extremos"),
         ("herramienta", "Si $p \\in [t_1, t_2]$, $g(t) = q + k\\,(t - p)^2$ ordena")])

# La sustitución t = sin x + cos x (Resultado, tercera entrada)
V.ok(sp.simplify((sp.sin(x) + sp.cos(x))**2 - 1 - 2 * sp.sin(x) * sp.cos(x)) == 0
     and sp.simplify(sp.sin(x) + sp.cos(x) - sp.sqrt(2) * sp.sin(x + sp.pi / 4)) == 0,
     "t = sin x + cos x: t^2 = 1 + 2 sin x cos x y t = sqrt(2) sin(x + pi/4), con t en [-sqrt(2), sqrt(2)]")

# 4. Suma a producto: identidades y regla de la cuarta entrada (con cambio de signo si sin(S/2) < 0)
V.ok(sp.simplify(sp.sin(x) + sp.sin(y) - 2 * sp.sin((x + y) / 2) * sp.cos((x - y) / 2)) == 0
     and sp.simplify(sp.sin(alpha + beta) + sp.sin(alpha - beta) - 2 * sp.sin(alpha) * sp.cos(beta)) == 0
     and sp.simplify((x + y) / 2 + (x - y) / 2 - x) == 0 and sp.simplify((x + y) / 2 - (x - y) / 2 - y) == 0,
     "identidad suma a producto para sin x + sin y (sin(a + b) + sin(a - b) = 2 sin a cos b, con a + b = x, a - b = y)",
     en=[("herramienta", r"\Ini{\sin x + \sin y}{= \sin(\alpha + \beta) + \sin(\alpha - \beta)}"),
         ("herramienta", r"\Sig{= 2\sin\alpha\cos\beta = 2\sin\dfrac{x + y}{2}\cos\dfrac{x - y}{2}}")])
V.ok(sp.simplify(sp.cos(x) + sp.cos(y) - 2 * sp.cos((x + y) / 2) * sp.cos((x - y) / 2)) == 0
     and sp.simplify(sp.cos(alpha + beta) + sp.cos(alpha - beta) - 2 * sp.cos(alpha) * sp.cos(beta)) == 0,
     "identidad suma a producto para cos x + cos y (cos(a + b) + cos(a - b) = 2 cos a cos b); "
     "se enuncia en el Resultado y se demuestra en el Para profundizar de B2016-1-3")

malas = []
n_casos = 0
doce_pi = [math.pi * i / 12 for i in range(-24, 49)]
for f_par, fac in ((math.sin, math.sin), (math.cos, math.cos)):
    for Sk in (2, 3, 4, 6, 8, 9, 10, 14, 16, 20, 22):    # S = Sk*pi/6, con factor 2 sin(S/2) o 2 cos(S/2) != 0
        SS = math.pi * Sk / 6
        c = 2 * fac(SS / 2)
        if abs(c) < 1e-9:
            continue
        for i in range(0, len(doce_pi), 5):
            for j in range(i + 1, len(doce_pi), 7):
                # cotas sobre x e y (y = S - x): x en [x1, x2] e y en [y1, y2] = [S - x2 + d, S - x1]
                x1, x2 = doce_pi[i], doce_pi[j]
                y1, y2 = SS - x2 + 0.1 * (j - i) % 0.7, SS - x1
                a1, a2 = max(x1, SS - y2), min(x2, SS - y1)     # intervalo efectivo de x
                if a1 > a2:
                    continue
                mxc, mnc = lectura(math.cos, a1 - SS / 2, a2 - SS / 2)
                mx, mn = (c * mxc, c * mnc) if c > 0 else (c * mnc, c * mxc)
                mxm, mnm = muestreo(lambda s: f_par(s) + f_par(SS - s), a1, a2, 2000)
                n_casos += 1
                if abs(mx - mxm) > 1e-3 or abs(mn - mnm) > 1e-3:
                    malas.append((f_par.__name__, Sk, i, j))
V.ok(not malas and n_casos > 600,
     f"suma a producto con x + y = S y cotas sobre x e y: factor 2 sin(S/2) (senos) o 2 cos(S/2) (cosenos) por la lectura "
     f"del coseno en el arco de x - S/2, con cambio de signo si el factor es negativo, coincide con el muestreo en {n_casos} casos")

# 5. Figura (figuras/herramienta.tex): arco u en [u1, u2] = [-pi/6, 3*pi/4]
u_a = -sp.pi / 6
u_b = 3 * sp.pi / 4
V.ok(sp.cos(u_a) == sp.sqrt(3) / 2 and sp.sin(u_a) == sp.Rational(-1, 2)
     and sp.cos(u_b) == -sp.sqrt(2) / 2 and sp.sin(u_b) == sp.sqrt(2) / 2,
     "figura: extremos (-30 deg -> (sqrt(3)/2, -1/2), 135 deg -> (-sqrt(2)/2, sqrt(2)/2))")
mx_f, mn_f = lectura(math.sin, float(u_a), float(u_b))
V.ok(abs(mx_f - 1) < 1e-12 and abs(mn_f - float(sp.sin(u_a))) < 1e-12 and sp.sin(u_a) > -1,
     "figura: el polo norte pi/2 está en el arco (máximo 1); el polo sur queda fuera y el mínimo cae en u1 (sin u1 = -1/2 > -1)")

V.fin()
