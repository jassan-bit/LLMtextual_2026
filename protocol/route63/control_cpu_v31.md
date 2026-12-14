# V3.1 · Control previo en CPU del 14 de diciembre de 2026

**E1-ESTRUCTURA-V3-01** · [Revisión evaluada](https://github.com/jassan-bit/LLMtextual_2026/tree/b9071cf803c8611bdaf2ec797a6044e2ded45f78) · [Acta de liberación](release_v31.md) · [Manifiesto congelado](release_v31.json)

Este control documenta la preparación de la campaña. Se mantienen los 261 intentos históricos. No se usaron pesos entrenados, no hubo solicitudes de generación y no se creó ninguna reserva de producción.

## Evidencia comprobada

| Control | Resultado obtenido | Alcance |
|---|---|---|
| Integridad del paquete | 17 de 17 huellas SHA-256 y el identificador conjunto coinciden | El cuaderno verificó la base y los seis archivos de la revisión fijada |
| Panel original | 17 textos normalizados, 17 familias provisionales, 1.097 oraciones, 29 ventanas | Comprobado localmente y en la sesión temporal de Colab. El subconjunto de validación de la tabla completa coincide con las 17 filas del paquete |
| Lecturas | Dos firmas de entrada válidas y 84 coincidencias en 85 decisiones | Cotejo local por versión y dimensión. La firma identifica el texto presentado, sin autenticar al evaluador. B recibió asistencia de IA con exposición a A. Sigue pendiente la adjudicación independiente |
| Archivo cifrado de prueba | 4.128 bytes recuperados del [control público](https://github.com/jassan-bit/LLMtextual_2026/blob/46ba62025567f563cce011a55a4d9772b5826a44/tests/fixtures/v31-synthetic.enc) y descifrados con la clave sintética | Coincidieron el SHA-256 del archivo y los bytes canónicos del contenido. La clave sintética está excluida de producción |
| Pruebas | 30 controles del paquete en Colab, 9 pruebas locales del transporte simulado y 8 del verificador de entrada | Las 9 de transporte forman parte de las 30 del paquete. La simulación incluye recuperación de 87 posiciones y rechazo de duplicados, corrupción, clave errónea y escrituras fallidas |
| Entorno | 13 de 14 versiones coinciden exactamente. PyTorch en CPU es 2.14.1+cpu | El control de generación exige 2.14.1+cu130 y todas las versiones congeladas en la nueva sesión |
| B1 en CPU | 70.620 tokens de entrada, máximo 3.222. Las 29 ventanas admiten 2.048 tokens de salida. Los dos controles de ejemplo y estrés pasaron en 29 de 29 | Revisión, plantilla, mensajes históricos compactos y huella del conjunto V3 comprobados con el tokenizador de Qwen. Cero llamadas al modelo |

## Reproducir el control local

Desde la raíz del repositorio, con Python 3.11 o superior, el [verificador](../../src/v31_preflight.py) comprueba el manifiesto sin ejecutar el código del cuaderno. Las pruebas de cifrado y la verificación de la muestra requieren la dependencia cryptography.

```bash
python -m src.v31_preflight
python -m unittest discover -s tests -p 'test_v31_preflight.py'
python -m unittest discover -s tests -p 'test_v3_github.py'
```

Para repetir el cotejo completo, usar un directorio temporal fuera del repositorio con los originales autorizados y una copia de la muestra sintética del commit indicado. El verificador no accede a la red ni escribe archivos de resultados. Su salida se limita a contadores y a la identidad pública del paquete.

```bash
python -m src.v31_preflight --private "$PANEL_TEMPORAL" --readings --fixture "$MUESTRA_SINTETICA"
```

El argumento opcional `--readings` coteja las dos asignaciones, la firma de los textos, el estado de revisión y los grados. La [auditoría de lecturas](../../src/colab_agreement.py) conserva las comprobaciones detalladas de las citas. Las lecturas se mantienen fuera del flujo de inferencia.

## Pendiente antes de generar

Quedan por comprobar el índice de producción con su relectura en otro proceso y los tokenizadores B2 y B3 en la sesión actual. En un entorno nuevo se deben volver a validar los datos, las revisiones, las plantillas, las versiones y los pesos. La aprobación del uso de A100 para un máximo de 87 solicitudes sigue separada de estas pruebas. Los controles de CPU carecen de resultados semánticos de V3.1 y de efectos medidos sobre la completitud.
