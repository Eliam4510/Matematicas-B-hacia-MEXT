"""Traductor mínimo de LaTeX matemático a SymPy y comprobador de relaciones.

Lo usa scripts/verif.py para verificar AUTOMÁTICAMENTE las igualdades, desigualdades y
aproximaciones escritas en los .tex. Cubre el subconjunto que aparece en las cuentas del libro:
números (enteros y decimales con punto), letras con subíndice y primas, \\frac \\dfrac \\tfrac,
\\sqrt[n]{}, potencias, \\cdot \\times \\div, producto implícito, paréntesis \\left( \\right),
llaves \\{ \\}, |x| y \\lvert x \\rvert, \\sin \\cos \\tan \\ln \\log_b \\exp, \\pi, e, \\infty, ^\\circ,
\\binom, \\int_a^b … dx, \\left[ F \\right]_a^b, \\sum_{k=a}^{b}, \\mathrm{AB}, letras griegas y la
aplicación de funciones declaradas en el contexto (f(x), f'(x), f''(a)).

Lo que no entiende lanza NoSoportado; el renglón queda «sin verificar» y verificar.py debe cubrirlo
con una comprobación explícita.
"""
import random
import re

import sympy as sp
from sympy.core.function import AppliedUndef


class NoSoportado(Exception):
    pass


GRIEGAS = {"alpha", "beta", "gamma", "delta", "epsilon", "varepsilon", "theta", "vartheta", "lambda", "mu",
           "nu", "xi", "rho", "sigma", "tau", "phi", "varphi", "chi", "psi", "omega", "Delta", "Gamma", "Theta",
           "Lambda", "Sigma", "Phi", "Psi", "Omega", "kappa", "eta", "zeta"}
TRIG = {"sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "cot": sp.cot, "sec": sp.sec, "csc": sp.csc,
        "arcsin": sp.asin, "arccos": sp.acos, "arctan": sp.atan, "sinh": sp.sinh, "cosh": sp.cosh,
        "tanh": sp.tanh, "ln": sp.log, "exp": sp.exp}
LETRAS_FUNCION = set("fghFGH")        # sin contexto, f(…) es función desconocida; a(p + q) es producto

_TOKEN = re.compile(r"""
    (?P<num>\d+(?:\.\d+)?)
  | (?P<cmd>\\[A-Za-z]+)
  | (?P<letra>[A-Za-z])
  | (?P<op>[-+*/^_()\[\]{}|'!,<>=:;])
  | (?P<esp>\s+)
  | (?P<otro>.)
""", re.X | re.S)


def simbolo(nombre):
    return sp.Symbol(nombre, real=True)


def preprocesar(tex):
    s = tex
    s = s.replace("−", "-").replace("·", r"\cdot ").replace("×", r"\times ").replace("≈", r"\approx ")
    s = s.replace("≠", r"\neq ").replace("≤", r"\le ").replace("≥", r"\ge ").replace("…", r"\dots ")
    s = re.sub(r"\\(?:left|right|bigl|bigr|Bigl|Bigr|biggl|biggr|big|Big|bigg|Bigg|displaystyle|textstyle|limits|nolimits)(?![A-Za-z])", " ", s)
    s = re.sub(r"\\mathrel\{\}", " ", s)
    s = re.sub(r"\\(?:,|;|!|:|\s)", " ", s)
    s = s.replace("~", " ")
    s = re.sub(r"\\mathrm\{d\}", "d", s)
    s = s.replace(r"\{", "(").replace(r"\}", ")").replace(r"\lbrace", "(").replace(r"\rbrace", ")")
    s = s.replace(r"\lvert", "|").replace(r"\rvert", "|").replace(r"\vert", "|").replace(r"\|", "|")
    s = s.replace(r"\lbrack", "[").replace(r"\rbrack", "]")
    s = re.sub(r"\\(?:dfrac|tfrac|cfrac)(?![A-Za-z])", r"\\frac", s)
    s = re.sub(r"\\dbinom(?![A-Za-z])", r"\\binom", s)
    s = re.sub(r"\\(?:leq|leqq|leqslant)(?![A-Za-z])", r"\\le", s)
    s = re.sub(r"\\(?:geq|geqq|geqslant)(?![A-Za-z])", r"\\ge", s)
    s = re.sub(r"\\ne(?![A-Za-z])", r"\\neq", s)
    s = re.sub(r"\\(?:fallingdotseq|simeq)(?![A-Za-z])", r"\\approx", s)
    return s


