"""Crea la carpeta de un ítem a partir de plantillas/ (sin sobrescribir nada).

Uso:  python scripts/nuevo.py B2012-2          (oficial)
      python scripts/nuevo.py CAL.TVM          (herramienta)
      python scripts/nuevo.py --semana 4       (todos los ítems de la semana 4 que no existan, y la carpeta
                                                contenido/semanas/semana_04 con semana.json y el día 7)
"""
import shutil
import sys

import comun as C

C.consola_utf8()


def crear(item, probs, herrs):
    if item in probs:
        p = probs[item]
        origen, destino = C.LIBRO / "plantillas" / "oficial", C.OFICIALES / item
        reemplazos = {"{ID}": item, "{CITA}": p["cita"]}
    elif item in herrs:
        h = herrs[item]
        origen, destino = C.LIBRO / "plantillas" / "herramienta", C.HERRAMIENTAS / item
        reemplazos = {"{COD}": item, "{NOMBRE}": h["nombre"], "{PRIMERO}": probs[h["primer_oficial"]]["cita"]}
    else:
        print(f"[FALLA] {item} no está en datos/problemas.csv ni en datos/herramientas.csv")
        return False
    if destino.exists():
        print(f"[--] {destino.relative_to(C.LIBRO).as_posix()} ya existe; no se toca")
        return True
    shutil.copytree(origen, destino)
    (destino / "figuras").mkdir(exist_ok=True)
    for archivo in destino.iterdir():
        if archivo.is_file():
            t = archivo.read_text(encoding="utf-8")
            for k, v in reemplazos.items():
                t = t.replace(k, v)
            archivo.write_text(t, encoding="utf-8")
    print(f"[OK] creado {destino.relative_to(C.LIBRO).as_posix()}")
    return True


def crear_semana(n, probs, herrs):
    """contenido/semanas/semana_NN: semana.json, dia7.tex, respuestas_dia7.tex, verificar.py (solo los que falten)."""
    dias = [r for r in C.leer_csv(C.DATOS / "dias.csv") if int(r["semana"]) == n]
    d7 = next((r for r in dias if r["dia"] == "7"), None)
    if d7 is None:
        print(f"[FALLA] la semana {n} no tiene día 7 en datos/dias.csv")
        return False
    en_frio = ", ".join(probs[i]["cita"] for i in d7["en_frio"].split() if i in probs) or "ninguno"
    herramientas = [herrs[i]["nombre"] for r in dias for i in r["items"].split() if i in herrs]
    reemplazos = {"{N}": str(n), "{EN_FRIO}": en_frio, "{SUBTEMAS}": "; ".join(herramientas)}
    destino = C.SEMANAS / f"semana_{n:02d}"
    destino.mkdir(parents=True, exist_ok=True)
    for origen in sorted((C.LIBRO / "plantillas" / "semana").iterdir()):
        if d7["tipo"] != "repaso" and origen.name != "semana.json":
            continue        # semana 8: el día 7 es el simulacro 1 (semana 9, ESTANDAR §18)
        dst = destino / origen.name
        if dst.exists():
            print(f"[--] {dst.relative_to(C.LIBRO).as_posix()} ya existe; no se toca")
            continue
        t = origen.read_text(encoding="utf-8")
        for k, v in reemplazos.items():
            t = t.replace(k, v)
        dst.write_text(t, encoding="utf-8")
        print(f"[OK] creado {dst.relative_to(C.LIBRO).as_posix()}")
    return True


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    probs = {r["id"]: r for r in C.leer_csv(C.DATOS / "problemas.csv")}
    herrs = {r["codigo"]: r for r in C.leer_csv(C.DATOS / "herramientas.csv")}
    ok = True
    if args[0] == "--semana":
        items = [r["id"] for r in C.leer_csv(C.DATOS / "plan.csv") if r["semana"] == args[1]]
        ok = crear_semana(int(args[1]), probs, herrs)
    else:
        items = args
    ok = all([crear(i, probs, herrs) for i in items]) and ok
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
