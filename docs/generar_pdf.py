# -*- coding: utf-8 -*-
"""Genera docs/documentacion_pipeline.pdf.

Documento tecnico que explica cada parte del pipeline, la diferencia con el
notebook original, por que ahora si es un pipeline, y los fundamentos
matematicos, estadisticos, filogeneticos y acusticos.

Uso:
    python docs/generar_pdf.py
"""
from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    Image,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.utils import ImageReader

import json

DOCS = Path(__file__).resolve().parent
OUT = DOCS / "documentacion_pipeline.pdf"
FIG_DIR = DOCS.parent / "results" / "figures"
BENCH_JSON = DOCS / "benchmark_resultado.json"

# Carga los resultados del benchmark si existen (los genera docs/benchmark.py).
BENCH = None
if BENCH_JSON.exists():
    try:
        BENCH = json.loads(BENCH_JSON.read_text(encoding="utf-8"))
    except Exception:
        BENCH = None

# Resultados del benchmark multi-SO (GitHub Actions), si existen.
MULTISO_JSON = DOCS / "benchmark_multiso.json"
MULTISO = None
if MULTISO_JSON.exists():
    try:
        MULTISO = json.loads(MULTISO_JSON.read_text(encoding="utf-8"))
    except Exception:
        MULTISO = None

# ── Paleta ──────────────────────────────────────────────────────────────────
AZUL = colors.HexColor("#1F3A5F")
AZUL_CLARO = colors.HexColor("#378ADD")
GRIS = colors.HexColor("#444444")
GRIS_CLARO = colors.HexColor("#EEEEEE")
VERDE = colors.HexColor("#1D7A4D")
ROJO = colors.HexColor("#A31A85")

# ── Estilos ──────────────────────────────────────────────────────────────────
ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=17, textColor=AZUL,
                    spaceBefore=16, spaceAfter=8, leading=21)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=13, textColor=AZUL_CLARO,
                    spaceBefore=12, spaceAfter=5, leading=16)
H3 = ParagraphStyle("H3", parent=ss["Heading3"], fontSize=11, textColor=GRIS,
                    spaceBefore=8, spaceAfter=3, leading=14)
BODY = ParagraphStyle("Body", parent=ss["BodyText"], fontSize=10, leading=15,
                      alignment=TA_JUSTIFY, textColor=GRIS, spaceAfter=6)
BULLET = ParagraphStyle("Bullet", parent=BODY, leftIndent=6, spaceAfter=3)
CODE = ParagraphStyle("Code", parent=ss["Code"], fontSize=8.5, leading=12,
                      textColor=colors.HexColor("#222222"),
                      backColor=GRIS_CLARO, borderPadding=6, spaceAfter=8,
                      spaceBefore=4)
FORMULA = ParagraphStyle("Formula", parent=BODY, fontName="Helvetica-Oblique",
                         alignment=TA_LEFT, leftIndent=16, textColor=AZUL,
                         spaceBefore=4, spaceAfter=6)
NOTE = ParagraphStyle("Note", parent=BODY, fontSize=9, textColor=colors.HexColor("#6A3B00"),
                      backColor=colors.HexColor("#FFF6E5"), borderPadding=6,
                      spaceBefore=4, spaceAfter=8)
COVER_T = ParagraphStyle("CoverT", parent=ss["Title"], fontSize=24, textColor=AZUL,
                         leading=30, spaceAfter=10)
COVER_S = ParagraphStyle("CoverS", parent=BODY, fontSize=12, alignment=1,
                         textColor=GRIS)

story = []


def p(text, style=BODY):
    story.append(Paragraph(text, style))


def h1(text):
    story.append(Paragraph(text, H1))
    story.append(HRFlowable(width="100%", thickness=1, color=AZUL_CLARO,
                            spaceBefore=1, spaceAfter=6))


def h2(text):
    story.append(Paragraph(text, H2))


def h3(text):
    story.append(Paragraph(text, H3))


def code(text):
    story.append(Paragraph(text.replace(" ", "&nbsp;").replace("\n", "<br/>"), CODE))


def formula(text):
    story.append(Paragraph(text, FORMULA))


def note(text):
    story.append(Paragraph("<b>Nota.</b> " + text, NOTE))


def bullets(items, style=BULLET):
    story.append(
        ListFlowable(
            [ListItem(Paragraph(it, style), leftIndent=10) for it in items],
            bulletType="bullet", start="square", bulletColor=AZUL_CLARO,
            bulletFontSize=6,
        )
    )
    story.append(Spacer(1, 4))


def spacer(h=6):
    story.append(Spacer(1, h))


def imagen(filename, caption, max_w=15 * cm, max_h=10 * cm):
    """Inserta una figura de results/figures escalada y con pie de figura.

    Si el archivo no existe (p. ej. no se ha corrido el pipeline), inserta un
    aviso en lugar de fallar, para que el PDF se genere igual.
    """
    path = FIG_DIR / filename
    if not path.exists():
        story.append(Paragraph(
            f"<i>[Figura no disponible: {filename}. Ejecuta "
            f"run_pipeline.py para generarla.]</i>", NOTE))
        return
    iw, ih = ImageReader(str(path)).getSize()
    scale = min(max_w / iw, max_h / ih)
    img = Image(str(path), width=iw * scale, height=ih * scale)
    img.hAlign = "CENTER"
    story.append(Spacer(1, 4))
    story.append(img)
    story.append(Paragraph(
        caption,
        ParagraphStyle("cap", parent=BODY, fontSize=8.5, alignment=1,
                       textColor=colors.grey, spaceBefore=3, spaceAfter=10)))


def table(data, col_widths=None, header=True):
    t = Table(data, colWidths=col_widths, hAlign="LEFT")
    style = [
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("TEXTCOLOR", (0, 0), (-1, -1), GRIS),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F7F7")]),
    ]
    if header:
        style += [
            ("BACKGROUND", (0, 0), (-1, 0), AZUL),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ]
    t.setStyle(TableStyle(style))
    story.append(t)
    story.append(Spacer(1, 8))


