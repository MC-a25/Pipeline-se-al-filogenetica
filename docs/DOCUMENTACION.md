# Documentación técnica del pipeline

Señal filogenética en llamados de ecolocalización de *Saccopteryx* (Emballonuridae).
Proyecto *La Ruta de las Alas*.

Este documento explica cada parte del pipeline, por qué es un pipeline
reproducible, los fundamentos acústicos/estadísticos/filogenéticos, y el
benchmark de rendimiento en los tres sistemas operativos.

> Existe además una versión en PDF (`docs/generar_pdf.py` la genera a partir de
> los resultados del pipeline). Este Markdown es la versión pública y navegable.

---

## 1. Qué responde el proyecto

Analiza los llamados de ecolocalización (fase de búsqueda) de cuatro especies de
*Saccopteryx* y evalúa si sus parámetros acústicos conservan **señal
filogenética**: si las especies más emparentadas tienen llamados más parecidos
de lo esperado por azar.

- **S. bilineata, S. leptura, S. canescens**: tienen secuencia molecular
  pública → entran en todos los análisis, incluidos los filogenéticos.
- **S. antioquensis**: sin secuencia pública en GenBank/NCBI → solo análisis
  descriptivos (PCA, LDA, dendrograma).

---

## 2. Por qué es un pipeline (y no solo un notebook)

El proyecto nació como un único notebook de Jupyter. Funcionaba, pero no era
reproducible. Un **pipeline** es una secuencia de pasos encadenados que se
ejecuta de principio a fin de forma automática y repetible, dando el mismo
resultado ante la misma entrada.

| Antes (notebook) | Ahora (pipeline) |
|---|---|
| Rutas absolutas fijas a una máquina | Rutas relativas y configurables (`src/config.py`) |
| Un archivo monolítico | Módulos por responsabilidad en `src/`, una etapa por archivo |
| Orden de celdas frágil | Orquestador `run_pipeline.py` con orden fijo |
| Salidas dispersas | `results/figures/`, `results/tables/`, `results/sintesis.txt` |
| Sin dependencias declaradas | `requirements.txt` + entorno virtual |
| Conclusiones escritas a mano | La síntesis se recalcula con los datos reales |
| Aleatoriedad no fijada | Semilla global `RANDOM_SEED = 42` |

Propiedades que ahora se cumplen: **automático** (un comando), **determinista**
(semilla fija), **portable** (sin rutas absolutas), **modular** y **trazable**.

> Reproducible no es lo mismo que correcto en lo biológico. El pipeline
> garantiza que cualquiera obtenga los mismos números; la validez de la
> interpretación sigue limitada por el tamaño de muestra (solo 3 especies con
> árbol molecular).

---

## 3. Arquitectura

```
run_pipeline.py          Orquestador: ejecuta las 9 etapas
requirements.txt         Dependencias
src/
  config.py              Rutas, parámetros y semilla
  data_loading.py        Carga y limpieza
  phylo_methods.py       K, λ, VCV, modelos BM/OU/EB
  steps/
    step01_parametros.py    Sección 2
    step02_pca_lda.py       Secciones 3 y 4
    step03_distancias.py    Sección 5
    step04_senal.py         Secciones 6, 7 y 8
data/raw/                Entradas (.xlsx bajo contrato, .nex público)
results/                 Figuras, tablas y síntesis
docs/                    Documentación, benchmark y datos sintéticos
```

Flujo lineal: carga → limpieza → parámetros → multivariado → distancias →
señal/modelos/Mantel → síntesis.

---

## 4. Fundamento acústico

Cada llamado es un pulso ultrasónico descrito por parámetros extraídos del
espectrograma:

| Parámetro | Qué describe |
|---|---|
| Length [ms] | Duración del pulso |
| Start / End Frequency [kHz] | Frecuencia al inicio y al final del barrido |
| Min / Max Frequency [kHz] | Frecuencias extrema inferior y superior |
| Peak Frequency [kHz] | Frecuencia de máxima energía |
| Intensity [dB] | Amplitud / volumen |
| BW P2M [kHz] | Ancho de banda |
| Tipo de pulso | Categórico (alto / bajo) |

Las cinco frecuencias están muy correlacionadas entre sí; Length, Intensity y
BW P2M aportan información más independiente. Por eso la sección 2 evalúa
redundancia antes de los análisis multivariados.

---

## 5. Las etapas y su fundamento

### Etapa 1 — Carga y limpieza
Lee el Excel, normaliza la columna `Especie` (espacios, mayúsculas, corrige el
typo `canecens` → `canescens`) y descarta filas sin parámetros núcleo. Si falta
el archivo, se detiene con un mensaje claro.

### Etapa 2 — Evaluación de parámetros
- **Correlación de Pearson** (redundancia): `r = cov(X,Y) / (σX·σY)`. Dos
  parámetros con `|r| > 0.8` son redundantes.
- **ANOVA de un factor**: `F = varianza entre especies / varianza dentro`. Un F
  grande con `p < 0.05` indica que el parámetro discrimina especies.

### Etapa 3 — PCA y concordancia (ARI)
- **PCA**: resume variables correlacionadas en componentes (autovectores de la
  matriz de covarianza). PC1 = máxima dispersión; se estandariza antes.
- **KMeans + ARI**: agrupa sin conocer la especie y compara con las especies
  reales (1 = coincidencia perfecta, 0 = azar).

