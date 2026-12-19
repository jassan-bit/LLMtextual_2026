# Presión direccional en titulares BTC

[Informe](../../../../jbook/presion_textual.md) · [Protocolo](protocolo.md) · [Discriminación](discriminacion.csv) · [Soporte](diario.csv)

![AUC e intervalos](direccion.svg)

Ejecutar desde M2 con los insumos de la [auditoría anterior](../adversa/README.md) y el diccionario financiero congelado. No se requiere el panel financiero ni la selección previa de acontecimientos. La revisión interna usa lectura_presion.json en el directorio de M2, SHA-256 1684d45d0666dfd756db5cf165baddaa5a3c76ab20dc9a06a4a682e59e4c4065. Contiene posiciones desde cero del muestreo definido por diseno.sample, sin titulares. Sin esa selección se reproducen los resultados léxicos y diarios, sin la figura de revisión. Usar una copia de trabajo porque se regeneran las tablas.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m presion.piloto "$RUTA/risk_lexicon.csv"
python -m presion.verificar
python -m presion.figura
```

La columna 1 de anclas identifica lenguaje bajista y −1 alcista. El cero agrupa coincidencia con ambas listas o con ninguna. Solo los registros de calibración con una única polaridad intervienen en los centroides. Los rótulos de aplicación son diagnósticos. En discriminacion, sin_movimiento excluye señales de precio por una regla limitada. Los periodos se identifican por fecha objetivo.
