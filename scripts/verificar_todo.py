"""Recorre todos los ítems del libro y resume su estado en [OK] / [FALLA].

Para cada contenido/oficiales/<id>/, contenido/herramientas/<código>/ y día 7 (contenido/semanas/semana_NN/):
  · ejecuta su verificar.py (SymPy, clave oficial, enunciado, cobertura de renglones);
  · pasa el lint a su carpeta;
  · mira si hay resolución ciega (resolucion_ciega.json) y si coincide (lo comprueba verificar.py);
  · con --compilar, compila su vista previa (scripts/build.py: errores y cajas sobrellenas).

Uso:
  python scripts/verificar_todo.py                    todos los ítems con contenido
  python scripts/verificar_todo.py --semana 3         solo los ítems de la semana 3 (y lo que falta)
  python scripts/verificar_todo.py --compilar         además, vista previa de cada ítem
  python scripts/verificar_todo.py --estricto         la resolución ciega pendiente también es [FALLA]
  python scripts/verificar_todo.py --semana R         solo la parte final: las reconstrucciones (R1 … Rn)
  python scripts/verificar_todo.py --reconstrucciones lo mismo que --semana R
  python scripts/verificar_todo.py B2019-1-3 CAL.TANGEN R2026-1-3
Las reconstrucciones (contenido/reconstrucciones/<id>) entran sin --semana y con --semana R: antes de ellas se
valida contenido/reconstrucciones/reconstrucciones.csv (un error es [FALLA]), cada carpeta debe ser una fila del CSV
y, al final, se avisa (sin fallar) si la respuesta impresa de alguna práctica del cuerpo es la clave de una
reconstrucción. En ellas la resolución ciega doble es obligatoria (lo exige su verificar.py).
Código de salida 1 si algún ítem falla.
"""
import os
import subprocess
import sys

import comun as C
import lint

C.consola_utf8()


def ejecutar(cmd, cwd):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout + p.stderr


