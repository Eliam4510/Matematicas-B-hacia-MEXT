"""Verificación de un simulacro de la semana 9 (contenido/simulacros/S<n>/verificar.py; ESTANDAR §18).

Los simulacros se resuelven una sola vez y a ciegas: este módulo no imprime
enunciados ni claves, solo el estado de cada comprobación por pregunta.

Uso:

    from verif_simulacro import Simulacro, sp
    V = Simulacro(__file__)
    x = sp.symbols("x")
    # cada pregunta: sus valores recalculados con SymPy, en el orden de sus casillas
    V.clave("1 (1)", [sp.Rational(-1, 3), 3])
    V.ok(condicion, "mensaje que la condición prueba de verdad")
    V.fin()

Comprobaciones automáticas de fin():
  · meta.json: campos obligatorios, puntos que suman el total, casillas y claves de la misma longitud;
  · examen.tex: cada pregunta de meta.json aparece (\\ProblemaSim{P} y, en las cortas, \\PreguntaSim{(k)}) con
    exactamente sus casillas \\casilla{c}, en orden; ni \\cnum ni texto en español;
  · soluciones.tex: un \\SolSim por pregunta, en orden, cada uno con su \\RepasoSim;
  · cada pregunta tiene su V.clave(...) y coincide con clave_py de meta.json; clave_py y clave_tex dicen lo mismo;
  · ninguna clave repite la de un oficial (datos/problemas.csv) ni la de un examen reconstruido del corpus original, si está disponible:
    falla si coincide la clave completa de una corta o un problema largo; aviso si coincide una casilla no trivial;
  · ninguna clave repite la respuesta completa de una práctica del libro (respuestas.tex y respuestas_dia7.tex);
    aviso si una práctica del propio oficial fuente (fuente_adn) comparte valores de la clave, o si una práctica
    ajena contiene la mitad o más de ellos con alguno no trivial. Con «verificar.py --detalle» se nombran las
    prácticas implicadas (revela parte del contenido: no usar antes de resolver el simulacro);
  · en las casillas de orden con letras (f, g, h…), ninguna secuencia de tres letras repite, en el mismo orden,
    la clave del oficial fuente ni una de sus prácticas (una gemela así cuenta como repetición).
"""
import re
import sys
from pathlib import Path

import sympy as sp
from sympy.parsing.sympy_parser import (implicit_multiplication_application, parse_expr,
                                        standard_transformations)

import comun as C
import latexsym as L
from claves_oficiales import _simple

C.consola_utf8()
TRANSF = standard_transformations + (implicit_multiplication_application,)
CAMPOS = ("pregunta", "problema", "tipo", "puntos", "casillas", "clave_tex", "clave_py", "fuente_adn", "tema")
ANIOS_RECONSTRUCCION = ("2021", "2022", "2026", "2027")


def valor_py(texto):
    """Valor SymPy de clave_py («-1/3», «sqrt(3) - 1», «b**2/2», «(1, 3)» para un intervalo o par)."""
    v = parse_expr(texto, transformations=TRANSF, evaluate=True)
    return sp.nsimplify(v) if isinstance(v, sp.Basic) and not v.free_symbols else v


def valor_tex(texto):
    """Interpreta las formas de clave compartidas con el verificador del libro."""
    t = texto.strip().replace(r"\(", "").replace(r"\)", "").strip("$ ")
    t = t.replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac").replace(r"\left", "").replace(r"\right", "")
    t = t.replace(r"\,", "").replace(r"\;", "").replace(r"\ ", "").replace("−", "-")
    try:
        return L.a_sympy(t, {})
    except L.NoSoportado:
        pass
    # El libro también usa pares, intervalos abiertos y listas de valores
    # que latexsym no acepta como una sola expresión.
    for _ in range(4):
        t = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", t)
        t = re.sub(r"\\sqrt\[(\d+)\]\{([^{}]*)\}", r"((\2)**(1/(\1)))", t)
        t = re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", t)
    t = re.sub(r"\\sqrt(\d)", r"sqrt(\1)", t)
    t = t.replace(r"\pi", "pi").replace(r"\cdot", "*").replace(r"\times", "*").replace(r"\log", "log")
    t = t.replace(r"\ln", "log").replace(r"\sin", "sin").replace(r"\cos", "cos").replace(r"\tan", "tan")
    t = t.replace("^", "**").replace("{", "(").replace("}", ")")
    if "\\" in t:
        return None
    try:
        return valor_py(t)
    except Exception:
        return None


