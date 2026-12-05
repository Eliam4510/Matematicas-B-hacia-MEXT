"""Verificación de MEXT 2017 · Sección 1 · Pregunta 5 (B2017-1-5).

Las sumas numéricas y las cadenas con cifras las comprueba la máquina sola; aquí van la clave, las
sumas con letras (r, n), la Generalización (paridad, sumas alternadas, subconjuntos), el método de
Pascal, la Trampa cuantificada, las prácticas (datos, respuestas únicas y limpias, distintas de las
de otros oficiales), las citas a MEXT 2009, 2014, 2015 y 2019, la señal en la Estrategia, el método
general para sumas parciales y la Trampa de recuento de extremos y del término central.

Uso:  python contenido/oficiales/B2017-1-5/verificar.py      (código de salida 0 = verde)
"""
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun  # noqa: E402

V = Item(__file__)
x, r = V.simbolos("x r")
C = sp.binomial
probs = {rr["id"]: rr for rr in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
claves = {i: probs[i]["respuesta_oficial"].strip() for i in probs}


def es_potencia_de_2(v):
    return v > 0 and (int(v) & (int(v) - 1)) == 0


def suma(n, f=lambda k: 1, ini=0):
    """Σ_{k=ini}^{n} C(n, k) f(k)."""
    return sum(C(n, k) * f(k) for k in range(ini, n + 1))


# =============================================================================================
# 1. Solución del oficial
# =============================================================================================
S10 = suma(10)
V.ok(S10 == (1 + 1) ** 10 == 2**10 == 1024 and 2**10 == (2**5) ** 2 == 32**2,
     "Σ_{k=0}^{10} C(10, k) = (1 + 1)^10 = 2^10 = 1024 = 32²")
V.clave([S10])
fila10 = [C(10, k) for k in range(11)]
V.ok(sum(C(10, k) * 1 ** (10 - k) * 1**k for k in range(11)) == (1 + 1) ** 10,
     "teorema del binomio con a = b = 1 y n = 10: Σ C(10, k) 1^(10−k) 1^k = (1 + 1)^10",
     en=("solucion", r"teorema del binomio con $a = b = 1$, $n = 10$"))
V.ok(fila10 == [1, 10, 45, 120, 210, 252, 210, 120, 45, 10, 1] and len(fila10) == 11 and sum(fila10) == 1024,
     "fila 10 del triángulo de Pascal: once términos que suman 1024 = 2(1 + 10 + 45 + 120 + 210) + 252",
     en=("solucion", r"2\,(1 + 10 + 45 + 120 + 210) + 252 = 1024"))
V.ok(2 * sum(fila10[:5]) + fila10[5] == 1024 == sum(fila10), "simetría de la fila 10: 2·386 + 252 = 1024")
V.ok(C(10, 3) == sp.factorial(10) / (sp.factorial(7) * sp.factorial(3)) == 10 * 9 * 8 // (3 * 2 * 1) == 120,
     "C(10, 3) = 10!/(7! 3!) = (10·9·8)/(3·2·1) = 120")
V.ok(float(V.fila["puntos"]) == 10.0 and V.fila["casillas"] == "1", "una casilla de 10 puntos (la Respuesta no lleva reparto)")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# Generalización: Σ C(n, k) r^k = (1 + r)^n, simbólicamente (n = 0, …, 10)
V.ok(all(sp.expand(sum(C(m, k) * r**k for k in range(m + 1)) - (1 + r) ** m) == 0 for m in range(0, 11))
     and all(sp.expand(sum(C(m, k) * 1 ** (m - k) * r**k for k in range(m + 1)) - (1 + r) ** m) == 0 for m in range(0, 11)),
     "Σ_{k=0}^{n} C(n, k) r^k = Σ C(n, k) 1^(n−k) r^k = (1 + r)^n (r simbólico, n = 0, …, 10)",
     en=("solucion", r"\mathop{\sum}_{k=0}^{n} \binom{n}{k}\,r^k = \mathop{\sum}_{k=0}^{n}"))
V.ok(all(suma(m) == 2**m for m in range(0, 20)) and suma(10) == 2**10, "r = 1: Σ C(n, k) = 2^n, n = 0, …, 19",
     en=("solucion", r"Con $r = 1$: "))
V.ok(all(suma(m, lambda k: (-1) ** k) == 0 for m in range(1, 20)) and suma(0, lambda k: (-1) ** k) == 1,
     "r = −1: Σ (−1)^k C(n, k) = 0 si n ≥ 1 (n = 1, …, 19); con n = 0 vale 1",
     en=("solucion", r"Con $r = -1$ y $n \ge 1$"))
alt = [(-1) ** k * fila10[k] for k in range(11)]
V.ok(alt == [1, -10, 45, -120, 210, -252, 210, -120, 45, -10, 1] and sum(alt) == 0
     and 2 * (1 - 10 + 45 - 120 + 210) - 252 == 0 and 1 - 10 + 45 - 120 + 210 == 126,
     "Σ (−1)^k C(10, k) = 2(1 − 10 + 45 − 120 + 210) − 252 = 2·126 − 252 = 0")
pares = sum(C(10, k) for k in range(0, 11, 2))
impares = sum(C(10, k) for k in range(1, 11, 2))
V.ok(pares == impares == 2**9 == 512 and all(sum(C(m, k) for k in range(0, m + 1, 2)) == 2 ** (m - 1) for m in range(1, 16)),
     "coeficientes de lugar par e impar: cada grupo suma 2^(n−1) (n = 1, …, 15); para n = 10, 512")
V.ok(suma(10, ini=1) == 1023 == 2**10 - 1 and C(10, 0) == 1,
     "si la suma empezara en k = 1, valdría 2^10 − 1 = 1023")
V.ok(all(len(list(combinations(range(m), k))) == C(m, k) for m in range(0, 11) for k in range(m + 1))
     and sum(len(list(combinations(range(10), k))) for k in range(11)) == 2**10,
     "significado combinatorio: C(10, k) cuenta los subconjuntos de k elementos y en total hay 2^10")
# Citas a otros problemas, contra su clave oficial y su enunciado
p14 = probs["B2014-1-2"]
V.ok("constant term" in p14["enunciado"] and claves["B2014-1-2"] == "-3",
     "cita: MEXT 2014 · 1-(2) usa el término general (término constante; clave oficial −3)")
p09 = probs["B2009-1-2"]
V.ok("constant term" in p09["enunciado"] and claves["B2009-1-2"] == "280",
     "cita: MEXT 2009 · 1-(2) usa el término general (término constante; clave oficial 280)")
# MEXT 2019 · 2: la recurrencia I(m+1, n) + I(m, n+1) = I(m+1, n+1) es la regla de Pascal (I(m, n) = C(m+n−2, m−1))
def I(m_, n_):
    return C(m_ + n_ - 2, m_ - 1)


p19 = probs["B2019-2"]
V.ok("I(m+1, n) + I(m, n+1) = I(m+1, n+1)" in p19["enunciado"].replace(r"\(", "").replace(r"\)", "")
     and all(I(m_, 1) == I(1, n_) == 1 for m_ in range(1, 9) for n_ in range(1, 9))
     and all(I(m_ + 1, n_) + I(m_, n_ + 1) == I(m_ + 1, n_ + 1) for m_ in range(1, 9) for n_ in range(1, 9))
     and all(C(a_, b_) + C(a_, b_ + 1) == C(a_ + 1, b_ + 1) for a_ in range(0, 12) for b_ in range(0, a_ + 1)),
     "cita: MEXT 2019 · 2 define I(m, n) por la recurrencia I(m+1, n) + I(m, n+1) = I(m+1, n+1), que es la regla de Pascal "
     "(I(m, n) = C(m+n−2, m−1) la satisface; n, m ≤ 8)")
# MEXT 2015 · 2: coeficientes binomiales y subconjuntos de puntos de una circunferencia
p15 = probs["B2015-2"]
V.ok("binomial" in p15["enunciado"] and "chord" in p15["enunciado"]
     and all(len(list(combinations(range(m_), 2))) == C(m_, 2) and len(list(combinations(range(m_), 4))) == C(m_, 4)
             for m_ in range(0, 9)),
     "cita: MEXT 2015 · 2 pide cuentas con coeficientes binomiales sobre puntos de una circunferencia (subconjuntos de puntos)")

# Método general: fila de Pascal por la regla de la suma de los dos de arriba y simetría
fila = [1]
for _ in range(10):
    fila = [1] + [fila[i] + fila[i + 1] for i in range(len(fila) - 1)] + [1]
V.ok(fila == fila10 and all(C(10, k) == C(10, 10 - k) for k in range(11)),
     "Pascal: cada número es la suma de los dos de arriba (fila 10) y C(10, k) = C(10, 10 − k)",
     en=("solucion", "Fila 10 del triángulo de Pascal: $1, 10, 45"))
V.ok(sum(fila10[:5]) == 386 and 2 * 386 + fila10[5] == 1024,
     "Pascal: 1 + 10 + 45 + 120 + 210 = 386 y 2·386 + 252 = 1024")
V.ok(sum(C(10, k) for k in range(0, 5)) == 386 == sp.Rational(2**10 - 252, 2) and C(10, 5) == 252
     and all(sum(C(m, k) for k in range(0, m // 2)) == sp.Rational(2**m - C(m, m // 2), 2) for m in range(2, 20, 2)),
     "mitad simétrica k < n/2 (n par): (2^10 − 252)/2 = 386 (Σ_{k<n/2} C(n, k) = (2^n − C(n, n/2))/2, n = 2, …, 18); es el 386 del segundo renglón",
     en=("solucion", r"Suma de la primera mitad: "))
V.ok(all(sum(C(m, k) for k in range(0, (m + 1) // 2)) == 2**(m - 1) for m in range(1, 20, 2)),
     "mitad simétrica k < n/2 (n impar): Σ_{k<n/2} C(n, k) = 2^(n−1), n = 1, 3, …, 19 (prosa del método general)")
# Suma parcial que no es la mitad: k = 0 a 3, sin el 2^n de por medio (se suma sobre la fila)
S3 = sum(fila10[:4])
V.ok(S3 == 1 + 10 + 45 + 120 == 176 and fila10[:4] == [1, 10, 45, 120]
     and S3 != sp.Rational(2**10 - 252, 2) and not es_potencia_de_2(S3),
     "suma parcial de k = 0 a 3: 1 + 10 + 45 + 120 = 176, que no es la mitad simétrica (386) ni una potencia de 2: se suma sobre la fila",
     en=("solucion", r"suma parcial de $k = 0$ a $k = 3$"))
# La fórmula de la mitad simétrica solo vale para k < n/2: con otro límite superior no se cumple
V.ok(all(sum(C(10, k) for k in range(0, j + 1)) != sp.Rational(2**10 - 252, 2) for j in range(0, 10) if j != 4),
     "la fórmula (2^n − C(n, n/2))/2 solo da la suma hasta k = 4 en la fila 10 (ningún otro límite superior j la cumple)")
V.ok(sum(C(3, k) for k in range(4)) == 1 + 3 + 3 + 1 == 8 == 2**3,
     "control de 10 s: n = 3, 1 + 3 + 3 + 1 = 8 = 2^3")
V.ok(sum(C(10, k) for k in range(0, 5)) != 1024 and len(fila10) == 11,
     "una suma parcial no es 2^n: la fila completa tiene once términos y la mitad es 386")
# Señal de la Estrategia: con r^k o (−1)^k se toma b = r o b = −1
V.ok(suma(10, lambda k: 2**k) == 3**10 and suma(10, lambda k: (-1) ** k) == 0 == (1 - 1) ** 10
     and all(suma(m, lambda k: sp.Integer(3) ** k) == 4**m for m in range(0, 12)),
     "señal de la Estrategia: con r^k o (−1)^k la suma es (1 + r)^n con r = 2, 3 o −1 (b = r, b = −1)")

# =============================================================================================
# 3. Trampa (errores de recuento de extremos y del término central)
# =============================================================================================
V.ok(sp.factorial(0) == 1 and C(10, 0) == 1 and C(10, 10) == 1,
     "Trampa: 0! = 1, de modo que C(10, 0) = C(10, 10) = 1 (extremos: subconjunto vacío y total)")
V.ok(sum(fila10[1:]) == 1023 and sum(fila10[:10]) == 1023 and sum(fila10[1:10]) == 1022
     and sum(fila10[1:]) == S10 - 1 and sum(fila10[1:10]) == S10 - 2,
     "Trampa: omitir un extremo (k = 0 o k = 10) da 1023, y omitir los dos, 1022")
V.ok(2 * 386 == 772 == S10 - fila10[5] and 772 + 2 * 252 == 1276 == S10 + fila10[5] and fila10[5] == 252,
     "Trampa: sin el término central, 2·386 = 772; contándolo dos veces, 772 + 2·252 = 1276; C(10, 5) = 252")
V.ok(not any(es_potencia_de_2(v) for v in (1023, 1022, 772, 1276)) and es_potencia_de_2(1024) and es_potencia_de_2(S10),
     "Trampa, comprobación: 1023, 1022, 772 y 1276 no son potencias de 2; 1024 = 2^10 sí")
V.ok(all(es_potencia_de_2(sum(C(m, k) for k in range(m + 1))) for m in range(0, 25)),
     "Trampa, comprobación: el total de una fila completa de Pascal es una potencia de 2 (n = 0, …, 24)")
V.ok(C(2, 0) + C(2, 1) + C(2, 2) == 4 == 2**2 and C(2, 1) + C(2, 2) == 3 != 2**2,
     "Trampa: con n = 2, 1 + 2 + 1 = 4 = 2²; sin el extremo C(2, 0) quedaría 3")

# =============================================================================================
# 4. Prácticas
# =============================================================================================
otras = {claves[i] for i in ("B2017-1-5", "B2014-1-2", "B2009-1-2")}
# Gemela
V.ok(suma(12) == 2**12 == 4096 == 64**2 == (2**6) ** 2 and str(suma(12)) not in otras
     and sum(C(12, k) * 1 ** (12 - k) * 1**k for k in range(13)) == (1 + 1) ** 12,
     "gemela: Σ_{k=0}^{12} C(12, k) = 2^12 = 4096 (distinta de la de los oficiales del bloque)",
     en=("respuestas", r"teorema del binomio con $a = b = 1$; $2^{12}"))
f12 = [C(12, k) for k in range(13)]
V.ok(f12 == [1, 12, 66, 220, 495, 792, 924, 792, 495, 220, 66, 12, 1] and len(f12) == 13 and sum(f12) == 4096,
     "gemela: fila 12 del triángulo de Pascal, trece términos que suman 4096 = 2(1 + 12 + 66 + 220 + 495 + 792) + 924",
     en=("respuestas", r"2\,(1 + 12 + 66 + 220 + 495 + 792) + 924 = 4096"))
V.ok(sum(f12[:6]) == 1586 and 2 * 1586 + 924 == 4096, "gemela: 1 + 12 + 66 + 220 + 495 + 792 = 1586 y 2·1586 + 924 = 4096")
V.ok(suma(12, ini=1) == 4095 and C(12, 0) == 1, "gemela, «Si se obtuvo 4095»: falta el término k = 0")
# Variación
Sv = suma(8, lambda k: 2**k, ini=1)
V.ok(sum(C(8, k) * 1 ** (8 - k) * 2**k for k in range(9)) == (1 + 2) ** 8 == 3**8 == 6561,
     "variación: Σ_{k=0}^{8} C(8, k) 1^(8−k) 2^k = (1 + 2)^8 = 6561",
     en=("respuestas", r"teorema del binomio con $a = 1$, $b = 2$"))
V.ok(C(8, 0) * 2**0 == 1 and Sv == 6561 - 1 == 6560 == 3**8 - 1,
     "variación: el término k = 0 vale 1 y S = 6561 − 1 = 6560",
     en=[("respuestas", "Término que falta"), ("respuestas", r"S = 6561 - 1 = 6560")])
tv = [C(8, k) * 2**k for k in range(1, 9)]
V.ok(tv == [16, 112, 448, 1120, 1792, 1792, 1024, 256] and sum(tv[:4]) == 1696 and sum(tv[4:]) == 4864
     and 1696 + 4864 == 6560 == sum(tv)
     and (8 * 2, 28 * 4, 56 * 8, 70 * 16) == (16, 112, 448, 1120) and (56 * 32, 28 * 64, 8 * 128, 256) == (1792, 1792, 1024, 256),
     "variación: términos C(8, k) 2^k de k = 1 a 8: 16 + 112 + 448 + 1120 = 1696, 1792 + 1792 + 1024 + 256 = 4864, total 6560",
     en=[("respuestas", r"16 + 112 + 448 + 1120 = 1696"), ("respuestas", r"1792 + 1792 + 1024 + 256 = 4864"),
         ("respuestas", r"1696 + 4864 = 6560")])
V.ok(str(Sv) not in otras and 6561 != Sv, "variación: respuesta 6560 distinta de las de los oficiales; 6561 es la suma completa")
# Transferencia
P = sp.expand((1 + 2 * x) ** 9)
a = [P.coeff(x, k) for k in range(10)]
V.ok(sp.expand(P - sum(a[k] * x**k for k in range(10))) == 0 and P == sp.expand((1 + 2 * x) ** 9),
     "transferencia: P(x) = (1 + 2x)^9 = a_0 + a_1 x + ⋯ + a_9 x^9",
     en=("respuestas", r"Sea $P(x) = (1 + 2x)^9 = a_0 + a_1 x"))
V.ok(a == [C(9, k) * 2**k for k in range(10)] and sum(a) == 3**9 == 19683 and P.subs(x, 1) == 19683,
     "transferencia: a_k = C(9, k) 2^k y a_0 + ⋯ + a_9 = P(1) = 3^9 = 19683",
     en=("respuestas", r"P(1) = a_0 + a_1 + \cdots + a_9 = (1 + 2)^9 = 3^9 = 19683"))
V.ok(P.subs(x, -1) == -1 == (1 - 2) ** 9 == (-1) ** 9 and sum(((-1) ** k) * a[k] for k in range(10)) == -1,
     "transferencia: P(−1) = a_0 − a_1 + a_2 − ⋯ − a_9 = (1 − 2)^9 = −1",
     en=("respuestas", r"P(-1) = a_0 - a_1 + a_2 - \cdots - a_9 = (1 - 2)^9 = -1"))
par = sum(a[k] for k in range(0, 10, 2))
V.ok(P.subs(x, 1) + P.subs(x, -1) == 2 * par and par == sp.Rational(19683 - 1, 2) == 9841,
     "transferencia: P(1) + P(−1) = 2(a_0 + a_2 + a_4 + a_6 + a_8), de donde 9841",
     en=[("respuestas", r"P(1) + P(-1) = 2\,(a_0 + a_2 + a_4 + a_6 + a_8)"),
         ("respuestas", r"a_0 + a_2 + a_4 + a_6 + a_8 = \dfrac{19683 + (-1)}{2} = 9841")])
V.ok(a[0] == 1 and a[2] == 36 * 4 == 144 and a[4] == 126 * 16 == 2016 and a[6] == 84 * 64 == 5376 and a[8] == 9 * 256 == 2304
     and a[0] + a[2] + a[4] + a[6] + a[8] == 9841,
     "transferencia: a_0 = 1, a_2 = 144, a_4 = 2016, a_6 = 5376, a_8 = 2304; suma 9841",
     en=("respuestas", "1 + 144 + 2016 + 5376 + 2304 = 9841"))
V.ok(sp.Rational(19683 + 1, 2) == 9842 and (1 - 2) ** 9 == -1,
     "transferencia, «Si se obtuvo 9842»: con P(−1) = +1 saldría (19683 + 1)/2; pero (1 − 2)^9 = −1")
V.ok(str(par) not in otras and str(sum(a)) not in otras, "transferencia: 19683 y 9841 distintas de las claves de los oficiales")

# =============================================================================================
# 4 bis. Prácticas adicionales (practica.tex, tras la transferencia): combinada (d) e inversa (e).
# Las respuestas no coinciden con la clave de ningún oficial; cada cifra se contrasta con SymPy.
# =============================================================================================
import csv  # noqa: E402

R_ = sp.Rational
n_, a_ = V.simbolos("n_ a_")


def _norm_clave(v):
    return v.replace(" ", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")


_claves = {r_["id"]: tuple(_norm_clave(tk) for tk in r_["clave"].split("|"))
           for r_ in csv.DictReader(open(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv", encoding="utf-8-sig"))}


def sin_coincidencia(nombre, resp):
    """Ninguna clave oficial es igual al conjunto de respuestas, ni está contenida en él (si tiene varias
    casillas), ni, si la práctica tiene una sola respuesta, es esa respuesta."""
    resp = {_norm_clave(t_) for t_ in resp}
    iguales = [i for i, cl in _claves.items() if set(cl) == resp]
    contenidas = [i for i, cl in _claves.items() if len(cl) > 1 and set(cl) <= resp]
    unica = [i for i, cl in _claves.items() if len(resp) == 1 and cl == tuple(resp)]
    V.ok(not iguales and not contenidas and not unica,
         f"práctica {nombre}: ninguna de las {len(_claves)} claves oficiales coincide con sus respuestas ni está contenida en ellas")


def ap(nn, k):
    """¿Los coeficientes de x^k, x^(k+1), x^(k+2) de (1 + x)^nn están en progresión aritmética?"""
    c0, c1, c2 = C(nn, k), C(nn, k + 1), C(nn, k + 2)
    return 2 * c1 == c0 + c2


# ---- Combinada (d): coeficientes binomiales en progresión aritmética (CUA.DISC: cuadrática en n)
b1, b2, b3 = (sp.expand_func(C(n_, j)) for j in (1, 2, 3))
V.ok(sp.expand(2 * b2 - b1) == sp.expand(n_ * (n_ - 1) - n_) and sp.expand(b3 - n_ * (n_ - 1) * (n_ - 2) / 6) == 0
     and sp.expand(b2 - n_ * (n_ - 1) / 2) == 0,
     "combinada (1): 2C(n,2) = C(n,1) + C(n,3) ⇔ n(n − 1) = n + n(n − 1)(n − 2)/6",
     en=("respuestas:combinada", r"2\binom{n}{2} = \binom{n}{1} + \binom{n}{3}"))
V.ok(sp.simplify((n_ * (n_ - 1) - n_ - n_ * (n_ - 1) * (n_ - 2) / 6) / n_ - ((n_ - 1) - 1 - (n_ - 1) * (n_ - 2) / 6)) == 0,
     "combinada (1): dividir entre n: n − 1 = 1 + (n − 1)(n − 2)/6",
     en=("respuestas:combinada", r"\M{n - 1 = 1 + \dfrac{(n - 1)(n - 2)}{6}}"))
V.ok(sp.expand(6 * n_ - 6 - (6 + n_**2 - 3 * n_ + 2)) == -(n_**2 - 9 * n_ + 14)
     and sp.expand(6 * ((n_ - 1) - 1 - (n_ - 1) * (n_ - 2) / 6)) == -(n_**2 - 9 * n_ + 14),
     "combinada (1): 6n − 6 = 6 + n² − 3n + 2 ⇔ n² − 9n + 14 = 0",
     en=("respuestas:combinada", r"6n - 6 = 6 + n^2 - 3n + 2 \iff n^2 - 9n + 14 = 0"))
V.ok(sp.discriminant(n_**2 - 9 * n_ + 14, n_) == 81 - 56 == 25 == 5**2 and sp.solve(n_**2 - 9 * n_ + 14, n_) == [2, 7],
     "combinada (1): D = 81 − 56 = 25 = 5², n = (9 ± 5)/2 = 7 o 2",
     en=("respuestas:combinada", r"D = 81 - 56 = 25 = 5^2"))
V.ok(C(2, 3) == 0 and ap(2, 1) and not any(ap(nn, 1) for nn in range(3, 7)) and ap(7, 1) and not any(ap(nn, 1) for nn in range(8, 40)),
     "combinada (1): con n = 2 el coeficiente de x³ es C(2,3) = 0; entre n ≥ 3 solo n = 7 cumple la progresión (n = 3, …, 39)",
     en=("respuestas:combinada", r"$n = 2$ no cumple $n \ge 3$"))
V.ok([C(7, j) for j in (1, 2, 3)] == [7, 21, 35] and 21 - 7 == 35 - 21 == 14,
     "combinada (1): con n = 7 los coeficientes son 7, 21 y 35, de razón 14",
     en=("respuestas:combinada", r"21 - 7 = 35 - 21 = 14"))
V.ok(sp.expand(2 * sp.expand_func(C(n_, 3)) - sp.expand_func(C(n_, 2)) - sp.expand_func(C(n_, 4)))
     == sp.expand(n_ * (n_ - 1) * (((n_ - 2) / 3) - R_(1, 2) - (n_ - 2) * (n_ - 3) / 24)),
     "combinada (2): 2C(n,3) = C(n,2) + C(n,4) ⇔ (n − 2)/3 = 1/2 + (n − 2)(n − 3)/24 tras dividir entre n(n − 1)",
     en=[("respuestas:combinada", r"2\binom{n}{3} = \binom{n}{2} + \binom{n}{4}"),
         ("respuestas:combinada", r"\dfrac{n - 2}{3} = \dfrac{1}{2} + \dfrac{(n - 2)(n - 3)}{24}")])
V.ok(sp.expand(24 * ((n_ - 2) / 3 - R_(1, 2) - (n_ - 2) * (n_ - 3) / 24)) == -(n_**2 - 13 * n_ + 34)
     and sp.expand(8 * (n_ - 2) - 12 - (n_ - 2) * (n_ - 3)) == -(n_**2 - 13 * n_ + 34),
     "combinada (2): 8(n − 2) = 12 + (n − 2)(n − 3) ⇔ n² − 13n + 34 = 0",
     en=[("respuestas:combinada", r"\M{8(n - 2) = 12 + (n - 2)(n - 3)}"), ("respuestas:combinada", r"\M{n^2 - 13n + 34 = 0}")])
raices2 = sp.solve(n_**2 - 13 * n_ + 34, n_)
V.ok(sp.discriminant(n_**2 - 13 * n_ + 34, n_) == 169 - 136 == 33 and sp.sqrt(33).is_irrational
     and set(raices2) == {(13 - sp.sqrt(33)) / 2, (13 + sp.sqrt(33)) / 2},
     "combinada (2): D = 169 − 136 = 33, no es un cuadrado perfecto; n = (13 ± √33)/2",
     en=("respuestas:combinada", r"D = 169 - 136 = 33"))
V.ok(5 < sp.sqrt(33) < 6 and R_(7, 2) < (13 - sp.sqrt(33)) / 2 < 4 and 9 < (13 + sp.sqrt(33)) / 2 < R_(19, 2)
     and not any(r_.is_integer for r_ in raices2) and not any(ap(nn, 2) for nn in range(4, 80)),
     "combinada (2): las raíces están entre 3.5 y 4 y entre 9 y 9.5; ningún n entre 4 y 79 cumple la progresión de x², x³, x⁴",
     en=("respuestas:combinada", r"Como $5 < \sqrt{33} < 6$"))
V.ok(ap(2, 1) and [C(2, j) for j in (1, 2, 3)] == [2, 1, 0] and 7 != 14,
     "combinada, «Si se obtuvo n = 2 y n = 7»: con n = 2 los coeficientes serían 2, 1 y 0 (razón −1) y x³ no aparece")
# La combinada usa de verdad los dos sub-temas: sin la progresión no hay ecuación y sin el discriminante no se decide
V.ok(sp.Poly(n_**2 - 9 * n_ + 14, n_).degree() == 2 and sp.Poly(n_**2 - 13 * n_ + 34, n_).degree() == 2
     and sp.sqrt(25).is_integer and not sp.sqrt(33).is_integer,
     "combinada: ambas ecuaciones son de segundo grado en n; el discriminante decide (25 cuadrado perfecto, 33 no)")
sin_coincidencia("combinada (1)", {"7", "14"})
sin_coincidencia("combinada (2)", {"no existe"})

# ---- Inversa (e): dato → incógnita. Σ C(n,k) 6^k = 2401 ⇒ n; Σ C(4,k) a^k = 625 ⇒ a
e1 = suma(4, lambda k: 6**k)
V.ok(all(suma(mm, lambda k: 6**k) == 7**mm for mm in range(0, 8)),
     "inversa (1): Σ_{k=0}^{n} C(n,k) 6^k = (1 + 6)^n = 7^n (n = 0, …, 7)",
     en=("respuestas:inversa", r"(1 + 6)^n = 7^n"))
V.ok(7**4 == 2401 == 49**2 == 49 * 49 and e1 == 2401 and [mm for mm in range(0, 30) if 7**mm == 2401] == [4],
     "inversa (1): 7^n = 2401 = 49² = 7⁴, y solo n = 4 (7^n es estrictamente creciente)",
     en=[("respuestas:inversa", r"7^n = 2401 = 49^2 = 7^4"), ("respuestas:inversa", r"\M{n = 4}")])
V.ok(1 + 4 * 6 + 6 * 36 + 4 * 216 + 1296 == 2401 == e1 and [C(4, k) * 6**k for k in range(5)] == [1, 24, 216, 864, 1296],
     "inversa (1): comprobación 1 + 24 + 216 + 864 + 1296 = 2401",
     en=("respuestas:inversa", r"1 + 4 \cdot 6 + 6 \cdot 36 + 4 \cdot 216 + 1296 = 2401"))
V.ok(sp.expand(sum(C(4, k) * a_**k for k in range(5)) - (1 + a_)**4) == 0,
     "inversa (2): Σ_{k=0}^{4} C(4,k) a^k = (1 + a)^4",
     en=("respuestas:inversa", r"(1 + a)^4 = 625"))
sol_a = sp.solve(sp.Eq((1 + a_)**4, 625), a_)
V.ok(sp.expand((1 + a_)**4 - 625) == sp.expand(((1 + a_)**2 - 25) * ((1 + a_)**2 + 25)) and sp.solve((1 + a_)**2 + 25, a_) == []
     and set(sol_a) == {4, -6},
     "inversa (2): (1 + a)^4 = 625 ⇔ (1 + a)² = 25 (la otra factor, (1 + a)² + 25, no tiene raíz real); a = 4 o a = −6",
     en=("respuestas:inversa", r"(1 + a)^4 = 5^4 \iff (1 + a)^2 = 25"))
V.ok(sp.solve(sp.Eq((1 + a_)**2, 25), a_) == [-6, 4] and [(1 + a_).subs(a_, v) for v in (4, -6)] == [5, -5],
     "inversa (2): 1 + a = 5 o 1 + a = −5, es decir, a = 4 o a = −6",
     en=("respuestas:inversa", r"1 + a = 5 \ \text{o}\ 1 + a = -5"))
V.ok((1 + 4)**4 == 625 == (1 - 6)**4 == (-5)**4 and all(suma(4, lambda k: av**k) == 625 for av in (4, -6)),
     "inversa (2): con a = 4 y a = −6 la suma vale 625",
     en=("respuestas:inversa", r"(1 + 4)^4 = 625 = (1 - 6)^4"))
V.ok((-5)**4 == 625 and sp.solve(sp.Eq(1 + a_, 5), a_) == [4] and -6 not in sp.solve(sp.Eq(1 + a_, 5), a_),
     "inversa, «Si se obtuvo a = 4 solamente»: 1 + a = −5 también cumple (−5)⁴ = 625")
sin_coincidencia("inversa (1)", {"4"})
sin_coincidencia("inversa (2)", {"4", "-6"})

V.fin()
