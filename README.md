# Pipeline de señal filogenética en llamados de ecolocalización de *Saccopteryx*



Este repositorio contiene un pipeline bioinformático que evalúa si los parámetros acústicos de las señales de ecolocalización correspondientes a la fase de búsqueda de murciélagos del género *Saccopteryx* conservan **señal filogenética**; es decir, si las especies más emparentadas presentan características acústicas más similares.

> 📄 **Documentación técnica completa** (etapas, fundamentos y benchmark):
> [`docs/DOCUMENTACION.md`](docs/DOCUMENTACION.md).

## 🎓 Información académica y filiación

Este repositorio contiene el código y los análisis desarrollados como parte del trabajo de grado titulado:

> **"Diseño de un pipeline para análisis de la señal filogenética a partir de datos acústicos en murciélagos del género *Saccopteryx*"**

* **Autora:** María Camila Andrade Uriza (código 20201140038)
* **Director:** Freddy Rodríguez Saza
* **Evaluador:** Juan Camilo Dumar Rodríguez
* **Programa:** Licenciatura en Biología
* **Facultad:** Facultad de Ciencias y Educación
* **Grupo de investigación:** MATTOPO (director: profesor Wilson Jairo Pinzón Casallas)
* **Semillero:** PhyloGenomicsUD, adscrito al grupo MATTOPO (director: Freddy Rodríguez Saza)
* **Modalidad:** Investigación – Creación, Innovación
* **Institución:** Universidad Distrital Francisco José de Caldas – Bogotá, Colombia
* **Año:** 2026
* **Distinción:** Calificación 5,0/5,0; recomendado como Trabajo de Grado Laureado

### Cómo citar este repositorio

Si utilizas este código o los datos asociados en tu investigación, por favor cítalo de la siguiente manera:

> Andrade Uriza, M. C. (2026). *Diseño de un pipeline para análisis de la señal filogenética a partir de datos acústicos en murciélagos del género Saccopteryx* [Trabajo de grado, Universidad Distrital Francisco José de Caldas]. GitHub: https://github.com/MC-a25/Pipeline-se-al-filogenetica

## Qué hace el código

El pipeline parte de una base de datos de parámetros acústicos, que incluye variables temporales, espectrales y de intensidad y de un conjunto
de árboles filogenéticos moleculares, y ejecuta en orden:

1. **Carga y limpieza** de la base de datos  (normaliza nombres de
   especie y corrige inconsistencias conocidas).
2. **Evaluación de la matriz de parámetros**: correlaciones, redundancia de
   `BW P2M`, tipo de pulso por especie y ANOVA.
3. **PCA** (reducción de dimensionalidad) + **KMeans/ARI** (concordancia de
   agrupamiento con las especies).
4. **Análisis Discriminante Lineal (LDA)** con validación cruzada 5-fold.
5. **Comparación de métodos filogenéticos** sobre distancias acústicas:
   UPGMA, Neighbor-Joining, Máxima Verosimilitud (BM sobre rasgos continuos) e
   Inferencia Bayesiana analítica, con comparación frente al árbol molecular de
   referencia (Upham et al. 2019).
6. **Señal filogenética**: K de Blomberg (con prueba de permutación) y λ de
   Pagel (con test de razón de verosimilitud).
7. **Selección de modelo evolutivo** por AIC: Movimiento Browniano (BM),
   Ornstein-Uhlenbeck (OU) y Early Burst (EB).
8. **Prueba de Mantel**: coherencia entre distancias acústicas y filogenéticas,
   promediada sobre los 100 árboles del set para incorporar incertidumbre.
9. **Síntesis** de resultados.

### Salidas

Al ejecutar el pipeline se generan (todas reproducibles, no versionadas):

- `results/figures/` — figuras PNG (heatmap de correlación, PCA, dendrogramas
  UPGMA y NJ).
- `results/tables/` — tablas CSV de cada análisis.
- `results/sintesis.txt` — resumen de todos los resultados.

> **Nota sobre los taxa.** Los análisis de señal filogenética usan solo 3
> especies (las que tienen secuencia molecular). Con n = 3 la potencia
> estadística es mínima: los resultados de K, λ y los AIC son orientativos y así
> se reportan en la síntesis.

## Estructura del repositorio

```
.
├── run_pipeline.py          # Orquestador: ejecuta todas las etapas
├── requirements.txt         # Dependencias de Python
├── src/
│   ├── config.py            # Rutas, parámetros y semilla (rutas relativas)
│   ├── data_loading.py      # Carga y limpieza de datos
│   ├── phylo_methods.py     # K, λ, VCV, modelos evolutivos (BM/OU/EB)
│   └── steps/               # Una etapa del pipeline por módulo
│       ├── step01_parametros.py
│       ├── step02_pca_lda.py
│       ├── step03_distancias.py
│       └── step04_senal.py
├── data/
│   ├── README.md            # Esquema de datos y cómo colocarlos
│   └── raw/                 # Datos de entrada (NO versionados)
├── results/                 # Salidas generadas (NO versionadas)
└── analisis_senal_filogenetica_v2.ipynb  # Notebook original (referencia)
```