def iguales(a, b):
    try:
        secuencia = (tuple, sp.Tuple)
        if isinstance(a, secuencia) or isinstance(b, secuencia):
            return isinstance(a, secuencia) and isinstance(b, secuencia) and len(a) == len(b) and \
                all(iguales(x, y) for x, y in zip(a, b))
        a, b = sp.sympify(a), sp.sympify(b)
        if a == b:
            return True
        # Las dos entradas usan generadores de símbolos distintos. El nombre
        # de la variable de la casilla, no su origen, determina su identidad.
        simbolos = {s: sp.Symbol(s.name) for s in a.free_symbols | b.free_symbols}
        return sp.simplify(a.xreplace(simbolos) - b.xreplace(simbolos)) == 0
    except Exception:
        return str(a) == str(b)


def claves_ajenas():
    """Formas canónicas y variantes legibles de las claves del corpus y de las reconstrucciones."""
    claves = []
    for fila in C.leer_csv(C.DATOS / "problemas.csv"):
        canonica = [valor_tex(x) for x in fila["clave"].split(" | ") if x.strip()]
        if canonica:
            claves.append((fila["id"], canonica))
        # Se añade también la comparación numérica del texto crudo si este
        # aporta una variante que la clave normalizada no representa.
        lineas = [x for x in fila["respuesta_oficial"].split("<br>") if x.strip() and not x.strip().startswith("Puntuaci")]
        alternativa = [_simple(x) for x in lineas]
        if alternativa and alternativa != canonica:
            claves.append((fila["id"], alternativa))
    ruta = C.MATEMATICAS / "Matematicas_B" / "Math_B.CSV"
    if ruta.exists():
        for fila in C.leer_csv(ruta):
            if fila["MEXT_Year"] in ANIOS_RECONSTRUCCION:
                lineas = [re.sub(r"^\s*\[\d+\]\s*", "", x) for x in fila["Answer"].split("<br>") if x.strip()]
                valores = []
                for linea in lineas:
                    v = _simple(linea)
                    valores.append(v if v is not None else valor_tex(linea))
                claves.append((f"R{fila['MEXT_Year']}-{fila['Problem']}", valores))
    # Claves de las reconstrucciones del libro: el cotejo no depende del corpus de fuera del repositorio.
    import reconstrucciones as R
    for fila in R.leer():
        canonica = [valor_tex(x) for x in R.clave(fila)]
        if canonica:
            claves.append((fila["id"], canonica))
    return claves


def _valores_respuesta(cuerpo):
    """Valores de un \\Respuesta: los \\Valor{n}{…} o, si no hay, el lado derecho de cada fórmula."""
    from verif import _grupo
    crudos = []
    i = cuerpo.find(r"\Valor")
    while i >= 0:
        try:
            _, j = _grupo(cuerpo, i + len(r"\Valor"))
            v, j = _grupo(cuerpo, j)
        except ValueError:
            break
        crudos.append(v)
        i = cuerpo.find(r"\Valor", j)
    if not crudos:
        crudos = re.findall(r"\$([^$]+)\$|\\\((.+?)\\\)", cuerpo)
        crudos = [a or b for a, b in crudos]
    valores = []
    for c in crudos:
        for parte in re.split(r",\s*(?![^()\[\]{}]*[)\]}])", c.strip("$ ")):
            lado = re.split(r"(?<![<>!\\])=", parte)[-1]
            v = valor_tex(lado)
            if isinstance(v, (sp.Basic, tuple)) and not isinstance(v, sp.Rel):
                valores.append(v)
    return valores


