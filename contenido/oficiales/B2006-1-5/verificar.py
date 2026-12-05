"""Verificación de MEXT 2006 · Sección 1 · Pregunta 5 (B2006-1-5).

2006 no tiene clave oficial: la clave del CSV es «verificación propia» y la resolución ciega
independiente (resolucion_ciega.json) es obligatoria (ESTANDAR.md §7.5 y §15).
V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave (V.clave, obligatoria);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola (derivadas
     implícitas, desigualdades en un intervalo, fórmulas con funciones genéricas), con en=(archivo, fragmento);
  4. las prácticas (datos, respuesta única, números limpios) y sus soluciones;
  5. la figura y las remisiones a otros problemas.
Modelo: contenido/oficiales/B2019-1-3/verificar.py.

Uso:  python contenido/oficiales/B2006-1-5/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
from claves_oficiales import clave_de_algun_oficial  # noqa: E402

V = Item(__file__)
x, b, t = V.simbolos("x b t")
R = sp.S.Reals
PI = sp.pi
Ipi2 = sp.Interval(0, PI / 2)
_csv = {rr["id"]: rr for rr in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def area(f, lo, hi):
    return sp.simplify(sp.integrate(f, (x, lo, hi)))


def derivada_ok(F, f):
    return sp.simplify(sp.diff(F, x) - f) == 0


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = x * sp.sin(x)
u, v = x, -sp.cos(x)
I1 = area(f, 0, PI / 2)
V.ok(I1 == 1 and sp.diff(v, x) == sp.sin(x) and sp.diff(u, x) == 1,
     "la integral vale 1; con u = x, v = −cos x se tiene u′ = 1 y v′ = sin x",
     en=("solucion", r"Se toma $u = x$ y $v' = \sin x$, de donde"))
V.confirmar("solucion", "I", I1)
# fórmula de partes aplicada a este problema (genérica en la herramienta)
termino = sp.simplify((u * v).subs(x, PI / 2) - (u * v).subs(x, 0))
resto = area(sp.diff(u, x) * v, 0, PI / 2)
V.ok(sp.simplify(area(u * sp.diff(v, x), 0, PI / 2) - (termino - resto)) == 0 and termino == 0 and resto == -1,
     "∫ u v′ = [uv] − ∫ u′v con u = x, v = −cos x: término evaluado 0 y ∫ u′v = ∫(−cos x) dx = −1",
     en=("solucion", r"\int_a^b u\,v'\,dx = \bigl[u\,v\bigr]_a^b - \int_a^b u'\,v\,dx"))
V.ok(sp.diff(sp.sin(x), x) == sp.cos(x), "(sin x)′ = cos x", en=("solucion", r"(\sin x)' = \cos x"))
V.clave([1])

# Figura de la Solución (figuras/solucion.tex): ventana x ∈ [0, 1.9], y ∈ [0, 1.75]
V.ok(sp.simplify(f.subs(x, PI / 2) - PI / 2) == 0 and f.subs(x, 0) == 0,
     "figura: la curva y = x sin x pasa por (0, 0) y por (π/2, π/2), que está en la recta y = x")
V.ok(all(float(f.subs(x, k * float(PI / 2) / 100)) <= k * float(PI / 2) / 100 + 1e-12 for k in range(101)),
     "figura: y = x sin x queda por debajo (o sobre) la recta y = x en [0, π/2]")
V.ok(sp.solveset(x * (1 - sp.sin(x)) >= 0, x, Ipi2) == Ipi2,
     "figura: x − x sin x = x(1 − sin x) ≥ 0 en [0, π/2] (la recta y = x queda por encima de la curva)")
V.ok(area(x, 0, PI / 2) == PI**2 / 8 and abs(float(PI**2 / 8) - 1.23) < 0.005,
     "pie de figura: el área bajo y = x en [0, π/2] es π²/8 ≈ 1.23")
V.ok(float(PI / 2) <= 1.9 and float(PI / 2) <= 1.75,
     "figura: el extremo (π/2, π/2) ≈ (1.57, 1.57) cabe en la ventana x ∈ [0, 1.9], y ∈ [0, 1.75]")
V.ok(float(f.subs(x, 1.05)) > 0.33 and float(f.subs(x, 0.8)) > 0.33 and float(f.subs(x, 1.3)) > 0.33,
     "figura: el rótulo «área 1» (centro (1.05, 0.33), ancho ≈ 0.6) queda dentro de la región sombreada")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización
F = sp.sin(x) - x * sp.cos(x)
V.confirmar("solucion", "F", sp.Lambda(x, F))
V.ok(derivada_ok(F, f) and F.subs(x, 0) == 0,
     "F(x) = sin x − x cos x es primitiva de x sin x y F(0) = 0")
V.ok(sp.simplify(area(f, 0, b) - (sp.sin(b) - b * sp.cos(b))) == 0,
     "∫₀ᵇ x sin x dx = sin b − b cos b", en=("solucion", r"\int_0^b x\sin x\,dx = F(b) - F(0)"))
V.ok(F.subs(x, PI / 2) == 1 and sp.cos(PI / 2) == 0,
     "con b = π/2: sin(π/2) − (π/2) cos(π/2) = 1 − 0 = 1 (el término −b cos b se anula)",
     en=("solucion", r"Con $b = \frac{\pi}{2}$"))
V.ok(F.subs(x, PI) == PI and sp.cos(PI) == -1 and area(f, 0, PI) == PI,
     "con b = π: sin π − π cos π = π (el término evaluado no se anula) y ∫₀^π x sin x dx = π",
     en=("solucion", r"Con $b = \pi$"))
V.ok(sp.simplify(sp.integrate(x**2 * sp.sin(x), x) - (-x**2 * sp.cos(x) + 2 * x * sp.sin(x) + 2 * sp.cos(x))) == 0
     and sp.simplify(sp.integrate(x**2 * sp.sin(x), x) - (-x**2 * sp.cos(x) + 2 * sp.integrate(x * sp.cos(x), x))) == 0,
     "x² sin x: una primera parte da −x² cos x + 2∫ x cos x dx (un grado menos) y una segunda cierra la primitiva")

# 2.2 La matemática detrás: comparación con 0, con x y con 2x²/π
V.ok(sp.solveset(sp.sin(x) >= 0, x, Ipi2) == Ipi2 and sp.solveset(x >= 0, x, Ipi2) == Ipi2,
     "en [0, π/2]: x ≥ 0 y sin x ≥ 0, de donde x sin x ≥ 0",
     en=("solucion", r"En $[0, \pi/2]$, $x \ge 0$ y $\sin x \ge 0$"))
V.ok(sp.solveset(sp.sin(x) <= 1, x, Ipi2) == Ipi2 and sp.solveset(x * (1 - sp.sin(x)) >= 0, x, Ipi2) == Ipi2
     and area(x, 0, PI / 2) == PI**2 / 8,
     "sin x ≤ 1 ⇒ x sin x ≤ x en [0, π/2] (x ≥ 0) y ∫ x dx = π²/8 ≈ 1.23",
     en=[("solucion", r"\sin x \le 1 \implies"), ("solucion", "cota superior: la recta")])
h = sp.sin(x) - 2 * x / PI
x0 = sp.acos(2 / PI)                                    # h′ = cos x − 2/π se anula una sola vez en (0, π/2)
V.ok(h.subs(x, 0) == 0 and sp.simplify(h.subs(x, PI / 2)) == 0 and sp.simplify(sp.diff(h, x, 2) + sp.sin(x)) == 0
     and sp.solveset(sp.sin(x) >= 0, x, Ipi2) == Ipi2 and 0 < float(x0) < float(PI / 2)
     and sp.solveset(sp.diff(h, x) > 0, x, sp.Interval.Ropen(0, x0)) == sp.Interval.Ropen(0, x0)
     and sp.solveset(sp.diff(h, x) < 0, x, sp.Interval.Lopen(x0, PI / 2)) == sp.Interval.Lopen(x0, PI / 2),
     "sin x ≥ 2x/π en [0, π/2]: h = sin x − 2x/π vale 0 en los extremos, h″ = −sin x ≤ 0 y h crece hasta x₀ y decrece después: h ≥ 0",
     en=("solucion", r"\sin x \ge \dfrac{2x}{\pi} \implies"))
V.ok(sp.simplify(area(2 * x**2 / PI, 0, PI / 2) - PI**2 / 12) == 0 and abs(float(PI**2 / 12) - 0.82) < 0.005,
     "∫₀^{π/2} 2x²/π dx = π²/12 ≈ 0.82")
V.ok(sp.N(PI**2 / 12, 3) < 1 < sp.N(PI**2 / 8, 3) and -1 < float(PI**2 / 12) and 2 > float(PI**2 / 8),
     "0.82 < 1 < 1.23; −1 y 2 quedan fuera de [0.82, 1.23]", en=("solucion", r"$0.82 < 1 < 1.23$"))

# 2.3 Método directo (tabla) y método general
V.ok(sp.diff(x, x) == 1 and sp.diff(1, x) == 0 and sp.integrate(sp.sin(x), x) == -sp.cos(x)
     and sp.integrate(-sp.cos(x), x) == -sp.sin(x),
     "tabla: x → 1 → 0 al derivar; sin x → −cos x → −sin x al integrar",
     en=("solucion", r"Derivar $x$ hasta $0$"))
V.ok(sp.simplify(x * (-sp.cos(x)) - 1 * (-sp.sin(x)) - F) == 0 and derivada_ok(F, f),
     "tabla: x(−cos x) − 1·(−sin x) = sin x − x cos x, primitiva de x sin x",
     en=("solucion", r"Primitiva: $x\cdot(-\cos x) - 1\cdot(-\sin x)"))
# elección inversa u = sin x, v' = x
u2, v2 = sp.sin(x), x**2 / 2
resto2 = area(sp.diff(u2, x) * v2, 0, PI / 2)
V.ok(sp.simplify(((u2 * v2).subs(x, PI / 2) - (u2 * v2).subs(x, 0) - resto2) - 1) == 0
     and sp.simplify(sp.diff(u2, x) * v2 - sp.cos(x) * x**2 / 2) == 0,
     "elección inversa u = sin x, v′ = x: ∫ = [x² sin x/2] − ∫ (x²/2) cos x dx, que también da 1 pero con grado mayor")
# con ln x la derivada nunca llega a 0
V.ok(all(sp.diff(sp.log(x), x, n) != 0 for n in range(1, 8)) and sp.diff(sp.log(x), x) == 1 / x,
     "las derivadas sucesivas de ln x (1/x, −1/x², 2/x³, …) no se anulan: no hay tabla")
V.ok("2log x dx" in _csv["B2010-7"]["metodo"],
     "B2010-7 integra 2 ln x entre 1 y e (clave del análisis): la tabla no sirve y se toma u = ln x, v′ = 1")

# =============================================================================================
# 3. Trampa (v = cos x en lugar de −cos x)
# =============================================================================================
err = sp.simplify((x * sp.cos(x)).subs(x, PI / 2) - (x * sp.cos(x)).subs(x, 0) - area(sp.cos(x), 0, PI / 2))
V.ok(err == -1 and sp.diff(sp.cos(x), x) == -sp.sin(x) and sp.diff(sp.cos(x), x) != sp.sin(x),
     "Trampa: con v = cos x se obtiene [x cos x] − ∫ cos x = 0 − 1 = −1; (cos x)′ = −sin x ≠ sin x")
V.ok(sp.solveset(sp.sin(x) >= 0, x, Ipi2) == Ipi2 and I1 >= 0 and err < 0,
     "Trampa, comprobación: el integrando es no negativo en [0, π/2], luego la integral es ≥ 0 y −1 es imposible")

# Lo que te llevas: ya cubierto por los ejemplos; regla 1 (fórmula) y regla 2 (monotonía)
V.ok(sp.integrate(x**2, (x, 0, 1)) <= sp.integrate(x, (x, 0, 1)) and sp.integrate(x**2, (x, 1, 0)) > sp.integrate(x, (x, 1, 0)),
     "regla 2: f ≤ g ⇒ ∫f ≤ ∫g solo si a < b (con a > b se invierte)")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
claves_csv = {c.strip() for r in _csv.values() for c in r["clave"].split(" | ")}
claves_num = set()
for c in claves_csv:
    try:
        claves_num.add(sp.nsimplify(sp.sympify(c.replace("\\dfrac", "\\frac")), rational=True))
    except Exception:
        pass
for c in claves_csv:
    m = re.fullmatch(r"-?\d+(\.\d+)?", c.strip())
    if m:
        claves_num.add(sp.Rational(c.strip()))

# 4.1 Gemela: ∫₀^{π/2} x sin 3x dx = −1/9
fg = x * sp.sin(3 * x)
ug, vg = x, -sp.cos(3 * x) / 3
Ig = area(fg, 0, PI / 2)
V.ok(Ig == sp.Rational(-1, 9) and sp.simplify(sp.diff(vg, x) - sp.sin(3 * x)) == 0,
     "gemela: ∫₀^{π/2} x sin 3x dx = −1/9; v = −cos 3x/3 cumple v′ = sin 3x")
V.ok(sp.simplify(sp.diff(vg, x) - sp.sin(3 * x)) == 0 and sp.diff(ug, x) == 1,
     "gemela: u = x, u′ = 1, v = −cos 3x / 3, v′ = sin 3x",
     en=("respuestas", r"Se toma $u = x$ y $v' = \sin 3x$"))
V.confirmar("respuestas", "I", Ig)
V.ok(sp.simplify(sp.cos(3 * PI / 2)) == 0 and sp.simplify(sp.sin(3 * PI / 2)) == -1,
     "gemela: cos(3π/2) = 0 y sin(3π/2) = −1 (el término evaluado se anula, como en el oficial)")
Fg = -x * sp.cos(3 * x) / 3 + sp.sin(3 * x) / 9
V.confirmar("respuestas", "F", sp.Lambda(x, Fg))
V.ok(derivada_ok(Fg, fg) and Fg.subs(x, 0) == 0 and sp.simplify(Fg.subs(x, PI / 2) + sp.Rational(1, 9)) == 0,
     "gemela: F = −x cos 3x/3 + sin 3x/9 cumple F′ = x sin 3x, F(0) = 0 y F(π/2) = −1/9")
V.ok(sp.simplify(sp.diff(-x * sp.cos(3 * x) / 3 + sp.sin(3 * x) / 9, x) - x * sp.sin(3 * x)) == 0
     and sp.simplify(sp.diff(-sp.cos(3 * x) / 3, x) - sp.sin(3 * x)) == 0,
     "gemela: derivar F da −cos3x/3 + x sin 3x + cos 3x/3 = x sin 3x",
     en=("respuestas", r"Comprobación: $F(x) = -\frac{x\cos 3x}{3} + \frac{\sin 3x}{9}$"))
V.ok(sp.simplify(sp.diff(sp.cos(3 * x) / 3, x) + sp.sin(3 * x)) == 0 and sp.simplify(sp.diff(x * sp.cos(3 * x) / 3 - sp.sin(3 * x) / 9, x) + x * sp.sin(3 * x)) == 0
     and sp.simplify(-Ig - sp.Rational(1, 9)) == 0,
     "gemela, «Si se obtuvo»: con v = cos 3x/3 la primitiva x cos 3x/3 − sin 3x/9 tiene derivada −x sin 3x y da +1/9")
V.ok(sp.solveset(sp.sin(3 * x) > 0, x, sp.Interval.open(0, PI / 3)) == sp.Interval.open(0, PI / 3)
     and sp.solveset(sp.sin(3 * x) < 0, x, sp.Interval.open(PI / 3, PI / 2)) == sp.Interval.open(PI / 3, PI / 2)
     and area(fg, 0, PI / 3) > 0 and area(fg, PI / 3, PI / 2) < 0,
     "gemela: x sin 3x > 0 en (0, π/3) y < 0 en (π/3, π/2): cambia de signo")
V.ok(Ig not in claves_num, "gemela: la respuesta −1/9 no coincide con la clave de ningún oficial")

# 4.2 Variación: ∫₁ᵉ x ln x dx = (e² + 1)/4
fv = x * sp.log(x)
Iv = area(fv, 1, sp.E)
uv_, vv_ = sp.log(x), x**2 / 2
V.ok(sp.simplify(Iv - (sp.E**2 + 1) / 4) == 0 and sp.diff(uv_, x) == 1 / x and sp.diff(vv_, x) == x,
     "variación: ∫₁ᵉ x ln x dx = (e² + 1)/4 con u = ln x, u′ = 1/x, v = x²/2",
     en=("respuestas", r"Se toma $u = \ln x$ y $v' = x$"))
V.ok(sp.simplify(Iv - (sp.E**2 + 1) / 4) == 0 and sp.E**2 > 7 and sp.simplify(sp.log(sp.E)) == 1 and sp.log(1) == 0,
     "variación: ∫₁ᵉ x ln x dx = [x² ln x/2]₁ᵉ − ∫(x/2) dx", en=("respuestas", r"\left[\dfrac{x^2}{2}\ln x\right]_1^e - \int_1^e"))
V.ok(sp.solveset(sp.log(x) <= 1, x, sp.Interval(1, sp.E)) == sp.Interval(1, sp.E)
     and sp.solveset(x * (1 - sp.log(x)) >= 0, x, sp.Interval(1, sp.E)) == sp.Interval(1, sp.E)
     and float(Iv) < float((sp.E**2 - 1) / 2),
     "variación: ln x ≤ 1 ⇒ x ln x ≤ x en [1, e]; (e²+1)/4 ≈ 2.10 ≤ (e² − 1)/2 ≈ 3.19",
     en=("respuestas", r"Comprobación: $\ln x \le 1$ en $[1, e]$"))
V.ok(abs(float(Iv) - 2.10) < 0.005 and abs(float((sp.E**2 - 1) / 2) - 3.19) < 0.005,
     "variación: (e²+1)/4 ≈ 2.10 y (e²−1)/2 ≈ 3.19")
err_v = (sp.E**2 / 2 + (sp.E**2 - 1) / 4)
V.ok(sp.simplify(err_v - (3 * sp.E**2 - 1) / 4) == 0 and float(err_v) > float((sp.E**2 - 1) / 2) and abs(float(err_v) - 5.29) < 0.005,
     "variación, «Si se obtuvo»: sumar en lugar de restar da (3e² − 1)/4 ≈ 5.29 > (e² − 1)/2 ≈ 3.19")
V.ok(Iv not in claves_num, "variación: la respuesta (e² + 1)/4 no coincide con la clave de ningún oficial")

# 4.3 Transferencia: f(x) = x e^{-x} en [0, 2]
ft = x * sp.exp(-x)
V.ok(sp.simplify(sp.diff(ft, x) - (1 - x) * sp.exp(-x)) == 0, "transferencia: f′ = (1 − x) e^{−x}")
V.ok(sp.solveset(sp.diff(ft, x) > 0, x, sp.Interval.Ropen(0, 1)) == sp.Interval.Ropen(0, 1)
     and sp.solveset(sp.diff(ft, x) < 0, x, sp.Interval.Lopen(1, 2)) == sp.Interval.Lopen(1, 2),
     "transferencia: f′ > 0 en [0, 1) y f′ < 0 en (1, 2]", en=("respuestas", r"$f'(x) > 0$ si $0 \le x < 1$"))
V.ok(sp.solve(sp.diff(ft, x), x) == [1] and ft.subs(x, 1) == sp.exp(-1) and ft.subs(x, 0) == 0
     and ft.subs(x, 2) < ft.subs(x, 1),
     "transferencia: único punto crítico x = 1, f(1) = 1/e, f(0) = 0 y f(2) = 2/e² < 1/e: máximo 1/e en x = 1",
     en=("respuestas", r"Máximo en $x = 1$"))
V.ok(sp.solveset(ft >= 0, x, sp.Interval(0, 2)) == sp.Interval(0, 2),
     "transferencia: f ≥ 0 en [0, 2] (x ≥ 0 y e^{−x} > 0): el área es la integral",
     en=("respuestas", r"(2) Como $f \ge 0$ en $[0, 2]$"))
ut, vt = x, -sp.exp(-x)
V.ok(sp.diff(ut, x) == 1 and sp.diff(vt, x) == sp.exp(-x), "transferencia: u = x, u′ = 1, v = −e^{−x}, v′ = e^{−x}",
     en=("respuestas", r"Se toma $u = x$ y $v' = e^{-x}$"))
At = area(ft, 0, 2)
V.confirmar("respuestas", "A", At)
V.ok(sp.simplify(At - (1 - 3 * sp.exp(-2))) == 0 and abs(float(At) - 0.594) < 0.0005,
     "transferencia: ∫₀² x e^{−x} dx = 1 − 3/e² ≈ 0.594")
V.ok(sp.simplify(sp.diff(-x * sp.exp(-x) - sp.exp(-x), x) - ft) == 0,
     "transferencia: la primitiva −x e^{−x} − e^{−x} cumple F′ = x e^{−x} y F(2) − F(0) = 1 − 3/e²")
V.ok(sp.simplify(At) < 2 * ft.subs(x, 1) and abs(float(2 * ft.subs(x, 1)) - 0.736) < 0.0005,
     "transferencia: A ≈ 0.594 ≤ 2f(1) = 2/e ≈ 0.736 (f ≤ f(1) en [0, 2])",
     )
V.ok(sp.solveset(sp.diff(ft, x) >= 0, x, sp.Interval(0, 1)) == sp.Interval(0, 1)
     and sp.solveset(sp.diff(ft, x) <= 0, x, sp.Interval(1, 2)) == sp.Interval(1, 2),
     "transferencia: f ≤ f(1) en [0, 2] (el máximo del apartado (1)), luego ∫₀² f ≤ 2 f(1)",
     en=("respuestas", r"Comprobación: $A \approx 0.594"))
borde_erroneo = 2 * sp.exp(-2)
resto_correcto = sp.integrate(sp.exp(-x), (x, 0, 2))
V.ok(sp.simplify(borde_erroneo - resto_correcto - (3 * sp.exp(-2) - 1)) == 0
     and borde_erroneo - resto_correcto < 0
     and sp.simplify(borde_erroneo + resto_correcto - (1 + sp.exp(-2))) == 0
     and borde_erroneo + resto_correcto > 2 * ft.subs(x, 1),
     "transferencia, «Si se obtuvo»: el signo incorrecto solo en el borde da un resultado negativo; repetirlo supera 2f(1)",
     en=("respuestas:transferencia", r"1 + \frac{1}{e^2} > \frac{2}{e}"))
V.ok(At not in claves_num and sp.exp(-1) not in claves_num, "transferencia: las respuestas no coinciden con la clave de ningún oficial")

# =============================================================================================
# Extensión medida en la vista previa (ESTANDAR §8 y §14).
# Lee el PDF que deja `python scripts/build.py --item <id>` (salida/build/previa_<id>/, clase
# definitiva). Si falta o es anterior a solucion.tex, enunciado.tex o las figuras, la medida queda
# [PENDIENTE] y solo valen las cuentas del código fuente.
# =============================================================================================
def medir_previa(V):
    """Páginas de la Solución (de la Estrategia al final de «Lo que te llevas») y líneas de la
    Estrategia y de la Trampa, medidas con PyMuPDF. None si no hay vista previa al día."""
    carpeta = Path(__file__).resolve().parent
    pdf = carpeta.parents[2] / "salida" / "build" / f"previa_{V.id}" / f"previa_{V.id}.pdf"
    fuentes = [carpeta / "solucion.tex", carpeta / "enunciado.tex", *(carpeta / "figuras").glob("*.tex")]
    if not pdf.exists() or pdf.stat().st_mtime < max(f.stat().st_mtime for f in fuentes if f.exists()):
        print(f"[PENDIENTE] extensión en páginas: falta la vista previa al día (python scripts/build.py --item {V.id})")
        return None
    try:
        import pymupdf as fz
    except ImportError:
        import fitz as fz
    MM = 72 / 25.4
    ARRIBA, ABAJO = 24 * MM, 720 - 18 * MM          # caja de texto de mextestilo.sty (top 24 mm, bottom 18 mm)
    CAJA = ABAJO - ARRIBA
    lineas = []                                      # (página, y0, y1, x0, texto, cuerpo de letra)
    with fz.open(pdf) as doc:
        for np_, pg in enumerate(doc):
            for bl in pg.get_text("dict")["blocks"]:
                for ln in bl.get("lines", []):
                    x0, y0, x1, y1 = ln["bbox"]
                    if ARRIBA - 10 <= y0 and y1 <= ABAJO + 2 and 50 <= x0 <= 460:
                        lineas.append((np_, y0, y1, x0, "".join(s["text"] for s in ln["spans"]).strip(),
                                       max((s["size"] for s in ln["spans"]), default=0)))

    def primera(texto, desde=(-1, 0)):
        return next((l for l in lineas if l[4] == texto and (l[0], l[1]) > desde), None)

    est = primera("Estrategia")
    sol = primera("Solución", (est[0], est[1]))
    tra = next(l for l in lineas if l[4].endswith("Trampa") and (l[0], l[1]) > (sol[0], sol[1]))
    lqt = primera("Lo que te llevas", (tra[0], tra[1]))
    pra = primera("Práctica", (lqt[0], lqt[1]))
    fin = max(l[2] for l in lineas if l[0] == lqt[0] and l[1] > lqt[1] and (pra is None or pra[0] != lqt[0] or l[1] < pra[1]))
    inicio = est[1] - 4                                # el filete superior de la banda
    paginas = (fin - inicio) / CAJA if est[0] == lqt[0] else \
        (ABAJO - inicio) / CAJA + (lqt[0] - est[0] - 1) + (fin - ARRIBA) / CAJA

    def renglones(desde, hasta, xmax, cuerpo_min=0):
        # cuerpo_min excluye el pie de la figura lateral (8.5 pt, bajo la banda), que no es texto del bloque
        ys = sorted(l[2] for l in lineas if (desde[0], desde[1] - 2) <= (l[0], l[1]) < (hasta[0], hasta[1] - 2) and l[3] < xmax
                    and l[5] >= cuerpo_min)
        return sum(1 for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 4)

    return {"paginas": round(paginas, 2),
            "estrategia": renglones(est, sol, 320, 9.5), # la figura lateral empieza en x > 320; su pie va en 8.5 pt
            "trampa": renglones((tra[0], tra[2]), lqt, 460)}


_m = medir_previa(V)
if _m:
    # Fila del nivel 2 (§8): Estrategia 4–6 líneas, Trampa 4–7 líneas, Solución 1.5–2 pp. La Discusión lleva la
    # comparación con cotas paso a paso (§12.3), así que la Solución puede pasar de 2 pp. hasta 2.3 (justificado en meta.json).
    V.ok(4 <= _m["estrategia"] <= 7, f"extensión del nivel 2 (vista previa): Estrategia de {_m['estrategia']} líneas (4–6, hasta 7 con la figura lateral)")
    V.ok(4 <= _m["trampa"] <= 7, f"extensión del nivel 2 (vista previa): Trampa de {_m['trampa']} líneas (4–7)")
    V.ok(1.5 <= _m["paginas"] <= 2.3, f"extensión del nivel 2 (vista previa): Solución de {_m['paginas']} páginas (1.5–2; hasta 2.3 justificado en meta.json)")

# Prácticas adicionales (combinada e inversa): evaluación exacta y ecuaciones para los parámetros.
xd, kd, ae = sp.symbols("xd kd ae", real=True)
fd = xd * sp.exp(xd)
Fd = (xd - 1) * sp.exp(xd)
V.ok(sp.simplify(sp.diff(Fd, xd) - fd) == 0 and sp.simplify(sp.diff(xd * sp.exp(xd) - sp.exp(xd), xd) - fd) == 0,
     "combinada: la derivada de la primitiva (x − 1)eˣ es el integrando xeˣ",
     en=("respuestas:combinada", r"\int xe^x"))
I0d = sp.integrate(fd, (xd, 0, sp.log(2)))
V.confirmar("respuestas:combinada", "A", I0d)
V.ok(I0d == 2 * sp.log(2) - 1
     and Fd.subs(xd, sp.log(2)) - Fd.subs(xd, 0) == I0d
     and sp.exp(sp.log(2)) == 2 and not clave_de_algun_oficial(I0d),
     "combinada (1): A = valor con k = 0 = 2 ln 2 − 1, por los extremos, distinto de las claves",
     en=("respuestas:combinada", r"Con $A$ el valor de la integral"))
Ikd = sp.integrate(xd * sp.exp(xd + kd), (xd, 0, sp.log(2)))
Imkd = sp.integrate(xd * sp.exp(xd - kd), (xd, 0, sp.log(2)))
V.ok(sp.simplify(Ikd - sp.exp(kd) * I0d) == 0,
     "combinada (2): el factor exponencial dependiente del parámetro sale de la integral, I(k) = eᵏA",
     en=("respuestas:combinada", r"I(k) = e^k A"))
V.ok(sp.simplify(Ikd + Imkd - (sp.exp(kd) + sp.exp(-kd)) * I0d) == 0,
     "combinada (2): I(k) + I(−k) = (eᵏ + e⁻ᵏ)A",
     en=("respuestas:combinada", r"I(k) + I(-k) = "))
V.ok(I0d > 0 and sp.simplify((Ikd + Imkd - sp.Rational(17, 4) * I0d) / I0d - (sp.exp(kd) + sp.exp(-kd) - sp.Rational(17, 4))) == 0
     and all((x_ * sp.exp(x_)) > 0 for x_ in (sp.Rational(1, 10), sp.Rational(1, 2), sp.log(2))),
     "combinada (2): A > 0 (integrando positivo) y la condición equivale a eᵏ + e⁻ᵏ = 17/4",
     en=("respuestas:combinada", r"Como $xe^x > 0$"))
td = sp.Symbol("td", positive=True)
V.ok(sp.simplify((td + 1 / td - sp.Rational(17, 4)) * 4 * td - (4 * td**2 - 17 * td + 4)) == 0,
     "combinada (2): con t = eᵏ, t + 1/t = 17/4 equivale a 4t² − 17t + 4 = 0 (multiplicar por 4t ≠ 0)",
     en=("respuestas:combinada", r"t + \dfrac{1}{t} = \dfrac{17}{4}"))
V.ok(sp.expand((4 * td - 1) * (td - 4) - (4 * td**2 - 17 * td + 4)) == 0
     and sorted(sp.solve(4 * td**2 - 17 * td + 4, td)) == [sp.Rational(1, 4), 4]
     and all(r_ > 0 for r_ in sp.solve(4 * td**2 - 17 * td + 4, td)),
     "combinada (2): 4t² − 17t + 4 = (4t − 1)(t − 4), con raíces 1/4 y 4, ambas positivas",
     en=("respuestas:combinada", r"(4t - 1)(t - 4) = 0"))
solkd = sorted(sp.solve(sp.exp(kd) + sp.exp(-kd) - sp.Rational(17, 4), kd), key=sp.N)
V.ok([sp.expand_log(s_, force=True) for s_ in solkd] == [-2 * sp.log(2), 2 * sp.log(2)] and sp.expand_log(sp.log(4), force=True) == 2 * sp.log(2)
     and all(sp.simplify(Ikd.subs(kd, s_) + Imkd.subs(kd, s_) - sp.Rational(17, 4) * I0d) == 0 for s_ in solkd)
     and sp.diff(sp.exp(kd), kd).is_positive and not any(clave_de_algun_oficial(s_) for s_ in solkd),
     "combinada (2): las dos soluciones k = ±2 ln 2, comprobadas por sustitución; las raíces t dan k por inyectividad de la exponencial",
     en=("respuestas:combinada", r"e^k = 4 \iff"))
V.ok(sp.simplify(sp.exp(2 * sp.log(2)) + sp.exp(-2 * sp.log(2)) - sp.Rational(17, 4)) == 0
     and sp.exp(2 * sp.log(2)) == 4,
     "combinada: comprobación e^(2 ln 2) + e^(−2 ln 2) = 4 + 1/4 = 17/4",
     en=("respuestas:combinada", r"Comprobación: \M{e^{2\ln 2}"))
V.ok(sp.simplify(Ikd.subs(kd, -2 * sp.log(2)) + Imkd.subs(kd, -2 * sp.log(2)) - sp.Rational(17, 4) * I0d) == 0
     and sp.simplify(Ikd.subs(kd, -2 * sp.log(2)) - I0d / 4) == 0,
     "combinada, «Si se obtuvo solo k = 2 ln 2»: k = −2 ln 2 también cumple la condición (I(−2 ln 2) = A/4)")
Ie = sp.integrate((xd + ae) * sp.sin(xd), (xd, 0, sp.pi))
I1e = sp.integrate(xd * sp.sin(xd), (xd, 0, sp.pi))
I2e = sp.integrate(sp.sin(xd), (xd, 0, sp.pi))
V.ok(sp.expand(Ie - (I1e + ae * I2e)) == 0,
     "inversa: linealidad de la integral",
     en=("respuestas:inversa", r"\int_0^\pi (x+a)\sin"))
V.ok(I1e == sp.pi and sp.expand(sp.diff(-xd * sp.cos(xd) + sp.sin(xd), xd)) == xd * sp.sin(xd),
     "inversa: primera integral con su primitiva por partes",
     en=("respuestas:inversa", r"\bigl[-x\cos"))
V.ok(I2e == 2 and sp.diff(-sp.cos(xd), xd) == sp.sin(xd),
     "inversa: integral del seno entre 0 y pi",
     en=("respuestas:inversa", r"\bigl[-\cos"))
sole, = sp.solve(Ie - 7 * sp.pi / 4, ae)
V.ok(sole == 3 * sp.pi / 8 and Ie.subs(ae, sole) == 7 * sp.pi / 4
     and sp.diff(Ie, ae) == 2 and not clave_de_algun_oficial(sole),
     "inversa: parámetro único, comprobado por sustitución y distinto de las claves",
     en=("respuestas:inversa", r"\pi + 2a ="))

V.fin()