def tokens(tex):
    res = []
    for m in _TOKEN.finditer(tex):
        tipo = m.lastgroup
        if tipo == "esp":
            continue
        res.append((tipo, m.group()))
    return res


class Parser:
    def __init__(self, toks, ctx):
        self.t = toks
        self.i = 0
        self.ctx = ctx or {}
        self.en_abs = 0

    # -------------------------------------------------------------- utilidades
    def mirar(self, k=0):
        j = self.i + k
        return self.t[j] if j < len(self.t) else ("fin", "")

    def tomar(self, valor=None):
        tok = self.mirar()
        if valor is not None and tok[1] != valor:
            raise NoSoportado(f"se esperaba «{valor}» y hay «{tok[1]}»")
        self.i += 1
        return tok

    def fin(self):
        return self.i >= len(self.t)

    def grupo(self):
        """{…} o un solo token (argumento de \\frac 1 2, exponente, subíndice)."""
        tipo, v = self.mirar()
        if v == "{":
            self.tomar("{")
            e = self.expr()
            self.tomar("}")
            return e
        if tipo == "num":
            self.tomar()
            if len(v) > 1 and "." not in v:          # x^23 = x^2·3: solo la primera cifra
                self.t.insert(self.i, ("num", v[1:]))
                v = v[0]
            return sp.Rational(v)
        return self.atomo()

    def texto_grupo(self):
        self.tomar("{")
        prof, partes = 1, []
        while True:
            tipo, v = self.tomar()
            if tipo == "fin":
                raise NoSoportado("llave sin cerrar")
            if v == "{":
                prof += 1
            elif v == "}":
                prof -= 1
                if prof == 0:
                    break
            partes.append(v)
        return "".join(partes)

    def inicia_factor(self):
        tipo, v = self.mirar()
        if tipo in ("num", "letra"):
            return True
        if v in ("(", "[", "{"):
            return True
        if v == "|":
            return self.en_abs == 0
        if tipo == "cmd":
            nombre = v[1:]
            return nombre in GRIEGAS or nombre in TRIG or nombre in {
                "frac", "sqrt", "pi", "infty", "log", "binom", "int", "sum", "mathrm", "text", "mathit",
                "operatorname", "prod", "e"}
        return False

    # -------------------------------------------------------------- gramática
    def expr(self):
        tipo, v = self.mirar()
        signo = 1
        if v in ("+", "-"):
            self.tomar()
            signo = -1 if v == "-" else 1
        e = signo * self.termino()
        while True:
            tipo, v = self.mirar()
            if v == "+":
                self.tomar()
                e = e + self.termino()
            elif v == "-":
                self.tomar()
                e = e - self.termino()
            elif v == r"\pm" or v == r"\mp":
                raise NoSoportado("±")
            else:
                return e

    def termino(self):
        e = self.factor()
        while True:
            tipo, v = self.mirar()
            if v in (r"\cdot", r"\times", "*"):
                self.tomar()
                e = e * self.factor()
            elif v in ("/", r"\div"):
                self.tomar()
                e = e / self.factor()
            elif self.inicia_factor():
                e = e * self.factor()
            else:
                return e

    def factor(self):
        tipo, v = self.mirar()
        if v == "-":
            self.tomar()
            return -self.factor()
        if v == "+":
            self.tomar()
            return self.factor()
        return self.potencia()

    def potencia(self):
        base = self.postfijo()
        tipo, v = self.mirar()
        if v == "^":
            self.tomar()
            if self.mirar()[1] == r"\circ":
                self.tomar()
                return base * sp.pi / 180
            if self.mirar()[1] == "{" and self.mirar(1)[1] == r"\circ" and self.mirar(2)[1] == "}":
                self.i += 3
                return base * sp.pi / 180
            exp = self.grupo()
            return base ** exp
        return base

    def postfijo(self):
        e = self.atomo()
        while self.mirar()[1] == "!":
            self.tomar()
            e = sp.factorial(e)
        return e

    def argumento_funcion(self):
        if self.mirar()[1] == "(":
            self.tomar("(")
            e = self.expr()
            self.tomar(")")
            return e
        # \sin 2\theta, \sin\dfrac{\pi}{3}, \log_2 x: producto sin funciones
        e = self.factor()
        while self.inicia_factor():
            tipo, v = self.mirar()
            if tipo == "cmd" and (v[1:] in TRIG or v[1:] == "log"):
                break
            e = e * self.factor()
        return e

    def atomo(self):
        tipo, v = self.mirar()
        if tipo == "fin":
            raise NoSoportado("expresión incompleta")
        if tipo == "num":
            self.tomar()
            return sp.Rational(v)
        if v == "(":
            self.tomar()
            e = self.expr()
            self.tomar(")")
            return e
        if v == "{":
            self.tomar()
            e = self.expr()
            self.tomar("}")
            return e
        if v == "[":
            self.tomar()
            e = self.expr()
            self.tomar("]")
            if self.mirar()[1] == "_":                 # [F]_a^b
                self.tomar()
                a = self.grupo()
                self.tomar("^")
                b = self.grupo()
                var = self.variable_de(e)
                return e.subs(var, b) - e.subs(var, a)
            return e
        if v == "|":
            self.tomar()
            self.en_abs += 1
            e = self.expr()
            self.en_abs -= 1
            self.tomar("|")
            return sp.Abs(e)
        if tipo == "letra":
            return self.letra()
        if tipo == "cmd":
            return self.comando()
        raise NoSoportado(f"símbolo no soportado «{v}»")

    def variable_de(self, e):
        if "_var" in self.ctx:
            return self.ctx["_var"]
        libres = e.free_symbols
        for nombre in ("x", "t", "u", "s", "theta", "y"):
            if simbolo(nombre) in libres:
                return simbolo(nombre)
        raise NoSoportado("no se sabe la variable de [F]_a^b")

    def letra(self):
        _, nombre = self.tomar()
        if self.mirar()[1] == "_":
            self.tomar()
            if self.mirar()[1] == "{":
                sub = self.texto_grupo()
            else:
                sub = self.tomar()[1]
            nombre = f"{nombre}_{sub}"
        primas = 0
        while self.mirar()[1] == "'":
            self.tomar()
            primas += 1
        valor = self.ctx.get(nombre)
        es_funcion = isinstance(valor, sp.Lambda)
        if self.mirar()[1] == "(" and (es_funcion or (valor is None and nombre in LETRAS_FUNCION) or primas):
            self.tomar("(")
            args = [self.expr()]
            while self.mirar()[1] == ",":
                self.tomar()
                args.append(self.expr())
            self.tomar(")")
            if es_funcion:
                return self.aplicar(valor, args, primas)
            if primas:
                fun = sp.Function(nombre)
                if len(args) != 1:
                    raise NoSoportado("derivada de función de varias variables")
                d = sp.Dummy("t")
                return sp.Subs(sp.diff(fun(d), d, primas), d, args[0])
            return sp.Function(nombre)(*args)
        if es_funcion:
            var = valor.variables[0]
            cuerpo = sp.diff(valor.expr, var, primas) if primas else valor.expr
            return cuerpo
        if primas:
            raise NoSoportado(f"{nombre}' sin función declarada")
        if nombre == "e" and "e" not in self.ctx:
            return sp.E
        if nombre == "i" and "i" not in self.ctx:
            return sp.I
        return simbolo(nombre)

    def aplicar(self, lam, args, primas):
        vars_ = lam.variables
        if len(vars_) != len(args):
            raise NoSoportado("número de argumentos")
        cuerpo = lam.expr
        if primas:
            cuerpo = sp.diff(cuerpo, vars_[0], primas)
        return cuerpo.subs(dict(zip(vars_, args)), simultaneous=True)

    def comando(self):
        _, v = self.tomar()
        nombre = v[1:]
        if nombre == "frac":
            num = self.grupo()
            den = self.grupo()
            return num / den
        if nombre == "sqrt":
            if self.mirar()[1] == "[":
                self.tomar("[")
                n = self.expr()
                self.tomar("]")
                return sp.root(self.grupo(), n)
            return sp.sqrt(self.grupo())
        if nombre == "binom":
            n = self.grupo()
            k = self.grupo()
            return sp.binomial(n, k)
        if nombre == "pi":
            return sp.pi
        if nombre == "infty":
            return sp.oo
        if nombre in GRIEGAS:
            return simbolo(nombre)
        if nombre in ("mathrm", "text", "mathit", "mathbf", "operatorname"):
            contenido = re.sub(r"\s+", "", self.texto_grupo())
            if nombre == "operatorname" or not re.fullmatch(r"[A-Za-z]+", contenido):
                raise NoSoportado(f"\\{nombre}{{{contenido}}}")
            return simbolo(contenido)
        if nombre in TRIG or nombre == "log":
            base = None
            if nombre == "log" and self.mirar()[1] == "_":
                self.tomar()
                base = self.grupo()
            potencia = None
            if self.mirar()[1] == "^":
                self.tomar()
                potencia = self.grupo()
                if potencia == -1:
                    raise NoSoportado("función inversa con ^{-1}")
            arg = self.argumento_funcion()
            if nombre == "log":
                val = sp.log(arg, base) if base is not None else sp.log(arg)
            else:
                val = TRIG[nombre](arg)
            return val ** potencia if potencia is not None else val
        if nombre == "int":
            return self.integral()
        if nombre in ("sum", "prod"):
            return self.suma(nombre)
        raise NoSoportado(f"\\{nombre}")

    def integral(self):
        if self.mirar()[1] != "_":
            raise NoSoportado("integral indefinida")
        self.tomar("_")
        a = self.grupo()
        self.tomar("^")
        b = self.grupo()
        # el integrando llega hasta «d<letra>» en el mismo nivel
        prof, j = 0, self.i
        while j < len(self.t) - 1:
            tipo, v = self.t[j]
            if v in ("(", "[", "{"):
                prof += 1
            elif v in (")", "]", "}"):
                prof -= 1
                if prof < 0:
                    break
            elif prof == 0 and tipo == "letra" and v == "d" and self.t[j + 1][0] == "letra":
                break
            j += 1
        else:
            raise NoSoportado("integral sin dx")
        if self.t[j][1] != "d":
            raise NoSoportado("integral sin dx")
        sub = Parser(self.t[self.i:j], self.ctx)
        integrando = sub.expr()
        if not sub.fin():
            raise NoSoportado("integrando")
        var = simbolo(self.t[j + 1][1])
        self.i = j + 2
        return sp.integrate(integrando, (var, a, b))

    def suma(self, nombre):
        self.tomar("_")
        self.tomar("{")
        _, var = self.tomar()
        self.tomar("=")
        ini = self.expr()
        self.tomar("}")
        self.tomar("^")
        fin_ = self.grupo()
        cuerpo = self.termino()
        k = simbolo(var)
        k_ent = sp.Symbol(var, integer=True)
        cuerpo = cuerpo.subs(k, k_ent)
        if nombre == "sum":
            return sp.summation(cuerpo, (k_ent, ini, fin_))
        return sp.product(cuerpo, (k_ent, ini, fin_))


