import random
import re
import sys
from fractions import Fraction
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
sys.path.insert(0, str(RAIZ / "scripts"))
from verif import Item, sp  # noqa: E402

V = Item(__file__)




x, y = V.simbolos("x y")
r, R, d = sp.symbols("r R d", positive=True)
primera = x**2+y**2-r**2
segunda = (x-d)**2+y**2-R**2
corte = sp.solve(segunda-primera, x)[0]
radicando = sp.factor(r**2-corte**2)
producto = ((r+R)**2-d**2)*(d**2-(r-R)**2)

A = (r+R)**2-d**2
B = d**2-(r-R)**2
azar = random.Random(2027)


def complejo():
    return complex(azar.uniform(-9, 9), azar.uniform(-9, 9))


# Renglón 1: la condición necesaria vale para tres puntos cualesquiera, también alineados.
def distancias(alineados):
    u, v = complejo(), complejo()
    z = u + azar.uniform(-4, 4)*(v-u) if alineados else complejo()
    return abs(z-u), abs(z-v), abs(u-v)


muestras = [distancias(k % 2 == 0) for k in range(2000)]
V.ok(all(abs(rr-RR) <= dd+1e-9 and dd <= rr+RR+1e-9 for rr, RR, dd in muestras),
     "2000 ternas de puntos, la mitad alineados, cumplen |r−R| ≤ d ≤ r+R",
     en=("herramienta", r"$|r-R|\le d\le r+R$"))

# Renglón 2: el giro con traslación y la abscisa del punto común.
giros_ok = True
for _ in range(200):
    u, v, z1, z2 = complejo(), complejo(), complejo(), complejo()

    def mover(z):
        return (z-u)*(v-u).conjugate()/abs(v-u)

    giros_ok = (giros_ok and abs(mover(u)) < 1e-9 and abs(mover(v)-abs(v-u)) < 1e-9
                and abs(abs(mover(z1)-mover(z2))-abs(z1-z2)) < 1e-9)
V.ok(giros_ok and sp.expand(segunda-primera) == -2*d*x+d**2+r**2-R**2
     and sp.solve(segunda-primera, x) == [(d**2+r**2-R**2)/(2*d)],
     "el giro y la traslación conservan distancias y llevan u a 0 y v a d; restar da x = (d²+r²−R²)/(2d)",
     en=("herramienta", "$x^2+y^2=r^2$ y $(x-d)^2+y^2=R^2$"))

# Renglón 3: y² = AB/(4d²).
V.ok(sp.expand(4*d**2*radicando-producto) == 0 and sp.expand(producto-A*B) == 0
     and sp.simplify(r**2-corte**2-A*B/(4*d**2)) == 0
     and sp.expand((2*d*r)**2-(d**2+r**2-R**2)**2-A*B) == 0,
     "la altura al cuadrado es AB/(4d²) y 4d²r² − (d²+r²−R²)² = AB",
     en=("herramienta", r"y^2=r^2-x^2=\dfrac{AB}{4d^2}"))

# Renglón 4: factorización de A y de B.
V.ok(sp.expand(A-(r+R-d)*(r+R+d)) == 0 and sp.expand(B-(d+R-r)*(d+r-R)) == 0
     and sp.expand((d+R-r)+(d+r-R)-2*d) == 0
     and sp.expand((d+R-r)-(d-(r-R))) == 0 and sp.expand((d+r-R)-(d-(R-r))) == 0,
     "A y B se factorizan en dos factores lineales; los de B suman 2d",
     en=[("herramienta", r"A=(r+R-d)(r+R+d)"), ("herramienta", r"B=(d+R-r)(d+r-R)")])

# Renglones 5 y 6: el signo de A, de B y de y², sobre una rejilla exacta que incluye las fronteras.
def signo(n):
    return (n > 0)-(n < 0)


valores = [Fraction(n, 2) for n in range(1, 15)]
rejilla = [(rr, RR, dd) for rr in valores for RR in valores for dd in valores]
signos_ok = nunca_ambos = clasificacion_ok = True
for rr, RR, dd in rejilla:
    Av, Bv = (rr+RR)**2-dd**2, dd**2-(rr-RR)**2
    signos_ok = signos_ok and signo(Av) == signo(rr+RR-dd) and signo(Bv) == signo(dd-abs(rr-RR))
    nunca_ambos = nunca_ambos and not (Av < 0 and Bv < 0)
    esperado = 1 if abs(rr-RR) < dd < rr+RR else 0 if dd in (rr+RR, abs(rr-RR)) else -1
    clasificacion_ok = clasificacion_ok and signo(Av*Bv) == esperado
V.ok(signos_ok, f"A y B tienen el signo de r+R−d y de d−|r−R| en {len(rejilla)} ternas exactas",
     en=("herramienta", "$A>0$, $A=0$ o $A<0$"))
V.ok(nunca_ambos and clasificacion_ok,
     "A y B nunca son negativos a la vez; y² es positivo dentro, nulo en las fronteras y negativo fuera",
     en=("herramienta", "$A$ y $B$ no son negativos a la vez"))

