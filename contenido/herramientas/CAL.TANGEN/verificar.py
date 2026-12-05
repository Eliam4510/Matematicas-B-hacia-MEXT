"""Verificación de la Herramienta «Tangentes y cuerdas de una parábola» (CAL.TANGEN) · EJEMPLO DE ORO.

V.fin() comprueba solo los renglones de herramienta.tex con f(x) = ax² + bx + c (declarado como dato);
aquí se cubren los renglones que no son identidades (ecuación que se despeja, a ≠ 0, unicidad) y
los datos de la figura genérica.

Uso:  python contenido/herramientas/CAL.TANGEN/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
x, a, b, c, p, q, x0, s1, s2 = V.simbolos("x a b c p q x_0 s1 s2")
F = a * x**2 + b * x + c

# Resultado y demostración
pend = sp.cancel((F.subs(x, q) - F.subs(x, p)) / (q - p))
V.igual(pend, a * (p + q) + b, "pendiente de la cuerda: a(p + q) + b")
sol = sp.solve(sp.Eq(sp.diff(F, x).subs(x, x0), pend), x0)
V.ok(sol == [(p + q) / 2] and not ({a, b, c} & sol[0].free_symbols),
     "2a x₀ + b = a(p + q) + b ⇔ x₀ = (p + q)/2 (dividiendo entre 2a, a ≠ 0); x₀ no depende de a, b ni c",
     en=("herramienta", "2a x_0 + b = a(p + q) + b \\iff x_0 = \\dfrac{p + q}{2}"))
V.ok(sp.diff(F, x, 2) == 2 * a and sp.expand(sp.diff(F, x).subs(x, s1) - sp.diff(F, x).subs(x, s2) - 2 * a * (s1 - s2)) == 0,
     "f″ = 2a ≠ 0 y f′(s₁) − f′(s₂) = 2a(s₁ − s₂): f′ es inyectiva, la tangente con esa pendiente es única",
     en=("herramienta", "con $a \\neq 0$ la solución es única"))

# Figura genérica (figuras/herramienta.tex): f = 2/5 x² + 1/5 x + 1/2, p = −2, q = 3
Fg = sp.Rational(2, 5) * x**2 + sp.Rational(1, 5) * x + sp.Rational(1, 2)
mg = (Fg.subs(x, 3) - Fg.subs(x, -2)) / 5
V.ok(Fg.subs(x, -2) == sp.Rational(17, 10) and Fg.subs(x, 3) == sp.Rational(47, 10) and mg == sp.Rational(3, 5),
     "figura: P(−2, 1.7), Q(3, 4.7), pendiente de la cuerda 3/5 (coordenadas del .tex de la figura)")
V.ok(sp.diff(Fg, x).subs(x, sp.Rational(1, 2)) == mg and Fg.subs(x, sp.Rational(1, 2)) == sp.Rational(7, 10),
     "figura: la tangente en x₀ = 1/2, punto (1/2, 0.7), es paralela a PQ")

# Resultado, última frase: solo x₀ es independiente de a, b y c; la pendiente y la ordenada f(x₀) sí dependen
V.ok({a, b} <= pend.free_symbols and not ({c} & pend.free_symbols)
     and {a, b, c} <= sp.expand(F.subs(x, (p + q) / 2)).free_symbols,
     "resultado: la pendiente a(p + q) + b depende de a y b y la ordenada f(x₀) de a, b y c; solo x₀ es independiente de a, b y c")

# Resultado: pendiente de la cuerda a(p + q) + b, que en y = x² es p + q
V.ok(sp.expand(pend.subs({a: 1, b: 0, c: 0}) - (p + q)) == 0, "resultado: en y = x² la cuerda tiene pendiente p + q")

# «Cuándo no sirve»: tangente en un punto genérico t; las tres citas, contra su clave oficial
probs = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
t, = V.simbolos("t")
f12 = sp.exp(-x)
tan12 = sp.diff(f12, x).subs(x, t) * (x - t) + f12.subs(x, t)
x_int = sp.solve(tan12, x)[0]
S12 = sp.simplify(x_int * tan12.subs(x, 0) / 2)
V.ok(sp.simplify(x_int - (t + 1)) == 0 and sp.simplify(S12 - (t + 1)**2 * sp.exp(-t) / 2) == 0
     and r"\dfrac{1}{2}(a+1)^2 e^{-a}" in probs["B2012-2"]["clave"],
     "cita B2012-2: tangente a e^{-x} en un punto dado; el triángulo con los ejes da S = ½(a + 1)²e^{-a} (clave oficial)")
pp_ = sp.Symbol("pp", positive=True)
f06 = 2 * x**3
cond06 = sp.factor(f06.subs(x, pp_) - (sp.diff(f06, x).subs(x, t) * (pp_ - t) + f06.subs(x, t)))
t06 = [r for r in sp.solve(cond06, t) if r != pp_]
V.ok(t06 == [-pp_ / 2] and sp.simplify(sp.diff(f06, x).subs(x, t06[0]) - sp.Rational(3, 2) * pp_**2) == 0
     and r"\dfrac{3}{2}p^2" in probs["B2006-3"]["clave"],
     "cita B2006-3: imponer que la tangente en t pase por P da (t − p)²(2t + p) = 0, t = −p/2 y pendiente 3p²/2 (clave oficial)")
sv = sp.sqrt(sp.E) / 2
C1 = sp.log(2 * x) + sp.Rational(5, 2)
l1 = sp.expand(sp.diff(C1, x).subs(x, sv) * (x - sv) + C1.subs(x, sv))
uv = -1 / (4 * sv)
C2 = -2 * x**2 + 2 - 1 / (2 * sp.E)
l2 = sp.expand(sp.diff(C2, x).subs(x, uv) * (x - uv) + C2.subs(x, uv))
V.ok(sp.simplify(l1 - l2) == 0 and sp.simplify(l1.coeff(x, 1) - 2 / sp.sqrt(sp.E)) == 0
     and sp.simplify(l1.subs(x, 0) - 2) == 0 and probs["B2025-2"]["clave"].replace(" ", "").endswith(r"\sqrt{e}|2"),
     "cita B2025-2 (2): la tangente a C₁ en t = √e/2 es también tangente a C₂: y = (2/√e)x + 2 (clave oficial)")

# =============================================================================================
# Comprobaciones adicionales
# =============================================================================================
# Resultado: la ordenada del punto de tangencia es f(x₀), no el promedio de las de la cuerda
# (salvo que a = 0): el punto no está en el segmento, sino en la vertical de su punto medio
prom = (F.subs(x, p) + F.subs(x, q)) / 2
V.ok(sp.factor(prom - F.subs(x, (p + q) / 2)) == a * (p - q)**2 / 4,
     "resultado: la ordenada del punto medio de la cuerda supera a f(x₀) en a(q − p)²/4 ≠ 0: el punto de tangencia no está en la cuerda")

# «Cuándo sirve», 1.º: con la pendiente m dada, 2a x₀ + b = m despeja x₀ en un renglón
m_, = V.simbolos("m")
V.ok(sp.solve(sp.Eq(2 * a * x0 + b, m_), x0) == [(m_ - b) / (2 * a)],
     "cuándo sirve: con la pendiente m dada, 2a x₀ + b = m da x₀ = (m − b)/(2a)")

# «Cuándo sirve», 3.º: triángulo inscrito de mayor área sobre la cuerda y segmento = 4/3 del triángulo
tt, = V.simbolos("tt")
a_p = sp.Symbol("a_p", positive=True)
pp_, qq_ = sp.symbols("pp_ qq_", real=True)
det3 = sp.Matrix([[pp_, a_p * pp_**2, 1], [qq_, a_p * qq_**2, 1], [tt, a_p * tt**2, 1]]).det() / 2
Atri = sp.factor(det3)            # área con signo: a(q − p)(t − p)(t − q)/2 · (−1)
crit = sp.solve(sp.diff(Atri, tt), tt)
seg = sp.integrate((a_p * pp_**2 + (a_p * qq_**2 - a_p * pp_**2) / (qq_ - pp_) * (x - pp_)) - a_p * x**2, (x, pp_, qq_))
V.ok(crit == [(pp_ + qq_) / 2]
     and sp.simplify(Atri.subs(tt, (pp_ + qq_) / 2) + a_p * (qq_ - pp_)**3 / 8) == 0
     and sp.simplify(seg - a_p * (qq_ - pp_)**3 / 6) == 0
     and sp.simplify(seg / (a_p * (qq_ - pp_)**3 / 8) - sp.Rational(4, 3)) == 0,
     "cuándo sirve: el triángulo inscrito de mayor área tiene el tercer vértice en x₀ = (p + q)/2, su área es a(q − p)³/8 y el segmento mide a(q − p)³/6 = 4/3 de él")

# «Cuándo sirve», 3.º: el orden de p y q. Con p > q, |a|(q − p)³/6 sale negativa: por eso el texto fija p < q
# Contraejemplo en y = x² (a = 1) con extremos 0 y 2: el área real es 4/3
area_real = sp.integrate((0 + 2) * x - 0 * 2 - x**2, (x, 0, 2))
f_area = lambda pp, qq: sp.Abs(sp.Integer(1)) * (qq - pp)**3 / 6          # |a|(q − p)³/6 con a = 1
V.ok(area_real == sp.Rational(4, 3)
     and f_area(0, 2) == area_real                                         # p < q: la fórmula vale
     and f_area(2, 0) == -area_real                                        # p > q: sale −4/3
     and sp.Abs(sp.Integer(1)) * sp.Abs(sp.Integer(0) - 2)**3 / 6 == area_real,   # con |q − p| valdría en ambos órdenes
     "cuándo sirve: |a|(q − p)³/6 es el área solo si p < q (con p = 2, q = 0 sale −4/3 en lugar de 4/3): el texto añade «con p < q»")

# «Cuándo sirve», 4.º: B2017-2 (2) impone que la cuerda sea perpendicular a la tangente en (b, b²)
aa, bb = V.simbolos("aa bb")
sol17 = sp.solve(sp.Eq((aa + bb) * sp.diff(x**2, x).subs(x, bb), -1), aa)
V.ok(sol17 == [-bb - 1 / (2 * bb)] and r"-b - \dfrac{1}{2b}" in probs["B2017-2"]["clave"]
     and sp.cancel((bb**2 - aa**2) / (bb - aa)) == aa + bb,
     "cita B2017-2 (2): la cuerda de y = x² entre (a, a²) y (b, b²) tiene pendiente a + b; perpendicular a la tangente en b da a = −b − 1/(2b) (clave oficial)")

# «Cuándo no sirve»: B2025-1-2, cúbica en [−1, 1]: c = 1/√3 ≠ 0 (el enunciado pide 1/□, □ = √3)
f25 = x**3 - x / 2 + 2
m25 = (f25.subs(x, 1) - f25.subs(x, -1)) / 2
c25 = [r for r in sp.solve(sp.Eq(sp.diff(f25, x), m25), x) if r > 0]
V.ok(c25 == [1 / sp.sqrt(3)] and c25[0] != 0 and sp.simplify(1 / c25[0] - sp.sqrt(3)) == 0
     and probs["B2025-1-2"]["clave"].strip() == r"\sqrt{3}",
     "cita B2025-1-2: en [−1, 1] la cúbica da c = 1/√3 y no el punto medio 0 (clave oficial √3)")

# «Cuándo no sirve»: cortes de la tangente con los ejes, con f genérica derivable
ff = sp.Function("ff")
tg_ = sp.Symbol("tg_", real=True)
tan_g = sp.diff(ff(x), x).subs(x, tg_) * (x - tg_) + ff(tg_)
y_int = tan_g.subs(x, 0)
x_int = sp.solve(sp.Eq(tan_g, 0), x)[0]
fd = sp.diff(ff(x), x).subs(x, tg_)
V.ok(sp.simplify(y_int - (ff(tg_) - tg_ * fd)) == 0 and sp.simplify(x_int - (tg_ - ff(tg_) / fd)) == 0,
     "cuándo no sirve: la tangente en t corta el eje y en f(t) − t f′(t) y, si f′(t) ≠ 0, el eje x en t − f(t)/f′(t)")
# la condición de paso por (x₁, y₁) se resuelve con B2006-3 (arriba); aquí, tangente común:
# dos rectas tangentes en t y en s coinciden si y solo si tienen igual pendiente e igual ordenada en el origen
gg = sp.Function("gg")
ss_ = sp.Symbol("ss_", real=True)
tan_f = sp.diff(ff(x), x).subs(x, tg_) * (x - tg_) + ff(tg_)
tan_h = sp.diff(gg(x), x).subs(x, ss_) * (x - ss_) + gg(ss_)
V.ok(sp.expand(tan_f - tan_h).coeff(x, 1) == (sp.diff(ff(x), x).subs(x, tg_) - sp.diff(gg(x), x).subs(x, ss_))
     and sp.simplify(sp.expand(tan_f - tan_h).coeff(x, 0)
                     - ((ff(tg_) - tg_ * fd) - (gg(ss_) - ss_ * sp.diff(gg(x), x).subs(x, ss_)))) == 0,
     "cuándo no sirve: las tangentes en t a f y en s a g coinciden ⇔ f′(t) = g′(s) y f(t) − t f′(t) = g(s) − s g′(s)")
t_, s_ = V.simbolos("t_ s_")
C1_, C2_ = sp.log(2 * x) + sp.Rational(5, 2), -2 * x**2 + 2 - 1 / (2 * sp.E)
e1 = sp.Eq(sp.diff(C1_, x).subs(x, t_), sp.diff(C2_, x).subs(x, s_))
e2 = sp.Eq(C1_.subs(x, t_) - t_ * sp.diff(C1_, x).subs(x, t_), C2_.subs(x, s_) - s_ * sp.diff(C2_, x).subs(x, s_))
t_pos = sp.Symbol("t_pos", positive=True)
s_of_t = sp.solve(e1.subs(t_, t_pos), s_)[0]
h_ = sp.simplify((e2.lhs - e2.rhs).subs({t_: t_pos, s_: s_of_t}))
V.ok(s_of_t == -1 / (4 * t_pos) and sp.simplify(h_.subs(t_pos, sp.sqrt(sp.E) / 2)) == 0
     and sp.simplify(sp.diff(h_, t_pos) - (1 / t_pos + 1 / (4 * t_pos**3))) == 0,
     "cita B2025-2 (2): con f′(t) = g′(s) y la igualdad de ordenadas, t = √e/2 es raíz de h(t) = ln 2t + 3/2 − 1/(8t²) − 2 + 1/(2e), que es creciente: tangente común única")

V.fin()
