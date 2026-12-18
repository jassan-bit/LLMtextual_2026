# E3.19 · Piloto de Qwen detenido en la extracción

[Protocolo](protocol/registry.md) · [Controles](reports/execution_report.md) · [Costes](reports/budget_report.md) · [Custodia](reports/security_report.md) · [Notebook público](notebooks/E319_Qwen_Pilot.ipynb) · [Código](src/) · [Pruebas](tests/)

**Resultado actualizado.** El primer intento falló por formato. En el segundo, el extractor restringido produjo un prefijo válido pero agotó los 1.536 tokens al escribir el objeto 31. Ninguno de los intentos llegó a la clasificación binaria. La GPU se desconectó y ambos registros se conservaron bajo cifrado. [Diagnóstico completo](reports/execution_report.md) · [Colab E2 utilizado](../../colab/E2_GENERALIZATION.ipynb).

Las [mediciones](tables/cpu.csv) usan los originales bajo custodia y la revisión congelada de Qwen. El entorno de validación de E3.18 se mantiene separado del verificador nativo de Transformers. El programa panel19.py requiere los cinco originales y la caché de archivos oficiales verificados. No se distribuyen esos materiales.

**Corrección posterior a la parada.** Se incorporó generación restringida solo para el extractor. [Comprobaciones en CPU](reports/execution_report.md#corrección-posterior-a-la-parada--solo-cpu). La clasificación binaria sigue usando un forward independiente. No se repitió la solicitud fallida.
