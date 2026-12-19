# Propuesta para aislar el valor de la novedad adversa

Documento de diseño. No se entrenó un clasificador, no se generaron etiquetas ni se estimaron pronósticos. La propuesta requiere validación y congelación antes de la prueba independiente.

## Variable económica y prevención de fuga temporal

Fijar como objetivo principal el cuantil inferior 0,05 del retorno de BTCUSDT en t+1. El 0,01 es secundario. Admitir únicamente textos publicados e indexados antes del cierre UTC de t con la latencia operativa establecida. Cada familia de duplicados entra en su primera versión disponible. Mantener la ventana histórica de 30 días anteriores, sin incluir el día actual, y los archivos emparejados de Qwen y TF-IDF. Documentar cambios de cobertura y preservar la misma población de titulares para ambos.

## Etiqueta automática común

Definir A igual a uno cuando el titular afirme un hecho adverso nuevo o vigente con vínculo explícito con Bitcoin o con infraestructura relevante para su negociación o custodia. Exigir sujeto afectado, acción y mecanismo de daño observables. Registrar por separado restricción de liquidez, insolvencia, pérdida de activos o seguridad y prohibición regulatoria efectiva. Verificar negaciones, restauraciones y si el hecho ya forma parte del contexto anterior.

Un movimiento pasado del precio por sí solo, una opinión pesimista o una amenaza hipotética no activan A. Registrar por separado recuperación, incertidumbre y casos ambiguos. A igual a cero significa que el criterio estricto no se activó y no equivale a ausencia de riesgo. Registrar la tasa de ambigüedad. La regla candidata puede empezar por patrones de entidad, acción y negación idénticos en los dos métodos, sin usar retornos ni el embedding evaluado para decidir la etiqueta. Nunca deducir la dirección a partir de la rentabilidad posterior.

Los vectores existentes sirven para calcular distancias. Una etiqueta de deterioro requiere validación propia sobre titulares. Las calificaciones anteriores de documentos y otras dimensiones no son por sí solas una referencia de este constructo. En desarrollo, contrastar una muestra acotada y estratificada con una referencia independiente disponible o preparada para esa finalidad. Informar precisión, sensibilidad, falsos positivos y negativos, desacuerdo y soporte por medio. Esto no exige revisión manual de cada noticia en producción. Si la etiqueta no se valida, describir el indicador como regla automática experimental y detener las conclusiones semánticas.

## Aislar frecuencia y novedad

Sean \(m_t\) los titulares admisibles, \(A_{it}\) la etiqueta común y \(n^r_{it}\) la novedad del titular con representación \(r\), donde \(r=Q\) para Qwen y \(r=T\) para TF-IDF. Calcular la proporción adversa \(a_t\) y la novedad media diaria \(\bar n_t^r\). La media de productos se descompone exactamente en

$$
\frac{1}{m_t}\sum_i A_{it}n^r_{it}
= a_t\bar n_t^r +
\underbrace{\frac{1}{m_t}\sum_i(A_{it}-a_t)(n^r_{it}-\bar n_t^r)}_{C_t^r}.
$$

El primer término puede aumentar simplemente porque hay más noticias adversas o porque toda la jornada es novedosa. El segundo mide si la novedad se concentra específicamente en los titulares adversos frente a los demás del mismo día. Es una covarianza con denominador poblacional. En un día con ambas clases equivale a \(a_t(1-a_t)\) multiplicado por la diferencia de novedad media entre clases. Puede ser negativo.

Ejemplo aritmético de cuatro titulares, uno adverso. Si todas las novedades valen 0,6, la media de productos vale 0,15 y C vale cero. Si el adverso tiene 0,9 y los otros tres 0,5, se conservan el volumen, la proporción y la media de novedad. La media de productos sube a 0,225 y C a 0,075.

Si todos los titulares son adversos, si ninguno lo es o si solo hay uno, la covarianza vale cero por construcción. En días sin titulares es indefinida. Mantener indicadores comunes de ausencia y de disponibilidad de contraste. Contar días mixtos, concentración por medio y número de episodios independientes antes de adoptar C. Una sucesión de ceros por falta de contraste no implica estabilidad. Si hay poco soporte, no cambiar de indicador después de observar la reserva.

## Comparación primaria propuesta

Ambos modelos deben contener los mismos predictores de mercado, volumen y D, la proporción adversa, las dos novedades medias, los controles comunes de disponibilidad y la covarianza léxica C de TF-IDF. El candidato añade únicamente la covarianza semántica C de Qwen. Esta pregunta es más estrecha que comparar M2-QT con M2-T. Aísla el componente de concentración adversa frente a la mera presencia de noticias adversas y la novedad media de Qwen. Si el número de parámetros excede el soporte, detener el diseño antes de ajustar. No seleccionar variantes por la pérdida del bloque reservado.

Controles de desarrollo propuestos para detectar explicaciones alternativas:

- Permutar las etiquetas dentro de día y medio cuando existan ambas clases. Informar qué fracción permite permutación efectiva. Mantener el número de noticias adversas.
- Inspeccionar por separado titulares que describen pérdidas ya realizadas. Comprobar dependencia con retornos rezagados y variaciones de cobertura. Conservar la prueba de demora adicional de un día.
- Registrar por separado la novedad favorable y la incertidumbre explícita como sensibilidades. Una comparación de signos requiere una prueba directa de diferencia y no dos decisiones de significación separadas.

## Ventana independiente y decisión

Tratar 2024 y las 608 fechas anteriores como desarrollo. Consultar el [plan de reserva anterior](../auditoria_pqr/reserva.md) antes de fijar fechas. Verificar acceso previo a resultados, huellas del panel, periodo, tamaño de muestra, predictores, optimización, regla de actualización, umbral de evidencia y cierre. No presumir que todo periodo posterior a agosto de 2026 sigue intacto. Si la reserva fue explorada, iniciar una nueva ventana prospectiva tras congelar el protocolo.

Mantener las restricciones de CAViaR y el mismo calendario. Evaluar pérdida cuantílica pareada contra el retorno realizado, con intervalos que respeten la dependencia temporal, cobertura, independencia, DQ, cruces y estabilidad por fuente. Una mejora frente al modelo de mercado que no se conserve al incluir el control léxico no permite atribuir la ganancia al LLM. Una mejora puntual con alta incertidumbre debe considerarse inconclusa. Un resultado desfavorable se publica con el mismo detalle.
