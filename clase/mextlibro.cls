% =====================================================================
%  mextlibro.cls · Clase del libro «Matemáticas B hacia MEXT»
%
%  Compone el contenido escrito con su API de macros y entornos sin que
%  haya que tocar el contenido. El aspecto lo da mextestilo.sty. Lo que
%  añade esta
%  clase es el FLUJO AUTOMÁTICO:
%   · folios = contador de página, nunca fijados a mano; remisiones
%     por etiqueta (prob:, sol:, prac:, herr:, prof:, dia:, pist:, resp:);
%   · barrera: el Problema empieza en recto y su Solución al dorso; si
%     la paridad exige saltar un verso, se inserta una página en blanco
%     limpia (estilo libro formal, sin cuadrículas ni cabeceras);
%   · saltos editoriales: portadilla (recto), día nuevo (página nueva),
%     Problema (recto), Solución (al dorso), Para profundizar (página
%     nueva), Mixto del día 7 (página nueva), Pistas (recto) y Respuestas
%     (al dorso). La primera Herramienta del día fluye tras el Plan del
%     día; las siguientes fluyen si queda ≥ 50 % de página; la Práctica
%     fluye si queda ≥ 40 %. La Cuenta y los bloques largos fluyen;
%   · cornisa, día en curso y rótulo de continuación salen de marcas
%     (\InsertMark) y de la posición de cada pieza (\savepos);
%   · las piezas que no se escriben a mano (portadilla, cabecera y plan
%     del día, ficha técnica, registro, rótulos de práctica, Pistas y
%     respuestas…) las genera scripts/build.py con los datos de datos/.
%  Uso: \documentclass{mextlibro} (opciones: pareja1 | pareja2,
%  papelblanco). Se compila con LuaLaTeX (latexmk -lualatex).
%
%  Cambios de aspecto respecto del diseño base (mextestilo.sty no se toca: se
%  redefinen aquí; lista completa en ESTANDAR.md §17):
%   5. Casillas □ apoyadas en la línea base y centradas en su renglón,
%      con aire arriba y abajo: Plan del día (\Tarea), Plan de la
%      semana (\Prob), «Lo esencial» y «Reintentos» del día 7. Así la
%      casilla del plan no toca el filete de arriba.
%   6. Ficha técnica y título del día en bandera; \Error en bandera.
%   7. El marco de página se compone en letra recta (\normalfont) aunque
%      la página se corte dentro de un grupo en cursiva.
%   8. La pestaña de las semanas 1 y 2 no se dibuja en su portadilla
%      (caería dentro de la banda azul).
%   9. La primera fila de una Cuenta que sigue a una línea de texto queda
%      a un renglón de ella y su tinta, a 3 pt como mínimo (con solo 1 pt
%      del borde, una fracción casi tocaría la línea anterior).
%  10. Los rótulos de las marcas de pgfplots, encima de los trazos.
%  11. El ∎ de \FinDemostracion, siempre a 1 em como mínimo.
%  12. Cabecera «Plan del día» centrada ópticamente entre ambas barras
%      azules (aire simétrico arriba y abajo).
%  13. Modo libro formal (cuaderno aparte): sin cuadrículas de Desarrollo,
%      sin Hojas de trabajo ni zonas estiradas en el Mixto; la cara A
%      cierra con un pie compacto de registro y «Solución al dorso», y
%      los saltos de paridad insertan una página en blanco limpia.
%  14. Saltos de página formales: cada día abre página nueva; Problema
%      siempre en cabeza de recto; Para profundizar y Mixto en página
%      nueva; Herramienta adicional (≥ 50 %) y Práctica (≥ 40 %).
%  15. \Respuesta compuesta en bandera (evita renglones con huecos cuando
%      lleva nota gris).
%  16. Pulido visual: pie «Primera aplicación»
%      en la última página de Herramienta; paridad inteligente y corte
%      equilibrado de Herramientas; Día 1 en recto tras portadilla;
%      blinde contra subtítulos huérfanos en Lista/CuandoSirve; columna
%      N.º de PlanDia ampliada a 5.2 mm; aire vertical (\lineskip=3pt)
%      en Cuenta/BandaFormula/Practica; subrayado \idea bajo descendentes;
%      LoEsencial compacto y \EnFrio separado con aire en Día 7.
% =====================================================================
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{mextlibro}[2026/11/26 v1.0 Libro Matematicas B MEXT]
\newcommand\mx@pareja{pareja1}
\DeclareOption{pareja1}{\renewcommand\mx@pareja{pareja1}}
\DeclareOption{pareja2}{\renewcommand\mx@pareja{pareja2}}
\newif\ifmx@papelblanco
\DeclareOption{papelblanco}{\mx@papelblancotrue}
\DeclareOption*{\OptionNotUsed}
\ProcessOptions\relax
\LoadClass[10pt]{article}
\ifmx@papelblanco
  \RequirePackage[\mx@pareja,papelblanco]{mextestilo}
\else
  \RequirePackage[\mx@pareja]{mextestilo}
\fi
\RequirePackage{etoolbox}
\RequirePackage{needspace}
\RequirePackage{refcount}

