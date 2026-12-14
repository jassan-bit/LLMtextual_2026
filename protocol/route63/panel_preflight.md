# Condiciones previas para M1–M10

**Preparación sin carga de modelos · 14 de diciembre de 2026**

La [matriz](candidate_screen.csv) coteja los diez identificadores propuestos en el [registro](../models.csv) con los repositorios y revisiones de [tokenización](../tokenizers.csv). Las diez fichas de los editores enlazadas en la columna card se consultaron para verificar los nombres. El script [v3_panel.py](../../src/v3_panel.py) reconstruye la tabla con python -m src.v3_panel desde la raíz del proyecto. Los SHA corresponden a las revisiones registradas para preparación. Antes de aceptar un candidato hay que verificar los archivos de pesos, las condiciones de uso, los hashes del tokenizador y su plantilla. Un campo pendiente indica falta de comprobación. El acceso a una revisión de B2 o B3 no implica acceso a M3, M5 o M6.

## Comparabilidad

El límite más pequeño del registro es de 4.096 posiciones en [M9](https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct). Con una reserva de salida de 2.048 quedarían 2.048 para la entrada completa de M9, incluida la plantilla. En el ensayo de CPU de B1–B3 el máximo observado por tokenizador fue de 3.222, 3.050 y 3.341. No se ha medido aún cuánto ocupa ese contenido en M9. Hay que recalcular las ventanas para el panel en vez de suponer que las 29 del piloto sirven. Una reserva de salida de 4.096 dejaría a M9 sin entrada.

- Codificar la misma secuencia de oraciones con las diez plantillas. Ampliar cada ventana hasta el último límite de oración común admisible. Usar el mismo solapamiento y registrar los offsets de las oraciones muy largas. Conservar los 17 documentos del desarrollo fuera de selección, calibración y prueba.
- Verificar la cobertura de caracteres, la decodificación nativa, los tokens especiales, la parada, las proporciones de presión y la validez después de la proyección. Ensayar primero con cadenas sintéticas. Una clase de tokenizador parecida no acredita compatibilidad. Las diez filas siguen pendientes de esa prueba.
- Fijar por modelo el origen y la revisión de archivos, plantilla, versiones del entorno, dispositivo, BF16, tamaño de lote, implementación de atención y semilla. Validar las condiciones de licencia en cada revisión sin aceptar acuerdos por cuenta del responsable.
- Elegir exclusivamente por la [regla S y los desempates prerregistrados](selection_v3.md). El control de recursos evalúa viabilidad. No asigna calidad predictiva.

## Memoria y trabajo

Para P parámetros se presentan los GiB de pesos a dos bytes por parámetro, 2P/2³⁰. Se excluyen caché KV, activaciones y memoria reservada por el entorno. El mínimo teórico de los pesos no es una recomendación de capacidad total de GPU.

La columna de operaciones usa la aproximación de capas densas 2P × 4.096 / 10¹² para un recorrido hipotético de 4.096 posiciones por secuencia. Es un indicador de escala. Cuenta los parámetros registrados incluso si alguna rama no interviene en texto y omite los productos de atención dependientes del contexto. Por eso el valor real puede variar en ambos sentidos. No se convirtió este indicador en consumo de Colab. La latencia, las unidades facturadas y S permanecen sin estimar a falta de mediciones.

## Nuevas particiones

El protocolo exige nuevas familias observadas después del corte de desarrollo y sin acceso previo de quienes ajustan las instrucciones. Los archivos de prueba históricos se mantienen cerrados. El responsable de custodia debe registrar la primera disponibilidad verificable en UTC, el origen, las traducciones, las versiones y las historias relacionadas. Excluir cruces de frontera y documentos ya vistos antes de formar tres bloques temporales consecutivos.

1. Selección. Hacer lectura doble, adjudicar y cubrir casos numéricos y NE en M, C, L, R y U. Fijar el tamaño y los estratos antes de descubrir resultados de candidatos.
2. Calibración. Reservar familias posteriores para fijar umbrales del verificador. La etiqueta de ganador queda congelada.
3. Prueba. Sellar los identificadores y conservar los textos y juicios bajo custodia. Abrir solo una vez congelados el modelo base, el verificador y el análisis de los 14 contrastes.

A falta de nuevas fuentes privadas certificadas como inéditas, el diseño es prospectivo. Ningún registro de corpus histórico se ha promovido a muestra independiente.