## Requisitos

- Python 3.11 o superior (verificado en 3.14).
- Las dependencias de `requirements.txt`.

## Instalación y uso

```bash
# 1. Clonar
git clone git@github.com:MC-a25/Pipeline-se-al-filogenetica.git
cd Pipeline-se-al-filogenetica

# 2. Entorno virtual
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 3. Dependencias
pip install -r requirements.txt

# 4. Colocar los datos en data/raw/ (ver data/README.md)

# 5. Ejecutar el pipeline
python run_pipeline.py
```

Si los datos no están en `data/raw/`, el pipeline se detiene con un mensaje
claro indicando qué archivo falta.

## Datos

Los **árboles filogenéticos** (`data/raw/arboles_upham2019.nex`) provienen de
Upham et al. 2019 (VertLife), son **públicos** y **sí están incluidos** en el
repositorio.

Los **datos acústicos** (`.xlsx`) son **propios y están bajo contrato**, por lo
que **no se incluyen** (están en `.gitignore`); hay que colocarlos manualmente.
El esquema de columnas y las instrucciones están en
[`data/README.md`](data/README.md).

## Reproducibilidad

El pipeline ya es reproducible en lo esencial:

- Rutas **relativas** y configurables por variable de entorno
  (`PIPELINE_DATA_RAW`, `PIPELINE_RESULTS`), sin rutas absolutas en el código.
- **Semilla fija** (`RANDOM_SEED = 42`) para KMeans y las permutaciones.
- Código **modular** y ejecutable de punta a punta con un solo comando.
- Dependencias declaradas en `requirements.txt`.

### Benchmark y datos sintéticos

- `docs/benchmark.py` mide el rendimiento del pipeline (tiempo por etapa y
  memoria) y guarda un reporte JSON con el entorno (SO, CPU, versión de Python).
- `docs/generar_datos_sinteticos.py` crea una base de datos **ficticia** con el
  mismo esquema que la real, para correr el pipeline y el benchmark sin exponer
  los datos bajo contrato. No sobrescribe un archivo existente.
- `.github/workflows/benchmark.yml` ejecuta el benchmark en runners nativos de
  **Windows, Ubuntu y macOS** (GitHub Actions) usando los datos sintéticos, y
  publica cada resultado como artefacto. Se dispara manualmente desde la
  pestaña *Actions*.

### Plan para una reproducibilidad completa

Mejoras previstas para endurecer la reproducibilidad:

- [ ] **Fijar versiones exactas** de las dependencias (`pip freeze` →
  `requirements.lock`) y documentar la versión de Python.
- [x] **Dataset sintético** (`docs/generar_datos_sinteticos.py`) para ejecutar
  el pipeline sin exponer los datos reales.
- [ ] **Pruebas automatizadas** (pytest) que validen cada etapa sobre el dataset
  sintético.
- [x] **Integración continua (CI)** en GitHub Actions (benchmark multi-SO);
  falta añadir los tests al workflow.
- [ ] **Entorno declarativo** con `environment.yml` (conda) o un contenedor
  (Dockerfile) para aislar el sistema operativo y las librerías del sistema.
- [ ] **Versionado de datos** mediante DVC o similar, con checksums, para los
  datos privados sin subir su contenido.
- [ ] **Registro de parámetros y resultados** (log con hash de datos de entrada
  y versiones) para trazar cada ejecución.
- [ ] **ML/BI filogenético formal** con herramientas estándar (IQ-TREE/RAxML,
  MrBayes/BEAST) cuando haya datos moleculares, reemplazando las aproximaciones
  analíticas actuales sobre rasgos continuos.

## Licencia

Este proyecto se distribuye bajo la **licencia MIT** (ver [`LICENSE`](LICENSE)).
Copyright (c) 2026 Camila Andrade U.

La licencia MIT es permisiva: permite usar, copiar, modificar y distribuir el
software, incluso con fines comerciales, siempre que se conserven el aviso de
copyright y el de la licencia. El software se ofrece "tal cual", sin garantías.

> La licencia MIT cubre el **código** de este repositorio. **No** cubre los
> datos acústicos bajo contrato, que no forman parte del repositorio y se rigen
> por su propio acuerdo.

## Referencias

- Blomberg, S. P., Garland, T., & Ives, A. R. (2003). Testing for phylogenetic
  signal in comparative data. *Evolution*, 57(4), 717–745.
- Pagel, M. (1999). Inferring the historical patterns of biological evolution.
  *Nature*, 401, 877–884.
- Upham, N. S., Esselstyn, J. A., & Jetz, W. (2019). Inferring the mammal tree.
  *PLoS Biology*, 17(12), e3000494.