def a_sympy(tex, ctx=None):
    """Convierte una expresión LaTeX (sin relaciones) en SymPy, con los valores del contexto."""
    toks = tokens(preprocesar(tex))
    if not toks:
        raise NoSoportado("vacío")
    p = Parser(toks, ctx)
    e = p.expr()
    if not p.fin():
        raise NoSoportado(f"sobra «{''.join(v for _, v in toks[p.i:p.i + 6])}»")
    return sustituir(e, ctx)


def sustituir(e, ctx):
    if not ctx:
        return e
    valores = {simbolo(k): v for k, v in ctx.items() if not k.startswith("_") and not isinstance(v, sp.Lambda)}
    return e.subs(valores, simultaneous=True) if valores else e


# ---------------------------------------------------------------------------------------------
# Relaciones dentro de una fórmula
# ---------------------------------------------------------------------------------------------
RELACIONES = {"=": "=", "<": "<", ">": ">", r"\le": "≤", r"\ge": "≥", r"\neq": "≠", r"\approx": "≈",
              r"\equiv": "≡"}
EQUIVALENCIAS = {r"\iff", r"\Leftrightarrow", r"\Longleftrightarrow"}
SEPARADORES = {",", ";", ":", r"\quad", r"\qquad", r"\Rightarrow", r"\Longrightarrow", r"\implies", r"\therefore",
               r"\because", r"\colon", r"\text", r"\mbox", r"\textrm", r"\quad", r"\land", r"\lor", r"\wedge",
               r"\vee", r"\hfill", r"\QED", r"\qedsymbol", r"\square"} | EQUIVALENCIAS
