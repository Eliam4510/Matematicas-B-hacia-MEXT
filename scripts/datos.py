"""Genera la capa de datos del libro (datos/problemas.csv, plan.csv, dias.csv, herramientas.csv).

Fuentes (solo lectura; el corpus y las tablas del plan no están en el repositorio):
  corpus original                                 enunciados (Front) y claves (Answer); 157 filas
  versión oficial de 2023–2025                    sustituye al corpus en 2023, 2024 y 2025
  análisis del corpus (+ 2023–2025)               métodos y notas de cada problema
  tabla del corpus oficial                        metadatos de los 125 oficiales
  plan de estudio (días e ítems)                  plan de 9 semanas, día por día
  contenido/herramientas/*/meta.json              nombre editorial de cada herramienta (si existe)

Regla de orden: la herramienta de cada sub-tema se coloca inmediatamente ANTES del primer oficial de
su sub-tema (en el CSV del plan puede venir después). Solo cambia el orden, no los minutos.

Uso:  python scripts/datos.py        (sale con código 1 si falla alguna comprobación)
"""
import re
import sys
from collections import Counter, defaultdict

import comun as C

C.consola_utf8()
FALLAS = []

# Nombre editorial que ve el lector en el título de cada Herramienta, en el plan del día y en las
# remisiones. Prioridad: «nombre» de contenido/herramientas/<código>/meta.json > esta tabla > nombre
# del sub-tema. Estilo: sintagma nominal en español, sin códigos ni siglas, ≤ 8 palabras, como
# «Tangentes y cuerdas de una parábola». Quien redacta la herramienta puede afinarlo en meta.json.
NOMBRES_EDITORIALES = {
    "ALG.VABS": "Desigualdades con valor absoluto",
    "ALG.RAD": "Ecuaciones con radicales y raíces extrañas",
    "ALG.RACI": "Racionalización y conjugados",
    "ALG.SIM": "Expresiones simétricas en un número y su inverso",
    "ALG.AMGM": "Desigualdad entre las medias aritmética y geométrica",
    "ALG.MONO": "Máximos y mínimos por monotonía",
    "ALG.LOGICA": "Condición necesaria y condición suficiente",
    "CUA.VERT": "Forma canónica de la cuadrática y traslaciones",
    "CUA.DISC": "Discriminante y número de raíces reales",
    "CUA.VIETA": "Relaciones entre raíces y coeficientes",
    "CUA.DESIG": "Desigualdades cuadráticas",
    "ALG.COMP": "Composición e inversa de funciones",
    "ALG.RESTO": "Teorema del resto y raíces dobles",
    "ALG.PMIN": "Reducción de potencias con el polinomio mínimo",
    "ALG.VIETA3": "Intersección de una cúbica y una recta",
    "ALG.SISH": "Sistemas lineales homogéneos y determinante",
    "ALG.BINOM": "Binomio de Newton y término general",
    "ALG.DIV": "Divisores, primos y factorización",
    "ALG.ENT": "Ecuaciones en números enteros",
    "EXP.ECEXP": "Ecuaciones exponenciales",
    "LOG.PROP": "Propiedades de los logaritmos",
    "LOG.ECLOG": "Ecuaciones logarítmicas",
    "LOG.INEC": "Inecuaciones logarítmicas y dominio",
    "LOG.BASE": "Cambio de base y productos telescópicos",
    "LOG.DIG": "Número de cifras y primera cifra",
    "LOG.COMPAR": "Comparación de radicales, logaritmos y senos",
    "CAL.LIM": "Límites e indeterminaciones",
    "CAL.TANGEN": "Tangentes y cuerdas de una parábola",
    "CAL.TVM": "Teorema del valor medio",
    "CAL.CUBICA": "Estudio de una cúbica: signo y crecimiento",
    "CAL.EXTR": "Extremos y optimización con la derivada",
    "CAL.INFLEX": "Cúbica trasladada a su punto de inflexión",
    "CAL.COMPF": "Comparación de funciones por sus derivadas",
    "TRI.PIT": "Identidad pitagórica y suma de seno y coseno",
    "TRI.TANSUM": "Tangente de la suma de dos ángulos",
    "TRI.DOBLE": "Fórmulas del ángulo doble",
    "TRI.ANGREC": "Ángulo entre dos rectas",
    "TRI.ECTRI": "Ecuaciones e inecuaciones trigonométricas",
    "TRI.MAXMIN": "Máximos y mínimos trigonométricos",
    "GEO.TRIANG": "Triángulos: lados, ángulos y áreas",
    "GEO.CIRCUNS": "Circunferencia circunscrita y ángulo central",
    "GEO.CICLICO": "Cuadriláteros inscritos en una circunferencia",
    "GEO.POLINS": "Áreas de polígonos inscritos",
    "GEO.G3D": "Poliedros y volúmenes en el espacio",
    "GEO.CONC": "Rectas concurrentes y haces de rectas",
    "GEO.BISEC": "Bisectriz de un ángulo",
    "GEO.CIRREC": "Intersección de una circunferencia y una recta",
    "GEO.TANG": "Rectas tangentes a una circunferencia",
    "GEO.SECANT": "Circunferencias secantes",
    "GEO.CONICA": "Focos de la parábola y de la elipse",
    "CAL.INTDEF": "Integral definida e integración por partes",
    "CAL.INTABS": "Integrales con valor absoluto",
    "CAL.AREA": "Área entre curvas",
    "CAL.TFC": "Funciones definidas por una integral",
    "CAL.VOLSEC": "Volúmenes por secciones",
    "CAL.PARAM": "Curvas paramétricas: área y volumen",
    "VEC.PARAL": "Vectores paralelos y perpendiculares",
    "CPX.OPER": "Raíces de la unidad y potencias de complejos",
    "VEC.AREAS": "Vectores de posición y razones de áreas",
    "CPX.MOD": "Módulo de un número complejo",
    "CMB.PERM": "Permutaciones de cifras",
    "CMB.GRAFO": "Conteo de caminos en una red",
    "CMB.PASCAL": "Recurrencias tipo Pascal y combinaciones",
    "CMB.CUERDAS": "Regiones determinadas por cuerdas",
    "PRO.DADOS": "Probabilidad con dados",
    "EST.MEDIA": "Media, varianza y desviación estándar",
    "SUC.PA": "Progresiones aritméticas",
    "SUC.ENTERA": "Sumas con parte entera",
    "SUC.BLOQ": "Sucesiones agrupadas en bloques",
    "SUC.CONJ": "Conjuntos definidos por progresiones",
    "SUC.REC1": "Recurrencias lineales de primer orden",
    "SUC.ITER": "Iteración de funciones lineales",
}


