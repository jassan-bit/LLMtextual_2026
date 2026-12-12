# Validación y selección

<div class="intro">La comparación distingue dos decisiones. Primero se elige un candidato en validación. Después se comprueba si añadir el verificador mejora los resultados en familias de eventos independientes.</div>

## Selección del modelo base

Cada dimensión asigna la mitad del peso a las decisiones NE correctas y la otra mitad a los casos numéricos con grado correcto y evidencia verificada. La puntuación global es el promedio de las cinco dimensiones.

<div class="formula"><strong>S<sub>d</sub> = ½ × acierto en NE + ½ × acierto numérico con respaldo</strong><span>S = (S<sub>M</sub> + S<sub>C</sub> + S<sub>L</sub> + S<sub>R</sub> + S<sub>U</sub>) / 5</span></div>

En una muestra que incluya ambos tipos de casos por dimensión, una regla que siempre responda NE con formato válido obtiene 0,5. Una respuesta perfecta en todas las señales obtiene 1. Si falta un tipo de caso, el resultado global queda sin estimar.

El candidato con mayor promedio en validación será la base. Para empates exactos se propone elegir primero por menor costo, después por menor latencia en el percentil 95 y finalmente por identificador.

## Prueba independiente

| Etapa | Criterio propuesto |
|---|---|
| Anotación | Cinco documentos de práctica y 40 con doble lectura. Conservar las decisiones previas al consenso. |
| Separación temporal | Agrupar traducciones, revisiones y noticias de un mismo evento antes de dividir la muestra. |
| Comparación | Contrastar la propuesta con los diez candidatos, los tres LLM de referencia y el control clásico. El control trivial se analiza por separado. |
| Incertidumbre | Remuestrear familias emparejadas en 10.000 réplicas. Usar bloques temporales si persiste dependencia. |
| Decisión | Ganancia observada superior a 0,02, límite inferior del IC del 95 % por encima de cero y los tres valores p ajustados por Holm por debajo de 0,05 para cada rival. |

El margen de 0,02 es una propuesta que debe cerrarse antes de puntuar. También se comprobarán la estabilidad, la fiabilidad de las citas y la generalización en tres corpus adicionales. Si los datos resultan insuficientes, la comparación quedará abierta.

[Ver la sección 8 del artículo](manuscrito.md) · [Revisar los modelos](modelos.md)