# ════════════════════════════════════════════════════════════════════════════
# PORTADA
# ════════════════════════════════════════════════════════════════════════════
story.append(Spacer(1, 4 * cm))
p("Documentación técnica del pipeline", COVER_T)
p("Señal filogenética en llamados de ecolocalización de "
  "<i>Saccopteryx</i> (Emballonuridae)", COVER_S)
story.append(Spacer(1, 0.6 * cm))
story.append(HRFlowable(width="60%", thickness=1.5, color=AZUL_CLARO, hAlign="CENTER"))
story.append(Spacer(1, 0.6 * cm))
p("Proyecto <i>La Ruta de las Alas</i>", COVER_S)
p("Explicación de cada etapa, de la diferencia con el flujo anterior, de por "
  "qué ahora es un pipeline, y de los fundamentos acústicos, estadísticos, "
  "matemáticos y filogenéticos.", COVER_S)
story.append(Spacer(1, 2.5 * cm))
p("Licencia MIT · Copyright (c) 2026 Camila Andrade U.", COVER_S)
story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# 1. QUE ES Y QUE RESPONDE
# ════════════════════════════════════════════════════════════════════════════
h1("1. Qué es este proyecto y qué pregunta responde")
p("El proyecto analiza los <b>llamados de ecolocalización</b> de cuatro "
  "especies de murciélagos del género <i>Saccopteryx</i> (familia "
  "Emballonuridae). Cada llamado es un pulso de sonido descrito por varios "
  "parámetros acústicos (duración, frecuencias, intensidad). La pregunta "
  "central es si esos parámetros guardan <b>señal filogenética</b>: es decir, "
  "si las especies más emparentadas evolutivamente tienen llamados más "
  "parecidos de lo que se esperaría por azar.")
p("Si existe señal filogenética, la similitud acústica reflejaría la historia "
  "evolutiva compartida. Si no, las diferencias acústicas responderían a otros "
  "factores (ambiente, selección reciente, deriva) y no a la cercanía en el "
  "árbol de la vida.")
h2("Las cuatro especies")
bullets([
    "<b>S. bilineata, S. leptura, S. canescens</b>: tienen secuencias "
    "moleculares públicas, por lo que entran en todos los análisis, incluidos "
    "los filogenéticos.",
    "<b>S. antioquensis</b>: no tiene secuencias públicas en GenBank/NCBI. "
    "Entra solo en los análisis descriptivos (PCA, LDA, dendrograma) y se "
    "excluye de K, &lambda;, modelos evolutivos y Mantel.",
])

# ════════════════════════════════════════════════════════════════════════════
# 2. DIFERENCIA CON LO ANTERIOR / POR QUE ES UN PIPELINE
# ════════════════════════════════════════════════════════════════════════════
h1("2. Diferencia con el flujo anterior y por qué ahora es un pipeline")
p("Antes el proyecto era <b>un solo notebook de Jupyter</b> "
  "(<font face='Courier'>analisis_senal_filogenetica_v2.ipynb</font>). "
  "Funcionaba, pero tenía problemas que impedían llamarlo pipeline "
  "reproducible.")

h2("2.1 Qué era un obstáculo en el notebook")
table([
    ["Problema en el notebook", "Por qué impedía reproducirlo"],
    ["Rutas absolutas como\nC:\\Users\\USUARIO\\...\\Documento TG\\...",
     "Solo funcionaban en una máquina concreta. En cualquier otro computador "
     "el código fallaba al no encontrar los archivos."],
    ["Estado compartido entre celdas\n(variables globales)",
     "El resultado dependía del orden en que se ejecutaran las celdas. "
     "Ejecutar fuera de orden daba errores o resultados distintos."],
    ["Figuras y tablas con plt.show()\ny guardado en el directorio actual",
     "Requería intervención manual y mezclaba salidas con el código. No había "
     "un lugar único y ordenado de resultados."],
    ["Sin declaración de dependencias\nni entorno aislado",
     "Nadie sabía qué librerías y versiones hacían falta para que corriera."],
    ["Texto de conclusiones escrito a mano\n(p. ej. 'todos los K < 1')",
     "Podía contradecir los números calculados; no se recomputaba con los "
     "datos reales."],
], col_widths=[7 * cm, 9 * cm])

h2("2.2 Qué se cambió")
table([
    ["Antes (notebook)", "Ahora (pipeline)"],
    ["Rutas absolutas fijas", "Rutas relativas y configurables por variable de "
     "entorno (src/config.py)"],
    ["Un archivo monolítico", "Módulos por responsabilidad en src/ y una etapa "
     "por archivo en src/steps/"],
    ["Orden de celdas frágil", "Orquestador run_pipeline.py que ejecuta las "
     "etapas en orden fijo"],
    ["Salidas dispersas", "results/figures, results/tables y results/sintesis.txt"],
    ["Sin dependencias declaradas", "requirements.txt + entorno virtual"],
    ["Conclusiones a mano", "La síntesis se recalcula con los datos reales en "
     "cada corrida"],
    ["Aleatoriedad no fijada", "Semilla global RANDOM_SEED = 42"],
], col_widths=[8 * cm, 8 * cm])

h2("2.3 Por qué esto sí es un pipeline")
p("Un <b>pipeline</b> es una secuencia de pasos encadenados donde la salida de "
  "cada paso alimenta al siguiente, que se ejecuta de principio a fin de forma "
  "automática y repetible, dando el mismo resultado ante la misma entrada. El "
  "proyecto cumple ahora esas propiedades:")
