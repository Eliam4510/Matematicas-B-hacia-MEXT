"""Verificación de R14 · MEXT 2022 · Sección 3 (R2022-3), reconstrucción.

V.fin() comprueba solo cada renglón con los valores «% verif» de los .tex; aquí van:
  1. los datos del enunciado (la función y las condiciones sobre a, leídas de la columna «enunciado» de
     contenido/reconstrucciones/reconstrucciones.csv) y la clave consensuada (V.clave), con cada casilla deducida:
     coeficientes por identidad de polinomios, puntos críticos como raíces de f', su tipo por el signo de f' con
     a = −1 + u (u > 0), los extremos del intervalo como tercera raíz de f(x) − f(punto crítico) y el punto de
     silla por la ausencia de cambio de signo;
  2. la confirmación independiente de cada resultado declarado (V.confirmar) y las comprobaciones de los
     renglones que la máquina no resuelve sola (equivalencias, signos por intervalos, desigualdades con a);
  3. la Discusión (regla general para toda cúbica con dos puntos críticos distintos, con A > 0 y con A < 0, y un
     contraejemplo de cada hipótesis), la Trampa y las citas a otros problemas, contra su enunciado y su clave;
  4. la práctica gemela, resuelta con el mismo procedimiento a partir de su enunciado (practica.tex): misma
     estructura, respuesta única y limpia, su solución y V.clave_ajena con los \\Valor impresos en respuestas.tex;
  5. las coordenadas de las dos figuras.

Uso:  python contenido/reconstrucciones/R2022-3/verificar.py      (código de salida 0 = verde)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402
import comun  # noqa: E402
import latexsym as L  # noqa: E402

V = Item(__file__)
CARPETA = Path(__file__).resolve().parent
x, a, X = V.simbolos("x a X")
u, t, w, p, B = sp.symbols("u t w p B", positive=True)     # u, t, w > 0; p > 0 para puntos interiores
A, al, K = V.simbolos("A alpha K")
R = sp.Rational
OFICIALES = {r["id"]: r for r in comun.leer_csv(Path(__file__).resolve().parents[3] / "datos" / "problemas.csv")}


def cubre(archivo, cond, msg, *fragmentos):
    """Comprobación explícita que cubre los renglones que contienen cada fragmento."""
    return V.ok(cond, msg, en=[(archivo, f) for f in fragmentos])


def positivo(e):
    return sp.factor(sp.simplify(e)).is_positive is True


def negativo(e):
    return sp.factor(sp.simplify(e)).is_negative is True


def leer_datos(texto):
    """La función f(x) y los valores de a de (3)-(4) («a > k») y de (5) («the case a = k»), leídos del texto."""
    texto = texto.replace(r"\(", "$").replace(r"\)", "$")
    formula = re.search(r"\$f\(x\) = (.+?)\$", texto).group(1)
    F = L.a_sympy(formula, {})
    umbrales = {sp.Integer(k) for k in re.findall(r"When \$a > (-?\d+)\$", texto)}
    caso = {sp.Integer(k) for k in re.findall(r"the case \$a = (-?\d+)\$", texto)}
    return sp.expand(F), umbrales, caso


def estudio(F, umbral, caso):
    """Resuelve el problema para f = F(x, a): cada casilla deducida de F, sin usar los valores de la clave."""
    r = {}
    fp = sp.expand(sp.diff(F, x))
    k1, k2, k3 = sp.symbols("k1 k2 k3")
    sol = sp.solve(sp.Poly(k1 * x**2 + 2 * k2 * x - k3 - fp, x).coeffs(), [k1, k2, k3], dict=True)
    r["sol_forma"] = sol
    r["c1"], r["c2"], r["c3"] = sol[0][k1], sp.expand(sol[0][k2]), sp.expand(sol[0][k3])
    raices = sp.solve(fp, x)
    fijas = [z for z in raices if not z.has(a)]
    moviles = [z for z in raices if z.has(a)]
    r["raices"] = raices
    r["fija"], r["movil"] = fijas[0], moviles[0]
    rf, rm = r["fija"], r["movil"]
    r["coinciden"] = sp.solve(sp.Eq(rf, rm), a)
    # tipo de cada punto crítico con a = umbral + u, u > 0: signo de f' a cada lado
    sus = {a: umbral + u}
    fpu = fp.subs(sus)
    rfu, rmu = rf.subs(sus), rm.subs(sus)
    r["orden"] = positivo(rmu - rfu)
    medio = rfu + (rmu - rfu) * p / (1 + p)
    r["signos"] = (positivo(fpu.subs(x, rfu - t)), negativo(fpu.subs(x, medio)), positivo(fpu.subs(x, rmu + t)))
    r["max"], r["min"] = (rf, rm) if all(r["signos"]) and r["orden"] else (None, None)
    # valores de los extremos y tercera raíz de f(x) − valor (raíz doble en el punto crítico)
    r["M"] = sp.expand(F.subs(x, rf))
    r["m"] = sp.expand(F.subs(x, rm))
    qM, restoM = sp.div(sp.Poly(F - r["M"], x), sp.Poly((x - rf)**2, x))
    qm, restom = sp.div(sp.Poly(F - r["m"], x), sp.Poly((x - rm)**2, x))
    r["restos"] = (restoM.is_zero, restom.is_zero)
    r["d"] = sp.solve(qM.as_expr(), x)[0]
    r["c"] = sp.solve(qm.as_expr(), x)[0]
    r["lider"] = sp.Poly(F, x).LC()
    c3, c2_ = sp.Poly(F, x).all_coeffs()[:2]
    r["suma_raices"] = sp.expand(-c2_ / c3)
    r["fact_M"] = sp.expand(F - r["M"] - r["lider"] * (x - rf)**2 * (x - r["d"])) == 0
    r["fact_m"] = sp.expand(F - r["m"] - r["lider"] * (x - rm)**2 * (x - r["c"])) == 0
    # orden c < punto fijo < punto móvil < d, para todo a > umbral
    cu, du = r["c"].subs(sus), r["d"].subs(sus)
    r["cadena"] = positivo(rfu - cu) and positivo(rmu - rfu) and positivo(du - rmu)
    # caso límite: un único punto crítico y sin cambio de signo de f'
    fpc = sp.expand(fp.subs(a, caso))
    rc = sp.roots(sp.Poly(fpc, x))
    r["fp_caso"], r["raices_caso"] = fpc, rc
    (z0,) = rc
    r["critico_caso"] = z0
    izq, der = fpc.subs(x, z0 - t), fpc.subs(x, z0 + t)
    r["cambia_caso"] = not (positivo(izq) and positivo(der)) and not (negativo(izq) and negativo(der))
    r["silla"] = r"\text{no}" if r["cambia_caso"] else r"\text{yes}"
    r["casillas"] = [r["c1"], r["c2"], r["c3"], rf, rm, r["min"], r["max"], r["c"], r["d"], z0, r["silla"]]
    return r


# =============================================================================================
# 1. Solución (solucion.tex)
# =============================================================================================
f, umbrales, casos = leer_datos(V.fila["enunciado"])
V.ok(len(umbrales) == 1 and len(casos) == 1 and umbrales == casos,
     "datos: (3) y (4) piden a > −1 y (5) el caso a = −1, la misma frontera")
umbral, = umbrales
caso, = casos
dec_f = [d for d in V.declaraciones if d["archivo"] == "solucion" and d["nombre"] == "f" and d["dato"]]
V.ok(bool(dec_f) and sp.expand(dec_f[0]["valor"](x) - f) == 0,
     "el dato f(x) de solucion.tex es la función del enunciado: (1/3)x³ + (1 − a)x² − 4ax + 1")
E = estudio(f, umbral, caso)
fp = sp.expand(sp.diff(f, x))

# (1) La derivada
cubre("solucion", len(E["sol_forma"]) == 1 and (E["c1"], E["c2"], E["c3"]) == (1, sp.expand(1 - a), 4 * a),
      "(1): f'(x) = c1·x² + 2(c2)x − c3 idénticamente solo para c1 = 1, c2 = 1 − a, c3 = 4a (identidad de polinomios)",
      "Frente a la forma")

# (2) Puntos críticos
cubre("solucion", sp.expand(fp - (x + 2) * (x - 2 * a)) == 0 and set(E["raices"]) == {-2, 2 * a}
      and E["fija"] == -2 and E["movil"] == 2 * a,
      "(2): f'(x) = (x + 2)(x − 2a) y f'(x) = 0 ⇔ x = −2 o x = 2a (una raíz fija y otra que depende de a)",
      "$f'(x) = 0 \\iff x = -2$ o $x = 2a$")
V.ok(E["coinciden"] == [umbral], "(2): los dos puntos críticos coinciden solo si a = −1 (el caso de (5))")
V.ok(len(sp.solve(fp.subs(a, 1), x)) == 2 and 1 > umbral and not sp.Poly(fp.subs(a, 1), x).discriminant() == 0,
     "nota de reconstrucción: a = 1 no es un caso especial (dos puntos críticos distintos, −2 y 2, y a > −1)")

# (3) Tipo de cada punto crítico, con a = −1 + u, u > 0
cubre("solucion", sp.expand(2 * (umbral + u) - (-2)) == 2 * u and E["orden"],
      "(3): a > −1 ⇔ 2a > −2 (con a = −1 + u: 2a − (−2) = 2u > 0, y al revés)",
      "$a > -1 \\iff 2a > -2$")
cubre("solucion", all(E["signos"]),
      "(3): con a > −1, f' > 0 en x < −2, f' < 0 entre −2 y 2a y f' > 0 en x > 2a (signo de cada factor)",
      "si $-2 < x < 2a$")
cubre("solucion", E["max"] == -2 and E["min"] == 2 * a,
      "(3): f' pasa de + a − en −2 (máximo local) y de − a + en 2a (mínimo local)",
      "pasa de positiva a negativa")
cubre("solucion", (E["min"], E["max"]) == (2 * a, -2), "(3): casillas ⑥ = 2a (mínimo) y ⑦ = −2 (máximo)",
      "Casillas \\cnum{6} y \\cnum{7}")

# (4) El mayor intervalo
V.confirmar("solucion", "M", E["M"])
V.confirmar("solucion", "m", E["m"])
V.ok(sp.expand(E["M"] - (4 * a + R(7, 3))) == 0 and sp.expand(E["m"] - (-R(4, 3) * a**3 - 4 * a**2 + 1)) == 0,
     "(4): M = f(−2) = 4a + 7/3 y m = f(2a) = −4a³/3 − 4a² + 1, con −2 y 2a los puntos de (3)",
     en=[("solucion", "se sustituye $x = -2$"), ("solucion", "se sustituye $x = 2a$")])
V.ok(E["max"] == -2 and E["min"] == 2 * a and sp.expand(f.subs(x, E["max"]) - E["M"]) == 0
     and sp.expand(f.subs(x, E["min"]) - E["m"]) == 0,
     "(4): M y m son los valores de f en el máximo local (−2) y en el mínimo local (2a) hallados en (3)")
cubre("solucion", E["restos"][0] and sp.diff(f, x).subs(x, -2) == 0 and sp.expand(f.subs(x, -2) - E["M"]) == 0,
      "(4): f(−2) − M = 0 y f'(−2) = 0, luego (x + 2)² divide a f(x) − M (resto 0)",
      "y su derivada, $f'(x)$, también")
cubre("solucion", E["suma_raices"] == sp.expand(3 * a - 3)
      and sp.expand(E["suma_raices"] - 2 * (-2)) == E["d"] == sp.expand(3 * a + 1)
      and sp.expand(-(1 - a) / R(1, 3) - E["suma_raices"]) == 0,
      "(4): las tres raíces de f(x) − M suman −3(1 − a) = 3a − 3; la tercera es 3a − 3 + 4 = 3a + 1",
      "Las tres raíces de $f(x) - M$ suman")
V.ok(E["fact_M"] and E["fact_m"], "(4): f(x) − M = (1/3)(x + 2)²(x − 3a − 1) y f(x) − m = (1/3)(x − 2a)²(x + a + 3)")
cubre("solucion", E["restos"][1] and sp.diff(f, x).subs(x, 2 * a) == 0
      and sp.expand(E["suma_raices"] - 2 * (2 * a)) == E["c"] == sp.expand(-a - 3),
      "(4): f(x) − m tiene raíz doble en 2a (f'(2a) = 0) y su tercera raíz es 3a − 3 − 4a = −a − 3",
      "La raíz doble de $f(x) - m$ es $2a$")
# Signos: con a = −1 + u, los factores lineales dan las equivalencias
sus = {a: umbral + u}
dU, cU = E["d"].subs(sus), E["c"].subs(sus)
gM = sp.expand((f - E["M"]).subs(sus))
gm = sp.expand((f - E["m"]).subs(sus))
# f − M = (1/3)(x + 2)²(x − d): para x ≠ −2 el signo es el de x − d; en x = −2 vale 0 y −2 < d
cubre("solucion", E["fact_M"] and E["lider"] > 0 and positivo(dU - (-2)) and gM.subs(x, -2) == 0
      and negativo(gM.subs(x, dU - (dU + 2) * p / (1 + p))) and positivo(gM.subs(x, dU + t))
      and negativo(gM.subs(x, -2 - t)),
      "(4): f(x) ≤ M ⇔ x ≤ 3a + 1: f − M = (1/3)(x + 2)²(x − d) es < 0 en (−∞, −2) y en (−2, d), 0 en −2 y en d, "
      "> 0 en (d, ∞)",
      "$f(x) \\le M \\iff x \\le 3a + 1$")
# f − m = (1/3)(x − 2a)²(x − c): para x ≠ 2a el signo es el de x − c; en x = 2a vale 0 y c < 2a
c2aU = (2 * a).subs(sus)
cubre("solucion", E["fact_m"] and positivo(c2aU - cU) and sp.expand(gm.subs(x, c2aU)) == 0
      and negativo(gm.subs(x, cU - t)) and positivo(gm.subs(x, cU + (c2aU - cU) * p / (1 + p)))
      and positivo(gm.subs(x, c2aU + t)),
      "(4): f(x) ≥ m ⇔ x ≥ −a − 3: f − m = (1/3)(x − 2a)²(x − c) es < 0 en (−∞, c), > 0 en (c, 2a) y en (2a, ∞)",
      "$f(x) \\ge m \\iff x \\ge -a - 3$")
cubre("solucion", E["cadena"] and sp.expand(-2 - E["c"]) == a + 1 and sp.expand(2 * a - (-2)) == 2 * (a + 1)
      and sp.expand(E["d"] - 2 * a) == a + 1,
      "(4): −a − 3 < −2 < 2a < 3a + 1: las diferencias son a + 1, 2(a + 1) y a + 1, positivas si y solo si a > −1",
      "$-a - 3 < -2 < 2a < 3a + 1$")
# Comprobación directa de {x : m ≤ f(x) ≤ M} = [c, d] con varios a > −1 en una red fina de abscisas
ok_red = True
for av in (R(-1, 2), 0, 1, R(7, 3), 5):
    fv = sp.lambdify(x, f.subs(a, av))
    Mv, mv = float(E["M"].subs(a, av)), float(E["m"].subs(a, av))
    cv, dv = float(E["c"].subs(a, av)), float(E["d"].subs(a, av))
    for k in range(-1200, 1201):
        xv = cv + (dv - cv) * k / 800
        dentro = mv - 1e-9 <= fv(xv) <= Mv + 1e-9
        ok_red &= dentro == (cv - 1e-9 <= xv <= dv + 1e-9) or abs(xv - cv) < 1e-6 or abs(xv - dv) < 1e-6
cubre("solucion", ok_red and E["cadena"],
      "(4): para a = −1/2, 0, 1, 7/3 y 5, {x : m ≤ f(x) ≤ M} es exactamente [c, d], que contiene −2 y 2a",
      "intervalo que contiene $-2$ y $2a$")
cubre("solucion", (E["c"], E["d"]) == (sp.expand(-a - 3), sp.expand(3 * a + 1))
      and negativo(gm.subs(x, cU - t)) and positivo(gM.subs(x, dU + t)),
      "(4): casillas ⑧ = −a − 3 y ⑨ = 3a + 1; fuera de [c, d], f < m a la izquierda y f > M a la derecha",
      "Casillas \\cnum{8} y \\cnum{9}")
V.ok(sp.expand(f.subs(x, E["c"]) - E["m"]) == 0 and sp.expand(f.subs(x, E["d"]) - E["M"]) == 0,
     "(4): f(c) = m y f(d) = M: en los extremos del intervalo los valores absolutos se alcanzan por segunda vez")
# La condición de (4) habla de alcanzar M y m, no de contener los dos puntos críticos: con a = 0, [−3, −1] no
# contiene 2a = 0 y aun así M y m son su máximo y su mínimo (m se alcanza en −3)
fa0 = f.subs(a, 0)
cand = [z for z in sp.solve(sp.diff(fa0, x), x) if -3 <= z <= -1] + [-3, -1]
vals = [fa0.subs(x, z) for z in cand]
V.ok(0 not in cand and max(vals) == E["M"].subs(a, 0) and min(vals) == E["m"].subs(a, 0),
     "(4): con a = 0, en [−3, −1] (que no contiene 2a = 0) el máximo es M = 7/3 y el mínimo m = 1, alcanzado en −3: "
     "lo que cuenta es que los dos valores se alcancen, no que estén los dos puntos críticos")

# (5) El caso a = −1
f5 = sp.expand(f.subs(a, caso))
cubre("solucion", sp.expand(f5 - (x**3 / 3 + 2 * x**2 + 4 * x + 1)) == 0
      and sp.expand(E["fp_caso"] - (x + 2)**2) == 0 and (1 - a).subs(a, caso) == 2 and (-4 * a).subs(a, caso) == 4,
      "(5): con a = −1, f(x) = x³/3 + 2x² + 4x + 1 y f'(x) = x² + 4x + 4 = (x + 2)²",
      "x^2 + 4x + 4 = (x + 2)^2")
cubre("solucion", E["raices_caso"] == {-2: 2} and E["critico_caso"] == -2 and (2 * a).subs(a, caso) == -2,
      "(5): f'(x) = 0 ⇔ x = −2, raíz doble: único punto crítico (y 2a = −2)",
      "$f'(x) = 0 \\iff x = -2$: único punto crítico")
cubre("solucion", not E["cambia_caso"] and positivo(E["fp_caso"].subs(x, -2 - t))
      and positivo(E["fp_caso"].subs(x, -2 + t)),
      "(5): f'(x) = (x + 2)² > 0 para x ≠ −2 (con x = −2 ± t, t > 0): f' no cambia de signo",
      "para todo $x \\neq -2$")
cubre("solucion", E["silla"] == r"\text{yes}",
      "(5): sin cambio de signo de f', la definición del enunciado da punto de silla: casilla ⑪ «yes»",
      "Según la definición del enunciado")
f5pp = sp.diff(f5, x, 2)
V.ok(sp.expand(f5 - ((x + 2)**3 / 3 - R(5, 3))) == 0 and sp.expand(f5pp - 2 * (x + 2)) == 0
     and negativo(f5pp.subs(x, -2 - t)) and positivo(f5pp.subs(x, -2 + t)),
     "(5): f(x) = (1/3)(x + 2)³ − 5/3 y f''(x) = 2(x + 2) cambia de signo en −2: inflexión con tangente horizontal")

V.clave(E["casillas"])
V.ok(E["casillas"][3:5] == [-2, 2 * a] and V.fila["orden_libre"].split() == ["4", "5"],
     "nota de la Respuesta: el enunciado no fija cuál de −2 y 2a es x₁; las casillas ④ y ⑤ van en cualquier orden")

# =============================================================================================
# 2. Discusión
# =============================================================================================
# 2.1 Generalización: h cúbica con h'(x) = 3A(x − α)(x − β), α < β (β = α + 2w, w > 0)
be = al + 2 * w
h = A * x**3 - R(3, 2) * A * (al + sp.Symbol("beta", real=True)) * x**2 + 3 * A * al * sp.Symbol("beta", real=True) * x + K
bS = sp.Symbol("beta", real=True)
dec_h = [d for d in V.declaraciones if d["archivo"] == "solucion" and d["nombre"] == "h" and d["dato"]]
V.ok(bool(dec_h) and sp.expand(dec_h[0]["valor"](x) - h) == 0
     and sp.expand(sp.diff(h, x) - 3 * A * (x - al) * (x - bS)) == 0,
     "generalización: el dato h(x) de solucion.tex cumple h'(x) = 3A(x − α)(x − β) (cúbica general con esos críticos)")
qa, ra = sp.div(sp.Poly(h - h.subs(x, al), x), sp.Poly((x - al)**2, x))
qb, rb = sp.div(sp.Poly(h - h.subs(x, bS), x), sp.Poly((x - bS)**2, x))
Ra = sp.solve(qa.as_expr(), x)[0]
Rb = sp.solve(qb.as_expr(), x)[0]
cofs = sp.Poly(h, x).all_coeffs()
cubre("solucion", ra.is_zero and rb.is_zero and sp.simplify(-cofs[1] / cofs[0] - R(3, 2) * (al + bS)) == 0
      and sp.simplify(Ra - (3 * bS - al) / 2) == 0 and sp.simplify(Rb - (3 * al - bS) / 2) == 0,
      "generalización: h − h(α) y h − h(β) tienen raíz doble en α y en β; las raíces suman (3/2)(α + β), y las "
      "terceras son (3β − α)/2 y (3α − β)/2", "las tres raíces suman")
# El mayor intervalo, con A > 0 y con A < 0: los signos de los factores lineales deciden, sin más hipótesis que α < β
Lz, Rz = (3 * al - bS) / 2, (3 * bS - al) / 2
ok_gen = True
for signoA in (1, -1):
    sA = {A: signoA * B, bS: be}
    ga = sp.expand((h - h.subs(x, al)).subs(sA))
    gb = sp.expand((h - h.subs(x, bS)).subs(sA))
    L0, R0 = Lz.subs(sA), Rz.subs(sA)
    interior = L0 + (R0 - L0) * p / (1 + p)
    # tipo: con A > 0, máximo en α; con A < 0, mínimo en α
    hp = sp.diff(h, x).subs(sA)
    izq_pos = positivo(hp.subs(x, al - t))
    ok_gen &= izq_pos == (signoA == 1) and (negativo(hp.subs(x, al + w)) == (signoA == 1))
    sup, inf = (ga, gb) if signoA == 1 else (gb, ga)      # h − (máximo local) y h − (mínimo local)
    ok_gen &= sp.factor(sup.subs(x, interior)).is_nonpositive is True
    ok_gen &= sp.factor(inf.subs(x, interior)).is_nonnegative is True
    # fuera del intervalo, a cada lado, uno de los dos deja de ser absoluto: f supera el máximo o baja del mínimo
    # (con A > 0 falla el mínimo a la izquierda y el máximo a la derecha; con A < 0, al revés)
    ok_gen &= (positivo(sup.subs(x, L0 - t)) or negativo(inf.subs(x, L0 - t)))
    ok_gen &= (positivo(sup.subs(x, R0 + t)) or negativo(inf.subs(x, R0 + t)))
    ok_gen &= (negativo(inf.subs(x, L0 - t)) and positivo(sup.subs(x, R0 + t))) == (signoA == 1)
cubre("solucion", ok_gen and sp.simplify(Rz - Lz - 2 * (bS - al)) == 0
      and sp.simplify((Lz + Rz) / 2 - sp.solve(sp.diff(h, x, 2), x)[0]) == 0,
      "generalización (A > 0 y A < 0): en [α − (β − α)/2, β + (β − α)/2] los extremos locales son absolutos y fuera "
      "deja de serlo uno de ellos; el intervalo mide 2(β − α) y su centro es el punto de inflexión",
      "El mayor intervalo en que los dos extremos locales son absolutos")
V.ok(sp.simplify(Ra - (bS + (bS - al) / 2)) == 0 and sp.simplify(Rb - (al - (bS - al) / 2)) == 0,
     "generalización: (3β − α)/2 = β + (β − α)/2 y (3α − β)/2 = α − (β − α)/2")
# a < −1: los papeles se cambian
sneg = {a: umbral - u}
cubre("solucion", positivo((E["fija"] - E["movil"]).subs(sneg))
      and sp.expand(Lz.subs({al: 2 * a, bS: -2}) - (3 * a + 1)) == 0 and sp.expand(Rz.subs({al: 2 * a, bS: -2}) - (-a - 3)) == 0
      and positivo(sp.diff(f, x).subs(sneg).subs(x, 2 * (umbral - u) - t)),
      "generalización: si a < −1, α = 2a < β = −2, el máximo local pasa a 2a y el intervalo es [3a + 1, −a − 3]")
V.ok(E["c"].subs(a, caso) == E["d"].subs(a, caso) == E["critico_caso"],
     "generalización: con a = −1 las fórmulas dan c = d = −2, el punto de silla de (5)")
# Contraejemplo de la hipótesis «grado 3»
pq = x**5 / 5 - x**4 / 2 + x**3 / 3 - x**2
pqp = sp.diff(pq, x)
crit_p = sorted(z for z in sp.solve(pqp, x) if z.is_real)
x_pred = crit_p[1] + (crit_p[1] - crit_p[0]) / 2
V.ok(sp.expand(pqp - x * (x - 2) * (x**2 + 1)) == 0 and crit_p == [0, 2] and positivo(pqp.subs(x, -t))
     and negativo(pqp.subs(x, 2 * t / (1 + t))) and positivo(pqp.subs(x, 2 + t))
     and x_pred == 3 and pq.subs(x, x_pred) == R(81, 10) and pq.subs(x, crit_p[0]) == 0
     and pq.subs(x, x_pred) != pq.subs(x, crit_p[0]),
     "generalización, hipótesis «grado 3»: p(x) = x⁵/5 − x⁴/2 + x³/3 − x² tiene máximo local en 0 y mínimo en 2, "
     "pero p(3) = 81/10 ≠ p(0) = 0: la regla de la mitad no vale",
     en=("solucion", "p(3) = \\frac{81}{10}"))
# Contraejemplo de la hipótesis «dos puntos críticos distintos»: a = −1 (sin extremos)
s0 = sp.Symbol("s0", real=True)
inc5 = sp.expand(f5.subs(x, s0 + t) - f5.subs(x, s0))
V.ok(sp.expand(inc5 - t / 3 * (3 * (s0 + 2 + t / 2)**2 + t**2 / 4)) == 0
     and E["c"].subs(a, caso) == E["d"].subs(a, caso),
     "generalización, hipótesis «α ≠ β»: con a = −1, f(s + t) − f(s) = (t/3)(3(s + 2 + t/2)² + t²/4) > 0 para "
     "t > 0: f es estrictamente creciente, sin extremos locales, y la regla no define intervalo (c = d)")

# 2.2 La matemática detrás: q es una cúbica cualquiera de coeficiente principal B ≠ 0 (letra distinta de la h de
# la Generalización, que tiene dos puntos críticos distintos)
r_, z_ = V.simbolos("r z")                                  # r: raíz de q'; z: su otra raíz
Bq = sp.Symbol("B", real=True, nonzero=True)
qp_gen = 3 * Bq * (x - r_) * (x - z_)
prod = sp.expand(qp_gen.subs(x, r_ - t) * qp_gen.subs(x, r_ + t))
qpp_r = sp.diff(3 * Bq * (x - r_)**2, x)
V.ok(sp.expand(prod + 9 * Bq**2 * t**2 * ((r_ - z_)**2 - t**2)) == 0
     and sp.expand(prod.subs(z_, r_) - 9 * Bq**2 * t**4) == 0
     and sp.expand(qpp_r - 6 * Bq * (x - r_)) == 0
     and sp.expand(qpp_r.subs(x, r_ - t) * qpp_r.subs(x, r_ + t) + 36 * Bq**2 * t**2) == 0,
     "matemática detrás: si z ≠ r, q'(r − t)·q'(r + t) = −9B²t²((r − z)² − t²) < 0 para 0 < t < |r − z| (cambia de "
     "signo); si z = r, el producto es 9B²t⁴ > 0 (no cambia) y q'' = 6B(x − r) cumple q''(r − t)·q''(r + t) = "
     "−36B²t² < 0: inflexión con tangente horizontal",
     en=("solucion", "q'(x) = 3B(x - r)^2"))
# Recíproco, para la cúbica general q = Bx³ + b₂x² + b₁x + b₀: q'' se anula en un único s, donde cambia de signo
# (único punto de inflexión); q' = 3B(x − s)² + q'(s), y si q'(s) = 0, s es raíz doble de q'
b2, b1, b0 = V.simbolos("b2 b1 b0")
q = Bq * x**3 + b2 * x**2 + b1 * x + b0
qp, qpp = sp.diff(q, x), sp.diff(q, x, 2)
ceros_qpp = sp.solve(qpp, x)
s_q = ceros_qpp[0]
b1_crit = sp.solve(sp.Eq(qp.subs(x, s_q), 0), b1)
qp_crit = sp.expand(qp.subs(b1, b1_crit[0])) if len(b1_crit) == 1 else None
cubre("solucion", len(ceros_qpp) == 1 and sp.Poly(qpp, x).degree() == 1
      and sp.expand(qpp.subs(x, s_q - t) * qpp.subs(x, s_q + t) + 36 * Bq**2 * t**2) == 0
      and sp.expand(qp - (3 * Bq * (x - s_q)**2 + qp.subs(x, s_q))) == 0
      and qp_crit is not None and sp.expand(qp_crit - 3 * Bq * (x - s_q)**2) == 0
      and sp.roots(sp.Poly(qp_crit, x)) == {s_q: 2},
      "matemática detrás, recíproco: q'' = 6Bx + 2b₂ se anula solo en s = −b₂/(3B) y cambia de signo (único punto de "
      "inflexión); q'(x) = 3B(x − s)² + q'(s) idénticamente, y si q'(s) = 0, q' = 3B(x − s)² con raíz doble en s",
      "q'(x) = 3B(x - s)^2 + q'(s)")
V.ok(sp.limit(f, x, sp.oo) == sp.oo and sp.limit(f, x, -sp.oo) == -sp.oo,
     "matemática detrás: f(x) → +∞ y f(x) → −∞: una cúbica no tiene extremos absolutos en ℝ")
# Contraejemplo de la hipótesis «cúbica» de «silla ⇔ raíz doble de q'»: x⁵
q5p = sp.diff(x**5, x)
V.ok(sp.roots(sp.Poly(q5p, x)) == {0: 4} and positivo(q5p.subs(x, -t)) and positivo(q5p.subs(x, t)),
     "matemática detrás, hipótesis «cúbica»: con x⁵, la derivada 5x⁴ no cambia de signo en 0 (punto de silla), pero 0 "
     "es raíz cuádruple de ella, no doble: sin grado 3, «silla ⇔ raíz doble» deja de valer")
# Contraejemplo de la hipótesis «punto crítico» del recíproco: con dos puntos críticos α < β, el punto de inflexión
# (α + β)/2 no es crítico: q'((α + β)/2) = −(3/4)B(β − α)² ≠ 0
qp_ab = 3 * Bq * (x - al) * (x - be)
V.ok(sp.expand(qp_ab.subs(x, (al + be) / 2) + R(3, 4) * Bq * (be - al)**2) == 0
     and sp.expand(sp.diff(qp_ab, x).subs(x, (al + be) / 2)) == 0
     and sp.expand(qp_ab.subs(x, (al + be) / 2)).is_zero is False,
     "matemática detrás: con raíces α < β de q', q'' se anula en (α + β)/2, donde q' = −(3/4)B(β − α)² ≠ 0: un "
     "punto de inflexión que no es crítico no es punto de silla")
e23 = OFICIALES["B2023-2"]
enun23 = e23["enunciado"].replace(r"\(", "$").replace(r"\)", "$")
f23 = sp.expand(L.a_sympy(re.search(r"\$f\(x\) = (.+?)\$", enun23).group(1), {}))
cl23 = [s.strip() for s in e23["clave"].split("|")]
V.ok(sp.Poly(f23, x).degree() == 3 and sp.Poly(f23, x).LC() == R(1, 3) and "\\dfrac{1}{3}(x - " in e23["enunciado"]
     and sp.expand(f23 - R(1, 3) * (x - sp.Integer(cl23[0]))**2 * (x - sp.Integer(cl23[1]))) == 0,
     "cita B2023-2: la cúbica de su enunciado, de coeficiente principal 1/3, se escribe (1/3)(x − 1)²(x − 4), con raíz "
     "doble (clave 1 | 4)")

# 2.3 Método directo y cita B2014-3
dec_md = {d["nombre"]: d["valor"] for d in V.declaraciones if d["archivo"] == "solucion" and d["dato"]
          and d["nombre"] in ("alpha", "beta")}
V.ok(sp.expand(dec_md.get("alpha", 0) - E["fija"]) == 0 and sp.expand(dec_md.get("beta", 0) - E["movil"]) == 0,
     "método directo: los datos α = −2 y β = 2a son los puntos críticos de la Solución (α < β si a > −1)")
cubre("solucion", positivo((dec_md.get("beta", 0) - dec_md.get("alpha", 0)).subs(sus))
      and positivo((dec_md.get("alpha", 0) - dec_md.get("beta", 0)).subs(sneg))
      and sp.expand((dec_md.get("beta", 0) - dec_md.get("alpha", 0)) / 2 - (a + 1)) == 0,
      "método directo: β − α = 2a + 2 > 0 si y solo si a > −1 (con a = −1 ± u), y (β − α)/2 = a + 1",
      "(con $a > -1$)")
cubre("solucion", sp.expand(E["fija"] - (E["movil"] - E["fija"]) / 2 - E["c"]) == 0
      and sp.expand(E["movil"] + (E["movil"] - E["fija"]) / 2 - E["d"]) == 0,
      "método directo: c = α − (β − α)/2 = −a − 3 y d = β + (β − α)/2 = 3a + 1, como en la Solución",
      "c = \\alpha - \\dfrac{\\beta - \\alpha}{2} = -a - 3", "d = \\beta + \\dfrac{\\beta - \\alpha}{2} = 3a + 1")
e14 = OFICIALES["B2014-3"]
g14 = X**3 - 9 * X**2 + 15 * X
cl14 = [s.strip() for s in e14["clave"].split("|")]
crit14 = sorted(sp.solve(sp.diff(g14, X), X))
V.ok("8^x - 9 \\cdot 4^x + 15 \\cdot 2^x" in e14["enunciado"] and "0 \\le x \\le \\log_2 7" in e14["enunciado"]
     and L.a_sympy(cl14[0].replace("X", "x"), {}).subs(x, X) == g14
     and crit14 == [1, 5] and g14.subs(X, 1) == 7 == g14.subs(X, 7) == int(cl14[5])
     and crit14[1] + (crit14[1] - crit14[0]) / sp.Integer(2) == 7 and sp.Integer(2)**sp.log(7, 2) == 7
     and "\\log_2 7" in cl14[6] and cl14[1] == "7" and cl14[2] == "1",
     "cita B2014-3: y = X³ − 9X² + 15X con X = 2^x, críticos 1 y 5, máximo local 7 en X = 1 que se repite en "
     "X = 7 = 5 + (5 − 1)/2, extremo derecho de 1 ≤ X ≤ 7 (clave: máximo global 7 en x = 0 o log₂ 7)")

# =============================================================================================
# 3. Trampa (con a = 0 como ejemplo)
# =============================================================================================
c_mal, d_mal = E["d"], E["c"]
f0 = f.subs(a, 0)
V.ok(c_mal.subs(a, 0) == 1 and d_mal.subs(a, 0) == -3 and c_mal.subs(a, 0) > d_mal.subs(a, 0),
     "Trampa: el razonamiento erróneo da c = 3a + 1 y d = −a − 3; con a = 0, c = 1 > d = −3, imposible")
V.ok(positivo(sp.diff(f, x).subs(sus).subs(x, -2 - t)) and sp.limit(f, x, -sp.oo) == -sp.oo,
     "Trampa: a la izquierda de −2, f' > 0 (f crece, nunca supera f(−2)) y f → −∞: lo que falla es el mínimo")
V.ok(E["c"].subs(a, 0) == -3 and E["d"].subs(a, 0) == 1 and f0.subs(x, -3) == 1 == f0.subs(x, 0)
     and f0.subs(x, 1) == R(7, 3) == f0.subs(x, -2),
     "Trampa, comprobación: con a = 0, c = −3, d = 1, f(−3) = 1 = f(0) y f(1) = 7/3 = f(−2)")

# =============================================================================================
# 4. Práctica gemela (practica.tex) y su solución (respuestas.tex)
# =============================================================================================
prac = (CARPETA / "practica.tex").read_text(encoding="utf-8")
voz = re.search(r"\\begin\{VozExamen\}(.*?)\\end\{VozExamen\}", prac, re.S).group(1)
fg, umb_g, caso_g = leer_datos(voz)
V.ok(len(umb_g) == 1 and umb_g == caso_g, "gemela: (3) y (4) piden a > −2 y (5) el caso a = −2, la misma frontera")
ug, = umb_g
G = estudio(fg, ug, ug)
fgp = sp.expand(sp.diff(fg, x))
V.ok(len(G["sol_forma"]) == 1 and G["fija"] == -4 and G["movil"] == 2 * a and G["coinciden"] == [ug]
     and all(G["signos"]) and G["orden"] and G["restos"] == (True, True) and G["fact_M"] and G["fact_m"]
     and G["cadena"] and G["silla"] == r"\text{yes}",
     "gemela: misma estructura que el problema (f' con raíz fija −4 y móvil 2a, que coinciden solo en a = −2; "
     "máximo en la fija, mínimo en la móvil; raíces dobles; c < −4 < 2a < d; punto de silla en el caso límite)")
V.ok("in any order" in voz and "saddle point if" in voz and "local minimum if" in voz,
     "gemela: su enunciado declara el orden libre de x₁ y x₂ y las definiciones que usa (mínimo, máximo, silla)")
ent = G["casillas"]
V.ok(all(sp.sympify(v).is_polynomial(a) and all(cf.is_integer for cf in sp.Poly(sp.sympify(v), a).coeffs())
         for v in ent[:10]),
     "gemela: respuesta limpia (cada casilla es un polinomio en a de coeficientes enteros)")
dif = [i for i in range(10) if sp.expand(sp.sympify(ent[i]) - sp.sympify(E["casillas"][i])) != 0]
V.ok(len(dif) >= 7, f"gemela: otros números que el problema ({len(dif)} de las 10 casillas numéricas cambian)")
V.confirmar("respuestas", "M", G["M"])
V.confirmar("respuestas", "m", G["m"])
cubre("respuestas", (G["c1"], G["c2"], G["c3"]) == (1, sp.expand(2 - a), 8 * a)
      and sp.expand(fgp - (x + 4) * (x - 2 * a)) == 0,
      "gemela (1): f'(x) = x² + 2(2 − a)x − 8a = (x + 4)(x − 2a): casillas 1, 2 − a, 8a",
      "casillas \\cnum{1} a \\cnum{3}")
cubre("respuestas", set(G["raices"]) == {-4, 2 * a}, "gemela (2): puntos críticos −4 y 2a",
      "Puntos críticos: $-4$ y $2a$")
cubre("respuestas", all(G["signos"]) and G["orden"] and sp.expand(2 * (ug + u) - (-4)) == 2 * u,
      "gemela (3): a > −2 ⇔ 2a > −4; f' es +, −, + con cambios en −4 y 2a",
      "$a > -2 \\iff 2a > -4$")
cubre("respuestas", (G["min"], G["max"]) == (2 * a, -4), "gemela (3): mínimo local en 2a y máximo local en −4",
      "Mínimo local en $x = 2a$")
cubre("respuestas", G["fact_M"] and G["fact_m"] and G["suma_raices"] == sp.expand(3 * a - 6),
      "gemela (4): f − M = (1/3)(x + 4)²(x − 3a − 2) y f − m = (1/3)(x − 2a)²(x + a + 6); las raíces suman 3a − 6",
      "raíz doble en $-4$; las raíces suman $3a - 6$")
sg = {a: ug + u}
gMg = sp.expand((fg - G["M"]).subs(sg))
gmg = sp.expand((fg - G["m"]).subs(sg))
dG, cG = G["d"].subs(sg), G["c"].subs(sg)
m2g = (2 * a).subs(sg)
cubre("respuestas", G["fact_M"] and positivo(dG + 4)
      and negativo(gMg.subs(x, -4 - t)) and negativo(gMg.subs(x, dG - (dG + 4) * p / (1 + p)))
      and positivo(gMg.subs(x, dG + t)) and sp.expand(gMg.subs(x, -4)) == 0 and sp.expand(gMg.subs(x, dG)) == 0,
      "gemela (4): f ≤ M ⇔ x ≤ 3a + 2: f − M = (1/3)(x + 4)²(x − d) es < 0 en (−∞, −4) y en (−4, d), 0 en −4 y en d "
      "y > 0 en (d, ∞); −4 < d",
      "$f(x) \\le M \\iff x \\le 3a + 2$")
cubre("respuestas", G["fact_m"] and positivo(m2g - cG)
      and negativo(gmg.subs(x, cG - t)) and positivo(gmg.subs(x, cG + (m2g - cG) * p / (1 + p)))
      and positivo(gmg.subs(x, m2g + t)) and sp.expand(gmg.subs(x, m2g)) == 0 and sp.expand(gmg.subs(x, cG)) == 0,
      "gemela (4): f ≥ m ⇔ x ≥ −a − 6: f − m = (1/3)(x − 2a)²(x − c) es < 0 en (−∞, c), > 0 en (c, 2a) y en (2a, ∞), "
      "0 en 2a y en c; c < 2a",
      "$f(x) \\ge m \\iff x \\ge -a - 6$")
cubre("respuestas", G["cadena"] and sp.expand(-4 - G["c"]) == a + 2 and sp.expand(G["d"] - 2 * a) == a + 2,
      "gemela (4): −a − 6 < −4 < 2a < 3a + 2, cada desigualdad equivalente a a > −2",
      "$-a - 6 < -4 < 2a < 3a + 2$")
cubre("respuestas", (G["c"], G["d"]) == (sp.expand(-a - 6), sp.expand(3 * a + 2)),
      "gemela (4): c = −a − 6 y d = 3a + 2", "$c = -a - 6$ y $d = 3a + 2$")
cubre("respuestas", sp.expand(G["fp_caso"] - (x + 4)**2) == 0 and G["raices_caso"] == {-4: 2}
      and sp.expand(fg.subs(a, ug) - (x**3 / 3 + 4 * x**2 + 16 * x + 2)) == 0,
      "gemela (5): con a = −2, f'(x) = x² + 8x + 16 = (x + 4)², único punto crítico −4",
      "Con $a = -2$")
cubre("respuestas", not G["cambia_caso"] and G["silla"] == r"\text{yes}",
      "gemela (5): f' > 0 si x ≠ −4, no cambia de signo: punto de silla, «yes»",
      "si $x \\neq -4$")
V.ok(G["d"].subs(a, 0) == 2 and G["c"].subs(a, 0) == -6 and G["d"].subs(a, 0) > G["c"].subs(a, 0),
     "gemela, «Si se obtuvo c = 3a + 2 y d = −a − 6»: con a = 0 daría c = 2 > d = −6",
     )
V.clave_ajena(G["casillas"])

# =============================================================================================
# 5. Figuras
# =============================================================================================
def funcion_pgf(fig):
    expr = re.search(r"declare function=\{f\(\\x\)=(.+?);\}", fig).group(1)
    return sp.sympify(expr.replace("\\x", "x").replace("^", "**"), locals={"x": x})


def ventana(fig):
    return {k: sp.nsimplify(v) for k, v in re.findall(r"(xmin|xmax|ymin|ymax)=(-?[\d.]+)", fig)}


def puntos_azules(fig):
    return {(sp.sympify(px), sp.sympify(py)) for px, py in
            re.findall(r"\\fill\[color=azul\] \(axis cs:([-\d./]+),([-\d./]+)\)", fig)}


fig1 = (CARPETA / "figuras" / "solucion.tex").read_text(encoding="utf-8")
a_fig = 0
F0 = f.subs(a, a_fig)
v1 = ventana(fig1)
esperados = {(E["max"].subs(a, a_fig), E["M"].subs(a, a_fig)), (E["min"].subs(a, a_fig), E["m"].subs(a, a_fig)),
             (E["c"].subs(a, a_fig), E["m"].subs(a, a_fig)), (E["d"].subs(a, a_fig), E["M"].subs(a, a_fig))}
horiz = {sp.sympify(yv) for yv in re.findall(r"\(axis cs:-3\.3,([-\d./]+)\) -- \(axis cs:1\.4,", fig1)}
brace = re.search(r"\(axis cs:(-?[\d.]+),-0\.75\) -- \(axis cs:(-?[\d.]+),-0\.75\)", fig1)
marcas = {sp.sympify(m) for m in re.findall(r"\\node\[anchor=north, [^\]]*\] at \(axis cs:(-?[\d.]+),0\)", fig1)}
V.ok(a_fig > umbral and sp.expand(funcion_pgf(fig1) - F0) == 0,
     "figura solucion: la curva dibujada es f con a = 0 (a > −1): x³/3 + x² + 1")
V.ok(puntos_azules(fig1) == esperados and horiz == {E["M"].subs(a, a_fig), E["m"].subs(a, a_fig)}
     and brace is not None and (sp.nsimplify(brace.group(1)), sp.nsimplify(brace.group(2))) == (E["c"].subs(a, 0), E["d"].subs(a, 0))
     and marcas == {E["c"].subs(a, 0), E["max"].subs(a, 0), E["d"].subs(a, 0)},
     "figura solucion: puntos (−2, 7/3), (0, 1), (−3, 1) y (1, 7/3); horizontales y = 7/3 e y = 1; llave de −3 a 1")
V.ok(all(v1["xmin"] <= px <= v1["xmax"] and v1["ymin"] <= py <= v1["ymax"] for px, py in esperados)
     and v1["ymin"] <= F0.subs(x, R(-33, 10)) and F0.subs(x, R(5, 4)) <= v1["ymax"],
     "figura solucion: los puntos y la curva dibujada (x de −3.3 a 1.25) caben en la ventana")
V.ok(E["M"].subs(a, 0) == R(7, 3) and E["m"].subs(a, 0) == 1 and E["max"] == -2 and E["min"].subs(a, 0) == 0,
     "pie de la figura solucion: con a = 0, máximo local 7/3 en x = −2 y mínimo local 1 en x = 0; [c, d] = [−3, 1]")
fig2 = (CARPETA / "figuras" / "silla.tex").read_text(encoding="utf-8")
v2 = ventana(fig2)
z0 = E["critico_caso"]
tg = re.search(r"\(axis cs:(-?[\d.]+),([-\d./]+)\) -- \(axis cs:(-?[\d.]+),([-\d./]+)\)\n  node\[pos=\.12", fig2)
V.ok(sp.expand(funcion_pgf(fig2) - f5) == 0 and puntos_azules(fig2) == {(z0, f5.subs(x, z0))}
     and tg is not None and sp.sympify(tg.group(2)) == sp.sympify(tg.group(4)) == f5.subs(x, z0)
     and sp.diff(f5, x).subs(x, z0) == 0,
     "figura silla: la curva es f con a = −1, el punto (−2, −5/3) y la tangente horizontal y = −5/3")
V.ok(v2["xmin"] <= -4 and 0 <= v2["xmax"] and v2["ymin"] <= f5.subs(x, -4) and f5.subs(x, 0) <= v2["ymax"]
     and all(sp.diff(f5, x).subs(x, xv) >= 0 for xv in range(-4, 1)),
     "figura silla: la curva dibujada (x de −4 a 0) cabe en la ventana; el pie: f crece en todo ℝ (f' = (x + 2)² ≥ 0)")

V.fin()
