"""Verificación de MEXT 2018 · Sección 1 · Pregunta 4 (B2018-1-4)."""
import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, t = V.simbolos("x t")

# 1. Solución del oficial
f = sp.sin(3 * x)
u1, u2 = 3 * sp.Rational(5, 18) * sp.pi, 3 * sp.Rational(2, 3) * sp.pi
V.ok(u1 == 5 * sp.pi / 6 and u2 == 2 * sp.pi,
     "u = 3x en [5pi/6, 2pi]",
     en=("solucion", "Sea $u = 3x$;"))
V.ok(sp.pi / 2 < u1 and u2 < 5 * sp.pi / 2,
     "pi/2 y 5pi/2 quedan fuera de [5pi/6, 2pi]",
     en=("solucion", "no contiene a $\\dfrac{\\pi}{2}$"))
V.ok(sp.sin(5 * sp.pi / 6) == sp.Rational(1, 2) and sp.sin(sp.pi) == 0
     and all(sp.sin(v) <= 0 for v in [sp.pi, 7 * sp.pi / 6, 3 * sp.pi / 2, 2 * sp.pi]),
     "sin u decrece de 1/2 a 0 en [5pi/6, pi] y es <= 0 en [pi, 2pi]",
     en=[("solucion", "En $\\left[\\dfrac{5\\pi}{6}, \\pi\\right]$, $\\sin u$ decrece"),
         ("solucion", "el máximo es $\\dfrac{1}{2}$")])
V.ok(u1 < 3 * sp.pi / 2 < u2 and sp.sin(3 * sp.pi / 2) == -1,
     "3pi/2 está en [5pi/6, 2pi] y da sin(3pi/2) = -1",
     en=("solucion", "el mínimo de $\\sin u$ es $\\sin\\dfrac{3\\pi}{2} = -1$"))

mx = sp.simplify(f.subs(x, 5 * sp.pi / 18))
mn = sp.simplify(f.subs(x, sp.pi / 2))
V.confirmar("solucion", "mx", mx)
V.confirmar("solucion", "mn", mn)
V.clave([mx, mn])

# 2. Figura (figuras/solucion.tex)
V.ok(sp.cos(5 * sp.pi / 6) == -sp.sqrt(3) / 2 and sp.sin(5 * sp.pi / 6) == sp.Rational(1, 2)
     and sp.cos(3 * sp.pi / 2) == 0 and sp.sin(3 * sp.pi / 2) == -1,
     "figura: puntos (-sqrt(3)/2, 1/2) en 5pi/6 y (0, -1) en 3pi/2")

# 3. Discusión y Trampa
V.ok(sp.simplify(2 * sp.pi - 5 * sp.pi / 6) == 7 * sp.pi / 6 and 7 * sp.pi / 6 < 2 * sp.pi,
     "discusión: longitud del arco 7pi/6 < 2pi")
V.ok(sp.simplify(sp.diff(f, x) - 3 * sp.cos(3 * x)) == 0
     and f.subs(x, 5 * sp.pi / 18) == sp.Rational(1, 2)
     and f.subs(x, sp.pi / 2) == -1 and f.subs(x, 2 * sp.pi / 3) == 0,
     "método general: f'(x) = 3 cos 3x = 0 en x = pi/2; f(5pi/18)=1/2, f(pi/2)=-1, f(2pi/3)=0",
     en=[("solucion", "$f'(x) = 3\\cos 3x = 0$"),
         ("solucion", "$f\\left(\\dfrac{5\\pi}{18}\\right) = \\dfrac{1}{2}$"),
         ("solucion", "\\M{u = 3x \\in \\left[\\dfrac{5\\pi}{6}, 2\\pi\\right]}"),
         ("solucion", "Máximo en $u = \\dfrac{5\\pi}{6}$")])

# 4. Prácticas y respuestas
# Gemela: cos 2x en [pi/12, 2pi/3]
fg = sp.cos(2 * x)
V.ok(2 * sp.pi / 12 == sp.pi / 6 and 2 * 2 * sp.pi / 3 == 4 * sp.pi / 3,
     "gemela: u = 2x en [pi/6, 4pi/3]",
     en=("respuestas", "Con $u = 2x$, de $\\dfrac{\\pi}{12} \\le x \\le \\dfrac{2\\pi}{3}$"))
