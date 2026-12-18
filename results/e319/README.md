# E3.19 · Registro previo del piloto de Qwen

[Protocolo](protocol/registry.md) · [Controles](reports/execution_report.md) · [Costes](reports/budget_report.md) · [Custodia](reports/security_report.md) · [Notebook público](notebooks/E319_Qwen_Pilot.ipynb) · [Código](src/) · [Pruebas](tests/)

El objetivo es comprobar la detección de evidencia financiera en cinco documentos y 25 posiciones. Esta entrega registra la preparación antes de la primera inferencia. No presenta resultados predictivos. Los controles de acceso, almacenamiento remoto, referencia humana, supervisión efectiva y apagado son obligatorios para ejecutar. El notebook verifica la integridad sin credenciales ni activación automática.

Las [mediciones](tables/cpu.csv) usan los originales bajo custodia y la revisión congelada de Qwen. El entorno de validación de E3.18 se mantiene separado del verificador nativo de Transformers. El programa panel19.py requiere los cinco originales y la caché de archivos oficiales verificados. No se distribuyen esos materiales.
