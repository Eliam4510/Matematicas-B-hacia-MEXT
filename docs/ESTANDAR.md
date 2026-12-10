# Estándar de contenido y composición · Matemáticas B hacia MEXT

Este documento fija cómo se escribe, se verifica y se compone cada pieza del libro «Matemáticas B hacia MEXT»: anatomía de las piezas, registro, API de macros y entornos, protocolo de verificación, extensión, figuras, dificultad y marcas, notación, criterios de «terminado», casos especiales, composición y formato de los simulacros. Está pensado para quien quiera entender el libro, modificarlo o contribuir a él; la licencia CC BY-NC-SA 4.0 (véase [`LICENSE`](../LICENSE)) lo permite.

Las citas del tipo «ESTANDAR §6» o «§4.5» que aparecen en el código del repositorio (`scripts/`, `clase/`, `contenido/`) remiten a las secciones de este documento. La numeración de secciones y subsecciones es estable: no se fusiona ni se renumera.

**Ejemplo de oro** (la referencia que se copia): [`contenido/herramientas/CAL.TANGEN/`](../contenido/herramientas/CAL.TANGEN/) y [`contenido/oficiales/B2019-1-3/`](../contenido/oficiales/B2019-1-3/). Es el modelo de forma y de calidad del libro. Ante cualquier duda de forma, se hace como allí.

---

## Índice

1. Qué es el libro y quién decide qué
2. Nivel del lector
3. Estructura del repositorio y de cada ítem
4. Anatomía obligatoria y orden de cada pieza
5. Registro y palabras prohibidas
6. API de contenido (entornos y macros)
7. Protocolo de verificación
8. Extensión orientativa según la dificultad
9. Figuras
10. Dificultad, puntos y marcas
11. Notación
12. Cuatro observaciones de diseño
13. Producción por semanas
14. Lista de comprobación de «terminado»
15. Casos especiales
16. Dudas abiertas
17. Composición: `clase/mextlibro.cls` y `scripts/build.py`
18. Simulacros de la semana 9
19. Reconstrucciones (parte final)

---

## 1. Qué es el libro y quién decide qué

- **Obra.** Libro público y gratuito, en español, para aspirantes a la beca MEXT. Enseña los **125 problemas oficiales** de Matemáticas B del examen MEXT de pregrado (17 exámenes: 2006–2010, 2012–2020, 2023–2025). De los exámenes cuyos cuadernillos no se publicaron (2021, 2022, 2026 y 2027) solo existen reconstrucciones escritas de memoria por aspirantes: 29 de sus problemas van en una **parte final**, fuera del plan de nueve semanas y con la etiqueta «Reconstrucción» (§19). No cuentan entre los 125 oficiales, no están en `datos/` y el cuerpo del libro no remite a ellos.
- **Formato.** 7 × 10 in, PDF a color, LuaLaTeX.
- **Plan.** 9 semanas, día por día ([`datos/plan.csv`](../datos/plan.csv), [`datos/dias.csv`](../datos/dias.csv)). La herramienta de cada sub-tema va **antes** de su primer oficial; los demás problemas del sub-tema se intentan en frío.
- **Entrega por semanas.** Cada semana se compila como PDF independiente (`salida/semana_01.pdf`, …), además del libro completo.
- **Corrección matemática.** No depende de una lectura aislada; la garantizan capas comprobables: `verificar.py` con SymPy sobre cada renglón, la clave oficial, la resolución ciega independiente, la compilación sin cajas sobrellenas y el lint (§7).
- **Contenido y composición, separados.** El contenido se escribe con el API de §6. Nadie maqueta a mano: no hay páginas, saltos, espacios ni colores en el contenido. El flujo, los folios, las cabeceras y las remisiones los pone la clase ([`clase/mextlibro.cls`](../clase/mextlibro.cls); reglas de composición en §17).
- **Revisión independiente.** Nadie aprueba su propio trabajo: una pieza no se da por buena hasta que la revisa alguien distinto de quien la redactó; si encuentra defectos, se corrigen y se revisa de nuevo (§13).
- **Convenciones vigentes** (son parámetros de diseño: pueden cambiarse):
  1. **Numeración:** los 125 oficiales, del 1 al 125 en el orden de estudio (`numero` de `datos/plan.csv`). Las prácticas heredan el número (54 a, 54 b, 54 c) y las respuestas se ordenan por él. En cada pieza conviven solo el número, la cita «MEXT 2019 · Sección 1 · Pregunta 3» y el folio; la forma breve «2019 · 1-(3)» solo va en las tablas del plan (de la semana y del día). Detalle en §10.
  2. **Extensión:** Solución de un corto ≤ 2 páginas y de un largo ≤ 3; «Para profundizar» es opcional, solo con una herramienta de nivel real que el examen premia (orientativo: 1 de cada 3–4 problemas). Se mantiene la barrera: Problema en recto y Solución al dorso. Detalle en §8.
  3. **Tipografía, pareja 1:** XCharter + XCharter Math (texto y matemática), Source Sans 3 (títulos, rótulos y datos) y New Computer Modern (enunciados en inglés). La pareja 2 (STIX Two + IBM Plex Sans) es la opción `pareja2` de la clase.

## 2. Nivel del lector

El lector **ya sabe**: derivar e integrar; manipulación algebraica, polinomios y despejes; funciones; sucesiones y series; vectores, matrices y determinantes. Es el nivel de un aspirante de Ciencias Naturales A que presenta Matemáticas B.

- **No se enseñan bases.** No se explica qué es una derivada, una tangente, una primitiva ni una factorización. Se dice **qué resultado se usa y por qué**.
- **Se explica completo cada problema:**
  - qué pide el problema y qué evalúa MEXT;
  - qué herramienta se usa y por qué funciona;
  - el desarrollo numérico completo, con la justificación de cada renglón.
- **Consejos de nivel:** fórmulas y técnicas avanzadas con su porqué (como la fórmula de 1/6), la matemática detrás del problema y el método directo frente al general.
- **No es un solucionario escueto ni un libro de primaria.** Completo, pero sin obsesionarse con explicarlo absolutamente todo: el lector dispone de otras fuentes de consulta (internet, tutorías).
- Referencia de tono y densidad: el **Chart** (チャート式). Del libro de soluciones del Chart se toma la densidad numérica de las respuestas.

## 3. Estructura del repositorio y de cada ítem

```
.                              raíz del repositorio git
├─ README.md · LICENSE · VERSION
├─ docs/
│  ├─ ESTANDAR.md              este documento
│  ├─ COMPILAR.md              compilar y adaptar el libro
│  ├─ VERIFICACION.md          cómo se revisó el libro
│  └─ img/                     imágenes de la documentación
├─ datos/                      GENERADO por scripts/datos.py (no editar a mano)
│  ├─ problemas.csv            125 oficiales: enunciado, clave, metadatos, semana y día
│  ├─ plan.csv                 orden de estudio (herramienta antes de su primer oficial), ítem por ítem
│  ├─ dias.csv                 63 días: título, ítems, calentamiento, en frío, minutos
│  └─ herramientas.csv         72 herramientas: nombre editorial, sub-tema, primer oficial
├─ contenido/
│  ├─ oficiales/<id>/          un problema oficial (p. ej. B2019-1-3)
│  ├─ herramientas/<código>/   una herramienta (p. ej. CAL.TANGEN)
│  ├─ semanas/semana_NN/       semana.json (título, lema, presentación), dia7.tex,
│  │                           respuestas_dia7.tex, verificar.py
│  ├─ preliminares/            Parte 0: formulario, introducción, «cómo está organizado», símbolos
│  ├─ simulacros/              simulacros de la semana 9 (§18)
│  └─ reconstrucciones/        parte final (§19): reconstrucciones.csv (sus datos, se edita a mano),
│                              introduccion.tex y una carpeta por pieza (p. ej. R2026-1-3)
├─ plantillas/                 esqueletos que copia scripts/nuevo.py (oficial/, herramienta/, semana/,
│                              reconstruccion/)
├─ clase/                      mextlibro.cls (API y flujo) + mextestilo.sty (estilo gráfico);
│                              mextformulario.sty, mextcomousar.sty (con comousar/), mextsimulacro.sty,
│                              mextreconstruccion.sty (parte final)
├─ scripts/                    build.py (PDF por semana, libro, día o ítem), datos.py, verif.py,
│                              latexsym.py, lint.py, verificar_todo.py, nuevo.py,
│                              prueba_mutacion.py, comun.py, claves_oficiales.py,
│                              verif_simulacro.py, version_digital.py, miniaturas_como_usar.py,
│                              reconstrucciones.py (lee y valida reconstrucciones.csv)
└─ salida/                     PDF y vistas previas (ignorado por git)
```

**Ids.** Oficial: `B<año>-<sección>[-<pregunta>]` (`B2019-1-3` = 2019, sección 1, pregunta 3; `B2012-2` = 2012, problema largo 2). Herramienta: el código del sub-tema (`CAL.TANGEN`). Reconstrucción: `R<año>-<sección>[-<pregunta>]` (`R2026-1-3`, `R2027-2`), con la misma lectura que un oficial; su número impreso es otro (R1 … R29, §19). Los ids y códigos son internos: **nunca se imprimen** (§5); para citar se usan las macros de §6.8.

**Carpeta de un oficial** `contenido/oficiales/<id>/`:

| Archivo | Obligatorio | Qué contiene |
|---|---|---|
| `enunciado.tex` | sí | Cara A: enunciado original en inglés, traducción, vocabulario |
| `solucion.tex` | sí | Cara B: Estrategia, Solución, Respuesta, Discusión, Trampa, Lo que te llevas |
| `practica.tex` | sí | Práctica: gemela, variación, transferencia |
| `respuestas.tex` | sí | Pistas y respuestas de las tres prácticas (van al final de la semana) |
| `profundizar.tex` | no | Para profundizar (solo si aporta una herramienta de nivel real) |
| `figuras/*.tex` | si hay figuras | Un archivo TikZ/pgfplots por figura |
| `meta.json` | sí | Estado editorial (abajo) |
| `verificar.py` | sí | Verificación (§7) |
| `resolucion_ciega.json` | para «terminado» | Respuestas de la resolución ciega (§7.5) |

**Carpeta de una herramienta** `contenido/herramientas/<código>/`: `herramienta.tex`, `figuras/`, `meta.json`, `verificar.py`. El nombre que ve el lector sale de `datos/herramientas.csv`: un nombre editorial propuesto para las 72 (tabla `NOMBRES_EDITORIALES` de `scripts/datos.py`), que quien redacta la herramienta puede afinar con `"nombre"` en `meta.json` (sintagma nominal, ≤ 8 palabras, sin siglas ni barras, como «Tangentes y cuerdas de una parábola»).

**`meta.json`** (oficial): `id`, `tipo`, `estado` (`redactando` · `verificado` · `terminado`), `profundizar` (true/false), `figuras`, `herramientas_citadas`, `problemas_citados`, `dificultad_propuesta` (null o un nivel con su motivo; no se imprime) y `notas`. De una herramienta: `codigo`, `tipo`, `nombre`, `estado`, `figuras`, `notas`. Tras cambiar el `nombre` de una herramienta hay que volver a ejecutar `python scripts/datos.py`.

**Carpeta de una reconstrucción** `contenido/reconstrucciones/<id>/`: los mismos archivos que un oficial, salvo `profundizar.tex`, que no lleva; `resolucion_ciega.json` es obligatorio y doble (§7.6). Detalle en §19.

**Crear un ítem:** `python scripts/nuevo.py B2012-2` (o `--semana 4`, que crea además `contenido/semanas/semana_04/` con `semana.json` y el día 7). Una reconstrucción se crea igual, desde su fila de `contenido/reconstrucciones/reconstrucciones.csv`: `python scripts/nuevo.py R2026-1-3`, o `--reconstrucciones` para todas las filas que aún no tienen carpeta. Copia las plantillas con el id y la cita (y, en una reconstrucción, el número R) ya puestos; nunca sobrescribe lo que existe.

## 4. Anatomía obligatoria y orden de cada pieza

Orden de estudio de un día, generado desde `datos/plan.csv`:

> **Cabecera del día** → **Plan del día** → [Calentamiento] → (Herramienta → Problema → Solución → Práctica → [Para profundizar]) × n → Cierre

Las **Pistas y respuestas** de toda la semana van al final de la semana.

En las listas de piezas de esta sección, «(clase)» indica lo que genera la clase y «(contenido)» lo que se escribe en los archivos de la pieza.

### 4.1 Día (lo genera la clase; no se escribe a mano)

- **Cabecera del día:** «SEMANA n · DÍA d», título del día (`dias.csv`), tema, «Duración prevista» (minutos del plan), «Fecha» y «Tiempo empleado».
- **Plan del día (agenda):** una fila por pieza, en el orden de `plan.csv`, con casilla □, página y minutos:
  1. calentamiento: las prácticas de transferencia de los oficiales del día d − 3;
  2. cada herramienta;
  3. cada oficial: intento + estudio de la solución + práctica gemela;
  4. cierre: escribir de memoria «Lo que te llevas»;
  5. al final, el total y lo opcional (variaciones, prácticas adicionales d–f y Para profundizar; las adicionales van sin minutos, porque `datos/` no los trae).
- En los días de más de 125 min, el aviso de día largo.

### 4.2 Herramienta (`herramienta.tex`)

Va **antes** del primer oficial de su sub-tema. Es un repaso útil, no una lección: «ya sabes cálculo, pero no las herramientas para resolver el problema».

| Pieza | Contenido |
|---|---|
| Título | Nombre editorial (de `meta.json`); lo imprime la clase |
| **Resultado** | Enunciado exacto, con hipótesis. Figura lateral si ayuda |
| **Demostración** | Breve, en `Cuenta`, con la justificación de cada renglón |
| **Cuándo sirve en el examen** | 2–4 señales del enunciado que la piden y para qué sirve (también como comprobación) |
| **Cuándo no sirve** | Sus límites y qué usar entonces |
| Primera aplicación | Lo genera la clase (primer oficial del sub-tema) |

### 4.3 Problema · recto (`enunciado.tex` + piezas de la clase)

Siempre en página **impar** (recto); la solución queda **al dorso** (barrera de página).

1. **Cabecera** (clase): número grande, cita «MEXT 2019 · Sección 1 · Pregunta 3», «Nivel n de 5» con cinco cuadros.
2. **Ficha técnica** (clase, desde `problemas.csv`):
   - tipo, tema › sub-tema, tiempo objetivo, tiempo límite, puntos y casillas;
   - herramienta (con remisión), problemas afines y frecuencia del tema en los 17 exámenes.
3. **Enunciado original** (contenido): inglés **literal** de `problemas.csv`, con `\casilla{n}`.
4. **Traducción** (contenido): fiel, con `\cnum{n}` en lugar de las casillas.
5. **Vocabulario** (contenido): 2–4 términos técnicos.
6. **Instrucción de intento y registro** (clase): tiempo límite y, al pie de la página, el bloque compacto de registro: rayas de respuesta por casilla, «Tiempo empleado», «Casillas correctas» y «Solución al dorso». No hay cuadrícula: el desarrollo se hace en cuaderno aparte (§17).

### 4.4 Solución · verso (`solucion.tex`)

Orden **obligatorio** (el lint lo comprueba). Lo primero, la reimpresión del enunciado en un recuadro de filete doble sin relleno, a 9 pt, como en el diseño base (la pone la clase; sin el rótulo del inciso si el enunciado tiene uno solo).