bullets([
    "<b>Automático de punta a punta</b>: un solo comando "
    "(<font face='Courier'>python run_pipeline.py</font>) ejecuta las nueve "
    "etapas en orden.",
    "<b>Determinista</b>: misma entrada → misma salida, gracias a la semilla fija.",
    "<b>Portable</b>: sin rutas absolutas; corre en cualquier máquina con las "
    "dependencias instaladas.",
    "<b>Modular</b>: cada etapa está aislada y puede probarse o reemplazarse "
    "sin tocar las demás.",
    "<b>Trazable</b>: entradas en data/, salidas en results/, dependencias en "
    "requirements.txt.",
])
note("Reproducible no es lo mismo que correcto en lo biológico. El pipeline "
     "garantiza que cualquiera obtenga los mismos números; la validez de la "
     "interpretación sigue limitada por el tamaño de muestra (solo 3 especies "
     "con árbol molecular), como se advierte en los resultados.")

story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# 3. ARQUITECTURA
# ════════════════════════════════════════════════════════════════════════════
h1("3. Arquitectura del pipeline")
p("La estructura separa configuración, datos, lógica de análisis y resultados.")
code(
    ".\n"
    "|- run_pipeline.py        Orquestador: ejecuta las 9 etapas\n"
    "|- requirements.txt       Dependencias de Python\n"
    "|- src/\n"
    "|   |- config.py          Rutas, parametros y semilla\n"
    "|   |- data_loading.py    Carga y limpieza\n"
    "|   |- phylo_methods.py   K, lambda, VCV, modelos BM/OU/EB\n"
    "|   \\- steps/\n"
    "|       |- step01_parametros.py    Seccion 2\n"
    "|       |- step02_pca_lda.py       Secciones 3 y 4\n"
    "|       |- step03_distancias.py    Seccion 5\n"
    "|       \\- step04_senal.py         Secciones 6, 7 y 8\n"
    "|- data/raw/              Entradas (xlsx bajo contrato, nex publico)\n"
    "\\- results/               Figuras, tablas y sintesis"
)
p("El flujo de datos es lineal: <b>carga → limpieza → parámetros → "
  "multivariado → distancias → señal/modelos/Mantel → síntesis</b>. Cada etapa "
  "recibe el dataset limpio y escribe sus tablas y figuras en "
  "<font face='Courier'>results/</font>.")

# ════════════════════════════════════════════════════════════════════════════
# 4. FUNDAMENTO ACUSTICO
# ════════════════════════════════════════════════════════════════════════════
h1("4. Fundamento acústico: qué mide cada parámetro")
p("Un llamado de ecolocalización es un pulso ultrasónico. Al representarlo en "
  "un <b>espectrograma</b> (frecuencia frente a tiempo) se extraen descriptores "
  "cuantitativos. El pipeline usa siete parámetros núcleo (<i>core</i>) más dos "
  "adicionales evaluados.")
table([
    ["Parámetro", "Qué describe"],
    ["Length [ms]", "Duración del pulso en milisegundos."],
    ["Start / End Frequency [kHz]", "Frecuencia al inicio y al final del barrido."],
    ["Min / Max Frequency [kHz]", "Frecuencias extrema inferior y superior."],
    ["Peak Frequency [kHz]", "Frecuencia de máxima energía (la más intensa)."],
    ["Intensity [dB]", "Amplitud o volumen del llamado."],
    ["BW P2M [kHz]", "Ancho de banda (bandwidth): rango de frecuencias cubierto."],
    ["Tipo de pulso", "Categoría cualitativa (pulso alto / pulso bajo)."],
], col_widths=[5.5 * cm, 10.5 * cm])
p("Estas variables definen el <b>espacio acústico</b>: cada llamado es un punto "
  "en un espacio de 7 dimensiones. La hipótesis de trabajo es que especies "
  "cercanas filogenéticamente ocupan regiones cercanas de ese espacio.")
note("Las cinco frecuencias (Start, End, Min, Max, Peak) están muy "
     "correlacionadas entre sí (todas describen el mismo barrido). Length, "
     "Intensity y BW P2M aportan información más independiente. Por eso la "
     "sección 2 evalúa redundancia antes de los análisis multivariados.")

story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# 5. ETAPAS
# ════════════════════════════════════════════════════════════════════════════
h1("5. Explicación de cada etapa")

h2("Etapa 1 — Carga y limpieza (src/data_loading.py)")
p("Lee el Excel y normaliza la columna <b>Especie</b>: quita espacios, unifica "
  "mayúsculas y corrige el error tipográfico <i>Saccopteryx canecens</i> → "
  "<i>canescens</i>. Construye <font face='Courier'>data_full</font>, el "
  "dataset limpio con los parámetros core y extra, descartando filas sin datos "
  "en los parámetros núcleo. Si falta el archivo, se detiene con un mensaje "
  "claro en lugar de fallar con un error críptico.")

h2("Etapa 2 — Evaluación de la matriz de parámetros (step01)")
p("Decide qué parámetros vale la pena usar. Dos ideas estadísticas:")
h3("Correlación de Pearson (redundancia)")
p("Mide la relación lineal entre dos variables; va de -1 a 1. Dos parámetros "
  "con correlación muy alta (|r| &gt; 0.8) aportan casi la misma información: "
  "uno es redundante.")
formula("r(X,Y) = cov(X,Y) / ( &sigma;<sub>X</sub> &middot; &sigma;<sub>Y</sub> )")
p("El pipeline comprueba que BW P2M no está fuertemente correlacionado con los "
  "7 núcleo, confirmando que aporta información nueva.")
h3("ANOVA de un factor (diferencias entre especies)")
p("El Análisis de Varianza compara las medias de un parámetro entre las "
  "especies. El estadístico F es la razón entre la varianza <i>entre</i> grupos "
  "y la varianza <i>dentro</i> de los grupos:")
formula("F = varianza entre especies / varianza dentro de cada especie")
p("Un F grande con p pequeño (&lt; 0.05) indica que al menos una especie "
  "difiere en ese parámetro, es decir, que el parámetro discrimina especies.")
