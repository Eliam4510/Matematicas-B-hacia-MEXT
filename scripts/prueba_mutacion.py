"""Prueba de regresión de la verificación automática (scripts/verif.py y scripts/latexsym.py).

Siembra, de uno en uno, errores típicos en el ejemplo de oro (B2019-1-3) y exige que su verificar.py
los detecte; al final restaura los archivos y exige que vuelva a estar en verde. Ejecutarla después
de tocar verif.py o latexsym.py.

Con --reconstruccion, hace lo mismo con las comprobaciones propias de las reconstrucciones, sobre una
pieza R que ya esté en verde (su id de reconstrucciones.csv o la ruta de su carpeta). Cada error
sembrado debe dar un [FALLA] con el motivo esperado:
  · una sola resolución ciega;
  · una resolución distinta de la clave;
  · los dos «resolutor» iguales;
  · la gemela con la clave de un oficial (B2019-1-3) o con la de la propia reconstrucción;
  · V.clave_ajena con valores distintos de los que imprime la gemela;
  · «supuestos» = sí sin \\NotaReconstruccion;
  · V.clave_ajena sin llamar;
  · una palabra del enunciado cambiada;
  · un signo cambiado dentro de una fórmula del enunciado (+ por −, < por >, = por <, ≤ por ≥…);
  · una función por otra en una fórmula del enunciado (\\sin por \\cos, \\log por \\ln, \\sqrt por \\sqrt[3]…);
  · una constante quitada de una fórmula del enunciado (\\pi o \\infty).
Las tres últimas cambian la primera aparición dentro de una fórmula y exigen que el [FALLA] la sitúe «en una
fórmula»; si el enunciado de la pieza no tiene nada que cambiar, dan [AVISO] (no probada) y hay que repetir la
prueba con una pieza que sí lo tenga.
Los cambios de la fila del CSV y de los valores de V.clave_ajena se hacen en memoria, en el proceso que
ejecuta el verificar.py de la pieza; los de los archivos se deshacen byte a byte al terminar cada uno.

Uso:  python scripts/prueba_mutacion.py                                 (ejemplo de oro B2019-1-3)
      python scripts/prueba_mutacion.py --reconstruccion R2026-1-3       (solo las ramas de las reconstrucciones)
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import comun as C

C.consola_utf8()
ITEM = C.OFICIALES / "B2019-1-3"
SOL, RESP, VER = ITEM / "solucion.tex", ITEM / "respuestas.tex", ITEM / "verificar.py"

MUTACIONES = [
    (SOL, r"= \dfrac{8}{4} = 2}", r"= \dfrac{8}{4} = 3}", "cifra mal en la pendiente"),
    (SOL, r"\Valor{2}{$-1$}", r"\Valor{2}{$1$}", "respuesta impresa distinta de la clave"),
    (SOL, r"x^2 - 2x + 1 = (x - 1)^2", r"x^2 - 2x + 1 = (x + 1)^2", "factorización mal (identidad falsa)"),
    (SOL, r"\dfrac{27 - 0}{3} = 9", r"\dfrac{27 - 0}{3} = 8", "cifra mal en el ejemplo del teorema del valor medio"),
    (RESP, r"\M{f(5) = 25 - 30 + 8 = 3}", r"\M{f(5) = 25 - 30 + 8 = 4}", "cifra mal en una respuesta"),
    (RESP, r"\Sig{= -(x - 5)^2 + 9}", r"\Sig{= -(x - 5)^2 + 8}", "completar el cuadrado mal"),
    (SOL, r"% verif: m = 2; a = 1; y = 2*x - 1", r"% verif: m = 2; a = 2; y = 2*x - 1", "valor declarado falso"),
]

# Ejecuta el verificar.py de una pieza con cambios en memoria: la fila del CSV («fila») y los valores que
# recibe V.clave_ajena («clave_ajena»). Argumentos: carpeta de scripts, verificar.py, cambios en JSON.
ENVOLTORIO = r"""
import json, runpy, sys
scripts, ver, cambios = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
sys.argv = [ver]
sys.path.insert(0, scripts)
import reconstrucciones as R
import verif
if cambios.get("fila"):
    leer_original = R.por_id
    def por_id():
        filas = leer_original()
        filas[cambios["id"]] = dict(filas[cambios["id"]], **cambios["fila"])
        return filas
    R.por_id = por_id
