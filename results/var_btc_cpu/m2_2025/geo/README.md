# Auditoría geométrica y semántica en CPU

[Informe científico](../../../../jbook/auditoria_geometrica.md) · [Referencias](referencias.bib) · [Versiones y huellas](registro.json)

Se verificaron 11.053 titulares y 970 fechas. Hay vectores recuperables de Llama y Gemma y una serie diaria de Qwen. No se imputan vectores. Las figuras fig01 a fig12 están en PDF y SVG. Para revisar las tablas públicas, con las versiones de registro.json, ejecutar desde esta carpeta:

```bash
python verificar.py
```

Para recalcular, trabajar desde una carpeta privada externa al repositorio con los archivos históricos Titulares_BTC_11053.zip, M2-LL.npz, M2-LG.npz, M2-LL.csv, M2-LG.csv, lectura_temporal_btc.txt y BTC_transicion_20260901_20261218.zip. Definir GEO como ruta absoluta a esta carpeta de código en una copia de trabajo con la carpeta hermana tres intacta. No se requiere acceso a modelos ni conexión de red. Las salidas agregadas se escriben junto al código. Ejecutar en orden, con las aserciones activas.

```bash
export OPENBLAS_NUM_THREADS=2
python "$GEO/run.py"
export OPENBLAS_NUM_THREADS=1
python "$GEO/semantic.py"
python "$GEO/contrastes.py"
python "$GEO/figuras.py"
python "$GEO/verificar.py"
```

El registro original se generó con la opción --registro. Puede haber pequeñas diferencias de redondeo entre bibliotecas BLAS. Las huellas corresponden a los archivos publicados. No se distribuyen los datos privados necesarios para repetir el cálculo desde cero.

- audit.py y run.py verifican entradas y reconstruyen las señales. integridad y series documentan el alcance. X es el promedio normalizado, R el residuo de formato, Y el residuo normalizado. espectro, rango y local describen la dimensión. geometria incluye las PCA en X e Y, eje y filtro en Y y controles identidad.
- cohorte.py reproduce la exclusión y el muestreo históricos de adversa, presion y presion_validacion. semantic.py calcula semantica y marcadores. En dilucion, D y U significan deterioro y avance vigentes, B y A expectativas bajistas y alcistas. Las celdas vacías de AUC orientada indican una comparación sin eje orientado.
- etapas descompone la variación. agregacion compara seis reglas en días activos. contrastes.py genera atenuacion e incertidumbre con 5.000 remuestreos por fecha exclusivamente semánticos.
- figuras.py calcula costes teóricos y traza figuras con los CSV públicos. verificar.py contrasta las identidades y los archivos vectoriales.

![Dirección financiera](fig08.svg)
