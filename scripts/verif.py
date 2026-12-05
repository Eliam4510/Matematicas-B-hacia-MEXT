"""Biblioteca de verificación de un ítem del libro (problema oficial o herramienta).

Cada contenido/oficiales/<id>/verificar.py y contenido/herramientas/<código>/verificar.py la usa así:

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
    from verif import Item, sp

    V = Item(__file__)
    x, a = V.simbolos("x a")
    V.igual(sp.diff(x**2, x), 2*x, "f'(x) = 2x", en=("solucion", "f'(x) = 2x"))
    V.clave([2, -1, 1, 1])
    V.fin()

Qué hace V.fin():
  1. Recorre solucion.tex, respuestas.tex, profundizar.tex (oficiales), herramienta.tex
     (herramientas) o dia7.tex y respuestas_dia7.tex (contenido/semanas/semana_NN) y comprueba AUTOMÁTICAMENTE cada relación (=, <, >, ≤, ≥, ≠, ≈, ⇔) de cada
     renglón \\F{…}{…} y de cada fórmula suelta, con los valores declarados en comentarios
     «% verif: …» (ver ESTANDAR.md §7). Una igualdad numérica falsa es [FALLA].
  2. Exige que cada renglón con cifras o relaciones quede cubierto: o todas sus relaciones se
     verificaron solas, o una comprobación explícita lo cita con en=(archivo, fragmento), o se
     declara exento con un motivo. En respuestas.tex (y respuestas_dia7.tex) el archivo puede
     acotarse a una entrada: en=("respuestas:combinada", fragmento) busca el fragmento solo dentro de
     \begin{SolucionPractica}{combinada} (o de \begin{SolucionIntercalado}{2} con "respuestas_dia7:2").
  3. En los oficiales: exige V.clave(...) contra la clave de datos/problemas.csv, compara la
     respuesta impresa (\\Valor{n}{…} dentro de \\Respuesta) con esa clave, compara el enunciado
     original con el CSV (cifras y palabras) y, si existe, la resolución ciega.
  4. Exige que cada valor declarado como resultado («% verif: a = 1») se confirme con
     V.confirmar(...) calculado de forma independiente; los datos del enunciado se declaran
     con «% verif dato: …» y no necesitan confirmación.
  5. Sale con código 1 si algo falla o queda sin verificar.
"""
import difflib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import sympy as sp

import comun as C
import latexsym as L

C.consola_utf8()

__all__ = ["Item", "sp"]


def _norm(s):
    return re.sub(r"\s+", "", s or "")


