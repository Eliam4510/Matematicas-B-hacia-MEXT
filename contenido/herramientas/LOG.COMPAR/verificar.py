"""Verificación de la Herramienta «Comparación de radicales, logaritmos y senos» (LOG.COMPAR).

Uso:  python contenido/herramientas/LOG.COMPAR/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import itertools  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
probs = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def clave_de(i):
    return [s.strip() for s in probs[i]["clave"].split("|")]


A, B, c = sp.symbols("A B c", positive=True)
k, l = V.simbolos("k l")

POS = (sp.Rational(1, 3), 1, sp.Rational(3, 2), 2, 5, 7)          # valores positivos de prueba
REAL = (-3, -1, 0, sp.Rational(1, 2), 1, 2, 5)                    # valores de cualquier signo

# ---------------------------------------------------------------------------------------------
# Demostración, renglones 1-2: A < B ⇔ A^n < B^n para A, B > 0
# ---------------------------------------------------------------------------------------------
ok_fact = all(
    sp.expand((B - A) * sum(B**(n - 1 - j) * A**j for j in range(n)) - (B**n - A**n)) == 0
    for n in range(1, 7)
)
V.ok(ok_fact, "identidad B^n − A^n = (B − A)(B^{n−1} + ⋯ + A^{n−1}) verificada para n = 1..6",
     en=("herramienta", "identidad algebraica"))
V.ok(all((A_ < B_) == (A_**n < B_**n) and sum(B_**(n - 1 - j) * A_**j for j in range(n)) > 0
         for A_ in POS for B_ in POS for n in range(1, 7)),
     "para A, B > 0 el segundo factor es positivo y A < B ⇔ A^n < B^n (n = 1..6, 36 pares por n)",
     en=("herramienta", "suma de $n$ términos positivos"))
# Hipótesis A, B > 0: sin ella la equivalencia falla (contraejemplo del Cuándo no sirve)
V.ok(-3 < 2 and (-3)**2 > 2**2,
     "contraejemplo: con A = −3 < B = 2, A^2 = 9 > 4 = B^2 (la equivalencia exige A, B > 0 o separar signos)")

# Renglón 3: la segunda equivalencia solo exige B > 0 (A de cualquier signo); con B < 0 falla
V.ok(all((A_ < B_) == (A_ / B_ < 1) for A_ in REAL for B_ in POS)
     and any((A_ < B_) != (A_ / B_ < 1) for A_ in REAL for B_ in (-3, -1, -sp.Rational(1, 2))),
     "A < B ⇔ A/B < 1 vale con A de cualquier signo si B > 0, y falla con B < 0 (A = 1, B = −1)",
     en=("herramienta", "$B > 0$ conserva el sentido"))

# Renglón 4: escalar por d > 0
V.ok(all((A_ < B_) == (d_ * A_ < d_ * B_) == ((d_ * A_)**n < (d_ * B_)**n)
         for A_ in POS for B_ in POS for d_ in POS for n in (1, 2, 3, 4)),
     "escalar por d > 0 conserva el orden, antes y después de elevar a potencia",
     en=("herramienta", "escalar elimina denominadores"))

# ---------------------------------------------------------------------------------------------
# Renglones 5-6: criterio del racional intermedio, log_a b < p/q ⇔ b^q < a^p  (a > 1, q > 0)
# ---------------------------------------------------------------------------------------------
BASES = (2, 3, 5, 10)
ARGS = (2, 3, 6, 7, 10)


V.ok(all((q_ * sp.log(b_, a_) < p_) == (sp.log(b_, a_) < sp.Rational(p_, q_))
         for a_ in BASES for b_ in ARGS for p_ in range(-3, 12) for q_ in (1, 2, 3, 5)),
     "log_a b < p/q ⇔ q·log_a b < p para q > 0 (1200 casos)",
     en=("herramienta", "multiplicar por $q > 0$"))
# Con q < 0 el sentido se invierte: por eso el criterio exige q > 0
V.ok(sp.log(3, 2) < sp.Rational(-8, -5) and not (-5 * sp.log(3, 2) < -8),
     "con q < 0 multiplicar invierte el sentido: con p = −8, q = −5, log_2 3 < p/q = 8/5 pero q·log_2 3 > p")
V.ok(all((q_ * sp.log(b_, a_) < p_) == (b_**q_ < a_**p_)
         for a_ in BASES for b_ in ARGS for p_ in range(-3, 12) for q_ in (1, 2, 3, 5))
     and all((q_ * sp.log(b_, a_) > p_) == (b_**q_ > a_**p_)
             for a_ in BASES for b_ in ARGS for p_ in range(-3, 12) for q_ in (1, 2, 3, 5))
     and sp.simplify(sp.expand_log(sp.log(B**3, 2), force=True) - 3 * sp.log(B, 2)) == 0,
     "q·log_a b = log_a b^q y log_a b^q < p ⇔ b^q < a^p (a > 1); vale igual con «>» (1200 casos por sentido)",
     en=("herramienta", "\\VerHerramienta{LOG.PROP}"))
# Hipótesis a > 1: con 0 < a < 1 el criterio se invierte (log_{1/2} 2 = −1 < 0 pero 2^1 > (1/2)^0)
V.ok(sp.log(2, sp.Rational(1, 2)) == -1 and sp.log(2, sp.Rational(1, 2)) < 0 and not (2**1 < sp.Rational(1, 2)**0),
     "contraejemplo: con a = 1/2 < 1, log_a 2 = −1 < 0 = p/q (p = 0, q = 1) y sin embargo 2^q = 2 > 1 = a^p")
V.ok(3**5 == 243 and 2**8 == 256 and 243 < 256 and sp.log(3, 2) < sp.Rational(8, 5),
     "ejemplo del Resultado: 3^5 = 243 < 256 = 2^8 da log_2 3 < 8/5")

# ---------------------------------------------------------------------------------------------
# Renglón 7 y paso (iii): índices distintos y mcm
# ---------------------------------------------------------------------------------------------
def _cmp_mcm(u, r, v, s):
    m = sp.ilcm(r, s)
    return (sp.root(u, r) < sp.root(v, s)) == (u**(m // r) < v**(m // s))


V.ok(all(_cmp_mcm(u, r, v, s) for u in (2, 3, 5, 7, 10) for v in (2, 3, 5, 7, 10)
         for r in (1, 2, 3, 4, 6) for s in (1, 2, 3, 4, 6))
     and sp.ilcm(2, 3) == 6 and 2**3 < 3**2 and sp.sqrt(2) < sp.root(3, 3),
     "√[r]u < √[s]v ⇔ u^{m/r} < v^{m/s}, m = mcm(r, s) (625 casos); ejemplo del paso (iii): √2 < ∛3 porque 2^3 = 8 < 9 = 3^2",
     en=("herramienta", "elevar a $m$ (primera equivalencia)"))
V.ok(sp.root(9, 4) == sp.sqrt(3) and sp.root(9, 4) < sp.root(10, 4) and sp.sqrt(3) / 2 < sp.root(10, 4) / 2,
     "igualar índices: √3 = ⁴√9 < ⁴√10, luego √3/2 < ⁴√10/2")

# ---------------------------------------------------------------------------------------------
# Renglón 8: log_{c^k} c^l = l/k
# ---------------------------------------------------------------------------------------------
V.ok(sp.simplify(sp.log(c**l, c**k) - l / k) == 0
     and all(abs(sp.N(sp.log(c_**4, c_**3), 30) - sp.Rational(4, 3)) < 10**-25 for c_ in (2, 3, 7, sp.Rational(1, 2))),
     "log_{c^k}(c^l) = l/k para c > 0, c ≠ 1, k ≠ 0 (identidad simbólica y casos numéricos con c = 2, 3, 7, 1/2)",
     en=("herramienta", "\\VerHerramienta{LOG.BASE}"))

# ---------------------------------------------------------------------------------------------
# Paso (ii): cadena de pares consecutivos y pivote
# ---------------------------------------------------------------------------------------------
def _cadena_verifica(orden_real, cadena_supuesta):
    """Comprueba la cadena supuesta con sus pares consecutivos: devuelve (¿cadena cierta?, comparaciones)."""
    cuenta = 0
    cierta = True
    for x, y in zip(cadena_supuesta, cadena_supuesta[1:]):
        cuenta += 1
        cierta = cierta and orden_real[x] < orden_real[y]
    return cierta, cuenta


# Para 4 valores en cualquier orden real y cualquier cadena supuesta: la cadena es cierta si y solo si los 3 pares
# consecutivos lo son, y entonces la transitividad fija el orden total
V.ok(all(_cadena_verifica(valores, cadena)[1] == 3
         and _cadena_verifica(valores, cadena)[0] == (sorted(range(4), key=lambda i: valores[i]) == list(cadena))
         for valores in itertools.permutations(range(4)) for cadena in itertools.permutations(range(4))),
     "cadena sugerida por una estimación: tres pares consecutivos (4 − 1) deciden si es el orden verdadero (576 casos)")


def _menor_mayor_con_pivote(valores, pivote):
    """Menor y mayor con un pivote: (comparaciones, menor, mayor). valores: lista de números distintos."""
    otros = [x for x in valores if x != pivote]
    cuenta = len(otros)                                   # cada uno contra el pivote
    bajo = [x for x in otros if x < pivote]
    alto = [x for x in otros if x > pivote]
    cuenta += max(len(bajo) - 1, 0) + max(len(alto) - 1, 0)   # menor entre los bajos y mayor entre los altos
    return cuenta, (min(bajo) if bajo else pivote), (max(alto) if alto else pivote)


resultados = [(_menor_mayor_con_pivote(list(perm), piv), piv) for perm in itertools.permutations(range(4))
              for piv in range(4)]
V.ok(len(list(itertools.combinations(range(4), 2))) == 6
     and all(mn == 0 and mx == 3 for (cuenta, mn, mx), piv in resultados)
     and all(cuenta == 4 for (cuenta, mn, mx), piv in resultados if piv in (1, 2))
     and all(cuenta == 5 for (cuenta, mn, mx), piv in resultados if piv in (0, 3)),
     "menor y mayor de 4 valores con pivote: 4 comparaciones si el pivote es intermedio, 5 si es el menor o el mayor; "
     "hay 6 pares posibles")

# Un pivote ajeno a la lista (referencia externa): con 4 valores nunca baja de 6 comparaciones
def _comparaciones_pivote_externo(n_bajo, n_total=4):
    """Comparaciones para menor y mayor con un pivote externo que deja n_bajo valores por debajo."""
    n_alto = n_total - n_bajo
    return n_total + max(n_bajo - 1, 0) + max(n_alto - 1, 0)


V.ok([_comparaciones_pivote_externo(j) for j in range(5)] == [7, 6, 6, 6, 7],
     "pivote ajeno a la lista (1/2 o 1) con 4 valores: 6 comparaciones si deja 1, 2 o 3 a un lado y 7 si los deja "
     "todos de un lado, frente a las 4 o 5 del pivote de la lista")

# Aplicación a B2025-1-1: la cadena de la Estrategia se comprueba con 3 pares consecutivos
v1, v2, v3, v4 = sp.Rational(5, 6), sp.sqrt(3) / 2, sp.Rational(7, 8), sp.root(10, 4) / 2
valores_b = [v1, v2, v3, v4]
orden_b = sorted(range(4), key=lambda i: float(valores_b[i]))
rangos_b = [orden_b.index(i) for i in range(4)]
V.ok(clave_de("B2025-1-1") == [r"\log_{8}\left(4\sqrt{2}\right)", r"\dfrac{\sqrt[4]{10}}{2}"]
     and sp.simplify(sp.log(4 * sp.sqrt(2), 8) - v1) == 0
     and orden_b == [0, 1, 2, 3]
     and 5**2 < (3 * sp.sqrt(3))**2 and (4 * sp.sqrt(3))**2 < 7**2 and 7**4 < 4**4 * 10
     and _cadena_verifica(rangos_b, (0, 1, 2, 3)) == (True, 3)
     and _menor_mayor_con_pivote(rangos_b, 0)[0] == 5,
     "aplicación a B2025-1-1: la cadena 5/6 < √3/2 < 7/8 < ⁴√10/2 se comprueba con tres pares consecutivos "
     "(25 < 27, 48 < 49, 7^4 = 2401 < 2560); con el menor, 5/6, como pivote harían falta cinco comparaciones")

# Comparar potencias grandes con logaritmos (Cuándo sirve)
V.ok(all((u_**k_ < v_**l_) == (k_ * sp.log(u_) < l_ * sp.log(v_))
         for u_ in POS for v_ in POS for k_ in (1, 2, 5, 9) for l_ in (1, 3, 4, 7))
     and 2**10 < 3**7 and 10 * sp.log(2) < 7 * sp.log(3),
     "u^k < v^l ⇔ k·ln u < l·ln v para u, v > 0 (576 casos); ejemplo 2^10 < 3^7 ⇔ 10 ln 2 < 7 ln 3")

# ---------------------------------------------------------------------------------------------
# Cuándo no sirve
# ---------------------------------------------------------------------------------------------
V.ok(all(((x_ < y_) == (abs(x_) > abs(y_)))
         for x_ in (-5, -3, -2, -1) for y_ in (-5, -3, -2, -1) if x_ != y_)
     and all(x_ < y_ for x_ in (-5, -1) for y_ in (1, 4))
     and (-3)**2 > (-2)**2 and -3 < -2,
     "entre dos negativos es menor el de mayor valor absoluto (por eso elevar al cuadrado invierte el orden); "
     "todo negativo es menor que todo positivo")

V.ok(sp.expand((sp.sqrt(2) + sp.sqrt(3))**2) == 5 + 2 * sp.sqrt(6)
     and 24 < 25 and 2 * sp.sqrt(6) < 5 and 5 + 2 * sp.sqrt(6) < 10
     and sp.sqrt(2) + sp.sqrt(3) < sp.sqrt(10) and sp.sqrt(2) + sp.sqrt(3) > 0 and sp.sqrt(10) > 0,
     "suma de radicales: (√2 + √3)^2 = 5 + 2√6; 2√6 < 5 ⇔ 24 < 25; luego √2 + √3 < √10 (ambos lados positivos)",
     en=("herramienta", "$24 < 25$"))

V.ok(3**2 > 2**3 and sp.log(3, 2) > sp.Rational(3, 2) and 2 < sp.Rational(9, 4) and sp.sqrt(2) < sp.Rational(3, 2)
     and sp.sqrt(2) < sp.log(3, 2),
     "log_2 3 > 3/2 porque 3^2 > 2^3; √2 < 3/2 porque 2 < 9/4; luego √2 < log_2 3")

# Remisiones a oficiales (contra su clave y con la idea que se les atribuye, sin adelantar su respuesta)
V.ok(clave_de("B2020-1-1") == ["10"] and 2**10 == 1024 < 2020 < 2048 == 2**11
     and sp.floor(sp.log(2020, 2)) == 10,
     "cita de B2020-1-1: 2^10 < 2020 < 2^11 sitúa log_2 2020 entre 10 y 11 (clave 10)")
V.ok(clave_de("B2019-1-6") == ["78", "6"]
     and 7**2 == 49 > 48 == 2**4 * 3
     and sp.log(7, 10) > (4 * sp.log(2, 10) + sp.log(3, 10)) / 2,
     "cita de B2019-1-6: 7^2 > 48 = 2^4·3 acota log_10 7 por debajo con (4 log 2 + log 3)/2 (clave 78 y 6)")
V.ok(clave_de("B2019-3")[3:6] == ["g(x)", "f(x)", "h(x)"]
     and all(sp.exp(t_) > 1 + t_ and sp.exp(t_) < 1 + t_ + t_**2 / 2 for t_ in (-3, -2, -1, -0.5, -0.1)),
     "cita de B2019-3: para x < 0, g < f < h (1 + x < e^x < 1 + x + x²/2)")

V.fin()