def ok(cond, msg):
    if cond:
        print(f"[OK] {msg}")
    else:
        print(f"[FALLA] {msg}")
        FALLAS.append(msg)


def similares_a_ids(texto):
    ids = []
    for anio, prob in re.findall(r"\[B (\d{4}) ([^\]]+)\]", texto or ""):
        ids.append(C.id_de(anio, prob))
    return ids


def main():
    # ------------------------------------------------------------------ fuentes
    maestro = C.leer_csv(C.MATH_B)
    oficial_nuevo = C.leer_csv(C.OFICIAL_2023_2025)
    analisis = C.leer_csv(C.MATH_B_ANALISIS)
    analisis_nuevo = C.leer_csv(C.ANALISIS_2023_2025)
    corpus = C.leer_csv(C.CORPUS)
    plan_dias = C.leer_csv(C.PLAN_DIAS)
    plan_items = C.leer_csv(C.PLAN_ITEMS)

    ok(len(maestro) == 157, f"Math_B.CSV tiene 157 filas (leídas {len(maestro)})")
    textos = {}
    for r in maestro:
        anio = int(r["MEXT_Year"])
        if anio in C.ANIOS_OFICIALES and anio not in (2023, 2024, 2025):
            textos[C.id_de(anio, r["Problem"])] = r
    for r in oficial_nuevo:
        textos[C.id_de(int(r["MEXT_Year"]), r["Problem"])] = r
    met = {}
    for r in analisis:
        anio = int(r["MEXT_Year"])
        if anio in C.ANIOS_OFICIALES and anio not in (2023, 2024, 2025):
            met[C.id_de(anio, r["Problem"])] = r
    for r in analisis_nuevo:
        met[C.id_de(int(r["MEXT_Year"]), r["Problem"])] = r

    por_id = {r["id"]: r for r in corpus}
    ok(len(corpus) == 125 and len(por_id) == 125, "corpus: 125 oficiales con id único")
    ok(set(textos) == set(por_id), "enunciados: los 125 ids del corpus tienen fila en Math_B.CSV / CSV oficial 2023–2025 y no sobra ninguna")
    ok(all(int(r["anio"]) in C.ANIOS_OFICIALES for r in corpus), "corpus: ningún año reconstruido (2021, 2022, 2026, 2027)")
    ok(all(textos[i]["Source"].startswith("MEXT oficial") for i in textos if i.startswith(("B2023", "B2024", "B2025"))),
       "2023–2025: enunciado y clave vienen del CSV oficial (fuente «MEXT oficial»)")
    ok(set(met) == set(por_id), "análisis: los 125 oficiales tienen fila de métodos")

    # ------------------------------------------------------------------ plan: orden de las herramientas
    items = [dict(i) for i in plan_items]
    for n, it in enumerate(items):
        it["_pos"] = n
    oficiales_plan = [i for i in items if i["tipo"] == "oficial"]
    herr_plan = [i for i in items if i["tipo"] == "herramienta"]
    ok(len(oficiales_plan) == 125 and len({i["id"] for i in oficiales_plan}) == 125, "plan: 125 oficiales únicos")
    ok(set(i["id"] for i in oficiales_plan) == set(por_id), "plan: son exactamente los 125 del corpus")
    ok(len(herr_plan) == 72 and len({i["id"] for i in herr_plan}) == 72, "plan: 72 herramientas únicas")
    sub_cod = {r["subtema_cod"] for r in corpus}
    ok({i["id"] for i in herr_plan} == sub_cod, "plan: una herramienta por cada uno de los 72 sub-temas")

    # Reordenar: cada herramienta que en el plan va DESPUÉS de su primer oficial se coloca
    # justo antes de él. Una herramienta que ya va antes (lectura previa, p. ej. CMB.PERM en el 7.5,
    # cuyo primer oficial es del 7.6) se queda en su día; si va pegada delante de otra herramienta
    # que se adelanta, se adelanta con ella (mismo bloque, mismo orden).
    def primer_oficial_pos(lista, sub):
        return next(k for k, i in enumerate(lista) if i["tipo"] == "oficial" and i["subtema"] == sub)

    orden = list(items)
    for h in herr_plan:
        k_h = orden.index(h)
        k_o = primer_oficial_pos(orden, h["subtema"])
        if k_h < k_o:
            continue
        bloque = [h]
        k = k_h - 1
        while k >= 0 and orden[k]["tipo"] == "herramienta" and orden[k]["subtema"] != h["subtema"] \
                and orden.index(orden[k]) < primer_oficial_pos(orden, orden[k]["subtema"]) \
                and (orden[k]["semana"], orden[k]["dia"]) == (h["semana"], h["dia"]):
            bloque.insert(0, orden[k])
            k -= 1
        for b in bloque:
            orden.remove(b)
        k_o = primer_oficial_pos(orden, h["subtema"])
        orden[k_o:k_o] = bloque
    movidas_de_dia = [i["id"] for i in orden if i["tipo"] == "herramienta"
                      and (lambda o: (o["semana"], o["dia"]) != (i["semana"], i["dia"]))(orden[primer_oficial_pos(orden, i["subtema"])])
                      and orden.index(i) > primer_oficial_pos(orden, i["subtema"])]
    ok(not movidas_de_dia, f"orden: ninguna herramienta cambia de día al colocarse antes de su primer oficial {movidas_de_dia or ''}")
    ok(all(i == j for i, j in zip(sorted((x["semana"], x["dia"]) for x in orden), [(x["semana"], x["dia"]) for x in orden])),
       "orden: el reordenamiento no saca a ningún ítem de su día")
    reordenadas = sum(1 for h in herr_plan if orden.index(h) > primer_oficial_pos(orden, h["subtema"]))
    ok(reordenadas == 0, "orden: en plan.csv cada herramienta queda antes del primer oficial de su sub-tema")
    antes_r1 = sum(1 for h in herr_plan if items.index(h) > primer_oficial_pos(items, h["subtema"]))
    print(f"     (en el CSV del plan venían {antes_r1} herramientas después de su primer oficial; ya están antes)")

    # Días
    dias = {(int(d["semana"]), int(d["dia"])): d for d in plan_dias}
    ok(len(dias) == 63, "plan: 63 días (9 semanas de 7)")
    s3_dia, frio_dia, recordatorio = {}, {}, {}
    for (s, d), fila in dias.items():
        for tok in fila["calentamiento"].split():
            if tok.startswith("S3·"):
                s3_dia[tok[3:]] = f"{s}.{d}"
        for pid in fila["en_frio"].split():
            frio_dia[pid] = f"{s}.{d}"
        for cod, pid in re.findall(r"Recordatorio (H\.[A-Z]+)\((B[\d-]+)\)", fila["fichas_extra"]):
            recordatorio[pid] = cod

    # Orden global y numeración
    contador_dia = Counter()
    numero = {}
    n_of = 0
    plan_filas = []
    for g, it in enumerate(orden, start=1):
        s, d = int(it["semana"]), int(it["dia"])
        contador_dia[(s, d)] += 1
        fila = {"orden_global": g, "semana": s, "dia": d, "orden_dia": contador_dia[(s, d)], "tipo": it["tipo"],
                "id": it["id"], "subtema": it["subtema"], "unidad": it["unidad"],
                "min_esencial": it["min_esencial"], "min_completo": it["min_completo"], "s3_min": it["s3_min"],
                "numero": "", "primer_oficial": ""}
        if it["tipo"] == "oficial":
            n_of += 1
            numero[it["id"]] = n_of
            fila["numero"] = n_of
        plan_filas.append(fila)
    primer_oficial = {}
    for f in plan_filas:
        if f["tipo"] == "oficial" and f["subtema"] not in primer_oficial:
            primer_oficial[f["subtema"]] = f["id"]
    for f in plan_filas:
        if f["tipo"] == "herramienta":
            f["primer_oficial"] = primer_oficial[f["subtema"]]
    pos = {f["id"]: f["orden_global"] for f in plan_filas}
    ok(all(pos[f["id"]] < pos[primer_oficial[f["subtema"]]] for f in plan_filas if f["tipo"] == "herramienta"),
       "plan.csv: cada herramienta va antes de su primer oficial")
    previas = [f["id"] for f in plan_filas if f["tipo"] == "herramienta"
               and any(g["tipo"] == "oficial" and pos[f["id"]] < g["orden_global"] < pos[f["primer_oficial"]] for g in plan_filas)]
    print(f"     (herramientas de lectura previa, separadas de su primer oficial por otros oficiales: {' '.join(previas) or 'ninguna'})")
    ok(sorted(numero.values()) == list(range(1, 126)), "plan.csv: oficiales numerados del 1 al 125 en orden de estudio")
    minutos_ok = all(
        abs(sum(float(f["min_esencial"]) for f in plan_filas if (f["semana"], f["dia"]) == k)
            - sum(float(i["min_esencial"]) for i in items if (int(i["semana"]), int(i["dia"])) == k)) < 1e-9
        for k in dias)
    ok(minutos_ok, "plan.csv: los minutos de cada día no cambian con el reordenamiento")

    C.escribir_csv(C.DATOS / "plan.csv", plan_filas,
                   ["orden_global", "semana", "dia", "orden_dia", "tipo", "id", "numero", "subtema", "unidad",
                    "primer_oficial", "min_esencial", "min_completo", "s3_min"])

    # ------------------------------------------------------------------ dias.csv
    dias_filas = []
    for (s, d), fila in sorted(dias.items()):
        dias_filas.append({
            "semana": s, "dia": d, "tipo": fila["tipo"], "titulo": fila["titulo"], "unidades": fila["unidades"],
            "items": " ".join(f["id"] for f in plan_filas if (f["semana"], f["dia"]) == (s, d)),
            "calentamiento": " ".join(t[3:] for t in fila["calentamiento"].split() if t.startswith("S3·")),
            "calentamiento_texto": "" if fila["calentamiento"].startswith("S3·") else fila["calentamiento"],
            "en_frio": fila["en_frio"], "min_esencial": fila["min_esencial"], "min_completo": fila["min_completo"],
            "dia_largo": "sí" if int(fila["min_esencial"]) > 125 else "",
        })
    C.escribir_csv(C.DATOS / "dias.csv", dias_filas,
                   ["semana", "dia", "tipo", "titulo", "unidades", "items", "calentamiento", "calentamiento_texto",
                    "en_frio", "min_esencial", "min_completo", "dia_largo"])

    # ------------------------------------------------------------------ problemas.csv
    anios_sub = defaultdict(set)
    for r in corpus:
        anios_sub[r["subtema_cod"]].add(int(r["anio"]))
    prob_filas = []
    claves_vacias = []
    for f in plan_filas:
        if f["tipo"] != "oficial":
            continue
        pid = f["id"]
        r, t, a = por_id[pid], textos[pid], met[pid]
        clave = C.extraer_clave(t["Answer"])
        if not clave:
            claves_vacias.append(pid)
        sin_clave = "sin clave" in r["fuente"]
        prob_filas.append({
            "id": pid, "numero": numero[pid], "cita": C.cita_libro(pid), "cita_breve": C.cita_breve(pid),
            "anio": r["anio"], "era": r["era"], "seccion": r["seccion"], "problema": r["problema"],
            "puntos": "" if sin_clave else r["puntos"], "puntos_estimados": r["puntos"] if sin_clave else "",
            "casillas": r["casillas"], "pts_por_casilla": r["pts_por_casilla"],
            "tema": r["tema"], "tema2": r["tema2"], "subtema": r["subtema"], "subtema_cod": r["subtema_cod"],
            "unidad": r["unidad"], "dificultad": r["dificultad"], "t_obj": r["t_obj"], "t_techo": r["t_techo"],
            "frec_subtema": r["frec_subtema"],
            "anios_subtema": " ".join(str(x) for x in sorted(anios_sub[r["subtema_cod"]])),
            "prioridad": r["prioridad"], "similares": " ".join(similares_a_ids(r["similares"])),
            "semana": f["semana"], "dia": f["dia"], "orden_global": f["orden_global"],
            "herramienta": r["subtema_cod"], "primero_de_subtema": "sí" if primer_oficial[r["subtema_cod"]] == pid else "",
            "recordatorio": recordatorio.get(pid, ""), "transferencia_dia": s3_dia.get(pid, ""),
            "en_frio_dia": frio_dia.get(pid, ""),
            "clave_fuente": "verificación propia (sin clave oficial)" if sin_clave else "clave oficial",
            "enunciado": t["Front"], "respuesta_oficial": t["Answer"],
            "clave": " | ".join(clave), "metodo": a["Method"], "notas_analisis": a["Notes"], "fuente": t["Source"],
        })
    campos_prob = ["id", "numero", "cita", "cita_breve", "anio", "era", "seccion", "problema", "puntos",
                   "puntos_estimados", "casillas", "pts_por_casilla", "tema", "tema2", "subtema", "subtema_cod", "unidad",
                   "dificultad", "t_obj", "t_techo", "frec_subtema", "anios_subtema", "prioridad", "similares",
                   "semana", "dia", "orden_global", "herramienta", "primero_de_subtema", "recordatorio",
                   "transferencia_dia", "en_frio_dia", "clave_fuente", "enunciado", "respuesta_oficial", "clave",
                   "metodo", "notas_analisis", "fuente"]
    C.escribir_csv(C.DATOS / "problemas.csv", prob_filas, campos_prob)
    ok(len(prob_filas) == 125 and len({p["id"] for p in prob_filas}) == 125, "problemas.csv: 125 oficiales únicos")
    ok(not any(int(p["anio"]) in C.ANIOS_RECONSTRUIDOS for p in prob_filas), "problemas.csv: ninguna reconstrucción (2021, 2022, 2026, 2027)")
    ok(Counter(p["anio"] for p in prob_filas) == Counter(r["anio"] for r in corpus), "problemas.csv: mismos problemas por año que el corpus")
    ok(not claves_vacias, f"problemas.csv: todas las claves tienen al menos una casilla extraída {claves_vacias or ''}")
    ok(sum(1 for p in prob_filas if p["clave_fuente"].startswith("verificación propia")) == 7,
       "problemas.csv: los 7 de 2006 marcados «verificación propia (sin clave oficial)»")
    ok(sum(1 for p in prob_filas if p["transferencia_dia"]) >= 120,
       f"problemas.csv: {sum(1 for p in prob_filas if p['transferencia_dia'])} oficiales con día de práctica de transferencia")
    falta_s3 = [p["id"] for p in prob_filas if not p["transferencia_dia"]]
    if falta_s3:
        print(f"     (sin día de transferencia en el plan: {' '.join(falta_s3)})")

    # ------------------------------------------------------------------ herramientas.csv
    sub_nombre = {r["subtema_cod"]: r["subtema"] for r in corpus}
    sub_tema = {r["subtema_cod"]: r["tema"] for r in corpus}
    herr_filas = []
    for f in plan_filas:
        if f["tipo"] != "herramienta":
            continue
        cod = f["id"]
        meta = C.leer_json(C.HERRAMIENTAS / cod / "meta.json", {}) or {}
        ofs = [p["id"] for p in prob_filas if p["subtema_cod"] == cod]
        herr_filas.append({
            "codigo": cod, "nombre": meta.get("nombre") or NOMBRES_EDITORIALES.get(cod) or sub_nombre[cod],
            "nombre_fuente": ("meta.json" if meta.get("nombre") else
                              "propuesto (scripts/datos.py)" if cod in NOMBRES_EDITORIALES else
                              "provisional (nombre del sub-tema)"),
            "subtema": sub_nombre[cod], "tema": sub_tema[cod], "unidad": f["unidad"],
            "semana": f["semana"], "dia": f["dia"], "orden_global": f["orden_global"],
            "primer_oficial": f["primer_oficial"], "oficiales": " ".join(ofs), "n_oficiales": len(ofs),
            "anios": " ".join(str(x) for x in sorted(anios_sub[cod])),
            "min_esencial": f["min_esencial"], "estado": meta.get("estado", "sin empezar"),
        })
    C.escribir_csv(C.DATOS / "herramientas.csv", herr_filas,
                   ["codigo", "nombre", "nombre_fuente", "subtema", "tema", "unidad", "semana", "dia", "orden_global",
                    "primer_oficial", "oficiales", "n_oficiales", "anios", "min_esencial", "estado"])
    ok(len(herr_filas) == 72, "herramientas.csv: 72 herramientas")
    ok(all(h["orden_global"] < pos[h["primer_oficial"]] for h in herr_filas),
       "herramientas.csv: cada herramienta va antes de su primer oficial")
    ok(sum(h["n_oficiales"] for h in herr_filas) == 125, "herramientas.csv: entre todas cubren los 125 oficiales")
    nombres = [h["nombre"] for h in herr_filas]
    ok(len(set(nombres)) == len(nombres) and all(n.strip() for n in nombres),
       "herramientas.csv: 72 nombres editoriales distintos y no vacíos")
    ok(not [n for n in nombres if re.search(r"\b[A-Z]{2,4}\.[A-Z0-9]{2,}\b|/", n)],
       "herramientas.csv: ningún nombre lleva códigos internos ni barras")
    ok(set(NOMBRES_EDITORIALES) == {h["codigo"] for h in herr_filas},
       "herramientas.csv: la tabla de nombres editoriales cubre exactamente los 72 códigos del plan")

    print(f"\nEscritos: datos/problemas.csv ({len(prob_filas)}), datos/plan.csv ({len(plan_filas)}), "
          f"datos/dias.csv ({len(dias_filas)}), datos/herramientas.csv ({len(herr_filas)})")
    if FALLAS:
        print(f"\n{len(FALLAS)} comprobaciones fallaron.")
        sys.exit(1)
    print("Todas las comprobaciones en verde.")


if __name__ == "__main__":
    main()
