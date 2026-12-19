# Validación independiente y factor de entrenamiento

[Informe del artículo textual](../../../../../jbook/validacion_mean_pca.md) · [Factor por día](factor_diario.csv) · [Centro y dirección principal](base_pca.csv)

## Archivos de uso directo

- factor_diario.csv contiene el día del texto en UTC, la fecha objetivo siguiente, el número de noticias admisibles, Q y Q_std. Usar target_utc para el cruce con el retorno objetivo. Evitar un segundo desplazamiento. Elegir una sola escala.
- base_pca.csv contiene 1536 filas en el orden de las coordenadas del modelo. Para una fecha con noticias, normalizar cada embedding medio por su norma L2 y promediar los vectores. Restar la columna mean al vector diario y multiplicar escalarmente por pc1. Para obtener Q_std, dividir Q por sigma_active de pca.json. Si no hay noticias admisibles y la captura fue válida, ambas variables valen cero. Una falla de captura o inferencia es un error.
- pca.json informa varianza, escala, correlaciones descriptivas y huellas. validado.json contiene los controles de entrada. verificacion.json informa la réplica algebraica y la sensibilidad mensual. Los archivos individuales de trabajo permanecen fuera de Git.
- Los valores de entrenamiento se calcularon con una única base ajustada hasta diciembre de 2024. Un pronóstico retrospectivo dentro de ese entrenamiento necesitaría volver a ajustar la base con datos anteriores al origen de cada partición.

## Réplica privada

Usar Python 3.11 o posterior sin -O. Requiere la copia verificada del modelo y los archivos privados de las auditorías anteriores. Conservar las terminaciones LF. Trabajar en una copia local, con el directorio padre de este código, los módulos de Media Cloud y results/e319/src, results/e318 y results/e317 en PYTHONPATH. Q18_TOKENIZER debe apuntar a la revisión local del piloto. Se usaron Torch 2.8.0+cpu, Transformers 4.57.3, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 y Matplotlib 3.10.8.

Colocar panel16.json, ocho.json y real.json de los diagnósticos previos en el directorio de ejecución. CSV apunta a las exportaciones trimestrales de 2023 y 2024, CORPUS al archivo privado del cruce, CAL al calendario mc_calendario_mc.csv y LEX al risk_lexicon.csv de M1-D. La comprobación de integridad cubre el calendario publicado completo. Solo se utilizan sus conteos de entrenamiento.

```sh
umask 077
export HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=5
python preparar.py "$CSV" "$CORPUS" "$CAL"
python ejecutar.py
python factor.py "$LEX" "$CAL"
python verificar.py
python figura.py
```

Solo ejecutar.py carga el modelo. Primero guarda los controles y detiene el procesamiento si falla alguno. Los 160 originales de validación se incorporan al entrenamiento una sola vez. El archivo training.npz contiene las 2077 representaciones originales y sus longitudes. control.npz contiene las comprobaciones numéricas. No subir estos archivos, training.json ni los tres paneles individuales. Las representaciones de puntuación y relleno se excluyen de PCA.