| # | Pieza | Qué debe tener |
|---|---|---|
| 1 | **Estrategia** | Qué pide el problema; qué evalúa MEXT; qué herramienta y por qué funciona; cómo procedemos. 3–8 líneas. Si hay figura, va lateral a la Estrategia |
| 2 | **Solución** | Todos los renglones de la cuenta en `Cuenta`, cada uno con su justificación en la columna derecha (o vacía si es obvio). En los largos, por incisos con `\Parte` |
| 3 | **Respuesta** | `\Respuesta[nota]{\Valor{1}{…}…}` con todas las casillas, en el orden de la clave. Nota opcional: reparto de puntos o formas que acepta la clave, solo si están en la clave oficial |
| 4 | **Discusión** | `\Apartado`s: **generalización** (escrita para este problema, no como fórmula abstracta), **la matemática detrás** (qué concepto evalúa MEXT, teoremas relacionados) y **método directo frente a método general** (con minutos y alcance de cada uno), cuando existan |
| 5 | **Trampa** | Razonamiento erróneo típico (tachado, con sus cuentas), dónde está el error y la comprobación de cinco segundos |
| 6 | **Lo que te llevas** | 1–3 reglas para la hoja de fórmulas |

### 4.5 Práctica (`practica.tex`)

Tres ejercicios fijos, siempre los tres y en este orden, y después hasta tres prácticas adicionales, opcionales para el lector, solo donde aporten. Sus números («55 a, b, c» y «55 d, e, f») y sus rótulos los pone la clase.

1. **Práctica gemela:** mismo esqueleto que el oficial, otros números y ningún paso en blanco. En el idioma del oficial: en inglés con `\casilla` dentro de `VozExamen` si el oficial lo está. Tiempo objetivo: el del oficial (en los largos, solo los incisos clave). Si los números del oficial tienen una propiedad que la solución aprovecha (terna pitagórica, cuadrado perfecto, ángulo notable, raíz común, factorización limpia), la gemela la conserva con otros números que también la cumplan: nunca se cambian los números a ciegas.
2. **Práctica con variación** (opcional para el lector): cambia un rasgo estructural (condición, dominio o pregunta inversa). En español.
3. **Práctica de transferencia:** otra superficie, la misma idea. Se resuelve en el calentamiento del día d + 3. En español en las semanas 1–5 y en inglés (`VozExamen`) desde la semana 6.

**Prácticas adicionales** (opcionales para el lector). Se eligen por problema y no se rellena: si un tipo no aporta nada en un problema, no se pone. Van siempre tras la transferencia y en este orden; su letra sigue a la c por orden de aparición (d, e, f solo para las que existan: un oficial con combinada e intención lleva d y e). En español.

4. **Práctica combinada** («hija de dos problemas»): une la idea del oficial con un sub-tema ya visto (una semana anterior o el mismo día), como hace MEXT cuando recicla la idea de un año con un tema de otro. Las combinaciones salen de la columna «similares» y de los sub-temas que los exámenes oficiales combinan de verdad; sin sub-tema previo (el primer problema del libro), con conocimiento de bachillerato. Debe usar de verdad los dos sub-temas: si uno de ellos se puede quitar sin cambiar la resolución, no es combinada. Es la más valiosa y casi todos los problemas la llevan.
5. **Práctica inversa:** lo que era dato pasa a ser incógnita. Se da el resultado (un valor, el número de soluciones, una raíz, el valor de un límite) y se pide el parámetro, la condición o el dato que lo produce. Obliga a entender la estructura en lugar de repetir la cuenta. Sirve en casi todos los cortos.
6. **Práctica de números con intención:** solo cuando los números del oficial tienen una propiedad que la solución aprovecha. Se pide reconocer o explotar esa propiedad: para qué valores funciona la misma simplificación, o un par de casos, uno que la cumple y otro que no, para ver qué se pierde. El texto (de la práctica o de su solución) dice cuál es la propiedad.

Cuántas por oficial (orientativo): corto de nivel 1–2, 5–6 en total (d, e y f si aplica); corto de nivel 3–5, 4–5 (d y, si aporta, e o f); largo, 4 (d, con los incisos clave). Media esperada: unas 5.

Requisitos (de todas): números limpios, respuesta única, datos coherentes (puntos que de verdad están en la curva, etc.). Ninguna práctica puede dar la respuesta de un oficial ni adelantar la idea de un oficial posterior. Todo se comprueba en `verificar.py`; en la de números con intención, también que la propiedad se cumple y que el contraejemplo no la cumple.

### 4.6 Para profundizar (`profundizar.tex`, opcional)

- Solo si aporta una **herramienta de nivel real**: una fórmula avanzada con su demostración, un teorema o un atajo de examen. Por ejemplo, la fórmula de 1/6, la cuadratura de Arquímedes o la fórmula de 1/12.
- Como mucho, uno por sub-tema; normalmente, en su primer oficial. Previsión: 25–35 en todo el libro.
- **Empieza siempre con `\Puente{…}`** (§12, observación 4): una frase que une la configuración del problema con la situación de examen en que la herramienta ahorra tiempo.
- Debe cerrar con **«Dónde ahorra tiempo en el examen»**: los oficiales concretos en que sirve, citados con `\VerProblema` y verificados contra su clave en `verificar.py`. Se dice qué herramienta usan, nunca su resultado.
- Una fórmula hermana que solo se usa en otro problema no se demuestra aquí: se nombra en «Dónde ahorra tiempo» y se demuestra en la Discusión de ese problema (la de 1/12, en MEXT 2015 · Sección 3).
- Además del `\Puente`, la Discusión del problema puede anunciar el tema con una frase y `\VerProfundizar{id}` (como el final del apartado 1 del oro).

### 4.7 Pistas y respuestas (`respuestas.tex`)

Van al final de cada semana, con el estilo del libro de soluciones del Chart: casi monocromas, densas en números, cada renglón con su justificación tras «←» (la clase cambia ◀ por ←). Por cada práctica, también las adicionales (d, e, f), con el mismo desarrollo completo que a, b y c:

1. **1–3 pistas graduadas** (de la idea general a la herramienta concreta);
2. **Respuesta**;
3. **Solución** completa en `Cuenta`: todo el desarrollo numérico, no solo el resultado;
4. **«Si se obtuvo …»** (opcional): el resultado erróneo típico y su causa.

### 4.8 Semana (`contenido/semanas/semana_NN/`)

- **Portadilla** (clase): número, título, lema, tira de temas proporcional a los días y «Plan de la semana».
  - Se escribe solo `semana.json`: `titulo` (≤ 6 palabras), `lema` (una frase) y `presentacion` (2–4 frases: qué se estudia y por qué importa en el examen; sin cifras grandes).
- **Día 7** (`dia7.tex`, 80 min, sin oficiales nuevos; API en §6.9). Solo en las semanas 1–7. El día 7 de la semana 8 es el simulacro 1 (S1, §18) y la semana 9 es de simulacros y análisis: material de medición que no va en los PDF semanales (formato en §18).
  - `LoEsencial`: «Lo esencial de la semana», 8–12 fórmulas o reglas tomadas de los «Lo que te llevas» de la semana (la clase añade □ la sé / □ la repaso);
  - `Mixto`: **mixto cronometrado de 35 min**, 4 problemas de intercalado (`\Intercalado`) que obligan a elegir entre las Herramientas de la semana, con números propios; la clase añade los 2 oficiales «en frío» de `dias.csv`;
  - corrección con pistas, reintentos, hoja de fórmulas de memoria y «Registro de trampas»: páginas de la clase.
  - Sus soluciones van en `respuestas_dia7.tex` (`SolucionIntercalado`, como `SolucionPractica`) y su verificación en `verificar.py` de la carpeta de la semana. `python scripts/build.py --semana N` compone la semana completa, con el día 7; su diseño lo decide la clase (§16, punto 2).

## 5. Registro y palabras prohibidas

**Registro:** formal y matemático.
- **Exposición** en primera persona del plural («derivamos», «tomamos») o impersonal («se obtiene», «de donde», «por tanto»).
- **Instrucciones** en infinitivo («Hallar…», «Resolver…», «Completar…»).
- Frases cortas, una decisión y un porqué. Sin exclamaciones, sin ánimos y sin tono infantil.
- El título «Lo que te llevas» conserva el tuteo como única excepción (lo imprime la clase); su contenido va en impersonal.

**Justificaciones (columna derecha):** frase nominal corta, sin punto final: «pendiente de la cuerda», «paralelas: misma pendiente», «$q^2 - p^2 = (q - p)(q + p)$». Una por renglón como máximo; un renglón obvio no la lleva.

**Prohibido (el lint lo rechaza):**

| Clase | Ejemplos |
|---|---|
| Tuteo y usted | tú, tu, tus, te, ti, contigo, usted, ustedes («Lo que te llevas» es la única excepción) |
| Imperativo de tú | «Calcula…», «Resuelve…», «Fíjate…», «Recuerda…», «Observa…» al inicio de frase (en medio de frase, aviso) |
| Nombres no admitidos | «Inténtalo», «Entiéndelo», «Tus cuentas», «Mi tiempo», «Mis trampas», «Pregúntate», «Teoría necesaria», «Idea clave», «Fundamento», «Solución breve», «Ventana», «ficha» |
| Tono | «obviamente», «es fácil ver», «súper», «genial», «hola», «vamos a», «no te preocupes», «ánimo», «¡», «!» (aviso: «claramente», «trivial», «simplemente») |
| Jerga interna visible | códigos de sub-tema (CAL.TANGEN), ids (B2019-1-3), «[B 2019 1-(3)]», S1–S4, «Ruta», R1/R2, «cara A/B», «barrera», «hueco», «verif» y otras claves internas de trabajo (la lista exacta está en `scripts/lint.py`) |
| Trabajo pendiente | TODO, FIXME, XXX, ??? |
| Páginas a mano | «p. 204», «pp. 740–741», `\pag{…}` (las remisiones son semánticas, §6.8) |
| Maquetación a mano | `\PaginaSemana` y demás `\Pagina…`, `minipage`, `\newpage`, `\clearpage`, `\pagebreak`, `\vspace`, `\hspace`, `\vfill`, `\hfill`, `\noindent`, `\setlength`, `\fontsize`, `\color`, `\textcolor`, `\makebox`, `\raisebox`, `\hangindent`, `\rule`, `multicols`, `tabular`, `center`, `\\` fuera de fórmulas |
| Piezas de la clase | `\CabeceraProblema`, `\CabeceraDia`, `\FichaTecnica`, `\EntradaPractica`, `\EntradaRespuesta`, `\Continuacion`, `\PieDePagina`, `\Desarrollo`, `\PlanDia`, `\Portadilla`, `\RespuestaSol` |
| Notación | «sen», `\ast`/«∗» (aviso: `\log` sin base fuera del inglés) |

## 6. API de contenido (entornos y macros)

Reglas generales:
- Solo se usan las macros y entornos de esta sección, LaTeX matemático estándar (amsmath; `cases`, `aligned` y matrices dentro de fórmulas) y `\textbf`/`\textit` con moderación. El lint rechaza cualquier otra macro con mayúscula inicial o cualquier otro entorno fuera de las fórmulas (§7.4).
- Ningún argumento lleva medidas, colores ni páginas. Nada de `minipage`, `\PaginaSemana`, `\newpage`, `\vspace`, `tabular`, `itemize` ni `center`: **el flujo, los saltos y la colocación los decide la clase**.
- Las figuras se citan por nombre de archivo, sin carpeta ni extensión.
- Una macro nueva solo entra si la necesitan varios ítems: se añade a la vez aquí, en `API_MACROS`/`API_ENTORNOS` de `scripts/lint.py` y en la clase.
- Todos los ejemplos salen del ejemplo de oro (`contenido/oficiales/B2019-1-3/`, `contenido/herramientas/CAL.TANGEN/`), salvo los del día 7.

### 6.1 Enunciado (`enunciado.tex`)

| Firma | Qué hace | Ejemplo |
|---|---|---|
| `\begin{EnunciadoOriginal} … \end{EnunciadoOriginal}` | Recuadro de filete doble con la voz del examen (New Computer Modern, en inglés). Guarda el texto para que la clase lo reimprima en la solución | ver el bloque de abajo |
| `\NumExamen{número}{instrucción general}` | Línea «**1.** Fill in the blanks…». En la reimpresión se omite | `\NumExamen{1.}{Fill in the blanks with the correct numbers.}` |
| `\Inciso{etiqueta}` | Inciso con sangría colgante | `\Inciso{(3)}For parabola $y = x^2$ …` |
| `\casilla{n}` | Casilla del examen con su número en círculo. Solo en inglés: enunciado, gemela y transferencias en inglés | `$y = \casilla{1}\,x + \casilla{2}$` |
| `\begin{Traduccion} … \end{Traduccion}` | Traducción en cursiva gris; dentro valen `\NumExamen` e `\Inciso` | `\begin{Traduccion}\NumExamen{1.}{Completar las casillas con los números correctos.} … \end{Traduccion}` |
| `\cnum{n}` | Número en círculo ① (en español, en la reimpresión, en notas y respuestas) | `es $y = \cnum{1}\,x + \cnum{2}$` |
| `\begin{Vocabulario} \Vocab{inglés}{español} … \end{Vocabulario}` | Tabla de vocabulario, 2–4 filas | `\Vocab{point of tangency}{punto de tangencia}` |
| `\NotaEnunciado{texto}` | Nota breve bajo el enunciado | `\NotaEnunciado{En este examen, log denota el logaritmo natural.}` |
| `\NotaReconstruccion{texto}` | Solo en las reconstrucciones (§19): «**Nota de reconstrucción.**» y el texto, en gris y en bandera. Va una vez como mucho, entre `\end{EnunciadoOriginal}` y `\begin{Traduccion}`. Dice en español qué se supuso o se corrigió del texto de la fuente y por qué, sin valores de la clave ni pasos de la solución. Fuera de una pieza de reconstrucción, el lint la rechaza | `\NotaReconstruccion{La versión mecanografiada no conserva la figura; se fija el rotulado de los vértices en sentido antihorario.}` |

Ejemplo completo (oro):
```latex
\begin{EnunciadoOriginal}
\NumExamen{1.}{Fill in the blanks with the correct numbers.}
\Inciso{(3)}For parabola $y = x^2$ and two points $(-1, 1)$ and $(3, 9)$ on it, ... is the line
$y = \casilla{1}\,x + \casilla{2}$, whose point of tangency is the point $\bigl(\casilla{3},\ \casilla{4}\bigr)$.
\end{EnunciadoOriginal}
\begin{Traduccion}
\NumExamen{1.}{Completar las casillas con los números correctos.}
\Inciso{(3)}Para la parábola $y = x^2$ ... es $y = \cnum{1}\,x + \cnum{2}$, y su punto de tangencia es $(\cnum{3}, \cnum{4})$.
\end{Traduccion}
\begin{Vocabulario}
\Vocab{tangent line}{recta tangente}
\Vocab{point of tangency}{punto de tangencia}
\end{Vocabulario}
```

### 6.2 Solución (`solucion.tex`)

