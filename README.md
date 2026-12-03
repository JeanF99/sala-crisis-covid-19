# Sala de crisis COVID-19

Proyecto semestral de Gestión de Datos. Integra los reportes históricos de COVID-19 de Johns Hopkins y los datos de vacunación de Our World in Data para analizar Chile y Sudamérica entre el 22 de enero de 2020 y el 9 de marzo de 2023.

## Video de presentación

[Ver o descargar el video de presentación (9:09)](https://drive.google.com/file/d/1doq5H__WxCFE1MDNo0HSEyrX4xBtd13e/view?usp=sharing)

## Reproducir el proyecto desde cero

1. Descarga o clona el repositorio. Abre `notebooks/00_exploracion.ipynb` en Google Colab y ejecuta el cuaderno en orden. Si Colab pide reiniciar después de instalar las dependencias, reinicia la sesión y continúa con la primera celda de análisis. El cuaderno descarga 161 reportes y genera el perfil HTML.
2. Abre `notebooks/01_ingesta.ipynb` en una sesión nueva de Colab y selecciona **Entorno de ejecución → Ejecutar todo**. El cuaderno descarga 1.143 reportes, unifica los esquemas y genera los Parquet en `data/clean/`, el diccionario en `docs/` y la base `data/warehouse/covid.duckdb`. También ejecuta los análisis P1–P7, el pronóstico y la alerta.
3. Descarga `covid.duckdb` desde el panel de archivos de Colab y colócalo en `data/warehouse/` en tu computador. Si ya tienes la base completa en esa ruta, puedes abrir el tablero directamente.
4. Abre una terminal en la raíz del proyecto, donde están este archivo y la carpeta `dashboard/`. Instala las dependencias e inicia el tablero.

   ```powershell
   python -m pip install -r dashboard/requirements.txt
   python -m streamlit run dashboard/app.py
   ```

5. Abre la dirección local que muestra Streamlit. Si guardaste la base en otra carpeta, escribe su ruta en **Archivo DuckDB**. Prueba **Regiones de Chile**, **Mundial** y **Demostración de supresión**. Para esta última, la selección inicial muestra Niue el 9 de marzo de 2023.

## Contenido de la entrega

| Ruta | Contenido |
|---|---|
| `notebooks/` | Exploración inicial y cuaderno reproducible de ingesta, calidad, almacén de datos, análisis y modelos. |
| `data/clean/` | `reportes_diarios.parquet` y `reportes_validados.parquet`. |
| `data/warehouse/covid.duckdb` | Base analítica que utiliza Streamlit. |
| `docs/` | `diccionario_datos.md`, `informe_tecnico.pdf` e `informe_comite.pdf`. |
| `dashboard/` | Aplicación, dependencias, instrucciones y capturas del tablero. |
| `contribuciones.md` | Aportes de cada integrante y uso de IA generativa. |

El cuaderno de ingesta descarga los CSV originales en `data/raw/`. Esa carpeta se excluye de la entrega.

## Fuentes

- [Johns Hopkins CSSE](https://github.com/CSSEGISandData/COVID-19)
- [Our World in Data · Vacunación contra COVID-19](https://github.com/owid/covid-19-data/tree/master/public/data/vaccinations)