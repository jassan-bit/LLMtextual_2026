# Historial de decisiones

## 12 de diciembre de 2026 · segunda parte

Preparado por el asistente para Jassan Alberto Arteta Chavarro. La validación del tutor no se ha realizado. La línea de partida es f0f218a71848bf8a6d7781bb120678a807b04cfe. El commit 652a874a28561a88ae99ff8011daed72632c2c89 fija las listas y huellas de insumos. Los cálculos de desarrollo se registraron en 795be8b710f6e2477d7ab51272dc73ca38fe1fab.

| Cambio propuesto | Motivo | Efecto |
|---|---|---|
| Reservar julio–octubre de 2024 dentro de Fit | Obtener una validación separada de Cal sin cambiar el calendario original | 76, 17 y 7 documentos ingleses para ajuste, validación y calibración |
| Mantener primera versión inglesa y retirar revisiones del panel principal | Evitar repetición de historias | 51 y 35 historias en las dos listas reservadas |
| Medir ocho tokenizadores abiertos y etiquetar cinco escenarios de referencia | Faltan accesos a Llama y Gemma | Comparabilidad técnica parcial y sin generación |
| Instrucción de sistema fija para Granite | La plantilla incorpora el reloj actual por defecto | Eliminar fecha cambiante de entrada, registrar excepción |
| Una oración común entre ventanas | Desbordamiento de M9 | Mayor presupuesto. Faltan anotaciones de suficiencia |
| Umbral 0,90 de Jaccard para revisión | Separación de revisiones conocidas en ajuste | Orienta inspección, sin fusiones automáticas entre dos historias |
| Mantener 0,02 provisional y sensibilidad | No se conoce costo económico real | Recalibrar potencia con piloto separado antes de abrir prueba |

El inventario y el diagnóstico de IA ya se habían inspeccionado antes del registro interno. Toda modificación futura requiere nueva entrada fechada, responsable, evidencia previa disponible, motivo, impacto y decisión de repetir o declarar exploratorio el análisis. No sobrescribir una decisión previa.

## 12 de diciembre de 2026 · tercera parte

Se parte de main df0ede4772dde911e6f28d263e9e6218b02493db. Se comprobaron las 189 rutas anteriores y los ocho insumos originales. El custodio de la investigación es Jassan Alberto Arteta Chavarro. La implementación y lectura de tablas tuvieron asistencia de IA. No se atribuye una revisión a personas que no la efectuaron.

| Decisión | Motivo y alcance | Evidencia |
|---|---|---|
| Retener B1–B3 como propuestas | No se demostró elegibilidad bibliográfica de las tres versiones. La lectura anónima de B2 y B3 devolvió 401. | [Criterios](review/criteria.md), [matriz](review/matrix.csv) y [enmienda no activada](review/amendment.md) |
| Ejecutar solo el diagnóstico de B1 en validación | Pesos públicos con huella verificada. No se activan sustituciones. | [Plan local](pilot_e1.json), definido antes de generar y registrado en Git durante la ejecución en 4d55b2226f7f86b1eb43e3fc4909ee45bd3dc366 |
| Mantener 29 ventanas y repetir un lote de tres entradas | El plan del EDA permite evaluar el contrato sin introducir una ventana distinta después de observar salidas. | Reserva de 1.024 tokens. Se vuelven a comprobar las ventanas comunes cuando estén disponibles los tres tokenizadores. |
| Proponer doble lectura de 23 casos de ajuste y 17 de validación, más cinco prácticas de ajuste | Medir el acuerdo y cubrir toda la validación. No representa prevalencia natural. | [Instrucciones para lectores](annotation/README.md). Comprobar episodios compartidos antes de distribuir. |
| Añadir recuento exploratorio de delimitadores y nombres de campo | Tras observar el formato de las primeras respuestas se incorporó un diagnóstico textual sin reparar ni regenerar. | [Evaluador técnico](../src/pilot_replay.py). Las 29 ventanas principales incumplieron el formato. |
| Conservar la reserva conjunta | El piloto es de desarrollo y se conoce la respuesta de B1. Cualquier rediseño es exploratorio hasta su confirmación en material independiente. | Ninguna inferencia de esta etapa corresponde a 2025 ni a 2026. |

El código del evaluador y los notebooks iniciales se conservaron en 53dc3f57efcba55ebee056014dea2d8ebf2adb5f. El registro no supone aprobación académica ni prerregistro externo. No se contratan API ni se difunden los textos o respuestas originales.

## 13 de diciembre de 2026 · Ruta 6.3 y control de ocurrencias

Responsabilidad del proyecto de Jassan Alberto Arteta Chavarro. Implementación y comprobaciones asistidas por IA. Sin atribución de aprobación académica, segunda lectura o autorización de cómputo.

Se partió de main en 99701a9bc929d28e401deeb035a8bf46db3c2e24. Se revisaron los capítulos 12–13, 15–17, 27–30 y 34–45, el artículo, los instrumentos y los evaluadores. La sección 6 del artículo describe un marco anterior de 91 familias Optech y 19 DOJ. El plan documental actual distingue 76 de ajuste, 17 de validación y 7 de calibración. No se suman los marcos ni se transfiere una puntuación. No se editó el manuscrito.