def respuestas_practica():
    """Respuestas impresas en las prácticas del libro: [(origen, [valores])].

    Origen «<ID>#k (tipo)»: el k-ésimo \\Respuesta del archivo de respuestas de un oficial, de una reconstrucción
    o de un día 7."""
    from verif import _grupo, _opcional, _sin_comentarios
    fuentes = (sorted(C.OFICIALES.glob("*/respuestas.tex")) + sorted(C.SEMANAS.glob("*/respuestas_dia7.tex"))
               + sorted(C.RECONSTRUCCIONES.glob("*/respuestas.tex")))
    res = []
    for ruta in fuentes:
        texto = _sin_comentarios(ruta.read_text(encoding="utf-8"))
        tipos = [(m.start(), m.group(1)) for m in re.finditer(r"\\begin\{SolucionPractica\}\{([^}]*)\}", texto)]
        for k, m in enumerate(re.finditer(r"\\Respuesta(?![A-Za-z])", texto), 1):
            try:
                _, j = _opcional(texto, m.end())
                cuerpo, _ = _grupo(texto, j)
            except ValueError:
                continue
            valores = _valores_respuesta(cuerpo)
            if valores:
                tipo = next((t for p, t in reversed(tipos) if p < m.start()), "")
                res.append((f"{ruta.parent.name}#{k}" + (f" ({tipo})" if tipo else ""), valores))
    return res


def _num(v):
    """Valor numérico complejo de v (o None si tiene símbolos o no es una expresión)."""
    try:
        if isinstance(v, sp.Basic) and v.is_number:
            return complex(sp.N(v, 15))
    except (TypeError, ValueError):
        pass
    return None


def _igual_rapido(v, nv, x, nx):
    """iguales(v, x) con atajo numérico: los números se comparan por su valor, sin simplificar."""
    if nv is not None or nx is not None:
        return nv is not None and nx is not None and abs(nv - nx) <= 1e-9 * max(1.0, abs(nv))
    return iguales(v, x)


def _no_trivial(v):
    """Un valor cuya coincidencia no es casual: no entero o de valor absoluto mayor que 10."""
    try:
        return isinstance(v, sp.Basic) and v.is_number and (abs(v) > 10 or not v.is_integer)
    except TypeError:
        return False


def _letra(v):
    """Nombre de la función o letra que ocupa una casilla de orden («g», «g'(x)», «g(x)»); None si no lo es."""
    try:
        if isinstance(v, sp.Symbol) and len(v.name) <= 2:
            return v.name
        if isinstance(v, sp.core.function.AppliedUndef):
            return v.func.__name__
        if isinstance(v, (sp.Subs, sp.Derivative)):
            return _letra(v.expr)
    except Exception:
        pass
    return None


def _ventanas(letras, k=3):
    return {tuple(letras[i:i + k]) for i in range(len(letras) - k + 1)}


def _comun(v):
    """Enteros pequeños que aparecen en casi cualquier práctica."""
    try:
        return isinstance(v, sp.Basic) and v.is_number and v.is_integer and abs(v) <= 2
    except TypeError:
        return False


