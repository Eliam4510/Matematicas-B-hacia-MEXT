"""Verificación del día 7 de la semana 3 (dia7.tex y respuestas_dia7.tex).

Los cuatro problemas del mixto:
  1. log_{1/2}(x-1) + log_{1/2}(x+2) >= -2 log_4 10  =>  1 < x <= 3     (LOG.ECLOG; LOG.INEC)
  2. M = 2^{log_4 9} * 3^{log_9 16} = 12; 12^{30}: 33 cifras, primera 2 (LOG.BASE; LOG.DIG)
  3. f(x) = x^3 - 9x + 2 en [-2,4]: c = 2, tangente y = 3x - 14; lim = 3/4 (CAL.TVM; CAL.TANGEN; CAL.LIM)
  4. g(x) = x^3 - 3x^2 - 9x + 5: inflexión (1,-6), Y = X^3 - 12X;
     en [-3,5]: máx 10 (x=-1,5), mín -22 (x=-3,3)                         (CAL.INFLEX; CAL.CUBICA; CAL.EXTR)
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

import comun as C  # noqa: E402

V = Item(__file__)
x, X, alpha = V.simbolos("x X alpha")


def cero(expr):
    e = sp.simplify(expr)
    return e == 0 or (e.is_number and abs(sp.N(e, 40)) < sp.Float("1e-30"))


# =============================================================================================
# 0. Datos del día 7, semana.json y enunciados
# =============================================================================================
V.ok(V.fila["semana"] == "3" and V.fila["dia"] == "7" and V.fila["en_frio"].split() == ["B2015-1-4", "B2014-1-3"],
     "el día 7 de la semana 3 tiene los dos oficiales en frío B2015-1-4 y B2014-1-3")
sem_json = json.loads((Path(__file__).parent / "semana.json").read_text(encoding="utf-8"))
V.ok(sem_json.get("semana") == 3
     and len(str(sem_json.get("titulo", "")).split()) <= 6
     and set((sem_json.get("dias") or {}).keys()) == {"1", "2", "3", "4", "5", "6"}
     and all(len(str(sem_json["dias"][str(d)]).split()) <= 6 for d in range(1, 7))
     and sem_json.get("estado") == "terminado",
     "semana.json: título ≤ 6 palabras, días 1..6 propios ≤ 6 palabras y estado «terminado»")

dia7 = (Path(__file__).parent / "dia7.tex").read_text(encoding="utf-8")
mixto = re.search(r"\\begin\{Mixto\}(.*?)\\end\{Mixto\}", dia7, re.S).group(1)
V.ok(len(re.findall(r"\\Intercalado\{", mixto)) == 4, "el mixto lleva cuatro problemas intercalados")
esencial = re.search(r"\\begin\{LoEsencial\}(.*?)\\end\{LoEsencial\}", dia7, re.S).group(1)
n_esencial = len(re.findall(r"\\Esencial\{", esencial))
V.ok(8 <= n_esencial <= 12 and r"\dfrac" not in dia7,
     f"«Lo esencial» lleva {n_esencial} reglas (8–12) y dia7.tex no usa \\dfrac fuera de Cuenta")
# Hipótesis de las reglas del día 7 iguales a las de las Herramientas LOG.ECLOG, LOG.BASE, LOG.COMPAR, CAL.LIM, CAL.TANGEN, CAL.TVM y CAL.CUBICA
V.ok("$c \\in \\mathbb{R}$ y $k \\neq 0$" in esencial and "($n \\ge 3$ entero)" in esencial
     and "potencia entera $n \\ge 1$" in esencial
     and "la parábola $y = ax^2 + bx + c$ ($a \\neq 0$), la tangente paralela a la cuerda de abscisas $p \\neq q$" in esencial
     and "($a < b$) y derivable en $(a, b)$, existe al menos un $c \\in (a, b)$" in esencial
     and "$f(x) = a(x - r)^2(x - s)$ con $s$ real" in esencial and "el signo de $a(x - s)$" in esencial,
     "«Lo esencial»: c real, n ≥ 3, potencia entera, cancelación de (x − a), parábola con a ≠ 0, a < b y cúbica con raíz doble (como las Herramientas)")
_ra, _rs, _ca = sp.symbols("r s a")
V.ok(sp.expand(_ca * (x - _ra) ** 2 * (x - _rs)).subs(x, _ra) == 0
     and sp.diff(_ca * (x - _ra) ** 2 * (x - _rs), x).subs(x, _ra) == 0,
     "cúbica con raíz doble r: f(x) = a(x − r)²(x − s) cumple f(r) = f'(r) = 0")
V.ok("\\frac{f(x) - f(2)}{x - 2} \\cdot \\frac{1}{x + 2}" in (Path(__file__).parent / "respuestas_dia7.tex").read_text(encoding="utf-8")
     and "aplicando directamente la definición de derivada" not in (Path(__file__).parent / "respuestas_dia7.tex").read_text(encoding="utf-8"),
     "pista del problema 3(b): el cociente se factoriza en (f(x) − f(2))/(x − 2) · 1/(x + 2), no es solo f'(2)")

# =============================================================================================
# 1. Mixto 1: log_{1/2}(x-1) + log_{1/2}(x+2) >= -2 log_4 10  =>  1 < x <= 3
# =============================================================================================
V.ok(sp.solveset(x - 1 > 0, x, sp.S.Reals).intersect(sp.solveset(x + 2 > 0, x, sp.S.Reals)) == sp.Interval.open(1, sp.oo),
     "Mixto 1: dominio original x > 1",
     en=("respuestas_dia7", r"Dominio original: $x - 1 > 0$"))
V.ok(cero(-2 * sp.log(10, 4) - sp.log(10, sp.Rational(1, 2)))
     and cero(-2 * sp.log(10, 4) - (-sp.log(10, 2))),
     "Mixto 1: -2 log_4 10 = -log_2 10 = log_{1/2} 10",
     en=[("respuestas_dia7", r"\Ini{-2\log_4 10}"),
         ("respuestas_dia7", r"\Sig{= \log_{1/2} 10}")])
quad1 = sp.expand((x - 1) * (x + 2) - 10)
sol_quad1 = sp.solveset(quad1 <= 0, x, sp.S.Reals)
sol_m1 = sol_quad1.intersect(sp.Interval.open(1, sp.oo))
V.ok(quad1 == x**2 + x - 12 and sp.factor(quad1) == (x + 4) * (x - 3)
     and sol_quad1 == sp.Interval(-4, 3) and sol_m1 == sp.Interval.Lopen(1, 3),
     "Mixto 1: (x-1)(x+2) <= 10 <=> -4 <= x <= 3; intersecado con x > 1 da 1 < x <= 3",
     en=[("respuestas_dia7", r"\log_{1/2}\bigl((x - 1)(x + 2)\bigr) \ge \log_{1/2} 10"),
         ("respuestas_dia7", r"\M{(x - 1)(x + 2) \le 10}"),
         ("respuestas_dia7", r"\M{x^2 + x - 12 \le 0 \iff (x + 4)(x - 3) \le 0}"),
         ("respuestas_dia7", r"\M{-4 \le x \le 3}"),
         ("respuestas_dia7", r"Intersecando con $x > 1$: $1 < x \le 3$")])
V.ok(cero(sp.log(2, sp.Rational(1, 2)) + sp.log(5, sp.Rational(1, 2)) - sp.log(10, sp.Rational(1, 2)))
     and float(sp.log(1, sp.Rational(1, 2)) + sp.log(4, sp.Rational(1, 2))) == -2.0 > float(-sp.log(10, 2)),
     "Mixto 1: comprobación en x = 3 (igualdad) y x = 2 (-2 > -log_2 10)",
     en=("respuestas_dia7", r"Comprobación: en $x = 3$"))

# =============================================================================================
# 2. Mixto 2: M = 2^{log_4 9} * 3^{log_9 16} = 12; 12^{30}: 33 cifras, primera cifra 2
# =============================================================================================
e1 = sp.log(9, 4)
e2 = sp.log(16, 9)
M_val = sp.simplify(2**e1 * 3**e2)
V.ok(cero(e1 - sp.log(3, 2)) and cero(e2 - 2 * sp.log(2, 3)) and cero(e2 - sp.log(4, 3)) and M_val == 12,
     "Mixto 2: log_4 9 = log_2 3, log_9 16 = log_3 4 y M = 3 * 4 = 12",
     en=[("respuestas_dia7", r"\log_4 9 = \log_{2^2} 3^2"),
         ("respuestas_dia7", r"\log_9 16 = \log_{3^2} 2^4"),
         ("respuestas_dia7", r"\M{M = 2^{\log_2 3} \cdot 3^{\log_3 4} = 3 \cdot 4 = 12}")])
V.confirmar("respuestas_dia7", "M", M_val)
n_exact = 12**30
s_exact = str(n_exact)
log12_30_approx = 30 * (2 * sp.Rational(3010, 10000) + sp.Rational(4771, 10000))
err_max = 30 * (2 + 1) * sp.Rational(5, 100000)
log12_30_real = sp.N(30 * sp.log(12, 10), 30)
V.ok(log12_30_approx == sp.Rational(32373, 1000) and err_max == sp.Rational(45, 10000)
     and float(log12_30_approx - err_max) == 32.3685 and float(log12_30_approx + err_max) == 32.3775
     and 32.3685 < float(log12_30_real) < 32.3775,
     "Mixto 2: 30*(2*0.3010 + 0.4771) = 32.373, margen 0.0045, cota (32.3685, 32.3775) contiene valor exacto",
     en=[("respuestas_dia7", r"\Ini{\log_{10}(12^{30})}"),
         ("respuestas_dia7", r"\Sig{= 30(2\log_{10} 2 + \log_{10} 3)}"),
         ("respuestas_dia7", r"\Sig{\approx 30(2 \cdot 0.3010 + 0.4771)}"),
         ("respuestas_dia7", r"\Sig{= 30 \cdot 1.0791 = 32.373}"),
         ("respuestas_dia7", r"Margen de error: cada dato"),
         ("respuestas_dia7", r"\M{32.3685 < \log_{10}(12^{30}) < 32.3775}")])
V.ok(len(s_exact) == 33 and s_exact[0] == "2"
     and float(sp.log(2, 10)) < 0.3011 < 0.3685 and 0.3775 < 0.4770 < float(sp.log(3, 10)),
     "Mixto 2: 12^30 exacto tiene 33 cifras y empieza por 2 (≈ 2.37 × 10^32)",
     en=[("respuestas_dia7", r"Número de cifras: $32 + 1 = 33$"),
         ("respuestas_dia7", r"Parte fraccionaria $r \in (0.3685, 0.3775)$"),
         ("respuestas_dia7", r"Por tanto, la primera cifra de $12^{30}$ es $2$")])

# =============================================================================================
# 3. Mixto 3: f(x) = x^3 - 9x + 2 en [-2,4]: c = 2, y = 3x - 14; lim_{x->2} (f(x)+8)/(x^2-4) = 3/4
# =============================================================================================
f3 = x**3 - 9 * x + 2
df3 = sp.diff(f3, x)
m3 = sp.Rational(f3.subs(x, 4) - f3.subs(x, -2), 4 - (-2))
V.ok(f3.subs(x, -2) == 12 and f3.subs(x, 4) == 30 and m3 == 3,
     "Mixto 3: f(-2) = 12, f(4) = 30, pendiente de la cuerda m = 3",
     en=[("respuestas_dia7", r"(a) $f$ es un polinomio"),
         ("respuestas_dia7", r"$f(-2) = -8 + 18 + 2 = 12$ y $f(4) = 64 - 36 + 2 = 30$"),
         ("respuestas_dia7", r"Pendiente de la cuerda:")])
V.confirmar("respuestas_dia7", "m", m3)
cands3 = sorted(sp.solve(sp.Eq(df3, m3), x))
c_int = [r for r in cands3 if -2 < r < 4]
tang3 = sp.expand(m3 * (x - 2) + f3.subs(x, 2))
V.ok(df3 == 3 * x**2 - 9 and cands3 == [-2, 2] and c_int == [2]
     and f3.subs(x, 2) == -8 and tang3 == 3 * x - 14,
     "Mixto 3: f'(c) = 3 => c = ±2; único en (-2, 4) es c = 2; tangente y = 3x - 14",
     en=[("respuestas_dia7", r"3c^2 - 9 = 3 \iff c^2 = 4"),
         ("respuestas_dia7", r"Se descarta $c = -2$"),
         ("respuestas_dia7", r"f(2) = 8 - 18 + 2 = -8")])
V.confirmar("respuestas_dia7", "c", c_int[0])
V.confirmar("respuestas_dia7", "y", tang3)
lim3 = sp.limit((f3 + 8) / (x**2 - 4), x, 2)
V.ok(lim3 == sp.Rational(3, 4)
     and sp.expand((x - 2) * (x**2 + 2 * x - 5) - (f3 + 8)) == 0
     and sp.Rational(df3.subs(x, 2), 4) == sp.Rational(3, 4),
     "Mixto 3(b): límite = f'(2)/4 = 3/4 y factorización (x-2)(x^2+2x-5) exacta",
     en=[("respuestas_dia7", r"(b) Como $f(2) = -8$"),
         ("respuestas_dia7", r"\Ini{\lim_{x \to 2}"),
         ("respuestas_dia7", r"\Sig{= f'(2) \cdot \dfrac{1}{4}"),
         ("respuestas_dia7", r"Comprobación por factorización:")])

# =============================================================================================
# 4. Mixto 4: g(x) = x^3 - 3x^2 - 9x + 5; inflexión (1,-6), Y = X^3 - 12X; en [-3,5]: máx 10, mín -22
# =============================================================================================
g4 = x**3 - 3 * x**2 - 9 * x + 5
dg4 = sp.diff(g4, x)
ddg4 = sp.diff(g4, x, 2)
al4 = sp.solve(sp.Eq(ddg4, 0), x)
g_tras = sp.expand(g4.subs(x, X + 1) - g4.subs(x, 1))
V.ok(sp.expand(dg4 - 3 * (x + 1) * (x - 3)) == 0 and sp.expand(ddg4 - (6 * x - 6)) == 0 and al4 == [1]
     and g4.subs(x, 1) == -6 and dg4.subs(x, 1) == -12 and sp.expand(g_tras - (X**3 - 12 * X)) == 0,
     "Mixto 4(a): inflexión (1, -6), g'(1) = -12, ecuación trasladada Y = X^3 - 12X",
     en=[("respuestas_dia7", r"(a) $g'(x) = 3x^2 - 6x - 9"),
         ("respuestas_dia7", r"g''(\alpha) = 0 \iff 6\alpha - 6 = 0"),
         ("respuestas_dia7", r"g(1) = 1 - 3 - 9 + 5 = -6"),
         ("respuestas_dia7", r"Al trasladar $(1, -6)$ al origen")])
crit4 = sorted(sp.solve(sp.Eq(dg4, 0), x))
vals4 = {pt: g4.subs(x, pt) for pt in (-3, -1, 3, 5)}
V.ok(crit4 == [-1, 3]
     and dg4.subs(x, -2) > 0 and dg4.subs(x, 1) < 0 and dg4.subs(x, 4) > 0
     and vals4 == {-3: -22, -1: 10, 3: -22, 5: 10}
     and 3 + sp.Rational(3 - (-1), 2) == 5 and -1 - sp.Rational(3 - (-1), 2) == -3,
     "Mixto 4(b): críticos -1, 3; g(-3)=g(3)=-22 (mín global), g(-1)=g(5)=10 (máx global); razón 2:1 exacta",
     en=[("respuestas_dia7", r"(b) En $(-3, 5)$, $g'(x) = 3(x + 1)(x - 3) = 0$"),
         ("respuestas_dia7", r"Signo de $g'$: positivo"),
         ("respuestas_dia7", r"\M{g(-3) = -22,\quad g(-1) = 10"),
         ("respuestas_dia7", r"Máximo global $10$ en $x = -1$"),
         ("respuestas_dia7", r"Comprobación $2:1$")])

# =============================================================================================
# 5. Ninguna respuesta coincide con un oficial de la semana 3
# =============================================================================================
claves_s3 = {r["clave"].strip() for r in C.leer_csv(C.DATOS / "problemas.csv") if r["semana"] == "3"}
for resp in ("1 < x <= 3", "12 | 33 | 2", "2 | 3x - 14 | 3/4", "(1, -6) | 10 | -22"):
    V.ok(resp not in claves_s3, f"la respuesta «{resp}» no coincide con ninguna clave oficial de la semana 3")

V.fin()
