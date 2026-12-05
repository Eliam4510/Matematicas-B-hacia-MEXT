"""Verificación de la Herramienta «Raíces de la unidad y potencias de complejos» (CPX.OPER).

V.fin() comprueba solo lo que la máquina entiende de herramienta.tex (cifras y relaciones sin letras libres);
aquí se cubren, con SymPy, los renglones de la Demostración (identidades con letras o puntos suspensivos),
los casos concretos de «Cuándo no sirve», los de «Cuándo sirve» y los datos de la figura.
Modelo: contenido/herramientas/CAL.TANGEN/verificar.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
I = sp.I
al, be, th = sp.symbols("alpha beta theta", real=True)
probs = {f["id"]: f for f in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def cis(t):
    return sp.cos(t) + I * sp.sin(t)


def llano(e):
    return sp.simplify(sp.expand_complex(sp.expand(e)))


T0 = sp.Rational(37, 100)


def cero(e):
    """e = 0 con 50 cifras (comprobación numérica rápida para familias de valores de n)."""
    return abs(sp.N(e, 50)) < sp.Float("1e-40")


# =============================================================================================
# Demostración
# =============================================================================================
# 1.º y 2.º renglón: producto de dos números de módulo 1 y fórmulas de adición
prod = sp.expand(cis(al) * cis(be))
V.ok(sp.simplify(prod - ((sp.cos(al) * sp.cos(be) - sp.sin(al) * sp.sin(be))
                          + I * (sp.sin(al) * sp.cos(be) + sp.cos(al) * sp.sin(be)))) == 0
     and sp.simplify(sp.expand_trig(cis(al + be)) - prod) == 0,
     "producto: (cos α + i sen α)(cos β + i sen β) = (cos α cos β − sen α sen β) + i(…) = cos(α + β) + i sen(α + β)",
     en=[("herramienta", r"El producto $c(\alpha)\,c(\beta)$ tiene parte real"),
         ("herramienta", r"\cos(\alpha + \beta) + i\sin(\alpha + \beta) = c(\alpha + \beta)")])
# 3.er renglón: el paso de m a m + 1 (se comprueba para m = 1..12 con θ simbólico)
V.ok(all(cero((cis(m * T0) * cis(T0) - cis((m + 1) * T0))) for m in range(1, 13))
     and sp.simplify(sp.expand_trig(cis(2 * th) * cis(th)) - sp.expand_trig(cis(3 * th))) == 0,
     "inducción: (cos mθ + i sen mθ)(cos θ + i sen θ) = cos(m + 1)θ + i sen(m + 1)θ (m = 1..12)",
     en=("herramienta", r"Con $\alpha = m\theta$ y $\beta = \theta$"))
# 4.º renglón: m ≤ 0 (inverso de cis θ = cis(−θ)) y De Moivre con enteros no positivos
V.ok(sp.simplify(sp.expand((sp.cos(th) + I * sp.sin(th)) * (sp.cos(th) - I * sp.sin(th))) - 1) == 0
     and cero(cis(T0)**-1 - cis(-T0))
     and all(cero(cis(T0)**m - cis(m * T0)) for m in (-3, -2, -1, 0)),
     "m ≤ 0: (cos θ + i sen θ)⁻¹ = cos(−θ) + i sen(−θ) porque el producto con cos θ − i sen θ es cos² θ + sen² θ = 1; De Moivre vale para m = −3..0",
     en=("herramienta", r"$c(\theta)\,c(-\theta) = \cos^2\theta + \sin^2\theta = 1$"))
# 5.º renglón: θ = 2π/n da zⁿ = 1 y z ≠ 1 (n = 2..24), con el coseno por debajo de 1
nn = range(2, 25)
V.ok(all(cero(cis(2 * sp.pi / n)**n - 1) and not cero(cis(2 * sp.pi / n) - 1)
         and sp.N(sp.cos(2 * sp.pi / n)) < 1 and 0 < 2 * sp.pi / n <= sp.pi for n in nn)
     and sp.cos(2 * sp.pi) == 1 and sp.sin(2 * sp.pi) == 0,
     "con θ = 2π/n: zⁿ = cos 2π + i sen 2π = 1, z ≠ 1, cos(2π/n) < 1 y 0 < 2π/n ≤ π (n = 2..24)",
     en=("herramienta", "Con $\\theta = \\dfrac{2\\pi}{n}$"))
# 6.º renglón: z^(qn + r) = z^r (n = 3..9, q = −3..3, r = 0..n−1), con z = cis(2π/n)
V.ok(all(cero(cis(2 * sp.pi / n)**(q * n + r) - cis(2 * sp.pi / n)**r)
         for n in range(3, 10) for q in range(-3, 4) for r in range(n)),
     "periodicidad: z^(qn + r) = (zⁿ)^q zʳ = zʳ (n = 3..9, q = −3..3, r = 0..n−1)",
     en=("herramienta", "Si $m = qn + r$"))
# 7.º y 8.º renglones: (z − 1)(1 + … + z^(n−1)) = zⁿ − 1, y la suma completa se anula con zⁿ = 1, z ≠ 1
zz, = V.simbolos("z")
V.ok(all(sp.expand((zz - 1) * sum(zz**k for k in range(n))) == zz**n - 1 for n in range(2, 16))
     and sp.expand((zz - 1) * (zz**9 + zz**8 + zz**7 + zz**6 + zz**5 + zz**4 + zz**3 + zz**2 + zz + 1) - (zz**10 - 1)) == 0,
     "(z − 1)(1 + z + … + z^(n−1)) = zⁿ − 1 (n = 2..15, términos intermedios se cancelan)",
     en=("herramienta", "(z - 1)(1 + z + z^2 + \\dots + z^{n-1}) = z^n - 1 = 0"))
V.ok(all(cero(sum(cis(2 * sp.pi * k / n)**j for j in range(n)))
         for n in range(2, 13) for k in range(1, n)),
     "para todo z = cis(2πk/n), z ≠ 1 (n = 2..12, k = 1..n−1): 1 + z + … + z^(n−1) = 0 (incluye las no primitivas)",
     en=("herramienta", "Como $z - 1 \\neq 0$"))

# =============================================================================================
# Resultado
# =============================================================================================
# Las potencias se repiten con periodo n; cualesquiera n consecutivas suman cero; con z = 1 la suma de n términos vale n
V.ok(all(cero(sum(cis(2 * sp.pi / n)**j for j in range(a, a + n)))
         for n in range(2, 10) for a in range(-4, 6))
     and all(sum(sp.Integer(1)**j for j in range(n)) == n for n in range(2, 10))
     and all(cero(sum(cis(2 * sp.pi / n)**j for j in range(1, n)) + 1) for n in range(2, 10)),
     "resultado: n potencias consecutivas cualesquiera (a = −4..5) de z = cis(2π/n) suman 0; z + … + z^(n−1) = −1; con z = 1, la suma de n términos vale n")
# Figura: raíces sextas, z = cis(π/3); coordenadas del .tex
cord = {0: (1, 0), 1: (sp.Rational(1, 2), sp.sqrt(3) / 2), 2: (-sp.Rational(1, 2), sp.sqrt(3) / 2), 3: (-1, 0),
        4: (-sp.Rational(1, 2), -sp.sqrt(3) / 2), 5: (sp.Rational(1, 2), -sp.sqrt(3) / 2)}
z6 = cis(sp.pi / 3)
V.ok(all(cero(z6**k - (cord[k][0] + I * cord[k][1])) for k in range(6))
     and cero(z6**6 - 1)
     and all(abs(float(cord[k][0]**2 + cord[k][1]**2) - 1) < 1e-12 for k in range(6))
     and all(abs(float(cord[k][0]) - r) < 1e-4 and abs(float(cord[k][1]) - s) < 1e-4
             for k, (r, s) in {1: (0.5, 0.8660), 2: (-0.5, 0.8660), 4: (-0.5, -0.8660), 5: (0.5, -0.8660)}.items()),
     "figura: z^k, k = 0..5, son (1, 0), (½, √3/2), (−½, √3/2), (−1, 0), (−½, −√3/2), (½, −√3/2) sobre la circunferencia unidad; z⁶ = 1 (pie de la figura)")
V.ok(sum(cord[k][0] for k in range(6)) == 0 and sum(cord[k][1] for k in range(6)) == 0,
     "figura / cuándo sirve: la suma de los seis vértices del hexágono (el vector nulo) es 0")

# =============================================================================================
# Cuándo sirve
# =============================================================================================
# Si z⁴ = −1, z⁸ = 1 y se puede reducir el exponente 27 módulo 8.
w, = V.simbolos("w")
polinomio = w**4 + 1
V.ok(sp.rem(w**4, polinomio, w) == -1 and sp.rem(w**8, polinomio, w) == 1
     and sp.rem(w**27 - w**3, polinomio, w) == 0,
     "cuándo sirve: z⁴ + 1 = 0 revela z⁸ = 1 y z²⁷ = z³")
# citas contra la clave oficial: B2018-1-5 (suma de potencias de cis π/3) y B2009-1-1 (ω raíz de x² + x + 1)
z_ = cis(sp.pi / 3)
V.ok(sp.simplify(sp.expand_complex(sum(z_**k for k in range(1, 6)))) == -1 and probs["B2018-1-5"]["clave"].strip() == "-1"
     and "z + z^{2} + z^{3} + z^{4} + z^{5}" in probs["B2018-1-5"]["enunciado"],
     "cita B2018-1-5: la suma de las cinco potencias de cis(π/3) sale de la suma de un periodo completo (clave oficial)")
raices = sp.solve(w**2 + w + 1, w)
V.ok(all(llano(r**10 + r**5 + 3) == 2 for r in raices) and probs["B2009-1-1"]["clave"].strip() == "2"
     and "x^2 + x + 1 = 0" in probs["B2009-1-1"]["enunciado"] and all(sp.expand(r**3) == 1 for r in raices),
     "cita B2009-1-1: ω² + ω + 1 = 0 da ω³ = 1 en las dos raíces y la potencia de exponente 10 se reduce módulo 3 (clave oficial)")
# 3.er punto: comprobación sumando partes real e imaginaria
V.ok(sum(sp.re(sp.expand_complex(z_**k)) for k in range(1, 6)) == -1 and sum(sp.im(sp.expand_complex(z_**k)) for k in range(1, 6)) == 0,
     "cuándo sirve, comprobación: con z = cis(π/3), las partes real e imaginaria de z + … + z⁵ suman −1 y 0")

# =============================================================================================
# Cuándo no sirve
# =============================================================================================
zi = I
V.ok(sum(sp.Integer(1)**k for k in range(6)) == 6 and sp.expand(sum(zi**k for k in range(6))) == 1 + I
     and zi**4 == 1 and sp.expand(zi**6) != 1,
     "cuándo no sirve: con z = 1 la suma de 6 términos vale 6; con z = i (i⁴ = 1, i⁶ = −1 ≠ 1), 1 + z + … + z⁵ = 1 + i")
w3 = cis(2 * sp.pi / 3)
V.ok(llano(w3**3) == 1 and llano(sum(w3**k for k in range(4))) == 1 and llano(sum(w3**k for k in range(3))) == 0,
     "cuándo no sirve: con z = cis(2π/3) la suma de cuatro términos 1 + z + z² + z³ vale 1 (la de tres, 0)", en=None)
m_, = V.simbolos("m_")
z1 = 1 + I
V.ok(sp.simplify(sum(z1**k for k in range(5)) - (z1**5 - 1) / (z1 - 1)) == 0 and sp.expand(sum(z1**k for k in range(5))) == -4 + 5 * I
     and all(sp.simplify(sp.expand((z1**m - 1) / (z1 - 1) - sum(z1**k for k in range(m)))) == 0 for m in range(1, 9)),
     "cuándo no sirve: z = 1 + i no es raíz de la unidad; Σ_{k=0}^{4}(1 + i)^k = ((1 + i)⁵ − 1)/i = −4 + 5i (suma geométrica general)",
     en=None)
V.ok(all(cero((3 * cis(T0))**m - 3**m * cis(m * T0)) for m in range(1, 7))
     and all(abs(abs(complex(sp.N(z1**m))) - abs(complex(sp.N(z1)))**m) < 1e-9 for m in range(1, 9))
     and sp.expand(z1**8) == 16,
     "cuándo no sirve: con módulo r, (r cis θ)^m = r^m cis mθ (m = 1..6); p. ej. (1 + i)⁸ = (√2)⁸ cis 2π = 16",
     en=None)

V.fin()