### Etapa 4 — LDA
Busca las combinaciones lineales que mejor separan las especies. Se evalúa con
validación cruzada 5-fold (entrena con 4 bloques, prueba con el 5º, rotando).

### Etapa 5 — Métodos filogenéticos sobre distancias acústicas
Distancia euclidiana entre medias estandarizadas por especie:
`d(i,j) = √Σk (xik − xjk)²`.

| Método | Tipo | Supuesto |
|---|---|---|
| UPGMA | Distancia | Reloj molecular (tasa constante) |
| Neighbor-Joining | Distancia | No asume tasas constantes |
| Máxima Verosimilitud | Probabilístico | Topología más probable bajo BM |
| Inferencia Bayesiana | Probabilístico | Posterior con prior uniforme (aproximación) |

Se reportan la **correlación cofenética** (UPGMA) y la correlación acústico vs
patrística (NJ). *ML y BI aquí son aproximaciones sobre rasgos continuos; la
inferencia molecular formal usaría IQ-TREE/RAxML y MrBayes/BEAST.*

### Etapa 6 — Señal filogenética: K de Blomberg y λ de Pagel
Ambos comparan la variación observada con la esperada bajo **Movimiento
Browniano (BM)**, codificado en la matriz de varianza-covarianza filogenética
(VCV), `C`, donde `C[i,j]` = rama compartida entre i y j.

- **K de Blomberg**: K = 1 coincide con BM; K < 1 menos conservación; K > 1 más.
- **λ de Pagel**: `Cλ = λ·C + (1−λ)·diag(C)`, estimado por máxima verosimilitud;
  λ = 0 borra la filogenia, λ = 1 recupera BM.
- **Significancia**: permutación para K; test de razón de verosimilitud (χ², 1
  g.l.) para λ.

### Etapa 7 — Selección de modelo evolutivo (BM vs OU vs EB)
Cada modelo define una VCV; se comparan por **AIC = −2·lnL + 2k**. Gana el AIC
menor; ΔAIC < 2 = igualmente plausibles. Si OU gana, K pierde interpretación
directa.

### Etapa 8 — Prueba de Mantel
Correlación entre la matriz de distancias acústicas y la de distancias
filogenéticas. Un r alto = las especies acústicamente parecidas son también las
filogenéticamente cercanas. Se promedia sobre los 100 árboles del NEXUS.

### Etapa 9 — Síntesis
Reúne y **recalcula** los resultados con los números reales de la corrida, y los
escribe en `results/sintesis.txt`.

> Con solo 3 especies (3 pares de distancias) ninguna prueba tiene potencia
> estadística real. Los valores se reportan como descriptivos.

---

## 6. Benchmark de rendimiento

Un benchmark mide el rendimiento de forma real y repetible. Principios:
calentamiento previo, varias repeticiones, separar coste fijo del trabajo,
reloj monótono de alta resolución, medir memoria con la herramienta correcta y
registrar el entorno (SO, CPU, versiones).

El script `docs/benchmark.py` lo implementa; `docs/generar_datos_sinteticos.py`
crea datos ficticios con el mismo esquema para medir sin exponer los datos bajo
contrato.

### Resultados multi-SO (GitHub Actions, runners nativos)

Mismo pipeline, 1.700 registros (sintéticos), Python 3.12, 5 repeticiones.
**Solo cambia el sistema operativo.**

| Métrica | Windows | Linux (Ubuntu) | macOS (ARM) |
|---|---|---|---|
| Arquitectura | AMD64 | x86-64 | arm64 |
| **TOTAL (s)** | **2.79** | **3.45** | **3.77** |
| carga+limpieza | 0.59 | 0.62 | 0.80 |
| 02 parámetros | 0.62 | 0.80 | 0.84 |
| 03-04 PCA/LDA | 0.52 | 0.64 | 0.78 |
| 05 distancias | 0.44 | 0.57 | 0.65 |
| 06-08 señal | 0.63 | 0.84 | 0.69 |
| RAM pico (MB) | 6.2 | 6.5 | 6.4 |

**Lectura:**
- Los tres sistemas son prácticamente igual de rápidos (diferencias de ~1 s).
- La memoria es casi idéntica: el consumo no depende del SO.
- **El pipeline produjo resultados numéricos idénticos en los tres sistemas**
  (mismos K, λ, Mantel, PCA, LDA). Esa consistencia confirma que es reproducible
  y portable, y es el resultado más valioso del ejercicio.

> Sobre otros SO: emular o virtualizar (VM, Docker, WSL2) sirve para comprobar
> que funciona, pero no da cifras de velocidad fiables. Solo hardware nativo
> (como los runners de GitHub) permite comparar de forma justa.

### Cómo lanzar el benchmark multi-SO

En GitHub: pestaña **Actions** → **Benchmark multi-SO** → **Run workflow**. Al
terminar, en el run se descargan los artefactos (un JSON por sistema).

---

## 7. Cómo ejecutar el pipeline

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows  (source .venv/bin/activate en Linux/Mac)
pip install -r requirements.txt
# colocar base_datos_emballonuridae.xlsx en data/raw/ (ver data/README.md)
python run_pipeline.py
```

Salidas en `results/`. Para correr sin los datos reales (p. ej. para probar):
`python docs/generar_datos_sinteticos.py` genera una base ficticia.

---

## Licencia

Código bajo licencia MIT (ver `LICENSE`). La licencia cubre el código, **no** los
datos acústicos bajo contrato, que no forman parte del repositorio.