| Firma | Qué hace | Ejemplo |
|---|---|---|
| `\FiguraLateral[pie]{nombre}` | Adosa `figuras/nombre.tex` al **bloque siguiente** (Estrategia, Resultado o Formula): el bloque va en 8 columnas y la figura en las 4 de la derecha, con su pie opcional debajo, como en el diseño base. Si no hay bloque que la reciba, va centrada al final de la pieza | `\FiguraLateral[La secante (discontinua) y la tangente (continua) tienen pendiente 2. …]{solucion}` |
| `\Figura[pie]{nombre}` | Figura centrada en el flujo, con pie opcional | `\Figura[Región cuya área se pide.]{region}` |
| `\begin{Estrategia} … \end{Estrategia}` | Banda de tinte con el rótulo «Estrategia». Delante va la reimpresión del enunciado (la pone la clase) | `\begin{Estrategia}«Paralela» significa «de igual pendiente»: … \end{Estrategia}` |
| `\begin{Solucion} … \end{Solucion}` | Rótulo «Solución» y filete punteado a la izquierda. Dentro: `Cuenta`, prosa breve y `\Parte` | ver §6.3 |
| `\Parte{(n)}{título breve}` | Subtítulo de inciso en los largos | `\Parte{(1)}{La función $S(a)$}` |
| `\Respuesta[nota]{casillas o texto}` | «**Respuesta.**» y las casillas; nota gris opcional. En `respuestas.tex` imprime además «Solución.» (sustituye a `\RespuestaSol` del diseño base) | `\Respuesta[La clave oficial asigna 5 puntos al par \cnum{1}–\cnum{2} …]{\Valor{1}{2}\Valor{2}{$-1$}\Valor{3}{1}\Valor{4}{1}}` |
| `\Valor{n}{valor}` | Una casilla de la respuesta, en el orden de la clave | `\Valor{2}{$-1$}` → ② −1 |
| `\begin{Discusion}[subtítulo] … \end{Discusion}` | Rótulo «Discusión» con filete | `\begin{Discusion} \Apartado{Generalización} … \end{Discusion}` |
| `\Apartado{título}` | «■ 1 · Generalización.» (numeración automática; el punto final lo pone la macro) | `\Apartado{Relación con el teorema del valor medio}` |
| `\begin{MetodoDirecto}{título}{datos} … \end{MetodoDirecto}` | Recuadro de filete continuo del camino rápido | `\begin{MetodoDirecto}{Método directo}{≈ 1 min · solo para parábolas de eje vertical}` |
| `\TituloMetodo{título}{datos}` | Título del método general, sin recuadro | `\TituloMetodo{Método general}{≈ 2 min · la derivada, como en la Solución}` |
| `\begin{Trampa} … \end{Trampa}` | Marco discontinuo con el triángulo de aviso y «Trampa» | ver abajo |
| `\Error{texto}` | «**Razonamiento erróneo.**» y el texto tachado (las cuentas falsas de dentro no cuentan como falla) | `\Error{El punto de tangencia es el punto medio del segmento …, es decir, $(1, 5)$; …}` |
| `\DondeError{texto}` | «**Dónde está el error.**» | `\DondeError{La Herramienta habla del punto medio de las abscisas, no del segmento. …}` |
| `\Comprobacion{texto}` | «**Comprobación en 5 segundos.**» | `\Comprobacion{Sustituir el punto en $y = x^2$, y los extremos de la cuerda en la recta obtenida. …}` |
| `\begin{LoQueTeLlevas} \Regla … \end{LoQueTeLlevas}` | «Lo que te llevas» con 1–3 reglas numeradas | `\Regla Una recta y una parábola son tangentes si y solo si la ecuación de intersección tiene raíz doble, es decir, discriminante nulo.` |

Ejemplo de Trampa (oro):
```latex
% verif: limpiar
\begin{Trampa}
\Error{El punto de tangencia es el punto medio del segmento de extremos $(-1, 1)$ y $(3, 9)$, es decir, $(1, 5)$; ...}
\DondeError{La Herramienta habla del punto medio de las abscisas, no del segmento. ...}
\Comprobacion{Sustituir el punto en $y = x^2$, y los extremos de la cuerda en la recta obtenida. ...}
\end{Trampa}
```

### 6.3 Cuenta: la columna de justificaciones

| Firma | Qué hace | Ejemplo |
|---|---|---|
| `\begin{Cuenta} … \end{Cuenta}` | Bloque de cuentas: a la izquierda la cuenta (8 columnas), a la derecha la justificación (4 columnas) tras un filete. Se parte entre páginas renglón a renglón. Sin argumentos (el ancho lo decide la clase) | ver el bloque de abajo |
| `\F{cuenta}{justificación}` | Un renglón. La justificación puede ir vacía. Dentro de la cuenta vale `\newline` | `\F{$f(x) = x^2$, de donde $f'(x) = 2x$}{}` |
| `\Fsolo{texto}` | Renglón a todo el ancho, sin justificación ni filete | `\Fsolo{Los dos casos se tratan por separado.}` |
| `\M{fórmula}` | Fórmula sola en display, con la sangría de las cuentas | `\F{\M{x^2 = 2x + k \iff x^2 - 2x - k = 0}}{ecuación de intersección}` |
| `\Ini[prosa]{lado izquierdo}{= resto}` | Abre una cadena de igualdades con los «=» en columna; `[prosa]` antepone texto o etiqueta | `\F{\Ini[Tangente:]{y}{= (p + q)\left(x - \dfrac{p + q}{2}\right) + \dfrac{(p + q)^2}{4}}}{…}` |
| `\Sig{= resto}` | Siguiente eslabón de la cadena, alineado con el «=» de `\Ini` | `\F{\Sig{= (p + q)\,x - \dfrac{(p + q)^2}{4}}}{}` |
| `\SigA{= resto}` | Eslabón con sangría fija (cuando el lado izquierdo es largo o es un `\M`) | `\F{\SigA{= -\dfrac{a\,(q - p)^3}{6}}}{}` |
| `\FinDemostracion` | ∎ al final del último renglón de una demostración | `\F{No hay otro punto de tangencia con esa pendiente.\FinDemostracion}{…}` |

Ejemplo (oro):
```latex
\begin{Solucion}
% verif: m = 2; a = 1; y = 2*x - 1
\begin{Cuenta}
\F{La recta que pasa por $(-1, 1)$ y $(3, 9)$ tiene pendiente\newline
   \M{m = \dfrac{9 - 1}{3 - (-1)} = \dfrac{8}{4} = 2}}{pendiente de la cuerda}
\F{$f(x) = x^2$, de donde $f'(x) = 2x$}{pendiente de la tangente en cada punto}
\F{Recta tangente: $y = 2(x - 1) + 1$, es decir, $y = 2x - 1$}{$y = f'(a)(x - a) + f(a)$}
\end{Cuenta}
\end{Solucion}
\Respuesta[La clave oficial asigna 5 puntos al par \cnum{1}–\cnum{2} y 5 al par \cnum{3}–\cnum{4}.]%
  {\Valor{1}{2}\Valor{2}{$-1$}\Valor{3}{1}\Valor{4}{1}}
```

**Reglas de la Cuenta:**
- Toda cuenta va en una `Cuenta`; la prosa solo enuncia lo ya establecido.
- Un paso lógico por renglón.
- Las cadenas largas, con `\Ini`/`\Sig`. Una línea demasiado ancha se parte en el signo igual con `\Sig`, nunca invadiendo la columna de justificaciones.
- Una `Cuenta` no lleva más de ~15 renglones seguidos: se parte con una frase entre bloques.
- Un comentario `% verif` puede ir entre dos `\F` de la misma `Cuenta` (cuando una letra cambia de valor, como la `y` de la tangente y la de la secante en la Generalización del oro).

### 6.4 Práctica (`practica.tex`)

| Firma | Qué hace | Ejemplo |
|---|---|---|
| `\begin{Practica} … \end{Practica}` | Rótulo «Práctica» | ver abajo |
| `\Gemela` · `\Variacion` · `\Transferencia` | Rótulos «55 a · Práctica gemela · Tiempo objetivo 4 min · Nivel 2 de 5», «55 b · Práctica con variación · Opcional · Tiempo objetivo 6 min», «55 c · Práctica de transferencia · Tiempo objetivo 5 min» y debajo «Se resuelve en el calentamiento del día 4.1». Número, tiempos y día salen de `datos/` (gemela: `t_obj`; variación: minutos de la ruta completa menos los de la esencial; transferencia: `s3_min`). El nivel de la gemela es el del oficial; el de b y c solo se imprime si `meta.json` lo trae (`nivel_variacion`, `nivel_transferencia`, opcionales) | `\Variacion` seguido del enunciado en español |
| `\Combinada` · `\Inversa` · `\Intencion` | Prácticas adicionales (§4.5), tras `\Transferencia`, como mucho una de cada tipo y en este orden. Rótulos «55 d · Práctica combinada · Opcional · Nivel 2 de 5», «55 e · Práctica inversa · Opcional» y «55 f · Práctica de números con intención · Opcional». La letra la pone la clase: la siguiente a la c por orden de aparición (si solo hay inversa, es «55 d»). Sin tiempo objetivo (`datos/` no lo trae). El nivel solo se imprime si `meta.json` lo trae (`nivel_combinada`, `nivel_inversa`, `nivel_intencion`, opcionales; `build.py` avisa si falta) | `\Combinada` seguido del enunciado en español |
| `\begin{VozExamen} … \end{VozExamen}` | Texto en la voz del examen (inglés), con `\casilla`, sin el filete doble reservado a los oficiales | `\begin{VozExamen}For parabola $y = x^2$ and two points $(-2, 4)$ and $(6, 36)$ … \end{VozExamen}` |

Ejemplo (oro):
```latex
\begin{Practica}
\Gemela
\begin{VozExamen}
For parabola $y = x^2$ and two points $(-2, 4)$ and $(6, 36)$ on it, ... $y = \casilla{1}\,x + \casilla{2}$ ...
\end{VozExamen}
\Variacion
La recta $y = 3x + 1$ corta la parábola $y = x^2 - x - 2$ en dos puntos. Hallar el punto de tangencia ...
\Transferencia
La parábola $y = x^2 - 6x + 8$ y la recta $\ell\colon y = 4x - 8$ se cortan en $\mathrm{A}(2, 0)$ y $\mathrm{B}(8, 24)$. ...
\Inciso{(1)}Hallar el valor máximo de la longitud PQ y el punto P en que se alcanza.
\Inciso{(2)}Hallar el valor máximo del área del triángulo ABP.
\end{Practica}
```

Con prácticas adicionales (MEXT 2006 · Sección 1 · Pregunta 1, que lleva combinada e inversa, «1 d» y «1 e»):
```latex
\Transferencia
\Inciso{(1)}Resolver la desigualdad $|x^2 - 4| < 3x$.
...
\Combinada
Hallar los números reales $x$ que cumplen a la vez $|3x - 2| < x + 4$ y $2x - 1 > 0$, y cuántos de ellos son enteros.

\Inversa
Se considera la ecuación $|2x - 1| = x + k$, donde $k$ es una constante real.
\Inciso{(1)}Hallar los valores de $k$ para los que la ecuación tiene dos soluciones reales distintas, ...
\Inciso{(2)}Si $x = 2$ es solución de la ecuación, hallar $k$ y la otra solución.
\end{Practica}
```

### 6.5 Herramienta (`herramienta.tex`)

| Firma | Qué hace | Ejemplo |
|---|---|---|
| `\begin{Herramienta} … \end{Herramienta}` | Rótulo «Herramienta» y el nombre (de `datos/herramientas.csv`); al cerrar, «Primera aplicación: …» | ver abajo |
| `\begin{Resultado} … \end{Resultado}` | Banda con «**Resultado.**»; admite `\FiguraLateral` delante | `\FiguraLateral{herramienta}` `\begin{Resultado}Sean $f(x) = ax^2 + bx + c$, … \end{Resultado}` |
| `\begin{Demostracion} … \end{Demostracion}` | «**Demostración.**» seguida de una `Cuenta` | `\begin{Demostracion}\begin{Cuenta} … \end{Cuenta}\end{Demostracion}` |
| `\begin{CuandoSirve} \item … \end{CuandoSirve}` | «**Cuándo sirve en el examen.**» con lista de 2–4 puntos | `\item Como comprobación de un resultado obtenido con la derivada o con el discriminante.` |
| `\begin{CuandoNoSirve} … \end{CuandoNoSirve}` | «**Cuándo no sirve.**» en prosa, 1–3 frases | `\begin{CuandoNoSirve}Si la curva no es una parábola de eje vertical … \end{CuandoNoSirve}` |

Esqueleto (oro):
```latex
\begin{Herramienta}
\FiguraLateral{herramienta}
\begin{Resultado} ... \end{Resultado}
% verif dato: f(x) = a*x**2 + b*x + c
\begin{Demostracion}\begin{Cuenta} ... \end{Cuenta}\end{Demostracion}
\begin{CuandoSirve} \item ... \end{CuandoSirve}
\begin{CuandoNoSirve} ... \end{CuandoNoSirve}
\end{Herramienta}
```

### 6.6 Para profundizar (`profundizar.tex`)

| Firma | Qué hace | Ejemplo |
|---|---|---|
| `\begin{ParaProfundizar}{título} … \end{ParaProfundizar}` | Páginas exclusivas con marco lavanda a sangre (§17), rótulo «Para profundizar» y título | `\begin{ParaProfundizar}{Área entre una parábola y una cuerda: la fórmula de 1/6}` |
| `\Puente{frase}` | **Obligatorio y primero.** La frase que une el problema con el tema (§12, observación 4) | `\Puente{La configuración del problema, una parábola y una cuerda, reaparece en los problemas largos de áreas. …}` |
| `\Subtema{título}` | Subtítulo con cuadrado lavanda | `\Subtema{Comprobación con la integral directa}` |
| `\begin{Formula} … \end{Formula}` | Banda lavanda para la fórmula; admite `\FiguraLateral` delante | `\FiguraLateral{profundizar}` `\begin{Formula}\Entrada{Fórmula.}Para $p < q$, … \end{Formula}` |
| `\NotaBreve{título}{texto}` | Nota de 8 pt sin columna, para una observación lateral breve | `\NotaBreve{Otra notación}{Algunos libros escriben $\frac{\lvert a \rvert}{6}(\beta - \alpha)^3$.}` |

### 6.7 Pistas y respuestas (`respuestas.tex`)

| Firma | Qué hace | Ejemplo |
|---|---|---|
| `\begin{SolucionPractica}{gemela\|variacion\|transferencia} … \end{SolucionPractica}` | Entrada «55 a · Práctica gemela (p. N)» generada, con la banda gris del enunciado. Las tres, en este orden. Empieza con el contexto `% verif` vacío | `\begin{SolucionPractica}{variacion}` |
| `\begin{SolucionPractica}{combinada\|inversa\|intencion} … \end{SolucionPractica}` | Igual, para las prácticas adicionales: entrada «55 d · Práctica combinada (p. N)» con la letra que les dio la Práctica. Tras la transferencia, en el orden combinada → inversa → intención, una por cada `\Combinada`, `\Inversa` o `\Intencion` de `practica.tex` (lint exige que sean las mismas) | `\begin{SolucionPractica}{inversa}` |
| `\Pista{texto}` | «Pista 1.», «Pista 2.»… (numeración automática), de la idea general a la herramienta concreta | `\Pista{Solo hace falta $p + q$, la suma de las raíces de la ecuación de intersección.}` |
| `\Respuesta{…}` | Igual que en la solución; aquí añade el rótulo «Solución.» | `\Respuesta{Punto de tangencia $(2, 0)$; tangente $y = 3x - 6$.}` |
| `\SiSeObtuvo{resultado}{explicación}` | «**Si se obtuvo** $y = 4x + 12$: es la propia recta secante…» | `\SiSeObtuvo{$x_0 = -2$}{error de signo en la suma de raíces. …}` |

Dentro de `SolucionPractica`, la `Cuenta` usa ← en lugar de ◀ (lo hace la clase).

El orden de `respuestas.tex` es siempre gemela → variación → transferencia → combinada → inversa → intención (de las tres últimas, solo las que existan). Continuaciones («55 d Práctica combinada · continuación»), pies «Pistas: p. N · Respuestas: p. M», Solucionario e índice funcionan igual que con a, b y c.

### 6.8 Remisiones y énfasis (en cualquier archivo)

