# Diccionario de datos y decisiones de calidad

Fuente: reportes diarios de Johns Hopkins (22-01-2020 a 09-03-2023).
Cada fila corresponde a un registro territorial de un reporte diario.
La fecha de inicio indica cuándo apareció la columna en el encabezado.

| Campo | Tipo en pandas | Origen | Significado o dominio | Desde |
|---|---|---|---|---|
| `province_state` | `object` | Province/State, Province_State | Provincia, región o estado registrado. Puede faltar. | 2020-01-22 |
| `country_region` | `object` | Country/Region, Country_Region | País o entidad con la etiqueta original de JHU. | 2020-01-22 |
| `last_update` | `datetime64[ns]` | Last Update, Last_Update | Fecha y hora de actualización informadas por la fuente. | 2020-01-22 |
| `confirmed` | `float64` | Confirmed | Conteo acumulado de casos confirmados. | 2020-01-22 |
| `deaths` | `float64` | Deaths | Conteo acumulado de fallecidos. | 2020-01-22 |
| `recovered` | `float64` | Recovered | Conteo acumulado de recuperados, cuando se informa. | 2020-01-22 |
| `fecha_reporte` | `datetime64[ns]` | Nombre del CSV | Fecha del reporte diario. | Derivado para todo el período |
| `latitude` | `float64` | Latitude, Lat | Latitud en grados, de −90 a 90. | 2020-03-01 |
| `longitude` | `float64` | Longitude, Long_ | Longitud en grados, de −180 a 180. | 2020-03-01 |
| `fips` | `string` | FIPS | Código territorial de EE. UU. almacenado como texto. | 2020-03-22 |
| `admin2` | `object` | Admin2 | Subdivisión territorial, generalmente un condado. | 2020-03-22 |
| `active` | `float64` | Active | Conteo de casos activos informado por la fuente. | 2020-03-22 |
| `combined_key` | `object` | Combined_Key | Etiqueta territorial compuesta de JHU. | 2020-03-22 |
| `incidence_rate` | `float64` | Incidence_Rate, Incident_Rate | Casos confirmados por cada 100.000 habitantes. | 2020-05-29 |
| `case_fatality_ratio` | `float64` | Case-Fatality_Ratio, Case_Fatality_Ratio | Porcentaje de fallecidos respecto de casos confirmados. | 2020-05-29 |

## Decisiones de calidad

- Se conservan los valores faltantes. Las columnas introducidas durante el período quedan vacías en los reportes que aún no las incluían.
- Se descartaron tres filas repetidas. En Hubei se eliminó una copia idéntica. En New Zealand se conservó la actualización más reciente. En District of Columbia se conservó el registro con 2 fallecidos, en concordancia con la serie histórica de EE. UU.
- Los conteos negativos, las inconsistencias, los retrocesos, las brechas y los saltos se marcan para revisión. Los valores originales se conservan en la tabla validada.
- La exactitud se mide como concordancia entre dos tablas de JHU. Los pares sin datos comparables quedan fuera de ese cálculo.
- El índice de calidad promedia seis dimensiones con el mismo peso. El ranking exige al menos 30 comparaciones de casos y 30 de fallecidos.
