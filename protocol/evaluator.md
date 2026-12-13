# Recalcular sin inferencia

El archivo de solicitudes públicas conserva estados técnicos por ventana, hashes, tiempos y conteos. La prosa, las respuestas originales y las frases justificativas quedan en el entorno autorizado. Para reproducir las tablas empíricas basta `python -m src.pilot_replay`. Por separado, `python -m src.pilot_replay --raw` verifica la salida original cuando se dispone de data/val_B1.jsonl y el corpus correspondiente. Nunca corrige respuestas. La extracción literal y la adjudicación son operaciones distintas.

## Comparación con referencia

Utilizar `python -m src.pilot_metrics archivo.json` sobre una copia privada con claves `gold` y `systems`. La primera es una lista de referencias adjudicadas. La segunda asocia B1, B2 y B3 a listas de predicciones por versión. Para una predicción individual se permite una sola clave. Cada archivo representa una corrida. La bandera opcional `--block 4` activa la sensibilidad temporal. El ejemplo didáctico de tests/test_pilot.py permite verificar el contrato sin realizar inferencia.

- Campos comunes por fila: id, group, stage, date, text_hash, grades. La fecha es el corte UTC en orden ISO. Stage debe ser validation. El orden de las filas no importa. Se exige la misma versión, grupo, partición y huella. Si falta una predicción, registrar explícitamente su fallo con el símbolo ⊥. No eliminar el documento.
- Grades contiene cinco cadenas en orden M, C, L, R, U. Las referencias aceptan NE, 0, 1, 2 y 3. La lista de salida añade ⊥ ante fallos técnicos o de validez. Una referencia pendiente impide calcular el resultado completo.
- Support es una lista de cinco indicadores por predicción. Usar true solo para grado con procedencia y respaldo semántico aprobados, false si se revisó y falló y null para lo que aún no se revisó o no aplica. No asignar false automáticamente cuando no hubo revisión. La métrica primaria queda pendiente si falta un juicio necesario.
- Events contiene tuplas de cinco campos por versión en orden actor, evento, exposición, dimensión y grado. Se comparan identificadores canónicos congelados e igualdad exacta. Una lista vacía indica que no hay tuplas. Un campo ausente significa que el F1 de eventos no puede calcularse. Claims contiene veredictos revisados entre respaldada, contradicha e insuficiente.
- La salida contiene conteos por clase y matrices con filas NE, 0, 1, 2, 3 y columnas en el mismo orden más ⊥. Cada F1 se calcula por clase y luego se promedia entre cinco si todas están definidas. Una clase sin verdaderos ni predichos deja el macro-F1 sin estimar. No se supone que un cociente indefinido equivalga a cero.

La configuración vigente tiene una corrida determinista y un control de estabilidad, sin combinar predicciones. Una futura condición estocástica tendrá su propio plan. La ejecución del ejemplo artificial valida aritmética y emparejamiento. El ejemplo no proporciona evidencia sobre el desempeño real de los tres modelos.