| Firma | Imprime | Ejemplo |
|---|---|---|
| `\Cita{id}` | «MEXT 2025 · Sección 1 · Pregunta 2» | `\Cita{B2025-1-2}` |
| `\VerProblema{id}` | cita + «(p. N)» si está en el mismo PDF, o «(día s.d)» | `aparece por sí solo en \VerProblema{B2025-1-2}` |
| `\VerHerramienta{código}` | «Herramienta, p. N» o «Herramienta del día s.d». Ya empieza por «Herramienta»: no se escribe «Herramienta (\VerHerramienta{…})», que imprime «Herramienta (Herramienta, p. N)» | `(\VerHerramienta{CAL.TANGEN})` |
| `\VerProfundizar{id}` | «Para profundizar, p. N» o «… del día s.d» | `ahorra la integral (\VerProfundizar{B2019-1-3})` |
| `\VerDia{s.d}` | «día s.d» | `\VerDia{3.5}` |
| `\idea{texto}` | Subrayado ondulado rojo: la idea clave. Uno por página como máximo (aviso si hay más de dos por archivo) | `\idea{el punto medio de las abscisas}` |
| `\Tachado{texto}` | Tachado rojo fino (solo en la Trampa; `\Error` ya lo aplica) | `\Tachado{$(1, 5)$}` |
| `\Entrada{Rótulo.}` | Entrada en negrita en línea | `\Entrada{Fórmula.}` |
| `\Subtitulo{título}` | Subtítulo con ■ azul | `\Subtitulo{Caso $a > 0$}` |
| `\begin{Lista} \item … \end{Lista}` | Lista con cuadradito azul (no se usan `itemize` ni `enumerate`) | `\begin{Lista}\item \VerProblema{B2017-2}: área entre … \end{Lista}` |
| `\ingles{texto}` | Término en inglés en cursiva dentro del texto en español | `la expresión \ingles{in terms of}` |

Los ids y códigos que llevan estas macros son argumentos: no se imprimen y el lint no los cuenta como jerga.

### 6.9 Semana y día 7 (`contenido/semanas/semana_NN/`)

| Archivo / firma | Qué hace | Ejemplo |
|---|---|---|
| `semana.json` | `titulo` (≤ 6 palabras), `lema` (una frase), `presentacion` (2–4 frases). Lo usa la portadilla | `{"semana": 3, "titulo": "Logaritmos y la primera derivada", "lema": "…", "presentacion": "…"}` |
| `\begin{LoEsencial} \Esencial{…} … \end{LoEsencial}` (`dia7.tex`) | «Lo esencial de la semana»: 8–12 fórmulas o reglas; la clase añade «□ la sé □ la repaso» | `\Esencial{$\alpha + \beta = -\frac{b}{a}$ y $\alpha\beta = \frac{c}{a}$.}` |
| `\begin{Mixto} \Intercalado{…} × 4 \end{Mixto}` (`dia7.tex`) | Mixto cronometrado de 35 min: 4 problemas que obligan a elegir entre las Herramientas de la semana; la clase los numera y añade los 2 oficiales en frío de `dias.csv` | `\Intercalado{Si $\alpha$ y $\beta$ son las raíces de $x^2 - 5x + 3 = 0$, hallar $\alpha^2 + \beta^2$.}` |
| `\begin{SolucionIntercalado}{n} … \end{SolucionIntercalado}` (`respuestas_dia7.tex`) | Igual que `SolucionPractica`: 1–3 `\Pista`, `\Respuesta`, `Cuenta`. De 1 a 4, en orden | `\begin{SolucionIntercalado}{4} \Pista{…} \Respuesta{19} \begin{Cuenta} … \end{Cuenta} \end{SolucionIntercalado}` |

`verificar.py` de la carpeta de la semana verifica `dia7.tex` y `respuestas_dia7.tex` igual que un oficial, sin clave. La corrección, los reintentos, la hoja de fórmulas de memoria y «Registro de trampas» son páginas de la clase.

### 6.10 Lo que no se escribe a mano (lo genera la clase desde `datos/`)

Cabecera y plan del día; portadilla y plan de la semana; cabecera del problema; ficha técnica; instrucción de intento; bloque de registro con rayas de respuesta; «Solución al dorso»; reimpresión del enunciado; números de práctica; rótulos de pistas y respuestas; «Primera aplicación»; folios, cornisas, pestañas y rótulos de continuación; páginas y días de las remisiones; los dos oficiales en frío del día 7 y sus páginas de corrección.

### 6.11 Correspondencia con las macros del diseño base

El API normaliza las macros del diseño base, el prototipo de maquetación a partir del cual se definió el estilo del libro; la tabla las lista solo como referencia. Las que colocan cosas en la página pasan a la clase.

| En el diseño base | En el API | Notas |
|---|---|---|
| `\CabeceraProblema`, `\FichaTecnica`, `\LineaRegistro`, `\Desarrollo`, `\AlDorso` | — (clase) | desde `problemas.csv` |
| `BandaEnunciado` + `FileteDoble` | `EnunciadoOriginal` (la clase reimprime la banda en la solución) | |
| `VozExamen` | `VozExamen` | igual |
| `Estrategia` | `Estrategia` | igual; la figura lateral con `\FiguraLateral` |
| `Solucion` | `Solucion` | igual |
| `Cuenta`, `CuentaR`, `CuentaSola`, `\F`, `\Fsolo`, `\Ini`, `\Sig`, `\SigA`, `\M`, `\Separa`, `\CorteLibre` | `Cuenta`, `\F`, `\Fsolo`, `\Ini`, `\Sig`, `\SigA`, `\M` | `CuentaR` (← de las respuestas) y `CuentaSola` (junto a una figura) los elige la clase; `\Separa` → dos `Cuenta` seguidas; `\CorteLibre` es de la clase |
| `\RespuestaSol{casillas}{nota}` | `\Respuesta[nota]{\Valor{n}{…}…}` | las casillas se escriben con `\Valor` |
| `\Discusion`, `\Apartado{n}{título}` | `Discusion` (entorno), `\Apartado{título}` | numeración automática |
| `MetodoDirecto`, `\TituloMetodo` | igual | |
| `Trampa` + `\Tachado` + `\Entrada{…}` | `Trampa` + `\Error`, `\DondeError`, `\Comprobacion` | los tres rótulos los pone la macro |
| `LoQueTeLlevas`, `\Regla` | igual | |
| `\Practica`, `\EntradaPractica`, `BandaPractica` | `Practica` (entorno), `\Gemela`, `\Variacion`, `\Transferencia` | número, nivel y tiempo, de `datos/` |
| `\Herramienta` | `Herramienta` (entorno) + `Resultado`, `Demostracion`, `CuandoSirve`, `CuandoNoSirve` | nombre de `herramientas.csv` |
| `\ParaProfundizar`, `\PaginaProfundizar`, `\SubtituloLav`, `BandaFormula`, `\NotaHermana` | `ParaProfundizar`, `\Puente`, `\Subtema`, `Formula`, `\NotaBreve` | páginas exclusivas con marco lavanda (§17) |
| `\PaginaPistas`, `\PaginaRespuestas`, `\EntradaRespuesta`, `\Pista`, `\SiSeObtuvo` | `SolucionPractica`, `\Pista{texto}`, `\SiSeObtuvo` | la clase guarda cada `SolucionPractica` e imprime al final de la semana primero todas las pistas (recto, papel crema) y después, al dorso, todas las respuestas (papel blanco) |
| `\Remision`, `\pag`, `\enlace` | `\VerProblema`, `\VerHerramienta`, `\VerProfundizar`, `\VerDia`, `\Cita` | nunca páginas a mano |
| `\PaginaSemana`, `\PaginaPortadilla`, `\PaginaLeyenda`, `\Portadilla`, `\PlanSemana`, `\CabeceraDia`, `\PlanDia`, `\Tarea…`, `\Continuacion`, `\PieDePagina`, `\PieEn`, `\Rotulo`, `\chip` | — (clase) | flujo, folios y cornisas automáticos |
| `\idea`, `\Lista`, `\Subtitulo`, `\Entrada`, `\ingles`, `\casilla`, `\cnum`, `\Inciso`, `Vocabulario`/`\Vocab`, `\PieFigura` | igual (`\PieFigura` → el argumento opcional de `\Figura`/`\FiguraLateral`) | |
| `\QED` | `\FinDemostracion` | |

## 7. Protocolo de verificación

La corrección matemática la garantizan las capas siguientes, en este orden.

### 7.1 `verificar.py` y las declaraciones `% verif`

Cada ítem tiene su `verificar.py`, que importa `scripts/verif.py`, y termina con `V.fin()`. `V.fin()` sale con código ≠ 0 si algo falla. Hace esto:

1. **Comprobación automática de cada renglón.**
   - Recorre `solucion.tex`, `respuestas.tex`, `profundizar.tex` (o `herramienta.tex`).
   - En cada `\F{…}{…}`, y en ambas columnas, traduce a SymPy cada relación `=`, `<`, `>`, `\le`, `\ge`, `\neq`, `\approx` y `\iff`, y la comprueba.
     - Una igualdad numérica falsa es **[FALLA]**.
     - Un paso de una cadena (del segundo «=» en adelante, o una continuación `\Sig`) con las mismas variables a los dos lados tiene que ser una identidad; si no lo es, es **[FALLA]**.
   - Las fórmulas sueltas en la prosa se comprueban sin contexto: solo sus cifras.
2. **Contexto con `% verif`.** Para que la máquina entienda los renglones con letras, quien redacta declara en comentarios, con sintaxis de Python/SymPy:
   - `% verif dato: f(x) = x**2; p = -1` declara **datos del enunciado** (no necesitan confirmación);
   - `% verif: m = 2; a = 1; y = 2*x - 1` declara **resultados**: cada uno **debe confirmarse** en `verificar.py` con un cálculo independiente, `V.confirmar("solucion", "a", sp.solve(...)[0])`;
   - `% verif: limpiar` vacía el contexto (se hace antes de la Trampa y siempre que una letra cambie de significado);
   - `% verif: variable t` fija la variable de `\left[F\right]_a^b`;
   - cada `SolucionPractica` empieza con el contexto vacío.

   El contexto vale desde la línea de la declaración hasta que se limpia o se redeclara.
3. **Cobertura total.** Todo renglón con cifras o relaciones tiene que quedar **verificado**, de una de tres formas:
   - **solo**, porque todas sus relaciones se comprobaron;
   - **por una comprobación explícita** que lo cita: `V.ok(cond, "mensaje", en=("solucion", "fragmento literal del renglón"))`. El fragmento debe aparecer en un único renglón. En `respuestas.tex` el archivo puede acotarse a una entrada con «archivo:tipo»: `en=("respuestas:combinada", "Enteros entre")` busca solo dentro de `\begin{SolucionPractica}{combinada}` (y `"respuestas_dia7:2"`, dentro de `SolucionIntercalado{2}`). Es lo recomendable en las prácticas adicionales, que repiten fórmulas de la gemela; `V.exento`, `V.excepcion` y `V.confirmar("respuestas:inversa", "k", 1)` aceptan la misma forma;
   - **exento**, con motivo: `V.exento("solucion", "fragmento", "motivo")`. Se usa solo para renglones sin afirmaciones (definiciones).

   Un renglón sin verificar es **[FALLA]**. Lo que la máquina no entiende sola (ecuaciones que se despejan, raíces dobles, `\triangle`, vectores, `\pm`, pertenencia a intervalos, funciones genéricas) se cubre con una comprobación explícita.
4. **Clave oficial.** `V.clave([...])` compara los valores calculados con la clave de `datos/problemas.csv`, casilla por casilla y en el orden de la clave. Es obligatoria. En una reconstrucción compara con su clave consensuada y cambian varias reglas de este apartado (§7.6).
   - Las respuestas no numéricas se pasan como cadena LaTeX; «-2 or 3», como conjunto `{-2, 3}`.
   - `orden_libre=True` si la clave dice «en cualquier orden».
   - Si la extracción automática de casillas del CSV no sirve para un problema, se pasa `oficial=[...]`; cada elemento debe aparecer literalmente en la clave.
5. **Respuesta impresa.** Los `\Valor` de `\Respuesta` deben coincidir con esa clave (lo comprueba `V.fin()`).
6. **Enunciado fiel.** El texto de `EnunciadoOriginal` debe tener las mismas cifras que el CSV, una semejanza de palabras ≥ 0.85 y tantas casillas como la columna `casillas`.
   - Solo si el CSV tiene una errata demostrable se usa `V.enunciado_difiere("motivo")`.
7. **Lo demás que se comprueba explícitamente:**
   - los **datos de las prácticas** (puntos en la curva, respuesta única, números limpios, que ninguna dé la respuesta de un oficial); en la inversa, que el parámetro hallado produce de verdad el resultado dado (y los casos frontera); en la de números con intención, que la propiedad se cumple y que el contraejemplo no;
   - las **coordenadas de las figuras**;
   - las **citas a otros problemas**, contra su clave oficial;
   - las afirmaciones de «Si se obtuvo».

Herramientas útiles de `verif.py`: `V.simbolos("x a")` (reales; devuelve siempre una tupla: `x, = V.simbolos("x")`), `V.igual(a, b, msg, en=…)`, `V.fila` (la fila de `problemas.csv`, de `herramientas.csv` o, en una semana, la del día 7 de `dias.csv`), `V.excepcion(archivo, fragmento, motivo)` (igualdad falsa a propósito fuera de `\Error`). Las fórmulas dentro de `\Error` y `\Tachado` no cuentan como falla, pero su renglón debe cubrirse si tiene cifras.

### 7.2 Comandos

```bash
python scripts/datos.py                          # regenera datos/ (tras cambiar un nombre de herramienta)
python contenido/oficiales/B2019-1-3/verificar.py
python scripts/lint.py contenido/oficiales/B2019-1-3
python scripts/build.py --item B2019-1-3         # vista previa con la clase (PNG en salida/previa/<id>/)
python scripts/build.py --semana 1               # salida/semana_01.pdf
python scripts/build.py --semana 1 --dias 1.1    # solo esos días
python scripts/build.py --libro                  # salida/Matematicas_B_hacia_MEXT.pdf (imprenta, semanas terminadas)
                                                 # y salida/Matematicas_B_hacia_MEXT_digital.pdf (sin las páginas en blanco)
python scripts/verificar_todo.py --semana 3 --estricto
python scripts/prueba_mutacion.py                # tras tocar verif.py o latexsym.py
# parte final (§19)
python scripts/reconstrucciones.py               # valida contenido/reconstrucciones/reconstrucciones.csv
python contenido/reconstrucciones/R2026-1-3/verificar.py
python scripts/lint.py contenido/reconstrucciones/R2026-1-3
python scripts/build.py --item R2026-1-3         # la pieza y sus pistas y respuestas (salida/previa/R2026-1-3/)
python scripts/build.py --reconstrucciones       # la parte completa (salida/previa/reconstrucciones/)
python scripts/verificar_todo.py --reconstrucciones --estricto   # igual que --semana R
python scripts/prueba_mutacion.py --reconstruccion R2026-1-3     # ramas propias, sobre una pieza en verde
```
Desde Git Bash, con `PYTHONIOENCODING=utf-8`. `latexmk` solo funciona desde Bash.

### 7.3 Compilación

`scripts/build.py --item <id>` compone el ítem con la clase, como iría en su semana (con su Herramienta delante si es el primer oficial de su sub-tema, y la cabecera y el plan de su día), y falla si hay:
- errores;
- cajas sobrellenas de más de 0.5 pt;
- caracteres sin glifo;
- folios duplicados o saltados;
- barrera rota (problema y solución, o pista y respuesta, en el mismo pliego).

`build.py --item` es la vista previa de un ítem: lo que compila ahí sin fallar ninguna de esas comprobaciones es lo que irá en la semana.

Una caja sobrellena se corrige en el contenido: partir una fórmula larga en dos renglones con `\Ini`/`\Sig`, o acortar una justificación. Nunca con medidas a mano.

### 7.4 Lint

