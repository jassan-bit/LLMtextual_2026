# Comprobaciones previas a M2

[Revisión bibliográfica y protocolo propuesto](../../../../jbook/representaciones_m2.md)

Desde esta carpeta, con Python 3.11 o superior y NumPy, ejecutar las pruebas independientes del modelo.

```sh
python -m unittest -v test_pooling
python audit.py "$Q18_TOKENIZER"
```

La segunda orden requiere que Q18_TOKENIZER apunte a la revisión local completa del piloto. Lee configuración, cabecera y huellas sin inferencia. Comparar la salida con arquitectura.json.

La función pool recibe estados contextualizados finales de forma lote por longitud por ancho, ya convertidos a float32, y una máscara binaria de tokens del titular. Devuelve dos matrices normalizadas en el orden último token válido y promedio enmascarado. No añade tokens ni crea máscaras. Sus nueve pruebas sintéticas cubren la reducción y el rechazo de entradas inválidas. No prueban la calidad de Qwen ni su contribución al VaR.
