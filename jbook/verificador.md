# Modelo propuesto

<div class="intro">Al candidato que lidere la validación se le añadirá un verificador ordinal. Su función será comprobar que un mismo episodio respalda el nivel de riesgo asignado.</div>

## Por qué importa el episodio

El siguiente ejemplo didáctico representa dos episodios y los dos primeros componentes del verificador. La primera probabilidad mide el respaldo para asignar un nivel numérico. La segunda mide el respaldo condicional para llegar, al menos, al nivel 1.

<div id="simulation"></div>

Si se elige por separado la cifra más alta de cada columna se puede construir una conclusión que ninguno de los episodios sostiene. El verificador multiplica primero dentro de cada episodio y compara los productos después.

## Cómo se obtiene la calificación

1. El LLM conserva la entidad, la exposición y las oraciones de cada episodio.
2. Una comprobación literal detecta citas inexistentes. Una respuesta inválida se registra por separado.
3. Una red de 32 unidades ocultas calcula cuatro probabilidades condicionales para los umbrales de 0 a 3.
4. Para cada nivel se multiplican las probabilidades acumuladas de cada episodio. Se elige el mayor producto entre episodios.
5. La decisión usa el nivel más alto que supera o iguala el umbral común. Si ninguno tiene respaldo suficiente, se registra NE con la razón correspondiente.

Cada factor está entre cero y uno. Por eso, dentro de un episodio, exigir un nivel adicional solo puede disminuir o conservar el producto. Duplicar una cita tampoco incrementa el máximo.

## Estado de la implementación

Las cinco pruebas del código cubren la separación de episodios, el orden de los niveles, el tratamiento de NE, el gradiente y el ajuste sobre matrices artificiales. El entrenamiento con noticias requiere ejemplos anotados por episodio.

[Implementación en Python](https://github.com/jassan-bit/LLMtextual_2026/blob/main/replication/verifier.py) · [Pruebas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/replication/test_verifier.py)