`scripts/lint.py` aplica §5 y la anatomía de §4: piezas obligatorias, su orden, `\Puente`, el número de pistas y reglas, el día 7 y `semana.json`. Además rechaza toda macro con mayúscula inicial y todo entorno fuera de las fórmulas que no sea del API (§6), y avisa de macros de texto en minúscula poco habituales. Los avisos no bloquean, pero el ejemplo de oro tiene cero.

### 7.5 Resolución ciega independiente

Quien resuelve no participa en la redacción: solo ve el enunciado en inglés (`problemas.csv`, columna `enunciado`), nunca la clave ni la solución. Resuelve el problema y escribe `resolucion_ciega.json`:

```json
{"resolutor": "resolución independiente, sin consultar la clave",
 "respuestas": ["2", "-1", "1", "1"], "notas": ""}
```

`verificar.py` la compara con la clave (cadenas LaTeX, en el orden de las casillas).
- Se hace **por semanas completas**: se resuelven de una vez todos los oficiales de una semana.
- Si discrepa, se investiga: un error de transcripción del CSV, de la clave o del razonamiento. La causa se anota en `meta.json`.
- En **2006**, sin clave oficial, es **obligatoria** antes de redactar, y la falta del archivo ya es [FALLA].
- En las **reconstrucciones** es obligatoria y **doble**: dos resoluciones independientes del enunciado tal como se imprime (§7.6).

### 7.6 Reconstrucciones

Una reconstrucción (§19) no tiene clave oficial. Su `verificar.py` se escribe como el de un oficial (plantilla en `plantillas/reconstruccion/`), y `V.fin()` aplica §7.1 con estas diferencias:

1. **Clave consensuada.** La columna `clave` de `contenido/reconstrucciones/reconstrucciones.csv` guarda la respuesta del enunciado impreso en la que coinciden las resoluciones independientes; `clave_fuente` lo dice con un texto fijo («clave consensuada de la reconstrucción»). `V.clave([...])` es obligatoria y compara con esa columna, casilla por casilla.
   - `oficial=[...]` y `orden_libre=True` no valen ([FALLA]). Las casillas que pueden ir en cualquier orden las fija la columna `orden_libre` (grupos de números de casilla: «1 2», «4 5 ; 7 8»); dentro de un grupo vale cualquier permutación.
   - Los `\Valor` de `\Respuesta` en `solucion.tex` deben coincidir con la clave, con los mismos grupos de orden libre.
2. **Enunciado exacto.** El texto de `EnunciadoOriginal` debe ser la columna `enunciado` del CSV palabra por palabra y fórmula por fórmula. Los dos lados se reducen a una secuencia de elementos y las secuencias deben ser iguales:
   - **cuentan**, en orden: las palabras y las cifras del texto; en las fórmulas, cada letra, cada cifra y cada nombre de comando (`\sin`, `\cos`, `\log`, `\ln`, `\pi`, `\frac`, `\sqrt`, `\mathbb`…); los signos `+ − = < > ≤ ≥ ≠ ± ^ _ ( ) [ ] | / ,` (en las fórmulas, también `'` y `!`), y cada casilla, como un mismo elemento (`\casilla{n}` y `\boxed{…}`, sea cual sea su número);
   - **no cuentan** la forma ni la presentación: los delimitadores (`$…$`, `\(…\)`, `\[…\]`), los espacios, los demás signos (`.`, `:`, `;`, `&`, comillas; en el texto, también `'` y `!`), `\left`, `\right`, `\bigl` y sus parientes, `\,`, `\;`, `\quad`, `\displaystyle`, `\mathrm{…}` y `\text{…}` (cuenta su contenido), `\\`, las llaves que encierran un solo elemento (`x^{2}` = `x^2`, `\sqrt{3}` = `\sqrt3`), los rótulos de sección e inciso y el «<br>» del CSV; `\dfrac` y `\tfrac` cuentan como `\frac`, y `\le`, `\leq` y `≤` como un mismo signo.

   Así, un signo cambiado, `\sin` por `\cos`, `\log` por `\ln` o un `\pi` quitado dentro de una fórmula son [FALLA], y el mensaje dice si la diferencia está en una fórmula o en el texto, tras qué elementos y qué dice cada lado. El número de casillas distintas debe ser el de la columna `casillas`. `V.enunciado_difiere(...)` no vale: el CSV guarda el texto que se imprime, y las diferencias con la fuente van en la columna `cambios_fuente`.
3. **Nota de reconstrucción.** `enunciado.tex` lleva `\NotaReconstruccion{…}`, no vacía, si y solo si la columna `supuestos` dice «sí». `reconstrucciones.py` exige `supuestos` = «sí» siempre que `cambios_fuente` no esté vacía: toda corrección del texto de la fuente lleva nota.
4. **Resolución ciega doble.** `resolucion_ciega.json` es obligatorio y lleva una lista `resoluciones` con dos resoluciones o más, cada una con un `resolutor` propio y distinto (no vacío) y sus `respuestas`, en el orden de las casillas. Todas deben coincidir con la clave:

   ```json
   {"resoluciones": [
     {"resolutor": "primera resolución independiente, sin consultar la clave", "respuestas": ["2", "-1"]},
     {"resolutor": "segunda resolución independiente, sin consultar la clave", "respuestas": ["2", "-1"]}]}
   ```
5. **Claves ajenas.** `V.clave_ajena([...])` es obligatoria y recibe la respuesta de la práctica gemela, casilla por casilla. Comprueba, por valor, que no es la clave completa de ningún oficial ni de ninguna reconstrucción, tampoco la de la propia pieza (con una sola casilla, tampoco la clave de una sola casilla de un oficial). `V.fin()` exige además que esos valores sean los `\Valor` que imprime la `\Respuesta` de la gemela en `respuestas.tex`; un valor que no se pueda comparar con lo impreso es [FALLA].
6. **Archivos.** Se recorren `solucion.tex` y `respuestas.tex` (no hay `profundizar.tex`).

**Validación del CSV.** `python scripts/reconstrucciones.py` aplica las reglas de §19 a `reconstrucciones.csv` y sale con código 1 si alguna falla. `verificar_todo.py` la ejecuta antes de verificar las piezas, exige que cada carpeta de `contenido/reconstrucciones/` sea una fila del CSV y, al final, **avisa** (sin fallar) si la respuesta impresa de alguna práctica del cuerpo o de un día 7 es la clave de una reconstrucción: el cuerpo no se cambia por la parte final.

**Prueba de mutación.** `python scripts/prueba_mutacion.py --reconstruccion <id>` toma una pieza en verde, siembra de uno en uno estos errores y exige que cada uno dé un [FALLA] con su motivo: una sola resolución ciega; una resolución distinta de la clave; los dos `resolutor` iguales; la gemela con la clave de un oficial o con la de la propia pieza; `V.clave_ajena` con valores distintos de los impresos; `supuestos` = sí sin `\NotaReconstruccion`; `V.clave_ajena` sin llamar; una palabra del enunciado cambiada; un signo cambiado dentro de una fórmula del enunciado; una función por otra en una fórmula del enunciado (`\sin` por `\cos`, `\log` por `\ln`…); una constante quitada de una fórmula del enunciado (`\pi` o `\infty`). Estas tres últimas exigen que el [FALLA] sitúe la diferencia en una fórmula; si el enunciado de la pieza no tiene nada que cambiar, dan [AVISO] y se prueban con otra pieza. Al terminar, la pieza queda como estaba y en verde.

## 8. Extensión orientativa según la dificultad

Por pieza, para un oficial **corto** (en los largos, la Solución va por incisos con `\Parte` y la suma de renglones es la de la última fila):

**Tope:** la Solución de un corto (de la Estrategia a «Lo que te llevas») no pasa de **2 páginas**, y la de un largo, de **3**. La tabla se ajusta a ese tope: en los niveles altos, menos prosa y renglones más densos, no más páginas.

| Nivel | Estrategia (líneas) | Solución (renglones `\F`) | Discusión (apartados) | Trampa | Lo que te llevas | Solución (Estrategia → Lo que te llevas) |
|---|---|---|---|---|---|---|
| 1 | 3–5 | 4–8 | 1–2 | 4–6 líneas | 1–2 reglas | 1–1.5 pp |
| 2 | 4–6 | 6–10 | 2–3 | 4–7 líneas | 2–3 reglas | 1.5–2 pp |
| 3 | 5–8 | 8–14 | 2–3 | 5–8 líneas | 2–3 reglas | 1.5–2 pp |
| 4 | 6–9 | 12–20 | 2–3 | 5–8 líneas | 3 reglas | 2 pp |
| 5 | 6–10 | 14–24 | 2–3 | 5–8 líneas | 3 reglas | 2 pp |
| Largo (cualquier nivel) | 6–10 | 15–36 en total, 6–12 por inciso | 2–3 | 5–8 líneas | 2–3 reglas | 2–3 pp |

Otras piezas:
- **Cara A:** siempre una página (dos en los largos con mucho texto).
- **Herramienta:** 0.75–1.5 pp; Resultado ≤ 8 líneas, Demostración 3–8 renglones, «Cuándo sirve» 2–4 puntos, «Cuándo no sirve» 1–3 frases.
- **Para profundizar:** 1–2 pp, **opcional**: solo cuando hay una herramienta de nivel real que el examen premia (orientativo: 1 de cada 3–4 problemas; previsión de §4.6). En el Plan del día cuenta 12 min dentro de lo opcional.
- **Pistas y respuestas:** 1–3 pistas y 4–12 renglones de solución por práctica, también en las adicionales (d, e, f): llevan el desarrollo completo, nunca una solución compacta. Cada adicional ocupa unas 0.3–0.5 pp en la Práctica y 0.7–1 pp en el Solucionario.

El ejemplo de oro (Nivel 2) excede este tope: compuesta por la clase, su Solución ocupa unas 3 páginas porque su Discusión incluye el teorema del valor medio paso a paso y su recíproco. Es el modelo de **forma**; en **extensión** manda el tope (el exceso del oro está justificado en `notas` de su `meta.json`).

Los topes son orientativos y no justifican suprimir una explicación necesaria: solo se elimina la redundancia real. Si la explicación necesita el espacio, se conserva y el exceso se justifica en `meta.json` (`notas`).

## 9. Figuras

**Obligatorias** en:
- todo problema de curvas, tangentes, áreas, volúmenes, extremos con gráfica, geometría plana o del espacio, vectores y regiones;
- toda Herramienta cuyo resultado es geométrico.

**Opcionales** en combinatoria, probabilidad, sucesiones y álgebra (un diagrama solo si aclara de verdad).

**Cómo se hacen:**
- Un archivo por figura en `figuras/<nombre>.tex`, con un `tikzpicture` (pgfplots `axis` para gráficas).
- Modelo: las tres figuras del ejemplo de oro.
- Se insertan con `\FiguraLateral[pie]{nombre}` o `\Figura[pie]{nombre}`. Nada de `\includegraphics` ni de PNG.

**Estilo** (no negociable):

| Elemento | Trazo |
|---|---|
| Curva principal | `tinta`, 0.7 pt |
| Elemento buscado (la tangente, la recta pedida) | `azul`, 0.9 pt, continuo |
| Referencias (secantes, asíntotas) | `gris60`, 0.6 pt, discontinuo `on 2.6pt off 1.8pt` |
| Ejes | 0.4 pt con flecha `Stealth[length=1.8mm, width=1.3mm]` |
| Guías | punteadas `gris35` |
| Puntos | dato: círculo hueco relleno de `papel` (radio 0.6 mm); resultado: `azul` relleno (0.65 mm) |
| Regiones | `rosa` con `fill between` |
| Rótulos | en `$…$`, 8.5 pt; las etiquetas de rectas, en Source Sans 8 pt (`\sffamily`) |

**Tamaño:**
- lateral: ≤ 41.9 mm de ancho (4 columnas);
- centrada: ≤ 87.9 mm;
- escalas explícitas (`x=5.1mm, y=3.1mm`) y ventana (`xmin…ymax`) que contenga todos los puntos marcados.

**Verificación:**
- toda coordenada, recta o punto dibujado sale de valores verificados;
- `verificar.py` comprueba que las curvas dibujadas son las de la solución y que los puntos caen en la ventana;
- el pie no puede afirmar nada que no esté verificado.

**Revisión:** el estilo y las erratas de las figuras se revisan con las vistas previas PNG. Las observaciones no bloquean la entrega de la semana: se corrigen en la versión siguiente.

## 10. Dificultad, puntos y marcas

- **Dificultad 1–5** (columna `dificultad` de `problemas.csv`, escala del Chart). Se imprime siempre como «Nivel n de 5» más cinco cuadros, cuatro de ellos vacíos si n = 1. La rúbrica mide la idea, no los puntos:

  | Nivel | Rúbrica |
  |---|---|
  | 1 | Una fórmula |
  | 2 | Técnica estándar |
  | 3 | Una idea, o un largo guiado |
  | 4 | Varias ideas o mucho cálculo; nivel de examen de ingreso |
  | 5 | Solo lo resuelve a tiempo una minoría |

  El nivel no se cambia al redactar. Si parece estar mal, se anota en `meta.json` (`dificultad_propuesta` con su motivo).
- **Puntos y casillas:** de `problemas.csv`, en la ficha técnica («10 puntos · 4 casillas»). En **2006**, «sin puntaje oficial».
  - El reparto por casilla o por pares se escribe en la nota de `\Respuesta` solo si está en la clave oficial (y `verificar.py` comprueba que suma los puntos del problema).
- **Tiempo objetivo y tiempo límite:** de `problemas.csv` (límite = 1.5 × objetivo, redondeado al minuto superior).
- **Frecuencia del tema, problemas afines, herramienta y primera aplicación:** de `datos/`. Ninguna de estas marcas se escribe a mano.
- **Número del problema:** 1–125 en orden de estudio (`numero`). Es el eje de la navegación: cabecera del problema y de su solución, rótulos de práctica («55 a»), Pistas y respuestas, plan de la semana y del día, ficha técnica («Problemas afines: 56 · MEXT 2012 · Sección 2 (p. 211)»). En el texto, las remisiones son la cita (`\Cita`, `\VerProblema`); la forma breve «2019 · 1-(3)» solo aparece en las tablas del plan, que la genera la clase.

## 11. Notación

| Uso | Se escribe | No se escribe |
|---|---|---|
| Trigonometría y operadores | `\sin`, `\cos`, `\tan`, `\lim`, `\max` sin tilde, como el examen | «sen» |
| Logaritmos | `\ln` para el natural, `\log_b` siempre con base | `\log` sin base, salvo en los enunciados en inglés que la usan como ln (2010 · 7 y 2025 · 2), con nota |
| Producto | `\cdot` o `\times` | `∗` |
| Intervalos | `[a, b]`, `(a, b)` | `[a; b]` |
| Combinaciones | `\binom{n}{k}` | $C_n^k$ |
| Decimales | punto: `1.73` | coma decimal |
| Puntos | `\mathrm{A}(2, 0)`, o en texto «P», «Q» | |
| Vectores | `\overrightarrow{\mathrm{AB}}` o `\vec{a}`, como el examen | |
| Fracciones en la prosa | en línea: `$(p + q)/2$` o `$\frac{3}{4}$` | `\dfrac` fuera de una `Cuenta` o de una fórmula en display (separa los renglones) |
| Menos | signo menos de fórmula también en el texto: `$-1$` | guion «-1» |

La misma letra designa lo mismo de principio a fin de una pieza. Si cambia de significado (por ejemplo, $a$ como abscisa y como coeficiente), se avisa en el texto y se limpia el contexto `% verif`.

## 12. Cuatro observaciones de diseño

Cuatro reglas de diseño que rigen el contenido y su composición:

