# Separar horizonte y dirección

Piloto exploratorio sobre datos ya revisados. Conservar el puntaje direccional original y todas sus transformaciones. Sin retornos, ajustes del LLM, CAViaR ni reserva. Aplicar en CPU.

1. Ajustar únicamente en 2024. Tomar marcadores modal y past del protocolo previo como supervisión débil. Usar los mismos dos medios de calibración, con igual peso por medio y clase. En Qwen y TF-IDF proyectar sobre la diferencia media de centroides prospectivo menos realizado. Umbral en el punto medio de ambos centroides agregados. Sin búsqueda de parámetros. No imponer ortogonalidad.
2. Comparar con modal en los 116 claros de la muestra principal. Examinar sensibilidad, precisión, especificidad, F1, exactitud balanceada y AUC. Remuestrear fechas emparejadas 5.000 veces. Para recomendar avance exigir mejora de exactitud balanceada frente a modal con límite inferior positivo, sin reducir precisión y con sensibilidad superior en ambos años. Comparar también con TF-IDF. Separar estratos por año, polaridad, medio, ausencia de marcadores y complemento enriquecido. Registrar mixtos e insuficientes fuera de la evaluación binaria.
3. Medir el acierto conjunto con la dirección original a umbral cero como diagnóstico. Cuantificar el error de tratar como expectativas los deterioros vigentes y la recuperación de expectativas bajistas. Las lecturas son internas. No validar predicción de retornos.
4. Dividir la suma diaria de presión original por horizonte con un denominador común de titulares por día. Comprobar reconstrucción, cobertura y correlación. Los días sin titulares quedan ausentes. No interpretar puntuaciones como probabilidades. Publicar solo agregados y código.

