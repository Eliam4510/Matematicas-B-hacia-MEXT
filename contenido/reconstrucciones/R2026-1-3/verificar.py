"""Verificación de R17 · MEXT 2026 · Sección 1 · Pregunta 3 (R2026-1-3), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado (redondeos de log 1.01, log 2 y log 3) y la clave consensuada de
     contenido/reconstrucciones/reconstrucciones.csv (V.clave), con la casilla ① deducida del signo de log(a/b) y
     la ② de la expansión decimal exacta de a/b, confirmada por la lectura con los datos y su certificación;
  2. la Discusión en el caso general: 2 ≤ (1 + 1/n)^n < 3 (Bernoulli y ln(1 + x) < x), la comparación de
     (n + 1)^n con n^(n+1) con sus contraejemplos n = 1 y n = 2, el caso n = 10^k y el método directo;
  3. la Trampa, «Lo que te llevas» (con sus hipótesis) y las citas a otros problemas, contra su enunciado, su
     solución y su clave;
  4. la práctica gemela: sus datos (potencias, base del logaritmo y los tres redondeos) se leen del enunciado
     impreso en practica.tex; mismo esqueleto, respuesta única y limpia, su solución con la certificación del
     redondeo y V.clave_ajena con los \\Valor impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2026-1-3/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
x, = V.simbolos("x")
RAIZ = Path(__file__).resolve().parents[3]
OFICIALES = {r["id"]: r for r in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
Q = sp.Rational
ERR = Q(5, 100000)                       # error máximo de un dato redondeado a cuatro decimales


def lg(v):
    """Logaritmo decimal exacto."""
    return sp.log(v, 10)


def cifra_tras_punto(y, j):
    """j-ésima cifra después del punto decimal de un racional 0 < y (aritmética exacta)."""
    return int(sp.floor(y * 10**j)) % 10


def num(v, dec=4):
    """Texto de un número exacto con dec decimales, para construir los mensajes con los valores calculados."""
    return f"{float(v):.{dec}f}".replace("-", "−")


def primera_cifra(mantisa, umbrales):
    """Dígito d con umbral(d) ≤ mantisa < umbral(d + 1); umbrales = {d: log d} para d = 1…10."""
    ds = [d for d in range(1, 10) if umbrales[d] <= mantisa < umbrales[d + 1]]
    return ds[0] if len(ds) == 1 else None


def enteros_ok(expr, var, desde):
    """expr(var) ≥ 0 para todo entero var ≥ desde: se escribe var = desde + m con m entero ≥ 0."""
    m = sp.Symbol("m", integer=True, nonnegative=True)
    return sp.simplify(expr.subs(var, desde + m)).is_nonnegative


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
# Datos del enunciado: a = 101^100, b = 100^101; log(1.01) = 0.0043, log 2 = 0.3010, log 3 = 0.4771
A, B = 101**100, 100**101
D101, D2, D3 = Q(43, 10000), Q(3010, 10000), Q(4771, 10000)
l101, l2, l3 = lg(Q(101, 100)), lg(2), lg(3)
V.ok(all(abs(sp.N(l - d, 30)) <= ERR for l, d in ((l101, D101), (l2, D2), (l3, D3)))
     and all(round(float(sp.N(l, 20)), 4) == float(d) for l, d in ((l101, D101), (l2, D2), (l3, D3))),
     "los tres datos son log₁₀ 1.01, log₁₀ 2 y log₁₀ 3 redondeados a cuatro decimales (error ≤ 0.00005): "
     "«log» es el logaritmo decimal (nota del enunciado)")
V.ok(abs(sp.N(sp.ln(2) - D2, 20)) > Q(1, 10), "con el logaritmo natural, ln 2 = 0.693…, el dato log 2 = 0.3010 no "
     "vale: la lectura decimal es la única coherente")

cociente = Q(A, B)
potencia = Q(101, 100)**100              # 1.01^100
es_cociente = cociente == potencia / 100
V.ok(es_cociente and B == 100 * 100**100,
     "a/b = 101^100/100^101 = (1/100)(101/100)^100 = 1.01^100/100, pues 100^101 = 100·100^100",
     en=("solucion", "\\dfrac{a}{b} = \\dfrac{101^{100}}{100^{101}}"))
log_cociente = 100 * l101 - 2
V.ok(abs(sp.N(lg(cociente) - log_cociente, 50)) < 1e-40,
     "log₁₀(a/b) = 100 log₁₀ 1.01 − log₁₀ 100 = 100 log₁₀ 1.01 − 2 (exacto)",
     en=[("solucion", "= 100\\log_{10} 1.01 - \\log_{10} 100}"), ("solucion", "\\Sig{= 100\\log_{10} 1.01 - 2}")])
central = 100 * D101 - 2
V.ok(central == Q(-157, 100) and abs(sp.N(log_cociente - central, 20)) <= 100 * ERR,
     "con el dato: 100·0.0043 − 2 = −1.57, a menos de 100·0.00005 = 0.005 del valor exacto",
     en=("solucion", "\\approx 100 \\cdot 0.0043 - 2 = -1.57"))
mayor = "b" if cociente < 1 else "a"
V.ok(sp.N(log_cociente) < 0 and cociente < 1 and A < B and mayor == "b",
     "log₁₀(a/b) < 0 ⇒ a/b < 1 ⇒ a < b (b > 0): el mayor es b (casilla ①, deducida de a/b, no supuesta)",
     en=("solucion", "como $b > 0$, $a < b$"))

r = 100 * l101                           # mantisa de log₁₀(a/b)
V.confirmar("solucion", "r", r)
V.ok(sp.floor(sp.N(log_cociente, 30)) == -2 and 0 <= sp.N(r, 30) < 1 and sp.simplify(log_cociente - (-2 + r)) == 0,
     "log₁₀(a/b) = −2 + r con 0 ≤ r < 1: característica −2 = ⌊log₁₀(a/b)⌋ y mantisa r = 100 log₁₀ 1.01",
     en=("solucion", "Entonces $\\log_{10}(a/b) = -2 + r$"))
umbrales_datos = {1: 0, 2: D2, 3: D3, 4: 2 * D2, 5: 1 - D2, 6: D2 + D3, 8: 3 * D2, 9: 2 * D3, 10: 1}
umbrales_datos[7] = (4 * D2 + D3) / 2              # cota inferior de log 7 (7² > 48); no interviene aquí
d_central = primera_cifra(100 * D101, umbrales_datos)
V.ok(d_central == 2 and D2 < 100 * D101 < D3,
     "con los valores centrales, log 2 ≈ 0.3010 < 0.43 < 0.4771 ≈ log 3: primera cifra significativa 2",
     en=("solucion", "de donde $2 < 10^{r} < 3$"))
segunda = cifra_tras_punto(cociente, 2)
V.ok(Q(2, 100) < cociente < Q(3, 100) and cifra_tras_punto(cociente, 1) == 0 and segunda == 2 == d_central,
     "aritmética exacta: 0.02 < a/b < 0.03, primera cifra tras el punto 0 y segunda 2, la de la lectura con los datos",
     en=("solucion", "la primera cifra es $0$ y la segunda, $2$"))
# Certificación del redondeo: intervalos de los datos
r_lo, r_hi = 100 * (D101 - ERR), 100 * (D101 + ERR)
V.ok(D101 - ERR <= l101 <= D101 + ERR and (r_lo, r_hi) == (Q(425, 1000), Q(435, 1000)) and r_lo <= r <= r_hi,
     "0.00425 ≤ log₁₀ 1.01 ≤ 0.00435 ⇒ 0.425 ≤ r ≤ 0.435 (el error se multiplica por 100)",
     en=("solucion", "luego $0.425 \\le r \\le 0.435$"))
V.ok(l2 <= D2 + ERR < r_lo and r_hi < D3 - ERR <= l3 and min(r_lo - (D2 + ERR), (D3 - ERR) - r_hi) > Q(4, 100),
     "log₁₀ 2 ≤ 0.30105 < 0.425 y 0.435 < 0.47705 ≤ log₁₀ 3, con holguras > 0.04",
     en=("solucion", "holguras $> 0.04$"))
V.ok(l2 < r < l3 and r_hi - 2 < 0 and sp.N(log_cociente) < 0,
     "certificado: log₁₀ 2 < r < log₁₀ 3 para todo valor compatible con los datos, y r − 2 ≤ 0.435 − 2 < 0",
     en=("solucion", "con certeza"))
V.clave([mayor, segunda])

# =============================================================================================
# 2. Discusión
# =============================================================================================
n = sp.Symbol("n", integer=True, positive=True)
xp = sp.Symbol("xp", positive=True)
xn = sp.Symbol("xn", nonnegative=True)

# 2.2 La matemática detrás: 2 ≤ (1 + 1/n)^n < e < 3 para todo entero n ≥ 1
# Bernoulli: g(x) = (1 + x)^n − 1 − nx, g(0) = 0 y g'(x) = n((1 + x)^(n−1) − 1) ≥ 0 para x ≥ 0, pues
# (1 + x)^(n−1) = exp((n − 1) ln(1 + x)) con (n − 1) ln(1 + x) ≥ 0.
g = (1 + xn)**n - 1 - n * xn
dg = sp.diff(g, xn)
exponente = ((n - 1) * sp.log(1 + xn))
V.ok(g.subs(xn, 0) == 0 and sp.simplify(dg - n * ((1 + xn)**(n - 1) - 1)) == 0
     and (n - 1).is_nonnegative and sp.log(1 + xn).is_nonnegative and exponente.is_nonnegative
     and sp.simplify(sp.exp(exponente) - (1 + xn)**(n - 1)) == 0,
     "Bernoulli en general: g(x) = (1 + x)^n − 1 − nx vale 0 en x = 0 y g'(x) = n((1 + x)^(n−1) − 1) ≥ 0 "
     "(exponente (n − 1) ln(1 + x) ≥ 0), luego (1 + x)^n ≥ 1 + nx para x ≥ 0 y n ≥ 1 entero",
     en=("solucion", "Para todo real $x \\ge 0$: $(1 + x)^n \\ge 1 + nx$"))
h = xp - sp.log(1 + xp)
dh = sp.simplify(sp.diff(h, xp))
V.ok(h.subs(xp, 0) == 0 and sp.simplify(dh - xp / (1 + xp)) == 0 and dh.is_positive,
     "ln(1 + x) < x para x > 0: x − ln(1 + x) vale 0 en 0 y su derivada x/(1 + x) es > 0",
     en=("solucion", "Para todo real $x > 0$: $\\ln(1 + x) < x$"))
V.ok((1 / n).is_positive and dh.subs(xp, 1 / n).is_positive
     and all(sp.N(1 - m_ * sp.log(1 + Q(1, m_)), 40) > 0 for m_ in list(range(1, 200)) + [10**4, 10**6]),
     "con x = 1/n > 0: h(1/n) = 1/n − ln(1 + 1/n) > 0, es decir, n ln(1 + 1/n) < 1 (exacto para n = 1…199, 10⁴ y 10⁶)")
V.ok(sp.simplify(sp.exp(n * sp.log(1 + 1 / n)) - (1 + 1 / n)**n) == 0 and sp.E < 3,
     "(1 + 1/n)^n = e^(n ln(1 + 1/n)) < e¹ < 3 (exponencial creciente; e = 2.718…)",
     en=("solucion", "= e^{n\\ln(1 + 1/n)} < e^1 < 3"))
V.ok(all(2 <= (1 + Q(1, m))**m < sp.E for m in list(range(1, 60)) + [100, 1000]),
     "comprobación exacta de 2 ≤ (1 + 1/n)^n < e para n = 1…59, 100 y 1000")
entre_2_y_3 = 2 <= potencia < 3          # caso n = 100 de la cota general; lo usan el método directo y la Trampa
V.ok(sp.N(sp.E, 10) > 2.718 and sp.N(sp.E, 10) < 2.719 and sp.limit((1 + 1 / n)**n, n, sp.oo) == sp.E,
     "(1 + 1/n)^n tiende a e = 2.718…", en=("solucion", "e = 2.718\\ldots"))
# Significado geométrico: cada desigualdad compara la curva con su recta tangente en x = 0.
f_b = (1 + xn)**n
tang_b = f_b.subs(xn, 0) + sp.diff(f_b, xn).subs(xn, 0) * xn      # f(0) + f'(0)·x
V.ok(f_b.subs(xn, 0) == 1 and sp.simplify(sp.diff(f_b, xn).subs(xn, 0) - n) == 0
     and sp.expand(tang_b - (1 + n * xn)) == 0 and sp.simplify(f_b - tang_b - g) == 0,
     "Bernoulli, geometría: (1 + x)^n vale 1 en x = 0 con derivada n, su tangente en (0, 1) es 1 + nx y "
     "(1 + x)^n − (1 + nx) = g(x) ≥ 0 para x ≥ 0: la gráfica no baja de su tangente (párrafo tras la cuenta del "
     "apartado 2)")
f_l = sp.log(1 + xp)
tang_l = f_l.subs(xp, 0) + sp.diff(f_l, xp).subs(xp, 0) * xp
V.ok(f_l.subs(xp, 0) == 0 and sp.diff(f_l, xp).subs(xp, 0) == 1 and tang_l == xp
     and sp.simplify(tang_l - f_l - h) == 0 and h.subs(xp, 0) == 0 and dh.is_positive,
     "ln(1 + x), geometría: vale 0 en x = 0 con derivada 1, su tangente en el origen es x y "
     "x − ln(1 + x) = h(x) > 0 para x > 0: la gráfica queda estrictamente por debajo de su tangente (mismo párrafo)")

# 2.1 Generalización
cociente_n = (n + 1)**n / n**(n + 1)
V.ok(sp.simplify(sp.powsimp(sp.expand_power_base(cociente_n / ((1 + 1 / n)**n / n), force=True), force=True)) == 1
     and all(Q((m + 1)**m, m**(m + 1)) == (1 + Q(1, m))**m / m for m in range(1, 30)),
     "(n + 1)^n / n^(n+1) = (1/n)(1 + 1/n)^n para todo entero n ≥ 1")
V.ok(enteros_ok(1 - 3 / n, n, 3) and bool((1 - 3 / n).subs(n, 2) < 0) and bool((1 - 3 / n).subs(n, 1) < 0),
     "3/n ≤ 1 ⇔ n ≥ 3 (con n = 2, 3/2 > 1): con (1 + 1/n)^n < 3, el cociente es < 3/n ≤ 1 y el mayor es n^(n+1)",
     en=("solucion", "< \\dfrac{3}{n} \\le 1} si $n \\ge 3$"))
V.ok(all(m**(m + 1) > (m + 1)**m for m in range(3, 200)),
     "comprobación exacta: n^(n+1) > (n + 1)^n para n = 3…199 (en n = 3: 81 > 64)")
contra = {m: ((m + 1)**m, m**(m + 1)) for m in (1, 2)}     # ((n + 1)^n, n^(n+1)) con n < 3
renglon_contra = "; ".join(f"$n = {m}$: ${m + 1}^{m} = {p} > {q} = {m}^{m + 1}$" for m, (p, q) in contra.items())
V.ok(all(p > q for p, q in contra.values()) and all(m < 3 for m in contra),
     "contraejemplos de la hipótesis n ≥ 3: con n = 1 y n = 2, (n + 1)^n > n^(n+1); el renglón impreso se "
     "genera con los valores calculados",
     en=("solucion", renglon_contra))
# n = 10^k con k ≥ 1 entero simbólico: el cociente es y = z·10^(−k) con z = (1 + 1/n)^n ∈ [2, 3) (apartado 2);
# z se escribe z = 2 + t/(1 + t) con t ≥ 0, que recorre exactamente [2, 3).
k1 = sp.Symbol("k1", integer=True, positive=True)
tz = sp.Symbol("tz", nonnegative=True)
z = 2 + tz / (1 + tz)
y_k = z * 10**(-k1)
abajo = sp.simplify(10**(k1 - 1) * y_k)          # 10^(k−1)·y: si es < 1, las cifras 1…k−1 tras el punto son 0
arriba = sp.simplify(10**k1 * y_k)               # 10^k·y: su parte entera es la k-ésima cifra tras el punto
V.ok(sp.simplify(abajo - z / 10) == 0 and sp.simplify(arriba - z) == 0
     and sp.simplify(Q(3, 10) - abajo).is_positive and Q(3, 10) < 1
     and sp.simplify(arriba - 2).is_nonnegative and sp.simplify(3 - arriba).is_positive
     and sp.simplify(cociente_n.subs(n, 10**k1) * 10**k1 - (1 + 10**(-k1))**(10**k1)) == 0,
     "n = 10^k (k ≥ 1 entero, simbólico): 10^k·cociente = (1 + 1/n)^n ∈ [2, 3), de donde 10^(k−1)·cociente < 3/10 < 1 "
     "(k − 1 ceros tras el punto) y ⌊10^k·cociente⌋ = 2 (la k-ésima cifra es 2)",
     en=("solucion", "Si $n = 10^k$ con $k \\ge 1$ entero"))
ok_k = True
for kk in range(1, 5):
    nn = 10**kk
    c = Q((nn + 1)**nn, nn**(nn + 1))
    ok_k &= 2 * Q(1, 10**kk) <= c < 3 * Q(1, 10**kk)
    ok_k &= all(cifra_tras_punto(c, j) == 0 for j in range(1, kk)) and cifra_tras_punto(c, kk) == 2
V.ok(ok_k, "n = 10^k en aritmética exacta para k = 1…4: 2·10^(−k) ≤ cociente < 3·10^(−k), k − 1 ceros y luego la cifra 2")
n_prob = next((m_ for m_ in range(1, 300) if A == (m_ + 1)**m_ and B == m_**(m_ + 1)), None)
V.ok(n_prob is not None and n_prob == 10**2 and cifra_tras_punto(cociente, 1) == 0 and cifra_tras_punto(cociente, 2) == 2,
     "a = 101^100 y b = 100^101 son (n + 1)^n y n^(n+1) con n = 100 = 10^2 (k = 2): un cero y luego la cifra 2")
c50 = Q(51**50, 50**51)
V.ok(Q(2, 50) <= c50 < Q(3, 50) and cifra_tras_punto(Q(2, 50), 2) != cifra_tras_punto(Q(3, 50) - Q(1, 10**9), 2),
     "las cotas 2/n y 3/n pueden no bastar: con n = 50 son 0.04 y 0.06, y la segunda cifra (4 o 5) queda sin fijar",
     en=("solucion", "n = 50"))

# 2.2 (cont.) valores exactos citados en la prosa
V.ok(sp.floor(sp.N(r, 30) * 10**4) == 4321 and sp.floor(sp.N(lg(sp.E), 30) * 10**4) == 4342
     and sp.floor(cociente * 10**5) == 2704 and abs(sp.N(cociente / (sp.E / 100) - 1, 20)) < Q(1, 100),
     "valores exactos: r = 0.4321…, log₁₀ e = 0.4342…, a/b = 0.02704…, a menos del 1 % de e/100")
e19 = OFICIALES["B2019-1-6"]
V.ok("number of digits of \\(6^{100}\\)" in e19["enunciado"] and "leading digit" in e19["enunciado"]
     and [s.strip() for s in e19["clave"].split("|")] == ["78", "6"],
     "cita B2019-1-6: pide el número de cifras y la primera cifra de 6^100 (clave oficial 78 | 6)")
sol19 = (RAIZ / "contenido" / "oficiales" / "B2019-1-6" / "solucion.tex").read_text(encoding="utf-8")
V.ok("parte entera y su parte fraccionaria" in sol19 and "Parte fraccionaria" in sol19
     and "Certificación del redondeo" in sol19,
     "cita B2019-1-6, su solución: lee la primera cifra separando parte entera y parte fraccionaria (la mantisa) "
     "y certifica el redondeo, como dicen la Discusión y el método general")
V.ok(cociente < 1 and sp.floor(sp.N(lg(cociente), 30)) == -2
     and cifra_tras_punto(cociente, 1) == 0 and cifra_tras_punto(cociente, 2) != 0,
     "aquí la característica es −2 y sigue un solo cero al punto (m − 1 = 1)")

# 2.3 Método directo y método general
# De 2 ≤ 1.01^100 < 3, al dividir entre 100, a/b ∈ [lo_d, hi_d); todo número de ese intervalo es < 1 (casilla b),
# su primera cifra tras el punto es ⌊10·y⌋ = 0 y la segunda ⌊100·y⌋ = 2, pues 100·y ∈ [2, 3).
lo_d, hi_d = Q(2) / 100, Q(3) / 100
V.ok(es_cociente and entre_2_y_3 and hi_d <= 1 and 10 * hi_d <= 1 and 100 * lo_d == 2 and 100 * hi_d == 3
     and ("b" if hi_d <= 1 else "a") == mayor and int(100 * lo_d) == segunda,
     "método directo: a/b = 1.01^100/100 con 2 ≤ 1.01^100 < 3 da 0.02 ≤ a/b < 0.03; todo el intervalo es < 1 "
     "(el mayor es b) y tiene 0 y luego 2 tras el punto, las casillas de la Solución",
     en=[("solucion", "2 \\le 1.01^{100} < 3"), ("solucion", "0.02 \\le \\dfrac{a}{b} < 0.03")])
sol25 = (RAIZ / "contenido" / "oficiales" / "B2025-1-1" / "solucion.tex").read_text(encoding="utf-8")
e25 = OFICIALES["B2025-1-1"]
V.ok("Among the four values" in e25["enunciado"] and "Cuadrados de los tres primeros" in sol25
     and "cuarta potencia" in sol25,
     "cita B2025-1-1: cuatro valores, comparados en su solución con cuadrados y cuartas potencias (potencias enteras)")

# =============================================================================================
# 3. Trampa y «Lo que te llevas»
# =============================================================================================
dec = Q(57, 100)
V.ok(central == -2 + Q(43, 100) and -2 < central < -1 and D3 < dec < 2 * D2
     and primera_cifra(dec, umbrales_datos) == 3 != segunda and Q(43, 100) == 1 - dec,
     "Trampa: −1.57 está entre −2 y −1; su parte decimal 0.57 cae entre log 3 ≈ 0.4771 y log 4 = 2 log 2 ≈ 0.6020 y daría 3; "
     "la mantisa es 0.43 = 1 − 0.57, con −1.57 = −2 + 0.43, y da 2",
     en=[("solucion", "\\log_{10}(a/b) \\approx -1.57"), ("solucion", "\\log_{10} 4 = 2\\log_{10} 2 \\approx 0.6020"),
         ("solucion", "\\log_{10} 3 \\approx 0.4771"), ("solucion", "a/b = 0.03\\ldots")])
V.ok(es_cociente and entre_2_y_3 and 100 * lo_d == 2 and 100 * hi_d == 3 and int(100 * lo_d) != primera_cifra(dec, umbrales_datos),
     "Trampa, comprobación: a/b = 1.01^100/100 con 1.01^100 entre 2 y 3 está en [0.02, 0.03): empieza por 0.02, "
     "no por la cifra 3 de la lectura errónea",
     en=("solucion", "a/b = 1.01^{100}/100"))

# Regla 1, en general: si log₁₀ y = −m + s (m entero, 0 ≤ s < 1), y·10^(m−1) = 10^(s−1) < 1 (m − 1 ceros) y
# y·10^m = 10^s ∈ [1, 10): la primera cifra no nula d cumple d ≤ 10^s < d + 1 ⇔ log d ≤ s < log(d + 1).
s_ = sp.Symbol("s_", nonnegative=True)
V.ok(sp.simplify(10**(-1 + s_) - 10**s_ / 10) == 0 and sp.solve(10**(s_ - 1) - 1, s_) == [1],
     "regla 1: y·10^(m−1) = 10^(s−1), que es < 1 exactamente cuando s < 1 (igualdad solo en s = 1)")
ok_r1 = True
for y in (cociente, c50, Q(537, 10000), Q(51, 100), Q(999, 100000), Q(1, 7), Q(31, 1000)):
    L = sp.N(lg(y), 40)
    m = -int(sp.floor(L))
    s = L + m
    dig = [d for d in range(1, 10) if sp.N(lg(d), 40) <= s < sp.N(lg(d + 1), 40)]
    ok_r1 &= m >= 1 and 0 <= s < 1 and all(cifra_tras_punto(y, j) == 0 for j in range(1, m)) \
        and dig == [cifra_tras_punto(y, m)]
# regla 1, argumento general (s simbólico): 10^t es creciente y 10^(log d) = d, luego, por monotonía,
# d ≤ 10^s < d + 1 ⇔ log d ≤ s < log(d + 1); y 10^s ∈ [1, 10) porque 0 ≤ s < 1.
t_ = sp.Symbol("t_", real=True)
V.ok(sp.simplify(sp.diff(10**t_, t_) - sp.log(10) * 10**t_) == 0 and (sp.log(10) * 10**t_).is_positive
     and all(sp.simplify(10**lg(d) - d) == 0 for d in range(1, 11)) and 10**0 == 1 and 10**1 == 10,
     "regla 1, general: 10^t es creciente y 10^(log d) = d (d = 1…10), luego para 0 ≤ s < 1: 1 ≤ 10^s < 10 y "
     "⌊10^s⌋ = d ⇔ d ≤ 10^s < d + 1 ⇔ log d ≤ s < log(d + 1)")
V.ok(ok_r1, "regla 1 en siete números 0 < y < 1: m − 1 ceros tras el punto y primera cifra no nula d con "
     "log d ≤ s < log(d + 1)")
L5 = sp.N(lg(5), 30)
V.ok(-int(sp.floor(L5)) == 0, "hipótesis 0 < y < 1 de la regla 1: con y = 5 la característica es 0 y «m − 1 ceros» "
     "no tiene sentido (m ≥ 1 solo si y < 1)")
# Regla 1, segunda frase: si log₁₀ y = L < 0 no es entero, se escribe |L| = q + f con q entero ≥ 0 y 0 < f < 1
# (f = parte decimal de |L|); entonces L = −(q + 1) + (1 − f) con 0 < 1 − f < 1, y por la unicidad de la
# descomposición L = −m + s (m entero, 0 ≤ s < 1), m = q + 1 y s = 1 − f.  f = u/(1 + u) con u > 0 recorre (0, 1).
q_ = sp.Symbol("q_", integer=True, nonnegative=True)
u_ = sp.Symbol("u_", positive=True)
f_ = u_ / (1 + u_)
L_ = -(q_ + f_)
s_f = L_ + (q_ + 1)                              # mantisa con m = q + 1
V.ok(L_.is_negative and (q_ + 1).is_integer and sp.simplify(s_f - (1 - f_)) == 0
     and sp.simplify(s_f).is_positive and sp.simplify(1 - s_f).is_positive,
     "regla 1, general: L = −(q + f) < 0 no entero (q entero ≥ 0, 0 < f < 1) se escribe −(q + 1) + (1 − f) con "
     "0 < 1 − f < 1, luego la mantisa es s = 1 − f (f = parte decimal de |L|)")


def mantisa(L):
    return L - sp.floor(L)


def decimales_abs(L):
    return abs(L) - sp.floor(abs(L))


V.ok(all(mantisa(L) == 1 - decimales_abs(L) for L in (central, Q(-3, 10), Q(-3999, 1000), Q(-201, 100), Q(-7, 3)))
     and mantisa(central) == Q(43, 100) and decimales_abs(central) == dec
     and primera_cifra(mantisa(central), umbrales_datos) == 2 == segunda and primera_cifra(dec, umbrales_datos) == 3,
     "regla 1 en casos: s = 1 − f para L = −1.57, −0.3, −3.999, −2.01 y −7/3; aquí s = 0.43 (cifra 2) y los "
     "decimales de |L| son 0.57 (cifra 3, no se leen)")
V.ok(mantisa(Q(-2)) == 0 and 1 - decimales_abs(Q(-2)) == 1,
     "contraejemplo de la hipótesis «no entero»: con L = −2 (y = 0.01) la mantisa es 0 y 1 − f daría 1")
V.ok(mantisa(Q(-3, 2)) == decimales_abs(Q(-3, 2)) == Q(1, 2) == 1 - decimales_abs(Q(-3, 2)),
     "frontera L = −1.5 (y = 0.0316…): s = 1 − f = 0.5 coincide con los decimales; por eso la regla da el método "
     "s = 1 − f y no afirma que la mantisa difiera de los decimales")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
# Los datos de la gemela salen del enunciado impreso (bloque VozExamen de practica.tex): potencias de a y b,
# argumento del primer logaritmo, tres redondeos, casillas 1 y 2 y la nota de que log es el decimal.
RUTA_PRACTICA = Path(__file__).parent / "practica.tex"
PRACTICA = RUTA_PRACTICA.read_text(encoding="utf-8") if RUTA_PRACTICA.exists() else ""
bloques_g = re.findall(r"\\begin\{VozExamen\}(.*?)\\end\{VozExamen\}", PRACTICA, re.S)
enun_g = " ".join(bloques_g[0].split()) if len(bloques_g) == 1 else ""
forma_g = re.fullmatch(
    r"Let \$a = (\d+)\^\{(\d+)\}\$ and \$b = (\d+)\^\{(\d+)\}\$\. "
    r"The largest one between \$a\$ and \$b\$ is \$\\casilla\{1\}\$, "
    r"and the second digit after decimal point of \$\\frac\{a\}\{b\}\$ is \$\\casilla\{2\}\$\. "
    r"Given \$\\log\((\d+\.\d+)\) = (0\.\d{4})\$, \$\\log 2 = (0\.\d{4})\$, \$\\log 3 = (0\.\d{4})\$, "
    r"where \$\\log\$ denotes the common logarithm \(base \$10\$\)\.", enun_g)
forma_ok = V.ok(forma_g is not None,
                "gemela: el enunciado impreso de practica.tex tiene la forma esperada: a = p^q, b = r^s, casillas ① "
                "(el mayor) y ② (segunda cifra tras el punto de a/b), datos log(x), log 2 y log 3 a cuatro decimales "
                "y log decimal")
if not forma_ok:
    V.fin()                                          # sin datos que leer, el resto de la sección no tiene sentido
(pa_g, qa_g, pb_g, qb_g, x_g, d_x_g, d2_g, d3_g) = forma_g.groups()
N_G = int(pb_g)                                      # n: b = n^(n+1)
A2, B2 = int(pa_g)**int(qa_g), int(pb_g)**int(qb_g)
esqueleto_ok = V.ok(int(pa_g) == N_G + 1 and int(qa_g) == N_G and int(qb_g) == N_G + 1 and N_G >= 3,
                    f"gemela: el enunciado impreso tiene el esqueleto (n + 1)^n frente a n^(n+1) con n ≥ 3 "
                    f"(aquí n = {N_G})")
if not esqueleto_ok:
    V.fin()
D102, D2g, D3g = Q(d_x_g), Q(d2_g), Q(d3_g)
l102 = lg(Q(x_g))
datos_g_ok = V.ok(abs(sp.N(l102 - D102, 30)) <= ERR and round(float(sp.N(l102, 20)), 4) == float(D102),
                  f"gemela: el dato log {x_g} = {d_x_g} es log₁₀ {x_g} redondeado a cuatro decimales")
datos_g_ok &= V.ok(all(abs(sp.N(lg(k) - d, 30)) <= ERR and round(float(sp.N(lg(k), 20)), 4) == float(d)
                       for k, d in ((2, D2g), (3, D3g))) and D2g == D2 and D3g == D3,
                   f"gemela: los datos log 2 = {d2_g} y log 3 = {d3_g} del enunciado impreso son log₁₀ 2 y log₁₀ 3 "
                   f"redondeados a cuatro decimales, los mismos del problema")
if not datos_g_ok:
    V.fin()
umbrales_g = {1: 0, 2: D2g, 3: D3g, 4: 2 * D2g, 5: 1 - D2g, 6: D2g + D3g, 8: 3 * D2g, 9: 2 * D3g, 10: 1}
umbrales_g[7] = (4 * D2g + D3g) / 2
cg = Q(A2, B2)
V.ok(cg == Q(N_G + 1, N_G)**N_G / N_G and B2 == N_G * N_G**N_G and Q(N_G + 1, N_G) == Q(x_g),
     f"gemela: a/b = {pa_g}^{qa_g}/{pb_g}^{qb_g} = (1/{N_G})({pa_g}/{pb_g})^{N_G} = {x_g}^{N_G}/{N_G}",
     en=("respuestas", f"\\dfrac{{a}}{{b}} = \\dfrac{{{pa_g}^{{{qa_g}}}}}{{{pb_g}^{{{qb_g}}}}}"))
dato_log_n = 2 - D2g                                 # log₁₀ N_G = log₁₀(100/2) = 2 − log₁₀ 2, con el dato
V.ok(Q(100, N_G) == 2 and abs(sp.N(lg(N_G) - (2 - l2), 40)) < 1e-35 and abs(sp.N(lg(N_G) - dato_log_n, 30)) <= ERR,
     f"gemela: log₁₀ {N_G} = log₁₀(100/2) = 2 − log₁₀ 2 ≈ {num(dato_log_n)} (con el dato, a menos de {num(ERR, 5)})")
log_cg = N_G * l102 - lg(N_G)
V.ok(abs(sp.N(lg(cg) - log_cg, 50)) < 1e-40,
     f"gemela: log₁₀(a/b) = {N_G} log₁₀ {x_g} − log₁₀ {N_G} (exacto)")
central_g = N_G * D102 - dato_log_n
mayor_g = "b" if cg < 1 else "a"
V.ok(central_g == Q(-1269, 1000) and sp.N(log_cg) < 0 and cg < 1 and A2 < B2 and mayor_g == "b",
     f"gemela: {N_G}·{d_x_g} − {num(dato_log_n)} = {num(central_g, 3)} < 0: a/b < 1 y el mayor es {mayor_g}",
     en=("respuestas", f"el mayor es ${mayor_g}$"))
rg = log_cg + 2
V.confirmar("respuestas", "r", rg)
rg_central = central_g + 2
d_g = primera_cifra(rg_central, umbrales_g)
segunda_g = cifra_tras_punto(cg, 2)
SEGUNDA_G = 5                                        # cifra que imprime respuestas.tex
cg_lo, cg_hi = Q(SEGUNDA_G, 100), Q(SEGUNDA_G + 1, 100)
V.ok(rg_central == Q(731, 1000) and 1 - D2g < rg_central < D2g + D3g and d_g == SEGUNDA_G == segunda_g
     and cg_lo < cg < cg_hi and cifra_tras_punto(cg, 1) == 0,
     f"gemela: mantisa {num(rg_central, 3)} entre log {SEGUNDA_G} ≈ {num(1 - D2g)} y log {SEGUNDA_G + 1} ≈ "
     f"{num(D2g + D3g)}: {num(cg_lo, 2)} < a/b < {num(cg_hi, 2)} y la segunda cifra es {segunda_g} "
     f"(confirmado en aritmética exacta)",
     en=[("respuestas", f"la segunda cifra es ${segunda_g}$"), ("respuestas", "umbrales con los datos")])
# Certificación del redondeo de la gemela
rg_lo = N_G * (D102 - ERR) - (2 - (D2g - ERR)) + 2
rg_hi = N_G * (D102 + ERR) - (2 - (D2g + ERR)) + 2
cota_r_lo, cota_r_hi, holgura_g = Q(7284, 10000), Q(7337, 10000), Q(29, 1000)
V.ok(cota_r_lo < rg_lo <= rg < rg_hi < cota_r_hi
     and N_G * ERR == Q(25, 10000)
     and cota_r_lo - (1 - (D2g - ERR)) > holgura_g and (D2g - ERR + D3g - ERR) - cota_r_hi > holgura_g,
     f"gemela: con errores ≤ {num(N_G * ERR)} ({N_G}·{num(ERR, 5)}) y ≤ {num(ERR, 5)}, {num(cota_r_lo)} < r < "
     f"{num(cota_r_hi)}, a más de {num(holgura_g, 3)} de log {SEGUNDA_G} y de log {SEGUNDA_G + 1}",
     en=("respuestas", "Redondeo:"))
V.ok(sp.N(1 - l2) < float(cota_r_lo) and sp.N(l2 + l3) > float(cota_r_hi),
     f"gemela: los umbrales exactos log {SEGUNDA_G} y log {SEGUNDA_G + 1} quedan fuera del intervalo de r "
     f"({num(cota_r_lo)}, {num(cota_r_hi)})")
dec_g = central_g - sp.floor(central_g)
dec_abs_g = -central_g - 1                           # parte decimal de |central_g|, pues −2 < central_g < −1
cifra_err_g = primera_cifra(dec_abs_g, umbrales_g)   # cifra que daría la lectura errónea
V.ok(-2 < central_g < -1 and dec_abs_g == Q(269, 1000) and dec_abs_g < D2g and cifra_err_g == 1 != segunda_g
     and dec_g == Q(731, 1000),
     f"gemela, «Si se obtuvo {cifra_err_g}»: la parte decimal de {num(central_g, 3)} es {num(dec_abs_g, 3)} < log 2 y "
     f"daría {cifra_err_g}; la mantisa es {num(central_g, 3)} + 2 = {num(dec_g, 3)}",
     en=("respuestas", f"{num(dec_abs_g, 3)} < \\log_{{10}} 2"))
n_g = next((m_ for m_ in range(1, 1000) if A2 == (m_ + 1)**m_ and B2 == m_**(m_ + 1)), None)
V.ok(n_g is not None and n_g == N_G and n_g >= 3 and mayor_g == "b" and (mayor_g, segunda_g) != (mayor, segunda),
     f"gemela: n = {n_g} ≥ 3 (el mayor es {mayor_g}, como dice la Generalización) y respuesta distinta de la del "
     f"problema")
V.clave_ajena([mayor_g, segunda_g])

V.fin()
