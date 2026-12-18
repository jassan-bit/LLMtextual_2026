# E3.19 · Piloto de Qwen y extracción por identificadores

[Protocolo](protocol/registry.md) · [Controles](reports/execution_report.md) · [Costes](reports/budget_report.md) · [Custodia](reports/security_report.md) · [Notebook público](notebooks/E319_Qwen_Pilot.ipynb) · [Código](src/) · [Pruebas](tests/)

**Resultado actualizado.** El primer intento falló por formato. En el segundo, el extractor restringido produjo un prefijo válido pero agotó los 1.536 tokens al escribir el objeto 31. Ninguno de los intentos llegó a la clasificación binaria. La GPU se desconectó y ambos registros se conservaron bajo cifrado. [Diagnóstico completo](reports/execution_report.md) · [Colab E2 utilizado](../../colab/E2_GENERALIZATION.ipynb).

Las [mediciones](tables/cpu.csv) usan los originales bajo custodia y la revisión congelada de Qwen. El entorno de validación de E3.18 se mantiene separado del verificador nativo de Transformers. El programa panel19.py requiere los cinco originales y la caché de archivos oficiales verificados. No se distribuyen esos materiales.

**Corrección posterior en CPU.** El [extractor](src/pilot19.py) devuelve cinco listas de identificadores. [Python recupera las citas](src/panel19.py) y las incorpora a cada decisión independiente. La cota de 1.222 tokens para estos cinco documentos deja 314 posiciones de margen bajo el límite de 1.536. Se verificaron 505 citas en casos sintéticos. Se cargaron los pesos, pero la verificación de GitHub detuvo el tercer intento antes de la primera inferencia. Se obtuvieron 0 de 25 pares de logits. [Verificación y criterios de revisión](reports/execution_report.md).
