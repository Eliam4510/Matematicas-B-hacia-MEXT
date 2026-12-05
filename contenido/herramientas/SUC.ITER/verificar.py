"""Verificación de los cálculos y las prácticas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)

a, b, x, p = V.simbolos("a b x p")
f = a*x+b
fijo, = sp.solve(f.subs(x, p)-p, p)
V.igual(fijo, b/(1-a), "punto fijo para a distinto de 1",
        en=("herramienta", r"ap+b=p"))
V.igual(f-fijo, a*(x-fijo), "distancia orientada al punto fijo",
        en=("herramienta", r"f(x)-p=ax"))
n = sp.Symbol("n", integer=True, positive=True)
u = p + a**n*(x-p)
V.igual((f.subs(x, u)-p).subs(b, (1-a)*p), a*(u-p),
        "aplicar una vez a la iteración genérica", en=("herramienta", r"f^{n+1}(x)-p"))
V.igual((f.subs(x, u)-p).subs(b, (1-a)*p), a**(n+1)*(x-p),
        "paso inductivo de la expresión cerrada", en=("herramienta", r"f^n(x)-p=a^n"))
V.igual(u.subs(n, 1), f.subs(b, (1-a)*p), "caso inicial")
V.igual(sp.limit(sp.Rational(-1, 2)**n, n, sp.oo), 0, "con razón negativa de módulo menor que 1 hay convergencia")
distancia_menos_uno = sp.Abs(u.subs(a, -1)-p)
V.ok(sp.simplify(distancia_menos_uno - sp.Abs(x-p)) == 0
     and all(abs((u.subs(a, -1)-p).subs(n, k)) == abs(x-p) for k in range(1, 50)),
     "con razón −1 la distancia al punto fijo vale |x−p| en toda iteración: no se reduce")
V.ok(sp.solve((f.subs(a, 1)-x).subs(b, 2), x) == [], "traslación no nula sin punto fijo")
cuadrado = sp.cancel((x**2-1)/(x-1))
V.igual(cuadrado, x+1, "para x² centrado en su punto fijo 1, (x²−1)/(x−1) = x+1")
V.ok(sp.diff(cuadrado, x) != 0, "ese cociente depende de x: no hay una razón constante")
a2 = f.subs(x, f)
a3 = f.subs(x, a2)
escalada3 = a**2*(f + b/a + b/a**2)
V.igual(escalada3, a3, "para el añadido constante, el cambio de escala recupera la tercera aplicación")
v = sp.Symbol("v", real=True)
V.igual((a*p+v-p) - (a*p+b-p), v-b,
     "dos pasos con el mismo multiplicador solo pueden compartir punto fijo si sus añadidos son iguales")
V.fin()
