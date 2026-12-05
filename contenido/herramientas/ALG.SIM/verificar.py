"""Verificación de la Herramienta «Expresiones simétricas en un número y su inverso» (ALG.SIM).

La demostración es álgebra con la letra a: cada renglón se comprueba como identidad en SymPy (con
a simbólico y, donde hay un exponente n, para varios n y para n simbólico). Además se comprueban las
afirmaciones de «Cuándo sirve» y «Cuándo no sirve» (la simetría, la ecuación recíproca y el
contraejemplo a² + 1/a).

Uso:  python contenido/herramientas/ALG.SIM/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
a, x, t, s, d, al, be = V.simbolos("a x t s d alpha beta")
n = sp.Symbol("n", integer=True, positive=True)

S = a + 1 / a
D = a - 1 / a


def cero(expr):
    return sp.simplify(expr) == 0


def p(k):
    """a^k + a^(-k)."""
    return a**k + a**(-k)


# =============================================================================================
# Resultado y demostración
# =============================================================================================
V.ok(cero(S**2 - (p(2) + 2)) and cero(D**2 - (p(2) - 2)) and cero(S**2 - 2 - (D**2 + 2)),
     "a² + 1/a² = s² − 2 = d² + 2 (cuadrado de la suma y de la diferencia)",
     en=[("herramienta", "Cuadrado de la suma"), ("herramienta", "Cuadrado de la diferencia"),
         ("herramienta", "a^2 + \\dfrac{1}{a^2} = s^2 - 2 = d^2 + 2")])
V.ok(cero(S**3 - (a**3 + 3 * a + 3 / a + a**-3)) and cero(S**3 - (p(3) + 3 * S)) and cero(p(3) - (S**3 - 3 * S)),
     "a³ + 1/a³ = s³ − 3s, con s³ = a³ + 3a + 3/a + 1/a³ = (a³ + 1/a³) + 3s",
     en=[("herramienta", "Cubo de la suma"), ("herramienta", "a^3 + \\dfrac{1}{a^3} = s^3 - 3s")])
V.ok(cero(D**3 - (a**3 - 3 * a + 3 / a - a**-3)) and cero(D**3 - ((a**3 - a**-3) - 3 * D))
     and cero((a**3 - a**-3) - (D**3 + 3 * D)),
     "a³ − 1/a³ = d³ + 3d, con d³ = a³ − 3a + 3/a − 1/a³ = (a³ − 1/a³) − 3d",
     en=[("herramienta", "Cubo de la diferencia"), ("herramienta", "a^3 - \\dfrac{1}{a^3} = d^3 + 3d")])
V.ok(all(cero(S * p(k) - (p(k + 1) + p(k - 1))) for k in range(1, 9))
     and sp.simplify(sp.powsimp(sp.expand((a + 1 / a) * (a**n + a**-n)
                                          - (a**(n + 1) + a**-(n + 1)) - (a**(n - 1) + a**-(n - 1))))) == 0,
     "recurrencia: s·pₙ = pₙ₊₁ + pₙ₋₁ (n = 1…8 y n simbólico)",
     en=("herramienta", "s\\left(a^n + \\dfrac{1}{a^n}\\right) ="))
V.ok(cero(S**2 - D**2 - 4) and cero((S**2 - 2) - (D**2 + 2)), "s² − d² = 4 (de a² + 1/a² = s² − 2 = d² + 2)",
     en=("herramienta", "de donde $s^2 - d^2 = 4$"))


def q(k):
    """a^k + (−1)^k a^(−k): las sumas que no cambian con a → −1/a."""
    return a**k + (-1)**k * a**(-k)


# Recurrencia de las qₙ: d·qₙ = qₙ₊₁ − qₙ₋₁ (n = 1…8 y n simbólico)
V.ok(all(cero(D * q(k) - (q(k + 1) - q(k - 1))) for k in range(1, 9))
     and sp.simplify(sp.powsimp(sp.expand((a - 1 / a) * (a**n + (-1)**n * a**-n)
                                          - (a**(n + 1) + (-1)**(n + 1) * a**-(n + 1))
                                          + (a**(n - 1) + (-1)**(n - 1) * a**-(n - 1))))) == 0,
     "recurrencia: d·qₙ = qₙ₊₁ − qₙ₋₁, con qₙ = aⁿ + (−1)ⁿa⁻ⁿ (n = 1…8 y n simbólico)",
     en=[("herramienta", "d\\left(a^n + \\dfrac{(-1)^n}{a^n}\\right) ="), ("herramienta", "d\\,q_n = q_{n+1} - q_{n-1}")])
V.ok(sp.simplify(sp.powsimp(sp.expand((a - 1 / a) * (a**n + (-1)**n * a**-n)
                           - (a**(n + 1) - a**(n - 1) + (-1)**n * a**-(n - 1) - (-1)**n * a**-(n + 1))))) == 0
     and all(cero(D * q(k) - (a**(k + 1) - a**(k - 1) + (-1)**k * a**-(k - 1) - (-1)**k * a**-(k + 1)))
             for k in range(1, 9))
     and sp.simplify((-1)**(n + 1) + (-1)**n) == 0 and sp.simplify((-1)**(n - 1) + (-1)**n) == 0,
     "d(aⁿ + (−1)ⁿa⁻ⁿ) = aⁿ⁺¹ − aⁿ⁻¹ + (−1)ⁿ/aⁿ⁻¹ − (−1)ⁿ/aⁿ⁺¹; al agrupar, (−1)ⁿ⁺¹ = (−1)ⁿ⁻¹ = −(−1)ⁿ",
     en=("herramienta", "= a^{n+1} - a^{n-1} + \\dfrac{(-1)^n}{a^{n-1}}"))
V.ok(cero(q(1) - D) and cero(p(1) - S) and q(0) == 2 and p(0) == 2 and cero(q(2) - (D**2 + 2))
     and cero(q(3) - (D**3 + 3 * D)) and cero(q(4) - (D * q(3) + q(2))),
     "q₁ = d, p₁ = s, q₂ = d² + 2, q₃ = d³ + 3d y q₄ = d·q₃ + q₂")


# El enunciado general del Resultado: un polinomio en a y 1/a (grado ≤ 6, coeficientes genéricos) que no
# cambia con a → 1/a es Σ cₖpₖ, polinomio en s; si no cambia con a → −1/a, es Σ cₖqₖ, polinomio en d.
def sumas(base, signo, m):
    """Sumas de orden 0..m como polinomios en base, por la recurrencia u·xₖ = xₖ₊₁ − signo·xₖ₋₁."""
    lst = [sp.Integer(2), base]
    for _ in range(2, m + 1):
        lst.append(sp.expand(base * lst[-1] + signo * lst[-2]))
    return lst


cs = sp.symbols("c0:7")
L1 = cs[0] + sum(cs[k] * a**k for k in range(1, 7))
inv1 = sp.expand(L1 + L1.subs(a, 1 / a))            # simetrizado bajo a → 1/a
inv2 = sp.expand(L1 + L1.subs(a, -1 / a))           # simetrizado bajo a → −1/a
ps, qs = sumas(s, -1, 6), sumas(d, 1, 6)
V.ok(cero(inv1.subs(a, 1 / a) - inv1)
     and cero(inv1 - (2 * cs[0] + sum(cs[k] * ps[k].subs(s, S) for k in range(1, 7))))
     and cero(inv2.subs(a, -1 / a) - inv2)
     and cero(inv2 - (2 * cs[0] + sum(cs[k] * qs[k].subs(d, D) for k in range(1, 7))))
     and not cero(inv2.subs(a, 1 / a) - inv2),
     "Resultado: invariante bajo a → 1/a ⇒ Σcₖpₖ, polinomio en s; invariante bajo a → −1/a ⇒ Σcₖqₖ, "
     "polinomio en d (grado ≤ 6, coeficientes genéricos)",
     en=("herramienta", "Si la expresión no cambia con $a \\to 1/a$"))
# Lo que NO afirma el Resultado: con el dato d, una expresión simétrica bajo a → 1/a no queda determinada
r1, r2_ = 1 + sp.sqrt(2), 1 - sp.sqrt(2)
V.ok(cero(D.subs(a, r1) - 2) and cero(D.subs(a, r2_) - 2)
     and cero(S.subs(a, r1) - 2 * sp.sqrt(2)) and cero(S.subs(a, r2_) + 2 * sp.sqrt(2))
     and cero(p(3).subs(a, r1) - 10 * sp.sqrt(2)) and cero(p(3).subs(a, r2_) + 10 * sp.sqrt(2)),
     "con d = 2 (a = 1 ± √2): s = ±2√2 y a³ + 1/a³ = ±10√2; d no determina lo simétrico bajo a → 1/a")
V.ok(all(cero(S.subs(a, rr)**2 - (2**2 + 4)) for rr in (r1, r2_)) and r1 > 0 and S.subs(a, r1) > 0
     and all(S.subs(a, v) > 0 for v in (sp.Rational(1, 3), 1, 5)),
     "Cuándo no sirve: s = ±√(d² + 4), y a > 0 ⇒ s > 0",
     en=("herramienta", "s = \\pm\\sqrt{d^2 + 4}"))
# El primer oficial (a³ − 2a² − 2/a² − 1/a³, dato a − 1/a) es simétrico bajo a → −1/a, no bajo a → 1/a
Eo = a**3 - 2 * a**2 - 2 / a**2 - 1 / a**3
V.ok(cero(Eo.subs(a, -1 / a) - Eo) and not cero(Eo.subs(a, 1 / a) - Eo),
     "el primer oficial es invariante bajo a → −1/a y no bajo a → 1/a: lo cubre la parte de d del Resultado")
# Con la recurrencia, p4 = s·p3 − p2 = s⁴ − 4s² + 2 (se usa en la Discusión del oficial)
V.ok(cero(p(4) - (S * (S**3 - 3 * S) - (S**2 - 2))) and cero(p(4) - (S**4 - 4 * S**2 + 2)),
     "la recurrencia da a⁴ + 1/a⁴ = s⁴ − 4s² + 2")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
# 1. Calcular sin hallar a: con s = 3 las potencias salen sin resolver (se confirma con a = (3 + √5)/2)
r = (3 + sp.sqrt(5)) / 2
V.ok(cero(r + 1 / r - 3) and cero(p(2).subs(a, r) - (3**2 - 2)) and cero(p(3).subs(a, r) - (3**3 - 3 * 3)),
     "con s = 3 y a = (3 + √5)/2: a² + 1/a² = 7 y a³ + 1/a³ = 18, sin resolver la ecuación")
# 2. Simetría: a³ + a² + 1/a² + 1/a³ no cambia con a → 1/a y es (s³ − 3s) + (s² − 2)
E1 = a**3 + a**2 + a**-2 + a**-3
V.ok(cero(E1.subs(a, 1 / a) - E1) and cero(E1 - ((S**3 - 3 * S) + (S**2 - 2))),
     "simetría: a³ + a² + 1/a² + 1/a³ no cambia con a → 1/a y es (s³ − 3s) + (s² − 2)")
E3 = a**2 - a + 1 / a + a**-2
V.ok(cero(E3.subs(a, -1 / a) - E3) and cero(E3 - (D**2 - D + 2)) and not cero(E3.subs(a, 1 / a) - E3),
     "simetría: a² − a + 1/a + 1/a² no cambia con a → −1/a y es d² − d + 2")
# Con el dato d = a − 1/a, la sustitución que lo deja fijo es a → −1/a (y s = a + 1/a lo deja fijo a → 1/a)
V.ok(cero(D.subs(a, -1 / a) - D) and cero(S.subs(a, 1 / a) - S) and cero(S.subs(a, -1 / a) + S),
     "d es invariante bajo a → −1/a, y s bajo a → 1/a")
# 3. Ecuación recíproca
P = x**4 - 5 * x**3 + 8 * x**2 - 5 * x + 1
Q = (x**2 + x**-2) - 5 * (x + 1 / x) + 8
V.ok(cero(sp.expand(P / x**2) - Q) and cero(Q - ((x + 1 / x)**2 - 2 - 5 * (x + 1 / x) + 8))
     and cero(((t**2 - 2) - 5 * t + 8) - (t**2 - 5 * t + 6)),
     "ecuación recíproca: P/x² = x² + 1/x² − 5(x + 1/x) + 8 = t² − 5t + 6 con t = x + 1/x")
V.ok(sorted(sp.solve(t**2 - 5 * t + 6, t)) == [2, 3] and sp.factor(P) == (x - 1)**2 * (x**2 - 3 * x + 1)
     and sp.solve(x + 1 / x - 2, x) == [1]
     and sorted(sp.solve(x + 1 / x - 3, x)) == sorted([(3 - sp.sqrt(5)) / 2, (3 + sp.sqrt(5)) / 2]),
     "ecuación recíproca: t = 2 ⇒ x = 1 y t = 3 ⇒ x = (3 ± √5)/2; son todas las raíces de P")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
# a² + 1/a no es simétrica: dos valores de a con el mismo s dan valores distintos
E2 = a**2 + 1 / a
V.ok(S.subs(a, 2) == S.subs(a, sp.Rational(1, 2)) == sp.Rational(5, 2)
     and E2.subs(a, 2) == sp.Rational(9, 2) and E2.subs(a, sp.Rational(1, 2)) == sp.Rational(9, 4),
     "a² + 1/a no es simétrica: con s = 5/2, a = 2 da 9/2 y a = 1/2 da 9/4 (no depende solo de s)")
V.ok(cero(a * (a + 1 / a) - a**2 - 1) and sp.solve(a**2 - s * a + 1, a) is not None,
     "a + 1/a = s ⇒ a² + 1 = sa, es decir, a² − sa + 1 = 0")
V.ok(cero(sp.expand((al + be)**2 - 2 * al * be - (al**2 + be**2))),
     "dos números cualesquiera: α² + β² = (α + β)² − 2αβ")

# =============================================================================================
# Atajos, par disfrazado, recíproca completa y límites de la herramienta
# =============================================================================================
import comun  # noqa: E402

PROBS = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
# Atajo para potencias altas: p_m·p_n = p_(m+n) + p_(m−n) si m ≥ n; p4 = p2² − 2 y p5 = p2·p3 − s
V.ok(all(cero(p(m) * p(k) - (p(m + k) + p(m - k))) for m in range(1, 7) for k in range(1, m + 1))
     and cero(p(4) - (p(2)**2 - 2)) and cero(p(5) - (p(2) * p(3) - S)) and cero(p(5) - (S**5 - 5 * S**3 + 5 * S)),
     "Cuándo sirve: pₘpₙ = pₘ₊ₙ + pₘ₋ₙ (m ≥ n ≤ 6), a⁴ + 1/a⁴ = p₂² − 2 y a⁵ + 1/a⁵ = p₂p₃ − s",
     en=("herramienta", "p_m\\,p_n = p_{m+n} + p_{m-n}"))
# Regla práctica de paridad: con d, las pares sumadas y las impares restadas son las qₖ
V.ok(all(cero(q(2 * k) - p(2 * k)) and cero(q(2 * k + 1) - (a**(2 * k + 1) - a**-(2 * k + 1))) for k in range(0, 4)),
     "Cuándo sirve: qₖ es a^k + a^−k si k es par y a^k − a^−k si k es impar (regla de paridad de la simetría bajo a → −1/a)")
# El par disfrazado: 2^x y 2^−x; conjugados de producto 1
xx = sp.Symbol("xx", real=True)
dos = lambda v: sp.Integer(2)**v + sp.Integer(2)**-v  # noqa: E731
V.ok(all(cero((sp.Integer(4)**v + sp.Integer(4)**-v) - (dos(v)**2 - 2))
         and cero((sp.Integer(8)**v + sp.Integer(8)**-v) - (dos(v)**3 - 3 * dos(v)))
         and sp.Integer(2)**v * sp.Integer(2)**-v == 1
         for v in (sp.Rational(1, 2), 3, -2, sp.Rational(5, 3))),
     "par disfrazado: 4ˣ + 4⁻ˣ = s² − 2 y 8ˣ + 8⁻ˣ = s³ − 3s con a = 2ˣ (x = 1/2, 3, −2, 5/3), y 2ˣ·2⁻ˣ = 1")
V.ok(cero((sp.sqrt(3) + sp.sqrt(2)) * (sp.sqrt(3) - sp.sqrt(2)) - 1)
     and cero((xx + sp.sqrt(xx**2 + 1)) * (sp.sqrt(xx**2 + 1) - xx) - 1),
     "par disfrazado: √3 + √2 y √3 − √2 (y x + √(x²+1), √(x²+1) − x) tienen producto 1, es decir, son inversos")
# Los tres oficiales citados comparten de verdad la idea y sus claves salen de ella
al_ = sp.sqrt(3) + sp.sqrt(2)
yy = sp.Symbol("yy", positive=True)
V.ok("2^{y} - 2^{-y}" in PROBS["B2015-1-3"]["enunciado"] and PROBS["B2015-1-3"]["respuesta_oficial"] == "2"
     and cero(((xx + sp.sqrt(xx**2 + 1)) - (sp.sqrt(xx**2 + 1) - xx)) - 2 * xx),
     "cita B2015-1-3: 2^y = x + √(x²+1) y 2^−y = √(x²+1) − x son inversos, y su diferencia es 2x (clave 2)")
V.ok("(\\sqrt{3}+\\sqrt{2})^3" in PROBS["B2013-1-4"]["enunciado"].replace(" ", ""),
     "cita B2013-1-4: el enunciado tiene (√3 + √2)³ / (√3 − √2)")
V.ok(cero(1 / (sp.sqrt(3) - sp.sqrt(2)) - al_) and sp.expand(al_**4) == 49 + 20 * sp.sqrt(6)
     and PROBS["B2013-1-4"]["respuesta_oficial"].replace(" ", "").startswith("①49"),
     "cita B2013-1-4: 1/(√3 − √2) = √3 + √2, de modo que la expresión es (√3 + √2)⁴ = 49 + 20√6 (clave 49 y 20)")
V.ok(cero(1 / al_ - (sp.sqrt(3) - sp.sqrt(2))) and cero(al_ + 1 / al_ - 2 * sp.sqrt(3))
     and cero((al_ + 1 / al_)**2 - 2 - 10) and cero(sp.expand(al_**4 - 10 * al_**2 + 1))
     and sp.expand(al_**2) == 5 + 2 * sp.sqrt(6) and "② 10" in PROBS["B2024-1-2"]["respuesta_oficial"]
     and all(cero(sp.expand((g1 * sp.sqrt(3) + g2 * sp.sqrt(2))**4 - 10 * (g1 * sp.sqrt(3) + g2 * sp.sqrt(2))**2 + 1))
             for g1 in (1, -1) for g2 in (1, -1)),
     "cita B2024-1-2: x⁴ − 10x² + 1 = 0 es recíproca (x² + 1/x² = 10 = s² − 2 con s = 2√3), con raíz √3 + √2 e inverso √3 − √2 (clave 10)")
# Ecuación recíproca: dividir entre x² es legítimo, cada t se deshace con x² − tx + 1 = 0 y |t| ≥ 2 para x real
V.ok(P.subs(x, 0) == 1 and sp.factor(P) == (x - 1)**2 * (x**2 - 3 * x + 1)
     and sp.expand((x + 1 / x)**2 - 4 - (x - 1 / x)**2) == 0
     and cero((x**2 + 1 - t * x) - x * (x + 1 / x - t)),
     "recíproca: P(0) = 1 ≠ 0, t² − 4 = (x − 1/x)² ≥ 0 (|t| ≥ 2 para x real) y x² − tx + 1 = x(x + 1/x − t)")
V.ok(all(abs(sp.N(rt + 1 / rt)) >= 2 for rt in sp.Poly(P, x).nroots(n=20) if abs(sp.im(rt)) < 1e-12)
     and sp.solve(x**2 - 2 * x + 1, x) == [1] and sp.solve(x**2 - 3 * x + 1, x) is not None,
     "recíproca: todas las raíces reales de P cumplen |x + 1/x| ≥ 2 (t = 2 y t = 3)")
# Cuándo no sirve: a² − 1/a² = s·d (cambia de signo bajo ambas sustituciones), reducción de grado y signos
V.ok(cero(a**2 - a**-2 - S * D) and cero((a**2 - a**-2).subs(a, 1 / a) + (a**2 - a**-2))
     and cero((a**2 - a**-2).subs(a, -1 / a) + (a**2 - a**-2)),
     "Cuándo no sirve: a² − 1/a² = s·d y cambia de signo bajo a → 1/a y bajo a → −1/a",
     en=("herramienta", "a^2 - 1/a^2 = s\\,d"))
V.ok(cero((a**2 + 1) - S * a) and cero(1 / a - (S - a)) and cero((a**2 - 1) - D * a) and cero(1 / a - (a - D)),
     "reducción de grado: a² = sa − 1 y 1/a = s − a (dato s); a² = da + 1 y 1/a = a − d (dato d)",
     en=("herramienta", "a^2 = sa - 1"))
ra, rb = sp.Rational(2), sp.Rational(1, 2)
Eg2 = lambda v: v**2 + 1 / v  # noqa: E731
V.ok(S.subs(a, ra) == S.subs(a, rb) and Eg2(ra) != Eg2(rb)
     and cero(Eg2(a).subs(a, ra) - ((S.subs(a, ra) - 1) * (ra + 1))) and cero(Eg2(rb) - ((S.subs(a, rb) - 1) * (rb + 1))),
     "a² + 1/a = (s − 1)(a + 1) tras reducir con a² = sa − 1; con s = 5/2 depende de la raíz (9/2 frente a 9/4)")
# Signo de d con el dato s: para a > 0, d > 0 ⇔ a > 1; d = ±√(s² − 4)
V.ok(all(cero(D.subs(a, v)**2 - (S.subs(a, v)**2 - 4)) for v in (sp.Rational(1, 3), 2, 5, sp.Rational(7, 2)))
     and all((D.subs(a, v) > 0) == (v > 1) for v in (sp.Rational(1, 3), sp.Rational(1, 2), 2, 5))
     and sp.simplify(S**2 - 4 - D**2) == 0,
     "con el dato s: d² = s² − 4 y, si a > 0, d > 0 si y solo si a > 1")
# Reducción con polinomio mínimo (B2010-2): x² = −2x + 2 da P = (4 + a)x − 1, de modo que a = −4 y P = −1
aa = sp.Symbol("aa")
V.ok(sp.expand(sp.rem(x**3 + x**2 + aa * x + 1, x**2 + 2 * x - 2, x)) == sp.expand((4 + aa) * x - 1)
     and "A = -4" in PROBS["B2010-2"]["respuesta_oficial"] and "B = -1" in PROBS["B2010-2"]["respuesta_oficial"],
     "cita B2010-2: reducir con x² = −2x + 2 da P = (4 + a)x − 1, con a = −4 y P = −1 (clave −4 y −1)")

# =============================================================================================
# Regla de paridad con el mismo coeficiente y remisión sin respuesta ajena
# =============================================================================================
# Con el dato d, restar las impares no basta: a³ − 2/a³ no es invariante bajo a → −1/a y d = 2 no la fija
# (21 − 5√2 con a = 1 + √2 y 21 + 5√2 con a = 1 − √2); con el mismo coeficiente, a³ − 1/a³ sí lo es (14)
rm_, rn_ = 1 + sp.sqrt(2), 1 - sp.sqrt(2)
V.ok(not cero((a**3 - 2 * a**-3).subs(a, -1 / a) - (a**3 - 2 * a**-3))
     and cero((a**3 - 2 * a**-3).subs(a, rm_) - (21 - 5 * sp.sqrt(2))) and cero((a**3 - 2 * a**-3).subs(a, rn_) - (21 + 5 * sp.sqrt(2)))
     and cero(D.subs(a, rm_) - 2) and cero(D.subs(a, rn_) - 2)
     and cero((a**3 - a**-3).subs(a, -1 / a) - (a**3 - a**-3))
     and cero((a**3 - a**-3).subs(a, rm_) - 14) and cero((a**3 - a**-3).subs(a, rn_) - 14),
     "regla de paridad: a³ − 2/a³ (impar restada, coeficientes distintos) no queda fijada por d = 2 (21 ∓ 5√2); "
     "a³ − 1/a³ (mismo coeficiente) es invariante bajo a → −1/a y vale 14 con ambas raíces",
     en=None)
# La remisión a B2024-1-2 dice solo la idea (ecuación recíproca con un número y su inverso) y no escribe su ecuación,
# cuyo coeficiente es una de las casillas de su clave. Se busca el monomio 10x² en cualquier escritura
# (10x^2, 10x^{2}, 10\,x^2, 10 \cdot x^2, 10x²) y el binomio x⁴ − 10 tras quitar espacios, espaciados y llaves
import re  # noqa: E402


def sin_formato(txt):
    """Texto sin espacios, espaciados de TeX, llaves, signos de dólar ni «left» y «right»."""
    return re.sub(r"\\[,;:! ]|\\cdot|\\left|\\right|\\mathrm|[\s{}$]", "", txt)


def escribe_ecuacion_10(txt):
    """¿Aparece 10x² (o x⁴ − 10…) en alguna escritura?"""
    n = sin_formato(txt).replace("−", "-")
    return any(k in n for k in ("10x^2", "10x²", "x^4-10", "x⁴-10"))


_tex = "\n".join(l for l in (V.carpeta / "herramienta.tex").read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("%"))
V.ok(all(escribe_ecuacion_10(m) for m in ("x^4 - 10x^2 + 1", r"x^4 - 10\,x^{2} + 1", r"10 \cdot x^2", "10 x ^ {2}",
                                          "x⁴ − 10x²", r"x^{4} - 10 \, x^{2}"))
     and not escribe_ecuacion_10(r"$x^4 - 5x^3 + 8x^2 - 5x + 1 = 0$ y $x^2 - tx + 1 = 0$, con $t = 10$")
     and not escribe_ecuacion_10(_tex) and "② 10" in PROBS["B2024-1-2"]["respuesta_oficial"],
     "remisión a B2024-1-2: el detector reconoce 10x² en sus escrituras y el texto no escribe x⁴ − 10x² + 1 "
     "(el 10 es una casilla de la clave de ese oficial)", en=None)
# «Cuándo no sirve»: a lo sumo seis frases breves, sin perder los casos;
# la expresión que cambia de signo bajo ambas sustituciones se presenta como caso del primero (no como método alterno)
_cns = re.search(r"\\begin\{CuandoNoSirve\}(.*?)\\end\{CuandoNoSirve\}", _tex, flags=re.S).group(1)
_frases = [f for f in re.split(r"(?<=[.])\s+(?=[A-Z\\])", _cns.strip()) if f]
V.ok(len(_frases) <= 6 and all(len(f.split()) <= 70 for f in _frases)
     and all(k in _cns for k in ("a^2 + 1/a", r"a^2 - 1/a^2 = s\,d", r"s = \pm\sqrt{d^2 + 4}",
                                 r"d = \pm\sqrt{s^2 - 4}", "CUA.VIETA", "un caso del anterior")),
     f"«Cuándo no sirve»: {len(_frases)} frases (ninguna de más de 70 símbolos y palabras) y conserva los cuatro casos", en=None)
# «lo que obligaría»: el relativo de «Cuándo sirve», punto 1, se refiere a «hallar a» y no a «a»
V.ok("sin hallar $a$, lo que obligaría" in _tex, "«Cuándo sirve», punto 1: «lo que obligaría» (hallar a, no a)", en=None)

# =============================================================================================
# Notación (ESTANDAR §11): \dfrac solo dentro de una Cuenta o de una fórmula en display
# =============================================================================================
import re  # noqa: E402


def dfrac_en_prosa(ruta):
    """Renglones con \\dfrac fuera de Cuenta, de display \\[…\\] y de la voz del examen (copia del CSV)."""
    tx = "\n".join("" if l.lstrip().startswith("%") else l for l in ruta.read_text(encoding="utf-8").splitlines())
    for ent in ("Cuenta", "EnunciadoOriginal", "Traduccion", "VozExamen"):
        tx = re.sub(r"\\begin\{%s\}.*?\\end\{%s\}" % (ent, ent), "", tx, flags=re.S)
    tx = re.sub(r"\\\[.*?\\\]", "", tx, flags=re.S)
    return [l.strip()[:60] for l in tx.splitlines() if "\\dfrac" in l]


_prosa = dfrac_en_prosa(V.carpeta / "herramienta.tex")
V.ok(not _prosa, "notación: ningún \\dfrac en la prosa de herramienta.tex (§11)" + (f" · {_prosa}" if _prosa else ""))

V.fin()
