"""Verificación de MEXT 2009 · Sección 1 · Pregunta 4 (B2009-1-4).

V.fin() comprueba cada renglón con los valores «% verif» de los .tex; aquí van:
  1. la solución del oficial y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola (signos por tramos,
     derivadas laterales, equivalencias), con en=(archivo, fragmento);
  4. la Discusión y la Trampa;
  5. las prácticas (datos bien puestos, respuesta única y limpia) y sus soluciones;
  6. la figura y las citas a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

V = Item(__file__)
x, b, a, t = V.simbolos("x b a t")
R = sp.Rational


def pasos(expr, lim, n=40):
    """Puntos racionales equiespaciados del intervalo abierto (lo0, lo1), para probar signos y valores."""
    lo, hi = lim
    return [lo + (hi - lo) * R(k, n + 1) for k in range(1, n + 1)]


def signo_const(expr, lo, hi, s):
    """expr tiene signo s (+1 o -1) en todo el intervalo abierto (lo, hi): sin ceros dentro y con ese signo en un punto."""
    ceros = [r for r in sp.solve(expr, x) if r.is_real and lo < r < hi]
    return not ceros and sp.sign(expr.subs(x, (lo + hi) / 2)) == s


def integral_abs(expr, lo, hi):
    """∫|expr| de lo a hi, por partición en los ceros reales (cálculo independiente de la Solución)."""
    ceros = sorted(r for r in sp.solve(expr, x) if r.is_real and lo < r < hi)
    puntos = [lo] + ceros + [hi]
    tot = 0
    for p, q in zip(puntos, puntos[1:]):
        tot += sp.Abs(sp.integrate(expr, (x, p, q)))
    return sp.nsimplify(sp.simplify(tot))


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = x * (x - 1)
V.ok(sorted(sp.solve(f, x)) == [0, 1] and [r for r in sp.solve(f, x) if 0 < r < 2] == [1],
     "ceros de x(x − 1): 0 y 1; solo x = 1 cae dentro de (0, 2)", en=("solucion", "Sus ceros son $x = 0$ y $x = 1$"))
V.ok(signo_const(f, 0, 1, -1) and sp.expand(-f - (x - x**2)) == 0
     and sp.solve_univariate_inequality(f < 0, x, relational=False).intersect(sp.Interval(0, 2)) == sp.Interval.open(0, 1),
     "en (0, 1): x > 0, x − 1 < 0, f < 0 y |f| = −f = x − x²", en=("solucion", "En $(0, 1)$: $x > 0$ y $x - 1 < 0$"))
V.ok(signo_const(f, 1, 2, +1) and sp.solve_univariate_inequality(f > 0, x, relational=False).intersect(sp.Interval(0, 2)) == sp.Interval.Lopen(1, 2),
     "en (1, 2): x > 0, x − 1 > 0, f > 0 y |f| = f = x² − x", en=("solucion", "En $(1, 2)$: $x > 0$ y $x - 1 > 0$"))
I1 = sp.integrate(x - x**2, (x, 0, 1))
I2 = sp.integrate(x**2 - x, (x, 1, 2))
V.confirmar("solucion", "I_1", I1)
V.confirmar("solucion", "I_2", I2)
V.confirmar("solucion", "I", I1 + I2)
V.ok(I1 + I2 == integral_abs(f, 0, 2) == 1 and sp.integrate(sp.Abs(f), (x, 0, 2)) == 1,
     "aditividad: ∫₀² |x(x − 1)| dx = ∫₀¹ (x − x²) dx + ∫₁² (x² − x) dx = 1 (también con la integral del valor absoluto de SymPy)",
     en=("solucion", "aditividad: se parte en $x = 1$"))
J = sp.integrate(f, (x, 0, 2))
V.ok(J == R(2, 3) and J == I2 - I1 and abs(J) < I1 + I2,
     "comprobación: ∫₀² x(x − 1) dx = 2/3 = I₂ − I₁ y 1 ≥ 2/3",
     en=("solucion", "$\\int \\lvert f \\rvert \\ge \\bigl\\lvert \\int f \\bigr\\rvert$"))
V.clave([I1 + I2])

# Figura de la solución (figuras/solucion.tex): y = |x(x − 1)| en [0, 2], ventana x ∈ [−0.2, 2.2], y ∈ [−0.4, 2.2]
V.ok(sp.Abs(f.subs(x, 2)) == 2 and f.subs(x, R(1, 2)) == R(-1, 4) and I1 == R(1, 6) and I2 == R(5, 6),
     "figura: el extremo (2, 2) y el mínimo (1/2, −1/4) caben en la ventana; áreas 1/6 y 5/6 (pie y rótulos de la figura)")
V.ok(sp.expand(-f - (x - x**2)) == 0 and sp.expand(f - (x**2 - x)) == 0,
     "figura: la curva dibujada es x − x² en [0, 1] y x² − x en [1, 2]")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: I(b) por tramos
Ia = sp.integrate(x - x**2, (x, 0, b))
Ib = sp.Rational(1, 6) + sp.integrate(x**2 - x, (x, 1, b))
V.ok(sp.expand(Ia - (b**2 / 2 - b**3 / 3)) == 0 and sp.expand(Ib - (b**3 / 3 - b**2 / 2 + R(1, 3))) == 0
     and sp.expand(sp.integrate(x**2 - x, (x, 1, b)) - (b**3 / 3 - b**2 / 2 + R(1, 6))) == 0,
     "generalización: I(b) = b²/2 − b³/3 si 0 ≤ b ≤ 1 e I(b) = 1/6 + (b³/3 − b²/2 + 1/6) = b³/3 − b²/2 + 1/3 si b ≥ 1",
     en=[("solucion", "Si $0 \\le b \\le 1$"), ("solucion", "Si $b \\ge 1$")])
V.ok(all(integral_abs(f, 0, bb) == (Ia if bb <= 1 else Ib).subs(b, bb) for bb in [R(1, 3), R(1, 2), R(3, 4), 1, R(5, 4), R(3, 2), 2, 3]),
     "generalización: las dos fórmulas coinciden con ∫₀^b |x(x − 1)| dx calculada por partición, en b = 1/3, 1/2, 3/4, 1, 5/4, 3/2, 2 y 3",
     en=("solucion", "se parte en $x = 1$, donde la integral vale"))
V.ok(Ia.subs(b, 1) == R(1, 6) == (b**3 / 3 - b**2 / 2 + R(1, 3)).subs(b, 1),
     "generalización: I(1) = 1/6 por las dos fórmulas")
V.ok((b**3 / 3 - b**2 / 2 + R(1, 3)).subs(b, 2) == 1, "generalización: I(2) = 8/3 − 2 + 1/3 = 1 (el problema)")

# 2.2 La matemática detrás
g1, g2 = x - x**2, x**2 - x
V.ok(sp.diff(g1, x).subs(x, 1) == -1 and sp.diff(g2, x).subs(x, 1) == 1,
     "esquina: las pendientes laterales de |x(x − 1)| en x = 1 son −1 y 1 (distintas)")
V.ok(sp.diff(Ia, b).subs(b, 1) == 0 and sp.diff(b**3 / 3 - b**2 / 2 + R(1, 3), b).subs(b, 1) == 0
     and sp.expand(sp.diff(Ia, b) - (b - b**2)) == 0
     and sp.expand(sp.diff(b**3 / 3 - b**2 / 2 + R(1, 3), b) - (b**2 - b)) == 0,
     "I′(b) = |b(b − 1)|: I′ = b − b² para b ≤ 1 y b² − b para b ≥ 1; las dos derivadas laterales valen 0 en b = 1",
)
V.ok(abs(J) == R(2, 3) and integral_abs(f, 0, 2) - abs(J) == R(1, 3) == 2 * I1,
     "matemática detrás: |∫f| = 2/3 < 1 = ∫|f|, y la diferencia 1/3 es 2 · (1/6)")

# 2.3 Método directo
V.confirmar("solucion", "J", J)
N = sp.integrate(f, (x, 0, 1))
V.ok(N == R(-1, 6) == -R((1 - 0)**3, 6), "método directo: ∫₀¹ x(x − 1) dx = −(1 − 0)³/6 = −1/6 (fórmula de 1/6, a = 1)",
     en=("solucion", "fórmula de 1/6 para una parábola entre sus dos raíces"))
V.confirmar("solucion", "N", N)
V.ok(J - 2 * N == 1, "método directo: ∫₀² |f| = J − 2N = 2/3 + 1/3 = 1",
     en=("solucion", "el tramo negativo contaba"))
V.ok(sp.integrate(sp.Abs(f), (x, 0, 2)) == J - 2 * N == 1, "atajo: ∫|f| = ∫f − 2∫_{f<0} f (aquí la zona negativa es (0, 1))")
# la fórmula de 1/6 que se cita está en el Para profundizar de B2019-1-3 (verificar que existe ese archivo)
V.ok((Path(__file__).resolve().parents[1] / "B2019-1-3" / "profundizar.tex").exists(),
     "cita: B2019-1-3 tiene Para profundizar (fórmula de 1/6)")

# 2.4 Trampa
V.ok(abs(J) == R(2, 3) and I2 - I1 == R(2, 3) and I2 + I1 == 1 and abs(J) != integral_abs(f, 0, 2),
     "Trampa: |∫f| = |8/3 − 2| = 2/3 ≠ 1 = ∫|f|; 5/6 − 1/6 = 2/3 y 5/6 + 1/6 = 1")
V.ok(f.subs(x, R(1, 2)) == R(-1, 4) and sp.Abs(f.subs(x, R(1, 2))) == R(1, 4) and integral_abs(f, 0, 2) > J,
     "Trampa, comprobación: en x = 1/2, x(x − 1) = −1/4 y |x(x − 1)| = 1/4; I > ∫f = 2/3 estrictamente")
V.ok(all(sp.Abs(f.subs(x, p)) > f.subs(x, p) for p in pasos(f, (0, 1))),
     "Trampa, comprobación: |f| > f en (0, 1) (40 puntos de prueba)")

# =============================================================================================
# 3. Prácticas y soluciones
# =============================================================================================
# 3.1 Gemela: ∫₀⁶ |x(x − 3)| dx
fg = x * (x - 3)
V.ok(sorted(sp.solve(fg, x)) == [0, 3] and [r for r in sp.solve(fg, x) if 0 < r < 6] == [3],
     "gemela: ceros 0 y 3; solo x = 3 cae dentro de (0, 6)", en=("respuestas", "Ceros de $x(x - 3)$"))
V.ok(signo_const(fg, 0, 3, -1) and sp.expand(-fg - (3 * x - x**2)) == 0,
     "gemela: en (0, 3), x(x − 3) < 0 y |f| = 3x − x²", en=("respuestas", "En $(0, 3)$: $x(x - 3) < 0$"))
V.ok(signo_const(fg, 3, 6, +1) and sp.expand(fg - (x**2 - 3 * x)) == 0,
     "gemela: en (3, 6), x(x − 3) > 0 y |f| = x² − 3x", en=("respuestas", "En $(3, 6)$: $x(x - 3) > 0$"))
g1_, g2_ = sp.integrate(3 * x - x**2, (x, 0, 3)), sp.integrate(x**2 - 3 * x, (x, 3, 6))
V.confirmar("respuestas", "I_1", g1_)
V.confirmar("respuestas", "I_2", g2_)
V.confirmar("respuestas", "I", g1_ + g2_)
V.ok(g1_ + g2_ == integral_abs(fg, 0, 6) == sp.integrate(sp.Abs(fg), (x, 0, 6)) == 27
     and sp.integrate(fg, (x, 0, 6)) == 18 and 18 + 2 * g1_ == 27,
     "gemela: ∫₀⁶ |x(x − 3)| dx = 27; sin valor absoluto 18 y 18 + 2 · 9/2 = 27",
     en=("respuestas", "atajo: se suma"))
V.ok(sp.integrate(fg, (x, 0, 3)) == -g1_ and (72 - 54) - (9 - R(27, 2)) == R(45, 2),
     "gemela: ∫₀³ x(x − 3) = −9/2 y ∫₃⁶ = 45/2")
V.ok(not clave_de_algun_oficial(g1_ + g2_), "gemela: la respuesta 27 no es la clave del oficial (1) ni la de ningún otro oficial")
V.ok(sp.integrate(fg, (x, 0, 6)) == 18, "gemela, «Si se obtuvo 18»: es la integral sin valor absoluto")
# gemela con el mismo esqueleto: x(x − c) en [0, 2c] (c = 1 en el oficial, c = 3 en la gemela); da c³ = 1 y 27
V.ok(all(integral_abs(x * (x - c_), 0, 2 * c_) == c_**3 for c_ in (1, 3)) and integral_abs(x * (x - 3), 0, 6) == 27,
     "gemela: mismo esqueleto que el oficial (cero en el extremo izquierdo, otro interior y límite superior doble): ∫₀^{2c} |x(x − c)| dx = c³ da 1 (oficial, c = 1) y 27 (gemela, c = 3)")

# 3.2 Variación: ∫₀^a |x² − 4| dx = 32/3, a > 0
fv = x**2 - 4
V.ok(sp.factor(fv) == (x - 2) * (x + 2) and [r for r in sp.solve(fv, x) if r > 0] == [2],
     "variación: x² − 4 = (x − 2)(x + 2); el único cero positivo es 2", en=("respuestas", "el único cero con $x > 0$ es $x = 2$"))
I0 = sp.integrate(4 - x**2, (x, 0, 2))
V.confirmar("respuestas", "I_0", I0)
V.ok(signo_const(fv, 0, 2, -1) and I0 == R(16, 3) == integral_abs(fv, 0, 2) and I0 == 8 - R(8, 3),
     "variación: en (0, 2), x² − 4 < 0 y ∫₀² |x² − 4| dx = 16/3", en=("respuestas", "en $(0, 2)$: $x^2 - 4 < 0$"))
V.ok(I0 < R(32, 3) and sp.solve_univariate_inequality(4 - a**2 >= 0, a, relational=False).intersect(sp.Interval(0, 2)) == sp.Interval(0, 2)
     and all(sp.integrate(4 - x**2, (x, 0, aa)) <= I0 for aa in [R(1, 2), 1, R(3, 2), 2]),
     "variación: para a ≤ 2 la integral vale 4a − a³/3, crece hasta 16/3 < 32/3 en a = 2: no hay solución con a ≤ 2",
     en=("respuestas", "la integral crece con $a$"))
V.ok(signo_const(fv, 2, 5, +1) and sp.expand(sp.integrate(x**2 - 4, (x, 2, a)) - (a**3 / 3 - 4 * a + R(16, 3))) == 0
     and -(R(8, 3) - 8) == R(16, 3),
     "variación: en (2, a), x² − 4 > 0 y ∫₂^a (x² − 4) dx = a³/3 − 4a + 16/3",
     en=("respuestas", "en $(2, a)$: $x^2 - 4 > 0$"))
Iv = I0 + sp.integrate(x**2 - 4, (x, 2, a))
V.ok(sp.expand(Iv - (a**3 / 3 - 4 * a + R(32, 3))) == 0
     and all(integral_abs(fv, 0, aa) == Iv.subs(a, aa) for aa in [3, 4, R(7, 2), R(5, 2)]),
     "variación: ∫₀^a |x² − 4| dx = a³/3 − 4a + 32/3 para a ≥ 2 (contrastado con la partición en a = 5/2, 3, 7/2, 4)",
     en=("respuestas", "$I_0$ más el segundo tramo"))
V.ok(sp.expand(Iv - R(32, 3) - a * (a**2 - 12) / 3) == 0 and sp.solve(Iv - R(32, 3), a) in ([-2 * sp.sqrt(3), 0, 2 * sp.sqrt(3)], [0, -2 * sp.sqrt(3), 2 * sp.sqrt(3)])
     or sorted(sp.solve(Iv - R(32, 3), a), key=float) == [-2 * sp.sqrt(3), 0, 2 * sp.sqrt(3)],
     "variación: a³/3 − 4a + 32/3 = 32/3 ⇔ a(a² − 12) = 0, con raíces −2√3, 0 y 2√3",
     en=("respuestas", "se multiplica por 3 y se simplifica"))
sol_v = [r for r in sp.solve(Iv - R(32, 3), a) if r > 2]
V.confirmar("respuestas", "a", sol_v[0])
V.ok(sol_v == [2 * sp.sqrt(3)] and 3.46 < float(2 * sp.sqrt(3)) < 3.47 and 2 * sp.sqrt(3) > 2,
     "variación: la única raíz con a > 2 es 2√3 ≈ 3.46; 0 y −2√3 no cumplen a > 2",
     en=("respuestas", "se descartan las raíces"))
V.ok(integral_abs(fv, 0, 2 * sp.sqrt(3)) == R(32, 3)
     and sp.simplify((2 * sp.sqrt(3))**3 / 3 - 4 * 2 * sp.sqrt(3) + R(32, 3) - R(32, 3)) == 0
     and sp.expand((2 * sp.sqrt(3))**3) == 24 * sp.sqrt(3),
     "variación: comprobación: ∫₀^{2√3} |x² − 4| dx = 32/3 y (2√3)³ = 24√3",
     en=("respuestas", "Comprobación: $\\dfrac{(2\\sqrt{3})^3}{3}"))
V.ok(not clave_de_algun_oficial(2 * sp.sqrt(3)),
     "variación: la respuesta 2√3 no es la clave de ningún oficial")
cub = a**3 - 12 * a - 32
V.ok(sp.expand(3 * (sp.integrate(x**2 - 4, (x, 0, a)) - R(32, 3)) - cub) == 0 and sp.roots(sp.Poly(cub, a), filter="Q") == {},
     "variación, «Si se obtuvo»: ∫₀^a (x² − 4) dx = 32/3 ⇔ a³ − 12a − 32 = 0, sin raíces racionales")

# 3.3 Transferencia: v(t) = 3t² − 12t + 9 en [0, 5]
v = 3 * t**2 - 12 * t + 9
V.ok(sp.expand(v - 3 * (t - 1) * (t - 3)) == 0, "transferencia: v(t) = 3t² − 12t + 9 = 3(t − 1)(t − 3)",
     en=("respuestas", "factorización"))
s_ = V.simbolos("s")[0]
pos = sp.integrate(v.subs(t, s_), (s_, 0, t))
V.ok(sp.expand(pos - (t**3 - 6 * t**2 + 9 * t)) == 0 and sp.factor(pos) == t * (t - 3)**2,
     "transferencia: x(t) = ∫₀ᵗ v = t³ − 6t² + 9t = t(t − 3)², con x(0) = 0", en=("respuestas", "posición, con $x(0) = 0$"))
V.confirmar("respuestas", "x", sp.Lambda(t, pos))
D = sp.integrate(v, (t, 0, 5))
V.confirmar("respuestas", "D", D)
V.ok(D == pos.subs(t, 5) - pos.subs(t, 0) == 20 and 125 - 150 + 45 == 20,
     "transferencia (1): desplazamiento = x(5) − x(0) = 125 − 150 + 45 = 20", en=("respuestas", "desplazamiento: $\\int_0^5 v\\,dt$"))
vx = v.subs(t, x)
V.ok(signo_const(vx, 0, 1, +1) and signo_const(vx, 1, 3, -1) and signo_const(vx, 3, 5, +1),
     "transferencia: v > 0 en (0, 1) y en (3, 5); v < 0 en (1, 3)", en=("respuestas", "signo de $3(t - 1)(t - 3)$"))
V.ok(pos.subs(t, 1) == 4 and pos.subs(t, 3) == 0 and 1 - 6 + 9 == 4 and 27 - 54 + 27 == 0,
     "transferencia: x(1) = 4 y x(3) = 0 (avanza hasta 4 y retrocede hasta 0)", en=("respuestas", "la partícula avanza hasta"))
L = sp.Abs(pos.subs(t, 1) - pos.subs(t, 0)) + sp.Abs(pos.subs(t, 3) - pos.subs(t, 1)) + sp.Abs(pos.subs(t, 5) - pos.subs(t, 3))
V.confirmar("respuestas", "L", L)
V.ok(L == 4 + 4 + 20 == 28 == integral_abs(v.subs(t, x), 0, 5) and sp.integrate(sp.Abs(v), (t, 0, 5)) == 28,
     "transferencia (2): distancia = |4| + |−4| + |20| = 28, también por partición de ∫₀⁵ |v|",
     en=("respuestas", "tramo a tramo"))
V.ok(L == 28 and D == 20 and L > D, "transferencia: distancia 28 > desplazamiento 20 (el tramo (1, 3) retrocede 4 m)")
V.ok(not clave_de_algun_oficial(D) and not clave_de_algun_oficial(L), "transferencia: las respuestas 20 y 28 no coinciden con ninguna clave oficial completa")

# =============================================================================================
# 4. Citas (herramienta citada y fórmula de 1/6)
# =============================================================================================
V.ok(sp.integrate(a * (x - 0) * (x - 1), (x, 0, 1)).subs(a, 1) == R(-1, 6),
     "cita: fórmula de 1/6, ∫ₚ^q a(x − p)(x − q) dx = −a(q − p)³/6, con a = 1, p = 0, q = 1")

# Prácticas adicionales: partir por signo y recuperar un límite inferior.
xd, ae = sp.symbols("xd ae", real=True)
a0d, corte_d, b0d = sp.Integer(0), sp.pi / 2, 2 * sp.pi / 3
fd = xd * sp.cos(xd)
Fd = xd * sp.sin(xd) + sp.cos(xd)
V.confirmar("respuestas:combinada", "F", sp.Lambda(xd, Fd))
intervalo_d = sp.Interval(a0d, b0d)
positivos_d = sp.Interval.Lopen(a0d, b0d)
cos_positivo_d = sp.solveset(sp.cos(xd) > 0, xd, domain=intervalo_d)
cos_negativo_d = sp.solveset(sp.cos(xd) < 0, xd, domain=intervalo_d)
V.ok(cos_positivo_d.intersect(positivos_d) == sp.Interval.open(a0d, corte_d)
     and cos_negativo_d.intersect(positivos_d) == sp.Interval.Lopen(corte_d, b0d)
     and fd.subs(xd, a0d) == fd.subs(xd, corte_d) == 0,
     "combinada: signos de x cos x en los dos tramos",
     en=("respuestas:combinada", r"El integrando $x\cos x$"))
V.ok(sp.diff(Fd, xd) == fd,
     "combinada: derivar la primitiva obtenida por partes recupera x cos x",
     en=("respuestas:combinada", r"\int x\cos x"))
pos_d = sp.integrate(fd, (xd, a0d, corte_d))
neg_d = sp.integrate(-fd, (xd, corte_d, b0d))
V.ok(pos_d == sp.pi / 2 - 1 and Fd.subs(xd,corte_d) - Fd.subs(xd,a0d) == pos_d,
     "combinada: integral positiva en el primer tramo",
     en=("respuestas:combinada", r"F(\pi/2) - F(0)"))
V.ok(neg_d > 0 and Fd.subs(xd,corte_d) - Fd.subs(xd,b0d) == neg_d
     and Fd.subs(xd,b0d) == sp.pi * sp.sqrt(3) / 3 - sp.Rational(1, 2),
     "combinada: integral con signo invertido y evaluación del extremo superior",
     en=("respuestas:combinada", r"F(2\pi/3) ="))
res_d = sp.expand(pos_d + neg_d)
V.ok(res_d == sp.pi - sp.pi * sp.sqrt(3) / 3 - sp.Rational(1, 2)
     and not clave_de_algun_oficial(res_d),
     "combinada: suma de las contribuciones, distinta de las claves",
     en=("respuestas:combinada", r"La suma es"))
fe = xd * (xd - 2)
Fe = sp.integrate(fe, xd)
V.confirmar("respuestas:inversa", "F", sp.Lambda(xd, Fe))
V.ok(Fe == xd**3 / 3 - xd**2 and Fe.subs(xd, 2) == -sp.Rational(4, 3) and Fe.subs(xd, 3) == 0
     and sp.solveset(fe < 0, xd, domain=sp.Interval(0, 3)) == sp.Interval.open(0, 2)
     and sp.solveset(fe > 0, xd, domain=sp.Interval(0, 3)) == sp.Interval.Lopen(2, 3),
     "inversa: signos del polinomio y evaluaciones de su primitiva",
     en=("respuestas:inversa", r"El polinomio $x(x-2)$"))
objetivo_e = sp.Rational(188, 81)
tope_e = sp.integrate(fe, (xd, 2, 3))
V.ok(tope_e == sp.Rational(4, 3) < objetivo_e,
     "inversa: para a entre 2 y 3, el intervalo mayor ya da menos que el valor pedido",
     en=("respuestas:inversa", r"F(3)-F(2) = \dfrac{4}{3}"))
Ie = sp.integrate(-fe, (xd, ae, 2)) + tope_e
V.ok(sp.expand(Ie) == ae**3 / 3 - ae**2 + sp.Rational(8, 3),
     "inversa: integral partida para a antes del cambio de signo",
     en=("respuestas:inversa", r"F(a)-F(2) + F(3)-F(2)"))
pol_e = sp.expand(81 * (Ie - objetivo_e))
V.ok(pol_e == 27 * ae**3 - 81 * ae**2 + 28,
     "inversa: ecuación del objetivo sin denominadores",
     en=("respuestas:inversa", r"27a^3-81a^2+28=0"))
cuad_e, resto_e = sp.div(pol_e, 3 * ae - 2)
V.ok(cuad_e == 9 * ae**2 - 21 * ae - 14 and resto_e == 0,
     "inversa: descomposición por la raíz racional",
     en=("respuestas:inversa", r"(3a-2)(9a^2-21a-14)"))
sol_e = sp.Rational(2, 3)
V.ok(sp.solveset(cuad_e < 0, ae, domain=sp.Interval.Ropen(0, 2)) == sp.Interval.Ropen(0, 2)
     and sp.solveset(pol_e, ae, domain=sp.Interval.Ropen(0, 2)) == sp.FiniteSet(sol_e)
     and Ie.subs(ae, sol_e) == objetivo_e and not clave_de_algun_oficial(sol_e),
     "inversa: solución única en el dominio, comprobada por sustitución y distinta de las claves",
     en=("respuestas:inversa", r"En $[0,2)$"))

raiz_fuera_del_tramo = (7 + sp.sqrt(105)) / 6
V.ok(sp.simplify(cuad_e.subs(ae, raiz_fuera_del_tramo)) == 0
     and 2 < raiz_fuera_del_tramo < 3
     and sp.integrate(fe, (xd, raiz_fuera_del_tramo, 3)) <= tope_e < objetivo_e,
     "inversa, «Si se obtuvo»: la raíz de la cuadrática que queda entre 2 y 3 no satisface la integral pedida",
     en=("respuestas:inversa", r"F(3) - F(a) \le \frac{4}{3}"))

# Una función continua puede cambiar de signo infinitas veces cerca de un extremo.
n_oscilacion = sp.Symbol("n_oscilacion", integer=True, positive=True)
positivo = 1 / (sp.pi * (2*n_oscilacion + sp.Rational(1, 2)))
negativo = 1 / (sp.pi * (2*n_oscilacion + sp.Rational(3, 2)))
V.ok(sp.simplify(positivo * sp.sin(1/positivo) - positivo) == 0
     and sp.simplify(negativo * sp.sin(1/negativo) + negativo) == 0
     and sp.limit(positivo, n_oscilacion, sp.oo) == sp.limit(negativo, n_oscilacion, sp.oo) == 0,
     "x·sin(1/x) cambia de signo arbitrariamente cerca de 0: la continuidad no garantiza una partición finita")

V.fin()
