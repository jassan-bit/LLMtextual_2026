# Tres modelos base · cierre del diseño antes de E2

**17 de diciembre de 2026.** El investigador aprobó CLEAN como panel principal y conservar los otros cuatro. La aprobación se limita al diseño. No habilita la segunda lectura, consumo, inferencias ni selección. La base de la enmienda es 99da7d4dbeea04afab3c991f1c13c2db99ffe3b9. Prevalecen [la política](policy.json), [el manifiesto](frozen.sha256) y las hipótesis originales de [E2](../e2/README.md). Los resultados D1 están pendientes.

## Auditoría E1

[Historial](../../results/e2/history.csv) · [Resumen recalculado](../../results/baselines/summary.csv) · [Por dimensión](../../results/baselines/development.csv) · [Matrices originales](../../results/diagnostics/v4b/closed/matrices.csv).

Las seis condiciones por modelo fueron V1 original, V1 compacto, V2, V3.1, V4-B1 y V4-B2, cada una con 29 ventanas de 17 boletines. Total 3 × 6 × 29 = 522. Se comprobaron 174 entradas de índice V1, el ZIP y la validación estructural de V2 (87) y los identificadores Git y SHA-256 agregados de los 176 y 350 objetos sellados de V3.1 y V4-B (87 y 174). El acta de [reproducción privada anterior](../../results/diagnostics/v4b/closed/README.md) informa autenticación en su momento. No se volvió a autenticar el contenido cifrado en esta sesión. No se detectó ajuste de pesos en el procedimiento. Se usaron revisiones preentrenadas en modo de evaluación. Sin pesos locales no se revalidaron sus bytes.

Los datos de esta tabla son de E1 frente a su referencia A y del formato V4-B2. Cada modelo tiene 85 decisiones. Los IC proceden del análisis agregado anterior. Las matrices permiten recalcular estimadores puntuales, pero no regenerar los pares de documentos. Las filas de B en los CSV corresponden únicamente a E1.

| Indicador | Qwen | Llama | Gemma |
|---|---:|---:|---:|
| Exactitud y micro-F1 | 34,12 % | 12,94 % | 11,76 % |
| IC 95 % exactitud | 17,65–50,59 % | 4,71–22,35 % | 2,35–22,35 % |
| Macro-F1 sobre clases presentes | 28,71 % | 15,28 % | 16,67 % |
| Exactitud balanceada de evidencia | 51,65 % | 50 % | 50 % |
| Precisión NE | 74,36 % | indefinida | indefinida |
| Sensibilidad NE | 29/62 | 0/62 | 0/62 |
| Acierto numérico sin adjudicar respaldo | 0/23 | 11/23 | 10/23 |
| MAE y RMSE en pares numéricos | 1,69 y 1,75 | 0,78 y 1,14 | 0,65 y 0,91 |
| Pares numéricos | 13 | 23 | 23 |
| Proporción de salidas numéricas | 54,12 % | 100 % | 100 % |
| Tiempo de generación (s) | 1409,87 | 1091,57 | 2114,20 |
| Pico histórico GiB | 3,19 | 2,60 | 6,24 |
| Unidades teóricas de generación | 3,76 | 2,91 | 5,63 |

La validez estructural V4-B fue completa. El control constante NE acierta 62/85 (A) y 63/85 (B) por etiqueta. La ventaja de este control sólo concierne a exactitud simple. En C, L y U los aciertos numéricos de Qwen fueron 0, 0 y 0, los de Llama 3, 2 y 6 y los de Gemma 2, 4 y 4. M y R carecen de positivos en A. El único grado observado es 1. Kappa ordinal y correlación de rango no son interpretables. S no es estimable por falta de estratos y respaldo adjudicado. La brecha de S y su significación seguirán sin poder estimarse aunque se complete D1 si E1 no aporta soporte. En V4-B1 Qwen dio 1 en 84/85 ocasiones. Recuperar 23/23 grados en ese brazo coincide con una política casi constante.

## Documentos y custodia

Se cotejaron las 84 alertas con la búsqueda repetida en 2.075 pares. Sin duplicados completos. El contraste de segmentos por IA deja estas decisiones operativas sin abrir calificaciones.

