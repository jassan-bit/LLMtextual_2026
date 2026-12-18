# E3.19 · Piloto de Qwen y extracción por identificadores

[Protocolo](protocol/registry.md) · [Controles](reports/execution_report.md) · [Costes](reports/budget_report.md) · [Custodia](reports/security_report.md) · [Notebook público](notebooks/E319_Qwen_Pilot.ipynb) · [Código](src/) · [Pruebas](tests/)

**Piloto completado.** Qwen2.5-1.5B-Instruct completó 5 extracciones y 25 decisiones binarias con P3. La auditoría en CPU confirmó los 25 pares de logits. Hubo 21 decisiones positivas y 4 negativas. Seis positivas carecían de cita del extractor. P3 también recibió el texto completo. Falta contrastar las decisiones con la referencia humana para identificar errores. [Informe y tabla agregada](reports/execution_report.md).

**Antecedentes.** El primer intento falló por formato. En el segundo, el extractor restringido produjo un prefijo válido pero agotó los 1.536 tokens al escribir el objeto 31. Ninguno de los intentos llegó a la clasificación binaria. La GPU se desconectó y ambos registros se conservaron bajo cifrado. [Diagnóstico completo](reports/execution_report.md) · [Colab E2 utilizado](../../colab/E2_GENERALIZATION.ipynb).

Las [mediciones](tables/cpu.csv) usan los originales bajo custodia y la revisión congelada de Qwen. El entorno de validación de E3.18 se mantiene separado del verificador nativo de Transformers. El programa panel19.py requiere los cinco originales y la caché de archivos oficiales verificados. No se distribuyen esos materiales.

**Corrección posterior en CPU.** El [extractor](src/pilot19.py) devuelve cinco listas de identificadores. [Python recupera las citas](src/panel19.py) y las incorpora a cada decisión independiente. La cota de 1.222 tokens para estos cinco documentos deja 314 posiciones de margen bajo el límite de 1.536. Se verificaron 505 citas en casos sintéticos. Se cargaron los pesos, pero la verificación de GitHub detuvo el tercer intento antes de la primera inferencia. Ese tercer intento produjo 0 de 25 pares de logits. El cuarto completó los 25. [Verificación y criterios de revisión](reports/execution_report.md).
