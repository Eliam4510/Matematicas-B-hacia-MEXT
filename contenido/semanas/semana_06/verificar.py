"""Verificación del día 7 de la semana 6 (dia7.tex y respuestas_dia7.tex).

Los cuatro problemas del mixto:
  1. Tangentes a y = x^2 con área 18: P(0, -9), rectas y = ±6x - 9
     y ángulo APB agudo con tan(theta) = 12/35                       (CAL.TANGEN; CAL.AREA; TRI.ANGREC)
  2. phi(x) = int_x^{2x} e^{-t} dt: phi'(x) = 2e^{-2x} - e^{-x}; máximo 1/4 en x = ln 2
                                                                    (CAL.TFC; CAL.EXTR; CUA.VERT)
  3. f(x) = (x - 1)e^x: int_0^2 f = 2 (integral neta) y área = 2e - 2 (CAL.INTDEF; CAL.AREA; CAL.INTABS)
  4. x^2 - 6x + 4 = 0: alpha^5 + beta^5 = 3936 y Φ′(α) = 70√5/3       (CUA.VIETA; ALG.PMIN; CAL.TFC)

Además: las hipótesis de «Lo esencial» se comparan con las piezas de origen, y cada regla general se
prueba con casos concretos (1/6, 1/12, arco de circunferencia, cadena con límites variables, Leibniz,
tangencia como raíz doble, tangente común, ángulo entre rectas y MA–MG).
"""
import json
import re
import sys

import mpmath as mp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun as C  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
x, t, s_, m_ = V.simbolos("x t s m")
tt = sp.Symbol("tt", real=True)
AQUI = Path(__file__).parent


def cero(expr):
    e = sp.simplify(expr)
    return e == 0 or (e.is_number and abs(sp.N(e, 40)) < sp.Float("1e-30"))


def norm(s):
    """Texto sin espacios ni «\\,», con ^{\\prime} escrito como «'», para comparar fragmentos entre archivos."""
    s = s.replace("^{\\prime}", "'").replace("\\,", "").replace("\\!", "")
    return re.sub(r"\s+", "", s)


# =============================================================================================
# 0. Datos del día 7, semana.json y estructura de dia7.tex
# =============================================================================================
V.ok(V.fila["semana"] == "6" and V.fila["dia"] == "7" and V.fila["en_frio"].split() == ["B2008-1-2", "B2019-1-1"],
     "el día 7 de la semana 6 tiene los dos oficiales en frío B2008-1-2 y B2019-1-1")
sem = json.loads((AQUI / "semana.json").read_text(encoding="utf-8"))
frases = [f for f in re.split(r"(?<=[.])\s+", sem["presentacion"].strip()) if f]
V.ok(sem.get("semana") == 6
     and 0 < len(str(sem.get("titulo", "")).split()) <= 6
     and 2 <= len(frases) <= 4
     and set((sem.get("dias") or {}).keys()) == {"1", "2", "3", "4", "5", "6"}
     and all(0 < len(str(sem["dias"][str(d)]).split()) <= 6 for d in range(1, 7))
     and sem.get("estado") in ("redactando", "terminado"),
     f"semana.json: título ≤ 6 palabras, presentación de {len(frases)} frases (2–4) y días 1..6 propios ≤ 6 palabras")
# La presentación dice que todos los problemas de la semana son largos: ninguno es de la Sección 1.
ofi_s6 = [r for r in C.leer_csv(C.DATOS / "problemas.csv") if r["semana"] == "6"]
V.ok(len(ofi_s6) == 10 and all(r["seccion"] != "1" for r in ofi_s6),
     "semana.json: los diez oficiales de la semana 6 no son de la Sección 1 (todos largos)")

dia7 = (AQUI / "dia7.tex").read_text(encoding="utf-8")
mixto = re.search(r"\\begin\{Mixto\}(.*?)\\end\{Mixto\}", dia7, re.S).group(1)
V.ok(len(re.findall(r"\\Intercalado\{", mixto)) == 4, "el mixto lleva cuatro problemas intercalados")
esencial = re.search(r"\\begin\{LoEsencial\}(.*?)\\end\{LoEsencial\}", dia7, re.S).group(1)
n_esencial = len(re.findall(r"\\Esencial\{", esencial))
V.ok(8 <= n_esencial <= 12 and r"\dfrac" not in dia7,
     f"«Lo esencial» lleva {n_esencial} reglas (8–12) y dia7.tex no usa \\dfrac fuera de Cuenta")

# Remisiones: todo id o código citado existe.
resp7 = (AQUI / "respuestas_dia7.tex").read_text(encoding="utf-8")
citados = re.findall(r"\\Ver(Herramienta|Problema|Profundizar)\{([^}]+)\}", dia7 + resp7)
inexistentes = [i for tipo, i in citados
                if not (C.CONTENIDO / ("herramientas" if tipo == "Herramienta" else "oficiales") / i).is_dir()]