1. **Sin espacio muerto.**
   - El contenido **nunca** fuerza saltos de página: el lint prohíbe `\newpage`, `\clearpage`, `\vspace` y `minipage`, y la `Cuenta` se parte renglón a renglón.
   - La clase salta de página solo por la barrera (el problema empieza en recto y la solución al dorso), por los saltos editoriales de §17 (portadillas, día nuevo, Para profundizar, Mixto y Corrección del día 7, Pistas y Respuestas) y por las reglas de paridad y equilibrio de Herramientas y Práctica de §17.
   - En cualquier otro caso, si a una página le queda más de media página libre, el bloque siguiente fluye en ella. Cuando la paridad obliga a saltar una página, la clase inserta una página en blanco limpia y registrada (nunca dos seguidas, salvo en la portada); no dibuja cuadrículas ni hojas de trabajo.
2. **Folios automáticos.** Ningún archivo de contenido lleva números de página. Las remisiones son semánticas (`\VerProblema`, `\VerHerramienta`, `\VerProfundizar`) y la clase las resuelve con etiquetas. El lint rechaza «p. 204» y `\pag{…}`.
3. **Explicaciones paso a paso** cuando la Discusión usa un teorema (valor medio, Rolle, factor, Vieta, desigualdades):
   - se enuncia el teorema en palabras y en fórmula;
   - se dice qué significa geométricamente;
   - después, **un renglón por paso lógico**: qué se calcula, por qué hay varios candidatos y por qué se descarta cada uno, con la desigualdad o la cuenta que lo muestra.
   - Modelo: el apartado 2 de la Discusión del ejemplo de oro.
4. **Frase puente antes de Para profundizar:** `\Puente{…}` obligatorio y primero. Debe nombrar la configuración del problema y el tipo de pregunta del examen en que la herramienta ahorra tiempo («La configuración del problema, una parábola y una cuerda, reaparece en los problemas largos de áreas…»).

## 13. Producción por semanas

**Orden:** semana 1, semana 2, … Cada semana se entrega como PDF independiente y como parte del libro. El ejemplo de oro es de la semana 3 y solo sirve de modelo.

**Producción de una semana:**

1. `python scripts/nuevo.py --semana N` crea las carpetas de sus herramientas y oficiales en el orden de `plan.csv`, y la de la semana (`semana.json` y día 7).
2. **Resolución ciega por semanas completas** de los oficiales de la semana, hecha por quien solo ve los enunciados en inglés (§7.5).
3. **Redacción de cada ítem.** Cada redacción parte de:
   - este documento y el ejemplo de oro;
   - la fila del ítem en `problemas.csv` o `herramientas.csv`, con la clave, el método del análisis previo y los problemas afines;
   - las herramientas y los oficiales anteriores del mismo sub-tema, para remitir a ellos y no repetir teoría.

   Cada ítem queda con `verificar.py` y `lint.py` en verde y la vista previa sin cajas sobrellenas.
4. `semana.json` (título, lema y presentación), `dia7.tex` y `respuestas_dia7.tex`, con su `verificar.py`, cuando los ítems de la semana ya están.
5. `python scripts/verificar_todo.py --semana N --estricto` en verde (todos los ítems de la semana): SymPy en cada renglón, clave oficial, enunciado fiel, `lint.py` con 0 errores y 100 % de resoluciones ciegas coincidentes.
6. `python scripts/build.py --semana N` → `salida/semana_NN.pdf`, con los mismos folios de cuerpo que tendrá en el libro (los toma de `salida/folios.json`, clave `ultima_cuerpo`; si falta la semana anterior, la compila antes). `python scripts/build.py --libro` → `salida/Matematicas_B_hacia_MEXT.pdf`, que ensambla la **Parte 0** (pp. 1–24), todas las semanas con `semana.json` `"estado": "terminado"` (desde la p. 25) y el **Solucionario unificado** al final de todas las semanas. Ambos salen en verde solo si hay 0 errores, 0 cajas sobrellenas (> 0.5 pt), 0 folios duplicados/saltados, 0 barreras rotas, 0 casillas pegadas a filetes, 0 pies incoherentes y 0 páginas en blanco consecutivas (salvo la portada en blanco `pp. 1–2`).
7. **Aprobación (nadie aprueba su propio trabajo):**
   - **Redacción y corrección** (por grupos disjuntos de ítems): quien redacta o corrige contenido actualiza también `verificar.py` (SymPy). No aprueba su propio trabajo ni entrega el PDF.
   - **Validación computacional:** `verificar_todo.py --semana N --estricto` (SymPy + lint + resolución ciega independiente) y `build.py --semana N` (LuaLaTeX + auditoría PyMuPDF).
   - **Revisión matemática independiente:** quien revisa no es quien redactó. Lee los cambios y los archivos completos, sin sesgo de autoría: hipótesis completas, casos borde, que ninguna pieza adelante la respuesta de otra, saltos lógicos, coherencia cruzada entre Herramientas, Oficiales, Prácticas y Día 7, y que `verificar.py` no sea vacuo. Si encuentra defectos, se corrigen y se repiten la validación computacional y esta revisión.
   - **Revisión visual y de distribución:** se inspecciona página por página `semana_NN.pdf` y los PNG renderizados (colas huérfanas, paridad, pies, alineación, interlineado de fracciones y casillas, figuras y cortes de bloques). La semana se entrega solo cuando pasan la revisión matemática y la visual.
8. Las observaciones posteriores sobre estilo y figuras se aplican por el mismo circuito en la versión siguiente de la semana, sin detener la producción de la que sigue.

Un ítem nunca cambia de semana por su cuenta: si el plan cambia, se regenera `datos/` y la clase recoloca los ítems, porque el contenido está organizado por ítem y no por día.

## 14. Lista de comprobación de «terminado»

Un ítem está **terminado** cuando:

- [ ] Están todos los archivos de §3 y `meta.json` es JSON válido con `estado: "terminado"`.
- [ ] `verificar.py` termina en verde:
  - [ ] clave oficial;
  - [ ] respuesta impresa;
  - [ ] enunciado fiel;
  - [ ] todos los renglones verificados;
  - [ ] todos los resultados declarados confirmados.
- [ ] Hay `resolucion_ciega.json` y coincide con la clave (en 2006, desde el principio).
- [ ] `lint.py` sin errores (los avisos se revisan, no bloquean).
- [ ] `python scripts/build.py --item <id>` compila sin errores, sin cajas sobrellenas, sin caracteres sin glifo y sin barreras rotas (§7.3).
- [ ] Anatomía completa y en orden (§4): Estrategia que dice qué pide MEXT y por qué la herramienta; Solución con todos los renglones justificados; Discusión con generalización y la matemática detrás; Trampa con sus tres partes; 1–3 reglas; las tres prácticas fijas y las adicionales que aporten (§4.5), todas con solución completa y pistas.
- [ ] Si la Discusión usa un teorema, está explicado paso a paso (§12.3). Si hay Para profundizar, empieza con `\Puente` y cierra con «Dónde ahorra tiempo en el examen».
- [ ] Figuras obligatorias presentes, con el estilo de §9 y las coordenadas verificadas.
- [ ] Ninguna página ni marca escrita a mano; ninguna jerga interna; registro formal.
- [ ] Extensión dentro de §8, o el exceso justificado en `meta.json`.

Una **semana** está terminada cuando todos sus ítems lo están, su `semana.json` y su día 7 también, y `verificar_todo.py --semana N --estricto` y `build.py --semana N` salen en verde.

Una **reconstrucción** (§19) está terminada cuando cumple la lista anterior con estas diferencias:

- [ ] Su fila de `reconstrucciones.csv` pasa `python scripts/reconstrucciones.py` sin errores.
- [ ] `verificar.py` termina en verde con las reglas de §7.6: clave consensuada, respuesta impresa, enunciado igual a la columna `enunciado` palabra por palabra y fórmula por fórmula, `\NotaReconstruccion` si y solo si `supuestos` = sí, dos resoluciones ciegas que coinciden con la clave y `V.clave_ajena` con la respuesta impresa de la gemela.
- [ ] Anatomía de §19: enunciado, Solución completa (como un oficial) y **solo** la práctica gemela, con sus pistas y su solución; sin «Para profundizar».
- [ ] Remisiones solo al cuerpo del libro (`\VerProblema{B…}`, `\VerHerramienta{…}`); ningún número R ni id R escrito a mano.
- [ ] `python scripts/build.py --item <id>` compila sin errores (§7.3).
- [ ] `meta.json` con `estado: "terminado"`.

La **parte final** está lista para el libro cuando todas las filas de `reconstrucciones.csv` tienen su pieza terminada, existe `contenido/reconstrucciones/introduccion.tex` y `verificar_todo.py --reconstrucciones --estricto` sale en verde.

## 15. Casos especiales

- **2006:**
  - Solo existe en japonés y sin clave oficial: el enunciado es una traducción al inglés, que se indica con `\NotaEnunciado{…}`.
  - La resolución ciega es obligatoria antes de redactar, y la respuesta del CSV debe confirmarla.
  - Ficha técnica: «sin puntaje oficial». Los tiempos se estiman con los puntos supuestos (columna `puntos_estimados`).
- **2010:** formato de hoja de marcas, con casillas A, B, C… (`\casilla{A}`, `\Valor{A}{3}`). [B 2010 3] es de opción múltiple (⓪–⑨).
- **«log» = ln** en [B 2010 7] y [B 2025 2]: el enunciado conserva «log»; en la solución se escribe `\ln`, con una nota en la Estrategia.
- **Largos:** la Solución va por incisos (`\Parte{(1)}{…}`). La gemela cubre solo los incisos clave. La clave puede tener muchas casillas, todas en `V.clave` y en `\Respuesta`.
- **[B 2016 1-(4)] (lógica, ALG.LOGICA):** su herramienta va antes, como todas; incluye la tabla de premisas en la Herramienta.
- **2023–2025:** se enseñan como cualquier oficial, en el bloque de su sub-tema.
- **Herramienta de lectura previa:** CMB.PERM va en el día 7.5, pero su primer oficial es del 7.6. Va antes de CMB.GRAFO, como en el plan.

## 16. Dudas abiertas

Puntos de diseño que admiten ajuste o que tienen una alternativa prevista. Ninguno afecta a la corrección del contenido ya escrito.

1. **Recordatorios del plan** (`problemas.csv`, columna `recordatorio`: H.DERIV en [B 2019 1-(3)] y [B 2010 5], H.RECTA, H.DIST, H.INTEG, H.SIGMA). Equivalen a 2–3 líneas de repaso teórico (la pieza «Teoría necesaria», que el libro no usa; §5). El diseño base no las lleva, así que no se escriben. Si se incorporaran, irían como una o dos frases al inicio de la Estrategia.
2. **Diseño del día 7:** el diseño base no lo cubre. `mextlibro.cls` lo compone con el lenguaje del diseño base (cabecera y plan del día de 80 min, «Lo esencial» con □ la sé / □ la repaso, mixto de 35 min con los 2 oficiales en frío reimpresos, corrección, reintentos, «Registro de trampas» y hoja de fórmulas de memoria, que se escribe en el cuaderno). Es un diseño que admite ajuste; cambiarlo no toca el contenido. La portadilla es la del diseño base (banda azul, tira de temas, plan de la semana) con la presentación de `semana.json` debajo.
3. **Paridad de la barrera (§17):** cada Problema oficial abre en cabeza de recto y su Solución empieza al dorso; cuando la paridad obliga a saltar una página, la clase inserta una página en blanco limpia y registrada. El problema cuyo enunciado y traducción no caben en una página empieza en **verso**: enunciado y registro quedan en el mismo pliego y la Solución, al dorso del recto. Es la única excepción a «Problema en recto»; si se descartara, solo cambiaría la clase.
4. **Para profundizar (§17):** páginas exclusivas con marco lavanda a sangre en los cuatro lados y caja crema de 143.8 × 222 mm, como la página completa del diseño base. La alternativa prevista es un bloque con marco lavanda que fluye tras la Práctica, sin página exclusiva, para no dejar espacio muerto; adoptarla solo cambiaría la clase.
5. **Extracción automática de la clave:** funciona en la mayoría de los 125. En los que no (por ejemplo, claves con notas o con varias respuestas por casilla), se usa `V.clave(..., oficial=[...])`.
6. **Títulos de los días** (`dias.csv`, columna `titulo`): vienen del plan con los nombres de sub-tema («Máx/mín por monotonía · Condición necesaria/suficiente»). La clase usa un título propio si `semana.json` trae `"dias": {"4": "Recta tangente y límites"}` (opcional; ≤ 6 palabras) y, si no, el de `dias.csv` (en la cornisa, recortado en un «·»). Queda abierto si se escriben los 63 títulos propios.
7. **Nombres editoriales de las 72 Herramientas:** están en `scripts/datos.py` (`NOMBRES_EDITORIALES`); cualquiera puede corregirse sin más efecto que regenerar `datos/`.
8. **Figura de la Solución:** el diseño base la pone a la altura de la Respuesta y del comienzo de la Discusión; el API la adosa a la Estrategia (§4.4) y así la compone la clase. Moverla junto a la Respuesta exigiría que la clase partiera la Discusión alrededor de la figura; queda como mejora posible.
9. **Minutos de lo opcional:** `datos/` no trae minutos de «Para profundizar»; la clase le asigna 12 (los del diseño base) en el Plan del día, así que «N con lo opcional» puede superar la ruta completa de `dias.csv` en 12 min por cada Para profundizar.

## 17. Composición: `clase/mextlibro.cls` y `scripts/build.py`

La clase implementa el API de §6 tal cual sobre `clase/mextestilo.sty`, la hoja de estilo del diseño base con los ajustes documentados en su cabecera (marcas, rótulo de continuación por página y retirada de los folios a mano). `scripts/build.py` genera el `.tex` de cada semana desde `datos/` y lo compila con `latexmk -lualatex`.