- D1-007 S030 frente a OP-317 S038–S039. Generación reproducible de mapas frente a una operación de comparación de mapas. Coincidencia temática E a escala de operación. La pertenencia a un mismo proyecto técnico no basta para inferir una misma obligación económica. Se conserva la exclusión de todo el grupo anual por otras repeticiones.
- D1-027 S006 frente a D1-008 S007. Una estadística agregada y una denuncia particular carecen de enlace individual verificable. Se mantiene H y se excluyen ambos de CLEAN. Considerarlos juntos en ROBUST es una sensibilidad, sin afirmar que se haya identificado a la misma persona. No se requiere exponer al investigador a los fragmentos para ejecutar la regla conservadora.

[Composición y fechas](../../results/baselines/sources.csv) · [Pertenencia fijada](../../results/e21/membership.csv) · [Tamaños](../../results/e21/panels.csv).

| Panel | Documentos | Grupos | n efectivo extremo | Segmentos | Ventanas por brazo y modelo | Solicitudes incluidas | Decisiones máximas |
|---|---:|---:|---:|---:|---:|---:|---:|
| CLEAN | 41 | 41 | 41 | 886 | 41 | 246 | 1230 |
| FULL | 50 | 43 | 26,60 | 1700 | 59 | 354 | 1500 |
| TEMPORAL | 10 | 4 | 1,92 | 829 | 19 | 114 | 300 |
| DOMAIN | 43 | 42 | 41,09 | 942 | 43 | 258 | 1290 |
| ROBUST | 50 | 43 | 26,60 | 1700 | 59 | 354 | 1500 |

La unidad experimental es la familia. CLEAN estudia transferencia a DOJ, SEC, CFTC y FTC. FULL pondera documentos. ROBUST pondera familias para sensibilidad. DOMAIN incluye las dos fuentes de posible solapamiento agregado. TEMPORAL sigue siendo candidato hasta acreditar disponibilidad. La cronología de publicación y la independencia del preentrenamiento son problemas distintos. No hay certificación de independencia absoluta.

Se verificaron los 50 PDF fuente, incluidos 011 y 034 y la exclusión de 051. El archivo B contiene 50 nombres cifrados únicos y pasó la comprobación ZIP. Los seis objetos del manifiesto D1 coinciden. Ninguna de estas pruebas demuestra que se puedan descifrar. El [protocolo D1](../d1/README.md) registró 250 decisiones de A. No se recontaron. Ante pérdida de claves, verificar primero en el equipo original y sus respaldos privados. El [buscador Windows](../../scripts/find_d1_windows.ps1) sólo enumera y cuenta nombres en carpetas locales habituales. No acredita que una clave sea correcta. Si existen las claves, usar la verificación local de [custodia](../e21/README.md) y crear un sobre separado con el custodio. Sin ellas, una reconstrucción exige autorización, exportaciones íntegras originales, dos transcripciones cotejadas y un registro nuevo vinculado al histórico. No inferir respuestas por alusiones. Si se pierde la correspondencia original se requiere nueva versión de B con sorteo autorizado.

No iniciar B sin petición expresa, custodia y contexto separado. Medir el intervalo real intraevaluador y documentar memoria y asistencia de IA en A y B. Entregar un solo PDF y su ZIP por vez. Validar formato y citas, guardar literalmente y sellar. Tras completar B, evaluar las dos lecturas por separado y adjudicar discrepancias antes de ver predicciones. La función paired_readings añade entropía y RMSE al análisis de concordancia agrupado existente. Mantener separada la segunda revisión ciega de pertinencia documental.

## Configuración y pruebas

[Revisiones](../../results/baselines/metadata.csv) · [Entorno local y objetivo](../../results/baselines/runtime.csv) · [Lanzador inactivo](../../colab/E2_GENERALIZATION.ipynb).