V.ok(citados and not inexistentes, f"las {len(citados)} remisiones del día 7 apuntan a piezas que existen" + (f" · faltan {inexistentes}" if inexistentes else ""))
# =============================================================================================
# 0b. Las reglas de «Lo esencial» conservan las hipótesis de cada pieza de origen:
#     cada fragmento debe aparecer en «Lo esencial» Y en el archivo de origen
# =============================================================================================
ESEN = norm(esencial)
ORIGEN = [
    ("herramientas/CAL.AREA/herramienta.tex", [
        r"\int_a^b \lvert f(x) - g(x) \rvert\,dx", "curva de arriba menos curva de abajo", "cortes consecutivos",
        "se parte la integral donde cambia", r"\int_{y_1}^{y_2} \bigl(h_2(y) - h_1(y)\bigr)\,dy", "derecha menos izquierda"]),
    ("oficiales/B2017-2/solucion.tex", [
        r"$\frac{\lvert k \rvert}{6}(b - a)^3$", r"con $k \neq 0$ y $a < b$",
        r"$\alpha t + \frac{\beta}{t} \ge 2\sqrt{\alpha\beta}$", r"con igualdad en $t = \sqrt{\beta/\alpha}$",
        "es el mínimo solo si ese valor pertenece al dominio"]),
    ("oficiales/B2015-3/solucion.tex", [
        r"$\frac{\lvert k \rvert\,\lvert q - p \rvert^4}{12}$", r"que la corta de nuevo en $x = q"]),
    ("oficiales/B2018-2/solucion.tex", [
        r"$0 < w \le r$", r"$r^2\arcsin\frac{w}{r} + w\sqrt{r^2 - w^2}$", "sector más dos triángulos",
        r"$(x - a)^2 + (y - b)^2 = r^2$", r"con $f$ derivable", "se decide evaluando en un punto intermedio"]),
    ("herramientas/CAL.TFC/herramienta.tex", [
        r"continua en un intervalo $I$", r"$F(a) = 0$", r"f\bigl(v(x)\bigr)\,v'(x) - f\bigl(u(x)\bigr)\,u'(x)",
        r"valores en $I$", r"continuas en un entorno de los puntos $(x, t)$ con $t$ entre $a$ y $x$"]),
    ("oficiales/B2018-3/solucion.tex", [
        "no se omite el factor", "hay una constante por cada intervalo", r"Con $D'$ de signo fijo en lugar de nula",
        "el mismo argumento da una desigualdad"]),
    ("oficiales/B2013-2/solucion.tex", [
        "necesaria y suficiente", "E(x) - E(a)", r"$a \neq 0$", r"$\lvert F(s) - F(r) \rvert$", "sea cual sea el límite inferior", "derivable y de derivada continua en $I$", "incluidos los límites donde los extremos quedan fuera del dominio"]),
    ("oficiales/B2008-3/solucion.tex", [
        r"k(x, x) + \int_a^x \frac{\partial k}{\partial x}(x, t)\,dt", r"$k(x, t) = g(t) + \varphi(x)\,q(t)$",
        r"sacar $\varphi(x)$ de la integral", "da solo el primer sumando"]),
    ("herramientas/CAL.EXTR/herramienta.tex", [
        "punto interior de $I$ con", r"(x) \neq 0$ para $x \neq c$", r"de $-$ a $+$"]),
    ("oficiales/B2010-7/solucion.tex", [
        r"$y_1 = f'(t)(x_1 - t) + f(t)$", r"con $f$ derivable", "la incógnita es $t$, y la ecuación puede tener varias soluciones o ninguna"]),
    ("oficiales/B2025-2/solucion.tex", [
        r"$f'(t) = g'(s)$", r"$f(t) - t f'(t) = g(s) - s g'(s)$"]),
    ("herramientas/TRI.ANGREC/herramienta.tex", [
        r"\frac{m_1 - m_2}{1 + m_1 m_2}", r"m_1 m_2 = -1", "rectas no verticales"]),
    ("oficiales/B2006-3/solucion.tex", [
        r"$\frac{\lambda\,u}{\mu u^2 + \nu}", r"con igualdad en $u = \sqrt{\nu/\mu}$",
        "la diferencia de pendientes sola no es la tangente del ángulo"]),
    ("oficiales/B2010-5/solucion.tex", ["intervalo de crecimiento de la tangente"]),
]
faltan = []
n_frag = 0
for ruta, fragmentos in ORIGEN:
    fuente = norm((C.CONTENIDO / ruta).read_text(encoding="utf-8"))
    for fr in fragmentos:
        n_frag += 1
        n = norm(fr)
        if n not in ESEN or n not in fuente:
            faltan.append(f"{ruta}: «{fr}» (en Lo esencial: {n in ESEN}; en el origen: {n in fuente})")