def _grupo(texto, i):
    """texto[i] es '{' (tras espacios). Devuelve (contenido, índice tras la llave de cierre)."""
    while i < len(texto) and texto[i] in " \t\n":
        i += 1
    if i >= len(texto) or texto[i] != "{":
        raise ValueError(f"se esperaba «{{» en la posición {i}")
    prof, j = 0, i
    while j < len(texto):
        c = texto[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            prof += 1
        elif c == "}":
            prof -= 1
            if prof == 0:
                return texto[i + 1:j], j + 1
        j += 1
    raise ValueError("llave sin cerrar")


def _opcional(texto, i):
    """Argumento opcional [ … ] si lo hay (con corchetes anidados)."""
    j = i
    while j < len(texto) and texto[j] in " \t":
        j += 1
    if j < len(texto) and texto[j] == "[":
        prof, k = 0, j
        while k < len(texto):
            if texto[k] == "[":
                prof += 1
            elif texto[k] == "]":
                prof -= 1
                if prof == 0:
                    return texto[j + 1:k], k + 1
            k += 1
    return None, i


def _sin_comentarios(texto):
    return re.sub(r"(?<!\\)%.*", "", texto)


def segmentos_math(celda, tachado=False):
    """Fórmulas de una celda, en orden: [(tex, tachado)]. Entiende $…$, \\(…\\), \\[…\\], \\M, \\Ini, \\Sig, \\SigA."""
    res = []
    i = 0
    n = len(celda)
    while i < n:
        cmd_t = next((c for c in (r"\Tachado", r"\Error") if celda.startswith(c + "{", i)), None)
        if cmd_t:
            cont, j = _grupo(celda, i + len(cmd_t))
            res.extend(segmentos_math(cont, True))
            i = j
            continue
        if celda.startswith(r"\Valor", i):
            _, j = _grupo(celda, i + len(r"\Valor"))
            _, j = _grupo(celda, j)
            i = j
            continue
        for cmd in (r"\SigA", r"\Sig", r"\M"):
            if celda.startswith(cmd, i) and not celda[i + len(cmd):i + len(cmd) + 1].isalpha():
                cont, j = _grupo(celda, i + len(cmd))
                res.append((cont, tachado, cmd != r"\M"))
                i = j
                break
        else:
            if celda.startswith(r"\Ini", i) and not celda[i + 4:i + 5].isalpha():
                _, j = _opcional(celda, i + 4)
                izq, j = _grupo(celda, j)
                der, j = _grupo(celda, j)
                res.append((izq + " " + der, tachado, False))
                i = j
                continue
            if celda.startswith(r"\[", i):
                j = celda.find(r"\]", i + 2)
                res.append((celda[i + 2:j], tachado, False))
                i = j + 2
                continue
            if celda.startswith(r"\(", i):
                j = celda.find(r"\)", i + 2)
                res.append((celda[i + 2:j], tachado, False))
                i = j + 2
                continue
            if celda[i] == "$" and (i == 0 or celda[i - 1] != "\\"):
                doble = celda.startswith("$$", i)
                ini = i + (2 if doble else 1)
                j = ini
                while j < n and not (celda[j] == "$" and celda[j - 1] != "\\"):
                    j += 1
                res.append((celda[ini:j], tachado, False))
                i = j + (2 if doble else 1)
                continue
            i += 1
    return res


class Unidad:
    def __init__(self, archivo, linea, tipo, texto):
        self.archivo, self.linea, self.tipo, self.texto = archivo, linea, tipo, texto
        self.bloque = None            # tipo de la SolucionPractica (o número del SolucionIntercalado)
        self.norm = _norm(texto)
        self.resultados = []          # [(estado, desc, tachado)]
        self.cifras = False
        self.cubierta = []            # mensajes de comprobaciones explícitas
        self.exenta = None
        self.excepcion = None

    def fallas(self):
        return [d for e, d, t in self.resultados if e == "falla" and not t]

    def pendientes(self):
        return [d for e, d, t in self.resultados if e == "sin" or (e == "falla" and t)]

    def estado(self):
        if self.fallas() and not self.excepcion:
            return "falla"
        if self.exenta:
            return "exenta"
        if self.cubierta:
            return "explícita"
        if self.tipo == "formula":
            return "auto" if self.resultados and not self.pendientes() else "libre"
        if self.pendientes() or (not self.resultados and self.cifras):
            return "pendiente"
        if self.resultados:
            return "auto"
        return "libre"


class Item:
    def __init__(self, ruta_verificar):
        self.carpeta = Path(ruta_verificar).resolve().parent
        self.id = self.carpeta.name
        self.tipo = {"oficiales": "oficial", "semanas": "semana"}.get(self.carpeta.parent.name, "herramienta")
        self.meta = C.leer_json(self.carpeta / "meta.json", {}) or {}
        self.n_ok = 0
        self.fallas = []
        self._clave = None
        self._clave_llamada = False
        self._enunciado_difiere = None
        self.declaraciones = []       # [dict(archivo, nombre, valor, dato, confirmada, linea)]
        if self.tipo == "oficial":
            filas = {r["id"]: r for r in C.leer_csv(C.DATOS / "problemas.csv")}
            if self.id not in filas:
                raise SystemExit(f"[FALLA] {self.id} no está en datos/problemas.csv")
            self.fila = filas[self.id]
            self.archivos = ["solucion", "respuestas", "profundizar"]
        elif self.tipo == "semana":
            m = re.fullmatch(r"semana_(\d{2})", self.id)
            filas = {(int(r["semana"]), int(r["dia"])): r for r in C.leer_csv(C.DATOS / "dias.csv")} if m else {}
            if not m or (int(m.group(1)), 7) not in filas:
                raise SystemExit(f"[FALLA] {self.id}: la carpeta debe llamarse semana_NN, con NN entre 01 y 09")
            self.fila = filas[(int(m.group(1)), 7)]
            self.archivos = ["dia7", "respuestas_dia7"]
        else:
            filas = {r["codigo"]: r for r in C.leer_csv(C.DATOS / "herramientas.csv")}
            if self.id not in filas:
                raise SystemExit(f"[FALLA] {self.id} no está en datos/herramientas.csv")
            self.fila = filas[self.id]
            self.archivos = ["herramienta"]
        print(f"== Verificación de {self.id} ({self.tipo}) ==")
        self.unidades = {}
        for nombre in self.archivos:
            ruta = self.carpeta / f"{nombre}.tex"
            if ruta.exists():
                self.unidades[nombre] = self._analizar(nombre, ruta.read_text(encoding="utf-8"))

    # ------------------------------------------------------------------ análisis de un .tex
    def _analizar(self, nombre, texto):
        unidades = []
        ctx = {}
        previo = None
        bloque = None
        i, n = 0, len(texto)
        while i < n:
            c = texto[i]
            if c == "%" and (i == 0 or texto[i - 1] != "\\"):
                fin = texto.find("\n", i)
                fin = n if fin < 0 else fin
                linea_txt = texto[i:fin]
                m = re.match(r"%+\s*verif(\s+dato)?\s*:(.*)", linea_txt)
                if m:
                    num_linea = texto.count("\n", 0, i) + 1
                    try:
                        hechos = L.leer_declaraciones(m.group(2).strip(), ctx)
                    except Exception as e:
                        self._falla(f"{nombre}.tex l.{num_linea}: declaración «{m.group(2).strip()}» no válida ({e})")
                        hechos = []
                    for nom, val in hechos:
                        self.declaraciones.append({"archivo": nombre, "nombre": nom, "valor": val, "bloque": bloque,
                                                   "dato": bool(m.group(1)), "confirmada": False, "linea": num_linea})
                i = fin + 1
                continue
            entorno = next((e for e in (r"\begin{SolucionPractica}", r"\begin{SolucionIntercalado}") if texto.startswith(e, i)), None)
            if entorno:
                ctx = {}
                previo = None
                i += len(entorno)
                try:
                    bloque, _ = _grupo(texto, i)
                    bloque = bloque.strip()
                except ValueError:
                    bloque = None
                continue
            if texto.startswith(r"\end{Cuenta}", i):
                previo = None
                i += len(r"\end{Cuenta}")
                continue
            if texto.startswith(r"\F{", i) or texto.startswith(r"\Fsolo{", i):
                es_solo = texto.startswith(r"\Fsolo{", i)
                linea = texto.count("\n", 0, i) + 1
                izq, j = _grupo(texto, i + (6 if es_solo else 2))
                der = ""
                if not es_solo:
                    der, j = _grupo(texto, j)
                izq, der = _sin_comentarios(izq), _sin_comentarios(der)
                u = Unidad(nombre, linea, "renglon", izq + " ‖ " + der)
                u.bloque = bloque
                for tex, tach, continua in segmentos_math(izq):
                    res, ultimo = L.relaciones_de(tex, ctx, previo if continua else None)
                    previo = ultimo or previo
                    u.resultados += [(e, d, tach) for e, d in res]
                    u.cifras |= bool(re.search(r"\d", tex))
                for tex, tach, _ in segmentos_math(der):
                    res, _ = L.relaciones_de(tex, ctx, None)
                    u.resultados += [(e, d, tach) for e, d in res]
                    u.cifras |= bool(re.search(r"\d", tex))
                unidades.append(u)
                i = j
                continue
            if c == "$" or texto.startswith(r"\[", i) or texto.startswith(r"\(", i):
                linea = texto.count("\n", 0, i) + 1
                # aislar la fórmula
                if texto.startswith(r"\[", i):
                    j = texto.find(r"\]", i) + 2
                elif texto.startswith(r"\(", i):
                    j = texto.find(r"\)", i) + 2
                else:
                    doble = texto.startswith("$$", i)
                    k = i + (2 if doble else 1)
                    while k < n and not (texto[k] == "$" and texto[k - 1] != "\\"):
                        k += 1
                    j = k + (2 if doble else 1)
                trozo = texto[i:j]
                tach = self._dentro_de_tachado(texto, i)
                u = Unidad(nombre, linea, "formula", trozo)
                u.bloque = bloque
                for tex, _, _ in segmentos_math(trozo):
                    res, _ = L.relaciones_de(tex, {}, None)
                    u.resultados += [(e, d, tach) for e, d in res]
                    u.cifras |= bool(re.search(r"\d", tex))
                if u.resultados:
                    unidades.append(u)
                i = j
                continue
            i += 1
        return unidades

    @staticmethod
    def _dentro_de_tachado(texto, i):
        for cmd in (r"\Tachado", r"\Error"):
            k = texto.rfind(cmd + "{", 0, i)
            if k < 0:
                continue
            try:
                _, fin = _grupo(texto, k + len(cmd))
            except ValueError:
                continue
            if fin > i:
                return True
        return False

    # ------------------------------------------------------------------ comprobaciones
    def _falla(self, msg):
        self.fallas.append(msg)
        print(f"[FALLA] {msg}")

    def simbolos(self, nombres, **supuestos):
        """Símbolos reales; devuelve SIEMPRE una tupla: x, = V.simbolos("x");  x, a = V.simbolos("x a")."""
        supuestos.setdefault("real", True)
        supuestos.setdefault("seq", True)
        return sp.symbols(nombres, **supuestos)

    @staticmethod
    def _archivo_bloque(archivo):
        """«respuestas:combinada» → ("respuestas", "combinada"); «solucion» → ("solucion", None)."""
        archivo, _, bloque = archivo.partition(":")
        return archivo.replace(".tex", ""), (bloque.strip() or None)

    def _unidades_de(self, archivo):
        """Unidades de un archivo, acotadas a una entrada si el nombre lo pide («respuestas:inversa»)."""
        archivo, bloque = self._archivo_bloque(archivo)
        return [u for u in self.unidades.get(archivo, []) if bloque is None or u.bloque == bloque]

    def _cubrir(self, en, msg):
        if en is None:
            return
        pares = [en] if isinstance(en, tuple) else list(en)
        for archivo, fragmento in pares:
            archivo = archivo.replace(".tex", "")
            fr = _norm(fragmento)
            cands = [u for u in self._unidades_de(archivo) if fr in u.norm and u.tipo == "renglon"]
            if not cands:
                cands = [u for u in self._unidades_de(archivo) if fr in u.norm]
            if len(cands) == 1:
                cands[0].cubierta.append(msg)
            elif not cands:
                self._falla(f"en=({archivo}, «{fragmento}»): el fragmento no aparece en ningún renglón de {archivo}.tex")
            else:
                lineas = ", ".join(str(u.linea) for u in cands)
                self._falla(f"en=({archivo}, «{fragmento}»): fragmento ambiguo (líneas {lineas}); usar uno más largo")

    def ok(self, cond, msg, en=None):
        """Comprobación explícita. en=("solucion", "fragmento") o lista de pares: renglones que cubre."""
        if bool(cond):
            self.n_ok += 1
            print(f"[OK] {msg}")
            self._cubrir(en, msg)
        else:
            self._falla(msg)
        return bool(cond)

    def igual(self, a, b, msg, en=None):
        try:
            d = sp.simplify(sp.sympify(a) - sp.sympify(b))
            cond = d == 0 or (d.is_number and abs(complex(sp.N(d, 30))) < 1e-20)
        except Exception:
            cond = False
        return self.ok(cond, msg, en)

    def exento(self, archivo, fragmento, motivo):
        """Renglón sin afirmaciones que comprobar (definición, enunciado de un paso). Debe llevar motivo."""
        archivo = archivo.replace(".tex", "")
        fr = _norm(fragmento)
        cands = [u for u in self._unidades_de(archivo) if fr in u.norm]
        if len(cands) != 1:
            self._falla(f"exento({archivo}, «{fragmento}»): {len(cands)} coincidencias (debe ser 1)")
            return
        cands[0].exenta = motivo
        print(f"[EXENTO] {archivo}.tex l.{cands[0].linea}: {motivo}")

    def excepcion(self, archivo, fragmento, motivo):
        """Igualdad falsa A PROPÓSITO (p. ej., el razonamiento erróneo de una Trampa fuera de \\Tachado)."""
        archivo = archivo.replace(".tex", "")
        fr = _norm(fragmento)
        cands = [u for u in self._unidades_de(archivo) if fr in u.norm]
        if len(cands) != 1:
            self._falla(f"excepcion({archivo}, «{fragmento}»): {len(cands)} coincidencias (debe ser 1)")
            return
        cands[0].excepcion = motivo
        print(f"[EXCEPCIÓN] {archivo}.tex l.{cands[0].linea}: {motivo}")

    def confirmar(self, archivo, nombre, valor, msg=None):
        """Confirma con un cálculo independiente un resultado declarado con «% verif: nombre = …»."""
        archivo, bloque = self._archivo_bloque(archivo)
        decl = [d for d in self.declaraciones if d["archivo"] == archivo and d["nombre"] == nombre
                and (bloque is None or d.get("bloque") == bloque)]
        if not decl:
            self._falla(f"confirmar: «{nombre}» no está declarado en {archivo}.tex")
            return
        valor = sp.sympify(valor)
        hits = []
        for d in decl:
            v = d["valor"]
            if isinstance(v, sp.Lambda) and isinstance(valor, sp.Lambda):
                igual = sp.simplify(v.expr - valor.expr.subs(dict(zip(valor.variables, v.variables)))) == 0
            elif isinstance(v, sp.Lambda) or isinstance(valor, sp.Lambda):
                igual = False
            else:
                igual = sp.simplify(v - valor) == 0
            if igual:
                d["confirmada"] = True
                hits.append(d["linea"])
        texto = msg or f"{archivo}.tex: {nombre} = {valor} (declarado en l. {', '.join(map(str, hits))})"
        self.ok(bool(hits), texto if hits else f"confirmar {archivo}.tex: ninguna declaración de «{nombre}» vale {valor}")

    def enunciado_difiere(self, motivo):
        """Permite que el enunciado de enunciado.tex difiera del CSV (por ejemplo, erratas del CSV en 2006)."""
        self._enunciado_difiere = motivo

    # ------------------------------------------------------------------ clave oficial
    def clave(self, valores, oficial=None, orden_libre=False, dominio=None):
        """Compara los valores calculados con la clave oficial de datos/problemas.csv.

        valores: lista en el orden de las casillas; cada elemento es una expresión SymPy, un número,
        una cadena LaTeX (respuestas no numéricas, p. ej. "2:3") o un conjunto {…} para «-2 or 3».
        oficial: lista explícita de casillas si la extracción automática del CSV no sirve; cada
        elemento debe aparecer literalmente en la clave oficial.
        dominio: diccionario opcional {sym: expr} que codifica el dominio del problema (p. ej. {h: u + 2}
        con u > 0) al comparar expresiones equivalentes con radicales.
        """
        self._clave_llamada = True
        self._dominio = dominio
        if self.tipo != "oficial":
            self._falla("clave(): solo en problemas oficiales")
            return
        crudo = self.fila["respuesta_oficial"]
        if oficial is None:
            oficial = [s.strip() for s in self.fila["clave"].split(" | ")]
        else:
            for o in oficial:
                if _norm(C.normalizar_tex(o)) not in _norm(C.normalizar_tex(crudo)):
                    self._falla(f"clave(oficial=…): «{o}» no aparece en la clave oficial «{crudo}»")
                    return
        valores = list(valores)
        if len(valores) != len(oficial):
            self._falla(f"clave: {len(valores)} valores calculados frente a {len(oficial)} casillas en la clave «{' | '.join(oficial)}»")
            return
        pares = list(zip(valores, oficial))
        if orden_libre:
            restantes = list(oficial)
            buenos = 0
            for v in valores:
                for o in restantes:
                    if self._coincide(v, o):
                        restantes.remove(o)
                        buenos += 1
                        break
            cond = buenos == len(valores)
        else:
            cond = all(self._coincide(v, o) for v, o in pares)
        fuente = self.fila["clave_fuente"]
        self.ok(cond, f"clave ({fuente}): {', '.join(str(v) for v in valores)}  ←→  {' | '.join(oficial)}")
        if fuente.startswith("verificación propia"):
            print("     (2006: sin clave oficial; la resolución ciega independiente es obligatoria)")
        self._clave = valores

    def _coincide(self, valor, oficial_tex):
        if isinstance(valor, (set, frozenset)):
            partes = [p.strip() for p in re.split(r"\bor\b|\bo\b|,", oficial_tex) if p.strip()]
            return len(partes) == len(valor) and all(any(self._coincide(v, p) for p in partes) for v in valor)
        if isinstance(valor, str):
            return _norm(C.normalizar_tex(valor)) == _norm(C.normalizar_tex(oficial_tex))
        try:
            o = L.a_sympy(oficial_tex, {})
        except Exception:
            return False
        try:
            val = sp.sympify(valor)
            dom = getattr(self, "_dominio", None)
            if dom:
                subs_d = {s: expr_d for sym_d, expr_d in dom.items()
                          for s in (val.free_symbols | o.free_symbols) if s.name == sym_d.name}
                _fac = lambda ex: ex.subs(subs_d).replace(sp.Pow, lambda base, e: sp.factor(base)**e)
                d = sp.simplify(_fac(val) - _fac(o))
            else:
                d = sp.simplify(val - o)
            return d == 0 or (d.is_number and abs(complex(sp.N(d, 30))) < 1e-20)
        except Exception:
            return False

    # ------------------------------------------------------------------ comprobaciones automáticas de fin()
    def _respuesta_impresa(self):
        ruta = self.carpeta / "solucion.tex"
        if not ruta.exists():
            self._falla("falta solucion.tex")
            return
        texto = _sin_comentarios(ruta.read_text(encoding="utf-8"))
        k = texto.find(r"\Respuesta")
        if k < 0:
            self._falla(r"solucion.tex no tiene \Respuesta")
            return
        _, j = _opcional(texto, k + len(r"\Respuesta"))
        cuerpo, _ = _grupo(texto, j)
        valores = []
        i = 0
        while True:
            m = cuerpo.find(r"\Valor", i)
            if m < 0:
                break
            num, j = _grupo(cuerpo, m + len(r"\Valor"))
            val, j = _grupo(cuerpo, j)
            valores.append((num, val.replace("$", "").strip()))
            i = j
        if self._clave is None:
            return
        if len(valores) != len(self._clave):
            self._falla(rf"\Respuesta imprime {len(valores)} casillas (\Valor) y la clave tiene {len(self._clave)}")
            return
        malos = []
        for (num, tex), v in zip(valores, self._clave):
            if isinstance(v, (set, frozenset, str)):
                if not self._coincide(v, tex) and not isinstance(v, (set, frozenset)):
                    malos.append(num)
                continue
            try:
                if not self._coincide(v, tex):
                    malos.append(num)
            except Exception:
                malos.append(num)
        self.ok(not malos, "respuesta impresa en solucion.tex = clave: "
                + "  ".join(f"({n}) {t}" for n, t in valores) + (f"  [difieren: {malos}]" if malos else ""))

    def _enunciado(self):
        ruta = self.carpeta / "enunciado.tex"
        if not ruta.exists():
            self._falla("falta enunciado.tex")
            return
        texto = _sin_comentarios(ruta.read_text(encoding="utf-8"))
        m = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", texto, re.S)
        if not m:
            self._falla("enunciado.tex no tiene el entorno EnunciadoOriginal")
            return
        cuerpo = m.group(1)
        casillas = re.findall(r"\\casilla\{([^}]*)\}", cuerpo)
        cuerpo_n = re.sub(r"\\NumExamen\{[^}]*\}\{[^}]*\}", " ", cuerpo)
        cuerpo_n = re.sub(r"\\(?:casilla|cnum|Inciso)\{[^}]*\}", " ", cuerpo_n)
        csv = self.fila["enunciado"]
        csv_n = re.sub(r"\\boxed\{(?:[^{}]|\{[^{}]*\})*\}", " ", csv)
        csv_n = csv_n.replace("<br>", " ")
        num = lambda s: Counter(re.findall(r"\d+(?:\.\d+)?", re.sub(r"\\[A-Za-z]+", " ", s)))
        palabras = lambda s: re.findall(r"[a-z]+", re.sub(r"\\[A-Za-z]+", " ", s).lower())
        cifras_ok = num(cuerpo_n) == num(csv_n)
        sim = difflib.SequenceMatcher(None, palabras(cuerpo_n), palabras(csv_n)).ratio()
        n_cas = len(set(casillas))
        cas_ok = str(n_cas) == self.fila["casillas"].split(".")[0]
        if self._enunciado_difiere:
            print(f"[AVISO] enunciado: difiere del CSV por decisión explícita: {self._enunciado_difiere}")
            return
        self.ok(cifras_ok, f"enunciado original: mismas cifras que el CSV ({sorted(num(cuerpo_n).elements())})"
                + ("" if cifras_ok else f" frente a {sorted(num(csv_n).elements())}"))
        self.ok(sim >= 0.85, f"enunciado original: texto igual al CSV (semejanza {sim:.2f} ≥ 0.85)")
        self.ok(cas_ok, f"enunciado original: {n_cas} casillas, como en datos ({self.fila['casillas']})")

    def _ciega(self):
        ruta = self.carpeta / "resolucion_ciega.json"
        datos = C.leer_json(ruta)
        if datos is None:
            obligatoria = self.fila.get("clave_fuente", "").startswith("verificación propia")
            msg = "resolución ciega: pendiente (resolucion_ciega.json no existe)"
            if obligatoria:
                self._falla(msg + "; en 2006 es obligatoria")
            else:
                print(f"[PENDIENTE] {msg}")
            return
        resp = datos.get("respuestas", [])
        if self._clave is None:
            return
        cond = len(resp) == len(self._clave) and all(self._coincide(v, str(r)) for v, r in zip(self._clave, resp))
        self.ok(cond, f"resolución ciega ({datos.get('resolutor', '¿?')}): {resp} coincide con la clave")

    # ------------------------------------------------------------------ cierre
    def fin(self):
        if self.tipo == "oficial":
            if not self._clave_llamada:
                self._falla("falta V.clave([...]): todo oficial se compara con su clave")
            self._respuesta_impresa()
            self._enunciado()
            self._ciega()
        for d in self.declaraciones:
            if not d["dato"] and not d["confirmada"]:
                self._falla(f"{d['archivo']}.tex l.{d['linea']}: «{d['nombre']}» declarado como resultado y no confirmado "
                            f"(V.confirmar o «% verif dato:» si es un dato del enunciado)")
        cuenta = Counter()
        for archivo, unidades in self.unidades.items():
            for u in unidades:
                est = u.estado()
                cuenta[(u.tipo, est)] += 1
                if est == "falla":
                    for f_ in u.fallas():
                        self._falla(f"{archivo}.tex l.{u.linea}: igualdad falsa: {f_}")
                elif est == "pendiente":
                    det = "; ".join(u.pendientes()[:2]) or "cifras sin relación comprobable"
                    self._falla(f"{archivo}.tex l.{u.linea}: renglón sin verificar: {det}")
                elif est == "auto" and u.tipo == "renglon":
                    print(f"[OK] {archivo}.tex l.{u.linea}: automático ({len(u.resultados)} relaciones)")
        renglones = sum(1 for us in self.unidades.values() for u in us if u.tipo == "renglon")
        formulas = sum(1 for us in self.unidades.values() for u in us if u.tipo == "formula")
        r = lambda e: cuenta[("renglon", e)]  # noqa: E731
        print(f"\nResumen {self.id}: {self.n_ok} comprobaciones explícitas en verde · {renglones} renglones "
              f"(automáticos {r('auto')}, por comprobación explícita {r('explícita')}, exentos {r('exenta')}, "
              f"sin cifras ni relaciones {r('libre')}) · {formulas} fórmulas sueltas con relaciones "
              f"({cuenta[('formula', 'auto')]} verificadas solas)")
        if self.fallas:
            print(f"[FALLA] {self.id}: {len(self.fallas)} fallas")
            sys.exit(1)
        print(f"[OK] {self.id}: verificación completa")
        sys.exit(0)