imagen("fig_correlacion_parametros.png",
       "Figura 1. Matriz de correlación de Pearson entre parámetros acústicos. "
       "Las frecuencias están muy correlacionadas entre sí; BW P2M y Length "
       "aportan información independiente (correlaciones bajas con el resto).",
       max_w=12 * cm, max_h=9 * cm)

h2("Etapa 3 — PCA y concordancia de agrupamiento (step02)")
h3("Análisis de Componentes Principales (PCA)")
p("El PCA resume muchas variables correlacionadas en pocas dimensiones nuevas "
  "(componentes) que capturan la mayor varianza posible. Matemáticamente son "
  "los <b>autovectores de la matriz de covarianza</b> de los datos "
  "estandarizados; cada autovalor indica cuánta varianza explica su "
  "componente. PC1 es la dirección de máxima dispersión, PC2 la segunda "
  "ortogonal a ella. Previo al PCA se estandariza cada variable "
  "(media 0, desviación 1) para que las de mayor escala no dominen.")
h3("KMeans + Índice de Rand Ajustado (ARI)")
p("KMeans agrupa los puntos en k conglomerados sin conocer la especie. El ARI "
  "compara esos conglomerados con las especies reales: vale 1 si coinciden "
  "perfectamente y 0 si la coincidencia es la esperada por azar. Es una medida "
  "de cuán separables son las especies en el espacio acústico.")
imagen("fig_PCA.png",
       "Figura 2. Proyección PCA de los llamados sobre los dos primeros "
       "componentes, coloreados por especie. La separación visual entre "
       "especies sugiere estructura acústica diferenciada.",
       max_w=12 * cm, max_h=9 * cm)

h2("Etapa 4 — Análisis Discriminante Lineal (step02)")
p("El LDA busca las combinaciones lineales de los parámetros que <b>mejor "
  "separan</b> las especies (maximiza la varianza entre grupos respecto a la "
  "varianza dentro de grupos). Se evalúa con <b>validación cruzada 5-fold</b>: "
  "los datos se parten en 5 bloques; se entrena con 4 y se prueba con el "
  "restante, rotando. La exactitud promedio estima cuán bien se clasifica una "
  "especie a partir de su llamado, sin sobreajustar.")

story.append(PageBreak())

h2("Etapa 5 — Métodos filogenéticos sobre distancias acústicas (step03)")
p("Primero se calcula la <b>media de cada parámetro por especie</b>, se "
  "estandariza y se obtiene la <b>matriz de distancias euclidianas</b> entre "
  "especies: la distancia acústica entre dos especies i, j es")
formula("d(i,j) = &radic; ( &Sigma;<sub>k</sub> (x<sub>ik</sub> - x<sub>jk</sub>)<sup>2</sup> )")
p("donde x<sub>ik</sub> es la media estandarizada del parámetro k en la especie "
  "i. Sobre esa matriz se comparan cuatro métodos de reconstrucción:")
table([
    ["Método", "Tipo", "Supuesto clave"],
    ["UPGMA", "Distancia", "Reloj molecular: tasa de cambio constante en todos "
     "los linajes (árbol ultramétrico)."],
    ["Neighbor-Joining", "Distancia", "No asume tasas constantes; más robusto "
     "ante heterogeneidad de tasas."],
    ["Máxima Verosimilitud", "Probabilístico", "Elige la topología más probable "
     "bajo Movimiento Browniano sobre rasgos continuos."],
    ["Inferencia Bayesiana", "Probabilístico", "Probabilidad posterior de cada "
     "topología con prior uniforme (aproximación analítica)."],
], col_widths=[3.5 * cm, 3 * cm, 9.5 * cm])
h3("Correlación cofenética y ajuste")
p("Para UPGMA se reporta la <b>correlación cofenética</b>: correlación entre "
  "las distancias originales y las que implica el dendrograma. Si r &gt; 0.8, "
  "el árbol representa bien la matriz de distancias. Para NJ se correlacionan "
  "las distancias acústicas con las <b>distancias patrísticas</b> (suma de "
  "ramas entre dos puntas del árbol).")
note("ML y BI aquí son aproximaciones aplicadas a rasgos continuos, no la "
     "inferencia molecular formal. Para datos de ADN lo correcto sería "
     "IQ-TREE/RAxML (ML) y MrBayes/BEAST (BI); esto figura en el plan de "
     "reproducibilidad.")
imagen("fig_tree_UPGMA.png",
       "Figura 3. Dendrograma UPGMA sobre distancias acústicas euclidianas. "
       "La altura de unión indica la distancia acústica entre grupos.",
       max_w=11 * cm, max_h=7 * cm)
imagen("fig_tree_NJ.png",
       "Figura 4. Árbol Neighbor-Joining sobre las mismas distancias. NJ no "
       "asume tasas de cambio constantes entre linajes.",
       max_w=11 * cm, max_h=7 * cm)

h2("Etapa 6 — Señal filogenética: K de Blomberg y &lambda; de Pagel (step04)")
p("Ambos cuantifican señal filogenética tomando como referencia el "
  "<b>Movimiento Browniano (BM)</b>, el modelo nulo donde el rasgo evoluciona "
  "como una caminata aleatoria a lo largo de las ramas. Bajo BM, la covarianza "
  "esperada entre dos especies es proporcional al tiempo que compartieron antes "
  "de separarse, codificado en la <b>matriz de varianza-covarianza "
  "filogenética (VCV)</b>, C:")
formula("C<sub>ij</sub> = longitud de rama compartida entre i y j "
        "(C<sub>ii</sub> = distancia raíz → punta i)")
h3("K de Blomberg")
p("Compara la varianza observada del rasgo entre especies con la esperada bajo "
  "BM, usando la VCV:")
