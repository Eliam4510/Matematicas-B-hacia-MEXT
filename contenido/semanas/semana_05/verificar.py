"""Verificación del día 7 de la semana 5 (dia7.tex y respuestas_dia7.tex).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos de cada problema del mixto (bien puestos, respuesta única y limpia);
  2. las hipótesis de «Lo esencial», copiadas de cada Herramienta;
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. que ningún problema del mixto dé la respuesta de un oficial (V.fila es la fila del día 7 en datos/dias.csv).

Los cuatro problemas del mixto:
  1. ABCD inscrito con AB = 2, BC = 5, CD = 10, DA = 11: cos B = -4/5, AC = 3 sqrt(5), BD = 5 sqrt(5);
     R = 5 sqrt(5)/2, S = 36 y, con PA = PB = PC = PD = 15/2, h = 5 y V = 60
     (GEO.CICLICO, GEO.G3D; GEO.TRIANG de la semana 4).
  2. Circunferencias por P(18, 9) tangentes a y = 0 y 3x - 4y = 0: centros (15, 5) y (27, 9), radios 5 y 9;
     PQ = 9 sqrt(10)/5 (GEO.BISEC, GEO.TANG, GEO.SECANT, GEO.CIRREC).
  3. f(x) = (x - 1) e^x en [0, 3]: creciente, cero en 1; integral e^3 + 2; integral con valor absoluto
     e^3 + 2e - 2 (CAL.INTDEF, CAL.INTABS).
  4. 25x^2 + 16y^2 + 100x - 96y - 156 = 0: focos (-2, 0) y (-2, 6); max PF1 PF2 = 25 en (2, 3) y (-6, 3);
     min PF1^2 + PF2^2 = 50 (GEO.CONICA; ALG.AMGM de la semana 1).
Modelo de estilo: contenido/semanas/semana_04/verificar.py.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp, _grupo  # noqa: E402

import comun as C  # noqa: E402

V = Item(__file__)
CARP = Path(__file__).resolve().parent
RAIZ = Path(__file__).resolve().parents[3]
half = sp.Rational(1, 2)
x, t = V.simbolos("x t")


def cero(expr):
    e = sp.simplify(expr)
    return e == 0 or (e.is_number and abs(sp.N(e, 40)) < sp.Float("1e-30"))


def norm(s):
    """Texto sin espacios, `\\,`, `~` ni `\\!`, para comparar fragmentos copiados."""
    return re.sub(r"\s+|\\,|\\!|~", "", s)


def leer(rel):
    return (RAIZ / rel).read_text(encoding="utf-8")


def cubre(cond, msg, *anclas):
    """Comprobación explícita que cubre los renglones de respuestas_dia7.tex que contienen cada ancla."""
    V.ok(cond, msg, en=[("respuestas_dia7", a) for a in anclas])


# =============================================================================================
# 0. Datos del día 7, semana.json, enunciados y «Lo esencial»
# =============================================================================================
V.ok(V.fila["semana"] == "5" and V.fila["dia"] == "7" and V.fila["en_frio"].split() == ["B2013-1-2", "B2018-1-3"],
     "el día 7 de la semana 5 tiene los dos oficiales en frío B2013-1-2 y B2018-1-3")
sem_json = json.loads((CARP / "semana.json").read_text(encoding="utf-8"))
V.ok(sem_json.get("semana") == 5
     and 0 < len(str(sem_json.get("titulo", "")).split()) <= 6
     and str(sem_json.get("lema", "")).strip().endswith(".")
     and 2 <= len(re.findall(r"[.!?](?:\s|$)", str(sem_json.get("presentacion", "")))) <= 4
     and set((sem_json.get("dias") or {}).keys()) == {"1", "2", "3", "4", "5", "6"}
     and all(0 < len(str(sem_json["dias"][str(d)]).split()) <= 6 for d in range(1, 7)),
     "semana.json: título ≤ 6 palabras, lema, presentación de 2–4 frases y días 1..6 propios ≤ 6 palabras")

dia7 = (CARP / "dia7.tex").read_text(encoding="utf-8")
resp7 = (CARP / "respuestas_dia7.tex").read_text(encoding="utf-8")
mixto = re.search(r"\\begin\{Mixto\}(.*?)\\end\{Mixto\}", dia7, re.S).group(1)
intercalados = []
for m in re.finditer(r"\\Intercalado\{", mixto):
    cont, _ = _grupo(mixto, m.end() - 1)
    intercalados.append(norm(cont))
V.ok(len(intercalados) == 4, "el mixto lleva cuatro problemas intercalados")
esencial_tex = re.search(r"\\begin\{LoEsencial\}(.*?)\\end\{LoEsencial\}", dia7, re.S).group(1)
entradas = []
for m in re.finditer(r"\\Esencial\{", esencial_tex):
    cont, _ = _grupo(esencial_tex, m.end() - 1)
    entradas.append(norm(cont))
V.ok(8 <= len(entradas) <= 12 and r"\dfrac" not in dia7 and "TODO" not in dia7 + resp7,
     f"«Lo esencial» lleva {len(entradas)} reglas (8–12), dia7.tex no usa \\dfrac y no queda ningún TODO")
V.ok(len(re.findall(r"\\begin\{SolucionIntercalado\}", resp7)) == 4, "respuestas_dia7.tex lleva las cuatro soluciones")

# Datos de cada problema tal como están impresos en dia7.tex
V.ok(all(s in intercalados[0] for s in (r"\mathrm{AB}=2", r"\mathrm{BC}=5", r"\mathrm{CD}=10", r"\mathrm{DA}=11",
                                        r"\mathrm{PA}=\mathrm{PB}=\mathrm{PC}=\mathrm{PD}=\frac{15}{2}")),
     "enunciado 1: AB = 2, BC = 5, CD = 10, DA = 11 y PA = PB = PC = PD = 15/2")
V.ok(all(s in intercalados[1] for s in (r"\ell_1\colony=0", r"\ell_2\colon3x-4y=0", r"(18,9)")),
     "enunciado 2: rectas y = 0 y 3x - 4y = 0 y punto P(18, 9)")
V.ok(all(s in intercalados[2] for s in (r"f(x)=(x-1)e^{x}", r"0\lex\le3", r"\int_0^3f(x)dx", r"\int_0^3\lvertf(x)\rvertdx")),
     "enunciado 3: f(x) = (x - 1) e^x en [0, 3] e integrales de f y de |f|")
V.ok(all(s in intercalados[3] for s in (r"25x^2+16y^2+100x-96y-156=0", r"\mathrm{PF}_1\cdot\mathrm{PF}_2",
                                        r"\mathrm{PF}_1^2+\mathrm{PF}_2^2")),
     "enunciado 4: 25x² + 16y² + 100x - 96y - 156 = 0, PF1·PF2 y PF1² + PF2²")

# ---------------------------------------------------------------------------------------------
# Hipótesis de «Lo esencial» = las de cada Herramienta (o del «Lo que te llevas»
# del oficial que las usa): cada fragmento debe aparecer idéntico en la regla y en su fuente.
# ---------------------------------------------------------------------------------------------
H = lambda c: leer(f"contenido/herramientas/{c}/herramienta.tex")  # noqa: E731
S = lambda i: leer(f"contenido/oficiales/{i}/solucion.tex")  # noqa: E731
COPIAS = [
    (0, "GEO.CICLICO", H("GEO.CICLICO"),
     [r"$B + D = \pi$", r"$A + C = \pi$", r"distinto de $\mathrm{A}$ y $\mathrm{C}$", r"$\mathrm{AC} = 2R\sin B$",
      r"$\cos D = -\cos B$", r"\frac{1}{2}\,(\mathrm{AB}\cdot\mathrm{BC} + \mathrm{CD}\cdot\mathrm{DA})\sin B",
      r"$\mathrm{AC}\cdot\mathrm{BD} = \mathrm{AB}\cdot\mathrm{CD} + \mathrm{BC}\cdot\mathrm{DA}$",
      r"Ptolomeo", r"opuesto a $\mathrm{B}$ mide $2B$", r"$B < \frac{\pi}{2}$"]),
    (1, "GEO.POLINS", H("GEO.POLINS"),
     [r"$n \ge 3$", r"$\theta_i \in (0, 2\pi)$", r"$\theta_1 + \cdots + \theta_n = 2\pi$",
      r"$S = \frac{1}{2}R^2\sum_{i=1}^{n}\sin\theta_i$", r"$\mathrm{P}_i\mathrm{P}_{i+1} = 2R\sin\frac{\theta_i}{2}$",
      r"$\theta_k > \pi$", r"$\theta_k = \pi$"]),
    (2, "GEO.G3D", H("GEO.G3D") + S("B2018-1-6"),
     [r"$V = \frac{1}{3}\sigma h$", r"medida perpendicularmente a ese plano y no a lo largo de una arista",
      r"$\mathrm{PA}^2 + \mathrm{AB}^2 = \mathrm{PB}^2$", r"$\mathrm{PA}^2 + \mathrm{AD}^2 = \mathrm{PD}^2$",
      r"$\mathrm{PA}^2 + \mathrm{PC}^2 = \mathrm{PB}^2 + \mathrm{PD}^2$",
      r"el vértice se proyecta sobre el centro si y solo si las cuatro aristas laterales son iguales",
      r"Si los datos son incompatibles no hay pirámide"]),
    (3, "GEO.CONC", H("GEO.CONC"),
     [r"$(a_i, b_i) \neq (0, 0)$", r"$\delta = a_1 b_2 - a_2 b_1", r"$(\lambda, \mu) \neq (0, 0)$",
      r"$L_1(x, y) = 0$ y $L_2(x, y) = 0$", r"$\lambda L_1 + \mu L_2 = 0$"]),
    (4, "GEO.BISEC", H("GEO.BISEC") + S("B2019-1-2"),
     [r"con $\mathrm{A}$ y $\mathrm{B}$ distintos de $\mathrm{O}$ y $\mathrm{O}$ fuera de la recta $\mathrm{AB}$",
      r"$\theta = \angle\mathrm{AOB} \in (0, \pi)$", r"da la mediana", r"$\vec{u} + \vec{v} \neq \vec{0}$",
      r"$\frac{\mathrm{AD}}{\mathrm{DB}} = \frac{a}{b}$", r"\tan\frac{\theta}{2} = \frac{\sin\theta}{1 + \cos\theta}",
      r"equidista de las rectas $\mathrm{OA}$ y $\mathrm{OB}$", r"perpendiculares entre sí"]),
    (5, "GEO.CIRREC", H("GEO.CIRREC"),
     [r"(1 + m^2)\,x^2 + 2(mu - p)\,x + p^2 + u^2 - r^2 = 0", r"$d = \lvert mp + u \rvert/\sqrt{1 + m^2}$",
      r"x_1 + x_2 = 2(p - mu)/(1 + m^2)", r"x_1 x_2 = (p^2 + u^2 - r^2)/(1 + m^2)", r"$2\sqrt{r^2 - d^2}$",
      r"$x = c$", r"$d = \lvert c - p \rvert$"]),
    (6, "GEO.TANG", H("GEO.TANG"),
     [r"$(x_0 - p)(x - p) + (y_0 - q)(y - q) = r^2$", r"$\sqrt{D^2 - r^2}$",
      r"$D^2 - r^2 = x_1^2 + y_1^2 + ax_1 + by_1 + c$", r"$(u^2 - r^2)\,m^2 - 2uw\,m + w^2 - r^2 = 0$",
      r"$m_1 \le m \le m_2$", r"$\lvert u \rvert > r$", r"$u = x_1 - p$", r"$w = y_1 - q$"]),
    (7, "GEO.SECANT", H("GEO.SECANT"),
     [r"$\lvert R_1 - R_2 \rvert < d < R_1 + R_2", r"$d^2 = R_1^2 + R_2^2 - 2R_1R_2\cos\varphi$",
      r"$\mathrm{PQ} = 2R_1R_2\sin\varphi/d$", r"$\psi = \pi - \varphi$", r"$d^2 = R_1^2 + R_2^2$",
      r"S = R_1^2\beta_1 + R_2^2\beta_2 - R_1R_2\sin\varphi", r"x^2 + y^2 + e_ix + f_iy + g_i = 0"]),
    (8, "GEO.CONICA (parábola)", H("GEO.CONICA"),
     [r"$(x - h)^2 = 4p\,(y - k)$", r"$p \neq 0$", r"$\mathrm{F}(h, k + p)$", r"$y = k - p$",
      r"$y = x^2$ corresponde a $p = \frac{1}{4}$", r"$(y - k)^2 = 4p\,(x - h)$", r"$x = h - p$"]),
    (9, "GEO.CONICA (elipse)", H("GEO.CONICA") + S("B2024-3"),
     [r"$\frac{(x - h)^2}{a^2} + \frac{(y - k)^2}{b^2} = 1$", r"$a > b > 0$", r"$c = \sqrt{a^2 - b^2}$",
      r"$\mathrm{PF}_1 + \mathrm{PF}_2 = 2a$", r"dentro de ella la suma es menor que $2a$ y fuera, mayor",
      r"$b > a$", r"$c = \sqrt{b^2 - a^2}$", r"dividir entre $2$ antes de aplicar la fórmula",
      r"\lvert a_2 - a_1\rvert"]),
    (10, "CAL.INTDEF", H("CAL.INTDEF"),
     [r"$\int_a^b f(x)\,dx = F(b) - F(a)$", r"una primitiva continua en todo $[a, b]$",
      r"\int_a^b u\,v'\,dx = \bigl[u\,v\bigr]_a^b - \int_a^b u'\,v\,dx", r"se evalúa en los dos extremos",
      r"$a < b$ y $f \le g$", r"$\int_a^b f\,dx \le \int_a^b g\,dx$", r"$\int_a^b f\,dx \ge 0$"]),
    (11, "CAL.INTABS", H("CAL.INTABS") + S("B2009-1-4"),
     [r"$a < b$", r"$c_1 < \dots < c_k$", r"Un cero en que $f$ no cambia de signo no obliga a partir",
      r"$\int_a^b \lvert f \rvert\,dx \ge \bigl\lvert \int_a^b f\,dx \bigr\rvert$",
      r"con igualdad si y solo si $f$ no cambia de signo en $[a, b]$",
      r"$\lvert F \rvert$ no es una primitiva de $\lvert f \rvert$",
      r"$\int_a^b \lvert f \rvert = \int_a^b f - 2\int_{\{f < 0\}} f$"]),
]
V.ok(len(COPIAS) == len(entradas), f"cada una de las {len(entradas)} reglas de «Lo esencial» tiene su lista de hipótesis a comprobar")
for idx, nombre, fuente, fragmentos in COPIAS:
    nf = norm(fuente)
    falt_regla = [f for f in fragmentos if norm(f) not in entradas[idx]]
    falt_fuente = [f for f in fragmentos if norm(f) not in nf]
    V.ok(not falt_regla and not falt_fuente and len(fragmentos) >= 5,
         f"«Lo esencial» {idx + 1} ({nombre}): {len(fragmentos)} hipótesis idénticas a las de la Herramienta"
         + (f" · faltan en la regla: {falt_regla}" if falt_regla else "")
         + (f" · faltan en la fuente: {falt_fuente}" if falt_fuente else ""))

# Contraejemplos de las hipótesis que las reglas declaran (cada afirmación de «no basta» es cierta)
# CONC: tres paralelas distintas anulan el determinante y no tienen punto común
M_par = sp.Matrix([[1, 1, -1], [1, 1, -2], [1, 1, -3]])
V.ok(M_par.det() == 0 and sp.solve([x + t - 1, x + t - 2], [x, t], dict=True) == [],
     "CONC: x + y = 1, 2, 3 anulan el determinante y no tienen punto común (hace falta δ ≠ 0)")
# CIRREC / INTDEF: 1/x² en [-1, 1] no es integrable en el sentido de Barrow
V.ok(sp.integrate(1 / x**2, (x, -1, 1)) == sp.oo and (-1 / x).subs(x, 1) - (-1 / x).subs(x, -1) == -2,
     "INTDEF: [−1/x] entre −1 y 1 da −2, pero 1/x² > 0 y la integral impropia diverge: Barrow exige primitiva continua")
# INTABS: |F| no es primitiva de |f| con f = x
V.ok(sp.integrate(sp.Abs(x), (x, -1, 1)) == 1 and sp.integrate(x, (x, -1, 1)) == 0,
     "INTABS: ∫|x| en [−1, 1] vale 1, pero |∫x| = 0: el valor absoluto no sale de la integral")
# G3D: con base rectangular, PA² + PC² = PB² + PD² para todo P; en un paralelogramo no rectángulo falla
ga, gb, gx, gy, gz = sp.symbols("ga gb gx gy gz", real=True)
def d3_(P, Q):
    return sum((P[i] - Q[i])**2 for i in range(3))
Pg = (gx, gy, gz)
V.ok(cero(d3_(Pg, (0, 0, 0)) + d3_(Pg, (ga, gb, 0)) - d3_(Pg, (ga, 0, 0)) - d3_(Pg, (0, gb, 0)))
     and d3_((0, 0, 1), (0, 0, 0)) + d3_((0, 0, 1), (3, 1, 0)) != d3_((0, 0, 1), (2, 0, 0)) + d3_((0, 0, 1), (1, 1, 0)),
     "G3D: con base rectangular PA² + PC² = PB² + PD² para cualquier P (identidad); en el paralelogramo A(0,0,0), B(2,0,0), D(1,1,0), C(3,1,0) no se cumple")
# BISEC: la suma sin normalizar apunta al punto medio
Ap, Bp = sp.Matrix([4, 0]), sp.Matrix([0, 3])
V.ok(list(Ap + Bp) == [4, 3] and (Ap / 4 + Bp / 3) == sp.Matrix([1, 1]) and 4 * 1 - 3 * 1 != 0
     and cero(sp.tan(sp.pi / 4) - sp.sin(sp.pi / 2) / (1 + sp.cos(sp.pi / 2))),
     "BISEC: con A(4, 0) y B(0, 3) (θ = π/2) la bisectriz es y = x, de dirección u + v = (1, 1); la suma sin normalizar apunta a (4, 3), que no es paralela")

# =============================================================================================
# 1. Mixto 1: cuadrilátero inscrito ABCD (2, 5, 10, 11) y pirámide de aristas laterales 15/2
# =============================================================================================
AB, BC, CD, DA = 2, 5, 10, 11
cB = sp.symbols("cB", real=True)
cosB = sp.Rational(AB**2 + BC**2 - CD**2 - DA**2, 2 * (AB * BC + CD * DA))
sinB = sp.sqrt(1 - cosB**2)
# coordenadas: B(0, 0), A(2, 0), C = 5(cos B, sin B)
Bq, Aq, Cq = (sp.Integer(0), sp.Integer(0)), (sp.Integer(AB), sp.Integer(0)), (BC * cosB, BC * sinB)
x0, y0, dx, dy = sp.symbols("x0 y0 dx dy", real=True)
sol_O = sp.solve([(x0 - Aq[0])**2 + (y0 - Aq[1])**2 - x0**2 - y0**2,
                  (x0 - Cq[0])**2 + (y0 - Cq[1])**2 - x0**2 - y0**2], [x0, y0], dict=True)[0]
Oq = (sol_O[x0], sol_O[y0])
Rq = sp.sqrt(Oq[0]**2 + Oq[1]**2)
# D en la circunferencia de ABC y a distancia 11 de A y 10 de C: se resuelven las tres condiciones
sols_D = sp.solve([(dx - Oq[0])**2 + (dy - Oq[1])**2 - Rq**2, (dx - Aq[0])**2 + (dy - Aq[1])**2 - DA**2], [dx, dy], dict=True)
Dq = None
for s_ in sols_D:
    cand = (sp.nsimplify(s_[dx]), sp.nsimplify(s_[dy]))
    if cero((cand[0] - Cq[0])**2 + (cand[1] - Cq[1])**2 - CD**2):
        Dq = cand
V.ok(Dq is not None, "Mixto 1: existe D en la circunferencia de A, B, C con DA = 11 y CD = 10 (el cuadrilátero inscrito existe)")


def dist2(P, Q):
    return sp.simplify((P[0] - Q[0])**2 + (P[1] - Q[1])**2)


def shoelace(pts):
    n = len(pts)
    return sp.simplify(half * sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)))


def giro(P, Q, R_):
    return sp.simplify((Q[0] - P[0]) * (R_[1] - Q[1]) - (Q[1] - P[1]) * (R_[0] - Q[0]))


orden = [Aq, Bq, Cq, Dq]
signos = [sp.sign(giro(orden[i], orden[(i + 1) % 4], orden[(i + 2) % 4])) for i in range(4)]
V.ok(cosB == sp.Rational(-4, 5) and sinB == sp.Rational(3, 5) and Cq == (-4, 3)
     and dist2(Aq, Bq) == 4 and dist2(Bq, Cq) == 25 and dist2(Cq, Dq) == 100 and dist2(Dq, Aq) == 121
     and len(set(signos)) == 1 and signos[0] != 0,
     "Mixto 1: con B(0, 0), A(2, 0), C(−4, 3) y D en la circunferencia, los lados miden 2, 5, 10, 11 y ABCD es convexo (giros del mismo signo)")
# (a)
angD = sp.acos(sp.simplify(((Cq[0] - Dq[0]) * (Aq[0] - Dq[0]) + (Cq[1] - Dq[1]) * (Aq[1] - Dq[1])) / (sp.sqrt(dist2(Cq, Dq)) * sp.sqrt(dist2(Aq, Dq)))))
angB = sp.acos(cosB)
cubre(cero(angD + angB - sp.pi) and cero(sp.cos(angD) + cosB),
      "Mixto 1: ∠CDA = π − ∠ABC y cos ∠CDA = −cos B (coordenadas: D está en la circunferencia)",
      r"(a) Sea $B = \angle\mathrm{ABC}$")
cubre(cero((AB**2 + BC**2 - 2 * AB * BC * cB) - (29 - 20 * cB)) and cero(dist2(Aq, Cq) - (29 - 20 * cosB)),
      "Mixto 1: AC² = 2² + 5² − 20 cos B = 29 − 20 cos B (y con cos B = −4/5, coordenadas: 45)",
      r"\Ini[En $\triangle\mathrm{ABC}$:]{\mathrm{AC}^2}")
cubre(cero((CD**2 + DA**2 + 2 * CD * DA * cB) - (221 + 220 * cB)) and cero(dist2(Aq, Cq) - (221 + 220 * cosB)),
      "Mixto 1: AC² = 10² + 11² + 220 cos B = 221 + 220 cos B (coordenadas: 45)",
      r"\Ini[En $\triangle\mathrm{ACD}$:]{\mathrm{AC}^2}")
cubre(sp.solve(sp.Eq(29 - 20 * cB, 221 + 220 * cB), cB) == [sp.Rational(-4, 5)] and 240 * sp.Rational(-4, 5) == -192,
      "Mixto 1: 29 − 20 cos B = 221 + 220 cos B ⇔ cos B = −4/5 (240 cos B = −192)",
      r"29 - 20\cos B = 221 + 220\cos B \iff")
cubre(29 - 20 * sp.Rational(-4, 5) == 45 and dist2(Aq, Cq) == 45,
      "Mixto 1: AC² = 29 + 16 = 45",
      r"\Ini{\mathrm{AC}^2}{= 29 - 20 \cdot")
cubre(sp.sqrt(45) == 3 * sp.sqrt(5) and sp.sqrt(1 - sp.Rational(16, 25)) == sp.Rational(3, 5),
      "Mixto 1: AC = √45 = 3√5 y sin B = 3/5",
      r"Por tanto, $\mathrm{AC} = 3\sqrt{5}$ y $\sin B")
AC_, BD_ = sp.sqrt(dist2(Aq, Cq)), sp.sqrt(dist2(Bq, Dq))
cubre(sp.simplify(AC_ * BD_) == AB * CD + BC * DA == 75,
      "Mixto 1: Ptolomeo con las coordenadas: AC·BD = 75 = 2·10 + 5·11",
      r"\Ini[Ptolomeo:]")
cubre(sp.simplify(75 / (3 * sp.sqrt(5)) - 5 * sp.sqrt(5)) == 0 and sp.simplify(BD_ - 5 * sp.sqrt(5)) == 0 and sp.simplify(25 / sp.sqrt(5) - 5 * sp.sqrt(5)) == 0,
      "Mixto 1: BD = 75/(3√5) = 25/√5 = 5√5, y la distancia BD de las coordenadas es 5√5",
      r"\mathrm{BD} = \dfrac{75}{3\sqrt{5}}")
# (b)
S_form = half * (AB * BC + CD * DA) * sinB
cubre(S_form == 36 and abs(shoelace(orden)) == 36,
      "Mixto 1: S = (1/2)(10 + 110)(3/5) = 36 y el área de ABCD por coordenadas es 36",
      r"(b) \Ini[Área:]{S}")
cubre(sp.simplify(AC_ / sinB - 5 * sp.sqrt(5)) == 0 and sp.simplify(2 * Rq - 5 * sp.sqrt(5)) == 0,
      "Mixto 1: 2R = AC/sin B = 3√5/(3/5) = 5√5 (y el circunradio de las coordenadas es 5√5/2)",
      r"\Ini[Radio:]{2R}")
cubre(sp.simplify(Rq - 5 * sp.sqrt(5) / 2) == 0 and all(cero(dist2(Oq, P) - Rq**2) for P in orden),
      "Mixto 1: R = 5√5/2 y los cuatro vértices están a esa distancia de O(1, 11/2)",
      r"Por tanto, $R = \dfrac{5\sqrt{5}}{2}$")
h_ = sp.Integer(5)
Hq = Oq
lat = sp.Rational(15, 2)
P3 = (Oq[0], Oq[1], h_)
d3 = lambda P, Q: sp.simplify((P[0] - Q[0])**2 + (P[1] - Q[1])**2 + (P[2] - Q[2])**2)  # noqa: E731
V.ok(all(cero(d3(P3, (X[0], X[1], 0)) - lat**2) for X in orden), "Mixto 1: con P sobre el centro y h = 5, PA = PB = PC = PD = 15/2")
cubre(all(cero(d3(P3, (X[0], X[1], 0)) - (dist2(Hq, X) + h_**2)) for X in orden),
      "Mixto 1: para cada vértice X, PX² = HX² + h² (H = pie de la altura en el centro)",
      r"Sea $\mathrm{H}$ el pie de la perpendicular")
cubre(all(cero(dist2(Hq, X) - Rq**2) for X in orden)
      and len({sp.simplify(dist2(Hq, X)) for X in orden}) == 1,
      "Mixto 1: HA = HB = HC = HD = R",
      r"Las cuatro distancias $\mathrm{HA}$")
cubre(cero(lat**2 - Rq**2 - 25) and sp.Rational(225, 4) - sp.Rational(125, 4) == 25,
      "Mixto 1: h² = 225/4 − 125/4 = 25",
      r"h^2 = \mathrm{PA}^2 - R^2")
# volumen: dos tetraedros PABC y PACD por determinantes
def vol_tet(P, Q, R_, T):
    M = sp.Matrix([[Q[i] - P[i] for i in range(3)], [R_[i] - P[i] for i in range(3)], [T[i] - P[i] for i in range(3)]])
    return sp.Abs(M.det()) / 6
A3, B3, C3, D3 = [(X[0], X[1], sp.Integer(0)) for X in orden]
V1 = vol_tet(P3, A3, B3, C3) + vol_tet(P3, A3, C3, D3)
cubre(sp.sqrt(25) == 5 and sp.Rational(1, 3) * 36 * 5 == 60 and sp.simplify(V1 - 60) == 0,
      "Mixto 1: V = (1/3)·36·5 = 60 y la suma de los tetraedros PABC y PACD por determinantes es 60",
      r"Por tanto, $h = 5$ y")
# SiSeObtuvo
c_mal = sp.solve(sp.Eq(29 - 20 * cB, 221 - 220 * cB), cB)[0]
V.ok(c_mal == sp.Rational(24, 25) and c_mal != cosB and sp.Rational(1, 3) * 36 * lat == 90 and h_ != lat,
     "Mixto 1 SiSeObtuvo: cos D = cos B daría cos B = 24/25 y tomar PA como altura daría V = 90 (la altura es 5)")

# =============================================================================================
# 2. Mixto 2: circunferencias por P(18, 9) tangentes a y = 0 y 3x - 4y = 0
# =============================================================================================
X0, Y0, rr = sp.symbols("X0 Y0 rr", real=True)
Pq = (18, 9)
V.ok(Pq[1] > 0 and 3 * Pq[0] - 4 * Pq[1] > 0, "Mixto 2: P(18, 9) está en el interior del ángulo agudo (y > 0 y 3x − 4y > 0)",
     en=[("respuestas_dia7", r"(a) Para $\mathrm{P}(18, 9)$")])
# todas las circunferencias tangentes a las dos rectas y que pasan por P (cuatro combinaciones de signo)
todas = set()
for s1 in (1, -1):
    for s2 in (1, -1):
        sistema = [Y0 - s1 * rr, 3 * X0 - 4 * Y0 - 5 * s2 * rr, (Pq[0] - X0)**2 + (Pq[1] - Y0)**2 - rr**2]
        for s_ in sp.solve(sistema, [X0, Y0, rr], dict=True):
            if s_[rr] > 0:
                todas.add((s_[X0], s_[Y0], s_[rr]))
V.ok(todas == {(15, 5, 5), (27, 9, 9)},
     "Mixto 2: las únicas circunferencias por P tangentes a ambas rectas (cuatro casos de signo) son las de centro (15, 5), r = 5 y (27, 9), r = 9",
     en=[("respuestas_dia7", r"Una circunferencia tangente a las dos rectas queda")])
th = sp.atan(sp.Rational(3, 4))
V.ok(cero(sp.tan(th) - sp.Rational(3, 4)) and cero(sp.cos(th) - sp.Rational(4, 5)) and cero(sp.sin(th) - sp.Rational(3, 5)),
     "Mixto 2: tan θ = 3/4, cos θ = 4/5 y sin θ = 3/5",
     en=[("respuestas_dia7", r"Sea $\theta$ el ángulo agudo")])
cubre(sp.Rational(3, 5) / (1 + sp.Rational(4, 5)) == sp.Rational(1, 3) and cero(sp.tan(th / 2) - sp.Rational(1, 3)),
      "Mixto 2: tan(θ/2) = (3/5)/(9/5) = 1/3",
      r"\tan\dfrac{\theta}{2} = \dfrac{\sin\theta}{1 + \cos\theta}")
tp = sp.Symbol("tp", positive=True)
y_m = sp.Symbol("y_m", real=True)
cubre(cero(sp.tan(th / 2) - sp.Rational(1, 3)) and cero(sp.Abs(3 * 3 * tp - 4 * tp) / 5 - tp)
      and sp.solve(sp.Eq(y_m, (3 * x - 4 * y_m) / 5), y_m) == [x / 3],
      "Mixto 2: el centro (3t, t) está en la recta y = x/3 (pendiente tan(θ/2)) y a distancia t de y = 0 y de 3x − 4y = 0",
      r"El centro es $(3t, t)$")
cubre(cero(sp.Abs(9 * tp - 4 * tp) / sp.sqrt(3**2 + 4**2) - tp),
      "Mixto 2: |9t − 4t|/√(3² + 4²) = t",
      r"Comprobación con $\ell_2$")
ec_t = sp.expand((18 - 3 * t)**2 + (9 - t)**2 - t**2)
cubre(cero(ec_t - 9 * (t**2 - 14 * t + 45)) and sp.solve(t**2 - 14 * t + 45, t) == [5, 9],
      "Mixto 2: (18 − 3t)² + (9 − t)² − t² = 9(t² − 14t + 45)",
      r"(18 - 3t)^2 + (9 - t)^2 = t^2")
cubre(sp.expand((t - 5) * (t - 9)) == t**2 - 14 * t + 45 and sp.solve((t - 5) * (t - 9), t) == [5, 9],
      "Mixto 2: (t − 5)(t − 9) = t² − 14t + 45, con raíces 5 y 9",
      r"(t - 5)(t - 9) = 0")
O1, O2, R1, R2 = (15, 5), (27, 9), 5, 9
cubre(all(cero((P_[0] - O_[0])**2 + (P_[1] - O_[1])**2 - R_**2) for (O_, R_) in ((O1, R1), (O2, R2)) for P_ in (Pq,))
      and all(cero(O_[1] - R_) and cero(sp.Abs(3 * O_[0] - 4 * O_[1]) / 5 - R_) for (O_, R_) in ((O1, R1), (O2, R2))),
      "Mixto 2: (15, 5; 5) y (27, 9; 9) pasan por P y son tangentes a ℓ1 (distancia = y del centro) y a ℓ2",
      r"Circunferencias: centro $(15, 5)$")
# (b): la bisectriz deja fijos los centros. Se contrasta la reflexión con la intersección algebraica.
x_comun, y_comun = sp.symbols("x_comun y_comun", real=True)
circunferencias = [(x_comun - O[0])**2 + (y_comun - O[1])**2 - R**2
                  for O, R in ((O1, R1), (O2, R2))]
puntos_comunes = set(sp.solve(circunferencias, (x_comun, y_comun)))
eje_unitario = sp.Matrix([3, 1]) / sp.sqrt(10)
punto_p = sp.Matrix(Pq)
punto_q = 2 * punto_p.dot(eje_unitario) * eje_unitario - punto_p
cubre(all(O[0] - 3 * O[1] == 0 for O in (O1, O2))
      and Pq[0] - 3 * Pq[1] != 0 and puntos_comunes == {Pq, tuple(punto_q)},
      "Mixto 2: el eje deja fijos los centros y la reflexión de P coincide con el otro punto de intersección",
      r"Reflejar $\mathrm{P}$ en la recta $x - 3y = 0$")
distancia_al_eje = sp.Abs(Pq[0] - 3 * Pq[1]) / sp.sqrt(10)
cubre(cero((punto_q - punto_p).norm() - 2 * distancia_al_eje)
      and cero(2 * distancia_al_eje - 9 * sp.sqrt(10) / 5),
      "Mixto 2: la distancia entre P y Q es el doble de la distancia al eje, 9√10/5",
      r"\mathrm{PQ} = 2\cdot\dfrac{\lvert 18 - 3\cdot9 \rvert}")
# SiSeObtuvo: y = 3x/8 no equidista de las rectas
V.ok(sp.Rational(3, 8) != sp.Rational(1, 3) and 3 == sp.Rational(3, 8) * 8
     and sp.Abs(3 * 8 - 4 * 3) / sp.Integer(5) == sp.Rational(12, 5) and sp.Rational(12, 5) != 3,
     "Mixto 2 SiSeObtuvo: (8, 3) está en y = 3x/8, a distancia 3 de ℓ1 y 12/5 de ℓ2 (no equidista), y 3/8 ≠ tan(θ/2) = 1/3")

# =============================================================================================
# 3. Mixto 3: f(x) = (x - 1) e^x en [0, 3]
# =============================================================================================
f3 = (x - 1) * sp.exp(x)
F3 = (x - 2) * sp.exp(x)
df3 = sp.diff(f3, x)
e3 = sp.exp(3)
I1 = sp.integrate(f3, (x, 0, 3))
I2 = sp.integrate(-f3, (x, 0, 1)) + sp.integrate(f3, (x, 1, 3))
import mpmath as mp  # noqa: E402
num_abs = mp.quad(lambda u: abs((u - 1) * mp.e**u), [0, 1, 3])
cubre(cero(df3 - x * sp.exp(x)),
      "Mixto 3(a): f'(x) = e^x + (x − 1)e^x = x e^x",
      r"(a) \Ini{f'(x)}")
cubre(sp.solveset(x * sp.exp(x) > 0, x, sp.Interval.Lopen(0, 3)) == sp.Interval.Lopen(0, 3) and df3.subs(x, 0) == 0,
      "Mixto 3(a): x e^x > 0 en (0, 3] (y f'(0) = 0 solo en el extremo)",
      r"En $(0, 3]$: $f'(x) = x\,e^x > 0$")
cubre(all(float(f3.subs(x, a_)) < float(f3.subs(x, b_)) for a_, b_ in [(0, 0.5), (0.5, 1), (1, 2), (2, 3), (0, 3)]),
      "Mixto 3(a): f crece (muestras de [0, 3]) y f' > 0 en (0, 3]: estrictamente creciente",
      r"Por tanto, $f$ es estrictamente creciente")
cubre(sp.solve(f3, x) == [1] and f3.subs(x, 1) == 0,
      "Mixto 3(a): f(x) = 0 solo en x = 1",
      r"f(x) = 0 \iff x - 1 = 0")
cubre(all(f3.subs(x, a_) < 0 for a_ in (0, sp.Rational(1, 2), sp.Rational(9, 10))) and all(f3.subs(x, a_) > 0 for a_ in (sp.Rational(11, 10), 2, 3)),
      "Mixto 3(a): f < 0 en [0, 1) y f > 0 en (1, 3] (muestras)",
      r"Por la monotonía")
u3, v3 = x - 1, sp.exp(x)
cubre(cero(sp.diff(u3, x) - 1) and cero(sp.diff(v3, x) - sp.exp(x)),
      "Mixto 3(b): u = x − 1, v' = e^x, u' = 1, v = e^x",
      r"(b) Por partes")
cubre(cero(((x - 1) * sp.exp(x)).subs(x, 3) - ((x - 1) * sp.exp(x)).subs(x, 0) - (2 * e3 + 1)),
      "Mixto 3(b): [(x − 1)e^x] de 0 a 3 = 2e³ + 1",
      r"\Ini{\bigl[(x - 1)\,e^x\bigr]_0^3}")
cubre(cero((2 * e3 + 1) - (e3 - 1) - (e3 + 2)) and cero(I1 - (e3 + 2)) and cero(sp.integrate(sp.exp(x), (x, 0, 3)) - (e3 - 1)),
      "Mixto 3(b): ∫₀³ f = (2e³ + 1) − (e³ − 1) = e³ + 2 (SymPy: igual)",
      r"\Ini{\int_0^3 f(x)\,dx}")
cubre(cero(sp.diff(F3, x) - f3),
      "Mixto 3(c): F(x) = (x − 2)e^x cumple F' = f",
      r"(c) Sea $F(x) = (x - 2)\,e^x$")
cubre(all(f3.subs(x, a_) <= 0 for a_ in (0, sp.Rational(1, 3), 1)) and all(f3.subs(x, a_) >= 0 for a_ in (1, 2, 3)),
      "Mixto 3(c): |f| = −f en [0, 1] y |f| = f en [1, 3]",
      r"Por (a), $\lvert f \rvert = -f$")
cubre(cero(I2 - (-(F3.subs(x, 1) - F3.subs(x, 0)) + (F3.subs(x, 3) - F3.subs(x, 1)))),
      "Mixto 3(c): ∫|f| = −[F]₀¹ + [F]₁³",
      r"\Ini{\int_0^3 \lvert f(x) \rvert\,dx}")
cubre(F3.subs(x, 0) == -2 and cero(F3.subs(x, 1) + sp.E) and cero(F3.subs(x, 3) - e3)
      and cero(-(-sp.E + 2) + (e3 + sp.E) - (e3 + 2 * sp.E - 2)) and cero(I2 - (e3 + 2 * sp.E - 2))
      and abs(float(sp.N(e3 + 2 * sp.E - 2)) - float(num_abs)) < 1e-9,
      "Mixto 3(c): ∫|f| = −(2 − e) + (e³ + e) = e³ + 2e − 2 ≈ 23.5 (SymPy y cuadratura numérica por tramos coinciden)",
      r"\Sig{= -\bigl(-e - (-2)\bigr)", r"\Sig{= e^3 + 2e - 2}")
V.ok(cero(I1 - (e3 + 2)) and I1 != I2 and sp.N(I2) > sp.N(I1),
     "Mixto 3 SiSeObtuvo: ∫f = e³ + 2 ≠ ∫|f| y ∫|f| > ∫f (f < 0 en [0, 1))")

# =============================================================================================
# 4. Mixto 4: elipse 25x² + 16y² + 100x - 96y - 156 = 0
# =============================================================================================
y_ = sp.Symbol("y", real=True)
ec = 25 * x**2 + 16 * y_**2 + 100 * x - 96 * y_ - 156
cubre(cero(sp.expand(25 * (x + 2)**2 - 100) - (25 * x**2 + 100 * x)),
      "Mixto 4(a): 25x² + 100x = 25(x + 2)² − 100",
      r"(a) \Ini{25x^2 + 100x}")
cubre(cero(sp.expand(16 * (y_ - 3)**2 - 144) - (16 * y_**2 - 96 * y_)),
      "Mixto 4(a): 16y² − 96y = 16(y − 3)² − 144",
      r"\Ini{16y^2 - 96y}")
cubre(cero(sp.expand(25 * (x + 2)**2 + 16 * (y_ - 3)**2 - 400) - ec) and 100 + 144 + 156 == 400,
      "Mixto 4(a): 25x² + 16y² + 100x − 96y − 156 = 25(x + 2)² + 16(y − 3)² − 400 y 100 + 144 + 156 = 400",
      r"25(x + 2)^2 + 16(y - 3)^2 = 400")
cubre(cero(sp.expand(((x + 2)**2 / 16 + (y_ - 3)**2 / 25 - 1) * 400) - ec),
      "Mixto 4(a): (x + 2)²/16 + (y − 3)²/25 = 1 equivale a la ecuación dada",
      r"\dfrac{(x + 2)^2}{16} + \dfrac{(y - 3)^2}{25} = 1")
cubre(sp.solve([sp.diff(ec, x), sp.diff(ec, y_)], [x, y_], dict=True) == [{x: -2, y_: 3}]
      and sorted(sp.solve(ec.subs(x, -2), y_)) == [-2, 8] and sorted(sp.solve(ec.subs(y_, 3), x)) == [-6, 2],
      "Mixto 4(a): centro (−2, 3) (punto crítico de la ecuación), semieje vertical 5 (y = −2 y 8 con x = −2) > semieje horizontal 4 (x = −6 y 2 con y = 3)",
      r"Centro $(-2, 3)$. Como $25 > 16$")
cubre(sp.sqrt(5**2 - 4**2) == 3,
      "Mixto 4(a): c = √(25 − 16) = 3",
      r"\Ini{c}{= \sqrt{5^2 - 4^2} = 3}")
tt = sp.Symbol("tt", real=True)
Pe = (-2 + 4 * sp.cos(tt), 3 + 5 * sp.sin(tt))
F1, F2 = (-2, 0), (-2, 6)
PF1sq = sp.expand((Pe[0] - F1[0])**2 + (Pe[1] - F1[1])**2)
PF2sq = sp.expand((Pe[0] - F2[0])**2 + (Pe[1] - F2[1])**2)
cubre(cero(ec.subs({x: Pe[0], y_: Pe[1]}))
      and cero(PF1sq - (5 + 3 * sp.sin(tt))**2) and cero(PF2sq - (5 - 3 * sp.sin(tt))**2)
      and (-2, 3 - 3) == F1 and (-2, 3 + 3) == F2,
      "Mixto 4(a): P = (−2 + 4 cos τ, 3 + 5 sin τ) está en la elipse y dista 5 ± 3 sin τ de F1(−2, 0) y F2(−2, 6): son los focos",
      r"Focos: $\mathrm{F}_1(-2, 3 - 3)")
# los focos propuestos por el error típico no cumplen la suma constante
Fm1, Fm2 = (1, 3), (-5, 3)
def suma(Pn, A_, B_):
    return sp.sqrt((Pn[0] - A_[0])**2 + (Pn[1] - A_[1])**2) + sp.sqrt((Pn[0] - B_[0])**2 + (Pn[1] - B_[1])**2)
V.ok(suma((-2, 8), Fm1, Fm2) != suma((2, 3), Fm1, Fm2) and suma((-2, 8), F1, F2) == suma((2, 3), F1, F2) == 10,
     "Mixto 4 SiSeObtuvo: (1, 3) y (−5, 3) no son focos (la suma de distancias no es constante) y (−2, 0), (−2, 6) sí (suma 10)")
cubre(cero(sp.simplify(sp.sqrt(PF1sq) + sp.sqrt(PF2sq)).subs(tt, 0.7) - 10) and 2 * 5 == 10,
      "Mixto 4(b): PF1 + PF2 = 2·5 = 10 en un punto cualquiera de la elipse",
      r"(b) Para todo $\mathrm{P}$ de la elipse")
prod = sp.simplify((5 + 3 * sp.sin(tt)) * (5 - 3 * sp.sin(tt)))
cubre(cero(prod - (25 - 9 * sp.sin(tt)**2)) and sp.Rational(10, 2)**2 == 25 and sp.N(prod.subs(tt, 0.9)) <= 25,
      "Mixto 4(b): PF1·PF2 = 25 − 9 sin²τ ≤ 25 = ((PF1 + PF2)/2)²",
      r"\mathrm{PF}_1\cdot\mathrm{PF}_2 \le \left(\dfrac{\mathrm{PF}_1 + \mathrm{PF}_2}{2}\right)^2 = 25")
cubre(sp.solve(sp.Eq(25 - 9 * sp.sin(tt)**2, 25), sp.sin(tt)) == [0] and F1[0] == F2[0] and (F1[1] + F2[1]) / 2 == 3,
      "Mixto 4(b): la igualdad exige sin τ = 0, es decir, PF1 = PF2 = 5 y P en la mediatriz y = 3",
      r"La igualdad exige")
cubre(sp.solve(sp.Eq((x + 2)**2 / 16, 1), x) == [-6, 2] and cero(ec.subs({x: 2, y_: 3})) and cero(ec.subs({x: -6, y_: 3})),
      "Mixto 4(b): con y = 3, (x + 2)²/16 = 1 da x = 2 o x = −6, ambos en la elipse",
      r"Con $y = 3$,")
cubre(all(cero(sp.sqrt((P_[0] - F_[0])**2 + (P_[1] - F_[1])**2) - 5) for P_ in ((2, 3), (-6, 3)) for F_ in (F1, F2))
      and sp.sqrt(4**2 + 3**2) == 5,
      "Mixto 4(b): en (2, 3) y (−6, 3), PF1 = PF2 = √(16 + 9) = 5 y el producto vale 25",
      r"El máximo se alcanza en $(2, 3)$")
cubre(cero(sp.expand(PF1sq + PF2sq) - (50 + 18 * sp.sin(tt)**2)) and cero(sp.expand(PF1sq + PF2sq) - (100 - 2 * prod)),
      "Mixto 4(c): PF1² + PF2² = (PF1 + PF2)² − 2 PF1·PF2 = 100 − 2 PF1·PF2 (identidad en τ)",
      r"(c) \Ini{\mathrm{PF}_1^2 + \mathrm{PF}_2^2}", r"\Sig{= 100 - 2\,\mathrm{PF}_1\cdot\mathrm{PF}_2")
ss = sp.Symbol("ss", real=True)
cubre(100 - 2 * 25 == 50 and sp.minimum(50 + 18 * ss**2, ss, sp.Interval(-1, 1)) == 50
      and sp.maximum(25 - 9 * ss**2, ss, sp.Interval(-1, 1)) == 25,
      "Mixto 4(c): PF1² + PF2² ≥ 100 − 2·25 = 50",
      r"\mathrm{PF}_2 \ge 50")
cubre(cero((PF1sq + PF2sq).subs(tt, 0) - 50) and cero((PF1sq + PF2sq).subs(tt, sp.pi) - 50)
      and cero(prod.subs(tt, 0) - 25),
      "Mixto 4(c): el mínimo 50 se alcanza en τ = 0 y τ = π, es decir, en (2, 3) y (−6, 3), donde el producto vale 25",
      r"El mínimo se alcanza en los puntos de (b)")

# =============================================================================================
# 4b. Remisiones a oficiales de la semana en las pistas: cada uno trata de verdad la idea que se le atribuye
# =============================================================================================
filas_p = {r["id"]: r for r in C.leer_csv(C.DATOS / "problemas.csv")}
REMISIONES = {"B2008-2": "GEO.CICLICO", "B2018-1-6": "GEO.G3D", "B2019-1-2": "GEO.BISEC", "B2014-2": "GEO.SECANT",
              "B2006-1-5": "CAL.INTDEF", "B2009-1-4": "CAL.INTABS", "B2024-3": "GEO.CONICA"}
citados = set(re.findall(r"\\VerProblema\{([^}]*)\}", resp7))
V.ok(citados == set(REMISIONES),
     f"las pistas remiten a los oficiales {sorted(citados)}: cada uno es de la herramienta que se le atribuye y de la semana 5")
for pid, cod in REMISIONES.items():
    sol = leer(f"contenido/oficiales/{pid}/solucion.tex")
    V.ok(filas_p[pid]["herramienta"] == cod and filas_p[pid]["semana"] == "5" and f"VerHerramienta{{{cod}}}" in sol,
         f"{pid} es de la semana 5, su herramienta es {cod} y su solución la usa")
# Lo que se afirma de cada uno en las pistas
TRATA = {"B2008-2": "suplementarios", "B2018-1-6": "se proyecta sobre", "B2019-1-2": "bisectriz",
         "B2014-2": "ley de cosenos", "B2024-3": "2a_1", "B2006-1-5": "partes", "B2009-1-4": "ceros"}
V.ok(all(frag in leer(f"contenido/oficiales/{pid}/solucion.tex") for pid, frag in TRATA.items())
     and set(TRATA) == set(REMISIONES),
     "remisiones: la solución de cada oficial citado contiene lo que se le atribuye (ángulos suplementarios, proyección del vértice, "
     "bisectriz, ley de cosenos entre los centros, suma 2a de las distancias a los focos, partes, ceros)")

# =============================================================================================
# 5. Ninguna respuesta del mixto coincide con la clave de un oficial de la semana 5 ni con los dos en frío
# =============================================================================================
claves = {r["id"]: r["clave"].strip() for r in C.leer_csv(C.DATOS / "problemas.csv")}
semana5 = {i for i, r in ((r["id"], r) for r in C.leer_csv(C.DATOS / "problemas.csv")) if r["semana"] == "5"}
propias = [claves[i] for i in semana5 | {"B2013-1-2", "B2018-1-3"}]
for resp in (r"\dfrac{4}{5}", r"3\sqrt{5}", r"5\sqrt{5}", r"\dfrac{5\sqrt{5}}{2}", "36", "60",
             "(15, 5)", "(27, 9)", r"\dfrac{9\sqrt{10}}{5}", "e^3 + 2", r"e^3 + 2e - 2", "(-2, 0)", "(-2, 6)", "25", "50"):
    V.ok(all(resp != c.strip() and resp not in [p.strip() for p in c.split("|")] for c in propias),
         f"la respuesta «{resp}» no coincide con la clave de ningún oficial de la semana 5 ni de los dos en frío")
V.ok(all(a in resp7 for a in (r"3\sqrt{5}", r"5\sqrt{5}", r"\dfrac{9\sqrt{10}}{5}", r"e^3 + 2e - 2", r"(-2, 0)", r"(2, 3)", r"(-6, 3)")),
     "las respuestas impresas contienen los valores calculados (AC, BD, PQ, ∫|f|, focos y puntos del máximo)")

V.fin()
