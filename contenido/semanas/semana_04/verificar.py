"""Verificación del día 7 de la semana 4 (dia7.tex y respuestas_dia7.tex).

Los cuatro problemas del mixto:
  1. f(x) = e^{-x} - 1 + x - x^2/2 < 0 en x > 0; int_0^2 |f| dx = 1/3 + 1/e^2  (CAL.COMPF)
  2. angulo entre y=3x e y=x/2: pi/4; sin a - cos a = 1/3 => sin 2a = 8/9,
     sin^3 a - cos^3 a = 13/27                                                  (TRI.ANGREC; TRI.PIT; TRI.DOBLE)
  3. g(x) = sqrt(3) sin x - cos x en [0, pi]: g>1 <=> pi/3 < x < pi;
     max 2 (x=2pi/3), min -1 (x=0)                                              (TRI.MAXMIN; TRI.ECTRI)
  4. triangulo ABC (5, 7, 8): cos A = 1/7, S = 10 sqrt(3), R = 7 sqrt(3)/3,
     S(OBC) = 4 sqrt(3)/3                                                       (GEO.TRIANG; GEO.CIRCUNS; TRI.DOBLE)
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun as C  # noqa: E402

V = Item(__file__)
x, u, al = V.simbolos("x u alpha")


def cero(expr):
    e = sp.simplify(expr)
    return e == 0 or (e.is_number and abs(sp.N(e, 40)) < sp.Float("1e-30"))


# =============================================================================================
# 0. Datos del día 7, semana.json y enunciados
# =============================================================================================
V.ok(V.fila["semana"] == "4" and V.fila["dia"] == "7" and V.fila["en_frio"].split() == ["B2015-1-2", "B2020-1-2"],
     "el día 7 de la semana 4 tiene los dos oficiales en frío B2015-1-2 y B2020-1-2")
sem_json = json.loads((Path(__file__).parent / "semana.json").read_text(encoding="utf-8"))
V.ok(sem_json.get("semana") == 4
     and len(str(sem_json.get("titulo", "")).split()) <= 6
     and set((sem_json.get("dias") or {}).keys()) == {"1", "2", "3", "4", "5", "6"}
     and all(len(str(sem_json["dias"][str(d)]).split()) <= 6 for d in range(1, 7))
     and sem_json.get("estado") == "terminado",
     "semana.json: título ≤ 6 palabras, días 1..6 propios ≤ 6 palabras y estado «terminado»")

dia7 = (Path(__file__).parent / "dia7.tex").read_text(encoding="utf-8")
mixto = re.search(r"\\begin\{Mixto\}(.*?)\\end\{Mixto\}", dia7, re.S).group(1)
V.ok(len(re.findall(r"\\Intercalado\{", mixto)) == 4, "el mixto lleva cuatro problemas intercalados")
esencial = re.search(r"\\begin\{LoEsencial\}(.*?)\\end\{LoEsencial\}", dia7, re.S).group(1)
n_esencial = len(re.findall(r"\\Esencial\{", esencial))
V.ok(8 <= n_esencial <= 12 and r"\dfrac" not in dia7,
     f"«Lo esencial» lleva {n_esencial} reglas (8–12) y dia7.tex no usa \\dfrac fuera de Cuenta")
# Hipótesis de las reglas del día 7 iguales a las de las Herramientas CAL.COMPF, CAL.EXTR, TRI.ANGREC, TRI.ECTRI, TRI.MAXMIN, GEO.TRIANG y GEO.CIRCUNS
V.ok("en todo punto interior distinto de $a$" in esencial and "a la izquierda de $a$ el orden se invierte" in esencial
     and "$F^{\\prime}(a) = 0$ y $F^{\\prime\\prime} > 0$" in esencial and "sin inversión" in esencial
     and "$V^{\\prime}(x) \\neq 0$ para todo $x \\neq c$" in esencial and "de $-$ a $+$ en $c$" in esencial
     and "rectas no verticales de pendientes" in esencial
     and "las desigualdades de la tangente se leen por su monotonía" in esencial
     and "$(a, b) \\neq (0, 0)$" in esencial and "en el intervalo que recorre (contenido en $[-1, 1]$)" in esencial
     and "$a = \\mathrm{BC}$, $b = \\mathrm{CA}$, $c = \\mathrm{AB}$" in esencial
     and "$A = \\frac{\\pi}{2}$, $\\mathrm{BC}$ es un diámetro y $\\angle\\mathrm{BOC} = \\pi$" in esencial,
     "«Lo esencial»: F' > 0 salvo en a (y variante de segundo orden), crítico único, rectas no verticales, tangente por monotonía, síntesis con (a, b) ≠ (0, 0) y t en su recorrido, lados a = BC y caso recto del ángulo central (como las Herramientas)")
_resp7 = (Path(__file__).parent / "respuestas_dia7.tex").read_text(encoding="utf-8")
V.ok("R\\sin(x + \\phi)" in _resp7 and "\\phi = -\\frac{\\pi}{6}" in _resp7 and "R\\sin(x - \\phi)" not in _resp7
     and "agudo, recto u obtuso" in _resp7,
     "pistas del día 7: síntesis R sin(x + φ) con φ = −π/6 (convenio de TRI.MAXMIN) y ángulo A agudo, recto u obtuso (GEO.CIRCUNS)")

# =============================================================================================
# 1. Mixto 1: f(x) = e^{-x} - 1 + x - x^2/2 < 0 en x > 0; integral = 1/3 + 1/e^2
# =============================================================================================
xp = sp.Symbol("xp", positive=True)
f1 = sp.exp(-xp) - 1 + xp - xp**2 / 2
df1 = sp.diff(f1, xp)
ddf1 = sp.diff(f1, xp, 2)
V.ok(cero(df1 - (-sp.exp(-xp) + 1 - xp)) and cero(ddf1 - (sp.exp(-xp) - 1))
     and sp.solveset(sp.exp(-x) - 1 < 0, x, sp.S.Reals) == sp.Interval.open(0, sp.oo)
     and df1.subs(xp, 0) == 0 and f1.subs(xp, 0) == 0
     and all(float(f1.subs(xp, v)) < 0 for v in (0.01, 0.5, 1, 2, 5)),
     "Mixto 1(a): f''(x) = e^{-x} - 1 < 0 en x > 0, f'(0) = f(0) = 0 => f'(x) < 0 y f(x) < 0 en x > 0",
     en=[("respuestas_dia7", r"(a) $f'(x) = -e^{-x} + 1 - x$"),
         ("respuestas_dia7", r"En $x > 0$: $e^{-x} < 1$"),
         ("respuestas_dia7", r"Como $f'(0) = 0$ y $f'' < 0$"),
         ("respuestas_dia7", r"Por tanto, $f'(x) < f'(0) = 0$"),
         ("respuestas_dia7", r"Como $f(0) = 0$ y $f' < 0$"),
         ("respuestas_dia7", r"(b) Como $e^{-x} - (1 - x")])
F_prim = x - x**2 / 2 + x**3 / 6 + sp.exp(-x)
I_val = sp.integrate(-f1.subs(xp, x), (x, 0, 2))
I_esp = sp.Rational(1, 3) + sp.exp(-2)
V.ok(cero(sp.diff(F_prim, x) - (1 - x + x**2 / 2 - sp.exp(-x)))
     and cero(F_prim.subs(x, 2) - F_prim.subs(x, 0) - I_esp)
     and cero(I_val - I_esp) and float(I_esp) > 0,
     "Mixto 1(b): integral de -f(x) en [0, 2] = 1/3 + 1/e^2 > 0",
     en=[("respuestas_dia7", r"\Ini{I}{= \int_0^2"),
         ("respuestas_dia7", r"\Sig{= \left[x - \dfrac{x^2}{2}"),
         ("respuestas_dia7", r"\Sig{= \left(2 - 2 + \dfrac{4}{3}")])

# =============================================================================================
# 2. Mixto 2: rectas y = 3x, y = x/2 -> theta = pi/4; sin a - cos a = 1/3 -> 8/9 y 13/27
# =============================================================================================
m1, m2 = sp.Integer(3), sp.Rational(1, 2)
tan_th = sp.Abs((m1 - m2) / (1 + m1 * m2))
V.ok(m1 * m2 == sp.Rational(3, 2) != -1 and tan_th == 1 and sp.atan(tan_th) == sp.pi / 4,
     "Mixto 2(a): tan theta = |(3 - 1/2)/(1 + 3/2)| = 1 => theta = pi/4",
     en=[("respuestas_dia7", r"(a) Con $m_1 = 3$"),
         ("respuestas_dia7", r"\Ini{\tan\theta}"),
         ("respuestas_dia7", r"Como $\theta \in \left(0, \dfrac{\pi}{2}\right)$")])
s_m_c = sp.Rational(1, 3)
sin2a = 1 - s_m_c**2
p_sc = sin2a / 2
cubos = s_m_c * (1 + p_sc)
# Comprobar existencia explícita de alpha en (pi/4, pi/2)
al_val = sp.asin((sp.sqrt(17) + 1) / 6)
V.ok(sin2a == sp.Rational(8, 9) and p_sc == sp.Rational(4, 9) and cubos == sp.Rational(13, 27)
     and cero(sp.sin(al_val) - sp.cos(al_val) - s_m_c)
     and cero(sp.sin(2 * al_val) - sin2a)
     and cero(sp.sin(al_val)**3 - sp.cos(al_val)**3 - cubos)
     and float(sp.pi / 4) < float(al_val) < float(sp.pi / 2),
     "Mixto 2(b): sin 2a = 8/9, sin a cos a = 4/9, sin^3 a - cos^3 a = 13/27 y existe alpha en (pi/4, pi/2)",
     en=[("respuestas_dia7", r"(b) Elevando al cuadrado:"),
         ("respuestas_dia7", r"\Sig{= 1 - \sin 2\alpha}"),
         ("respuestas_dia7", r"\M{\dfrac{1}{9} = 1 - \sin 2\alpha"),
         ("respuestas_dia7", r"Existencia en $(0, \frac{\pi}{2})$"),
         ("respuestas_dia7", r"\Ini{\sin^3\alpha - \cos^3\alpha}"),
         ("respuestas_dia7", r"\Sig{= \dfrac{1}{3}\left(1 + \dfrac{4}{9}\right)")])
V.ok(s_m_c * (1 + sin2a) == sp.Rational(17, 27), "Mixto 2 SiSeObtuvo: (1/3)(1 + 8/9) = 17/27")

# =============================================================================================
# 3. Mixto 3: g(x) = sqrt(3) sin x - cos x en [0, pi]
# =============================================================================================
g3 = sp.sqrt(3) * sp.sin(x) - sp.cos(x)
g3_arm = 2 * sp.sin(x - sp.pi / 6)
V.ok(cero(sp.trigsimp(g3 - g3_arm))
     and cero(g3.subs(x, 0) - (-1))
     and cero(g3.subs(x, sp.pi / 3) - 1)
     and cero(g3.subs(x, 2 * sp.pi / 3) - 2)
     and cero(g3.subs(x, sp.pi) - 1)
     and all(float(g3.subs(x, v)) > 1 for v in (1.2, 2.0, 3.0))
     and all(float(g3.subs(x, v)) <= 1 for v in (0.0, 0.5, 1.0)),
     "Mixto 3: g(x) = 2 sin(x - pi/6), g > 1 <=> pi/3 < x < pi; max 2 en 2pi/3, min -1 en 0",
     en=[("respuestas_dia7", r"\Ini{g(x)}{= 2\left(\dfrac{\sqrt{3}}{2}\sin x"),
         ("respuestas_dia7", r"Sea $u = x - \dfrac{\pi}{6}$"),
         ("respuestas_dia7", r"(a) En $[-\frac{\pi}{6}, \frac{5\pi}{6}]$"),
         ("respuestas_dia7", r"\M{\dfrac{\pi}{6} < u < \dfrac{5\pi}{6}"),
         ("respuestas_dia7", r"(b) En el arco $[-\frac{\pi}{6}, \frac{5\pi}{6}]$"),
         ("respuestas_dia7", r"El mínimo de $\sin u$ en ese arco"),
         ("respuestas_dia7", r"Máximo global: $2 \cdot 1 = 2$")])

# =============================================================================================
# 4. Mixto 4: triangulo ABC (5, 7, 8)
# =============================================================================================
c4, b4, a4 = sp.Integer(5), sp.Integer(7), sp.Integer(8)
cosA = sp.Rational(c4**2 + b4**2 - a4**2, 2 * c4 * b4)
sinA = sp.sqrt(1 - cosA**2)
S_abc = sp.Rational(1, 2) * b4 * c4 * sinA
R4 = sp.simplify(a4 / (2 * sinA))
sin2A = sp.simplify(2 * sinA * cosA)
S_obc = sp.simplify(sp.Rational(1, 2) * R4**2 * sin2A)
h_obc = sp.sqrt(R4**2 - (a4 / 2)**2)
V.ok(c4 + b4 > a4 and cosA == sp.Rational(1, 7) and sinA == 4 * sp.sqrt(3) / 7
     and S_abc == 10 * sp.sqrt(3) and R4 == 7 * sp.sqrt(3) / 3
     and sin2A == 8 * sp.sqrt(3) / 49 and S_obc == 4 * sp.sqrt(3) / 3
     and cero(h_obc - 1 / sp.sqrt(3)) and cero(sp.Rational(1, 2) * a4 * h_obc - S_obc),
     "Mixto 4: cos A = 1/7, sin A = 4sqrt(3)/7, S = 10sqrt(3), R = 7sqrt(3)/3, S(OBC) = 4sqrt(3)/3",
     en=[("respuestas_dia7", r"(a) Desigualdad triangular: $5 + 7 = 12 > 8$"),
         ("respuestas_dia7", r"\Ini{\cos A}"),
         ("respuestas_dia7", r"Como $0 < A < \pi$, $\sin A"),
         ("respuestas_dia7", r"Área de $\triangle\mathrm{ABC}$:"),
         ("respuestas_dia7", r"Ley de senos:"),
         ("respuestas_dia7", r"(b) Como $\cos A = \dfrac{1}{7} > 0$"),
         ("respuestas_dia7", r"\M{\sin 2A = 2\sin A\cos A"),
         ("respuestas_dia7", r"Área de $\triangle\mathrm{OBC}$:"),
         ("respuestas_dia7", r"Comprobación por altura de $\triangle\mathrm{OBC}$:")])

# =============================================================================================
# 5. Ninguna respuesta coincide con un oficial de la semana 4
# =============================================================================================
claves_s4 = {r["clave"].strip() for r in C.leer_csv(C.DATOS / "problemas.csv") if r["semana"] == "4"}
for resp in (r"\dfrac{1}{3} + \dfrac{1}{e^2}", r"\dfrac{\pi}{4}", r"\dfrac{8}{9}", r"\dfrac{13}{27}",
             r"2 | -1", r"\dfrac{1}{7}", r"10\sqrt{3}", r"\dfrac{7\sqrt{3}}{3}", r"\dfrac{4\sqrt{3}}{3}"):
    V.ok(resp not in claves_s4, f"la respuesta «{resp}» no coincide con ninguna clave oficial de la semana 4")

V.fin()