def main():
    args = sys.argv[1:]
    compilar = "--compilar" in args
    estricto = "--estricto" in args
    semana = None
    if "--semana" in args:
        semana = args[args.index("--semana") + 1]
    if "--reconstrucciones" in args:
        semana = "R"
    ids = [a for a in args if not a.startswith("--") and a != semana]

    plan = C.leer_csv(C.DATOS / "plan.csv")
    validos_of = {r["id"] for r in plan if r["tipo"] == "oficial"}
    validos_h = {r["id"] for r in plan if r["tipo"] == "herramienta"}
    en_disco = {}
    for base, validos in ((C.OFICIALES, validos_of), (C.HERRAMIENTAS, validos_h)):
        for carpeta in sorted(p for p in base.iterdir() if p.is_dir()) if base.exists() else []:
            en_disco[carpeta.name] = carpeta
            if carpeta.name not in validos:
                print(f"[FALLA] {carpeta.relative_to(C.LIBRO).as_posix()}: no es un id/código del plan (datos/plan.csv)")

    # El día 7 de cada semana es un ítem más: contenido/semanas/semana_NN (en producción si tiene dia7.tex)
    for n in sorted({int(r["semana"]) for r in plan}):
        carpeta = C.SEMANAS / f"semana_{n:02d}"
        if (carpeta / "dia7.tex").exists():
            en_disco[carpeta.name] = carpeta
    repaso7 = {int(r["semana"]) for r in C.leer_csv(C.DATOS / "dias.csv") if r["dia"] == "7" and r["tipo"] == "repaso"}
    orden = []
    for s in sorted({int(r["semana"]) for r in plan}):
        if semana is not None and str(s) != semana:
            continue
        orden += [r for r in plan if r["semana"] == str(s) and (not ids or r["id"] in ids)]
        sid = f"semana_{s:02d}"
        if s in repaso7 and (not ids or sid in ids):
            orden.append({"id": sid, "semana": str(s), "dia": "7", "tipo": "semana"})
    # Semana 9: los seis simulacros (contenido/simulacros/S<n>; el n-ésimo día «simulacro» de dias.csv)
    dias_sim = sorted(((int(r["semana"]), int(r["dia"])) for r in C.leer_csv(C.DATOS / "dias.csv")
                       if r["tipo"] == "simulacro"))
    for n, (s_, d_) in enumerate(dias_sim, start=1):
        if (semana is None or semana == "9") and (not ids or f"S{n}" in ids):
            carpeta = C.SIMULACROS / f"S{n}"
            if carpeta.is_dir():
                en_disco[f"S{n}"] = carpeta
            orden.append({"id": f"S{n}", "semana": str(s_), "dia": str(d_), "tipo": "simulacro"})
    # Parte final: las reconstrucciones (contenido/reconstrucciones/<id>, filas de reconstrucciones.csv)
    errores_csv, validos_r = [], set()
    con_reconstrucciones = semana == "R" or (semana is None and (C.RECONSTRUCCIONES / "reconstrucciones.csv").exists())
    if con_reconstrucciones:
        import reconstrucciones as R
        try:
            recons = R.leer()
            errores_csv = R.validar()
        except Exception as e:          # columnas que faltan o datos/ ilegibles
            recons, errores_csv = [], [f"{type(e).__name__}: {e}"]
        for e in errores_csv:
            print(f"[FALLA] contenido/reconstrucciones/reconstrucciones.csv: {e}")
        validos_r = {r["id"] for r in recons}
        for carpeta in sorted(p for p in C.RECONSTRUCCIONES.iterdir() if p.is_dir()) \
                if C.RECONSTRUCCIONES.is_dir() else []:
            en_disco[carpeta.name] = carpeta
            if carpeta.name not in validos_r:
                print(f"[FALLA] {carpeta.relative_to(C.LIBRO).as_posix()}: no es un id de reconstrucciones.csv")
                errores_csv.append(f"carpeta sin fila: {carpeta.name}")
        orden += [{"id": r["id"], "semana": "R", "dia": r["numero"][1:], "tipo": "reconstruccion"}
                  for r in recons if not ids or r["id"] in ids]
    filas, fallas, faltan = [], 0, []
    for r in orden:
        item = r["id"]
        carpeta = en_disco.get(item)
        if carpeta is None:
            faltan.append(f"{r['semana']}.{r['dia']} {item}")
            continue
        estado = {"item": item, "dia": f"{r['semana']}.{r['dia']}"}
        if (carpeta / "verificar.py").exists():
            code, out = ejecutar([sys.executable, str(carpeta / "verificar.py")], C.LIBRO)
            estado["verificar"] = "OK" if code == 0 else "FALLA"
            ultimas = [ln for ln in out.splitlines() if ln.startswith("[FALLA]")]
            estado["detalle"] = ultimas[:3]
            if r.get("tipo") == "reconstruccion":    # dos resoluciones: basta que una no coincida
                estado["ciega"] = ("pendiente" if "resolución ciega: pendiente" in out else
                                   "NO coincide" if "[FALLA] resolución ciega" in out else
                                   "coincide" if "[OK] resolución ciega" in out else "—")
            else:
                estado["ciega"] = ("coincide" if "[OK] resolución ciega" in out else
                                   "pendiente" if "resolución ciega: pendiente" in out else
                                   "NO coincide" if "resolución ciega" in out else "—")
        else:
            estado["verificar"], estado["detalle"], estado["ciega"] = "FALLA", ["falta verificar.py"], "—"
        inf = lint.Informe()
        lint.revisar_carpeta_item(carpeta, inf)
        for t in sorted(carpeta.glob("*.tex")):
            lint.revisar_tex(t, inf)
        if r.get("tipo") in ("semana", "simulacro"):
            estado["ciega"] = "—"
        estado["lint"] = "OK" if not inf.errores else f"FALLA ({len(inf.errores)})"
        estado["detalle"] += inf.errores[:3]
        if compilar and r.get("tipo") == "simulacro":
            code, out = ejecutar([sys.executable, str(C.LIBRO / "scripts" / "build.py"), "--simulacro", item[1:]],
                                 C.LIBRO)
            estado["compila"] = "OK" if code == 0 else "FALLA"
            estado["detalle"] += [ln for ln in out.splitlines() if ln.startswith("[FALLA]")][:3]
        elif compilar:
            if r.get("tipo") == "semana":   # el día 7 de la semana: build.py --item solo admite oficiales y herramientas
                orden_build = ["--semana", r["semana"], "--dias", f"{r['semana']}.{r['dia']}"]
            else:
                orden_build = ["--item", item]
            code, out = ejecutar([sys.executable, str(C.LIBRO / "scripts" / "build.py")] + orden_build, C.LIBRO)
            estado["compila"] = "OK" if code == 0 else "FALLA"
            estado["detalle"] += [ln for ln in out.splitlines() if ln.startswith("[FALLA]")][:3]
        else:
            estado["compila"] = "—"
        mal = (estado["verificar"] != "OK" or estado["lint"] != "OK" or estado["compila"] == "FALLA"
               or estado["ciega"] == "NO coincide"
               or (estricto and estado["ciega"] == "pendiente" and (item in validos_of or item in validos_r)))
        fallas += mal
        estado["ok"] = not mal
        filas.append(estado)

    print(f"{'':8}{'ítem':<14}{'día':<6}{'verificar':<11}{'lint':<11}{'ciega':<12}{'compila':<8}")
    for e in filas:
        marca = "[OK]   " if e["ok"] else "[FALLA]"
        print(f"{marca} {e['item']:<14}{e['dia']:<6}{e['verificar']:<11}{e['lint']:<11}{e['ciega']:<12}{e['compila']:<8}")
        if not e["ok"]:
            for d in e["detalle"]:
                print(f"           · {d}")
    if con_reconstrucciones and not ids:
        try:
            from claves_oficiales import practicas_del_cuerpo_con_clave_r
            for ruta, tipo, impresas, choques in practicas_del_cuerpo_con_clave_r():
                print(f"[AVISO] {ruta} ({tipo}): la respuesta {impresas} es la clave de {', '.join(choques)} "
                      "(el cuerpo no se cambia; solo informativo)")
        except Exception as e:
            print(f"[AVISO] no se pudo cotejar las prácticas del cuerpo con las claves de las reconstrucciones "
                  f"({type(e).__name__}: {e})")
    total = len(orden)
    hechos = len(filas)
    donde = " en las reconstrucciones" if semana == "R" else f" en la semana {semana}" if semana else ""
    print(f"\n{hechos} de {total} ítems con contenido" + donde
          + f" · {hechos - fallas} en verde · {fallas} con fallas · {len(faltan)} sin empezar"
          + (" · reconstrucciones.csv con errores" if errores_csv else ""))
    if semana and faltan:
        print("Sin empezar: " + ", ".join(faltan))
    if fallas or errores_csv:
        sys.exit(1)


if __name__ == "__main__":
    main()
