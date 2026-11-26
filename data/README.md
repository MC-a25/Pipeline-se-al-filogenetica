# Datos de entrada

El pipeline usa dos archivos de entrada en `data/raw/`:

- Los **arboles filogeneticos** (`.nex`) son publicos y **si estan incluidos**
  en el repositorio.
- La **base de datos acustica** (`.xlsx`) esta **bajo contrato** y **no se
  versiona** (ver `.gitignore`). Debes colocarla manualmente.

## Archivos

| Archivo | En el repo | Descripcion | Fuente |
|---|---|---|---|
| `arboles_upham2019.nex` | Si | 100 arboles filogeneticos muestreados (formato NEXUS) con las especies de *Saccopteryx* con secuencia molecular. | Upham et al. 2019, VertLife (https://vertlife.org/). Dato publico. |
| `base_datos_emballonuridae.xlsx` | No | Base de datos acustica de llamados de ecolocalizacion de *Saccopteryx* (proyecto "La Ruta de las Alas"). | Datos propios bajo contrato. |

Para reproducir el pipeline, coloca `base_datos_emballonuridae.xlsx` en
`data/raw/` (el nombre debe coincidir, o redefine la ruta con la variable de
entorno `PIPELINE_DATA_RAW`).

## Esquema de la base de datos acustica (Excel)

Columnas usadas por el pipeline:

**Parametros acusticos core (7, usados en PCA/LDA/distancias):**
- `Length [ms]`
- `Start Frequency [kHz]`
- `End Frequency [kHz]`
- `Min Frequency [kHz]`
- `Max Frequency [kHz]`
- `Peak Frequency [kHz]`
- `Intensity [dB]`

**Parametros adicionales evaluados:**
- `BW P2M [kHz]` (ancho de banda)
- `Tipo de pulso` (categorico: pulso alto / pulso bajo)

**Columna de agrupacion:**
- `Especie` (texto). El pipeline normaliza mayusculas/espacios y corrige el
  error tipografico conocido `Saccopteryx canecens` -> `Saccopteryx canescens`.

El Excel contiene otras columnas (ubicacion, fecha, grabacion, etc.) que el
pipeline no usa; pueden estar presentes sin afectar el analisis.

## Especies

- **Con analisis filogenetico** (presentes en el arbol molecular):
  `Saccopteryx bilineata`, `Saccopteryx leptura`, `Saccopteryx canescens`.
- **Solo descriptivo** (PCA, LDA, dendrograma): `Saccopteryx antioquensis`.
  Se excluye de K, lambda, modelos evolutivos y Mantel porque no tiene
  secuencias moleculares publicas en GenBank/NCBI.

## Arbol NEXUS

Debe contener las puntas en formato `Genus_species`, es decir:
`Saccopteryx_bilineata`, `Saccopteryx_leptura`, `Saccopteryx_canescens`.