V.ok(sp.cos(sp.pi / 6) == sp.sqrt(3) / 2 and sp.cos(4 * sp.pi / 3) == sp.Rational(-1, 2)
     and sp.pi / 6 < sp.pi < 4 * sp.pi / 3 and sp.cos(sp.pi) == -1,
     "gemela: máximo sqrt(3)/2 en pi/6, mínimo -1 en pi (distinto de oficiales)",
     en=[("respuestas", "el máximo de $\\cos u$ está en un borde"),
         ("respuestas", "el mínimo es $\\cos\\pi = -1$")])
V.ok(all(not (sp.pi / 6 <= 2 * k * sp.pi <= 4 * sp.pi / 3) for k in range(-3, 4))
     and sp.cos(sp.pi / 6) > sp.cos(4 * sp.pi / 3),
     "gemela: los polos del máximo u = 0 y u = 2pi (2k pi) quedan fuera de [pi/6, 4pi/3]; el máximo se decide entre los bordes",
     en=("respuestas", "el máximo de $\\cos u$ está en un borde"))
V.confirmar("respuestas", "mx", sp.simplify(fg.subs(x, sp.pi / 12)))
V.confirmar("respuestas", "mn", sp.simplify(fg.subs(x, sp.pi / 2)))

# Variación: 2*cos(2x - pi/3) + 1 en [0, pi/2]
fv = 2 * sp.cos(2 * x - sp.pi / 3) + 1
V.ok(2 * 0 - sp.pi / 3 == -sp.pi / 3 and 2 * (sp.pi / 2) - sp.pi / 3 == 2 * sp.pi / 3,
     "variación: u en [-pi/3, 2pi/3]",
     en=("respuestas", "Sea $u = 2x - \\dfrac{\\pi}{3}$;"))
V.ok(-sp.pi / 3 < 0 < 2 * sp.pi / 3 and sp.cos(0) == 1
     and sp.cos(-sp.pi / 3) == sp.Rational(1, 2) and sp.cos(2 * sp.pi / 3) == sp.Rational(-1, 2),
     "variación: cos u max 1 en u=0, min -1/2 en u=2pi/3",
     en=[("respuestas", "\\cos u$ alcanza su máximo $1$"),
         ("respuestas", "el mínimo de $\\cos u$ es $-\\dfrac{1}{2}$")])
V.confirmar("respuestas", "mx", sp.simplify(fv.subs(x, sp.pi / 6)))
V.confirmar("respuestas", "mn", sp.simplify(fv.subs(x, sp.pi / 2)))
V.ok(fv.subs(x, sp.pi / 6) == 3 and fv.subs(x, sp.pi / 2) == 0,
     "variación: f max 3, min 0",
     en=("respuestas", "Máximo: $2 \\cdot 1 + 1 = 3$"))

# Transferencia: h(t) = 5 - 4*sin(pi*t/2) en [4/3, 10/3]
ht = 5 - 4 * sp.sin(sp.pi * t / 2)
V.ok(sp.pi * sp.Rational(4, 3) / 2 == 2 * sp.pi / 3 and sp.pi * sp.Rational(10, 3) / 2 == 5 * sp.pi / 3,
     "transferencia: u en [2pi/3, 5pi/3]",
     en=("respuestas", "Con $u = \\dfrac{\\pi t}{2}$,"))
V.ok(sp.sin(2 * sp.pi / 3) == sp.sqrt(3) / 2 and sp.sin(5 * sp.pi / 3) == -sp.sqrt(3) / 2
     and 2 * sp.pi / 3 < 3 * sp.pi / 2 < 5 * sp.pi / 3 and sp.sin(3 * sp.pi / 2) == -1,
     "transferencia: sin u max sqrt(3)/2 en 2pi/3, min -1 en 3pi/2",
     en=[("respuestas", "el máximo de $\\sin u$ es $\\dfrac{\\sqrt{3}}{2}$"),
         ("respuestas", "el mínimo de $\\sin u$ es $-1$")])
V.confirmar("respuestas", "mx", sp.simplify(ht.subs(t, 3)))
V.confirmar("respuestas", "mn", sp.simplify(ht.subs(t, sp.Rational(4, 3))))
V.ok(ht.subs(t, 3) == 9 and sp.simplify(ht.subs(t, sp.Rational(4, 3))) == 5 - 2 * sp.sqrt(3)
     and float(5 - 2 * sp.sqrt(3)) > 0,
     "transferencia: h max 9, min 5 - 2 sqrt(3) > 0",
     en=("respuestas", "Altura máxima: $5 - 4(-1) = 9"))

