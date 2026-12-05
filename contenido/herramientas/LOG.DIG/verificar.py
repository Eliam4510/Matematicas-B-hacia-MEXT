"""Verificación de la Herramienta «Número de cifras y primera cifra» (LOG.DIG).

Comprueba las dos equivalencias del Resultado (número de cifras y primera cifra) sobre casos
borde exactos (potencias de 10 y múltiplos d·10^(k-1)) y familias de potencias 2^n, 3^n, 7^n;
cubre cada renglón de la demostración; verifica la extensión a potencias negativas a^(-n), la
cita a B2019-1-6 contra su clave y el ejemplo de sensibilidad de redondeo 2^53 en «Cuándo no sirve».
Comprobaciones adicionales: extensión a reales x > 0 (Resultado y Demostración), tabla de umbrales log d con
la cota de log 7, mantisa de un logaritmo negativo (x = 0.05), idea en otra base (B2020-1-1) y
propagación del error del dato en el ejemplo 2^53. La regla de decisión de «Cuándo no sirve»
(distancia al entero > primer margen; a cada umbral > suma de ambos márgenes; umbral 7 con su intervalo)
se comprueba en las cuatro esquinas del error de los datos.

Uso:  python contenido/herramientas/LOG.DIG/verificar.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)


def cero(expr):
    return abs(sp.N(expr, 50)) < sp.Float("1e-35")


def mantisa(val_expr):
    return val_expr - sp.floor(val_expr)


# =============================================================================================
# 1. Número de cifras: 10^(k-1) <= N < 10^k  <=>  k - 1 <= log_10 N < k  =>  k = floor(log_10 N) + 1
# =============================================================================================
casos_cifras = []
for k in range(1, 8):
    casos_cifras.extend([10**(k - 1), 10**(k - 1) + 1, 5 * 10**(k - 1), 10**k - 1])
for base in (2, 3, 7):
    for exp in range(1, 35):
        casos_cifras.append(base**exp)

cifras_ok = True
for N_val in casos_cifras:
    k_real = len(str(N_val))
    logN = sp.log(N_val, 10)
    k_log = int(sp.floor(logN)) + 1
    if not (10**(k_real - 1) <= N_val < 10**k_real and k_real - 1 <= sp.N(logN, 50) < k_real and k_log == k_real):
        cifras_ok = False
        break

V.ok(cifras_ok and all(sp.log(sp.S(10)**m, 10) == m for m in range(-4, 8)),
     f"número de cifras: k = floor(log_10 N) + 1 en {len(casos_cifras)} enteros positivos y bordes 10^(k-1), 10^k - 1",
     en=[("herramienta", "Un entero $N \\ge 1$ tiene $k$ cifras en base $10$"),
         ("herramienta", "Como $\\log_{10}$ es estrictamente creciente"),
         ("herramienta", "Por definición de parte entera, $k - 1 = \\lfloor \\log_{10} N \\rfloor$")])

# =============================================================================================
# 2. Primera cifra: d*10^(k-1) <= N < (d+1)*10^(k-1)  <=>  log_10 d <= {log_10 N} < log_10(d+1)
# =============================================================================================
casos_primera = []
for k in range(1, 6):
    for d in range(1, 10):
        casos_primera.extend([d * 10**(k - 1), d * 10**(k - 1) + 1, (d + 1) * 10**(k - 1) - 1])
for base in (2, 3, 7):
    for exp in range(1, 45):
        casos_primera.append(base**exp)

primera_ok = True
for N_val in casos_primera:
    k_real = len(str(N_val))
    d_real = int(str(N_val)[0])
    logN = sp.log(N_val, 10)
    r = mantisa(logN)
    cond_int = d_real * 10**(k_real - 1) <= N_val < (d_real + 1) * 10**(k_real - 1)
    cond_log = sp.N(sp.log(d_real, 10), 50) <= sp.N(r, 50) < sp.N(sp.log(d_real + 1, 10), 50)
    # También verificar la igualdad intermedia log_10(d*10^(k-1)) = log_10 d + (k - 1)
    cond_eq = cero(sp.log(d_real * 10**(k_real - 1), 10) - (sp.log(d_real, 10) + (k_real - 1)))
    if not (cond_int and cond_log and cond_eq):
        primera_ok = False
        break

V.ok(primera_ok,
     f"primera cifra: log_10 d <= {{log_10 N}} < log_10(d+1) en {len(casos_primera)} casos (todos los bordes d·10^(k-1) y potencias)",
     en=[("herramienta", "La primera cifra de $N$ es $d \\in \\{1, \\dots, 9\\}$"),
         ("herramienta", "Tomando $\\log_{10}$ a los tres miembros"),
         ("herramienta", "Restando $k - 1 = \\lfloor \\log_{10} N \\rfloor$ resulta")])

# Extensión a reales x > 0: m = floor(log_10 x); 10^m <= x < 10^(m+1); primera cifra significativa d
reales = [sp.Rational(1, 20), sp.Rational(37, 100), sp.Rational(1, 1024), sp.Rational(12345, 100),
          sp.Rational(777, 1000), sp.Rational(9999, 10), sp.Rational(1, 3), sp.Rational(1, 10**4),
          sp.Rational(7, 10**6), sp.Rational(5, 2), sp.Integer(1), sp.Integer(10)]
real_ok = True
for x_val in reales:
    lx = sp.log(x_val, 10)
    m_r = int(sp.floor(sp.N(lx, 50)))
    # primera cifra significativa por la expansión decimal exacta: d = floor(x / 10^m)
    d_r = int(sp.floor(x_val / sp.Integer(10)**m_r))
    r_r = sp.N(mantisa(lx), 50)
    if not (sp.Integer(10)**m_r <= x_val < sp.Integer(10)**(m_r + 1)
            and m_r <= sp.N(lx, 50) < m_r + 1
            and 1 <= d_r <= 9
            and d_r * sp.Integer(10)**m_r <= x_val < (d_r + 1) * sp.Integer(10)**m_r
            and sp.N(sp.log(d_r, 10), 50) <= r_r < sp.N(sp.log(d_r + 1, 10), 50)):
        real_ok = False
        break
V.ok(real_ok, f"extensión a reales x > 0 (m = floor(log_10 x), 10^m <= x < 10^(m+1), primera cifra por la mantisa) en {len(reales)} casos",
     en=("herramienta", "Para un real $x > 0$ se repiten los tres últimos pasos"))

# =============================================================================================
# 3. «Cuándo sirve»: decimales pequeños a^(-n), aproximaciones y cita a B2019-1-6
# =============================================================================================
neg_ok = True
for base, exp in [(2, 10), (5, 30), (3, 15), (7, 8)]:
    x_val = sp.Rational(1, base**exp)
    lx = sp.log(x_val, 10)
    m = int(-sp.floor(lx))
    r = sp.N(mantisa(lx), 50)
    # 10^(-m) <= x < 10^(-m+1) <=> -m <= log_10 x < -m + 1
    if not (sp.Rational(1, 10**m) <= x_val < sp.Rational(1, 10**(m - 1)) and -m <= sp.N(lx, 50) < -m + 1):
        neg_ok = False
        break
    # Primer dígito no nulo de x_val: entero floor(x_val * 10^m) en {1..9}
    d_nz = int(sp.floor(x_val * 10**m))
    if not (1 <= d_nz <= 9 and sp.N(sp.log(d_nz, 10), 50) <= r < sp.N(sp.log(d_nz + 1, 10), 50)):
        neg_ok = False
        break
V.ok(neg_ok, "cuándo sirve: decimales pequeños a^(-n) dan m = -floor(log_10 x) y primer dígito no nulo con {log_10 x}")

V.ok(abs(sp.N(sp.log(2, 10), 15) - sp.Rational(3010, 10000)) < sp.Rational(1, 10000)
     and abs(sp.N(sp.log(3, 10), 15) - sp.Rational(4771, 10000)) < sp.Rational(1, 10000),
     "cuándo sirve: log_10 2 ≈ 0.3010 y log_10 3 ≈ 0.4771")

# Umbrales de la tabla con los datos redondeados (0.3010 y 0.4771) y cota de log 7
L2, L3 = sp.Rational(3010, 10000), sp.Rational(4771, 10000)
V.ok(2 * L2 == sp.Rational(6020, 10000) and 1 - L2 == sp.Rational(6990, 10000)
     and L2 + L3 == sp.Rational(7781, 10000) and 3 * L2 == sp.Rational(9030, 10000)
     and 2 * L3 == sp.Rational(9542, 10000)
     and cero(sp.log(4, 10) - 2 * sp.log(2, 10)) and cero(sp.log(5, 10) - (1 - sp.log(2, 10)))
     and cero(sp.log(6, 10) - (sp.log(2, 10) + sp.log(3, 10)))
     and cero(sp.log(8, 10) - 3 * sp.log(2, 10)) and cero(sp.log(9, 10) - 2 * sp.log(3, 10)),
     "cuándo sirve: log 4, 5, 6, 8, 9 con los datos valen 0.6020, 0.6990, 0.7781, 0.9030, 0.9542 (identidades exactas)")
l7 = sp.log(7, 10)
cota_inf = (4 * sp.log(2, 10) + sp.log(3, 10)) / 2
cota_sup = (2 - sp.log(2, 10)) / 2
inf_dato = (4 * sp.Rational(30095, 100000) + sp.Rational(47705, 100000)) / 2     # peor caso con error 0.00005
sup_dato = (2 - sp.Rational(30095, 100000)) / 2
V.ok(7**2 == 49 and 48 < 49 < 50 and 48 == 2**4 * 3 and 50 == sp.Rational(100, 2)
     and cota_inf < l7 < cota_sup
     and sp.Rational(840, 1000) < inf_dato and sup_dato < sp.Rational(850, 1000),
     "cuándo sirve: 48 < 7² < 50 da (4 log 2 + log 3)/2 < log 7 < (2 - log 2)/2 y 0.840 < log 7 < 0.850 aun con error 0.00005")

# Mantisa de un logaritmo negativo: x = 0.05
x05 = sp.Rational(1, 20)
l05 = sp.log(x05, 10)
V.ok(int(sp.floor(sp.N(l05, 50))) == -2 and abs(sp.N(l05, 20) - sp.Rational(-13010, 10000)) <= sp.Rational(5, 100000)
     and abs(sp.N(mantisa(l05), 20) - sp.Rational(6990, 10000)) <= sp.Rational(5, 100000)
     and abs(sp.N(sp.log(5, 10), 20) - sp.Rational(6990, 10000)) <= sp.Rational(5, 100000)
     and abs(sp.N(sp.log(2, 10), 20) - sp.Rational(3010, 10000)) <= sp.Rational(5, 100000)
     and sp.Rational(1, 100) <= x05 < sp.Rational(1, 10) and str(float(x05)) == "0.05"
     and int(sp.floor(x05 * 100)) == 5,
     "cuándo sirve: x = 0.05 → log x ≈ -1.3010 = -2 + 0.6990, m = 2, mantisa ≈ log 5 (cifra 5), no log 2 (cifra 2)")

# Otra base y comparación de potencias
base_ok = True
for b in (2, 3, 5, sp.Rational(3, 2)):
    for N_v in (sp.Rational(2020), sp.Integer(1), sp.Rational(1, 7), sp.Rational(10**6 + 3), sp.Rational(35, 2)):
        m_b = int(sp.floor(sp.N(sp.log(N_v, b), 60)))
        if not (sp.Integer(b)**m_b if b == int(b) else b**m_b) <= N_v < (b**(m_b + 1)):
            base_ok = False
V.ok(base_ok and 2**10 < 2020 < 2**11 and int(sp.floor(sp.N(sp.log(2020, 2), 40))) == 10
     and (2**100 < 3**64) == (100 * sp.log(2, 10) < 64 * sp.log(3, 10)),
     "cuándo sirve: floor(log_b N) = m <=> b^m <= N < b^(m+1) (b > 1) y comparar potencias es comparar logaritmos decimales")

probs = {rw["id"]: rw for rw in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}
p19 = probs["B2019-1-6"]
log6_100 = 100 * sp.log(6, 10)
k_19 = int(sp.floor(log6_100)) + 1
r_19 = sp.N(mantisa(log6_100), 50)
d_19 = next(d for d in range(1, 10) if sp.N(sp.log(d, 10), 50) <= r_19 < sp.N(sp.log(d + 1, 10), 50))
V.ok("6^{100}" in p19["enunciado"] and p19["clave"].strip() == "78 | 6" and k_19 == 78 and d_19 == 6,
     "cita B2019-1-6: 6^100 tiene 78 cifras y primera cifra 6 (coincide con clave 78 | 6)")

# =============================================================================================
# 4. «Cuándo no sirve»: sensibilidad de la primera cifra con 2^53 y propagación de cotas
# =============================================================================================
n53 = 2**53
ap_53 = sp.Rational(53 * 3010, 10000)
V.ok(n53 == 9007199254740992
     and len(str(n53)) == 16 and int(str(n53)[0]) == 9
     and ap_53 == sp.Rational(15953, 1000)
     and sp.N(sp.log(8, 10), 30) <= sp.Rational(953, 1000) < sp.N(sp.log(9, 10), 30)
     and sp.N(sp.log(9, 10), 30) <= sp.N(mantisa(sp.log(n53, 10)), 30) < 1
     and ap_53 < 15 + sp.N(sp.log(9, 10), 30),
     "sensibilidad 2^53: 53·0.3010 = 15.953 sugiere 8, pero 2^53 = 9007199254740992 empieza por 9")

# Propagación: el error del dato se multiplica por el exponente (cuatro decimales, error <= 0.00005)
lo53, hi53 = 53 * sp.Rational(30095, 100000), 53 * sp.Rational(30105, 100000)
V.ok(53 * sp.Rational(5, 100000) == sp.Rational(265, 100000)
     and lo53 == sp.Rational(1595035, 100000) and hi53 == sp.Rational(1595565, 100000)
     and sp.Rational(9503, 10000) < lo53 - 15 and hi53 - 15 < sp.Rational(9557, 10000)
     and lo53 - 15 < sp.N(sp.log(9, 10), 30) < hi53 - 15
     and sp.N(sp.log(8, 10), 30) < lo53 - 15
     and sp.N(sp.log(9, 10), 30) <= sp.N(mantisa(sp.log(n53, 10)), 30)
     and 15 < lo53 and hi53 < 16,
     "no sirve: 2^53, con error <= 53·0.00005 = 0.00265 la mantisa queda entre 0.9503 y 0.9557, que contiene log 9; log N dista de 15 y de 16")

# Error de los propios umbrales log d (también salen de los datos redondeados): cota (|p_d| + |q_d|)·0.00005,
# comprobada contra TODAS las esquinas del cuadrado de error de los datos y contra el valor real
eps_dato = sp.Rational(5, 100000)
coef = {4: (0, 2, 0), 5: (1, -1, 0), 6: (0, 1, 1), 8: (0, 3, 0), 9: (0, 0, 2)}     # d: (m, p_d, q_d)
umbral_ok = True
for d_u, (m_u, p_u, q_u) in coef.items():
    cota_u = (abs(p_u) + abs(q_u)) * eps_dato
    dato_u = m_u + p_u * L2 + q_u * L3
    esquinas = [abs((m_u + p_u * (L2 + s2 * eps_dato) + q_u * (L3 + s3 * eps_dato)) - dato_u)
                for s2 in (-1, 1) for s3 in (-1, 1)]
    umbral_ok = umbral_ok and max(esquinas) == cota_u and abs(sp.N(sp.log(d_u, 10) - dato_u, 30)) <= cota_u
V.ok(umbral_ok and sp.Rational(9503, 10000) < sp.Rational(9541, 10000) and sp.Rational(9543, 10000) < sp.Rational(9557, 10000)
     and 2 * L3 - 2 * eps_dato == sp.Rational(9541, 10000) and 2 * L3 + 2 * eps_dato == sp.Rational(9543, 10000),
     "no sirve: el error del umbral log d es <= (|p_d| + |q_d|)·0.00005 (log 4, 5, 6, 8, 9: 0.0001, 0.00005, 0.0001, 0.00015, 0.0001) y el de log 9 queda dentro de [0.9503, 0.9557]")

# Regla de decisión de «Cuándo no sirve»: si log N dista de cada entero más que el primer margen y la mantisa
# dista de cada umbral log d (d != 7) más que la suma de ambos márgenes, el signo de (mantisa - umbral) con los
# datos es el real. Se comprueba en las cuatro esquinas del cuadrado de error de los datos (la diferencia es lineal
# en el error de log 2 y log 3, así que el extremo se alcanza en una esquina) sobre una malla de (n, p, q, d).
coef_d = {1: (0, 0, 0), 2: (0, 1, 0), 3: (0, 0, 1), **coef}
signos = [(s2, s3) for s2 in (-1, 1) for s3 in (-1, 1)]
regla_ok, n_decididos, n_no_decididos = True, 0, 0
for n_r in range(1, 61):
    for p_r in range(-3, 4):
        for q_r in range(-3, 4):
            if p_r == 0 and q_r == 0:
                continue
            marg1 = n_r * (abs(p_r) + abs(q_r)) * eps_dato
            lg_dato = n_r * (p_r * L2 + q_r * L3)
            if abs(lg_dato - sp.floor(lg_dato + sp.Rational(1, 2))) <= marg1:
                continue                                    # log N demasiado cerca de un entero: la regla no decide
            mant_dato = lg_dato - sp.floor(lg_dato)
            for d_r, (m_r, p_d, q_d) in coef_d.items():
                marg2 = (abs(p_d) + abs(q_d)) * eps_dato
                umb_dato = m_r + p_d * L2 + q_d * L3
                if abs(mant_dato - umb_dato) <= marg1 + marg2:
                    n_no_decididos += 1
                    continue                                # la regla no decide
                n_decididos += 1
                for s2, s3 in signos:
                    L2r, L3r = L2 + s2 * eps_dato, L3 + s3 * eps_dato
                    lg_real = n_r * (p_r * L2r + q_r * L3r)
                    umb_real = m_r + p_d * L2r + q_d * L3r
                    if sp.floor(lg_real) != sp.floor(lg_dato) or                             (lg_real - sp.floor(lg_real) - umb_real) * (mant_dato - umb_dato) <= 0:
                        regla_ok = False
# Umbral 7: la mantisa queda fuera de 0.840 < log 7 < 0.850 ampliado con el primer margen (n = 100, p = q = 1)
marg1_100 = 100 * 2 * eps_dato
mant_100 = 100 * (L2 + L3) - 77
l7_inf, l7_sup = sp.Rational(840, 1000), sp.Rational(850, 1000)
rango7 = (mant_100 < l7_inf - marg1_100) or (mant_100 > l7_sup + marg1_100)
V.ok(regla_ok and n_decididos > 1000 and n_no_decididos > 0
     and rango7 and mant_100 < l7_inf - marg1_100 < l7_inf < l7 < l7_sup
     and (L2 + L3) * 100 - 77 + marg1_100 < sp.N(l7, 30)
     # 2^53: la mantisa 0.953 dista de log 9 (0.9542) solo 0.0012 < 0.00265 + 0.0001: la regla no decide
     and abs(ap_53 - 15 - 2 * L3) == sp.Rational(12, 10000)
     and abs(ap_53 - 15 - 2 * L3) <= 53 * eps_dato + 2 * eps_dato,
     "no sirve: la regla «dista del entero más que el primer margen y de cada umbral más que la suma de ambos» "
     f"decide bien en {n_decididos} casos (esquinas del error; d != 7), el umbral 7 se trata con 0.840 < log 7 < 0.850 "
     "ampliado con el primer margen (6^100: 0.81 < 0.840 - 0.01) y en 2^53 la regla no decide")

V.fin()
