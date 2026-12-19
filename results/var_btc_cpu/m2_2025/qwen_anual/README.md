# Aporte anual de Qwen al VaR de Bitcoin al 99 %

[Informe](../../../../jbook/qwen_anual.md) · [Intervalos](bootstrap.csv) · [Fuentes](medios.csv) · [Cobertura](cobertura_mensual.csv) · [Meses](meses.csv) · [Grupos](grupos.csv) · [Composición](composicion.csv) · [Sensibilidad](sensibilidad.csv) · [Concentración](concentracion.csv)

![Concentración temporal](concentracion.svg)

## Reproducción en CPU

Usar las dependencias de la revisión a97691b3b460b4982763e34a8d55b01dfea92aac. En un directorio privado reunir los insumos del [análisis de persistencia](../persistencia/README.md) y Titulares_BTC_11053.zip de la [comparación de LLM](../tres/README.md). Definir D como la ruta absoluta de esta carpeta de código. Python 3.12, pandas 2.2.3, NumPy 2.3.5 y Matplotlib 3.10.8. Los lectores comprueban huellas, calendario, volumen y equivalencia de persistencia. No se necesitan pesos ni optimizadores.

~~~bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$D/analizar_q.py"
python "$D/verificar.py"
python "$D/figura.py"
~~~

Se regeneran los agregados y el SVG junto al código. La vista PNG se crea en la carpeta privada. El verificador compara los resultados anuales con los archivados y reproduce nueve intervalos mediante multiplicidades de remuestreo y otra expresión de la pérdida.

## Convenciones

El día corresponde al pronóstico, un día después de publicar. En grupos y meses, ganancia divide el ahorro por la pérdida de TF-IDF en el subconjunto y aporte_pp por la pérdida anual. En sensibilidad, ganancia se recalcula con los días restantes. En concentracion se omite la intersección entre el grupo y los dos mayores ahorros de 2026. Se conserva cada pronóstico sin cambiar su historial.

En medios y cobertura_mensual, modales cuenta titulares con alguna expresión del filtro prospectivo original, que admite falsos positivos. Los seis diccionarios de analizar_q.py son posteriores y descriptivos. Se busca una coincidencia de palabra o expresión en al menos un titular que atraviesa ese filtro. El grupo corporativo recoge Strategy, MicroStrategy, Saylor, términos de tesorería y lenguaje corporativo, con posible ambigüedad de la palabra inglesa strategy. Los temas pueden coexistir y los días con presencia de distintas fuentes también. No se aíslan noticias individuales ni se certifican acontecimientos externos.

En composicion, cada partición se analiza por separado. Para cada grupo, w es su fracción de pérdida anual del control y g su ganancia relativa porcentual. Si aparece ambos años, la brecha w26·g26 − w25·g25 se separa en cambio de peso por ganancia media y cambio de ganancia por peso medio. Si falta un año, se registra el aporte firmado completo en exclusivo. La composición incluye la gravedad de las pérdidas del control. No representa solo cambios de frecuencia ni un efecto causal. Los grupos de volumen son 0–5, 6–10, 11–20 y más de 20 titulares. Los campos vacíos corresponden a grupos ausentes. Las diferencias de hasta 10⁻¹² se tratan como empates únicamente al contar días de mejora.