# Transferencia, inciso (2): menor T > 4/3 con altura mínima 1 en [4/3, T]
V.ok(sp.simplify(ht - 1 - 4 * (1 - sp.sin(sp.pi * t / 2))) == 0
     and all(sp.simplify(ht.subs(t, 1 + 4 * kk) - 1) == 0 for kk in range(-2, 3)),
     "transferencia (2): h(t) = 1 equivale a sin(pi t/2) = 1, es decir, t = 1 + 4k",
     en=("respuestas", "Inciso (2): la altura vale $1$ cuando"))
primeros = [1 + 4 * kk for kk in range(-2, 4) if 1 + 4 * kk > sp.Rational(4, 3)]
T_resp = min(primeros)
alt_min = lambda T: min(float(ht.subs(t, sp.Rational(4, 3) + (T - sp.Rational(4, 3)) * i / 400)) for i in range(401))
V.ok(T_resp == 5 and 2 * sp.pi / 3 > sp.pi / 2 and sp.pi * T_resp / 2 == 5 * sp.pi / 2
     and all(alt_min(sp.Rational(Tn, 10)) > 1 + 1e-6 for Tn in range(14, 50, 3))
     and abs(alt_min(sp.Integer(5)) - 1) < 1e-9,
     "transferencia (2): el primer t > 4/3 con h = 1 es 5 (u = 5pi/2); para T < 5 la altura mínima supera 1 y en T = 5 vale 1",
     en=("respuestas", "Con $u \\ge \\dfrac{2\\pi}{3}$"))
V.confirmar("respuestas", "T", T_resp)

# Generalización: regímenes según la longitud L del arco (múltiplos de pi/12)
doce = [Fr(i, 12) for i in range(-30, 31)]


def hay_polo(r1, r2, base):  # algún base + 2k en [r1, r2] (unidades de pi)
    return any(r1 <= base + 2 * kk <= r2 for kk in range(-12, 13))


regimen_ok = True
for i, r1 in enumerate(doce):
    for r2 in doce[i + 1:]:
        L = r2 - r1
        norte, sur = hay_polo(r1, r2, Fr(1, 2)), hay_polo(r1, r2, Fr(-1, 2))
        if L >= 2 and not (norte and sur):
            regimen_ok = False
        if 1 <= L < 2 and not (norte or sur):
            regimen_ok = False
        if L < 1 and (norte and sur):
            regimen_ok = False
V.ok(regimen_ok and sp.Rational(2) - sp.Rational(5, 6) == sp.Rational(7, 6) and 1 <= sp.Rational(7, 6) < 2,
     "generalización: L >= 2pi contiene polos norte y sur; pi <= L < 2pi, al menos uno; L < pi, no ambos; aquí L = 7pi/6")

# Citas de la Discusión contra sus claves oficiales
import comun as C  # noqa: E402
r_csv = {r["id"]: r for r in C.leer_csv(C.DATOS / "problemas.csv")}
V.ok(r"\sqrt{2}" in r_csv["B2019-1-5"]["clave"] and "-1" in r_csv["B2019-1-5"]["clave"]
     and sp.simplify(sp.sin(x) + sp.cos(x) - sp.sqrt(2) * sp.sin(x + sp.pi / 4)) == 0,
     "cita B2019-1-5: síntesis armónica sqrt(2) sin(x + pi/4) y clave oficial sqrt(2), -1")
y_, = V.simbolos("y")
V.ok(r"\sqrt{3}" in r_csv["B2016-1-3"]["clave"]
     and sp.simplify(sp.sin(x) + sp.sin(y_) - 2 * sp.sin((x + y_) / 2) * sp.cos((x - y_) / 2)) == 0,
     "cita B2016-1-3: suma a producto sin x + sin y = 2 sin((x+y)/2) cos((x-y)/2) con x + y fija (clave oficial sqrt(3), sqrt(3)/2)")