% ---------------------------------------------------------------------
% 1. Datos que escribe scripts/build.py (nunca el contenido)
% ---------------------------------------------------------------------
\newcommand\Dato[2]{\csgdef{mx@d@#1}{#2}}
\newcommand\mx@D[1]{\csuse{mx@d@#1}}
\def\mx@id{}\def\mx@dir{.}
% \RefProb{id}{cita}{semana}{día}{número}{nivel}{cita breve}
\newcommand\RefProb[7]{\csgdef{mx@p@#1@cita}{#2}\csgdef{mx@p@#1@dia}{#3.#4}%
  \csgdef{mx@p@#1@num}{#5}\csgdef{mx@p@#1@nivel}{#6}\csgdef{mx@p@#1@breve}{#7}%
  \csgdef{mx@p@#1@semana}{#3}\csgdef{mx@p@#1@diad}{#4}}
% \RefHerr{código}{nombre}{semana}{día}
\newcommand\RefHerr[4]{\csgdef{mx@h@#1@nombre}{#2}\csgdef{mx@h@#1@dia}{#3.#4}}
% \RefProf{id}: el oficial tiene «Para profundizar» (profundizar.tex)
\newcommand\RefProf[1]{\csgdef{mx@prof@#1}{}}

% ---------------------------------------------------------------------
% 2. Etiquetas y remisiones (ninguna página se escribe a mano)
% ---------------------------------------------------------------------
\newcommand\mx@siEtiqueta[3]{\@ifundefined{r@#1}{#3}{#2}}
% «p. 204» en azul, con hipervínculo a la etiqueta
\newcommand\mx@enlace[2]{\hyperref[#1]{\textcolor{azul}{#2\getpagerefnumber{#1}}}}
% Etiqueta con ancla propia (en modo horizontal, dentro de un renglón)
\newcommand\mx@etiqueta[1]{\phantomsection\label{#1}}
\newcommand\mx@faltaid[1]{\textcolor{rojo}{\textbf{??#1}}%
  \ClassWarning{mextlibro}{Remisión a un id desconocido: #1}}
% API §6.8
\newcommand\Cita[1]{\ifcsdef{mx@p@#1@cita}{\csuse{mx@p@#1@cita}}{\mx@faltaid{#1}}}
\newcommand\VerProblema[1]{\Cita{#1}~(\mx@siEtiqueta{prob:#1}{\mx@enlace{prob:#1}{p.~}}%
  {día~\csuse{mx@p@#1@dia}})}
\newcommand\VerHerramienta[1]{\ifcsdef{mx@h@#1@dia}%
  {\mx@siEtiqueta{herr:#1}{Herramienta, \mx@enlace{herr:#1}{p.~}}%
    {Herramienta del día~\csuse{mx@h@#1@dia}}}{\mx@faltaid{#1}}}
% Remitir a un «Para profundizar» que no existe es un error (build.py: [FALLA])
\newcommand\VerProfundizar[1]{\ifcsdef{mx@prof@#1}%
  {\mx@siEtiqueta{prof:#1}{Para profundizar, \mx@enlace{prof:#1}{p.~}}%
    {Para profundizar del día~\csuse{mx@p@#1@dia}}}%
  {\textcolor{rojo}{\textbf{??#1}}\ClassWarning{mextlibro}{Para profundizar inexistente: #1}}}
\newcommand\PagODia[2]{\mx@siEtiqueta{#1}{\mx@enlace{#1}{p.~}}{día~#2}}
\newcommand\VerDia[1]{\mx@siEtiqueta{dia:#1}{\hyperref[dia:#1]{\textcolor{azul}{día~#1}}}{día~#1}}
% Páginas de una lista de etiquetas: «174–181» (enlace a la primera) o «—»
\newcommand\PaginasDe[1]{%
  \begingroup\def\mx@rmin{}\def\mx@rmax{}\def\mx@rlbl{}%
  \@for\mx@l:=#1\do{\@ifundefined{r@\mx@l}{}{%
    \edef\mx@n{\getpagerefnumber{\mx@l}}%
    \ifx\mx@rmin\@empty\let\mx@rmin\mx@n\let\mx@rmax\mx@n\let\mx@rlbl\mx@l
    \else
      \ifnum\mx@n<\mx@rmin\relax\let\mx@rmin\mx@n\let\mx@rlbl\mx@l\fi
      \ifnum\mx@n>\mx@rmax\relax\let\mx@rmax\mx@n\fi
    \fi}}%
  \ifx\mx@rmin\@empty —\else
    \hyperref[\mx@rlbl]{\textcolor{azul}{\mx@rmin\ifnum\mx@rmax>\mx@rmin–\mx@rmax\fi}}\fi
  \endgroup}

% ---------------------------------------------------------------------
% 3. Marcas, posición de cada pieza y marco de página
%    · mxdia: día en curso (la cornisa usa el último de la página);
%    · mxcont: rótulo de continuación de la pieza en curso al empezar la
%      página; no se imprime si una pieza nueva empieza arriba del todo
%      (lo sabe la pasada anterior por \savepos: \mx@ini en el .aux).
% ---------------------------------------------------------------------
\NewMarkClass{mxdia}
\NewMarkClass{mxcont}
\newcounter{mx@k}
\newcounter{mx@diak}
\newcommand\mx@marca[2]{\edef\mx@tmp{\noexpand\InsertMark{#1}{#2}}\mx@tmp}
\newcommand\mx@marcaCont[1]{\stepcounter{mx@k}\protected@edef\mx@tmpc{#1}%
  \expandafter\global\expandafter\let\csname mx@cont@\arabic{mx@k}\endcsname\mx@tmpc
  \mx@marca{mxcont}{\arabic{mx@k}}}
\edef\mx@umbral{\number\dimexpr 216mm\relax}% una pieza que empieza por encima, «arriba del todo»
\newcommand\mx@ini[2]{\ifnum#2>\mx@umbral\relax\global\@namedef{mx@arriba@#1}{}\fi}
\newcommand\mx@posicion{\savepos\write\@auxout{\string\mx@ini{\thepage}{\the\lastypos}}}
% Comienzo de una pieza, dentro de su primer renglón: posición, ancla,
% etiqueta y rótulo de continuación. \mx@inicioPieza[etiqueta]{rótulo}
\NewDocumentCommand\mx@inicioPieza{om}{\mx@posicion
  \IfValueT{#1}{\mx@etiqueta{#1}}\mx@marcaCont{#2}}
\def\est@t@blanco{blanco}
\def\mx@antesDelFondo{%
  \normalfont % (cambio 7) el marco no hereda la letra del punto de corte
  \edef\mx@kk{\LastMark{mxdia}}%
  \ifx\mx@kk\@empty\else\csname mx@dia@\mx@kk\endcsname\fi
  \def\est@cont{}%
  \ifx\est@tipo\est@t@blanco\else\ifx\est@tipo\est@t@profundizar\else\ifx\est@tipo\est@t@leyenda\else
    \edef\mx@kk{\TopMark{mxcont}}%
    \ifx\mx@kk\@empty\else
      \ifcsname mx@arriba@\thepage\endcsname\else
        \expandafter\let\expandafter\est@cont\csname mx@cont@\mx@kk\endcsname
        \ifx\est@cont\relax\def\est@cont{}\fi
      \fi
    \fi
  \fi\fi\fi}
\def\est@tipo{semana}
% Pies de página fijados por etiqueta (la página la da la pasada anterior):
% \mx@pie pone la etiqueta aquí; \mx@pieEn usa una que ya existe. El pie
% se guarda y se imprime cuando sale la página: quien llama ya ha
% expandido los ids (\mx@id cambia antes). Cada parte va en \mx@pieParte
% y el separador «·» solo se pone entre partes que no salen vacías.
\newbox\mx@cajaPie
\newif\ifmx@piePrimera
\newcommand\mx@pieParte[1]{\setbox\mx@cajaPie\hbox{#1}%
  \ifdim\wd\mx@cajaPie>\z@
    \ifmx@piePrimera\global\mx@piePrimerafalse\else\hspace{1.4mm}·\hspace{1.4mm}\fi
    \box\mx@cajaPie\fi}
\newcommand\mx@pie[2]{\label{#1}\mx@pieEn{#1}{#2}}
\newcommand\mx@pieEn[2]{%
  \@ifundefined{r@#1}{}{\edef\mx@p{\getpagerefnumber{#1}}%
    \ifcsname est@pie@\mx@p\endcsname
      \expandafter\g@addto@macro\csname est@pie@\mx@p\endcsname{#2}%
    \else\expandafter\gdef\csname est@pie@\mx@p\endcsname{\global\mx@piePrimeratrue#2}\fi}}

% ---------------------------------------------------------------------
% 4. Barrera y página en blanco de paridad (cambio 13: modo libro formal)
%    · No se insertan cuadrículas «Hoja de trabajo» en los restos de página:
%      el final de un día o pieza queda en blanco editorial limpio.
%    · Cuando la paridad (Problema en recto, Portadilla o Pistas en recto,
%      cierre de semana en verso) obliga a saltar una página, se despacha
%      una página en blanco limpia (\est@tipo = blanco, sin cabecera,
%      pestaña ni rótulo de continuación).
%    · Todo Problema oficial abre en cabeza de su propia página recto
%      (o verso + recto si su enunciado y traducción superan una página).
% ---------------------------------------------------------------------
% Registro invisible de páginas en blanco de paridad (escrito en .aux y .log,
% sin nada visible en el PDF): \mx@pagBlanca{folio}{motivo}. Si cae al dorso
% de una hoja de Respuestas (papel blanco), conserva el fondo blanco físico.
\newcommand\mx@pagBlanca[2]{}
\newif\ifmx@hojaBlanca
\newcommand\mx@paginaBlanca[1][paridad]{%
  \ifx\est@tipo\est@t@respuestas\mx@hojaBlancatrue\else\mx@hojaBlancafalse\fi
  \gdef\est@tipo{blanco}\mx@marcaCont{}%
  \ifmx@hojaBlanca\est@blancotrue\fi
  \null
  \protected@write\@auxout{}{\string\mx@pagBlanca{\thepage}{#1}}%
  \ClassInfo{mextlibro}{PAGINA_EN_BLANCO_PARIDAD: p. \thepage\space (#1)}%
  \clearpage
  \ifmx@hojaBlanca\ifmx@papelblanco\else\est@blancofalse\fi\fi
  \gdef\est@tipo{semana}}
\newcommand\mx@recto[1][paridad]{\clearpage\ifodd\value{page}\else\mx@paginaBlanca[#1]\fi}
\newbox\mx@caraA
\newbox\mx@cajaCola
\newlength\mx@necesario
\newif\ifmx@dospaginas
\newcommand\mx@rectoProblema{\mx@recto[barrera-problema]}
\newcommand\mx@versoProblema{\mx@verso[barrera-problema]}
\newcommand\mx@verso[1][paridad]{\clearpage\ifodd\value{page}\mx@paginaBlanca[#1]\fi}
\newcommand\FinSemana{\clearpage\ifodd\value{page}\else\mx@paginaBlanca[fin-semana]\fi}

% ---------------------------------------------------------------------
% 5. Enunciado (cara A) · API §6.1
% ---------------------------------------------------------------------
\def\mx@tamVoz{10.5}
\renewenvironment{VozExamen}[1][\mx@tamVoz]{\par\begin{otherlanguage}{english}%
  \fExamen\mathversion{examen}\fontsize{#1}{\dimexpr #1pt*16/10\relax}\selectfont\color{tinta}%
  \bandera\hyphenpenalty=10000\relax
  \lineskiplimit=1.4pt \lineskip=1.6pt\relax}
 {\par\end{otherlanguage}}
\NewCommandCopy\mxD@Inciso\Inciso
\newcounter{mx@incisos}
\renewcommand\Inciso[1]{\stepcounter{mx@incisos}\mxD@Inciso{#1}}
\newcommand\NumExamen[2]{\noindent\textbf{#1}\enspace #2\par}
\def\mx@enunciado{}\def\mx@nincisos{0}
\NewDocumentEnvironment{EnunciadoOriginal}{+b}{%
  \gdef\mx@enunciado{#1}\expandafter\gdef\csname mx@enun@\mx@id\endcsname{#1}%
  \setcounter{mx@incisos}{0}%
  \Rotulo{Enunciado original}%
  \begin{FileteDoble}\begin{VozExamen}#1\end{VozExamen}\end{FileteDoble}%
  \xdef\mx@nincisos{\arabic{mx@incisos}}%
  \expandafter\xdef\csname mx@ninc@\mx@id\endcsname{\arabic{mx@incisos}}}{}
\newenvironment{Traduccion}{\Rotulo{Traducción}%
  \begingroup\fontsize{9}{12}\selectfont\itshape\color{gris60}\bandera
  \def\NumExamen##1##2{\noindent##1 ##2\par}%
  \def\Inciso##1{\par\noindent\hangindent=7mm\hangafter=1\makebox[7mm][l]{##1}\ignorespaces}}
 {\par\endgroup}
\NewEnvironmentCopy{mxD@Vocabulario}{Vocabulario}
\RenewDocumentEnvironment{Vocabulario}{}{\Rotulo{Vocabulario}\begin{mxD@Vocabulario}}{\end{mxD@Vocabulario}}
\newcommand\NotaEnunciado[1]{\par\vspace{1.4mm}\noindent{\fDatos\color{gris60}\bandera #1\par}}
% Reimpresión del enunciado en la Solución (como en el diseño base: filete doble sin
% relleno, a 9 pt, \casilla → \cnum, sin \NumExamen; sin el rótulo del
% inciso si el enunciado tiene uno solo)
\newif\ifmx@enunciadoLargo % cara A de más de una página: recuadros partibles
\newcommand\mx@reimpresion{%
  \ifx\mx@enunciado\@empty\else
  \par\addvspace{1mm}%
  \begingroup\ifmx@enunciadoLargo\RenewEnvironmentCopy{FileteDoble}{mx@FileteDoblePartible}\fi
  \begin{FileteDoble}[2.4mm]\begin{VozExamen}[9]\let\casilla\cnum\let\NumExamen\@gobbletwo
    \ifnum\mx@nincisos<2 \def\Inciso##1{\par\noindent\ignorespaces}\fi
    \mx@enunciado\end{VozExamen}\end{FileteDoble}\endgroup\fi}

% ---------------------------------------------------------------------
% 6. Figuras · \FiguraLateral se adosa al bloque siguiente (Estrategia,
%    Resultado, Formula) en las 4 columnas de la derecha, como en el diseño base
% ---------------------------------------------------------------------
% (cambio 10) pgfplots compone los rótulos de las marcas debajo de los
% trazos (\addplot, \draw): un rótulo con fill=papel no tapaba la asíntota
% que lo cruza. Cada eje usa el juego de capas estándar con la capa de los
% rótulos de las marcas encima de la principal.
\pgfplotsset{
  layers/mx/.define layer set={axis background, axis grid, axis ticks, axis lines,
    pre main, main, axis tick labels, axis descriptions, axis foreground}{/pgfplots/layers/standard},
  every axis/.append style={set layers=mx}}
\def\mx@figlat{}\def\mx@figlatpie{}
\NewDocumentCommand\FiguraLateral{om}{\gdef\mx@figlat{#2}%
  \IfValueTF{#1}{\gdef\mx@figlatpie{#1}}{\gdef\mx@figlatpie{}}}
\NewDocumentCommand\Figura{om}{\par\addvspace{4pt}{\centering\input{\mx@dir/figuras/#2}\par}%
  \IfValueT{#1}{\PieFigura{#1}}\par\addvspace{2pt}}
% Bloque, figura y pie se componen una vez en cajas y se miden. Si con el
% pie debajo la figura sobresale del bloque más de 10 mm, el pie pasa a
% las 8 columnas de la izquierda, bajo el bloque y junto a la figura, si
% así el conjunto queda más bajo (el hueco junto a la figura se llena).
% Una figura más ancha que las 4 columnas no cabe al lado: va centrada
% debajo del bloque.
\newbox\mx@cajaBloque \newbox\mx@cajaFig \newbox\mx@cajaPieA \newbox\mx@cajaPieB \newbox\mx@cajaFigNat
\def\mx@alto#1{\dimexpr\ht#1+\dp#1\relax}
\newcommand\mx@conFigura[1]{%
  \ifx\mx@figlat\@empty #1\else
    \par
    \setbox\mx@cajaFigNat\hbox{\input{\mx@dir/figuras/\mx@figlat}}%
    \ClassInfo{mextlibro}{Figura lateral \mx@dir/figuras/\mx@figlat: ancho \the\wd\mx@cajaFigNat\space
      (columna \the\colNotas)}%
    \ifdim\wd\mx@cajaFigNat>\dimexpr\colNotas+.5pt\relax
      #1\par\addvspace{4pt}{\centering\box\mx@cajaFigNat\par}%
      \ifx\mx@figlatpie\@empty\else\PieFigura{\mx@figlatpie}\fi\par\addvspace{2pt}%
    \else
    \setbox\mx@cajaBloque\hbox{\begin{minipage}[t]{\colCuenta}\vspace{0pt}#1\end{minipage}}%
    % la figura, a la derecha de su columna, en una caja (no en un párrafo:
    % una figura hasta .5 pt más ancha que la columna abría encima un
    % renglón vacío, Underfull de badness 10000, y bajaba la figura)
    \setbox\mx@cajaFig\hbox{\begin{minipage}[t]{\colNotas}\vspace{1mm}%
      \hbox to\hsize{\hss\box\mx@cajaFigNat}\end{minipage}}%
    \setbox\mx@cajaPieA\hbox{}\setbox\mx@cajaPieB\hbox{}%
    \ifx\mx@figlatpie\@empty\else
      \setbox\mx@cajaPieA\hbox{\begin{minipage}[t]{\colNotas}\vspace{0pt}\PieFigura{\mx@figlatpie}\end{minipage}}%
      \ifdim\dimexpr\mx@alto\mx@cajaFig+\mx@alto\mx@cajaPieA-\mx@alto\mx@cajaBloque\relax>10mm
        \setbox\mx@cajaPieB\hbox{\begin{minipage}[t]{\colCuenta}\vspace{0pt}\PieFigura{\mx@figlatpie}\end{minipage}}%
        \ifdim\dimexpr\mx@alto\mx@cajaBloque+\mx@alto\mx@cajaPieB\relax
             <\dimexpr\mx@alto\mx@cajaFig+\mx@alto\mx@cajaPieA\relax
          \setbox\mx@cajaBloque\hbox{\vtop{\box\mx@cajaBloque\box\mx@cajaPieB}}%
          \setbox\mx@cajaPieA\hbox{}%
        \fi
      \fi
    \fi
    % una figura que aun así sobresale mucho deja un hueco: aviso (build.py)
    \dimen@=\dimexpr\mx@alto\mx@cajaFig+\mx@alto\mx@cajaPieA-\mx@alto\mx@cajaBloque\relax
    \ifdim\dimen@>15mm
      \ClassWarning{mextlibro}{Figura lateral \mx@figlat\space sobresale \the\dimen@\space de su bloque}\fi
    \noindent\box\mx@cajaBloque\hfill
    \vtop{\box\mx@cajaFig\ifdim\wd\mx@cajaPieA>\z@\box\mx@cajaPieA\fi}\par
    \fi
    \gdef\mx@figlat{}\gdef\mx@figlatpie{}\fi}
% Una figura lateral que no encontró su bloque va centrada
\newcommand\mx@vaciarFigura{\ifx\mx@figlat\@empty\else
  \ifx\mx@figlatpie\@empty\Figura{\mx@figlat}\else\Figura[\mx@figlatpie]{\mx@figlat}\fi
  \gdef\mx@figlat{}\gdef\mx@figlatpie{}\fi}

% ---------------------------------------------------------------------
% 7. Solución (cara B) · API §6.2
% ---------------------------------------------------------------------
\NewEnvironmentCopy{mxD@Estrategia}{Estrategia}
\RenewDocumentEnvironment{Estrategia}{+b}{\mx@conFigura{\begin{mxD@Estrategia}#1\end{mxD@Estrategia}}}{}
% Solución: chip y filete punteado azul colgado 3 mm en el margen; se
% parte entre páginas (renglón a renglón de la Cuenta)
\RenewDocumentEnvironment{Solucion}{}{\par\addvspace{7pt}\Needspace{22mm}%
  \begin{tcolorbox}[enhanced, breakable, frame hidden, interior hidden, boxsep=0pt,
     left=0pt, right=0pt, top=0pt, bottom=0pt, before skip=0pt, after skip=0pt,
     borderline west={.55pt}{-3mm}{azul, line cap=round, dash pattern=on 0pt off 1.2mm}]
  \noindent\chip{Solución}\par\nopagebreak\vspace{2pt}}
 {\end{tcolorbox}\par}
\newcommand\Parte[2]{\Subtitulo{#1\ #2}}
% Respuesta y casillas: «Respuesta. ① 2  ② −1  ③ 1  ④ 1.» (valores en negrita)
\newif\ifmx@valores
\newif\ifmx@enrespuestas
\newcommand\Valor[2]{\ifmx@valores\quad\fi\global\mx@valorestrue\mbox{\cnum{#1}\,\mx@negrita{#2}}}
\ExplSyntaxOn
% Un valor numérico simple en fórmula ($-1$) se imprime en texto negrito
% (−1), como en el diseño base; lo demás, tal cual dentro de \textbf
\cs_new_protected:Npn \mx@negrita #1
  {
    \regex_extract_once:nnNTF { \A \s* \$ \s* (\-?) \s* ([0-9\.]+) \s* \$ \s* \Z } {#1} \l_tmpa_seq
      {
        \textbf
          {
            \tl_if_empty:eF { \seq_item:Nn \l_tmpa_seq {2} } { \char"2212 \scan_stop: }
            \seq_item:Nn \l_tmpa_seq {3}
          }
      }
      { \textbf {#1} }
  }
\ExplSyntaxOff
\NewDocumentCommand\Respuesta{om}{\global\mx@valoresfalse
  \par\addvspace{\ifmx@enrespuestas 2pt\else 4pt\fi}%
  {\bandera\noindent\textbf{Respuesta.}\hspace{.5em}#2\ifmx@valores.\fi
  \IfValueT{#1}{\hspace{.5em}{\small\color{gris60}#1}}\par}%
  \ifmx@enrespuestas\ifnum\est@semana>3 \nopagebreak\fi % (semana >= 4) «Respuesta.» no se separa de «Solución.»
    \vspace{1.2mm}\noindent\textbf{Solución.}\par\nopagebreak\fi}
% Discusión (entorno) con apartados numerados solos
\NewCommandCopy\mxD@Discusion\Discusion
\NewCommandCopy\mxD@Apartado\Apartado
\let\Discusion\@undefined\let\endDiscusion\@undefined
\newcounter{mx@apartado}
\NewDocumentEnvironment{Discusion}{o}{\setcounter{mx@apartado}{0}%
  \ifnum\est@semana>3 \Needspace{28mm}\else\Needspace{18mm}\fi
  \IfValueTF{#1}{\mxD@Discusion[#1]}{\mxD@Discusion}}{\par}
\renewcommand\Apartado[1]{\ifnum\est@semana>3 \Needspace{20mm}\fi\stepcounter{mx@apartado}\mxD@Apartado{\arabic{mx@apartado}}{#1.}}
% Trampa. El razonamiento tachado va en bandera (cambio 6): con fórmulas
% que no se parten, justificado abría huecos tachados de varios mm
\newcommand\Error[1]{\par\noindent{\bandera\Entrada{Razonamiento erróneo.}\Tachado{#1}\par}}
\newcommand\DondeError[1]{\par\vspace{1.2mm}\noindent\Entrada{Dónde está el error.}#1\par}
\newcommand\Comprobacion[1]{\par\vspace{1.2mm}\noindent\Entrada{Comprobación en 5 segundos.}#1\par}
% ∎ a la derecha, separado al menos 1 em de lo anterior aunque la fila esté
% llena (si no cabe, pasa al renglón siguiente, como el \qed de amsthm)
\newcommand\FinDemostracion{\ifhmode\unskip\else\leavevmode\fi
  \nobreak\hfil\penalty50\hskip1em\hbox{}\nobreak\hfill\hbox{$\QED$}}

% ---------------------------------------------------------------------
% 8. Cuenta · API §6.3 (la del diseño base: cada renglón es su tabla y la página se
%    corta entre renglones). Sin argumentos: el ancho lo pone la clase.
% ---------------------------------------------------------------------
\def\mx@anchoCuenta{\colCuenta}
\let\mx@prefijo\@empty
% (cambio 9) Aire de la primera fila. A solo 1 pt del borde de la línea
% anterior, una fracción o un radical casi tocarían un párrafo o el rótulo
% «Solución.» de las respuestas, y tras una línea sin descendentes el
% renglón quedaría a 10.5 pt. Por eso, tras una línea de texto, la primera fila
% queda a un renglón normal (\baselineskip) y su tinta, al menos a
% \mx@aireCuenta (3 pt). Tras un rótulo que fija su aire (chip, subtítulo,
% título de método, otra Cuenta), el aire es el del diseño base, salvo que la fila sea
% más alta que su puntal y ese aire no llegue a los 3 pt.
\newif\ifmx@trasLinea
\newif\ifmx@primeraFila
\newlength\mx@aireCuenta \setlength\mx@aireCuenta{3pt}
\newskip\mx@huecoPrevio
\newbox\mx@cajaFila
\def\mx@posFila{c}
\newcommand\mx@siTrasLinea{\global\mx@trasLineafalse
  \ifnum\lastnodetype=11 \global\mx@huecoPrevio\lastskip\else\global\mx@huecoPrevio\z@skip\fi
  \ifdim\prevdepth>-1000\p@ % lo último es una caja (no se pidió \nointerlineskip)
    \ifnum\lastnodetype=11 \else\ifnum\lastnodetype=12 \else % y no un espacio fijado
      \ifnum\lastnodetype>\m@ne\global\mx@trasLineatrue\fi\fi\fi
  \fi}
% La primera fila se compone en una caja alineada arriba (su altura es la
% de su primer renglón) y se coloca a la distancia justa
\newcommand\mx@abrirFila{\ifmx@primeraFila
    \setbox\mx@cajaFila\hbox\bgroup\def\mx@posFila{t}%
  \else\nointerlineskip\noindent\fi}
\newcommand\mx@cerrarFila{\ifmx@primeraFila\egroup\global\mx@primeraFilafalse
    \ifmx@trasLinea
      \dimen@\dimexpr\baselineskip-\prevdepth-\ht\mx@cajaFila\relax
      \ifdim\dimen@<\mx@aireCuenta\dimen@\mx@aireCuenta\fi
    \else % el aire ya puesto: el del rótulo y 1 pt de la Cuenta
      \dimen@\z@
      \ifdim\ht\mx@cajaFila>\dimexpr\ht\strutbox+.1pt\relax
        \dimen@\dimexpr\mx@aireCuenta-\mx@huecoPrevio-1pt\relax
        \ifdim\dimen@<\z@\dimen@\z@\fi
      \fi
    \fi
    \nointerlineskip\ifdim\dimen@>\z@\vskip\dimen@\fi
    \noindent\box\mx@cajaFila\global\mx@trasLineafalse\fi}
\renewenvironment{Cuenta}[1][\mx@anchoCuenta]{\par\mx@siTrasLinea
  \ifest@cortelibre\penalty0 \else\nopagebreak\fi
  \ifmx@trasLinea\else\addvspace{1pt}\fi
  \global\mx@primeraFilatrue
  \setlength\est@anchoI{#1}%
  \setlength\est@anchoD{\dimexpr\linewidth-#1-4mm-.4pt\relax}%
  \let\F\est@Ffila\let\Fsolo\est@Fsolo
  \ifest@cortelibre\global\est@primerafilafalse\else\global\est@primerafilatrue\fi
  \global\est@cortelibrefalse}
 {\par\addvspace{1pt}}
% Igual que en el diseño base, más un prefijo de un solo uso («Demostración.»)
\renewcommand\est@Ffila[2]{\par\est@antesfila{#1}\mx@abrirFila
  {\setlength\tabcolsep{0pt}\renewcommand\arraystretch{1}%
  \begin{tabular}[\mx@posFila]{@{}>{\est@celdaI}p{\est@anchoI}%
     @{\hspace{2mm}{\color{gris35}\vrule width .4pt}\hspace{2mm}}%
     >{\est@celdaD}p{\est@anchoD}@{}}%
  \mx@prefijo#1\est@finfila&\if\relax\detokenize{#2}\relax\else\est@marcaactual#2\est@finfila\fi\\
  \end{tabular}}\mx@cerrarFila\par\nointerlineskip\global\let\mx@prefijo\@empty}
\renewcommand\est@Fsolo[1]{\par\est@antesfila{#1}\mx@abrirFila
  {\setlength\tabcolsep{0pt}\renewcommand\arraystretch{1}%
  \begin{tabular}[\mx@posFila]{@{}>{\est@celdaI}p{\linewidth}@{}}#1\est@finfila\\\end{tabular}}%
  \mx@cerrarFila\par\nointerlineskip}
\AtBeginEnvironment{Cuenta}{\lineskiplimit=1.5pt \lineskip=3pt}
% (semana >= 4) \@arrayparboxrestore repone \lineskip=\normallineskip en cada
% celda p{}: sin esto, un renglón partido con \dfrac tocaba el siguiente
\AtBeginEnvironment{Cuenta}{\ifnum\est@semana>3 \let\mx@celdaIprev\est@celdaI
  \def\est@celdaI{\mx@celdaIprev\lineskiplimit=1.5pt \lineskip=3pt\relax}\fi}
\AtBeginEnvironment{BandaFormula}{\lineskiplimit=1.5pt \lineskip=3pt}
\AtBeginEnvironment{MetodoDirecto}{\def\mx@anchoCuenta{\dimexpr\colCuenta-2.8mm-.4pt\relax}}
% \Ini seguro para matrices (pmatrix/cases) en #3: cierra \if antes de expandir #3
\renewcommand\Ini[3][]{%
  \if\relax\detokenize{#1}\relax
    \expandafter\@firstoftwo
  \else
    \expandafter\@secondoftwo
  \fi
  {\settowidth\est@izq{\hspace*{\sangria}$\displaystyle #2\mathrel{}$}\global\est@izq=\est@izq
   \hspace*{\sangria}$\displaystyle #2 #3$}%
  {\settowidth\est@izq{#1\ $\displaystyle #2\mathrel{}$}\global\est@izq=\est@izq
   #1\ $\displaystyle #2 #3$}}
% (cambio 16) Subrayado ondulado rojo \idea por debajo de descendentes
\newunderlinetype\mx@ondulado{\cleaders\hbox to 1.4mm{\tikz[baseline=0pt]
  \draw[rojo, line width=.45pt] (0,-.80ex) sin (.35mm,-.66ex) cos (.7mm,-.80ex)
  sin (1.05mm,-.94ex) cos (1.4mm,-.80ex);}}
\renewcommand\idea[1]{{\mx@ondulado{#1}}}
% (cambio 16) Lista blindada contra encabezados huérfanos (\@beginparpenalty=10000)
\renewenvironment{Lista}{\par\nopagebreak\vspace{.5pt}\begin{list}{\mbox{\tikz[baseline=0pt]\fill[azul] (0,{.5ex-.22pt}) rectangle (1.8mm,{.5ex+.22pt});}}{%
  \@beginparpenalty=10000
  \setlength\leftmargin{4mm}\setlength\labelwidth{2.8mm}\setlength\labelsep{1.2mm}%
  \setlength\itemsep{1.2pt}\setlength\parsep{0pt}\setlength\topsep{0pt}%
  \setlength\partopsep{0pt}\setlength\itemindent{0pt}}}
 {\end{list}\par}

% ---------------------------------------------------------------------
% 9. Práctica · API §6.4. Rótulos «55 a · Práctica gemela · …» desde
%    datos/; cada enunciado se guarda para reimprimirlo en las Pistas
% ---------------------------------------------------------------------
\let\Practica\@undefined
% \mx@EntradaPractica[2.ª línea]{número}{tipo}{datos}{nivel o vacío}
\newcommand\mx@EntradaPractica[5][]{\par\addvspace{4pt}\Needspace{28mm}\noindent
  {\sffamily\bfseries\fontsize{12}{13}\selectfont\color{tinta}#2}\hspace{2.4mm}%
  {\sffamily\bfseries\fontsize{10}{12}\selectfont #3}%
  \if\relax\detokenize{#4}\relax\else{\fDatos\color{gris60}\hspace{1.2mm}·\hspace{1.2mm}#4}\fi
  \edef\mx@nv{#5}\ifx\mx@nv\@empty\else\hfill{\fDatos\color{gris60}Nivel \mx@nv\ de 5}\hspace{1.4mm}\nivelmarcas[1.8mm]{\mx@nv}\fi
  \if\relax\detokenize{#1}\relax\else\par\nopagebreak\noindent{\fDatos\color{gris60}#1}\fi
  \par\nopagebreak\vspace{1.5pt}}
\newcommand\Gemela{\mx@EntradaPractica{\mx@D{num}\ a}{Práctica gemela}%
  {Tiempo objetivo \mx@D{tobj}~min}{\mx@D{nivel}}}
\newcommand\Variacion{\mx@EntradaPractica{\mx@D{num}\ b}{Práctica con variación}%
  {Opcional\mx@siDato{tvar}{ · Tiempo objetivo \mx@D{tvar}~min}}{\mx@D{nivelb}}}
\newcommand\Transferencia{\ifcsempty{mx@d@diac}%
  {\mx@EntradaPractica{\mx@D{num}\ c}{Práctica de transferencia}%
    {\mx@siDato{tc}{Tiempo objetivo \mx@D{tc}~min}}{\mx@D{nivelc}}}%
  {\mx@EntradaPractica[Se resuelve en el calentamiento del día \mx@D{diac}]%
    {\mx@D{num}\ c}{Práctica de transferencia}%
    {\mx@siDato{tc}{Tiempo objetivo \mx@D{tc}~min}}{\mx@D{nivelc}}}}
\newcommand\mx@siDato[2]{\ifcsempty{mx@d@#1}{}{#2}}
% Prácticas nuevas (opcionales), siempre tras a, b y c y en este orden:
% combinada, inversa y de números con intención. Su letra sigue a la c por
% orden de aparición (d, e, f solo para las que existan); la asigna
% \mx@guardarPracticas al leer la Práctica. Nivel: \Dato{nivelcombinada},
% \Dato{nivelinversa} y \Dato{nivelintencion} (de meta.json, opcionales).
\def\mx@nombre@combinada{Práctica combinada}
\def\mx@nombre@inversa{Práctica inversa}
\def\mx@nombre@intencion{Práctica de números con intención}
\newcommand\mx@letraDe[1]{\csuse{mx@let@\mx@id-#1}}
\newcommand\mx@registrarNueva[3]{% id, tipo, letra
  \csxdef{mx@let@#1-#2}{#3}%
  \csxdef{mx@niv@#1@#3}{\mx@D{nivel#2}}%
  \global\expandafter\let\csname mx@nom@#1@#3\expandafter\endcsname\csname mx@nombre@#2\endcsname}
\newcommand\mx@EntradaNueva[1]{\mx@EntradaPractica{\mx@D{num}\ \mx@letraDe{#1}}%
  {\csuse{mx@nombre@#1}}{Opcional}{\mx@D{nivel#1}}}
\newcommand\Combinada{\mx@EntradaNueva{combinada}}
\newcommand\Inversa{\mx@EntradaNueva{inversa}}
\newcommand\Intencion{\mx@EntradaNueva{intencion}}
\ExplSyntaxOn
\int_new:N \l__mx_nuevas_int
\tl_new:N \l__mx_letra_tl
% Si la Práctica (en \l_tmpa_tl) trae la macro #2, del tipo #3, le asigna
% la letra siguiente a la c y la cambia por \q_mark <letra>; #1: id
\cs_new_protected:Npn \mx@letraNueva #1 #2 #3
  {
    \tl_if_in:NnT \l_tmpa_tl {#2}
      {
        \int_incr:N \l__mx_nuevas_int
        \tl_set:Ne \l__mx_letra_tl { \int_to_alph:n { \l__mx_nuevas_int + 3 } }
        \use:e { \exp_not:N \mx@registrarNueva {#1} {#3} { \l__mx_letra_tl } }
        \use:e
          {
            \exp_not:N \tl_replace_all:Nnn \exp_not:N \l_tmpa_tl
              { \exp_not:n {#2} } { \exp_not:N \q_mark \l__mx_letra_tl }
          }
      }
  }
\seq_new:N \l__mx_partes_seq
\tl_new:N \l__mx_parte_tl
\tl_new:N \l__mx_clave_tl
% Guarda cada enunciado de práctica: \g__mx_enun_<id>_<a|b|c>_tl
\cs_new_protected:Npn \mx@guardarPracticas #1 #2
  {
    \tl_set:Nn \l_tmpa_tl {#2}
    \tl_replace_all:Nnn \l_tmpa_tl { \Gemela } { \q_mark a }
    \tl_replace_all:Nnn \l_tmpa_tl { \Variacion } { \q_mark b }
    \tl_replace_all:Nnn \l_tmpa_tl { \Transferencia } { \q_mark c }
    \int_zero:N \l__mx_nuevas_int
    \mx@letraNueva {#1} { \Combinada } { combinada }
    \mx@letraNueva {#1} { \Inversa } { inversa }
    \mx@letraNueva {#1} { \Intencion } { intencion }
    \seq_set_split:NnV \l__mx_partes_seq { \q_mark } \l_tmpa_tl
    \seq_pop_left:NN \l__mx_partes_seq \l_tmpb_tl
    \seq_map_inline:Nn \l__mx_partes_seq
      {
        \tl_set:Nn \l__mx_parte_tl {##1}
        \tl_set:Ne \l__mx_clave_tl { \tl_head:N \l__mx_parte_tl }
        \tl_gset:ce { g__mx_enun_#1_ \l__mx_clave_tl _tl } { \tl_tail:N \l__mx_parte_tl }
      }
  }
\newbox\mx@cajaPrac
\newlength\mx@altoPrac
\NewDocumentEnvironment{Practica}{+b}
  {
    \exp_args:Ne \mx@guardarPracticas { \mx@id } {#1}
    \begingroup
      \let\label\@gobble \let\mx@posicion\relax \let\mx@marca\@gobbletwo
      \let\mx@marcaCont\@gobble \let\pdfbookmark\@gobbletwo \let\mx@pie\@gobbletwo
      \let\mx@pieEn\@gobbletwo \let\Needspace\@gobble \let\clearpage\relax
      \let\ClassWarning\@gobbletwo \let\mx@etiqueta\@gobble
      \setbox\mx@cajaPrac\vbox{\hsize\linewidth\linewidth\textwidth
        \noindent\chip[gris]{Práctica}\par\vspace{3pt}
        {\lineskiplimit=1.5pt \lineskip=3pt #1\par}}%
      \global\mx@altoPrac=\dimexpr\ht\mx@cajaPrac+\dp\mx@cajaPrac+4pt\relax
    \endgroup
    % Si la Práctica entera cabe en una página, \Needspace evita que se parta
    % dejando una cola huérfana de 3–5 líneas al principio de la página siguiente.
    \par\addvspace{10pt}%
    \ifdim\mx@altoPrac<\textheight
      \Needspace{\mx@altoPrac}%
    \else
      \Needspace{85mm}%
    \fi
    \noindent\mx@etiqueta{prac:\mx@id}\chip[gris]{Práctica}\par\nopagebreak\vspace{3pt}
    {\lineskiplimit=1.5pt \lineskip=3pt #1\par}
    % el pie se imprime al salir la página: el id va ya expandido
    \use:e { \exp_not:N \mx@pie { finprac:\mx@id } { \exp_not:N \mx@pieRespuestas { \mx@id } } }
  }{}
\ExplSyntaxOff
\newcommand\mx@pieRespuestas[1]{%
  \mx@pieParte{\mx@siEtiqueta{pist:#1-a}{\mx@enlace{pist:#1-a}{Pistas: p.~}}{}}%
  \mx@pieParte{\mx@siEtiqueta{resp:#1-a}{\mx@enlace{resp:#1-a}{Respuestas: p.~}}{}}}

% ---------------------------------------------------------------------
% 10. Herramienta · API §6.5
% ---------------------------------------------------------------------
\let\Herramienta\@undefined
\newif\ifmx@trasPlanDia
\newif\ifmx@equilibrarHerr
\newbox\mx@cajaHerr
\newlength\mx@altoHerr
\newlength\mx@restoPag
\def\mx@hcod{}\def\mx@hnombre{}\def\mx@hprimero{}
% ¿Herramienta de una página seguida de su Problema en recto? Se decide con
% los folios de la pasada anterior: el Problema empezó en recto y entre el
% final de la Herramienta y él no hubo más que, a lo sumo, un blanco.
\newif\ifmx@herrFrente
\newcommand\mx@herrFrenteProblema{\global\mx@herrFrentefalse
  \ifdim\mx@altoHerr<\textheight
    \mx@siEtiqueta{prob:\mx@hprimero}{\mx@siEtiqueta{finherr:\mx@hcod}{%
      \ifodd\getpagerefnumber{prob:\mx@hprimero}\relax
        \ifnum\numexpr\getpagerefnumber{prob:\mx@hprimero}-\getpagerefnumber{finherr:\mx@hcod}\relax<\thr@@
          \global\mx@herrFrentetrue
        \fi
      \fi}{}}{}%
  \fi}
\newcommand\IniciarHerramienta[4]{% código, nombre, primer oficial, carpeta
  \mx@vaciarFigura
  \ifx\est@tipo\est@t@portadilla\clearpage\gdef\est@tipo{semana}\fi
  \gdef\mx@hcod{#1}\gdef\mx@hnombre{#2}\gdef\mx@hprimero{#3}\gdef\mx@dir{#4}\gdef\mx@id{#1}}
% Medición sin efectos secundarios + paridad inteligente (cambio 16):
%  · en verso tras una pieza: solo fluye si cabe entera (evita saltar a
%    recto y provocar un verso en blanco antes del Problema);
%  · en recto tras una pieza: si cabe en una página, pasa al verso frente
%    al Problema;
%  · si abre en recto (o bajo PlanDia en recto) y desbordaría por < 30 %
%    de página, pasa «Cuándo sirve» al verso para evitar colas de 2–6 líneas.
\NewDocumentEnvironment{Herramienta}{+b}{%
  \par\penalty\z@
  \global\mx@equilibrarHerrfalse
  \begingroup
    \let\label\@gobble \let\mx@posicion\relax \let\mx@marca\@gobbletwo
    \let\mx@marcaCont\@gobble \let\pdfbookmark\@gobbletwo \let\mx@pie\@gobbletwo
    \let\mx@pieEn\@gobbletwo \let\Needspace\@gobble \let\clearpage\relax
    \let\ClassWarning\@gobbletwo
    \setbox\mx@cajaHerr\vbox{\hsize\linewidth\linewidth\textwidth
      \noindent\chip[contorno]{Herramienta}\hspace{2.4mm}%
      {\sffamily\bfseries\fontsize{14}{16}\selectfont\mx@hnombre}\hspace{2.4mm}\filete{.6pt}\par\vspace{2pt}%
      #1\par}%
    \global\mx@altoHerr=\dimexpr\ht\mx@cajaHerr+\dp\mx@cajaHerr\relax
    \gdef\mx@figlat{}\gdef\mx@figlatpie{}%
  \endgroup
  \ifdim\pagegoal=\maxdimen
    \mx@restoPag=\textheight
  \else
    \mx@restoPag=\dimexpr\pagegoal-\pagetotal\relax
  \fi
  \ifmx@trasPlanDia
    \global\mx@trasPlanDiafalse
    \ifodd\value{page}%
      \ifdim\mx@altoHerr>\mx@restoPag
        \ifdim\dimexpr\mx@altoHerr-\mx@restoPag\relax<.26\textheight
          \global\mx@equilibrarHerrtrue
        \fi
      \fi
    \fi
    \par\addvspace{6pt}\Needspace{45mm}%
    \ifnum\est@semana>4 \global\mx@resultadoFluyetrue\fi
  \else
    \ifodd\value{page}%
      \ifdim\pagegoal=\maxdimen
        % ya en cabeza de recto vacío
        \ifdim\mx@altoHerr>\textheight
          \ifdim\mx@altoHerr<1.30\textheight \global\mx@equilibrarHerrtrue \fi
        \fi
      \else
        % en recto con contenido previo: si cabe en 1 pág., ir al verso frente al Problema
        \ifdim\mx@altoHerr<\textheight
          \clearpage
        \else\ifdim\mx@restoPag<106mm \clearpage \else \par\addvspace{14pt}\fi\fi
      \fi
    \else
      % en verso: solo fluir si cabe entera; si no, abrir limpia en recto,
      % salvo que quepa en una página y su Problema la siga en recto: entonces
      % va al verso siguiente, enfrentada al Problema (el blanco de paridad
      % queda delante, en el recto, y el número de páginas no cambia)
      \ifdim\pagegoal=\maxdimen\else
        \ifdim\mx@altoHerr>\dimexpr\mx@restoPag-14pt\relax
          \clearpage
          \mx@herrFrenteProblema
          \ifmx@herrFrente\mx@paginaBlanca[herramienta-frente-al-problema]\fi
          \ifdim\mx@altoHerr>\textheight
            \ifdim\mx@altoHerr<1.30\textheight \global\mx@equilibrarHerrtrue \fi
          \fi
        \else
          \par\addvspace{14pt}%
        \fi
      \fi
    \fi
  \fi
  \pdfbookmark[2]{Herramienta · \mx@hnombre}{herr.\mx@hcod}%
  \noindent\mx@inicioPieza[herr:\mx@hcod]{\textbf{Herramienta}\hspace{1.6mm}\mx@hnombre
    \hspace{1.4mm}·\hspace{1.4mm}continuación}%
  \chip[contorno]{Herramienta}\hspace{2.4mm}%
  {\sffamily\bfseries\fontsize{14}{16}\selectfont\mx@hnombre}\hspace{2.4mm}\filete{.6pt}\par
  \nopagebreak\vspace{2pt}%
  #1\par\mx@vaciarFigura
  \global\mx@equilibrarHerrfalse\global\mx@resultadoFluyefalse
  % pie en la última página de la herramienta (cambio 16: nunca se mezcla con la Práctica anterior)
  \edef\mx@tmp{\noexpand\mx@pie{finherr:\mx@hcod}%
    {\noexpand\mx@pieParte{\noexpand\mx@primeraAplicacion{\mx@hprimero}}}}\mx@tmp}{}
\newcommand\mx@primeraAplicacion[1]{\ifcsdef{mx@p@#1@num}%
  {\textbf{Primera aplicación:} Problema \csuse{mx@p@#1@num}\pmedio\csuse{mx@p@#1@cita}%
   \mx@siEtiqueta{prob:#1}{, \mx@enlace{prob:#1}{p.~}}{ (día~\csuse{mx@p@#1@dia})}.}{}}
\newcommand\mx@resultadoNormal[1]{\mx@conFigura{\begin{BandaFormula}\Entrada{Resultado.}#1\end{BandaFormula}}}
\newif\ifmx@resultadoFluye
\NewDocumentEnvironment{Resultado}{+b}{%
  \ifmx@resultadoFluye\global\mx@resultadoFluyefalse\mx@resultadoQueFluye{#1}%
  \else\mx@resultadoNormal{#1}\fi}{}
% (semana >= 5) El Resultado de la primera Herramienta del día, la que sigue
% al Plan del día, se parte entre páginas si no cabe entero bajo el plan
% (sin partirlo, pasaría entero, con su Herramienta, a la página siguiente y dejaría
% media página en blanco). La banda se compone partible, con el ancho de las
% 8 columnas, y la figura lateral con su pie se cuelga en las 4 columnas de
% la derecha, junto al comienzo de la banda. Solo si la figura cabe con
% holgura en la página y a la siguiente pasan al menos 20 mm de la banda; si
% no, o si la figura es más ancha que sus 4 columnas, el Resultado no se parte.
\newtcolorbox{mx@BandaFormulaPartible}{est/base, breakable, colback=tinteAzul, frame hidden,
  width=\colCuenta, left=3mm, right=3mm, top=1.9mm, bottom=1.9mm, pad at break=1.9mm,
  before skip=0pt, after skip=3pt,
  before upper={\abovedisplayskip=2pt\belowdisplayskip=2pt\abovedisplayshortskip=1pt\belowdisplayshortskip=2pt}}
\AtBeginEnvironment{mx@BandaFormulaPartible}{\lineskiplimit=1.5pt \lineskip=3pt}
\newbox\mx@cajaRes
\newcommand\mx@resultadoQueFluye[1]{\par
  \ifdim\pagegoal=\maxdimen\dimen@\textheight
  \else\dimen@\dimexpr\pagegoal-\pagetotal-\pagedepth\relax\fi
  % la composición de siempre, medida sin efectos (la figura se repone)
  \let\mx@figlatG\mx@figlat \let\mx@figlatpieG\mx@figlatpie
  \setbox\mx@cajaRes\vbox{\hsize\linewidth\let\ClassWarning\@gobbletwo\let\ClassInfo\@gobbletwo
    \mx@resultadoNormal{#1}}%
  \global\let\mx@figlat\mx@figlatG \global\let\mx@figlatpie\mx@figlatpieG
  % la figura y su pie, en una columna de alto 0 (cuelgan bajo su renglón)
  \setbox\mx@cajaFig\hbox{}\dimen@ii\z@
  \ifx\mx@figlat\@empty\else
    \setbox\mx@cajaFigNat\hbox{\input{\mx@dir/figuras/\mx@figlat}}%
    \ifdim\wd\mx@cajaFigNat>\dimexpr\colNotas+.5pt\relax\dimen@ii\textheight\else
      \setbox\mx@cajaFig\hbox{\begin{minipage}[t]{\colNotas}\vspace{1mm}%
        \hbox to\hsize{\hss\box\mx@cajaFigNat}\end{minipage}}%
      \setbox\mx@cajaPieA\hbox{}%
      \ifx\mx@figlatpie\@empty\else
        \setbox\mx@cajaPieA\hbox{\begin{minipage}[t]{\colNotas}\vspace{0pt}\PieFigura{\mx@figlatpie}\end{minipage}}%
      \fi
      \setbox\mx@cajaFig\hbox{\vtop{\box\mx@cajaFig\ifdim\wd\mx@cajaPieA>\z@\box\mx@cajaPieA\fi}}%
      \dimen@ii\dimexpr\ht\mx@cajaFig+\dp\mx@cajaFig\relax
    \fi
  \fi
  \@tempswafalse
  \ifdim\dimexpr\ht\mx@cajaRes+\dp\mx@cajaRes\relax>\dimen@
    \ifdim\dimexpr\dimen@ii+15mm\relax<\dimen@
      \ifdim\dimexpr\ht\mx@cajaRes+\dp\mx@cajaRes-\dimen@\relax>20mm
        \@tempswatrue
      \fi
    \fi
  \fi
  \if@tempswa
    \ClassInfo{mextlibro}{Resultado partido tras el Plan del día: alto
      \the\dimexpr\ht\mx@cajaRes+\dp\mx@cajaRes\relax, espacio \the\dimen@}%
    \dp\mx@cajaFig\z@
    \noindent\hbox to\linewidth{\hfill\box\mx@cajaFig}\par\nopagebreak\nointerlineskip
    \begin{mx@BandaFormulaPartible}\Entrada{Resultado.}#1\end{mx@BandaFormulaPartible}%
    \gdef\mx@figlat{}\gdef\mx@figlatpie{}%
  \else
    \mx@resultadoNormal{#1}%
  \fi}
% «Demostración.» va en línea al principio del primer renglón de su Cuenta (diseño base)
\NewDocumentEnvironment{Demostracion}{}{\par\addvspace{3pt}\Needspace{18mm}%
  \gdef\mx@prefijo{\textbf{Demostración.}\hspace{.4em}}%
  \@ifnextchar\begin{}{\noindent\mx@prefijo\global\let\mx@prefijo\@empty}}
 {\par\global\let\mx@prefijo\@empty}
\newenvironment{CuandoSirve}{%
  \ifmx@equilibrarHerr
    \global\mx@equilibrarHerrfalse
    % La demostración puede haber empezado ya en la página de continuación.
    \ifodd\c@page\clearpage\fi
  \fi
  \par\addvspace{3pt}\Needspace{24mm}%
  \noindent\Entrada{Cuándo sirve en el examen.}\par\nopagebreak
  \begin{Lista}}{\end{Lista}}
% «Cuándo no sirve». Desde la semana 7 se mide el bloque completo: si no cabe en lo que
% queda de página y lo que pasaría a la siguiente es menos del 30 % del bloque (una cola de
% uno o dos renglones), el bloque entero pasa a la página siguiente. Las semanas 1–6 se
% componen con \Needspace{18mm}, sin medir el bloque.
\newbox\mx@cajaCNS
\NewDocumentEnvironment{CuandoNoSirve}{+b}{\par\addvspace{2.4pt}%
  \ifnum\est@semana>6
    \setbox\mx@cajaCNS\vbox{\hsize\linewidth\noindent\Entrada{Cuándo no sirve.}\ignorespaces #1\par}%
    \ifdim\pagegoal<\maxdimen
      \dimen@\dimexpr\pagegoal-\pagetotal\relax
      \dimen@ii\dimexpr\ht\mx@cajaCNS+\dp\mx@cajaCNS\relax
      \ifdim\dimen@ii>\dimen@
        \ifdim\dimexpr\dimen@ii-\dimen@\relax<.3\dimen@ii \Needspace{\dimen@ii}\fi
      \fi
    \fi
  \fi
  \Needspace{18mm}\noindent\Entrada{Cuándo no sirve.}\ignorespaces #1\par}{}

% ---------------------------------------------------------------------
% 11. Para profundizar · API §6.6. Páginas exclusivas con marco lavanda
%     a sangre en los 4 lados (\est@tipo = profundizar, de mextestilo.sty):
%     cada página (si ocupa 1 o 2) cierra los 4 bordes morados completos
%     y termina con \clearpage para que nunca comparta página con otro
%     contenido.
% ---------------------------------------------------------------------
\NewCommandCopy\mxD@ParaProfundizar\ParaProfundizar
\let\ParaProfundizar\@undefined
\NewDocumentEnvironment{ParaProfundizar}{m}{%
  \mx@vaciarFigura
  \clearpage\gdef\est@tipo{profundizar}%
  \pdfbookmark[2]{Para profundizar · #1}{prof.\mx@id}%
  \noindent\mx@inicioPieza[prof:\mx@id]{}\chip[lavanda]{Para profundizar}\par\vspace{2.2mm}
  \noindent{\sffamily\bfseries\fontsize{15}{18}\selectfont\color{tinta}#1}\par\vspace{1.6mm}
  \FileteH[lavandaOscuro]{.6pt}{1.6mm}{2.2mm}\def\mx@anchoCuenta{\colCuenta}}
 {\par\mx@vaciarFigura\label{finprof:\mx@id}\clearpage\gdef\est@tipo{semana}\mx@marcaCont{}}
\newcommand\Puente[1]{\noindent{\itshape #1}\par\vspace{1.6mm}}
\newcommand\Subtema[1]{\Needspace{34mm}\SubtituloLav{#1}}
\NewDocumentEnvironment{Formula}{+b}{\mx@conFigura{\begin{BandaFormula}[lavandaTinte]#1\end{BandaFormula}}}{}
\newcommand\NotaBreve[2]{\NotaHermana{#1}{#2}}

% ---------------------------------------------------------------------
% 12. Pistas y respuestas · API §6.7. Cada SolucionPractica se GUARDA al
%     leerse; al final de la semana \PistasYRespuestas imprime primero
%     todas las pistas (recto, papel crema) y después, al dorso, todas
%     las respuestas (papel blanco), como en el diseño base: la respuesta nunca está
%     en la página de su pista.
% ---------------------------------------------------------------------
\NewCommandCopy\mxD@Pista\Pista
\newcounter{mx@pista}
\ExplSyntaxOn
\cs_new:Npn \mx@tipoletra #1
  {
    \str_case:nnF {#1} { {gemela}{a} {variacion}{b} {transferencia}{c} }
      { \cs_if_exist_use:cF { mx@let@ \mx@id - #1 } {#1} } % combinada, inversa, intencion
  }
% Nombre de una entrada: el de las prácticas nuevas va por id y letra
\cs_new:Npn \mx@nombreEntrada #1 #2
  { \cs_if_exist_use:cF { mx@nom@#1@#2 } { \mx@nombreTipo {#2} } }
\cs_new:Npn \mx@nombreTipo #1
  {
    \str_case:nnF {#1}
      { {a}{Práctica~gemela} {b}{Práctica~con~variación} {c}{Práctica~de~transferencia} }
      {Mixto~del~día~7}
  }
\cs_new:Npn \mx@nivelEntrada #1 #2
  { \str_if_eq:nnTF {#2} {a} { \csuse{mx@p@#1@nivel} } { \csuse{mx@niv@#1@#2} } }
\cs_new_protected:Npn \mx@guardarIntercalado #1
  { \exp_args:Nee \mx@guardarEnunciado { \mx@id } { \arabic{mx@mixto} } {#1} }
\seq_new:N \g__mx_semanas_sol_seq
\cs_new_protected:Npn \mx@asegurarSemanaSol #1
  {
    \seq_if_exist:cF { g__mx_entradas_s#1_seq }
      { \seq_new:c { g__mx_entradas_s#1_seq } }
    \seq_if_in:NnF \g__mx_semanas_sol_seq {#1}
      { \seq_gput_right:Nn \g__mx_semanas_sol_seq {#1} }
  }
\cs_new_protected:Npn \mx@guardarSolucion #1 #2 #3 % id, letra, cuerpo
  {
    \tl_gset:cn { g__mx_sol_#1_#2_tl } {#3}
    \exp_args:Ne \mx@asegurarSemanaSol { \est@semana }
    \seq_gput_right:cn { g__mx_entradas_s \est@semana _seq } { {#1}{#2} }
  }
\NewDocumentEnvironment{SolucionPractica}{m +b}
  { \exp_args:Nee \mx@guardarSolucion { \mx@id } { \mx@tipoletra{#1} } {#2} }{}
\NewDocumentEnvironment{SolucionIntercalado}{m +b}
  { \exp_args:Nee \mx@guardarSolucion { \mx@id } {#1} {#2} }{}
\cs_new:Npn \mx@solucionGuardada #1 #2 { \tl_use:c { g__mx_sol_#1_#2_tl } }
\cs_new:Npn \mx@enunciadoGuardado #1 #2
  { \tl_if_exist:cT { g__mx_enun_#1_#2_tl } { \tl_use:c { g__mx_enun_#1_#2_tl } } }
\cs_new_protected:Npn \mx@guardarEnunciado #1 #2 #3 { \tl_gset:cn { g__mx_enun_#1_#2_tl } {#3} }
\cs_new_protected:Npn \mx@paraCadaEntradaDe #1 #2
  { \seq_if_exist:cT { g__mx_entradas_s#1_seq } { \seq_map_inline:cn { g__mx_entradas_s#1_seq } { #2 ##1 } } }
\cs_new:Npn \mx@hayEntradasDe #1 #2
  { \seq_if_exist:cT { g__mx_entradas_s#1_seq } { \seq_if_empty:cF { g__mx_entradas_s#1_seq } {#2} } }
\cs_new_protected:Npn \mx@vaciarEntradasDe #1
  { \seq_if_exist:cT { g__mx_entradas_s#1_seq } { \seq_gclear:c { g__mx_entradas_s#1_seq } } }
\cs_new_protected:Npn \mx@paraCadaSemanaSol #1
  { \seq_map_inline:Nn \g__mx_semanas_sol_seq { #1 {##1} } }
\cs_new:Npn \mx@haySemanasSol #1
  { \seq_if_empty:NF \g__mx_semanas_sol_seq {#1} }
\ExplSyntaxOff
\newcommand\mx@esDiaSiete[3]{\ifcsdef{mx@p@#1@num}{#3}{#2}}% id: ¿no es un oficial?
\newcommand\mx@numEntrada[2]{\mx@esDiaSiete{#1}{#2}{\csuse{mx@p@#1@num}\ #2}}
% Rótulo de una entrada: «55 a  Práctica gemela (p. 208)   Nivel 2 de 5».
% \mx@espacioEntrada: lo que debe caber con él en la página (rótulo, banda
% del enunciado y primera pista o primer renglón de la respuesta)
\newlength\mx@espacioEntrada \setlength\mx@espacioEntrada{24mm}
\newcommand\mx@EntradaRespuesta[5]{% número, título, remisión, nivel, inicio de pieza
  \par\addvspace{7.5pt}\Needspace{\mx@espacioEntrada}\FileteH[gris80]{.4pt}{0pt}{2.4mm}
  \noindent#5\makebox[14mm][l]{\sffamily\bfseries\fontsize{15}{15}\selectfont\color{tinta}#1}%
  {\sffamily\bfseries\fontsize{10.5}{12}\selectfont #2}%
  \if\relax\detokenize{#3}\relax\else\hspace{1.6mm}{\fDatos\color{gris60}#3}\fi
  \edef\mx@nv{#4}\ifx\mx@nv\@empty\else\hfill{\fDatos\color{gris60}Nivel \mx@nv\ de 5}\hspace{1.4mm}\nivelmarcasgris[1.8mm]{\mx@nv}\fi
  \par\nopagebreak\vspace{2.2mm}}
% Enunciado reimpreso en banda gris de 9 pt (libro de soluciones del Chart)
\newcommand\mx@bandaEnunciado[2]{%
  \begin{BandaPractica}\def\mx@tamVoz{9}\let\casilla\cnum
    \ifcsdef{mx@dir@#1}{\letcs\mx@dir{mx@dir@#1}}{}%
    \def\Inciso##1{\par\noindent\hangindent=6mm\hangafter=1\makebox[6mm][l]{##1}\ignorespaces}%
    \mx@enunciadoGuardado{#1}{#2}\par\end{BandaPractica}}
\def\mx@grupoActual{}
\let\mx@inicioGrupo\@empty
\newcommand\mx@grupo[2]{% id, pistas|respuestas
  \def\mx@g{#1}\ifx\mx@g\mx@grupoActual\else\gdef\mx@grupoActual{#1}%
    \par\addvspace{8.5pt}\Needspace{\dimexpr\mx@espacioEntrada+9mm\relax}%
    \noindent\mx@inicioGrupo\global\let\mx@inicioGrupo\@empty{\fDatos
    \mx@esDiaSiete{#1}{\textbf{Semana \est@semana\ · Día 7 · Mixto cronometrado}}%
      {\textbf{\ifstrequal{#2}{respuestas}{Respuestas · }{}Semana \csuse{mx@p@#1@semana}
        · Día \csuse{mx@p@#1@diad} · Problema \csuse{mx@p@#1@num} · \csuse{mx@p@#1@cita}}}%
    \ifstrequal{#2}{pistas}{\mx@esDiaSiete{#1}{}{\mx@siEtiqueta{prac:#1}%
        { (prácticas de la \mx@enlace{prac:#1}{p.~})}{}}}%
      {\mx@siEtiqueta{pist:#1-\mx@primeraLetra{#1}}{ {\color{gris60}(pistas en la
        \mx@enlace{pist:#1-\mx@primeraLetra{#1}}{p.~})}}{}}}\par\nopagebreak\fi}
\newcommand\mx@primeraLetra[1]{\mx@esDiaSiete{#1}{1}{a}}
% Rótulo de continuación de una entrada de pistas o respuestas
\newcommand\mx@contEntrada[2]{\textbf{\mx@numEntrada{#1}{#2}}\hspace{1.6mm}\mx@nombreEntrada{#1}{#2}%
  \hspace{1.4mm}·\hspace{1.4mm}continuación}
% La banda del enunciado se compone antes y se mide: rótulo, banda y
% primera pista (o primer renglón de la respuesta) no se separan
\newbox\mx@cajaBanda
\newcommand\mx@medirBanda[2]{%
  \setbox\mx@cajaBanda\vbox{\hsize\linewidth\mx@bandaEnunciado{#1}{#2}}%
  \setlength\mx@espacioEntrada{\dimexpr\ht\mx@cajaBanda+\dp\mx@cajaBanda+22mm\relax}%
  % (semana >= 4) también caben «Respuesta.», «Solución.» y el primer renglón
  \ifnum\est@semana>3 \addtolength\mx@espacioEntrada{10mm}\fi}
% (semana >= 5) El comienzo de la respuesta que no admite corte («Respuesta.»,
% «Solución.» y los primeros renglones de la Cuenta unidos a ellos, p. ej. un
% determinante con su \Sig) se compone aparte y se mide hasta su primer corte
% posible (\vsplit a 0 pt): si es más alto que el renglón previsto, el rótulo
% y la banda reservan su altura real y no quedan solos al pie de la página
\newbox\mx@cajaComienzo
\newdimen\mx@altoComienzo
\newcommand\mx@medirComienzo[2]{% id, letra
  \begingroup
    \let\label\@gobble \let\mx@posicion\relax \let\mx@marca\@gobbletwo
    \let\mx@marcaCont\@gobble \let\pdfbookmark\@gobbletwo \let\mx@pie\@gobbletwo
    \let\mx@pieEn\@gobbletwo \let\Needspace\@gobble \let\clearpage\relax
    \let\ClassWarning\@gobbletwo \let\ClassInfo\@gobbletwo \let\mx@etiqueta\@gobble
    \mx@enrespuestastrue\let\Pista\@gobble
    \setlength\anchoMarca{\anchoFlecha}\let\est@marcaactual\flecha
    \def\est@celdaI{\bandera\fontsize{10}{12.5}\selectfont\color{tinta}}%
    \setbox\mx@cajaComienzo\vbox{\hsize\linewidth\mx@solucionGuardada{#1}{#2}\par}%
    \vbadness\@M \vfuzz\maxdimen \splittopskip\z@ \splitmaxdepth\maxdimen
    \setbox\mx@cajaComienzo\vsplit\mx@cajaComienzo to\z@
    \setbox\mx@cajaComienzo\vbox{\unvbox\mx@cajaComienzo}%
    \global\mx@altoComienzo\dimexpr\ht\mx@cajaComienzo+\dp\mx@cajaComienzo\relax
  \endgroup
  % rótulo y filete (unos 11 mm), banda y ese comienzo
  \dimen@\dimexpr\ht\mx@cajaBanda+\dp\mx@cajaBanda+\mx@altoComienzo+13mm\relax
  \ifdim\dimen@>\mx@espacioEntrada\setlength\mx@espacioEntrada{\dimen@}\fi}
\newcommand\mx@imprimirPista[2]{% id, letra
  \setcounter{mx@pista}{0}\gdef\mx@listaPistas{}%
  \setbox\z@\vbox{\hsize\linewidth
    \def\Pista##1{\stepcounter{mx@pista}%
      \edef\mx@tmp{\noexpand\mxD@Pista{\arabic{mx@pista}.}}%
      \expandafter\g@addto@macro\expandafter\mx@listaPistas\expandafter{\mx@tmp{##1}}}%
    \mx@solucionGuardada{#1}{#2}}%
  \mx@medirBanda{#1}{#2}%
  \mx@grupo{#1}{pistas}%
  \mx@EntradaRespuesta{\mx@numEntrada{#1}{#2}}{\mx@nombreEntrada{#1}{#2}}%
    {\mx@esDiaSiete{#1}{}{\mx@siEtiqueta{prac:#1}{(\mx@enlace{prac:#1}{p.~}%
      \ifstrequal{#2}{c}{\mx@siDatoDe{#1}{diac}{; calentamiento del día \csuse{mx@diac@#1}}}{})}{}}}%
    {\mx@nivelEntrada{#1}{#2}}{\mx@inicioPieza[pist:#1-#2]{\mx@contEntrada{#1}{#2}}}%
  \unvbox\mx@cajaBanda
  \mx@listaPistas}
\newcommand\mx@siDatoDe[3]{\ifcsdef{mx@#2@#1}{\ifcsempty{mx@#2@#1}{}{#3}}{}}
\newcommand\mx@imprimirRespuesta[2]{% id, letra
  \mx@medirBanda{#1}{#2}%
  \ifnum\est@semana>4 \mx@medirComienzo{#1}{#2}\fi
  \mx@grupo{#1}{respuestas}%
  \mx@EntradaRespuesta{\mx@numEntrada{#1}{#2}}{\mx@nombreEntrada{#1}{#2}}%
    {(\mx@esDiaSiete{#1}{}{\mx@siEtiqueta{prac:#1}{\mx@enlace{prac:#1}{p.~}; }{}}%
      \mx@siEtiqueta{pist:#1-#2}{pistas, \mx@enlace{pist:#1-#2}{p.~}}{})}%
    {\mx@nivelEntrada{#1}{#2}}%
    {\mx@inicioPieza[resp:#1-#2]{\mx@contEntrada{#1}{#2}}}%
  \unvbox\mx@cajaBanda
  \begingroup\mx@enrespuestastrue\let\Pista\@gobble
    \setlength\anchoMarca{\anchoFlecha}\let\est@marcaactual\flecha
    \def\est@celdaI{\bandera\fontsize{10}{12.5}\selectfont\color{tinta}}%
    \mx@solucionGuardada{#1}{#2}\par
  \endgroup}
% Dónde empiezan las respuestas, según la paridad (pasada anterior): «al
% dorso de la última página de pistas» solo si lo están de verdad
\newcommand\mx@dondeRespuestas[1]{%
  \mx@siEtiqueta{respuestas:#1}{\mx@siEtiqueta{finpistas:#1}{%
      \ifnum\getpagerefnumber{respuestas:#1}=\numexpr\getpagerefnumber{finpistas:#1}+1\relax
        \ifodd\getpagerefnumber{finpistas:#1}\relax\def\mx@tmp{1}\else\def\mx@tmp{0}\fi
      \else\def\mx@tmp{0}\fi}{\def\mx@tmp{0}}%
    \ifnum\mx@tmp=1 Las respuestas están al dorso de la última página de pistas
      (\mx@enlace{respuestas:#1}{p.~}).%
    \else Las respuestas empiezan en la \mx@enlace{respuestas:#1}{p.~}.\fi}%
   {Las respuestas van después de las pistas.}}
\newcommand\mx@pieRespuestasSemana[1]{\mx@siEtiqueta{respuestas:#1}%
  {\mx@enlace{respuestas:#1}{Respuestas: p.~}\hspace{1.2mm}\remite}{}}
\newif\ifmx@enSolLibro
\newcommand\PistasYRespuestas{\mx@vaciarFigura\mx@enSolLibrofalse
  \edef\mx@sact{\est@semana}\expandafter\PistasYRespuestasSemana\expandafter{\mx@sact}}
\newcommand\PistasYRespuestasSemana[1]{\mx@vaciarFigura
  \mx@hayEntradasDe{#1}{\mx@PistasYRespuestasDe{#1}}}
\newcommand\mx@PistasYRespuestasDe[1]{%
  \mx@recto[pistas]% despacha la página previa y su dorso de paridad ANTES de cambiar de semana
  \gdef\est@semana{#1}%
  \ifcsdef{mx@semtit@#1}{\edef\mx@st{\csuse{mx@semtit@#1}}\global\let\est@semanatit\mx@st}{}%
  \gdef\est@tipo{pistas}\gdef\mx@grupoActual{}%
  \ifmx@enSolLibro
    \pdfbookmark[1]{Semana #1 · Pistas}{pyr.#1}%
  \else
    \pdfbookmark[0]{Pistas y respuestas · Semana #1}{pyr.#1}%
  \fi
  \noindent\mx@inicioPieza[pistas:#1]{}%
  {\sffamily\bfseries\fontsize{20}{24}\selectfont\color{tinta}Pistas y respuestas}%
  \hspace{3mm}{\color{gris60}\fontsize{12}{12}\selectfont\faIcon{magnifying-glass}}%
  \ifmx@enSolLibro\hfill{\fDatos\bfseries\color{azul}Semana #1}\fi\par
  \ifmx@enSolLibro\ifcsdef{mx@semtit@#1}{\vspace{.6mm}\noindent{\sffamily\fontsize{10}{12}\selectfont\color{gris60}\csuse{mx@semtit@#1}}\par}{}\fi
  \vspace{2.2mm}%
  \noindent{\fDatos\color{gris60}Leer una sola pista y volver a intentar el ejercicio; pasar a la
    siguiente solo si es necesario. \mx@dondeRespuestas{#1}}\par
  \setlength\sepFila{3pt}%
  \mx@paraCadaEntradaDe{#1}\mx@imprimirPista
  \par\edef\mx@tmp{\noexpand\mx@pie{finpistas:#1}%
    {\noexpand\mx@pieParte{\noexpand\mx@pieRespuestasSemana{#1}}}}\mx@tmp
  \clearpage\gdef\est@tipo{respuestas}\gdef\mx@grupoActual{}%
  \ifmx@enSolLibro
    \pdfbookmark[1]{Semana #1 · Respuestas}{resp.#1}%
  \else
    \pdfbookmark[1]{Respuestas · Semana #1}{resp.#1}%
  \fi
  \gdef\mx@inicioGrupo{\mx@inicioPieza[respuestas:#1]{}}%
  \mx@paraCadaEntradaDe{#1}\mx@imprimirRespuesta
  \par\nopagebreak\label{finresp:#1}\clearpage\mx@vaciarEntradasDe{#1}}
% Portadilla y ensamblado del Solucionario al final de todas las semanas (--libro)
\newcommand\mx@filaIndiceSol[1]{%
  \par\vspace{1.8mm}\noindent
  \makebox[17.5mm][l]{\sffamily\bfseries\fontsize{9}{11}\selectfont\color{azul}Semana #1}%
  {\fDatos\color{tinta}\ifcsdef{mx@semtit@#1}{\csuse{mx@semtit@#1}}{}}%
  \hspace{1.4mm}\est@guia\hspace{1.4mm}%
  {\fDatos\color{gris60}Pistas~}{\fTab\fontsize{8.5}{10.5}\selectfont\PaginasDe{pistas:#1,finpistas:#1}}%
  \hspace{1.6mm}{\color{gris35}·}\hspace{1.6mm}%
  {\fDatos\color{gris60}Respuestas~}{\fTab\fontsize{8.5}{10.5}\selectfont\PaginasDe{respuestas:#1,finresp:#1}}\par
  \FileteH[gris15]{.4pt}{1.6mm}{0pt}}
\newcommand\SolucionarioLibro{\mx@vaciarFigura\mx@haySemanasSol{%
  \mx@enSolLibrotrue
  \mx@recto[portadilla-solucionario]\gdef\est@tipo{blanco}\mx@marcaCont{}%
  \pdfbookmark[0]{Solucionario · Pistas y respuestas}{solucionario}%
  \noindent\mx@posicion\mx@etiqueta{solucionario}%
  \begin{tikzpicture}[remember picture, overlay, x=1mm, y=1mm, shift={(current page.north west)}]
    \fill[gris80] (0,0) rectangle (177.8,-64);
    \node[anchor=base east, inner sep=0pt, text=white!25!gris80, font=\fontsize{58}{58}\selectfont]
      at (153.8,-50) {\faIcon{magnifying-glass}};
    \node[anchor=base west, inner sep=0pt, text=white!75!gris80, font=\fEspaciado\fontsize{9}{10}\selectfont]
      at (20,-21) {SOLUCIONARIO};
    \node[anchor=base west, inner sep=0pt, text=white, align=left,
      font=\sffamily\bfseries\fontsize{25}{29}\selectfont] at (20,-34.5) {Pistas y respuestas};
    \node[anchor=base west, inner sep=0pt, text=white!85!gris80, text width=112mm, align=left,
      font=\rmfamily\itshape\fontsize{10.5}{13}\selectfont] at (20,-48.5)
      {Prácticas y mixtos de repaso, agrupados por semana: primero las pistas en papel crema y después las respuestas en papel blanco.};
    \fill[azul] (0,-64) rectangle (177.8,-66.5);
  \end{tikzpicture}%
  \par\vspace*{54mm}%
  \Subtitulo{Cómo consultar el solucionario}%
  \begin{Lista}
    \item \textbf{Pistas (papel crema):} leer únicamente la primera pista, cerrar el solucionario y volver a intentar el ejercicio en el cuaderno antes de leer la siguiente.
    \item \textbf{Respuestas (papel blanco):} solución completa paso a paso con columna de justificaciones ($\leftarrow$) y diagnósticos «Si se obtuvo…» para localizar errores frecuentes.
  \end{Lista}\par\vspace{4mm}%
  \Subtitulo{Índice del solucionario}%
  \FileteH[azul]{.6pt}{1mm}{1mm}%
  \mx@paraCadaSemanaSol\mx@filaIndiceSol
  \clearpage\mx@paginaBlanca[dorso-portadilla-solucionario]%
  \mx@paraCadaSemanaSol\PistasYRespuestasSemana
  \FinSemana\mx@enSolLibrofalse}}

% ---------------------------------------------------------------------
% 13. Piezas del problema que genera build.py (cara A y cabecera de B)
% ---------------------------------------------------------------------
\newcommand\mx@numgrande[1]{{\sffamily\bfseries\fontsize{19}{20}\selectfont\color{azul}#1}}
% \mx@Cabecera{chip}{número}{cita}{tras la cita}{nivel}{inicio de pieza}
\newcommand\mx@Cabecera[6]{%
  \par\noindent#6\if\relax\detokenize{#1}\relax\else\chip{#1}\hspace{2.4mm}\fi
  \mx@siEtiqueta{dia:\mx@D{dia}}{\hyperref[dia:\mx@D{dia}]{\mx@numgrande{#2}}}{\mx@numgrande{#2}}\hspace{2.6mm}%
  {\sffamily\bfseries\fontsize{13}{15}\selectfont\color{tinta}#3}%
  \if\relax\detokenize{#4}\relax\else\hspace{2mm}{\fDatos #4}\fi\hfill
  {\fDatos\color{gris60}Nivel #5 de 5}\hspace{1.6mm}\nivelmarcas{#5}\par
  \FileteH{.8pt}{1.3mm}{1.6mm}}
\newcommand\IniciarProblema[2]{% id, carpeta (los demás datos, con \Dato)
  \mx@vaciarFigura\global\mx@trasPlanDiafalse
  \gdef\mx@id{#1}\gdef\mx@dir{#2}\gdef\mx@enunciado{}%
  \csgdef{mx@dir@#1}{#2}%
  \csxdef{mx@niv@#1@b}{\mx@D{nivelb}}\csxdef{mx@niv@#1@c}{\mx@D{nivelc}}%
  \csxdef{mx@diac@#1}{\mx@D{diac}}%
  \csxdef{mx@etq@#1}{\mx@D{etiquetas}}\csxdef{mx@techo@#1}{\mx@D{techo}}%
  \global\mx@enCaraAtrue\gdef\mx@archivoCaraA{}%
  \par\setbox\mx@caraA\vbox\bgroup\hsize\textwidth\linewidth\textwidth
  \mx@cabeceraProblema{#1}}
% Archivo de la cara A (el primero que se lee tras \IniciarProblema), por
% si hay que volver a componerla fuera de la caja
\newif\ifmx@enCaraA
\def\mx@archivoCaraA{}
\AddToHook{file/before}{\ifmx@enCaraA\ifx\mx@archivoCaraA\@empty
  \xdef\mx@archivoCaraA{\ifx\CurrentFilePathUsed\@empty\else\CurrentFilePathUsed/\fi\CurrentFileUsed}\fi\fi}
\newcommand\mx@cabeceraProblema[1]{%
  \pdfbookmark[2]{\mx@D{num} · \mx@D{cita} · Problema}{prob.#1}%
  \mx@Cabecera{Problema}{\mx@D{num}}{\mx@D{cita}}{}{\mx@D{nivel}}%
    {\mx@inicioPieza[prob:#1]{\textbf{\mx@D{num}}\hspace{1.6mm}\mx@D{cita}\hspace{1.4mm}·\hspace{1.4mm}continuación}}%
  \FichaTecnica{\mx@D{ficha}}{\mx@D{ficharef}}}
% Recuadro del enunciado que se parte entre páginas: solo cuando la cara A
% no cabe en una página (el recuadro no partible del diseño base desbordaría el pie)
\newtcolorbox{mx@FileteDoblePartible}[1][3.5mm]{est/base, breakable, colback=white, opacityback=0,
  frame hidden, left=#1+1.1mm, right=#1+1.1mm, top=#1+.6mm, bottom=#1+.6mm,
  borderline={.4pt}{0pt}{azul}, borderline={.4pt}{.7mm+.4pt}{azul}}
% Ficha técnica (cambio 6): las dos líneas en bandera y con su interlínea
\renewcommand\FichaTecnica[2]{\par\noindent{\fDatos\color{tinta}\bandera #1\par}\vspace{.6mm}%
  \noindent{\fDatos\color{gris60}\bandera #2\par}}
\newcommand\mx@instruccion{%
  Resolver en el tiempo límite, \mx@D{techo}~min.
  \ifcsstring{mx@d@primero}{sí}{%
    \mx@siEtiqueta{finherr:\mx@D{herr}}{%
      \ifnum\getpagerefnumber{finherr:\mx@D{herr}}=\numexpr\getpagerefnumber{prob:\mx@id}-1\relax
        \ifodd\getpagerefnumber{prob:\mx@id}\relax La Herramienta de la página de enfrente\else
        La Herramienta (\mx@enlace{herr:\mx@D{herr}}{p.~})\fi
      \else La Herramienta (\mx@enlace{herr:\mx@D{herr}}{p.~})\fi}%
      {La Herramienta}
    puede consultarse, pero cuenta dentro del tiempo.}%
   {Sin consultar el libro: los demás problemas de un tema se intentan en frío.}
  Anotar la respuesta y el tiempo empleado antes de pasar la hoja.}
\newcommand\mx@rayas{\mx@rayasDe{\mx@D{etiquetas}}}
\newcommand\mx@rayasDe[1]{% etiquetas de las casillas: 1,2,3 o A,B
  \edef\mx@lista{#1}%
  \noindent{\sffamily\fontsize{9}{11}\selectfont\bandera
    \setbox\z@\hbox{\textbf{Respuesta}\hspace{4mm}}\hangindent\wd\z@\hangafter\@ne
    \unhcopy\z@\def\mx@sep{}%
    \@for\mx@c:=\mx@lista\do{\mx@sep\mbox{\cnum{\mx@c}\hspace{1.4mm}\raya[20mm]}%
      \def\mx@sep{\hspace{4mm}\allowbreak}}\par}}
% Cara A medida (modo libro formal, cambio 13): sin cuadrícula de
% Desarrollo; al pie de la página van el bloque compacto de registro
% (rayas de respuesta, tiempo, casillas) y «Solución al dorso».
\newcommand\FinCaraA{%
  \par\egroup\global\mx@enCaraAfalse
  \setbox\mx@cajaCola\vbox{\hsize\linewidth\noindent{\fDatos\bandera\mx@instruccion\par}\mx@rayas}%
  \mx@necesario=\dimexpr\ht\mx@caraA+\dp\mx@caraA+\ht\mx@cajaCola+\dp\mx@cajaCola+15.5mm\relax
  \ClassInfo{mextlibro}{Problema \mx@id: cara A \the\dimexpr\ht\mx@caraA+\dp\mx@caraA\relax,
    necesario \the\mx@necesario, caja \the\textheight}%
  \ifdim\mx@necesario>\textheight\relax
    \global\mx@dospaginastrue\mx@versoProblema
  \else\global\mx@dospaginasfalse\mx@rectoProblema\fi
  \gdef\est@tipo{semana}%
  \global\mx@enunciadoLargofalse
  \ifdim\dimexpr\ht\mx@caraA+\dp\mx@caraA\relax>\dimexpr\textheight-28mm\relax
    \global\mx@enunciadoLargotrue
    \ifx\mx@archivoCaraA\@empty\unvbox\mx@caraA\else
    % cara A más larga que una página: se compone otra vez, ahora en la
    % página, con el recuadro del enunciado partible (la caja se descarta)
    \setbox\mx@caraA\box\voidb@x
    \mx@cabeceraProblema{\mx@id}%
    \begingroup\RenewEnvironmentCopy{FileteDoble}{mx@FileteDoblePartible}%
      \input{\mx@archivoCaraA}\par\endgroup\fi
  \else\unvbox\mx@caraA\fi
  \ifmx@dospaginas
    \penalty\z@ % si el enunciado llenó el verso, la página sale aquí
    \ifodd\value{page}\else\clearpage\fi
  \fi
  \par\vspace{3mm}\noindent{\fDatos\bandera\mx@instruccion\par}%
  \par\vspace{2.5mm}\vfill
  \FileteH[gris15]{.4pt}{0pt}{2.4mm}%
  \mx@rayas
  \vspace{2.4mm}\noindent{\fDatos\color{gris60}\textbf{Tiempo empleado}\hspace{1.2mm}\raya[15mm]\hspace{1.2mm}min%
    \hspace{2.2mm}·\hspace{2.2mm}\textbf{Casillas correctas}\hspace{1.2mm}\raya[12mm]\hspace{1.2mm}de \mx@D{casillas}}%
  \hfill{\fDatos\mx@alDorso\hspace{1.2mm}\remite}\label{finprob:\mx@id}\par
  \clearpage}
\newcommand\mx@alDorso{\mx@siEtiqueta{sol:\mx@id}{%
    \ifnum\getpagerefnumber{sol:\mx@id}=\numexpr\getpagerefnumber{finprob:\mx@id}+1\relax
      \hyperref[sol:\mx@id]{\textcolor{azul}{Solución al dorso (p.~\getpagerefnumber{sol:\mx@id}).}}%
    \else\hyperref[sol:\mx@id]{\textcolor{azul}{Solución en la p.~\getpagerefnumber{sol:\mx@id}.}}\fi}%
  {\textcolor{azul}{Solución al dorso.}}}
\newcommand\IniciarSolucion{%
  \mx@verso\gdef\est@tipo{semana}%
  \pdfbookmark[2]{\mx@D{num} · Solución}{sol.\mx@id}%
  \mx@Cabecera{}{\mx@D{num}}{\mx@D{cita}}%
    {\mx@siEtiqueta{prob:\mx@id}{(\mx@enlace{prob:\mx@id}{p.~})}{}}{\mx@D{nivel}}%
    {\mx@inicioPieza[sol:\mx@id]{\textbf{\mx@D{num}}\hspace{1.6mm}\mx@D{cita}\hspace{1.4mm}·\hspace{1.4mm}continuación}}%
  \mx@reimpresion}
\newcommand\FinOficial{\par\mx@vaciarFigura}

% ---------------------------------------------------------------------
% 14. Semana y día (portadilla, cabecera y plan del día)
% ---------------------------------------------------------------------
\newcommand\FijarSemana[2]{\gdef\est@semana{#1}\gdef\est@semanatit{#2}\csgdef{mx@semtit@#1}{#2}}
\newcommand\IniciarSemana[2]{% número, título
  \mx@vaciarFigura
  \mx@recto[portadilla-semana]\FijarSemana{#1}{#2}\gdef\est@tipo{portadilla}%
  \pdfbookmark[0]{Semana #1 · #2}{semana.#1}%
  \stepcounter{mx@diak}\csxdef{mx@dia@\arabic{mx@diak}}{\def\noexpand\est@dia{0}}%
  \mx@marca{mxdia}{\arabic{mx@diak}}\mx@marcaCont{}%
  \noindent\mx@posicion\mx@etiqueta{semana:#1}}
% Portadilla del diseño base, con el título partido solo (ancho fijo)
\newcommand\PortadillaSemana[4]{% número, título, lema, tira «clave/días/nombre, …»
  \est@lados
  \begin{tikzpicture}[remember picture, overlay, x=1mm, y=1mm, shift={(current page.north west)}]
    \fill[azul] (0,0) rectangle (177.8,-64);
    \node[anchor=base east, inner sep=0pt, text=white, font=\fLigera\fontsize{110}{110}\selectfont]
      (num) at (\est@ext+1.5,-55) {#1};
    \node[anchor=base east, inner sep=0pt, text=white!75!azul, font=\fEspaciado\fontsize{9}{10}\selectfont]
      at (\est@ext,-23.5) {SEMANA};
    \node[anchor=base west, inner sep=0pt, text=white, align=left,
      font=\sffamily\bfseries\fontsize{24}{28}\selectfont] at (\est@int,-36) {#2};
    \node[anchor=base west, inner sep=0pt, text=white!85!azul, text width=100mm, align=left,
      font=\rmfamily\itshape\fontsize{11}{13}\selectfont] at (\est@int,-55) {#3};
    \def\est@x{0}%
    \foreach \clave/\dias/\nombre in {#4}{%
      \pgfmathsetmacro\est@w{\dias*177.8/7}%
      \fill[\clave] (\est@x,-64) rectangle ++(\est@w,-2.5);
      \pgfmathsetmacro\est@lx{max(\est@x,\est@int)}%
      \node[anchor=base west, inner sep=0pt, text=gris60, font=\sffamily\fontsize{8}{9}\selectfont]
        at (\est@lx,-71) {\nombre};
      \pgfmathsetmacro\est@nx{\est@x+\est@w}\global\let\est@x\est@nx}
  \end{tikzpicture}%
  \par\vspace*{51mm}}
% Problemas del día con interlínea de 13.5 pt: la casilla de un segundo
% renglón no toca los descendentes del anterior
\renewcommand\DiaSemana[6][]{%
  \rule{0pt}{5.6mm}\raisebox{-.4mm}{\fLigera\fontsize{15}{15}\selectfont\color{azul}#2}%
  & #3 & \baselineskip=13.5pt\relax #4 & #5 & #6\\[1.6mm]\hline}
% ---- Casillas □ (cambio 5) -------------------------------------------
% \cuadro del diseño base (3 mm) con el borde inferior exactamente en la línea base
\newcommand\mx@casilla{\raisebox{-.112mm}{\cuadro}}
% En «Reintentos» la casilla se apoya en la raya de su fila (.8 mm bajo la base)
\newcommand\mx@casillaRaya{\raisebox{-.84mm}{\cuadro}}
% (cambio 8) La pestaña de la semana no se dibuja en su portadilla cuando
% su ranura cae dentro de la banda azul de 64 mm (semanas 1 y 2)
\NewCommandCopy\mxD@pestana\est@pestana
\renewcommand\est@pestana[3]{\ifx\est@tipo\est@t@portadilla
    \ifnum#1<3 \else\mxD@pestana{#1}{#2}{#3}\fi
  \else\mxD@pestana{#1}{#2}{#3}\fi}
\renewcommand\Prob[2]{\mbox{\mx@casilla\hspace{1.4mm}\textbf{#1}\pmedio #2}\hspace{3mm}\allowbreak}
% Plan del día (cambio 12): cabecera centrada ópticamente entre las dos
% barras azules (sin aire fantasma arriba y con puntal simétrico de 4.3 mm
% sobre la base y 2.0 mm bajo ella). Las casillas □ van apoyadas en la
% línea base con .95 mm de aire arriba y abajo (cambio 5).
\renewenvironment{PlanDia}{\par\nointerlineskip\setcounter{est@tarea}{0}\noindent
  \fDatos\renewcommand\arraystretch{1}\setlength\tabcolsep{0pt}%
  \arrayrulecolor{gris15}\setlength\arrayrulewidth{.4pt}%
  \tabularx{\linewidth}{@{}p{5.2mm}p{4.4mm}>{\bandera\parfillskip=0pt\fontsize{8.5}{11}\selectfont}X@{\hspace{1.4mm}}>{\raggedleft\arraybackslash\fTab}p{11.6mm}@{\hspace{1.4mm}}>{\raggedleft\arraybackslash\fTab}p{5.6mm}@{}}
  \multicolumn{3}{@{}l}{\rule[-2.0mm]{0pt}{6.3mm}\makebox[5.2mm][l]{\fontsize{8}{10}\selectfont\color{gris60}N.º}\hspace{4.4mm}{\color{tinta}\cuadazul\hspace{1.6mm}\sffamily\bfseries\fontsize{10}{12}\selectfont Plan del día}} &
  {\fontsize{8}{10}\selectfont\color{gris60}Pág.} & {\fontsize{8}{10}\selectfont\color{gris60}Min}\\
  \noalign{{\color{azul}\hrule height .6pt}}}
 {\endtabularx\par}
\newcommand\mx@puntalTarea{\noalign{\global\setbox\@arstrutbox\hbox{%
  \vrule\@height\dimexpr3.176mm+.95mm\relax\@depth.95mm\@width\z@}}}
\newcommand\mx@puntalTabla{\noalign{\global\setbox\@arstrutbox\hbox{%
  \vrule\@height\arraystretch\ht\strutbox\@depth\arraystretch\dp\strutbox\@width\z@}}}
\renewcommand\Tarea[3]{% actividad, página, minutos
  \mx@puntalTarea\stepcounter{est@tarea}%
  {\sffamily\bfseries\color{azul}\arabic{est@tarea}} & \mx@casilla &
  #1\hspace{1mm}\est@guia\hspace{.4mm} & #2 & #3\\\hline\mx@puntalTabla}
% Cabecera del día del diseño base con el título en bandera y con su interlínea de
% 21 pt (cambio 6: un título de dos renglones no se estira)
\renewcommand\CabeceraDia[5]{% semana, día, título, color de tema, nombre del tema
  \par\noindent\begin{tabular}{@{}l@{\hspace{3.4mm}}l@{}}
    \raisebox{-.3mm}{\fLigera\fontsize{34}{34}\selectfont\color{azul}#2} &
    \begin{minipage}[b]{\dimexpr\linewidth-12mm\relax}
      {\fEspaciado\color{azul}SEMANA #1 · DÍA}\hfill\est@registro\par\vspace{.4mm}
      {\sffamily\bfseries\fontsize{18}{21}\selectfont\color{tinta}\bandera\hyphenpenalty=5000 #3\par}
      \vspace{1mm}{\fDatos\cuadtema{#4}\hspace{1.4mm}#5}\end{minipage}
  \end{tabular}\par}
% Cabecera y plan del día en una sola caja; cada día abre en página nueva
% (cambio 14) y habilita el flujo de su primera Herramienta debajo.
\newcommand\AbrirDia[6]{% semana, día, título, título de cornisa, color de tema, línea bajo el título
  \mx@vaciarFigura
  \ifx\est@tipo\est@t@portadilla\mx@recto[dorso-portadilla]\else\clearpage\fi\gdef\est@tipo{semana}%
  \stepcounter{mx@diak}%
  \csxdef{mx@dia@\arabic{mx@diak}}{\def\noexpand\est@dia{#2}\def\noexpand\est@diatit{\unexpanded{#4}}%
    \def\noexpand\est@tema{#5}}%
  \pdfbookmark[1]{Día #1.#2 · #3}{dia.#1.#2}%
  \noindent\begin{minipage}{\linewidth}\mx@posicion\mx@etiqueta{dia:#1.#2}%
  \hyphenpenalty5000\exhyphenpenalty\@M % los títulos casi nunca se parten con guion
  \CabeceraDia{#1}{#2}{#3}{#5}{#6}\LineaRegistro}
\newcommand\CerrarDia[1]{% aviso de día largo (vacío: ninguno)
  \if\relax\detokenize{#1}\relax\else\par\vspace{1.2mm}\noindent{\fDatos\color{gris60}#1\par}\fi
  \end{minipage}\par
  \global\mx@trasPlanDiatrue
  \mx@marca{mxdia}{\arabic{mx@diak}}\mx@marcaCont{}\par}
% Orientación editorial para días sin Herramienta que abren directamente
% con un problema largo en frío (cambio 16)
\newcommand\NotaDiaLargo[2]{% tiempo límite en min, texto del calentamiento
  \par\vspace{6mm}\begin{tcolorbox}[est/base, colback=tinteAzul, frame hidden,
    left=3.5mm, right=3.5mm, top=3mm, bottom=3mm,
    borderline west={1.6pt}{0pt}{azul}]
    {\sffamily\bfseries\fontsize{9.5}{12}\selectfont\color{azul}Cómo abordar la sesión de hoy}\par\vspace{1.5mm}
    {\fontsize{9.5}{13}\selectfont
    Hoy no hay herramienta nueva: se integra lo visto esta semana en un problema largo de examen que se intenta \textbf{en frío} (#1~min límite).
    \begin{Lista}
      \item \textbf{Calentamiento primero:} resolver en el cuaderno #2 antes de abrir el problema largo; activa la mezcla de técnicas.
      \item \textbf{Gestión de los #1~min:} leer los tres incisos de entrada para ver cómo se encadenan; si un inciso consume más de la mitad del tiempo, acotar el avance y anotar los resultados parciales obtenidos.
      \item \textbf{Sin consultar el libro:} enfrentar el enunciado en las mismas condiciones que en el examen real y corregir después al dorso.
    \end{Lista}}
  \end{tcolorbox}\par}

% ---------------------------------------------------------------------
% 15. Día 7 (repaso) · API §6.9. El diseño base no cubre el día 7
% ---------------------------------------------------------------------
\newcounter{mx@mixto}
\newif\ifmx@primerEnFrio
\NewDocumentEnvironment{LoEsencial}{+b}{\Subtitulo{Lo esencial de la semana}%
  \noindent{\fDatos\color{gris60}Leer cada regla y marcar si se sabe de memoria o hay que repasarla.}\par
  % a 9 pt, como el Formulario, para que quepa en la portada del día 7; si
  % aun así no cabe, ninguna regla se parte entre dos páginas. Como en el
  % Formulario, una igualdad larga puede partirse tras la relación (penalti
  % alto: solo cuando no hay otro corte sin huecos)
  \fontsize{9}{11.6}\selectfont\interlinepenalty\@M\relpenalty=900\relax
  \ifnum\est@semana>4 \mx@esencialEquilibrado{#1}\else
  \begin{Lista}\setlength\itemsep{.5pt}\let\Esencial\mx@esencial#1\end{Lista}\fi}{}
% (semana >= 5) Si la lista no cabe en la portada del día 7 y la página
% siguiente, las dos páginas de después de la portada se equilibran: la
% lista se compone en una caja, la portada se llena como en el caso sin equilibrar y el resto se
% parte por la regla que deja las dos páginas más parecidas (\vsplit). Así
% la última página no queda con una sola regla.
\newbox\mx@cajaLE \newbox\mx@cajaLEa \newbox\mx@cajaLEb
\newdimen\mx@leA \newdimen\mx@leB
\newcommand\mx@esencialEquilibrado[1]{\par
  \edef\mx@pd{\the\prevdepth}%
  \setbox\mx@cajaLE\vbox{\hsize\linewidth\prevdepth\mx@pd\relax
    \begin{Lista}\setlength\itemsep{.5pt}\let\Esencial\mx@esencial#1\end{Lista}}%
  \ifdim\pagegoal=\maxdimen\dimen@\textheight
  \else\dimen@\dimexpr\pagegoal-\pagetotal-\pagedepth-1pt\relax\fi
  % ¿lo que no cabe en la portada ocupa más de una página?
  \begingroup
    \vbadness\@M \vfuzz\maxdimen \splittopskip\topskip \splitmaxdepth\maxdepth
    \setbox\mx@cajaLEb\copy\mx@cajaLE
    \setbox\mx@cajaLEa\vsplit\mx@cajaLEb to\dimen@
    \ifdim\dimexpr\ht\mx@cajaLEb+\dp\mx@cajaLEb\relax>\textheight
      \global\@tempswatrue\else\global\@tempswafalse\fi
  \endgroup
  \if@tempswa
    \begingroup
    \vbadness\@M \vfuzz\maxdimen \splittopskip\topskip \splitmaxdepth\maxdepth
    % la portada: hasta donde llega la página
    \setbox\mx@cajaLEa\vsplit\mx@cajaLE to\dimen@
    \unvbox\mx@cajaLEa\newpage
    % el resto: corte por la última regla que cabe en la mitad (alto a) o
    % por la siguiente (alto b), el que quede más cerca de la mitad
    \dimen@ii\dimexpr(\ht\mx@cajaLE+\dp\mx@cajaLE)/2\relax
    \setbox\mx@cajaLEb\copy\mx@cajaLE
    \setbox\mx@cajaLEa\vsplit\mx@cajaLEb to\dimen@ii
    \setbox\mx@cajaLEa\vbox{\unvbox\mx@cajaLEa}%
    \mx@leA\dimexpr\ht\mx@cajaLEa+\dp\mx@cajaLEa\relax
    \setbox\mx@cajaLEa\vsplit\mx@cajaLEb to\z@
    \setbox\mx@cajaLEa\vbox{\unvbox\mx@cajaLEa}%
    \mx@leB\dimexpr\mx@leA+\ht\mx@cajaLEa+\dp\mx@cajaLEa\relax
    \ifdim\dimexpr\mx@leB-\dimen@ii\relax<\dimexpr\dimen@ii-\mx@leA\relax
      \ifdim\mx@leB<\dimexpr\textheight-5pt\relax\dimen@ii\dimexpr\mx@leB+5pt\relax\fi
    \fi
    \ClassInfo{mextlibro}{Lo esencial equilibrado: resto \the\dimexpr\ht\mx@cajaLE+\dp\mx@cajaLE\relax,
      cortes posibles \the\mx@leA\space y \the\mx@leB; corte a \the\dimen@ii}%
    \setbox\mx@cajaLEa\vsplit\mx@cajaLE to\dimen@ii
    \unvbox\mx@cajaLEa\newpage
    \unvbox\mx@cajaLE
    \endgroup
  \else
    \begin{Lista}\setlength\itemsep{.5pt}\let\Esencial\mx@esencial#1\end{Lista}%
  \fi}
% Las casillas, al final del último renglón; compactas (cambio 16) para que
% las 12 reglas quepan holgadas en la portada del día 7
\newcommand\mx@esencial[1]{\item #1\unskip\nobreak\hfil\penalty50\hskip.8em\hbox{}\nobreak\hfill
  \mbox{\sffamily\fontsize{8}{10}\selectfont\color{gris60}\mx@casilla\hspace{1mm}la sé\enspace\mx@casilla\hspace{1mm}la repaso}%
  {\parfillskip\z@\finalhyphendemerits\z@\par}}
\def\mx@enfrio{}
\newcommand\DefinirEnFrio[1]{\gdef\mx@enfrio{#1}}
% Precarga silenciosa del enunciado y casillas de un oficial de otra semana
% (para «En frío» del día 7 al compilar una semana suelta)
\newcommand\mx@capturarEnunSolo[1]{%
  \setcounter{mx@incisos}{0}%
  \setbox\z@\vbox{\hsize\linewidth\begin{VozExamen}[9.5]\let\NumExamen\@gobbletwo#1\end{VozExamen}}%
  \expandafter\gdef\csname mx@enun@\mx@preid\endcsname{#1}%
  \expandafter\xdef\csname mx@ninc@\mx@preid\endcsname{\arabic{mx@incisos}}}
\newcommand\PrecargarEnFrio[3]{% id, etiquetas, archivo enunciado
  \ifcsdef{mx@enun@#1}{}{%
    \csxdef{mx@etq@#1}{#2}%
    \begingroup
      \def\mx@preid{#1}%
      \RenewDocumentEnvironment{EnunciadoOriginal}{+b}{\mx@capturarEnunSolo{##1}}{}%
      \RenewDocumentEnvironment{Traduccion}{+b}{}{}%
      \RenewDocumentEnvironment{Vocabulario}{+b}{}{}%
      \renewcommand\NotaEnunciado[1]{}%
      \setbox\z@\vbox{\input{#3}}%
    \endgroup}}
\newcommand\IniciarDiaSiete[2]{\mx@vaciarFigura\gdef\mx@id{#1}\gdef\mx@dir{#2}\csgdef{mx@dir@#1}{#2}}
% Raya de respuesta de un intercalado (compacta, sin zona de cuadrícula:
% modo libro formal, cambio 13). El mixto abre en página nueva (cambio 14).
\newcommand\mx@rayaMixto{\noindent\hspace*{6mm}{\sffamily\fontsize{9}{11}\selectfont
  \textbf{Respuesta}\hspace{4mm}\raya[75mm]\par}}
\NewDocumentEnvironment{Mixto}{}{\clearpage\setcounter{mx@mixto}{0}\global\mx@primerEnFriotrue
  \noindent\mx@inicioPieza[mixto:\est@semana]{\textbf{Semana \est@semana\ · Día 7 · Mixto cronometrado}\hspace{1.4mm}·\hspace{1.4mm}continuación}%
  \Subtitulo{Mixto cronometrado · 35 min}%
  \noindent{\fDatos\color{gris60}Resolver en el cuaderno sin consultar el libro, en el orden que se prefiera,
    con un solo reloj de 35 min. Anotar las respuestas antes de corregir.}\par\nopagebreak\vspace{2mm}}
 {\par\mx@enfrio\par\clearpage}
\newcommand\Intercalado[1]{\stepcounter{mx@mixto}%
  \mx@guardarIntercalado{#1}%
  \par\addvspace{9pt}\Needspace{24mm}%
  {\interlinepenalty\@M\noindent\hangindent=6mm\hangafter=1\makebox[6mm][l]{\textbf{\arabic{mx@mixto}.}}%
   \ignorespaces#1\par}%
  \nopagebreak\vspace{2.5mm}\mx@rayaMixto}
% Un oficial «en frío» del mixto: su enunciado original, reimpreso (sin
% \NumExamen, como en la Solución), seguido de sus rayas de respuesta.
\newbox\mx@cajaEnFrio
\newcommand\EnFrio[2]{% número en el mixto, id
  \ifmx@primerEnFrio
    \global\mx@primerEnFriofalse
    \FileteH[gris15]{.4pt}{4mm}{2.5mm}%
  \else
    \par\addvspace{9pt}%
  \fi
  \Needspace{36mm}%
  \setbox\mx@cajaEnFrio\vtop{\hsize\linewidth
    \noindent\makebox[6mm][l]{\textbf{#1.}}%
    {\fDatos\textbf{En frío} · \Cita{#2}%
      \ifcsdef{mx@enun@#2}{}{ (\mx@siEtiqueta{prob:#2}{\mx@enlace{prob:#2}{p.~}}{día~\csuse{mx@p@#2@dia}})}}%
    \par\nopagebreak\vspace{1.4mm}%
    \ifcsdef{mx@enun@#2}{\begin{FileteDoble}[2.4mm]\begin{VozExamen}[9.5]%
        \let\NumExamen\@gobbletwo
        \ifnum\csuse{mx@ninc@#2}<2 \def\Inciso##1{\par\noindent\ignorespaces}\fi
        \csuse{mx@enun@#2}\end{VozExamen}\end{FileteDoble}}{}}%
  \box\mx@cajaEnFrio
  \nopagebreak\vspace{2.5mm}%
  \ifcsdef{mx@etq@#2}{\mx@rayasDe{\csuse{mx@etq@#2}}}{\mx@rayaMixto}}
\newcommand\PaginasRepaso[1]{% remisión a las pistas
  \noindent\mx@inicioPieza[repaso:\est@semana]{}%
  \Subtitulo{Corrección con pistas · 15 min}%
  Corregir el mixto con las Pistas y respuestas de la semana#1: primero una pista y un segundo
  intento; la solución, solo después.\par
  \Needspace{40mm}\Subtitulo{Reintentos · 10 min}% rótulo, texto y tabla juntos
  Volver a resolver, sin mirar la solución, lo que quedó con casillas incorrectas esta semana.
  Registrar cada reintento:\par\nopagebreak\vspace{1mm}
  {\fDatos\renewcommand\arraystretch{1.5}\arrayrulecolor{gris15}%
   \noindent\begin{tabularx}{\linewidth}{@{}p{22mm}X@{\hspace{3mm}}p{22mm}@{\hspace{3mm}}p{16mm}@{}}
   \color{gris60}Problema & \color{gris60}Qué falló & \color{gris60}Fecha & \color{gris60}Correcto\\\hline
   \raya[18mm] & \raya[60mm] & \raya[18mm] & \mx@casillaRaya\\
   \raya[18mm] & \raya[60mm] & \raya[18mm] & \mx@casillaRaya\\
   \raya[18mm] & \raya[60mm] & \raya[18mm] & \mx@casillaRaya\\
   \raya[18mm] & \raya[60mm] & \raya[18mm] & \mx@casillaRaya\\
   \end{tabularx}\par}
  \Subtitulo{Registro de trampas}%
  Una línea por error de la semana que no debe repetirse: qué se hizo y cómo se detecta.\par
  \vspace{1mm}{\def\mx@r{\noindent\raya[\dimexpr\linewidth-.4pt\relax]\par}%
   \mx@r\vspace{5mm}\mx@r\vspace{5mm}\mx@r\vspace{5mm}\mx@r}
  \Subtitulo{Hoja de fórmulas de memoria · 10 min}%
  Escribir en el cuaderno, de memoria, las fórmulas de «Lo esencial de la semana»;
  después, comparar con el libro y marcar las que faltaron.\par}

% ---------------------------------------------------------------------
% 16. Parte 0 (preliminares del libro: portada en blanco, formulario,
%     portada interior, colofón, índice general, plan general,
%     introducción, cómo está organizado, símbolos y notación;
%     pp. 1–24 antes de la semana 1 en p. 25; el orden, en build.py)
% ---------------------------------------------------------------------
\newcommand\PortadaEnBlanco{%
  \mx@paginaBlanca[portada-pendiente]%
  \mx@paginaBlanca[dorso-portada]}
% Portada exterior a sangre (PDF o imagen de 7 × 10 in, portada_exterior.pdf,
% que build.py copia a la carpeta de compilación); sin cornisa ni folio, y su dorso en blanco.
\newcommand\PortadaExterior[1]{%
  \gdef\est@tipo{blanco}\mx@marcaCont{}%
  \noindent\begin{tikzpicture}[remember picture,overlay]
    \node[inner sep=0pt] at (current page.center)
      {\includegraphics[width=\paperwidth,height=\paperheight]{#1}};
  \end{tikzpicture}%
  \clearpage
  \gdef\est@tipo{semana}%
  \mx@paginaBlanca[dorso-portada]}
% Ondas de arcos concéntricos, inspiradas en el seigaiha.
\newcommand\MotivoPortadaInterior{%
  \begin{tikzpicture}[remember picture,overlay,x=1mm,y=1mm]
    \begin{scope}[shift={(current page.south west)}]
      \clip (0,0) rectangle (\paperwidth,\paperheight);
      \foreach \fila in {-1,...,40}{%
        \foreach \col in {-1,...,10}{%
          \begin{scope}[shift={({18*\col+9*mod(\fila+2,2)},{6.5*\fila})}]
            \foreach \radio in {3,5,7,9}{%
              \draw[azul!13!papel,line width=.42pt] (-\radio,0) arc (180:0:\radio);}
          \end{scope}%
        }%
      }%
    \end{scope}%
  \end{tikzpicture}}
% Versionario de la portada interior: QR al repositorio, número de
% versión, fecha de compilación y commit. Lo declara build.py antes de \PortadaInterior; sin
% \VersionDelLibro la portada sale sin versionario.
\def\mx@verNum{}
\def\mx@contacto{carloseliamnc18@gmail.com}% contacto del autor
\newcommand\VersionDelLibro[5]{% versión, fecha, commit, URL, nombre visible del repositorio
  \gdef\mx@verNum{#1}\gdef\mx@verFecha{#2}\gdef\mx@verCommit{#3}\gdef\mx@verURL{#4}\gdef\mx@verRepo{#5}}
\newcommand\mx@versionario{%
  \ifx\mx@verNum\@empty\else
    \noindent\begin{tikzpicture}[baseline=(q.south)]
      \node[fill=papel,inner sep=2.2mm,anchor=south west] (q) at (0,0)
        {\color{tinta}\qrcode[height=15mm]{\mx@verURL}};
    \end{tikzpicture}\hspace{2mm}%
    \begin{tabular}[b]{@{}l@{}}
      {\sffamily\bfseries\fontsize{10}{12}\selectfont\color{tinta}Versión \mx@verNum}\\[.4mm]
      {\fDatos\color{gris60}Compilada el \mx@verFecha\ · commit {\fTab\mx@verCommit}}\\[.4mm]
      {\fDatos\href{\mx@verURL}{\color{azul}\mx@verRepo}}\\[.4mm]
      {\fDatos\color{gris60}Contacto: \href{mailto:\mx@contacto}{\color{azul}\mx@contacto}}\\[2.2mm]
    \end{tabular}\par
    \vspace{3mm}%
  \fi}
\newcommand\PortadaInterior[1]{% nota de edición (p. ej. «Semanas 1 y 2»)
  \gdef\est@tipo{blanco}\mx@marcaCont{}%
  \pdfbookmark[0]{Portada interior}{portada-interior}%
  \noindent\mx@posicion\mx@etiqueta{portada-interior}%
  \MotivoPortadaInterior%
  \vspace*{16mm}%
  \noindent{\fEspaciado\color{azul}EXAMEN DE LA BECA DEL GOBIERNO DEL JAPÓN (MEXT) · PREGRADO}\par
  \vspace{18mm}%
  \noindent{\color{azul}\rule{20mm}{.85pt}}\par
  \vspace{6mm}%
  \noindent{\sffamily\bfseries\fontsize{39}{43}\selectfont\color{tinta}Matemáticas B}\par
  \vspace{1.2mm}%
  \noindent{\sffamily\itshape\fontsize{25}{29}\selectfont\color{azul}hacia MEXT}\par
  \vspace{5mm}%
  \noindent{\sffamily\fontsize{14}{18}\selectfont\color{azul}Manual de preparación y soluciones verificadas}\par
  \vspace{6mm}%
  \noindent{\rmfamily\itshape\fontsize{11.5}{15}\selectfont\color{gris80}%
    Los 125 problemas oficiales de los 17 exámenes públicos (2006–2025),\\
    organizados en un plan de nueve semanas.}\par
  \vfill
  \mx@versionario
  \FileteH[gris15]{.4pt}{0pt}{5mm}%
  \noindent{\sffamily\bfseries\fontsize{11.5}{14}\selectfont\color{tinta}Por Carlos Eliam Mojardin Ibarra}\par
  \vspace{1.6mm}%
  \noindent{\fDatos\color{gris60}#1}\par
  \clearpage}
\newcommand\DorsoPortadaInterior[1]{% texto breve de edición
  \gdef\est@tipo{blanco}\mx@marcaCont{}%
  \noindent\mx@posicion\mx@etiqueta{colofon}%
  \null\vfill
  {\fDatos\color{gris60}\bandera
   \textbf{Matemáticas B hacia MEXT}\par\vspace{1.2mm}%
   Libro de estudio y consulta. Los enunciados oficiales en inglés
   se reproducen de los cuadernillos públicos de Matemáticas~B del Ministerio de
   Educación, Cultura, Deportes, Ciencia y Tecnología de Japón (MEXT): 2006–2010,
   2012–2020 y 2023–2025.\par\vspace{1.2mm}%
   #1\par\vspace{1.2mm}%
   Compuesto con LuaLaTeX en XCharter, Source Sans 3 y New Computer Modern.
   Verificación simbólica automática con SymPy y auditoría matemática y visual
   independiente.\par\vspace{3mm}%
   % Licencia CC BY-NC-SA 4.0: libre de modificar y usar, nunca de cobrar.
   {\fontsize{11}{11}\selectfont\ccbyncsa}\par\vspace{1.2mm}%
   \textbf{Licencia.} Creative Commons Atribución-NoComercial-CompartirIgual 4.0
   Internacional (CC~BY-NC-SA~4.0),
   \href{https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es}{\color{azul}creativecommons.org/licenses/by-nc-sa/4.0/deed.es}.
   Este libro puede copiarse, imprimirse, modificarse, adaptarse y redistribuirse
   libremente, citando la obra original. Es gratuito y lo será siempre: ni el libro,
   ni su contenido, ni ninguna obra derivada pueden venderse ni cobrarse, y toda obra
   derivada debe compartirse con esta misma licencia. \SiReconstrucciones{La licencia cubre el contenido
   original del libro, no los enunciados: los oficiales pertenecen al MEXT, y los reconstruidos se
   reproducen con el crédito de quienes los compilaron.}{La licencia cubre el contenido
   original del libro; los enunciados oficiales pertenecen al MEXT.}\par\vspace{1.2mm}%
   \textbf{Contacto.} \href{mailto:\mx@contacto}{\color{azul}\mx@contacto}\par}%
  \clearpage}
\newcommand\TituloPreliminar[2]{% etiqueta, título
  \clearpage\gdef\est@tipo{leyenda}\mx@marcaCont{}%
  \pdfbookmark[0]{#2}{#1}%
  \noindent\mx@inicioPieza[#1]{}%
  {\sffamily\bfseries\fontsize{21}{25}\selectfont\color{tinta}#2}\par
  \vspace{2.5mm}}
% Fila del mapa general de las 9 semanas (p. 6)
\newcommand\FilaMapaSemana[6]{% número, color, título, oficiales, herramientas, horas/estado
  \rule{0pt}{4.8mm}{\sffamily\bfseries\color{azul}#1} &
  \cuadtema[2.2mm]{#2}\hspace{1.4mm}{\sffamily\bfseries\color{tinta}#3} &
  #4 & #5 & {\color{gris60}#6}\\[1.4mm]\hline}
% Índice general (p. 5, o pp. 5–6 con 4+ semanas): compacto, limpio, con enlaces clicables
\newcommand\IndiceGrupo[1]{\par\addvspace{2.8mm}\Needspace{18mm}%
  \noindent{\fEspaciado\color{azul}#1}\par\FileteH[azul]{.5pt}{1.0mm}{1.3mm}}
\newcommand\IndiceEntrada[2]{\par\vspace{.55mm}\noindent
  {\sffamily\bfseries\fontsize{9.5}{12}\selectfont\color{tinta}#1}%
  \hspace{1.6mm}\est@guia\hspace{1.2mm}{\fTab\fontsize{9}{11}\selectfont #2}\par}
\newcommand\IndiceSemana[3]{\par\addvspace{1.8mm}\Needspace{14mm}\noindent
  {\sffamily\bfseries\fontsize{9.5}{12}\selectfont\color{azul}Semana #1}%
  \hspace{1.8mm}{\sffamily\bfseries\fontsize{9.5}{12}\selectfont\color{tinta}#2}%
  \hspace{1.6mm}\est@guia\hspace{1.2mm}{\fTab\fontsize{9}{11}\selectfont #3}\par}
\newcommand\IndiceDia[3]{\par\vspace{.3mm}\noindent\hspace*{4.5mm}%
  {\fDatos\bfseries\color{gris60}#1}\hspace{2mm}{\fDatos\color{tinta}#2}%
  \hspace{1.4mm}\est@guia\hspace{1.2mm}{\fTab\fontsize{8.5}{10.5}\selectfont #3}\par}
\newcommand\IndicePendiente[3]{\par\vspace{.6mm}\noindent
  {\fDatos\bfseries\color{gris60}Semana #1}\hspace{2mm}{\fDatos\color{gris60}#2}%
  \hspace{1.4mm}\est@guia\hspace{1.2mm}{\fDatos\color{gris60}#3}\par}
% Paridad dentro de la Parte 0: la pieza siguiente empieza en recto (impar)
% o en verso (par, para que sus dos páginas formen pliego); si hace falta,
% una página en blanco limpia registrada como «preliminares»
\newcommand\PreliminarEnRecto{\mx@recto[preliminares]}
\newcommand\PreliminarEnVerso{\mx@verso[preliminares]}
\newcommand\FinPreliminares[1][25]{% rellena hasta el folio de la semana 1 (25)
  \clearpage
  \loop\ifnum\value{page}<#1\relax
    \mx@paginaBlanca[fin-preliminares]%
  \repeat
  \gdef\est@tipo{semana}}
% Texto de la Parte 0 que cambia si el libro lleva la parte final:
% \SiReconstrucciones{con la parte}{sin ella} (mextreconstruccion.sty la redefine)
\providecommand\SiReconstrucciones[2]{#2}

% ---------------------------------------------------------------------
% 17. Al empezar el documento
% ---------------------------------------------------------------------
\AtBeginDocument{\hypersetup{pdfauthor={Carlos Eliam Mojardin Ibarra}}}

% ---------------------------------------------------------------------
% 18. Piezas de la Parte 0 en paquetes propios (usan lo definido arriba):
%     el Formulario y «Cómo está organizado este libro»
% ---------------------------------------------------------------------
\RequirePackage{qrcode}% versionario de la portada interior (después de hyperref: el QR es un enlace)
\RequirePackage{ccicons}% iconos de la licencia en el colofón
\RequirePackage{mextformulario}
\RequirePackage{mextcomousar}
\endinput