**Qué genera la clase, en el orden del plan:**
- **En `--libro` (Parte 0 + Semanas + Solucionario al final):** Parte 0 (`pp. 1–24`, en el orden del Chart; `Generador.preliminares`): portada en blanco y su dorso `pp. 1–2` → **Formulario** (`clase/mextformulario.sty` y `contenido/preliminares/formulario.tex`; empieza en recto, `pp. 3–10`) → portada interior (recto, `p. 11`) y colofón `p. 12` → Índice general automático (recto, `pp. 13–14`; `pp. 13–15` con las ocho semanas) → Plan general de nueve semanas (una página) → Introducción (una página) → **Cómo está organizado este libro** (`clase/mextcomousar.sty`; cuatro páginas que empiezan en verso, `pp. 18–21`, para formar dos pliegos) → Símbolos y notación (en verso, `pp. 22–23`) → relleno de paridad `p. 24` hasta el folio 25. `\PreliminarEnRecto` y `\PreliminarEnVerso` ponen una página en blanco limpia (motivo `preliminares`) solo cuando la paridad lo exige: con un índice de dos páginas (semanas 1–4) cae en la `p. 17`; con el de tres (ocho semanas), no hace falta. Si la Parte 0 crece, `build.py` falla («Parte 0 desbordó el presupuesto») y hay que subir `PRIMER_FOLIO` (impar) y el valor por defecto de `\FinPreliminares`. **Miniaturas de «Cómo está organizado»:** son páginas reales de la semana 3 congeladas en `clase/comousar/`; antes de componer el libro, `build.py --libro` compila `salida/semana_03.pdf` si no corresponde al contenido actual (`huella_pdf` en `folios.json`) o a sus folios, regenera las miniaturas con `scripts/miniaturas_como_usar.py` si son más antiguas que ese PDF y, si al terminar la portadilla de la semana 3 cambió de folio, las regenera y compone el libro otra vez. El script busca por separado la página con «Trampa» y «Lo que te llevas» y la de la Práctica gemela del Problema 55 (pueden ser la misma o dos seguidas), toma el pie «Primera aplicación» de la última página de la Herramienta (ocupe una o dos); si la Discusión empieza en la página siguiente, su marca va justo bajo el recorte de la Solución, con el rótulo «La Discusión sigue en la p. N» (`\CUSigue`) y toma los rótulos por su letra (Source Sans seminegra), no por la palabra suelta. Con `--libro`, `build.py` falla si una miniatura del cuerpo (portadilla, Herramienta, Problema, Solución, Para profundizar, día 7) muestra un folio distinto del que tiene en el libro. → cuerpo de cada semana terminada en orden (cada una cierra en verso) → **Solucionario unificado al final de todas las semanas** (`\SolucionarioLibro`: portadilla con índice clicable por semana en recto + dorso limpio + Pistas y respuestas de cada semana en orden) → soluciones de los simulacros (§18) → **parte final «Reconstrucciones»** (§19), solo si está completa: portadilla (recto, justo después de lo anterior), «Qué es una reconstrucción» al dorso, las piezas por examen y sus Pistas y respuestas; acaba en verso. Con la parte, cinco textos de la Parte 0 la mencionan: la línea de edición de la portada interior, el colofón, el índice general (grupo «RECONSTRUCCIONES (AL FINAL DEL LIBRO)»), el plan general y la introducción. Sin la parte, ninguno la menciona.
- **Cuerpo de cada semana:** portadilla de la semana (recto; dorso limpio en blanco antes del día 1) → por día (página nueva): cabecera y Plan del día (calentamiento, herramientas, oficiales con «intento + estudio de la solución + práctica gemela», cierre; total = `min_esencial`; opcional con variaciones y Para profundizar; en días de problema largo sin herramienta, tarjeta «Cómo abordar la sesión de hoy») → cada Herramienta antes del primer oficial de su sub-tema → Problema (recto) → Solución (al dorso) → Práctica → Para profundizar (páginas exclusivas con marco lavanda a sangre en los 4 lados) → … → día 7 (si existe `dia7.tex`: portada con «Lo esencial», Mixto en página nueva con `\PrecargarEnFrio` para oficiales de semanas previas y Corrección/registro al dorso) → cierre en verso (`\FinSemana`). En el PDF semanal independiente (`--semana N`), Pistas y respuestas de esa semana se añaden al final del cuerpo conservando idénticos los folios de todo el cuerpo.

**Reglas de flujo:**
- **Folios:** el contador de página; nunca se fijan. Parte 0 ocupa las pp. 1–24 y Semana 1 empieza siempre en la p. 25 (recto, `PRIMER_FOLIO`). Cada cuerpo semanal termina en verso y la semana siguiente empieza en recto; el PDF semanal (`--semana N`) y el libro completo (`--libro`) coinciden exactamente en todos los folios de cuerpo (`salida/folios.json` guarda `primera`, `ultima_cuerpo`, `ultima` y la huella de contenido de cada semana).
- **Barrera y registro invisible de páginas en blanco:** el problema ocupa un solo pliego y la Solución empieza al dorso, en el pliego siguiente. No se dibujan cuadrículas de «Desarrollo» ni «Hojas de trabajo» (el lector resuelve en cuaderno externo). Cada Problema oficial abre siempre en cabeza de su propia página **recto**, con espacio limpio y un pie compacto de registro anclado al fondo (`Respuesta`, `Tiempo empleado`, `Casillas correctas`, `Solución al dorso ▸`); solo si su enunciado y traducción superan una página entera (sin cuadrícula) pasa a **verso + recto** con recuadro partible. Cuando la paridad (Problema, Portadilla, Día 1 tras portadilla, Pistas en recto, cierre de semana o fin de preliminares) obliga a saltar una página, se inserta una **página en blanco limpia** sin cabecera ni pestaña (papel crema en el cuerpo y papel blanco si cae al dorso físico de una hoja blanca de Respuestas) y se registra de forma invisible en `.aux` (`\mx@pagBlanca{folio}{motivo}`) y `.log` (`PAGINA_EN_BLANCO_PARIDAD`); `build.py` falla si aparecen dos páginas en blanco consecutivas (salvo la portada en blanco, `pp. 1–2`).
- **Saltos editoriales y flujo:**
  - **Saltan siempre a página nueva:** Portadilla (recto), cada Día nuevo (1–6 y Día 7; Día 1 abre en recto tras el dorso limpio de la portadilla), cada Problema oficial (recto), cada Solución (al dorso), `Para profundizar`, el `Mixto cronometrado` y la `Corrección` del día 7, la portadilla del Solucionario (recto), `Pistas` (recto) y `Respuestas` (al dorso).
  - **Fluyen con reglas de paridad y equilibrio:** la primera Herramienta del día fluye tras `PlanDia`; las Herramientas siguientes se miden sin efectos secundarios — en verso solo fluyen si caben enteras (si no, abren en recto para quedar enfrentadas al Problema; pero si caben en una página y su Problema las sigue en recto, van al verso siguiente, frente a él, y el blanco de paridad queda delante, en el recto: motivo `herramienta-frente-al-problema`, decidido con los folios de la pasada anterior), y si una Herramienta en recto desbordaría < 30 % a verso, `CuandoSirve` abre limpio en verso para evitar colas de 2–6 líneas. La `Práctica` se mide y usa `\Needspace{\mx@altoPrac}` (más `\Needspace{28mm}` por entrada) para fluir tras «Lo que te llevas» cuando cabe íntegra y abrir página nueva cuando dejaría una cola huérfana. Dentro de Solución, Discusión, Para profundizar, Pistas y Respuestas todo fluye (Cuenta partida renglón a renglón, con `\Ini` seguro para matrices `pmatrix`). `Lista`, `CuandoSirve`, `CuandoNoSirve` y `Demostracion` quedan blindadas contra subtítulos huérfanos.
- **Cornisa y continuaciones:** el día de la cornisa y de los cuadros es el último que empieza en la página; el rótulo «55 MEXT 2019 · … · continuación» (o «Herramienta …», «Para profundizar …», «55 b Práctica con variación …», «55 d Práctica combinada …», también en las pistas) sale en las páginas que empiezan con una pieza ya empezada (nunca en páginas en blanco de paridad). El marco de página se compone siempre en letra recta (`build.py` falla si encuentra cursiva en él).
- **Remisiones impresas:** `latexmk` hace hasta 10 pasadas y `build.py` falla si el `.aux` no se estabilizó o si un número de página impreso en un vínculo («p. 205» en todo el libro; los números del índice, del plan general y de la portadilla del solucionario) no es el folio de la página a la que lleva el vínculo.
- **Pies:** «Primera aplicación: Problema 55 · …, p. 205.» al pie de la **última** página de cada Herramienta (`finherr:`, nunca mezclado con la Práctica previa); «Pistas: p. N · Respuestas: p. M» al pie de la página donde acaba cada Práctica (`finprac:`); «Respuestas: p. N» al pie de la última página de pistas. El pie se guarda con los ids ya expandidos y el «·» va solo entre partes no vacías; `build.py` compara cada pie con las etiquetas `finherr:`/`finprac:`/`pist:`/`resp:`/`prob:` del `.aux`.
- **Pistas y respuestas:** cada `SolucionPractica` (y `SolucionIntercalado`) se guarda al leerse. Al final de la semana, primero todas las pistas (empiezan en recto, papel crema), agrupadas por problema y con el enunciado reimpreso en banda gris; después todas las respuestas (papel blanco), con «Respuesta.», «Solución.» y la Cuenta con ←. El rótulo de la entrada, la banda del enunciado y la primera pista (o el primer renglón de la respuesta) no se separan. El texto de entrada dice «al dorso de la última página de pistas» solo si las pistas acaban en recto y las respuestas empiezan en su dorso; si no, «Las respuestas empiezan en la p. N» (`build.py` lo comprueba). `build.py` comprueba también que ninguna respuesta cae en el pliego de su pista.
- **Para profundizar:** páginas exclusivas con marco lavanda a sangre en los 4 lados (`\est@tipo = profundizar` del diseño base) y caja crema de 143.8 × 222 mm; si ocupa 2 páginas, ambas llevan los 4 bordes morados completos y cierra siempre con `\clearpage` para no compartir página con ningún otro contenido. Remitir con `\VerProfundizar` a un oficial sin `profundizar.tex` es [FALLA] (`build.py` declara los que lo tienen con `\RefProf`).
- **Figuras laterales:** bloque, figura y pie se miden. Si con el pie debajo la figura sobresale del bloque más de 10 mm, el pie pasa a las 8 columnas de la izquierda, bajo el bloque y junto a la figura; si aun así sobresale más de 15 mm, `build.py` avisa (hueco junto a la figura). Una figura más ancha que las 4 columnas va centrada debajo del bloque.
- **Casillas □ y Plan del día:** casillas apoyadas en la línea base y centradas en su renglón (Plan del día: 0.95 mm de aire arriba y abajo, columna `N.º` de 5.2 mm para dos dígitos y cabecera «Plan del día» centrada ópticamente entre ambas barras azules; «Reintentos»: sobre la raya de su fila; «Lo esencial»: etiquetas compactas de 8 pt; las reglas, a 9 pt como el Formulario, con `\relpenalty=900` y sin partirse entre páginas). `build.py` falla si una casilla queda a menos de 0.4 mm de un filete de su tabla.
- **Texto e interlineado:** las cifras no se separan de su unidad ni las citas se parten antes de « · » («10~puntos», «MEXT~2019~· Sección~1~· Pregunta~3»); la ficha técnica, el título del día, `\Respuesta` y el razonamiento tachado de la Trampa van en bandera. En `Cuenta`, `BandaFormula` y `Practica` se aplica `\lineskiplimit=1.5pt \lineskip=3pt` para evitar roces de fracciones y casillas, y `\idea` traza su onda por debajo de descendentes (`-0.80ex`). `build.py` avisa de los renglones con huecos (Underfull, badness 10000) con su archivo de contenido.
- **Valores de la respuesta:** `\Valor` imprime el valor en negrita; un número simple en fórmula (`$-1$`) sale en texto negrito (−1), como en el diseño base. Tras la última casilla, punto final.

**Ítems sin contenido:** `build.py` omite, con un aviso, el ítem cuya carpeta o algún archivo obligatorio falta, que todavía contiene «TODO» (plantilla) o que cita una figura que no existe; la compilación sigue. Con `--borradores` se incluyen los que tienen «TODO». La parte final no se compone a medias: en `--libro` entra entera o no entra, salvo con `--borradores` (§19).

**Parte final** (`clase/mextreconstruccion.sty`, `Generador.bloque_reconstrucciones`): `build.py` carga el paquete solo cuando el documento compone la parte (el libro con ella y sus vistas previas). Al cargarse no cambia nada de lo anterior: sus redefiniciones se instalan en `\IniciarReconstrucciones`, cuando todas las páginas anteriores ya salieron, y `\FinReconstrucciones` las deshace. En el libro, `build.py` falla si la parte empieza en verso, si delante de ella hay una página en blanco de paridad, si alguna etiqueta de fuera de la parte queda en ella o después, o si el documento acaba en recto. Composición y vistas previas en §19.

**Cambios de aspecto respecto del diseño base en `mextlibro.cls`** (`mextestilo.sty` es la copia del diseño base con sus cuatro cambios, que son los (1)–(4) de su cabecera): (5) casillas □ apoyadas en la línea base y centradas; (6) ficha técnica, título del día y razonamiento tachado en bandera; (7) marco de página en letra recta; (8) sin pestaña en la portadilla de las semanas 1 y 2; (9) aire de la primera fila de `Cuenta` tras línea de texto (mínimo 3 pt); (10) rótulos de marcas de pgfplots encima de los trazos (`layers/mx`); (11) `∎` de `\FinDemostracion` siempre a ≥ 1 em; (12) cabecera «Plan del día» centrada ópticamente entre ambas barras azules; (13) sin cuadrículas de Desarrollo, Mixto ni Hojas de trabajo, con registro compacto al pie de Cara A y páginas en blanco limpias de paridad; (14) saltos de página editoriales (días nuevos, Problema en cabeza de recto, Para profundizar, Mixto, Corrección); (15) `\Respuesta` en bandera; (16) pie «Primera aplicación» en `finherr:`, paridad inteligente y corte equilibrado de Herramientas, Día 1 en recto tras portadilla, blinde de `Lista`/`CuandoSirve`, columna `N.º` de 5.2 mm, `\lineskip=3pt` en Cuenta/BandaFormula/Practica, onda `\idea` bajo descendentes, tarjeta `\NotaDiaLargo`, `LoEsencial` compacto y separador en `\EnFrio`; (17) `Para profundizar` en páginas exclusivas con marco lavanda a sangre en los 4 lados, registro invisible de páginas en blanco `\mx@pagBlanca` (en papel blanco cuando cae al dorso de Respuestas), `Practica` medida con `\Needspace`, `\Ini` seguro para `pmatrix`, `\PrecargarEnFrio` y `\SolucionarioLibro` unificado al final del libro; (18) Parte 0 de 24 páginas en el orden del Chart, con `mextformulario.sty` y `mextcomousar.sty` cargados al final de la clase y `\PreliminarEnRecto`/`\PreliminarEnVerso` para la paridad; (19) `\SiReconstrucciones{con la parte}{sin ella}` en el colofón y en la introducción de la Parte 0: la clase compone la segunda rama, y `mextreconstruccion.sty`, la primera.

## 18. Simulacros de la semana 9

**Alcance.** Esta sección describe solo el formato, los archivos y el API de los simulacros; su contenido no se documenta aquí.

**Qué son.** Son seis simulacros inéditos de 60 minutos, uno por era del examen:

| Simulacro | Era |
|---|---|
| S1 | 2006–2009 |
| S2 | 2010 |
| S3 | 2012–2016 |
| S4 | 2017–2020 |
| S5 | 2021–2023 |
| S6 | 2024–2027 |

Son material inédito: ninguna clave repite la de un problema oficial ni la respuesta de una práctica del libro, y `verificar.py` lo comprueba.

**Calendario** (`datos/dias.csv`, días de tipo `simulacro`, `cierre` y `descanso`):

| Día | Contenido |
|---|---|
| 8.7 | S1 |
| 9.1 | S2 y análisis de S1 |
| 9.2 | S3 y análisis de S2 |
| 9.3 | S4 y análisis de S3 |
| 9.4 | S5 y análisis de S4 |
| 9.5 | S6 y análisis de S5 |
| 9.6 | Análisis de S6 y cierre |
| 9.7 | Descanso |

El simulacro *n* es el *n*-ésimo día `simulacro` del calendario.

**Lugar en el libro** (`build.py`: `Generador.bloque_simulacros` y `Generador.solucionario_simulacros`):
1. La página del día 8.7 cierra la semana 8.
2. Sigue la **página de advertencia** (recto, `\AdvertenciaSimulacros`).
3. Después, la portadilla de la semana 9, con «Cómo se presenta un simulacro» y el registro de resultados al dorso (`contenido/semanas/semana_09/como_presentar.tex`).
4. Luego, en orden, los seis cuadernillos, cada uno precedido de la página de su día (salvo el del simulacro 1), y las páginas de los días 9.6 y 9.7.
5. **Las soluciones** van después del Solucionario de las semanas 1–8 (solo la parte final, §19, va detrás). Tienen su propia portadilla y, por simulacro, una **página de sello** (recto), la clave al dorso y las soluciones.

**Cuadernillo** (tipo de página `simulacro`, marco y pestaña de la semana 9):
- portada en inglés generada desde `meta.json` (instrucciones, páginas y puntos);
- problemas en la voz del examen (`examen.tex`, en inglés);
- hoja de respuestas generada desde `meta.json`. Cuando las filas son unidades de calificación, se reúnen por problema siempre que sus rótulos de casilla se distingan. La portada indica el intervalo de folios de la hoja de respuestas.

