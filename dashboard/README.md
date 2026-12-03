# Tablero de la Sala de crisis COVID-19

Descarga `data/warehouse/covid.duckdb` desde Colab. Si lo colocas en esa misma ruta dentro del proyecto, el tablero lo encontrará automáticamente. También puedes indicar su ruta en la barra lateral.

Desde la carpeta que contiene `dashboard`, ejecuta:

```powershell
python -m pip install -r dashboard/requirements.txt
python -m streamlit run dashboard/app.py
```

Pruebas para la grabación:

1. Selecciona **Regiones de Chile** y **Chile / Biobio**. Usa del 20 de enero al 28 de febrero de 2022.
2. Selecciona **Mundial** y comprueba que se actualicen el mapa y el ranking. El mapa mundial se limita a etiquetas de JHU con reportes sin desglose.
3. Selecciona **Demostración de supresión**. Se abre un territorio y un día en que se aplicó la regla.

Los KPI suman los valores visibles. Si hay días sin dato o con supresión, la tarjeta lo indica. La alerta se calcula con la serie visible del territorio seleccionado. Si faltan tasas para evaluar los dos días, el tablero muestra «No evaluable».
