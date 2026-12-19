# Auditoría textual de la novedad adversa

[Informe](../../../../jbook/viabilidad_adversa.md) · [Reglas congeladas](reglas.py) · [Protocolo](protocolo.md) · [Soporte](soporte.csv) · [Rango](rango.csv) · [Reserva propuesta](reserva.md)

Desde M2 con el entorno de [novedad balanceada](../novedad_balance/README.md), los mismos archivos privados de títulos y embeddings y base_pca.csv. No se necesita el panel de retornos. La réplica de la revisión contextual requiere revision_adversa.json en M2. Contiene únicamente posiciones relativas de la muestra privada y grupos interpretativos. SHA-256 0892ab2abfe08da220e2cbbe78052aebe5054d20ebd62f48f3bb09641a0cefae. Las posiciones de base cero se refieren al orden producido por muestra.sample. No contiene textos, fechas ni puntuaciones.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m adversa.auditar
python -m adversa.rango
```

Sin la selección privada se reproduce solo la regla automática. Usar una copia de trabajo porque se regeneran los CSV. Los módulos muestra y contexto muestran titulares en consola si se invocan directamente, por lo que deben permanecer en el entorno privado. Las rutinas de clasificación son un diagnóstico de limitaciones sin validación de producción.

Los años corresponden a la fecha objetivo, que sigue en un día a la editorial. En conteos se incluye todo el corpus y en soporte solo días con 30 días previos disponibles. En rango, dependencia_segura igual a uno significa que el simple conteo de días ya impide identificar las tres columnas. Cero no certifica rango completo.
