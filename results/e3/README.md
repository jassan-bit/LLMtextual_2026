# E3 | Diagnóstico de errores y diseño V5

**Decisión propuesta.** Ensayar primero extracción de evidencia antes de graduar (V5-B), con controles A y V4-B2. Mantener Qwen, Llama y Gemma. No se ha ejecutado V5, cambiado E2 ni abierto una anotación.

[Manuscrito PDF](paper.pdf) · [Fuente LaTeX](paper.tex) · [Cuaderno CPU](E3.ipynb) · [Versión de entrada](https://github.com/jassan-bit/LLMtextual_2026/commit/ad4acb841aa2cebe8ed7d2fdb8e9c9573a215e01)

## Informe ejecutivo y decisiones del 18 de diciembre de 2026

|Pregunta|Conclusión y evidencia|
|---|---|
|1. ¿Por qué fallan?|El patrón observable es baja especificidad y subestimación. La causa interna no se identifica con agregados.|
|2. ¿Qué está demostrado?|941 falsas alarmas, 37 omisiones, 299 subestimaciones y 45 sobreestimaciones. [Métricas](tables/conditions.csv)|
|3. ¿Qué proporción se explica?|507/941 se observan en B1 y 434 en B2. El porcentaje atribuible causalmente al formato sigue abierto. [Diagnóstico](diagnostic.md)|
|4. ¿Dónde intervenir?|En el orden de las decisiones y el soporte de clases. Comprobar por separado términos, sesgo del modelo, anclas y agregación.|
|5. ¿Por qué gana el diccionario?|Su ganancia de especificidad compensa la menor sensibilidad. [Controles](tables/controls.csv)|
|6. ¿Escala?|Conservar NE y 0–3 mediante campos separados. Revisión es una acción. Mantener las etiquetas históricas.|
|7. ¿Primera candidata?|B permite auditar la recuperación antes de graduar. A controla el número de llamadas. No hay ganador V5.|
|8. ¿Modelo matemático?|Probabilidad de evidencia por probabilidad condicional del grado. [Diseño y costos de decisión](design.md)|
|9. ¿Corpus?|200 nuevos como escenario de desarrollo, empezando con 20 de piloto. Un supuesto ilustrativo exige 736 solo en prueba para un contraste de estrato. [Potencia](tables/power.csv)|
|10. ¿Formularios?|20 por persona al inicio, 200 si se completa ese escenario, uno por documento y activo preasignado.|
|11. ¿Segundo evaluador?|Sí, independiente y ciego. [Manual y plantilla](human.md)|
|12. ¿Llamadas?|Piloto central V5-B de tres modelos, 108. Con A y A0, 288. El supuesto de 200 documentos solo en B da 1.062.|
|13. ¿Unidades?|Para 20 documentos, B solo proyecta 22,33 unidades A100 históricas. Los tres brazos suman 60,54 con cargas separadas. No hay autorización de gasto. [Presupuesto](tables/budget.csv)|
|14. ¿Diez modelos?|Aplazar hasta validar soporte, trazabilidad, costo y transferencia.|
|15. ¿Contribución?|Estudiar el efecto de fijar evidencia antes de graduar a igual presupuesto y por familia. [Revisión dirigida](literature.md)|
|16. ¿Tesis?|Comparar señales disponibles en tiempo real con referencias de mercado en cuatro activos sin asumir ganancia predictiva.|
|17. ¿Limitaciones?|Sin autenticación individual nueva, trazas de decodificación, adjudicación semántica externa ni evaluación de V5.|
|18. ¿Autorización siguiente?|Aprobar solo el cribado y piloto humano independiente de 20 documentos. La inferencia requiere una decisión posterior.|

## Entregables y dependencias

|Fase|Estado|Evidencia|Pendiente|
|---|---|---|---|
|E3.1–2|Agregados verificados|[18 tipos](taxonomy.csv), [dimensiones](tables/dimensions.csv), [fuentes](tables/source.csv), [longitud](tables/length.csv), [rutina privada](local_audit.py)|Registros custodiados para causas individuales|
|E3.3|Revisión dirigida|[17 estudios](literature.csv), [BibTeX](references.bib)|Revisión sistemática si se exige prioridad|
|E3.4–6|Diseño candidato|[Seis variantes](design.md), [prompts](prompts.md), [etapas](stages.json), [salida](output.schema.json)|Prueba controlada|
|E3.7–8|Plan sin iniciar|[Fuentes por cribar](sources.csv), [anclas](anchors.csv), [formulario](human.md)|Elegibilidad, segunda persona y autorización|
|E3.9–11|Propuesta reproducible|[Protocolo y ablación](protocol.md), [recursos](tables/resources.csv)|Validación de potencia y precios antes de ejecutar|
|E3.12–14|Material preparado|[Figuras](figures), [tablas CSV y TeX](tables), [pruebas](test_e3.py), [manifiesto](SHA256SUMS)|Resultados experimentales futuros|

## Reproducción

Desde la raíz del repositorio comprobar los archivos antes de regenerarlos. Python 3.12, entorno independiente con [dependencias](requirements.txt). El cuaderno se entrega sin salidas. Sus celdas se ejecutaron en proceso IPython local. Los sockets del kernel Jupyter independiente estaban restringidos. El verificador privado solo se probó en la ruta de rechazo. Los archivos de tablas anchas requieren seleccionar columnas o ajustar el ancho al incluirlos en un manuscrito.

~~~sh
sha256sum -c results/e3/SHA256SUMS
cd results/e3
python analyze.py
python schemas.py
python test_e3.py
python figures.py
pdflatex paper.tex
pdflatex paper.tex
~~~

Las rutas de entrada apuntan a las tablas históricas en el mismo repositorio. Los scripts no requieren red, claves ni acelerador. La compilación puede cambiar los bytes de los PDF según el entorno. La comparación de métricas se realiza con tolerancia numérica. No se generaron observaciones sintéticas de modelos.

## Figuras vectoriales

|N.º y tema|PDF|SVG|
|---|---|---|
|1 · Historial|[PDF](figures/f01.pdf)|[SVG](figures/f01.svg)|
|2 · Referencia|[PDF](figures/f02.pdf)|[SVG](figures/f02.svg)|
|3 · Cobertura|[PDF](figures/f03.pdf)|[SVG](figures/f03.svg)|
|4 · Errores|[PDF](figures/f04.pdf)|[SVG](figures/f04.svg)|
|5 · Taxonomía|[PDF](figures/f05.pdf)|[SVG](figures/f05.svg)|
|6 · Cambio de orden|[PDF](figures/f06.pdf)|[SVG](figures/f06.svg)|
|7 · Jerarquía|[PDF](figures/f07.pdf)|[SVG](figures/f07.svg)|
|8 · Verificación|[PDF](figures/f08.pdf)|[SVG](figures/f08.svg)|
|9 · Abstención|[PDF](figures/f09.pdf)|[SVG](figures/f09.svg)|
|10 · Arquitecturas|[PDF](figures/f10.pdf)|[SVG](figures/f10.svg)|
|11 · Corpus|[PDF](figures/f11.pdf)|[SVG](figures/f11.svg)|
|12 · Validación|[PDF](figures/f12.pdf)|[SVG](figures/f12.svg)|
|13 · Ablación|[PDF](figures/f13.pdf)|[SVG](figures/f13.svg)|
|14 · Cómputo|[PDF](figures/f14.pdf)|[SVG](figures/f14.svg)|
|15 · Tesis|[PDF](figures/f15.pdf)|[SVG](figures/f15.svg)|