# B2024-1-3: sin x cos x = -1/4 equivale a sin 2x = -1/2 con 2x en [-pi, pi]; clave -pi/12 y -5pi/12
V.ok(sp.simplify(sp.sin(x) * sp.cos(x) - sp.sin(2 * x) / 2) == 0
     and all(abs(float(sp.sin(v) * sp.cos(v)) + 0.25) < 1e-12 and -sp.pi <= 2 * v <= sp.pi
             for v in [-sp.pi / 12, -5 * sp.pi / 12])
     and r"\dfrac{\pi}{12}" in r_csv["B2024-1-3"]["clave"],
     "cita B2024-1-3: sin x cos x = (1/2) sin 2x, con u = 2x en [-pi, pi]; las soluciones de la clave oficial lo cumplen")

# =============================================================================================
# 5. Prácticas adicionales (§4.5): combinada (d) e inversa (e)
# =============================================================================================
# La gemela conserva la propiedad del oficial: extremo interior y extremo en el borde
# (aquí el máximo en el borde izquierdo y el mínimo en un polo interior, como el oficial tiene el máximo en el borde y el mínimo interior)
ug1, ug2 = 2 * sp.pi / 12, 2 * 2 * sp.pi / 3
V.ok(ug1 < sp.pi < ug2 and sp.cos(sp.pi) == -1 and sp.cos(ug1) > sp.cos(ug2) and sp.cos(ug1) == sp.sqrt(3) / 2
     and all(not (ug1 <= 2 * k * sp.pi <= ug2) for k in range(-3, 4)),
     "gemela: máximo sqrt(3)/2 en el borde izquierdo y mínimo -1 en el polo interior u = pi, como en el oficial (máximo en el borde, mínimo interior)")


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


# --- Combinada (d): f(x) = 1/(3 - 2 sin 3x) en [pi/9, 4pi/9] (TRI.MAXMIN con ALG.MONO)
fq = 1 / (3 - 2 * sp.sin(3 * x))
xa, xb = sp.pi / 9, 4 * sp.pi / 9
V.ok(3 * xa == sp.pi / 3 and 3 * xb == 4 * sp.pi / 3,
     "combinada: u = 3x en [pi/3, 4pi/3]",
     en=("respuestas:combinada", r"Con $u = 3x$, de $\frac{\pi}{9} \le x \le \frac{4\pi}{9}$"))
V.ok(sp.pi / 3 < sp.pi / 2 < 4 * sp.pi / 3 and sp.sin(sp.pi / 2) == 1 and 3 * (sp.pi / 6) == sp.pi / 2 and xa < sp.pi / 6 < xb,
     "combinada: el polo norte pi/2 está en el arco y se alcanza en x = pi/6, del intervalo",
     en=("respuestas:combinada", r"El polo norte $u = \frac{\pi}{2}$ pertenece al arco"))
V.ok(4 * sp.pi / 3 < 3 * sp.pi / 2 and all(not (sp.pi / 3 <= -sp.pi / 2 + 2 * k * sp.pi <= 4 * sp.pi / 3) for k in range(-3, 4))
     and sp.sin(sp.pi / 3) == sp.sqrt(3) / 2 and sp.sin(4 * sp.pi / 3) == -sp.sqrt(3) / 2 and sp.sin(sp.pi / 3) > sp.sin(4 * sp.pi / 3)
     and 3 * xb == 4 * sp.pi / 3 and xb < sp.pi / 2,
     "combinada: ningún polo sur en [pi/3, 4pi/3] (3pi/2 queda fuera); el mínimo de sin u es -sqrt(3)/2, en x = 4pi/9",
     en=("respuestas:combinada", r"El polo sur $u = \frac{3\pi}{2}$ queda fuera"))
import math  # noqa: E402
_ms = [float(xa) + i * float(xb - xa) / 1200 for i in range(1201)]  # incluye x = pi/6 (i = 200) y los dos bordes
_sv = [math.sin(3 * m) for m in _ms]
Dsym = sp.Symbol("D", positive=True)
V.ok(abs(max(_sv) - 1) < 1e-9 and abs(min(_sv) + float(sp.sqrt(3) / 2)) < 1e-6
     and sp.simplify((3 - 2 * sp.Integer(1)) - 1) == 0 and sp.simplify(3 - 2 * (-sp.sqrt(3) / 2) - (3 + sp.sqrt(3))) == 0
     and min(3 - 2 * v for v in _sv) > 1 - 1e-9,
     "combinada: -sqrt(3)/2 <= sin 3x <= 1 en el intervalo (muestreo) y D = 3 - 2 sin 3x va de 1 a 3 + sqrt(3)",
     en=("respuestas:combinada", r"De $-\frac{\sqrt{3}}{2} \le \sin 3x \le 1$"))