V.ok(not faltan, f"«Lo esencial»: {n_frag} fragmentos de hipótesis aparecen tal cual en «Lo esencial» y en su pieza de origen"
     + ("" if not faltan else " · faltan: " + " | ".join(faltan)))

# Las fórmulas generales de «Lo esencial» se prueban en casos concretos.
# Fórmula de 1/6: ∫_a^b |k (x - a)(x - b)| dx = |k| (b - a)^3 / 6, con k de ambos signos
for kk in (3, -2, sp.Rational(1, 2)):
    V.ok(cero(sp.integrate(sp.Abs(kk * (x - 1) * (x - 4)), (x, 1, 4)) - sp.Abs(kk) * 27 / 6), f"1/6 con k = {kk}, a = 1, b = 4")
# Fórmula de 1/12: ∫ |k (x - p)^2 (x - q)| dx entre p y q es |k| |q - p|^4 / 12, con q > p y con q < p
for pp, qq, kk in ((0, 3, 2), (3, -1, -5), (1, 2, 1)):
    lo, hi = sorted((pp, qq))
    V.ok(cero(sp.integrate(sp.Abs(kk * (x - pp)**2 * (x - qq)), (x, lo, hi)) - sp.Abs(kk) * sp.Abs(qq - pp)**4 / 12),
         f"1/12 con k = {kk}, p = {pp}, q = {qq}")
# Con un cero doble la fórmula de 1/6 no vale: entre y = x^2 e y = x^3 el área es 1/12
V.ok(sp.integrate(x**2 - x**3, (x, 0, 1)) == sp.Rational(1, 12) and sp.Rational(1, 12) != sp.Rational(1, 6),
     "con un cero doble: ∫_0^1 x^2(1 - x) dx = 1/12 y no 1/6")
# Sector más dos triángulos: ∫_{-w}^{w} sqrt(r^2 - x^2) dx = r^2 asin(w/r) + w sqrt(r^2 - w^2), también en w = r
for rr, ww in ((2, 1), (5, 3), (3, 3)):
    V.ok(cero(sp.integrate(sp.sqrt(rr**2 - x**2), (x, -ww, ww)) - (rr**2 * sp.asin(sp.Rational(ww, rr)) + ww * sp.sqrt(rr**2 - ww**2))),
         f"área bajo el arco de circunferencia: r = {rr}, w = {ww}")
# Derecha menos izquierda: región entre x = y^2 y x = 2 - y, calculada por franjas horizontales y por verticales
y_ = sp.Symbol("y_", real=True)
horizontal = sp.integrate((2 - y_) - y_**2, (y_, -2, 1))
vertical = sp.integrate(2 * sp.sqrt(x), (x, 0, 1)) + sp.integrate((2 - x) + sp.sqrt(x), (x, 1, 4))
V.ok(horizontal == sp.Rational(9, 2) and cero(vertical - horizontal),
     "franjas horizontales: ∫_{-2}^{1} (2 - y - y^2) dy = 9/2, igual que por franjas verticales (partidas en x = 1)")
# Regla de la cadena con límites variables, con varios integrandos y límites
for ff, uu, vv in ((sp.exp(-x), x, 2 * x), (sp.cos(x), x**2, x**3), (1 / (1 + x**2), 1 / x, x), (sp.sin(x), -x, x)):
    G = sp.integrate(ff.subs(x, tt), (tt, uu, vv))
    der = ff.subs(x, vv) * sp.diff(vv, x) - ff.subs(x, uu) * sp.diff(uu, x)
    V.ok(cero(sp.diff(G, x) - der), f"cadena con límites variables: f = {ff}, u = {uu}, v = {vv}")
# Leibniz con x dentro del integrando: evaluar el integrando en t = x NO basta
k_ = 3 * tt**3 - x**2 * tt
F_l = sp.integrate(k_, (tt, 1, x))
leib = k_.subs(tt, x) + sp.integrate(sp.diff(k_, x), (tt, 1, x))
V.ok(cero(sp.diff(F_l, x) - leib) and not cero(sp.diff(F_l, x) - k_.subs(tt, x)),
     "Leibniz: F' = k(x, x) + ∫ ∂k/∂x, y evaluar el integrando en t = x no basta (F(x) = ∫_1^x (3t^3 - x^2 t) dt)")
# F = E: ∫_a^x E'(t) dt = E(x) - E(a), y vale F = E ⇔ E(a) = 0
Ex = x**3 - 3 * x**2 + 2
V.ok(cero(sp.integrate(sp.diff(Ex, x).subs(x, tt), (tt, 1, x)) - (Ex - Ex.subs(x, 1)))
     and Ex.subs(x, 1) == 0 and Ex.subs(x, 0) != 0,
     "∫_1^x E'(t) dt = E(x) - E(1) con E = x^3 - 3x^2 + 2: coincide con E solo para a = 1 (E(1) = 0, E(0) ≠ 0)")