NO_VERIFICABLES = {r"\in", r"\notin", r"\subset", r"\subseteq", r"\to", r"\mid", r"\parallel", r"\perp",
                   r"\sim", r"\cong", r"\propto", r"\gg", r"\ll", r"\cdots", r"\dots", r"\ldots", r"\pm",
                   r"\mp", r"\lim", r"\max", r"\min", r"\triangle", r"\angle", r"\overrightarrow", r"\vec",
                   r"\overline", r"\begin", r"\infty"}


def clausulas(tex):
    """Divide una fórmula en cláusulas [(operandos, operadores, conector_previo)] en el nivel 0."""
    s = preprocesar(tex)
    res = []
    operandos, ops, actual = [], [], []
    conector = None
    prof = 0
    toks = list(_TOKEN.finditer(s))
    i = 0
    no_verif = False

    def cerrar():
        nonlocal operandos, ops, actual, no_verif
        operandos.append("".join(actual).strip())
        if any(o for o in operandos):
            res.append({"operandos": operandos, "ops": ops, "conector": conector, "no_verificable": no_verif})
        operandos, ops, actual, no_verif = [], [], [], False

    while i < len(toks):
        m = toks[i]
        tipo, v = m.lastgroup, m.group()
        if v in ("(", "[", "{"):
            prof += 1
        elif v in (")", "]", "}"):
            prof -= 1
        if prof == 0 and (v in RELACIONES or (v == "=" )):
            operandos.append("".join(actual).strip())
            actual = []
            ops.append(RELACIONES.get(v, v))
            i += 1
            continue
        if prof == 0 and (v in SEPARADORES):
            cerrar()
            conector = "⇔" if v in EQUIVALENCIAS else v
            if v in (r"\text", r"\mbox", r"\textrm"):     # saltar el grupo {…}
                j, p2 = i + 1, 0
                while j < len(toks):
                    if toks[j].group() == "{":
                        p2 += 1
                    elif toks[j].group() == "}":
                        p2 -= 1
                        if p2 == 0:
                            break
                    j += 1
                i = j + 1
                continue
            i += 1
            continue
        if v in NO_VERIFICABLES:
            no_verif = True
        actual.append(v if tipo != "esp" else " ")
        i += 1
    cerrar()
    return res