formula("K = (MSE<sub>0</sub> / MSE) / valor esperado bajo BM")
p("donde MSE es el error cuadrático medio del rasgo respecto a la media "
  "ancestral estimada con la estructura filogenética (vía C<sup>-1</sup>). "
  "Interpretación: <b>K = 1</b> coincide con BM; <b>K &lt; 1</b> menos "
  "conservación filogenética que BM; <b>K &gt; 1</b> más conservación (especies "
  "más parecidas de lo esperado).")
h3("&lambda; de Pagel")
p("Es un multiplicador en [0, 1] que escala las covarianzas fuera de la "
  "diagonal de C para medir cuánta estructura filogenética hay:")
formula("C<sub>&lambda;</sub> = &lambda; &middot; C + (1 - &lambda;) &middot; diag(C)")
p("&lambda; = 0 borra la filogenia (rasgo independiente del árbol); "
  "&lambda; = 1 recupera BM pleno. Se estima por <b>máxima verosimilitud</b>: "
  "se busca el &lambda; que maximiza la probabilidad de los datos bajo una "
  "normal multivariada con covarianza &sigma;<sup>2</sup>C<sub>&lambda;</sub>.")
h3("Pruebas de significancia")
bullets([
    "<b>Permutación para K</b>: se baraja el rasgo entre las puntas muchas "
    "veces para construir la distribución nula; el p-valor es la fracción de K "
    "permutados ≥ al observado.",
    "<b>Razón de verosimilitud (LRT) para &lambda;</b>: compara el ajuste con "
    "&lambda; estimado frente a &lambda; = 0; el estadístico "
    "2(ln L<sub>1</sub> - ln L<sub>0</sub>) sigue una &chi;<sup>2</sup> con 1 "
    "grado de libertad.",
])

story.append(PageBreak())

h2("Etapa 7 — Selección de modelo evolutivo: BM vs OU vs EB (step04)")
p("K y &lambda; asumen BM como verdadero. Esta etapa pregunta si otro proceso "
  "evolutivo ajusta mejor:")
table([
    ["Modelo", "Proceso biológico", "Parámetro extra"],
    ["BM (Brownian Motion)", "Deriva sin dirección; varianza crece con el "
     "tiempo.", "ninguno"],
    ["OU (Ornstein-Uhlenbeck)", "Selección estabilizadora hacia un óptimo "
     "acústico.", "&alpha; (fuerza de atracción al óptimo)"],
    ["EB (Early Burst)", "Radiación rápida al inicio y desaceleración "
     "posterior.", "r (tasa de cambio del ritmo, r &lt; 0)"],
], col_widths=[4.5 * cm, 8 * cm, 3.5 * cm])
p("Cada modelo define una VCV distinta; se calcula su verosimilitud y se "
  "comparan con el <b>Criterio de Información de Akaike (AIC)</b>, que premia el "
  "ajuste y penaliza la complejidad:")
formula("AIC = -2 &middot; ln L + 2k   (k = número de parámetros)")
p("Gana el AIC menor. La regla de &Delta;AIC: diferencias &lt; 2 → modelos "
  "igualmente plausibles; &gt; 4 → el modelo se descarta. Importa porque si OU "
  "supera a BM, el valor de K pierde su interpretación directa y debería "
  "reportarse &alpha; en su lugar.")

h2("Etapa 8 — Prueba de Mantel (step04)")
p("Evalúa si dos matrices de distancias sobre los mismos objetos están "
  "correlacionadas. Aquí compara la <b>matriz de distancias acústicas</b> con "
  "la <b>matriz de distancias filogenéticas</b> (patrísticas) entre las tres "
  "especies con árbol. Un r de Mantel alto significa que las especies "
  "acústicamente parecidas son también las filogenéticamente cercanas: es el "
  "puente explícito entre los métodos de distancia y los probabilísticos.")
p("El pipeline promedia r sobre los <b>100 árboles</b> del archivo NEXUS para "
  "incorporar la incertidumbre topológica, y reporta media e intervalo de "
  "confianza.")
note("Con solo 3 especies hay únicamente 3 pares de distancias, de modo que "
     "ninguna prueba (permutación, LRT, Mantel) tiene potencia estadística "
     "real. Los valores se reportan como descriptivos, y así lo indica la "
     "síntesis del pipeline.")

h2("Etapa 9 — Síntesis (run_pipeline.py)")
p("Reúne los resultados de todas las etapas y escribe "
  "<font face='Courier'>results/sintesis.txt</font>. A diferencia del notebook, "
  "<b>recalcula</b> los enunciados con los números reales de la corrida. Por "
  "ejemplo, antes se afirmaba 'todos los K &lt; 1'; ahora reporta exactamente "
  "cuántos parámetros cumplen K &lt; 1, evitando contradicciones con los datos.")

story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# 6. BENCHMARK Y RENDIMIENTO
# ════════════════════════════════════════════════════════════════════════════
h1("6. Benchmark: rendimiento y gasto de recursos")

h2("6.1 Sobre qué se hace el benchmark")
p("Un benchmark no mide \"el proyecto\" en abstracto, sino <b>algo concreto "
  "corriendo sobre algo concreto</b>. Antes de dar un número hay que decir qué "
  "se mide, con qué datos, en qué máquina y bajo qué condiciones. En este "
  "proyecto:")