# Renglón 7: cuántos z hay en cada régimen y su simetría respecto de la recta de centros.
cuentas = []
for k in (1, 2, 3, 6, 7):
    soluciones = sp.solve([primera.subs(r, 2), segunda.subs({R: 4, d: k})], (x, y))
    cuentas.append(len(soluciones))
    if len(soluciones) == 2:
        (xa, ya), (xb, yb) = soluciones
        cuentas[-1] = 2 if xa == xb and ya == -yb and ya != 0 else -2
V.ok(cuentas == [0, 1, 2, 1, 0]
     and [sp.sign(radicando.subs({r: 2, R: 4, d: k})) for k in (1, 2, 3, 6, 7)] == [-1, 0, 1, 0, -1],
     "con r=2 y R=4: separación, tangencia interior, secancia simétrica, tangencia exterior y separación",
     en=("herramienta", "$y^2<0$ no tiene solución real"))

# Renglones 8 y 9: dónde queda el punto de contacto (simbólico y sobre la rejilla).
exterior_ok = True
for rr in valores:
    for RR in valores:
        dd = rr+RR
        xe = (dd**2+rr**2-RR**2)/(2*dd)
        exterior_ok = exterior_ok and xe == rr and 0 < xe < dd
V.ok(sp.simplify(corte.subs(d, r+R)-r) == 0 and sp.simplify(radicando.subs(d, r+R)) == 0 and exterior_ok,
     "cota exterior: x = r, la altura es cero y el punto está entre los centros",
     en=("herramienta", "$d=r+R$: $x=r$ e $y=0$"))
interior_ok = True
for rr in valores:
    for RR in valores:
        if rr == RR:
            continue
        dd = abs(rr-RR)
        xi = (dd**2+rr**2-RR**2)/(2*dd)
        if RR > rr:
            interior_ok = interior_ok and xi == -rr and xi < 0 < dd
        else:
            interior_ok = interior_ok and xi == rr and 0 < dd < xi
V.ok(sp.simplify(corte.subs(d, R-r)+r) == 0 and sp.simplify(radicando.subs(d, R-r)) == 0
     and sp.simplify(corte.subs(d, r-R)-r) == 0 and sp.simplify(radicando.subs(d, r-R)) == 0
     and interior_ok,
     "cota interior: x = −r si R > r y x = r si r > R, con el centro de la menor entre el otro centro y el punto común",
     en=("herramienta", "$d=|r-R|$: $x=-r$ si $R>r$"))

# Cuándo no sirve: centros coincidentes y radio nulo.
V.ok(sp.expand(segunda.subs(d, 0)-primera) == r**2-R**2
     and sp.expand(segunda.subs({d: 0, R: r})-primera) == 0
     and sp.expand(segunda.subs({d: 0, R: r+1})-primera) == -2*r-1,
     "centros coincidentes: las ecuaciones difieren en la constante r²−R²; iguales con R=r y contradictorias si no")
raices = sp.solve(primera.subs(r, 0), x)
V.ok(set(raices) == {-sp.I*y, sp.I*y} and sp.solve(sp.im(raices[0]), y) == [0]
     and sp.solve(sp.im(raices[1]), y) == [0]
     and [raiz.subs(y, 0) for raiz in raices] == [0, 0]
     and sp.expand(segunda.subs({x: 0, y: 0})) == d**2-R**2,
     "radio nulo: x²+y²=0 con x e y reales solo da (0, 0), y ese punto cumple la otra condición si y solo si d = R")

figura = (CARPETA / "figuras/tangencias.tex").read_text(encoding="utf8")
V.ok(re.findall(r"\\coordinate \((O|Beta|T)\) at \(([-\d]+),0\)", figura)
     == [("O","0"),("Beta","3"),("T","1"),("O","0"),("Beta","1"),("T","-1")]
     and re.findall(r"\\draw.*circle\[radius=([.\d]+)mm\]", figura)==["4","8","4","8"]
     and [sp.simplify(corte.subs({r:1,R:2,d:k})) for k in [3,1]]==[1,-1],
     "figura: radios a escala, centros y contactos exterior e interior")
rotulos = re.findall(r"\\node\[[^\]]*\] at \((O|Beta|T)\) \{\$(\w)\$\}", figura)
herramienta = (CARPETA / "herramienta.tex").read_text(encoding="utf8")
escala = sp.Rational(re.search(r"x=([.\d]+)mm", figura).group(1))
r_fig, R_fig = [sp.Rational(v)/escala for v in re.findall(r"\\draw.*circle\[radius=([.\d]+)mm\]", figura)[:2]]
d_ext, d_int = [int(v) for _, v in re.findall(r"\\coordinate \(Beta\) at \(([-\d]+),0\)", figura) and
                [("Beta", w) for w in re.findall(r"\\coordinate \(Beta\) at \(([-\d]+),0\)", figura)]]
V.ok(rotulos == [("O","u"),("Beta","v"),("T","z")]*2
     and (r_fig, R_fig) == (1, 2) and d_ext == r_fig+R_fig and d_int == R_fig-r_fig
     and f"$r={r_fig}$ y $R={R_fig}$" in herramienta
     and f"($d={d_ext}=r+R$)" in herramienta and f"($d={d_int}=R-r$)" in herramienta,
     "figura: rótulos u, v y z junto a O, Beta y T; el pie declara r = 1, R = 2, d = 3 = r+R y d = 1 = R−r como el dibujo")
V.fin()