def _es_decimal(tex):
    return re.fullmatch(r"\s*-?\d+\.\d+\s*", tex) is not None


def _decimales(tex):
    m = re.search(r"\.(\d+)", tex)
    return len(m.group(1)) if m else 0


def _cero(d):
    """True si d es idénticamente 0; False si no; None si no se puede decidir."""
    try:
        if d == 0:
            return True
        d2 = sp.simplify(d)
        if d2 == 0:
            return True
        libres = sorted(d2.free_symbols, key=lambda s: s.name)
        if not libres:
            val = complex(sp.N(d2, 30))
            return abs(val) < 1e-20
        # prueba numérica con valores positivos al azar (los símbolos son reales)
        rnd = random.Random(1234)
        for _ in range(4):
            sub = {s: sp.Rational(rnd.randint(110, 370), 100) for s in libres}
            val = complex(sp.N(d2.subs(sub), 30))
            if abs(val) > 1e-15:
                return False
        return True
    except (TypeError, ValueError, ZeroDivisionError, AttributeError, RecursionError):
        # RecursionError: sympy puede recursar sin fin al evaluar derivadas de funciones
        # indefinidas (p. ej. «P'(x_0) = 0» en prosa); eso es «no decidible», no una falla.
        return None


def _nunca_cero(d):
    """True si d ≠ 0 en todos los puntos de prueba (error de álgebra, no una identidad que depende del dominio)."""
    try:
        libres = sorted(d.free_symbols, key=lambda s: s.name)
        rnd = random.Random(4321)
        for _ in range(6):
            sub = {s: sp.Rational(rnd.randint(-370, 370), 100) for s in libres}
            val = complex(sp.N(d.subs(sub), 30))
            if abs(val) < 1e-12:
                return False
        return True
    except Exception:
        return False


