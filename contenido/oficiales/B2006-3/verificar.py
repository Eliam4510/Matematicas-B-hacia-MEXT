"""Verificación de MEXT 2006 · Sección 3 (B2006-3).

Comprueba la segunda tangente por un punto de la cúbica (raíz doble, Vieta, cuerda), el ángulo entre
las dos tangentes, el máximo de tan θ por MA–MG (y por la derivada), la generalización a y = kx³,
la raíz doble de Φ(t) para una f cualquiera, las hipótesis de «Lo que te llevas» con sus
contraejemplos, las citas a otros oficiales contra su clave, la figura, la Trampa y las cuatro prácticas (a, b, c y la combinada).

Uso:  python contenido/oficiales/B2006-3/verificar.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, p, t, k, rho, m_2s, y = V.simbolos("x p t k rho m_2 y")
a, b, c, d, lam, mu, nu, u = V.simbolos("a b c d lam mu nu u")
q = V.simbolos("q")[0]
x_3 = V.simbolos("x_3")[0]
pp = sp.Symbol("pp", positive=True)          # p > 0 para raíces y desigualdades
PROBS = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def doble(expr, var, raiz):
    """raiz es raíz al menos doble de expr (polinomio en var)."""
    return sp.simplify(expr.subs(var, raiz)) == 0 and sp.simplify(sp.diff(expr, var).subs(var, raiz)) == 0


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
f = 2 * x**3
df = sp.diff(f, x)
V.ok(df == 6 * x**2, "(1): f′(x) = 6x²", en=("solucion", "$f(x) = 2x^3$, de donde $f'(x) = 6x^2$"))
tang_t = sp.expand(df.subs(x, t) * (x - t) + f.subs(x, t))
V.confirmar("solucion", "y", tang_t)
V.ok(tang_t == 6 * t**2 * x - 4 * t**3,
     "(1): tangente en t: 6t²(x − t) + 2t³ = 6t²x − 4t³",
     en=[("solucion", "Tangente en el punto de abscisa $t$:"), ("solucion", "\\Sig{= 6t^2x - 4t^3}")])
V.ok(df.subs(x, p) == 6 * p**2, "(1): con t = p la tangente es l₁, de pendiente f′(p) = 6p²",
     en=("solucion", "Con $t = p$ se obtiene $l_1$"))
l1 = tang_t.subs(t, p)
l_erronea = tang_t.subs(t, -2 * p)
V.ok(sp.factor(f - l1) == 2 * (x - p)**2 * (x + 2 * p)
     and sp.diff(l_erronea, x) == 24 * p**2 and l_erronea.subs(x, p) == 56 * p**3
     and (l_erronea.subs({x: pp, p: pp}) - f.subs(x, pp)).is_positive,
     "Vieta: −2p es el otro corte de l₁. La tangente allí tiene pendiente 24p² y en x = p vale 56p³, mayor que 2p³")
cond = sp.expand((tang_t.subs(x, p) - f.subs(x, p)) / (-2))
V.ok(sp.expand(tang_t.subs(x, p) - f.subs(x, p)) == -2 * (2 * t**3 - 3 * p * t**2 + p**3) and cond == 2 * t**3 - 3 * p * t**2 + p**3
     and sp.expand(f.subs(x, p) - tang_t.subs(x, p)) == 2 * p**3 - 6 * t**2 * p + 4 * t**3,
     "(1): la tangente en t pasa por P(p, 2p³) ⇔ 2p³ = 6t²p − 4t³ ⇔ 2t³ − 3pt² + p³ = 0",
     en=("solucion", "La tangente en $t$ pasa por $\\mathrm{P}(p, 2p^3)$"))
cub = 2 * t**3 - 3 * p * t**2 + p**3
V.ok(doble(cub, t, p) and cub.subs(t, p) == 0 and sp.diff(cub, t) == 6 * t**2 - 6 * p * t,
     "(1): t = p es raíz de 2t³ − 3pt² + p³ y de su derivada 6t² − 6pt (raíz doble)",
     en=("solucion", "$t = p$ es raíz ($l_1$ pasa por $\\mathrm{P}$)"))
V.ok(sp.expand((t - p)**2 * (2 * t + p)) == cub and sp.expand((t**2 - 2 * p * t + p**2) * (2 * t + p)) == cub,
     "(1): 2t³ − 3pt² + p³ = (t − p)²(2t + p)", en=("solucion", "(t - p)^2(2t + p)"))
V.ok(sp.solve(cub, t) in ([p, -p / 2], [-p / 2, p]) or set(sp.solve(cub, t)) == {p, -p / 2},
     "(1): las raíces son t = p (doble) y t = −p/2",
     en=("solucion", "Las raíces son $t = p$ (doble) y $t = -\\dfrac{p}{2}$"))
V.ok((-pp / 2 - pp).is_negative,
     "(1): −p/2 − p = −3p/2 < 0 para p > 0: la raíz −p/2 es distinta de p (una sola segunda tangente)",
     en=("solucion", "distinta de $p$ porque $p > 0$"))
m2 = df.subs(x, -p / 2)
V.confirmar("solucion", "m_2", sp.simplify(m2))
V.ok(sp.simplify(m2 - sp.Rational(3, 2) * p**2) == 0 and sp.simplify(6 * (p / 2)**2 - sp.Rational(3, 2) * p**2) == 0,
     "(1): m₂ = f′(−p/2) = 6·p²/4 = 3p²/2", en=("solucion", "pendiente de $l_2$"))
yQ = f.subs(x, -p / 2)
V.ok(sp.simplify(yQ + p**3 / 4) == 0,
     "(1): f(−p/2) = 2(−p/2)³ = −p³/4: l₂ toca la cúbica en Q(−p/2, −p³/4)",
     en=[("solucion", "‖ordenada del punto de contacto"), ("solucion", "toca la cúbica en $\\mathrm{Q}")])
l2 = sp.expand(m2 * (x + p / 2) + yQ)
V.confirmar("solucion", "y", l2)
V.ok(sp.expand(l2 - (sp.Rational(3, 2) * p**2 * x + p**3 / 2)) == 0
     and sp.simplify(sp.Rational(3, 4) * p**3 - sp.Rational(1, 4) * p**3 - p**3 / 2) == 0,
     "(1): l₂: y = (3p²/2)(x + p/2) − p³/4 = (3p²/2)x + p³/2",
     en=[("solucion", "\\Ini[$l_2$:]{y}"), ("solucion", "\\Sig{= \\dfrac{3}{2}p^2\\,x + \\dfrac{p^3}{2}}")])
V.ok(sp.simplify(l2.subs(x, p) - 2 * p**3) == 0 and sp.simplify(l2.subs(x, -p / 2) - yQ) == 0,
     "(1): l₂ pasa por P(p, 2p³) y por Q(−p/2, −p³/4)", en=("solucion", "Comprobación: en $x = p$"))

# (2) Ángulo entre las dos tangentes
m1 = df.subs(x, p)
V.confirmar("solucion", "m_1", m1)
V.confirmar("solucion", "m_2", sp.Rational(3, 2) * p**2)
V.ok(all(sp.Rational(6) * z**2 > sp.Rational(3, 2) * z**2 > 0 for z in (sp.Rational(1, 10), 1, 7)) and (m1 - m2).subs(p, pp).is_positive
     and sp.simplify(m1 - m2 - sp.Rational(9, 2) * p**2) == 0,
     "(2): m₁ = 6p² > m₂ = 3p²/2 > 0 para p > 0", en=("solucion", "ambas son positivas y $m_1 > m_2$"))
al, be = sp.symbols("alpha beta", positive=True)
V.ok(sp.simplify(sp.tan(al - be) - (sp.tan(al) - sp.tan(be)) / (1 + sp.tan(al) * sp.tan(be))) == 0
     and all(0 < sp.atan(z) < sp.pi / 2 for z in (sp.Rational(3, 2), 6)),
     "(2): m = tan(inclinación) y la inclinación de una recta de pendiente positiva está en (0, π/2); tan(α − β) = (tan α − tan β)/(1 + tan α tan β)",
     en=[("solucion", "Sean $\\alpha$ y $\\beta$ las inclinaciones"), ("solucion", "El ángulo agudo entre las rectas")])
V.ok(sp.atan(6 * sp.Rational(1, 4)) > sp.atan(sp.Rational(3, 2) * sp.Rational(1, 4)) > 0
     and 0 < sp.atan(sp.Rational(3, 2)) - sp.atan(sp.Rational(3, 8)) < sp.pi / 2,
     "(2): con p = 1/2, 0 < β < α < π/2 y 0 < α − β < π/2 (comprobación numérica)",
     en=("solucion", "El ángulo agudo entre las rectas"))
V.ok(sp.expand(1 + m1 * m2.subs(p, p) - 1 - 9 * p**4) == 0 and sp.simplify(m1 * sp.Rational(3, 2) * p**2 - 9 * p**4) == 0
     and (1 + 9 * pp**4).is_positive,
     "(2): 1 + m₁m₂ = 1 + 6p²·(3p²/2) = 1 + 9p⁴ > 0 (rectas no perpendiculares)",
     en=("solucion", "las rectas no son perpendiculares"))
tan_th = sp.simplify((m1 - m2) / (1 + m1 * m2))
V.ok(sp.simplify(tan_th - 9 * p**2 / (2 * (9 * p**4 + 1))) == 0
     and sp.simplify((6 * p**2 - sp.Rational(3, 2) * p**2) / (1 + 9 * p**4) - sp.Rational(9, 2) * p**2 / (1 + 9 * p**4)) == 0
     and sp.simplify((sp.Rational(9, 2) * p**2 * 2) / (2 * (1 + 9 * p**4)) - 9 * p**2 / (2 * (9 * p**4 + 1))) == 0
     and (sp.Rational(9, 2) * pp**2 / (1 + 9 * pp**4)).is_positive,
     "(2): tan θ = (m₁ − m₂)/(1 + m₁m₂) = (9p²/2)/(1 + 9p⁴) = 9p²/(2(9p⁴ + 1)) > 0",
     en=[("solucion", "tangente de la diferencia, sin valor absoluto"), ("solucion", "sustituir $m_1$ y $m_2$"),
         ("solucion", "multiplicar numerador y denominador por $2$")])

# (3) Máximo por MA–MG
uu = sp.Symbol("uu", positive=True)
V.ok(sp.simplify(9 * pp**2 / (2 * (9 * pp**4 + 1)) - 9 / (2 * (9 * pp**2 + 1 / pp**2))) == 0,
     "(3): 9p²/(2(9p⁴ + 1)) = 9/(2(9p² + 1/p²)) para p > 0",
     en=("solucion", "Como $p > 0$, dividimos numerador y denominador entre $p^2$"))
V.ok((9 * pp**2) * (1 / pp**2) == 9 and (9 * pp**2).is_positive and (1 / pp**2).is_positive
     and sp.simplify(9 * pp**2 + 1 / pp**2 - 6 - (3 * pp - 1 / pp)**2) == 0 and 2 * sp.sqrt(9) == 6,
     "(3): 9p² > 0 y 1/p² > 0 con producto 9; 9p² + 1/p² − 6 = (3p − 1/p)² ≥ 0",
     en=("solucion", "tienen producto constante $9$"))
V.ok(sp.solve(sp.Eq(9 * uu, 1 / uu), uu) == [sp.Rational(1, 3)] and sp.solve(sp.Eq(9 * pp**2, 1 / pp**2), pp) == [1 / sp.sqrt(3)]
     and sp.solve(sp.Eq(pp**4, sp.Rational(1, 9)), pp) == [1 / sp.sqrt(3)]
     and sp.solve(sp.Eq(pp**2, sp.Rational(1, 3)), pp) == [1 / sp.sqrt(3)] and sp.sqrt(sp.Rational(1, 3)) == 1 / sp.sqrt(3),
     "(3): 9p² = 1/p² ⇔ p⁴ = 1/9 ⇔ p² = 1/3 ⇔ p = 1/√3 (p > 0)",
     en=("solucion", "Igualdad si y solo si $9p^2 = \\dfrac{1}{p^2}$"))
V.ok(sp.Rational(9, 2 * 6) == sp.Rational(3, 4), "(3): tan θ ≤ 9/(2·6) = 3/4",
     en=("solucion", "el denominador es al menos $2 \\cdot 6$"))
p0 = 1 / sp.sqrt(3)
V.ok(sp.simplify(m1.subs(p, p0)) == 2 and sp.simplify(m2.subs(p, p0)) == sp.Rational(1, 2)
     and sp.simplify(tan_th.subs(p, p0)) == sp.Rational(3, 4) and sp.Rational(3, 2) * sp.Rational(1, 2) == sp.Rational(3, 4)
     and (2 - sp.Rational(1, 2)) / (1 + 2 * sp.Rational(1, 2)) == sp.Rational(3, 4),
     "(3): con p² = 1/3: m₁ = 2, m₂ = 1/2 y tan θ = (3/2)/2 = 3/4: el máximo se alcanza",
     en=("solucion", "La igualdad se alcanza"))
# Máximo global: 3/4 − tan θ = 3(3p² − 1)²/(4(9p⁴ + 1)) ≥ 0 en todo p
V.ok(sp.simplify(sp.Rational(3, 4) - 9 * p**2 / (2 * (9 * p**4 + 1)) - 3 * (3 * p**2 - 1)**2 / (4 * (9 * p**4 + 1))) == 0,
     "(3): 3/4 − tan θ = 3(3p² − 1)²/(4(9p⁴ + 1)) ≥ 0, nulo solo si p² = 1/3 (contraste independiente)")
V.clave([sp.Rational(3, 2) * p**2, 9 * p**2 / (2 * (9 * p**4 + 1)), sp.Rational(3, 4)])

# Enunciado fiel: el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \Inciso
V.enunciado_difiere("el CSV conserva las etiquetas (1)-(3) de los incisos, que en enunciado.tex van en \\Inciso; se compara abajo")


def _plano(txt):
    txt = re.sub(r"%[^\n]*", "", txt)
    txt = re.sub(r"\\Inciso\{([^}]*)\}", r" \1 ", txt)
    txt = re.sub(r"\\casilla\{[^}]*\}|\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", txt)
    txt = txt.replace("<br>", " ").replace("\\newline", " ").replace("\\(", "$").replace("\\)", "$")
    return re.sub(r"\s+", "", txt.replace("\\phantom{000}", "")).replace("$$", "")


_en_raw = (Path(__file__).parent / "enunciado.tex").read_text(encoding="utf-8")
_en = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", _en_raw, re.S).group(1)
V.ok(_plano(_en) == _plano(V.fila["enunciado"]),
     "enunciado original: idéntico al CSV, carácter a carácter (con etiquetas de inciso y sin casillas)")
V.ok(len(set(re.findall(r"\\casilla\{(\d)\}", _en))) == 3 and len(re.findall(r"\\cnum\{(\d)\}", _en_raw)) == 3,
     "enunciado y traducción: 3 casillas ①, ② y ③ en el orden de la clave")
V.ok(V.fila["clave_fuente"].startswith("verificación propia") and V.fila["puntos"] == "",
     "2006: sin clave oficial ni puntaje (la ficha lo imprime así); la resolución ciega confirma la clave")

# Figura de la solución (figuras/solucion.tex): p = 1/2, escala 19 mm por unidad en ambos ejes
pf = sp.Rational(1, 2)
Pf = (pf, f.subs(x, pf))
Qf = (-pf / 2, f.subs(x, -pf / 2))
l1f = sp.expand(m1.subs(p, pf) * (x - pf) + Pf[1])
l2f = sp.expand(l2.subs(p, pf))
V.ok(Pf == (sp.Rational(1, 2), sp.Rational(1, 4)) and Qf == (sp.Rational(-1, 4), sp.Rational(-1, 32)),
     "figura: P(1/2, 1/4) y Q(−1/4, −1/32) están en y = 2x³")
V.ok(l1f == sp.Rational(3, 2) * x - sp.Rational(1, 2) and l2f == sp.Rational(3, 8) * x + sp.Rational(1, 16)
     and l1f.subs(x, pf) == Pf[1] and l2f.subs(x, pf) == Pf[1] and l2f.subs(x, Qf[0]) == Qf[1]
     and sp.diff(f, x).subs(x, Qf[0]) == sp.Rational(3, 8),
     "figura: l₁: y = (3/2)x − 1/2 y l₂: y = (3/8)x + 1/16 pasan por P; l₂ es la tangente en Q")
V.ok(abs(float(sp.deg(sp.atan(sp.Rational(3, 8)))) - 20.556) < 1e-3 and abs(float(sp.deg(sp.atan(sp.Rational(3, 2)))) - 56.310) < 1e-3
     and abs((20.556 + 56.310) / 2 - 38.433) < 1e-3,
     "figura: inclinaciones atan(3/8) = 20.556° y atan(3/2) = 56.310°; el rótulo θ va en 38.4°")
V.ok(f.subs(x, sp.Rational(79, 100)) < 1 and f.subs(x, sp.Rational(-73, 100)) > sp.Rational(-8, 10)
     and l2f.subs(x, sp.Rational(-85, 100)) > sp.Rational(-8, 10) and l1f.subs(x, sp.Rational(-15, 100)) > sp.Rational(-8, 10)
     and l1f.subs(x, sp.Rational(98, 100)) < 1 and l2f.subs(x, 1) < 1 and Qf[0] > sp.Rational(-85, 100),
     "figura: curva, rectas y puntos caben en la ventana x ∈ [−0.85, 1], y ∈ [−0.8, 1]")
V.ok(abs(float(sp.Rational(185, 100)) * 19 - 35.15) < 1e-6 and 35.15 < 41.9,
     "figura: la ventana mide 1.85 · 19 mm = 35.2 mm de ancho (cabe en las 4 columnas, 41.9 mm)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: y = kx³ (k > 0), P(p, kp³)
fk = k * x**3
tk = sp.expand(sp.diff(fk, x).subs(x, t) * (x - t) + fk.subs(x, t))
condk = sp.expand(tk.subs(x, p) - fk.subs(x, p))
V.ok(sp.simplify(condk + k * (2 * t**3 - 3 * p * t**2 + p**3)) == 0,
     "generalización: la tangente en t pasa por P(p, kp³) ⇔ k(2t³ − 3pt² + p³) = 0; k se cancela, t = −p/2",
     en=None)
V.confirmar("solucion", "m_1", 3 * k * p**2)
V.confirmar("solucion", "m_2", 3 * k * p**2 / 4)
V.ok(sp.diff(fk, x) == 3 * k * x**2 and sp.diff(fk, x).subs(x, p) == 3 * k * p**2
     and sp.simplify(sp.diff(fk, x).subs(x, -p / 2) - 3 * k * p**2 / 4) == 0,
     "generalización: m₁ = f′(p) = 3kp², m₂ = f′(−p/2) = 3kp²/4",
     en=("solucion", "m_1 = f'(p) = 3kp^2"))
V.ok(sp.simplify(3 * k * p**2 / (3 * k * p**2 / 4)) == 4, "generalización: m₁ = ρ·m₂ con ρ = 4 para k > 0 y p ≠ 0",
     en=("solucion", "$m_1 = \\rho\\,m_2$ con $\\rho = 4$ para todo $k > 0$ y $p \\neq 0$"))
m2p = sp.Symbol("m2p", positive=True)
rho_p = sp.Symbol("rhop", positive=True)
V.ok(sp.simplify((rho_p * m2p - m2p) / (1 + rho_p * m2p * m2p) - (rho_p - 1) / (1 / m2p + rho_p * m2p)) == 0
     and sp.simplify((rho_p * m2p - m2p) / (1 + rho_p * m2p**2) - (rho_p - 1) * m2p / (1 + rho_p * m2p**2)) == 0,
     "generalización: con m₁ = ρm₂, tan θ = (ρ − 1)m₂/(1 + ρm₂²) = (ρ − 1)/(1/m₂ + ρm₂)",
     en=("solucion", "dividir numerador y denominador entre $m_2$"))
V.ok(sp.simplify(1 / m2p + rho_p * m2p - 2 * sp.sqrt(rho_p) - (sp.sqrt(rho_p) * m2p - 1)**2 / m2p) == 0
     and sp.solve(sp.Eq(1 / m2p, rho_p * m2p), m2p) == [1 / sp.sqrt(rho_p)],
     "generalización: 1/m₂ + ρm₂ − 2√ρ = (√ρ m₂ − 1)²/m₂ ≥ 0, con igualdad si y solo si m₂ = 1/√ρ",
     en=("solucion", "con igualdad si y solo si $m_2 = \\dfrac{1}{\\sqrt{\\rho}}$"))
V.ok(sp.simplify(rho_p * (1 / sp.sqrt(rho_p))**2 - 1) == 0 and sp.simplify((4 - 1) / (2 * sp.sqrt(4)) - sp.Rational(3, 4)) == 0,
     "generalización: en la igualdad m₁m₂ = ρm₂² = 1; con ρ = 4 la cota (ρ − 1)/(2√ρ) = 3/4",
     en=("solucion", "y en la igualdad $m_1 m_2 = \\rho\\,m_2^2 = 1$"))
# Con k = 2: m₂ = 1/2 ⇔ p² = 1/3; el ángulo máximo
V.ok(sp.solve(sp.Eq(3 * 2 * pp**2 / 4, sp.Rational(1, 2)), pp) == [1 / sp.sqrt(3)]
     and abs(float(sp.deg(sp.atan(sp.Rational(3, 4)))) - 36.87) < 0.01
     and abs(float(sp.N(sp.atan(2) + sp.atan(sp.Rational(1, 2)) - sp.pi / 2, 30))) < 1e-25,
     "generalización: con k = 2 el máximo exige m₂ = 1/2 ⇔ p = 1/√3; arctan(3/4) ≈ 36.9°; arctan 2 + arctan(1/2) = π/2")
# m₁m₂ = 1 ⇔ inclinaciones complementarias (tan α · tan β = 1 ⇒ α + β = π/2) y simetría respecto de y = x
V.ok(sp.simplify(sp.tan(sp.pi / 2 - be) - 1 / sp.tan(be)) == 0,
     "generalización: m₁m₂ = 1 ⇔ tan α = 1/tan β = tan(π/2 − β): α + β = π/2")
# 2.2 La matemática detrás: Φ(t) = f(t) + f′(t)(p − t) − f(p)
F = sp.Function("F")
Phi = F(t) + sp.diff(F(t), t) * (p - t) - F(p)
Ttan = F(t) + sp.diff(F(t), t) * (x - t)          # tangente en t, evaluada en x
V.ok(sp.simplify(Phi - (Ttan.subs(x, p) - F(p))) == 0,
     "Φ(t) = altura, en x = p, de la tangente en t menos F(p)",
     en=("solucion", "altura, en $x = p$, de la tangente en $t$"))
V.ok(Phi.subs(t, p).doit() == 0, "Φ(p) = F(p) + F′(p)·0 − F(p) = 0",
     en=("solucion", "\\Phi(p) = f(p) + f'(p) \\cdot 0 - f(p) = 0"))
V.ok(sp.simplify(sp.diff(Phi, t) - sp.diff(F(t), t, 2) * (p - t)) == 0,
     "Φ′(t) = f′(t) + f″(t)(p − t) − f′(t) = f″(t)(p − t)",
     en=[("solucion", "\\M{\\Phi'(t) = f'(t) + f''(t)\\,(p - t) - f'(t)"),
         ("solucion", "derivada del producto")])
V.ok(sp.diff(Phi, t).subs(t, p).doit() == 0 and sp.diff(Phi, t, 2).subs(t, p).doit() == -sp.diff(F(t), t, 2).subs(t, p).doit(),
     "para f suave, Φ′(p) = f″(p)·0 = 0 y Φ″(p) = −f″(p)",
     en=("solucion", "$\\Phi'(p) = f''(p) \\cdot 0 = 0$"))
# f(x) = x⁴ sin(1/x) fuera de 0 y f(0) = 0 es dos veces derivable,
# pero su segunda derivada oscila en 0. Para p = 0, Φ′(t)/t = −f″(t).
f_oscilante = t**4 * sp.sin(1/t)
n = sp.Symbol("n", positive=True, integer=True)
pasos = (1 / (2*n*sp.pi + sp.pi/2), 1 / (2*n*sp.pi + 3*sp.pi/2))
f_segunda = sp.diff(f_oscilante, t, 2)
V.ok(sp.limit(f_oscilante / t, t, 0) == 0
     and sp.limit(sp.diff(f_oscilante, t) / t, t, 0) == 0
     and tuple(sp.limit(-f_segunda.subs(t, h), n, sp.oo) for h in pasos) == (1, -1),
     "f es dos veces derivable y f″(0) = 0, pero Φ′(t)/t tiene límites subsecuenciales 1 y −1")
Phi2 = f.subs(x, t) + df.subs(x, t) * (p - t) - f.subs(x, p)
V.ok(sp.expand(Phi2 + 2 * (2 * t**3 - 3 * p * t**2 + p**3)) == 0,
     "Φ(t) para f = 2x³ es −2(2t³ − 3pt² + p³)",
     en=("solucion", "la ecuación de la Solución, multiplicada por $-2$"))
V.ok(sp.diff(f, x, 2) == 12 * x and sp.expand(Phi2.subs(p, 0)) == -4 * t**3 and sp.solve(-4 * t**3, t) == [0],
     "p = 0 (inflexión de 2x³): Φ(t) = −4t³ solo tiene la raíz triple t = 0; f″(x) = 12x",
     en=None)
V.ok(sp.expand(m2.subs(p, -p) - m2) == 0 and sp.expand(m1.subs(p, -p) - m1) == 0,
     "simetría: para p < 0 las pendientes 6p² y 3p²/2 solo dependen de p²")
# tan(π − θ) = −tan θ
V.ok(sp.simplify(sp.tan(sp.pi - al) + sp.tan(al)) == 0, "dos ángulos θ y π − θ: tan(π − θ) = −tan θ")
# 2.3 Método directo (Vieta) y variante de la cuerda
V.ok(sp.expand(f - tang_t) == 2 * x**3 - 6 * t**2 * x + 4 * t**3 and sp.expand(f - tang_t).coeff(x, 2) == 0,
     "método directo: 2x³ = 6t²x − 4t³ ⇔ 2x³ − 6t²x + 4t³ = 0, sin término en x²",
     en=("solucion", "La tangente en $t$, $y = 6t^2x - 4t^3$, corta la cúbica"))
V.ok(sp.expand(sp.Poly(2 * x**3 - 6 * t**2 * x + 4 * t**3, x).as_expr() - 2 * (x - t)**2 * (x + 2 * t)) == 0
     and sp.solve(2 * x**3 - 6 * t**2 * x + 4 * t**3, x) in ([t, -2 * t], [-2 * t, t])
     or set(sp.solve(2 * x**3 - 6 * t**2 * x + 4 * t**3, x)) == {t, -2 * t},
     "método directo: 2x³ − 6t²x + 4t³ = 2(x − t)²(x + 2t): raíces t (doble) y x₃ = −2t, con 2t + x₃ = 0",
     en=("solucion", "Sus raíces son $t$ (doble, por la tangencia)"))
V.ok(sp.solve(sp.Eq(-2 * t, p), t) == [-p / 2] and (-2 * t).subs(t, -p / 2) == p,
     "método directo: P es el tercer punto, x₃ = p ⇒ 2t + p = 0 ⇒ t = −p/2",
     en=("solucion", "$\\mathrm{P}$ es el tercer punto común"))
V.ok(sp.simplify(df.subs(x, -p / 2) - 6 * (p / 2)**2) == 0 and 6 * sp.Rational(1, 4) == sp.Rational(3, 2),
     "método directo: m₂ = 6t² = 6·p²/4 = 3p²/2", en=("solucion", "$m_2 = 6t^2 = 6 \\cdot \\dfrac{p^2}{4}"))
# Inciso (3) con la derivada
vv = sp.Symbol("vv", positive=True)
T = 9 * vv / (2 * (9 * vv**2 + 1))
dT = sp.simplify(sp.diff(T, vv))
V.ok(sp.simplify(dT - 9 * (1 - 9 * vv**2) / (2 * (9 * vv**2 + 1)**2)) == 0
     and sp.expand(9 * (9 * vv**2 + 1) - 9 * vv * 18 * vv - 9 * (1 - 9 * vv**2)) == 0
     and sp.simplify(T.subs(vv, pp**2) - 9 * pp**2 / (2 * (9 * pp**4 + 1))) == 0,
     "(3) con la derivada: T(v) = 9v/(2(9v² + 1)) y T′(v) = 9(1 − 9v²)/(2(9v² + 1)²); T(p²) es tan θ",
     en=[("solucion", "‖regla del cociente"), ("solucion", "Numerador de $T'$")])
V.ok(sp.solve(dT, vv) == [sp.Rational(1, 3)] and dT.subs(vv, sp.Rational(1, 10)) > 0 and dT.subs(vv, 1) < 0
     and T.subs(vv, sp.Rational(1, 3)) == sp.Rational(3, 4),
     "(3) con la derivada: único crítico v = 1/3, T′ > 0 antes y < 0 después: máximo global T(1/3) = 3/4",
     en=("solucion", "máximo global $T\\!\\left(\\dfrac{1}{3}\\right) = \\dfrac{3}{4}$"))

# Remisiones al corpus (Discusión, «Problemas con la misma idea», y herramientas citadas)
enun = lambda i: PROBS[i]["enunciado"]
# B2010-7: tangente por el origen (punto que no está en la curva y = 2 log x) con condición sobre la abscisa de contacto
tt = sp.Symbol("tt", positive=True)
sol7 = sp.solve(sp.Eq(2 * sp.log(tt), tt * 2 / tt), tt)
V.ok("passes through the origin" in enun("B2010-7") and "2 \\log x" in enun("B2010-7") and sol7 == [sp.E]
     and sp.simplify((2 / sp.E) * sp.E - 2) == 0 and sp.simplify(((2 / sp.E) * (x - sp.E) + 2).subs(x, 0)) == 0
     and "t = e" in PROBS["B2010-7"]["respuesta_oficial"],
     "cita B2010-7: la tangente a y = 2 log x (definida solo para x > 0: el origen no está en la curva) que pasa por el origen exige 2 log t = 2, t = e (clave oficial)")
# B2025-2: tangente común a dos curvas, dos abscisas de contacto
V.ok("common tangent" in enun("B2025-2") and "C_1" in enun("B2025-2") and "C_2" in enun("B2025-2"),
     "cita B2025-2: el inciso (2) pide la tangente común a dos curvas (dos abscisas de contacto)")
# B2023-1-4: tercera intersección por suma de raíces
fc = x**3 - 3 * x**2 + 1
V.ok(sp.solve(sp.Eq(3 + (-1) + x_3, 3), x_3) == [1] and fc.subs(x, 1) == -1 and fc.subs(x, 3) == 1 and fc.subs(x, -1) == -3
     and "(1, -1)" in PROBS["B2023-1-4"]["respuesta_oficial"].replace(r"\)", "").replace(r"\(", "").replace(" ", "").replace("(1,-1)", "(1, -1)"),
     "cita B2023-1-4: la tercera intersección de la cúbica con la recta sale de 3 + (−1) + x₃ = 3, x₃ = 1 (clave oficial (1, −1))")
# B2010-5: máximo de tan θ = (t + 3)/(t² + 1) con un parámetro, por la derivada
t5 = sp.Symbol("t5", real=True)
T5 = (t5 + 3) / (t5**2 + 1)
c5 = [r for r in sp.solve(sp.diff(T5, t5), t5) if -1 < r < 1]
V.ok(c5 == [sp.sqrt(10) - 3] and "\\sqrt{10} - 3" in PROBS["B2010-5"]["respuesta_oficial"],
     "cita B2010-5: tan θ = (t + 3)/(t² + 1) se maximiza en (−1, 1) en t = √10 − 3 (clave oficial)")
# B2017-2: b − a = 2b + 1/(2b) (producto constante 1) por MA–MG
b7 = sp.Symbol("b7", positive=True)
V.ok(sp.simplify((b7 - (-b7 - 1 / (2 * b7))) - (2 * b7 + 1 / (2 * b7))) == 0 and sp.simplify(2 * b7 * (1 / (2 * b7)) - 1) == 0
     and sp.solve(sp.Eq(2 * b7, 1 / (2 * b7)), b7) == [sp.Rational(1, 2)]
     and PROBS["B2017-2"]["clave"].replace(" ", "").endswith(r"\dfrac{4}{3}|\dfrac{1}{2}"),
     "cita B2017-2 (3): b − a = 2b + 1/(2b), suma de dos términos positivos de producto constante 1, mínima en b = 1/2 (clave oficial)")
# B2012-2: tangente en un punto de abscisa a y máximo del área S(a)
S12 = sp.Rational(1, 2) * (x + 1)**2 * sp.exp(-x)
V.ok("(a > -1)" in enun("B2012-2").replace("(a > -1)", "(a > -1)") and "tangent line" in enun("B2012-2")
     and sp.simplify(S12.subs(x, 1) - 2 / sp.E) == 0 and [r for r in sp.solve(sp.diff(S12, x), x) if r > -1] == [1]
     and r"\dfrac{2}{e}" in PROBS["B2012-2"]["respuesta_oficial"],
     "cita B2012-2: S(a) se maximiza en a = 1, con S = 2/e: la tangente en un punto de abscisa paramétrica y el extremo de una magnitud (clave oficial)")
# Herramientas citadas en la Solución y en la Discusión: todas pertenecen a semanas ya estudiadas
HERR = {r["codigo"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "herramientas.csv")}
V.ok(all(int(HERR[c_]["semana"]) < 6 for c_ in ("CAL.TANGEN", "TRI.ANGREC", "ALG.AMGM", "ALG.VIETA3", "CAL.EXTR"))
     and "B2006-3" in HERR["CAL.TANGEN"]["oficiales"].split() and PROBS["B2006-3"]["herramienta"] == "CAL.TANGEN"
     and (PROBS["B2006-3"]["semana"], PROBS["B2006-3"]["dia"]) == ("6", "6"),
     "datos: B2006-3 es de CAL.TANGEN (día 6.6); CAL.TANGEN, TRI.ANGREC, ALG.AMGM, ALG.VIETA3 y CAL.EXTR son de las semanas 1 a 4 y ya se estudiaron")
# Los oficiales citados están, en el plan, antes del día 6.6 o son posteriores y solo se nombra su idea (nunca su respuesta)
V.ok(all(int(PROBS[i_]["numero"]) < int(PROBS["B2006-3"]["numero"]) for i_ in ("B2010-7", "B2023-1-4", "B2010-5", "B2017-2", "B2012-2"))
     and int(PROBS["B2025-2"]["numero"]) > int(PROBS["B2006-3"]["numero"]),
     "citas: B2010-7, B2023-1-4, B2010-5, B2017-2 y B2012-2 son anteriores (números 98, 25, 101, 94, 56 < 102); B2025-2 (103) es posterior: se nombra solo su idea")

# =============================================================================================
# 3. Trampa (la fórmula errónea queda dentro de \Error; aquí el sentido)
# =============================================================================================
err = m1 - m2
V.ok(sp.simplify(err - sp.Rational(9, 2) * p**2) == 0 and sp.limit(err.subs(p, uu), uu, sp.oo) == sp.oo,
     "Trampa: m₁ − m₂ = 9p²/2 crece sin cota (sin máximo)")
V.ok(m1.subs(p, 1) == 6 and m2.subs(p, 1) == sp.Rational(3, 2) and sp.atan(sp.Rational(3, 2)) > sp.pi / 4
     and sp.atan(6) < sp.pi / 2 and tan_th.subs(p, 1) == sp.Rational(9, 20) < 1
     and err.subs(p, 1) == sp.Rational(9, 2) > 1,
     "Trampa, comprobación: con p = 1 las pendientes 6 y 3/2 dan inclinaciones entre 45° y 90° (θ < 45°, tan θ < 1); la fórmula correcta da 9/20 y la errónea 9/2")

# =============================================================================================
# 4. «Lo que te llevas»: hipótesis y contraejemplos
# =============================================================================================
# Regla 1: cúbica ax³ + bx² + cx + d, P(p, f(p)): la otra tangente toca en t = (1/2)(−b/a − p); coincide con p ⇔ p = −b/(3a)
g = a * x**3 + b * x**2 + c * x + d
tg = sp.diff(g, x).subs(x, t) * (x - t) + g.subs(x, t)
inter = sp.expand(g - tg)
V.ok(sp.expand(inter.coeff(x, 3)) == a and sp.expand(inter.coeff(x, 2)) == b,
     "regla 1: g(x) − tangente en t tiene los mismos a y b: raíces t, t y x₃ con 2t + x₃ = −b/a",
     en=None)
phi_g = sp.expand(g.subs(x, t) + sp.diff(g, x).subs(x, t) * (p - t) - g.subs(x, p))
cociente = sp.cancel(phi_g / (t - p)**2)
V.ok(sp.expand(phi_g - (t - p)**2 * cociente) == 0 and sp.solve(cociente, t) == [-(b + a * p) / (2 * a)],
     "regla 1: Φ(t) = −(t − p)²(2a t + b + a p): la otra tangente toca en t = (−b/a − p)/2")
V.ok(sp.solve(sp.Eq(-(b + a * p) / (2 * a), p), p) == [-b / (3 * a)],
     "regla 1: la otra tangente coincide con la de P solo si p = −b/(3a), el punto de inflexión")
gc = x**3 - 3 * x**2   # a = 1, b = −3: inflexión en x = 1
phi_c = sp.expand(gc.subs(x, t) + sp.diff(gc, x).subs(x, t) * (1 - t) - gc.subs(x, 1))
V.ok(sp.expand(phi_c + 2 * (t - 1)**3) == 0 and sp.diff(gc, x, 2).subs(x, 1) == 0,
     "regla 1, contraejemplo: con P en el punto de inflexión (x³ − 3x² en p = 1) la raíz es triple y no hay segunda tangente")
V.ok(sp.expand(phi_g.subs({a: 1, b: 0, c: 0, d: 0, p: 2}) + (t - 2)**2 * (2 * t + 2)) == 0
     and sp.diff(x**3, x).subs(x, -1) * (2 - (-1)) + (-1)**3 - 2**3 == 0,
     "regla 1: ejemplo x³ en p = 2: segunda tangente en t = −1 = (0 − 2)/2")
# Regla 2: tan θ = |(m₁ − m₂)/(1 + m₁m₂)|, con m₁m₂ ≠ −1; el valor absoluto se quita solo si se conocen los signos
def ang_agudo(ma, mb):
    """Ángulo agudo entre rectas de pendientes ma y mb (por las inclinaciones), en radianes."""
    d_ = abs(sp.atan(ma) - sp.atan(mb))
    return d_ if float(sp.N(d_ - sp.pi / 2, 30)) <= 1e-25 else sp.pi - d_


def tan_formula(ma, mb):
    return sp.Abs((ma - mb) / (1 + ma * mb))


V.ok(sp.simplify(sp.tan(ang_agudo(sp.Integer(2), sp.Rational(1, 2))) - sp.Rational(3, 4)) == 0
     and (sp.Rational(1, 2) - 2) / (1 + sp.Rational(1, 2) * 2) == sp.Rational(-3, 4)
     and tan_formula(sp.Integer(2), sp.Rational(1, 2)) == sp.Rational(3, 4),
     "regla 2: con m₁ = 2 y m₂ = 1/2 el ángulo agudo tiene tan = 3/4, pero (m₂ − m₁)/(1 + m₁m₂) = −3/4: hace falta el valor absoluto si no se sabe el orden")
V.ok(1 + 3 * sp.Rational(-1, 2) < 0 and (3 - sp.Rational(-1, 2)) / (1 + 3 * sp.Rational(-1, 2)) == -7
     and sp.atan(3) - sp.atan(sp.Rational(-1, 2)) > sp.pi / 2
     and abs(float(sp.N(sp.tan(ang_agudo(sp.Integer(3), sp.Rational(-1, 2))) - 7, 30))) < 1e-25,
     "regla 2: con m₁ = 3 y m₂ = −1/2 (1 + m₁m₂ < 0) la diferencia de inclinaciones es obtusa, el cociente da −7 y el ángulo agudo tiene tan = 7: el valor absoluto es necesario")
V.ok(1 + 2 * sp.Rational(-1, 2) == 0 and abs(float(sp.N(ang_agudo(sp.Integer(2), sp.Rational(-1, 2)) - sp.pi / 2, 30))) < 1e-25,
     "regla 2: m₁ = 2 y m₂ = −1/2 dan 1 + m₁m₂ = 0: rectas perpendiculares, la fórmula no se usa")
# Regla 3: λu/(μu² + ν) ≤ λ/(2√(μν)), con igualdad en u = √(ν/μ); es el máximo solo si ese u es admisible
lp, mp, np_ = sp.symbols("lp mp np_", positive=True)
V.ok(sp.simplify(lp * uu / (mp * uu**2 + np_) - lp / (mp * uu + np_ / uu)) == 0
     and sp.simplify(mp * uu + np_ / uu - 2 * sp.sqrt(mp * np_) - (sp.sqrt(mp) * uu - sp.sqrt(np_))**2 / uu) == 0
     and sp.solve(sp.Eq(mp * uu, np_ / uu), uu) == [sp.sqrt(np_ / mp)],
     "regla 3: λu/(μu² + ν) = λ/(μu + ν/u), y μu + ν/u − 2√(μν) = (√μ u − √ν)²/u ≥ 0 con igualdad en u = √(ν/μ)")
V.ok(sp.simplify(sp.Rational(9, 2) / (2 * sp.sqrt(sp.Integer(9) * 1)) - sp.Rational(3, 4)) == 0
     and sp.simplify(sp.Rational(9, 2) * uu / (9 * uu**2 + 1) - 9 * uu / (2 * (9 * uu**2 + 1))) == 0,
     "regla 3 aplicada: con u = p², λ = 9/2, μ = 9 y ν = 1, λ/(2√(μν)) = 3/4 y λu/(μu² + ν) es tan θ")
f3 = lambda z: z / (z**2 + 1)
V.ok(f3(sp.Integer(1)) == sp.Rational(1, 2) and f3(sp.Integer(2)) == sp.Rational(2, 5) and sp.Rational(2, 5) < sp.Rational(1, 2)
     and all(f3(z) < f3(sp.Integer(2)) for z in (3, 4, 10)),
     "regla 3, contraejemplo: u/(u² + 1) ≤ 1/2 con igualdad en u = 1, pero para u ≥ 2 el máximo es 2/5 < 1/2 (u = 1 no es admisible)")

# =============================================================================================
# 5. Prácticas (practica.tex) y sus soluciones (respuestas.tex)
# =============================================================================================
# Gemela: y = x³ + (3/4)x
fg = x**3 + sp.Rational(3, 4) * x
dfg = sp.diff(fg, x)
tgg = sp.expand(dfg.subs(x, t) * (x - t) + fg.subs(x, t))
V.confirmar("respuestas", "y", tgg)
V.ok(tgg == sp.expand((3 * t**2 + sp.Rational(3, 4)) * x - 2 * t**3) and dfg == 3 * x**2 + sp.Rational(3, 4),
     "gemela: f′(x) = 3x² + 3/4; tangente en t: (3t² + 3/4)x − 2t³",
     en=[("respuestas", "\\M{f'(x) = 3x^2 + \\dfrac{3}{4}}"), ("respuestas", "-3t^3 - \\frac{3}{4}t + t^3 + \\frac{3}{4}t = -2t^3")])
V.ok(sp.expand(fg - tgg) == x**3 - 3 * t**2 * x + 2 * t**3 and sp.expand(fg - tgg).coeff(x, 2) == 0
     and sp.expand(x**3 - 3 * t**2 * x + 2 * t**3 - (x - t)**2 * (x + 2 * t)) == 0,
     "gemela: corte x³ + (3/4)x = (3t² + 3/4)x − 2t³ ⇔ x³ − 3t²x + 2t³ = 0 = (x − t)²(x + 2t), sin término en x²",
     en=[("respuestas", "Corte con la curva"), ("respuestas", "\\M{x^3 - 3t^2 x + 2t^3 = 0}"), ("respuestas", "Raíces: $t$ (doble)")])
V.ok(sp.solve(sp.Eq(-2 * t, p), t) == [-p / 2], "gemela: x₃ = p ⇒ t = −p/2", en=("respuestas", "ese tercer punto, $x_3 = p$"))
V.confirmar("respuestas", "m_2", sp.simplify(dfg.subs(x, -p / 2)))
V.ok(sp.simplify(dfg.subs(x, -p / 2) - sp.Rational(3, 4) * (p**2 + 1)) == 0,
     "gemela: m₂ = f′(−p/2) = 3p²/4 + 3/4 = (3/4)(p² + 1)", en=("respuestas", "f'\\!\\left(-\\dfrac{p}{2}\\right)"))
V.confirmar("respuestas", "m_1", dfg.subs(x, p))
V.ok(dfg.subs(x, p) == 3 * p**2 + sp.Rational(3, 4), "gemela: m₁ = f′(p) = 3p² + 3/4", en=("respuestas", "tangente en $\\mathrm{P}$"))
mg1, mg2 = 3 * p**2 + sp.Rational(3, 4), sp.Rational(3, 4) * (p**2 + 1)
V.ok(sp.simplify(mg1 - mg2 - sp.Rational(9, 4) * p**2) == 0
     and sp.simplify(1 + mg1 * mg2 - (36 * p**4 + 45 * p**2 + 25) / 16) == 0
     and sp.simplify(mg1 * mg2 - sp.Rational(9, 4) * (p**2 + sp.Rational(1, 4)) * (p**2 + 1)) == 0
     and (mg1 - mg2).subs(p, pp).is_positive and mg2.subs(p, pp).is_positive and (1 + mg1 * mg2).subs(p, pp).is_positive,
     "gemela: m₁ − m₂ = 9p²/4 > 0, m₂ > 0 y 1 + m₁m₂ = (36p⁴ + 45p² + 25)/16 > 0",
     en=[("respuestas", "$m_1 - m_2 = \\dfrac{9}{4}\\,p^2$"),
         ("respuestas", "$m_1 m_2 = \\dfrac{9}{4}\\left(p^2 + \\dfrac{1}{4}\\right)(p^2 + 1)$"),
         ("respuestas", "$1 + m_1 m_2 = \\dfrac{36p^4 + 45p^2 + 25}{16}$")])
tang_g = sp.simplify((mg1 - mg2) / (1 + mg1 * mg2))
V.ok(sp.simplify(tang_g - 36 * p**2 / (36 * p**4 + 45 * p**2 + 25)) == 0
     and sp.simplify(sp.Rational(9, 4) * p**2 * 16 / (36 * p**4 + 45 * p**2 + 25) - 36 * p**2 / (36 * p**4 + 45 * p**2 + 25)) == 0,
     "gemela: tan θ = (9p²/4)·16/(36p⁴ + 45p² + 25) = 36p²/(36p⁴ + 45p² + 25)",
     en=[("respuestas", "\\Ini[(2)]{\\tan\\theta}"), ("respuestas", "\\frac{9}{4}p^2 \\cdot \\frac{16}{36p^4 + 45p^2 + 25}")])
V.ok(sp.simplify(36 * pp**2 / (36 * pp**4 + 45 * pp**2 + 25) - 36 / (36 * pp**2 + 45 + 25 / pp**2)) == 0,
     "gemela: tan θ = 36/(36p² + 45 + 25/p²) (dividir entre p² > 0)", en=("respuestas", "\\Ini[(3)]{\\tan\\theta}"))
V.ok(sp.simplify(36 * pp**2 + 25 / pp**2 - 60 - (6 * pp - 5 / pp)**2) == 0 and 2 * sp.sqrt(36 * 25) == 60
     and (36 * pp**2).is_positive and (25 / pp**2).is_positive,
     "gemela: 36p² + 25/p² ≥ 2√900 = 60, porque 36p² + 25/p² − 60 = (6p − 5/p)² ≥ 0",
     en=("respuestas", "MA--MG, producto constante $900$"))
V.ok(sp.Rational(36, 60 + 45) == sp.Rational(12, 35),
     "gemela: tan θ ≤ 36/(60 + 45) = 36/105 = 12/35", en=("respuestas", "denominador al menos $105$"))
V.ok(sp.solve(sp.Eq(36 * uu, 25 / uu), uu) == [sp.Rational(5, 6)] and sp.sqrt(sp.Rational(5, 6)) > 0
     and sp.simplify(tang_g.subs(p, sp.sqrt(sp.Rational(5, 6))) - sp.Rational(12, 35)) == 0
     and sp.solve(sp.Eq(36 * pp**2, 25 / pp**2), pp) == [sp.sqrt(sp.Rational(5, 6))],
     "gemela: igualdad en 36p² = 25/p² ⇔ p² = 5/6 (admisible) y allí tan θ = 12/35",
     en=("respuestas", "Igualdad si $36p^2 = \\dfrac{25}{p^2}$"))
V.ok(sp.simplify(tang_g - sp.Rational(12, 35) + 12 * (6 * p**2 - 5)**2 / (35 * (36 * p**4 + 45 * p**2 + 25)) ) == 0
     or sp.simplify(sp.Rational(12, 35) - tang_g - 12 * (6 * p**2 - 5)**2 / (35 * (36 * p**4 + 45 * p**2 + 25))) == 0,
     "gemela: 12/35 − tan θ = 12(6p² − 5)²/(35(36p⁴ + 45p² + 25)) ≥ 0 (contraste independiente)")
V.ok(sp.simplify(mg2 - sp.Rational(3, 2) * p**2) != 0 and sp.simplify(tang_g - 9 * p**2 / (2 * (9 * p**4 + 1))) != 0
     and sp.Rational(12, 35) != sp.Rational(3, 4),
     "gemela: ninguna respuesta coincide con la clave del oficial (3p²/2, 9p²/(2(9p⁴ + 1)), 3/4)")
V.ok(sp.simplify(tang_g.subs(p, 1) - sp.Rational(36, 106)) == 0 and (36 * 25) == 30**2 and (9 * 1) == 3**2,
     "gemela: producto constante perfecto (36·25 = 30²), como el 9·1 = 3² del oficial")
# «Si se obtuvo» m₂ = 3p² + 3/4: se tomó t = −p; f′ es par, pero la tangente en −p no pasa por P
V.ok(dfg.subs(x, -p) == dfg.subs(x, p) == 3 * p**2 + sp.Rational(3, 4)
     and sp.expand(fg.subs(x, -p) + dfg.subs(x, -p) * (p + p) - fg.subs(x, p)) == 4 * p**3
     and all(4 * z**3 != 0 for z in (sp.Rational(1, 2), 1, 3)),
     "gemela, «Si se obtuvo»: f′(−p) = f′(p) (f′ es par), pero la tangente en −p vale en x = p 4p³ más que f(p): es paralela a l₁ y no pasa por P")

# Variación: tan θ = 3/5 y θ = π/4 en y = 2x³
V.ok(sp.expand((45 * p**2 - 6 * (9 * p**4 + 1)) + 3 * (18 * p**4 - 15 * p**2 + 2)) == 0
     and sp.solve(sp.Eq(9 * pp**2 / (2 * (9 * pp**4 + 1)), sp.Rational(3, 5)), pp) in ([sp.sqrt(6) / 6, sp.sqrt(6) / 3], [sp.sqrt(6) / 3, sp.sqrt(6) / 6]),
     "variación: 9p²/(2(9p⁴ + 1)) = 3/5 ⇔ 45p² = 6(9p⁴ + 1) ⇔ 18p⁴ − 15p² + 2 = 0; soluciones p = √6/6 y √6/3",
     en=("respuestas", "\\tan\\theta = \\dfrac{9p^2}{2(9p^4 + 1)} = \\dfrac{3}{5} \\iff 45p^2 = 6\\,(9p^4 + 1)"))
V.ok(sp.expand((54 * uu**2 - 45 * uu + 6) / 3) == 18 * uu**2 - 15 * uu + 2 and sp.expand(45 * uu - 6 * (9 * uu**2 + 1)) == -(54 * uu**2 - 45 * uu + 6),
     "variación: 45u = 6(9u² + 1) ⇔ 54u² − 45u + 6 = 0 y, dividida entre 3, 18u² − 15u + 2 = 0 (u = p²)",
     en=("respuestas", "\\M{18u^2 - 15u + 2 = 0}"))
V.ok(sp.discriminant(18 * uu**2 - 15 * uu + 2, uu) == 81 and sp.sqrt(225 - 144) == 9
     and sorted(sp.solve(18 * uu**2 - 15 * uu + 2, uu)) == [sp.Rational(1, 6), sp.Rational(2, 3)]
     and sp.Rational(15 + 9, 36) == sp.Rational(2, 3) and sp.Rational(15 - 9, 36) == sp.Rational(1, 6),
     "variación: u = (15 ± √(225 − 144))/36 = (15 ± 9)/36: u = 2/3 o u = 1/6",
     en=[("respuestas", "\\M{u = \\dfrac{15 \\pm \\sqrt{225 - 144}}{36} = \\dfrac{15 \\pm 9}{36}}"),
         ("respuestas", "ambos positivos")])
V.ok(sp.sqrt(sp.Rational(2, 3)) == sp.sqrt(6) / 3 and sp.sqrt(sp.Rational(1, 6)) == sp.sqrt(6) / 6
     and sp.sqrt(6) / 6 > 0 and sp.sqrt(6) / 3 > 0,
     "variación: p = √(2/3) = √6/3 y p = √(1/6) = √6/6, ambos positivos",
     en=("respuestas", "\\M{p = \\sqrt{\\dfrac{2}{3}} = \\dfrac{\\sqrt{6}}{3}}"))
Tf = lambda z: 9 * z**2 / (2 * (9 * z**4 + 1))
V.ok(Tf(sp.sqrt(6) / 3) == sp.Rational(3, 5) and Tf(sp.sqrt(6) / 6) == sp.Rational(3, 5)
     and sp.Rational(9) * sp.Rational(2, 3) == 6 and 9 * sp.Rational(4, 9) == 4 and sp.Rational(6, 10) == sp.Rational(3, 5)
     and sp.Rational(3, 2) / (2 * sp.Rational(5, 4)) == sp.Rational(3, 5) and 9 * sp.Rational(1, 36) == sp.Rational(1, 4),
     "variación: con p² = 2/3, tan θ = 6/(2·5) = 3/5; con p² = 1/6, tan θ = (3/2)/(2·5/4) = 3/5",
     en=("respuestas", "Comprobación con $p^2 = \\dfrac{2}{3}$"))
V.ok(sp.Rational(3, 5) < sp.Rational(3, 4), "variación: 3/5 < 3/4 (el máximo), de modo que el valor es alcanzable (dos veces)")
V.ok(sp.expand(9 * uu - 2 * (9 * uu**2 + 1) + 18 * uu**2 - 9 * uu + 2) == 0 and sp.discriminant(18 * uu**2 - 9 * uu + 2, uu) == 81 - 144 == -63
     and sp.solve(sp.Eq(Tf(pp), 1), pp) == [],
     "variación: tan θ = 1 ⇔ 9p² = 2(9p⁴ + 1) ⇔ 18u² − 9u + 2 = 0, de discriminante 81 − 144 = −63 < 0: ninguna solución",
     en=[("respuestas", "\\tan\\theta = 1 \\iff 9p^2 = 2(9p^4 + 1)"), ("respuestas", "\\M{18u^2 - 9u + 2 = 0}, con $u = p^2$")])
V.ok(81 - 144 == -63 and sp.Rational(3, 4) < 1,
     "variación: discriminante −63 < 0, y también tan θ ≤ 3/4 < 1 por el inciso (3)",
     en=("respuestas", "Discriminante: $81 - 144 = -63 < 0$"))
V.ok(Tf(sp.Rational(2, 3)) == sp.Rational(18, 25) and Tf(sp.Rational(2, 3)) != sp.Rational(3, 5)
     and sp.Rational(4) / (sp.Rational(50, 9)) == sp.Rational(18, 25) and 9 * sp.Rational(16, 81) == sp.Rational(16, 9)
     and 2 * (sp.Rational(16, 9) + 1) == sp.Rational(50, 9),
     "variación, «Si se obtuvo»: con p = 2/3, tan θ = 4/(50/9) = 18/25 ≠ 3/5",
     en=("respuestas", "\\frac{4}{50/9} = \\frac{18}{25}"))
V.ok(sp.sqrt(6) / 6 != sp.Rational(3, 4) and sp.sqrt(6) / 3 != sp.Rational(3, 4) and V.fila["clave"].count("|") == 2,
     "variación: sus respuestas (√6/6, √6/3, «ninguno») no coinciden con la clave del oficial (3p²/2 | 9p²/(2(9p⁴ + 1)) | 3/4)")

# Transferencia: parábola y = x², T(t, t²), O origen
fT = x**2
V.ok(fT.subs(x, t) == t**2 and sp.diff(fT, x).subs(x, t) == 2 * t and sp.simplify((t**2 - 0) / (t - 0)) == t,
     "transferencia: T(t, t²) está en y = x²; pendiente de la tangente 2t y de OT t²/t = t")
V.confirmar("respuestas", "m_1", 2 * t)
V.confirmar("respuestas", "m_2", t)
V.ok(sp.simplify((2 * t - t) / (1 + 2 * t * t) - t / (2 * t**2 + 1)) == 0,
     "transferencia: tan θ = (2t − t)/(1 + 2t·t) = t/(2t² + 1): casillas ① = 2 y ② = 1",
     en=[("respuestas", "\\Sig{= \\dfrac{2t - t}{1 + 2t \\cdot t} = \\dfrac{t}{2t^2 + 1}}")])
V.ok((2 * t - t).subs(t, pp).is_positive and (1 + 2 * pp * pp).is_positive and (t.subs(t, pp)).is_positive,
     "transferencia: m₁ > m₂ > 0 y 1 + m₁m₂ = 1 + 2t² > 0: sin valor absoluto",
     en=[("respuestas", "$t > 0$: sin valor absoluto"), ("respuestas", "‖ángulo entre dos rectas")])
V.ok(sp.simplify(pp / (2 * pp**2 + 1) - 1 / (2 * pp + 1 / pp)) == 0,
     "transferencia: t/(2t² + 1) = 1/(2t + 1/t) (dividir entre t > 0)", en=("respuestas", "dividir entre $t > 0$"))
V.ok(sp.simplify(2 * pp + 1 / pp - 2 * sp.sqrt(2) - (sp.sqrt(2) * pp - 1)**2 / pp) == 0 and 2 * sp.sqrt(2 * 1) == 2 * sp.sqrt(2),
     "transferencia: 2t + 1/t ≥ 2√2 porque 2t + 1/t − 2√2 = (√2 t − 1)²/t ≥ 0",
     en=("respuestas", "MA--MG, producto constante $2$"))
V.ok(sp.simplify(1 / (2 * sp.sqrt(2)) - sp.sqrt(2) / 4) == 0, "transferencia: 1/(2√2) = √2/4",
     en=("respuestas", "casilla \\cnum{3}"))
tq = sp.sqrt(2) / 2
V.ok(sp.solve(sp.Eq(2 * pp, 1 / pp), pp) == [tq] and sp.solve(sp.Eq(pp**2, sp.Rational(1, 2)), pp) == [tq]
     and sp.sqrt(sp.Rational(1, 2)) == tq and sp.simplify(tq / (2 * tq**2 + 1) - sp.sqrt(2) / 4) == 0,
     "transferencia: 2t = 1/t ⇔ t² = 1/2 ⇔ t = √2/2 (admisible), y allí tan θ = √2/4",
     en=("respuestas", "casilla \\cnum{4}"))
V.ok(sp.simplify(sp.sqrt(2) / 4 - tq / (2 * tq**2 + 1)) == 0
     and sp.simplify(sp.sqrt(2) / 4 - t / (2 * t**2 + 1) - sp.sqrt(2) * (sp.sqrt(2) * t - 1)**2 / (4 * (2 * t**2 + 1))) == 0,
     "transferencia: √2/4 − tan θ = √2(√2t − 1)²/(4(2t² + 1)) ≥ 0 (contraste independiente)")
V.ok(sp.sqrt(2) / 4 != sp.Rational(3, 4) and sp.sqrt(2) / 2 != sp.Rational(3, 4) and sp.Integer(2) != sp.Rational(3, 4),
     "transferencia: ninguna respuesta (2, 1, √2/4, √2/2) coincide con la clave del oficial (el máximo √2/4 ≠ 3/4)")
V.ok(sp.limit(t, t, sp.oo) == sp.oo and (2 * t**2 + 1).subs(t, 1) == 3,
     "transferencia, «Si se obtuvo»: tan θ = t (solo el numerador) crece sin cota; el denominador 2t² + 1 es el que falta")
# Transferencia: la superficie es otra (parábola, no cúbica) y la idea es la misma (ángulo + MA–MG)

# Combinada (CAL.TANGEN + CAL.INFLEX): C: y = x³ − 3x², inflexión I(1, −2), otra tangente por P(p, f(p)) en t = (3 − p)/2
CBN = "respuestas:combinada"
v_ = V.simbolos("v_")[0]
fcb = x**3 - 3 * x**2
g_u = u**3 - 3 * u


def tang_en(fn, tt):
    """Tangente a fn en x = tt, como expresión en x."""
    return sp.expand(sp.diff(fn, x).subs(x, tt) * (x - tt) + fn.subs(x, tt))


V.ok(sp.expand(sp.diff(fcb, x) - (3 * x**2 - 6 * x)) == 0 and sp.expand(sp.diff(fcb, x, 2) - (6 * x - 6)) == 0,
     "combinada (1): f′ = 3x² − 6x y f″ = 6x − 6", en=(CBN, r"(1) \M{f'(x) = 3x^2 - 6x"))
V.ok(sp.solve(sp.Eq(sp.diff(fcb, x, 2), 0), x) == [1] and sp.diff(fcb, x, 2).subs(x, 0) < 0 < sp.diff(fcb, x, 2).subs(x, 2) and fcb.subs(x, 1) == -2,
     "combinada (1): f″ = 0 solo en x = 1, con cambio de signo (f″(0) < 0 < f″(2)), y f(1) = −2: inflexión I(1, −2)",
     en=(CBN, r"\M{f''(x) = 0 \iff x = 1}"))
V.ok(sp.expand((u + 1)**3 - 3 * (u + 1)**2 - (u**3 - 3 * u - 2)) == 0 and sp.expand(fcb.subs(x, u + 1) - (g_u - 2)) == 0
     and sp.Poly(sp.expand(fcb.subs(x, u + 1)), u).coeff_monomial(u**2) == 0 and sp.Poly(sp.expand(fcb), x).coeff_monomial(x**2) == -3,
     "combinada (1): con x = u + 1, f = u³ − 3u − 2 (se anula el término en u², que en x valía −3)",
     en=(CBN, r"Con $x = u + 1$"))
V.ok(sp.expand(g_u.subs(u, -u) + g_u) == 0 and sp.expand(fcb.subs(x, 1 + u) + fcb.subs(x, 1 - u) + 4) == 0
     and all(fcb.subs(x, 1 + w_) + fcb.subs(x, 1 - w_) == -4 for w_ in (sp.Rational(1, 2), 2, 5)),
     "combinada (1): f(x) + 2 = u³ − 3u es impar y f(1 + u) + f(1 − u) = −4 = 2·(−2): C es simétrica respecto de I",
     en=(CBN, r"$f(x) + 2 = u^3 - 3u$ es impar"))
V.ok(sp.expand(sp.diff(g_u, u).subs(u, v_) * (u - v_) + g_u.subs(u, v_) - ((3 * v_**2 - 3) * u - 2 * v_**3)) == 0
     and sp.simplify(tang_en(fcb, 1 + v_) - ((3 * v_**2 - 3) * (x - 1) - 2 * v_**3 - 2)) == 0,
     "combinada (2): la tangente en u = v a Y = u³ − 3u es Y = (3v² − 3)u − 2v³ (y coincide con la tangente de f en x = 1 + v, con Y = y + 2, u = x − 1)",
     en=(CBN, r"Con $Y = y + 2$, la curva es"))
V.ok(sp.expand(g_u - ((3 * v_**2 - 3) * u - 2 * v_**3) - (u**3 - 3 * v_**2 * u + 2 * v_**3)) == 0,
     "combinada (2): u³ − 3u = (3v² − 3)u − 2v³ ⇔ u³ − 3v²u + 2v³ = 0",
     en=[(CBN, r"Puntos comunes de la tangente y la curva:"), (CBN, r"\M{u^3 - 3v^2 u + 2v^3 = 0}")])
V.ok(sp.expand((u - v_)**2 * (u + 2 * v_) - (u**3 - 3 * v_**2 * u + 2 * v_**3)) == 0 and doble(u**3 - 3 * v_**2 * u + 2 * v_**3, u, v_),
     "combinada (2): u³ − 3v²u + 2v³ = (u − v)²(u + 2v), con u = v raíz doble (se anula con su derivada)",
     en=(CBN, r"\M{u^3 - 3v^2 u + 2v^3 = (u - v)^2 (u + 2v)}"))
V.ok(sp.expand((u - v_)**2 * (u + 2 * v_)).subs(u, -2 * v_) == 0 and v_ + v_ + (-2 * v_) == 0
     and sp.Poly(u**3 - 3 * v_**2 * u + 2 * v_**3, u).coeff_monomial(u**2) == 0,
     "combinada (2): la tercera raíz es u = −2v, y las tres raíces suman 0 porque no hay término en u²",
     en=(CBN, r"La tangente en $v$ vuelve a cortar la curva en $u = -2v$"))
v0 = -(p - 1) / 2
V.ok(sp.simplify(tang_en(fcb, 1 + v0).subs(x, p) - fcb.subs(x, p)) == 0 and sp.simplify(tang_en(fcb, 1 + (p - 1)).subs(x, p) - fcb.subs(x, p)) == 0
     and sp.simplify(-2 * v0 - (p - 1)) == 0,
     "combinada (2): P está en la tangente de contacto v = p − 1 (es l₁) y en la de v = −(p − 1)/2 (−2v = p − 1)",
     en=(CBN, r"Pasa por $\mathrm{P}$, de $u_{\mathrm{P}} = p - 1$"))
V.ok(sp.simplify(1 + v0 - (3 - p) / 2) == 0 and sp.simplify(1 - (p - 1) / 2 - (3 - p) / 2) == 0,
     "combinada (2): t = 1 + v = 1 − (p − 1)/2 = (3 − p)/2",
     en=(CBN, r"\M{t = 1 + v = 1 - \dfrac{p - 1}{2} = \dfrac{3 - p}{2}}"))
V.ok(sp.solve(sp.Eq((3 - p) / 2, p), p) == [1], "combinada (2): (3 − p)/2 = p ⇔ p = 1",
     en=(CBN, r"\M{\dfrac{3 - p}{2} = p \iff p = 1}"))
Phi_c = sp.expand(fcb.subs(x, t) + sp.diff(fcb, x).subs(x, t) * (p - t) - fcb.subs(x, p))
V.ok(sp.expand(Phi_c + (t - p)**2 * (2 * t + p - 3)) == 0 and sp.expand(Phi_c.subs(p, 1) + 2 * (t - 1)**3) == 0
     and all(sorted(sp.roots(sp.Poly(Phi_c.subs(p, pv), t)).keys()) == sorted({pv, sp.Rational(3 - pv, 2)}) and sp.Rational(3 - pv, 2) != pv for pv in (-1, 0, 2, 3, 5)),
     "combinada (2): Φ(t) = f(t) + f′(t)(p − t) − f(p) = −(t − p)²(2t + p − 3): raíces p (doble) y (3 − p)/2, distintas si p ≠ 1 (cinco valores); si p = 1, Φ = −2(t − 1)³ y solo hay t = 1",
     en=(CBN, r"Si $p \neq 1$ hay exactamente una tangente distinta de $l_1$"))
m2c = sp.diff(fcb, x).subs(x, (3 - p) / 2)
V.ok(sp.simplify(m2c - (3 * p**2 - 6 * p - 9) / 4) == 0 and sp.simplify(3 * v0**2 - 3 - m2c) == 0,
     "combinada (3): f′((3 − p)/2) = (3p² − 6p − 9)/4 (también como g′(v) = 3v² − 3 con v = −(p − 1)/2)",
     en=(CBN, r"(3) La otra tangente toca en $t = \dfrac{3 - p}{2}$"))
V.ok(sp.expand(3 * p**2 - 6 * p - 9 - 3 * (p - 3) * (p + 1)) == 0 and sorted(sp.solve(sp.Eq(m2c, 0), p)) == [-1, 3]
     and sp.expand((p**2 - 2 * p - 3) - (p - 3) * (p + 1)) == 0,
     "combinada (3): 3p² − 6p − 9 = 3(p − 3)(p + 1) = 0 ⇔ p = 3 o p = −1",
     en=[(CBN, r"La pendiente es nula si"), (CBN, r"\M{p^2 - 2p - 3 = (p - 3)(p + 1) = 0}")])
V.ok(fcb.subs(x, 3) == 0 and fcb.subs(x, -1) == -4 and sp.Rational(3 - 3, 2) == 0 and sp.Rational(3 + 1, 2) == 2
     and sp.diff(fcb, x).subs(x, 3) == 9 and sp.diff(fcb, x).subs(x, -1) == 9,
     "combinada (3): P(3, 0) y P(−1, −4), con contacto en t = 0 y t = 2; la tangente en P tiene pendiente 9 ≠ 0 (es otra tangente, no la horizontal)",
     en=(CBN, r"Con $p = 3$ y $p = -1$"))
V.ok(sorted(sp.solve(sp.diff(fcb, x), x)) == [0, 2] and fcb.subs(x, 0) == 0 and fcb.subs(x, 2) == -4
     and sorted(sp.roots(sp.Poly(fcb, x)).items()) == [(0, 2), (3, 1)] and sp.factor(fcb + 4) == (x - 2)**2 * (x + 1),
     "combinada (3), comprobación: las tangentes horizontales de C son y = 0 (raíz doble x = 0, otra raíz x = 3) e y = −4 (x³ − 3x² + 4 = (x − 2)²(x + 1), otra raíz x = −1)",
     en=(CBN, r"Comprobación: $f(0) = f'(0) = 0$"))
V.ok(sp.diff(fcb, x).subs(x, sp.Rational(-3, 2)) == sp.Rational(63, 4) and sp.Rational(63, 4) != 0 and sp.diff(fcb, x).subs(x, 0) == 0,
     "combinada, «Si se obtuvo t = −p/2»: con p = 3 da t = −3/2, donde f′ = 63/4 ≠ 0; el contacto correcto es t = 0, con f′ = 0")
resp_c = (Path(__file__).resolve().parent / "respuestas.tex").read_text(encoding="utf-8")
bloque_c = resp_c[resp_c.index(r"\begin{SolucionPractica}{combinada}"):]
V.ok(len(re.findall(r"\\Pista\{", bloque_c)) == 3 and r"\mathrm{I}(1, -2)$ y $f(x) = u^3 - 3u - 2$" in bloque_c
     and r"x = \dfrac{3 - p}{2}$ y solo coincide con $l_1$ si $p = 1$" in bloque_c and r"$\mathrm{P}(3, 0)$ y $\mathrm{P}(-1, -4)$" in bloque_c,
     "respuestas.tex, combinada: tres pistas y la respuesta impresa (I(1, −2), f = u³ − 3u − 2, t = (3 − p)/2, p = 1, P(3, 0) y P(−1, −4)) son las calculadas")
claves_all = [re.sub(r"\s+", "", cc.replace(r"\dfrac", r"\frac")) for r_ in PROBS.values() for cc in r_["clave"].split(" | ")]
V.ok(r"\frac{3-p}{2}" not in claves_all and "(1,-2)" not in claves_all and "(3,0)" not in claves_all and "(-1,-4)" not in claves_all,
     "combinada: ninguna de sus respuestas ((1, −2), (3 − p)/2, (3, 0), (−1, −4)) es una casilla de la clave de un oficial")

V.fin()