if cambios.get("clave_ajena") is not None:
    clave_ajena_original = verif.Item.clave_ajena
    def clave_ajena(self, valores, en=None):
        return clave_ajena_original(self, cambios["clave_ajena"], en=en)
    verif.Item.clave_ajena = clave_ajena
runpy.run_path(ver, run_name="__main__")
"""


def correr(ver=VER, cambios=None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    if cambios:
        orden = [sys.executable, "-c", ENVOLTORIO, str(C.LIBRO / "scripts"), str(ver), json.dumps(cambios)]
    else:
        orden = [sys.executable, str(ver)]
    return subprocess.run(orden, cwd=C.LIBRO, env=env, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def prueba_oficial():
    todas = True
    for ruta, antes, despues, que in MUTACIONES:
        original = ruta.read_bytes()
        texto = original.decode("utf-8")
        if antes not in texto:
            print(f"[FALLA] {que}: el ejemplo de oro no contiene «{antes}»; actualizar la prueba")
            todas = False
            continue
        try:
            ruta.write_bytes(texto.replace(antes, despues, 1).encode("utf-8"))
            p = correr()
            detectada = p.returncode != 0
            primera = next((ln for ln in p.stdout.splitlines() if ln.startswith("[FALLA]")), "")
            print(f"{'[OK]' if detectada else '[FALLA]'} {que}: {'detectada' if detectada else 'NO detectada'} · {primera[:100]}")
            todas &= detectada
        finally:
            ruta.write_bytes(original)
    p = correr()
    print(f"{'[OK]' if p.returncode == 0 else '[FALLA]'} ejemplo de oro restaurado: {'verde' if p.returncode == 0 else 'ROJO'}")
    return todas and p.returncode == 0


# ---------------------------------------------------------------------------------------------
# Reconstrucciones
# ---------------------------------------------------------------------------------------------
def _cierre(t, i):
    """t[i] == '{' → índice tras la llave que cierra."""
    prof, j = 0, i
    while j < len(t):
        if t[j] == "\\":
            j += 2
            continue
        if t[j] == "{":
            prof += 1
        elif t[j] == "}":
            prof -= 1
            if prof == 0:
                return j + 1
        j += 1
    raise ValueError("llave sin cerrar")


def _tras_espacios(t, i):
    while i < len(t) and t[i] in " \t\r\n":
        i += 1
    return i


def _tapar(t, a, b):
    return t[:a] + "".join("\n" if c == "\n" else " " for c in t[a:b]) + t[b:]


def _sin_ciega(texto, _):
    datos = json.loads(texto)
    datos["resoluciones"] = datos["resoluciones"][:1]
    return json.dumps(datos, ensure_ascii=False, indent=1)


def _ciega_distinta(texto, _):
    datos = json.loads(texto)
    resp = datos["resoluciones"][1]["respuestas"]
    resp[0] = f"{resp[0]} + 1"
    return json.dumps(datos, ensure_ascii=False, indent=1)


def _resolutores_iguales(texto, _):
    datos = json.loads(texto)
    datos["resoluciones"][1]["resolutor"] = datos["resoluciones"][0]["resolutor"]
    return json.dumps(datos, ensure_ascii=False, indent=1)


def _gemela_con(valores):
    """Cambia la \\Respuesta de la gemela en respuestas.tex por los \\Valor de `valores`."""
    def cambiar(texto, _):
        m = re.search(r"\\begin\{SolucionPractica\}\{gemela\}", texto)
        r = re.compile(r"\\Respuesta(?![A-Za-z])").search(texto, m.end()) if m else None
        if not r:
            raise ValueError("la gemela de respuestas.tex no tiene \\Respuesta")
        j = _tras_espacios(texto, r.end())
        if texto[j] == "[":
            j = texto.index("]", j) + 1
            j = _tras_espacios(texto, j)
        fin = _cierre(texto, j)
        nuevo = "\\Respuesta{" + "".join(f"\\Valor{{{k}}}{{${v}$}}" for k, v in enumerate(valores, start=1)) + "}"
        return texto[:r.start()] + nuevo + texto[fin:]
    return cambiar


def _sin_nota(texto, _):
    m = re.search(r"\\NotaReconstruccion(?![A-Za-z])", texto)
    if not m:
        raise ValueError("enunciado.tex no lleva \\NotaReconstruccion")
    fin = _cierre(texto, _tras_espacios(texto, m.end()))
    return texto[:m.start()] + texto[fin:]


def _sin_clave_ajena(texto, _):
    if "V.clave_ajena(" not in texto:
        raise ValueError("verificar.py no llama a V.clave_ajena")
    return texto.replace("V.clave_ajena(", "(lambda *a, **k: None)(")


def _palabra_cambiada(texto, _):
    """Cambia la primera palabra inglesa de cuatro o más letras del texto de EnunciadoOriginal (fuera de comentarios,
    fórmulas, nombres de macros y rótulos)."""
    m = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", texto, re.S)
    if not m:
        raise ValueError("enunciado.tex no tiene EnunciadoOriginal")
    a = m.start(1)
    bloque = m.group(1)
    for patron in (r"(?<!\\)%[^\n]*", r"(?<!\\)\$[^$]*(?<!\\)\$", r"\\\(.*?\\\)", r"\\\[.*?\\\]"):
        for x in list(re.finditer(patron, bloque, re.S)):
            bloque = _tapar(bloque, x.start(), x.end())
    for x in list(re.finditer(r"\\(NumExamen|Inciso|casilla|cnum|FiguraLateral|Figura|label)(?![A-Za-z])", bloque)):
        j = x.end()
        for _ in range(2 if x.group(1) == "NumExamen" else 1):
            j = _tras_espacios(bloque, j)
            if j < len(bloque) and bloque[j] == "[":
                j = bloque.index("]", j) + 1
                j = _tras_espacios(bloque, j)
            if j < len(bloque) and bloque[j] == "{":
                j = _cierre(bloque, j)
        bloque = _tapar(bloque, x.start(), j)
    bloque = re.sub(r"\\[A-Za-z]+", lambda x: " " * len(x.group()), bloque)
    w = re.search(r"(?<![A-Za-z])[A-Za-z]{4,}(?![A-Za-z])", bloque)
    if not w:
        raise ValueError("EnunciadoOriginal no tiene ninguna palabra que cambiar")
    i, j = a + w.start(), a + w.end()
    return texto[:i] + "zz" + texto[i:j] + texto[j:]


class NoAplica(Exception):
    """El enunciado de la pieza no tiene lo que la mutación cambia (por ejemplo, ninguna fórmula con \\pi)."""


def _formulas_enunciado(texto):
    """Tramos (inicio, fin) del contenido de cada fórmula de EnunciadoOriginal ($…$, $$…$$, \\(…\\), \\[…\\]), en
    orden y fuera de los comentarios."""
    m = re.search(r"\\begin\{EnunciadoOriginal\}(.*?)\\end\{EnunciadoOriginal\}", texto, re.S)
    if not m:
        raise ValueError("enunciado.tex no tiene EnunciadoOriginal")
    a, bloque = m.start(1), m.group(1)
    for x in list(re.finditer(r"(?<!\\)%[^\n]*", bloque)):
        bloque = _tapar(bloque, x.start(), x.end())
    tramos = []
    for x in re.finditer(r"(?<!\\)\$\$(.+?)(?<!\\)\$\$|(?<!\\)\$(.+?)(?<!\\)\$|\\\((.+?)\\\)|\\\[(.+?)\\\]", bloque,
                         re.S):
        g = next(k for k in range(1, 5) if x.group(k) is not None)
        tramos.append((a + x.start(g), a + x.end(g)))
    return tramos


def _en_formula(patron, cambio, que):
    """Mutación de EnunciadoOriginal: cambia la primera aparición de `patron` dentro de una fórmula por
    cambio(aparición). Si ninguna fórmula la tiene, NoAplica."""
    regex = re.compile(patron)

    def mutar(texto, _):
        for ini, fin in _formulas_enunciado(texto):
            w = regex.search(texto, ini, fin)
            if w:
                return texto[:w.start()] + cambio(w.group()) + texto[w.end():]
        raise NoAplica(f"ninguna fórmula del enunciado tiene {que}")
    return mutar


_OTRO_SIGNO = {"+": "-", "-": "+", "<": ">", ">": "<", "=": "<", r"\le": r"\ge", r"\ge": r"\le",
               r"\leq": r"\geq", r"\geq": r"\leq", r"\ne": "=", r"\neq": "="}
_OTRA_FUNCION = {"sin": "cos", "cos": "sin", "tan": "cot", "log": "ln", "ln": "log", "exp": "ln", "sqrt": "sqrt[3]"}
_signo_cambiado = _en_formula(r"[+\-<>=]|\\(?:leq?|geq?|neq?)(?![A-Za-z])", lambda s: _OTRO_SIGNO[s],
                              "un signo + − = < > ≤ ≥ ≠")
_funcion_cambiada = _en_formula(r"\\(?:sin|cos|tan|log|ln|exp|sqrt)(?![A-Za-z])",
                                lambda s: "\\" + _OTRA_FUNCION[s[1:]], "\\sin, \\cos, \\tan, \\log, \\ln, \\exp ni \\sqrt")
_constante_quitada = _en_formula(r"\\(?:pi|infty)(?![A-Za-z])", lambda s: "", "\\pi ni \\infty")
# Motivo que deben dar las mutaciones de una fórmula: el cotejo las sitúa dentro de una fórmula.
FORMULA = "difiere de la columna «enunciado» de reconstrucciones.csv (en una fórmula"


def _choque(pid):
    """Motivo que debe dar V.clave_ajena cuando la gemela repite la clave de `pid`. El id puede ir en
    cualquier lugar de la lista «coincide con …», porque dos piezas con la misma clave se listan juntas."""
    return re.compile(rf"coincide con [^)]*(?<![\w-]){re.escape(pid)}(?![\w-])")


def prueba_reconstruccion(arg):
    import reconstrucciones as R
    carpeta = Path(arg).resolve() if Path(arg).is_dir() else C.RECONSTRUCCIONES / arg
    rid = carpeta.name
    filas = R.por_id()
    if rid not in filas:
        print(f"[FALLA] {rid} no está en contenido/reconstrucciones/reconstrucciones.csv")
        return False
    fila = filas[rid]
    ver = carpeta / "verificar.py"
    if not ver.exists():
        print(f"[FALLA] {carpeta}: no tiene verificar.py")
        return False
    p = correr(ver)
    if p.returncode != 0:
        print(f"[FALLA] {rid} no está en verde; la prueba de mutación necesita una pieza terminada")
        for ln in [ln for ln in p.stdout.splitlines() if ln.startswith("[FALLA]")][:5]:
            print(f"     {ln}")
        return False

    oficial = [s.strip() for s in {r["id"]: r for r in C.leer_csv(C.DATOS / "problemas.csv")}["B2019-1-3"]["clave"]
               .split(" | ")]
    propia = R.clave(fila)
    from claves_oficiales import respuestas_de_practicas
    impresas = dict(respuestas_de_practicas((carpeta / "respuestas.tex").read_text(encoding="utf-8"))).get("gemela", [])
    otras = ([f"({impresas[0]}) + 1"] + impresas[1:]) if impresas else ["0"]
    ciega, enun, resp, verpy = (carpeta / "resolucion_ciega.json", carpeta / "enunciado.tex",
                                carpeta / "respuestas.tex", ver)

    # (qué, archivo y cambio o None, cambios en memoria, fragmento esperado en un [FALLA])
    mutaciones = [
        ("una sola resolución ciega", (ciega, _sin_ciega), None, "dos resoluciones independientes"),
        ("una resolución distinta de la clave", (ciega, _ciega_distinta), None, "resolución ciega 2"),
        ("los dos «resolutor» iguales", (ciega, _resolutores_iguales), None, "«resolutor» propio y distinto"),
        ("la gemela con la clave de un oficial (B2019-1-3)", (resp, _gemela_con(oficial)),
         {"clave_ajena": oficial}, _choque("B2019-1-3")),
        (f"la gemela con la clave de la propia reconstrucción ({rid})", (resp, _gemela_con(propia)),
         {"clave_ajena": propia}, _choque(rid)),
        ("V.clave_ajena con valores distintos de los impresos", None, {"clave_ajena": otras},
         "V.clave_ajena no usa la respuesta impresa"),
        ("«supuestos» = sí sin \\NotaReconstruccion",
         (enun, _sin_nota) if fila["supuestos"] == "sí" else None,
         None if fila["supuestos"] == "sí" else {"fila": {"supuestos": "sí"}}, "no lleva \\NotaReconstruccion"),
        ("V.clave_ajena sin llamar", (verpy, _sin_clave_ajena), None, "falta V.clave_ajena"),
        ("una palabra del enunciado cambiada", (enun, _palabra_cambiada), None,
         "difiere de la columna «enunciado»"),
        ("un signo cambiado dentro de una fórmula del enunciado", (enun, _signo_cambiado), None, FORMULA),
        ("una función por otra en una fórmula del enunciado (\\sin → \\cos, \\log → \\ln…)",
         (enun, _funcion_cambiada), None, FORMULA),
        ("una constante quitada de una fórmula del enunciado (\\pi, \\infty)", (enun, _constante_quitada), None,
         FORMULA),
    ]
    todas = True
    for que, archivo, memoria, esperado in mutaciones:
        cambios = dict(memoria or {}, id=rid) if memoria else None
        original = archivo[0].read_bytes() if archivo else None
        try:
            if archivo:
                ruta, cambiar = archivo
                try:
                    nuevo = cambiar(original.decode("utf-8"), fila)
                except NoAplica as e:
                    print(f"[AVISO] {que}: no se probó en {rid} ({e}); probarla con otra pieza")
                    continue
                except (ValueError, KeyError, IndexError, json.JSONDecodeError) as e:
                    print(f"[FALLA] {que}: no se pudo sembrar el error ({e})")
                    todas = False
                    continue
                ruta.write_bytes(nuevo.encode("utf-8"))
            p = correr(ver, cambios)
            fallas = [ln for ln in p.stdout.splitlines() if ln.startswith("[FALLA]")]
            motivo = next((ln for ln in fallas
                           if (esperado.search(ln) if isinstance(esperado, re.Pattern) else esperado in ln)), "")
            detectada = p.returncode != 0 and bool(motivo)
            if detectada:
                print(f"[OK] {que}: detectada · {motivo[:110]}")
            else:
                otra = f" (falla por otro motivo: {fallas[0][:90]})" if p.returncode != 0 and fallas else ""
                print(f"[FALLA] {que}: NO detectada{otra}")
            todas &= detectada
        finally:
            if archivo:
                archivo[0].write_bytes(original)
    p = correr(ver)
    print(f"{'[OK]' if p.returncode == 0 else '[FALLA]'} {rid} restaurada: {'verde' if p.returncode == 0 else 'ROJO'}")
    return todas and p.returncode == 0


def main():
    args = sys.argv[1:]
    if "--reconstruccion" in args:
        k = args.index("--reconstruccion")
        if k + 1 >= len(args):
            raise SystemExit(__doc__)
        ok = prueba_reconstruccion(args[k + 1])
    else:
        ok = prueba_oficial()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
