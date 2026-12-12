"""Verificación de R2 · MEXT 2021 · Sección 1 · Pregunta 3 (R2021-1-3), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave), con el conjunto solución calculado de la inecuación dada (ceros exactos de la diferencia,
     obtenidos sin síntesis, y signo en cada tramo, contrastado con una malla de 4000 puntos), no supuesto;
  2. las comprobaciones de los renglones que la máquina no resuelve sola (equivalencias, arcos, cortes);
  3. la Discusión (generalización con sus casos y sus contraejemplos, producto escalar, método general),
     la Trampa, las reglas de «Lo que te llevas» con sus hipótesis y las citas a otros problemas;
  4. la práctica gemela: misma estructura (una sola onda de ángulo notable, dos intervalos que terminan en
     0 y 2π), respuesta única y limpia, su solución y V.clave_ajena con los \\Valor de respuestas.tex;
  5. las coordenadas de la figura.

Uso:  python contenido/reconstrucciones/R2021-1-3/verificar.py      (código de salida 0 = verde)
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
x, u, k, a, b = V.simbolos("x u k a b")
PI = sp.pi
S3 = sp.sqrt(3)
DOM = sp.Interval.open(0, 2 * PI)
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
AQUI = Path(__file__).resolve().parent


def union(*ivs):
    return sp.Union(*[sp.Interval.open(p, q) for p, q in ivs])


def en_union(valor, ivs, tol=1e-9):
    """¿valor (float) está en la unión de intervalos abiertos (p, q) de extremos float?"""
    return any(p + tol < valor < q - tol for p, q in ivs)


def malla(n=4000):
    """Puntos de (0, 2π) que no coinciden con ningún corte habitual."""
    return [(j + 0.37) * 2 * math.pi / n for j in range(n)]


XS = malla()


def positivo_en(expr, var, ceros, a0, b0, puntos=None):
    """Conjunto {var ∈ (a0, b0) : expr > 0}, calculado sin solveset: cada cero dado se comprueba exacto
    (expr = 0) y el signo se toma en el punto medio de cada tramo; el resultado se contrasta con una malla
    de 4000 puntos del mismo intervalo, que descubriría un cero que faltara."""
    zs = sorted(set(ceros), key=lambda z: float(z))
    assert all(a0 < z < b0 and abs(complex(sp.N(expr.subs(var, z), 40))) < 1e-30 for z in zs), "cero no válido"
    cortes = [a0] + zs + [b0]
    ivs = [sp.Interval.open(p, q) for p, q in zip(cortes, cortes[1:])
           if sp.N(expr.subs(var, (p + q) / 2), 40) > 0]
    res = sp.Union(*ivs) if ivs else sp.S.EmptySet
    # Malla en coma flotante: la expresión se evalúa con lambdify y la pertenencia se mira con los extremos
    # exactos pasados a float; un punto a menos de 1e-9 de un cero se salta (ahí el signo no es fiable).
    fun = sp.lambdify(var, expr, "math")
    ivf = [(float(iv.inf), float(iv.sup)) for iv in ivs]
    lo, hi = float(a0), float(b0)
    for j in range(4000):
        t = lo + (j + 0.37) * (hi - lo) / 4000
        val = fun(t)
        if abs(val) < 1e-9:
            continue
        assert (val > 0) == en_union(t, ivf, 0), f"la malla contradice el conjunto en {t}"
    return res


def ceros_cos(shift, valor, var, a0, b0):
    """Ceros de cos(var + shift) = valor en (a0, b0), con solveset sobre la igualdad."""
    return list(sp.solveset(sp.Eq(sp.cos(var + shift), valor), var, sp.Interval.open(a0, b0)))


def ceros_lineal(p, q, kk, dom=DOM):
    """Ceros de p cos x + q sin x − kk en el intervalo abierto dom (por omisión (0, 2π)), con q ≠ 0, sin síntesis
    armónica: con c = cos x, sin x = (kk − p c)/q; al elevar al cuadrado, q²(1 − c²) = (kk − p c)², un polinomio en c.
    Cada raíz real con |c| ≤ 1 da candidatos cos x = c en dom, y solo se quedan los que cumplen la igualdad sin elevar."""
    cs = sp.Symbol("cs", real=True)
    raices = sp.solve(sp.Eq(q**2 * (1 - cs**2), (kk - p * cs)**2), cs)
    cands = {t for cv in raices if abs(cv) <= 1 for t in sp.solveset(sp.Eq(sp.cos(x), cv), x, dom)}
    return sorted((t for t in cands if sp.simplify(q * sp.sin(t) - (kk - p * sp.cos(t))) == 0), key=float)


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
f = S3 * sp.cos(x) - sp.sin(x)
V.ok(sp.simplify(sp.expand_trig(f - 2 * sp.cos(x + PI / 6))) == 0
     and sp.sqrt((S3)**2 + (-1)**2) == 2 and sp.cos(PI / 6) == S3 / 2 and sp.sin(PI / 6) == sp.Rational(1, 2)
     and sp.expand(2 * (S3 / 2 * sp.cos(x) - sp.Rational(1, 2) * sp.sin(x)) - f) == 0
     and sp.expand_trig(2 * (sp.cos(x) * sp.cos(PI / 6) - sp.sin(x) * sp.sin(PI / 6)) - 2 * sp.cos(x + PI / 6)) == 0,
     "√3 cos x − sin x = 2(√3/2 cos x − 1/2 sin x) = 2(cos x cos π/6 − sin x sin π/6) = 2 cos(x + π/6)",
     en=[("solucion", r"factor común $\sqrt{(\sqrt{3})^2 + (-1)^2} = 2$"),
         ("solucion", r"$\cos\frac{\pi}{6} = \frac{\sqrt{3}}{2}$, $\sin\frac{\pi}{6} = \frac{1}{2}$")])
sol = union((0, PI / 6), (3 * PI / 2, 2 * PI))
# Ceros de la desigualdad original, calculados desde el enunciado sin la síntesis: √3 cos x − 1 − sin x = 0 es
# √3 cos x − sin x = 1 (elevar al cuadrado y descartar los ajenos); cada uno se comprueba exacto en positivo_en.
orig = S3 * sp.cos(x) - 1 - sp.sin(x)
# Pasar términos de miembro: la diferencia «primer miembro − segundo miembro» de las dos desigualdades es la misma
# expresión, de modo que las dos tienen el mismo conjunto solución sin calcularlo dos veces.
V.ok(sp.expand((S3 * sp.cos(x) - 1 - sp.sin(x)) - (f - 1)) == 0,
     "√3 cos x − 1 > sin x ⇔ √3 cos x − sin x > 1: las diferencias (√3 cos x − 1) − sin x y (√3 cos x − sin x) − 1 son "
     "idénticas",
     en=("solucion", r"\sqrt{3}\cos x - 1 > \sin x \iff \sqrt{3}\cos x - \sin x > 1"))
cero_orig = ceros_lineal(S3, -1, 1)
original = positivo_en(orig, x, cero_orig, 0, 2 * PI)
sintetizada = positivo_en(2 * sp.cos(x + PI / 6) - 1, x, ceros_cos(PI / 6, sp.Rational(1, 2), x, 0, 2 * PI), 0, 2 * PI)
dividida = positivo_en(sp.cos(x + PI / 6) - sp.Rational(1, 2), x, ceros_cos(PI / 6, sp.Rational(1, 2), x, 0, 2 * PI), 0, 2 * PI)
V.ok(original == sintetizada == dividida == sol,
     "la desigualdad original (ceros por elevación al cuadrado, sin síntesis), 2cos(x + π/6) > 1 y cos(x + π/6) > 1/2 "
     "(ceros de cos(x + π/6) = 1/2) dan, calculadas por separado, el mismo conjunto en (0, 2π): (0, π/6) ∪ (3π/2, 2π); "
     "sus ceros son π/6 y 3π/2",
     en=("solucion", r"2\cos\left(x + \dfrac{\pi}{6}\right) > 1 \iff \cos\left(x + \dfrac{\pi}{6}\right) > \dfrac{1}{2}"))
# u = x + π/6
U_img = sp.imageset(sp.Lambda(x, x + PI / 6), DOM)
V.ok(U_img == sp.Interval.open(PI / 6, 13 * PI / 6) and U_img.measure == 2 * PI
     and U_img.left_open and U_img.right_open,
     "0 < x < 2π ⇔ π/6 < u < 13π/6, un intervalo de longitud 2π (una vuelta con extremos huecos)",
     en=("solucion", r"0 < x < 2\pi \iff \dfrac{\pi}{6} < u < \dfrac{13\pi}{6}"))
# cos u > 1/2: arcos (−π/3 + 2nπ, π/3 + 2nπ)
w = sp.Symbol("w", real=True)
base = positivo_en(sp.cos(w) - sp.Rational(1, 2), w, ceros_cos(0, sp.Rational(1, 2), w, -PI, PI), -PI, PI)
arco_sig = positivo_en(sp.cos(w) - sp.Rational(1, 2), w, ceros_cos(0, sp.Rational(1, 2), w, PI, 3 * PI), PI, 3 * PI)
V.ok(base == sp.Interval.open(-PI / 3, PI / 3) and sp.cos(PI / 3) == sp.cos(-PI / 3) == sp.Rational(1, 2)
     and arco_sig == sp.Interval.open(base.inf + 2 * PI, base.sup + 2 * PI),
     "cos u > 1/2 en una vuelta (−π, π) es −π/3 < u < π/3 (la recta X = 1/2 corta en ±π/3); el periodo 2π da los arcos de n",
     en=("solucion", r"\cos u > \dfrac{1}{2} \iff -\dfrac{\pi}{3} + 2n\pi < u < \dfrac{\pi}{3} + 2n\pi"))
n_ = sp.Symbol("n", real=True)
U = sp.Interval.open(PI / 6, 13 * PI / 6)
corta = [n for n in range(-6, 7)
         if sp.Intersection(sp.Interval.open(-PI / 3 + 2 * n * PI, PI / 3 + 2 * n * PI), U) != sp.S.EmptySet]
V.ok(corta == [0, 1]
     and sp.solve(sp.Eq(PI / 3 + 2 * n_ * PI, PI / 6), n_)[0] == -sp.Rational(1, 12)
     and sp.solve(sp.Eq(-PI / 3 + 2 * n_ * PI, 13 * PI / 6), n_)[0] == sp.Rational(5, 4),
     "los arcos de n cortan (π/6, 13π/6) solo si n > −1/12 y n < 5/4: n = 0 y n = 1",
     en=("solucion", r"El arco con $n$ corta"))
arco0 = sp.Intersection(sp.Interval.open(-PI / 3, PI / 3), U)
arco1 = sp.Intersection(sp.Interval.open(5 * PI / 3, 7 * PI / 3), U)
V.ok(arco0 == sp.Interval.open(PI / 6, PI / 3) and arco1 == sp.Interval.open(5 * PI / 3, 13 * PI / 6),
     "n = 0 recortado por π/6 da (π/6, π/3); n = 1 recortado por 13π/6 da (5π/3, 13π/6)",
     en=("solucion", r"\dfrac{\pi}{6} < u < \dfrac{\pi}{3} \quad\text{o}"))
V.ok(sp.Union(sp.Interval.open(PI / 6 - PI / 6, PI / 3 - PI / 6),
              sp.Interval.open(5 * PI / 3 - PI / 6, 13 * PI / 6 - PI / 6)) == sol,
     "restando π/6 a los extremos: (0, π/6) ∪ (3π/2, 2π)",
     en=("solucion", r"$x = u - \frac{\pi}{6}$"))
V.ok(S3 * sp.cos(PI / 6) - 1 == sp.Rational(1, 2) == sp.sin(PI / 6)
     and S3 * sp.cos(3 * PI / 2) - 1 == -1 == sp.sin(3 * PI / 2)
     and PI / 6 not in sol and 3 * PI / 2 not in sol,
     "en x = π/6 y x = 3π/2 hay igualdad (1/2 = 1/2 y −1 = −1): la desigualdad estricta los excluye",
     en=("solucion", r"En $x = \dfrac{\pi}{6}$ y en $x = \dfrac{3\pi}{2}$ hay igualdad"))
V.ok(f.subs(x, 0) == S3 == f.subs(x, 2 * PI) and S3 > 1,
     "en los extremos del dominio, 0 y 2π, la expresión vale √3 > 1: cumplirían la desigualdad si el intervalo no fuera abierto")
# Casillas: orden creciente de los intervalos; el orden contrario daría otras casillas
ivs_sol = list(sol.args)
cas = [e for iv in ivs_sol for e in (iv.inf, iv.sup)]
cas_perm = [e for iv in reversed(ivs_sol) for e in (iv.inf, iv.sup)]
V.ok(len(ivs_sol) == 2 and ivs_sol[0].sup < ivs_sol[1].inf
     and cas == [0, PI / 6, 3 * PI / 2, 2 * PI]
     and all(sp.simplify(p - q) != 0 for p, q in zip(cas, cas_perm)),
     "los dos intervalos de la solución son disjuntos y, escritos de izquierda a derecha, dan las casillas 0, π/6, 3π/2, 2π; "
     "con los intervalos permutados, ninguna casilla coincide")
zeros_f1 = ceros_cos(PI / 6, sp.Rational(1, 2), x, 0, 2 * PI)
V.ok(set(zeros_f1) == {PI / 6, 3 * PI / 2} == set(cero_orig) and len(sol.args) == 2
     and sol.args[0].inf == 0 and sol.args[1].sup == 2 * PI,
     "los únicos ceros de f − 1 en (0, 2π) son π/6 y 3π/2 (cos(x + π/6) = 1/2); los dos intervalos tienen extremos 0, π/6, 3π/2, 2π")
# La clave sale del conjunto calculado de la desigualdad original, con sus intervalos de izquierda a derecha
ivs_orig = sorted(original.args, key=lambda iv: float(iv.inf))
V.clave([e for iv in ivs_orig for e in (iv.inf, iv.sup)])

# Figura de la solución (figuras/solucion.tex)
fig = (AQUI / "figuras" / "solucion.tex").read_text(encoding="utf-8")
nums = [float(t) for t in re.findall(r"\d+\.\d{6}", fig)]
esperados = [float(PI / 6), float(3 * PI / 2), float(2 * PI), float(S3)]
V.ok(all(any(abs(n - e) < 5e-7 for n in nums) for e in esperados),
     f"figura: las constantes dibujadas son π/6 ≈ {esperados[0]:.6f}, 3π/2 ≈ {esperados[1]:.6f}, 2π ≈ {esperados[2]:.6f} "
     f"y √3 ≈ {esperados[3]:.6f}")
V.ok("2*cos(deg(\\x+0.523599))" in fig and abs(0.523599 - float(PI / 6)) < 1e-6,
     "figura: la curva dibujada es y = 2 cos(x + π/6), la de la Solución")
# Dominios de los tramos azules y de los bordes del relleno rosa, leídos del archivo y comparados con los intervalos
# calculados de la Solución (con 6 decimales)
def dominios(patron):
    return sorted((float(p), float(q)) for p, q in re.findall(patron, fig))


num = r"(-?\d+(?:\.\d+)?)"
dom_azul = dominios(r"color=azul, domain=" + num + ":" + num)
dom_relleno = dominios(r"name path=\w+, draw=none, domain=" + num + ":" + num)
dom_sol = [(round(float(iv.inf), 6), round(float(iv.sup), 6)) for iv in ivs_orig]
V.ok(dom_azul == dom_sol and dom_relleno == sorted(dom_sol * 2)
     and len(re.findall(r"fill between\[of=(\w+) and (\w+)\]", fig)) == 2,
     "figura: los dos tramos azules y los bordes de los dos rellenos rosas se dibujan exactamente en "
     "los intervalos calculados de la Solución, (0, π/6) y (3π/2, 2π), que en el archivo son "
     + " y ".join(f"{p:.6f}:{q:.6f}" for p, q in dom_sol))
curva = 2 * sp.cos(x + PI / 6)
V.ok(curva.subs(x, PI / 6) == 1 and curva.subs(x, 3 * PI / 2) == 1 and curva.subs(x, 0) == S3 == curva.subs(x, 2 * PI)
     and curva.subs(x, 5 * PI / 6) == -2 and curva.subs(x, 11 * PI / 6) == 2,
     "figura: cortes (π/6, 1) y (3π/2, 1), extremos huecos (0, √3) y (2π, √3), mínimo −2 en 5π/6 y máximo 2 en 11π/6")
V.ok(all((2 * math.cos(t + math.pi / 6) > 1) == en_union(t, [(0, math.pi / 6), (3 * math.pi / 2, 2 * math.pi)])
         for t in XS),
     "figura (pie): la curva queda por encima de la recta y = 1 exactamente en 0 < x < π/6 y 3π/2 < x < 2π "
     f"({len(XS)} puntos de (0, 2π); la prueba es la Solución)")
# Puntos marcados con círculo: los cuatro extremos de los intervalos de la Solución (los cortes, por la desigualdad
# estricta, y 0 y 2π, por el dominio abierto) no pertenecen a la solución y deben ir huecos (relleno de papel)
circulos = re.findall(r"\\(\w+)\[([^\]]*)\] \(axis cs:" + num + "," + num + r"\) circle", fig)
huecos = sorted((round(float(p), 6), round(float(q), 6)) for orden, opts, p, q in circulos
                if orden == "draw" and "fill=papel" in opts)
extremos_sol = sorted((round(float(e), 6), round(float(curva.subs(x, e)), 6))
                      for iv in ivs_orig for e in (iv.inf, iv.sup))
cortes_sol = [e for iv in ivs_orig for e in (iv.inf, iv.sup) if e not in (0, 2 * PI)]
V.ok(len(circulos) == 4 and huecos == extremos_sol and not re.search(r"\\fill\[[^\]]*azul", fig)
     and len(cortes_sol) == 2 and all(sp.simplify(orig.subs(x, e)) == 0 for e in cortes_sol)
     and all(not DOM.contains(e) for e in (0, 2 * PI)) and len(ivs_orig) == 2
     and [e for iv in ivs_orig for e in (iv.inf, iv.sup) if e in (0, 2 * PI)] == [0, 2 * PI],
     "figura: los cuatro puntos marcados, (0, √3), (π/6, 1), (3π/2, 1) y (2π, √3), son los extremos calculados de los "
     "intervalos de la Solución, que no pertenecen a ella, y se dibujan huecos (fill=papel); no hay puntos azules rellenos")
ventana = {cl: float(re.search(cl + r"=(-?\d+(?:\.\d+)?)", fig).group(1)) for cl in ("xmin", "xmax", "ymin", "ymax")}
esc_x = float(re.search(r"\bx=(\d+(?:\.\d+)?)mm", fig).group(1))
marcados = [(float(p), float(q)) for p, q in re.findall(r"axis cs:(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)", fig)]
extremos_curva = [(float(t), float(curva.subs(x, t))) for t in (0, 5 * PI / 6, 11 * PI / 6, 2 * PI)]
ROTULO = (3.0, -2.12)
ANCHO_MAX = 41.9
rotulo = [(p, q) for p, q in marcados if (p, q) == ROTULO]
V.ok(len(marcados) >= 8 and len(rotulo) == 1
     and all(ventana["xmin"] <= p <= ventana["xmax"] and ventana["ymin"] <= q <= ventana["ymax"]
             for p, q in marcados + extremos_curva)
     and rotulo[0][1] < min(q for _, q in extremos_curva)
     and (ventana["xmax"] - ventana["xmin"]) * esc_x <= ANCHO_MAX,
     "figura: la ventana leída del archivo contiene todos los puntos marcados (cortes, huecos, guías, O y el rótulo de "
     f"({ROTULO[0]}, {str(ROTULO[1]).replace('-', '−')}), que queda bajo el mínimo −2 de la curva) y el máximo 2; "
     f"su ancho (xmax − xmin)·x cabe en {ANCHO_MAX} mm")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: f(x) > k en (0, 2π)
def solucion_general(kk):
    """Intervalos (p, q) de x con √3 cos x − sin x > kk en (0, 2π), según la Generalización (kk float)."""
    if kk >= 2:
        return []
    if kk < -2:
        return [(0, 2 * math.pi)]
    th = math.acos(kk / 2)
    if kk < math.sqrt(3):
        return [(0, th - math.pi / 6), (11 * math.pi / 6 - th, 2 * math.pi)]
    return [(11 * math.pi / 6 - th, 11 * math.pi / 6 + th)]


KS = [-3, -2.5, -2, -1.9, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 1.7, math.sqrt(3), 1.75, 1.9, 1.99, 2, 2.5, 3]
buenos = True
for kk in KS:
    iv = solucion_general(kk)
    for t in XS:
        val = math.sqrt(3) * math.cos(t) - math.sin(t) - kk
        if abs(val) < 1e-9:
            continue
        buenos &= (val > 0) == en_union(t, iv)
V.ok(buenos,
     "generalización (contraste numérico de la prueba simbólica que sigue): la fórmula por casos coincide con la "
     f"comparación directa de √3 cos x − sin x con k en {len(XS)} puntos de (0, 2π) para {len(KS)} valores de k "
     "(de −3 a 3, con k = −2, √3 y 2)")
# Prueba general con θ0 simbólico.  Paso 1: k ↦ θ0 = arccos(k/2).  arccos es continua en [−1, 1] y su derivada
# −1/√(1 − z²) es negativa en (−1, 1), donde 1 − z² > 0: es estrictamente decreciente.  Con arccos(1) = 0,
# arccos(−1) = π y arccos(√3/2) = π/6, −2 ≤ k < 2 da θ0 ∈ (0, π], y θ0 > π/6 ⇔ k/2 < √3/2 ⇔ k < √3.
z = sp.Symbol("z", real=True)
V.ok(sp.diff(sp.acos(z), z) == -1 / sp.sqrt(1 - z**2)
     and sp.solveset(1 - z**2 > 0, z, sp.S.Reals) == sp.Interval.open(-1, 1)
     and sp.acos(1) == 0 and sp.acos(-1) == PI and sp.acos(S3 / 2) == PI / 6 and sp.cos(sp.acos(z)) == z,
     "generalización: arccos es estrictamente decreciente en [−1, 1] (derivada −1/√(1 − z²) < 0 en (−1, 1)), con "
     "arccos 1 = 0, arccos(−1) = π y arccos(√3/2) = π/6: −2 ≤ k < 2 da θ0 = arccos(k/2) ∈ (0, π], y θ0 > π/6 ⇔ k < √3")
# Paso 2: por la regla 2 (y, con k = −2, su caso c = −1, que es la misma fórmula con θ0 = π), cos u > k/2 son los
# arcos (−θ0 + 2nπ, θ0 + 2nπ), que se cortan con U = (π/6, 13π/6).  Cada condición es una desigualdad lineal en θ0
# y se comprueba con solveset sobre todo el rango de θ0 (no en valores sueltos).
TH = sp.Symbol("theta0", real=True)
R_dos = sp.Interval.Lopen(PI / 6, PI)       # θ0 > π/6  (−2 ≤ k < √3)
R_uno = sp.Interval.Lopen(0, PI / 6)        # θ0 ≤ π/6  (√3 ≤ k < 2)
R_todo = sp.Interval.Lopen(0, PI)


def siempre(desig, rango):
    """¿La desigualdad lineal en θ0 se cumple en todo el rango?"""
    return sp.solveset(desig, TH, rango) == rango


def nunca(desig, rango):
    return sp.solveset(desig, TH, rango) == sp.S.EmptySet


# Un arco n corta U ⇔ θ0 + 2nπ > π/6 y −θ0 + 2nπ < 13π/6.  Los dos extremos crecen con n, así que basta ver que
# n = −1 no corta (θ0 − 2π ≤ π/6) y n = 2 tampoco (−θ0 + 4π ≥ 13π/6) para descartar n ≤ −1 y n ≥ 2.
V.ok(nunca(TH - 2 * PI > PI / 6, R_todo) and nunca(-TH + 4 * PI < 13 * PI / 6, R_todo)
     and siempre(TH + 2 * PI > PI / 6, R_todo) and siempre(-TH + 2 * PI < 13 * PI / 6, R_todo)
     and siempre(TH > PI / 6, R_dos) and nunca(TH > PI / 6, R_uno),
     "generalización, para todo θ0 ∈ (0, π]: los arcos n ≤ −1 y n ≥ 2 no cortan (π/6, 13π/6); el arco n = 1 siempre "
     "corta; el arco n = 0 corta si y solo si θ0 > π/6",
     en=[("solucion", r"\cos u > \dfrac{k}{2} \iff -\theta_0 + 2n\pi < u < \theta_0 + 2n\pi"),
         ("solucion", r"con $n = 0$ y $n = 1$:"), ("solucion", r"solo con $n = 1$:")])
# Caso θ0 > π/6: n = 0 da (máx(−θ0, π/6), mín(θ0, 13π/6)) = (π/6, θ0); n = 1 da (2π − θ0, 13π/6).  Restando π/6:
# (0, θ0 − π/6) y (11π/6 − θ0, 2π).
V.ok(siempre(-TH < PI / 6, R_dos) and siempre(TH < 13 * PI / 6, R_dos)
     and siempre(2 * PI - TH > PI / 6, R_dos) and siempre(2 * PI + TH > 13 * PI / 6, R_dos)
     and siempre(TH - PI / 6 <= 11 * PI / 6 - TH, R_dos)
     and U_img.inf - PI / 6 == DOM.inf and U_img.sup - PI / 6 == DOM.sup and 2 * PI - TH - PI / 6 == 11 * PI / 6 - TH,
     "generalización, para todo θ0 ∈ (π/6, π]: los arcos recortados son π/6 < u < θ0 y 2π − θ0 < u < 13π/6, es decir, "
     "0 < x < θ0 − π/6 y 11π/6 − θ0 < x < 2π, en ese orden (θ0 − π/6 ≤ 11π/6 − θ0)",
     en=("solucion", r"0 < x < \theta_0 - \dfrac{\pi}{6} \quad\text{o}\quad \dfrac{11\pi}{6} - \theta_0 < x < 2\pi"))
# Caso θ0 ≤ π/6: solo n = 1, entero dentro de U: (2π − θ0, 2π + θ0), y restando π/6, (11π/6 − θ0, 11π/6 + θ0)
V.ok(siempre(2 * PI - TH > PI / 6, R_uno) and siempre(2 * PI + TH <= 13 * PI / 6, R_uno)
     and siempre(11 * PI / 6 - TH > 0, R_uno) and siempre(11 * PI / 6 + TH <= 2 * PI, R_uno),
     "generalización, para todo θ0 ∈ (0, π/6]: el arco n = 1 queda entero en (π/6, 13π/6) y da "
     "11π/6 − θ0 < x < 11π/6 + θ0, dentro de (0, 2π)",
     en=("solucion", r"\dfrac{11\pi}{6} - \theta_0 < x < \dfrac{11\pi}{6} + \theta_0"))
V.ok(sp.acos(S3 / 2) == PI / 6 and all((sp.acos(sp.Rational(kk, 10) / 2) > PI / 6) == (sp.Rational(kk, 10) < S3)
                                        for kk in range(-20, 20)),
     "generalización (contraste): θ0 > π/6 ⇔ k < √3 también en k = −2, −1.9, …, 1.9")
V.ok(sp.acos(-1) == PI and sp.cos(5 * PI / 6 + PI / 6) == -1 and 11 * PI / 6 - PI == 5 * PI / 6
     and sp.simplify(sp.cos(w) + 1 - 2 * sp.cos(w / 2)**2) == 0
     and all((2 * math.cos(t + math.pi / 6) > -2) == (abs(t - 5 * math.pi / 6) > 1e-9) for t in XS),
     "generalización: con k = −2, θ0 = π y la fórmula de dos intervalos da (0, 5π/6) ∪ (5π/6, 2π): solo x = 5π/6, "
     "donde cos(x + π/6) = −1, queda fuera")
# Casos extremos calculados desde la desigualdad, no desde solucion_general: k = 2 (el máximo) y k = −3 (bajo el mínimo)
k2 = positivo_en(f - 2, x, ceros_cos(PI / 6, 1, x, 0, 2 * PI), 0, 2 * PI)
km3 = positivo_en(f + 3, x, ceros_cos(PI / 6, -sp.Rational(3, 2), x, 0, 2 * PI), 0, 2 * PI)
V.ok(sp.maximum(2 * sp.cos(w), w, sp.Interval(0, 2 * PI)) == 2 and sp.minimum(2 * sp.cos(w), w, sp.Interval(0, 2 * PI)) == -2
     and sp.sqrt(S3**2 + 1) == 2 and k2 == sp.S.EmptySet and km3 == DOM
     and not isinstance(km3, sp.Union),
     "generalización: −2 ≤ √3 cos x − sin x ≤ 2 (amplitud √(3 + 1) = 2): con k = 2 el conjunto es vacío y con k = −3 es "
     "todo (0, 2π), un solo intervalo; por eso las casillas 0 y 2π piden −2 ≤ k < √3",
     en=("solucion", r"$-2 \le \sqrt{3}\cos x - \sin x \le 2$"))
cero_k3 = ceros_cos(PI / 6, S3 / 2, x, 0, 2 * PI)
V.ok(positivo_en(2 * sp.cos(x + PI / 6) - S3, x, cero_k3, 0, 2 * PI) == sp.Interval.open(5 * PI / 3, 2 * PI)
     and sp.acos(S3 / 2) == PI / 6 and 11 * PI / 6 - PI / 6 == 5 * PI / 3 and 11 * PI / 6 + PI / 6 == 2 * PI,
     "generalización: con k = √3 (θ0 = π/6) el único intervalo es (5π/3, 2π), que termina en 2π por igualdad, no por el dominio")
th1 = sp.acos(sp.Rational(1, 2))
V.ok(th1 == PI / 3 and S3 > 1 and th1 - PI / 6 == PI / 6 and 11 * PI / 6 - th1 == 3 * PI / 2
     and sp.Union(sp.Interval.open(0, th1 - PI / 6), sp.Interval.open(11 * PI / 6 - th1, 2 * PI)) == sol,
     "generalización: con k = 1 (θ0 = π/3 y 1 < √3) la fórmula de dos intervalos da la Solución")
# Contraejemplo: con k = 7/4 > √3 la solución es un solo intervalo interior
th74 = sp.acos(sp.Rational(7, 8))
iv74 = positivo_en(2 * sp.cos(x + PI / 6) - sp.Rational(7, 4), x, ceros_cos(PI / 6, sp.Rational(7, 8), x, 0, 2 * PI), 0, 2 * PI)
V.ok(f.subs(x, 0) == S3 < sp.Rational(7, 4) and iv74 == sp.Interval.open(11 * PI / 6 - th74, 11 * PI / 6 + th74)
     and iv74.inf > 0 and iv74.sup < 2 * PI,
     "generalización, contraejemplo (k = 7/4 > √3): la solución es un solo intervalo interior, que no llega a 0 ni a 2π")

# 2.2 La matemática detrás: producto escalar y arco único
v = sp.Matrix([S3, -1])
P = sp.Matrix([sp.cos(x), sp.sin(x)])
V.ok(sp.simplify((v.T * P)[0] - 2 * sp.cos(x + PI / 6)) == 0 and sp.sqrt(v.dot(v)) == 2
     and sp.cos(-PI / 6) == S3 / 2 and sp.sin(-PI / 6) == -sp.Rational(1, 2),
     "(√3, −1)·(cos x, sin x) = √3 cos x − sin x = 2 cos(x + π/6): módulo 2 y dirección −π/6",
     en=("solucion", r"\Ini{(\sqrt{3}, -1) \cdot (\cos x, \sin x)}"))
arco = positivo_en(sp.cos(x + PI / 6) - sp.Rational(1, 2), x, ceros_cos(PI / 6, sp.Rational(1, 2), x, -3 * PI / 2, 7 * PI / 6),
                   -3 * PI / 2, 7 * PI / 6)
V.ok(arco == sp.Interval.open(-PI / 2, PI / 6) and sp.Rational(1, 2) == sp.cos(PI / 3)
     and -PI / 6 - PI / 3 == -PI / 2 and -PI / 6 + PI / 3 == PI / 6,
     "cos(x + π/6) > 1/2 ⇔ −π/2 < x < π/6 (mód 2π): arco de semiancho π/3 centrado en −π/6")
en_arco = lambda t: any(-math.pi / 2 < t - 2 * math.pi * m < math.pi / 6 for m in (-1, 0, 1, 2))
V.ok(all(en_arco(t) == (math.cos(t + math.pi / 6) > 0.5) for t in XS)
     and -PI / 2 + 2 * PI == 3 * PI / 2 and 0 in sp.Interval.open(-PI / 2, PI / 6)
     and sp.Union(sp.Interval.open(-PI / 2, PI / 6).intersect(DOM), sp.Interval.open(3 * PI / 2, 2 * PI)) == sol,
     "el arco −π/2 < x < π/6 (mód 2π), cortado por (0, 2π), da (0, π/6) ∪ (3π/2, 2π); x = 0 está en el arco y queda fuera del dominio")
# Citas
e19 = OFICIALES["B2019-1-5"]
sol19 = (AQUI.parents[1] / "oficiales" / "B2019-1-5" / "solucion.tex").read_text(encoding="utf-8")
V.ok("\\sin x + \\cos x" in e19["enunciado"] and "maximum" in e19["enunciado"] and "minimum" in e19["enunciado"]
     and "síntesis armónica" in sol19 and "\\VerHerramienta{TRI.MAXMIN}" in sol19
     and "\\sqrt{2}\\sin\\left(x + \\dfrac{\\pi}{4}\\right)" in sol19,
     "cita B2019-1-5: su enunciado pide el máximo y el mínimo de sin x + cos x y su solución los obtiene con la "
     "síntesis armónica √2 sin(x + π/4) (TRI.MAXMIN)")
e17 = OFICIALES["B2017-1-2"]
sol17 = (AQUI.parents[1] / "oficiales" / "B2017-1-2" / "solucion.tex").read_text(encoding="utf-8")
V.ok("inequality" in e17["enunciado"] and "\\cos x" in e17["enunciado"]
     and "circunferencia unitaria" in sol17 and "\\VerHerramienta{TRI.ECTRI}" in sol17
     and "arco" in sol17,
     "cita B2017-1-2: su enunciado es una inecuación con cos x y su solución la lee como un arco de la "
     "circunferencia unitaria (TRI.ECTRI)")

# 2.3 Método directo
V.ok(arco == sp.Interval.open(-PI / 2, PI / 6) and sp.cos(PI / 3) == sp.Rational(1, 2)
     and -PI / 3 - PI / 6 == -PI / 2 and PI / 3 - PI / 6 == PI / 6,
     "método directo: 2cos(x + π/6) > 1 ⇔ −π/3 < x + π/6 < π/3 (mód 2π) ⇔ −π/2 < x < π/6 (mód 2π)",
     en=[("solucion", r"-\dfrac{\pi}{3} < x + \dfrac{\pi}{6} < \dfrac{\pi}{3} \pmod{2\pi}"),
         ("solucion", r"se resta $\frac{\pi}{6}$"),
         ("solucion", r"se recorta con $(0, 2\pi)$")])

# 2.4 Método general: ceros de g y signo por tramos
g = S3 * sp.cos(x) - sp.sin(x) - 1
tt = sp.Symbol("t", real=True)
V.ok(sp.expand((1 - tt**2) - (3 * tt**2 - 2 * S3 * tt + 1)) == sp.expand(-2 * tt * (2 * tt - S3))
     and sp.solve(sp.Eq(tt * (2 * tt - S3), 0), tt) == [0, S3 / 2]
     and sp.expand((S3 * tt - 1)**2 - (3 * tt**2 - 2 * S3 * tt + 1)) == 0,
     "método general: con t = cos x, sin² x = 1 − t² y (√3 t − 1)² = 3t² − 2√3 t + 1 dan t(2t − √3) = 0, es decir, "
     "t = 0 o t = √3/2",
     en=("solucion", r"1 - t^2 = 3t^2 - 2\sqrt{3}\,t + 1"))
cands = sorted(set(sp.solveset(sp.Eq(sp.cos(x), 0), x, DOM)) | set(sp.solveset(sp.Eq(sp.cos(x), S3 / 2), x, DOM)),
               key=float)
validos = [t for t in cands if sp.simplify(sp.sin(t) - (S3 * sp.cos(t) - 1)) == 0]
V.ok(cands == [PI / 6, PI / 2, 3 * PI / 2, 11 * PI / 6] and validos == [PI / 6, 3 * PI / 2]
     and sp.sin(PI / 2) == 1 and S3 * sp.cos(PI / 2) - 1 == -1 and sp.sin(11 * PI / 6) == -sp.Rational(1, 2)
     and S3 * sp.cos(11 * PI / 6) - 1 == sp.Rational(1, 2),
     "método general: candidatos π/6, π/2, 3π/2, 11π/6; solo π/6 y 3π/2 cumplen sin x = √3 cos x − 1 (π/2: 1 ≠ −1; 11π/6: −1/2 ≠ 1/2)",
     en=[("solucion", r"t = 0 \Rightarrow x \in"),
         ("solucion", r"t = \dfrac{\sqrt{3}}{2} \Rightarrow x \in"),
         ("solucion", r"Solo valen $\dfrac{\pi}{6}$ y $\dfrac{3\pi}{2}$")])
V.ok(sp.simplify(g.subs(x, PI / 12) - (sp.sqrt(2) - 1)) == 0 and sp.sqrt(2) - 1 > 0
     and sp.simplify(g.subs(x, PI / 2)) == -2 and g.subs(x, 11 * PI / 6) == 1,
     "método general: g(π/12) = √2 − 1 > 0, g(π/2) = −2 < 0, g(11π/6) = 1 > 0, un valor en cada tramo",
     en=[("solucion", r"$g\left(\dfrac{\pi}{12}\right) = \sqrt{2} - 1 > 0$"),
         ("solucion", r"$g\left(\dfrac{\pi}{2}\right) = -2 < 0$"),
         ("solucion", r"$g\left(\dfrac{11\pi}{6}\right) = 1 > 0$")])
V.ok(positivo_en(g, x, validos, 0, 2 * PI) == sol and all(0 < t < 2 * PI for t in validos),
     "método general: con ceros π/6 y 3π/2 y signos +, −, + en los tres tramos, g > 0 en (0, π/6) ∪ (3π/2, 2π): la Solución")
# El método sin ángulo notable: cos x + 2 sin x > 1 (desfase arctan 2), por el mismo camino (elevar, descartar, signo)
g2 = sp.cos(x) + 2 * sp.sin(x) - 1
c_g2 = sp.solve(sp.Eq(4 * (1 - tt**2), (1 - tt)**2), tt)
cands2 = sorted({t for cv in c_g2 for t in sp.solveset(sp.Eq(sp.cos(x), cv), x, DOM)}, key=float)
validos2 = [t for t in cands2 if sp.simplify(2 * sp.sin(t) - (1 - sp.cos(t))) == 0]
sol2 = positivo_en(g2, x, validos2, 0, 2 * PI)
V.ok(sorted(c_g2) == [-sp.Rational(3, 5), 1] and len(cands2) == 2 and len(validos2) == 1
     and sp.simplify(sp.cos(validos2[0]) + sp.Rational(3, 5)) == 0 and sp.simplify(sp.sin(validos2[0]) - sp.Rational(4, 5)) == 0
     and sol2 == sp.Interval.open(0, validos2[0])
     and all(abs(math.atan(2) - m * math.pi / 12) > 1e-3 for m in range(-12, 13)),
     "método general sin ángulo notable: en cos x + 2 sin x > 1 (desfase arctan 2, que no es múltiplo de π/12) la elevación da "
     "t = −3/5 o t = 1, de los candidatos queda el de sin x = 4/5 y el signo por tramos da (0, x0) con cos x0 = −3/5")

# =============================================================================================
# 3. Trampa
# =============================================================================================
mala = union((-PI / 6, PI / 6), (3 * PI / 2, 11 * PI / 6))
mala_u = positivo_en(sp.cos(w) - sp.Rational(1, 2), w, ceros_cos(0, sp.Rational(1, 2), w, 0, 2 * PI), 0, 2 * PI)
mala_resta = sp.Union(*[sp.Interval.open(iv.inf - PI / 6, iv.sup - PI / 6) for iv in mala_u.args])
V.ok(mala_u == union((0, PI / 3), (5 * PI / 3, 2 * PI))
     and PI / 3 - PI / 6 == PI / 6 and 5 * PI / 3 - PI / 6 == 3 * PI / 2 and 2 * PI - PI / 6 == 11 * PI / 6
     and mala_resta == mala and mala != sol,
     "Trampa: cos u > 1/2 en u ∈ (0, 2π) da (0, π/3) ∪ (5π/3, 2π); al restar π/6, (−π/6, π/6) ∪ (3π/2, 11π/6), distinto de la solución")
V.ok(not sp.Interval.open(-PI / 6, PI / 6).is_subset(DOM)
     and sp.Interval.open(0, PI / 6) == sp.Interval.open(-PI / 6, PI / 6).intersect(DOM)
     and 11 * PI / 6 in sol.args[1] and 11 * PI / 6 not in mala.args[1]
     and sp.Interval.open(PI / 6, 13 * PI / 6).intersect(sp.Interval.Lopen(0, PI / 6)) == sp.S.EmptySet,
     "Trampa: el tramo 0 < u ≤ π/6 no está en (π/6, 13π/6) y se pierde 2π ≤ u < 13π/6; x = 11π/6 pertenece a la solución y no al resultado erróneo")
V.ok(S3 * (S3 / 2) - 1 == sp.Rational(1, 2) and sp.sin(11 * PI / 6) == -sp.Rational(1, 2) and sp.Rational(1, 2) > -sp.Rational(1, 2),
     "Trampa, comprobación: en x = 11π/6, √3·(√3/2) − 1 = 1/2 > −1/2 = sin(11π/6)")

# =============================================================================================
# 4. Lo que te llevas (reglas con sus hipótesis)
# =============================================================================================
# Regla 1: a cos x + b sin x = r cos(x − φ), r = √(a² + b²) > 0
r = sp.sqrt(a**2 + b**2)
phi = sp.Symbol("phi", real=True)
V.ok(sp.simplify(sp.expand_trig(r * sp.cos(x - phi)).subs({sp.cos(phi): a / r, sp.sin(phi): b / r}) - (a * sp.cos(x) + b * sp.sin(x))) == 0
     and sp.sqrt(S3**2 + 1) == 2 and sp.cos(-PI / 6) == S3 / 2 and sp.sin(-PI / 6) == -sp.Rational(1, 2)
     and sp.simplify(sp.expand_trig(2 * sp.cos(x + PI / 6)) - f) == 0,
     "regla 1: a cos x + b sin x = r cos(x − φ) con cos φ = a/r y sin φ = b/r; con a = √3, b = −1: r = 2, φ = −π/6")
V.ok(sp.sqrt(0**2 + 0**2) == 0 and sp.simplify(0 * sp.cos(x) + 0 * sp.sin(x)) == 0
     and not any(0 * math.cos(t) + 0 * math.sin(t) > 1 for t in XS) and all(0 * math.cos(t) > -1 for t in XS),
     "regla 1, hipótesis (a, b) ≠ (0, 0): con a = b = 0, r = 0 (a/r no existe) y la expresión es 0: la solución de «> 1» es vacía y la de «> −1» es todo (0, 2π), nunca un arco")
cm = positivo_en(-2 * sp.cos(w) - 1, w, ceros_cos(0, -sp.Rational(1, 2), w, -PI, PI), -PI, PI)
cp = positivo_en(sp.cos(w) + sp.Rational(1, 2), w, ceros_cos(0, -sp.Rational(1, 2), w, -PI, PI), -PI, PI)
V.ok(cm == sp.Union(sp.Interval.open(-PI, -2 * PI / 3), sp.Interval.open(2 * PI / 3, PI)) and cp == sp.Interval.open(-2 * PI / 3, 2 * PI / 3)
     and cm != cp and cm.intersect(cp) == sp.S.EmptySet,
     "regla 1, hipótesis r > 0: −2cos u > 1 ⇔ cos u < −1/2 (se invierte el sentido), conjunto complementario del de cos u > −1/2")
# Regla 2: cos u > c con |c| < 1
CS = [sp.Rational(j, 10) for j in range(-9, 10)] + [S3 / 2, -S3 / 2, sp.sqrt(2) / 2]
ok2 = True
for cv in CS:
    th = sp.acos(cv)
    ok2 &= 0 < th < PI and positivo_en(sp.cos(w) - cv, w, [-th, th], -PI, PI) == sp.Interval.open(-th, th)
V.ok(ok2,
     "regla 2 (contraste de la prueba general que sigue): para c = j/10, j = −9, …, 9, ±√3/2 y √2/2, el conjunto "
     "calculado de cos u > c en (−π, π) es (−θ0, θ0) con θ0 = arccos c ∈ (0, π)")
# Prueba general.  cos es par y su derivada −sin u es negativa en (0, π) (sin u > 0 ahí): cos es estrictamente
# decreciente en [0, π].  Si |c| < 1, θ0 = arccos c está en (0, π) (arccos es estrictamente decreciente, con
# arccos 1 = 0 y arccos(−1) = π, comprobado en la Generalización) y cos θ0 = c.  Para u ∈ [0, π]:
# cos u > cos θ0 ⇔ u < θ0; por la paridad, para u ∈ [−π, 0]: ⇔ −u < θ0.  En una vuelta (−π, π], el conjunto es
# |u| < θ0, y el periodo 2π da los arcos (−θ0 + 2nπ, θ0 + 2nπ).
cv_s = sp.Symbol("c", real=True)
V.ok(sp.cos(-w) == sp.cos(w) and sp.diff(sp.cos(w), w) == -sp.sin(w)
     and sp.solveset(sp.sin(w) > 0, w, sp.Interval.open(0, PI)) == sp.Interval.open(0, PI)
     and sp.cos(sp.acos(cv_s)) == cv_s and sp.acos(1) == 0 and sp.acos(-1) == PI
     and all(abs(math.cos(t + 2 * math.pi) - math.cos(t)) < 1e-12 for t in XS),
     "regla 2, prueba general: cos es par, estrictamente decreciente en [0, π] (derivada −sin u < 0 en (0, π)) y de "
     "periodo 2π; con |c| < 1, θ0 = arccos c ∈ (0, π) y cos θ0 = c, de modo que cos u > c ⇔ |u| < θ0 en (−π, π], es "
     "decir, −θ0 + 2nπ < u < θ0 + 2nπ")
V.ok(sp.simplify(1 - sp.cos(w) - 2 * sp.sin(w / 2)**2) == 0 and sp.simplify(1 + sp.cos(w) - 2 * sp.cos(w / 2)**2) == 0
     and positivo_en(sp.cos(w) - 1, w, ceros_cos(0, 1, w, -PI, PI), -PI, PI) == sp.S.EmptySet
     and sp.solveset(sp.cos(w / 2), w, sp.Interval.open(-PI, 3 * PI)) == sp.FiniteSet(PI)
     and sp.cos(PI) == -1 and sp.cos(3 * PI) == -1 and sp.cos(-PI) == -1,
     "regla 2, hipótesis |c| < 1: con c = 1, 1 − cos u = 2 sin²(u/2) ≥ 0 y no hay solución; con c = −1, 1 + cos u = 2 cos²(u/2) se anula solo si u = π + 2nπ")
# recortar con el intervalo de x en vez del de u da otra respuesta (Trampa)
V.ok(sp.Union(arco0, arco1) != mala_u,
     "regla 2: con u = x + π/6, los arcos recortados con (π/6, 13π/6) no son los recortados con (0, 2π)")
# Regla 3: f(x) = r cos(x − φ), r > 0, −r ≤ k < f(0) ⇒ exactamente dos intervalos, uno desde 0 y otro hasta 2π;
# f(0) < k ⇒ ninguno llega a 0 ni a 2π.  Se calcula el conjunto de cada onda (ceros exactos con solveset, signo en
# el punto medio de cada tramo) y se contrasta con una malla; no se usa la fórmula de la Generalización.
def tramos(expr, var):
    """Intervalos abiertos (p, q) de (0, 2π) donde expr > 0, con extremos exactos; contrastados con 600 puntos."""
    zs = sorted(set(sp.solveset(sp.Eq(expr, 0), var, DOM)), key=float)
    cortes = [sp.Integer(0)] + zs + [2 * PI]
    ivs = [(p, q) for p, q in zip(cortes, cortes[1:]) if sp.N(expr.subs(var, (p + q) / 2), 30) > 0]
    fun = sp.lambdify(var, expr, "math")
    ivf = [(float(p), float(q)) for p, q in ivs]
    for j in range(600):
        t = (j + 0.37) * 2 * math.pi / 600
        val = fun(t)
        if abs(val) > 1e-9:
            assert (val > 0) == en_union(t, ivf, 0), f"la malla contradice los tramos en {t}"
    return ivs


tres_dos = tres_lejos = True
casos_dos = casos_lejos = 0
for rr in (1, 2):
    for j in range(12):
        ph = j * PI / 6
        onda = rr * sp.cos(x - ph)
        f0 = onda.subs(x, 0)
        for cv in (-1, -S3 / 2, -sp.Rational(1, 2), 0, sp.Rational(1, 2), sp.sqrt(2) / 2, S3 / 2, sp.Rational(9, 10)):
            kk = rr * cv
            ivs = tramos(onda - kk, x)
            if -rr <= kk < f0:
                casos_dos += 1
                tres_dos &= len(ivs) == 2 and ivs[0][0] == 0 and ivs[1][1] == 2 * PI and ivs[0][1] <= ivs[1][0]
            elif f0 < kk:
                casos_lejos += 1
                tres_lejos &= all(p > 0 and q < 2 * PI for p, q in ivs)
V.ok(tres_dos and tres_lejos and casos_dos > 50 and casos_lejos > 50,
     f"regla 3 (contraste de la prueba general que sigue): en {casos_dos} casos de r cos(x − φ) (r = 1, 2; φ = jπ/6; "
     f"k = r·c) con −r ≤ k < f(0) hay exactamente dos intervalos, uno desde 0 y otro hasta 2π, y en {casos_lejos} casos "
     "con f(0) < k ningún tramo llega a 0 ni a 2π")
# Prueba general.  Con c = k/r, −r ≤ k < f(0) = r cos φ ≤ r da −1 ≤ c < 1, y θ0 = arccos c ∈ (0, π].  Por la regla 2
# con u = x − φ (y, si c = −1, su caso θ0 = π), {f > k} son los arcos (φ − θ0 + 2nπ, φ + θ0 + 2nπ).  Como f(0) > k,
# x = 0 está en uno de ellos, el de n = m; con A = φ − θ0 + 2mπ, eso es A < 0 < A + 2θ0, y los arcos son
# (A + 2jπ, A + 2θ0 + 2jπ), j ∈ ℤ.  Cada afirmación es una desigualdad lineal en (A, θ0) y se prueba con un
# certificado exacto: objetivo = Σ λi·hi con λi ≥ 0 sobre las hipótesis h1 = −A > 0, h2 = A + 2θ0 > 0,
# h3 = π − θ0 ≥ 0 (y es estricta si algún λi > 0 cae en una hipótesis estricta).
A_s = sp.Symbol("A", real=True)
HIP = [(-A_s, True), (A_s + 2 * TH, True), (PI - TH, False)]


def certificado(objetivo, lambdas, estricta):
    resto = sp.expand(objetivo - sum(lam * hh for lam, (hh, _) in zip(lambdas, HIP)))
    return (resto == 0 and all(lam >= 0 for lam in lambdas)
            and (not estricta or any(lam > 0 and es for lam, (_, es) in zip(lambdas, HIP))))


r_s, phi_s = sp.Symbol("r", positive=True), sp.Symbol("phi", real=True)
V.ok(certificado(2 * PI - (A_s + 2 * TH), [1, 0, 2], True)          # j = 0 acaba antes de 2π: (0, A + 2θ0)
     and certificado(A_s + 2 * TH, [0, 1, 0], True)                  # … y no es vacío
     and certificado((A_s + 2 * PI) - 0, [0, 1, 2], True)            # j = 1 empieza después de 0: (A + 2π, 2π)
     and certificado(2 * PI - (A_s + 2 * PI), [1, 0, 0], True)       # … y no es vacío
     and certificado(0 - (A_s + 2 * TH - 2 * PI), [1, 0, 2], False)  # j = −1 (y los anteriores) acaba en 0 o antes
     and certificado((A_s + 4 * PI) - 2 * PI, [0, 1, 2], False)      # j = 2 (y los siguientes) empieza en 2π o después
     and certificado((A_s + 2 * PI) - (A_s + 2 * TH), [0, 0, 2], False)  # el primero acaba donde empieza el segundo o antes
     and sp.simplify(r_s * sp.cos(2 * PI - phi_s) - r_s * sp.cos(0 - phi_s)) == 0,
     "regla 3, prueba general: si f(x) = r cos(x − φ), r > 0 y −r ≤ k < f(0), con A < 0 < A + 2θ0 y 0 < θ0 ≤ π, el arco "
     "que contiene x = 0 da (0, A + 2θ0), el siguiente da (A + 2π, 2π), con A + 2θ0 ≤ A + 2π, y ningún otro arco toca "
     "(0, 2π): exactamente dos intervalos, uno desde 0 y otro hasta 2π; si f(0) < k, como f(2π) = f(0) y f es continua, "
     "f < k cerca de 0 y de 2π y ningún tramo llega a ellos")
V.ok(sp.simplify(r_s * sp.cos(w) + r_s - 2 * r_s * sp.cos(w / 2)**2) == 0,
     "regla 3: r cos(x − φ) + r = 2r cos²((x − φ)/2) ≥ 0, luego f ≥ −r > k si k < −r: la solución es todo (0, 2π)")
# Contraejemplos de cada hipótesis
c2 = tramos(sp.cos(2 * x), x)
c3 = tramos(sp.cos(3 * x) - sp.Rational(1, 2), x)
V.ok(sp.cos(2 * x).subs(x, 0) > 0 and all(abs(math.cos(2 * (t + 2 * math.pi)) - math.cos(2 * t)) < 1e-12 for t in XS) and len(c2) == 3
     and c2 == [(0, PI / 4), (3 * PI / 4, 5 * PI / 4), (7 * PI / 4, 2 * PI)]
     and sp.cos(3 * x).subs(x, 0) > sp.Rational(1, 2) and len(c3) == 4,
     "regla 3, hipótesis f(x) = r cos(x − φ): cos 2x, también de periodo 2π, con k = 0 < f(0) = 1 da tres intervalos, "
     "(0, π/4) ∪ (3π/4, 5π/4) ∪ (7π/4, 2π); cos 3x > 1/2 da cuatro")
V.ok(km3 == DOM and f.subs(x, 0) > -3 and -3 < -sp.sqrt(S3**2 + (-1)**2),
     "regla 3, hipótesis −r ≤ k: con √3 cos x − sin x (r = 2) y k = −3 < −r se cumple f(0) > k, pero la solución es todo "
     "(0, 2π), un solo intervalo")
V.ok(positivo_en(f - S3, x, cero_k3, 0, 2 * PI) == sp.Interval.open(5 * PI / 3, 2 * PI) and f.subs(x, 0) == S3,
     "regla 3, hipótesis k < f(0): con k = f(0) = √3 hay un solo intervalo, (5π/3, 2π), que no empieza en 0")

# =============================================================================================
# 5. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
h = sp.cos(x) - sp.sin(x)
sol_g = union((0, PI / 2), (PI, 2 * PI))        # la solución que imprime respuestas.tex
# El dato de la gemela se lee del enunciado impreso (practica.tex), sin los comentarios «%»: la constante c de
# «cos x + c > sin x», el dominio (a, b) y las cuatro casillas con los dos intervalos en orden creciente.
PRACTICA = (AQUI / "practica.tex").read_text(encoding="utf-8")
ENUN_G = re.sub(r"\s+", " ", " ".join(ln for ln in PRACTICA.splitlines() if not ln.lstrip().startswith("%")))
M_G = re.search(
    r"\\begin\{VozExamen\} The solution to the inequality \$\\cos x ([+-]) (\d+) > \\sin x\$ for \$\(([^<$]+?) < x < ([^<$]+?)\)\$ "
    r"is \$\\casilla\{1\} < x < \\casilla\{2\}\$, \$\\casilla\{3\} < x < \\casilla\{4\}\$, "
    r"with the two intervals written in increasing order\. \\end\{VozExamen\}", ENUN_G)
V.ok(M_G is not None,
     "gemela: el enunciado impreso tiene la forma «cos x + c > sin x para (a < x < b)», con cuatro casillas para dos "
     "intervalos escritos en orden creciente")
if M_G is None:
    V.fin()                                      # sin la forma esperada no hay datos que leer: falla y termina
C_G = int(M_G.group(2)) * (1 if M_G.group(1) == "+" else -1)
LO_G, HI_G = (L.a_sympy(M_G.group(i), {}) for i in (3, 4))
# Datos para los que está escrita la solución impresa (respuestas.tex): c y dominio
C_SOL, LO_SOL, HI_SOL = 1, sp.Integer(0), 2 * PI


def txt(e):
    """Número o múltiplo de π de sympy escrito para un mensaje: 2*pi → 2π, −1 con el signo menos tipográfico."""
    return str(e).replace("*", "").replace("pi", "π").replace("-", "−")


datos_ok = C_G == C_SOL and LO_G == LO_SOL and HI_G == HI_SOL
V.ok(datos_ok,
     f"gemela: los datos leídos de su enunciado, c = {txt(C_G)} en cos x + c > sin x y el dominio ({txt(LO_G)}, {txt(HI_G)}), "
     f"son los de la solución impresa: c = {txt(C_SOL)} y ({txt(LO_SOL)}, {txt(HI_SOL)})")
if not datos_ok:
    V.fin()                                      # con otros datos la solución impresa no corresponde: falla y termina
# Textos de los mensajes, construidos con los datos leídos
C_TXT = f"{'+' if C_G >= 0 else '−'} {abs(C_G)}"   # «+ 1» de «cos x + 1»
NC_TXT = txt(-C_G)                                  # −c: «−1»
DOM_TXT = f"({txt(LO_G)}, {txt(HI_G)})"            # «(0, 2π)»
# Desde el enunciado de la gemela: cos x + c − sin x = 0 es cos x − sin x = −c; ceros sin síntesis (elevar al
# cuadrado y descartar los ajenos), comprobados exactos dentro de positivo_en
orig_g = sp.cos(x) + C_G - sp.sin(x)
cero_h = ceros_lineal(1, -1, -C_G, sp.Interval.open(LO_G, HI_G))
original_g = positivo_en(orig_g, x, cero_h, LO_G, HI_G)
zeros_g = ceros_cos(PI / 4, -sp.Integer(C_G) / sp.sqrt(2), x, LO_G, HI_G)
V.ok(original_g == positivo_en(h + C_G, x, cero_h, LO_G, HI_G)
     == positivo_en(sp.sqrt(2) * sp.cos(x + PI / 4) + C_G, x, zeros_g, LO_G, HI_G)
     == positivo_en(sp.cos(x + PI / 4) + sp.Integer(C_G) / sp.sqrt(2), x, zeros_g, LO_G, HI_G) == sol_g
     and set(zeros_g) == set(cero_h),
     f"gemela: cos x {C_TXT} > sin x ⇔ cos x − sin x > {NC_TXT} ⇔ √2 cos(x + π/4) > {NC_TXT} ⇔ "
     f"cos(x + π/4) > {NC_TXT}/√2, con solución (0, π/2) ∪ (π, 2π)",
     en=[("respuestas", r"\cos x + 1 > \sin x \iff \cos x - \sin x > -1"),
         ("respuestas", r"\sqrt{2}\cos\left(x + \dfrac{\pi}{4}\right) > -1 \iff")])
V.ok(sp.simplify(sp.expand_trig(sp.sqrt(2) * sp.cos(x + PI / 4)) - h) == 0 and sp.sqrt(1**2 + (-1)**2) == sp.sqrt(2)
     and sp.expand(sp.sqrt(2) * (sp.sqrt(2) / 2 * sp.cos(x) - sp.sqrt(2) / 2 * sp.sin(x)) - h) == 0
     and sp.cos(PI / 4) == sp.sin(PI / 4) == sp.sqrt(2) / 2
     and sp.expand_trig(sp.sqrt(2) * (sp.cos(x) * sp.cos(PI / 4) - sp.sin(x) * sp.sin(PI / 4)) - sp.sqrt(2) * sp.cos(x + PI / 4)) == 0,
     "gemela: cos x − sin x = √2(√2/2 cos x − √2/2 sin x) = √2(cos x cos π/4 − sin x sin π/4) = √2 cos(x + π/4)",
     en=[("respuestas", r"factor común $\sqrt{1^2 + (-1)^2} = \sqrt{2}$"),
         ("respuestas", r"$\cos\frac{\pi}{4} = \sin\frac{\pi}{4} = \frac{\sqrt{2}}{2}$")])
Ug_img = sp.imageset(sp.Lambda(x, x + PI / 4), DOM)
V.ok(Ug_img == sp.Interval.open(PI / 4, 9 * PI / 4) and Ug_img.measure == 2 * PI
     and Ug_img.left_open and Ug_img.right_open,
     "gemela: 0 < x < 2π ⇔ π/4 < u < 9π/4, de nuevo una vuelta con extremos huecos",
     en=("respuestas", r"0 < x < 2\pi \iff \dfrac{\pi}{4} < u < \dfrac{9\pi}{4}"))
base_g = positivo_en(sp.cos(w) + sp.sqrt(2) / 2, w, ceros_cos(0, -sp.sqrt(2) / 2, w, -PI, PI), -PI, PI)
V.ok(base_g == sp.Interval.open(-3 * PI / 4, 3 * PI / 4) and sp.cos(3 * PI / 4) == sp.cos(-3 * PI / 4) == -sp.sqrt(2) / 2,
     "gemela: cos u > −√2/2 en (−π, π) es (−3π/4, 3π/4); la recta X = −√2/2 corta en ±3π/4",
     en=("respuestas", r"\cos u > -\dfrac{\sqrt{2}}{2} \iff -\dfrac{3\pi}{4}"))
Ug = sp.Interval.open(PI / 4, 9 * PI / 4)
corta_g = [n for n in range(-6, 7)
           if sp.Intersection(sp.Interval.open(-3 * PI / 4 + 2 * n * PI, 3 * PI / 4 + 2 * n * PI), Ug) != sp.S.EmptySet]
a0 = sp.Intersection(sp.Interval.open(-3 * PI / 4, 3 * PI / 4), Ug)
a1 = sp.Intersection(sp.Interval.open(5 * PI / 4, 11 * PI / 4), Ug)
V.ok(corta_g == [0, 1] and a0 == sp.Interval.open(PI / 4, 3 * PI / 4) and a1 == sp.Interval.open(5 * PI / 4, 9 * PI / 4),
     "gemela: solo n = 0 y n = 1 cortan (π/4, 9π/4), con (π/4, 3π/4) y (5π/4, 9π/4)",
     en=("respuestas", r"Solo $n = 0$ y $n = 1$ cortan"))
V.ok(sp.Union(sp.Interval.open(PI / 4 - PI / 4, 3 * PI / 4 - PI / 4), sp.Interval.open(5 * PI / 4 - PI / 4, 9 * PI / 4 - PI / 4)) == sol_g,
     "gemela: restando π/4, (0, π/2) ∪ (π, 2π)",
     en=("respuestas", r"0 < x < \dfrac{\pi}{2} \quad\text{o}\quad \pi < x < 2\pi"))
V.ok(sp.cos(PI / 2) + C_G == 1 == sp.sin(PI / 2) and sp.cos(PI) + C_G == 0 == sp.sin(PI)
     and PI / 2 not in sol_g and PI not in sol_g and h.subs(x, LO_G) == h.subs(x, HI_G) > -C_G,
     f"gemela: igualdad en x = π/2 y x = π (excluidos); en los extremos del dominio h = {txt(h.subs(x, LO_G))} > {NC_TXT}",
     en=("respuestas", r"En $x = \dfrac{\pi}{2}$ y en $x = \pi$ hay igualdad"))
ivs_g = sorted(original_g.args, key=lambda iv: float(iv.inf))      # intervalos calculados, en orden creciente
V.ok(set(zeros_g) == {PI / 2, PI}
     and [e for iv in ivs_g for e in (iv.inf, iv.sup)] == [0, PI / 2, PI, 2 * PI],
     f"gemela: ceros de h {C_TXT} en {DOM_TXT} solo π/2 y π (cos(x + π/4) = {NC_TXT}/√2); los dos intervalos, en orden "
     "creciente, dan 0, π/2, π, 2π (respuesta única)")
# Misma propiedad que el problema: h(0) > k y alguna h(x) ≤ k: dos intervalos que terminan en 0 y 2π
V.ok(h.subs(x, LO_G) > -C_G and h.subs(x, PI) == -C_G
     and len(ivs_g) == 2 and ivs_g[0].inf == LO_G and ivs_g[-1].sup == HI_G,
     f"gemela: conserva la propiedad del problema: h(0) = {txt(h.subs(x, LO_G))} > k = {NC_TXT} y h(π) = {txt(h.subs(x, PI))} ≤ k, "
     "de modo que hay dos intervalos que terminan en 0 y 2π")
# «Si se obtuvo»: los intervalos de u sin restar π/4
V.ok(a0 == sp.Interval.open(PI / 4, 3 * PI / 4) and a1 == sp.Interval.open(5 * PI / 4, 9 * PI / 4)
     and a0 != sol_g.args[0] and 9 * PI / 4 > 2 * PI and 9 * PI / 4 not in DOM,
     "gemela, «Si se obtuvo»: los intervalos de u son (π/4, 3π/4) y (5π/4, 9π/4); el segundo sale de (0, 2π) (9π/4 > 2π)")
cas_g = [e for iv in sol_g.args for e in (iv.inf, iv.sup)]
V.ok(len(cas_g) == len(cas) and any(sp.simplify(p - q) != 0 for p, q in zip(cas_g, cas)),
     "gemela: la respuesta es distinta de la clave de esta pieza")
# La respuesta de la gemela sale del conjunto calculado desde su enunciado, con los intervalos en orden creciente
V.clave_ajena([e for iv in ivs_g for e in (iv.inf, iv.sup)])

V.fin()
