"""Verificación del día 7 de la semana 2 (dia7.tex y respuestas_dia7.tex).

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos de cada problema del mixto (bien puestos, respuesta única y limpia);
  2. la confirmación independiente de cada resultado declarado (V.confirmar);
  3. las comprobaciones explícitas de los renglones que la máquina no resuelve sola, con en=(archivo, fragmento);
  4. que ningún problema del mixto dé la respuesta de un oficial (V.fila es la fila del día 7 en datos/dias.csv).
Modelo de estilo: contenido/semanas/semana_01/verificar.py.

Los cuatro problemas del mixto:
  1. y = 3x + k corta y = x³ − 7x² + px + 5 (k, p ∈ ℚ) en x = 2 + √5: p = 14, abscisa racional 3
                                                               (ALG.PMIN; ALG.VIETA3)
  2. (a−2)x + y − z = 0, x + (a−2)y − z = 0, 2x + 2y + (a+3)z = 0 con a > 0 y (x,y,z) ≠ 0:
     a = 3, coeficiente de x² en (x² + a/x)⁴ = 54             (ALG.SISH; ALG.BINOM)
  3. ab − 3a + 2b = 42 en enteros: 18 pares; suma de b con b > 3 = 118
                                                               (ALG.ENT; ALG.DIV)
  4. 4ˣ − 2ˣ⁺² − 12 = 0 ⇒ 3x + 2 log₂(4/(3√3)) = 7             (EXP.ECEXP; LOG.PROP)
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun as C  # noqa: E402

V = Item(__file__)
x, a, b, p, k, t = V.simbolos("x a b p k t")
alpha, u, v = V.simbolos("alpha u v")
R = sp.S.Reals
r5 = sp.sqrt(5)


def cero(expr):
    """expr = 0 exactamente (simplificación o 40 cifras)."""
    e = sp.simplify(expr)
    return e == 0 or (e.is_number and abs(sp.N(e, 40)) < sp.Float("1e-30"))


# =============================================================================================
# 0. Datos del día 7: los dos oficiales en frío, semana.json y el texto de los cuatro enunciados
# =============================================================================================
V.ok(V.fila["semana"] == "2" and V.fila["dia"] == "7" and V.fila["en_frio"].split() == ["B2020-1-4", "B2012-1-3"],
     "el día 7 de la semana 2 tiene los dos oficiales en frío B2020-1-4 y B2012-1-3")
sem_json = json.loads((Path(__file__).parent / "semana.json").read_text(encoding="utf-8"))
V.ok(sem_json.get("semana") == 2
     and len(str(sem_json.get("titulo", "")).split()) <= 6
     and "problema largo" in sem_json.get("presentacion", "")
     and "no todos los días abren con herramienta" in sem_json.get("presentacion", "")
     and set((sem_json.get("dias") or {}).keys()) == {"1", "2", "3", "4", "5", "6"}
     and all(len(str(sem_json["dias"][str(d)]).split()) <= 6 for d in range(1, 7))
     and sem_json.get("estado") == "terminado",
     "semana.json: título ≤ 6 palabras, presentación fiel, días 1..6 propios ≤ 6 palabras y estado «terminado»")

dia7 = (Path(__file__).parent / "dia7.tex").read_text(encoding="utf-8")
mixto = re.search(r"\\begin\{Mixto\}(.*?)\\end\{Mixto\}", dia7, re.S).group(1)
V.ok(len(re.findall(r"\\Intercalado\{", mixto)) == 4, "el mixto lleva cuatro problemas intercalados")
esencial = re.search(r"\\begin\{LoEsencial\}(.*?)\\end\{LoEsencial\}", dia7, re.S).group(1)
n_esencial = len(re.findall(r"\\Esencial\{", esencial))
V.ok(9 <= n_esencial <= 10 and r"\dfrac" not in dia7,
     f"«Lo esencial» lleva {n_esencial} reglas (9–10) y dia7.tex no usa \\dfrac fuera de Cuenta")
V.ok(r"\deg D \ge 1" in esencial and r"\deg r < n" in esencial and "u, v \\in \\mathbb{Q}" in esencial
     and "a \\neq 0" in esencial and r"\alpha \neq 0" in esencial and "D > 0" in esencial
     and "entero $n \\ge 0$" in esencial and "0 \\le k \\le n" in esencial
     and "p_i$ primos distintos, $a_i \\ge 1$" in esencial
     and "enteros $p, q, r$ con $k = r + pq \\neq 0$" in esencial and "$ab - qa - pb = r$ si y solo si $(a - p)(b - q) = k$" in esencial
     and "$2\\,\\tau(\\lvert k \\rvert)$ divisores" in esencial and "con $\\tau$ el número de divisores positivos" in esencial and "\\cdots + p_i^{a_i}) = \\prod (p_i^{a_i + 1} - 1)/(p_i - 1)" in esencial
     and "con multiplicidad, de modo que la tangencia cuenta doble, y complejas si las hay" in esencial and "las reales son las abscisas de los puntos comunes" in esencial and "si dos son reales, la tercera" in esencial
     and "$A$ real y cuadrada" in esencial and "discriminante $D > 0$" in esencial
     and "$k$ asignado al mismo sumando" in esencial and "su coeficiente es $0$" in esencial
     and "irracional y raíz de una cuadrática racional" in esencial
     and "enteros positivos $x < y < z$" in esencial and "entero $g \\ge 1$" in esencial and "\\operatorname{mcd}(m, n) = 1" in esencial
     and "a > 0$ con $a \\neq 1$" in esencial and "t > 0$" in esencial
     and "b > 0$ ($b \\neq 1$), $x, y > 0$ y $r \\in \\mathbb{R}$" in esencial and r"\log_b b^r = r" in esencial
     and r"\log_{b^k}" not in esencial,
     "«Lo esencial» incluye todas las hipótesis exactas de las 9 herramientas de la semana")
# Reglas del día 7 que repiten fórmulas de la Herramienta con su mismo convenio (ALG.ENT, ALG.DIV, ALG.BINOM)
_a, _b, _p, _q, _r, _al, _be, _X = sp.symbols("a b p q r alpha beta X")
V.ok(sp.expand((_a - _p) * (_b - _q) - _p * _q - (_a * _b - _q * _a - _p * _b)) == 0
     and sp.simplify(((_a - _p) * (_b - _q)).subs(_a, _p + (_r + _p * _q) / (_b - _q)) - (_r + _p * _q)) == 0,
     "ALG.ENT: ab − qa − pb = r ⇔ (a − p)(b − q) = r + pq, y a = p + k/(b − q)")
# Regla 7 del día 7: las soluciones enteras son exactamente 2·τ(|k|) (una por divisor ± de k)
def _n_sol_ent(pp, qq, rr):
    kk = rr + pp * qq
    return sum(1 for bb in range(qq - abs(kk), qq + abs(kk) + 1) if bb != qq
               for aa in [pp + kk // (bb - qq)] if kk % (bb - qq) == 0 and aa * bb - qq * aa - pp * bb == rr)
V.ok(all(_n_sol_ent(pp, qq, rr) == 2 * len(sp.divisors(abs(rr + pp * qq)))
         for pp in range(-3, 4) for qq in range(-3, 4) for rr in range(-20, 21) if rr + pp * qq != 0)
     and _n_sol_ent(-2, 3, 42) == 2 * len(sp.divisors(36)) == 18,
     "regla 7 del día 7: ab − qa − pb = r tiene exactamente 2·τ(|k|) soluciones enteras (k = r + pq ≠ 0; τ(1) = 1 incluido)")
V.ok(all(sum(sp.divisors(m)) == sp.prod([sum(pp ** j for j in range(e + 1)) for pp, e in sp.factorint(m).items()])
         == sp.prod([(pp ** (e + 1) - 1) // (pp - 1) for pp, e in sp.factorint(m).items()]) for m in range(2, 600)),
     "ALG.DIV: σ(n) = ∏ (1 + p + ⋯ + p^a) = ∏ (p^(a+1) − 1)/(p − 1), para 2 ≤ n < 600")
V.ok(all(sp.expand((_al * _X ** 2 + _be * _X ** -1) ** n_ - sum(sp.binomial(n_, k_) * _al ** (n_ - k_) * _be ** k_
                                                              * _X ** (2 * (n_ - k_) - k_) for k_ in range(n_ + 1))) == 0
         for n_ in range(0, 7)),
     "ALG.BINOM: T_{k+1} = C(n, k) α^(n−k) β^k x^(p(n−k) + qk), con p = 2 y q = −1")
for dato in (r"y = 3x + k", r"y = x^3 - 7x^2 + px + 5", r"2 + \sqrt{5}",
             r"(a - 2)x + y - z = 0", r"2x + 2y + (a + 3)z = 0", r"\bigl(x^2 + \frac{a}{x}\bigr)^4",
             r"ab - 3a + 2b = 42", r"b > 3",
             r"4^x - 2^{x+2} - 12 = 0", r"3x + 2\log_2 \frac{4}{3\sqrt{3}}"):
    V.ok(dato in mixto, f"el enunciado del mixto contiene «{dato}»")

# =============================================================================================
# 1. Mixto 1: y = 3x + k corta y = x³ − 7x² + px + 5 en x = 2 + √5 ⇒ p = 14, k = 2, x₃ = 3
# =============================================================================================
f1 = x**3 - 7 * x**2 + p * x + 5
l1 = 3 * x + k
P1 = sp.expand(f1 - l1)
al0 = 2 + r5
m1 = sp.expand((x - (2 + r5)) * (x - (2 - r5)))
V.ok(sp.expand(m1 - (x**2 - 4 * x - 1)) == 0 and cero((al0 - 2)**2 - 5) and cero(al0**2 - 4 * al0 - 1),
     "polinomio mínimo de α = 2 + √5: (α − 2)² = 5 ⇔ α² − 4α − 1 = 0",
     en=[("respuestas_dia7", r"\alpha = 2 + \sqrt{5} \implies (\alpha - 2)^2 = 5"),
         ("respuestas_dia7", r"\Ini{\alpha^2}{= 4\alpha + 1}")])
V.ok(cero(al0**3 - (al0 * (4 * al0 + 1))) and cero(al0 * (4 * al0 + 1) - (4 * (4 * al0 + 1) + al0))
     and cero((4 * (4 * al0 + 1) + al0) - (17 * al0 + 4)),
     "reducción de α³: α³ = α(4α + 1) = 4(4α + 1) + α = 17α + 4",
     en=("respuestas_dia7", r"\Ini{\alpha^3}{= \alpha(4\alpha + 1)"))
q1, r1 = sp.div(P1, x**2 - 4 * x - 1, x)
V.ok(sp.expand(P1 - ((x**2 - 4 * x - 1) * (x - 3) + (p - 14) * x + (2 - k))) == 0
     and sp.expand(r1 - ((p - 14) * x + (2 - k))) == 0
     and sp.expand((17 * alpha + 4) - 7 * (4 * alpha + 1) + (p - 3) * alpha + (5 - k) - ((p - 14) * alpha + (2 - k))) == 0,
     "P(α) = (17α + 4) − 7(4α + 1) + (p − 3)α + (5 − k) = (p − 14)α + (2 − k)",
     en=[("respuestas_dia7", r"La ecuación de corte es $P(x) = x^3 - 7x^2 + (p - 3)x + (5 - k) = 0$"),
         ("respuestas_dia7", r"\Ini{P(\alpha)}{= (17\alpha + 4) - 7(4\alpha + 1)"),
         ("respuestas_dia7", r"\Sig{= (p - 14)\alpha + (2 - k) = 0}")])
sol_pk = sp.solve([p - 14, 2 - k], [p, k], dict=True)
V.ok(sol_pk == [{p: 14, k: 2}], "unicidad de uα + v = 0 (u, v ∈ ℚ) obliga p = 14 y k = 2",
     en=("respuestas_dia7", r"Como $\alpha$ es irracional y $p, k$ son racionales"))
P1_sub = P1.subs({p: 14, k: 2})
V.ok(sp.expand(P1_sub - (x**2 - 4 * x - 1) * (x - 3)) == 0,
     "con p = 14, k = 2: P(x) = (x² − 4x − 1)(x − 3)",
     en=("respuestas_dia7", r"De aquí $p = 14$ y $k = 2$, luego $P(x) = (x^2 - 4x - 1)(x - 3)$"))
raices1 = sp.solve(sp.Eq(P1_sub, 0), x)
V.ok(set(raices1) == {2 + r5, 2 - r5, 3}
     and cero((2 + r5) + (2 - r5) - 4) and 4 + 3 == 7 and sum(raices1) == 7,
     "Vieta en P(x): las raíces 2 ± √5 suman 4 y la abscisa racional es x₃ = 7 − 4 = 3",
     en=[("respuestas_dia7", r"Las raíces irracionales $2 \pm \sqrt{5}$ suman $4$"),
         ("respuestas_dia7", r"Luego la abscisa racional de corte es $x_3 = 3$")])
V.ok(f1.subs({p: 14, x: 3}) == 27 - 63 + 42 + 5 == 11 and l1.subs({k: 2, x: 3}) == 9 + 2 == 11,
     "comprobación en x = 3: cúbica 27 − 63 + 42 + 5 = 11 y recta 9 + 2 = 11",
     en=("respuestas_dia7", r"Comprobación: en $x = 3$, la cúbica da"))
# Si se obtuvo p = 11: f(α) = 0 sin restar 3x
V.ok(sp.expand((17 * alpha + 4) - 7 * (4 * alpha + 1) + p * alpha + 5 - ((p - 11) * alpha + 2)) == 0
     and sp.expand(f1.subs(x, alpha) - (3 * alpha + k) - ((p - 14) * alpha + (2 - k))).subs(alpha**2, 4 * alpha + 1) != 0
     or sp.simplify(((17 * al0 + 4) - 7 * (4 * al0 + 1) + 11 * al0 + 5)) == 2,
     "mixto 1, «Si se obtuvo p = 11»: sin restar 3x queda (p − 11)α + 2 = 0 (en la cúbica sin término en k)")
V.ok(sp.expand(sp.div(f1, x**2 - 4 * x - 1, x)[1] - ((p - 11) * x + 2)) == 0
     and sp.expand(sp.div(f1 - k, x**2 - 4 * x - 1, x)[1] - ((p - 11) * x + (2 - k))) == 0,
     "mixto 1, «Si se obtuvo p = 11»: olvidar −3x en y = 3x + k deja resto (p − 11)x + (2 − k) (f_p=11 no corta la recta en 2 + √5)")
V.confirmar("respuestas_dia7", "p", sol_pk[0][p])
V.confirmar("respuestas_dia7", "k", sol_pk[0][k])
V.confirmar("respuestas_dia7", "x_3", sp.Integer(3))

# =============================================================================================
# 2. Mixto 2: sistema homogéneo (a − 2)x + y − z = 0, x + (a − 2)y − z = 0, 2x + 2y + (a + 3)z = 0
#             (a > 0) ⇒ a = 3; coeficiente de x² en (x² + a/x)⁴ = 54
# =============================================================================================
A2 = sp.Matrix([[a - 2, 1, -1], [1, a - 2, -1], [2, 2, a + 3]])
A2_f = A2.copy()
A2_f[0, :] = A2[0, :] - A2[1, :]
V.ok(list(A2_f.row(0)) == [a - 3, -(a - 3), 0],
     "F₁ − F₂ = (a − 3, −(a − 3), 0)",
     en=("respuestas_dia7", r"Restando la fila 2 de la fila 1 queda"))
A2_red = sp.Matrix([[1, -1, 0], [1, a - 2, -1], [2, 2, a + 3]])
det_red = sp.expand((a - 2) * (a + 3) + 2 + (a + 3) + 2)
det_A2 = sp.factor(A2.det())
V.ok(sp.expand(A2.det() - (a - 3) * A2_red.det()) == 0
     and sp.expand(A2_red.det() - det_red) == 0
     and sp.expand(det_red - (a + 1)**2) == 0
     and det_A2 == (a - 3) * (a + 1)**2,
     "det A = (a − 3)(a² + 2a + 1) = (a − 3)(a + 1)²",
     en=[("respuestas_dia7", r"El sistema tiene solución $(x, y, z) \neq (0, 0, 0) \iff \det A = 0$"),
         ("respuestas_dia7", r"\M{\det A = (a - 3)\det\begin{pmatrix}"),
         ("respuestas_dia7", r"\SigA{= (a - 3)\bigl[(a - 2)(a + 3) + 2 + (a + 3) + 2\bigr]}"),
         ("respuestas_dia7", r"\SigA{= (a - 3)(a^2 + 2a + 1) = (a - 3)(a + 1)^2}")])
raices_a = sp.solveset(sp.Eq(det_A2, 0), a, R)
a_pos = [v0 for v0 in raices_a if v0 > 0]
V.ok(raices_a == sp.FiniteSet(-1, 3) and a_pos == [3] and A2.subs(a, 3).nullspace() != [],
     "det A = 0 ⇔ a ∈ {−1, 3}; con a > 0, única solución a = 3",
     en=("respuestas_dia7", r"$\det A = 0 \iff a = 3$ o $a = -1$; como $a > 0$"))
expr_bin = (x**2 + 3 / x)**4
k_exp_sol = sp.solve(sp.Eq(8 - 3 * k, 2), k)
coef_x2 = sp.expand(expr_bin).coeff(x, 2)
term_k = sp.binomial(4, 2) * (3**2)
V.ok(k_exp_sol == [2] and term_k == 6 * 9 == 54 and coef_x2 == 54,
     "en (x² + 3/x)⁴: 8 − 3k = 2 ⇔ k = 2, y el coeficiente de x² es C(4,2)·3² = 6·9 = 54",
     en=[("respuestas_dia7", r"En $\bigl(x^2 + \frac{3}{x}\bigr)^4$, el término general es"),
         ("respuestas_dia7", r"Exponente $2$: $8 - 3k = 2 \iff k = 2$"),
         ("respuestas_dia7", r"El coeficiente de $x^2$ es $\binom{4}{2}\,3^2 = 6 \cdot 9 = 54$")])
V.ok(sp.binomial(4, 2) * 3 == 18 and 18 != 54,
     "mixto 2, «Si se obtuvo 18»: C(4, 2)·3 = 18 omite elevar 3 a la potencia k = 2")
V.confirmar("respuestas_dia7", "a", a_pos[0])
V.confirmar("respuestas_dia7", "k_exp", k_exp_sol[0])
V.confirmar("respuestas_dia7", "coef", coef_x2)

# =============================================================================================
# 3. Mixto 3: ab − 3a + 2b = 42 en enteros ⇒ 18 pares; suma de b con b > 3 es 118
# =============================================================================================
V.ok(sp.expand((a + 2) * (b - 3) - 36 - (ab_expr := a * b - 3 * a + 2 * b - 42)) == 0
     and sp.expand(a * (b - 3) + 2 * (b - 3) - (42 - 6) - ab_expr) == 0,
     "ab − 3a + 2b = 42 ⇔ a(b − 3) + 2(b − 3) = 42 − 6 ⇔ (a + 2)(b − 3) = 36",
     en=[("respuestas_dia7", r"ab - 3a + 2b = 42 \iff a(b - 3) + 2(b - 3) = 42 - 6"),
         ("respuestas_dia7", r"\M{(a + 2)(b - 3) = 36}")])
V.ok(sp.factorint(36) == {2: 2, 3: 2}, "36 = 2² · 3²",
     en=("respuestas_dia7", r"\M{36 = 2^2 \cdot 3^2}"))
divs_pos = sp.divisors(36)
divs_all = [-d for d in reversed(divs_pos)] + divs_pos
pares3 = [(36 // d - 2, d + 3) for d in divs_all]
V.ok(all(a0 * b0 - 3 * a0 + 2 * b0 == 42 for a0, b0 in pares3)
     and len(divs_pos) == (2 + 1) * (2 + 1) == 9
     and len(pares3) == 2 * len(divs_pos) == 18,
     "τ(36) = (2+1)(2+1) = 9 divisores positivos y 2τ(36) = 18 pares enteros (a, b)",
     en=[("respuestas_dia7", r"Número de divisores positivos: $\tau(36) = (2 + 1)(2 + 1) = 9$"),
         ("respuestas_dia7", r"Cada divisor $d \mid 36$"),
         ("respuestas_dia7", r"En total hay $2\tau(36) = 18$ pares enteros $(a, b)$")])
sigma36 = (1 + 2 + 4) * (1 + 3 + 9)
b_gt3 = [b0 for _, b0 in pares3 if b0 > 3]
V.ok(sigma36 == 7 * 13 == 91 and sum(divs_pos) == 91
     and sigma36 + 3 * len(divs_pos) == 91 + 27 == 118
     and b_gt3 == [4, 5, 6, 7, 9, 12, 15, 21, 39] and sum(b_gt3) == 118,
     "σ(36) = 7·13 = 91 y suma de b > 3: σ(36) + 3τ(36) = 91 + 27 = 118",
     en=[("respuestas_dia7", r"Para $b > 3$, $d = b - 3 > 0$; suma de estos divisores:"),
         ("respuestas_dia7", r"La suma de los $9$ valores de $b = d + 3$"),
         ("respuestas_dia7", r"Comprobación: $d \in \{1, 2, 3, 4, 6, 9, 12, 18, 36\}$")])
V.ok((-3) * (-33) - 3 * (-3) + 2 * (-33) == 42 and (-3 + 2) * (-33 - 3) == (-1) * (-36) == 36,
     "mixto 3, «Si se obtuvo 9 pares»: (−3, −33) cumple (−1)(−36) = 36 y ab − 3a + 2b = 42")
V.confirmar("respuestas_dia7", "tau_36", sp.Integer(len(divs_pos)))
V.confirmar("respuestas_dia7", "n_pares", sp.Integer(len(pares3)))
V.confirmar("respuestas_dia7", "sigma_36", sp.Integer(sigma36))
V.confirmar("respuestas_dia7", "suma_b", sp.Integer(sum(b_gt3)))

# =============================================================================================
# 4. Mixto 4: 4ˣ − 2ˣ⁺² − 12 = 0 ⇒ x = log₂ 6 ⇒ 3x + 2 log₂(4/(3√3)) = 7
# =============================================================================================
ec4 = 4**x - 2**(x + 2) - 12
ec4_t = t**2 - 4 * t - 12
V.ok(sp.simplify(ec4.subs(x, sp.log(t, 2)) - ec4_t) == 0
     and sp.expand(ec4_t - (t - 6) * (t + 2)) == 0,
     "4ˣ − 2ˣ⁺² − 12 = (2ˣ)² − 4·2ˣ − 12 = (t − 6)(t + 2)",
     en=[("respuestas_dia7", r"4^x - 2^{x+2} - 12 = (2^x)^2 - 4 \cdot 2^x - 12 = 0"),
         ("respuestas_dia7", r"Sea $t = 2^x > 0$: $t^2 - 4t - 12 = (t - 6)(t + 2) = 0$")])
sol_t4 = sp.solve(sp.Eq(ec4_t, 0), t)
x4_real = sp.solve(sp.Eq(ec4, 0), x, domain=R)
V.ok(set(sol_t4) == {-2, 6} and x4_real == [sp.log(6) / sp.log(2)],
     "única raíz t > 0 es t = 6, luego x = log₂ 6",
     en=("respuestas_dia7", r"Como $t > 0$, se descarta $t = -2$"))
arg_frac = sp.Rational(4, 3) / sp.sqrt(3)
val4 = 3 * x4_real[0] + 2 * sp.log(arg_frac, 2)
V.ok(cero(val4 - 7)
     and 6**3 == 216 and sp.simplify(arg_frac**2) == sp.Rational(16, 27)
     and sp.Rational(216 * 16, 27) == 8 * 16 == 128 == 2**7
     and cero(3 * (1 + sp.log(3, 2)) + (4 - 3 * sp.log(3, 2)) - 7),
     "3 log₂ 6 + 2 log₂(4/(3√3)) = log₂(216 · 16/27) = log₂ 128 = 7",
     en=[("respuestas_dia7", r"\Ini{3x + 2\log_2 \dfrac{4}{3\sqrt{3}}}{= 3\log_2 6 + 2\log_2 \dfrac{4}{3\sqrt{3}}}"),
         ("respuestas_dia7", r"\Sig{= \log_2 6^3 + \log_2\!\left[\left(\dfrac{4}{3\sqrt{3}}\right)^2\right]}"),
         ("respuestas_dia7", r"\Sig{= \log_2 216 + \log_2 \dfrac{16}{27}}"),
         ("respuestas_dia7", r"\Sig{= \log_2\left(216 \cdot \dfrac{16}{27}\right) = \log_2(8 \cdot 16)}"),
         ("respuestas_dia7", r"\Sig{= \log_2 128 = \log_2 2^7 = 7}"),
         ("respuestas_dia7", r"Comprobación: $x = 1 + \log_2 3$")])
V.ok(cero(3 * sp.log(3, 2) + 2 * sp.log(arg_frac, 2) - 4),
     "mixto 4, «Si se obtuvo 4»: usar log₂ 6 = log₂ 2 · log₂ 3 = log₂ 3 reduce 7 a 4")
V.confirmar("respuestas_dia7", "t", sp.Integer(6))
V.confirmar("respuestas_dia7", "x_sol", sp.log(6, 2))

# =============================================================================================
# 5. Ningún problema del mixto da la respuesta de un oficial (sin bypass)
# =============================================================================================
def _norm_clave(s):
    return re.sub(r"\s+", "", str(s)).replace(r"\dfrac", r"\frac")


claves = [(r["id"], [c.strip() for c in r["clave"].split(" | ")]) for r in C.leer_csv(C.DATOS / "problemas.csv")]
V.ok(len(claves) == 125, f"se comparan las 125 claves oficiales ({len(claves)})")

comprobaciones_resp = {
    1: [([14, 3], "par (p, x₃)"), ([14, 2, 3], "terna (p, k, x₃)")],
    2: [([3, 54], "par (a, coeficiente)"), ([54], "coeficiente solo")],
    3: [([18, 118], "par (pares, suma de b > 3)")],
    4: [([7], "valor único")],
}
for n, variantes in comprobaciones_resp.items():
    for resp, desc in variantes:
        choques = []
        comparadas = 0
        for oid, cl in claves:
            if len(cl) != len(resp):
                continue
            comparadas += 1
            if len(resp) == 2:
                ordenes = [resp, [resp[1], resp[0]]]
            else:
                ordenes = [resp]
            coincide = any(
                all((_norm_clave(v) == _norm_clave(o)) if isinstance(v, str) else V._coincide(v, o)
                    for v, o in zip(cand, cl))
                for cand in ordenes
            )
            if coincide:
                choques.append(oid)
        V.ok(comparadas > 0 and not choques,
             f"el problema {n} del mixto ({desc}) no da la respuesta de ningún oficial ({comparadas} claves de {len(resp)} casilla(s) comparadas)")

V.fin()