Qwen2.5 1,54B, Llama 3.2 1,24B y Gemma 2 2,61B conservan snapshots, plantillas nativas y revisiones de launch.json de V4-B. Ese archivo identifica la configuración histórica, no autoriza E2. BF16 sin cuantizar, lote 1, sin muestreo, un haz, caché, 2048 tokens máximos de salida, semilla 1701, cero reintentos y atención SDPA, SDPA y eager respectivamente. Plantilla B2 con fecha de reproducción fija. No se tocaron prompts, formatos, orden, reglas de validación ni agregación. Se conserva la rúbrica v2. El hash de entrada fija textos y ventanas. En cada ventana el identificador de evidencia se valida contra su fuente y se comprueba la reconstrucción. Los grados numéricos se agregan por máximo en ventanas válidas. Si todas indican NE, la salida es NE. Una ventana inválida invalida el documento. Nunca usar −1 como distancia ordinal.

La comprobación de Qwen replicó las longitudes de E1, las fronteras y el hash de entrada de E2. B2 y B3 siguen pendientes de tokenización en el entorno objetivo con permisos válidos. La presencia en catálogo no acredita acceso. Si no cabe una ventana, detenerse antes de generar, informar y versionar el rediseño. No cambiar el número de ventanas en ejecución. Falta cotejar la extracción de los PDF con originales canónicos. El entorno local no reproduce CUDA. El simulador sustituye modelo, tokenizador, almacenamiento y asignador GPU por dobles de prueba. Verifica 354 posiciones, 1500 decisiones, reanudación sin duplicados, reserva huérfana y limpieza ante error. El control de cifrado usa un servicio HTTP simulado en tests/e2. Las garantías de tiempo y desconexión reales aún requieren medición.

## Decisión e inferencia

Conservar [H1–H6](../e2/README.md) y [S](../route63/selection_v3.md). S da 1/5 a cada dimensión y 1/2 a cada estrato. Incluir fallos y remisiones como cero aciertos. Una razón NE inválida tampoco puntúa. Se requiere respaldo humano además de cita exacta. Si faltan adjudicaciones o algún denominador, no sustituir el resultado por un cero. Utilizar scored_frame antes de counts o contrasts. El análisis primario se refiere a V4-B2 en CLEAN. Conservar A y B como sensibilidades y la referencia adjudicada por separado. H1 frente a 0,5, H2 detección y H3 acierto respaldado por dimensión. Comparar cada brazo sobre las mismas familias y conservar las nueve posiciones de Holm. H4 suspendida por falta de margen externo y comparabilidad. H5 y H6 exploratorias. Aplicar 10.000 remuestreos comunes de familias, semilla 1701, sensibilidad temporal con bloques 2, 4 y 8, y registrar fallos de soporte. Intercambios sólo bajo intercambiabilidad, McNemar con un par binario independiente por familia. No probar la nula compuesta de H1 por intercambio automático contra una constante.

Antes de ver resultados, se fija esta interpretación descriptiva por modelo. El análisis sigue siendo exploratorio.

1. Si faltan soporte, validez adjudicada o precisión para distinguir alternativas, informar evidencia insuficiente en ese alcance.
2. Si un contraste válido con corrección por multiplicidad queda totalmente por debajo de una regla simple comparable, informar inferioridad en ese indicador.
3. Informar deterioro cuando una brecha comparable sea positiva con intervalo ajustado por encima de cero. Si el dominio cambia, describir el cambio sin atribución causal.
4. Evidencia favorable de transferencia en CLEAN requiere H1 favorable con inferencia calibrada y ajustada, cobertura y respaldo auditados y dirección consistente bajo los análisis de sensibilidad estimables. Si el apoyo se limita a dominios o dimensiones identificables, informar evidencia parcial en esos ámbitos y documentar los conflictos.
5. La utilidad para decisiones financieras requiere una tolerancia de error externa. La admisibilidad de una línea base depende de reproducibilidad, mismo panel y ausencia de ajuste oportunista. Los tres se conservan aunque fallen.

Los ocho controles están implementados para uso posterior en evaluation.py. Mayoría, muestreo estratificado, TF-IDF logístico y SVM sólo se ajustan sobre desarrollo autorizado separado. Sin variación de clase el supervisado queda sin estimar. El uniforme usa cinco etiquetas. El diccionario y las reglas son diagnósticos binarios. No se les imputa fidelidad ni S. Las reglas redactadas tras conocer los temas de D1 quedan como sensibilidad exploratoria y deben evaluarse en material nuevo para una comparación independiente. No se usaron etiquetas D1 ni se emitieron predicciones D1.