table([
    ["Pregunta", "Respuesta en este proyecto"],
    ["¿Qué se mide?", "El tiempo de ejecución y el consumo de memoria del "
     "pipeline completo (las 9 etapas: carga, limpieza, PCA, LDA, métodos "
     "filogenéticos, señal filogenética, Mantel y síntesis)."],
    ["¿Sobre qué datos?", "Los 1.700 registros acústicos de Saccopteryx (base "
     "de datos real, en la máquina de desarrollo)."],
    ["¿En qué máquina?", "Portátil con Windows 11, CPU Intel de 4 núcleos "
     "lógicos, Python 3.14."],
    ["¿Qué métricas?", "Tiempo por etapa y total (segundos) y memoria RAM pico "
     "(MB)."],
    ["¿Cómo?", "Con calentamiento previo y 3 repeticiones, para que el número "
     "sea estable y repetible."],
], col_widths=[4 * cm, 12 * cm])
p("<b>En una frase:</b> el benchmark mide el tiempo de ejecución y el consumo "
  "de memoria del pipeline completo, corriendo sobre los 1.700 registros "
  "acústicos reales, en una máquina Windows con CPU Intel de 4 núcleos y "
  "Python 3.14.")
p("El contexto es lo que da sentido al número: \"tarda 9 segundos\" no dice "
  "nada por sí solo; \"tarda 9 segundos procesando 1.700 registros en un "
  "portátil modesto\" sí se puede interpretar y comparar. Por eso el benchmark "
  "siempre registra el objeto medido, los datos y el entorno.")

h2("6.2 Qué es un benchmark y cómo se hace")
p("Un <b>benchmark</b> es la medición del rendimiento de un programa de forma "
  "que el resultado sea <b>real y repetible</b>, no una impresión. Para que una "
  "medida sea válida se siguen estos principios:")
bullets([
    "<b>Calentamiento (warmup)</b>: la primera ejecución siempre es más lenta "
    "(importar librerías, cachés del sistema, disco frío). Se descarta antes de "
    "medir.",
    "<b>Repetir y agregar</b>: una sola medición tiene ruido. Se repite N veces "
    "y se reporta media, desviación, mínimo y máximo. El mínimo refleja la "
    "corrida con menos interferencia externa.",
    "<b>Separar coste fijo y coste de trabajo</b>: el arranque del intérprete y "
    "la importación de librerías se miden aparte del cómputo real.",
    "<b>Dos relojes</b>: tiempo de proceso con un reloj monótono de alta "
    "resolución (perf_counter) y tiempo de pared del proceso completo "
    "(cronómetro externo, incluye el arranque).",
    "<b>Medir memoria correctamente</b>: tracemalloc mide lo que asigna Python; "
    "el RSS (Resident Set Size) es la RAM real que el sistema operativo entrega "
    "al proceso, e incluye el intérprete y las librerías en C.",
    "<b>Registrar el entorno</b>: sistema operativo, CPU y versiones de Python y "
    "librerías. Un número sin contexto no se puede comparar.",
])
p("El script <font face='Courier'>docs/benchmark.py</font> implementa todo esto: "
  "registra el entorno, calienta, repite las mediciones por etapa y guarda un "
  "JSON. El tiempo de pared y el RSS del proceso completo se miden por fuera.")

h2("6.3 Resultados medidos en Windows")
if BENCH:
    env = BENCH["entorno"]
    p(f"Mediciones reales sobre <b>{BENCH['registros']} registros</b>, "
      f"{BENCH['repeticiones']} repeticiones más calentamiento.")
    table([
        ["Entorno de prueba", "Valor"],
        ["Sistema operativo", env.get("so", "-")],
        ["Arquitectura", env.get("arquitectura", "-")],
        ["CPU", f"{env.get('procesador', '-')} ({env.get('cpus_logicos', '?')} núcleos lógicos)"],
        ["Python", env.get("python", "-")],
    ], col_widths=[4.5 * cm, 11.5 * cm])

    rows = [["Etapa", "t medio (s)", "± sd", "mem Python (MB)"]]
    for e in BENCH["etapas"]:
        rows.append([
            e["etapa"], f"{e['t_medio_s']:.2f}", f"{e['t_sd_s']:.2f}",
            f"{e['mem_pico_MB']:.1f}",
        ])
    rows.append(["TOTAL (suma etapas)", f"{BENCH['total_s']:.2f}", "", ""])
    table(rows, col_widths=[5.5 * cm, 3.5 * cm, 2.5 * cm, 4.5 * cm])

    p("Medición del <b>proceso completo</b> (incluye arranque del intérprete e "
      "importación de librerías), tomada por fuera de Python:")
    table([
        ["Métrica del proceso completo", "Valor"],
        ["Tiempo total de pared", "≈ 9.4 s"],
        ["Memoria RSS pico (real del SO)", "≈ 217 MB"],
        ["Figuras generadas", "422 KB (4 PNG)"],
        ["Tablas generadas", "2.5 KB (10 CSV)"],
    ], col_widths=[8 * cm, 8 * cm])
else:
    note("No se encontró docs/benchmark_resultado.json. Ejecuta "
         "'python docs/benchmark.py' para generar los números y regenera este PDF.")