# Tangente al eje en x0 ⇔ f(x0) = f'(x0) = 0 ⇔ (x - x0)^2 divide a f (casos con y sin tangencia)
for fx, x0 in ((x**3 - 4 * x**2 - 3 * x + 18, 3), (x**3 - 3 * x + 2, 1), (x**3 - 3 * x + 2, -1), (x**3 - 3 * x + 2, 2)):
    es_doble = cero(sp.rem(fx, (x - x0)**2, x))
    cond = fx.subs(x, x0) == 0 and sp.diff(fx, x).subs(x, x0) == 0
    V.ok(es_doble == cond, f"tangente al eje: f = {fx}, x0 = {x0}: (x - x0)^2 divide a f ⇔ f(x0) = f'(x0) = 0 ({cond})")
# Circunferencia tangente a y = x^2 en t: G(x) = (x - a)^2 + (x^2 - b)^2 - r^2 cumple G(t) = G'(t) = 0
for tv in (sp.Rational(1, 2), 2, sp.Rational(3, 2)):
    G = x**2 + (x**2 - (tv**2 + sp.Rational(1, 2)))**2 - (tv**2 + sp.Rational(1, 4))
    V.ok(cero(G.subs(x, tv)) and cero(sp.diff(G, x).subs(x, tv)) and cero(G.subs(x, -tv)),
         f"circunferencia tangente a y = x^2 en t = ±{tv}: G(t) = G'(t) = 0")
# Tangente común: el sistema f'(t) = g'(s), f(t) - t f'(t) = g(s) - s g'(s) da las mismas rectas que el discriminante nulo
fcom, gcom = x**2, -(x - 3)**2
sist = sp.solve([sp.diff(fcom, x).subs(x, t) - sp.diff(gcom, x).subs(x, s_),
                 (fcom.subs(x, t) - t * sp.diff(fcom, x).subs(x, t)) - (gcom.subs(x, s_) - s_ * sp.diff(gcom, x).subs(x, s_))], [t, s_], dict=True)
rectas_sist = sorted((sp.diff(fcom, x).subs(x, d[t]), fcom.subs(x, d[t]) - d[t] * sp.diff(fcom, x).subs(x, d[t])) for d in sist)
c_ = -m_**2 / 4                                # tangente a x^2: discriminante nulo
disc_g = sp.discriminant(sp.expand(gcom - (m_ * x + c_)), x)
rectas_disc = sorted((mv, c_.subs(m_, mv)) for mv in sp.solve(disc_g, m_))
V.ok(rectas_sist == rectas_disc == [(0, 0), (6, -9)],
     "tangente común a y = x^2 e y = -(x - 3)^2: el sistema de pendiente y ordenada coincide con el discriminante nulo (y = 0 e y = 6x - 9)")
# Ángulo entre rectas por vectores
for m1, m2 in ((3, sp.Rational(1, 2)), (4, -4), (2, -1), (sp.Rational(1, 3), 5)):
    u1, v1 = sp.Matrix([1, m1]), sp.Matrix([1, m2])
    cos_t = sp.Abs(u1.dot(v1)) / (u1.norm() * v1.norm())
    V.ok(cero(sp.sqrt(1 / cos_t**2 - 1) - sp.Abs((m1 - m2) / (1 + m1 * m2))), f"ángulo entre rectas de pendientes {m1} y {m2}: tan θ = |(m1 - m2)/(1 + m1 m2)|")
# MA–MG: α t + β/t ≥ 2 √(αβ), y λu/(μu² + ν) ≤ λ/(2√(μν)); la igualdad solo en el punto admisible
al_, be_, la_, mu_, nu_ = V.simbolos("al be la mu nu", positive=True)
tp = sp.Symbol("tp", positive=True)
t0 = sp.sqrt(be_ / al_)
V.ok(cero(al_ * t0 + be_ / t0 - 2 * sp.sqrt(al_ * be_)) and cero(sp.diff(al_ * tp + be_ / tp, tp).subs(tp, t0))
     and cero(la_ * sp.sqrt(nu_ / mu_) / (mu_ * (nu_ / mu_) + nu_) - la_ / (2 * sp.sqrt(mu_ * nu_))),
     "MA–MG: α t + β/t vale 2√(αβ) en t = √(β/α), punto crítico; λu/(μu² + ν) vale λ/(2√(μν)) en u = √(ν/μ)")