def comprobar(op, a_tex, b_tex, ctx, paso_de_cadena=False):
    """Devuelve ('ok'|'falla'|'sin', descripción).

    paso_de_cadena: el par es un paso de transformación (segundo «=» en adelante de A = B = C, o
    continuación \\Sig). Si ambos lados tienen exactamente las mismas variables libres, el paso debe
    ser una identidad: si no lo es, es [FALLA] (p. ej., «x² − 2x + 1 = (x + 1)²»).
    """
    desc = f"{a_tex.strip()} {op} {b_tex.strip()}"
    try:
        A = a_sympy(a_tex, ctx)
        B = a_sympy(b_tex, ctx)
    except NoSoportado as e:
        return "sin", f"{desc}  [no se interpreta: {e}]"
    except Exception as e:                                  # errores de SymPy
        return "sin", f"{desc}  [SymPy: {type(e).__name__}]"
    if any(z.has(sp.Derivative) or z.atoms(AppliedUndef) for z in (A, B)):
        if op == "=" and _cero(A - B) is True:
            return "ok", desc
        return "sin", f"{desc}  [función sin declarar]"
    numerico = not (A.free_symbols or B.free_symbols)
    try:
        if op in ("=", "≡"):
            z = _cero(A - B)
            if z is True:
                return "ok", desc
            if numerico and z is False:
                return "falla", f"{desc}  [{sp.N(A, 8)} ≠ {sp.N(B, 8)}]"
            if paso_de_cadena and z is False and A.free_symbols and A.free_symbols == B.free_symbols \
                    and _nunca_cero(A - B):
                return "falla", f"{desc}  [paso de una cadena de igualdades que no es una identidad]"
            return "sin", desc
        if op == "≈":
            if not numerico:
                return "sin", desc
            n = max(_decimales(a_tex) if _es_decimal(a_tex) else 0, _decimales(b_tex) if _es_decimal(b_tex) else 0)
            tol = 0.5 * 10 ** (-n) + 1e-12 if n else 0.01 * max(1, abs(float(sp.N(B))))
            dif = abs(complex(sp.N(A - B, 20)))
            return ("ok", desc) if dif <= tol else ("falla", f"{desc}  [diferencia {dif:.3g}]")
        if not numerico:
            return "sin", desc
        a, b = float(sp.N(A, 30)), float(sp.N(B, 30))
        verdad = {"<": a < b, ">": a > b, "≤": a <= b, "≥": a >= b, "≠": abs(a - b) > 1e-12}[op]
        return ("ok", desc) if verdad else ("falla", f"{desc}  [{a:.6g} {op} {b:.6g} es falso]")
    except (TypeError, ValueError) as e:
        return "sin", f"{desc}  [{type(e).__name__}]"


def equivalentes(c1, c2, ctx):
    """¿Las ecuaciones L1 = R1 y L2 = R2 son equivalentes (lados proporcionales por una constante ≠ 0)?"""
    try:
        d1 = a_sympy(c1["operandos"][0], ctx) - a_sympy(c1["operandos"][-1], ctx)
        d2 = a_sympy(c2["operandos"][0], ctx) - a_sympy(c2["operandos"][-1], ctx)
    except Exception:
        return None
    if d2 == 0 or d1 == 0:
        return None
    r = sp.simplify(d1 / d2)
    if r.is_number and r != 0:
        return True
    return None