**Carpeta `contenido/simulacros/S<n>/`:**
- `meta.json`: `simulacro`, `era`, `estado` (`borrador` o `terminado`), `tiempo_min` (60), `puntos_total` (100) y `preguntas`. Cada pregunta lleva:
  - `pregunta`: `"1 (3)"` para la corta (3) del problema 1, o `"2"` para un problema largo o un problema sin preguntas;
  - `problema`, `tipo` (`corta` o `larga`) y `puntos`;
  - `casillas`: por ejemplo `["1", "2"]`, o `["A", "B"]` en 2010;
  - `clave_tex`: el LaTeX de cada casilla;
  - `clave_py`: la misma clave leída por SymPy;
  - `fuente_adn`: el id del problema oficial al que remite el análisis (`\RepasoSim`);
  - `tema`;
  - `desarrollo`, opcional: `true` en las preguntas de un problema que se resuelve por escrito, con puntos parciales. La portada lo indica, y la solución trae la pauta de puntos.
- `instrucciones_extra`, opcional: lista de instrucciones propias de la era, en inglés y en LaTeX. La portada las añade a las comunes.
- `unidades_por_problema`, opcional: `true` si todas las filas de `preguntas` son unidades de calificación que subdividen sus problemas, incluso los cortos. El cotejo de coincidencias reúne entonces todas las casillas del mismo `problema`. Cuando se omite, cada corta se coteja como unidad independiente.
- `examen.tex`, en inglés y sin español. Sus macros:
  - `\ProblemaSim{P}{instrucción}`: abre página nueva desde el segundo problema; `\ProblemaSim*` sigue en la misma página;
  - `\PreguntaSim{(k)}` rotula una pregunta corta. `\PreguntaSim*{(k)}` registra una unidad de calificación en la fuente sin añadir un rótulo ni espacio impreso;
  - `\Inciso{(k)}`: cada inciso de un problema largo;
  - `\casilla{c}`: en el orden de `meta.json`;
  - `\FiguraSim{archivo}`: figura de `figuras/`.
- `soluciones.tex`, en español. Lleva un `\SolSim{pregunta}{tema}` por pregunta, en orden, con:
  - el desarrollo completo;
  - `\IdeaSim{…}`;
  - `\TrampaSim{…}`, si hay trampa;
  - `\PautaSim{…}`, en los problemas de desarrollo: qué vale cada paso;
  - `\RepasoSim{…}`: qué repasar, con `\VerHerramienta{COD}` y `\VerProblema{ID}` (el oficial de `fuente_adn`).
- `verificar.py`, con `scripts/verif_simulacro.py`:
  - `V.clave(pregunta, [valores])` recalcula cada clave con SymPy;
  - `V.fin()` comprueba `meta.json`, las casillas del cuadernillo, los `\SolSim` y que ninguna clave coincida con la de un oficial, una reconstrucción o una práctica del libro. Avisa si una práctica del propio oficial fuente (`fuente_adn`) comparte valores de la clave. No imprime contenido; con `verificar.py --detalle` nombra las prácticas implicadas, solo para quien produce el simulacro.
- `figuras/` (opcional).

**Comandos.** `python scripts/build.py --simulacro N` compone la vista previa del simulacro en `salida/previa_SELLADO/S<N>/`. `--semana 9 --borradores` compone el bloque con los simulacros en borrador. Un simulacro entra en `--libro` cuando su `meta.json` dice `terminado`.

## 19. Reconstrucciones (parte final)

**Qué son.** El MEXT no ha publicado los cuadernillos de Matemáticas B de 2021, 2022, 2026 y 2027. De esos exámenes existen **reconstrucciones**: versiones escritas de memoria, después de la prueba, por aspirantes que la presentaron, de acceso libre. La parte final del libro reproduce 29 de sus problemas, con el crédito de quienes compilaron cada reconstrucción. Un problema que no se puede fijar sin inventar parte del enunciado no entra. Una reconstrucción no es un oficial: no tiene clave oficial, su enunciado no se presenta como literal y no conserva el puntaje. Ni su redacción, ni su orden, ni sus datos, ni sus casillas tienen por qué coincidir con los del examen real.

**Lugar en el libro.** La parte va después de las soluciones de los simulacros, fuera del plan de nueve semanas. Se trabaja después de la semana 8, cuando ya se han visto todas las Herramientas, y de preferencia al terminar la semana 9. Las piezas remiten al cuerpo; el cuerpo no remite a ellas. Su orden:

1. **Portadilla** (recto, `\PortadillaReconstrucciones`): banda azul con «PARTE FINAL» y «Reconstrucciones», «Cómo trabajar esta parte» e índice clicable: la introducción, una fila por examen («MEXT 2026 · Problemas R15 a R20») y las pistas y respuestas.
2. **«Qué es una reconstrucción»** (`introduccion.tex`), al dorso de la portadilla, como una página de la Parte 0: sin cornisa ni pestaña, solo folio.
3. **Las piezas**, por año del examen y, dentro de cada año, en el orden del CSV (sección y pregunta): Problema (recto) → Solución (al dorso) → práctica gemela.
4. **Pistas y respuestas** de la parte. Si hace falta, una página en blanco final: la parte acaba en verso.

**Datos: `contenido/reconstrucciones/reconstrucciones.csv`.** Se edita a mano y se versiona; `datos/` no cambia (`datos/problemas.csv` sigue con los 125 oficiales y ninguna reconstrucción, y `scripts/datos.py` lo comprueba). Tiene el formato de los CSV de `datos/`: UTF-8 con BOM, una fila por problema y en el orden (año, sección, pregunta), que es el orden del libro. El docstring de `scripts/reconstrucciones.py` describe cada columna:

| Columna | Qué contiene |
|---|---|
| `id` | `R<año>-<sección>-<pregunta>` (corta) o `R<año>-<sección>` (larga) |
| `numero` | R1, R2, … consecutivos en el orden del archivo: el número que se imprime |
| `anio`, `seccion`, `problema`, `cita`, `cita_breve` | derivadas del id: «Corta» o «Larga», «1-(3)», «MEXT 2026 · Sección 1 · Pregunta 3», «2026 · 1-(3)» |
| `supuestos` | «sí» si la pieza lleva `\NotaReconstruccion`; si no, «no» |
| `cambios_fuente` | diferencias entre el enunciado impreso y el texto de la fuente, separadas por `<br>`; vacía si se imprime tal como se conservó |
| `tema`, `subtema` | tema (uno de los del libro) y sub-tema |
| `herramienta` | código de la Herramienta principal (`datos/herramientas.csv`) o vacío |
| `similares` | ids de oficiales afines, separados por espacios; puede ir vacía |
| `dificultad` | de 1 a 5 (§10) |
| `t_obj`, `t_techo` | minutos objetivo y límite, con `t_obj < t_techo` |
| `puntos` | puntaje si la fuente lo da; vacío imprime «sin puntaje conocido» |
| `casillas` | número de casillas, igual al de elementos de `clave` |
| `orden_libre` | grupos de casillas de orden libre («1 2», «4 5 ; 7 8»); vacía si no hay |
| `enunciado` | texto en inglés que se imprime, con el formato de la columna `enunciado` de `datos/problemas.csv`: fórmulas en `\( \)` y `\[ \]`, casillas `\boxed{…}`, `<br>` como salto de renglón |
| `respuesta` | clave completa, una casilla por renglón |
| `clave` | valores de las casillas, separados por « \| »: la clave consensuada (§7.6) |
| `clave_fuente`, `fuente` | procedencia de la clave (texto fijo) y del enunciado |

`python scripts/reconstrucciones.py` valida el archivo: ids bien formados, no repetidos y que no coinciden con ningún oficial (ni por id ni por año y problema); `numero` consecutivo; año entre los cuatro; columnas derivadas coherentes con el id; `supuestos` «sí» o «no», y «sí» si hay `cambios_fuente`; tema conocido, sub-tema no vacío, Herramienta y similares existentes; dificultad, tiempos y puntos válidos; `casillas` igual al número de valores de `clave`, sin casillas vacías; `orden_libre` bien formado; enunciado no vacío, sin `$` ni `\casilla` y con tantas casillas `\boxed` como la clave; `respuesta` y `clave` que dicen lo mismo; y filas en orden.

**Carpeta de una pieza** `contenido/reconstrucciones/<id>/` (la crea `python scripts/nuevo.py <id>` desde `plantillas/reconstruccion/`):

| Archivo | Qué contiene |
|---|---|
| `enunciado.tex` | Cara A: enunciado en inglés (igual a la columna `enunciado` palabra por palabra y fórmula por fórmula: mismas palabras, cifras, letras, comandos y signos, en el mismo orden; §7.6), `\NotaReconstruccion` si `supuestos` = sí, traducción y vocabulario |
| `solucion.tex` | Cara B completa, como un oficial (§4.4) |
| `practica.tex` | Solo la práctica gemela |
| `respuestas.tex` | Pistas, respuesta y solución completa de la gemela |
| `figuras/*.tex` | Si hay figuras (§9) |
| `meta.json` | Como el de un oficial, con `"tipo": "reconstruccion"` y sin `profundizar` |
| `verificar.py` | Verificación (§7.1 y §7.6) |
| `resolucion_ciega.json` | Dos resoluciones independientes (§7.6) |

**Anatomía.** Como un oficial (§4.3, §4.4 y §4.7), con estas diferencias:

- **Cabecera** (clase): antetítulo «RECONSTRUCCIÓN · MEXT 2026» en gris sobre la cabecera de la cara A; número R, cita y «Nivel n de 5». La cabecera de la Solución no repite la etiqueta: ya la lleva la cornisa.
- **Ficha técnica** (clase, desde el CSV): tipo, tema › sub-tema, tiempo objetivo, tiempo límite, puntos (o «sin puntaje conocido») y casillas; después, la Herramienta con su página y los problemas afines (oficiales, con su número, su cita y su página). No lleva la frecuencia del tema en los 17 exámenes.
- **Enunciado** (contenido): el texto en inglés de la columna `enunciado`, tal como se imprime. Si `supuestos` = sí, sigue `\NotaReconstruccion{…}` (§6.1), con el qué y el porqué de cada suposición o corrección; luego, la traducción y el vocabulario.
- **Instrucción de intento** (clase): la de los oficiales, sin remisión a la Herramienta: las reconstrucciones se intentan sin consultar el libro.
- **Solución** (contenido): completa y en el orden de §4.4, con su Discusión, su Trampa y «Lo que te llevas».
- **Práctica** (contenido): solo la gemela (§4.5, punto 1), con el rótulo «R5 a». Su respuesta no es la clave de ningún oficial ni de ninguna reconstrucción. No lleva variación, transferencia ni prácticas adicionales, y la pieza no lleva «Para profundizar».
- **Pistas y respuestas** (contenido): las de la gemela, como en §4.7, en las Pistas y respuestas de la parte.

**Remisiones.** Una pieza solo remite al cuerpo: `\VerProblema{B…}` y `\VerHerramienta{…}`. El lint rechaza `\VerProblema{R…}`, `\VerProfundizar{R…}` y `\Cita{R…}` (salvo `\Cita` en la introducción de la parte), el id y el número R escritos a mano en una pieza, `\NotaReconstruccion` fuera de una pieza, repetida o fuera de su lugar, cualquier práctica distinta de la gemela y un `profundizar.tex`.

**Introducción de la parte** (`contenido/reconstrucciones/introduccion.tex`, «Qué es una reconstrucción»): qué son y qué puede diferir del original; qué indican la etiqueta y la nota de reconstrucción; qué problemas no entran y por qué; cómo se verificó cada clave sin clave oficial; el crédito y las condiciones de uso de quienes compilaron las reconstrucciones; y cuándo se trabajan. Solo usa el API de §6; el título y el folio los pone la clase.

**API de composición** (`clase/mextreconstruccion.sty`; lo escribe `build.py`, nunca el contenido):

| Firma | Qué hace |
|---|---|
| `\RefRecons{id}{cita}{número}{nivel}{cita breve}` | Datos de remisión de cada pieza, en `refs.tex` |
| `\IniciarReconstrucciones` · `\FinReconstrucciones` | Entrada y salida de la parte: instalan y deshacen la cabecera, la instrucción, los rótulos y el marco propios. `\FinReconstrucciones` deja la parte en verso |
| `\IniciarReconstruccion{id}{año}{número}{cita}` | Examen, número y cita de la pieza para la cornisa, tras la última página de la anterior |
| `\PortadillaReconstrucciones{filas}` · `\FilaIndiceRecons{rótulo}{texto}{páginas}` | Portadilla en recto con su índice |
| `\IntroduccionReconstrucciones{título}` | Título de la introducción de la parte |
| `\PistasYRespuestasReconstrucciones` | Pistas y respuestas de la parte |
| `\SiReconstrucciones{con la parte}{sin ella}` | Texto de la Parte 0 que cambia con la parte (§17) |

Cada pieza se compone con las mismas piezas de la clase que un oficial (`\IniciarProblema`, `\FinCaraA`, `\IniciarSolucion`, `\FinOficial`).

**Composición.**

- **Marco de las piezas:** cornisa «Reconstrucciones · MEXT 2026» en el verso y «R17 · MEXT 2026 · Sección 1 · Pregunta 3» en el recto; pestaña azul «Reconstrucciones» en la ranura 10. Rótulo de continuación: «R5 MEXT 2026 · Sección 1 · Pregunta 3 · continuación».
- **Pistas y respuestas:** pistas en recto y papel crema; respuestas en papel blanco. Se agrupan por problema («Problema R5 · MEXT 2026 · Sección 1 · Pregunta 3»). Cornisa «Pistas y respuestas · Reconstrucciones» y pestaña gris «Pistas y respuestas». Las piezas guardan su `SolucionPractica` con una clave de semana propia (10), que ninguna semana usa.
- **Marcadores del PDF:** «Reconstrucciones», uno por examen y uno por pieza.
- **Comprobaciones:** las del cuerpo (§7.3 y §17: barrera, folios, pies, remisiones, también los números del índice de la portadilla) y las propias de la parte (§17).

**En el libro** (`build.py --libro`):

- La parte entra solo **completa**: todas las filas del CSV con su pieza con contenido y `meta.json` en «terminado», y `introduccion.tex` escrita. Con `--borradores` entran las piezas que tengan contenido, también las plantillas, y las demás se omiten con un aviso.
- Si el CSV existe y la parte no entra, `build.py` avisa con el motivo («la parte final no entra: N de 29 piezas sin terminar: …»). Desde la versión 1.1.0 (archivo `VERSION`) es [FALLA], salvo con `--sin-reconstrucciones`, que la omite a propósito. Un CSV al que le faltan columnas no impide componer el cuerpo: el libro sale sin la parte.
- Un libro con la parte guarda en `salida/folios.json` la clave `reconstrucciones`: su primer y su último folio, y el folio del Problema de cada pieza (`items`).

**Vistas previas.**

- `build.py --item <id>`: la pieza y sus pistas y respuestas, en `salida/previa/<id>/` (PDF y PNG). Empieza en el folio que la pieza tiene en el último libro compuesto (`salida/folios.json` o `salida/build/libro/libro.aux`). Si ese libro no llevaba la parte, empieza en el recto que seguiría a la portadilla y la introducción. Sin libro compuesto, empieza en el folio por omisión de las vistas previas. `--folio N` fija otro.
- `build.py --reconstrucciones`: la parte completa, desde su primer folio en el libro (o el recto que sigue a la última página del último libro), en `salida/previa/reconstrucciones/`. Las piezas sin contenido se omiten con un aviso.
- Las dos leen los folios del cuerpo en el último libro compuesto (`refs_libro.tex`): las remisiones al cuerpo imprimen la misma página que en el libro, en azul y sin vínculo. Sin libro compuesto, salen como «día s.d» y `build.py` avisa.

**Verificación:** §7.6. **Lista de «terminado»:** §14.