class Simulacro:
    def __init__(self, ruta_verificar):
        self.carpeta = Path(ruta_verificar).resolve().parent
        self.id = self.carpeta.name
        if not re.fullmatch(r"S[1-6]", self.id):
            raise SystemExit(f"[FALLA] {self.id}: la carpeta de un simulacro se llama S1 … S6")
        self.meta = C.leer_json(self.carpeta / "meta.json", {}) or {}
        self.preguntas = self.meta.get("preguntas") or []
        self.por_id = {q.get("pregunta"): q for q in self.preguntas}
        self.calculadas = {}
        self.n_ok, self.fallas, self.avisos = 0, [], []
        print(f"== Verificación del simulacro {self.id} (sin contenido) ==")

    def _falla(self, msg):
        self.fallas.append(msg)
        print(f"[FALLA] {msg}")

    def ok(self, cond, msg):
        if cond:
            self.n_ok += 1
        else:
            self._falla(msg)

    def clave(self, pregunta, valores):
        """Valores recalculados de la pregunta, en el orden de sus casillas."""
        q = self.por_id.get(pregunta)
        if q is None:
            self._falla(f"V.clave: la pregunta «{pregunta}» no está en meta.json")
            return
        self.calculadas[pregunta] = list(valores)
        if len(valores) != len(q.get("clave_py") or []):
            self._falla(f"{pregunta}: V.clave da {len(valores)} valores y meta.json tiene "
                        f"{len(q.get('clave_py') or [])} casillas")
            return
        fallas_antes = len(self.fallas)
        for k, (v, c) in enumerate(zip(valores, q["clave_py"]), start=1):
            try:
                ok = iguales(v, valor_py(c))
            except Exception as e:
                self._falla(f"{pregunta}, casilla {k}: clave_py no se puede leer ({type(e).__name__})")
                continue
            self.ok(ok, f"{pregunta}, casilla {k}: el valor recalculado no coincide con clave_py")
        if len(self.fallas) == fallas_antes:
            print(f"[OK] {pregunta}: clave recalculada")
        else:
            print(f"[--] {pregunta}: revisar")

    # ------------------------------------------------------------------ comprobaciones de fin()
    def _meta(self):
        m = self.meta
        self.ok(m.get("simulacro") == int(self.id[1]), "meta.json: «simulacro» no es el número de la carpeta")
        self.ok(m.get("estado") in ("borrador", "terminado"), "meta.json: «estado» debe ser borrador o terminado")
        self.ok(int(m.get("tiempo_min") or 0) == 60, "meta.json: «tiempo_min» debe ser 60")
        self.ok(bool(self.preguntas), "meta.json: no hay preguntas")
        self.ok(isinstance(m.get("unidades_por_problema", False), bool),
                "meta.json: «unidades_por_problema» debe ser booleano")
        for q in self.preguntas:
            faltan = [c for c in CAMPOS if c not in q or q[c] in (None, "", [])]
            self.ok(not faltan, f"meta.json, {q.get('pregunta')}: faltan {', '.join(faltan)}")
            n = len(q.get("casillas") or [])
            self.ok(n == len(q.get("clave_tex") or []) == len(q.get("clave_py") or []),
                    f"meta.json, {q.get('pregunta')}: casillas, clave_tex y clave_py no tienen la misma longitud")
            for k, (ct, cp) in enumerate(zip(q.get("clave_tex") or [], q.get("clave_py") or []), start=1):
                vt = valor_tex(ct)
                if vt is None:
                    self.avisos.append(f"{q.get('pregunta')}, casilla {k}: clave_tex no se pudo leer; "
                                       f"compárala a mano con clave_py")
                else:
                    try:
                        self.ok(iguales(vt, valor_py(cp)),
                                f"meta.json, {q.get('pregunta')}, casilla {k}: clave_tex y clave_py no coinciden")
                    except Exception:
                        self._falla(f"meta.json, {q.get('pregunta')}, casilla {k}: clave_py no se puede leer")
        total = sum(float(q.get("puntos") or 0) for q in self.preguntas)
        self.ok(abs(total - float(m.get("puntos_total") or 100)) < 1e-9,
                f"meta.json: los puntos suman {total:g} y el total es {m.get('puntos_total') or 100}")
        ids = [q.get("pregunta") for q in self.preguntas]
        self.ok(len(ids) == len(set(ids)), "meta.json: hay preguntas repetidas")

    def _examen(self):
        ruta = self.carpeta / "examen.tex"
        if not ruta.exists():
            self._falla("falta examen.tex")
            return
        tex = "\n".join(re.sub(r"(?<!\\)%.*", "", ln) for ln in ruta.read_text(encoding="utf-8").splitlines())
        self.ok(r"\cnum" not in tex, r"examen.tex: usa \cnum (en el cuadernillo van \casilla)")
        espanol = re.findall(r"[áéíóúñ¿¡]", re.sub(r"\$[^$]*\$", "", tex))
        self.ok(not espanol, "examen.tex: hay letras del español (el cuadernillo va en inglés)")
        # trozos por problema y por pregunta corta
        trozos = re.split(r"(\\ProblemaSim\*?\{[^}]*\}|\\PreguntaSim\*?\{[^}]*\})", tex)
        actual_p, actual_q, casillas = None, None, {}
        for tr in trozos:
            mp = re.fullmatch(r"\\ProblemaSim\*?\{([^}]*)\}", tr)
            mq = re.fullmatch(r"\\PreguntaSim\*?\{\(([^}]*)\)\}", tr)
            if mp:
                actual_p, actual_q = mp.group(1).strip(), None
                casillas.setdefault(actual_p, [])
            elif mq:
                actual_q = f"{actual_p} ({mq.group(1).strip()})"
                casillas.setdefault(actual_q, [])
            elif actual_p is not None:
                clave = actual_q or actual_p
                casillas.setdefault(clave, []).extend(re.findall(r"\\casilla\{([^}]*)\}", tr))
        for q in self.preguntas:
            pid = q.get("pregunta")
            self.ok(pid in casillas, f"examen.tex: no aparece la pregunta {pid}")
            if pid in casillas:
                self.ok(casillas[pid] == list(q.get("casillas") or []),
                        f"examen.tex, {pid}: las casillas del cuadernillo no son las de meta.json, en orden")
        sobran = [k for k, v in casillas.items() if v and k not in self.por_id]
        self.ok(not sobran, f"examen.tex: preguntas con casillas que no están en meta.json: {', '.join(sobran)}")

    def _soluciones(self):
        ruta = self.carpeta / "soluciones.tex"
        if not ruta.exists():
            self._falla("falta soluciones.tex")
            return
        tex = ruta.read_text(encoding="utf-8")
        secciones = re.split(r"\\SolSim\{", tex)[1:]
        ids = [s.split("}", 1)[0].strip() for s in secciones]
        self.ok(ids == [q.get("pregunta") for q in self.preguntas],
                "soluciones.tex: los \\SolSim no son las preguntas de meta.json, en orden")
        for pid, s in zip(ids, secciones):
            self.ok(r"\RepasoSim" in s, f"soluciones.tex, {pid}: falta \\RepasoSim (qué repasar en el libro)")

    def _ajenas(self):
        ajenas = claves_ajenas()
        grupos = {}
        for q in self.preguntas:
            try:
                vals = [valor_py(c) for c in q.get("clave_py") or []]
            except Exception:
                continue
            if q.get("tipo") == "larga" or self.meta.get("unidades_por_problema") is True:
                grupo = ("problema", q.get("problema"))
            else:
                grupo = ("pregunta", q.get("pregunta"))
            grupos.setdefault(grupo, []).extend(vals)
            for v in vals:
                if isinstance(v, sp.Basic) and v.is_number and (abs(v) > 10 or not v.is_integer):
                    iguales_a = {o for o, otros in ajenas if any(x is not None and iguales(v, x) for x in otros)}
                    if iguales_a:
                        self.avisos.append(f"{q.get('pregunta')}: una casilla repite un valor de "
                                           f"{len(iguales_a)} entradas del corpus (aviso)")
        for (tipo, nombre), vals in grupos.items():
            coincidencias = {
                origen for origen, otros in ajenas
                if vals and len(otros) == len(vals) and all(o is not None for o in otros)
                and all(iguales(v, o) for v, o in zip(vals, otros))
            }
            self.ok(not coincidencias,
                    f"{tipo} {nombre}: la clave completa coincide con {len(coincidencias)} entradas del corpus")
        self._practicas(grupos, ajenas)

    def _practicas(self, grupos, ajenas_corpus=()):
        """Cotejo con las respuestas de práctica del libro (una práctica puede reproducir una clave).

        · Falla si la clave completa de una unidad coincide con la respuesta completa de una práctica, salvo
          cuando la unidad es un único entero pequeño (|v| ≤ 10).
        · Aviso si una práctica del propio oficial fuente (fuente_adn) contiene un valor de la clave que no sea
          un entero común (|v| ≤ 2): es la coincidencia que delata una configuración repetida.
        · Aviso si otra práctica contiene al menos la mitad de los valores distintos de la unidad (no menos de
          dos) y entre ellos hay uno no trivial (no entero o |v| > 10). Las coincidencias de enteros pequeños
          en prácticas ajenas son casuales y no se señalan.
        Con --detalle se imprimen las prácticas implicadas (revela parte del contenido)."""
        practicas = [(o, otros, [_num(x) for x in otros]) for o, otros in respuestas_practica()]
        detalle = "--detalle" in sys.argv
        fuentes = {}
        for q in self.preguntas:
            if q.get("tipo") == "larga" or self.meta.get("unidades_por_problema") is True:
                grupo = ("problema", q.get("problema"))
            else:
                grupo = ("pregunta", q.get("pregunta"))
            if q.get("fuente_adn"):
                fuentes.setdefault(grupo, set()).add(str(q["fuente_adn"]))
        cerca = lambda a, b: abs(a - b) <= 1e-9 * max(1.0, abs(a))
        for (tipo, nombre), vals in grupos.items():
            nvals = [_num(v) for v in vals]
            completa = {
                o for o, otros, nx in practicas
                if vals and len(otros) == len(vals)
                and all(_igual_rapido(v, a, x, b) for v, a, x, b in zip(vals, nvals, otros, nx))
            }
            trivial = len(vals) == 1 and nvals[0] is not None and not _no_trivial(vals[0])
            self.ok(trivial or not completa,
                    f"{tipo} {nombre}: la clave completa coincide con {len(completa)} respuestas de práctica del libro"
                    + (f" [{', '.join(sorted(completa))}]" if detalle and completa else ""))
            unicos = []
            for v, a in zip(vals, nvals):
                if a is not None and not any(cerca(a, b) for _, b in unicos):
                    unicos.append((v, a))
            propias, ajenas = set(), set()
            fuente = fuentes.get((tipo, nombre), set())
            for o, otros, nx in practicas:
                if o in completa:
                    continue
                presentes = [b for b in nx if b is not None]
                comunes = [v for v, a in unicos if any(cerca(a, b) for b in presentes)]
                if o.split("#")[0] in fuente:
                    if any(not _comun(c) for c in comunes):
                        propias.add(o)
                elif len(comunes) >= max(2, -(-len(unicos) // 2)) and any(_no_trivial(c) for c in comunes):
                    ajenas.add(o)
            if propias:
                self.avisos.append(f"{tipo} {nombre}: {len(propias)} prácticas del propio oficial fuente comparten "
                                   "valores de la clave; comprobar que no es la misma configuración"
                                   + (f" [{', '.join(sorted(propias))}]" if detalle else ""))
            if ajenas:
                self.avisos.append(f"{tipo} {nombre}: {len(ajenas)} prácticas de otros oficiales contienen la mitad o "
                                   "más de los valores de la clave (aviso)"
                                   + (f" [{', '.join(sorted(ajenas))}]" if detalle else ""))
            # Casillas de orden con letras (f, g, h, …): una secuencia de tres letras que aparece, en el mismo
            # orden, en la clave del oficial fuente o en una de sus prácticas delata la misma configuración.
            letras = [l for l in (_letra(v) for v in vals) if l]
            if len(letras) >= 3 and fuente:
                propia = _ventanas(letras)
                origenes = [o for o, otros, _ in practicas if o.split("#")[0] in fuente] +                            [o for o, otros in ajenas_corpus if o in fuente]
                fuentes_letras = [(o, otros) for o, otros, _ in practicas if o.split("#")[0] in fuente] +                                  [(o, otros) for o, otros in ajenas_corpus if o in fuente]
                repetidas = {o for o, otros in fuentes_letras
                             if propia & _ventanas([l for l in (_letra(x) for x in otros if x is not None) if l])}
                self.ok(not repetidas,
                        f"{tipo} {nombre}: una secuencia de tres letras de la clave repite el orden de "
                        f"{len(repetidas)} claves o prácticas del oficial fuente"
                        + (f" [{', '.join(sorted(repetidas))}]" if detalle and repetidas else ""))

    def fin(self):
        self._meta()
        self._examen()
        self._soluciones()
        sin_clave = [q.get("pregunta") for q in self.preguntas if q.get("pregunta") not in self.calculadas]
        self.ok(not sin_clave, f"faltan V.clave(...) de: {', '.join(map(str, sin_clave))}")
        self._ajenas()
        for a in self.avisos:
            print(f"[AVISO] {a}")
        print(f"\nResumen {self.id}: {len(self.preguntas)} preguntas · {self.n_ok} comprobaciones en verde")
        if self.fallas:
            print(f"[FALLA] {self.id}: {len(self.fallas)} fallas")
            sys.exit(1)
        print(f"[OK] {self.id}: verificación completa")
        sys.exit(0)
