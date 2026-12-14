# Controles históricos para el contraste de V3.1

El 14 de diciembre de 2026 se reprodujo el [diagnóstico de V2](diagnostic.json) con las 87 respuestas archivadas, los 17 boletines originales y las dos lecturas. El archivo reconstruido coincidió byte por byte con el publicado. Su SHA-256 es `4f9d8ddd6989bcfdda8b625dee27f3cd9c149ca43f7b764d11921250a72190eb`. El [resumen para comparación](historical_v31.json) reúne las nueve condiciones históricas. Este corte excluye las observaciones de V3.1.

## Costo de completar un boletín

Los tiempos incluyen los intentos fallidos en el numerador. El costo a tarifa constante de 13,1 unidades por hora excluye carga, escritura e inactividad. Los campos vacíos del resumen indican que falta denominador o soporte. Por ejemplo, Llama genera más tokens por segundo que Gemma en V2, pero el costo de completar un boletín queda indefinido para Llama.

| Modelo en V2 | Tiempo de generación (s) | Documentos completos | Segundos por completo | Unidades estimadas por completo |
|---|---:|---:|---:|---:|
| Qwen | 873,05 | 1 | 873,05 | 3,177 |
| Llama | 528,73 | 0 | Indefinido | Indefinido |
| Gemma | 415,56 | 16 | 25,97 | 0,095 |

## Qué significa el 78 % de Gemma

La coincidencia con cada lectura se calcula sobre las cinco dimensiones consolidadas de 17 boletines. En V2, Gemma produjo 80 decisiones evaluables y 5 inválidas. De los 50 ceros emitidos, 39 correspondían a evidencia insuficiente según cada lectura.

| Medida de Gemma V2 | Lectura A | Lectura B |
|---|---:|---:|
| Exactitud en las decisiones válidas | 19/80 (23,75 %) | 20/80 (25,00 %) |
| Exactitud con los fallos incluidos | 19/85 (22,35 %) | 20/85 (23,53 %) |
| Referencias NE entre los ceros emitidos | 39/50 (78,00 %) | 39/50 (78,00 %) |
| Ceros entre todas las referencias NE | 39/62 (62,90 %) | 39/63 (61,90 %) |

Para el contraste de evaluabilidad se deben mostrar ambos cocientes junto con los inválidos. Una disminución del número de ceros podría deberse a una pérdida de cobertura. Los promedios por clase sobre el soporte observado indican cuántas clases aportan datos. La exactitud balanceada de cinco clases carece de soporte en el panel actual. La lectura B contó con asistencia de IA y exposición a A. El acuerdo entre lecturas no adjudica los casos.

## Reproducción en CPU

Desde la raíz, usar la primera orden con los tres archivos de entrada autorizados fuera del árbol de trabajo. El resumen de la segunda parte se reproduce únicamente con agregados públicos.

```bash
python -m src.v3_diagnostic "$PANEL_TEMPORAL" --output "$SALIDA_TEMPORAL"
cmp "$SALIDA_TEMPORAL/diagnostic.json" results/diagnostics/e1_v3/diagnostic.json
python -m src.v31_reference > "$SALIDA_TEMPORAL/historical_v31.json"
cmp "$SALIDA_TEMPORAL/historical_v31.json" results/diagnostics/e1_v3/historical_v31.json
python -m unittest discover -s tests -p 'test_v31_reference.py'
```

Los [contrastes prospectivos](../../../protocol/route63/contrastes_v31.md) exigen pares de documentos y registros completos. Los totales de esta tabla por sí solos no permiten calcular las discordancias de McNemar.
