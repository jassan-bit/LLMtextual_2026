# Fase 3E.2 · Informe del 17 de diciembre de 2026

**NO-GO para congelar el panel, abrir formularios o ejecutar E2.** La ampliación mejoró la diversidad documental. Ninguna unidad nueva está certificada. El estudio de transferencia de Qwen, Llama y Gemma permanece abierto. No hubo inferencia, GPU, consumo de Colab, modificación del criterio S ni cambios en referencias o reservas.

## Alcance

La exposición histórica y la independencia económica siguen pendientes. La publicación se limita a resultados agregados del cribado.

## Adquisición y revisión de dependencia

El [plan](../protocol/phase3e2/PLAN.md) se registró en 9194e21 y las dos listas en 73918cc antes de procesar cuerpos. Las 250 URL distintas aportaron 248 capturas. De 211 páginas por índice se procesaron 202 textos. Cinco fechas quedaron fuera del periodo, tres sin confirmar y un diseño de página sin extraer. Otros 26 textos carecían del término independiente y tres excedían la cuota anual. Se retuvieron 173 para revisión, con 111 anuncios de resultados, 39 informes operativos y 23 avisos. La selección previa por año en URL puede omitir publicaciones posteriores de un ejercicio anterior. La comprobación de inglés es heurística. Las descripciones corporativas y los nombres de firmas pueden producir coincidencias incidentales.

La búsqueda dirigida obtuvo 37 capturas de 39, con 31 fragmentos utilizables y seis pendientes. Se mantiene separada. La fecha de cada fragmento es la atribuida durante la revisión. Faltan comprobaciones de integridad editorial, jurisdicción y permiso por pieza. No se infieren niveles de M, C, L, R ni U.

Los 233 textos o fragmentos produjeron 261 892 comparaciones (233 × 1 008 más 233 × 232 / 2). Se detectaron 2 596 alertas internas y 357 frente al material anterior, sin duplicados exactos o normalizados nuevos. Hubo 2 158 alertas léxicas internas y seis externas sobre cuatro textos. Los 315 pares corporativos del mismo emisor y año señalan periodos por revisar. En 65 textos aparecen términos relacionados con posibles choques compartidos. No equivalen a 65 episodios. El filtro considera TF-IDF, contención de nueve palabras, MinHash, entidades, alias y expedientes. Las coincidencias de títulos cubren los registros disponibles de 3E y C3, sin cobertura exhaustiva del histórico.

## Capacidad del panel

| Marco descriptivo | n | Fuentes | DOJ | HHI | H | H normalizada | 1/HHI | exp(H) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Anterior |172|4|95,35 %|0,910|0,238|0,172|1,10|1,27|
| Ampliado |345|13|47,54 %|0,258|1,881|0,733|3,88|6,56|
| Grupos previos |99|4|91,92 %|0,847|0,368|0,266|1,18|1,45|
| Grupos más emisor y año |144|13|63,19 %|0,413|1,542|0,601|2,42|4,68|
| Solo un registro por nuevo emisor |108|13|84,26 %|0,713|0,807|0,315|1,40|2,24|

Se cubrieron diez años, 2015–2024. El máximo pasó de 32 documentos en 2021 a 65 en 2022. La colección ampliada incluye DOJ 164, Riot 32, MARA 28, CleanSpark 23, FCA 23, HIVE 16, TeraWulf 14, Block 13, Coinbase 12, Core Scientific 12, IRS 3, SEC 3 y FinCEN 2. Si se incorporan únicamente las seis mineras a las cuatro fuentes anteriores, quedan 297 textos y HHI 0,338. Los índices y la búsqueda dirigida permanecen separados.

Con 53 unidades provisionales fuera del DOJ, los topes exploratorios del 15, 20, 25, 30 y 40 % permitirían 68, 73, 78, 83 y 93 plazas. Los déficits mínimos son 32, 27, 22, 17 y 7. Ninguno es viable bajo esa agrupación. Un reparto proporcional daría unas 63 plazas al DOJ. Las 144 unidades combinan dos métodos de agrupación. No se conoce el número final de familias.

El sorteo simple de 100 entre N familias certificadas daría probabilidad 100/N y conservaría la concentración en esperanza. Se propone estratificar proporcionalmente por fuente cuando el marco quede fijado. Una asignación distinta exigiría probabilidades n_h/N_h positivas, pesos inversos y estimación compatible con el diseño. El muestreo por conglomerados requiere modelar dependencia interna. Si se restringe la composición del sorteo hay que recalcular probabilidades. La adaptación por tandas se limitaría a carencias de cobertura registradas antes de observar resultados. La extrapolación se circunscribiría a las series elegibles enumeradas. Seleccionar el primer documento admisible por fecha y desempatar con SHA-256 dentro de cada familia, congelar manifiesto, estratos y semilla 1701 antes del sorteo. No hubo sorteo.

## Planificación condicional

Con 10 000 remuestreos de longitudes y semilla 1701, el escenario principal de 100 documentos y 40 relecturas exige unas 37 h, 755 inferencias y 85,94 unidades L4 o 122,56 A100. Con 50 dirigidos adicionales y 20 relecturas más, serían 210 formularios, 1 050 decisiones, 56,93 h y 1 152 llamadas (percentiles 5–95 de 1 080 a 1 230), 130,75 unidades L4 o 185,53 A100. El escenario ampliado combina las cargas en una sesión, manteniendo análisis separados. No incluye adjudicación. Los 31 fragmentos dirigidos se remuestrearon con reemplazo solo para estimar longitud. No hay 50 casos enriquecidos verificados.

Se asumieron 160 palabras/minuto, diez minutos adicionales por formulario, segmentación provisional, tokenizador B1 local, 3 200 tokens de entrada por ventana, tres modelos y dos configuraciones. Se reutilizaron tiempos históricos, 900 s iniciales, margen del 25 %, factor L4 de 2,5 y tarifas supuestas de 2,73 y 9,59 unidades/h. La longitud de anuncios abreviados puede subestimar el coste. Las cifras excluyen la campaña D1 y no constituyen presupuesto. Potencia, denominadores de S y generalización requieren la muestra efectiva y las referencias humanas.

## Reproducción y siguiente paso

Los indicadores se recalculan desde los [recuentos públicos](../results/phase3e2/sources.csv). Dividir cada columna por su suma, sumar los cuadrados para HHI y calcular la entropía con logaritmos naturales. El [manifiesto](SHA256SUMS) permite verificar los archivos públicos. Se requiere una revisión de elegibilidad antes de cualquier selección.