def relaciones_de(tex, ctx, previo=None):
    """Comprueba todas las relaciones de una fórmula.

    previo: último operando de la fórmula anterior (para «\\Sig{= …}», que continúa la cadena).
    Devuelve (lista de (estado, descripción), último operando).
    """
    resultados = []
    ultimo = previo
    cls = clausulas(tex)
    for k, c in enumerate(cls):
        ops, opnds = c["ops"], list(c["operandos"])
        continua = False
        if ops and not opnds[0]:
            if k == 0 and previo:
                opnds[0] = previo          # \Sig{= …}: continúa la cadena del renglón anterior
                continua = True
            else:
                ops, opnds = ops[1:], opnds[1:]   # «grado $\le 2$»: relación sin lado izquierdo, no se comprueba
        if c["no_verificable"] and ops:
            resultados.append(("sin", f"{tex.strip()[:70]}  [relación no verificable automáticamente]"))
        n_igual = sum(1 for o in ops if o == "=")
        for j, op in enumerate(ops):
            a, b = opnds[j], opnds[j + 1]
            if not a or not b:
                resultados.append(("sin", f"{a} {op} {b}  [operando vacío]"))
                continue
            paso = op == "=" and (continua or (n_igual >= 2 and j >= 1))
            resultados.append(comprobar(op, a, b, ctx, paso))
        if c["conector"] == "⇔" and k > 0 and len(ops) == 1 and len(cls[k - 1]["ops"]) == 1 \
                and cls[k - 1]["ops"][0] == "=" and ops[0] == "=":
            eq = equivalentes(cls[k - 1], c, ctx)
            resultados.append(("ok", "equivalencia ⇔") if eq else ("sin", "equivalencia ⇔ no comprobada"))
        if opnds and opnds[-1]:
            ultimo = opnds[-1]
    return resultados, ultimo


def leer_declaraciones(texto, ctx):
    """Aplica una línea «nombre = expr; f(x) = expr» (sintaxis de Python/SymPy) al contexto.

    Devuelve [(nombre, valor)] declarados.
    """
    hechos = []
    for parte in [p.strip() for p in texto.split(";") if p.strip()]:
        if parte == "limpiar":
            for k in [k for k in ctx if not k.startswith("_")]:
                del ctx[k]
            continue
        m = re.fullmatch(r"variable\s+(\w+)", parte)
        if m:
            ctx["_var"] = simbolo(m.group(1))
            continue
        m = re.fullmatch(r"(\w+)\s*\(([\w\s,]+)\)\s*=\s*(.+)", parte)
        if m:
            nombre = m.group(1)
            vars_ = [simbolo(v.strip()) for v in m.group(2).split(",")]
            cuerpo = sympify_real(m.group(3), ctx)
            ctx[nombre] = sp.Lambda(tuple(vars_), cuerpo)
            hechos.append((nombre, ctx[nombre]))
            continue
        m = re.fullmatch(r"(\w+)\s*=\s*(.+)", parte)
        if not m:
            raise ValueError(f"declaración no entendida: «{parte}»")
        ctx[m.group(1)] = sympify_real(m.group(2), ctx)
        hechos.append((m.group(1), ctx[m.group(1)]))
    return hechos


_FUNCIONES_SYMPY = {"sqrt", "Rational", "pi", "E", "I", "oo", "sin", "cos", "tan", "log", "exp", "Abs", "root",
                    "asin", "acos", "atan", "factorial", "binomial", "S", "Integer", "Float", "floor", "ceiling",
                    "Matrix", "diff", "integrate", "simplify", "expand", "factor"}


def sympify_real(texto, ctx):
    loc = {}
    for nombre in set(re.findall(r"[A-Za-z_][A-Za-z_0-9]*", texto)):
        if nombre in _FUNCIONES_SYMPY:
            continue
        if nombre in ctx:
            loc[nombre] = ctx[nombre]
        else:
            loc[nombre] = simbolo(nombre)
    return sp.sympify(texto, locals=loc)
