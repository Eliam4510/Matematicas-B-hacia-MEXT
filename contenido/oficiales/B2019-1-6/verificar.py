"""Verificación de MEXT 2019 · Sección 1 · Pregunta 6 (B2019-1-6).

Uso:  python contenido/oficiales/B2019-1-6/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun as C  # noqa: E402

V = Item(__file__)
n, m, p, q = V.simbolos("n m p q")
l2 = sp.log(2, 10)
l3 = sp.log(3, 10)
l6 = sp.log(6, 10)
l7 = sp.log(7, 10)


def cero_(e):
    return abs(sp.N(e, 50)) < sp.Float("1e-35")


# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
N_exact = 6**100
s_exact = str(N_exact)
n_digits = len(s_exact)
lead_digit = int(s_exact[0])
V.ok(n_digits == 78 and lead_digit == 6, "cálculo exacto de 6^100: 78 cifras y primera cifra 6")

r_exact = sp.log(N_exact, 10) - 77
V.confirmar("solucion", "r", r_exact)

# Cotas de redondeo y cadena de desigualdades
V.ok(sp.Rational(30095, 100000) <= l2 < sp.Rational(30105, 100000)
     and sp.Rational(47705, 100000) <= l3 < sp.Rational(47715, 100000),
     "cotas a 4 decimales: 0.30095 ≤ log₁₀ 2 < 0.30105 y 0.47705 ≤ log₁₀ 3 < 0.47715")
V.ok(sp.Rational(7780, 10000) <= l6 < sp.Rational(7782, 10000),
     "suma de cotas: 0.7780 ≤ log₁₀ 6 < 0.7782")
V.ok(sp.Rational(7780, 100) <= 100 * l6 < sp.Rational(7782, 100),
     "multiplicando por 100: 77.80 ≤ log₁₀ 6^100 < 77.82")
V.ok(10**77 <= N_exact < 10**78, "10^77 ≤ 6^100 < 10^78 ⇒ 78 cifras",
     en=("solucion", "tiene $77 + 1 = 78$ cifras"))
V.ok(sp.Rational(80, 100) <= r_exact < sp.Rational(82, 100),
     "parte fraccionaria r = log₁₀ 6^100 − 77 ∈ [0.80, 0.82)")
V.ok(l6 < sp.Rational(7782, 10000) < sp.Rational(80, 100) <= r_exact,
     "cota inferior: log₁₀ 6 < 0.7782 < 0.80 ≤ r")
V.ok(7**2 == 49 > 48 == 2**4 * 3, "7² = 49 > 48 = 2⁴·3",
     en=("solucion", "Para acotar $\\log_{10} 7$ sin tablas"))
V.ok(2 * l7 > 4 * l2 + l3, "2 log₁₀ 7 = log₁₀ 49 > log₁₀ 48 = 4 log₁₀ 2 + log₁₀ 3")
V.ok(l7 > (4 * l2 + l3) / 2 >= (4 * sp.Rational(30095, 100000) + sp.Rational(47705, 100000)) / 2 == sp.Rational(840425, 1000000) > sp.Rational(82, 100),
     "log₁₀ 7 > (4 log₁₀ 2 + log₁₀ 3)/2 ≥ 0.840425 > 0.82 (central 0.84055)")
V.ok(l6 < r_exact < l7 and 6 * 10**77 < N_exact < 7 * 10**77,
     "log₁₀ 6 < r < log₁₀ 7 ⇒ 6·10^77 < 6^100 < 7·10^77: primera cifra 6",
     en=("solucion", "primera cifra $6$"))

V.clave([n_digits, lead_digit])

# =============================================================================================
# 2. Discusión (solucion.tex; la prueba sin logaritmos está en profundizar.tex) y Trampa
# =============================================================================================
V.ok(6**9 == 10077696 and 10**7 < 6**9 < sp.Rational(101, 100) * 10**7,
     "discusión: 10^7 < 6^9 = 10077696 < 1.01·10^7")
V.ok(10**77 < 6**99 < sp.Rational(101, 100)**11 * 10**77,
     "discusión: 10^77 < 6^99 < 1.01^11·10^77")
V.ok((1 + sp.Rational(1, 100)) * (1 - sp.Rational(1, 100)) == sp.Rational(9999, 10000) < 1
     and sp.Rational(101, 100)**11 < 1 / (1 - sp.Rational(1, 100))**11,
     "discusión: 1.01·0.99 = 0.9999 < 1 ⇒ 1.01^11 < 1/0.99^11",
     en=("profundizar", r"$1.01 \cdot 0.99 = 0.9999 < 1$"))
# Bernoulli (1 - x)^n >= 1 - n x para 0 <= x <= 1, comprobado en una malla y en el caso usado
bern_ok = all((1 - sp.Rational(i, 20))**nn >= 1 - nn * sp.Rational(i, 20) for i in range(0, 21) for nn in range(1, 16))
V.ok(bern_ok and (1 - sp.Rational(1, 100))**11 >= 1 - 11 * sp.Rational(1, 100) == sp.Rational(89, 100)
     and sp.Rational(1, 1) / (1 - sp.Rational(1, 100))**11 <= sp.Rational(100, 89) < sp.Rational(7, 6)
     and 600 < 623,
     "discusión: Bernoulli ⇒ 0.99^11 ≥ 0.89, 1/0.99^11 ≤ 100/89 < 7/6 (600 < 623)",
     en=("profundizar", r"Bernoulli, $(1 - x)^n \ge 1 - nx$"))
V.ok(sp.Rational(101, 100)**11 < sp.Rational(100, 89) < sp.Rational(7, 6)
     and 6 * 10**77 < 6**100 < 7 * 10**77 and 10**77 < 6**99 < sp.Rational(101, 100)**11 * 10**77,
     "discusión: 6^99 < 1.01^11·10^77 < (7/6)·10^77 ⇒ 6·10^77 < 6^100 < 7·10^77 (78 cifras, dígito 6)",
     en=("profundizar", "multiplicando por $6$: $78$ cifras y dígito $6$"))
# Valores centrales frente a certificación (Solución, Discusión)
V.ok(sp.Rational(3010, 10000) + sp.Rational(4771, 10000) == sp.Rational(7781, 10000)
     and 100 * sp.Rational(7781, 10000) == sp.Rational(7781, 100) and 77 <= sp.Rational(7781, 100) < 78
     and sp.Rational(7781, 100) - 77 == sp.Rational(81, 100) and abs(r_exact - sp.Rational(81, 100)) < sp.Rational(1, 100)
     and sp.Rational(7781, 10000) < sp.Rational(81, 100),
     "valores centrales: 0.3010 + 0.4771 = 0.7781, 100·0.7781 = 77.81, r ≈ 0.81, 0.7781 < 0.81",
     en=[("solucion", r"Con los datos, $\log_{10} 6 \approx 0.3010 + 0.4771 = 0.7781$"),
         ("solucion", r"Como $77 \le 77.81 < 78$"),
         ("solucion", "Parte fraccionaria: $r = "),
         ("solucion", r"77.81 - 77 = 0.81 > 0.7781$, luego $\log_{10} 6 < r$")])
V.ok(l7 > (4 * l2 + l3) / 2 and (4 * sp.Rational(3010, 10000) + sp.Rational(4771, 10000)) / 2 == sp.Rational(84055, 100000) > sp.Rational(81, 100),
     "valores centrales: log₁₀ 7 > (4 log₁₀ 2 + log₁₀ 3)/2 ≈ (4·0.3010 + 0.4771)/2 = 0.84055 > 0.81",
     en=[("solucion", r"\Ini{\log_{10} 7}{> \dfrac{1}{2}\log_{10} 48 = \dfrac{1}{2}(4\log_{10} 2 + \log_{10} 3)}"),
         ("solucion", r"\Sig{\approx \dfrac{1}{2}(4 \cdot 0.3010 + 0.4771) = 0.84055 > 0.81}")])
V.ok(sp.Rational(7780, 10000) <= l6 < sp.Rational(7782, 10000) and sp.Rational(7780, 100) <= 100 * l6 < sp.Rational(7782, 100)
     and 77 <= sp.Rational(7780, 100) and sp.Rational(7782, 100) <= 78
     and sp.Rational(80, 100) <= r_exact < sp.Rational(82, 100)
     and l6 < sp.Rational(7782, 10000) < sp.Rational(80, 100) <= r_exact < sp.Rational(82, 100)
     < (4 * sp.Rational(30095, 100000) + sp.Rational(47705, 100000)) / 2 == sp.Rational(840425, 1000000) < l7,
     "certificación: 77.80 ≤ log₁₀ 6^100 < 77.82, 0.80 ≤ r < 0.82 y log₁₀ 6 < 0.7782 < 0.80 ≤ r < 0.82 < 0.840425 < log₁₀ 7",
     en=[("solucion", r"Sumando, $0.7780 \le \log_{10} 6 < 0.7782$, y por $100$: $77.80"),
         ("solucion", r"Así $77 \le \log_{10} 6^{100} < 78$"),
         ("solucion", r"\Ini{\log_{10} 7}{> \dfrac{1}{2}(4 \cdot 0.30095 + 0.47705)}"),
         ("solucion", r"\Sig{= 0.840425 > 0.82 > r}")])
# Discusión: holguras del método directo y cota demasiado fina log 6.48
V.ok(sp.Rational(81, 100) - sp.Rational(778, 1000) < sp.Rational(1, 30) and abs(float(sp.Rational(81, 100) - sp.Rational(778, 1000)) - 0.03) < 0.005
     and sp.Rational(840, 1000) - sp.Rational(81, 100) == sp.Rational(3, 100)
     and sp.Rational(5, 100000) * 100 * 2 == sp.Rational(1, 100) < sp.Rational(3, 100),
     "discusión: holguras ≈ 0.03 frente al margen 0.01 (método directo)")
l648 = 3 * l2 + 4 * l3 - 2
V.ok(cero_(sp.log(sp.Rational(648, 100), 10) - l648) and 8 * 81 == 648
     and 3 * sp.Rational(3010, 10000) + 4 * sp.Rational(4771, 10000) - 2 == sp.Rational(8114, 10000)
     and sp.Rational(8114, 10000) - sp.Rational(81, 100) == sp.Rational(14, 10000) < sp.Rational(1, 100)
     and r_exact > l648 and N_exact > sp.Rational(648, 100) * 10**77
     and abs(float(sp.N(N_exact / sp.Integer(10)**77)) - 6.533) < 0.0005,
     "discusión: log₁₀ 6.48 ≈ 0.8114, holgura 0.0014 < 0.01 y 6^100 ≈ 6.533·10^77 > 6.48·10^77 (la cota fina no certifica)")
# Discusión (Generalización): con n = 1000 el margen ±0.1 supera log(7/6); aun así, en 6^1000 los cuatro
# decimales certifican ambas casillas (la frase no afirma lo contrario)
lo1000 = 1000 * (sp.Rational(30095, 100000) + sp.Rational(47705, 100000))
hi1000 = 1000 * (sp.Rational(30105, 100000) + sp.Rational(47715, 100000))
s1000 = str(6**1000)
V.ok(sp.Rational(5, 100000) * 1000 * 2 == sp.Rational(1, 10) > l7 - l6
     and lo1000 == 778 and hi1000 == sp.Rational(7782, 10) and lo1000 <= 1000 * l6 < hi1000
     and hi1000 - 778 < sp.Rational(30095, 100000) and len(s1000) == 779 and s1000[0] == "1",
     "discusión: n = 1000 da margen ±0.1 > log₁₀(7/6), aunque 6^1000 queda certificado (778.0 ≤ log < 778.2: 779 cifras, primera cifra 1; Generalización de la Discusión y cierre de la propagación en Para profundizar)")

# Trampa y comprobación con 6^2 = 36
V.ok(3 * l2 > sp.Rational(82, 100) and abs(float(sp.N(3 * l2)) - 0.903) < 0.0005,
     "trampa: log₁₀ 8 = 3 log₁₀ 2 ≈ 0.903 > 0.82")
V.ok(abs(float(sp.N(sp.log(36, 10))) - 1.556) < 0.0005 and l3 < sp.log(36, 10) - 1 < 2 * l2,
     "trampa comprobación: log₁₀ 36 ≈ 1.556, 2 cifras y primera cifra 3")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================
# Gemela: 18^50
N_gem = 18**50
s_gem = str(N_gem)
V.ok(len(s_gem) == 63 and int(s_gem[0]) == 5 and (len(s_gem), int(s_gem[0])) != (78, 6),
     "gemela: 18^50 tiene 63 cifras y primera cifra 5 (distinta del oficial)")
r_gem = sp.log(N_gem, 10) - 62
V.confirmar("respuestas", "r", r_gem)
V.ok(sp.Rational(627525, 10000) <= sp.log(N_gem, 10) < sp.Rational(627675, 10000),
     "gemela: 62.7525 ≤ log₁₀ 18^50 < 62.7675")
V.ok(sp.log(5, 10) <= sp.Rational(69905, 100000) < sp.Rational(7525, 10000) <= r_gem < sp.Rational(7675, 10000) < sp.Rational(7780, 10000) <= l6,
     "gemela: log₁₀ 5 < r < log₁₀ 6 ⇒ primera cifra 5",
     en=[("respuestas", "el número $18^{50}$ tiene $62 + 1 = 63$ cifras"),
         ("respuestas", "la primera cifra es $5$")])

# Variación: (1/6)^40
N_var = sp.Rational(1, 6)**40
r_var = sp.log(N_var, 10) + 32
V.confirmar("respuestas", "r", r_var)
V.ok(sp.Rational(-31128, 1000) < sp.log(N_var, 10) <= sp.Rational(-31120, 1000),
     "variación: −31.128 < log₁₀(1/6)^40 ≤ −31.120")
V.ok(sp.Rational(1, 10**32) <= N_var < sp.Rational(1, 10**31),
     "variación: 10^−32 ≤ 6^−40 < 10^−31 ⇒ 32.º lugar decimal",
     en=("respuestas", "primera cifra no nula en el $32$.º lugar decimal"))
V.ok(sp.Rational(872, 1000) < r_var <= sp.Rational(880, 1000),
     "variación: 0.872 < r ≤ 0.880")
V.ok(l7 < (2 - l2) / 2 <= sp.Rational(849525, 1000000) < sp.Rational(872, 1000) < r_var <= sp.Rational(880, 1000) < sp.Rational(90285, 100000) <= 3 * l2,
     "variación: log₁₀ 7 < 0.849525 < r < 0.90285 ≤ log₁₀ 8 ⇒ cifra 7",
     en=[("respuestas", "cota superior sin tablas"),
         ("respuestas", "luego la cifra es $7$")])
V.ok(7 * sp.Rational(1, 10**32) < N_var < 8 * sp.Rational(1, 10**32),
     "variación exacto: 7·10^−32 < 6^−40 < 8·10^−32")

# Transferencia: (3/2)^n > 10^10 y primera cifra de (3/2)^60
l32 = sp.log(sp.Rational(3, 2), 10)
r_tr = sp.log(sp.Rational(3, 2)**60, 10) - 10
V.confirmar("respuestas", "r", r_tr)
V.ok(sp.Rational(1760, 10000) < l32 < sp.Rational(1762, 10000),
     "transferencia: 0.1760 < log₁₀(3/2) < 0.1762")
V.ok(sp.Rational(5675, 100) < sp.Rational(10, 1) / sp.Rational(1762, 10000) < sp.Rational(10, 1) / l32
     < sp.Rational(10, 1) / sp.Rational(1760, 10000) < sp.Rational(5682, 100),
     "transferencia (1): 56.75 < 10/0.1762 < 10/log₁₀(3/2) < 10/0.1760 < 56.82",
     en=("respuestas", "cota del umbral entre $56$ y $57$"))
V.ok(sp.Rational(3, 2)**56 < 10**10 < sp.Rational(3, 2)**57,
     "transferencia (1): (3/2)^56 < 10^10 < (3/2)^57 ⇒ n = 57",
     en=[("respuestas", "tomando $\\log_{10}$"),
         ("respuestas", "no supera $10^{10}$"),
         ("respuestas", "sí supera $10^{10}$; mínimo $n = 57$")])
V.ok(sp.Rational(10560, 1000) < 60 * l32 < sp.Rational(10572, 1000)
     and sp.Rational(560, 1000) < r_tr < sp.Rational(572, 1000),
     "transferencia (2): 10.560 < log₁₀(3/2)^60 < 10.572, 0.560 < r < 0.572")
V.ok(l3 < r_tr < 2 * l2 and 3 * 10**10 < sp.Rational(3, 2)**60 < 4 * 10**10,
     "transferencia (2): log₁₀ 3 < r < log₁₀ 4 ⇒ primera cifra 3",
     en=("respuestas", "la primera cifra es $3$"))
V.ok(abs(10 / 0.1761 - 56.79) < 0.01, "transferencia «Si se obtuvo»: 10 / 0.1761 ≈ 56.79")

# =============================================================================================
# 4. Para profundizar (profundizar.tex)
# =============================================================================================
# Deducción de log_10(4, 5, 6, 8, 9)
V.igual(sp.log(4, 10), 2 * l2, "profundizar: log₁₀ 4 = 2 log₁₀ 2")
V.igual(sp.log(5, 10), 1 - l2, "profundizar: log₁₀ 5 = 1 − log₁₀ 2")
V.igual(sp.log(6, 10), l2 + l3, "profundizar: log₁₀ 6 = log₁₀ 2 + log₁₀ 3")
V.igual(sp.log(8, 10), 3 * l2, "profundizar: log₁₀ 8 = 3 log₁₀ 2")
V.igual(sp.log(9, 10), 2 * l3, "profundizar: log₁₀ 9 = 2 log₁₀ 3")
# Margen de error de cada umbral con datos de error <= 0.00005 (n = 1; |p| + |q| es el coeficiente de cada uno)
eps_ = sp.Rational(5, 100000)
V.ok({d_: (abs(p_) + abs(q_)) * eps_ for d_, (p_, q_) in {4: (2, 0), 5: (-1, 0), 6: (1, 1), 8: (3, 0), 9: (0, 2)}.items()}
     == {4: sp.Rational(1, 10000), 5: sp.Rational(5, 100000), 6: sp.Rational(1, 10000), 8: sp.Rational(15, 100000), 9: sp.Rational(1, 10000)}
     and all(abs(sp.N(sp.log(d_, 10) - v_, 30)) <= e_ for d_, v_, e_ in [
         (4, sp.Rational(6020, 10000), sp.Rational(1, 10000)), (5, sp.Rational(6990, 10000), sp.Rational(5, 100000)),
         (6, sp.Rational(7781, 10000), sp.Rational(1, 10000)), (8, sp.Rational(9030, 10000), sp.Rational(15, 100000)),
         (9, sp.Rational(9542, 10000), sp.Rational(1, 10000))]),
     "profundizar: error de los umbrales log₁₀ 4, 5, 6, 8, 9 ≤ 0.0001, 0.00005, 0.0001, 0.00015, 0.0001 (los valores reales distan menos)")

# Acotación de log_10(7)
V.ok(7**2 == 49 > 48 == 2**4 * 3 and l7 > (4 * l2 + l3) / 2 >= sp.Rational(840425, 1000000),
     "profundizar: 7² > 48 ⇒ log₁₀ 7 > 0.840425")
V.ok(7**2 == 49 < 50 == sp.Rational(100, 2) and l7 < (2 - l2) / 2 <= sp.Rational(849525, 1000000),
     "profundizar: 7² < 50 ⇒ log₁₀ 7 < 0.849525")
V.ok(7**4 == 2401 > 2400 == 2**3 * 3 * 10**2
     and l7 > (2 + 3 * l2 + l3) / 4 >= (2 + 3 * sp.Rational(30095, 100000) + sp.Rational(47705, 100000)) / 4 == sp.Rational(844975, 1000000),
     "profundizar: 7⁴ = 2401 > 2400 ⇒ log₁₀ 7 > 0.844975")
V.ok(7**4 == 2401 < 2430 == 3**5 * 10
     and l7 < (1 + 5 * l3) / 4 <= (1 + 5 * sp.Rational(47715, 100000)) / 4 == sp.Rational(8464375, 10000000),
     "profundizar: 7⁴ = 2401 < 2430 ⇒ log₁₀ 7 < 0.8464375")
V.ok(sp.Rational(8464375, 10000000) - sp.Rational(844975, 1000000) < sp.Rational(15, 10000),
     "profundizar: anchura del intervalo de 7⁴ < 0.0015")

# Propagación del error de redondeo
a2, a3 = sp.Rational(3010, 10000), sp.Rational(4771, 10000)
V.ok(sp.Abs(l2 - a2) <= sp.Rational(5, 100000) and sp.Abs(l3 - a3) <= sp.Rational(5, 100000),
     "profundizar: |log₁₀ 2 − 0.3010| ≤ 0.00005 y |log₁₀ 3 − 0.4771| ≤ 0.00005")
# Extremo superior excluido: los valores reales quedan estrictamente por debajo de α + 0.00005 (p, q >= 0, n > 0)
V.ok(l2 < a2 + sp.Rational(5, 100000) and l3 < a3 + sp.Rational(5, 100000)
     and 100 * (l2 + l3) < sp.Rational(7782, 100) and 1000 * (l2 + l3) < sp.Rational(7782, 10)
     and sp.Rational(7780, 10) <= 1000 * l6 < sp.Rational(7782, 10)
     and 779 == int(sp.floor(1000 * l6)) + 1 and sp.N(1000 * l6 - 778, 30) < sp.N(sp.log(2, 10), 30),
     "profundizar: los datos reales son estrictamente menores que α + 0.00005, de ahí los intervalos [77.80, 77.82) y [778.0, 778.2); 6^1000: 779 cifras y mantisa < log₁₀ 2")
V.ok(sp.simplify(n * (m + p * l2 + q * l3) - n * (m + p * a2 + q * a3) - n * (p * (l2 - a2) + q * (l3 - a3))) == 0,
     "profundizar: identidad de error n(m + p log₁₀ 2 + q log₁₀ 3) − n(m + p α₂ + q α₃) con término entero exacto",
     en=[("profundizar", "\\lvert \\log_{10} a^n - n(m + p\\alpha_2 + q\\alpha_3) \\rvert"),
         ("profundizar", "$nm$ exacto; factorizando $\\lvert n \\rvert$"),
         ("profundizar", "desigualdad triangular")])
V.ok(sp.Rational(5, 100000) * 100 * 2 == sp.Rational(1, 100)
     and sp.Rational(7780, 100) <= 100 * l6 < sp.Rational(7782, 100)
     and sp.Rational(80, 100) <= 100 * l6 - 77 < sp.Rational(82, 100)
     and l6 < sp.Rational(7782, 10000) < sp.Rational(80, 100) and sp.Rational(82, 100) < sp.Rational(840425, 1000000) < l7
     and sp.Rational(80, 100) - sp.Rational(7782, 10000) > sp.Rational(2, 100)
     and sp.Rational(840425, 1000000) - sp.Rational(82, 100) > sp.Rational(2, 100),
     "profundizar: para 6^100, |Δ| ≤ 0.01; intervalos semiabiertos [77.80, 77.82) y [0.80, 0.82) separados de log₁₀ 6 y log₁₀ 7 por más de 0.02",
     en=("profundizar", "Para $6^{100}$ ($p = q = 1$, $n = 100$)"))
V.ok(abs(float(sp.N(100 * l6 - sp.Rational(7781, 100))) - 0.0051) < 0.00005
     and abs(float(sp.N(N_exact / sp.Integer(10)**77)) - 6.533) < 0.0005,
     "profundizar: desvío real +0.0051 ∈ [−0.01, 0.01] y 6^100 ≈ 6.533·10^77",
     en=("profundizar", "El valor real es $\\log_{10} 6^{100} \\approx 77.8151$"))
V.ok(sp.Rational(5, 100000) * 1000 * 2 == sp.Rational(1, 10) > l7 - l6
     and abs(float(sp.N(l7 - l6)) - 0.067) < 0.0005,
     "profundizar: para 6^1000, |Δ| ≤ 0.1 > log₁₀(7/6) ≈ 0.067",
     en=("profundizar", "Para $6^{1000}$ ($n = 1000$)"))

# Citas en «Dónde ahorra tiempo en el examen», verificadas contra las claves oficiales
probs = {r["id"]: r for r in C.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
V.ok(sp.simplify(sp.log(sp.Rational(4, 5), 10) + 2 * sp.log(5 * sp.sqrt(5), 10) - 2) == 0
     and probs["B2017-1-1"]["clave"] == "2"
     and sp.Rational(4, 5) * (5 * sp.sqrt(5))**2 == 100 and 2 * 5 == 10 and cero_(sp.log(2, 10) + sp.log(5, 10) - 1),
     "cita B2017-1-1: 4/5·(5√5)² = 100 reúne factores 2 y 5 en una potencia de 10, es decir, log₁₀ 2 + log₁₀ 5 = 1 (clave oficial verificada)")
V.ok(2**10 < 2020 < 2**11 and probs["B2020-1-1"]["clave"] == "10",
     "cita B2020-1-1: acota log₂ 2020 entre 10 y 11 por potencias de 2 (clave oficial verificada)")
# B2025-1-1: se compara sin calculadora; la clave debe ser coherente con los valores y la pieza no dice el resultado
vals = {"7/8": sp.Rational(7, 8), "10^(1/4)/2": sp.root(10, 4) / 2, "sin(pi/3)": sp.sin(sp.pi / 3), "log_8(4*sqrt2)": sp.log(4 * sp.sqrt(2), 8)}
orden = sorted(vals, key=lambda k_: float(sp.N(vals[k_], 30)))
V.ok(cero_(vals["log_8(4*sqrt2)"] - sp.Rational(5, 6)) and orden[0] == "log_8(4*sqrt2)" and orden[-1] == "10^(1/4)/2"
     and "smallest" in probs["B2025-1-1"]["enunciado"] and "\\log_{8}" in probs["B2025-1-1"]["clave"]
     and "sqrt[4]{10}" in probs["B2025-1-1"]["clave"],
     "cita B2025-1-1: compara cuatro valores sin calculadora (menor log_8(4√2) = 5/6, mayor ⁴√10/2) y coincide con su clave oficial")

# =============================================================================================
# 4. Prácticas adicionales: combinada (d) e inversa (e); propiedad que conserva la gemela
# =============================================================================================
from fractions import Fraction as Fr  # noqa: E402
from math import comb as _comb  # noqa: E402

L2_c, L3_c = Fr("0.3010"), Fr("0.4771")           # valores centrales dados
ERR = Fr("0.00005")                               # error de redondeo de cada dato


def log10_central(d_):
    """log10 d con los datos centrales (solo 2 y 3); el 7 no sale de los datos y se toma con su valor real."""
    return {1: Fr(0), 2: L2_c, 3: L3_c, 4: 2 * L2_c, 5: 1 - L2_c, 6: L2_c + L3_c, 8: 3 * L2_c, 9: 2 * L3_c,
            10: Fr(1)}.get(d_, Fr(float(sp.log(d_, 10))))


def margen_primera_cifra(c2, c3, c0):
    """Para log10 N = c2·log10 2 + c3·log10 3 + c0: (cifras, primera cifra, distancia de la parte fraccionaria a las
    fronteras log10 d y log10 (d+1), error propagado de los datos)."""
    centro = c2 * L2_c + c3 * L3_c + c0
    ent = int(centro // 1)
    r_ = centro - ent
    d_ = max(d0 for d0 in range(1, 10) if log10_central(d0) <= r_)
    dist = min(r_ - log10_central(d_), log10_central(d_ + 1) - r_)
    return ent + 1, d_, dist, (abs(c2) + abs(c3)) * ERR


# La gemela conserva la propiedad del oficial: la parte fraccionaria queda a más de 0.01 de las fronteras log d y log (d+1)
# y por encima del error propagado de los datos (para que, con cuatro decimales, la primera cifra quede determinada)
mar_of = margen_primera_cifra(100, 100, 0)          # 6^100: 78 cifras, primera cifra 6
mar_ge = margen_primera_cifra(50, 100, 0)           # 18^50 = 2^50 · 3^100: 63 cifras, primera cifra 5
V.ok(mar_of[:2] == (78, 6) and mar_ge[:2] == (63, 5)
     and mar_of[2] > Fr(1, 100) and mar_ge[2] > Fr(1, 100)
     and mar_of[2] > mar_of[3] and mar_ge[2] > mar_ge[3],
     f"gemela: la parte fraccionaria queda a {float(mar_ge[2]):.4f} de las fronteras (> 0.01 y > error {float(mar_ge[3]):.4f}), "
     f"como el oficial ({float(mar_of[2]):.4f} frente a un error {float(mar_of[3]):.4f})")

# ---- d combinada: S = Σ_{j=0}^{50} C(100, 2j) 2^{2j} = (3^100 + 1)/2
S_dir = sum(_comb(100, 2 * j_) * 2**(2 * j_) for j_ in range(51))          # suma directa, términos de índice par
r_dir = sp.log(S_dir, 10) - 47
V.confirmar("respuestas:combinada", "r", r_dir)
V.ok(sum(_comb(100, k_) * 2**k_ * (1 + (-1)**k_) for k_ in range(101)) == 2 * S_dir
     and sum(_comb(100, k_) * 2**k_ for k_ in range(101)) == 3**100 and sum(_comb(100, k_) * (-2)**k_ for k_ in range(101)) == 1
     and all(_comb(100, k_) * 2**k_ * (1 + (-1)**k_) == 0 for k_ in range(1, 101, 2)),
     "combinada: Σ C(100,k) 2^k (1 + (−1)^k) = 2S, pues los términos de índice impar se anulan",
     en=("respuestas:combinada", r"= 2\sum_{j=0}^{50} \binom{100}{2j}\, 2^{2j} = 2S"))
V.ok(S_dir == (3**100 + 1) // 2 and (3**100 + 1) % 2 == 0,
     "combinada: S = (3^100 + 1)/2 (suma directa de los 51 términos de índice par)",
     en=("respuestas:combinada", r"\M{S = \dfrac{3^{100} + 1}{2}}"))
V.ok(3**100 > 10**47 and 100 * L3_c > 47
     and sp.N(sp.log(1 + sp.Rational(1, 3**100), 10), 80) < sp.Rational(1, 10**47)
     and sp.N(sp.log(1 + sp.Rational(1, 3**100), 10), 80) > 0
     and sp.N(sp.log(S_dir, 10) - (100 * sp.log(3, 10) - sp.log(2, 10)), 80) < sp.Rational(1, 10**47),
     "combinada: 3^100 > 10^47, 0 < log10(1 + 3^(−100)) < 10^(−47) y log10 S supera a 100 log10 3 − log10 2 en menos de 10^(−47)",
     en=("respuestas:combinada", r"\M{S = \dfrac{3^{100}}{2}\Bigl(1 + \dfrac{1}{3^{100}}\Bigr)}"))
V.ok(100 * L3_c - L2_c == Fr("47.409") and abs(float(sp.log(S_dir, 10)) - 47.409) < 0.005,
     "combinada: con los datos centrales, log10 S ≈ 100·0.4771 − 0.3010 = 47.409 (el valor real es 47.4111)",
     en=[("respuestas:combinada", r"\Sig{\approx 100 \cdot 0.4771 - 0.3010 = 47.409}"),
         ("respuestas:combinada", r"\Ini{\log_{10} S}{\approx 100\log_{10} 3 - \log_{10} 2}")])
lo_d = 100 * Fr("0.47705") - Fr("0.30105")
hi_d = 100 * Fr("0.47715") - Fr("0.30095")
V.ok(lo_d == Fr("47.40395") and hi_d == Fr("47.41405") and Fr("47.40") < lo_d and hi_d < Fr("47.42")
     and Fr("47.40") < 100 * sp.log(3, 10) - sp.log(2, 10) < Fr("47.42"),
     "combinada: con los datos en [0.47705, 0.47715) y [0.30095, 0.30105): 47.40395 < 100 log10 3 − log10 2 < 47.41405, dentro de (47.40, 47.42)",
     en=("respuestas:combinada", r"\M{47.40 < 100\log_{10} 3 - \log_{10} 2 < 47.42}"))
V.ok(47 <= sp.log(S_dir, 10) < 48 and 10**47 <= S_dir < 10**48 and len(str(S_dir)) == 48,
     "combinada: 47 ≤ log10 S < 48, 10^47 ≤ S < 10^48 y S tiene 48 cifras (comprobado con la suma entera)",
     en=("respuestas:combinada", r"Así $47 \le \log_{10} S < 48$"))
V.ok(Fr("0.40") < r_dir < Fr("0.42") and 0.40 < float(r_dir) < 0.42,
     "combinada: la parte fraccionaria r = log10 S − 47 ≈ 0.4111 está en (0.40, 0.42)",
     en=("respuestas:combinada", r"La parte fraccionaria $r = \log_{10} S - 47$ cumple"))
V.ok(Fr("0.30105") < Fr("0.40") and Fr("0.42") < Fr("0.47705")
     and Fr("0.40") - Fr("0.30105") == Fr("0.09895") and Fr("0.47705") - Fr("0.42") == Fr("0.05705")
     and Fr("0.47705") - Fr("0.42") < Fr("0.09") < Fr("0.40") - Fr("0.30105")
     and sp.log(2, 10) < Fr("0.30105") and Fr("0.47705") <= sp.log(3, 10),
     "combinada: las cotas de los datos separan (0.40, 0.42) de log10 2 y log10 3 con holguras 0.09895 y 0.05705 (solo la primera supera 0.09)",
     en=("respuestas:combinada", r"holguras $0.40 - 0.30105 = 0.09895$ y $0.47705 - 0.42 = 0.05705$"))
V.ok(2 * 10**47 < S_dir < 3 * 10**47 and str(S_dir)[0] == "2"
     and sp.log(2, 10) < r_dir < sp.log(3, 10),
     "combinada: log10 2 < r < log10 3 ⇒ 2·10^47 < S < 3·10^47, primera cifra 2 (S = 2576884…)",
     en=("respuestas:combinada", r"la primera cifra es $2$"))
V.ok(101 * Fr("0.00005") == Fr("0.00505") and hi_d - lo_d == 2 * 101 * Fr("0.00005"),
     "combinada, pista 3: el error de log10 3 se multiplica por 100 y el de log10 2 entra una vez: a lo sumo 101·0.00005 = 0.00505 (anchura del intervalo 2·0.00505)")
mar_d = margen_primera_cifra(-1, 100, 0)
V.ok(mar_d[:2] == (48, 2) and mar_d[2] > Fr(1, 100) and mar_d[2] > mar_d[3],
     f"combinada: con los datos centrales, 48 cifras y primera cifra 2; la fracción dista {float(mar_d[2]):.3f} de las fronteras, más que el error {float(mar_d[3]):.4f}")
V.ok(len(str(3**100)) == 48 and str(3**100)[0] == "5" and str(S_dir)[0] == "2"
     and sp.log(5, 10) < sp.log(3**100, 10) - 47 < sp.log(6, 10),
     "combinada, «Si se obtuvo primera cifra 5»: 3^100 tiene 48 cifras y empieza por 5 (parte fraccionaria 0.71 entre log10 5 y log10 6), pero S es la mitad y empieza por 2")

# ---- e inversa: 12^n tiene exactamente 30 cifras ⇒ n = 27
V.ok([n_ for n_ in range(1, 200) if len(str(12**n_)) == 30] == [27]
     and all((len(str(12**n_)) == 30) == (10**29 <= 12**n_ < 10**30) for n_ in range(1, 200)),
     "inversa: 12^n tiene 30 cifras ⇔ 10^29 ≤ 12^n < 10^30, y eso ocurre solo para n = 27 (n = 1, …, 199)",
     en=("respuestas:inversa", r"$12^{n}$ tiene $30$ cifras si y solo si $10^{29}"))
V.ok(all((29 <= n_ * sp.log(12, 10) < 30) == (10**29 <= 12**n_ < 10**30) for n_ in range(1, 120))
     and abs(sp.N(sp.log(12, 10) - 2 * sp.log(2, 10) - sp.log(3, 10), 40)) < sp.Float("1e-35"),
     "inversa: 10^29 ≤ 12^n < 10^30 ⇔ 29 ≤ n log10 12 < 30 (n = 1, …, 119)",
     en=("respuestas:inversa", r"\M{10^{29} \le 12^{n} < 10^{30} \iff 29 \le n\log_{10} 12 < 30}"))
l12_lo = 2 * Fr("0.30095") + Fr("0.47705")
l12_hi = 2 * Fr("0.30105") + Fr("0.47715")
V.ok(l12_lo == Fr("1.07895") and l12_hi == Fr("1.07925") and Fr("1.0789") < l12_lo and l12_hi < Fr("1.0793")
     and Fr("1.0789") < sp.log(12, 10) < Fr("1.0793"),
     "inversa: con los datos en sus intervalos, 1.07895 ≤ log10 12 < 1.07925, dentro de (1.0789, 1.0793)",
     en=("respuestas:inversa", r"\M{1.0789 < \log_{10} 12 < 1.0793}"))
V.ok(Fr(29) / Fr("1.0793") > Fr("26.8") and Fr(29) / Fr("1.0789") < Fr("26.9")
     and Fr(30) / Fr("1.0793") > Fr("27.7") and Fr(30) / Fr("1.0789") < Fr("27.9"),
     "inversa: 26.8 < 29/log10 12 < 26.9 y 27.7 < 30/log10 12 < 27.9 con las cotas 1.0789 y 1.0793",
     en=("respuestas:inversa", r"\M{26.8 < \dfrac{29}{\log_{10} 12} < 26.9}"))
V.ok(all([n_ for n_ in range(1, 100) if Fr(29) / lg <= n_ < Fr(30) / lg] == [27] for lg in (l12_lo, l12_hi, Fr("1.0791")))
     and Fr("26.9") < 27 < Fr("27.7") and 26 < Fr("26.8") and Fr("27.9") < 28,
     "inversa: el único entero con 29/log10 12 ≤ n < 30/log10 12 es 27, para cualquier valor de log10 12 dentro de la incertidumbre de los datos",
     en=("respuestas:inversa", r"La condición es $\dfrac{29}{\log_{10} 12} \le n <"))
V.ok(Fr("29.1") < 27 * Fr("1.0789") and 27 * Fr("1.0793") < Fr("29.2") and len(str(12**27)) == 30
     and 29.1 < float(27 * sp.log(12, 10)) < 29.2,
     "inversa: con n = 27, 29.1 < 27 log10 12 < 29.2 y 12^27 tiene 30 cifras",
     en=("respuestas:inversa", r"Comprobación con $n = 27$"))
V.ok(Fr("28.0") < 26 * Fr("1.0789") and 26 * Fr("1.0793") < Fr("28.1") and len(str(12**26)) == 29
     and Fr("30.2") < 28 * Fr("1.0789") and 28 * Fr("1.0793") < Fr("30.3") and len(str(12**28)) == 31,
     "inversa: con n = 26, 28.0 < 26 log10 12 < 28.1 (29 cifras); con n = 28, 30.2 < 28 log10 12 < 30.3 (31 cifras)",
     en=("respuestas:inversa", r"Con $n = 26$: "))
V.ok([n_ for n_ in range(1, 400) if 29 <= n_ * sp.log(12, 10) < 30] == [27],
     "inversa: n log10 12 crece con n y solo n = 27 cae en [29, 30) (n = 1, …, 399)",
     en=("respuestas:inversa", r"Es el único valor: $n\log_{10} 12$ crece con $n$"))
_cifras12 = [len(str(12**n_)) for n_ in range(1, 60)]
V.ok(sp.log(12, 10) > 1 and 28 not in _cifras12 and 30 in _cifras12
     and 25 * Fr("1.0793") == Fr("26.9825") and 26 * Fr("1.0789") == Fr("28.0514")
     and 25 * sp.log(12, 10) < 27 and 26 * sp.log(12, 10) > 28
     and len(str(12**25)) == 27 and len(str(12**26)) == 29,
     "inversa: log10 12 > 1 hace que se salten cantidades de cifras; 12^25 tiene 27 cifras y 12^26, 29: ninguna potencia de 12 tiene 28",
     en=[("respuestas:inversa", r"La existencia no estaba garantizada"),
         ("respuestas:inversa", r"Ocurre justo antes: \M{25\log_{10} 12 < 25 \cdot 1.0793 = 26.9825 < 27}")])
V.ok(float(Fr(30) / Fr("1.0791")) > 27.8 and 28 * sp.log(12, 10) > 30 and len(str(12**28)) == 31
     and abs(float(28 * sp.log(12, 10)) - 30.21) < 0.01,
     "inversa, «Si se obtuvo n = 28»: 30/1.0791 ≈ 27.8 redondeado a 28 da 28·log10 12 ≈ 30.21 > 30, y 12^28 tiene 31 cifras")

# Ninguna respuesta nueva coincide con la clave de un oficial (ni la contiene, si tiene varias casillas)
import csv  # noqa: E402


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r["id"]: tuple(_norm_clave(tk) for tk in r["clave"].split("|"))
           for r in csv.DictReader(open(V.carpeta.parents[2] / "datos" / "problemas.csv", encoding="utf-8-sig"))}
_nuevas = {
    "combinada": {"48", "2"},
    "inversa": {"27"},
}
for _nombre, _resp in _nuevas.items():
    _iguales = [i for i, cl in _claves.items() if set(cl) == _resp]
    _contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= _resp]
    V.ok(not _iguales and not _contenidas,
         f"práctica {_nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")

V.fin()
