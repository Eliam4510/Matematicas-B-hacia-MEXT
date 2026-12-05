"""Verificación de la Herramienta «Divisores, primos y factorización» (ALG.DIV).

Los renglones de la demostración hablan de exponentes genéricos: se cubren con comprobaciones
explícitas sobre todos los enteros de 2 a 3000 (divisores listados por fuerza bruta frente a las
fórmulas de τ y σ) y con la identidad de la suma geométrica. También se comprueban los ejemplos
de «Cuándo sirve» y «Cuándo no sirve».

Uso:  python contenido/herramientas/ALG.DIV/verificar.py
"""
import json
import re
import sys
from itertools import product
from math import isqrt, prod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
N = range(2, 3001)


def divisores(n):
    """Divisores positivos de n por fuerza bruta (sin usar la fórmula)."""
    return [d for d in range(1, n + 1) if n % d == 0]


def fact(n):
    return sp.factorint(n)


def es_cuadrado(n):
    return isqrt(n) ** 2 == n


# ---------------------------------------------------------------------------------------------
# Resultado y demostración
# ---------------------------------------------------------------------------------------------
V.ok(all({p for d in divisores(n) for p in fact(d)} <= set(fact(n)) for n in N),
     "un primo que divide a un divisor d de n divide a n: d = p₁^b₁ ⋯ p_k^b_k (n de 2 a 3000)",
     en=("herramienta", "Todo primo que divide a $d$ divide a $n$"))


