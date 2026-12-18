# Custodia de D1-R1-ADJ-v1

El 18 de diciembre de 2026 se comparó el contenido del respaldo con la revisión ae3a3c35845ad74199aa72bc13062fb4f404df2a de este repositorio. Coincidieron byte a byte 159 de 160 entradas. El único archivo que faltaba en las ubicaciones cotejadas era [LEEME.txt](LEEME.txt), incluido aquí sin cambios.

El ZIP de referencia mide 6 030 486 bytes y tiene SHA-256 `89b02fcb011b9e30b62161f0a37762d45b3c3f0fafd4d90ef8b3ea53bfc72013`. Esta huella corresponde al contenedor original. El repositorio conserva sus componentes distribuidos en las carpetas del proyecto. Los 17 manifiestos internos se comprobaron sobre los archivos del ZIP. La comparación verifica integridad de los archivos. La autenticación de las decisiones individuales requiere las claves correspondientes.

## Ubicación de los componentes

- Los registros cifrados, formularios, manifiestos y actas siguen bajo [results/d1-r1](../). Se conserva la estructura de reading-b y phase3.
- El [sobre RSA](sobre_R1.bin) está en custody. La [confirmación de restauración inicial](restore-confirmation.json) se refiere al respaldo previo a la lectura B.
- La [huella previa](../../../phase3/output/PRE.sha256) y la [rúbrica](../../../protocol/rubrica_v2.md) permanecen en sus ubicaciones originales.
- Los programas de verificación están en [scripts](../../../scripts/). El archivo LEEME describe el uso del paquete original extraído.
- Los asistentes [Respaldo D1](../../../protocol/d1-r1/Respaldo_D1.html) y [Verificar D1](../../../protocol/d1-r1/Verificar_D1.html) corresponden a la custodia inicial. Generar una pareja nueva no abre el sobre anterior.

Las contraseñas, los tokens y el material privado de descifrado se conservan por separado en un gestor seguro. No se publican en GitHub.
