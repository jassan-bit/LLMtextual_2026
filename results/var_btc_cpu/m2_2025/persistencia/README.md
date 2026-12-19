# Persistencia financiera y señal textual

[Informe](../../../../jbook/persistencia_llm.md) · [Descomposición](descomposicion.csv) · [Dos órdenes y Shapley](orden.csv) · [Gemma en 91 días](factorial_gemma.csv) · [Resumen por periodos](grupos.csv) · [Omisión de meses](omision.csv)

![Contribución de texto y persistencia](interaccion.svg)

## Reproducción

Partir de la revisión 6db4064271bd6f81247b2de3b1c8ce0b57a9f1f5. En una carpeta privada reunir market.csv, cierres.csv, BTC_transicion_20260901_20261218.zip, CAViaR_BTC_exploratorio_717.npz, privado_tres.npz y BTC_ASX_717.npz. Se comprueban las huellas, el calendario y la igualdad de pronósticos en días de persistencia coincidente. No se usan pesos ni se invocan optimizadores. Definir D como ruta absoluta de esta carpeta en una copia de trabajo con los archivos de regimen, tres y comparacion_asx. Se usaron Python 3.12, NumPy 2.3.5, pandas 2.2.3 y Matplotlib 3.10.8.

~~~bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$D/analizar.py"
python "$D/orden.py"
python "$D/verificar.py"
python "$D/figura.py"
~~~

Se regeneran los CSV y el SVG en la carpeta del código y una vista PNG en el directorio de trabajo. El verificador emplea índices circulares directos y una segunda expresión de la pérdida. Revisa 324 filas y 36 contrastes de la [comparación archivada](../comparacion_asx/README.md).

## Lectura de los archivos

La referencia B es la pérdida del TF-IDF asimétrico con su propia persistencia. Las cifras aporte_pp dividen diferencias de pérdida por B acumulada en las 717 fechas y multiplican por 100. Los intervalos se calculan con el denominador de cada réplica. delta_QL conserva las diferencias medias sin normalizar. Los aportes son aditivos. No equivalen a ganancias relativas calculadas con distintas bases.

- En descomposicion.csv, texto_comun compara BASE del LLM con B. seleccion mide el paso de BASE a AS del LLM. total suma ambos. texto_alternativo compara dos FIJO con el calendario del control simétrico. interaccion_rho resta ese contraste de texto_comun. texto_simetrico mide el ahorro al añadir el LLM a SIM. interaccion_asimetria es texto_alternativo menos texto_simetrico. asimetria_control mide el paso de SIM a FIJO en TF-IDF. persistencia_control mide el paso de FIJO a AS en TF-IDF. cambio_global suma los dos últimos términos y total.
- En orden.csv se cambia primero la señal o primero el calendario de persistencia de cada LLM. interaccion_seleccion es texto_despues menos texto_primero. Los valores Shapley promedian ambos órdenes. Para Qwen y Llama los calendarios coinciden y el término de selección vale cero por construcción.
- En grupos.csv y orden_gemma.csv, ganancia_grupo y en_grupo usan la pérdida de referencia del subgrupo. Los cortes por año, selección de Gemma y diferencia de calendarios son particiones separadas. meses.csv contiene contribuciones mensuales. omision.csv excluye de la evaluación un mes a la vez y recalcula el denominador sin cambiar las historias de entrenamiento. factorial_gemma.csv reúne las cuatro celdas del contraste en los meses discordantes.
