# ¿Se pueden separar Qwen y TF-IDF en M2-LQ?

**Sí, en el diseño lineal para cada persistencia fija.** Al añadir la señal de Qwen a M2-L, el rango pasó de cinco a seis en las 120 matrices históricas. En las primeras ventanas una persistencia elevada deja poco margen para separar ambas señales. La auditoría no mide la mejora de pronóstico ni garantiza una solución cuantílica única.

![Variación residual por mes y persistencia](../results/var_btc_cpu/m2_2025/m2_lq/variacion.svg)

## Pregunta y datos

La [comparación original](caviar_exploratorio.md) sustituyó TF-IDF por Qwen. M2-LQ conservaría TF-IDF y añadiría Qwen para medir su contribución condicional. Se usaron los predictores existentes del 23 de abril de 2024 al 18 de diciembre de 2026, 970 fechas y 11.053 titulares. El diseño contiene intercepto, valor absoluto del retorno rezagado, logaritmo de uno más el volumen, diccionario, dirección TF-IDF (L) y dirección Qwen (Q). L y Q comparten filtro temporal y denominador diario. El único cambio respecto de M2-L sería la sexta columna.

Se evaluaron las 24 historias expansivas anteriores a cada mes desde enero de 2025 hasta diciembre de 2026 (253 a 952 días), con las cinco persistencias del protocolo. El panel completo aporta cinco diagnósticos adicionales. Ningún resultado de 2027 interviene en el cálculo.

## Dependencia de las señales

Sin persistencia, la correlación entre L y Q fue 0,741 en el panel completo y 0,726 tras descontar intercepto, mercado, volumen y diccionario. De los 970 días, 875 tuvieron ambas señales activas y 95 ambas nulas. En 266 de los 875 días activos sus signos difirieron. Al excluir los ceros conjuntos la fracción residual de Q varió de 44,83 % a 44,73 %.

| Persistencia fija | VIF de Q en 970 días | Variación residual de Q | VIF máximo en los 24 cortes |
|---:|---:|---:|---:|
| 0,00 | 2,23 | 44,83 % | 3,00 |
| 0,50 | 2,63 | 37,97 % | 3,70 |
| 0,80 | 3,64 | 27,45 % | 5,95 |
| 0,90 | 4,82 | 20,74 % | 9,02 |
| 0,95 | 6,18 | 16,19 % | 13,72 |

El caso más delicado fue enero de 2025 con persistencia 0,95. Solo quedó el 7,29 % de variación propia. En cambio, los ajustes previos de M2-L y M2-Q escogieron valores de 0, 0,50 y 0,80. Al evaluar el diseño ampliado en esos 48 pares de mes y persistencia, la fracción residual osciló entre 23,01 % y 42,53 %. La persistencia que escogería M2-LQ sigue siendo desconocida.

En las 717 fechas de evaluación, la correlación diaria sin filtro de persistencia fue 0,606 y la fracción residual 62,08 %. Este corte descriptivo omite la calibración inicial. La cifra no debe confundirse con la disponible al comienzo de cada pronóstico. Al excluir las filas de junio de 2024 del panel completo sin persistencia, la fracción subió a 66,97 %. La composición temporal importa. Los 165 diagnósticos de exclusión mensual conservaron las seis dimensiones.

## Qué implica el rango

Para cada persistencia fija, la recursión transforma la matriz original X en H aplicando el filtro inferior triangular con diagonal unitaria. El escalamiento de entrenamiento es no singular y el recorte no altera los valores dentro de esa historia. El filtro conserva el rango exacto aunque puede empeorar el condicionamiento. El número de condición de H con columnas de norma uno varió de 12,04 a 74,82 en las 120 historias. Tras retirar el intercepto filtrado y normalizar los predictores, varió de 2,70 a 7,57.

Sea R(B) el operador que resta la proyección ortogonal sobre las columnas de B. Denotando por h0 el intercepto filtrado y por B las cinco columnas de M2-L, la proporción reportada es

$$
f_Q=\frac{\lVert R(B)h_Q\rVert^2}{\lVert R(h_0)h_Q\rVert^2}=\frac{1}{\mathrm{VIF}_Q}.
$$

El intercepto filtrado deja de ser constante para persistencias positivas. Se eliminó por proyección. El VIF se interpreta aquí como un diagnóstico geométrico. No proporciona por sí mismo errores estándar de regresión cuantílica ni una medida de información predictiva.

La matriz conjunta de ambos cuantiles tiene rango 12 para persistencia fija. El motor genera 34 desigualdades sobre 12 coeficientes y se comprobó un punto estrictamente factible con coeficientes de Q no nulos. El vector de M2-L se puede incorporar fijando a cero los dos coeficientes de Q. El programa ampliado conserva así el modelo restringido. Sigue abierta la identificación de la persistencia, la unicidad del mínimo de pérdida por tramos y la estabilidad de las pendientes en la cola del 1 %.

## Decisión para una evaluación posterior

Es viable comparar M2-LQ con M2-L en una prueba exploratoria pareada. Mantener controles, fechas, restricciones y rejilla. Separar la comparación con selección de persistencia por modelo de una comprobación con persistencia común para distinguir el efecto del texto del cambio de dinámica. Registrar coeficientes, restricciones activas, posibles soluciones alternativas y pérdidas fuera de muestra. No elegir la persistencia a partir del VIF observado.

La auditoría no estimó CAViaR ni generó embeddings. Una segunda implementación reconstruyó la recursión y las proyecciones por descomposición singular. El error máximo frente a los agregados redondeados fue inferior a 0,000000003. Al sustituir Q por una copia de L se detectó falta de rango para las cinco persistencias. La [reserva original](protocolo_var_2027.md) continúa sin modificaciones.

[Código y reproducción](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/m2_lq/README.md) · [Resultados por ventana](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/m2_lq/ventanas.csv) · [Periodos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/m2_lq/periodos.csv) · [Exclusión mensual](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/m2_lq/sensibilidad.csv) · [Persistencias históricas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/m2_lq/persistencias_previas.csv)
