"""Verificación de R4 · MEXT 2021 · Sección 1 · Pregunta 5 (R2021-1-5), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado (leídos de la columna «enunciado» de reconstrucciones.csv) y la clave consensuada
     (V.clave), con el menor n hallado por búsqueda exacta en racionales, no por la fórmula con logaritmos;
  2. la confirmación independiente de cada resultado declarado (V.confirmar) y las comprobaciones de los
     renglones que la máquina no resuelve sola (equivalencias con n, cotas, redondeo);
  3. la Discusión (fórmula general con sus hipótesis y contraejemplos, estricto frente a no estricto, logaritmos
     de la sucesión, métodos), la Trampa, las reglas de «Lo que te llevas» y la cita a otro problema;
  4. la práctica gemela, leída de practica.tex: misma estructura (razón cociente de potencias de 2 y 3, ningún
     término igual al umbral, cociente lejos de un entero), respuesta única y limpia, su solución y
     V.clave_ajena con los \\Valor impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2021-1-5/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
R = sp.Rational
CARPETA = Path(__file__).resolve().parent
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
n, = V.simbolos("n")


def log10(v):
    return sp.log(v, 10)


def num(v, d=30):
    return sp.N(v, d)


def menor_n(a1, r, M, estricto=True, tope=400):
    """Menor n con a1·r^(n−1) > M (o ≥ M), por búsqueda exacta en racionales; None si no hay hasta `tope`."""
    for k in range(1, tope + 1):
        t = R(a1) * R(r) ** (k - 1)
        if (t > M) if estricto else (t >= M):
            return k
    return None


def decimal(tex):
    return R(tex.strip())


# =============================================================================================
# 0. Datos del enunciado (columna «enunciado» del CSV)
# =============================================================================================
enun = V.fila["enunciado"]
a1 = decimal(re.search(r"first term \\\((\d+(?:\.\d+)?)\\\)", enun).group(1))
r = decimal(re.search(r"common ratio \\\((\d+(?:\.\d+)?)\\\)", enun).group(1))
M = decimal(re.search(r"a_n > (\d+)", enun).group(1))
d2 = decimal(re.search(r"\\log_\{10\} 2 \\approx (0\.\d+)", enun).group(1))
d3 = decimal(re.search(r"\\log_\{10\} 3 \\approx (0\.\d+)", enun).group(1))
V.ok((a1, r, M, d2, d3) == (1, R(3, 2), 1000, R(3010, 10000), R(4771, 10000)),
     "datos del enunciado: primer término 1, razón 1.5, umbral 1000, log₁₀2 ≈ 0.3010 y log₁₀3 ≈ 0.4771")


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
N0 = menor_n(a1, r, M)
V.confirmar("solucion", "n", N0)
V.clave([N0])

# Renglón 1: término general a_n = 1·1.5^(n−1), por la recurrencia a_{k+1} = r·a_k desde a_1 = 1
term = [a1]
for _ in range(60):
    term.append(term[-1] * r)
V.ok(term[0] == 1 and all(term[k] == r ** k for k in range(61)),
     "a_1 = 1 y a_{k+1} = 1.5·a_k dan a_n = 1.5^(n−1) (n = 1, …, 61)",
     en=("solucion", "El término general es $a_n = 1 \\cdot 1.5^{n-1} = 1.5^{n-1}$"))
# Renglón 2: estrictamente creciente y el umbral no se pierde una vez pasado
V.ok(all(term[k + 1] == r * term[k] > term[k] > 0 for k in range(60)),
     "términos positivos con a_{n+1} = 1.5·a_n > a_n: estrictamente creciente",
     en=("solucion", "$a_{n+1} = 1.5\\,a_n > a_n$"))
sup = [k + 1 for k, t in enumerate(term) if t > M]
V.ok(sup == list(range(N0, 62)) and N0 == 19 and term[N0 - 2] <= M < term[N0 - 1],
     "los n con a_n > 1000 son exactamente n ≥ 19 (hasta n = 61): una vez superado, no se vuelve a bajar",
     en=("solucion", "si $a_j > 1000$"))
# Renglón 3: a_n > 1000 ⇔ (n − 1)·log₁₀ 1.5 > log₁₀ 1000 = 3, con los logaritmos exactos
L = log10(r)
V.ok(log10(M) == 3 and all((term[k] > M) == bool(num(k * L) > 3) for k in range(61)),
     "a_n > 1000 ⇔ (n − 1)·log₁₀ 1.5 > 3, comprobado para n = 1, …, 61 con el logaritmo exacto y log₁₀ 1000 = 3",
     en=("solucion", "a_n > 1000 \\iff (n - 1)\\log_{10} 1.5 > \\log_{10} 1000 = 3"))
# Renglón 4: log₁₀ 1.5 = log₁₀ 3 − log₁₀ 2 ≈ 0.4771 − 0.3010 = 0.1761
V.ok(sp.simplify(sp.expand_log(log10(r), force=True) - (log10(3) - log10(2))) == 0 and d3 - d2 == R(1761, 10000)
     and abs(num(L) - R(1761, 10000)) < R(1, 10000),
     "log₁₀ 1.5 = log₁₀ 3 − log₁₀ 2 y, con los datos, 0.4771 − 0.3010 = 0.1761 (el valor exacto es 0.17609…)",
     en=[("solucion", "\\log_{10} 1.5}{= \\log_{10}\\dfrac{3}{2}"), ("solucion", "= \\log_{10} 3 - \\log_{10} 2}"), ("solucion", "\\approx 0.4771 - 0.3010 = 0.1761")])
# Renglón 5: 3/0.1761 ≈ 17.04
cociente = R(3) / (d3 - d2)
V.ok(abs(num(cociente) - R(1704, 100)) < R(5, 1000) and d3 - d2 > 0,
     "3/0.1761 ≈ 17.04, con 0.1761 > 0 (el sentido de la desigualdad se conserva)",
     en=("solucion", "n - 1 > \\dfrac{3}{0.1761} \\approx 17.04"))
# Renglón 6: 17·0.1761 < 3 < 18·0.1761 y n = 19 es el menor
Ld = d3 - d2
V.ok(17 * Ld == R(29937, 10000) < 3 < 18 * Ld == R(31698, 10000)
     and min(m for m in range(1, 100) if m * Ld > 3) == 18 and 18 + 1 == N0,
     "17·0.1761 = 2.9937 < 3 < 3.1698 = 18·0.1761: el menor n − 1 con (n − 1)·0.1761 > 3 es 18 y n = 19 (el de la búsqueda exacta)",
     en=("solucion", "$17 \\cdot 0.1761 = 2.9937 < 3 < 3.1698 = 18 \\cdot 0.1761$"))

# Certificación del redondeo: los datos tienen cuatro decimales (error de como mucho 0.00005)
lo2, hi2 = d2 - R(5, 100000), d2 + R(5, 100000)
lo3, hi3 = d3 - R(5, 100000), d3 + R(5, 100000)
V.ok(lo2 == R(30095, 100000) and hi2 == R(30105, 100000) and lo3 == R(47705, 100000) and hi3 == R(47715, 100000)
     and lo2 <= num(log10(2)) < hi2 and lo3 <= num(log10(3)) < hi3,
     "el redondeo a cuatro decimales deja 0.30095 ≤ log₁₀ 2 < 0.30105 y 0.47705 ≤ log₁₀ 3 < 0.47715, y los valores exactos están dentro",
     en=("solucion", "0.30095 \\le \\log_{10} 2 < 0.30105"))
Lmin, Lmax = lo3 - hi2, hi3 - lo2
dif_ext = [(d3 + s3 * R(5, 100000)) - (d2 + s2 * R(5, 100000)) for s3 in (-1, 1) for s2 in (-1, 1)]
V.ok((Lmin, Lmax) == (R(1760, 10000), R(1762, 10000)) and (min(dif_ext), max(dif_ext)) == (Lmin, Lmax) and Lmin < num(L) < Lmax,
     "0.1760 < log₁₀ 3 − log₁₀ 2 < 0.1762 (se resta de la cota inferior de log₁₀ 3 la superior de log₁₀ 2 y al revés: los cuatro signos de ±0.00005 dan 0.1760 y 0.1762) y el valor exacto está dentro",
     en=("solucion", "0.1760 < \\log_{10} 3 - \\log_{10} 2 < 0.1762"))
V.ok(17 * Lmax == R(29954, 10000) < 3 < 18 * Lmin == R(3168, 1000),
     "17·0.1762 = 2.9954 < 3 < 3.168 = 18·0.1760",
     en=("solucion", "$17 \\cdot 0.1762 = 2.9954 < 3 < 3.168 = 18 \\cdot 0.1760$"))
rejilla = [Lmin + (Lmax - Lmin) * R(k, 200) for k in range(1, 200)]
V.ok(all(17 * x_ < 3 < 18 * x_ for x_ in rejilla) and all(min(m for m in range(1, 100) if m * x_ > 3) == 18 for x_ in rejilla),
     "para 199 valores de log₁₀ 1.5 compatibles con los datos, 17·L < 3 < 18·L y el menor n − 1 es 18 (el caso general es el criterio de la regla 3, probado abajo)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: n = ⌊log_r(M/a₁)⌋ + 2 para a₁ > 0, r > 1, M ≥ a₁
def n_formula(a, rr, MM):
    x_ = num(sp.log(R(MM) / R(a)) / sp.log(R(rr)), 40)
    return int(sp.floor(x_)) + 2


casos = [(a_, r_, M_) for a_ in (R(1, 2), 1, 3) for r_ in (R(11, 10), R(3, 2), 2, R(9, 2), 10) for M_ in (1, 2, 8, 10, 1000, 10 ** 6, R(7, 3))
         if M_ >= a_]
V.ok(all(n_formula(a_, r_, M_) == menor_n(a_, r_, M_) for a_, r_, M_ in casos),
     f"generalización: n = ⌊log_r(M/a₁)⌋ + 2 coincide con la búsqueda exacta en {len(casos)} casos con a₁ > 0, r > 1 y M ≥ a₁",
     en=("solucion", "El menor entero mayor que $x$ es $\\lfloor x \\rfloor + 1$"))
# Prueba general de la fórmula. Con a₁ > 0, r = 1 + h (h > 0) y M = a₁(1 + g) (g ≥ 0):
#   log(a₁ r^(n−1)) − log M = log r · ((n − 1) − x), con x = log(M/a₁)/log r, log r > 0 y x ≥ 0;
#   x = ⌊x⌋ + frac(x) con 0 ≤ frac(x) < 1, luego ⌊x⌋ ≤ x < ⌊x⌋ + 1; todo entero j ≤ ⌊x⌋ cumple j ≤ x,
#   así que el menor entero mayor que x es ⌊x⌋ + 1, y n − 1 = ⌊x⌋ + 1 da n = ⌊x⌋ + 2 ≥ 2.
a_s, h_s = sp.symbols("a_s h_s", positive=True)
g_s = sp.Symbol("g_s", nonnegative=True)
n_s = sp.Symbol("n_s")
r_s, M_s = 1 + h_s, a_s * (1 + g_s)
x_s = sp.log(M_s / a_s) / sp.log(r_s)
xg = sp.Symbol("xg", nonnegative=True)
d_s = sp.Symbol("d_s", integer=True, nonnegative=True)
V.ok(sp.expand(sp.expand_log(sp.log(a_s * r_s ** (n_s - 1)) - sp.log(M_s), force=True)
               - sp.log(r_s) * ((n_s - 1) - x_s)) == 0
     and sp.log(r_s).is_positive and sp.log(1 + g_s).is_nonnegative
     and (sp.frac(xg) >= 0) is sp.true and (sp.frac(xg) < 1) is sp.true and (sp.floor(xg) <= xg) is sp.true
     and sp.expand((xg - (sp.floor(xg) - d_s)).rewrite(sp.frac)).is_nonnegative
     and sp.floor(xg).is_integer and sp.floor(xg).is_nonnegative,
     "generalización, en general (a₁ > 0, r > 1, M ≥ a₁): a₁r^(n−1) > M ⇔ (n − 1) − x > 0 con log r > 0 y x = log_r(M/a₁) ≥ 0; "
     "⌊x⌋ ≤ x < ⌊x⌋ + 1 y todo entero j ≤ ⌊x⌋ cumple j ≤ x, luego el menor entero mayor que x es ⌊x⌋ + 1 y n = ⌊x⌋ + 2 ≥ 2")
# La equivalencia con n y las letras, comprobada con los mismos casos y con el valor exacto del logaritmo
V.ok(all((a_ * r_ ** (k - 1) > M_) == bool(num(sp.log(R(M_) / a_) / sp.log(r_), 40) < k - 1) for a_, r_, M_ in casos
         for k in range(1, 60)),
     "generalización: a₁·r^(n−1) > M ⇔ n − 1 > log_r(M/a₁) (n = 1, …, 59, en todos los casos)",
     en=[("solucion", "a_1 r^{n-1} > M \\iff (n - 1)\\log_{10} r > \\log_{10}\\dfrac{M}{a_1}"),
         ("solucion", "n - 1 > \\dfrac{\\log_{10}(M/a_1)}{\\log_{10} r}")])
# x entero: la desigualdad estricta exige un paso más (a₁ = 1, r = 2, M = 8: x = 3, n = 5)
V.ok(sp.log(8, 2) == 3 and menor_n(1, 2, 8) == 5 == int(sp.floor(sp.log(8, 2))) + 2 and menor_n(1, 2, 8, estricto=False) == 4,
     "generalización, x entero: con a₁ = 1, r = 2, M = 8 es x = 3 y n = 5 = ⌊x⌋ + 2 (con «≥» sería 4)")
xv = num(log10(M) / L)
V.ok(abs(xv - R(1704, 100)) < R(5, 1000) and int(sp.floor(xv)) + 2 == 19 == N0 and sp.log(R(3, 2), 10) == L,
     "aquí x = log_{3/2} 1000 ≈ 17.04 y n = 17 + 2 = 19",
     en=("solucion", "$x = \\log_{3/2} 1000 \\approx 17.04$"))
# Hipótesis: M < a₁, 0 < r < 1
V.ok((a1, r) == (1, R(3, 2)) and menor_n(a1, r, R(1, 2)) == 1 and n_formula(a1, r, R(1, 2)) == 0
     and menor_n(a1, r, R(1, 1000)) == 1 and n_formula(a1, r, R(1, 1000)) == -16,
     "hipótesis M ≥ a₁: con a₁ = 1, r = 3/2, M = 1/2 el primer término ya supera M (n = 1) y la fórmula daría "
     "⌊log_{3/2}(1/2)⌋ + 2 = 0 (con M = 1/1000, −16): si M < a₁, la fórmula no siempre da n = 1")
# «No siempre»: con a₁/r ≤ M < a₁ la fórmula sí da 1; solo falla cuando M < a₁/r
casos_bajo = [(a_, r_, a_ * f_) for a_ in (R(1, 2), 1, 3) for r_ in (R(11, 10), R(3, 2), 2, R(9, 2), 10)
              for f_ in (R(99, 100), R(9, 10), R(7, 10), R(1, 2), R(1, 10), R(1, 1000))]
V.ok(n_formula(1, R(3, 2), R(9, 10)) == 1 == menor_n(1, R(3, 2), R(9, 10))
     and n_formula(1, R(3, 2), R(7, 10)) == 1 == menor_n(1, R(3, 2), R(7, 10))
     and all(menor_n(a_, r_, M_) == 1 for a_, r_, M_ in casos_bajo)
     and all((n_formula(a_, r_, M_) == 1) == (M_ * r_ >= a_) for a_, r_, M_ in casos_bajo)
     and any(M_ * r_ >= a_ for a_, r_, M_ in casos_bajo) and any(M_ * r_ < a_ for a_, r_, M_ in casos_bajo),
     f"hipótesis M ≥ a₁, «no siempre»: con M < a₁ el menor n es 1, y la fórmula da 1 exactamente cuando a₁/r ≤ M "
     f"(a₁ = 1, r = 3/2: M = 9/10 y M = 7/10 dan 1; {len(casos_bajo)} casos con M < a₁, a ambos lados de a₁/r)")
V.ok(menor_n(1, R(2, 3), 1000) is None and all(R(2, 3) ** k <= 1 for k in range(400)),
     "hipótesis r > 1: con a₁ = 1, r = 2/3 y M = 1000, a_n ≤ 1 para todo n y ningún término pasa de M")
# Estricto frente a no estricto: ningún a_n vale 1000
V.ok(all(term[k] != M for k in range(61)) and menor_n(a1, r, M, estricto=False) == N0
     and all((3 ** k) % 2 == 1 and (M * 2 ** k) % 2 == 0 for k in range(1, 61)) and term[0] == 1 != M,
     "ningún a_n vale 1000: a_n = 1000 ⇔ 3^(n−1) = 1000·2^(n−1), con primer miembro impar y segundo par si n ≥ 2, y a_1 = 1; con «≥» el menor n es el mismo, 19")

# 2.2 La matemática detrás
V.ok(all(sp.simplify(sp.expand_log(log10(term[k + 1]) - log10(term[k]), force=True) - L) == 0 for k in range(40))
     and all(abs(num(log10(term[k])) - k * num(L)) < R(1, 10 ** 20) for k in range(61)),
     "log₁₀ a_n = (n − 1)·log₁₀ 1.5: los logaritmos forman una sucesión aritmética de diferencia log₁₀ 1.5 ≈ 0.1761")
V.ok(all((int(sp.floor(num(log10(term[k])))) >= 3) == (term[k] >= 1000) for k in range(61))
     and all((sp.floor(term[k]) >= 1000) == (term[k] >= 1000) for k in range(61)),
     "⌊log₁₀ a_n⌋ ≥ 3 ⇔ a_n ≥ 1000 ⇔ la parte entera de a_n tiene al menos 4 cifras (n = 1, …, 61)")
V.ok(abs(1 / Ld - R(568, 100)) < R(5, 1000) and abs(num(r ** (1 / Ld)) - 10) < R(1, 10),
     "1/0.1761 ≈ 5.68 y 1.5^(1/0.1761) ≈ 10: cada 5.68 términos el valor se multiplica por 10 aproximadamente")
e16 = OFICIALES["B2019-1-6"]
V.ok("6^{100}" in e16["enunciado"] and "number of digits" in e16["enunciado"]
     and "\\log_{10}2\\approx0.3010" in e16["enunciado"].replace(" ", "")
     and "\\log_{10}3\\approx0.4771" in e16["enunciado"].replace(" ", "") and e16["clave"].strip() == "78 | 6",
     "cita B2019-1-6: mismos datos y número de cifras de 6^100 (clave oficial 78 | 6)")

# 2.3 Método directo: 17.04 queda a 0.04 de 17 y el error de los datos lo mueve ≈ 0.01
mueve = max(abs(num(R(3) / Lmax) - num(cociente)), abs(num(R(3) / Lmin) - num(cociente)))
V.ok(abs(num(cociente) - 17 - R(4, 100)) < R(1, 100) and mueve < R(15, 1000) and num(R(3) / Lmax) > 17,
     "método directo: 3/0.1761 está a ≈ 0.04 del entero 17 y los datos lo mueven menos de 0.015: el cociente sigue por encima de 17")
# 2.4 Método general: cuadrados sucesivos
p2, p4, p8 = r ** 2, r ** 4, r ** 8
V.ok(p2 == R(225, 100) == r * r and p4 == p2 ** 2 == R(50625, 10000)
     and p8 == p4 ** 2 == R(2562890625, 10 ** 8) == 25 + R(625, 1000) + R(390625, 10 ** 8)
     and (5 + R(625, 10000)) ** 2 == p8,
     "método general: 1.5² = 2.25, 1.5⁴ = 2.25² = 5.0625 y 1.5⁸ = 5.0625² = (5 + 0.0625)² = 25 + 0.625 + 0.00390625 = 25.62890625, exactos",
     en=[("solucion", "1.5^2 = 2.25,\\quad 1.5^4 = 2.25^2 = 5.0625"),
         ("solucion", "1.5^8 = 5.0625^2 = 25.62890625"),
         ("solucion", "el cuadrado de $5 + 0.0625$ es $25 + 0.625$ más $0.00390625$")])
p16 = r ** 16
V.ok(p16 == p8 ** 2 and abs(num(p16) - R(65684, 100)) < R(5, 1000),
     "método general: 1.5¹⁶ = 25.62890625² ≈ 656.84 (a la centésima; el valor exacto es 656.8408…)",
     en=("solucion", "1.5^{16} = 25.62890625^2 \\approx 656.84"))
v17, v18 = a1 * r ** (N0 - 2), a1 * r ** (N0 - 1)
V.ok(N0 - 2 == 17 and R(65684, 100) * r == R(98526, 100) and abs(num(v17) - R(98526, 100)) < R(5, 1000) and v17 < M < v18
     and abs(R(98526, 100) * r - R(14779, 10)) < R(5, 100) and abs(num(v18) - R(14779, 10)) < R(5, 100)
     and r == R(3, 2) and 3 ** (N0 - 2) < M * 2 ** (N0 - 2) and 3 ** (N0 - 1) > M * 2 ** (N0 - 1),
     "método general: 656.84·1.5 = 985.26 ≈ 1.5¹⁷ < 1000 < 1.5¹⁸ ≈ 985.26·1.5 ≈ 1477.9, a la última cifra impresa (exacto: 3¹⁷ < 1000·2¹⁷ y 3¹⁸ > 1000·2¹⁸)",
     en=[("solucion", "1.5^{17} \\approx 656.84 \\cdot 1.5 = 985.26 < 1000"),
         ("solucion", "1.5^{18} \\approx 985.26 \\cdot 1.5 \\approx 1477.9 > 1000")])

# =============================================================================================
# 3. Trampa
# =============================================================================================
n_trampa = min(m for m in range(1, 100) if r ** m > M)
n_trampa_log = min(m for m in range(1, 100) if m * Ld > log10(M))
V.ok(menor_n(a1, r, M) == N0 == 19 and n_trampa == n_trampa_log == N0 - 1 == 18,
     "Trampa: con a_n = 1.5^n el menor n con 1.5^n > 1000 (y con n·0.1761 > 3) es 18, y la respuesta es 19")
V.ok(abs(num(v17) - R(9853, 10)) < R(5, 100) and v17 < M and menor_n(a1, r, M) - 1 == n_trampa
     and a1 == 1 and r != a1,
     "Trampa: a_18 = 1.5^17 ≈ 985.3 < 1000; y 1.5^n vale 1.5 en n = 1, mientras que a_1 = 1 = 1.5^0")

# =============================================================================================
# 4. Lo que te llevas
# =============================================================================================
# Regla 1: n = ⌊log_r(M/a₁)⌋ + 2 con a₁ > 0, r > 1, M ≥ a₁; contraejemplos de cada hipótesis
V.ok(all(n_formula(a_, r_, M_) == menor_n(a_, r_, M_) for a_, r_, M_ in casos) and len(casos) > 50,
     "regla 1: la fórmula con a₁ > 0, r > 1 y M ≥ a₁ coincide con la búsqueda exacta")
V.ok(R(1, 2) < a1 and menor_n(a1, r, R(1, 2)) == 1 and n_formula(a1, r, R(1, 2)) != 1 and menor_n(2, 3, 1) == 1,
     "regla 1, hipótesis M ≥ a₁: con los a₁ y r del problema y M = 1/2 < a₁, el menor n es 1 y la fórmula no lo da (también a₁ = 2, r = 3, M = 1)")
V.ok(menor_n(1, R(2, 3), 1) is None and menor_n(5, R(1, 2), 5) is None,
     "regla 1, hipótesis r > 1: con 0 < r < 1 no hay ningún n con a_n > a₁ (puede no existir)")
V.ok(menor_n(-1, 2, -1) is None and all(R(-1) * 2 ** (k - 1) <= -1 for k in range(1, 60)),
     "regla 1, hipótesis a₁ > 0: con a₁ = −1 y r = 2 la sucesión decrece y ningún término pasa de M = −1")
V.ok(menor_n(1, 1, 1) is None and menor_n(1, 1, R(1, 2)) == 1,
     "regla 1, r = 1 (no es r > 1): la sucesión es constante, y nunca pasa de M = a₁")

# Regla 3: criterio con las cotas de log₁₀ r
def seguro(m, Lmn, Lmx, c):
    """(m − 1)·L_max ≤ c ≤ m·L_min."""
    return (m - 1) * Lmx <= c <= m * Lmn


def n_con(Lv, c):
    """Menor m con m·L > c, es decir, n − 1."""
    return min(m for m in range(0, 2000) if m * Lv > c)


def n_con_z(Lv, c):
    """Menor entero m (también negativo) con m·L > c."""
    return min(m for m in range(-2000, 2000) if m * Lv > c)


V.ok(seguro(18, Lmin, Lmax, 3) and all(n_con(x_, 3) == 18 for x_ in rejilla),
     "regla 3: aquí m = 18, 17·0.1762 = 2.9954 ≤ 3 ≤ 3.168 = 18·0.1760, y todos los valores compatibles dan n − 1 = 18")
ok_regla = True
for Lmn, Lmx in ((R(1760, 10000), R(1762, 10000)), (R(6530, 10000), R(6534, 10000)), (R(3, 10), R(31, 100))):
    for c in (R(1), R(2), R(3), R(5), R(6), R(11, 2)):
        for m in range(1, 60):
            if seguro(m, Lmn, Lmx, c):
                vals = [Lmn + (Lmx - Lmn) * R(k, 50) for k in range(1, 50)]
                ok_regla &= all(n_con(x_, c) == m for x_ in vals)
V.ok(ok_regla, "regla 3: si (m − 1)·L_max ≤ c ≤ m·L_min, el menor m con m·L > c es el mismo para todo L entre las cotas (tres pares de cotas, seis valores de c)")
# Prueba general del criterio. Sean m = q + 1 entero ≥ 1, L > 0 y L_min = L − t, L_max = L + t' (t, t' > 0).
#   Si c = m·L_min − s (s ≥ 0, es decir, c ≤ m·L_min): m·L − c = m·t + s > 0.
#   Si c = q·L_max + s' (s' ≥ 0, es decir, c ≥ (m − 1)·L_max): para j = q − d (d ≥ 0 entero),
#   j·L − c = −q·t' − s' − d·L ≤ 0. Luego m·L > c y ningún entero j ≤ m − 1 lo cumple: el menor es m.
q_s = sp.Symbol("q_s", integer=True, nonnegative=True)
dj_s = sp.Symbol("dj_s", integer=True, nonnegative=True)
L_s, t_s, tp_s = sp.symbols("L_s t_s tp_s", positive=True)
s_s, sp_s = sp.symbols("s_s sp_s", nonnegative=True)
m_s = q_s + 1
arriba = sp.expand(m_s * L_s - (m_s * (L_s - t_s) - s_s))
abajo = sp.expand((q_s - dj_s) * L_s - (q_s * (L_s + tp_s) + sp_s))
V.ok(arriba == sp.expand(m_s * t_s + s_s) and arriba.is_positive
     and abajo == sp.expand(-q_s * tp_s - sp_s - dj_s * L_s) and abajo.is_nonpositive,
     "regla 3, en general: con m entero ≥ 1, L_min < L < L_max y L > 0, c ≤ m·L_min da m·L − c = m·t + s > 0 y "
     "c ≥ (m − 1)·L_max da j·L − c ≤ 0 para todo entero j ≤ m − 1: el menor entero con j·L > c es m para todo L entre las cotas")
c985 = num(log10(985))
bajo, alto = R(17601, 100000), R(17619, 100000)
V.ok(Lmin < bajo < alto < Lmax and not seguro(17, Lmin, Lmax, c985) and not seguro(18, Lmin, Lmax, c985)
     and n_con(bajo, c985) == 18 and n_con(alto, c985) == 17,
     "regla 3, contraejemplo: con M = 985, c = log₁₀ 985 ≈ 2.9934 no cumple el criterio y los datos no deciden (L = 0.17601 da n = 19; L = 0.17619 da n = 18)")
# Regla 2: cota de error. Cota (k + 1)·0.00005 para k·log₁₀ 3 − log₁₀ 2: los extremos se alcanzan con los extremos de los datos
E = R(5, 100000)
cota_k = True
for k in range(1, 8):
    valor = k * d3 - d2
    extremos = [k * (d3 + s3 * E) - (d2 + s2 * E) - valor for s3 in (-1, 1) for s2 in (-1, 1)]
    cota_k &= max(abs(e) for e in extremos) == (k + 1) * E
V.ok(cota_k, "regla 2: con datos de error de como mucho 0.00005, k·log₁₀ 3 − log₁₀ 2 tiene error de como mucho (k + 1)·0.00005, y la cota se alcanza en los extremos (k = 1, …, 7); con k = 1, una diferencia de dos datos tiene error ≤ 0.0001")
# Prueba general de la cota. Con k entero ≥ 1 y errores e₃, e₂ en [−E, E]: si e₃ = E − u y e₂ = v − E (u, v ≥ 0),
#   (k + 1)E − (k·e₃ − e₂) = k·u + v ≥ 0; si e₃ = u − E y e₂ = E − v, (k + 1)E + (k·e₃ − e₂) = k·u + v ≥ 0.
#   Luego |k·e₃ − e₂| ≤ (k + 1)E, con igualdad en e₃ = E, e₂ = −E.
k_s = sp.Symbol("k_s", integer=True, positive=True)
E_s = sp.Symbol("E_s", positive=True)
u_s, v_s = sp.symbols("u_s v_s", nonnegative=True)
e3_s, e2_s = sp.symbols("e3_s e2_s", real=True)
err = k_s * e3_s - e2_s
sup_k = sp.expand(((k_s + 1) * E_s - err).subs({e3_s: E_s - u_s, e2_s: v_s - E_s}))
inf_k = sp.expand(((k_s + 1) * E_s + err).subs({e3_s: u_s - E_s, e2_s: E_s - v_s}))
V.ok(sup_k == k_s * u_s + v_s and sup_k.is_nonnegative and inf_k == k_s * u_s + v_s and inf_k.is_nonnegative
     and sp.expand(err.subs({e3_s: E_s, e2_s: -E_s}) - (k_s + 1) * E_s) == 0
     and sp.expand(err.subs({k_s: 1, e3_s: E_s, e2_s: -E_s})) == 2 * E_s and 2 * E == R(1, 10000),
     "regla 2, en general: con k entero ≥ 1 y errores de los datos en [−E, E], |k·e₃ − e₂| ≤ (k + 1)E por la desigualdad "
     "triangular y se alcanza con e₃ = E, e₂ = −E; con k = 1 y E = 0.00005, la cota es 0.0001")
# r = p/q con log₁₀ p y log₁₀ q datos de cuatro decimales: log₁₀ r = log₁₀ p − log₁₀ q tiene error ≤ 0.0001
cota_pq = True
for p_, q_ in ((3, 2), (7, 3), (5, 2), (11, 7), (13, 10)):
    dp, dq = R(round(num(log10(p_)) * 10000)) / 10000, R(round(num(log10(q_)) * 10000)) / 10000
    cota_pq &= abs(num(log10(p_)) - dp) <= E and abs(num(log10(q_)) - dq) <= E
    cota_pq &= abs(num(log10(R(p_, q_))) - (dp - dq)) <= 2 * E
    extremos = [(dp + s1 * E) - (dq + s2 * E) - (dp - dq) for s1 in (-1, 1) for s2 in (-1, 1)]
    cota_pq &= max(abs(e) for e in extremos) == 2 * E == R(1, 10000)
V.ok(cota_pq, "regla 2: si r = p/q y log₁₀ p, log₁₀ q son datos de cuatro decimales, log₁₀ r = log₁₀ p − log₁₀ q "
     "difiere del valor exacto en ≤ 0.0001 y esa cota se alcanza en los extremos (r = 3/2, 7/3, 5/2, 11/7, 13/10)")
# Contraejemplo de «toda diferencia tiene error ≤ 0.0001»: 2·log₁₀ 3 − log₁₀ 2 también es una diferencia
l3x, l2x = d3 + R(49, 1000000), d2 - R(49, 1000000)
V.ok(abs(l3x - d3) <= E and abs(l2x - d2) <= E and (2 * l3x - l2x) - (2 * d3 - d2) == R(147, 1000000) > R(1, 10000),
     "regla 2, hipótesis «diferencia de dos datos»: con log₁₀ 3 = 0.477149 y log₁₀ 2 = 0.300951 (compatibles con los datos), "
     "2·log₁₀ 3 − log₁₀ 2 se aleja 0.000147 > 0.0001 de 2·0.4771 − 0.3010")
# Contraejemplo de la hipótesis M ≥ a₁: con c < 0 el criterio «certifica» un m negativo
c_neg = log10(R(1, 1000))
m_neg = min(m for m in range(-100, 100) if m * Ld > c_neg)
V.ok(c_neg == -3 and m_neg == -17 and seguro(m_neg, Lmin, Lmax, c_neg) and all(n_con_z(x_, c_neg) == -17 for x_ in rejilla)
     and menor_n(1, R(3, 2), R(1, 1000)) == 1 != m_neg + 1,
     "regla 3, hipótesis M ≥ a₁: con M/a₁ = 1/1000, c = −3 < 0 y el «menor entero m con m·log₁₀ r > c» es −17, que cumple el criterio "
     "y daría n = −16, mientras que el menor n con a_n > M es 1")
# Contraejemplo de la hipótesis r > 1: con 0 < r < 1 el logaritmo es negativo y no hay menor m
V.ok(log10(R(2, 3)) < 0 and all(m * num(log10(R(2, 3))) <= 3 for m in range(0, 400)) and menor_n(1, R(2, 3), 1000) is None,
     "regla 3, hipótesis r > 1: con r = 2/3, log₁₀ r < 0, ningún m ≥ 0 cumple m·log₁₀ r > 3 y ningún término pasa de 1000")

# =============================================================================================
# 5. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
prac = (CARPETA / "practica.tex").read_text(encoding="utf-8")
ag = decimal(re.search(r"first term \$(\d+(?:\.\d+)?)\$", prac).group(1))
rg = decimal(re.search(r"common ratio \$(\d+(?:\.\d+)?)\$", prac).group(1))
Mg = R(10) ** int(re.search(r"a_n > 10\^\{(\d+)\}", prac).group(1))
kg = int(sp.log(Mg, 10))
V.ok(ag == 1 and rg == R(9, 2) and Mg == 10 ** 12 and R(10) ** kg == Mg
     and re.search(r"\\log_\{10\} 2 \\approx 0\.3010", prac) and re.search(r"\\log_\{10\} 3 \\approx 0\.4771", prac)
     and prac.count("\\casilla") == 1,
     "gemela: primer término 1, razón 4.5, umbral 10¹², los mismos datos y una casilla")
Ng = menor_n(ag, rg, Mg)
V.confirmar("respuestas", "n", Ng)
terg = [R(ag) * R(rg) ** k for k in range(60)]
V.ok(all(terg[k + 1] == rg * terg[k] > terg[k] > 0 for k in range(59)) and rg > 1,
     "gemela: a_n = 4.5^(n−1) con términos positivos y razón > 1: estrictamente creciente",
     en=("respuestas", "creciente porque $4.5 > 1$"))
Lg = log10(rg)
V.ok(log10(Mg) == kg == 12 and all((terg[k] > Mg) == bool(num(k * Lg) > kg) for k in range(60)),
     "gemela: a_n > 10¹² ⇔ (n − 1)·log₁₀ 4.5 > 12, comprobado para n = 1, …, 60",
     en=("respuestas", "a_n > 10^{12} \\iff (n - 1)\\log_{10} 4.5 > \\log_{10} 10^{12} = 12"))
Ldg = 2 * d3 - d2
V.ok(rg == R(9, 2) == R(3, 1) ** 2 / 2 and sp.simplify(sp.expand_log(log10(rg), force=True) - (2 * log10(3) - log10(2))) == 0
     and Ldg == R(6532, 10000) and abs(num(Lg) - Ldg) < R(1, 10000),
     "gemela: log₁₀ 4.5 = 2·log₁₀ 3 − log₁₀ 2 ≈ 2·0.4771 − 0.3010 = 0.6532 (el valor exacto es 0.65321…)",
     en=[("respuestas", "\\log_{10} 4.5}{= \\log_{10}\\dfrac{9}{2}"), ("respuestas", "\\approx 2 \\cdot 0.4771 - 0.3010 = 0.6532")])
cg = R(kg) / Ldg
V.ok(abs(num(cg) - R(1837, 100)) < R(5, 1000) and Ldg > 0,
     "gemela: 12/0.6532 ≈ 18.37",
     en=("respuestas", "n - 1 > \\dfrac{12}{0.6532} \\approx 18.37"))
mg = min(m for m in range(1, 100) if m * Ldg > kg)
V.ok((mg - 1) * Ldg == R(117576, 10000) < kg < mg * Ldg == R(124108, 10000) and mg == 19
     and mg + 1 == Ng == 20,
     "gemela: 18·0.6532 = 11.7576 < 12 < 12.4108 = 19·0.6532: el menor n − 1 es 19 y n = 20 (el de la búsqueda exacta)",
     en=("respuestas", "$18 \\cdot 0.6532 = 11.7576 < 12 < 12.4108 = 19 \\cdot 0.6532$"))
Lgmin, Lgmax = 2 * lo3 - hi2, 2 * hi3 - lo2
V.ok((Lgmin, Lgmax) == (R(65305, 100000), R(65335, 100000)) and Lgmin < num(Lg) < Lgmax
     and (mg - 1) * R(6534, 10000) == R(117612, 10000) < kg < mg * R(6530, 10000) == R(12407, 1000)
     and Lgmin > R(6530, 10000) and Lgmax < R(6534, 10000)
     and seguro(mg, Lgmin, Lgmax, kg) and (Lgmax - Ldg, Ldg - Lgmin) == (R(15, 100000), R(15, 100000)),
     "gemela: con el error de los datos, 0.6530 < log₁₀ 4.5 < 0.6534 (error ≤ 0.00015) y 18·0.6534 = 11.7612 < 12 < 12.407 = 19·0.6530 (criterio de la regla 3 con m = 19)",
     en=("respuestas", "Con el error de los datos, $0.6530 < \\log_{10} 4.5 < 0.6534$"))
t18, t19 = terg[Ng - 2], terg[Ng - 1]
V.ok(abs(num(t18 / 10 ** 11) - R(573, 100)) < R(5, 1000) and abs(num(t19 / 10 ** 12) - R(258, 100)) < R(5, 1000)
     and t18 == rg ** 18 and t19 == rg ** 19 and t18 < Mg < t19,
     "gemela: a_19 = 4.5¹⁸ ≈ 5.73·10¹¹ < 10¹² y a_20 = 4.5¹⁹ ≈ 2.58·10¹² > 10¹²",
     en=("respuestas", "Sin logaritmos"))
# Misma propiedad que el oficial: ningún término vale el umbral, y el cociente queda lejos de un entero
V.ok(all(t != Mg for t in terg) and all((9 ** k) % 2 == 1 and (Mg * 2 ** k) % 2 == 0 for k in range(1, 60))
     and menor_n(ag, rg, Mg, estricto=False) == Ng,
     "gemela: ningún término vale 10¹² (9^(n−1) impar frente a 10¹²·2^(n−1) par), luego «>» y «≥» dan lo mismo")
V.ok(abs(num(cg) - round(num(cg))) > R(1, 10) and abs(num(R(kg) / Lgmax) - round(num(cg))) > R(1, 10)
     and abs(num(R(kg) / Lgmin) - round(num(cg))) > R(1, 10) and int(sp.floor(num(R(kg) / Lgmax))) == int(sp.floor(num(R(kg) / Lgmin))) == 18,
     "gemela: 12/log₁₀ 4.5 queda a más de 0.1 de un entero aun con el error de los datos, como 3/log₁₀ 1.5 en el problema")
# «Si se obtuvo n = 19»: con a_n = 4.5^n
n_trampa_g = min(m for m in range(1, 100) if rg ** m > Mg)
V.ok(n_trampa_g == Ng - 1 == 19 and min(m for m in range(1, 100) if m * Ldg > kg) == 19
     and rg ** 18 < Mg and rg != ag,
     "gemela, «Si se obtuvo n = 19»: con a_n = 4.5^n se obtiene n = 19, pero a_19 = 4.5¹⁸ no pasa de 10¹² y 4.5^n no da a_1 = 1")
V.clave_ajena([Ng])

# =============================================================================================
V.fin()