V.ok(sp.simplify(sp.diff(1 / Dsym, Dsym) + 1 / Dsym**2) == 0 and sp.diff(1 / Dsym, Dsym).subs(Dsym, 1) < 0
     and all(1 / u > 1 / w for u, w in [(1, 2), (sp.Rational(3, 2), 3 + sp.sqrt(3)), (1, 3 + sp.sqrt(3))])
     and min(3 - 2 * v for v in _sv) >= 1 - 1e-9 > 0,
     "combinada: D >= 1 > 0 y d(1/D)/dD = -1/D^2 < 0: 1/D decrece en [1, 3 + sqrt(3)]",
     en=("respuestas:combinada", r"Como $D \ge 1 > 0$"))
V.ok(1 / sp.Integer(1) == 1 and sp.simplify(1 / (3 + sp.sqrt(3)) - fq.subs(x, xb)) == 0 and sp.simplify(fq.subs(x, sp.pi / 6)) == 1,
     "combinada: con D = 1 f vale 1 y con D = 3 + sqrt(3) vale 1/(3 + sqrt(3))",
     en=("respuestas:combinada", r"Máximo de $f$: con $D = 1$"))
V.ok(sp.simplify(sp.radsimp(1 / (3 + sp.sqrt(3))) - (3 - sp.sqrt(3)) / 6) == 0 and sp.expand((3 + sp.sqrt(3)) * (3 - sp.sqrt(3))) == 6
     and sp.simplify(1 / (3 + sp.sqrt(3)) - (3 - sp.sqrt(3)) / 6) == 0 and 9 - 3 == 6,
     "combinada: 1/(3 + sqrt(3)) = (3 - sqrt(3))/((3 + sqrt(3))(3 - sqrt(3))) = (3 - sqrt(3))/6",
     en=("respuestas:combinada", r"\dfrac{1}{3 + \sqrt{3}} = \dfrac{3 - \sqrt{3}}{(3 + \sqrt{3})"))
V.ok(sp.simplify(fq.subs(x, sp.pi / 6)) == 1 and sp.simplify(sp.sin(4 * sp.pi / 3) + sp.sqrt(3) / 2) == 0
     and sp.simplify(fq.subs(x, xb) - 1 / (3 + sp.sqrt(3))) == 0 and sp.simplify(3 - 2 * 1 - 1) == 0,
     "combinada: comprobación directa f(pi/6) = 1/(3 - 2) = 1 y f(4pi/9) = 1/(3 - 2 sin(4pi/3)) = 1/(3 + sqrt(3))",
     en=("respuestas:combinada", r"Comprobación: $f\left(\frac{\pi}{6}\right)"))
_fm = [1 / (3 - 2 * math.sin(3 * m)) for m in _ms]
mx_q, mn_q = sp.Integer(1), (3 - sp.sqrt(3)) / 6
V.ok(abs(max(_fm) - 1) < 1e-9 and abs(min(_fm) - float(mn_q)) < 1e-6 and float(mn_q) > 0.2113 and float(mn_q) < 0.2114
     and sp.simplify(fq.subs(x, xb) - mn_q) == 0 and not claves_chocan([mx_q, mn_q]),
     "combinada: el muestreo de f da máximo 1 y mínimo (3 - sqrt(3))/6 ≈ 0.2113; ninguna clave oficial coincide con (1, (3 - sqrt(3))/6)")
V.ok(sp.sin(3 * (sp.pi / 2)) == -1 and sp.pi / 2 > xb and all(not (xa <= -sp.pi / 6 + 2 * k * sp.pi / 3 <= xb) for k in range(-4, 5))
     and sp.Rational(1, 5) < mn_q and fq.subs(x, sp.pi / 2) == sp.Rational(1, 5),
     "combinada, «Si se obtuvo 1/5»: D = 5 exige sin 3x = -1, es decir, x = -pi/6 + 2k pi/3 (x = pi/2 para k = 1), fuera de [pi/9, 4pi/9]; 1/5 < (3 - sqrt(3))/6")

# --- Inversa (e): sin 3x en [pi/4, b] con máximo sqrt(2)/2 y mínimo -1; todos los b
b_ = sp.Symbol("b", positive=True)