## Potencia, costo y siguientes decisiones

[Diseño binario](../../results/baselines/binary.csv) · [Sensibilidad de S](../../results/baselines/S_design.csv) · [Presupuesto por modelo](../../results/baselines/cost.csv).

El cálculo binario mezcla la prueba exacta bilateral con el número binomial de discordancias (30 %). Para una comparación a 5 % se necesitan 975/1291, 249/325 y 112/143 familias independientes para detectar 5, 10 y 15 puntos con potencia 80/90 %. Para nueve pruebas se informa el primer umbral de Holm. La potencia es marginal por contraste. Los tamaños son primeros cruces del umbral discreto.

Para S se aproxima una diferencia pareada con discordancia 0,30 en cada estrato, prevalencia común y la misma diferencia en los cinco componentes perfectamente correlacionados dentro de cada familia. Con prevalencia p y efecto d, la varianza por familia es (0,30−d²)/(4p(1−p)). Se simulan 10.000 réplicas por fila y bajo igualdad, con umbral bilateral y signo favorable. No reproduce la ley de H1 contra la constante ni sustituye el bootstrap de la prueba real. Es planificación por escenarios. Las tablas incluyen 40, 80 y 95 % de NE.

D2 reserva 700 familias para seleccionar entre diez modelos (45 pares). Con p=0,40 y 10 puntos se proyectan 523 y 639 para 80 y 90 %. D3 reserva 400 familias posteriores para el contraste del ganador con y sin verificador. Detectar 2 puntos contra cero con esos supuestos exigiría unas 6130 y 8205, respectivamente. El cálculo no demuestra superar un margen de 2 puntos. Redimensionar tras estimar la discordancia en desarrollo independiente. No incorporar D1 a selección ni confirmación. Verificar cruces por familia, versión, fecha, historia y evento con future_panels. El [registro de candidatos](../../results/baselines/candidates.csv) no incluye ninguno de los tres modelos originales. Las 13 revisiones concuerdan con los metadatos publicados de Hugging Face. Las identidades, licencias declaradas y parámetros coinciden. Quedan por medir accesos restringidos, gramáticas, ventanas comunes y memoria total. El límite menor registrado en M9 es 4096. Sin medir velocidad ni ventanas D2 no hay un costo defendible para los diez.

E2 reutiliza 354 solicitudes para cinco vistas. Por modelo son 118. La proyección A100 de generación sin margen es 44,88 unidades. Se añaden cinco minutos de preparación por modelo y 25 % de margen hasta 59,09 unidades. Con salida larga son 81,70. En tres bloques por modelo son 65,09 y 87,70. L4 supone tiempo multiplicado por 2,5 y queda deshabilitada. La instalación y las descargas no se midieron por separado. Con 9,59 unidades/hora, cada diez minutos adicionales cuestan 1,60 unidades antes del margen. La latencia del archivo remoto puede alterar sensiblemente el cálculo. El primer resultado real debe contar en el límite y se debe reevaluar la proyección antes de continuar. Las estimaciones no constituyen un tope autorizado. Verificar saldo, tarifa, rama independiente de custodia y clave E2 por gestor de secretos. El margen temporal de parada no garantiza facturación exacta.

## Reproducción

Ejecutar desde la raíz en un entorno de reproducción. Los archivos de salida bajo results/baselines se regeneran sólo en la reproducción. La comprobación de metadatos consulta el registro público sin descargar pesos. La auditoría de documentos exige el directorio privado sin respuestas ya descrito en E2.

~~~bash
sha256sum -c protocol/baselines/frozen.sha256
python -m src.baselines.registry
python -m src.baselines.planning
python -m src.baselines.power
python -m src.baselines.audit "$DIRECTORIO_PRIVADO"
python -m pytest -q tests/baselines tests/e2 tests/e21 tests/financial_corpus/test_b_request.py tests/financial_corpus/test_d1_close.py tests/test_v4b.py tests/test_v4b_budget.py tests/test_v31_preflight.py
~~~
