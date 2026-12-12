"""Verificación de R23 · MEXT 2027 · Sección 1 · Pregunta 3 (R2027-1-3), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado y la clave consensuada de contenido/reconstrucciones/reconstrucciones.csv
     (V.clave), con el número de cifras contado en el entero exacto y deducido del dato log10 2 = 0.3010;
  2. la lectura de la torre (de arriba abajo) frente a la de los paréntesis, y la certificación del redondeo
     con el intervalo del dato;
  3. la Discusión (generalización k^(k^k) frente a (k^k)^k, precisión del dato con su contraejemplo n = 196,
     método directo), la Trampa, las reglas con sus hipótesis y contraejemplos, y la cita a B2019-1-6;
  4. la práctica gemela: mismo esqueleto y mismo dato, respuesta única y limpia, su solución y
     V.clave_ajena con los \\Valor impresos en respuestas.tex; la base y el dato de la gemela se leen del
     enunciado impreso en practica.tex (si cambia, o pierde su forma, la verificación falla).

Uso:  python contenido/reconstrucciones/R2027-1-3/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from math import floor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
k, n = V.simbolos("k n", positive=True, integer=True)
R = sp.Rational
L2 = sp.log(2, 10)                     # log10 2 exacto
DATO = R(3010, 10000)                  # dato del enunciado
ERR = R(5, 100000)                     # error máximo de un dato de cuatro decimales
LO, HI = DATO - ERR, DATO + ERR        # 0.30095 y 0.30105
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def cifras(N):
    """Número de cifras decimales de un entero positivo, contado en su expresión exacta."""
    return len(str(N))


def exponente_de(N, base):
    """e con N = base**e exactamente (None si N no es potencia de la base)."""
    e = sp.multiplicity(base, N)
    return e if base**e == N else None


def cifras_con_dato(exp_dato):
    """Número de cifras deducido de un logaritmo decimal aproximado: parte entera más uno."""
    return floor(exp_dato) + 1


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
A = 4**(4**4)                          # torre: de arriba abajo
B = (4**4)**4
V.ok(4**4 == 256 and A == 4**256, "4⁴ = 256 y la torre 4^(4^4) es 4^256 (exponente calculado primero)",
     en=("solucion", "$4^4 = 256$, luego $A = 4^{(4^4)} = 4^{256}$"))
eA, eB = exponente_de(A, 2), exponente_de(B, 2)
V.ok(eA == 2 * 256 == 512 and A == (2**2)**256, "A = (2²)^256 = 2^(2·256) = 2^512",
     en=("solucion", "= (2^2)^{256} = 2^{2 \\cdot 256} = 2^{512}"))
V.ok(eB == 2 * 16 == 32 and B == 4**(4 * 4) == 4**16 == (2**2)**16,
     "B = 4^(4·4) = 4^16 = (2²)^16 = 2^32: los paréntesis multiplican los exponentes",
     en=("solucion", "= 4^{4 \\cdot 4} = 4^{16} = (2^2)^{16} = 2^{32}"))
V.ok(A != B and 4**4 != 4 * 4,
     "las dos lecturas de 4^4^4 dan números distintos (exponentes 256 y 16): la convención importa")
V.exento("solucion", "Sean $A = 4^{4^4}$ y $B = (4^4)^4$", "definición de A y B, los números del enunciado")

lA, lB = eA * DATO, eB * DATO          # logaritmos con el dato
V.ok(lA == R(154112, 1000) and sp.simplify(sp.log(A, 10) - eA * L2) == 0,
     "log₁₀ A = 512 log₁₀ 2 ≈ 512·0.3010 = 154.112",
     en=("solucion", "$\\log_{10} A = 512\\log_{10} 2 \\approx 512 \\cdot 0.3010 = 154.112$"))
cA = cifras_con_dato(lA)
V.ok(154 <= lA < 155 and cA == 155 and cifras(A) == cA,
     "154 ≤ 154.112 < 155: con la parte entera del valor aproximado, A tendría 155 cifras (contadas en el entero "
     "exacto, a falta de certificar el redondeo)",
     en=("solucion", "$A$ tiene $154 + 1 = 155$ cifras"))
V.ok(lB == R(9632, 1000) and sp.simplify(sp.log(B, 10) - eB * L2) == 0,
     "log₁₀ B = 32 log₁₀ 2 ≈ 32·0.3010 = 9.632",
     en=("solucion", "$\\log_{10} B = 32\\log_{10} 2 \\approx 32 \\cdot 0.3010 = 9.632$"))
cB = cifras_con_dato(lB)
V.ok(9 <= lB < 10 and cB == 10 and cifras(B) == cB and B == 4294967296,
     "9 ≤ 9.632 < 10: con la parte entera del valor aproximado, B tendría 10 cifras (B = 4294967296)",
     en=("solucion", "$B$ tiene $9 + 1 = 10$ cifras"))

# Certificación del redondeo: el valor exacto de log10 2 está en [0.30095, 0.30105)
V.ok(LO <= L2 < HI and LO == R(30095, 100000) and HI == R(30105, 100000),
     "el dato de cuatro decimales encierra log₁₀ 2: 0.30095 ≤ log₁₀ 2 < 0.30105")
V.ok(eA * LO == R(1540864, 10000) and eA * HI == R(1541376, 10000) and 154 < eA * LO <= sp.log(A, 10) < eA * HI < 155
     and eA * ERR == R(256, 10000),
     "512·0.30095 = 154.0864 ≤ log₁₀ A < 154.1376 = 512·0.30105, dentro de (154, 155); error ≤ 0.0256",
     en=("solucion", "$512 \\cdot 0.30095 = 154.0864$"))
V.ok(eB * LO == R(96304, 10000) and eB * HI == R(96336, 10000) and 9 < eB * LO <= sp.log(B, 10) < eB * HI < 10
     and eB * ERR == R(16, 10000),
     "32·0.30095 = 9.6304 ≤ log₁₀ B < 9.6336 = 32·0.30105, dentro de (9, 10); error ≤ 0.0016",
     en=("solucion", "$32 \\cdot 0.30095 = 9.6304$"))
V.ok(154 < eA * LO and eA * HI < 155 and 10**154 < A < 10**155 and cifras(A) == 155
     and 9 < eB * LO and eB * HI < 10 and 10**9 < B < 10**10 and cifras(B) == 10,
     "tras la certificación: 154 < log₁₀ A < 155 y 9 < log₁₀ B < 10, luego 10^154 < A < 10^155 y 10^9 < B < 10^10 "
     "(comprobado en los enteros exactos): 155 y 10 cifras")
exactoA = sp.N(sp.log(A, 10), 20)
V.ok(sp.floor(10**3 * eA * L2) == 154127 and floor(exactoA) == floor(lA) == 154,
     f"valor exacto log₁₀ A = {exactoA} = 154.127… (truncado a tres decimales: ⌊10³·512 log₁₀ 2⌋ = 154127), "
     "con la misma parte entera que 154.112",
     en=("solucion", "\\log_{10} A = 154.127\\ldots"))

V.clave([cA, cB])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: k^(k^k) frente a (k^k)^k = k^(k²), k entero ≥ 2
V.ok(sp.powsimp((k**k)**k, force=True) == k**(k**2) and sp.expand(k**2 * k**(k - 2) - k**k) == 0
     and sp.powsimp(k**2 * k**(k - 2)) == k**k,
     "generalización: (k^k)^k = k^(k·k) = k^(k²) y k^k = k²·k^(k−2) (identidades)",
     en=[("solucion", "(k^k)^k = k^{k \\cdot k} = k^{k^2}"), ("solucion", "Si $k \\ge 3$: $k^k = k^2 \\cdot k^{k-2}")])
# Prueba general con logaritmos: k = j + 2 con j entero ≥ 1 (k ≥ 3).
#   ln(k^(k−2)) − ln k = (j − 1)·ln(j + 2) ≥ 0   ⇒ k^(k−2) ≥ k
#   ln(k³) − ln(k²) = ln(j + 2) > 0               ⇒ k³ > k²
j = sp.Symbol("j", integer=True, positive=True)
kk = j + 2
d1 = sp.expand_log(sp.log(kk**(kk - 2)) - sp.log(kk), force=True)
d2 = sp.expand_log(sp.log(kk**3) - sp.log(kk**2), force=True)
V.ok(sp.simplify(d1 - (j - 1) * sp.log(j + 2)) == 0 and ((j - 1) * sp.log(j + 2)).is_nonnegative
     and sp.simplify(d2 - sp.log(j + 2)) == 0 and sp.log(j + 2).is_positive
     and all(m**m >= m**3 > m**2 for m in range(3, 60)),
     "generalización, en general: si k ≥ 3, ln k^(k−2) − ln k = (k − 3) ln k ≥ 0 y ln k³ − ln k² = ln k > 0, "
     "luego k^k = k²·k^(k−2) ≥ k³ > k² (comprobado además para 3 ≤ k < 60)")
V.ok(2**2 * 2**(2 - 2) == 2**2 and 2**2 * 2**(2 - 2) < 2**3,
     "hipótesis k ≥ 3: con k = 2, k^(k−2) = 1 < k y k^k = k² (no hay desigualdad estricta)")
V.ok(all(m**(m**m) > (m**m)**m for m in range(3, 6)) and 2**(2**2) == (2**2)**2 == 16 and 2**2 == 2 * 2,
     "generalización: k^(k^k) > (k^k)^k para k = 3, 4, 5, y con k = 2 coinciden: 2^(2²) = (2²)² = 16",
     en=("solucion", "Luego $k^{k^k} > (k^k)^k$ si $k \\ge 3$"))
V.ok(4**4 == 256 and 4**2 == 16 and eA == 16 * eB and sp.simplify(sp.log(A, 10) - 16 * sp.log(B, 10)) == 0
     and (cifras(A), cifras(B)) == (cA, cB) == (155, 10),
     "con k = 4: exponentes 256 y 16; en base 2, 512 = 16·32, log₁₀ A = 16 log₁₀ B (155 frente a 10 cifras)")

# 2.2 Precisión del dato
brecha = n * ERR - sp.Abs(n * L2 - n * DATO)    # 0.00005 n − |nL − 0.3010 n|, n entero positivo
V.ok(abs(L2 - DATO) < ERR and sp.N(L2 - DATO, 10) > 0
     and sp.simplify(sp.Abs(n * L2 - n * DATO) - n * sp.Abs(L2 - DATO)) == 0
     and sp.factor_terms(brecha).is_positive,
     "|log₁₀ 2 − 0.3010| < 0.00005 (log₁₀ 2 = 0.30103…), luego, en general, |nL − 0.3010 n| = n·|L − 0.3010| "
     "< 0.00005 n para todo n entero positivo",
     en=("solucion", "con $L = \\log_{10} 2$"))
# Regla 2, primera frase, en general (LOG.DIG): un entero N ≥ 1 de m cifras cumple 10^(m−1) ≤ N < 10^m; como
# log₁₀ es estrictamente creciente en (0, ∞), eso equivale a m − 1 ≤ log₁₀ N < m, o sea m = ⌊log₁₀ N⌋ + 1;
# con N = 2^n, log₁₀ 2^n = nL.
tpos = sp.Symbol("t", positive=True)
mm = sp.Symbol("m", integer=True, positive=True)
V.ok(sp.diff(sp.log(tpos, 10), tpos).is_positive
     and sp.simplify(sp.expand_log(sp.log(10**(mm - 1)), force=True) / sp.log(10)) == mm - 1
     and sp.simplify(sp.expand_log(sp.log(10**mm), force=True) / sp.log(10)) == mm
     and sp.simplify(sp.expand_log(sp.log(2**n), force=True) / sp.log(10) - n * L2) == 0,
     "regla 2, en general: log₁₀ es estrictamente creciente (derivada 1/(t ln 10) > 0), log₁₀ 10^(m−1) = m − 1, "
     "log₁₀ 10^m = m y log₁₀ 2^n = nL; luego 10^(m−1) ≤ 2^n < 10^m ⇔ m − 1 ≤ nL < m: 2^n tiene ⌊nL⌋ + 1 cifras")
# Lema de la parte entera, en general. Sean x = 0.3010 n, y = nL, d = 0.00005 n, q = ⌊x⌋ y f = x − q.
# Hipótesis: f > d y 1 − f > d (x dista del entero más próximo más que d), y |y − x| < d.
# Con f = d + s₁, y − x = −d + r (cota inferior) y 1 − f = d + s₂, y − x = d − w (cota superior), s₁, s₂, r, w > 0:
#   y − q = f + (y − x) = s₁ + r > 0   y   (q + 1) − y = (1 − f) − (y − x) = s₂ + w > 0,
# luego q < y < q + 1: ⌊y⌋ = q = ⌊x⌋ y ningún entero queda entre x e y.
dd, s1, s2, rr, ww = sp.symbols("d s1 s2 r w", positive=True)
q = sp.Symbol("q", integer=True)
f_lo, e_lo = dd + s1, -dd + rr        # f > d,  y − x > −d
g_hi, e_hi = dd + s2, dd - ww         # 1 − f > d,  y − x < d
y_menos_q = sp.expand(f_lo + e_lo)
q1_menos_y = sp.expand(g_hi - e_hi)
V.ok(y_menos_q == s1 + rr and y_menos_q.is_positive and q1_menos_y == s2 + ww and q1_menos_y.is_positive,
     "regla 2 y apartado 2, en general: si x = 0.3010 n dista del entero más próximo más que d = 0.00005 n y "
     "|nL − x| < d, entonces ⌊x⌋ < x − d < nL < x + d < ⌊x⌋ + 1, así que ⌊nL⌋ = ⌊0.3010 n⌋ y "
     "⌊0.3010 n⌋ + 1 es el número de cifras de 2^n",
     en=("solucion", "entre $0.3010\\,n$ y $nL$ no hay ningún entero"))
# Refuerzo: comprobación exhaustiva para 1 ≤ n ≤ 3000 contra el número exacto de cifras de 2^n.
fallos, sin_hipotesis, erroneos = [], [], []
for m in range(1, 3001):
    x = m * DATO
    dist = min(x - floor(x), floor(x) + 1 - x)
    if floor(x) + 1 != cifras(2**m):
        erroneos.append(m)
    if dist > m * ERR:
        if floor(x) + 1 != cifras(2**m):
            fallos.append(m)
    else:
        sin_hipotesis.append(m)
V.ok(not fallos and set(erroneos) <= set(sin_hipotesis) and min(erroneos) == 196,
     "regla 2 y apartado 2, refuerzo exhaustivo: para 1 ≤ n ≤ 3000, si 0.3010 n dista del entero más próximo más "
     "que 0.00005 n, ⌊0.3010 n⌋ + 1 es el número exacto de cifras de 2^n; todo n con cuenta errónea incumple la "
     "hipótesis y el primero es n = 196")
V.ok(lA - 154 == R(112, 1000) > eA * ERR and 10 - lB == R(368, 1000) > eB * ERR and 10 - lB < lB - 9,
     "aquí: 154.112 dista 0.112 de 154 (> 0.0256) y 9.632 dista 0.368 de 10, su entero más próximo (> 0.0016)",
     en=("solucion", "$154.112$ dista $0.112$ de $154$"))
m196 = 196
x196 = m196 * DATO
V.ok(x196 == R(58996, 1000) and cifras_con_dato(x196) == 59 and cifras(2**m196) == 60
     and sp.floor(10**4 * m196 * L2) == 590018
     and 59 - x196 == R(4, 1000) < m196 * ERR == R(98, 10000),
     "contraejemplo de la hipótesis: n = 196, 196·0.3010 = 58.996 daría 59 cifras, pero log₁₀ 2^196 = 59.0018… "
     "(truncado a cuatro decimales: ⌊10⁴·196 log₁₀ 2⌋ = 590018) "
     "y 2^196 tiene 60; la distancia 0.004 no supera 196·0.00005 = 0.0098",
     en=("solucion", "Con $n = 196$ no se cumple"))
e19 = OFICIALES["B2019-1-6"]
V.ok("number of digits" in e19["enunciado"] and "leading digit" in e19["enunciado"]
     and "0.3010" in e19["enunciado"] and "0.4771" in e19["enunciado"]
     and [s.strip() for s in e19["clave"].split("|")] == ["78", "6"] and e19["herramienta"] == "LOG.DIG",
     "cita B2019-1-6: pide el número de cifras y la primera cifra con dos datos (log₁₀ 2 y log₁₀ 3), con la misma "
     "Herramienta; clave oficial 78 | 6")
sol19 = (Path(__file__).resolve().parents[2] / "oficiales" / "B2019-1-6" / "solucion.tex").read_text(encoding="utf-8")
V.ok("Certificación del redondeo" in sol19 and "0.30095" in sol19,
     "cita B2019-1-6: su solución certifica el redondeo encerrando los datos en intervalos de error 0.00005")

# 2.3 Método directo
V.ok(2**16 == 65536 and 65536**2 == 2**32 == 4294967296 and cifras(65536**2) == 10,
     "método directo: 2^16 = 65536 y 2^32 = 65536² = 4294967296, de 10 cifras",
     en=("solucion", "2^{16} = 65536, \\qquad 2^{32} = 65536^2 = 4294967296"))
V.ok(cifras(2**512) == 155 and 2**512 == A, "método general: 2^512 = A tiene 155 cifras")

# =============================================================================================
# 3. Trampa y reglas
# =============================================================================================
V.ok((4**4)**4 == 4**16 == 2**32 and 32 * DATO == R(9632, 1000) and cifras((4**4)**4) == 10
     and 4**4 == 256 > 16 == 4 * 4 and cifras(A) > cifras(B),
     "Trampa: leer la torre como (4⁴)⁴ = 4^16 = 2^32 da 10 en las dos casillas; el exponente correcto es 256 > 16")
# Regla 1: si a > 1 y b, c > 0, (a^b)^c = a^(bc), y a^(b^c) = (a^b)^c ⇔ b^c = bc (la potencia de base a > 1
# es inyectiva). Las identidades se comprueban sin force: SymPy solo las aplica con las hipótesis declaradas.
ap = sp.Symbol("a", positive=True)
br, cr = sp.symbols("b c", real=True)
asin, bsin, csin = sp.symbols("a b c")   # sin hipótesis
V.ok((ap**br)**cr == ap**(br * cr) and sp.expand_log(sp.log((ap**br)**cr)) == br * cr * sp.log(ap)
     and (asin**bsin)**csin != asin**(bsin * csin),
     "regla 1, en general: con a > 0 y b, c reales, (a^b)^c = a^(bc) y log((a^b)^c) = bc·ln a (sin forzar); "
     "sin hipótesis sobre a, SymPy no la aplica")
V.ok((sp.Integer(-1)**2)**R(1, 2) == 1 and sp.Integer(-1)**(2 * R(1, 2)) == -1,
     "regla 1, hipótesis a > 1 (en particular a > 0) para (a^b)^c = a^(bc): con a = −1, b = 2 y c = 1/2, "
     "((−1)²)^(1/2) = 1, mientras que (−1)^(2·1/2) = −1")
u, b, c = sp.symbols("u b c", positive=True)
a1 = 1 + u                             # a > 1
dif_log = sp.expand_log(sp.log(a1**(b**c)) - sp.log((a1**b)**c))
V.ok(sp.simplify(dif_log - (b**c - b * c) * sp.log(a1)) == 0 and sp.log(a1).is_positive,
     "regla 1, en general: con a > 1 y b, c > 0, log(a^(b^c)) − log((a^b)^c) = (b^c − bc)·ln a (sin forzar), "
     "con ln a > 0: coinciden si y solo si b^c = bc")
V.ok(1**(2**3) == (1**2)**3 and 2**3 != 2 * 3,
     "regla 1, hipótesis a > 1: con a = 1, 1^(2³) = (1²)³ aunque 2³ ≠ 2·3")
# La hipótesis b, c > 0 no interviene en la equivalencia (que solo usa ln a > 0): asegura que b^c y las
# potencias a^(b^c), (a^b)^c sean números reales. Con b < 0 y c no entero, b^c no es real.
V.ok(sp.Pow(-1, R(1, 2)) == sp.I and not sp.Pow(-1, R(1, 2)).is_real,
     "regla 1, hipótesis b, c > 0 (existencia): con b = −1 y c = 1/2, b^c = (−1)^(1/2) = i no es real; "
     "la hipótesis garantiza que b^c y las dos potencias estén definidas en los reales")
V.ok(sp.Integer(-1)**2 != (-1) * 2 and sp.Integer(2)**((-1)**2) != (sp.Integer(2)**(-1))**2,
     "regla 1: cuando las potencias existen (b = −1, c = 2, a = 2), la equivalencia sigue valiendo: "
     "b^c = 1 ≠ −2 = bc y 2^1 = 2 ≠ 1/4 = (2^(−1))²; b, c > 0 es solo condición de existencia")
V.ok(2**(2**2) == (2**2)**2 and 2**2 == 2 * 2 and 7**(3**1) == (7**3)**1 and 3**1 == 3 * 1,
     "regla 1, ejemplos de b^c = bc: b = c = 2 y c = 1")
L2_30 = sp.N(L2, 40)
V.ok(all(int(sp.floor(m * L2_30)) + 1 == cifras(2**m) for m in range(1, 3001)),
     "regla 2, refuerzo exhaustivo de la prueba general: para 1 ≤ n ≤ 3000, 2^n tiene ⌊n log₁₀ 2⌋ + 1 cifras (log₁₀ 2 con 40 cifras frente al entero exacto)")
V.ok(floor(sp.log(R(1, 2), 10)) + 1 == 0,
     "regla 2, hipótesis «n entero positivo»: con n = −1, 2^(−1) = 0.5 daría ⌊log₁₀ 0.5⌋ + 1 = 0 cifras")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
PRACTICA = (Path(__file__).parent / "practica.tex").read_text(encoding="utf-8")
VOZ = re.search(r"\\begin\{VozExamen\}(.*?)\\end\{VozExamen\}", PRACTICA, re.S)
FORMA = re.fullmatch(
    r"\s*The number of digits of \$(\d+)\^\{(\d+)\^\{(\d+)\}\} = \\casilla\{1\}\$, and the number of digits of "
    r"\$\((\d+)\^\{(\d+)\}\)\^\{(\d+)\} = \\casilla\{2\}\$\.\s+Use \$\\log_\{10\} 2 = (0\.\d{4})\$\.\s*",
    VOZ.group(1) if VOZ else "")
# Forma esperada del enunciado impreso: k^(k^k) en la casilla 1 y (k^k)^k en la 2, con la misma base k en los seis
# números, y el dato log10 2 con cuatro decimales. Se admite 2 ≤ k ≤ 5 para que los enteros exactos se puedan contar.
V.ok(FORMA is not None and len(set(FORMA.groups()[:6])) == 1 and 2 <= int(FORMA.group(1)) <= 5,
     "gemela: el enunciado impreso en practica.tex tiene la forma «cifras de k^(k^k) (casilla 1) y de (k^k)^k "
     "(casilla 2), con log₁₀ 2 de cuatro decimales», con la misma base k en las dos expresiones")
if FORMA is None or len(set(FORMA.groups()[:6])) != 1 or not 2 <= int(FORMA.group(1)) <= 5:
    V.fin()                                       # sin la forma esperada no hay datos que leer: termina con falla
kg = int(FORMA.group(1))                          # base de la gemela, leída del enunciado impreso
DATO_G = R(FORMA.group(7))                        # dato log10 2 de la gemela, leído del enunciado impreso
ERR_G = R(5, 10**(len(FORMA.group(7)) - 1))       # error máximo de un dato con esos decimales (0.00005)
LO_G, HI_G = DATO_G - ERR_G, DATO_G + ERR_G
V.ok(DATO_G == DATO and ERR_G == ERR and kg == 5,
     "gemela: mismo dato log₁₀ 2 = 0.3010 que el problema (error 0.00005) y base 5 = 10/2, la que se expresa con el dato")
e_torre, e_par = kg**kg, kg * kg                 # exponentes de las dos lecturas: 5⁵ y 5·5
P = kg**(kg**kg)
Q = (kg**kg)**kg
V.ok(e_torre == 3125 and P == 5**3125 and Q == 5**e_par == 5**25 and P != Q,
     "gemela: 5⁵ = 3125, P = 5^3125 (torre) y Q = 5^(5·5) = 5^25 (paréntesis)",
     en=[("respuestas", "Como $5^5 = 3125$, $P = 5^{3125}$"), ("respuestas", "= 5^{5 \\cdot 5} = 5^{25}")])
L5_dato = 1 - DATO_G
V.ok(sp.simplify(sp.log(kg, 10) - (1 - L2)) == 0 and L5_dato == R(6990, 10000),
     "gemela: log₁₀ 5 = log₁₀(10/2) = 1 − log₁₀ 2 ≈ 1 − 0.3010 = 0.6990 (la base se expresa con el dato)",
     en=("respuestas", "\\log_{10} \\dfrac{10}{2} = 1 - \\log_{10} 2"))
lP, lQ = e_torre * L5_dato, e_par * L5_dato
V.ok(lP == R(2184375, 1000) and sp.simplify(sp.log(P, 10) - e_torre * sp.log(kg, 10)) == 0,
     "gemela: log₁₀ P = 3125 log₁₀ 5 ≈ 3125·0.6990 = 2184.375",
     en=("respuestas", "3125 \\cdot 0.6990 = 2184.375"))
cP, cQ = cifras_con_dato(lP), cifras_con_dato(lQ)
V.ok(cP == 2185 == cifras(P), "gemela: 2184 ≤ 2184.375 < 2185, P tiene 2185 cifras (contadas en el entero exacto)",
     en=("respuestas", "$P$ tiene $2184 + 1 = 2185$ cifras"))
V.ok(lQ == R(17475, 1000) and cQ == 18 == cifras(Q) and Q == 298023223876953125,
     "gemela: log₁₀ Q = 25·0.6990 = 17.475, Q = 5^25 = 298023223876953125 tiene 18 cifras",
     en=("respuestas", "$Q$ tiene $17 + 1 = 18$ cifras"))
L5lo, L5hi = 1 - HI_G, 1 - LO_G
V.ok(L5lo == R(69895, 100000) and L5hi == R(69905, 100000) and L5lo < sp.log(kg, 10) <= L5hi
     and e_torre * L5lo == R(218421875, 100000) and e_torre * L5hi == R(218453125, 100000)
     and 2184 < e_torre * L5lo < sp.log(P, 10) <= e_torre * L5hi < 2185,
     "gemela, certificación: 0.69895 < log₁₀ 5 ≤ 0.69905 y 2184.21875 < log₁₀ P ≤ 2184.53125, dentro de (2184, 2185)",
     en=[("respuestas", "$0.69895 < \\log_{10} 5 \\le 0.69905$"), ("respuestas", "Así $2184 < \\log_{10} P < 2185$")])
V.ok(e_par * ERR_G == R(125, 100000) < lQ - 17 == R(475, 1000) < 18 - lQ and 17 < e_par * L5lo and e_par * L5hi < 18,
     "gemela: en Q el error ≤ 25·0.00005 = 0.00125 es mucho menor que la distancia 0.475 al entero más próximo")
V.ok(cifras(Q) == 18 and P != Q and e_par == 25 != e_torre == 3125,
     "gemela, «Si se obtuvo 18 en las dos casillas»: leer la torre como (5⁵)⁵ = 5^25 da 18 cifras; el exponente "
     "de la torre es 3125")
# Misma propiedad que el problema: la base se expresa con el dato y ambas partes fraccionarias distan del entero
# más que el error del dato por el exponente (en log10 5 = 1 − log10 2 el error es el mismo, 0.00005).
dist = lambda x: min(x - floor(x), floor(x) + 1 - x)  # noqa: E731
V.ok(dist(lP) > e_torre * ERR_G and dist(lQ) > e_par * ERR_G and dist(lA) > eA * ERR and dist(lB) > eB * ERR
     and (cP, cQ) != (cA, cB),
     "gemela: misma propiedad que el problema (partes fraccionarias lejos del entero frente al error) y "
     "respuesta distinta de la del problema")
V.clave_ajena([cP, cQ])

V.fin()
