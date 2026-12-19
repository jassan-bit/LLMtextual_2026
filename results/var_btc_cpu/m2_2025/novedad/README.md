# Novedad de titulares de Bitcoin en CPU

[Informe](../../../../jbook/piloto_novedad.md) · [Protocolo](protocolo.md) · [Contrastes](contrastes.csv) · [Sensibilidades](sensibilidad.csv) · [Descomposición editorial](composicion.csv)

![Novedad y cobertura](comparacion.svg)

## Réplica desde M2

Usar el entorno y los insumos privados originales de [formato](../formato/README.md), sin las selecciones privadas de eventos. Se requieren privado_vd608.csv, las cinco exportaciones de mc26 y los CSV de Media Cloud de 2024 y 2025 del manifiesto. Se leen solo fecha objetivo, número de textos y D del panel VD. El segundo argumento del verificador identifica las huellas históricas. Las de 2026 están en conjunto/insumos.csv.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m novedad.piloto
python -m novedad.verificar "$CARPETA_MC_HISTORICA" novedad/manifest.csv
python -m novedad.figura
```

Los códigos sin0, sin1 y sin2 omiten Bitcoin.com, NewsBTC y Yahoo del día y del archivo. La comparación usa días con presencia del medio y otra fuente disponible. propio restringe el archivo al medio del titular y omite los casos sin antecedente. fijo promedia 20 subconjuntos sin reemplazo de 30 antecedentes por día. limpio omite de la media actual titulares con similitud TF-IDF ≥ 0,90. balance asigna igual peso a cada medio presente. rezago desplaza el indicador un día natural y calcula su autocorrelación con pares disponibles. original y tres cambian el tratamiento del formato en Qwen.

En descriptivos.csv las medias y desviaciones corresponden a días. Las repeticiones, cuotas de referencia y coincidencias corresponden a titulares. Los empates del vecino reciben peso fraccional. Las fracciones y R² se expresan de 0 a 1. Las series diarias y coincidencias individuales se reconstruyen en memoria y no se publican.