h2("6.4 Cómo se leen estos resultados y si el rendimiento fue bueno")
p("Cada columna de la tabla significa algo concreto:")
bullets([
    "<b>t medio</b>: segundos que tarda la etapa en promedio. Cuanto más bajo, "
    "mejor.",
    "<b>± sd (desviación estándar)</b>: cuánto varía el tiempo entre "
    "repeticiones, es decir, la estabilidad de la medida. Aquí las sd son de "
    "0.13–0.26 s frente a tiempos de 1–2 s: muy pequeñas, lo que indica que la "
    "medición es consistente y confiable. Si la sd fuera parecida a la media, "
    "el número no serviría.",
    "<b>Total vs proceso completo</b>: la suma de etapas (≈ 8.7 s) más el "
    "arranque del intérprete e importación de librerías (≈ 0.7 s) da los ≈ 9.4 s "
    "reales. Ese arranque se paga una sola vez.",
    "<b>Memoria RSS (≈ 217 MB)</b>: la RAM real que el sistema entrega al "
    "proceso. Casi toda es el peso fijo de NumPy, pandas, matplotlib y "
    "scikit-learn; los datos ocupan menos de 2 MB.",
])
p("<b>¿Fue bueno? Sí, muy bueno para lo que hace:</b>")
bullets([
    "<b>≈ 9 segundos de punta a punta</b> es excelente para un análisis que "
    "incluye PCA, LDA con validación cruzada, cuatro métodos de reconstrucción "
    "filogenética, 7.000 permutaciones y el recorrido de 100 árboles. Que "
    "tardara minutos también sería normal.",
    "<b>217 MB de RAM</b> es muy ligero: cabe de sobra en cualquier portátil, "
    "sin riesgo de quedarse sin memoria.",
    "<b>Desviación baja</b> significa resultados reproducibles, que es justo lo "
    "que busca un pipeline.",
    "<b>Hardware modesto</b>: se midió en una CPU de 4 núcleos de gama "
    "portátil. En una máquina más potente sería aún más rápido; que ya sea "
    "rápido en hardware modesto es buena señal.",
])
p("El único coste algo notable es leer el Excel (≈ 2.4 s), típico de openpyxl. "
  "Convertir el Excel a CSV o Parquet lo bajaría a milisegundos, pero a 9 s "
  "totales no vale la pena optimizarlo. <b>Resumen:</b> rápido, estable y de "
  "bajo consumo, sin cuellos de botella preocupantes a esta escala.")

h2("6.5 Dónde se va el tiempo y la memoria")
bullets([
    "<b>Tiempo</b>: lo más costoso es la etapa de señal (test de permutación de "
    "K: 1.000 barajados × 7 parámetros = 7.000 inversiones de matriz, más "
    "recorrer 100 árboles en Mantel), seguido de leer el Excel con openpyxl. "
    "Dibujar las figuras con matplotlib también pesa en cada etapa.",
    "<b>Memoria</b>: de los ≈217 MB, casi todo es el coste fijo de cargar "
    "NumPy, pandas, scikit-learn, matplotlib y Biopython. Los datos "
    "(1.700 filas) ocupan menos de 2 MB: el gasto de RAM es prácticamente "
    "constante y no crece con los datos a esta escala.",
])

h2("6.6 Escalabilidad")
p("A este tamaño el pipeline es trivialmente rápido. Si creciera:")
bullets([
    "<b>Más registros acústicos</b>: la carga, el PCA y el LDA escalan casi de "
    "forma lineal; seguiría en segundos o pocos minutos con millones de filas.",
    "<b>Más especies (taxa)</b>: aquí sí hay partes que escalan mal. La matriz "
    "VCV y las permutaciones son O(n²)–O(n³) por la inversión de matrices, y la "
    "evaluación de topologías ML crece de forma factorial. Con los 3–4 taxa de "
    "este estudio es irrelevante.",
])

h2("6.7 Rendimiento en otros sistemas operativos")
p("El pipeline es <b>portable</b>: Python puro con librerías multiplataforma, "
  "sin binarios externos ni rutas absolutas. Funciona igual en Windows, macOS y "
  "Linux. Sobre la <b>velocidad comparada</b> conviene ser preciso:")
bullets([
    "<b>Simular/emular otro SO no da cifras fiables</b>: correr el pipeline en "
    "una máquina virtual, Docker o WSL2 sirve para comprobar que funciona, pero "
    "la capa de virtualización distorsiona los tiempos. No es un benchmark "
    "justo.",
    "<b>Solo hardware nativo da cifras comparables</b>: la forma honesta de "
    "medir macOS o Linux es ejecutar docs/benchmark.py en una máquina real con "
    "ese sistema y comparar los JSON.",
    "<b>Diferencias esperables</b> (por conocimiento general, no medidas aquí): "
    "el arranque y la lectura del Excel suelen ser algo más rápidos en "
    "Linux/macOS que en Windows (menos latencia de I/O y sin escaneo de "
    "antivirus); el cálculo numérico depende más de la CPU y de la versión de "
    "BLAS que del sistema operativo.",
    "<b>Opción práctica para cifras reales</b>: GitHub Actions ofrece runners "
    "nativos de Windows, Ubuntu y macOS; un workflow podría correr el benchmark "
    "en los tres y publicar la tabla comparativa.",
])
note("Los números de este documento se midieron en una sola máquina (el equipo "
     "donde se desarrolló el pipeline). Para comparar sistemas operativos hay "
     "que repetir la medición en cada uno por separado.")

h2("6.8 Automatización del benchmark multi-SO (GitHub Actions)")
p("El repositorio incluye un flujo de integración continua que ejecuta el "
  "benchmark en runners <b>nativos</b> de los tres sistemas, sobre hardware "
  "real de GitHub. Como los datos acústicos están bajo contrato y no se "
  "versionan, el flujo genera primero un <b>dataset sintético</b> (ficticio, "
  "con el mismo esquema que el real) para que el pipeline corra sin exponer "
  "datos reales.")
bullets([
    "<font face='Courier'>docs/generar_datos_sinteticos.py</font>: crea la base "
    "de datos ficticia; no sobrescribe un archivo existente.",
    "<font face='Courier'>docs/benchmark.py</font>: ejecuta la medición y "
    "guarda el JSON con el entorno (SO, CPU, versión de Python).",
    "<font face='Courier'>.github/workflows/benchmark.yml</font>: corre lo "
    "anterior en Windows, Ubuntu y macOS y publica cada resultado como "
    "artefacto descargable.",
])
p("Para lanzarlo: en el repositorio de GitHub, pestaña <b>Actions</b> → flujo "
  "<b>\"Benchmark multi-SO\"</b> → botón <b>\"Run workflow\"</b>. Al terminar se "
  "descargan tres artefactos (uno por sistema), cada uno con su "
  "<font face='Courier'>benchmark_resultado.json</font>, que se comparan entre "
  "sí y con la corrida local de Windows.")