def extremos_b(bv):
    """Extremos exactos de sin 3x en [pi/4, b]: candidatos = bordes y puntos críticos x = pi/6 + k pi/3 (cos 3x = 0)."""
    cand = [sp.pi / 4, bv] + [sp.pi / 6 + k * sp.pi / 3 for k in range(-2, 12) if sp.pi / 4 <= sp.pi / 6 + k * sp.pi / 3 <= bv]
    vv = [sp.sin(3 * c) for c in cand]
    return max(vv, key=float), min(vv, key=float)


def muestreo_b(bv, n=4000):
    return (max(math.sin(3 * (math.pi / 4 + (float(bv) - math.pi / 4) * i / n)) for i in range(n + 1)),
            min(math.sin(3 * (math.pi / 4 + (float(bv) - math.pi / 4) * i / n)) for i in range(n + 1)))


r2 = float(sp.sqrt(2) / 2)
V.ok(3 * sp.pi / 4 == 3 * (sp.pi / 4) and sp.sin(3 * sp.pi / 4) == sp.sqrt(2) / 2,
     "inversa: u = 3x en [3pi/4, 3b] y el valor inicial sin(3pi/4) = sqrt(2)/2",
     en=("respuestas:inversa", r"Con $u = 3x$, de $\frac{\pi}{4} \le x \le b$"))
polos_sur = sorted(-sp.pi / 2 + 2 * k * sp.pi for k in range(-2, 4) if -sp.pi / 2 + 2 * k * sp.pi >= 3 * sp.pi / 4)
V.ok(polos_sur[0] == 3 * sp.pi / 2 and sp.sin(polos_sur[0]) == -1 and 3 * sp.pi / 2 / 3 == sp.pi / 2,
     "inversa: el primer polo sur a partir de 3pi/4 es 3pi/2; 3b >= 3pi/2 equivale a b >= pi/2",
     en=("respuestas:inversa", r"Mínimo $-1$: el arco debe contener"))
V.ok(sp.sin(9 * sp.pi / 4) == sp.sqrt(2) / 2 and all(sp.sin(3 * sp.pi / 4 + i * (3 * sp.pi / 4) / 8) >= sp.sin(3 * sp.pi / 2) for i in range(9))
     and float(sp.sin(3 * sp.pi / 4 + 1 * sp.pi / 100)) < r2 and float(sp.sin(3 * sp.pi / 2 + sp.pi / 100)) > -1
     and extremos_b(sp.pi / 2)[1] == -1 and extremos_b(sp.pi / 2)[0] == sp.sqrt(2) / 2,
     "inversa: de 3pi/4 a 3pi/2 sin u decrece de sqrt(2)/2 a -1 (muestreo); después crece y sin(9pi/4) = sqrt(2)/2",
     en=("respuestas:inversa", r"De $u = \frac{3\pi}{4}$ a $u = \frac{3\pi}{2}$"))
_u_sup = [sp.Rational(i, 100) * sp.pi for i in range(226, 275)]
V.ok(all(float(sp.sin(u)) > r2 for u in _u_sup) and float(sp.sin(9 * sp.pi / 4 + sp.pi / 100)) > r2
     and float(sp.sin(11 * sp.pi / 4)) == float(sp.sin(3 * sp.pi / 4)) and sp.sin(11 * sp.pi / 4) == sp.sqrt(2) / 2
     and all(float(sp.sin(u)) <= r2 + 1e-12 for u in [sp.Rational(i, 100) * sp.pi for i in range(75, 226)]),
     "inversa: sin u <= sqrt(2)/2 en [3pi/4, 9pi/4] y sin u > sqrt(2)/2 en (9pi/4, 11pi/4) (muestreo)",
     en=("respuestas:inversa", r"Si $3b \le \frac{9\pi}{4}$, ningún valor"))
V.ok(sp.solve(sp.Eq(3 * b_, 9 * sp.pi / 4), b_) == [3 * sp.pi / 4] and sp.solve(sp.Eq(3 * b_, 3 * sp.pi / 2), b_) == [sp.pi / 2],
     "inversa: 3b <= 9pi/4 equivale a b <= 3pi/4 (y 3b >= 3pi/2 a b >= pi/2)",
     en=("respuestas:inversa", r"Máximo $\frac{\sqrt{2}}{2}$: $3b \le"))