# La tangente no preserva el orden si se pasa de un ángulo agudo a uno obtuso.
V.ok(sp.tan(sp.Rational(3, 4) * sp.pi) < 0 < sp.tan(sp.pi / 4) and float(sp.pi / 3) < float(sp.Rational(3, 4) * sp.pi)
     and sp.tan(sp.pi / 3) > sp.tan(sp.Rational(3, 4) * sp.pi),
     "al cruzar π/2, tan no preserva el orden: θ = 3π/4 > π/3, pero tan(3π/4) < 0 < tan(π/3)")

# =============================================================================================
# 1. Mixto 1: tangentes a y = x^2 que encierran área 18
# =============================================================================================
s = sp.Symbol("s", positive=True)
parabola = x**2
tangente = sp.diff(parabola, x).subs(x, s) * (x - s) + parabola.subs(x, s)
izquierda = tangente.subs(s, -s)
V.ok(sp.expand(tangente) == 2 * s * x - s**2
     and tangente.subs(x, 0) == izquierda.subs(x, 0) == -s**2
     and sp.solveset(tangente >= izquierda, x, sp.S.Reals) == sp.Interval(0, sp.oo),
     "Mixto 1(a): tangentes simétricas, con cruce en P(0, −s²); la derecha es la más alta para x ≥ 0",
     en=[("respuestas_dia7", r"\M{y = 2s\,x-s^2}"),
         ("respuestas_dia7", r"Por simetría, $\mathrm{A}(-s,s^2)$")])
area = sp.integrate(parabola - izquierda, (x, -s, 0)) + sp.integrate(parabola - tangente, (x, 0, s))
segmento = sp.integrate(s**2 - parabola, (x, -s, s))
triangulo = (2 * s) * (2 * s**2) / 2
V.ok(area == 2 * s**3 / 3 and cero(triangulo - segmento - area)
     and sp.solve(sp.Eq(area, 18), s) == [3],
     "Mixto 1(a): S = 2s³/3 por dos vías, así que S = 18 da s = 3 y P(0, −9)",
     en=[("respuestas_dia7", r"\M{\dfrac{2s^3}{3} = 18"),
         ("respuestas_dia7", "La mitad derecha queda entre")])
rectas = [sp.expand(l.subs(s, 3)) for l in (izquierda, tangente)]
V.ok(rectas == [-6 * x - 9, 6 * x - 9]
     and all(sp.expand(parabola - l) == sp.expand((x - v)**2) for l, v in zip(rectas, (-3, 3))),
     "Mixto 1(b): las rectas y = ±6x − 9 tienen contacto doble con la parábola en x = ±3",
     en=("respuestas_dia7", r"\M{y=-6x-9,\qquad y=6x-9}"))
u = sp.Matrix([-3, 18])
v = sp.Matrix([3, 18])
V.ok(u.dot(v) == 315 > 0 and abs(sp.Matrix.hstack(u, v).det()) / u.dot(v) == sp.Rational(12, 35),
     "Mixto 1(c): APB agudo; la razón entre determinante absoluto y producto escalar es 12/35",
     en=[("respuestas_dia7", r"$-9+324=315>0$"),
         ("respuestas_dia7", r"\M{\tan\theta = \left\lvert")])
V.ok(area.subs(s, sp.sqrt(3)) == 2 * sp.sqrt(3) and r"\SiSeObtuvo{$\mathrm{P}(0,-3)$}" in resp7,
     "Mixto 1, diagnóstico: P(0, −3) da un área de 2√3, distinta de 18")

# =============================================================================================
# 2. Mixto 2: φ(x) = ∫_x^{2x} e^{-t} dt
# =============================================================================================
phi = sp.integrate(sp.exp(-tt), (tt, x, 2 * x))
dphi = 2 * sp.exp(-2 * x) - sp.exp(-x)
V.ok(cero(phi - (sp.exp(-x) - sp.exp(-2 * x))) and cero(sp.diff(phi, x) - dphi)
     and cero(dphi - sp.exp(-x) * (2 * sp.exp(-x) - 1)),
     "Mixto 2(a): φ'(x) = e^{-2x}·2 - e^{-x}·1 = 2e^{-2x} - e^{-x} = e^{-x}(2e^{-x} - 1) (coincide con la derivada de φ calculada)",
     en=[("respuestas_dia7", "(a) $f(t) = e^{-t}$ es continua"),
         ("respuestas_dia7", "\\Ini{\\varphi^{\\prime}(x)}{= f(2x)\\cdot 2"),
         ("respuestas_dia7", "\\Sig{= 2e^{-2x} - e^{-x}}"),
         ("respuestas_dia7", "(b) \\M{\\varphi^{\\prime}(x) = e^{-x}")])
