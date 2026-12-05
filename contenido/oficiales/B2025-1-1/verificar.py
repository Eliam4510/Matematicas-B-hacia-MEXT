"""Verificación de MEXT 2025 · Sección 1 · Pregunta 1 (B2025-1-1).

Uso:  python contenido/oficiales/B2025-1-1/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)
probs = {r["id"]: r for r in __import__("comun").leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}

# =============================================================================================
# 1. Solución del oficial (solucion.tex)
# =============================================================================================
v_frac = sp.Rational(7, 8)
v_root = sp.root(10, 4) / 2
v_sin = sp.sin(sp.pi / 3)
v_log = sp.log(4 * sp.sqrt(2), 8)

V.igual(v_log, sp.Rational(5, 6), "log_8(4√2) = 5/6")
V.ok(sp.simplify(sp.log(sp.Integer(2)**sp.Rational(5, 2), 2**3) - sp.Rational(5, 2) / 3) == 0,
     "log_{2^3} 2^{5/2} = (5/2)/3: regla log_{a^m} b^n = (n/m) log_a b, la de LOG.BASE")
V.igual(v_sin, sp.sqrt(3) / 2, "sin(π/3) = √3/2")
V.ok(v_log > 0 and v_sin > 0 and v_frac > 0 and v_root > 0,
     "los cuatro valores son positivos",
     en=("solucion", "elevar a $n \\ge 1$ conserva el orden"))
V.ok(v_log < v_sin < v_frac < v_root,
     "orden exacto: log_8(4√2) < sin(π/3) < 7/8 < ⁴√10/2")
V.ok(7**4 == 49**2 == 2401 < 2560 == 10 * 4**4,
     "desempate: 7^4 = 49^2 = 2401 < 2560 = 10·4^4")
V.ok(abs(float(sp.N(v_log)) - 0.833) < 0.0005
     and abs(float(sp.N(v_sin)) - 0.866) < 0.0005
     and float(v_frac) == 0.875
     and abs(float(sp.N(v_root)) - 0.889) < 0.0005,
     "estrategia, discusión y trampa: 0.833 < 0.866 < 0.875 < 0.889")
# Estrategia: los decimales orientan la cadena; tres comparaciones exactas la demuestran
V.ok(sp.Rational(5, 6) < v_sin < v_frac < v_root and 25 < 27 and 48 < 49 and 2401 < 2560,
     "estrategia: la cadena 5/6 < √3/2 < 7/8 sugerida por los decimales se demuestra con 25 < 27, 48 < 49 y 2401 < 2560")
V.ok(float(V.fila["puntos"]) == 5 + 5, "nota de la respuesta: 5 + 5 = 10 puntos")
V.ok(r"\log_{8}" in probs["B2025-1-1"]["respuesta_oficial"] and r"\sqrt[4]{10}" in probs["B2025-1-1"]["respuesta_oficial"],
     "nota de la respuesta: la clave oficial da las expresiones originales")

# Clave oficial: expresiones exactas originales
V.clave([r"\log_{8}\left(4\sqrt{2}\right)", r"\dfrac{\sqrt[4]{10}}{2}"])

# =============================================================================================
# 2. Discusión y Trampa (solucion.tex)
# =============================================================================================
V.ok(sp.simplify((6 * v_log)**2) == 25 and sp.simplify((6 * v_sin)**2) == 27
     and sp.simplify((8 * v_sin)**2) == 48 and (8 * v_frac)**2 == 49
     and (8 * v_frac)**4 == 2401 and sp.simplify((8 * v_root)**4) == 2560,
     "método directo por escalado: 25 < 27, 48 < 49, 2401 < 2560")
V.ok(v_frac**4 == sp.Rational(2401, 4096) < sp.Rational(2560, 4096) == v_root**4,
     "(7/8)^4 = 2401/4096 < 2560/4096 = (⁴√10/2)^4")

# «Dónde reaparece»: citas contrastadas con las claves oficiales
x12 = sp.Integer(12)
V.ok(sp.simplify(sp.log(6, 3) - sp.log(x12, 9) - sp.Rational(1, 2)) == 0
     and sp.simplify(sp.log(x12, 9) - sp.log(x12, 3) / 2) == 0
     and "log_{9}" in probs["B2016-1-1"]["enunciado"] and probs["B2016-1-1"]["clave"].strip() == "12",
     "cita B2016-1-1: log_9 x = ½ log_3 x (base potencia de 3) y x = 12 cumple la ecuación (clave oficial)")
V.ok(sp.simplify(sp.Integer(81)**sp.Rational(5, 8) - 9 * sp.sqrt(3)) == 0 and 81 == 3**4
     and "log_{81}" in probs["B2023-1-1"]["enunciado"]
     and probs["B2023-1-1"]["clave"].replace(" ", "") == r"9\sqrt{3}",
     "cita B2023-1-1: 81 = 3^4 y X = 81^{5/8} = 3^{5/2} = 9√3 (clave oficial)")
V.ok(sp.simplify(sp.prod([sp.log(k + 1, k) for k in range(2, 8)]) - sp.log(8, 2)) == 0
     and 2**10 < 2020 < 2**11 and probs["B2020-1-1"]["clave"].strip() == "10",
     "cita B2020-1-1: el producto telescópico es log_2 2020 y 2^10 < 2020 < 2^11 lo sitúa entre 10 y 11 (clave oficial 10)")

# Trampa: estimación decimal truncada de ⁴√10
V.ok(abs(float(sp.sqrt(10)) - 3.16) < 0.005 and sp.Rational(17, 10)**2 == sp.Rational(289, 100)
     and abs(float(sp.root(10, 4)) - 1.778) < 0.0005 and sp.Rational(17, 20) < v_frac < v_root,
     "trampa: √10 ≈ 3.16, pero 1.7² = 2.89; ⁴√10 ≈ 1.778 y 1.7/2 = 0.85 < 0.875 < ⁴√10/2")
V.ok(0.035 < float(v_root) - 0.85 < 0.04 and abs(float(v_root - v_frac) - 0.014) < 0.0005,
     "trampa: el truncamiento resta casi 0.04 (0.889 − 0.85) y la diferencia real con 7/8 es 0.014")

# =============================================================================================
# 3. Prácticas (practica.tex y respuestas.tex)
# =============================================================================================
# Gemela: 8/11, ⁴√5/2, cos(π/4), log_9(3√3)
g_cos = sp.cos(sp.pi / 4)
g_frac = sp.Rational(8, 11)
g_root = sp.root(5, 4) / 2
g_log = sp.log(3 * sp.sqrt(3), 9)
V.igual(g_log, sp.Rational(3, 4), "gemela: log_9(3√3) = 3/4")
V.igual(g_cos, sp.sqrt(2) / 2, "gemela: cos(π/4) = √2/2")
V.ok(g_cos < g_frac < g_root < g_log
     and g_cos != v_log and g_log != v_root,
     "gemela: cos(π/4) < 8/11 < ⁴√5/2 < log_9(3√3), distinta de la clave oficial")
V.ok(sp.root(4, 4) == sp.sqrt(2) and g_cos < g_root
     and all(g_cos < w for w in (g_frac, g_root, g_log)) and all(g_log > w for w in (g_cos, g_frac, g_root))
     and g_frac < g_log and g_root < g_log and g_cos < g_frac,
     "gemela: √2/2 = ⁴√4/2 < ⁴√5/2; con √2/2 < 8/11 < 3/4 y ⁴√5/2 < 3/4, cos(π/4) es el menor y log_9(3√3) el mayor",
     en=[("respuestas", "igualar índices"), ("respuestas", "menor y mayor, sin el orden completo")])
V.ok(8**4 == 4096 and 11**4 == 14641 and 4096 * 16 == 65536 < 73205 == 5 * 14641 and g_frac**4 == sp.Rational(4096, 14641)
     and g_frac**4 < g_root**4 == sp.Rational(5, 16),
     "gemela: 4096·16 = 65536 < 73205 = 5·14641, luego (8/11)^4 < 5/16 y 8/11 < ⁴√5/2",
     en=("respuestas", "El orden completo no se pide"))
# La gemela conserva la propiedad de los números del oficial: cuatro valores de tipos distintos (fracción, raíz cuarta sobre 2,
# razón trigonométrica notable, logaritmo de una potencia fraccionaria) separados por menos de 0.03 entre vecinos, de modo que
# hay que elevar a potencias y los decimales solo orientan (el oficial: huecos 0.033, 0.009 y 0.014)
g_orden = sorted([g_cos, g_frac, g_root, g_log], key=lambda v_: float(sp.N(v_, 30)))
g_huecos = [float(g_orden[i_ + 1] - g_orden[i_]) for i_ in range(3)]
o_orden = sorted([v_frac, v_root, v_sin, v_log], key=lambda v_: float(sp.N(v_, 30)))
o_huecos = [float(o_orden[i_ + 1] - o_orden[i_]) for i_ in range(3)]
V.ok(all(h_ < 0.03 for h_ in g_huecos) and max(g_huecos) < 0.021 and abs(g_huecos[2] - 0.0023) < 0.0005
     and g_orden == [g_cos, g_frac, g_root, g_log] and float(g_log) - float(g_cos) < 0.05
     and abs(max(o_huecos) - 0.0327) < 0.0005 and float(v_root) - float(v_log) < 0.06,
     "gemela: conserva la propiedad del oficial: los cuatro valores (fracción 8/11, ⁴√5/2, cos(π/4), log_9(3√3)) quedan en [0.707, 0.75] "
     "y los vecinos distan 0.020, 0.020 y 0.002, todos por debajo de 0.03 (el oficial: 0.033, 0.009, 0.014)")
V.ok(sp.Rational(5, 2) > sp.Rational(81, 256) and 2**4 == 16
     and sp.simplify(g_root**4) == sp.Rational(80, 256) < sp.Rational(81, 256) == sp.simplify(g_log**4),
     "gemela «Si se obtuvo»: olvidar 2^4 = 16 da 5/2 > 81/256, mientras (⁴√5/2)^4 = 80/256 < 81/256 = (3/4)^4")

# Variación: log_2 3 < log_3 6 < 5/3 < √3, con el racional intercalado 8/5
va, vb, vc, vd = sp.log(3, 2), sp.log(6, 3), sp.Rational(5, 3), sp.sqrt(3)
V.ok(va < vb < vc < vd, "variación: log_2 3 < log_3 6 < 5/3 < √3")
V.ok(3**5 == 243 < 256 == 2**8 and va < sp.Rational(8, 5),
     "variación: 3^5 = 243 < 256 = 2^8 ⇒ log_2 3 < 8/5",
     en=("respuestas", "$3^5 = 243 < 256 = 2^8"))
V.ok(2**5 == 32 > 27 == 3**3 and sp.log(2, 3) > sp.Rational(3, 5),
     "variación: 2^5 = 32 > 27 = 3^3 ⇒ log_3 2 > 3/5",
     en=("respuestas", "$2^5 = 32 > 27 = 3^3"))
V.ok(sp.simplify(vb - 1 - sp.log(2, 3)) == 0 and vb > 1 + sp.Rational(3, 5) == sp.Rational(8, 5),
     "variación: log_3 6 = 1 + log_3 2 > 1 + 3/5 = 8/5",
     en=("respuestas", "$\\log_3 6 = \\log_3 3 + \\log_3 2$"))
V.ok(va < sp.Rational(8, 5) < vb, "variación: log_2 3 < 8/5 < log_3 6",
     en=("respuestas", "racional intercalado"))
V.ok(3 > 2 and va < vb,
     "variación «Si se obtuvo»: aunque la base 3 supera a 2, el argumento pasa de 3 a 6 y log_3 6 > log_2 3")
V.ok(abs(float(sp.N(va)) - 1.58) < 0.005 and abs(float(sp.N(vb)) - 1.63) < 0.005
     and abs(float(sp.N(vc)) - 1.67) < 0.005 and abs(float(sp.N(vd)) - 1.73) < 0.005,
     "variación comprobación: 1.58 < 1.63 < 1.67 < 1.73",
     en=("respuestas", "1.58 < 1.63 < 1.67 < 1.73"))

# Transferencia: 7^12 < 2^36 < 5^16 < 3^24, con el exponente común 4
V.ok(sp.igcd(36, 24, 16, 12) == 4 and 2**36 == 512**4 and 3**24 == 729**4
     and 5**16 == 625**4 and 7**12 == 343**4,
     "transferencia: mcd(36, 24, 16, 12) = 4; 2^36 = 512^4, 3^24 = 729^4, 5^16 = 625^4, 7^12 = 343^4",
     en=[("respuestas", "exponente común $4$"), ("respuestas", "$5^{16} = (5^4)^4 = 625^4$")])
V.ok(343 < 512 < 625 < 729 and 7**12 < 2**36 < 5**16 < 3**24,
     "transferencia: 343 < 512 < 625 < 729, luego 7^12 < 2^36 < 5^16 < 3^24",
     en=("respuestas", "función $t \\mapsto t^4$ creciente en $t > 0$"))
V.ok(2**36 == 8**12 > 7**12 and 5**16 == 25**8 < 27**8 == 3**24,
     "transferencia: comprobación por pares con exponentes comunes 12 y 8",
     en=("respuestas", "Comprobación por pares"))
V.ok(5**4 == 625 > 512 == 2**9, "transferencia «Si se obtuvo»: 5^4 = 625 > 512 = 2^9")

# =============================================================================================
# 4. Prácticas adicionales: combinada (d) e inversa (e)
# =============================================================================================
# --- Combinada (d): ALG.RACI + LOG.COMPAR. Ordenar 6/(√7−1), 11/3, 2·⁴√11 y 7/(2√2−1)
c_a = 6 / (sp.sqrt(7) - 1)
c_b = sp.Rational(11, 3)
c_c = 2 * sp.root(11, 4)
c_d = 7 / (2 * sp.sqrt(2) - 1)
V.ok(sp.simplify(c_a - (1 + sp.sqrt(7))) == 0 and sp.expand((sp.sqrt(7) - 1) * (sp.sqrt(7) + 1)) == 6
     and sp.simplify(sp.radsimp(c_a) - (1 + sp.sqrt(7))) == 0,
     "combinada: 6/(√7 − 1) = 6(√7 + 1)/6 = 1 + √7 (el conjugado da 7 − 1 = 6)",
     en=[("respuestas:combinada", r"\Ini{\dfrac{6}{\sqrt{7} - 1}}"),
         ("respuestas:combinada", r"\Sig{= \dfrac{6\left(\sqrt{7} + 1\right)}{6}")])
V.ok(sp.simplify(c_d - (1 + 2 * sp.sqrt(2))) == 0 and sp.expand((2 * sp.sqrt(2) - 1) * (2 * sp.sqrt(2) + 1)) == 7
     and (2 * sp.sqrt(2))**2 == 8 and sp.simplify(sp.radsimp(c_d) - (1 + 2 * sp.sqrt(2))) == 0,
     "combinada: 7/(2√2 − 1) = 7(2√2 + 1)/(8 − 1) = 1 + 2√2",
     en=[("respuestas:combinada", r"\Ini{\dfrac{7}{2\sqrt{2} - 1}}"),
         ("respuestas:combinada", r"\Sig{= \dfrac{7\left(2\sqrt{2} + 1\right)}{7}")])
V.ok(abs(float(1 + sp.sqrt(7)) - 3.646) < 0.0005 and abs(float(c_b) - 3.667) < 0.0005
     and abs(float(c_c) - 3.642) < 0.0005 and abs(float(1 + 2 * sp.sqrt(2)) - 3.828) < 0.0005
     and float(1 + sp.sqrt(7)) - float(c_c) < 0.004 and float(c_b) - float(1 + sp.sqrt(7)) < 0.025,
     "combinada: 1 + √7 ≈ 3.646, 11/3 ≈ 3.667, 2⁴√11 ≈ 3.642 y 1 + 2√2 ≈ 3.828 (los tres primeros a menos de 0.025)",
     en=("respuestas:combinada", "Los cuatro valores son"))
V.ok(sp.Rational(8, 3)**2 == sp.Rational(64, 9) and sp.Rational(63, 9) == 7 and sp.Rational(72, 9) == 8 and 7 < sp.Rational(64, 9) < 8
     and sp.Rational(11, 3) == 1 + sp.Rational(8, 3),
     "combinada: 11/3 = 1 + 8/3; (8/3)² = 64/9 y 7 = 63/9 < 64/9 < 72/9 = 8",
     en=("respuestas:combinada", r"Con $\dfrac{11}{3} = 1 + \dfrac{8}{3}$"))
V.ok(sp.sqrt(7) < sp.Rational(8, 3) < sp.sqrt(8) == 2 * sp.sqrt(2) and 1 + sp.sqrt(7) < c_b < 1 + 2 * sp.sqrt(2),
     "combinada: √7 < 8/3 < √8 = 2√2, de donde 1 + √7 < 11/3 < 1 + 2√2",
     en=("respuestas:combinada", r"Luego $\sqrt{7} < \dfrac{8}{3}"))
V.ok(sp.simplify(c_c**4 - 176) == 0 and 2**4 * 11 == 176 and sp.simplify(sp.root(11, 4)**4 - 11) == 0,
     "combinada: (2⁴√11)^4 = 2^4 · 11 = 176",
     en=("respuestas:combinada", "Cuartas potencias"))
V.ok(sp.expand((1 + sp.sqrt(7))**2 - (8 + 2 * sp.sqrt(7))) == 0 and sp.expand((8 + 2 * sp.sqrt(7))**2 - (92 + 32 * sp.sqrt(7))) == 0
     and 64 + 28 == 92 and sp.expand((1 + sp.sqrt(7))**4 - (92 + 32 * sp.sqrt(7))) == 0,
     "combinada: (1 + √7)² = 8 + 2√7 y (1 + √7)^4 = (8 + 2√7)² = 64 + 32√7 + 28 = 92 + 32√7",
     en=("respuestas:combinada", r"$\left(1 + \sqrt{7}\right)^2 = 8 + 2\sqrt{7}$"))
V.ok(92 + 32 * sp.sqrt(7) > 176 and 32 * sp.sqrt(7) > 84 and 176 - 92 == 84
     and ((1 + sp.sqrt(7))**4 > 176) == (92 + 32 * sp.sqrt(7) > 176) == (32 * sp.sqrt(7) > 84),
     "combinada: (1 + √7)^4 > 176 ⇔ 92 + 32√7 > 176 ⇔ 32√7 > 84 (restar 92)",
     en=("respuestas:combinada", r"92 + 32\sqrt{7} > 176 \iff 32\sqrt{7} > 84"))
V.ok(32 * sp.sqrt(7) > 84 and 8 * sp.sqrt(7) > 21 and 64 * 7 == 448 > 441 == 21**2 and 4 * 21 == 84 and 4 * 8 == 32,
     "combinada: 32√7 > 84 ⇔ 8√7 > 21 ⇔ 448 > 441",
     en=("respuestas:combinada", r"32\sqrt{7} > 84 \iff 8\sqrt{7} > 21"))
V.ok((1 + sp.sqrt(7))**4 > c_c**4 and c_c < 1 + sp.sqrt(7) and float((1 + sp.sqrt(7))**4) - 176 < 1,
     "combinada: (1 + √7)^4 ≈ 176.66 > 176 = (2⁴√11)^4, luego 2⁴√11 < 1 + √7",
     en=("respuestas:combinada", "Por tanto, $\\left(1 + \\sqrt{7}\\right)^4 >"))
valores_c = [c_a, c_b, c_c, c_d]
V.ok(sorted(valores_c, key=lambda v_: float(sp.N(v_, 40))) == [c_c, c_a, c_b, c_d]
     and sp.N(c_c, 40) < sp.N(c_a, 40) < sp.N(c_b, 40) < sp.N(c_d, 40),
     "combinada: orden 2⁴√11 < 6/(√7 − 1) < 11/3 < 7/(2√2 − 1) (aproximación de 40 cifras, de acuerdo con las comparaciones exactas)",
     en=("respuestas:combinada", "Orden: "))
# La combinada usa de verdad los dos sub-temas: sin racionalizar, ningún par se compara por potencias; con dos decimales no decide
V.ok(abs(float(c_a) - float(1 + sp.sqrt(7))) < 1e-12
     and sp.floor(100 * sp.N(sp.sqrt(7), 30)) / 100 == sp.Rational(264, 100) and sp.floor(100 * sp.N(sp.root(11, 4), 30)) / 100 == sp.Rational(182, 100)
     and 1 + sp.Rational(264, 100) == 2 * sp.Rational(182, 100) == sp.Rational(364, 100)
     and 0.003 < float(c_a - c_c) < 0.004,
     "combinada, «Si se obtuvo un empate»: truncados a dos decimales, 1 + 2.64 = 3.64 = 2·1.82, y la diferencia real es 0.0034",
     en=None)
V.ok(float((1 + sp.sqrt(7))**2 - 4 * sp.sqrt(11)) > 0 and float((1 + sp.sqrt(7))**2 - 4 * sp.sqrt(11)) < 0.03
     and sp.N((1 + sp.sqrt(7))**2, 20) > sp.N((2 * sp.root(11, 4))**2, 20),
     "combinada: tras racionalizar, el cuadrado no basta para comparar 1 + √7 con 2⁴√11 (8 + 2√7 y 4√11 siguen siendo irracionales y distan 0.024): hace falta la cuarta potencia")

# --- Inversa (e): ⁿ√10/2 < 7/8 y ⁴√m/2 < 7/8
def cumple_n(n_):
    return sp.Rational(7, 4)**n_ > 10


V.ok(all((sp.N(sp.root(10, n_) / 2, 60) < sp.Rational(7, 8)) == cumple_n(n_) == (n_ >= 5) for n_ in range(1, 41))
     and all((sp.root(10, n_) / 2 < sp.Rational(7, 8)) == (sp.root(10, n_) < sp.Rational(7, 4)) for n_ in (1, 2, 3, 4, 5, 6)),
     "inversa (1): ⁿ√10/2 < 7/8 ⇔ ⁿ√10 < 7/4 ⇔ 10 < (7/4)^n, y se cumple exactamente para n ≥ 5 (n = 1, …, 40)",
     en=[("respuestas:inversa", r"(1) \M{\dfrac{\sqrt[n]{10}}{2} < \dfrac{7}{8} \iff"),
         ("respuestas:inversa", r"\M{\sqrt[n]{10} < \dfrac{7}{4} \iff 10 <")])
V.ok(sp.Rational(7, 4) > 1 and all(sp.Rational(7, 4)**(n_ + 1) / sp.Rational(7, 4)**n_ == sp.Rational(7, 4) for n_ in range(1, 8))
     and all(sp.Rational(7, 4)**n_ < sp.Rational(7, 4)**(n_ + 1) for n_ in range(1, 20)),
     "inversa (1): (7/4)^n crece con n (cada paso multiplica por 7/4 > 1)",
     en=("respuestas:inversa", "crece con $n$"))
V.ok(7**4 == 49**2 == 2401 and 4**4 == 256 and sp.Rational(7, 4)**4 == sp.Rational(2401, 256) and 2401 < 2560 == 10 * 256
     and float(sp.Rational(2401, 256)) < 10 and not cumple_n(4),
     "inversa (1): n = 4: (7/4)^4 = 2401/256 y 2401 < 2560 = 10·256: no cumple",
     en=("respuestas:inversa", r"$n = 4$: $\left(\dfrac{7}{4}\right)^4"))
V.ok(7**5 == 7 * 2401 == 16807 and 4**5 == 1024 and sp.Rational(7, 4)**5 == sp.Rational(16807, 1024) and 16807 > 10240 == 10 * 1024
     and cumple_n(5),
     "inversa (1): n = 5: (7/4)^5 = 16807/1024 y 16807 > 10240 = 10·1024: cumple",
     en=("respuestas:inversa", r"$n = 5$: $\left(\dfrac{7}{4}\right)^5"))
V.ok(all(sp.Rational(7, 4)**n_ <= sp.Rational(7, 4)**4 < 10 for n_ in range(1, 5))
     and all(sp.Rational(7, 4)**n_ >= sp.Rational(7, 4)**5 > 10 for n_ in range(5, 30))
     and [n_ for n_ in range(1, 60) if cumple_n(n_)] == list(range(5, 60)),
     "inversa (1): para n ≤ 4, (7/4)^n ≤ (7/4)^4 < 10; para n ≥ 5, (7/4)^n ≥ (7/4)^5 > 10: la solución es exactamente n ≥ 5",
     en=("respuestas:inversa", r"Para $n \le 4$"))
V.ok(sp.simplify((sp.root(sp.Symbol("m", positive=True), 4) / 2)**4 - sp.Symbol("m", positive=True) / 16) == 0
     and sp.Rational(7, 8)**4 == sp.Rational(2401, 4096) and 7**4 == 2401 and 8**4 == 4096,
     "inversa (2): (⁴√m/2)^4 = m/16 y (7/8)^4 = 2401/4096; ⁴√m/2 < 7/8 ⇔ m/16 < 2401/4096",
     en=("respuestas:inversa", r"(2) Con $n = 4$"))
V.ok(sp.Rational(16 * 2401, 4096) == sp.Rational(2401, 256) and 4096 == 16 * 256,
     "inversa (2): m < 16·2401/4096 = 2401/256",
     en=("respuestas:inversa", r"\M{m < \dfrac{16 \cdot 2401}{4096}"))
V.ok(9 * 256 == 2304 < 2401 < 2560 == 10 * 256 and 9 < sp.Rational(2401, 256) < 10 and abs(float(sp.Rational(2401, 256)) - 9.38) < 0.005,
     "inversa (2): 9·256 = 2304 < 2401 < 2560 = 10·256, luego 9 < 2401/256 < 10",
     en=("respuestas:inversa", "Como $9 \\cdot 256"))
V.ok([m_ for m_ in range(1, 60) if sp.root(m_, 4) / 2 < sp.Rational(7, 8)] == list(range(1, 10))
     and all((m_ * 4096 < 16 * 2401) == (m_ <= 9) for m_ in range(1, 60))
     and sp.root(10, 4) / 2 > sp.Rational(7, 8) and sp.root(9, 4) / 2 < sp.Rational(7, 8),
     "inversa (2): los enteros m ≥ 1 con ⁴√m/2 < 7/8 son exactamente 1, …, 9 (m = 10 no cumple); comprobado hasta m = 59",
     en=("respuestas:inversa", r"Los enteros $m \ge 1$ con"))
V.ok(sp.Rational(7, 4)**4 == sp.Rational(2401, 256) and abs(float(sp.Rational(2401, 256)) - 9.38) < 0.005
     and abs(float(sp.root(10, 4) / 2) - 0.889) < 0.0005 and float(sp.root(10, 4) / 2) > 0.875 and not cumple_n(4),
     "inversa, «Si se obtuvo n ≥ 4»: (7/4)^4 ≈ 9.38 no llega a 10; con n = 4 la desigualdad es la contraria, ⁴√10/2 ≈ 0.889 > 0.875")
V.ok(all(float(sp.Rational(7, 4)**n_) < 10 for n_ in range(1, 5)) and float(sp.Rational(7, 4)**5) > 10
     and float(sp.Rational(7, 4)**4) < 10 < float(sp.Rational(7, 4)**5) and 1 <= 9 < 10
     and 9 * 256 < 2401,
     "inversa: unicidad: la solución de (1) es la semirrecta n ≥ 5 y la de (2) es 1 ≤ m ≤ 9 (el tope 2401/256 no es entero)",
     en=None)

# Ninguna respuesta nueva coincide con la clave de un oficial (comparación con datos/problemas.csv)
claves_of = {fila_["id"]: [t_.strip() for t_ in fila_["clave"].split("|")] for fila_ in probs.values()}
mis = {"combinada": [r"2\sqrt[4]{11}", r"\frac{6}{\sqrt{7}-1}", r"\frac{11}{3}", r"\frac{7}{2\sqrt{2}-1}"], "inversa": ["n\\ge5", "1\\lem\\le9"]}
V.ok(len(claves_of) == 125 and all(not (set(tk) == set(m_) or (len(tk) == 1 and tk[0] in m_))
                                   for tk in claves_of.values() for m_ in mis.values())
     and all(str(valor_) not in {t_ for tk in claves_of.values() for t_ in tk} for valor_ in ("n ≥ 5",))
     and claves_of["B2025-1-1"] == [r"\log_{8}\left(4\sqrt{2}\right)", r"\dfrac{\sqrt[4]{10}}{2}"],
     "prácticas nuevas: ninguna respuesta (el orden de la combinada, n ≥ 5 y 1 ≤ m ≤ 9) coincide con la clave de alguno de los 125 oficiales")

V.fin()