def exps_ok(n):
    a = fact(n)
    for d in divisores(n):
        fd, fe = fact(d), fact(n // d)
        if not all(fd.get(p, 0) + fe.get(p, 0) == a[p] and 0 <= fd.get(p, 0) <= a[p] for p in a):
            return False
    return True


V.ok(all(exps_ok(n) for n in N),
     "si n = d·e, los exponentes de d y de e suman a_i, de donde 0 ≤ b_i ≤ a_i (n de 2 a 3000)",
     en=("herramienta", "Si $e = p_1^{c_1} \\cdots p_k^{c_k}$"))


def todos_dividen(n):
    a = fact(n)
    ps = sorted(a)
    for bs in product(*[range(a[p] + 1) for p in ps]):
        d = prod(p**b for p, b in zip(ps, bs))
        e = prod(p**(a[p] - b) for p, b in zip(ps, bs))
        if d * e != n:
            return False
    return True


V.ok(all(todos_dividen(n) for n in N),
     "recíprocamente, con 0 ≤ b_i ≤ a_i: n = (∏ p^b)(∏ p^(a − b)) y el primer factor divide a n",
     en=("herramienta", "Recíprocamente"))


def cuenta_ok(n):
    a = fact(n)
    ps = sorted(a)
    lista = [prod(p**b for p, b in zip(ps, bs)) for bs in product(*[range(a[p] + 1) for p in ps])]
    return (len(lista) == len(set(lista)) == prod(e + 1 for e in a.values()) == len(divisores(n))
            and sorted(lista) == divisores(n))


V.ok(all(cuenta_ok(n) for n in N),
     "listas de exponentes distintas dan divisores distintos y τ(n) = ∏(a_i + 1) (n de 2 a 3000, divisores por fuerza bruta)",
     en=("herramienta", "\\tau(n) = \\prod (a_i + 1)"))

V.ok(all(sum(divisores(n)) == prod(sum(p**j for j in range(e + 1)) for p, e in fact(n).items()) for n in N),
     "σ(n) = ∏ (1 + p + ⋯ + p^a) (n de 2 a 3000, suma de divisores por fuerza bruta)",
     en=("herramienta", "\\sigma(n) = \\sum_{b_1, \\ldots, b_k}"))
V.ok(all(sum(divisores(n)) == prod((p**(e + 1) - 1) // (p - 1) for p, e in fact(n).items()) for n in N),
     "σ(n) = ∏ (p^(a + 1) − 1)/(p − 1) (Resultado, n de 2 a 3000)")

p_ = sp.Symbol("p")
V.ok(all(sp.expand((p_ - 1) * sum(p_**j for j in range(a + 1)) - (p_**(a + 1) - 1)) == 0 for a in range(0, 25)),
     "(p − 1)(1 + p + ⋯ + p^a) = p^(a+1) − 1 como polinomio, para a = 0, …, 24 (suma telescópica)",
     en=("herramienta", "(p - 1)(1 + p + \\cdots + p^{a}) = p^{a + 1} - 1"))
V.ok(all(sum(1**j for j in range(a + 1)) == a + 1 != 0 for a in range(1, 10)),
     "p ≠ 1 hace falta para dividir: con p = 1 la suma 1 + 1 + ⋯ + 1 vale a + 1 y p − 1 = 0")

V.ok(all((prod(e + 1 for e in fact(n).values()) % 2 == 1) == es_cuadrado(n)
         == all(e % 2 == 0 for e in fact(n).values()) for n in N)
     and all(prod(p ** (e // 2) for p, e in fact(n).items()) ** 2 == n for n in N if es_cuadrado(n)),
     "τ(n) impar ⇔ todos los a_i pares ⇔ n cuadrado perfecto, con n = (∏ p^(a/2))² (n de 2 a 3000)",
     en=("herramienta", "es impar $\\iff$ todos los $a_i + 1$"))

# ---------------------------------------------------------------------------------------------
# Cuándo sirve
# ---------------------------------------------------------------------------------------------
primos_peq = list(sp.primerange(2, 60))
V.ok(all(sp.isprime(m) == (not any(m % p == 0 for p in primos_peq if p * p <= m)) for m in range(2, 3001)),
     "m es primo ⇔ ningún primo p con p² ≤ m lo divide (m de 2 a 3000)")
V.ok(all(min(fact(m)) ** 2 <= m for m in range(2, 3001) if not sp.isprime(m)),
     "todo compuesto m tiene un factor primo p con p² ≤ m (p ≤ √m)")
def parte_impar(n):
    """(s, m) con n = 2^s · m y m impar, sin usar la factorización."""
    s = 0
    while n % 2 == 0:
        n, s = n // 2, s + 1
    return s, n


V.ok(all(2 ** parte_impar(n)[0] * parte_impar(n)[1] == n and parte_impar(n)[1] % 2 == 1
         and [d for d in divisores(n) if d % 2 == 1] == divisores(parte_impar(n)[1]) for n in N)
     and all(parte_impar(n) == (0, n) for n in N if n % 2 == 1),
     "n = 2^s·m con s ≥ 0 y m impar: los divisores impares de n son los de m; si n es impar, s = 0 y m = n (n de 2 a 3000)")
texto = (V.carpeta / "herramienta.tex").read_text(encoding="utf-8")
V.ok("2^{a_1}" not in texto and "si $n = 2^{s} m$ con $s \\ge 0$ y $m$ impar" in texto
     and all(f"{p}^{{a_1}}" not in texto for p in range(2, 10)),
     "notación: la potencia de 2 se nombra 2^s, no 2^{a_1} (p₁ es un primo cualquiera del Resultado; con n = 15, a₁ es el exponente de 3)")
V.ok(fact(15) == {3: 1, 5: 1} and 2 not in fact(15) and parte_impar(15) == (0, 15),
     "contraejemplo de la notación anterior: 15 = 3·5 no tiene factor 2 y su p₁ es 3")
V.ok(all(len([d for d in divisores(n) if d % 5 == 0]) == len(divisores(n // 5)) for n in N if n % 5 == 0),
     "los divisores de n múltiplos de 5 son 5 por los divisores de n/5 (n de 2 a 3000)")
# un primo escrito como producto de enteros: un factor es ±1
V.ok(all(abs(u) == 1 or abs(pr // u) == 1
         for pr in sp.primerange(2, 300) for u in range(-pr, pr + 1) if u != 0 and pr % u == 0),
     "si un primo p = uv con u, v enteros, entonces u o v vale ±1 (p < 300)")
filas = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
sol12 = {(n - 7) * (n - 11) for n in range(1, 2000) if (n - 7) * (n - 11) > 0 and sp.isprime((n - 7) * (n - 11))}
V.ok(sol12 == {5} and "is prime" in filas["B2012-1-5"]["enunciado"] and filas["B2012-1-5"]["clave"].strip() == "5",
     "cita: MEXT 2012 · 1-(5) pide un primo de la forma n² − 18n + 77 = (n − 7)(n − 11): un factor es ±1 (clave oficial)")
V.ok(all(sum(divisores(n)) > n for n in N), "σ(n) > n para n ≥ 2: 1 y n son divisores distintos")
V.ok(all(filas[i]["subtema_cod"] == "ALG.DIV" and "positive divisors" in filas[i]["enunciado"]
         for i in ("B2019-1-1", "B2014-1-5")),
     "cita: MEXT 2019 · 1-(1) y MEXT 2014 · 1-(5) piden el número y la suma de los divisores positivos")

# ---------------------------------------------------------------------------------------------
# Cuándo no sirve
# ---------------------------------------------------------------------------------------------
K = 96
sol = [(x, y) for x in range(1, K + 1) for y in range(1, x) if x * x - y * y == K]
pares = [(d, K // d) for d in divisores(K) if d < K // d]
V.ok(len(sol) == 4 and len(divisores(K)) == 12 and len(pares) == 6 and not es_cuadrado(K),
     "cuándo no sirve: x² − y² = 96 tiene 4 soluciones enteras positivas (fuerza bruta), no τ(96)/2 = 6")
# x − y y x + y suman 2x (misma paridad) y su producto 96 es par: los dos son pares
V.ok(all((x - y) % 2 == 0 and (x + y) % 2 == 0 for x, y in sol)
     and all(u % 2 == 0 and v % 2 == 0 for u, v in pares if (u + v) % 2 == 0)
     and len([1 for u, v in pares if (u + v) % 2 == 0]) == 4,
     "cuándo no sirve: x − y y x + y suman 2x, tienen la misma paridad y, con producto par, son ambos pares")
# La herramienta sí sirve aplicada al número correcto: g·h = 96/4 = 24, con g < h (g y h, no d y e: esas son de la Demostración)
pares24 = [(d, 24 // d) for d in divisores(24) if d < 24 // d]
V.ok(K // 4 == 24 and K % 4 == 0 and not es_cuadrado(24) and len(divisores(24)) == 8 == prod(e + 1 for e in fact(24).values())
     and len(pares24) == 8 // 2 == 4
     and sorted((d + e, e - d) for d, e in pares24) == sorted(sol),
     "cuándo no sirve: x − y = 2g, x + y = 2h con g·h = 24 y g < h da exactamente las 4 soluciones; τ(24)/2 = 4 (24 no es cuadrado)")
# El criterio general: el número de soluciones de x² − y² = N (N ≡ 0 mod 4, N/4 no cuadrado) es τ(N/4)/2, no τ(N)/2
V.ok(all(len([1 for x in range(1, M + 1) for y in range(1, x) if x * x - y * y == M]) == len(divisores(M // 4)) // 2
         for M in range(4, 801, 4) if not es_cuadrado(M // 4)),
     "cuándo no sirve: para N múltiplo de 4 con N/4 no cuadrado, x² − y² = N tiene τ(N/4)/2 soluciones (N ≤ 800, fuerza bruta)")
V.ok(all(f in texto for f in ("$x^2 - y^2 = 96$", "$\\tau(96)/2 = 6$", "$g\\,h = 24$", "$\\tau(24)/2 = 4$", "24 no es un cuadrado",
                             "$x > y > 0$", "$x - y = 2g$ y $x + y = 2h$"))
     and "600" not in texto,
     "cuándo no sirve: el texto trae las cifras 96, 6, 24 y 4 comprobadas arriba")
# Extensión (§8: «Cuándo no sirve» de 1 a 3 frases, orientativo) y letras: d y e son de la Demostración; aquí g y h.
# Recuento robusto: corta tras punto final seguido de cualquier mayúscula (también acentuada), «$», «\», «¿» o ««».
no_sirve = texto[texto.index("\\begin{CuandoNoSirve}"):texto.index("\\end{CuandoNoSirve}")].split("\n", 1)[1].strip()
frases = [f for f in re.split(r"(?<=[.])\s+(?=[A-ZÁÉÍÓÚÑ$\\¿«])", no_sirve) if f]
_notas = json.loads((Path(__file__).resolve().parent / "meta.json").read_text(encoding="utf-8"))["notas"]
V.ok((len(frases) <= 3 or "extensión justificada" in _notas) and len(frases) <= 6 and "d\\,e" not in no_sirve,
     f"cuándo no sirve: {len(frases)} frases cortas (§8 orienta 1–3; el exceso está justificado en meta.json) "
     "y las letras d, e de la Demostración no se reutilizan (aquí g, h)")
# Pasos del razonamiento del contraejemplo: ninguno se pierde al ajustar la extensión
_pasos = ("los factores suman $2x$", "la misma paridad", "ambos son pares", "$x - y = 2g$ y $x + y = 2h$",
          "$0 < g < h$", "se empareja con $h = 24/g$", "ningún divisor se empareja consigo mismo", "$\\tau(24)/2 = 4$")
V.ok(all(f in no_sirve for f in _pasos)
     and all(_pasos[k - 1] in no_sirve[:no_sirve.index(_pasos[k])] for k in range(1, len(_pasos)))
     and all((24 // g) != g for g in divisores(24)) and len(divisores(24)) == 8,
     "cuándo no sirve: conserva, en orden, suma 2x → misma paridad → ambos pares → g·h = 24 con 0 < g < h → "
     "emparejamiento g ↔ 24/g sin divisor emparejado consigo mismo (24 no es cuadrado) → τ(24)/2 = 4")
# El ejemplo no revela la clave de ningún oficial del sub-tema (B2014-1-5 pide τ(600) y σ(600))
claves = {i: filas[i]["clave"] for i in ("B2019-1-1", "B2014-1-5", "B2012-1-5")}
V.ok(all(str(K) not in filas[i]["enunciado"] for i in claves) and "600" in filas["B2014-1-5"]["enunciado"]
     and "24" in claves["B2014-1-5"] and "1860" in claves["B2014-1-5"]
     and all(str(v) not in ("24", "1860") for v in (K, len(pares), len(sol))),
     "cuándo no sirve: el ejemplo (96) no es el número de ningún oficial del sub-tema (con 600 se deduciría τ(600) = 24 de MEXT 2014 · 1-(5))")

# ---------------------------------------------------------------------------------------------
# Comprobaciones adicionales
# ---------------------------------------------------------------------------------------------
# Forma desarrollada frente a cerrada de σ: misma cifra; con exponente 1 el factor es 1 + p
V.ok(all(sum(p**j for j in range(a + 1)) == (p**(a + 1) - 1) // (p - 1) for p in sp.primerange(2, 50) for a in range(0, 8))
     and all(1 + p == (p**2 - 1) // (p - 1) for p in sp.primerange(2, 1000)),
     "σ: forma desarrollada 1 + p + ⋯ + p^a = forma cerrada; con exponente 1, el factor es 1 + p")
V.ok("forma desarrollada $1 + p + \\cdots + p^{a}$" in texto and "con exponente 1, el factor es $1 + p$" in texto,
     "cuándo sirve: el texto recomienda la forma desarrollada con exponentes pequeños")
# Ejemplo de primalidad: m = 397
V.ok(sp.isprime(397) and 20**2 == 400 > 397 and 19**2 == 361 < 397
     and list(sp.primerange(2, 20)) == [2, 3, 5, 7, 11, 13, 17, 19]
     and all(397 % p != 0 for p in sp.primerange(2, 20))
     and 397 % 2 == 1 and 397 % 10 not in (0, 5) and (3 + 9 + 7) % 3 != 0,
     "cuándo sirve: 397 es primo; 20² = 400 > 397 deja los primos 2, …, 19; 2 y 5 por la última cifra, 3 por la suma de cifras 19")
V.ok(all("397" not in filas[i]["enunciado"] and "397" not in filas[i]["clave"] for i in filas),
     "cuándo sirve: 397 no aparece en el enunciado ni en la clave de ningún oficial")
# Primo como producto: un factor ±1 y el otro ±p, con el mismo signo; cuatro casos
V.ok(all({(u, pr // u) for u in range(-pr, pr + 1) if u != 0 and pr % u == 0} == {(1, pr), (pr, 1), (-1, -pr), (-pr, -1)}
         for pr in sp.primerange(2, 300)),
     "cuándo sirve: si p = uv (p primo, u, v enteros), (u, v) es (1, p), (p, 1), (−1, −p) o (−p, −1): mismo signo, cuatro casos")
# Pares de x² − y² = 96
V.ok(sorted(sol, reverse=True) == [(25, 23), (14, 10), (11, 5), (10, 2)]
     and "$(x, y) = (25, 23), (14, 10), (11, 5), (10, 2)$" in texto,
     "cuándo no sirve: los cuatro pares de x² − y² = 96 son (25, 23), (14, 10), (11, 5), (10, 2)")
# Signos: los divisores enteros de n son τ positivos y τ negativos, 2τ en total (no «el doble» de los que cuenta τ)
V.ok(all(len([d for d in range(-n, n + 1) if d != 0 and n % d == 0]) == 2 * len(divisores(n))
         == len(divisores(n)) + len([d for d in range(-n, 0) if n % d == 0]) for n in N[:400])
     and "$2\\tau$ valores en total ($\\tau$ positivos y $\\tau$ negativos)" in texto,
     "cuándo no sirve: los divisores de ambos signos son τ positivos y τ negativos, 2τ(n) en total (n de 2 a 401)")
# Remisiones
V.ok(all(f"\\VerProblema{{{i}}}" in texto for i in ("B2019-1-1", "B2014-1-5", "B2012-1-5", "B2025-1-6")),
     "remisiones: B2019-1-1 y B2014-1-5 (τ y σ), B2012-1-5 (primo como producto) y B2025-1-6 (divisores con signo)")
# B2025-1-6: a(b + 1) = 2(b + 4) ⇔ (a − 2)(b + 1) = 6; b + 1 recorre los divisores de 6 con ambos signos (2·τ(6))
sol25 = sorted(b for b in range(-200, 201) for a in range(-200, 201) if a * (b + 1) == 2 * (b + 4))
div6 = [d for d in range(-6, 7) if d != 0 and 6 % d == 0]
V.ok(len(sol25) == 2 * len(divisores(6)) == len(div6) == 8 and sorted(d - 1 for d in div6) == sol25
     and filas["B2025-1-6"]["clave"].replace(" ", "") == f"{min(sol25)}|{max(sol25)}"
     and "(a - 2)" not in texto and "6" not in texto[texto.index("admite enteros negativos"):].replace(r"\VerProblema{B2025-1-6}", ""),
     "cita: en MEXT 2025 · 1-(6) un factor recorre los divisores con ambos signos (2·τ(6) = 8 casos; clave oficial); el texto no revela la factorización")

V.fin()