V.ok(sp.solve(sp.Eq(dphi, 0), x) == [sp.log(2)]
     and sp.solveset(sp.Eq(sp.exp(-x), sp.Rational(1, 2)), x, sp.S.Reals) == {sp.log(2)}
     and sp.solveset(sp.diff(sp.exp(-x), x) < 0, x, sp.S.Reals) == sp.S.Reals
     and all(float(dphi.subs(x, v)) > 0 for v in (-5, -1, 0, 0.5, 0.69))
     and all(float(dphi.subs(x, v)) < 0 for v in (0.7, 1, 3, 10)),
     "Mixto 2(b): φ' = 0 ⇔ e^{-x} = 1/2 ⇔ x = ln 2; e^{-x} es decreciente; φ' > 0 antes de ln 2 y φ' < 0 después",
     en=[("respuestas_dia7", "\\M{\\varphi^{\\prime}(x) = 0 \\iff"),
         ("respuestas_dia7", "Si $x < \\ln 2$, $e^{-x} > \\dfrac{1}{2}$"),
         ("respuestas_dia7", "$\\varphi$ crece en")])
V.ok(cero(phi.subs(x, sp.log(2)) - sp.Rational(1, 4))
     and cero(sp.integrate(sp.exp(-tt), (tt, sp.log(2), 2 * sp.log(2))) - sp.Rational(1, 4))
     and cero(sp.exp(-sp.log(2)) - sp.Rational(1, 2)) and cero(sp.exp(-2 * sp.log(2)) - sp.Rational(1, 4))
     and cero(phi - (sp.Rational(1, 4) - (sp.exp(-x) - sp.Rational(1, 2))**2))
     and all(float(phi.subs(x, v)) <= 0.25 + 1e-12 for v in (-3, -1, 0, 0.3, 0.6931, 0.9, 2, 6)),
     "Mixto 2(b): máximo φ(ln 2) = 1/4, y φ(x) = 1/4 - (e^{-x} - 1/2)^2 ≤ 1/4",
     en=[("respuestas_dia7", "\\Ini{\\varphi(\\ln 2)}{="),
         ("respuestas_dia7", "\\Sig{= e^{-\\ln 2} - e^{-2\\ln 2}"),
         ("respuestas_dia7", "Comprobación directa:")])
V.ok(sp.solve(sp.Eq(sp.exp(-2 * x) - sp.exp(-x), 0), x) == [0] and phi.subs(x, 0) == 0 and phi.subs(x, sp.log(2)) > 0,
     "Mixto 2 SiSeObtuvo: sin el factor v' = 2 el crítico sería x = 0, pero φ(0) = 0 < 1/4 = φ(ln 2)")

# =============================================================================================
# 3. Mixto 3: f(x) = (x - 1) e^x
# =============================================================================================
f3 = (x - 1) * sp.exp(x)
F3 = (x - 2) * sp.exp(x)
V.ok(cero(sp.diff(F3, x) - f3) and cero((x - 1) * sp.exp(x) - sp.integrate(sp.exp(x), x) - F3) and cero(sp.integrate(f3, x) - F3),
     "Mixto 3(a): por partes ∫(x - 1)e^x dx = (x - 1)e^x - e^x = (x - 2)e^x, y su derivada es f",
     en=[("respuestas_dia7", "(a) Para integrar por partes"),
         ("respuestas_dia7", r"\int (x - 1)e^x\,dx"),
         ("respuestas_dia7", "Una primitiva de $f$ es")])
I_neta = sp.integrate(f3, (x, 0, 2))
V.ok(F3.subs(x, 2) - F3.subs(x, 0) == 2 and cero(I_neta - 2),
     "Mixto 3(a): ∫_0^2 f = [(x - 2)e^x]_0^2 = 0·e^2 - (-2)·1 = 2",
     en=[("respuestas_dia7", "\\Ini{\\int_0^2 f(x)\\,dx}{= \\bigl[(x - 2)e^x\\bigr]_0^2}"),
         ("respuestas_dia7", "\\Sig{= 0\\cdot e^2 - (-2)\\cdot 1 = 2}")])
A3 = -sp.integrate(f3, (x, 0, 1)) + sp.integrate(f3, (x, 1, 2))
mp.mp.dps = 30
A3_num = mp.quad(lambda v: abs((v - 1) * mp.e**v), [0, 1, 2])
V.ok(cero(A3 - (2 * sp.E - 2)) and abs(A3_num - mp.mpf(2) * mp.e + 2) < mp.mpf(10)**-25
     and sp.solveset(sp.Eq(f3, 0), x, sp.Interval(0, 2)) == {1}
     and all(float(f3.subs(x, v)) < 0 for v in (0, 0.3, 0.99)) and all(float(f3.subs(x, v)) > 0 for v in (1.01, 1.5, 2))
     and F3.subs(x, 1) == -sp.E and F3.subs(x, 0) == -2 and F3.subs(x, 2) == 0
     and cero(-(-sp.E + 2) + (0 + sp.E) - (2 * sp.E - 2)),
     "Mixto 3(b): el signo cambia solo en x = 1, S = -∫_0^1 f + ∫_1^2 f = 2e - 2 (confirmado por cuadratura numérica de |f|)",
     en=[("respuestas_dia7", "(b) $f(x) = 0 \\iff x = 1$"),
         ("respuestas_dia7", "\\Ini{S}{= \\int_0^2 \\lvert f(x) \\rvert\\,dx"),
         ("respuestas_dia7", "\\Sig{= -\\bigl[(x - 2)e^x\\bigr]_0^1"),
         ("respuestas_dia7", "\\Sig{= -(-e + 2) + (0 + e) = 2e - 2}")])
