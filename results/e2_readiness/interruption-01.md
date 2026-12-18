# E2 · Interrupción durante la reserva

17 de diciembre de 2026, hora de Colombia. Ejecución retrospectiva del diseño B. Código fijado en 43c4642d24610b971994d09473c3dcb527c7528a. Recuento por metadatos en la rama e2-archivo al commit 5353c6db813802e65d6e3ac533e18a09a21dec2d. Sin apertura de predicciones ni comparación con referencias.

- A100-SXM4 de 40 GB, Python 3.13.18 y PyTorch 2.14.1+cu130. Registro de prueba cifrado escrito y recuperado. Verificaciones de entrada y tokenización previas superadas para los tres modelos.
- Colab mostró 441,01 unidades al inicio y 439,15 tras liberar la sesión, a una tarifa indicada de 9,59 por hora. Diferencia observada de 1,86 unidades, sujeta a liquidación. Límite acumulado de 95. Recalcular consumo previo antes de cualquier asignación posterior.
- Qwen V4-B1 tiene nueve pares de reserva y resultado, seguidos por una reserva sin resultado. Llama y Gemma sin generación. No hay resúmenes finales ni cierre.
- Traza de Colab en src/e2/session.py, run línea 141, once línea 59, create línea 51, RuntimeError «write not verified». La llamada a generate de la línea 60 no se alcanzó en esta reserva. La comprobación posterior en GitHub confirma la existencia de la reserva y la ausencia de su resultado. La excepción no permite distinguir el estado HTTP de una discrepancia de relectura.
- La sesión se liberó. No se repitió ninguna inferencia ni se borró, reemplazó o completó artificialmente ningún registro. El lanzador rechaza la reanudación automática por la condición de la línea 56. El tratamiento extraordinario de la reserva requiere decisión expresa antes de continuar. Mantener la misma edición, presupuesto acumulado y trazabilidad.
