"""Verificación de R8 · MEXT 2022 · Sección 1 · Pregunta 2 (R2022-1-2), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave), con sin b obtenido de la identidad sin(π/2 − 2a) = 1 − 2 sin² a probada para todo a real;
  2. el par (a, b): las condiciones a, b > 0 y b > a equivalen a 0 < a < π/6, donde el seno es estrictamente
     creciente con imagen (0, 1/2), y eso da un único a (a = arcsin(1/4)); las demás soluciones positivas de
     sin a = 1/4 quedan fuera;
  3. la Discusión (generalización con sus casos y el caso frontera s = 1/2, citas a otros problemas contra su
     enunciado, su solución y su clave oficial, método general), la Trampa y «Lo que te llevas», con un
     contraejemplo de cada hipótesis;
  4. la práctica gemela: misma estructura (b complementario de 2a, 0 < sin a < 1/2), respuesta única y
     limpia, su solución y V.clave_ajena con los \\Valor impresos en respuestas.tex.
Todo se decide con valores exactos y análisis por intervalos, sin resolver ecuaciones trigonométricas.

Uso:  python contenido/reconstrucciones/R2022-1-2/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
from sympy.calculus.util import function_range  # noqa: E402

V = Item(__file__)
a, b, th, xs = V.simbolos("a b th xs")
pi = sp.pi
RAIZ = Path(__file__).resolve().parents[3]
OFICIALES = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
Iv = sp.Interval


def leer(nombre):
    return (Path(__file__).parent / f"{nombre}.tex").read_text(encoding="utf-8")


def datos_de(tex):
    """Datos de un enunciado de la forma «If sin a = \\frac{m}{n} and p a + q b = π»: (sin a, relación).
    Vale para la columna «enunciado» del CSV (fórmulas en \\( \\)) y para el texto en inglés de un .tex
    (EnunciadoOriginal o VozExamen, fórmulas en $ $)."""
    bloque = re.search(r"\\begin\{(EnunciadoOriginal|VozExamen)\}(.*?)\\end\{\1\}", tex, re.S)
    if bloque:
        tex = bloque.group(2)
    m_sin = re.findall(r"\\sin a = \\frac\{(\d+)\}\{(\d+)\}", tex)
    m_rel = re.findall(r"(\d+)a \+ (\d+)b = \\pi", tex)
    assert len(m_sin) == 1 and len(m_rel) == 1, "enunciado sin los datos esperados"
    (num, den), (p, q) = m_sin[0], m_rel[0]
    return sp.Rational(int(num), int(den)), sp.Eq(int(p) * a + int(q) * b, pi)


def nulo(expr):
    """Identidad trigonométrica: se desarrolla, se pasa todo a sin y cos de a y se usa sin² = 1 − cos²."""
    e = sp.expand(sp.expand_trig(sp.expand(expr)))
    e = sp.expand(e.subs(sp.sin(a)**2, 1 - sp.cos(a)**2))
    return sp.simplify(e) == 0


def despejar_b(rel):
    """b despejado de una relación lineal en a y b (sp.solve sobre una ecuación lineal)."""
    sol = sp.solve(rel, b)
    return sol[0] if len(sol) == 1 else None


def intervalo_a(bexpr):
    """Conjunto de los a reales con a > 0, b > 0 y b > a, siendo b = bexpr (lineal en a)."""
    c = [sp.solve_univariate_inequality(r, a, relational=False)
         for r in (a > 0, bexpr > 0, bexpr > a)]
    return c[0].intersect(c[1]).intersect(c[2]), c[1], c[2]


def seno_creciente_en(lo, hi):
    """sin es estrictamente creciente en [lo, hi): lo decide SymPy con el signo de la derivada en el intervalo."""
    return sp.is_strictly_increasing(sp.sin(xs), Iv.Ropen(lo, hi), xs) is True


def imagen_seno(lo, hi):
    """Conjunto de valores de sin en el intervalo abierto (lo, hi)."""
    return function_range(sp.sin(xs), xs, Iv.open(lo, hi))


def par_unico(sv):
    """Para sin a = sv: (a, b) en (0, π/6) si existe, comprobando que es el único a positivo admisible.
    Las soluciones reales de sin a = sv (0 < sv < 1) son α + 2kπ y π − α + 2kπ con α = arcsin(sv) ∈ (0, π/2);
    la menor positiva distinta de α es π − α > π/2 > π/6, así que como mucho α cae en el intervalo."""
    al = sp.asin(sv)
    otras = [pi - al, al + 2 * pi, pi - al + 2 * pi]
    dentro = sp.Interval.open(0, pi / 6)
    return al, (al in dentro and sp.sin(al) == sv and all(o not in dentro and o > 0 for o in otras)
                and (pi - al - pi / 2).is_positive)


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
# Los datos se leen de la columna «enunciado» del CSV, el texto que se imprime; V.fin() comprueba que
# enunciado.tex lo reproduce palabra por palabra y fórmula por fórmula.
dato_sin, rel = datos_de(V.fila["enunciado"])
V.ok(dato_sin == sp.Rational(1, 4) and rel == sp.Eq(4 * a + 2 * b, pi),
     "datos del enunciado: sin a = 1/4 y 4a + 2b = π")
bA = despejar_b(rel)
V.ok(bA is not None and sp.expand(bA - (pi / 2 - 2 * a)) == 0,
     "4a + 2b = π ⇔ b = π/2 − 2a (ecuación lineal en b, solución única)",
     en=("solucion", "4a + 2b = \\pi \\iff b = \\dfrac{\\pi}{2} - 2a"))
V.ok(sp.sin(pi / 2 - th) == sp.cos(th) and nulo(sp.sin(bA) - sp.cos(2 * a))
     and nulo(sp.cos(2 * a) - (1 - 2 * sp.sin(a)**2)),
     "para todo a real: sin(π/2 − θ) = cos θ con θ = 2a, y cos 2a = 1 − 2 sin² a",
     en=("solucion", "con $\\theta = 2a$"))
sinb = (1 - 2 * sp.sin(a)**2).subs(sp.sin(a), dato_sin)
V.ok(sinb == sp.Rational(7, 8) and dato_sin**2 == sp.Rational(1, 16),
     "sin b = 1 − 2 · (1/4)² = 1 − 1/8 = 7/8, solo con sin² a = 1/16")

# El par (a, b)
I_ab, I_b0, I_ba = intervalo_a(bA)
V.ok(I_b0 == Iv.open(-sp.oo, pi / 4) and I_ba == Iv.open(-sp.oo, pi / 6) and I_ab == Iv.open(0, pi / 6)
     and pi / 6 < pi / 4,
     "b > 0 ⇔ a < π/4; b > a ⇔ a < π/6; con a > 0, las tres condiciones equivalen a 0 < a < π/6",
     en=("solucion", "Junto con $a > 0$, las condiciones equivalen"))
V.ok(seno_creciente_en(0, pi / 6) and imagen_seno(0, pi / 6) == Iv.open(0, sp.Rational(1, 2))
     and dato_sin in imagen_seno(0, pi / 6),
     "en (0, π/6) el seno crece estrictamente y toma los valores de (0, 1/2), y 0 < 1/4 < 1/2: "
     "un único a cumple sin a = 1/4",
     en=("solucion", "crece estrictamente de $0$ a $\\frac{1}{2}$, y $0 < \\frac{1}{4}"))
aA, unico = par_unico(dato_sin)
V.ok(unico, "a = arcsin(1/4) ∈ (0, π/6) y las demás soluciones positivas de sin a = 1/4 (π − a, a + 2π, …) "
     "quedan fuera del intervalo")
V.confirmar("solucion", "a", aA)
V.confirmar("solucion", "b", bA.subs(a, aA))
bAv = bA.subs(a, aA)
V.ok(abs(sp.N(aA) - 0.2527) < 5e-5 and abs(sp.N(bAv) - 1.0654) < 5e-5 and 0 < aA < bAv
     and sp.simplify(sp.sin(bAv) - sinb) == 0,
     "a ≈ 0.2527, b = π/2 − 2a ≈ 1.0654, 0 < a < b y sin b = 7/8 con ese par",
     en=("solucion", "a = \\arcsin\\frac{1}{4} \\approx 0.2527"))
V.clave([sinb])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: sin a = s
sv = sp.Symbol("sv", real=True)
V.ok(nulo(sp.sin(bA) - (1 - 2 * sp.sin(a)**2)) and (1 - 2 * sp.sin(a)**2).subs(sp.sin(a), sv) == 1 - 2 * sv**2,
     "generalización: con sin a = s, sin b = 1 − 2s² para todo a real con 4a + 2b = π")
img_ok = seno_creciente_en(0, pi / 6) and imagen_seno(0, pi / 6) == Iv.open(0, sp.Rational(1, 2))
casos = [sp.Rational(1, 4), sp.Rational(1, 3), sp.Rational(2, 5), sp.Rational(49, 100)]
V.ok(img_ok and all(par_unico(c)[1] for c in casos),
     "generalización, 0 < s < 1/2: el seno es continuo y estrictamente creciente en (0, π/6) con valores de 0 a 1/2, "
     "así que hay un único a; ejemplos s = 1/4, 1/3, 2/5, 49/100",
     en=("solucion", "existe un único par $(a, b)$"))
fuera = [sp.Rational(1, 2), sp.Rational(3, 4), 1, 0, sp.Rational(-1, 4)]
V.ok(img_ok and all(c not in imagen_seno(0, pi / 6) for c in fuera)
     and all(par_unico(c)[0] not in Iv.open(0, pi / 6) for c in fuera)
     and all(sp.sin(pi - par_unico(c)[0]) == c and (pi - par_unico(c)[0]) not in Iv.open(0, pi / 6)
             for c in fuera),
     "generalización, s ≥ 1/2 o s ≤ 0: en (0, π/6) es 0 < sin a < 1/2, así que ningún a cumple las condiciones "
     "(ejemplos s = 1/2, 3/4, 1, 0, −1/4: ni arcsin s ni π − arcsin s caen en (0, π/6))",
     en=("solucion", "ningún par cumple las condiciones"))
b_mitad = bA.subs(a, pi / 6)
V.ok(sp.sin(pi / 6) == sp.Rational(1, 2) and b_mitad == pi / 6 and not (b_mitad > pi / 6),
     "caso frontera s = 1/2: a = π/6 da b = π/2 − π/3 = π/6 = a, y falla b > a",
     en=("solucion", "el ángulo $a = \\frac{\\pi}{6}$ da"))

# 2.2 La matemática detrás
V.ok(sp.expand(sp.sin(pi / 2) * sp.cos(th) - sp.cos(pi / 2) * sp.sin(th) - sp.cos(th)) == 0
     and sp.sin(pi / 2) == 1 and sp.cos(pi / 2) == 0,
     "sin(π/2 − θ) = sin(π/2) cos θ − cos(π/2) sin θ = cos θ")
V.ok(nulo(sp.cos(2 * a) - (sp.cos(a)**2 - sp.sin(a)**2)) and nulo(sp.cos(2 * a) - (2 * sp.cos(a)**2 - 1)),
     "las tres formas de cos 2a coinciden: cos² a − sin² a = 2cos² a − 1 = 1 − 2 sin² a")
V.ok(sp.sin(pi - a) == sp.sin(a) and sp.cos(2 * (pi - a)) == sp.cos(2 * a)
     and sp.simplify(sp.sin(2 * (pi - a)) + sp.sin(2 * a)) == 0,
     "a y π − a tienen el mismo seno y el mismo cos 2a; sin 2a cambia de signo")
o12 = OFICIALES["B2012-1-4"]
sol12 = (RAIZ / "contenido" / "oficiales" / "B2012-1-4" / "solucion.tex").read_text(encoding="utf-8")
V.ok("\\cos 2x + 3\\cos x - 1 = 0" in o12["enunciado"] and "\\cos 2x = 2\\cos^2 x - 1" in sol12
     and "dfrac{\\pi}{3}" in o12["clave"],
     "cita B2012-1-4: la ecuación trae cos 2x y cos x, y su solución usa la forma cos 2x = 2cos² x − 1 "
     "(clave oficial π/3)")
o15 = OFICIALES["B2015-1-2"]
V.ok("\\cos \\theta =" in o15["enunciado"] and "\\sin \\theta =" in o15["enunciado"]
     and "2\\theta =" in o15["enunciado"] and o15["clave"].strip() == "\\dfrac{15}{4}",
     "cita B2015-1-2: se dan el coseno y el seno de un ángulo y se pide su doble "
     "(clave oficial 15/4, en unidades de π)")

# 2.3 Método general (contexto: el par de la Solución)
cosA = sp.sqrt(1 - dato_sin**2)
V.ok(sp.cos(aA).is_positive and sp.simplify(sp.cos(aA) - cosA) == 0 and cosA == sp.sqrt(15) / 4,
     "método general: 0 < a < π/6 da cos a > 0, y cos a = √(1 − 1/16) = √15/4",
     en=("solucion", "Como $0 < a < \\frac{\\pi}{6}$, $\\cos a > 0$"))
cos2a = sp.cos(aA)**2 - sp.sin(aA)**2
sin2a = 2 * sp.sin(aA) * sp.cos(aA)
V.ok(sp.simplify(cos2a - sp.Rational(7, 8)) == 0 and sp.simplify(sin2a - sp.sqrt(15) / 8) == 0,
     "método general: cos 2a = 15/16 − 1/16 = 7/8 y sin 2a = 2 · (1/4)(√15/4) = √15/8")
V.ok(sp.simplify(sp.cos(bAv) - sp.sqrt(15) / 8) == 0 and nulo(sp.cos(bA) - sp.sin(2 * a)),
     "método general: cos b = sin 2a = √15/8 (identidad para todo a; valor con el a de la Solución)",
     en=("solucion", "\\cos b}{= \\cos\\dfrac{\\pi}{2}\\cos 2a"))
cos_otra = sp.cos(bA.subs(a, pi - aA))
V.ok(sp.simplify(sp.sin(bA.subs(a, pi - aA)) - sp.Rational(7, 8)) == 0
     and sp.simplify(cos_otra + sp.sqrt(15) / 8) == 0,
     "el signo de cos a cambia el resultado de cos b: con π − a (mismo seno, cos negativo) sin b sigue siendo 7/8 "
     "y cos b pasa a −√15/8")

# =============================================================================================
# 3. Trampa
# =============================================================================================
V.ok(sp.simplify(sin2a - sp.sqrt(15) / 8) == 0 and sp.sqrt(15) / 8 != sp.Rational(7, 8)
     and sp.simplify(sp.sin(pi - th) - sp.sin(th)) == 0,
     "Trampa: el valor erróneo √15/8 es sin 2a (= cos b) y sale de sin(π − θ) = sin θ, la del suplementario")
I_b = sp.imageset(sp.Lambda(a, bA), Iv.open(0, pi / 6))
V.ok(I_b == Iv.open(pi / 6, pi / 2) and imagen_seno(pi / 6, pi / 2) == Iv.open(sp.Rational(1, 2), 1)
     and sinb in imagen_seno(pi / 6, pi / 2) and abs(sp.N(sp.sqrt(15) / 8) - 0.48) < 0.005
     and sp.sqrt(15) / 8 not in imagen_seno(pi / 6, pi / 2),
     "Trampa, comprobación: con 0 < a < π/6, b ∈ (π/6, π/2) y 1/2 < sin b < 1; 7/8 cae dentro y √15/8 ≈ 0.48, no")

# =============================================================================================
# 4. Lo que te llevas
# =============================================================================================
V.ok(nulo(sp.sin(bA) - sp.cos(2 * a)) and nulo(sp.cos(bA) - sp.sin(2 * a)),
     "regla 1: si b = π/2 − 2a, sin b = cos 2a y cos b = sin 2a para todo a real")
V.ok(sp.sin(aA) == sp.sin(pi - aA) and sp.simplify(sp.sin(2 * aA) + sp.sin(2 * (pi - aA))) == 0
     and sp.sin(2 * aA) != 0 and sp.cos(2 * aA) == sp.cos(2 * (pi - aA)),
     "regla 2, contraejemplo de «sin 2a solo con sin a»: a = arcsin(1/4) y π − a tienen sin a = 1/4 y sin 2a = ±√15/8 "
     "(opuestos, no nulos), mientras cos 2a es el mismo")

# =============================================================================================
# 5. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
gem_sin, rel_g = datos_de(leer("practica"))
bG = despejar_b(rel_g)
sinbG = (1 - 2 * sp.sin(a)**2).subs(sp.sin(a), gem_sin)
V.ok(nulo(sp.sin(bG) - (1 - 2 * sp.sin(a)**2)) and sinbG == sp.Rational(7, 9),
     "gemela: b = π/2 − 2a, sin b = cos 2a = 1 − 2 · (1/3)² = 7/9",
     en=("respuestas", "= 1 - 2\\sin^2 a = 1 - 2 \\cdot \\dfrac{1}{9}"))
V.ok(sp.expand(bG - (pi / 2 - 2 * a)) == 0, "gemela: 4a + 2b = π ⇔ b = π/2 − 2a",
     en=("respuestas", "4a + 2b = \\pi \\iff b = \\dfrac{\\pi}{2} - 2a"))
I_g, I_g0, I_ga = intervalo_a(bG)
V.ok(I_g0 == Iv.open(-sp.oo, pi / 4) and I_ga == Iv.open(-sp.oo, pi / 6) and I_g == Iv.open(0, pi / 6),
     "gemela: b > 0 ⇔ a < π/4 y b > a ⇔ a < π/6", en=("respuestas", "$b > 0 \\iff a < \\frac{\\pi}{4}$"))
aG, unicoG = par_unico(gem_sin)
V.ok(unicoG and 0 < gem_sin < sp.Rational(1, 2) and seno_creciente_en(0, pi / 6),
     "gemela: 0 < 1/3 < 1/2, y a = arcsin(1/3) es el único a de (0, π/6) con sin a = 1/3 (se conserva la propiedad)",
     en=("respuestas", "$0 < \\frac{1}{3} < \\frac{1}{2}$"))
V.confirmar("respuestas", "a", aG)
V.confirmar("respuestas", "b", bG.subs(a, aG))
bGv = bG.subs(a, aG)
V.ok(abs(sp.N(aG) - 0.3398) < 5e-5 and abs(sp.N(bGv) - 0.8911) < 5e-5 and 0 < aG < bGv
     and sp.simplify(sp.sin(bGv) - sinbG) == 0,
     "gemela: a ≈ 0.3398, b ≈ 0.8911, 0 < a < b y sin b = 7/9", en=("respuestas", "\\approx 0.3398"))
V.ok(sinbG.is_Rational and sinbG.q < 10 and sinbG != sinb and rel_g == rel,
     "gemela: misma relación 4a + 2b = π; respuesta racional limpia 7/9, distinta de la del problema")
cosG = sp.sqrt(1 - gem_sin**2)
V.ok(cosG == 2 * sp.sqrt(2) / 3 and sp.simplify(2 * gem_sin * cosG - 4 * sp.sqrt(2) / 9) == 0
     and sp.simplify(sp.cos(bGv) - 4 * sp.sqrt(2) / 9) == 0 and 4 * sp.sqrt(2) / 9 != sinbG,
     "gemela, «Si se obtuvo 4√2/9»: es sin 2a = 2 · (1/3)(2√2/3) = cos b, no sin b")
V.clave_ajena([sinbG])

V.fin()