V.ok(abs(float(2 * sp.E - 2) - 3.44) < 0.005 and abs(I_neta) <= A3 and I_neta == 2,
     "Mixto 3(b): 2e - 2 ≈ 3.44 ≥ |∫_0^2 f| = 2",
     en=[("respuestas_dia7", "Comprobación: $2e - 2 \\approx 3.44")])
neg = sp.integrate(f3, (x, 0, 1))
V.ok(neg == 2 - sp.E and sp.integrate(f3, (x, 1, 2)) == sp.E and I_neta == neg + sp.integrate(f3, (x, 1, 2)) and A3 == -neg + sp.E and I_neta != A3,
     "Mixto 3 SiSeObtuvo: ∫_0^1 f = 2 - e resta en la integral neta (2 = (2 - e) + e), mientras que el área suma (e - 2) + e")

# =============================================================================================
# 4. Mixto 4: x^2 - 6x + 4 = 0
# =============================================================================================
raices = sp.solve(x**2 - 6 * x + 4, x)
al4, be4 = (3 + sp.sqrt(5)), (3 - sp.sqrt(5))
s = [sp.expand(al4**n + be4**n) for n in range(6)]
rec = [2, 6]
for n in range(4):
    rec.append(6 * rec[n + 1] - 4 * rec[n])
V.ok(sorted(raices, key=float) == [be4, al4] and al4 + be4 == 6 and sp.expand(al4 * be4) == 4
     and cero(al4**2 - (6 * al4 - 4)) and cero(be4**2 - (6 * be4 - 4))
     and all(cero(sp.expand(al4**(n + 2) + be4**(n + 2) - (6 * (al4**(n + 1) + be4**(n + 1)) - 4 * (al4**n + be4**n)))) for n in range(4)),
     "Mixto 4(a): α + β = 6, αβ = 4, α² = 6α - 4 y s_{n+2} = 6 s_{n+1} - 4 s_n",
     en=[("respuestas_dia7", "(a) Por las relaciones entre raíces y coeficientes"),
         ("respuestas_dia7", "Como $\\alpha^2 = 6\\alpha - 4$")])
V.ok(s[:6] == [2, 6, 28, 144, 752, 3936] and rec == s[:6] and 6 * 6 - 4 * 2 == 28 and 6 * 28 - 4 * 6 == 144
     and 6 * 144 - 4 * 28 == 752 and 6 * 752 - 4 * 144 == 3936,
     "Mixto 4(a): s_0..s_5 = 2, 6, 28, 144, 752, 3936 (por expansión directa y por la recurrencia)",
     en=[("respuestas_dia7", "$s_0 = 2$ y $s_1 = 6$"),
         ("respuestas_dia7", "$s_2 = 6\\cdot 6 - 4\\cdot 2 = 28$"),
         ("respuestas_dia7", "$s_4 = 6\\cdot 144 - 4\\cdot 28 = 752$")])
V.ok(sp.rem(x**5, x**2 - 6 * x + 4, x) == 880 * x - 672 and 880 * 6 - 672 * 2 == 3936
     and cero((880 * al4 - 672) + (880 * be4 - 672) - 3936),
     "Mixto 4(a): x^5 ≡ 880x - 672 módulo x^2 - 6x + 4, de donde s_5 = 880·6 - 672·2 = 3936",
     en=[("respuestas_dia7", "Comprobación por reducción de grado")])
integrando4 = (x - tt) * (1 + tt**2)
phi4 = sp.integrate(integrando4, (tt, be4, x))
dphi4 = sp.diff(phi4, x)
extremo4 = integrando4.subs(tt, x)
interior4 = sp.integrate(sp.diff(integrando4, x), (tt, be4, x))
V.ok(extremo4 == 0 and cero(dphi4 - (extremo4 + interior4))
     and cero(dphi4.subs(x, al4) - sp.Rational(70, 3) * sp.sqrt(5)),
     "Mixto 4(b): derivar la integral calculada confirma la aportación interior y el valor 70√5/3",
     en=[("respuestas_dia7", r"\Phi'(x) = (x-x)(1+x^2)+\int_\beta^x (1+t^2)\,dt"),
         ("respuestas_dia7", r"\Phi'(\alpha)=(\alpha-\beta)+\frac{\alpha^3-\beta^3}{3}"),
         ("respuestas_dia7", r"\frac{70\sqrt{5}}{3}")])