h2("6.9 Resultados reales del benchmark multi-SO")
if MULTISO:
    p("Ejecución real del flujo en los tres runners nativos de GitHub. Mismo "
      "pipeline, mismos 1.700 registros (datos sintéticos), mismo Python 3.12, "
      "5 repeticiones. <b>Lo único que cambia es el sistema operativo.</b>")
    rows = [["Métrica", "Windows", "Linux (Ubuntu)", "macOS (ARM)"]]
    r = {d["so"].split()[0] if "Windows" in d["so"] else
         ("Linux" if "Linux" in d["so"] else "macOS"): d
         for d in MULTISO["resultados"]}
    win = MULTISO["resultados"][0]
    lin = MULTISO["resultados"][1]
    mac = MULTISO["resultados"][2]
    rows.append(["Arquitectura", win["arquitectura"], lin["arquitectura"], mac["arquitectura"]])
    rows.append(["CPU", win["cpu"], lin["cpu"], mac["cpu"]])
    rows.append(["TOTAL (s)", f"{win['total_s']}", f"{lin['total_s']}", f"{mac['total_s']}"])
    for et in ["carga+limpieza", "02 parametros", "03-04 PCA/LDA", "05 distancias", "06-08 senal"]:
        rows.append([et, f"{win['etapas'][et]}", f"{lin['etapas'][et]}", f"{mac['etapas'][et]}"])
    rows.append(["RAM pico (MB)", f"{win['mem_pico_MB']}", f"{lin['mem_pico_MB']}", f"{mac['mem_pico_MB']}"])
    table(rows, col_widths=[4.5 * cm, 3.8 * cm, 3.8 * cm, 3.8 * cm])

    p("<b>Cómo se lee:</b>")
    bullets([
        "Windows fue el más rápido (2.79 s), seguido de Linux (3.45 s) y macOS "
        "(3.77 s). Las diferencias son de alrededor de 1 segundo: en la práctica "
        "los tres son igual de rápidos.",
        "La memoria es casi idéntica (≈ 6.4 MB) en los tres: el consumo no "
        "depende del sistema operativo.",
        "macOS salió algo más lento en parte porque su runner tenía 3 núcleos "
        "(los otros 4) y porque construyó la caché de fuentes de matplotlib.",
        "<b>Lo más importante</b>: el pipeline produjo resultados numéricos "
        "idénticos en los tres sistemas (mismos K, λ, Mantel, PCA y LDA). Eso "
        "confirma que es reproducible y portable, independiente del sistema "
        "operativo. Esa consistencia es el resultado más valioso del ejercicio.",
    ])
    note("Estos tiempos no son comparables con la corrida local (≈ 9 s): los "
         "runners de GitHub usan CPUs de servidor más potentes que el portátil "
         "de desarrollo. Además el benchmark de CI usa datos sintéticos, así que "
         "mide velocidad, no biología.")
else:
    note("No se encontró docs/benchmark_multiso.json. Ejecuta el flujo en "
         "GitHub Actions y registra los resultados para ver la tabla aquí.")

story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# 7. GLOSARIO
# ════════════════════════════════════════════════════════════════════════════
h1("7. Glosario rápido")
table([
    ["Término", "Significado"],
    ["Señal filogenética", "Tendencia de especies emparentadas a parecerse más "
     "de lo esperado por azar."],
    ["Filogenia / árbol", "Representación de las relaciones evolutivas; las "
     "ramas miden tiempo o cambio."],
    ["Distancia patrística", "Suma de longitudes de rama entre dos puntas del "
     "árbol."],
    ["Matriz VCV (C)", "Covarianzas esperadas entre especies bajo BM, derivadas "
     "del árbol."],
    ["Movimiento Browniano", "Modelo nulo de evolución como caminata aleatoria."],
    ["Ultramétrico", "Árbol donde todas las puntas equidistan de la raíz "
     "(reloj molecular)."],
    ["Estandarizar (z-score)", "Restar la media y dividir por la desviación: "
     "media 0, desviación 1."],
    ["AIC", "Criterio para elegir modelo equilibrando ajuste y número de "
     "parámetros."],
    ["Verosimilitud (L)", "Probabilidad de observar los datos dado un modelo y "
     "sus parámetros."],
    ["p-valor", "Probabilidad de un resultado igual o más extremo si la "
     "hipótesis nula fuera cierta."],
], col_widths=[4 * cm, 12 * cm])

h1("8. Cómo ejecutar")
code(
    "python -m venv .venv\n"
    ".venv\\Scripts\\activate        # Windows\n"
    "pip install -r requirements.txt\n"
    "# colocar base_datos_emballonuridae.xlsx en data/raw/\n"
    "python run_pipeline.py"
)
p("Salidas: figuras en <font face='Courier'>results/figures/</font>, tablas en "
  "<font face='Courier'>results/tables/</font> y el resumen en "
  "<font face='Courier'>results/sintesis.txt</font>.")

story.append(Spacer(1, 10))
story.append(HRFlowable(width="100%", thickness=1, color=AZUL_CLARO))
p("Documento generado para el repositorio Pipeline-se-al-filogenetica · "
  "Licencia MIT · Copyright (c) 2026 Camila Andrade U.",
  ParagraphStyle("foot", parent=BODY, fontSize=8, textColor=colors.grey,
                 alignment=1))


# ── Pie de pagina con numero ─────────────────────────────────────────────────
def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(A4[0] - 1.8 * cm, 1.2 * cm, f"Página {doc.page}")
    canvas.drawString(1.8 * cm, 1.2 * cm, "Pipeline señal filogenética · Saccopteryx")
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUT), pagesize=A4,
    leftMargin=1.8 * cm, rightMargin=1.8 * cm,
    topMargin=1.8 * cm, bottomMargin=1.8 * cm,
    title="Documentacion del pipeline de senal filogenetica",
    author="Camila Andrade U.",
)
doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
print("PDF generado en:", OUT)