La decisión de retener S precede al cálculo ilustrativo de F1 por ocurrencias. E1-6.3-occ-v1 documenta una extensión exploratoria posterior al piloto de B1. El uso de dict.fromkeys en merge y de conjuntos en one_to_one borra multiplicidades. Se conserva esa serie histórica. Se evalúan copias locales y solapamientos por separado. Las plantillas de lectura incluyen un anexo fuera del contrato v2. La comprobación léxica usó el CSV con la huella de input_hashes.sha256 y la lista admisible de 100 versiones de desarrollo. Las referencias humanas, los episodios negados y la independencia económica continúan pendientes. Las reservas permanecen cerradas.

Se verificaron el [evaluador y los derivados](https://github.com/jassan-bit/LLMtextual_2026/commit/d884d038cb6a279f0ed67cf0a4d108d30d14661d) y los [cuadernos 21–25](https://github.com/jassan-bit/LLMtextual_2026/commit/a4940695653db3a4d264fca849ec67e0f941ff94). Se comprobó la ruta desactivada del cuaderno manual sin llamar a modelos, sin pesos y sin GPU. El plan de formato compacto, presupuesto y almacenamiento es una propuesta pendiente de autorización.

## 13 de diciembre de 2026 · Parte 5 · E1 preliminar

Revisión preparada para Jassan Alberto Arteta Chavarro. Sin atribuir aprobación al tutor. La rama main partía de ac5dd21fda75e63cc06ce912c3ca6f44938ee21f, correspondiente a la edición privada 5. Se conservan protocolo, candidatos de E2, artículo y planes de E3. La revisión 29e3b42576c1e0a6bbba5c4f94bf05369a3ec37b fija los cálculos de esta ampliación.

- Se compararon los derivados de validación con sus huellas y los resultados de la ruta. El recuento no permite reconstruir respuestas brutas. Las 17 historias no acreditan familias económicas independientes.
- Se mantuvieron S, micro-F1 diagnóstico, α familiar de 0,05, δ provisional de 0,02, 10.000 remuestras, semilla 1701 y Holm. La planificación normal, la enumeración de Wilcoxon y TOST son ejercicios. Se ha comprobado la existencia de las revisiones en los metadatos públicos, sin acceso nuevo a pesos.
- Las simulaciones ficticias se añadieron después de observar el fallo técnico de B1. El segundo barrido de 1.000 a 3.000 familias responde a la potencia insuficiente del primero. El escenario temporal aconseja recalibrar el contraste antes de cerrar el diseño. No se altera la evaluación con base en resultados de reserva.
- La matriz documental reconoce el trabajo disponible y deja abierta la selección. Se mantienen las dos reservas cerradas y la obligación de pedir autorización antes de cualquier inferencia. La posible comparación de dos condiciones de B1 solo estudiaría el formato.


## 13 de diciembre de 2026 · Piloto técnico de Colab

Jassan autorizó una única campaña de validación de hasta 174 solicitudes, en la A100 de su plan, sin compras ni cambios de licencia. Una celda temporal de Colab invocó el paquete de la revisión d8b7a3e6841b25f9ab7bf6bff2409221c5335a70. El dispositivo observado fue NVIDIA A100-SXM4-80GB. Los tres accesos y las 174 longitudes se comprobaron antes de generar. El registro se crea directamente en el repositorio privado. La sesión de GPU conserva los textos y las salidas literales temporalmente. Las particiones reservadas se mantienen cerradas.

La plantilla de lectura original exigía tres dígitos tras la plaza. Los códigos generados por la asignación usan dos. Se corrigió el control sin cambiar casos, lectores, rúbrica, orden ni grados. La nueva vista local reúne los 17 boletines de cada plaza con sus anclas de decisión. El análisis posterior de fallos usa categorías cerradas sin recuperar respuestas mal formadas ni hacer nuevas llamadas. La comparación de formato es exploratoria.

## 13 de diciembre de 2026 · Cierre del piloto

Transformers rechazó SDPA en la carga de Gemma, después de reservar B3 original. Se verificaron los 116 intentos de B1 y B2 y cero archivos de intento, salida o escritura parcial de B3. El mismo ejecutor mantuvo la reserva, activó atención eager para Gemma y conservó el ajuste anterior para B1 y B2. Se aplicó el cambio en ambas instrucciones de B3 sin repetir inferencias. El cambio limita la comparación de recursos. La [auditoría](../results/colab/E1-COLAB-VALIDACION-01/audit_a100.json) cotejó 174 huellas y los registros completos con sus derivados. El cuaderno de la rama principal pasa a modo de consulta. Se conserva el procedimiento en los módulos y en el historial.

El filtro de prefijos se elaboró tras observar errores de formato y se comprobó solo con casos artificiales. Se mantiene fuera de la comparación. La capacidad de los modelos para seguir una restricción explícita en la decodificación queda abierta. Subsiste el requisito de una ronda humana independiente. Las anotaciones asistidas por una síntesis previa deben identificarse y verificarse con el original.
