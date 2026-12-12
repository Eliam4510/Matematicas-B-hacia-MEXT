"""Verificación de R28 · MEXT 2027 · Sección 2 (R2027-2), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado (coeficientes, segundos miembros y valores iniciales, leídos de la columna
     «enunciado» de contenido/reconstrucciones/reconstrucciones.csv) y la clave consensuada (V.clave), con la
     sucesión del inciso (3) comparada con la que genera la propia recurrencia término a término;
  2. la confirmación independiente de cada resultado declarado (V.confirmar) y las comprobaciones de los
     renglones que la máquina no resuelve sola (sucesiones con subíndice, sistemas, determinantes);
  3. la Discusión (generalización en símbolos, con un contraejemplo de cada hipótesis; linealidad; método
     general con dos recurrencias de primer orden), la Trampa, las reglas y las citas a otros problemas;
  4. la práctica gemela, con sus datos leídos de practica.tex: misma estructura, respuesta única y limpia, su
     solución y V.clave_ajena con los \\Valor impresos en respuestas.tex.

Uso:  python contenido/reconstrucciones/R2027-2/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
RAIZ = Path(__file__).resolve().parents[3]
OFICIALES = {f["id"]: f for f in comun.leer_csv(RAIZ / "datos" / "problemas.csv")}
R = sp.Rational

n = sp.Symbol("n", integer=True, positive=True)   # índice de las sucesiones
nr, r, A, B, b, c, mc = V.simbolos("n r A B b c m")   # reales, como los que lee la clave
al, be, p, q, d = V.simbolos("alpha beta p q d")


def cubre(archivo, cond, msg, *fragmentos):
    """Comprobación explícita que cubre los renglones que contienen cada fragmento."""
    return V.ok(cond, msg, en=[(archivo, f) for f in fragmentos])


def recurrencia(texto, letra):
    """(p, q, segundo miembro) de «L_{n+2} ± a L_{n+1} ± b L_{n} = s» escrito en el texto."""
    L = re.escape(letra)
    m = re.search(L + r"_\{n\+2\}\s*([+-])\s*(\d*)\s*" + L + r"_\{n\+1\}\s*([+-])\s*(\d*)\s*" + L
                  + r"_\{n\}\s*=\s*(-?\s*[0-9a-z]+)", texto)
    if not m:
        raise SystemExit(f"no se encuentra la recurrencia en {letra}")
    s1, c1, s2, c2, seg = m.groups()
    pp = sp.Integer(int(c1 or 1)) * (1 if s1 == "+" else -1)
    qq = sp.Integer(int(c2 or 1)) * (1 if s2 == "+" else -1)
    return pp, qq, sp.sympify(seg.replace(" ", ""), locals={"c": c})


def iniciales(texto):
    """Valores z_1 y z_2 que da el texto."""
    v1 = re.search(r"z_1 = (-?\d+)", texto)
    v2 = re.search(r"z_2 = (-?\d+)", texto)
    return sp.Integer(int(v1.group(1))), sp.Integer(int(v2.group(1)))


def generar(pp, qq, dd, z1, z2, N):
    """Primeros N términos de z_{n+2} = −p z_{n+1} − q z_n + d, desde z_1 y z_2 (sin fórmula)."""
    zs = [z1, z2]
    while len(zs) < N:
        zs.append(-pp * zs[-1] - qq * zs[-2] + dd)
    return zs


def lado_izq(seq, pp, qq):
    """Primer miembro Y(n+2) + p Y(n+1) + q Y(n) de una sucesión dada como función de n."""
    return seq(n + 2) + pp * seq(n + 1) + qq * seq(n)


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
EN = V.fila["enunciado"].replace(r"\(", "").replace(r"\)", "")
PX, QX, SX = recurrencia(EN, "X")
PY, QY, SY = recurrencia(EN, "Y")
PZ, QZ, D = recurrencia(EN, "z")
Z1, Z2 = iniciales(EN)
V.ok((PX, QX, SX) == (-7, 12, 0) and (PY, QY) == (PX, QX) and SY == c and (PZ, QZ) == (PX, QX)
     and D == 18 and (Z1, Z2) == (2, -4),
     "datos del enunciado: las tres ecuaciones tienen coeficientes −7 y 12; segundos miembros 0, c y 18; "
     "z₁ = 2, z₂ = −4")

# Inciso (1)
car = r**2 + PX * r + QX
V.ok(sp.expand(r**(n + 2) + PX * r**(n + 1) + QX * r**n - r**n * car) == 0,
     "(1): r^{n+2} − 7r^{n+1} + 12r^n = r^n(r² − 7r + 12) para todo n",
     en=("solucion", "{X_{n+2} - 7X_{n+1} + 12X_n}"))
raices_r = sp.solve(car, r)
V.ok(set(raices_r) == {3, 4} and sp.expand((r - 3) * (r - 4) - car) == 0,
     "(1): r² − 7r + 12 = (r − 3)(r − 4), raíces 3 y 4",
     en=[("solucion", "(r - 3)(r - 4) = 0"), ("solucion", "también $r^n \\neq 0$")])
# El orden de las casillas sale de la condición «r_2 > r_1» del enunciado: r₁ es la menor raíz
orden = re.search(r"such that\s*r_2\s*>\s*r_1", EN)
r1, r2 = min(raices_r), max(raices_r)
V.ok(orden is not None and len(set(raices_r)) == 2 and (r1, r2) == (3, 4),
     "(1): el enunciado fija r₂ > r₁ y las dos raíces son distintas, de modo que r₁ = 3 y r₂ = 4",
     en=("solucion", "Casillas \\cnum{1} y \\cnum{2}"))
# Condiciones de la nota: r = 0 y el segundo miembro constante c
nulos = [rv for rv in range(-3, 6) if all(lado_izq(lambda m: sp.Integer(rv)**m, PX, QX).subs(n, m0) == 0
                                          for m0 in range(1, 8))]
V.ok(nulos == [0, 3, 4],
     "nota: sin r ≠ 0, la sucesión nula (r = 0) también cumple la homogénea para todo n ≥ 1 (tercer valor)")
# r^n·car(r) = c constante para todo n: restando n y n + 1, r^n(1 − r)car(r) = 0
cte = sp.solve(sp.Poly(sp.expand(car * (1 - r)), r).as_expr(), r)
V.ok(sorted(cte) == [1, 3, 4] and car.subs(r, 1) == 1 + PX + QX == 6
     and all((r**n * car).subs({r: 1, n: m0}) == 6 for m0 in range(1, 6)),
     "nota: con segundo miembro constante c, r^n(r² − 7r + 12) = c para todo n admite también r = 1, con "
     "c = 1 − 7 + 12 = 6 (además de 3 y 4 con c = 0)")

# Inciso (2): c = 6b sin A, B ni n
Y = lambda m: A * r1**m + B * r2**m + b  # noqa: E731
c_val = sp.expand(lado_izq(Y, PY, QY))
V.ok(c_val == (1 + PY + QY) * b and c_val.free_symbols == {b},
     "(2): Y_{n+2} − 7Y_{n+1} + 12Y_n = 6b, sin A, B ni n (vale para cualesquiera A y B)",
     en=[("solucion", "A \\cdot 0 + B \\cdot 0 + 6b = 6b"), ("solucion", "Casilla \\cnum{3}: $c = 6b$")])
V.ok(sp.expand(lado_izq(lambda m: r1**m, PY, QY)) == 0 and sp.expand(lado_izq(lambda m: r2**m, PY, QY)) == 0,
     "(2): 3^n y 4^n (r₁ = 3 y r₂ = 4, raíces de r² − 7r + 12) anulan el primer miembro: los coeficientes de A y B "
     "son 0", en=[("solucion", "3^{n+2} - 7 \\cdot 3^{n+1}"), ("solucion", "4^{n+2} - 7 \\cdot 4^{n+1}")])

# Inciso (3)
b_val = sp.solve(sp.Eq(c_val, D), b)[0]
V.confirmar("solucion", "b", b_val)
V.ok(b_val == 3, "(3): 6b = 18 da b = 3", en=("solucion", "6b = 18, \\qquad b = 3"))
Zf = lambda m: A * r1**m + B * r2**m + b_val  # noqa: E731
V.ok(sp.expand(lado_izq(Zf, PZ, QZ)) == D,
     "(3): A·3^n + B·4^n + 3 cumple la recurrencia con segundo miembro 18 para cualesquiera A y B",
     en=("solucion", "Se busca $z_n = A \\cdot 3^n + B \\cdot 4^n + 3$"))
e1 = sp.Eq(Zf(1), Z1)
e2 = sp.Eq(Zf(2), Z2)
V.ok(sp.expand(Zf(1) - b_val) == 3 * A + 4 * B and sp.expand(Zf(2) - b_val) == 9 * A + 16 * B
     and Z1 - b_val == -1 and Z2 - b_val == -7,
     "(3): z₁ = 2 da 3A + 4B + 3 = 2, es decir 3A + 4B = −1; z₂ = −4 da 9A + 16B + 3 = −4, es decir 9A + 16B = −7",
     en=[("solucion", "3A + 4B + 3 = 2"), ("solucion", "9A + 16B + 3 = -4")])
M = sp.Matrix([[r1, r2], [r1**2, r2**2]])
V.ok(M.det() == 12 and M == sp.Matrix([[3, 4], [9, 16]]),
     "(3): el determinante del sistema es 3·16 − 4·9 = 12 ≠ 0 (solución única)",
     en=("solucion", "\\begin{vmatrix} 3 & 4 \\\\ 9 & 16 \\end{vmatrix}"))
sol = sp.solve([e1, e2], [A, B], dict=True)
V.ok(len(sol) == 1 and sol[0] == {A: 1, B: -1}, "(3): el sistema tiene la única solución A = 1, B = −1",
     en=[("solucion", "(9A + 16B) - 3(3A + 4B) = 4B"), ("solucion", "3A = -1 - 4B = 3")])
V.confirmar("solucion", "A", sol[0][A])
V.confirmar("solucion", "B", sol[0][B])
z_form = sp.expand(Zf(n).subs(sol[0]))
V.ok(z_form == 3**n - 4**n + 3, "(3): z_n = 3^n − 4^n + 3", en=("solucion", "Casilla \\cnum{4}: \\M{z_n = 3^n - 4^n + 3}"))
gen = generar(PZ, QZ, D, Z1, Z2, 25)
V.ok(all(z_form.subs(n, m0) == gen[m0 - 1] for m0 in range(1, 26)),
     "(3): la fórmula coincide con los 25 primeros términos que genera la recurrencia desde z₁ y z₂ (sin fórmula)")
V.confirmar("solucion", "z_3", gen[2])
V.ok(gen[2] == -34 and z_form.subs(n, 3) == -34 and z_form.subs(n, 1) == Z1 and z_form.subs(n, 2) == Z2,
     "(3): z₃ = 7z₂ − 12z₁ + 18 = −34 (recurrencia con n = 1) y la fórmula da 27 − 64 + 3 = −34; z₁ y z₂ coinciden",
     en=("solucion", "z_3 = 7z_2 - 12z_1 + 18"))
V.clave([r1, r2, c_val, z_form.subs(n, nr)])

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: z_{n+2} + p z_{n+1} + q z_n = d con raíces α ≠ β (p = −(α + β), q = αβ)
V.ok(sp.expand(r**(n + 2) + p * r**(n + 1) + q * r**n - r**n * (r**2 + p * r + q)) == 0,
     "generalización: r^{n+2} + p r^{n+1} + q r^n = r^n(r² + pr + q)",
     en=("solucion", "r^{n+2} + p\\,r^{n+1} + q\\,r^n = r^n(r^2 + pr + q)"))
V.ok(sp.expand((r - al) * (r - be) - (r**2 - (al + be) * r + al * be)) == 0,
     "generalización: el producto de las raíces de r² + pr + q es q; con q ≠ 0 ninguna raíz es nula",
     en=("solucion", "ninguna es nula, porque"))
kk = d / (1 + p + q)
V.ok(sp.simplify(kk + p * kk + q * kk - d) == 0,
     "generalización: con 1 + p + q ≠ 0, k = d/(1 + p + q) cumple k + pk + qk = d",
     en=("solucion", "la constante $k = d/(1 + p + q)$"))
pg, qg = -(al + be), al * be
fam = lambda m: A * al**m + B * be**m + d / (1 + pg + qg)  # noqa: E731
Mg = sp.Matrix([[al, be], [al**2, be**2]])
V.ok(sp.simplify(lado_izq(fam, pg, qg) - d) == 0 and sp.factor(Mg.det()) == sp.factor(al * be * (be - al)),
     "generalización (en símbolos): A α^n + B β^n + k cumple la recurrencia para todo A, B, y el sistema de s₁ y s₂ "
     "tiene determinante αβ(β − α), no nulo si α ≠ β y αβ = q ≠ 0",
     en=("solucion", "\\alpha\\beta(\\beta - \\alpha) \\neq 0"))
# Unicidad: el determinante αβ(β − α) se anula exactamente cuando α = β o αβ = 0; fuera de ahí A y B se
# despejan para cualesquiera s₁, s₂ (con denominador αβ(β − α)), y con α = β el sistema no tiene solución
# para datos genéricos.
w1, w2 = sp.symbols("w1 w2")
cte_det, fact_det = sp.factor_list(Mg.det())
objetivo = [al, be, be - al]
V.ok(cte_det != 0 and len(fact_det) == 3 and all(e_ == 1 for _f, e_ in fact_det)
     and all(any(sp.expand(f_ - g_) == 0 or sp.expand(f_ + g_) == 0 for f_, _e in fact_det) for g_ in objetivo),
     "generalización: el determinante αβ(β − α) solo se anula con α = β, α = 0 o β = 0 (sus factores irreducibles "
     "son α, β y β − α)")
solg = sp.solve([A * al + B * be - w1, A * al**2 + B * be**2 - w2], [A, B], dict=True)
den_g = [sp.factor(sp.denom(sp.together(solg[0][X]))) for X in (A, B)]
V.ok(len(solg) == 1
     and all(sp.div(sp.Poly(al * be * (be - al), al, be), sp.Poly(dg, al, be))[1].is_zero for dg in den_g)
     and all(sp.cancel(eq.subs(solg[0])) == 0
             for eq in (A * al + B * be - w1, A * al**2 + B * be**2 - w2)),
     "generalización: con α ≠ β y αβ ≠ 0, A y B quedan fijados por s₁ y s₂ (solución única, denominadores que "
     "dividen a αβ(β − α))")
V.ok(not sp.solve([A * 2 + B * 2 - 1, A * 4 + B * 4 - 1], [A, B], dict=True),
     "generalización: con α = β = 2 el sistema 2A + 2B = s₁, 4A + 4B = s₂ no tiene solución para s₁ = s₂ = 1")
V.ok(car.subs(r, r1) == 0 and car.subs(r, r2) == 0 and D / (1 + PZ + QZ) == b_val
     and r1 * r2 * (r2 - r1) == M.det() == 12,
     "generalización, aquí: α = 3, β = 4, k = 18/(1 − 7 + 12) = 3 y αβ(β − α) = 12, como en la Solución",
     en=("solucion", "Aquí, $\\alpha = 3$, $\\beta = 4$"))
# Contraejemplo de «raíces distintas»: z_{n+2} − 4z_{n+1} + 4z_n = 0, raíz doble 2; n·2^n es solución y no es C·2^n
pd_, qd_ = sp.Integer(-4), sp.Integer(4)
sd = lambda m: m * 2**m  # noqa: E731
Cs = sp.Symbol("C")
V.ok(pd_**2 == 4 * qd_ and sp.roots(r**2 + pd_ * r + qd_, r) == {2: 2} and sp.expand(lado_izq(sd, pd_, qd_)) == 0
     and (sd(1), sd(2)) == (2, 8) and not sp.solve([Cs * 2**1 - sd(1), Cs * 2**2 - sd(2)], Cs),
     "contraejemplo (raíz doble): p² = 4q y s_n = n·2^n cumple s_{n+2} − 4s_{n+1} + 4s_n = 0, con s₁ = 2, s₂ = 8, "
     "y ningún C·2^n da esos dos valores")
# Contraejemplo de «1 + p + q ≠ 0»: s_{n+2} − 3s_{n+1} + 2s_n = 2 no tiene solución constante
pc_, qc_, dc_ = sp.Integer(-3), sp.Integer(2), sp.Integer(2)
V.ok(1 + pc_ + qc_ == 0 and sp.expand(lado_izq(lambda m: mc, pc_, qc_)) == 0 and sp.solve(sp.Eq(lado_izq(lambda m: mc, pc_, qc_), dc_), mc) == [],
     "contraejemplo (r = 1 raíz): en s_{n+2} − 3s_{n+1} + 2s_n = 2, 1 + p + q = 0 y m − 3m + 2m = 0 ≠ 2: "
     "no hay solución constante")
# Contraejemplo de «q ≠ 0»: s_{n+2} − 2s_{n+1} = 0 con s₁ = 1, s₂ = 0 (todos los demás 0) no es B·2^n
p0_, q0_ = sp.Integer(-2), sp.Integer(0)
g0 = generar(p0_, q0_, 0, sp.Integer(1), sp.Integer(0), 8)
Bs = sp.Symbol("Bs")
V.ok(g0 == [1] + [0] * 7 and not sp.solve([Bs * 2 - g0[0], Bs * 4 - g0[1]], Bs)
     and sorted(sp.solve(r**2 + p0_ * r + q0_, r)) == [0, 2],
     "contraejemplo (q = 0): s_{n+2} − 2s_{n+1} = 0 tiene raíces 0 y 2, y la solución 1, 0, 0, … no es de la forma B·2^n")

# 2.2 La matemática detrás: linealidad y la constante como «punto fijo»
g_, h_ = sp.Function("g"), sp.Function("h")
Lin = lambda s: s(n + 2) + PZ * s(n + 1) + QZ * s(n)  # noqa: E731
comb = lambda m: A * g_(m) + B * h_(m)  # noqa: E731
V.ok(sp.expand(Lin(comb) - A * Lin(g_) - B * Lin(h_)) == 0,
     "linealidad: el primer miembro de A g_n + B h_n es A·(el de g_n) + B·(el de h_n)")
V.ok(sp.expand(lado_izq(lambda m: b_val, PZ, QZ)) == D
     and sp.expand(lado_izq(lambda m: z_form.subs(n, m) - b_val, PZ, QZ)) == 0,
     "la sucesión constante igual a 3 es solución de la completa y w_n = z_n − 3 cumple la homogénea")
V.ok(sp.Matrix([[r1, r2], [r1**2, r2**2]]).rank() == 2,
     "3^n y 4^n son independientes: sus pares (z₁, z₂) = (3, 9) y (4, 16) no son proporcionales (base de dimensión 2)")
s16 = (RAIZ / "contenido" / "oficiales" / "B2016-3" / "solucion.tex").read_text(encoding="utf-8")
V.ok("f(x) = ax + b" in OFICIALES["B2016-3"]["enunciado"] and "p=ap+b" in s16 and "f(x)-p=a(x-p)" in s16
     and OFICIALES["B2016-3"]["herramienta"] == "SUC.ITER",
     "cita B2016-3: f(x) = ax + b; su solución resta el punto fijo p = ap + b (Herramienta SUC.ITER)")

# 2.3 Método directo y método general (w_n = z_n − 3)
wseq = lambda m: z_form.subs(n, m) - 3  # noqa: E731
W1, W2 = wseq(1), wseq(2)
V.ok((W1, W2) == (Z1 - 3, Z2 - 3) == (-1, -7), "método general: w₁ = z₁ − 3 = −1, w₂ = z₂ − 3 = −7")
wf = sp.Function("w")
u_def = lambda m: wf(m + 1) - r1 * wf(m)  # noqa: E731
v_def = lambda m: wf(m + 1) - r2 * wf(m)  # noqa: E731
w_rec = {wf(n + 2): -PZ * wf(n + 1) - QZ * wf(n)}
V.ok(sp.expand(u_def(n + 1).subs(w_rec) - (r2 * wf(n + 1) - 12 * wf(n))) == 0
     and sp.expand(u_def(n + 1).subs(w_rec) - r2 * u_def(n)) == 0,
     "método general: u_{n+1} = w_{n+2} − 3w_{n+1} = 4w_{n+1} − 12w_n = 4u_n",
     en=("solucion", "u_{n+1} = 4w_{n+1} - 12w_n = 4u_n"))
V.ok(sp.expand(v_def(n + 1).subs(w_rec) - (r1 * wf(n + 1) - 12 * wf(n))) == 0
     and sp.expand(v_def(n + 1).subs(w_rec) - r1 * v_def(n)) == 0,
     "método general: v_{n+1} = w_{n+2} − 4w_{n+1} = 3w_{n+1} − 12w_n = 3v_n",
     en=("solucion", "v_{n+1} = 3w_{n+1} - 12w_n = 3v_n"))
U1, V1 = W2 - r1 * W1, W2 - r2 * W1
V.ok(U1 == -4 and V1 == -3 and sp.expand(U1 * r2**(n - 1) + 4**n) == 0 and sp.expand(V1 * r1**(n - 1) + 3**n) == 0
     and all(wseq(m + 1) - r1 * wseq(m) == -4**m and wseq(m + 1) - r2 * wseq(m) == -3**m for m in range(1, 12)),
     "método general: u₁ = −7 + 3 = −4, u_n = −4^n; v₁ = −7 + 4 = −3, v_n = −3^n (comprobado con la sucesión)",
     en=[("solucion", "u_1 = w_2 - 3w_1 = -4"), ("solucion", "v_1 = w_2 - 4w_1 = -3")])
V.ok(sp.expand(u_def(n) - v_def(n) - (r2 - r1) * wf(n)) == 0 and sp.expand(-4**n + 3**n - (z_form - 3)) == 0,
     "método general: u_n − v_n = (−3 + 4)w_n = w_n = 3^n − 4^n y z_n = 3^n − 4^n + 3",
     en=("solucion", "w_n = u_n - v_n = 3^n - 4^n"))
# Raíz doble γ (p = −2γ, q = γ²): t_n = s_{n+1} − γ s_n cumple t_{n+1} = γ t_n + d; con d = 0,
# t_n = t₁ γ^{n−1} y s_{n+1} = γ s_n + t₁ γ^{n−1}
ga, t1s = sp.symbols("gamma t1")
sf = sp.Function("s")
pdob, qdob = -2 * ga, ga**2
V.ok(sp.expand((r**2 + pdob * r + qdob) - (r - ga)**2) == 0 and sp.expand(pdob**2 - 4 * qdob) == 0,
     "método general, raíz doble: p = −2γ y q = γ² dan r² + pr + q = (r − γ)² (p² = 4q)")
s_dob = {sf(n + 2): -pdob * sf(n + 1) - qdob * sf(n) + d}
t_def = lambda m: sf(m + 1) - ga * sf(m)  # noqa: E731
V.ok(sp.expand(t_def(n + 1).subs(s_dob) - (ga * t_def(n) + d)) == 0,
     "método general con raíz doble γ: t_n = s_{n+1} − γ s_n cumple t_{n+1} = γ t_n + d (primer orden)",
     en=("solucion", "t_{n+1} = \\gamma\\,t_n + d"))
# Con d = 0 y datos concretos (γ = 2, s₁ = 1, s₂ = 5): t_n = t₁ γ^{n−1} y s_{n+1} = γ s_n + t₁ γ^{n−1}
gnum = sp.Integer(2)
sdat = generar(-2 * gnum, gnum**2, 0, sp.Integer(1), sp.Integer(5), 12)
tdat = [sdat[i + 1] - gnum * sdat[i] for i in range(11)]
V.ok(all(tdat[i] == tdat[0] * gnum**i for i in range(11))
     and all(sdat[i + 1] == gnum * sdat[i] + tdat[0] * gnum**i for i in range(11)),
     "método general con raíz doble y d = 0 (γ = 2, s₁ = 1, s₂ = 5): t_n = t₁ γ^{n−1} y s_{n+1} = γ s_n + t₁ γ^{n−1}",
     en=("solucion", "s_{n+1} = \\gamma\\,s_n + t_1\\,\\gamma^{n-1}"))
V.ok(OFICIALES["B2025-1-5"]["herramienta"] == "SUC.REC1" and "2a_k - a_{k-1}" in OFICIALES["B2025-1-5"]["enunciado"]
     and "1}{2^{k}}" in OFICIALES["B2025-1-5"]["enunciado"].replace(" ", ""),
     "cita B2025-1-5: recurrencia de primer orden 2a_k − a_{k−1} = 1/2^k, es decir, a_k = ½ a_{k−1} + (½)^{k+1}: "
     "coeficiente ½ y término en potencias de la misma razón ½, como s_{n+1} = γ s_n + t₁ γ^{n−1} (Herramienta SUC.REC1)")
V.ok(V.fila["herramienta"] == "SUC.REC1", "la Herramienta de la ficha es SUC.REC1")

# =============================================================================================
# 3. Trampa
# =============================================================================================
mal = sp.solve([3 * A + 4 * B - Z1, 9 * A + 16 * B - Z2], [A, B], dict=True)
V.ok(mal == [{A: 4, B: R(-5, 2)}], "Trampa: sin la constante, 3A + 4B = 2 y 9A + 16B = −4 dan A = 4, B = −5/2")
zmal = lambda m: 4 * 3**m - R(5, 2) * 4**m  # noqa: E731
V.ok(zmal(1) == Z1 and zmal(2) == Z2 and sp.expand(lado_izq(zmal, PZ, QZ)) == 0 and zmal(3) == 108 - 160 == -52
     and gen[2] == 7 * Z2 - 12 * Z1 + 18 == -34,
     "Trampa: la fórmula errónea reproduce z₁ y z₂, cumple la homogénea (segundo miembro 0) y da z₃ = 108 − 160 = −52 "
     "frente a 7·(−4) − 12·2 + 18 = −34")

# =============================================================================================
# 4. Lo que te llevas (reglas generales, en símbolos)
# =============================================================================================
V.ok(sp.simplify(lado_izq(lambda m: A * al**m + B * be**m, pg, qg)) == 0,
     "regla 1: A α^n + B β^n cumple la homogénea s_{n+2} + p s_{n+1} + q s_n = 0 con p = −(α + β), q = αβ")
zz = sp.Function("zz")
V.ok(sp.simplify(lado_izq(lambda m: zz(m) - kk, p, q) - (lado_izq(zz, p, q) - d)) == 0,
     "regla 2: para cualquier sucesión s_n, el primer miembro de s_n − k es el de s_n menos d (1 + p + q ≠ 0): "
     "s_n cumple la completa si y solo si s_n − k cumple la homogénea")

# =============================================================================================
# 5. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
PR = (CARPETA / "practica.tex").read_text(encoding="utf-8")
gp, gq, gs = recurrencia(PR, "X")
hp, hq, hs = recurrencia(PR, "Y")
zp, zq, gd = recurrencia(PR, "z")
g1, g2 = iniciales(PR)
V.ok(gs == 0 and hs == c and (hp, hq) == (zp, zq) == (gp, gq) and "r \\neq 0" in PR,
     "gemela: las tres ecuaciones tienen los mismos coeficientes, la primera es homogénea y el enunciado fija r ≠ 0")
carg = r**2 + gp * r + gq
rg = sorted(sp.solve(carg, r))
V.ok(len(rg) == 2 and all(x.is_integer and x != 0 for x in rg) and 1 + gp + gq != 0 and (gp, gq) != (PX, QX),
     "gemela: misma propiedad (dos raíces enteras distintas no nulas, 1 + p + q ≠ 0) con otros números")
V.ok(sp.expand(r**(n + 2) + gp * r**(n + 1) + gq * r**n - r**n * (r - rg[0]) * (r - rg[1])) == 0 and rg == [2, 3],
     "gemela: r^{n+2} − 5r^{n+1} + 6r^n = r^n(r − 2)(r − 3); r₁ = 2, r₂ = 3",
     en=[("respuestas", "{r^{n+2} - 5r^{n+1} + 6r^n}"), ("respuestas", "= r^n(r - 2)(r - 3)"),
         ("respuestas", "$r = 2$ o $r = 3$")])
Yg = lambda m: A * rg[0]**m + B * rg[1]**m + b  # noqa: E731
cg = sp.expand(lado_izq(Yg, hp, hq))
V.ok(cg == 2 * b and cg.free_symbols == {b}, "gemela: c = (1 − 5 + 6)b = 2b, sin A, B ni n",
     en=("respuestas", "A \\cdot 0 + B \\cdot 0 + (1 - 5 + 6)\\,b = 2b"))
bg = sp.solve(sp.Eq(cg, gd), b)[0]
Zg = lambda m: A * rg[0]**m + B * rg[1]**m + bg  # noqa: E731
V.ok(bg == 4 and sp.expand(lado_izq(Zg, zp, zq)) == gd,
     "gemela: 2b = 8 da b = 4 y A·2^n + B·3^n + 4 cumple la recurrencia",
     en=("respuestas", "2b = 8, \\qquad b = 4"))
V.confirmar("respuestas", "b", bg)
solg2 = sp.solve([Zg(1) - g1, Zg(2) - g2], [A, B], dict=True)
V.ok(len(solg2) == 1 and sp.Matrix([[rg[0], rg[1]], [rg[0]**2, rg[1]**2]]).det() != 0 and sp.expand(Zg(1)) == 2 * A + 3 * B + 4
     and sp.expand(Zg(2)) == 4 * A + 9 * B + 4 and (g1, g2) == (3, -1),
     "gemela: z₁ = 3 y z₂ = −1 dan 2A + 3B + 4 = 3 y 4A + 9B + 4 = −1, sistema de solución única",
     en=[("respuestas", "2A + 3B + 4 = 3"), ("respuestas", "2A + 3B = -1"),
         ("respuestas", "(4A + 9B) - 2(2A + 3B) = 3B")])
V.ok(solg2[0] == {A: 1, B: -1}, "gemela: A = 1, B = −1", en=("respuestas", "2A = -1 - 3B = 2"))
V.confirmar("respuestas", "A", solg2[0][A])
V.confirmar("respuestas", "B", solg2[0][B])
zg_form = sp.expand(Zg(n).subs(solg2[0]))
geng = generar(zp, zq, gd, g1, g2, 25)
V.ok(zg_form == 2**n - 3**n + 4 and all(zg_form.subs(n, m0) == geng[m0 - 1] for m0 in range(1, 26)),
     "gemela: z_n = 2^n − 3^n + 4 coincide con los 25 primeros términos de la recurrencia; respuesta única y limpia",
     en=("respuestas", "Casilla \\cnum{4}: \\M{z_n = 2^n - 3^n + 4}"))
V.confirmar("respuestas", "z_3", geng[2])
V.ok(geng[2] == 5 * g2 - 6 * g1 + 8 == -15 and zg_form.subs(n, 3) == -15,
     "gemela: z₃ = 5z₂ − 6z₁ + 8 = −15 (recurrencia con n = 1) y la fórmula da 8 − 27 + 4 = −15",
     en=("respuestas", "z_3 = 5z_2 - 6z_1 + 8"))
malg = sp.solve([2 * A + 3 * B - g1, 4 * A + 9 * B - g2], [A, B], dict=True)
zmalg = lambda m: malg[0][A] * 2**m + malg[0][B] * 3**m  # noqa: E731
V.ok(malg == [{A: 5, B: R(-7, 3)}] and sp.expand(zmalg(n) - (5 * 2**n - 7 * 3**(n - 1))) == 0
     and zmalg(1) == g1 and zmalg(2) == g2 and zmalg(3) == 40 - 63 == -23 != geng[2],
     "gemela, «Si se obtuvo 5·2^n − 7·3^{n−1}»: sin la constante, reproduce z₁, z₂ y da z₃ = 40 − 63 = −23 ≠ −15")
V.ok(sp.expand(lado_izq(zmalg, zp, zq)) == 0, "gemela, «Si se obtuvo»: esa fórmula cumple la homogénea, no la completa")
V.clave_ajena([rg[0], rg[1], cg, zg_form.subs(n, nr)])

V.fin()