_bs = [sp.Rational(k, 48) * sp.pi for k in range(13, 61)]
_cumplen = [bv for bv in _bs if extremos_b(bv) == (sp.sqrt(2) / 2, -1)]
V.ok(_cumplen == [bv for bv in _bs if sp.pi / 2 <= bv <= 3 * sp.pi / 4] and len(_cumplen) == 13
     and _cumplen[0] == sp.pi / 2 and _cumplen[-1] == 3 * sp.pi / 4,
     "inversa: en una malla de b = k pi/48 (k = 13..60), cumplen máximo sqrt(2)/2 y mínimo -1 exactamente los 13 valores de [pi/2, 3pi/4]",
     en=("respuestas:inversa", r"Las dos condiciones a la vez"))
V.ok(extremos_b(sp.pi / 2) == (sp.sqrt(2) / 2, -1) and extremos_b(3 * sp.pi / 4) == (sp.sqrt(2) / 2, -1)
     and all(abs(a_m - e_m) < 1e-6 for bv_ in (sp.pi / 2, 3 * sp.pi / 4) for a_m, e_m in zip(muestreo_b(bv_), (r2, -1.0)))
     and 3 * (sp.pi / 2) == 3 * sp.pi / 2 and 3 * (3 * sp.pi / 4) == 9 * sp.pi / 4,
     "inversa: con b = pi/2 (u hasta 3pi/2) y con b = 3pi/4 (u hasta 9pi/4) el máximo es sqrt(2)/2 y el mínimo -1",
     en=("respuestas:inversa", r"Los dos extremos sirven"))
V.ok(sp.simplify(sp.sin(6 * sp.pi / 5) + sp.sin(sp.pi / 5)) == 0 and round(float(sp.sin(6 * sp.pi / 5)), 2) == -0.59
     and sp.simplify(extremos_b(2 * sp.pi / 5)[1] - sp.sin(6 * sp.pi / 5)) == 0 and extremos_b(2 * sp.pi / 5)[1] > -1
     and sp.simplify(sp.sin(12 * sp.pi / 5) - sp.sin(2 * sp.pi / 5)) == 0 and round(float(sp.sin(12 * sp.pi / 5)), 2) == 0.95
     and sp.simplify(extremos_b(4 * sp.pi / 5)[0] - sp.sin(12 * sp.pi / 5)) == 0 and float(sp.sin(12 * sp.pi / 5)) > 0.71,
     "inversa: con b = 2pi/5 el mínimo es sin(6pi/5) ≈ -0.59 > -1; con b = 4pi/5 el máximo es sin(12pi/5) ≈ 0.95 > 0.71",
     en=("respuestas:inversa", r"Fuera del intervalo no sirve"))
V.ok(extremos_b(2 * sp.pi / 3) == (sp.sqrt(2) / 2, -1) and extremos_b(sp.pi / 2 + sp.pi / 50) == (sp.sqrt(2) / 2, -1)
     and sp.pi / 2 != 2 * sp.pi / 3,
     "inversa, «Si se obtuvo b = pi/2 como único valor»: también sirven, por ejemplo, b = 2pi/3 y b = pi/2 + pi/50")
V.ok(sp.sin(9 * sp.pi / 4) == sp.sin(sp.pi / 4) == sp.sin(3 * sp.pi / 4) and extremos_b(3 * sp.pi / 4)[0] == sp.sqrt(2) / 2
     and float(extremos_b(3 * sp.pi / 4 + sp.pi / 100)[0]) > r2 + 1e-4 and muestreo_b(3 * sp.pi / 4 + sp.pi / 100)[0] > r2 + 1e-4,
     "inversa, «Si se obtuvo pi/2 <= b < 3pi/4»: en b = 3pi/4 el máximo sigue siendo sqrt(2)/2 (se incluye); con b algo mayor ya lo supera")
V.ok(not claves_chocan([sp.pi / 2, 3 * sp.pi / 4]) and sp.pi / 2 < 3 * sp.pi / 4,
     "inversa: su respuesta (pi/2, 3pi/4) no coincide con la clave de ningún oficial de datos/problemas.csv")
V.ok(claves_chocan([sp.Rational(1, 2), -1]) == ["B2018-1-4"],
     "control de la comprobación de claves: (1/2, -1) se detecta como la clave de este oficial y solo de él")

V.fin()
