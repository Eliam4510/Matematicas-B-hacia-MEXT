"""Verificación de la Herramienta «Funciones definidas por una integral» (CAL.TFC).

Modelo: contenido/herramientas/CAL.TANGEN/verificar.py. Cubre:
  · los siete renglones de la demostración (aditividad, cota por mínimo y máximo, límite, F(a) = 0,
    límites variables y regla de la cadena), con varias funciones concretas;
  · las hipótesis del Resultado (derivada lateral, extremos y cambio de signo de f);
  · cada remisión de «Cuándo sirve» contra la clave del CSV (B2018-3, B2013-2, B2008-3);
  · cada ejemplo de «Cuándo no sirve» (f discontinua, x dentro del integrando con Leibniz, e^{-t²});
  · la figura (coordenadas de los puntos y ventana).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, t, a, h = V.simbolos("x t a h")
u_, v_ = V.simbolos("u_ v_")
csv = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
Rat = sp.Rational

# Funciones continuas de prueba para la demostración (cada una con un intervalo en que está definida)
pruebas = [t**2 - t, t**3 - t, sp.cos(t), sp.exp(t) * t, 1 / (1 + t**2)]

# =============================================================================================
# 1. Demostración
# =============================================================================================
# Renglón 1: F(x + h) − F(x) = ∫ₓ^{x+h} f
ok1 = all(sp.simplify(sp.integrate(f, (t, a, x + h)) - sp.integrate(f, (t, a, x)) - sp.integrate(f, (t, x, x + h))) == 0
          for f in pruebas)
V.ok(ok1, "F(x + h) − F(x) = ∫ₓ^{x+h} f(t) dt para cinco funciones continuas (aditividad)",
     en=[("herramienta", r"\Ini{F(x + h) - F(x)}"), ("herramienta", r"\Sig{= \int_x^{x+h} f(t)\,dt}")])

# Renglón 2: el cociente queda entre el mínimo y el máximo de f en el intervalo, también con h < 0
def entre(f, x0, h0):
    lo, hi = sorted((x0, x0 + h0))
    cociente = sp.integrate(f, (t, x0, x0 + h0)) / h0
    mn = sp.calculus.util.minimum(f, t, sp.Interval(lo, hi))
    mx = sp.calculus.util.maximum(f, t, sp.Interval(lo, hi))
    return mn <= cociente <= mx

casos = [(Rat(1), Rat(1, 2)), (Rat(1), -Rat(1, 2)), (Rat(0), Rat(2)), (-Rat(1), -Rat(3, 2)), (Rat(1, 3), Rat(2, 3))]
V.ok(all(entre(f, x0, h0) for f in (t**2 - t, t**3 - t, sp.cos(t)) for x0, h0 in casos),
     "m_h ≤ [F(x + h) − F(x)]/h ≤ M_h con h > 0 y con h < 0 (tres funciones, cinco intervalos)",
     en=("herramienta", r"m_h \le \dfrac{F(x + h) - F(x)}{h} \le M_h"))

# Renglón 3: m_h y M_h tienden a f(x) (numérico con h = 10^-6, función continua en x = 1/2)
fx = t**3 - t
x0 = Rat(1, 2)
hh = Rat(1, 10**6)
mn = sp.calculus.util.minimum(fx, t, sp.Interval(x0, x0 + hh))
mx = sp.calculus.util.maximum(fx, t, sp.Interval(x0, x0 + hh))
V.ok(abs(mn - fx.subs(t, x0)) < Rat(1, 10**5) and abs(mx - fx.subs(t, x0)) < Rat(1, 10**5),
     "m_h y M_h están a menos de 10⁻⁵ de f(x) cuando h = 10⁻⁶ (f continua)",
     en=("herramienta", r"tanto $m_h$ como $M_h$ tienden a $f(x)$"))

# Renglón 4: el límite del cociente es f(x)
ok4 = all(sp.simplify(sp.limit((sp.integrate(f, (t, a, x + h)) - sp.integrate(f, (t, a, x))) / h, h, 0) - f.subs(t, x)) == 0
          for f in pruebas)
V.ok(ok4, "lím_{h→0} [F(x + h) − F(x)]/h = f(x) para cinco funciones continuas",
     en=("herramienta", r"F'(x) = \lim_{h \to 0}"))

# Renglón 5: F(a) = ∫ₐᵃ f = 0
V.ok(all(sp.integrate(f, (t, a, a)) == 0 for f in pruebas), "∫ₐᵃ f(t) dt = 0",
     en=("herramienta", r"F(a) = \int_a^a f(t)\,dt = 0"))

# Renglón 6: ∫ᵤᵛ f = F(v) − F(u), con F de base a
ok6 = all(sp.simplify(sp.integrate(f, (t, u_, v_)) - (sp.integrate(f, (t, a, v_)) - sp.integrate(f, (t, a, u_)))) == 0
          for f in pruebas)
V.ok(ok6, "∫ᵤᵛ f = ∫ₐᵛ f − ∫ₐᵘ f con cinco funciones (aditividad con base a)",
     en=("herramienta", r"G(x) = F\bigl(v(x)\bigr) - F\bigl(u(x)\bigr)"))

# Renglón 7 y Resultado: derivada con límites variables, contra la integral calculada por SymPy
xp = sp.Symbol("xp", positive=True)
casos_uv = [(1 / xp, xp**2), (xp**2, 2 * xp + 1), (sp.sin(xp), sp.cos(xp)), (xp, xp**3)]
ok7 = True
for f in pruebas:
    for uu, vv in casos_uv:
        izq = sp.diff(sp.integrate(f, (t, uu, vv)), xp)
        der = f.subs(t, vv) * sp.diff(vv, xp) - f.subs(t, uu) * sp.diff(uu, xp)
        ok7 = ok7 and sp.simplify(izq - der) == 0
V.ok(ok7, "d/dx ∫_{u(x)}^{v(x)} f = f(v)v′ − f(u)u′ en 5 funciones × 4 pares de límites",
     en=[("herramienta", r"\Ini{G'(x)}"), ("herramienta", r"\Sig{= f\bigl(v(x)\bigr)")])

# =============================================================================================
# 2. Resultado: hipótesis y consecuencias
# =============================================================================================
# Derivada lateral no nula en el extremo inferior del dominio.
f_lateral = t + 1
F_lateral = sp.integrate(f_lateral, (t, 0, xp))
V.ok(sp.limit((F_lateral - F_lateral.subs(xp, 0)) / xp, xp, 0, "+") == f_lateral.subs(t, 0) == 1,
     "resultado: para f(t) = t + 1 en [0, ∞), la derivada lateral de la integral en 0 es f(0) = 1")
# extremos: f = t² − t, F = ∫₀ˣ f = x³/3 − x²/2; ceros de f en 0 y 1 con cambio de signo → máximo y mínimo
F1 = sp.integrate(t**2 - t, (t, 0, x))
ceros = sorted(sp.solve(sp.diff(F1, x), x))
V.ok(ceros == [0, 1] and sp.diff(F1, x, 2).subs(x, 0) < 0 < sp.diff(F1, x, 2).subs(x, 1),
     "resultado: F = x³/3 − x²/2 tiene sus puntos críticos en los ceros de f = x² − x: máximo en 0 y mínimo en 1")
# un cero sin cambio de signo no es extremo: f = t², F = x³/3
V.ok(sp.diff(sp.integrate(t**2, (t, 0, x)), x).subs(x, 0) == 0 and sp.sign((x**2).subs(x, -1)) == sp.sign((x**2).subs(x, 1)),
     "resultado: f = t² se anula en 0 sin cambiar de signo y F = x³/3 no tiene extremo allí")
# F crece donde f > 0 (f = 1/(1 + t²) > 0 ⇒ F = arctan creciente)
V.ok(sp.integrate(1 / (1 + t**2), (t, 0, x)) == sp.atan(x) and sp.diff(sp.atan(x), x) > 0,
     "resultado: f > 0 ⇒ F′ = f > 0, F crece (ejemplo arctan)")

# =============================================================================================
# 3. Cuándo sirve
# =============================================================================================
# 3.1 B2018-3: el factor v′(x) = −1/x² de g(x) = f(1/x)
f18 = sp.integrate(1 / (1 + t**2), (t, 0, xp))                      # arctan(x)
g18 = f18.subs(xp, 1 / xp)
gp = sp.simplify(sp.diff(g18, xp))
sin_factor = sp.simplify(1 / (1 + (1 / xp) ** 2))                   # lo que sale si se olvida v′(x)
V.ok(sp.simplify(gp + 1 / (1 + xp**2)) == 0 and sp.simplify(sin_factor - gp) != 0
     and r"-\dfrac{1}{1+x^{2}}" in csv["B2018-3"]["clave"] and r"f\!\left(\dfrac{1}{x}\right)" in csv["B2018-3"]["enunciado"],
     "cita B2018-3: g(x) = f(1/x) tiene g′ = f′(1/x)(−1/x²) = −1/(1 + x²) (clave); sin el factor v′ saldría x²/(1 + x²), distinto")

# 3.2 B2013-2: ∫ₐˣ f = P(x) ⇒ f = P′ y P(a) = 0; a ≠ 0 descarta una raíz
P = x**3 - 2 * x**2 + x - a
raices_a = sp.solve(P.subs(x, a), a)
V.ok(sorted(raices_a) == [0, 2] and sp.diff(P, x) == 3 * x**2 - 4 * x + 1 and [r for r in raices_a if r != 0] == [2]
     and csv["B2013-2"]["clave"].split("|")[0].strip() == "2" and r"\int_a^x f(t)dt" in csv["B2013-2"]["enunciado"]
     and "a \\neq 0" in csv["B2013-2"]["enunciado"],
     "cita B2013-2: de ∫ₐˣ f = x³ − 2x² + x − a sale f = P′ y P(a) = a³ − 2a² = 0; a ≠ 0 descarta la raíz 0 (clave a = 2)")
# suficiencia: con P(a) = 0, ∫ₐˣ P′ = P(x) − P(a) = P(x)
V.ok(sp.expand(sp.integrate(sp.diff(P, x).subs(x, t), (t, a, x)) - (P - P.subs(x, a))) == 0
     and sp.simplify(sp.integrate(sp.diff(P.subs(a, 2), x).subs(x, t), (t, 2, x)) - P.subs(a, 2)) == 0,
     "cuándo sirve: ∫ₐˣ P′ = P(x) − P(a); con P(a) = 0 vale P(x) (con a genérico y con a = 2)")

# 3.3 B2018-3, incisos (3) y (4): derivada nula ⇒ constante, y límite = integral impropia
fx_ = sp.atan(xp)
V.ok(sp.simplify(sp.diff(fx_ + fx_.subs(xp, 1 / xp), xp)) == 0
     and sp.limit(fx_, xp, sp.oo) == sp.integrate(1 / (1 + t**2), (t, 0, sp.oo))
     and csv["B2018-3"]["clave"].split("|")[-1].strip() == r"\dfrac{1}{2}\pi"
     and sp.integrate(1 / (1 + t**2), (t, 0, sp.oo)) == sp.pi / 2,
     "cita B2018-3 (3), (4): (f + g)′ = 0 en x > 0 y lím f = ∫₀^∞ dt/(1 + t²) = π/2 (clave del inciso 4)")

# 3.4 Comprobación: F(a) = 0 y f ≥ 0 en [a, x] con x > a ⇒ F(x) ≥ 0 y F crece
V.ok(sp.integrate(t**2, (t, 1, 1)) == 0 and sp.integrate(t**2, (t, 1, 3)) >= 0 and sp.diff(sp.integrate(t**2, (t, 1, x)), x) >= 0,
     "comprobación: con f = t² ≥ 0, a = 1: F(1) = 0, F(3) ≥ 0 y F′ = x² ≥ 0")

# =============================================================================================
# 4. Cuándo no sirve
# =============================================================================================
# 4.1 f discontinua: f = 0 (t < 0), 1 (t ≥ 0), a = −1 ⇒ F(x) = max(x, 0), derivadas laterales 0 y 1 en 0
fpw = sp.Piecewise((0, t < 0), (1, True))
muestras = [-Rat(1, 2), -Rat(1, 100), Rat(1, 100), Rat(1, 2), 2]
V.ok(all(sp.integrate(fpw, (t, -1, m)) == max(m, 0) for m in muestras),
     "cuándo no sirve: con f = 0 (t < 0), 1 (t ≥ 0) y a = −1, F(x) = máx(x, 0) en muestras a ambos lados de 0")
V.ok(sp.limit(sp.Max(x, 0) / x, x, 0, "-") == 0 and sp.limit(sp.Max(x, 0) / x, x, 0, "+") == 1
     and fpw.subs(t, 0) == 1,
     "cuándo no sirve: F = máx(x, 0) tiene derivadas laterales 0 y 1 en 0 (no derivable) y f(0) = 1")

# La continuidad de f en el punto es suficiente, pero no necesaria.
# La derivada de x² sin(1/x), extendida por 0 en el origen, es acotada e integrable.
n = sp.Symbol("n", positive=True, integer=True)
primitiva_discontinua = x**2 * sp.sin(1 / x)
derivada_discontinua = sp.diff(primitiva_discontinua, x)
V.ok(sp.limit(primitiva_discontinua / x, x, 0) == 0
     and derivada_discontinua.subs(x, 1 / (2 * n * sp.pi)) == -1
     and derivada_discontinua.subs(x, 1 / ((2 * n + 1) * sp.pi)) == 1,
     "la primitiva x² sin(1/x) tiene derivada 0 en el origen, pero dicha derivada es discontinua allí")

# 4.2 x dentro del integrando: ∫₀ˣ (x − t) dt
Fx = sp.integrate(xp - t, (t, 0, xp))
k = xp - t
V.ok(sp.simplify(Fx - xp**2 / 2) == 0 and sp.diff(Fx, xp) == xp and k.subs(t, xp) == 0
     and sp.simplify(Fx - (xp * sp.integrate(1, (t, 0, xp)) - sp.integrate(t, (t, 0, xp)))) == 0
     and sp.simplify(k.subs(t, xp) + sp.integrate(sp.diff(k, xp), (t, 0, xp)) - xp) == 0,
     "cuándo no sirve: ∫₀ˣ (x − t) dt = x²/2, F′ = x, el integrando en t = x vale 0; separando y con Leibniz sale x")

# 4.3 Cita B2008-3: se separa x del integrando; evaluar en t = x no basta
F08 = sp.integrate(3 * t**3 - xp**2 * t, (t, 1, xp))
directo = (3 * t**3 - xp**2 * t).subs(t, xp)
leib = directo + sp.integrate(sp.diff(3 * t**3 - xp**2 * t, xp), (t, 1, xp))
V.ok(sp.simplify(sp.diff(F08, xp) - (xp**3 + xp)) == 0 and sp.simplify(directo - (xp**3 + xp)) != 0
     and sp.simplify(leib - sp.diff(F08, xp)) == 0
     and csv["B2008-3"]["clave"].split("|")[0].strip() == "x^3 + x" and "x^2t" in csv["B2008-3"]["enunciado"],
     "cita B2008-3: x aparece en el integrando (x²t): evaluar en t = x no da F′ (clave x³ + x); Leibniz sí")

# 4.4 Regla de Leibniz con varios integrandos k(x, t) continuos con ∂k/∂x continua
ks = [xp * t**2 + t**3, sp.exp(xp * t), sp.sin(xp * t), (xp + t) ** 3, xp**2 * sp.cos(t), 1 / (1 + xp * t)]
okl = True
for kk in ks:
    izq = sp.diff(sp.integrate(kk, (t, 0, xp)), xp)
    der = kk.subs(t, xp) + sp.integrate(sp.diff(kk, xp), (t, 0, xp))
    okl = okl and sp.simplify(izq - der) == 0
V.ok(okl, "Leibniz: d/dx ∫₀ˣ k(x, t) dt = k(x, x) + ∫₀ˣ ∂k/∂x dt con seis integrandos (continuos con ∂k/∂x continua)")
# caso con a genérico y k separable p(x) q(t): comprobado simbólicamente con funciones arbitrarias
p_, q_ = sp.Function("p_"), sp.Function("q_")
Q_ = sp.Function("Q_")                                   # primitiva de q con Q′ = q
izq = sp.diff(p_(xp) * (Q_(xp) - Q_(a)), xp)
der = p_(xp) * sp.diff(Q_(xp), xp) + sp.diff(p_(xp), xp) * (Q_(xp) - Q_(a))
V.ok(sp.simplify(izq - der) == 0, "Leibniz, caso separable: d/dx [p(x)(Q(x) − Q(a))] = p(x) q(x) + p′(x)(Q(x) − Q(a))")

# 4.5 e^{-t²}: F′ = e^{-x²} > 0, F creciente
Fe = sp.integrate(sp.exp(-t**2), (t, 0, x))
V.ok(sp.simplify(sp.diff(Fe, x) - sp.exp(-(x**2))) == 0 and sp.exp(-(x**2)).subs(x, 3) > 0,
     "cuándo no sirve: F(x) = ∫₀ˣ e^{−t²} dt tiene F′(x) = e^{−x²} > 0 (F creciente); SymPy expresa F con erf, no con una primitiva elemental")

# =============================================================================================
# 5. Figura (figuras/herramienta.tex): f(t) = 0.6 + 0.9 t − 0.12 t², a = 0.7, x = 2.6, x + h = 3.8
# =============================================================================================
ff = Rat(3, 5) + Rat(9, 10) * t - Rat(12, 100) * t**2
ap, xq, xh = Rat(7, 10), Rat(26, 10), Rat(38, 10)
V.ok(ff.subs(t, ap) == Rat(11712, 10000) and ff.subs(t, xq) == Rat(21288, 10000) and ff.subs(t, xh) == Rat(22872, 10000),
     "figura: f(a) = 1.1712, f(x) = 2.1288, f(x + h) = 2.2872 (ordenadas de las guías y del segmento azul)")
V.ok(all(0 < ff.subs(t, Rat(k, 100)) < Rat(29, 10) for k in range(30, 481)) and 0.7 < 2.6 < 3.8 < 5.0,
     "figura: la curva en [0.3, 4.8] queda dentro de la ventana y ∈ [−0.2, 2.9]; a < x < x + h < 5.0")
V.ok(ff.subs(t, Rat(15, 10)) > Rat(5, 10) and ff.subs(t, Rat(21, 10)) > Rat(135, 100) and 0.7 < 1.5 < 2.6 and 0.7 < 2.1 < 2.6,
     "figura: los rótulos «F(x)» en (1.5, 0.5) y «f(x)» en (2.55, 1.35) quedan dentro de la región rosa, bajo la curva")
V.ok(ff.subs(t, Rat(455, 100)) < 2.25 and 4.55 > 3.8,
     "figura: el rótulo «f» en (4.55, 2.25) queda sobre la curva, a la derecha de la franja")

V.fin()