V.ok(cero(al4**3 - be4**3 - 32 * (al4 - be4))
     and cero(al4 - be4 - 2 * sp.sqrt(5))
     and cero(dphi4.subs(x, al4) - (1 + sp.Rational(32, 3)) * (al4 - be4)),
     "Mixto 4(b): la diferencia de cubos factoriza y Vieta da el mismo valor",
     en=[("respuestas_dia7", r"\alpha^3-\beta^3=(\alpha-\beta)"),
         ("respuestas_dia7", r"=2\sqrt{5}")])

# =============================================================================================
# 5. Ninguna respuesta del mixto coincide con la clave de un oficial (en ninguna semana)
# =============================================================================================
# Se comparan valores, no cadenas: una casilla igual en valor pero escrita de otra forma
# (\dfrac{70}{3}\sqrt{5}, -9 + 6x, …) cuenta como coincidencia. V._coincide lee la casilla como
# expresión (con «x» de latexsym) y compara con el valor calculado; las casillas que no son una
# expresión (pares, desigualdades, textos) se comparan, además, por su texto sin formato.
claves = []
for fila in C.leer_csv(C.DATOS / "problemas.csv"):
    separador = r"[|,]" if fila["id"] == "B2015-2" else r"\||\bor\b"
    claves.append([c.strip() for c in re.split(separador, fila["clave"]) if c.strip()])
xl = L.simbolo("x")                      # el símbolo con el que V._coincide lee las casillas


def sin_formato(c):
    return re.sub(r"\s+", "", c.replace("\\dfrac", "\\frac"))


def es_casilla(tex, valor, casilla):
    """¿La respuesta (texto `tex`, valor `valor`) coincide con la casilla de la clave, en valor o en texto?"""
    return V._coincide(valor, casilla.rsplit("=", 1)[-1].strip()) or sin_formato(tex) == sin_formato(casilla)


R = {  # respuesta impresa: (texto, valor calculado en las secciones 1–4)
    "tan": (r"\frac{12}{35}", sp.Rational(12, 35)),
    "recta+": ("y = 6x - 9", rectas[1].xreplace({x: xl})),
    "recta-": ("y = -6x - 9", rectas[0].xreplace({x: xl})),
    "dphi": ("2e^{-2x} - e^{-x}", dphi.xreplace({x: xl})),
    "ln2": (r"\ln 2", sp.log(2)),
    "max": (r"\frac{1}{4}", sp.Rational(1, 4)),
    "neta": ("2", I_neta),
    "area": ("2e - 2", A3),
    "s5": ("3936", s[5]),
    "Phi": (r"\frac{70\sqrt{5}}{3}", dphi4.subs(x, al4)),
}
# La comparación distingue de verdad: detecta casillas equivalentes escritas de otra forma.
V.ok(es_casilla(*R["Phi"], r"\dfrac{70}{3}\sqrt{5}") and es_casilla(*R["recta+"], "y = -9 + 6x")
     and es_casilla(*R["dphi"], r"-e^{-x} + 2e^{-2x}") and es_casilla(*R["area"], r"2(e - 1)")
     and not es_casilla(*R["Phi"], r"\frac{70\sqrt{3}}{3}") and not es_casilla(*R["recta+"], "y = 6x + 9"),
     "la comparación por valor reconoce como iguales formas equivalentes (\\dfrac{70}{3}\\sqrt{5}, -9 + 6x, 2(e - 1), -e^{-x} + 2e^{-2x}) y distingue valores cercanos")
casillas = [c for fila in claves for c in fila]
for clave_r in ("tan", "recta+", "dphi", "ln2", "area", "s5", "Phi"):
    texto, valor = R[clave_r]
    iguales = [c for c in casillas if es_casilla(texto, valor, c)]
    V.ok(not iguales, f"la respuesta «{texto}» no es una casilla de la clave de ningún oficial" + (f" · coincide con {iguales}" if iguales else ""))
for conjunto in (("tan", "recta+", "recta-"), ("max", "ln2"), ("neta", "area"), ("s5", "Phi")):
    pares = [R[k] for k in conjunto]
    iguales = [fila for fila in claves if len(fila) == len(pares) and all(es_casilla(t, v, c) for (t, v), c in zip(pares, fila))]
    V.ok(not iguales, f"el conjunto de respuestas {tuple(t for t, _ in pares)} no es la clave de ningún oficial" + (f" · coincide con {iguales}" if iguales else ""))

V.fin()
